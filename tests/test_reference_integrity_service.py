"""Tests for the broken reference / pointer integrity scan (B-10)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from ai_context_builder.application.services.reference_integrity_service import (
    ReferenceIntegrityService,
)
from ai_context_builder.domain.eunoia_entities import EventType
from ai_context_builder.domain.events import EventLogger
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _write_record(path: Path, frontmatter: dict[str, Any], body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm_yaml = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
    path.write_text(f"---\n{fm_yaml}---\n\n{body}", encoding="utf-8")


def test_detects_broken_reference(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)
    for subdir in ("proposals", "proposals/knowledge", "knowledge", "audit"):
        (workspace / subdir).mkdir(parents=True, exist_ok=True)

    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md",
        {
            "id": "KB-2026-07-15-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "mission",
            "name": "Mission",
            "confidence": "HIGH",
            "evidence_ids": ["PTR-2026-07-16-999"],
        },
    )

    alloc = PersistentIdentityAllocator(workspace)
    store = CoreRecordStore(workspace)
    event_logger = EventLogger(
        log_path=workspace / "events" / "events.log",
        allocator=alloc,
    )
    svc = ReferenceIntegrityService(store, alloc, event_logger=event_logger)
    report_path, report = svc.scan()

    assert report_path.exists()
    assert report_path == workspace / "audit" / "REFERENCES.md"
    assert len(report.issues) == 1
    assert report.issues[0].kind == "reference"
    assert report.issues[0].target == "PTR-2026-07-16-999"
    assert report.broken

    events = [e for e in event_logger.events if e.event_type == EventType.REFERENCE_BROKEN]
    assert len(events) == 1
    assert events[0].severity.value == "ERROR"


def test_detects_broken_pointer_with_project_root(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)
    for subdir in ("proposals", "proposals/references", "audit"):
        (workspace / subdir).mkdir(parents=True, exist_ok=True)

    _write_record(
        workspace / "proposals" / "references" / "PTR-2026-07-16-001.md",
        {
            "id": "PTR-2026-07-16-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "path": "missing.txt",
            "kind": "pointer",
        },
    )

    alloc = PersistentIdentityAllocator(workspace)
    store = CoreRecordStore(workspace)
    event_logger = EventLogger(
        log_path=workspace / "events" / "events.log",
        allocator=alloc,
    )
    svc = ReferenceIntegrityService(
        store,
        alloc,
        event_logger=event_logger,
        project_root=tmp_path,
    )
    report_path, report = svc.scan()

    assert len(report.issues) == 1
    assert report.issues[0].kind == "pointer"
    assert "missing.txt" in report.issues[0].target

    events = [e for e in event_logger.events if e.event_type == EventType.POINTER_BROKEN]
    assert len(events) == 1


def test_repair_creates_kb_proposal(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)
    for subdir in ("proposals", "proposals/knowledge", "audit"):
        (workspace / subdir).mkdir(parents=True, exist_ok=True)

    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md",
        {
            "id": "KB-2026-07-15-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "mission",
            "name": "Mission",
            "confidence": "HIGH",
            "evidence_ids": ["PTR-2026-07-16-999"],
        },
    )

    alloc = PersistentIdentityAllocator(workspace)
    store = CoreRecordStore(workspace)
    svc = ReferenceIntegrityService(store, alloc)
    _, report = svc.scan(repair=True)

    assert len(report.repair_ids) == 1
    assert len(list((workspace / "proposals" / "knowledge").glob("KB-*.md"))) == 2
