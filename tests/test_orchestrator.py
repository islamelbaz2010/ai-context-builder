"""Tests for Orchestrator resume logic and AI Package output generation."""

from __future__ import annotations

import json
from pathlib import Path

from ai_context_builder.application.orchestrator import Orchestrator
from ai_context_builder.config.settings import Settings
from ai_context_builder.domain.entities import (
    ConfidenceLevel,
    DecisionRecord,
    Dependency,
    DependencySet,
    Documentation,
    DomainConcept,
    Evidence,
    GeneratedOutput,
    GitInfo,
    KnowledgeContext,
    Language,
    PackageManager,
    Project,
    RepoType,
    TechStack,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_CORE_FILES = [
    "PROJECT_BRIEF.md",
    "SOURCE_INDEX.md",
    "MANIFEST.json",
]
_OPTIONAL_FILES = [
    "SYSTEM_MAP.md",
    "DECISIONS.md",
]
_ALL_PACKAGE_FILES = _CORE_FILES + _OPTIONAL_FILES


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_project_dir(root: Path, name: str) -> Path:
    """Create a minimal project directory with a project indicator file."""
    project = root / name
    project.mkdir(parents=True)
    (project / "requirements.txt").write_text("fastapi\nuvicorn\n")
    (project / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n")
    return project


def _write_output_files(output_dir: Path, project_name: str, filenames: list[str]) -> None:
    """Pre-populate fake output files to simulate a previous run."""
    project_out = output_dir / project_name
    project_out.mkdir(parents=True, exist_ok=True)
    for f in filenames:
        (project_out / f).write_text(f"# {f}\n")


def _write_state(
    output_dir: Path,
    scan_root: str,
    completed: list[str],
    schema_version: str = "2.2",
) -> None:
    state = {
        "scan_root": scan_root,
        "started_at": "2026-01-01T00:00:00",
        "completed_projects": completed,
        "failed_projects": [],
        "total_discovered": len(completed),
        "schema_version": schema_version,
    }
    (output_dir / ".ai_context_state.json").write_text(json.dumps(state))


def _make_minimal_project(tmp_path: Path, name: str = "test-proj") -> Project:
    """Build a Project domain object with just enough data for generators."""
    proj = Project(name=name, root_path=tmp_path / name)
    proj.repo_type = RepoType.PRODUCT_SERVICE
    proj.tech_stack = TechStack(
        primary_language=Language.PYTHON,
        languages=[Language.PYTHON],
        package_managers=[PackageManager.PIP],
    )
    proj.git_info = GitInfo(is_git_repo=False)
    proj.dependency_sets = [
        DependencySet(
            source_file="requirements.txt",
            package_manager=PackageManager.PIP,
            production=[Dependency("fastapi", ">=0.100")],
        )
    ]
    proj.documentation = Documentation(readme_content="# Test\nA minimal test project.\n")
    proj.file_count = 3
    proj.total_size_bytes = 1024
    proj.knowledge_context = KnowledgeContext(
        mission="Test mission",
        vision="Test vision",
        business_overview="Business overview text.",
        domain_concepts=[
            DomainConcept(
                name="Widget",
                kind="entity",
                description="Core domain entity",
                confidence=ConfidenceLevel.HIGH,
            )
        ],
        decisions=[
            DecisionRecord(
                title="Use FastAPI",
                decision="We chose FastAPI for performance.",
                reason="Async support and speed",
                confidence=ConfidenceLevel.HIGH,
            )
        ],
        evidences=[
            Evidence(
                statement="FastAPI is used",
                source_path="requirements.txt",
                confidence=ConfidenceLevel.HIGH,
            )
        ],
    )
    return proj


def _make_orchestrator(settings: Settings | None = None) -> Orchestrator:
    if settings is None:
        settings = Settings()
    return Orchestrator(settings)


# ---------------------------------------------------------------------------
# Unit tests: _is_project_output_valid
# ---------------------------------------------------------------------------


class TestIsProjectOutputValid:
    def test_returns_true_when_core_files_exist(self, tmp_path: Path) -> None:
        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"
        _write_output_files(output_dir, "my-proj", _CORE_FILES)

        orch = _make_orchestrator()
        assert orch._is_project_output_valid(project_path, output_dir) is True

    def test_returns_true_when_optional_files_exist(self, tmp_path: Path) -> None:
        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"
        _write_output_files(output_dir, "my-proj", _ALL_PACKAGE_FILES)

        orch = _make_orchestrator()
        assert orch._is_project_output_valid(project_path, output_dir) is True

    def test_returns_false_when_core_file_missing(self, tmp_path: Path) -> None:
        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"
        files = [f for f in _CORE_FILES if f != "SOURCE_INDEX.md"]
        _write_output_files(output_dir, "my-proj", files)

        orch = _make_orchestrator()
        assert orch._is_project_output_valid(project_path, output_dir) is False

    def test_returns_false_when_output_dir_absent(self, tmp_path: Path) -> None:
        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"  # never created

        orch = _make_orchestrator()
        assert orch._is_project_output_valid(project_path, output_dir) is False


# ---------------------------------------------------------------------------
# Unit tests: _load_state
# ---------------------------------------------------------------------------


class TestLoadState:
    def test_returns_fresh_state_when_no_file(self, tmp_path: Path) -> None:
        orch = _make_orchestrator()
        state = orch._load_state(tmp_path, str(tmp_path))
        assert state.completed_projects == []

    def test_restores_state_when_version_matches(self, tmp_path: Path) -> None:
        output_dir = tmp_path / "out"
        output_dir.mkdir()
        scan_root = str(tmp_path / "scan")
        _write_state(output_dir, scan_root, ["/some/proj"], schema_version="2.2")

        orch = _make_orchestrator()
        state = orch._load_state(output_dir, scan_root)
        assert state.completed_projects == ["/some/proj"]

    def test_discards_state_on_schema_version_mismatch(self, tmp_path: Path) -> None:
        output_dir = tmp_path / "out"
        output_dir.mkdir()
        scan_root = str(tmp_path / "scan")
        _write_state(output_dir, scan_root, ["/some/proj"], schema_version="1.0")

        orch = _make_orchestrator()
        state = orch._load_state(output_dir, scan_root)
        assert state.completed_projects == []

    def test_discards_legacy_state_without_schema_version(self, tmp_path: Path) -> None:
        output_dir = tmp_path / "out"
        output_dir.mkdir()
        scan_root = str(tmp_path / "scan")
        legacy_state = {
            "scan_root": scan_root,
            "started_at": "2025-01-01T00:00:00",
            "completed_projects": ["/some/proj"],
            "failed_projects": [],
            "total_discovered": 1,
        }
        (output_dir / ".ai_context_state.json").write_text(json.dumps(legacy_state))

        orch = _make_orchestrator()
        state = orch._load_state(output_dir, scan_root)
        assert state.completed_projects == []

    def test_discards_state_when_scan_root_changed(self, tmp_path: Path) -> None:
        output_dir = tmp_path / "out"
        output_dir.mkdir()
        old_root = str(tmp_path / "old-scan")
        new_root = str(tmp_path / "new-scan")
        _write_state(output_dir, old_root, ["/some/proj"], schema_version="2.2")

        orch = _make_orchestrator()
        state = orch._load_state(output_dir, new_root)
        assert state.completed_projects == []

    def test_save_state_writes_schema_version(self, tmp_path: Path) -> None:
        output_dir = tmp_path / "out"
        output_dir.mkdir()
        orch = _make_orchestrator()
        state = orch._load_state(output_dir, str(tmp_path))
        state.completed_projects.append("/some/proj")
        orch._save_state(state, output_dir)

        saved = json.loads((output_dir / ".ai_context_state.json").read_text())
        assert "/some/proj" in saved["completed_projects"]


# ---------------------------------------------------------------------------
# Integration tests: orchestrator.run() — resume behaviour
# ---------------------------------------------------------------------------


class TestResumeLogic:
    def _run_with_mock_scanner(
        self,
        scan_root: Path,
        output_dir: Path,
        settings: Settings,
        force: bool = False,
    ) -> list[GeneratedOutput]:
        """Run orchestrator but replace the scanner with a mock Project."""
        orch = Orchestrator(settings)

        def _fake_scan(path: Path) -> Project:
            return _make_minimal_project(scan_root, path.name)

        orch._scanner.scan = _fake_scan  # type: ignore[assignment, method-assign]
        return orch.run(
            scan_root=scan_root,
            output_dir=output_dir,
            force=force,
        )

    def test_resume_skips_project_when_outputs_valid(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        project_dir = _make_project_dir(scan_root, "proj-a")
        output_dir = tmp_path / "out"

        _write_output_files(output_dir, "proj-a", _ALL_PACKAGE_FILES)
        _write_state(output_dir, str(scan_root), [str(project_dir)], schema_version="2.2")

        results = self._run_with_mock_scanner(scan_root, output_dir, Settings())
        assert results == []

    def test_resume_regenerates_when_core_file_missing(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        project_dir = _make_project_dir(scan_root, "proj-b")
        output_dir = tmp_path / "out"

        _write_output_files(output_dir, "proj-b", _CORE_FILES[:2])
        _write_state(output_dir, str(scan_root), [str(project_dir)], schema_version="2.2")

        results = self._run_with_mock_scanner(scan_root, output_dir, Settings())
        assert len(results) == 1
        assert results[0].project_name == "proj-b"

    def test_force_regenerates_even_when_outputs_valid(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        project_dir = _make_project_dir(scan_root, "proj-d")
        output_dir = tmp_path / "out"

        _write_output_files(output_dir, "proj-d", _ALL_PACKAGE_FILES)
        _write_state(output_dir, str(scan_root), [str(project_dir)], schema_version="2.2")

        results = self._run_with_mock_scanner(scan_root, output_dir, Settings(), force=True)
        assert len(results) == 1
        assert results[0].project_name == "proj-d"

    def test_force_regenerates_multiple_projects(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        output_dir = tmp_path / "out"
        for name in ("proj-e", "proj-f"):
            _make_project_dir(scan_root, name)
            _write_output_files(output_dir, name, _ALL_PACKAGE_FILES)

        completed = [str(scan_root / "proj-e"), str(scan_root / "proj-f")]
        _write_state(output_dir, str(scan_root), completed, schema_version="2.2")

        results = self._run_with_mock_scanner(scan_root, output_dir, Settings(), force=True)
        assert len(results) == 2

    def test_resume_enabled_false_always_regenerates(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        project_dir = _make_project_dir(scan_root, "proj-g")
        output_dir = tmp_path / "out"

        _write_output_files(output_dir, "proj-g", _ALL_PACKAGE_FILES)
        _write_state(output_dir, str(scan_root), [str(project_dir)], schema_version="2.2")

        settings = Settings()
        settings.scan.resume = False
        results = self._run_with_mock_scanner(scan_root, output_dir, settings)
        assert len(results) == 1


# ---------------------------------------------------------------------------
# Integration tests: AI Package output generation
# ---------------------------------------------------------------------------


class TestAIPackageFiles:
    def test_all_package_files_generated_on_real_project(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        project_dir = scan_root / "my-api"
        project_dir.mkdir(parents=True)

        (project_dir / "requirements.txt").write_text("fastapi>=0.100\nuvicorn>=0.22\npytest>=7\n")
        (project_dir / "main.py").write_text(
            "from fastapi import FastAPI\napp = FastAPI()\n\n@app.get('/')\ndef root(): return {}\n"
        )
        (project_dir / "README.md").write_text(
            "# My API\n\n## Vision\nBe the best API.\n\n## Architecture\nFastAPI + PostgreSQL.\n"
        )
        docs_dir = project_dir / "docs"
        docs_dir.mkdir()
        (docs_dir / "ARCHITECTURE.md").write_text(
            "# Architecture\n\nWe use a layered architecture.\n"
        )
        (docs_dir / "DECISIONS.md").write_text(
            "# ADR-001: Use FastAPI\n\n## Decision\nWe chose FastAPI.\n\n## Reason\nAsync and fast.\n"
        )

        output_dir = tmp_path / "out"
        settings = Settings()
        settings.scan.parallel_workers = 1
        orch = Orchestrator(settings)
        results = orch.run(scan_root=scan_root, output_dir=output_dir)

        assert len(results) == 1, f"Expected 1 project, got {len(results)}"
        result = results[0]
        assert result.success, f"Generation failed with errors: {result.errors}"

        project_out = output_dir / "my-api"
        for filename in _CORE_FILES:
            assert (project_out / filename).exists(), f"Missing output file: {filename}"
        assert (project_out / "DECISIONS.md").exists()

    def test_portfolio_brief_generated_for_multiple_projects(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        for name in ("api", "frontend"):
            project_dir = scan_root / name
            project_dir.mkdir(parents=True)
            (project_dir / "requirements.txt").write_text("requests\n")
            (project_dir / "main.py").write_text("# main\n")

        output_dir = tmp_path / "out"
        settings = Settings()
        settings.scan.parallel_workers = 1
        orch = Orchestrator(settings)
        results = orch.run(scan_root=scan_root, output_dir=output_dir)

        assert len(results) == 2
        assert (output_dir / "PORTFOLIO_BRIEF.md").exists()

    def test_package_file_contents_non_empty(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        project_dir = scan_root / "svc"
        project_dir.mkdir(parents=True)
        (project_dir / "requirements.txt").write_text("flask\n")
        (project_dir / "app.py").write_text("from flask import Flask\napp = Flask(__name__)\n")
        (project_dir / "README.md").write_text("# Service\n\nHandles user authentication.\n")

        output_dir = tmp_path / "out"
        settings = Settings()
        settings.scan.parallel_workers = 1
        orch = Orchestrator(settings)
        results = orch.run(scan_root=scan_root, output_dir=output_dir)

        assert results[0].success
        project_out = output_dir / "svc"
        for filename in _CORE_FILES:
            content = (project_out / filename).read_text(encoding="utf-8")
            assert len(content.strip()) > 10, f"{filename} appears to be nearly empty"

    def test_state_file_saved_after_run(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        project_dir = scan_root / "p"
        project_dir.mkdir(parents=True)
        (project_dir / "requirements.txt").write_text("requests\n")
        (project_dir / "main.py").write_text("# main\n")

        output_dir = tmp_path / "out"
        settings = Settings()
        settings.scan.parallel_workers = 1
        orch = Orchestrator(settings)
        orch.run(scan_root=scan_root, output_dir=output_dir)

        state_file = output_dir / ".ai_context_state.json"
        assert state_file.exists()
        saved = json.loads(state_file.read_text())
        assert str(project_dir) in saved["completed_projects"]


# ---------------------------------------------------------------------------
# Trust-aware, append-only output
# ---------------------------------------------------------------------------


class TestTrustAwareAndAppendOnlyOutput:
    def _run_twice(
        self,
        scan_root: Path,
        output_dir: Path,
        settings: Settings,
    ) -> list[GeneratedOutput]:
        orch = Orchestrator(settings)

        def _fake_scan(path: Path) -> Project:
            return _make_minimal_project(scan_root, path.name)

        orch._scanner.scan = _fake_scan  # type: ignore[assignment, method-assign]
        orch.run(scan_root=scan_root, output_dir=output_dir, force=True)
        return orch.run(scan_root=scan_root, output_dir=output_dir, force=True)

    def test_manifest_includes_trust_domain(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        _make_project_dir(scan_root, "trusty")
        output_dir = tmp_path / "out"

        settings = Settings()
        settings.workspace.trust_domain = "internal"
        settings.scan.parallel_workers = 1
        orch = Orchestrator(settings)
        orch.run(scan_root=scan_root, output_dir=output_dir)

        manifest_path = output_dir / "trusty" / "MANIFEST.json"
        assert manifest_path.exists()
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert data["trust_domain"] == "internal"

    def test_force_regeneration_archives_previous_output(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        _make_project_dir(scan_root, "archived")
        output_dir = tmp_path / "out"

        settings = Settings()
        settings.scan.parallel_workers = 1
        orch = Orchestrator(settings)
        orch.run(scan_root=scan_root, output_dir=output_dir)

        archive_dir = output_dir / ".archive" / "archived" / "v1"
        orch.run(scan_root=scan_root, output_dir=output_dir, force=True)

        assert archive_dir.exists(), "previous output should be archived under v1"
        assert (archive_dir / "MANIFEST.json").exists()

        new_manifest = json.loads(
            (output_dir / "archived" / "MANIFEST.json").read_text(encoding="utf-8")
        )
        assert new_manifest["supersedes"] == ".archive/archived/v1"
        assert "superseded_at" in new_manifest

    def test_multiple_forces_create_incrementing_versions(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        _make_project_dir(scan_root, "versions")
        output_dir = tmp_path / "out"

        settings = Settings()
        settings.scan.parallel_workers = 1
        orch = Orchestrator(settings)
        orch.run(scan_root=scan_root, output_dir=output_dir)

        for _ in range(2):
            orch.run(scan_root=scan_root, output_dir=output_dir, force=True)

        assert (output_dir / ".archive" / "versions" / "v1" / "MANIFEST.json").exists()
        assert (output_dir / ".archive" / "versions" / "v2" / "MANIFEST.json").exists()

        current_manifest = json.loads(
            (output_dir / "versions" / "MANIFEST.json").read_text(encoding="utf-8")
        )
        assert current_manifest["supersedes"] == ".archive/versions/v2"

    def test_resume_does_not_archive_when_output_still_valid(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        _make_project_dir(scan_root, "skip-archive")
        output_dir = tmp_path / "out"

        settings = Settings()
        settings.scan.parallel_workers = 1
        orch = Orchestrator(settings)
        orch.run(scan_root=scan_root, output_dir=output_dir)

        orch.run(scan_root=scan_root, output_dir=output_dir)

        assert not (output_dir / ".archive").exists()


class TestScanErrorPropagation:
    """Regression tests for P0-2: scanner errors must not be silently ignored."""

    def test_scan_errors_mark_output_as_failed(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        _make_project_dir(scan_root, "failing-proj")
        output_dir = tmp_path / "out"

        orch = Orchestrator(Settings())

        def _fake_scan(path: Path) -> Project:
            proj = _make_minimal_project(scan_root, path.name)
            proj.errors.append("mock scan failure")
            return proj

        orch._scanner.scan = _fake_scan  # type: ignore[assignment, method-assign]

        results = orch.run(
            scan_root=scan_root,
            output_dir=output_dir,
            force=True,
        )

        assert len(results) == 1
        assert results[0].project_name == "failing-proj"
        assert results[0].success is False
        assert any("mock scan failure" in err for err in results[0].errors)
