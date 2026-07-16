"""Tests for the governance health score service (B-12)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from ai_context_builder.application.services.governance_health_service import (
    GovernanceHealthScoreService,
)
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _write_record(path: Path, frontmatter: dict[str, Any], body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm_yaml = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
    path.write_text(f"---\n{fm_yaml}---\n\n{body}", encoding="utf-8")


def test_health_score_computes_and_writes_report(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)
    for subdir in (
        "proposals/knowledge",
        "proposals/decisions",
        "proposals/registry",
        "knowledge",
        "reviews",
    ):
        (workspace / subdir).mkdir(parents=True, exist_ok=True)

    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md",
        {
            "id": "KB-2026-07-15-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "concept",
            "name": "User",
            "confidence": "MEDIUM",
            "proposed_authority_tier": "tactical",
        },
    )
    _write_record(
        workspace / "proposals" / "decisions" / "DL-2026-07-15-0001.md",
        {
            "id": "DL-2026-07-15-0001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "decision",
            "name": "Use Postgres",
            "confidence": "HIGH",
            "proposed_authority_tier": "tactical",
        },
    )
    _write_record(
        workspace / "proposals" / "registry" / "REG-SVC-user-service-001.md",
        {
            "id": "REG-SVC-user-service-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "service",
            "name": "User Service",
            "owner": "team-a",
            "lifecycle": "production",
            "tech_stack": "python,fastapi",
            "proposed_authority_tier": "tactical",
        },
    )

    alloc = PersistentIdentityAllocator(workspace)
    store = CoreRecordStore(workspace)
    svc = GovernanceHealthScoreService(store, alloc)
    report_path, score = svc.generate_report(tmp_path / "ai-ready")

    assert report_path.exists()
    assert report_path == tmp_path / "ai-ready" / "GOVERNANCE_HEALTH_SCORE.md"
    assert 0 <= score.overall <= 100
    assert score.registry_completeness == 100
    assert score.trust_authority_coverage == 100
    assert score.ratification_rate == 0
    assert score.duplicate_score == 100
