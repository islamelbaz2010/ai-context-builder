"""Shared pytest fixtures."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_context_builder.config.settings import Settings
from ai_context_builder.domain.entities import (
    Dependency,
    DependencySet,
    Documentation,
    FileInfo,
    GitInfo,
    Language,
    PackageManager,
    Project,
    TechStack,
)


# ---------------------------------------------------------------------------
# Fixture: minimal Settings
# ---------------------------------------------------------------------------


@pytest.fixture()
def default_settings() -> Settings:
    return Settings()


# ---------------------------------------------------------------------------
# Fixtures: file trees (tmp_path based)
# ---------------------------------------------------------------------------


@pytest.fixture()
def python_project(tmp_path: Path) -> Path:
    """Minimal Python/FastAPI project on disk."""
    (tmp_path / "main.py").write_text(
        'from fastapi import FastAPI\napp = FastAPI()\n\n@app.get("/")\ndef root(): return {"hello": "world"}\n'
    )
    (tmp_path / "requirements.txt").write_text(
        "fastapi>=0.100\nuvicorn[standard]>=0.22\nhttpx>=0.24\n"
    )
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname = "my-api"\nversion = "0.1.0"\n'
    )
    readme = tmp_path / "README.md"
    readme.write_text(
        "# My API\n\nA FastAPI application for demonstration purposes.\n"
    )
    tests_dir = tmp_path / "tests"
    tests_dir.mkdir()
    (tests_dir / "test_main.py").write_text(
        "from fastapi.testclient import TestClient\nfrom main import app\n"
        "client = TestClient(app)\n\ndef test_root():\n    r = client.get('/')\n    assert r.status_code == 200\n"
    )
    (tmp_path / "Dockerfile").write_text(
        "FROM python:3.11-slim\nWORKDIR /app\nCOPY . .\nRUN pip install -r requirements.txt\nCMD [\"uvicorn\", \"main:app\"]\n"
    )
    return tmp_path


@pytest.fixture()
def node_project(tmp_path: Path) -> Path:
    """Minimal Next.js project on disk."""
    pkg = {
        "name": "my-next-app",
        "version": "1.0.0",
        "dependencies": {
            "next": "14.0.0",
            "react": "18.2.0",
            "react-dom": "18.2.0",
        },
        "devDependencies": {
            "typescript": "5.0.0",
            "jest": "29.0.0",
            "@types/react": "18.0.0",
        },
    }
    (tmp_path / "package.json").write_text(json.dumps(pkg, indent=2))
    (tmp_path / "next.config.js").write_text("/** @type {import('next').NextConfig} */\nmodule.exports = {};\n")
    (tmp_path / "tsconfig.json").write_text('{"compilerOptions": {"strict": true}}\n')
    (tmp_path / "README.md").write_text("# My Next App\n\nA Next.js application.\n")
    src = tmp_path / "src" / "app"
    src.mkdir(parents=True)
    (src / "page.tsx").write_text("export default function Home() { return <h1>Hello</h1>; }\n")
    (src / "layout.tsx").write_text("export default function Layout({children}: any) { return children; }\n")
    return tmp_path


@pytest.fixture()
def go_project(tmp_path: Path) -> Path:
    """Minimal Go project on disk."""
    (tmp_path / "go.mod").write_text(
        "module github.com/example/myapp\n\ngo 1.21\n\n"
        "require (\n\tgithub.com/gin-gonic/gin v1.9.1\n\tgithub.com/stretchr/testify v1.8.4 // indirect\n)\n"
    )
    (tmp_path / "main.go").write_text(
        'package main\n\nimport "github.com/gin-gonic/gin"\n\nfunc main() {\n\tr := gin.Default()\n\tr.Run()\n}\n'
    )
    (tmp_path / "README.md").write_text("# My Go App\n\nA Gin web server.\n")
    return tmp_path


# ---------------------------------------------------------------------------
# Fixtures: domain entities
# ---------------------------------------------------------------------------


@pytest.fixture()
def sample_file_info(tmp_path: Path) -> FileInfo:
    f = tmp_path / "main.py"
    f.write_text("print('hello')\n")
    return FileInfo(
        path=f,
        relative_path=Path("main.py"),
        size_bytes=f.stat().st_size,
        extension=".py",
        is_binary=False,
        content="print('hello')\n",
        line_count=1,
    )


@pytest.fixture()
def sample_project(tmp_path: Path) -> Project:
    proj = Project(
        name="test-project",
        root_path=tmp_path,
    )
    proj.tech_stack = TechStack(
        primary_language=Language.PYTHON,
        languages=[Language.PYTHON],
        package_managers=[PackageManager.PIP],
    )
    proj.git_info = GitInfo(
        is_git_repo=True,
        current_branch="main",
        total_commits=42,
        last_commit_hash="abc1234",
        last_commit_message="feat: initial commit",
    )
    proj.dependency_sets = [
        DependencySet(
            source_file="requirements.txt",
            package_manager=PackageManager.PIP,
            production=[
                Dependency(name="fastapi", version=">=0.100"),
                Dependency(name="uvicorn", version=">=0.22"),
            ],
        )
    ]
    proj.documentation = Documentation(
        readme_path=tmp_path / "README.md",
        readme_content="# Test Project\n\nA test project for AI Context Builder.\n",
    )
    proj.file_count = 10
    proj.total_size_bytes = 4096
    return proj
