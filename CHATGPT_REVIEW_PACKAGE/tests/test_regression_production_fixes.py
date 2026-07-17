"""Regression tests for the approved Production Fix Sprint."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import pytest
import yaml
from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
from ai_context_builder.config.settings import ScanConfig
from ai_context_builder.domain.entities import (
    Documentation,
    DocumentCategory,
    KnowledgeDocument,
    Project,
)
from ai_context_builder.domain.events import EventLogger
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.exceptions import FileSystemError
from ai_context_builder.infrastructure.core_store import CoreRecordStore
from ai_context_builder.infrastructure.filesystem import FileSystemReader

# ---------------------------------------------------------------------------
# FIX 1: Thread safety for pointer sequences
# ---------------------------------------------------------------------------


def _write_large_file(path: Path, lines: int = 500) -> None:
    """Write a file large enough to trigger chunking with max_size_kb=1."""
    path.write_text("line content here\n" * lines, encoding="utf-8")


def _make_project(tmp_path: Path, name: str, content: str) -> Project:
    """Build a minimal Project with one knowledge document."""
    root = tmp_path / name
    root.mkdir(parents=True, exist_ok=True)
    readme = root / "README.md"
    readme.write_text(content, encoding="utf-8")
    doc = KnowledgeDocument(
        path=readme,
        relative_path=Path("README.md"),
        category=DocumentCategory.README,
        title="README",
        content=content,
    )
    return Project(
        name=name,
        root_path=root,
        documentation=Documentation(knowledge_docs=[doc]),
    )


class TestFileSystemReaderPointerSequence:
    def test_no_shared_mutable_ptr_seq_attribute(self) -> None:
        """The shared mutable _ptr_seq attribute must be removed."""
        reader = FileSystemReader(ScanConfig())
        assert not hasattr(reader, "_ptr_seq")

    def test_concurrent_reads_produce_unique_ptr_ids_per_thread(self, tmp_path: Path) -> None:
        """Each ThreadPoolExecutor worker keeps its own pointer counter."""
        reader = FileSystemReader(ScanConfig())
        files: list[list[Path]] = []
        for batch in range(4):
            batch_files: list[Path] = []
            for n in range(3):
                p = tmp_path / f"large_{batch}_{n}.py"
                _write_large_file(p, lines=500)
                batch_files.append(p)
            files.append(batch_files)

        def _read_batch(batch: list[Path]) -> list[set[str]]:
            ids_per_file: list[set[str]] = []
            for p in batch:
                info = reader.read_file_info(p, tmp_path, max_size_kb=1)
                assert info is not None
                ids = {ptr.id for ptr in info.chunk_pointers}
                # No duplicate IDs within a single read_file_info call
                assert len(ids) == len(info.chunk_pointers)
                assert all(pid.startswith("PTR-") for pid in ids)
                ids_per_file.append(ids)
            return ids_per_file

        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(_read_batch, files))

        for ids_per_file in results:
            seen: set[str] = set()
            for ids in ids_per_file:
                assert seen.isdisjoint(ids)
                seen.update(ids)


class TestKnowledgeExtractorPointerSequence:
    def test_no_shared_mutable_ptr_seq_attribute(self) -> None:
        """The shared mutable _ptr_seq attribute must be removed."""
        extractor = KnowledgeExtractor()
        assert not hasattr(extractor, "_ptr_seq")

    def test_concurrent_extract_calls_produce_unique_ptr_ids_per_project(
        self, tmp_path: Path
    ) -> None:
        """Each extraction call uses a local counter; parallel calls do not race."""
        extractor = KnowledgeExtractor()
        contents = [
            "# Mission\n\nWe build great software.\n",
            "# Vision\n\nWe will change the world.\n",
            "# Mission\n\nQuality matters.\n",
            "# Vision\n\nScale gracefully.\n",
        ]
        projects = [_make_project(tmp_path, f"proj_{i}", c) for i, c in enumerate(contents)]

        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(extractor.extract, projects))

        for project in projects:
            ptr_ids = [ptr.id for ptr in project.knowledge_context.pointers]
            assert len(ptr_ids) == len(set(ptr_ids))
            assert all(pid.startswith("PTR-") for pid in ptr_ids)


# ---------------------------------------------------------------------------
# FIX 2: PersistentIdentityAllocator corruption detection
# ---------------------------------------------------------------------------


class TestPersistentIdentityAllocatorCorruption:
    def test_corrupt_json_raises_file_system_error_and_preserves_file(self, tmp_path: Path) -> None:
        counter_file = tmp_path / "id_counters.json"
        counter_file.write_text("NOT VALID JSON", encoding="utf-8")

        with pytest.raises(FileSystemError):
            PersistentIdentityAllocator(tmp_path)

        assert counter_file.read_text(encoding="utf-8") == "NOT VALID JSON"

    def test_non_numeric_value_raises_file_system_error_and_preserves_file(
        self, tmp_path: Path
    ) -> None:
        counter_file = tmp_path / "id_counters.json"
        counter_file.write_text('{"KB-2026-07-16": ["not", "a", "number"]}', encoding="utf-8")

        with pytest.raises(FileSystemError):
            PersistentIdentityAllocator(tmp_path)

        original = counter_file.read_text(encoding="utf-8")
        assert "KB-2026-07-16" in original

    def test_non_dict_json_raises_file_system_error(self, tmp_path: Path) -> None:
        counter_file = tmp_path / "id_counters.json"
        counter_file.write_text('"unexpected string"', encoding="utf-8")

        with pytest.raises(FileSystemError):
            PersistentIdentityAllocator(tmp_path)

    def test_valid_counters_still_load(self, tmp_path: Path) -> None:
        counter_file = tmp_path / "id_counters.json"
        counter_file.write_text('{"KB-2026-07-16": 5}', encoding="utf-8")
        alloc = PersistentIdentityAllocator(tmp_path, today=date(2026, 7, 16))
        assert alloc.allocate_kb() == "KB-2026-07-16-006"


# ---------------------------------------------------------------------------
# FIX 3: Silent exception swallowing
# ---------------------------------------------------------------------------


def _write_record(path: Path, frontmatter: dict[str, object], body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm_yaml = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
    path.write_text(f"---\n{fm_yaml}---\n\n{body}", encoding="utf-8")


class TestPrepublishPipelineExceptionHandling:
    def test_unreadable_record_is_logged_not_silently_skipped(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        workspace = tmp_path / ".eunoia"
        workspace.mkdir(parents=True, exist_ok=True)
        for subdir in (
            "proposals",
            "knowledge",
            "decisions",
            "registry",
            "references",
            "sessions",
            "contexts",
        ):
            (workspace / subdir).mkdir(exist_ok=True)

        store = CoreRecordStore(workspace)
        allocator = PersistentIdentityAllocator(workspace)
        event_logger = EventLogger(
            log_path=workspace / "events" / "events.log",
            allocator=allocator,
        )
        from ai_context_builder.application.services.prepublish_pipeline import (
            PrepublishPipeline,
        )

        pipeline = PrepublishPipeline(
            store,
            event_logger=event_logger,
            session_domain="public",
        )

        # Create a directory with a .md suffix so CoreRecordStore.read() raises.
        (workspace / "proposals" / "knowledge").mkdir(parents=True, exist_ok=True)
        bad_path = workspace / "proposals" / "knowledge" / "bad.md"
        bad_path.mkdir()

        output_dir = tmp_path / "ai-ready"
        output_dir.mkdir(parents=True, exist_ok=True)

        with caplog.at_level(
            "WARNING", logger="ai_context_builder.application.services.prepublish_pipeline"
        ):
            _, summary = pipeline.validate(output_dir)

        assert "Cannot read record" in caplog.text
        assert summary.valid


class TestCanonicalObjectServiceExceptionHandling:
    def test_unreadable_kb_record_is_logged_not_silently_skipped(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        from ai_context_builder.application.services.canonical_service import (
            CanonicalObjectService,
        )

        workspace = tmp_path / ".eunoia"
        workspace.mkdir(parents=True, exist_ok=True)
        (workspace / "proposals" / "knowledge").mkdir(parents=True, exist_ok=True)
        (workspace / "knowledge").mkdir(parents=True, exist_ok=True)

        store = CoreRecordStore(workspace)
        allocator = PersistentIdentityAllocator(workspace)
        service = CanonicalObjectService(store, allocator, event_logger=None)

        bad_path = workspace / "proposals" / "knowledge" / "KB-bad.md"
        bad_path.mkdir()

        with caplog.at_level(
            "WARNING", logger="ai_context_builder.application.services.canonical_service"
        ):
            records = service._collect_kb_records()

        assert "Cannot read KB record" in caplog.text
        assert records == []
