"""PORTFOLIO_BRIEF.md generator — workspace / portfolio layer."""

from __future__ import annotations

from collections import Counter
from datetime import datetime

from ...domain.entities import Project, RepoType
from .package_utils import budget_for, token_count


class PortfolioBriefGenerator:
    """Emit PORTFOLIO_BRIEF.md per AI_PACKAGE_EXECUTION_SPEC.md # FILE 6."""

    def generate(self, projects: list[Project], scan_root: str, generated_at: datetime) -> str:
        body = self._build_body(projects, scan_root)
        text = f"# Portfolio Brief\n\n{body}"
        # Portfolio budget is always 6K per spec
        header = (
            f"<!-- tokens: {token_count(text)} / budget {budget_for('PORTFOLIO_BRIEF.md', 0)} -->"
        )
        return f"{header}\n\n{text}"

    def _build_body(self, projects: list[Project], scan_root: str) -> str:
        lines: list[str] = [
            f"**Workspace:** `{scan_root}`  ",
            f"**Projects:** {len(projects)}",
            "",
        ]
        lines.extend(self._project_paragraphs(projects))
        lines.append("")
        lines.extend(self._relationship_map(projects))
        lines.append("")
        lines.extend(self._shared_tables(projects))
        lines.append("")
        lines.extend(self._gaps(projects))
        return "\n".join(lines)

    def _project_paragraphs(self, projects: list[Project]) -> list[str]:
        lines = ["## Projects", ""]
        for project in sorted(projects, key=lambda p: p.name.lower()):
            purpose = self._one_line_purpose(project)
            status = (
                project.git_info.last_commit_date.strftime("%Y-%m-%d")
                if project.git_info.last_commit_date
                else "—"
            )
            lines.append(f"### {project.name}")
            lines.append(f"{purpose} Last activity: {status}.")
            lines.append("")
        return lines

    def _one_line_purpose(self, project: Project) -> str:
        kc = project.knowledge_context
        text = kc.mission or kc.business_overview or ""
        if not text and project.documentation.readme_content:
            for para in project.documentation.readme_content.split("\n\n"):
                clean = para.strip().lstrip("#").strip()
                if clean and len(clean) > 20 and not clean.startswith("!"):
                    text = clean
                    break
        text = (text or f"{project.name} project.").replace("\n", " ")
        if len(text) > 120:
            text = text[:120].rsplit(" ", 1)[0] + "…"
        return text

    def _relationship_map(self, projects: list[Project]) -> list[str]:
        lines = ["## Relationship Map", ""]
        relationships: list[str] = []
        for project in projects:
            for dep in project.dependency_sets:
                for d in dep.production:
                    # Infer relationship when dependency name matches another project name
                    for other in projects:
                        if (
                            other.name != project.name
                            and d.name.replace("-", "_").lower() in other.name.lower()
                        ):
                            relationships.append(
                                f"- `{project.name}` consumes `{other.name}` — inferred from `{d.name}` in `{dep.source_file}`"
                            )
            if project.repo_type == RepoType.LIBRARY:
                consumers = [p for p in projects if p.name != project.name]
                for c in consumers:
                    relationships.append(
                        f"- `{c.name}` may consume `{project.name}` — provider is a library/package"
                    )
        if relationships:
            lines.extend(relationships)
        else:
            lines.append("_No explicit cross-project relationships declared._")
        return lines

    def _shared_tables(self, projects: list[Project]) -> list[str]:
        lines = ["## Shared Dependencies", ""]
        dep_counter: Counter[str] = Counter()
        for project in projects:
            for ds in project.dependency_sets:
                for d in ds.production:
                    dep_counter[d.name] += 1
        shared = {k: v for k, v in dep_counter.items() if v >= 2}
        if shared:
            lines.append("| Dependency | Projects |")
            lines.append("| --- | --- |")
            for dep, _count in sorted(shared.items(), key=lambda x: (-x[1], x[0])):
                projs = ", ".join(
                    p.name
                    for p in projects
                    if any(d.name == dep for ds in p.dependency_sets for d in ds.production)
                )
                lines.append(f"| `{dep}` | {projs} |")
        else:
            lines.append("_No dependencies shared across multiple projects._")
        return lines

    def _gaps(self, projects: list[Project]) -> list[str]:
        lines = ["## Portfolio Gaps", ""]
        any_gaps = False
        for project in sorted(projects, key=lambda p: p.name.lower()):
            missing: list[str] = []
            kc = project.knowledge_context
            if not kc.mission:
                missing.append("mission")
            if not kc.architecture_overview and project.repo_type != RepoType.DOC_CORPUS:
                missing.append("architecture")
            if not kc.decisions:
                missing.append("decisions")
            if missing:
                any_gaps = True
                lines.append(f"- `{project.name}`: missing {', '.join(missing)}")
        if not any_gaps:
            lines.append("_No portfolio-level gaps detected._")
        return lines
