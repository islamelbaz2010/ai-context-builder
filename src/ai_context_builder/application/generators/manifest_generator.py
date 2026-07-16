"""MANIFEST.json generator — machine-readable project descriptor."""

from __future__ import annotations

import json
from pathlib import Path

from ...domain.entities import Project


class ManifestGenerator:
    def generate(self, project: Project) -> str:
        ts = project.tech_stack
        git = project.git_info
        doc = project.documentation

        manifest = {
            "schema_version": "2.2",
            "name": project.name,
            "root_path": str(project.root_path),
            "scanned_at": project.scanned_at.isoformat(),
            "scan_duration_seconds": round(project.scan_duration_seconds, 3),
            "statistics": {
                "file_count": project.file_count,
                "total_size_bytes": project.total_size_bytes,
                "total_size_kb": round(project.total_size_kb, 2),
                "total_dependencies": project.total_dependencies,
            },
            "tech_stack": {
                "primary_language": ts.primary_language.value if ts.primary_language else None,
                "languages": [l.value for l in ts.languages],
                "language_file_counts": ts.language_file_counts,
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
            "documentation": {
                "has_readme": doc.readme_path is not None,
                "readme_file": doc.readme_path.name if doc.readme_path else None,
                "has_changelog": doc.changelog_path is not None,
                "has_contributing": doc.contributing_path is not None,
                "has_license": doc.license_path is not None,
                "architecture_doc_count": len(doc.architecture_docs),
                "api_doc_count": len(doc.api_docs),
                "other_doc_count": len(doc.other_docs),
                "knowledge_doc_count": len(doc.knowledge_docs),
                "knowledge_categories": sorted(
                    {kd.category.value for kd in doc.knowledge_docs}
                ),
            },
            "knowledge": {
                "has_mission": bool(project.knowledge_context.mission),
                "has_vision": bool(project.knowledge_context.vision),
                "has_architecture": bool(project.knowledge_context.architecture_overview),
                "has_roadmap": bool(project.knowledge_context.next_priorities),
                "has_decisions": bool(project.knowledge_context.decisions),
                "decision_count": len(project.knowledge_context.decisions),
                "domain_concept_count": len(project.knowledge_context.domain_concepts),
                "confidence": project.knowledge_context.confidence.value,
            },
            "dependencies": [
                {
                    "source_file": ds.source_file,
                    "package_manager": ds.package_manager.value if ds.package_manager else None,
                    "production_count": len(ds.production),
                    "dev_count": len(ds.development),
                    "production": [
                        {"name": d.name, "version": d.version} for d in ds.production
                    ],
                    "development": [
                        {"name": d.name, "version": d.version} for d in ds.development
                    ],
                }
                for ds in project.dependency_sets
            ],
            "important_files": [
                {
                    "path": str(f.relative_path),
                    "size_bytes": f.size_bytes,
                    "lines": f.line_count,
                    "is_binary": f.is_binary,
                }
                for f in project.important_files
            ],
            "errors": project.errors,
        }

        return json.dumps(manifest, indent=2, ensure_ascii=False, default=str)
