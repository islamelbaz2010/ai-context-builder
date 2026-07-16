"""PROJECT_SUMMARY.md generator — human-readable narrative summary."""

from __future__ import annotations

from ...domain.entities import Project


class SummaryGenerator:
    def generate(self, project: Project) -> str:
        ts = project.tech_stack
        git = project.git_info
        doc = project.documentation

        lines: list[str] = [
            f"# Project Summary — {project.name}",
            "",
            f"_Scanned: {project.scanned_at.strftime('%Y-%m-%d %H:%M UTC')}  "
            f"| Duration: {project.scan_duration_seconds:.2f}s_",
            "",
            "---",
            "",
        ]

        # Overview
        lines += ["## Overview", ""]

        if doc.readme_content:
            # Use the first non-empty paragraph of the README as a description
            paragraphs = [p.strip() for p in doc.readme_content.split("\n\n") if p.strip()]
            for para in paragraphs:
                if not para.startswith("#") and len(para) > 20:
                    excerpt = para[:400].replace("\n", " ")
                    lines += [f"> {excerpt}", ""]
                    break

        lines += [
            f"- **Root path:** `{project.root_path}`",
            f"- **Files:** {project.file_count:,}",
            f"- **Total size:** {project.total_size_kb:.1f} KB",
            "",
        ]

        # Technology
        lines += ["## Technology", ""]
        if ts.primary_language:
            lines.append(f"- **Primary language:** {ts.primary_language.value}")
        if ts.languages:
            langs = ", ".join(l.value for l in ts.languages)
            lines.append(f"- **Languages:** {langs}")
        if ts.frameworks:
            fws = ", ".join(f.value for f in ts.frameworks)
            lines.append(f"- **Frameworks:** {fws}")
        if ts.package_managers:
            pms = ", ".join(p.value for p in ts.package_managers)
            lines.append(f"- **Package managers:** {pms}")
        if ts.databases:
            lines.append(f"- **Databases:** {', '.join(ts.databases)}")
        if ts.containerization:
            lines.append(f"- **Containerization:** {', '.join(ts.containerization)}")
        if ts.ci_cd:
            lines.append(f"- **CI/CD:** {', '.join(ts.ci_cd)}")
        if ts.cloud_providers:
            lines.append(f"- **Cloud/Deploy:** {', '.join(ts.cloud_providers)}")
        lines.append("")

        # Git
        lines += ["## Version Control", ""]
        if git.is_git_repo:
            lines.append("- **Git repository:** Yes")
            if git.current_branch:
                lines.append(f"- **Branch:** `{git.current_branch}`")
            if git.remote_url:
                lines.append(f"- **Remote:** {git.remote_url}")
            if git.total_commits:
                lines.append(f"- **Total commits:** {git.total_commits:,}")
            if git.last_commit_hash:
                lines.append(
                    f"- **Last commit:** `{git.last_commit_hash}` — {git.last_commit_message}"
                )
            if git.last_commit_date:
                lines.append(
                    f"- **Last commit date:** {git.last_commit_date.strftime('%Y-%m-%d')}"
                )
            if git.contributors:
                top = git.contributors[:5]
                lines.append(f"- **Contributors (top 5):** {', '.join(top)}")
            if git.tags:
                lines.append(f"- **Tags:** {', '.join(git.tags[-5:])}")
            if git.is_dirty:
                lines.append("- **Uncommitted changes:** Yes")
        else:
            lines.append("- **Git repository:** No")
        lines.append("")

        # Documentation
        lines += ["## Documentation", ""]
        if doc.readme_path:
            lines.append(f"- **README:** `{doc.readme_path.name}`")
        if doc.changelog_path:
            lines.append(f"- **Changelog:** `{doc.changelog_path.name}`")
        if doc.contributing_path:
            lines.append(f"- **Contributing guide:** `{doc.contributing_path.name}`")
        if doc.license_path:
            lines.append(f"- **License:** `{doc.license_path.name}`")
        if doc.architecture_docs:
            lines.append(f"- **Architecture docs:** {len(doc.architecture_docs)} file(s)")
        if doc.api_docs:
            lines.append(f"- **API docs:** {len(doc.api_docs)} file(s)")
        if not any(
            [
                doc.readme_path,
                doc.changelog_path,
                doc.contributing_path,
                doc.license_path,
                doc.architecture_docs,
                doc.api_docs,
            ]
        ):
            lines.append("_No documentation found._")
        lines.append("")

        # Dependencies
        if project.dependency_sets:
            lines += ["## Dependencies", ""]
            for ds in project.dependency_sets:
                pm = ds.package_manager.value if ds.package_manager else "?"
                lines.append(
                    f"- **{ds.source_file}** ({pm}): "
                    f"{len(ds.production)} prod, {len(ds.development)} dev"
                )
            lines.append("")

        # Errors
        if project.errors:
            lines += ["## Scan Warnings", ""]
            for err in project.errors:
                lines.append(f"- ⚠ {err}")
            lines.append("")

        return "\n".join(lines)
