"""PROJECT_BRIEF.md generator — the spine of the AI Package."""

from __future__ import annotations

import re

from ...domain.entities import DocumentCategory, Project, RepoType
from .package_utils import budget_for, token_count


class ProjectBriefGenerator:
    """Emit PROJECT_BRIEF.md per AI_PACKAGE_EXECUTION_SPEC.md # FILE 5."""

    def generate(self, project: Project) -> str:
        body = self._build_body(project)
        text = f"# Project Brief — {project.name}\n\n{body}"
        header = f"<!-- tokens: {token_count(text)} / budget {budget_for('PROJECT_BRIEF.md', project.file_count)} -->"
        return f"{header}\n\n{text}"

    def _build_body(self, project: Project) -> str:
        return "\n\n".join(
            [
                self._consumption_contract(project),
                self._identity(project),
                self._what_it_does(project),
                self._how_it_works(project),
                self._ground_truth(project),
                self._current_state(project),
                self._known_gaps(project),
            ]
        )

    def _consumption_contract(self, project: Project) -> str:
        files = ["PROJECT_BRIEF.md", "SOURCE_INDEX.md", "MANIFEST.json"]
        if project.repo_type != RepoType.DOC_CORPUS:
            files.insert(1, "SYSTEM_MAP.md")
        has_decisions = bool(project.knowledge_context.decisions)
        if has_decisions:
            files.insert(files.index("SOURCE_INDEX.md"), "DECISIONS.md")

        return (
            "## Consumption Contract\n\n"
            "This AI Package is a curated substitute for uploading the repository. "
            "Use the files in this order: " + " → ".join(files) + ". "
            "MANIFEST.json is machine-only and never uploaded. "
            "Confidence labels: 🟢 High (code-derived or verified), 🟡 Medium (doc-derived, dated), "
            "🔴 Low (inferred). Unknown claims are declared gaps with a source path."
        )

    def _identity(self, project: Project) -> str:
        git = project.git_info
        parts = [
            f"- **Name:** {project.name}",
            f"- **Type:** {project.repo_type.value.replace('_', ' ').title()}",
            f"- **Purpose:** {self._purpose(project)}",
            (
                "- **Production URL:** _Not documented._"
                if not git.remote_url
                else f"- **Repo URL:** {git.remote_url}"
            ),
            f"- **Status:** active (last activity {self._last_activity(project)})",
        ]
        return "## Identity\n\n" + "\n".join(parts)

    def _purpose(self, project: Project) -> str:
        kc = project.knowledge_context
        if kc.mission:
            return kc.mission[:140].strip()
        if project.documentation.readme_content:
            for para in project.documentation.readme_content.split("\n\n"):
                clean = para.strip().lstrip("#").strip()
                if clean and len(clean) > 20 and not clean.startswith("!"):
                    return clean[:200].replace("\n", " ")
        return "No purpose statement found in repository."

    def _last_activity(self, project: Project) -> str:
        if project.git_info.last_commit_date:
            return project.git_info.last_commit_date.strftime("%Y-%m-%d")
        if project.scanned_at:
            return project.scanned_at.strftime("%Y-%m-%d")
        return "—"

    def _what_it_does(self, project: Project) -> str:
        kc = project.knowledge_context

        # Prefer an expanded business/product narrative; never duplicate the Purpose one-liner.
        content = kc.business_overview or ""
        source = self._best_source(project, business=True)
        confidence_symbol = "🟢"

        if not content and project.documentation.readme_content:
            for para in project.documentation.readme_content.split("\n\n"):
                clean = para.strip().lstrip("#").strip()
                if clean and len(clean) > 40 and not clean.startswith("!"):
                    content = clean
                    source = (
                        project.documentation.readme_path.name
                        if project.documentation.readme_path
                        else "README"
                    )
                    confidence_symbol = "🟡"
                    break

        if not content or self._is_duplicate_of_purpose(content, kc.mission):
            return (
                "## What it does\n\n"
                "_No expanded purpose narrative found beyond the one-line purpose._ "
                "Add a README 'What it does' or business overview section."
            )

        bullets = self._to_bullets(content, max_bullets=5, max_chars=90)
        lines = ["## What it does", ""] + [f"{confidence_symbol} {b}" for b in bullets]
        if source:
            lines.append(f"\n— source: {source} ({self._last_activity(project)})")
        return "\n".join(lines)

    def _how_it_works(self, project: Project) -> str:
        kc = project.knowledge_context
        if project.repo_type == RepoType.DOC_CORPUS:
            return (
                "## Authority Map\n\n"
                "_This is a documentation/governance corpus. The authoritative hierarchy of documents "
                "is recorded in SOURCE_INDEX.md. No SYSTEM_MAP.md is generated for this profile._"
            )

        text = kc.architecture_overview or ""
        if not text:
            return (
                "## How it works\n\n"
                "_Architecture overview not documented._ "
                "Add ARCHITECTURE.md or an architecture section to the README."
            )
        text = self._clean_architecture_text(text)
        # Architecture overviews are doc-derived unless they can be verified against code.
        confidence = "🟡"
        bullets = self._to_bullets(text, max_bullets=5, max_chars=100)
        lines = ["## How it works", ""] + [f"{confidence} {b}" for b in bullets]
        lines.append("\n— source: architecture docs / SOURCE_INDEX.md")
        return "\n".join(lines)

    def _ground_truth(self, project: Project) -> str:
        ts = project.tech_stack
        parts = ["## Ground Truth", ""]
        if project.repo_type != RepoType.DOC_CORPUS:
            if ts.primary_language:
                parts.append(f"- **Primary language:** {ts.primary_language.value}")
            if ts.languages:
                parts.append(f"- **Languages:** {', '.join(lang.value for lang in ts.languages)}")
        if ts.frameworks:
            parts.append(f"- **Frameworks:** {', '.join(f.value for f in ts.frameworks)}")
        if ts.package_managers:
            parts.append(
                f"- **Package managers:** {', '.join(p.value for p in ts.package_managers)}"
            )

        deps = project.dependency_sets
        if deps:
            parts.append("- **Major dependencies:**")
            seen: set[str] = set()
            for ds in deps:
                for dep in ds.production[:10]:
                    if dep.name not in seen:
                        seen.add(dep.name)
                        parts.append(f"  - `{dep.name}` ({dep.version}) — source: {ds.source_file}")

        if ts.testing_frameworks:
            parts.append(f"- **Testing:** {', '.join(ts.testing_frameworks)}")
        if ts.databases:
            parts.append(f"- **Databases:** {', '.join(ts.databases)}")
        if ts.containerization:
            parts.append(f"- **Containerization:** {', '.join(ts.containerization)}")
        if ts.ci_cd:
            parts.append(f"- **CI/CD:** {', '.join(ts.ci_cd)}")
        if project.git_info.current_branch:
            parts.append(f"- **Branch:** `{project.git_info.current_branch}`")
        return "\n".join(parts)

    def _current_state(self, project: Project) -> str:
        kc = project.knowledge_context
        date = self._last_activity(project)
        lines = ["## Current State", ""]
        if kc.current_status:
            lines.append(f"- {kc.current_status} — source: status docs ({date})")
        else:
            lines.append(f"- Repository active as of {date} — source: git last commit date.")
        if kc.next_priorities:
            lines.append("- **In flight / next priorities:**")
            for p in kc.next_priorities[:5]:
                lines.append(f"  - {p}")
        if kc.known_risks:
            # Filter out scale/rubric lines that are not actual risks.
            risks = [
                r
                for r in kc.known_risks
                if not r.lower().startswith(("likelihood", "1:", "2:", "3:", "4:", "5:"))
            ][:5]
            if risks:
                lines.append("- **Known risks:**")
                for r in risks:
                    lines.append(f"  - {r}")
        return "\n".join(lines)

    def _known_gaps(self, project: Project) -> str:
        kc = project.knowledge_context
        docs = project.documentation.knowledge_docs
        doc_categories = {d.category for d in docs}
        gaps: list[str] = []

        has_mission_source = (
            kc.mission
            or {DocumentCategory.VISION, DocumentCategory.README} & doc_categories
            or project.documentation.readme_content
        )
        if not has_mission_source:
            gaps.append("No mission/purpose statement documented")

        if not kc.architecture_overview and project.repo_type != RepoType.DOC_CORPUS:
            if DocumentCategory.ARCHITECTURE not in doc_categories:
                gaps.append("No architecture overview documented")

        if not kc.decisions and DocumentCategory.DECISION not in doc_categories:
            gaps.append("No decision records (ADRs/decision log)")

        if not kc.next_priorities and DocumentCategory.ROADMAP not in doc_categories:
            gaps.append("No roadmap or priorities documented")

        lines = ["## Known Gaps", ""]
        if gaps:
            for g in gaps:
                lines.append(f"- {g}")
        else:
            lines.append("_No major documentation gaps detected._")

        if not project.knowledge_context.decisions:
            lines.append("- DECISIONS.md: absent — no qualifying decision records found.")

        return "\n".join(lines)

    def _best_source(self, project: Project, business: bool = False) -> str:
        kc = project.knowledge_context
        if not business and kc.mission:
            for d in project.documentation.knowledge_docs:
                if d.category.value in ("vision", "mission"):
                    return str(d.relative_path)
        if business and kc.business_overview:
            for d in project.documentation.knowledge_docs:
                if d.category == DocumentCategory.BUSINESS:
                    return str(d.relative_path)
        if project.documentation.readme_path:
            return project.documentation.readme_path.name
        return "README"

    def _is_duplicate_of_purpose(self, content: str, mission: str) -> bool:
        """Return True if content is the same one-liner already used for Purpose."""
        if not content or not mission:
            return False
        content_norm = " ".join(content.split())
        mission_norm = " ".join(mission.split())
        if content_norm == mission_norm:
            return True
        if content_norm.startswith(mission_norm):
            return len(content_norm) - len(mission_norm) < 50
        return False

    def _to_bullets(self, text: str, max_bullets: int, max_chars: int) -> list[str]:
        """Convert a paragraph into at most *max_bullets* concise bullets."""
        bullets: list[str] = []
        for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
            sentence = sentence.strip()
            if not sentence:
                continue
            # Remove markdown links and bold wrappers.
            sentence = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", sentence)
            sentence = re.sub(r"\*\*(.*?)\*\*", r"\1", sentence)
            sentence = " ".join(sentence.split())
            if len(sentence) > max_chars:
                sentence = sentence[:max_chars].rsplit(" ", 1)[0] + "…"
            if sentence and sentence not in bullets:
                bullets.append(sentence)
            if len(bullets) >= max_bullets:
                break
        return bullets

    def _clean_architecture_text(self, text: str) -> str:
        """Collapse whitespace and remove navigation/read-me references from architecture summary."""
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = re.sub(
            r"\*?\*?Read[^*]*(?:before|after) this file\.?\s*\*?\*?", "", text, flags=re.IGNORECASE
        )
        text = re.sub(
            r"Source documents for this file:.*", "", text, flags=re.IGNORECASE | re.DOTALL
        )
        text = re.sub(r"\(see [^)]+\)", "", text, flags=re.IGNORECASE)
        text = re.sub(r"^[-*]\s+.*$", "", text, flags=re.MULTILINE)
        text = " ".join(text.split())
        first_sentence = text.split(". ", 1)[0]
        if first_sentence:
            return first_sentence[:700]
        return text[:700]
