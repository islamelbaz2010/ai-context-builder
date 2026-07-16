"""Tests for the evidence bridge (B-05)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from ai_context_builder.application.services.decision_log_service import DecisionLogService
from ai_context_builder.application.services.evidence_bridge import (
    EvidenceBridge,
    EvidenceBridgeResult,
)
from ai_context_builder.application.services.knowledge_base_service import (
    KnowledgeBaseService,
)
from ai_context_builder.application.services.project_proposal_bridge import (
    ProjectProposalBridge,
)
from ai_context_builder.config.settings import Settings
from ai_context_builder.domain.entities import (
    ConfidenceLevel,
    DecisionRecord,
    DomainConcept,
    Evidence,
    KnowledgeContext,
    Project,
)
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.domain.references import Pointer
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _parse_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if len(parts) >= 3:
        return yaml.safe_load(parts[1]) or {}
    return {}


@pytest.fixture()
def evidence_setup(tmp_path: Path) -> tuple[Settings, EvidenceBridge, Path]:
    eunoia_root = tmp_path / ".eunoia"
    eunoia_root.mkdir(parents=True, exist_ok=True)
    settings = Settings()
    settings.workspace.trust_domain = "internal"
    store = CoreRecordStore(eunoia_root)
    allocator = PersistentIdentityAllocator(eunoia_root)
    return settings, EvidenceBridge(store, allocator, settings), eunoia_root


class TestEvidenceBridge:
    def test_emit_creates_pointer_records_from_pointers(
        self,
        evidence_setup: tuple[Settings, EvidenceBridge, Path],
        tmp_path: Path,
    ) -> None:
        _, bridge, eunoia_root = evidence_setup

        project = Project(name="demo", root_path=tmp_path / "demo")
        project.root_path.mkdir(parents=True, exist_ok=True)
        project.knowledge_context.pointers = [
            Pointer(id="", path="docs/mission.md"),
            Pointer(id="", path="docs/architecture.md"),
        ]

        result = bridge.emit(project)

        assert len(result.pointer_ids) == 2
        assert len(result.errors) == 0
        assert set(result.path_to_pointer_id.keys()) == {
            "docs/mission.md",
            "docs/architecture.md",
        }

        for ptr_id in result.pointer_ids:
            assert ptr_id.startswith("PTR-")
            ptr_path = eunoia_root / "proposals" / "references" / f"{ptr_id}.md"
            assert ptr_path.exists()
            fm = _parse_frontmatter(ptr_path)
            assert fm["status"] == "PROPOSED"
            assert fm["trust_domain"] == "internal"
            assert fm["kind"] == "pointer"
            assert fm["path"] in {"docs/mission.md", "docs/architecture.md"}

    def test_emit_creates_pointer_records_from_evidences(
        self,
        evidence_setup: tuple[Settings, EvidenceBridge, Path],
        tmp_path: Path,
    ) -> None:
        _, bridge, eunoia_root = evidence_setup

        project = Project(name="demo", root_path=tmp_path / "demo")
        project.root_path.mkdir(parents=True, exist_ok=True)
        project.knowledge_context.evidences = [
            Evidence(
                statement="mission",
                source_path="docs/mission.md",
                confidence=ConfidenceLevel.HIGH,
                category="mission",
            ),
            Evidence(
                statement="vision",
                source_path="docs/vision.md",
                confidence=ConfidenceLevel.HIGH,
                category="vision",
            ),
            Evidence(
                statement="mission again",
                source_path="docs/mission.md",
                confidence=ConfidenceLevel.HIGH,
                category="mission",
            ),
        ]

        result = bridge.emit(project)

        assert len(result.pointer_ids) == 2
        assert len(result.errors) == 0
        for ptr_id in result.pointer_ids:
            ptr_path = eunoia_root / "proposals" / "references" / f"{ptr_id}.md"
            assert ptr_path.exists()

    def test_emit_updates_pointer_and_evidence_ids(
        self,
        evidence_setup: tuple[Settings, EvidenceBridge, Path],
        tmp_path: Path,
    ) -> None:
        _, bridge, _ = evidence_setup

        project = Project(name="demo", root_path=tmp_path / "demo")
        project.root_path.mkdir(parents=True, exist_ok=True)
        project.knowledge_context.pointers = [Pointer(id="OLD-1", path="docs/a.md")]
        project.knowledge_context.evidences = [
            Evidence(
                statement="x",
                source_path="docs/a.md",
                confidence=ConfidenceLevel.HIGH,
                pointer_id="OLD-1",
            )
        ]

        result = bridge.emit(project)

        assert len(result.pointer_ids) == 1
        new_id = result.pointer_ids[0]
        assert project.knowledge_context.pointers[0].id == new_id
        assert project.knowledge_context.evidences[0].pointer_id == new_id

    def test_emit_returns_empty_when_no_evidence(
        self,
        evidence_setup: tuple[Settings, EvidenceBridge, Path],
        tmp_path: Path,
    ) -> None:
        _, bridge, _ = evidence_setup
        project = Project(name="demo", root_path=tmp_path / "demo")
        project.root_path.mkdir(parents=True, exist_ok=True)

        result = bridge.emit(project)

        assert result == EvidenceBridgeResult()


class TestEvidenceBridgeIntegration:
    def test_project_proposal_bridge_passes_evidence_ids(
        self,
        tmp_path: Path,
    ) -> None:
        eunoia_root = tmp_path / ".eunoia"
        eunoia_root.mkdir(parents=True, exist_ok=True)
        settings = Settings()
        settings.workspace.trust_domain = "internal"
        store = CoreRecordStore(eunoia_root)
        allocator = PersistentIdentityAllocator(eunoia_root)

        kb_service = KnowledgeBaseService(store, allocator)
        dl_service = DecisionLogService(store, allocator)
        evidence_bridge = EvidenceBridge(store, allocator, settings)
        bridge = ProjectProposalBridge(
            settings=settings,
            kb_service=kb_service,
            dl_service=dl_service,
            evidence_bridge=evidence_bridge,
        )

        project = Project(name="demo", root_path=tmp_path / "demo")
        project.root_path.mkdir(parents=True, exist_ok=True)
        project.knowledge_context = KnowledgeContext(
            mission="Build the best context engine.",
            confidence=ConfidenceLevel.HIGH,
            evidences=[
                Evidence(
                    statement="mission source",
                    source_path="README.md",
                    confidence=ConfidenceLevel.HIGH,
                    category="mission",
                )
            ],
            pointers=[Pointer(id="PTR-OLD-001", path="README.md")],
            mission_sources=["README.md"],
            domain_concepts=[
                DomainConcept(
                    name="ContextBundle",
                    kind="concept",
                    description="A package.",
                    confidence=ConfidenceLevel.HIGH,
                    source="ARCHITECTURE.md",
                )
            ],
            decisions=[
                DecisionRecord(
                    title="Use EPOS",
                    decision="Adopt EPOS governance model",
                    source="ADR-001.md",
                    confidence=ConfidenceLevel.HIGH,
                )
            ],
        )
        # Create source files so the KB proposal can be created without errors
        # (the body is taken from the knowledge context; source files are only
        # used for pointer records).
        (tmp_path / "demo" / "README.md").write_text("# Demo\n", encoding="utf-8")

        result = bridge.ingest(project)

        assert not result.errors, result.errors
        assert len(result.pointer_ids) == 3  # README.md, ARCHITECTURE.md, ADR-001.md

        concept_ptr_ids: list[str] = []
        for kid in result.knowledge_ids:
            path = store.find_by_id(kid)
            assert path is not None
            fm = _parse_frontmatter(path)
            if fm.get("kind") == "mission":
                assert "evidence_ids" in fm
                assert isinstance(fm["evidence_ids"], list)
            if fm.get("kind") == "concept" and fm.get("name") == "ContextBundle":
                assert "evidence_ids" in fm
                assert isinstance(fm["evidence_ids"], list)
                concept_ptr_ids = fm["evidence_ids"]

        assert concept_ptr_ids
        concept_ptr_path = store.find_by_id(concept_ptr_ids[0])
        assert concept_ptr_path is not None
        assert _parse_frontmatter(concept_ptr_path)["path"] == "ARCHITECTURE.md"

        decision_ptr_ids: list[str] = []
        for did in result.decision_ids:
            path = store.find_by_id(did)
            assert path is not None
            fm = _parse_frontmatter(path)
            assert "evidence_ids" in fm
            assert isinstance(fm["evidence_ids"], list)
            decision_ptr_ids = fm["evidence_ids"]

        assert decision_ptr_ids
        decision_ptr_path = store.find_by_id(decision_ptr_ids[0])
        assert decision_ptr_path is not None
        assert _parse_frontmatter(decision_ptr_path)["path"] == "ADR-001.md"
