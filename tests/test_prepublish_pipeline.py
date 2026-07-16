"""Tests for the pre-publish validation pipeline (B-09 / EXE-034)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from ai_context_builder.application.services.prepublish_pipeline import PrepublishPipeline
from ai_context_builder.domain.eunoia_entities import EventType
from ai_context_builder.domain.events import EventLogger
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _write_record(path: Path, frontmatter: dict[str, Any], body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm_yaml = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
    path.write_text(f"---\n{fm_yaml}---\n\n{body}", encoding="utf-8")


@pytest.fixture()
def pipeline(tmp_path: Path) -> tuple[CoreRecordStore, Path, PrepublishPipeline]:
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
    output_dir = tmp_path / "ai-ready"
    output_dir.mkdir(parents=True, exist_ok=True)
    return (
        store,
        output_dir,
        PrepublishPipeline(
            store,
            event_logger=event_logger,
            session_domain="public",
        ),
    )


class TestPrepublishPipeline:
    def test_valid_records_pass(
        self,
        pipeline: tuple[CoreRecordStore, Path, PrepublishPipeline],
        tmp_path: Path,
    ) -> None:
        store, output_dir, pl = pipeline
        _write_record(
            store.root / "proposals" / "knowledge" / "KB-2026-07-16-001.md",
            {
                "id": "KB-2026-07-16-001",
                "status": "PROPOSED",
                "trust_domain": "public",
                "kind": "mission",
                "name": "Mission",
                "confidence": "HIGH",
                "evidence_ids": [],
            },
        )

        report_path, summary = pl.validate(output_dir)

        assert summary.valid
        assert report_path.exists()
        assert "PASS" in report_path.read_text(encoding="utf-8")
        assert pl._event_logger is not None
        events = [e for e in pl._event_logger.events if e.event_type == EventType.VALIDATION_PASSED]
        assert len(events) == 1

    def test_broken_reference_fails(
        self,
        pipeline: tuple[CoreRecordStore, Path, PrepublishPipeline],
        tmp_path: Path,
    ) -> None:
        store, output_dir, pl = pipeline
        _write_record(
            store.root / "proposals" / "knowledge" / "KB-2026-07-16-001.md",
            {
                "id": "KB-2026-07-16-001",
                "status": "PROPOSED",
                "trust_domain": "public",
                "kind": "mission",
                "name": "Mission",
                "confidence": "HIGH",
                "evidence_ids": ["PTR-2026-07-16-999"],
            },
        )

        report_path, summary = pl.validate(output_dir)

        assert not summary.valid
        assert "broken-reference" in "\n".join(summary.errors)
        assert "FAIL" in report_path.read_text(encoding="utf-8")
        assert pl._event_logger is not None
        events = [e for e in pl._event_logger.events if e.event_type == EventType.VALIDATION_FAILED]
        assert len(events) == 1

    def test_cross_reference_valid(
        self,
        pipeline: tuple[CoreRecordStore, Path, PrepublishPipeline],
        tmp_path: Path,
    ) -> None:
        store, output_dir, pl = pipeline
        _write_record(
            store.root / "proposals" / "knowledge" / "KB-2026-07-16-001.md",
            {
                "id": "KB-2026-07-16-001",
                "status": "PROPOSED",
                "trust_domain": "public",
                "kind": "mission",
                "name": "Mission",
                "confidence": "HIGH",
                "evidence_ids": ["PTR-2026-07-16-001"],
            },
        )
        _write_record(
            store.root / "proposals" / "references" / "PTR-2026-07-16-001.md",
            {
                "id": "PTR-2026-07-16-001",
                "status": "PROPOSED",
                "trust_domain": "public",
                "path": "https://example.com/doc",
                "kind": "pointer",
            },
        )

        _, summary = pl.validate(output_dir)

        assert summary.valid
