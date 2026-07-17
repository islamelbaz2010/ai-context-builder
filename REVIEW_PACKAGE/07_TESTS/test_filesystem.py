"""Tests for the FileSystemReader."""

from __future__ import annotations

from pathlib import Path

import pytest
from ai_context_builder.config.settings import Settings
from ai_context_builder.infrastructure.filesystem import FileSystemReader


@pytest.fixture()
def fs_reader() -> FileSystemReader:
    return FileSystemReader(Settings().scan)


# ---------------------------------------------------------------------------
# Project discovery
# ---------------------------------------------------------------------------


class TestProjectDiscovery:
    def test_discovers_single_python_project(
        self, fs_reader: FileSystemReader, tmp_path: Path
    ) -> None:
        proj = tmp_path / "my-api"
        proj.mkdir()
        (proj / "main.py").write_text("print('hello')")
        (proj / "requirements.txt").write_text("flask")

        found = fs_reader.discover_projects(tmp_path)
        assert any("my-api" in str(p) for p in found)

    def test_discovers_multiple_projects(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        for name in ("project-a", "project-b", "project-c"):
            d = tmp_path / name
            d.mkdir()
            (d / "package.json").write_text('{"name":"' + name + '"}')

        found = fs_reader.discover_projects(tmp_path)
        assert len(found) == 3

    def test_does_not_recurse_into_node_modules(
        self, fs_reader: FileSystemReader, tmp_path: Path
    ) -> None:
        proj = tmp_path / "my-app"
        proj.mkdir()
        (proj / "package.json").write_text('{"name":"my-app"}')
        nm = proj / "node_modules" / "react"
        nm.mkdir(parents=True)
        (nm / "package.json").write_text('{"name":"react"}')

        found = fs_reader.discover_projects(tmp_path)
        paths = [str(p) for p in found]
        # Should find my-app but NOT node_modules/react
        assert any("my-app" in p for p in paths)
        assert not any("node_modules" in p for p in paths)

    def test_respects_max_depth(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        deep = tmp_path
        for level in range(10):
            deep = deep / f"level{level}"
            deep.mkdir()
        (deep / "package.json").write_text('{"name":"deep"}')

        found = fs_reader.discover_projects(tmp_path, max_depth=3)
        assert len(found) == 0  # too deep


# ---------------------------------------------------------------------------
# File walking
# ---------------------------------------------------------------------------


class TestWalkProject:
    def test_walks_all_text_files(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        (tmp_path / "main.py").write_text("x = 1")
        (tmp_path / "README.md").write_text("# hi")
        src = tmp_path / "src"
        src.mkdir()
        (src / "utils.py").write_text("def f(): pass")

        files = list(fs_reader.walk_project(tmp_path))
        names = [f.name for f in files]
        assert "main.py" in names
        assert "README.md" in names
        assert "utils.py" in names

    def test_ignores_hidden_dirs(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        hidden = tmp_path / ".hidden_dir"
        hidden.mkdir()
        (hidden / "secret.py").write_text("password = '123'")
        (tmp_path / "main.py").write_text("x = 1")

        files = list(fs_reader.walk_project(tmp_path))
        names = [f.name for f in files]
        assert "main.py" in names
        assert "secret.py" not in names

    def test_ignores_configured_dirs(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        nm = tmp_path / "node_modules"
        nm.mkdir()
        (nm / "react" / "index.js").mkdir(parents=True, exist_ok=False)
        # Actually create a file
        (nm / "dep.js").write_text("module.exports = {};")
        (tmp_path / "app.js").write_text("console.log(1)")

        files = list(fs_reader.walk_project(tmp_path))
        names = [f.name for f in files]
        assert "app.js" in names
        assert "dep.js" not in names


# ---------------------------------------------------------------------------
# File info reading
# ---------------------------------------------------------------------------


class TestReadFileInfo:
    def test_reads_text_file(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        p = tmp_path / "main.py"
        p.write_text("print('hello')\n")
        info = fs_reader.read_file_info(p, tmp_path)
        assert info is not None
        assert info.content is not None
        assert "hello" in info.content
        assert info.line_count == 2
        assert not info.is_binary

    def test_handles_nonexistent_file(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        p = tmp_path / "nonexistent.py"
        info = fs_reader.read_file_info(p, tmp_path)
        assert info is None

    def test_respects_size_limit(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        p = tmp_path / "large.py"
        # Write 2MB of content
        p.write_text("x = 1\n" * 300_000)
        info = fs_reader.read_file_info(p, tmp_path, max_size_kb=100)
        assert info is not None
        assert info.content is None  # too large to read

    def test_detects_binary_extension(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        p = tmp_path / "image.png"
        p.write_bytes(b"\x89PNG\r\n\x1a\n")
        info = fs_reader.read_file_info(p, tmp_path)
        assert info is not None
        assert info.is_binary

    def test_relative_path(self, fs_reader: FileSystemReader, tmp_path: Path) -> None:
        sub = tmp_path / "src"
        sub.mkdir()
        p = sub / "utils.py"
        p.write_text("def f(): pass\n")
        info = fs_reader.read_file_info(p, tmp_path)
        assert info is not None
        assert str(info.relative_path) == "src/utils.py"
