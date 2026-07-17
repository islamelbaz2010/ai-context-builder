"""Regression tests: CLAUDE_PROJECT_READY export must no longer be emitted."""

from __future__ import annotations

from pathlib import Path

from ai_context_builder.application.orchestrator import Orchestrator
from ai_context_builder.config.settings import Settings


def _make_project_dir(root: Path, name: str) -> Path:
    project = root / name
    project.mkdir(parents=True)
    (project / "requirements.txt").write_text("fastapi\nuvicorn\n")
    (project / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n")
    (project / "README.md").write_text(f"# {name}\n\nA project for testing.\n")
    return project


class TestLegacyClaudeExportDisabled:
    """AI Package spec requires only the six package files."""

    def test_claude_project_ready_not_emitted(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        _make_project_dir(scan_root, "api")
        output_dir = tmp_path / "out"

        settings = Settings()
        settings.scan.parallel_workers = 1

        orch = Orchestrator(settings)
        orch.run(scan_root=scan_root, output_dir=output_dir)

        claude_dir = output_dir.parent / "CLAUDE_PROJECT_READY"
        assert not claude_dir.exists(), "CLAUDE_PROJECT_READY must not be created"

    def test_ai_package_files_emitted(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        _make_project_dir(scan_root, "api")
        output_dir = tmp_path / "out"

        settings = Settings()
        settings.scan.parallel_workers = 1

        orch = Orchestrator(settings)
        orch.run(scan_root=scan_root, output_dir=output_dir)

        project_out = output_dir / "api"
        for filename in ("PROJECT_BRIEF.md", "SOURCE_INDEX.md", "MANIFEST.json"):
            assert (project_out / filename).exists(), f"Missing AI Package file: {filename}"
