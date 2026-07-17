"""Dependency parser — extracts production and dev deps from manifests."""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path

from ...domain.entities import Dependency, DependencySet, FileInfo, PackageManager
from ...domain.interfaces import IDependencyParser

logger = logging.getLogger(__name__)


class DependencyParser(IDependencyParser):
    def parse(self, project_path: Path, files: list[FileInfo]) -> list[DependencySet]:
        file_map = {f.path.name: f for f in files}
        result: list[DependencySet] = []

        parsers = [
            ("package.json", self._parse_package_json),
            ("requirements.txt", self._parse_requirements),
            ("Pipfile", self._parse_pipfile),
            ("pyproject.toml", self._parse_pyproject),
            ("go.mod", self._parse_go_mod),
            ("Cargo.toml", self._parse_cargo),
            ("Gemfile", self._parse_gemfile),
            ("composer.json", self._parse_composer),
            ("pubspec.yaml", self._parse_pubspec),
            ("pom.xml", self._parse_pom),
        ]

        for filename, parser_fn in parsers:
            if filename in file_map and file_map[filename].content:
                try:
                    ds = parser_fn(file_map[filename])
                    if ds and ds.total_count > 0:
                        result.append(ds)
                except Exception as exc:
                    logger.debug("Failed to parse %s: %s", filename, exc)

        return result

    # ------------------------------------------------------------------
    # Parsers
    # ------------------------------------------------------------------

    def _parse_package_json(self, file: FileInfo) -> DependencySet:
        data = json.loads(file.content)  # type: ignore[arg-type]
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.NPM,
        )
        for name, version in data.get("dependencies", {}).items():
            ds.production.append(Dependency(name=name, version=str(version)))
        for name, version in data.get("devDependencies", {}).items():
            ds.development.append(Dependency(name=name, version=str(version), is_dev=True))
        return ds

    def _parse_requirements(self, file: FileInfo) -> DependencySet:
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.PIP,
        )
        for line in (file.content or "").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("-r"):
                continue
            # Extract name and version: package==1.0.0, package>=1.0
            match = re.match(r"^([A-Za-z0-9_\-\.]+)\s*([><=!~^]+\s*[\d\.\*,]+)?", line)
            if match:
                name = match.group(1)
                version = (match.group(2) or "").strip() or "*"
                ds.production.append(Dependency(name=name, version=version))
        return ds

    def _parse_pipfile(self, file: FileInfo) -> DependencySet:
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.PIPENV,
        )
        content = file.content or ""
        section = None
        for line in content.splitlines():
            stripped = line.strip()
            if stripped == "[packages]":
                section = "prod"
            elif stripped == "[dev-packages]":
                section = "dev"
            elif stripped.startswith("["):
                section = None
            elif section and "=" in stripped and not stripped.startswith("#"):
                parts = stripped.split("=", 1)
                name = parts[0].strip().strip('"')
                version = parts[1].strip().strip('"')
                dep = Dependency(name=name, version=version, is_dev=(section == "dev"))
                if section == "dev":
                    ds.development.append(dep)
                else:
                    ds.production.append(dep)
        return ds

    def _parse_pyproject(self, file: FileInfo) -> DependencySet:
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.POETRY,
        )
        content = file.content or ""

        # Poetry format
        in_deps = False
        in_dev_deps = False
        for line in content.splitlines():
            stripped = line.strip()
            if stripped in ("[tool.poetry.dependencies]", "[dependencies]"):
                in_deps = True
                in_dev_deps = False
            elif stripped in (
                "[tool.poetry.dev-dependencies]",
                "[tool.poetry.group.dev.dependencies]",
                "[dev-dependencies]",
            ):
                in_deps = False
                in_dev_deps = True
            elif stripped.startswith("["):
                in_deps = False
                in_dev_deps = False
            elif (in_deps or in_dev_deps) and "=" in stripped and not stripped.startswith("#"):
                parts = stripped.split("=", 1)
                name = parts[0].strip().strip('"')
                version = parts[1].strip().strip('"').strip("'")
                if name.lower() in ("python", "python_requires"):
                    continue
                dep = Dependency(name=name, version=version, is_dev=in_dev_deps)
                if in_dev_deps:
                    ds.development.append(dep)
                else:
                    ds.production.append(dep)

        # PEP 621 format (project.dependencies list)
        if not ds.production:
            in_project_deps = False
            for line in content.splitlines():
                stripped = line.strip()
                if stripped == "[project]":
                    in_project_deps = False
                if "dependencies = [" in stripped or "dependencies=[" in stripped:
                    in_project_deps = True
                    continue
                if in_project_deps:
                    if stripped == "]":
                        in_project_deps = False
                        continue
                    name = re.sub(r'["\'\[\],]', "", stripped).split(">=")[0].split("==")[0].strip()
                    if name:
                        ds.production.append(Dependency(name=name, version="*"))

        return ds

    def _parse_go_mod(self, file: FileInfo) -> DependencySet:
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.GO_MOD,
        )
        in_require = False
        for line in (file.content or "").splitlines():
            stripped = line.strip()
            if stripped == "require (":
                in_require = True
            elif in_require and stripped == ")":
                in_require = False
            elif stripped.startswith("require ") and not stripped.endswith("("):
                # single-line require
                parts = stripped[len("require ") :].split()
                if len(parts) >= 2:
                    ds.production.append(Dependency(name=parts[0], version=parts[1]))
            elif in_require and stripped and not stripped.startswith("//"):
                parts = stripped.split()
                if len(parts) >= 2:
                    is_indirect = "// indirect" in stripped
                    ds.production.append(
                        Dependency(name=parts[0], version=parts[1], is_dev=is_indirect)
                    )
        return ds

    def _parse_cargo(self, file: FileInfo) -> DependencySet:
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.CARGO,
        )
        section = None
        for line in (file.content or "").splitlines():
            stripped = line.strip()
            if stripped == "[dependencies]":
                section = "prod"
            elif stripped in ("[dev-dependencies]", "[build-dependencies]"):
                section = "dev"
            elif stripped.startswith("["):
                section = None
            elif section and "=" in stripped and not stripped.startswith("#"):
                parts = stripped.split("=", 1)
                name = parts[0].strip()
                version = parts[1].strip().strip('"').strip("'")
                dep = Dependency(name=name, version=version, is_dev=(section == "dev"))
                if section == "dev":
                    ds.development.append(dep)
                else:
                    ds.production.append(dep)
        return ds

    def _parse_gemfile(self, file: FileInfo) -> DependencySet:
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.BUNDLER,
        )
        for line in (file.content or "").splitlines():
            stripped = line.strip()
            if stripped.startswith("#") or not stripped.startswith("gem "):
                continue
            match = re.match(r"gem\s+['\"]([^'\"]+)['\"](?:\s*,\s*['\"]([^'\"]*)['\"])?", stripped)
            if match:
                is_dev = "group: :development" in stripped or "group: :test" in stripped
                ds.production.append(
                    Dependency(name=match.group(1), version=match.group(2) or "*", is_dev=is_dev)
                )
        return ds

    def _parse_composer(self, file: FileInfo) -> DependencySet:
        data = json.loads(file.content)  # type: ignore[arg-type]
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.COMPOSER,
        )
        for name, version in data.get("require", {}).items():
            if name != "php":
                ds.production.append(Dependency(name=name, version=str(version)))
        for name, version in data.get("require-dev", {}).items():
            ds.development.append(Dependency(name=name, version=str(version), is_dev=True))
        return ds

    def _parse_pubspec(self, file: FileInfo) -> DependencySet:
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.PUB,
        )
        section = None
        for line in (file.content or "").splitlines():
            if line.startswith("dependencies:"):
                section = "prod"
            elif line.startswith("dev_dependencies:"):
                section = "dev"
            elif line.startswith(" ") and section and ":" in line:
                parts = line.strip().split(":", 1)
                name = parts[0].strip()
                version = parts[1].strip() if len(parts) > 1 else "*"
                if name and not name.startswith("#"):
                    dep = Dependency(name=name, version=version, is_dev=(section == "dev"))
                    if section == "dev":
                        ds.development.append(dep)
                    else:
                        ds.production.append(dep)
            elif not line.startswith(" "):
                section = None
        return ds

    def _parse_pom(self, file: FileInfo) -> DependencySet:
        ds = DependencySet(
            source_file=file.path.name,
            package_manager=PackageManager.MAVEN,
        )
        content = file.content or ""
        # Simple regex extraction — avoid heavy XML parse dependency
        for match in re.finditer(
            r"<dependency>.*?<groupId>([^<]+)</groupId>.*?"
            r"<artifactId>([^<]+)</artifactId>.*?"
            r"(?:<version>([^<]+)</version>)?.*?"
            r"(?:<scope>([^<]+)</scope>)?.*?</dependency>",
            content,
            re.DOTALL,
        ):
            group, artifact, version, scope = match.groups()
            name = f"{group.strip()}:{artifact.strip()}"
            is_dev = (scope or "").strip() in ("test", "provided")
            dep = Dependency(name=name, version=(version or "*").strip(), is_dev=is_dev)
            if is_dev:
                ds.development.append(dep)
            else:
                ds.production.append(dep)
        return ds
