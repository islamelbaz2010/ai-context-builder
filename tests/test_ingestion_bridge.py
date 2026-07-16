"""Tests for the project-level proposal ingestion bridge (B-02)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from ai_context_builder.application.services.decision_log_service import DecisionLogService
from ai_context_builder.application.services.knowledge_base_service import KnowledgeBaseService
from ai_context_builder.application.services.project_proposal_bridge import (
    ProjectProposalBridge,
)
from ai_context_builder.application.services.registry_service import RegistryService
from ai_context_builder.config.settings import Settings
from ai_context_builder.domain.entities import (
    ConfidenceLevel,
    DecisionRecord,
    DomainConcept,
    EposTag,
    KnowledgeContext,
    Project,
)
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _build_project(tmp_path: Path) -> Project:
    """Build a minimal project with populated knowledge context."""
    project = Project(
        name="demo-project",
        root_path=tmp_path / "demo-project",
    )
    project.root_path.mkdir(parents=True, exist_ok=True)
    project.knowledge_context = KnowledgeContext(
        mission="Build the best context engine.",
        vision="AI-ready context for every codebase.",
        business_overview="Context engine hardening backlog.",
        architecture_overview="Modular pipeline of scanners and services.",
        current_status="Phase 1 in progress.",
        next_priorities=["Complete B-02", "Wire CLI"],
        known_risks=["Scope creep"],
        open_questions=["How to validate relationships?"],
        mission_sources=[str(project.root_path / "README.md")],
        vision_sources=[str(project.root_path / "VISION.md")],
        confidence=ConfidenceLevel.HIGH,
        epos_tag=EposTag(proposed_at="2026-07-16T12:00:00Z"),
        domain_concepts=[
            DomainConcept(
                name="ContextBundle",
                kind="concept",
                description="A bounded, task-scoped knowledge package.",
                confidence=ConfidenceLevel.HIGH,
                source=str(project.root_path / "ARCHITECTURE.md"),
                aliases=["bundle", "context package"],
            ),
        ],
        decisions=[
            DecisionRecord(
                title="Use EPOS",
                decision="Adopt EPOS governance model",
                reason="Need immutable, trust-aware records.",
                tradeoffs="Adds schema complexity.",
                alternatives=["Plain markdown"],
                status="decided",
                source=str(project.root_path / "ADR-001.md"),
            ),
        ],
    )
    return project


@pytest.fixture()
def proposal_fixtures(tmp_path: Path) -> tuple[Settings, ProjectProposalBridge, Project]:
    """Instantiate services, bridge, and a sample project."""
    eunoia_root = tmp_path / ".eunoia"
    eunoia_root.mkdir(parents=True, exist_ok=True)

    store = CoreRecordStore(eunoia_root)
    allocator = PersistentIdentityAllocator(eunoia_root)

    settings = Settings()
    settings.workspace.trust_domain = "internal"

    kb_service = KnowledgeBaseService(store, allocator)
    dl_service = DecisionLogService(store, allocator)
    registry_service = RegistryService(store, allocator)

    bridge = ProjectProposalBridge(
        settings=settings,
        kb_service=kb_service,
        dl_service=dl_service,
        registry_service=registry_service,
    )

    project = _build_project(tmp_path)
    return settings, bridge, project


def _parse_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if len(parts) >= 3:
        return yaml.safe_load(parts[1]) or {}
    return {}


class TestProjectProposalBridge:
    def test_ingest_creates_knowledge_proposals(
        self,
        proposal_fixtures: tuple[Settings, ProjectProposalBridge, Project],
        tmp_path: Path,
    ) -> None:
        _, bridge, project = proposal_fixtures
        eunoia_root = tmp_path / ".eunoia"

        result = bridge.ingest(project, registry_short_name="DEMO", registry_metadata={})

        assert not result.errors, result.errors
        assert len(result.knowledge_ids) > 0
        kb_dir = eunoia_root / "proposals" / "knowledge"
        assert len(list(kb_dir.glob("*.md"))) == len(result.knowledge_ids)

        kinds = set()
        for kid in result.knowledge_ids:
            assert kid.startswith("KB-")
            path = store_path(eunoia_root, kid)
            fm = _parse_frontmatter(path)
            kinds.add(fm.get("kind"))
            assert fm.get("trust_domain") == "internal"
            assert fm.get("status") == "PROPOSED"

        assert "mission" in kinds
        assert "vision" in kinds
        assert "business" in kinds
        assert "architecture" in kinds
        assert "status" in kinds
        assert "priority" in kinds
        assert "risk" in kinds
        assert "question" in kinds
        assert "concept" in kinds

    def test_ingest_creates_decision_proposals(
        self,
        proposal_fixtures: tuple[Settings, ProjectProposalBridge, Project],
        tmp_path: Path,
    ) -> None:
        _, bridge, project = proposal_fixtures
        eunoia_root = tmp_path / ".eunoia"

        result = bridge.ingest(project, registry_short_name="DEMO", registry_metadata={})

        assert len(result.decision_ids) == 1
        dl_dir = eunoia_root / "proposals" / "decisions"
        assert len(list(dl_dir.glob("*.md"))) == 1

        dl_id = result.decision_ids[0]
        assert dl_id.startswith("DL-")
        path = store_path(eunoia_root, dl_id)
        fm = _parse_frontmatter(path)
        assert fm["title"] == "Use EPOS"
        assert fm["trust_domain"] == "internal"
        assert fm["status"] == "PROPOSED"
        body = path.read_text(encoding="utf-8").split("---\n", 2)[-1]
        assert "EPOS governance model" in body

    def test_ingest_creates_registry_proposal(
        self,
        proposal_fixtures: tuple[Settings, ProjectProposalBridge, Project],
        tmp_path: Path,
    ) -> None:
        _, bridge, project = proposal_fixtures
        eunoia_root = tmp_path / ".eunoia"

        metadata = {"owner": "ai-team"}
        result = bridge.ingest(project, registry_short_name="DEMO", registry_metadata=metadata)

        assert result.registry_id is not None
        assert result.registry_id.startswith("REG-")
        assert project.registry_id == result.registry_id

        reg_dir = eunoia_root / "proposals" / "registry"
        paths = list(reg_dir.glob("*.md"))
        assert len(paths) == 1
        fm = _parse_frontmatter(paths[0])
        assert fm["entity_type"] == "Repository"
        assert fm["trust_domain"] == "internal"
        assert fm["metadata"]["owner"] == "ai-team"

    def test_ingest_skips_registry_without_short_name(
        self,
        proposal_fixtures: tuple[Settings, ProjectProposalBridge, Project],
    ) -> None:
        _, bridge, project = proposal_fixtures
        result = bridge.ingest(project)

        assert result.registry_id is None
        assert project.registry_id is None

    def test_ingest_handles_empty_knowledge_gracefully(self, tmp_path: Path) -> None:
        eunoia_root = tmp_path / ".eunoia"
        eunoia_root.mkdir(parents=True, exist_ok=True)
        store = CoreRecordStore(eunoia_root)
        allocator = PersistentIdentityAllocator(eunoia_root)

        settings = Settings()
        kb_service = KnowledgeBaseService(store, allocator)
        dl_service = DecisionLogService(store, allocator)

        bridge = ProjectProposalBridge(
            settings=settings,
            kb_service=kb_service,
            dl_service=dl_service,
        )

        project = Project(name="empty", root_path=tmp_path / "empty")
        project.root_path.mkdir(parents=True, exist_ok=True)

        result = bridge.ingest(project)

        assert result.knowledge_ids == []
        assert result.decision_ids == []
        assert result.registry_id is None
        assert result.errors == []


def store_path(eunoia_root: Path, record_id: str) -> Path:
    """Find a proposal file by ID, regardless of record type."""
    prefix = record_id.split("-")[0]
    mapping = {
        "KB": "knowledge",
        "DL": "decisions",
        "REG": "registry",
    }
    subdir = mapping.get(prefix, "")
    return eunoia_root / "proposals" / subdir / f"{record_id}.md"
