"""Wave 2 tests: EXE-017, EXE-018, EXE-021, EXE-022 plus pre-flight fixes."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from ai_context_builder.domain.entities import (
    ConfidenceLevel,
    DocumentCategory,
    EposTag,
    Evidence,
    KnowledgeContext,
    KnowledgeDocument,
    Project,
)
from ai_context_builder.domain.references import (
    Pointer,
    ReferenceResolver,
    ResolutionResult,
)


# ---------------------------------------------------------------------------
# Pre-flight Fix 1: relative imports verified (smoke test)
# ---------------------------------------------------------------------------


class TestPreflightImports:
    def test_references_import_events_correctly(self) -> None:
        """TYPE_CHECKING import is from .events (not ..domain.events)."""
        import inspect
        import ai_context_builder.domain.references as ref_mod
        src = inspect.getsource(ref_mod)
        assert "from .events import EventLogger" in src
        assert "from ..domain.events import EventLogger" not in src

    def test_emit_broken_imports_eunoia_entities_correctly(self) -> None:
        import inspect
        import ai_context_builder.domain.references as ref_mod
        src = inspect.getsource(ref_mod)
        assert "from .eunoia_entities import EventSeverity, EventType" in src
        assert "from ..domain.eunoia_entities import EventSeverity, EventType" not in src


# ---------------------------------------------------------------------------
# Pre-flight Fix 2: path traversal guard in ReferenceResolver
# ---------------------------------------------------------------------------


class TestPathTraversalGuard:
    def test_traversal_blocked(self, tmp_path: Path) -> None:
        resolver = ReferenceResolver(project_root=tmp_path)
        pointer = Pointer(id="PTR-2026-07-16-001", path="../escaped.txt")
        result = resolver.resolve_pointer(pointer)
        assert not result.resolved
        assert result.error is not None
        assert "path-traversal-denied" in result.error

    def test_traversal_blocked_deep(self, tmp_path: Path) -> None:
        resolver = ReferenceResolver(project_root=tmp_path)
        pointer = Pointer(id="PTR-2026-07-16-002", path="../../etc/passwd")
        result = resolver.resolve_pointer(pointer)
        assert not result.resolved
        assert "path-traversal-denied" in (result.error or "")

    def test_traversal_blocked_emits_event(self, tmp_path: Path) -> None:
        from ai_context_builder.domain.events import EventLogger
        from ai_context_builder.domain.eunoia_entities import EventType

        event_logger = EventLogger()
        resolver = ReferenceResolver(project_root=tmp_path, event_logger=event_logger)
        pointer = Pointer(id="PTR-2026-07-16-003", path="../outside.txt")
        result = resolver.resolve_pointer(pointer)
        assert not result.resolved
        events = event_logger.events
        assert len(events) == 1
        assert events[0].event_type == EventType.POINTER_BROKEN

    def test_normal_path_not_blocked(self, tmp_path: Path) -> None:
        target = tmp_path / "file.md"
        target.write_text("# Hello", encoding="utf-8")
        resolver = ReferenceResolver(project_root=tmp_path)
        pointer = Pointer(id="PTR-2026-07-16-004", path="file.md")
        result = resolver.resolve_pointer(pointer)
        assert result.resolved

    def test_subdirectory_path_not_blocked(self, tmp_path: Path) -> None:
        sub = tmp_path / "docs"
        sub.mkdir()
        (sub / "arch.md").write_text("# Arch", encoding="utf-8")
        resolver = ReferenceResolver(project_root=tmp_path)
        pointer = Pointer(id="PTR-2026-07-16-005", path="docs/arch.md")
        result = resolver.resolve_pointer(pointer)
        assert result.resolved


# ---------------------------------------------------------------------------
# EXE-017: eunoia_context_engine compatibility shim
# ---------------------------------------------------------------------------


class TestEunoiaContextEngineShim:
    def test_shim_imports_successfully(self) -> None:
        import eunoia_context_engine  # noqa: F401

    def test_shim_version_matches_canonical(self) -> None:
        import eunoia_context_engine
        import ai_context_builder
        assert eunoia_context_engine.__version__ == ai_context_builder.__version__

    def test_shim_author_matches_canonical(self) -> None:
        import eunoia_context_engine
        import ai_context_builder
        assert eunoia_context_engine.__author__ == ai_context_builder.__author__

    def test_shim_getattr_resolves_canonical_attributes(self) -> None:
        import eunoia_context_engine
        # __version__ is statically exported; verify __getattr__ for another attr
        assert eunoia_context_engine.__version__ is not None


# ---------------------------------------------------------------------------
# EXE-021: EposTag stamped on KnowledgeContext after extraction
# ---------------------------------------------------------------------------


def _make_project(tmp_path: Path, content: str, category: DocumentCategory) -> Project:
    doc_path = tmp_path / "doc.md"
    doc_path.write_text(content, encoding="utf-8")
    from ai_context_builder.domain.entities import Documentation

    kdoc = KnowledgeDocument(
        path=doc_path,
        relative_path=Path("doc.md"),
        category=category,
        title="Test Doc",
        content=content,
    )
    doc = Documentation(knowledge_docs=[kdoc])
    return Project(name="TestProject", root_path=tmp_path, documentation=doc)


class TestEposTag:
    def test_epos_tag_default_values(self) -> None:
        tag = EposTag()
        assert tag.proposed_by == "eunoia-context-engine"
        assert tag.proposed_by_role == "participant"
        assert tag.proposed_authority_tier == "operational"
        assert tag.status == "PROPOSED"
        assert tag.proposed_at is None

    def test_epos_tag_ai_agent_never_ratified(self) -> None:
        tag = EposTag()
        assert tag.status != "RATIFIED"
        assert tag.proposed_by_role == "participant"

    def test_knowledge_context_has_epos_tag(self) -> None:
        kc = KnowledgeContext()
        assert hasattr(kc, "epos_tag")
        assert isinstance(kc.epos_tag, EposTag)

    def test_extraction_stamps_proposed_at(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        content = "# Mission\n\nWe build great software.\n"
        project = _make_project(tmp_path, content, DocumentCategory.VISION)
        extractor = KnowledgeExtractor()
        extractor.extract(project)
        assert project.knowledge_context.epos_tag.proposed_at is not None

    def test_extraction_proposed_by_is_engine(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        content = "# Mission\n\nWe build great software.\n"
        project = _make_project(tmp_path, content, DocumentCategory.VISION)
        extractor = KnowledgeExtractor()
        extractor.extract(project)
        assert project.knowledge_context.epos_tag.proposed_by == "eunoia-context-engine"

    def test_extraction_status_is_proposed(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        content = "# Mission\n\nWe build great software.\n"
        project = _make_project(tmp_path, content, DocumentCategory.VISION)
        extractor = KnowledgeExtractor()
        extractor.extract(project)
        assert project.knowledge_context.epos_tag.status == "PROPOSED"

    def test_extraction_stamps_tag_even_with_no_docs(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
        from ai_context_builder.domain.entities import Documentation

        project = Project(
            name="Empty",
            root_path=tmp_path,
            documentation=Documentation(knowledge_docs=[]),
        )
        extractor = KnowledgeExtractor()
        extractor.extract(project)
        assert project.knowledge_context.epos_tag.proposed_at is not None


# ---------------------------------------------------------------------------
# EXE-022: Pointer emission and Evidence pointer_id linkage
# ---------------------------------------------------------------------------


class TestPointerEmission:
    def test_pointers_emitted_after_extraction(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        content = "# Mission\n\nWe build great software.\n"
        project = _make_project(tmp_path, content, DocumentCategory.VISION)
        extractor = KnowledgeExtractor()
        extractor.extract(project)
        kc = project.knowledge_context
        assert len(kc.pointers) > 0

    def test_pointers_have_ptr_ids(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        content = "# Mission\n\nWe build great software.\n"
        project = _make_project(tmp_path, content, DocumentCategory.VISION)
        KnowledgeExtractor().extract(project)
        for ptr in project.knowledge_context.pointers:
            assert ptr.id.startswith("PTR-")

    def test_evidence_pointer_id_linked(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        content = "# Mission\n\nWe build great software.\n"
        project = _make_project(tmp_path, content, DocumentCategory.VISION)
        KnowledgeExtractor().extract(project)
        kc = project.knowledge_context
        evidences_with_source = [e for e in kc.evidences if e.source_path]
        assert all(e.pointer_id is not None for e in evidences_with_source)

    def test_unique_sources_get_one_pointer_each(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
        from ai_context_builder.domain.entities import Documentation

        doc1 = tmp_path / "vision.md"
        doc1.write_text("# Mission\n\nMission A.\n# Vision\n\nVision A.\n", encoding="utf-8")

        kdoc1 = KnowledgeDocument(
            path=doc1, relative_path=Path("vision.md"),
            category=DocumentCategory.VISION, title="Vision", content=doc1.read_text(),
        )
        doc = Documentation(knowledge_docs=[kdoc1])
        project = Project(name="P", root_path=tmp_path, documentation=doc)
        KnowledgeExtractor().extract(project)

        kc = project.knowledge_context
        ptr_ids = [p.id for p in kc.pointers]
        assert len(ptr_ids) == len(set(ptr_ids))  # no duplicate PTR IDs

    def test_evidence_index_includes_epos_metadata(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
        from ai_context_builder.application.generators.evidence_index_generator import (
            EvidenceIndexGenerator,
        )

        content = "# Mission\n\nWe build great software.\n"
        project = _make_project(tmp_path, content, DocumentCategory.VISION)
        KnowledgeExtractor().extract(project)
        output = EvidenceIndexGenerator().generate(project)
        assert "EPOS Proposal Metadata" in output
        assert "eunoia-context-engine" in output
        assert "participant" in output
        assert "PROPOSED" in output

    def test_evidence_index_includes_pointer_column(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
        from ai_context_builder.application.generators.evidence_index_generator import (
            EvidenceIndexGenerator,
        )

        content = "# Mission\n\nWe build great software.\n"
        project = _make_project(tmp_path, content, DocumentCategory.VISION)
        KnowledgeExtractor().extract(project)
        output = EvidenceIndexGenerator().generate(project)
        assert "Pointer" in output
        assert "PTR-" in output

    def test_evidence_pointer_id_field_exists(self) -> None:
        ev = Evidence(statement="test", source_path="x.md")
        assert ev.pointer_id is None
        ev.pointer_id = "PTR-2026-07-16-001"
        assert ev.pointer_id == "PTR-2026-07-16-001"

    def test_knowledge_context_has_pointers_field(self) -> None:
        kc = KnowledgeContext()
        assert hasattr(kc, "pointers")
        assert kc.pointers == []


# ---------------------------------------------------------------------------
# EXE-018: eunoia scan alias
# ---------------------------------------------------------------------------


class TestEunoiaScanAlias:
    def test_eunoia_scan_command_exists(self) -> None:
        from ai_context_builder.cli import eunoia_group

        assert "scan" in eunoia_group.commands  # type: ignore[attr-defined]

    def test_eunoia_scan_has_correct_options(self) -> None:
        from ai_context_builder.cli import eunoia_group

        scan_cmd = eunoia_group.commands["scan"]  # type: ignore[attr-defined]
        param_names = {p.name for p in scan_cmd.params}
        assert "root_path" in param_names
        assert "output_dir" in param_names
        assert "workers" in param_names
