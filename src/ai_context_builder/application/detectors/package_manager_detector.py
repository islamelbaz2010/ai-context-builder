"""Package manager detector — identifies toolchain from lock/manifest files."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from ...domain.entities import FileInfo, PackageManager, TechStack

logger = logging.getLogger(__name__)

# Filename → PackageManager (order matters: more specific first)
FILE_MAP: list[tuple[str, PackageManager]] = [
    ("bun.lockb", PackageManager.BUN),
    ("bun.lock", PackageManager.BUN),
    ("pnpm-lock.yaml", PackageManager.PNPM),
    ("yarn.lock", PackageManager.YARN),
    ("package-lock.json", PackageManager.NPM),
    ("package.json", PackageManager.NPM),  # fallback if no lock
    ("uv.lock", PackageManager.UV),
    ("Pipfile.lock", PackageManager.PIPENV),
    ("Pipfile", PackageManager.PIPENV),
    ("poetry.lock", PackageManager.POETRY),
    ("pyproject.toml", None),  # handled separately — could be Poetry or pip
    ("requirements.txt", PackageManager.PIP),
    ("Cargo.lock", PackageManager.CARGO),
    ("Cargo.toml", PackageManager.CARGO),
    ("go.sum", PackageManager.GO_MOD),
    ("go.mod", PackageManager.GO_MOD),
    ("pom.xml", PackageManager.MAVEN),
    ("build.gradle", PackageManager.GRADLE),
    ("build.gradle.kts", PackageManager.GRADLE),
    ("composer.lock", PackageManager.COMPOSER),
    ("composer.json", PackageManager.COMPOSER),
    ("Gemfile.lock", PackageManager.BUNDLER),
    ("Gemfile", PackageManager.BUNDLER),
    ("pubspec.lock", PackageManager.PUB),
    ("pubspec.yaml", PackageManager.PUB),
    ("Package.resolved", PackageManager.SWIFT_PM),
    ("Package.swift", PackageManager.SWIFT_PM),
    ("packages.config", PackageManager.NUGET),
    ("*.csproj", PackageManager.NUGET),
    ("global.json", PackageManager.NUGET),
    ("conda-lock.yml", PackageManager.CONDA),
    ("environment.yml", PackageManager.CONDA),
    ("environment.yaml", PackageManager.CONDA),
]


class PackageManagerDetector:
    def detect(
        self, tech_stack: TechStack, files: list[FileInfo], project_path: Path
    ) -> TechStack:
        file_names = {f.path.name for f in files}
        file_map = {f.path.name: f for f in files}
        found: set[PackageManager] = set()

        # Ordered scan so more specific lock files override generic manifests
        for filename, pm in FILE_MAP:
            if pm is None:
                continue
            if filename in file_names:
                found.add(pm)

        # Special case: pyproject.toml with [tool.poetry] → Poetry
        if "pyproject.toml" in file_map:
            f = file_map["pyproject.toml"]
            if f.content:
                if "[tool.poetry]" in f.content:
                    found.add(PackageManager.POETRY)
                elif "uv" in f.content:
                    found.add(PackageManager.UV)
                else:
                    found.add(PackageManager.PIP)

        # package.json: detect Yarn/pnpm from packageManager field
        if "package.json" in file_map:
            f = file_map["package.json"]
            if f.content:
                try:
                    data = json.loads(f.content)
                    pm_field: str = data.get("packageManager", "")
                    if pm_field.startswith("yarn"):
                        found.add(PackageManager.YARN)
                    elif pm_field.startswith("pnpm"):
                        found.add(PackageManager.PNPM)
                    elif pm_field.startswith("bun"):
                        found.add(PackageManager.BUN)
                except (json.JSONDecodeError, ValueError):
                    pass

        # If we only have package.json and no lock, keep NPM but note uncertainty
        if PackageManager.NPM in found:
            has_other_js_pm = found & {PackageManager.YARN, PackageManager.PNPM, PackageManager.BUN}
            if has_other_js_pm:
                found.discard(PackageManager.NPM)

        tech_stack.package_managers = sorted(found, key=lambda x: x.value)
        return tech_stack
