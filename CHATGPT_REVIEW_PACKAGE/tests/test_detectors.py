"""Tests for language, framework, package-manager, and doc detectors."""

from __future__ import annotations

import json
from pathlib import Path

from ai_context_builder.application.detectors.dependency_parser import DependencyParser
from ai_context_builder.application.detectors.doc_detector import DocumentationDetector
from ai_context_builder.application.detectors.framework_detector import FrameworkDetector
from ai_context_builder.application.detectors.language_detector import LanguageDetector
from ai_context_builder.application.detectors.package_manager_detector import PackageManagerDetector
from ai_context_builder.domain.entities import (
    FileInfo,
    Framework,
    Language,
    PackageManager,
    TechStack,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_file(
    tmp_path: Path,
    name: str,
    content: str = "",
    is_binary: bool = False,
) -> FileInfo:
    p = tmp_path / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return FileInfo(
        path=p,
        relative_path=Path(name),
        size_bytes=len(content.encode()),
        extension=p.suffix.lower(),
        is_binary=is_binary,
        content=content if not is_binary else None,
        line_count=content.count("\n") + 1,
    )


# ---------------------------------------------------------------------------
# LanguageDetector
# ---------------------------------------------------------------------------


class TestLanguageDetector:
    def setup_method(self) -> None:
        self.detector = LanguageDetector()

    def test_detects_python(self, tmp_path: Path) -> None:
        files = [
            make_file(tmp_path, "main.py", "print('hello')"),
            make_file(tmp_path, "utils.py", "def util(): pass"),
            make_file(tmp_path, "requirements.txt", "flask>=2.0"),
        ]
        ts = self.detector.detect(files, tmp_path)
        assert ts.primary_language == Language.PYTHON
        assert Language.PYTHON in ts.languages

    def test_detects_typescript_over_javascript(self, tmp_path: Path) -> None:
        files = [
            make_file(tmp_path, "index.ts", "const x: number = 1;"),
            make_file(tmp_path, "utils.ts", "export const y = 2;"),
            make_file(tmp_path, "legacy.js", "var z = 3;"),
        ]
        ts = self.detector.detect(files, tmp_path)
        assert ts.primary_language == Language.TYPESCRIPT
        assert Language.JAVASCRIPT not in ts.languages  # subsumed

    def test_detects_go(self, tmp_path: Path) -> None:
        files = [
            make_file(tmp_path, "main.go", "package main\nfunc main() {}"),
            make_file(tmp_path, "server.go", "package main\nfunc serve() {}"),
            make_file(tmp_path, "go.mod", "module example.com/app\ngo 1.21"),
        ]
        ts = self.detector.detect(files, tmp_path)
        assert ts.primary_language == Language.GO

    def test_manifest_boost(self, tmp_path: Path) -> None:
        # Single .py file but with Cargo.toml — Rust should win
        files = [
            make_file(tmp_path, "script.py", "print('hi')"),
            make_file(tmp_path, "main.rs", "fn main() {}"),
            make_file(tmp_path, "Cargo.toml", '[package]\nname="app"'),
        ]
        ts = self.detector.detect(files, tmp_path)
        assert ts.primary_language == Language.RUST

    def test_unknown_for_empty(self, tmp_path: Path) -> None:
        ts = self.detector.detect([], tmp_path)
        assert ts.primary_language == Language.UNKNOWN

    def test_skips_binary_files(self, tmp_path: Path) -> None:
        files = [
            make_file(tmp_path, "image.png", "", is_binary=True),
            make_file(tmp_path, "app.py", "x = 1"),
        ]
        ts = self.detector.detect(files, tmp_path)
        assert Language.PYTHON in ts.languages


# ---------------------------------------------------------------------------
# FrameworkDetector
# ---------------------------------------------------------------------------


class TestFrameworkDetector:
    def setup_method(self) -> None:
        self.detector = FrameworkDetector()

    def test_detects_nextjs_from_config(self, tmp_path: Path) -> None:
        files = [make_file(tmp_path, "next.config.js", "module.exports = {}")]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert Framework.NEXT_JS in ts.frameworks

    def test_detects_react_from_package_json(self, tmp_path: Path) -> None:
        pkg = json.dumps({"dependencies": {"react": "18.0.0", "react-dom": "18.0.0"}})
        files = [make_file(tmp_path, "package.json", pkg)]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert Framework.REACT in ts.frameworks

    def test_detects_fastapi(self, tmp_path: Path) -> None:
        files = [make_file(tmp_path, "requirements.txt", "fastapi>=0.100\nuvicorn>=0.22\n")]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert Framework.FASTAPI in ts.frameworks

    def test_detects_django_from_manage_py(self, tmp_path: Path) -> None:
        files = [make_file(tmp_path, "manage.py", "#!/usr/bin/env python\n")]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert Framework.DJANGO in ts.frameworks

    def test_detects_gin_from_go_mod(self, tmp_path: Path) -> None:
        gomod = "module example.com/app\ngo 1.21\nrequire github.com/gin-gonic/gin v1.9.1\n"
        files = [make_file(tmp_path, "go.mod", gomod)]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert Framework.GIN in ts.frameworks

    def test_detects_github_actions(self, tmp_path: Path) -> None:
        workflows = tmp_path / ".github" / "workflows"
        workflows.mkdir(parents=True)
        wf_file = workflows / "ci.yml"
        wf_file.write_text("name: CI\non: push\n")
        files = [
            FileInfo(
                path=wf_file,
                relative_path=Path(".github/workflows/ci.yml"),
                size_bytes=20,
                extension=".yml",
                is_binary=False,
                content="name: CI\non: push\n",
                line_count=2,
            )
        ]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert "GitHub Actions" in ts.ci_cd

    def test_detects_docker(self, tmp_path: Path) -> None:
        files = [make_file(tmp_path, "Dockerfile", "FROM python:3.11\n")]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert "Docker" in ts.containerization


# ---------------------------------------------------------------------------
# PackageManagerDetector
# ---------------------------------------------------------------------------


class TestPackageManagerDetector:
    def setup_method(self) -> None:
        self.detector = PackageManagerDetector()

    def test_detects_pnpm_lock(self, tmp_path: Path) -> None:
        files = [
            make_file(tmp_path, "package.json", '{"name":"app"}'),
            make_file(tmp_path, "pnpm-lock.yaml", "lockfileVersion: '6.0'\n"),
        ]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert PackageManager.PNPM in ts.package_managers
        assert PackageManager.NPM not in ts.package_managers

    def test_detects_poetry(self, tmp_path: Path) -> None:
        content = "[tool.poetry]\nname = 'app'\n\n[tool.poetry.dependencies]\npython = '^3.11'\n"
        files = [make_file(tmp_path, "pyproject.toml", content)]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert PackageManager.POETRY in ts.package_managers

    def test_detects_cargo(self, tmp_path: Path) -> None:
        files = [
            make_file(tmp_path, "Cargo.toml", '[package]\nname="app"'),
            make_file(tmp_path, "Cargo.lock", "# This file is auto-generated\n"),
        ]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert PackageManager.CARGO in ts.package_managers

    def test_detects_go_modules(self, tmp_path: Path) -> None:
        files = [make_file(tmp_path, "go.mod", "module example.com/app\ngo 1.21\n")]
        ts = TechStack()
        ts = self.detector.detect(ts, files, tmp_path)
        assert PackageManager.GO_MOD in ts.package_managers


# ---------------------------------------------------------------------------
# DependencyParser
# ---------------------------------------------------------------------------


class TestDependencyParser:
    def setup_method(self) -> None:
        self.parser = DependencyParser()

    def test_parses_package_json(self, tmp_path: Path) -> None:
        pkg = {
            "dependencies": {"react": "18.0.0", "next": "14.0.0"},
            "devDependencies": {"typescript": "5.0.0"},
        }
        f = make_file(tmp_path, "package.json", json.dumps(pkg))
        result = self.parser.parse(tmp_path, [f])
        assert len(result) == 1
        ds = result[0]
        assert len(ds.production) == 2
        assert len(ds.development) == 1
        names = [d.name for d in ds.production]
        assert "react" in names
        assert "next" in names

    def test_parses_requirements_txt(self, tmp_path: Path) -> None:
        content = "# comment\nfastapi>=0.100\nuvicorn==0.22.0\nhttpx\n"
        f = make_file(tmp_path, "requirements.txt", content)
        result = self.parser.parse(tmp_path, [f])
        assert len(result) == 1
        names = [d.name for d in result[0].production]
        assert "fastapi" in names
        assert "uvicorn" in names
        assert "httpx" in names

    def test_parses_go_mod(self, tmp_path: Path) -> None:
        content = (
            "module example.com/app\ngo 1.21\n\nrequire (\n"
            "\tgithub.com/gin-gonic/gin v1.9.1\n"
            "\tgithub.com/stretchr/testify v1.8.4 // indirect\n)\n"
        )
        f = make_file(tmp_path, "go.mod", content)
        result = self.parser.parse(tmp_path, [f])
        assert len(result) == 1
        names = [d.name for d in result[0].all_deps]
        assert "github.com/gin-gonic/gin" in names

    def test_handles_invalid_json_gracefully(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "package.json", "{ invalid json }")
        result = self.parser.parse(tmp_path, [f])
        # Should not raise — may produce empty result
        assert isinstance(result, list)


# ---------------------------------------------------------------------------
# DocumentationDetector
# ---------------------------------------------------------------------------


class TestDocumentationDetector:
    def setup_method(self) -> None:
        self.detector = DocumentationDetector()

    def test_finds_readme(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "README.md", "# My Project\n\nDescription here.\n")
        doc = self.detector.detect([f], tmp_path)
        assert doc.readme_path is not None
        assert doc.readme_content is not None
        assert "My Project" in doc.readme_content

    def test_finds_changelog(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "CHANGELOG.md", "# Changelog\n\n## 1.0.0\n")
        doc = self.detector.detect([f], tmp_path)
        assert doc.changelog_path is not None

    def test_finds_license(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "LICENSE", "MIT License\n")
        doc = self.detector.detect([f], tmp_path)
        assert doc.license_path is not None

    def test_finds_architecture_doc(self, tmp_path: Path) -> None:
        arch = tmp_path / "docs"
        arch.mkdir()
        p = arch / "architecture.md"
        p.write_text("# Architecture\n")
        f = FileInfo(
            path=p,
            relative_path=Path("docs/architecture.md"),
            size_bytes=20,
            extension=".md",
            is_binary=False,
            content="# Architecture\n",
            line_count=1,
        )
        doc = self.detector.detect([f], tmp_path)
        assert len(doc.architecture_docs) > 0

    def test_no_docs_returns_empty_documentation(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "main.py", "print('hi')")
        doc = self.detector.detect([f], tmp_path)
        assert doc.readme_path is None
        assert doc.changelog_path is None
