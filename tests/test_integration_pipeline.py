"""End-to-end integration tests for the EPOS governance pipeline (B-14)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from ai_context_builder.application.services.canonical_service import (
    CanonicalObjectService,
)
from ai_context_builder.application.services.governance_health_service import (
    GovernanceHealthScoreService,
)
from ai_context_builder.application.services.prepublish_pipeline import (
    PrepublishPipeline,
)
from ai_context_builder.application.services.reference_integrity_service import (
    ReferenceIntegrityService,
)
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _write_record(path: Path, frontmatter: dict[str, Any], body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm_yaml = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
    path.write_text(f"---\n{fm_yaml}---\n\n{body}", encoding="utf-8")


class TestPostScanGovernancePipeline:
    """Run validation -> integrity -> canonical -> health in sequence."""

    def test_pipeline_reports_artifacts(self, tmp_path: Path) -> None:
        workspace = tmp_path / ".eunoia"
        workspace.mkdir(parents=True, exist_ok=True)
        for subdir in (
            "proposals/knowledge",
            "proposals/decisions",
            "proposals/registry",
            "proposals/references",
            "knowledge",
            "audit",
            "events",
        ):
            (workspace / subdir).mkdir(parents=True, exist_ok=True)

        # Two duplicate KB records (same concept, cross-project)
        _write_record(
            workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md",
            {
                "id": "KB-2026-07-15-001",
                "status": "PROPOSED",
                "trust_domain": "public",
                "kind": "concept",
                "name": "User Service",
                "confidence": "MEDIUM",
                "proposed_authority_tier": "tactical",
                "description": "Manages users.",
                "source": "project-a",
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
                "proposed_authority_tier": "tactical",
                "description": "User-facing service.",
                "source": "project-b",
            },
        )

        # A registry entry with full metadata.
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

        # A decision providing coverage for knowledge.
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

        # A broken pointer (project source root not set, treated as unresolved).
        _write_record(
            workspace / "proposals" / "references" / "PTR-2026-07-15-001.md",
            {
                "id": "PTR-2026-07-15-001",
                "status": "PROPOSED",
                "trust_domain": "public",
                "kind": "pointer",
                "path": "missing.py",
                "proposed_authority_tier": "tactical",
            },
        )

        alloc = PersistentIdentityAllocator(workspace)
        store = CoreRecordStore(workspace)
        output_dir = tmp_path / "ai-ready"
        output_dir.mkdir(parents=True, exist_ok=True)

        # 1. Pre-publish validation
        prepub = PrepublishPipeline(store)
        validation_report, validation_summary = prepub.validate(output_dir)
        assert validation_report.exists()

        # 2. Reference / pointer integrity audit
        integrity = ReferenceIntegrityService(store, alloc, project_root=tmp_path)
        integrity_report, integrity_result = integrity.scan(repair=False)
        assert integrity_report.exists()
        assert any(i.kind == "pointer" for i in integrity_result.issues)

        # 3. Cross-project canonicalization
        canonical = CanonicalObjectService(store, alloc)
        canonical_report, groups = canonical.canonicalize(output_dir)
        assert canonical_report.exists()
        assert len(groups) == 1
        assert len(groups[0].record_ids) == 2

        # 4. Governance health score
        health = GovernanceHealthScoreService(store, alloc)
        health_report, score = health.generate_report(output_dir)
        assert health_report.exists()
        assert 0 <= score.overall <= 100
        assert score.registry_completeness == 100

        # All expected artifacts are present.
        assert (output_dir / "VALIDATION_REPORT.md").exists()
        assert (workspace / "audit" / "REFERENCES.md").exists()
        assert (output_dir / "CANONICAL_OBJECTS.md").exists()
        assert (output_dir / "GOVERNANCE_HEALTH_SCORE.md").exists()
