"""Tests for B-03: manifest / registry bridge wiring during scan."""

from __future__ import annotations

from pathlib import Path

import yaml

from ai_context_builder.application.orchestrator import Orchestrator
from ai_context_builder.config.settings import Settings


def _parse_frontmatter(path: Path) -> dict[str, object]:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if len(parts) >= 3:
        return yaml.safe_load(parts[1]) or {}
    return {}


class TestManifestRegistryWiring:
    def test_orchestrator_emits_registry_proposal_when_workspace_exists(
        self, python_project: Path, tmp_path: Path
    ) -> None:
        """B-03: a workspace (.eunoia) causes the scanner to write a REG-REPO proposal."""
        workspace_root = python_project / ".eunoia"
        workspace_root.mkdir(parents=True, exist_ok=True)

        settings = Settings()
        settings.scan.parallel_workers = 1
        settings.output.generate_zip = False

        orchestrator = Orchestrator(settings)
        output_dir = tmp_path / "AI_READY"
        orchestrator.run(python_project, output_dir)

        registry_dir = workspace_root / "proposals" / "registry"
        registry_files = sorted(registry_dir.glob("*.md"))
        assert len(registry_files) == 1

        fm = _parse_frontmatter(registry_files[0])
        assert str(fm.get("id")).startswith("REG-REPOSITORY-")
        assert fm.get("status") == "PROPOSED"
        assert fm.get("entity_type") == "Repository"
        assert fm.get("name") == python_project.name
        assert fm.get("trust_domain") == settings.workspace.trust_domain

    def test_orchestrator_skips_registry_proposal_without_workspace(
        self, python_project: Path, tmp_path: Path
    ) -> None:
        """No .eunoia workspace means no registry proposal is written."""
        settings = Settings()
        settings.scan.parallel_workers = 1
        settings.output.generate_zip = False

        orchestrator = Orchestrator(settings)
        output_dir = tmp_path / "AI_READY"
        orchestrator.run(python_project, output_dir)

        registry_dir = python_project / ".eunoia" / "proposals" / "registry"
        assert not registry_dir.exists()
