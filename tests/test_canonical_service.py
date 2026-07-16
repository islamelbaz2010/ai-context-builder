"""Tests for cross-project duplicate detection and canonical objects (B-11)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from ai_context_builder.application.services.canonical_service import (
    CanonicalObjectService,
)
from ai_context_builder.domain.events import EventLogger
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _write_record(path: Path, frontmatter: dict[str, Any], body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm_yaml = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
    path.write_text(f"---\n{fm_yaml}---\n\n{body}", encoding="utf-8")


def test_detects_duplicates_and_marks_canonical(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)
    for subdir in ("proposals/knowledge", "knowledge"):
        (workspace / subdir).mkdir(parents=True, exist_ok=True)

    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md",
        {
            "id": "KB-2026-07-15-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "concept",
            "name": "User Service",
            "confidence": "MEDIUM",
            "description": "Manages users.",
            "source": "project-a/README.md",
        },
    )
    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-002.md",
        {
            "id": "KB-2026-07-15-002",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "concept",
            "name": "user service",
            "aliases": ["User Service"],
            "confidence": "HIGH",
            "description": "User-facing service.",
            "source": "project-b/README.md",
        },
    )

    alloc = PersistentIdentityAllocator(workspace)
    store = CoreRecordStore(workspace)
    event_logger = EventLogger(
        log_path=workspace / "events" / "events.log",
        allocator=alloc,
    )
    svc = CanonicalObjectService(store, alloc, event_logger=event_logger)
    report_path, groups = svc.canonicalize(tmp_path / "ai-ready")

    assert report_path.exists()
    assert report_path == tmp_path / "ai-ready" / "CANONICAL_OBJECTS.md"
    assert len(groups) == 1

    group = groups[0]
    assert sorted(group.record_ids) == ["KB-2026-07-15-001", "KB-2026-07-15-002"]

    # Check duplicate record is marked.
    dup_path = workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md"
    assert group.canonical_id in dup_path.read_text(encoding="utf-8")

    assert len([e for e in event_logger.events if e.event_type == "record_created"]) >= 1
    assert any(e.event_type == "record_updated" for e in event_logger.events)


def test_no_duplicates_empty_report(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)
    (workspace / "proposals" / "knowledge").mkdir(parents=True, exist_ok=True)

    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md",
        {
            "id": "KB-2026-07-15-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "concept",
            "name": "Unique Term",
            "confidence": "HIGH",
        },
    )

    alloc = PersistentIdentityAllocator(workspace)
    store = CoreRecordStore(workspace)
    svc = CanonicalObjectService(store, alloc)
    report_path, groups = svc.canonicalize(tmp_path / "ai-ready")

    assert len(groups) == 0
    assert "No duplicate objects detected" in report_path.read_text(encoding="utf-8")
