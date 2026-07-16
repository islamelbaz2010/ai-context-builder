"""Tests for the cross-project relationship bridge (B-04)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from ai_context_builder.application.services.cross_project_relationship_bridge import (
    CrossProjectRelationshipBridge,
)
from ai_context_builder.application.services.registry_service import RegistryService
from ai_context_builder.config.settings import Settings
from ai_context_builder.domain.entities import (
    Dependency,
    DependencySet,
    Framework,
    GitInfo,
    Language,
    PackageManager,
    Project,
    TechStack,
)
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _parse_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if len(parts) >= 3:
        return yaml.safe_load(parts[1]) or {}
    return {}


def _make_project(
    tmp_path: Path,
    name: str,
    registry_id: str,
    languages: list[Language] | None = None,
    frameworks: list[Framework] | None = None,
    databases: list[str] | None = None,
    dependencies: list[str] | None = None,
) -> Project:
    proj = Project(
        name=name,
        root_path=tmp_path / name,
    )
    proj.root_path.mkdir(parents=True, exist_ok=True)
    proj.registry_id = registry_id
    proj.git_info = GitInfo(is_git_repo=False)
    proj.tech_stack = TechStack(
        primary_language=languages[0] if languages else None,
        languages=languages or [],
        frameworks=frameworks or [],
        databases=databases or [],
    )
    if dependencies:
        proj.dependency_sets = [
            DependencySet(
                source_file="requirements.txt",
                package_manager=PackageManager.PIP,
                production=[Dependency(name=dep, version="1.0") for dep in dependencies],
            )
        ]
    return proj


@pytest.fixture()
def relationship_setup(tmp_path: Path) -> tuple[Settings, RegistryService, Path]:
    eunoia_root = tmp_path / ".eunoia"
    eunoia_root.mkdir(parents=True, exist_ok=True)
    settings = Settings()
    settings.workspace.trust_domain = "internal"
    store = CoreRecordStore(eunoia_root)
    allocator = PersistentIdentityAllocator(eunoia_root)
    return settings, RegistryService(store, allocator), eunoia_root


class TestCrossProjectRelationshipBridge:
    def test_emits_depends_on_relationship(
        self,
        relationship_setup: tuple[Settings, RegistryService, Path],
        tmp_path: Path,
    ) -> None:
        settings, registry_service, eunoia_root = relationship_setup

        proj_a = _make_project(
            tmp_path,
            "service-a",
            "REG-REPO-SERVICE-A-001",
            languages=[Language.PYTHON],
            dependencies=["service-b"],
        )
        proj_b = _make_project(
            tmp_path,
            "service-b",
            "REG-REPO-SERVICE-B-001",
            languages=[Language.JAVASCRIPT],
        )

        bridge = CrossProjectRelationshipBridge(registry_service, settings)
        result = bridge.emit([proj_a, proj_b])

        assert len(result.relationship_ids) == 1
        assert len(result.errors) == 0

        rel_path = eunoia_root / "proposals" / "registry" / f"{result.relationship_ids[0]}.md"
        assert rel_path.exists()
        fm = _parse_frontmatter(rel_path)
        assert fm["relationship_type"] == "depends-on"
        assert fm["source_registry_id"] == "REG-REPO-SERVICE-A-001"
        assert fm["target_registry_id"] == "REG-REPO-SERVICE-B-001"
        assert fm["entity_type"] == "Relationship"
        assert fm["trust_domain"] == "internal"

    def test_emits_shares_tech_relationship(
        self,
        relationship_setup: tuple[Settings, RegistryService, Path],
        tmp_path: Path,
    ) -> None:
        settings, registry_service, eunoia_root = relationship_setup

        proj_a = _make_project(
            tmp_path,
            "service-a",
            "REG-REPO-SERVICE-A-001",
            languages=[Language.PYTHON],
            frameworks=[Framework.FASTAPI],
        )
        proj_b = _make_project(
            tmp_path,
            "service-b",
            "REG-REPO-SERVICE-B-001",
            languages=[Language.PYTHON],
            frameworks=[Framework.FASTAPI],
        )

        bridge = CrossProjectRelationshipBridge(registry_service, settings)
        result = bridge.emit([proj_a, proj_b])

        assert len(result.relationship_ids) == 1
        assert len(result.errors) == 0

        rel_path = eunoia_root / "proposals" / "registry" / f"{result.relationship_ids[0]}.md"
        fm = _parse_frontmatter(rel_path)
        assert fm["relationship_type"] == "shares-tech"
        assert fm["metadata"]["shared_languages"] == ["Python"]
        assert fm["metadata"]["shared_frameworks"] == ["FastAPI"]

    def test_no_relationships_for_single_project(
        self,
        relationship_setup: tuple[Settings, RegistryService, Path],
        tmp_path: Path,
    ) -> None:
        settings, registry_service, _ = relationship_setup
        proj = _make_project(
            tmp_path, "service-a", "REG-REPO-SERVICE-A-001", languages=[Language.PYTHON]
        )
        bridge = CrossProjectRelationshipBridge(registry_service, settings)
        result = bridge.emit([proj])

        assert result.relationship_ids == []
        assert result.errors == []

    def test_skips_projects_without_registry_id(
        self,
        relationship_setup: tuple[Settings, RegistryService, Path],
        tmp_path: Path,
    ) -> None:
        settings, registry_service, _ = relationship_setup

        proj_a = _make_project(
            tmp_path,
            "service-a",
            "REG-REPO-SERVICE-A-001",
            languages=[Language.PYTHON],
            dependencies=["service-b"],
        )
        proj_b = _make_project(tmp_path, "service-b", "", languages=[Language.PYTHON])

        bridge = CrossProjectRelationshipBridge(registry_service, settings)
        result = bridge.emit([proj_a, proj_b])

        assert result.relationship_ids == []
        assert result.errors == []
