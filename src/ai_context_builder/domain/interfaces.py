"""Abstract interfaces (ports) for the domain layer."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterator
from pathlib import Path

from .entities import (
    DependencySet,
    Documentation,
    FileInfo,
    GeneratedOutput,
    GitInfo,
    Project,
    TechStack,
)


class IFileSystemReader(ABC):
    @abstractmethod
    def discover_projects(self, root: Path, max_depth: int) -> list[Path]:
        """Return paths of discovered project roots under *root*."""

    @abstractmethod
    def walk_project(self, root: Path) -> Iterator[Path]:
        """Yield file paths inside a project, respecting ignore rules."""

    @abstractmethod
    def read_file_info(self, path: Path, root: Path, max_size_kb: int) -> FileInfo | None:
        """Return a FileInfo for *path*, or None on error."""


class IGitReader(ABC):
    @abstractmethod
    def read(self, project_path: Path) -> GitInfo:
        """Return git metadata for a project directory."""


class ILanguageDetector(ABC):
    @abstractmethod
    def detect(self, files: list[FileInfo], project_path: Path) -> TechStack:
        """Detect languages, frameworks, and package managers from file list."""


class IDependencyParser(ABC):
    @abstractmethod
    def parse(self, project_path: Path, files: list[FileInfo]) -> list[DependencySet]:
        """Parse dependency manifests and return structured dependency sets."""


class IDocumentationDetector(ABC):
    @abstractmethod
    def detect(self, files: list[FileInfo], project_path: Path) -> Documentation:
        """Find and read documentation files."""


class IOutputGenerator(ABC):
    @abstractmethod
    def generate(self, project: Project, output_dir: Path) -> GeneratedOutput:
        """Generate all output artefacts for *project* into *output_dir*."""
