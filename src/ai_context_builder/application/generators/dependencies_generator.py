"""DEPENDENCIES.md generator."""

from __future__ import annotations

from ...domain.entities import DependencySet, Project


class DependenciesGenerator:
    def generate(self, project: Project) -> str:
        lines: list[str] = [
            f"# Dependencies — {project.name}",
            "",
            f"_Generated: {project.scanned_at.strftime('%Y-%m-%d %H:%M UTC')}_",
            "",
        ]

        if not project.dependency_sets:
            lines.append("_No dependency manifests found._")
            return "\n".join(lines)

        for ds in project.dependency_sets:
            pm_label = ds.package_manager.value if ds.package_manager else "Unknown"
            lines += [
                f"## {ds.source_file}  ({pm_label})",
                "",
            ]

            if ds.production:
                lines += [
                    f"### Production ({len(ds.production)})",
                    "",
                    "| Package | Version |",
                    "| --- | --- |",
                ]
                for dep in sorted(ds.production, key=lambda d: d.name.lower()):
                    lines.append(f"| `{dep.name}` | `{dep.version}` |")
                lines.append("")

            if ds.development:
                lines += [
                    f"### Development ({len(ds.development)})",
                    "",
                    "| Package | Version |",
                    "| --- | --- |",
                ]
                for dep in sorted(ds.development, key=lambda d: d.name.lower()):
                    lines.append(f"| `{dep.name}` | `{dep.version}` |")
                lines.append("")

        lines += [
            "---",
            "",
            f"**Total packages across all manifests:** {project.total_dependencies}",
        ]

        return "\n".join(lines)
