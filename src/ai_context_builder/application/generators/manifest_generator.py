"""MANIFEST.json generator — deterministic substrate of the AI Package."""

from __future__ import annotations

import json
from collections import Counter

from ...domain.entities import Project
from .package_utils import (
    budget_for,
    input_checksum,
    repo_size_profile,
    token_count,
)


class ManifestGenerator:
    """Emit a spec-compliant MANIFEST.json.

    Per AI_PACKAGE_EXECUTION_SPEC.md # FILE 1:
    - machine-only, never context-bearing
    - reproducible from the same input checksum
    - excludes vendored/generated content from counts
    - records full dependency pin list (only place it lives)
    - records repo-type classification with evidence
    - records per-file token counts and budgets for the generated package
    """

    def generate(
        self,
        project: Project,
        package_files: dict[str, str] | None = None,
    ) -> str:
        package_files = package_files or {}
        ts = project.tech_stack
        git = project.git_info

        # Stats exclude prohibited directories already pruned by FileSystemReader
        language_counts: Counter[str] = Counter()
        for info in project.all_files:
            ext = info.extension.lstrip(".") or "none"
            language_counts[ext] += 1

        dependency_pins: list[dict[str, object]] = []
        for ds in project.dependency_sets:
            entry: dict[str, object] = {
                "source_file": ds.source_file,
                "package_manager": ds.package_manager.value if ds.package_manager else None,
            }
            if ds.production:
                entry["production"] = [
                    {"name": d.name, "version": d.version} for d in ds.production
                ]
            if ds.development:
                entry["development"] = [
                    {"name": d.name, "version": d.version} for d in ds.development
                ]
            dependency_pins.append(entry)

        per_file_tokens: list[dict[str, object]] = []
        for filename, content in package_files.items():
            per_file_tokens.append(
                {
                    "path": filename,
                    "tokens": token_count(content),
                    "budget": budget_for(filename, project.file_count),
                }
            )

        manifest = {
            "package_spec": "1.0",
            "schema_version": "1.0",
            "name": project.name,
            "root_path": str(project.root_path),
            "repo_type": project.repo_type.value,
            "repo_type_evidence": project.repo_type_evidence,
            "size_profile": repo_size_profile(project.file_count),
            "scanned_at": project.scanned_at.isoformat(),
            "scan_duration_seconds": round(project.scan_duration_seconds, 3),
            "input_checksum": input_checksum(project),
            "token_measurement": "characters / 4 (rounded up)",
            "statistics": {
                "file_count": project.file_count,
                "total_size_bytes": project.total_size_bytes,
                "total_size_kb": round(project.total_size_kb, 2),
                "total_dependencies": project.total_dependencies,
                "language_counts": dict(sorted(language_counts.items())),
            },
            "tech_stack": {
                "primary_language": ts.primary_language.value if ts.primary_language else None,
                "languages": [lang.value for lang in ts.languages],
                "frameworks": [f.value for f in ts.frameworks],
                "package_managers": [p.value for p in ts.package_managers],
                "testing_frameworks": ts.testing_frameworks,
                "ci_cd": ts.ci_cd,
                "containerization": ts.containerization,
                "cloud_providers": ts.cloud_providers,
                "databases": ts.databases,
            },
            "git": {
                "is_git_repo": git.is_git_repo,
                "current_branch": git.current_branch,
                "remote_url": git.remote_url,
                "last_commit_hash": git.last_commit_hash,
                "last_commit_message": git.last_commit_message,
                "last_commit_date": (
                    git.last_commit_date.isoformat() if git.last_commit_date else None
                ),
                "total_commits": git.total_commits,
                "contributors": git.contributors,
                "tags": git.tags,
                "is_dirty": git.is_dirty,
            },
            "dependencies": dependency_pins,
            "per_file_tokens": per_file_tokens,
            "errors": project.errors,
        }

        return json.dumps(manifest, indent=2, ensure_ascii=False, default=str)
