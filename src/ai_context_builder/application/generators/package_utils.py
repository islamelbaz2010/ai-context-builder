"""Shared helpers for the AI Package generators.

Implements token counting, input checksums, and repo-type classification per
08_FINAL_AI_PACKAGE_SPECIFICATION.md and AI_PACKAGE_EXECUTION_SPEC.md.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from ...config.settings import ScanConfig
from ...domain.entities import Project, RepoType


def token_count(text: str) -> int:
    """Return the declared token estimate: characters / 4, rounded up."""
    return max(1, -(-len(text) // 4)) if text else 0


def input_checksum(project: Project) -> str:
    """Deterministic checksum over all scanned file relative paths and contents.

    Excludes binary files and non-readable content. Used by MANIFEST.json so
    regeneration necessity is decidable (EP-14).
    """
    sha = hashlib.sha256()
    for info in sorted(project.all_files, key=lambda f: str(f.relative_path)):
        if info.is_binary or info.content is None:
            sha.update(f"B:{info.relative_path}\n".encode())
        else:
            sha.update(f"T:{info.relative_path}\n".encode())
            sha.update(info.content.encode())
            sha.update(b"\n")
    return sha.hexdigest()[:32]


def repo_size_profile(file_count: int) -> str:
    """Small / medium / large bucket used for budget ceilings."""
    if file_count < 100:
        return "small"
    if file_count < 500:
        return "medium"
    return "large"


_BUDGETS: dict[str, dict[str, int]] = {
    "small": {
        "PROJECT_BRIEF.md": 3000,
        "SYSTEM_MAP.md": 4000,
        "DECISIONS.md": 3000,
        "SOURCE_INDEX.md": 1000,
        "PORTFOLIO_BRIEF.md": 6000,
    },
    "medium": {
        "PROJECT_BRIEF.md": 6000,
        "SYSTEM_MAP.md": 8000,
        "DECISIONS.md": 5000,
        "SOURCE_INDEX.md": 2500,
        "PORTFOLIO_BRIEF.md": 6000,
    },
    "large": {
        "PROJECT_BRIEF.md": 10000,
        "SYSTEM_MAP.md": 14000,
        "DECISIONS.md": 5000,
        "SOURCE_INDEX.md": 4000,
        "PORTFOLIO_BRIEF.md": 6000,
    },
}


def budget_for(filename: str, file_count: int) -> int:
    """Return the token ceiling for a context-bearing file."""
    return _BUDGETS[repo_size_profile(file_count)].get(filename, 0)


def token_header(filename: str, text: str, file_count: int) -> str:
    """Return the `<!-- tokens: N / budget B -->` declaration required by §13."""
    measured = token_count(text)
    ceiling = budget_for(filename, file_count)
    return f"<!-- tokens: {measured} / budget {ceiling} -->"


def _is_code_project(project: Project) -> bool:
    """True when the project has source files or dependency/package manifests."""
    if project.dependency_sets:
        return True
    code_exts = {
        ".py",
        ".js",
        ".ts",
        ".tsx",
        ".go",
        ".rs",
        ".java",
        ".rb",
        ".php",
        ".c",
        ".cpp",
    }
    for info in project.all_files:
        if info.extension.lower() in code_exts:
            return True
    return False


def _is_data_content_repo(project: Project) -> bool:
    """Heuristic for data/content repositories: mostly data files, few docs."""
    data_exts = {".csv", ".json", ".jsonl", ".parquet", ".xml", ".yaml", ".yml", ".md"}
    data_files = sum(1 for f in project.all_files if f.extension.lower() in data_exts)
    code_files = sum(
        1 for f in project.all_files if f.extension.lower() in {".py", ".js", ".ts", ".go", ".rs"}
    )
    return data_files > code_files and data_files > 5


def _is_library(project: Project) -> bool:
    """Detect library/package profile from packaging metadata."""
    root = project.root_path
    indicators = [
        "setup.py",
        "setup.cfg",
        "pyproject.toml",
        "Cargo.toml",
        "package.json",
        "go.mod",
        "composer.json",
        "Gemfile",
        "pubspec.yaml",
    ]
    for name in indicators:
        path = root / name
        if path.exists():
            text = path.read_text(encoding="utf-8", errors="ignore")
            if name == "pyproject.toml":
                if re.search(r"name\s*=\s*\\?['\"]", text) and (
                    re.search(r"\[project\.scripts\]", text)
                    or "classifiers" in text.lower()
                    or re.search(r"\[tool\.setuptools\.packages\.find\]", text)
                ):
                    return True
            if name == "package.json":
                # package.json with main/module/exports is a library indicator
                if re.search(r'"(main|module|exports)"', text):
                    return True
                # but if it also has next/react scripts, treat as product
                if '"next"' in text and '"dev"' in text:
                    return False
            if name in ("setup.py", "Cargo.toml", "composer.json", "Gemfile", "pubspec.yaml"):
                return True
    return False


def _is_documentation_corpus(project: Project) -> bool:
    """Documentation/governance corpus: mostly markdown prose, no code."""
    if project.all_files and not _is_code_project(project):
        md_files = sum(
            1 for f in project.all_files if f.extension.lower() in {".md", ".rst", ".adoc"}
        )
        all_files = len(project.all_files)
        if all_files and md_files / all_files > 0.5:
            return True
    return False


def classify_repo(project: Project) -> tuple[RepoType, str]:
    """Classify a project and return (RepoType, evidence string)."""
    if _is_documentation_corpus(project):
        return (
            RepoType.DOC_CORPUS,
            "No code files; repository is dominated by markdown/rst documents",
        )
    # A repository with executable code and/or dependency manifests is a product/service
    # unless it is explicitly a publishable library. Data files/docs must not override this.
    if _is_code_project(project):
        return RepoType.PRODUCT_SERVICE, "Source files and/or dependency manifests present"
    if _is_library(project):
        return RepoType.LIBRARY, "Packaging metadata indicates a distributable library/package"
    if _is_data_content_repo(project):
        return (
            RepoType.DATA_CONTENT,
            "Repository contains mostly data files and few source-code files",
        )
    return RepoType.UNKNOWN, "Unable to determine repo type from scanned files"


def is_prohibited_dir(name: str, config: ScanConfig) -> bool:
    """Check whether a directory name is on the prohibition list."""
    if name in config.ignore_dirs:
        return True
    if name.startswith(".") and name not in config.semi_hidden_allowed:
        return True
    return False


def is_prohibited_file(relative: Path) -> bool:
    """Check whether a file is vendored/generated/build output by path convention."""
    rel = str(relative).lower()
    prohibited_patterns = (
        "node_modules/",
        ".next/",
        "dist/",
        "build/",
        "out/",
        ".output/",
        "vendor/",
        "target/",
        ".svelte-kit/",
        "__pycache__/",
        ".pytest_cache/",
        ".mypy_cache/",
        ".ruff_cache/",
        "storybook-static/",
        ".turbo/",
        ".vercel/",
        ".serverless/",
        "coverage/",
    )
    for pat in prohibited_patterns:
        if pat in rel:
            return True
    return False
