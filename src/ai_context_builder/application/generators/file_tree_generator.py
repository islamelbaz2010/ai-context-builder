"""FILE_TREE.md generator — visual directory tree respecting ignore rules."""

from __future__ import annotations

import os
from pathlib import Path

from ...config.settings import ScanConfig


class FileTreeGenerator:
    def __init__(self, config: ScanConfig) -> None:
        self._config = config

    def generate(self, project_path: Path) -> str:
        lines: list[str] = [f"# File Tree\n", f"`{project_path.name}/`\n"]
        self._walk(project_path, project_path, "", lines, depth=0)
        return "\n".join(lines)

    def _walk(
        self,
        path: Path,
        root: Path,
        prefix: str,
        lines: list[str],
        depth: int,
    ) -> None:
        if depth > 8:
            return

        try:
            entries = sorted(path.iterdir(), key=lambda e: (e.is_file(), e.name.lower()))
        except PermissionError:
            return

        dirs = [e for e in entries if e.is_dir() and not self._ignore_dir(e.name)]
        files = [e for e in entries if e.is_file() and not self._ignore_file(e.name)]
        items = dirs + files

        for i, entry in enumerate(items):
            is_last = i == len(items) - 1
            connector = "└── " if is_last else "├── "
            extension = "    " if is_last else "│   "

            if entry.is_dir():
                lines.append(f"{prefix}{connector}{entry.name}/")
                self._walk(entry, root, prefix + extension, lines, depth + 1)
            else:
                size_str = self._human_size(entry.stat().st_size)
                lines.append(f"{prefix}{connector}{entry.name}  ({size_str})")

    def _ignore_dir(self, name: str) -> bool:
        return name in self._config.ignore_dirs or (
            name.startswith(".") and name not in self._config.semi_hidden_allowed
        )

    def _ignore_file(self, name: str) -> bool:
        # Simple hidden-file filter; full pathspec match is done in filesystem.py
        return name.startswith(".")

    @staticmethod
    def _human_size(size: int) -> str:
        if size < 1024:
            return f"{size} B"
        if size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size / (1024 * 1024):.1f} MB"
