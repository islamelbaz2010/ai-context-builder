"""TECH_STACK.md generator."""

from __future__ import annotations

from ...domain.entities import Project


class TechStackGenerator:
    def generate(self, project: Project) -> str:
        ts = project.tech_stack
        lines: list[str] = [
            f"# Tech Stack — {project.name}",
            "",
            f"_Generated: {project.scanned_at.strftime('%Y-%m-%d %H:%M UTC')}_",
            "",
        ]

        # Primary language
        if ts.primary_language:
            lines += [
                "## Primary Language",
                "",
                f"**{ts.primary_language.value}**",
                "",
            ]

        # All languages
        if ts.languages:
            lines += ["## Languages Detected", ""]
            for lang in ts.languages:
                count = ts.language_file_counts.get(lang.value, 0)
                lines.append(f"- **{lang.value}** ({count} files)" if count else f"- {lang.value}")
            lines.append("")

        # Frameworks
        if ts.frameworks:
            lines += ["## Frameworks & Libraries", ""]
            for fw in sorted(ts.frameworks, key=lambda f: f.value):
                lines.append(f"- {fw.value}")
            lines.append("")

        # Package managers
        if ts.package_managers:
            lines += ["## Package Managers", ""]
            for pm in ts.package_managers:
                lines.append(f"- {pm.value}")
            lines.append("")

        # Testing
        if ts.testing_frameworks:
            lines += ["## Testing", ""]
            for t in ts.testing_frameworks:
                lines.append(f"- {t}")
            lines.append("")

        # CI/CD
        if ts.ci_cd:
            lines += ["## CI / CD", ""]
            for ci in ts.ci_cd:
                lines.append(f"- {ci}")
            lines.append("")

        # Containerization
        if ts.containerization:
            lines += ["## Containerization", ""]
            for c in ts.containerization:
                lines.append(f"- {c}")
            lines.append("")

        # Cloud
        if ts.cloud_providers:
            lines += ["## Cloud & Deployment", ""]
            for cp in ts.cloud_providers:
                lines.append(f"- {cp}")
            lines.append("")

        # Databases
        if ts.databases:
            lines += ["## Databases & ORMs", ""]
            for db in ts.databases:
                lines.append(f"- {db}")
            lines.append("")

        return "\n".join(lines)
