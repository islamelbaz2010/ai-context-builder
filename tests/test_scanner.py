"""Integration-level tests for ProjectScanner."""

from __future__ import annotations

from pathlib import Path

import pytest
from ai_context_builder.application.detectors.doc_detector import DocumentationDetector
from ai_context_builder.application.detectors.language_detector import LanguageDetector
from ai_context_builder.application.scanner import ProjectScanner
from ai_context_builder.config.settings import Settings
from ai_context_builder.domain.entities import Language
from ai_context_builder.infrastructure.filesystem import FileSystemReader
from ai_context_builder.infrastructure.git_reader import GitReader


@pytest.fixture()
def scanner() -> ProjectScanner:
    settings = Settings()
    return ProjectScanner(
        settings=settings,
        fs_reader=FileSystemReader(settings.scan),
        git_reader=GitReader(),
        language_detector=LanguageDetector(),
        doc_detector=DocumentationDetector(),
    )


class TestProjectScanner:
    def test_scans_python_project(self, scanner: ProjectScanner, python_project: Path) -> None:
        project = scanner.scan(python_project)
        assert project.name == python_project.name
        assert project.file_count > 0
        assert project.tech_stack.primary_language == Language.PYTHON
        assert project.total_size_bytes > 0
        assert project.scan_duration_seconds > 0

    def test_scans_node_project(self, scanner: ProjectScanner, node_project: Path) -> None:
        project = scanner.scan(node_project)
        assert project.tech_stack.primary_language in (Language.TYPESCRIPT, Language.JAVASCRIPT)

    def test_detects_readme(self, scanner: ProjectScanner, python_project: Path) -> None:
        project = scanner.scan(python_project)
        assert project.documentation.readme_path is not None
        assert project.documentation.readme_content is not None

    def test_parses_dependencies(self, scanner: ProjectScanner, python_project: Path) -> None:
        project = scanner.scan(python_project)
        assert len(project.dependency_sets) > 0
        dep_names = [d.name for ds in project.dependency_sets for d in ds.production]
        assert any("fastapi" in n.lower() for n in dep_names)

    def test_collects_important_files(self, scanner: ProjectScanner, python_project: Path) -> None:
        project = scanner.scan(python_project)
        important_names = [f.path.name for f in project.important_files]
        assert "requirements.txt" in important_names

    def test_reads_git_info_for_non_git_dir(self, scanner: ProjectScanner, tmp_path: Path) -> None:
        (tmp_path / "main.py").write_text("x = 1")
        project = scanner.scan(tmp_path)
        assert project.git_info.is_git_repo is False

    def test_handles_empty_directory(self, scanner: ProjectScanner, tmp_path: Path) -> None:
        project = scanner.scan(tmp_path)
        assert project.name == tmp_path.name
        assert project.file_count == 0
        assert len(project.errors) == 0

    def test_scans_go_project(self, scanner: ProjectScanner, go_project: Path) -> None:
        project = scanner.scan(go_project)
        assert project.tech_stack.primary_language == Language.GO

    def test_total_dependencies_aggregated(
        self, scanner: ProjectScanner, python_project: Path
    ) -> None:
        project = scanner.scan(python_project)
        total = project.total_dependencies
        manual_total = sum(ds.total_count for ds in project.dependency_sets)
        assert total == manual_total
