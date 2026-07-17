"""File-system adapter — walks directories, reads files, discovers projects."""

from __future__ import annotations

import logging
import os
import threading
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

import chardet
import pathspec
from pathspec.pattern import Pattern

from ..config.settings import ScanConfig
from ..domain.entities import FileInfo
from ..domain.interfaces import IFileSystemReader
from ..domain.references import Pointer

logger = logging.getLogger(__name__)

# Extensions that are almost certainly plain text
TEXT_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".py",
        ".pyi",
        ".pyx",
        ".js",
        ".mjs",
        ".cjs",
        ".jsx",
        ".ts",
        ".tsx",
        ".d.ts",
        ".java",
        ".kt",
        ".kts",
        ".groovy",
        ".go",
        ".rs",
        ".rb",
        ".rake",
        ".php",
        ".c",
        ".cc",
        ".cpp",
        ".cxx",
        ".h",
        ".hh",
        ".hpp",
        ".cs",
        ".swift",
        ".dart",
        ".scala",
        ".ex",
        ".exs",
        ".hs",
        ".r",
        ".R",
        ".lua",
        ".vim",
        ".html",
        ".htm",
        ".xhtml",
        ".css",
        ".scss",
        ".sass",
        ".less",
        ".vue",
        ".svelte",
        ".json",
        ".jsonc",
        ".json5",
        ".yaml",
        ".yml",
        ".toml",
        ".xml",
        ".xsl",
        ".xsd",
        ".dtd",
        ".md",
        ".mdx",
        ".markdown",
        ".txt",
        ".rst",
        ".adoc",
        ".sh",
        ".bash",
        ".zsh",
        ".fish",
        ".ps1",
        ".bat",
        ".cmd",
        ".sql",
        ".graphql",
        ".gql",
        ".proto",
        ".tf",
        ".hcl",
        ".lock",
        ".cfg",
        ".ini",
        ".conf",
        ".properties",
        ".env",
        ".env.example",
        ".env.template",
        ".gitignore",
        ".gitattributes",
        ".editorconfig",
        ".dockerfile",
        ".makefile",
        ".mod",
        ".sum",  # Go modules
        ".csproj",
        ".fsproj",
        ".vbproj",  # .NET
    }
)

BINARY_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".bmp",
        ".ico",
        ".webp",
        ".avif",
        ".svg",
        ".pdf",
        ".docx",
        ".xlsx",
        ".pptx",
        ".odt",
        ".mp3",
        ".mp4",
        ".wav",
        ".avi",
        ".mov",
        ".mkv",
        ".webm",
        ".zip",
        ".tar",
        ".gz",
        ".bz2",
        ".xz",
        ".7z",
        ".rar",
        ".exe",
        ".dll",
        ".so",
        ".dylib",
        ".class",
        ".pyc",
        ".pyo",
        ".woff",
        ".woff2",
        ".ttf",
        ".eot",
        ".otf",
        ".sqlite",
        ".db",
        ".dat",
        ".bin",
        ".o",
        ".a",
    }
)

# Files that are strong project-root indicators
PROJECT_INDICATORS: tuple[str, ...] = (
    ".git",
    "package.json",
    "requirements.txt",
    "setup.py",
    "pyproject.toml",
    "Pipfile",
    "go.mod",
    "Cargo.toml",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "composer.json",
    "Gemfile",
    "pubspec.yaml",
    "CMakeLists.txt",
    "Package.swift",
    "mix.exs",
    "stack.yaml",
    "deno.json",
    "deno.jsonc",
    "bun.lockb",
)


# EXE-020: chunk large files into this many lines per chunk
_CHUNK_LINES = 200
# EXE-020: read oversized files up to this multiplier of max_size_kb for chunking
_CHUNK_READ_MULTIPLIER = 4


class FileSystemReader(IFileSystemReader):
    def __init__(self, config: ScanConfig) -> None:
        self._config = config
        self._spec: pathspec.PathSpec[Pattern] | None = None
        # EXE-020: per-thread counter so parallel workers do not share mutable state
        self._ptr_local = threading.local()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @property
    def _ignore_spec(self) -> pathspec.PathSpec[Pattern]:
        spec = self._spec
        if spec is None:
            spec = pathspec.PathSpec.from_lines("gitwildmatch", self._config.ignore_file_patterns)
            self._spec = spec
        return spec

    def _should_ignore_dir(self, name: str) -> bool:
        if name in self._config.ignore_dirs:
            return True
        # Hidden dirs are ignored unless explicitly allowed
        if name.startswith(".") and name not in self._config.semi_hidden_allowed:
            return True
        return False

    def _should_ignore_file(self, relative: str) -> bool:
        return self._ignore_spec.match_file(relative)

    # ------------------------------------------------------------------
    # IFileSystemReader
    # ------------------------------------------------------------------

    def discover_projects(self, root: Path, max_depth: int = 5) -> list[Path]:
        """BFS-style discovery — a directory is a project when it has ≥1 indicator."""
        projects: list[Path] = []
        self._discover_recursive(root, root, 0, max_depth, projects)
        return sorted(projects)

    def _discover_recursive(
        self,
        path: Path,
        root: Path,
        depth: int,
        max_depth: int,
        acc: list[Path],
    ) -> bool:
        """Return True if *path* was added as a project (prevents double-counting children)."""
        if depth > max_depth:
            return False

        if self._should_ignore_dir(path.name) and path != root:
            return False

        score = self._project_score(path)
        if score > 0:
            acc.append(path)
            return True

        try:
            entries = sorted(path.iterdir())
        except PermissionError:
            logger.debug("Permission denied: %s", path)
            return False

        for entry in entries:
            if entry.is_dir() and not self._should_ignore_dir(entry.name):
                self._discover_recursive(entry, root, depth + 1, max_depth, acc)

        return False

    def _project_score(self, path: Path) -> int:
        return sum(1 for ind in PROJECT_INDICATORS if (path / ind).exists())

    def walk_project(self, root: Path) -> Iterator[Path]:
        """Yield files under *root*, respecting ignore rules."""
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            current = Path(dirpath)

            # Prune directories in-place so os.walk doesn't descend into them
            dirnames[:] = [d for d in dirnames if not self._should_ignore_dir(d)]
            dirnames.sort()

            for filename in sorted(filenames):
                file_path = current / filename
                try:
                    relative = str(file_path.relative_to(root))
                    if not self._should_ignore_file(relative):
                        yield file_path
                except ValueError:
                    pass
                except Exception as exc:
                    logger.debug("Skipping %s: %s", file_path, exc)

    def read_file_info(self, path: Path, root: Path, max_size_kb: int = 500) -> FileInfo | None:
        """Return FileInfo for *path*.  Returns None on unrecoverable error."""
        try:
            stat = path.stat()
        except OSError as exc:
            logger.debug("stat failed for %s: %s", path, exc)
            return None

        size = stat.st_size
        ext = path.suffix.lower()

        try:
            relative = path.relative_to(root)
        except ValueError:
            relative = Path(path.name)

        is_binary = ext in BINARY_EXTENSIONS
        content: str | None = None
        line_count = 0

        chunks: list[str] = []
        chunk_pointers: list[Pointer] = []

        if not is_binary and size <= max_size_kb * 1024:
            try:
                raw = path.read_bytes()
                # Fast ASCII check before running chardet
                try:
                    content = raw.decode("utf-8")
                except UnicodeDecodeError:
                    detected = chardet.detect(raw[:4096])  # sample for speed
                    encoding = detected.get("encoding") or "latin-1"
                    content = raw.decode(encoding, errors="replace")
                line_count = content.count("\n") + 1
            except OSError as exc:
                logger.debug("Cannot read %s: %s", path, exc)
                is_binary = True
        elif not is_binary and size <= max_size_kb * _CHUNK_READ_MULTIPLIER * 1024:
            # EXE-020: file exceeds max but is readable for chunking
            try:
                raw = path.read_bytes()
                try:
                    full_text = raw.decode("utf-8")
                except UnicodeDecodeError:
                    detected = chardet.detect(raw[:4096])
                    encoding = detected.get("encoding") or "latin-1"
                    full_text = raw.decode(encoding, errors="replace")
                line_count = full_text.count("\n") + 1
                chunks, chunk_pointers = self._make_chunk_pointers(full_text, str(relative))
            except OSError as exc:
                logger.debug("Cannot read %s for chunking: %s", path, exc)

        return FileInfo(
            path=path,
            relative_path=relative,
            size_bytes=size,
            extension=ext,
            is_binary=is_binary,
            content=content,
            line_count=line_count,
            chunks=chunks,
            chunk_pointers=chunk_pointers,
        )

    def _make_chunk_pointers(
        self, text: str, relative_path: str
    ) -> tuple[list[str], list[Pointer]]:
        """Split *text* into _CHUNK_LINES-line chunks and create Pointer records (EXE-020)."""
        lines = text.splitlines()
        date_prefix = datetime.now(UTC).strftime("%Y-%m-%d")
        result_chunks: list[str] = []
        result_ptrs: list[Pointer] = []
        seq: int = getattr(self._ptr_local, "seq", 0)
        for start in range(0, len(lines), _CHUNK_LINES):
            end = min(start + _CHUNK_LINES, len(lines))
            chunk_text = "\n".join(lines[start:end])
            result_chunks.append(chunk_text)
            seq += 1
            ptr_id = f"PTR-{date_prefix}-{seq:03d}"
            result_ptrs.append(
                Pointer(
                    id=ptr_id,
                    path=relative_path,
                    line_range=f"{start + 1}-{end}",
                )
            )
        self._ptr_local.seq = seq
        return result_chunks, result_ptrs
