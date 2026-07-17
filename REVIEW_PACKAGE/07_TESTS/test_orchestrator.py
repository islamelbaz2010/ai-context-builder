"""Tests for Orchestrator resume logic, --force flag, and V2 output generation."""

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
    TechStack,
)

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

_V1_FILES = [
    "AI_CONTEXT.md",
    "PROJECT_SUMMARY.md",
    "FILE_TREE.md",
    "IMPORTANT_FILES.md",
    "DEPENDENCIES.md",
    "TECH_STACK.md",
    "MANIFEST.json",
]
_V2_FILES = [
    "TOP_KNOWLEDGE_SOURCES.md",
    "KNOWLEDGE_SUMMARY.md",
    "DECISION_HISTORY.md",
    "DOMAIN_MODEL.md",
    "EVIDENCE_INDEX.md",
]
_ALL_V2_OUTPUT_FILES = _V1_FILES + _V2_FILES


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
    proj.tech_stack = TechStack(
        primary_language=Language.PYTHON,
        languages=[Language.PYTHON],
        package_managers=[PackageManager.PIP],
    )
    proj.git_info = GitInfo(
        is_git_repo=False,
    )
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
    def test_returns_true_when_all_v1_and_v2_files_exist(self, tmp_path: Path) -> None:
        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"
        _write_output_files(output_dir, "my-proj", _ALL_V2_OUTPUT_FILES)

        orch = _make_orchestrator()
        assert orch._is_project_output_valid(project_path, output_dir) is True

    def test_returns_false_when_v2_file_missing(self, tmp_path: Path) -> None:
        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"
        # Only V1 files — simulates a V1-completed project
        _write_output_files(output_dir, "my-proj", _V1_FILES)

        orch = _make_orchestrator()
        assert orch._is_project_output_valid(project_path, output_dir) is False

    def test_returns_false_when_v1_file_missing(self, tmp_path: Path) -> None:
        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"
        # All files except AI_CONTEXT.md
        files = [f for f in _ALL_V2_OUTPUT_FILES if f != "AI_CONTEXT.md"]
        _write_output_files(output_dir, "my-proj", files)

        orch = _make_orchestrator()
        assert orch._is_project_output_valid(project_path, output_dir) is False

    def test_returns_false_when_output_dir_absent(self, tmp_path: Path) -> None:
        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"  # never created

        orch = _make_orchestrator()
        assert orch._is_project_output_valid(project_path, output_dir) is False

    def test_respects_knowledge_disabled(self, tmp_path: Path) -> None:
        """When knowledge is disabled, V2 files should not be required."""
        settings = Settings()
        settings.knowledge.enabled = False

        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"
        # Only V1 files, no V2
        _write_output_files(output_dir, "my-proj", _V1_FILES)

        orch = _make_orchestrator(settings)
        assert orch._is_project_output_valid(project_path, output_dir) is True

    def test_respects_individual_v2_flags(self, tmp_path: Path) -> None:
        """If generate_knowledge_summary=False, that file is not required."""
        settings = Settings()
        settings.knowledge.enabled = True
        settings.knowledge.generate_knowledge_summary = False

        project_path = tmp_path / "scan" / "my-proj"
        output_dir = tmp_path / "out"
        # All files except KNOWLEDGE_SUMMARY.md
        files = [f for f in _ALL_V2_OUTPUT_FILES if f != "KNOWLEDGE_SUMMARY.md"]
        _write_output_files(output_dir, "my-proj", files)

        orch = _make_orchestrator(settings)
        assert orch._is_project_output_valid(project_path, output_dir) is True


# ---------------------------------------------------------------------------
# Unit tests: _load_state
# ---------------------------------------------------------------------------


class TestLoadState:
    def test_returns_fresh_state_when_no_file(self, tmp_path: Path) -> None:
        orch = _make_orchestrator()
        state = orch._load_state(tmp_path, str(tmp_path))
        assert state.completed_projects == []
        assert state.schema_version == "2.2"

    def test_restores_state_when_version_matches(self, tmp_path: Path) -> None:
        output_dir = tmp_path / "out"
        output_dir.mkdir()
        scan_root = str(tmp_path / "scan")
        _write_state(output_dir, scan_root, ["/some/proj"], schema_version="2.2")

        orch = _make_orchestrator()
        state = orch._load_state(output_dir, scan_root)
        assert state.completed_projects == ["/some/proj"]
        assert state.schema_version == "2.2"

    def test_discards_state_on_schema_version_mismatch(self, tmp_path: Path) -> None:
        """A V1 state file (schema_version='1.0' or empty) must not resume V2."""
        output_dir = tmp_path / "out"
        output_dir.mkdir()
        scan_root = str(tmp_path / "scan")
        _write_state(output_dir, scan_root, ["/some/proj"], schema_version="1.0")

        orch = _make_orchestrator()
        state = orch._load_state(output_dir, scan_root)
        assert state.completed_projects == []

    def test_discards_legacy_state_without_schema_version(self, tmp_path: Path) -> None:
        """State files from V1 have no schema_version field — treat as stale."""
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
        assert saved["schema_version"] == "2.2"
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
        """Run orchestrator but replace the scanner with a mock that returns a minimal Project."""
        orch = Orchestrator(settings)

        # Intercept scanner — return a minimal Project without hitting disk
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

        # Pre-populate all expected outputs AND a matching state
        _write_output_files(output_dir, "proj-a", _ALL_V2_OUTPUT_FILES)
        _write_state(output_dir, str(scan_root), [str(project_dir)], schema_version="2.2")

        results = self._run_with_mock_scanner(scan_root, output_dir, Settings())
        # No projects regenerated — all skipped
        assert results == []

    def test_resume_regenerates_when_v2_files_missing(self, tmp_path: Path) -> None:
        """Project completed by V1 (no V2 files) must be regenerated by V2."""
        scan_root = tmp_path / "scan"
        project_dir = _make_project_dir(scan_root, "proj-b")
        output_dir = tmp_path / "out"

        # Only V1 outputs exist — simulates a V1-completed project
        _write_output_files(output_dir, "proj-b", _V1_FILES)
        _write_state(output_dir, str(scan_root), [str(project_dir)], schema_version="2.2")

        results = self._run_with_mock_scanner(scan_root, output_dir, Settings())
        assert len(results) == 1
        assert results[0].project_name == "proj-b"

    def test_resume_regenerates_when_schema_version_changed(self, tmp_path: Path) -> None:
        """Legacy V1 state (schema_version='') must be ignored, causing full regen."""
        scan_root = tmp_path / "scan"
        project_dir = _make_project_dir(scan_root, "proj-c")
        output_dir = tmp_path / "out"

        # State from V1 — all files present but wrong version
        _write_output_files(output_dir, "proj-c", _ALL_V2_OUTPUT_FILES)
        _write_state(output_dir, str(scan_root), [str(project_dir)], schema_version="")

        results = self._run_with_mock_scanner(scan_root, output_dir, Settings())
        assert len(results) == 1

    def test_force_regenerates_even_when_outputs_valid(self, tmp_path: Path) -> None:
        """--force ignores both state file and output file validity."""
        scan_root = tmp_path / "scan"
        project_dir = _make_project_dir(scan_root, "proj-d")
        output_dir = tmp_path / "out"

        # Everything looks complete
        _write_output_files(output_dir, "proj-d", _ALL_V2_OUTPUT_FILES)
        _write_state(output_dir, str(scan_root), [str(project_dir)], schema_version="2.2")

        results = self._run_with_mock_scanner(scan_root, output_dir, Settings(), force=True)
        assert len(results) == 1
        assert results[0].project_name == "proj-d"

    def test_force_regenerates_multiple_projects(self, tmp_path: Path) -> None:
        scan_root = tmp_path / "scan"
        for name in ("proj-e", "proj-f"):
            _make_project_dir(scan_root, name)
            _write_output_files(tmp_path / "out", name, _ALL_V2_OUTPUT_FILES)

        output_dir = tmp_path / "out"
        completed = [str(scan_root / "proj-e"), str(scan_root / "proj-f")]
        _write_state(output_dir, str(scan_root), completed, schema_version="2.2")

        results = self._run_with_mock_scanner(scan_root, output_dir, Settings(), force=True)
        assert len(results) == 2

    def test_resume_enabled_false_always_regenerates(self, tmp_path: Path) -> None:
        """--no-resume disables resume independently of --force."""
        scan_root = tmp_path / "scan"
        project_dir = _make_project_dir(scan_root, "proj-g")
        output_dir = tmp_path / "out"

        _write_output_files(output_dir, "proj-g", _ALL_V2_OUTPUT_FILES)
        _write_state(output_dir, str(scan_root), [str(project_dir)], schema_version="2.2")

        settings = Settings()
        settings.scan.resume = False
        results = self._run_with_mock_scanner(scan_root, output_dir, settings)
        assert len(results) == 1


# ---------------------------------------------------------------------------
# Integration test: V2 generators actually produce all required files
# ---------------------------------------------------------------------------


class TestV2GeneratorsProduceAllFiles:
    def test_all_v2_files_generated_on_real_project(self, tmp_path: Path) -> None:
        """End-to-end: scan a real Python project and verify every V2 file is written."""
        scan_root = tmp_path / "scan"
        project_dir = scan_root / "my-api"
        project_dir.mkdir(parents=True)

        # Real project files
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
            "# Architecture\n\nWe use a layered architecture with domain, application, and infrastructure layers.\n"
        )
        (docs_dir / "DECISIONS.md").write_text(
            "# ADR-001: Use FastAPI\n\n## Decision\nWe chose FastAPI.\n\n## Reason\nAsync and fast.\n"
        )

        output_dir = tmp_path / "out"
        settings = Settings()
        settings.scan.parallel_workers = 1  # deterministic
        orch = Orchestrator(settings)
        results = orch.run(scan_root=scan_root, output_dir=output_dir)

        assert len(results) == 1, f"Expected 1 project, got {len(results)}"
        result = results[0]
        assert result.success, f"Generation failed with errors: {result.errors}"

        project_out = output_dir / "my-api"
        for filename in _ALL_V2_OUTPUT_FILES:
            assert (project_out / filename).exists(), f"Missing output file: {filename}"

    def test_cross_project_map_generated_at_root(self, tmp_path: Path) -> None:
        """CROSS_PROJECT_MAP.md must be written to the output root."""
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
        assert (output_dir / "CROSS_PROJECT_MAP.md").exists()
        assert (output_dir / "COMPANY_INDEX.md").exists()

    def test_v2_file_contents_non_empty(self, tmp_path: Path) -> None:
        """Each generated V2 file must contain meaningful content (not blank)."""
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
        for filename in _V2_FILES:
            content = (project_out / filename).read_text(encoding="utf-8")
            assert len(content.strip()) > 10, f"{filename} appears to be nearly empty"

    def test_state_file_saved_with_correct_schema_version(self, tmp_path: Path) -> None:
        """After a successful run the state file must record schema_version='2.0'."""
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
        assert saved["schema_version"] == "2.2"
        assert str(project_dir) in saved["completed_projects"]


# ---------------------------------------------------------------------------
# B-01: Trust-aware, append-only AI_READY output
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

        first_manifest = json.loads(
            (output_dir / "archived" / "MANIFEST.json").read_text(encoding="utf-8")
        )

        orch.run(scan_root=scan_root, output_dir=output_dir, force=True)

        archive_dir = output_dir / ".archive" / "archived" / "v1"
        assert archive_dir.exists(), "previous output should be archived under v1"
        assert (archive_dir / "MANIFEST.json").exists()

        new_manifest = json.loads(
            (output_dir / "archived" / "MANIFEST.json").read_text(encoding="utf-8")
        )
        assert new_manifest["supersedes"] == ".archive/archived/v1"
        assert "superseded_at" in new_manifest
        assert new_manifest["trust_domain"] == first_manifest["trust_domain"]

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
