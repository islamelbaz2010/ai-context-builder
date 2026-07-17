"""Cross-project relationship bridge (B-04).

Infers simple ``depends-on`` and ``shares-tech`` relationships from a list of
scanned ``Project`` objects and persists them as EPOS ``proposals/registry/REL-...``
records via ``RegistryService``.

This is a thin adapter: no graph engine, no relationship database, and no
duplication of project-level extraction logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from ...config.settings import Settings
from ...domain.entities import Project

if TYPE_CHECKING:
    from .registry_service import RegistryService


@dataclass
class RelationshipResult:
    """Summary of relationship records emitted by the bridge."""

    relationship_ids: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


class CrossProjectRelationshipBridge:
    """Emit REL-* records for relationships inferred across projects."""

    def __init__(self, registry_service: RegistryService, settings: Settings) -> None:
        self._registry = registry_service
        self._settings = settings

    def emit(self, projects: list[Project]) -> RelationshipResult:
        """Create relationship proposals for *projects*."""
        result = RelationshipResult()
        if len(projects) < 2:
            return result

        project_map = {p.name: p for p in projects if p.registry_id}
        if len(project_map) < 2:
            return result

        result.relationship_ids.extend(
            self._emit_dependency_relationships(projects, project_map, result)
        )
        result.relationship_ids.extend(
            self._emit_tech_sharing_relationships(projects, project_map, result)
        )
        return result

    def _emit_dependency_relationships(
        self,
        projects: list[Project],
        project_map: dict[str, Project],
        result: RelationshipResult,
    ) -> list[str]:
        """``depends-on`` when a project's production dependency name matches another project name."""
        rel_ids: list[str] = []
        for source in projects:
            if not source.registry_id:
                continue
            targets: set[str] = set()
            for ds in source.dependency_sets:
                for dep in ds.production:
                    if dep.name in project_map and dep.name != source.name:
                        targets.add(dep.name)

            for target_name in sorted(targets):
                target = project_map[target_name]
                assert source.registry_id is not None
                assert target.registry_id is not None
                try:
                    entity, _, _ = self._registry.propose_relationship(
                        source_registry_id=source.registry_id,
                        target_registry_id=target.registry_id,
                        relationship_type="depends-on",
                        name=f"{source.name} depends-on {target.name}",
                        trust_domain=self._settings.workspace.trust_domain,
                        metadata={
                            "source_project": source.name,
                            "target_project": target.name,
                            "dependency_name": target.name,
                        },
                    )
                    rel_ids.append(entity.id)
                except Exception as exc:  # noqa: BLE001
                    result.errors.append(str(exc))
        return rel_ids

    def _emit_tech_sharing_relationships(
        self,
        projects: list[Project],
        project_map: dict[str, Project],
        result: RelationshipResult,
    ) -> list[str]:
        """``shares-tech`` for project pairs sharing languages, frameworks, or databases."""
        rel_ids: list[str] = []
        sorted_projects = sorted(projects, key=lambda p: p.name.lower())

        for i, source in enumerate(sorted_projects):
            if not source.registry_id:
                continue
            for target in sorted_projects[i + 1 :]:
                if not target.registry_id or source.name == target.name:
                    continue

                shared_langs = self._project_languages(source) & self._project_languages(target)
                shared_fws = self._project_frameworks(source) & self._project_frameworks(target)
                shared_dbs = self._project_databases(source) & self._project_databases(target)

                if not (shared_langs or shared_fws or shared_dbs):
                    continue

                metadata: dict[str, Any] = {
                    "source_project": source.name,
                    "target_project": target.name,
                }
                if shared_langs:
                    metadata["shared_languages"] = sorted(shared_langs)
                if shared_fws:
                    metadata["shared_frameworks"] = sorted(shared_fws)
                if shared_dbs:
                    metadata["shared_databases"] = sorted(shared_dbs)

                try:
                    entity, _, _ = self._registry.propose_relationship(
                        source_registry_id=source.registry_id,
                        target_registry_id=target.registry_id,
                        relationship_type="shares-tech",
                        name=f"{source.name} shares-tech with {target.name}",
                        trust_domain=self._settings.workspace.trust_domain,
                        metadata=metadata,
                    )
                    rel_ids.append(entity.id)
                except Exception as exc:  # noqa: BLE001
                    result.errors.append(str(exc))
        return rel_ids

    @staticmethod
    def _project_languages(project: Project) -> set[str]:
        ts = project.tech_stack
        return {lang.value for lang in (ts.languages or []) if lang}

    @staticmethod
    def _project_frameworks(project: Project) -> set[str]:
        ts = project.tech_stack
        return {fw.value for fw in (ts.frameworks or []) if fw}

    @staticmethod
    def _project_databases(project: Project) -> set[str]:
        return set(project.tech_stack.databases or [])
