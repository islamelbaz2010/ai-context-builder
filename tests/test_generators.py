"""Tests for all output generators."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_context_builder.application.generators.company_index_generator import CompanyIndexGenerator
from ai_context_builder.application.generators.context_generator import ContextGenerator
from ai_context_builder.application.generators.dependencies_generator import DependenciesGenerator
from ai_context_builder.application.generators.file_tree_generator import FileTreeGenerator
from ai_context_builder.application.generators.important_files_generator import ImportantFilesGenerator
from ai_context_builder.application.generators.manifest_generator import ManifestGenerator
from ai_context_builder.application.generators.summary_generator import SummaryGenerator
from ai_context_builder.application.generators.tech_stack_generator import TechStackGenerator
from ai_context_builder.config.settings import Settings
from ai_context_builder.domain.entities import (
    Dependency,
    DependencySet,
    FileInfo,
    Framework,
    Language,
    PackageManager,
    Project,
    TechStack,
)


# ---------------------------------------------------------------------------
# ContextGenerator
# ---------------------------------------------------------------------------


class TestContextGenerator:
    def test_generates_non_empty_markdown(self, sample_project: Project) -> None:
        gen = ContextGenerator()
        output = gen.generate(sample_project)
        assert len(output) > 100
        assert "AI Context" in output
        assert sample_project.name in output

    def test_includes_tech_stack_table(self, sample_project: Project) -> None:
        gen = ContextGenerator()
        output = gen.generate(sample_project)
        assert "Tech Stack" in output
        assert "Python" in output

    def test_includes_git_section(self, sample_project: Project) -> None:
        gen = ContextGenerator()
        output = gen.generate(sample_project)
        assert "Git" in output
        assert "main" in output  # branch


# ---------------------------------------------------------------------------
# SummaryGenerator
# ---------------------------------------------------------------------------


class TestSummaryGenerator:
    def test_generates_summary(self, sample_project: Project) -> None:
        gen = SummaryGenerator()
        output = gen.generate(sample_project)
        assert "Project Summary" in output
        assert sample_project.name in output
        assert "Python" in output

    def test_includes_git_info(self, sample_project: Project) -> None:
        gen = SummaryGenerator()
        output = gen.generate(sample_project)
        assert "42" in output  # total commits
        assert "abc1234" in output  # commit hash

    def test_includes_dependency_counts(self, sample_project: Project) -> None:
        gen = SummaryGenerator()
        output = gen.generate(sample_project)
        assert "requirements.txt" in output


# ---------------------------------------------------------------------------
# FileTreeGenerator
# ---------------------------------------------------------------------------


class TestFileTreeGenerator:
    def test_generates_tree(self, tmp_path: Path) -> None:
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "main.py").write_text("x = 1")
        (tmp_path / "README.md").write_text("# hello")

        settings = Settings()
        gen = FileTreeGenerator(settings.scan)
        output = gen.generate(tmp_path)
        assert "File Tree" in output
        assert "src" in output
        assert "README.md" in output

    def test_ignores_node_modules(self, tmp_path: Path) -> None:
        nm = tmp_path / "node_modules"
        nm.mkdir()
        (nm / "react").mkdir()
        (nm / "react" / "index.js").write_text("// react")
        (tmp_path / "app.js").write_text("console.log(1)")

        settings = Settings()
        gen = FileTreeGenerator(settings.scan)
        output = gen.generate(tmp_path)
        # The tree should list app.js but NOT recurse into node_modules
        assert "app.js" in output
        assert "react" not in output


# ---------------------------------------------------------------------------
# TechStackGenerator
# ---------------------------------------------------------------------------


class TestTechStackGenerator:
    def test_generates_tech_stack_md(self, sample_project: Project) -> None:
        gen = TechStackGenerator()
        output = gen.generate(sample_project)
        assert "Tech Stack" in output
        assert "Python" in output
        assert "pip" in output.lower() or "Pip" in output

    def test_handles_project_with_frameworks(self, sample_project: Project) -> None:
        sample_project.tech_stack.frameworks = [Framework.FASTAPI, Framework.REACT]
        gen = TechStackGenerator()
        output = gen.generate(sample_project)
        assert "FastAPI" in output
        assert "React" in output


# ---------------------------------------------------------------------------
# DependenciesGenerator
# ---------------------------------------------------------------------------


class TestDependenciesGenerator:
    def test_generates_deps_md(self, sample_project: Project) -> None:
        gen = DependenciesGenerator()
        output = gen.generate(sample_project)
        assert "Dependencies" in output
        assert "fastapi" in output
        assert "uvicorn" in output

    def test_handles_no_deps(self, sample_project: Project) -> None:
        sample_project.dependency_sets = []
        gen = DependenciesGenerator()
        output = gen.generate(sample_project)
        assert "No dependency manifests" in output

    def test_shows_total_count(self, sample_project: Project) -> None:
        gen = DependenciesGenerator()
        output = gen.generate(sample_project)
        assert "Total packages" in output


# ---------------------------------------------------------------------------
# ImportantFilesGenerator
# ---------------------------------------------------------------------------


class TestImportantFilesGenerator:
    def test_generates_important_files_md(self, sample_project: Project, tmp_path: Path) -> None:
        fi = FileInfo(
            path=tmp_path / "requirements.txt",
            relative_path=Path("requirements.txt"),
            size_bytes=50,
            extension=".txt",
            is_binary=False,
            content="fastapi>=0.100\nuvicorn>=0.22\n",
            line_count=2,
        )
        sample_project.important_files = [fi]
        gen = ImportantFilesGenerator()
        output = gen.generate(sample_project)
        assert "Important Files" in output
        assert "requirements.txt" in output
        assert "fastapi" in output

    def test_truncates_long_content(self, sample_project: Project, tmp_path: Path) -> None:
        long_content = "x = 1\n" * 1000
        fi = FileInfo(
            path=tmp_path / "main.py",
            relative_path=Path("main.py"),
            size_bytes=len(long_content),
            extension=".py",
            is_binary=False,
            content=long_content,
            line_count=1000,
        )
        sample_project.important_files = [fi]
        gen = ImportantFilesGenerator()
        output = gen.generate(sample_project)
        assert "truncated" in output


# ---------------------------------------------------------------------------
# ManifestGenerator
# ---------------------------------------------------------------------------


class TestManifestGenerator:
    def test_generates_valid_json(self, sample_project: Project) -> None:
        gen = ManifestGenerator()
        output = gen.generate(sample_project)
        data = json.loads(output)
        assert data["name"] == sample_project.name
        assert data["schema_version"] == "2.2"

    def test_includes_tech_stack(self, sample_project: Project) -> None:
        gen = ManifestGenerator()
        output = gen.generate(sample_project)
        data = json.loads(output)
        assert "tech_stack" in data
        assert data["tech_stack"]["primary_language"] == "Python"

    def test_includes_statistics(self, sample_project: Project) -> None:
        gen = ManifestGenerator()
        output = gen.generate(sample_project)
        data = json.loads(output)
        assert "statistics" in data
        assert data["statistics"]["file_count"] == 10

    def test_includes_git_info(self, sample_project: Project) -> None:
        gen = ManifestGenerator()
        output = gen.generate(sample_project)
        data = json.loads(output)
        assert data["git"]["is_git_repo"] is True
        assert data["git"]["current_branch"] == "main"


# ---------------------------------------------------------------------------
# CompanyIndexGenerator
# ---------------------------------------------------------------------------


class TestCompanyIndexGenerator:
    def test_generates_index(self, sample_project: Project) -> None:
        from datetime import datetime, timezone
        gen = CompanyIndexGenerator()
        output = gen.generate(
            [sample_project],
            "/projects",
            datetime.now(tz=timezone.utc),
        )
        assert "Company" in output
        assert "Index" in output
        assert sample_project.name in output

    def test_handles_empty_projects(self) -> None:
        from datetime import datetime, timezone
        gen = CompanyIndexGenerator()
        output = gen.generate([], "/projects", datetime.now(tz=timezone.utc))
        assert "No projects found" in output

    def test_includes_summary_table(self, sample_project: Project) -> None:
        from datetime import datetime, timezone
        gen = CompanyIndexGenerator()
        output = gen.generate(
            [sample_project],
            "/projects",
            datetime.now(tz=timezone.utc),
        )
        assert "Quick Reference" in output
        assert "Language" in output
