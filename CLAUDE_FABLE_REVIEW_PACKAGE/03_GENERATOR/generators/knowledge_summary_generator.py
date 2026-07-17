"""KNOWLEDGE_SUMMARY.md generator — synthesized company/project knowledge (V2).

Summarises: Mission, Vision, Business, Architecture, Current Status,
Decisions, Risks, Unknowns, Next Priorities — without repeating documentation.
Every statement carries a Confidence annotation.
"""

from __future__ import annotations

from ...domain.entities import ConfidenceLevel, KnowledgeContext, Project

_CONF_BADGE = {
    ConfidenceLevel.HIGH: "🟢 High",
    ConfidenceLevel.MEDIUM: "🟡 Medium",
    ConfidenceLevel.LOW: "🔴 Low",
    ConfidenceLevel.SPECULATIVE: "⚪ Speculative",
}


class KnowledgeSummaryGenerator:
    def generate(self, project: Project) -> str:
        kc = project.knowledge_context

        lines: list[str] = [
            f"# Knowledge Summary — {project.name}",
            "",
            "_AI-optimised knowledge digest. Confidence levels reflect evidence quality._",
            f"_Overall confidence: **{_CONF_BADGE.get(kc.confidence, kc.confidence.value)}**_",
            "",
            "---",
            "",
        ]

        # 1. Mission & Vision
        lines += self._section_mission_vision(kc)

        # 2. Business Overview
        lines += self._section_business(kc)

        # 3. Architecture
        lines += self._section_architecture(kc)

        # 4. Current Status
        lines += self._section_status(kc, project)

        # 5. Key Decisions (top 5)
        lines += self._section_decisions(kc)

        # 6. Known Risks
        lines += self._section_risks(kc)

        # 7. Open Questions / Unknowns
        lines += self._section_unknowns(kc)

        # 8. Next Priorities
        lines += self._section_priorities(kc)

        # 9. Knowledge Sources
        lines += self._section_sources(project)

        # 10. Knowledge gaps (EXE-024)
        lines += self._section_knowledge_gaps(kc)

        return "\n".join(lines)

    # ------------------------------------------------------------------
    # Sections
    # ------------------------------------------------------------------

    def _section_mission_vision(self, kc: KnowledgeContext) -> list[str]:
        lines = ["## Mission & Vision", ""]
        if kc.mission:
            lines += [
                f"**Mission** _{_CONF_BADGE.get(ConfidenceLevel.HIGH)}_",
                "",
                f"> {kc.mission}",
                "",
            ]
        else:
            lines += [
                f"**Mission** _{_CONF_BADGE.get(ConfidenceLevel.SPECULATIVE)}_",
                "",
                "_Not documented. Consider adding a `mission.md` or mission section in README._",
                "",
            ]

        if kc.vision:
            lines += [
                f"**Vision** _{_CONF_BADGE.get(ConfidenceLevel.HIGH)}_",
                "",
                f"> {kc.vision}",
                "",
            ]
        else:
            lines += [
                f"**Vision** _{_CONF_BADGE.get(ConfidenceLevel.SPECULATIVE)}_",
                "",
                "_Not documented. Consider adding a `vision.md` file._",
                "",
            ]
        return lines

    def _section_business(self, kc: KnowledgeContext) -> list[str]:
        lines = ["## Business Context", ""]
        if kc.business_overview:
            confidence = _CONF_BADGE.get(ConfidenceLevel.MEDIUM)
            lines += [
                f"_{confidence}_",
                "",
                kc.business_overview,
                "",
            ]
        else:
            lines += [
                f"_{_CONF_BADGE.get(ConfidenceLevel.SPECULATIVE)}_",
                "",
                "_No business documentation found._",
                "",
            ]
        return lines

    def _section_architecture(self, kc: KnowledgeContext) -> list[str]:
        lines = ["## Architecture", ""]
        if kc.architecture_overview:
            confidence = _CONF_BADGE.get(ConfidenceLevel.HIGH)
            lines += [
                f"_{confidence}_",
                "",
                kc.architecture_overview,
                "",
            ]
        else:
            lines += [
                f"_{_CONF_BADGE.get(ConfidenceLevel.SPECULATIVE)}_",
                "",
                "_No architecture documentation found. Consider adding `ARCHITECTURE.md`._",
                "",
            ]
        return lines

    def _section_status(self, kc: KnowledgeContext, project: Project) -> list[str]:
        lines = ["## Current Status", ""]
        if kc.current_status:
            lines += [
                f"_{_CONF_BADGE.get(ConfidenceLevel.MEDIUM)}_",
                "",
                kc.current_status,
                "",
            ]
        else:
            # Fall back to git info
            git = project.git_info
            if git.is_git_repo and git.last_commit_message:
                status = f"Latest commit: `{git.last_commit_hash}` — {git.last_commit_message}"
                if git.last_commit_date:
                    status += f" ({git.last_commit_date.strftime('%Y-%m-%d')})"
                lines += [
                    f"_{_CONF_BADGE.get(ConfidenceLevel.LOW)}_",
                    "",
                    status,
                    "",
                ]
            else:
                lines += [
                    f"_{_CONF_BADGE.get(ConfidenceLevel.SPECULATIVE)}_",
                    "",
                    "_No status documentation found. Consider adding `STATUS.md` or `CHANGELOG.md`._",
                    "",
                ]
        return lines

    def _section_decisions(self, kc: KnowledgeContext) -> list[str]:
        lines = ["## Key Decisions", ""]
        if not kc.decisions:
            lines += [
                f"_{_CONF_BADGE.get(ConfidenceLevel.SPECULATIVE)}_",
                "",
                "_No decision records found. Consider adding ADRs in `/adr/` or `DECISION_LOG.md`._",
                "",
            ]
            return lines

        # Show top 5 by confidence (decided > proposed > others)
        _status_order = {"decided": 0, "accepted": 0, "proposed": 1, "rejected": 2, "deprecated": 3}
        sorted_decisions = sorted(
            kc.decisions,
            key=lambda d: (_status_order.get(d.status, 4), d.title),
        )[:5]

        lines.append(f"_{_CONF_BADGE.get(ConfidenceLevel.MEDIUM)}_\n")

        for dec in sorted_decisions:
            status_badge = f"[{dec.status.upper()}]"
            lines += [
                f"**{dec.title}** {status_badge}",
                "",
            ]
            if dec.decision:
                lines += [f"Decision: {dec.decision[:300]}", ""]
            if dec.reason:
                lines += [f"Reason: {dec.reason[:200]}", ""]
            if dec.tradeoffs:
                lines += [f"Tradeoffs: {dec.tradeoffs[:200]}", ""]
            lines.append("")

        if len(kc.decisions) > 5:
            lines.append(
                f"_… and {len(kc.decisions) - 5} more decisions. See `DECISION_HISTORY.md`._\n"
            )

        return lines

    def _section_risks(self, kc: KnowledgeContext) -> list[str]:
        lines = ["## Known Risks", ""]
        if not kc.known_risks:
            lines += [
                f"_{_CONF_BADGE.get(ConfidenceLevel.SPECULATIVE)}_",
                "",
                "_No risks documented._",
                "",
            ]
            return lines

        lines.append(f"_{_CONF_BADGE.get(ConfidenceLevel.MEDIUM)}_\n")
        for risk in kc.known_risks[:10]:
            lines.append(f"- {risk}")
        lines.append("")
        return lines

    def _section_unknowns(self, kc: KnowledgeContext) -> list[str]:
        lines = ["## Open Questions / Unknowns", ""]
        if not kc.open_questions:
            lines += [
                f"_{_CONF_BADGE.get(ConfidenceLevel.SPECULATIVE)}_",
                "",
                "_No open questions documented._",
                "",
            ]
            return lines

        lines.append(f"_{_CONF_BADGE.get(ConfidenceLevel.MEDIUM)}_\n")
        for q in kc.open_questions[:8]:
            lines.append(f"- {q}")
        lines.append("")
        return lines

    def _section_priorities(self, kc: KnowledgeContext) -> list[str]:
        lines = ["## Next Priorities", ""]
        if not kc.next_priorities:
            lines += [
                f"_{_CONF_BADGE.get(ConfidenceLevel.SPECULATIVE)}_",
                "",
                "_No priorities documented. Consider adding a `ROADMAP.md`._",
                "",
            ]
            return lines

        lines.append(f"_{_CONF_BADGE.get(ConfidenceLevel.MEDIUM)}_\n")
        for i, priority in enumerate(kc.next_priorities[:10], start=1):
            lines.append(f"{i}. {priority}")
        lines.append("")
        return lines

    def _section_knowledge_gaps(self, kc: KnowledgeContext) -> list[str]:
        """Report missing or low-confidence knowledge fields (EXE-024)."""
        gaps: list[str] = []
        if not kc.mission:
            gaps.append(
                "**Mission** — not documented (add `mission.md` or mission section in README)"
            )
        elif kc.mission_sources:
            pass  # present
        if not kc.vision:
            gaps.append("**Vision** — not documented (add `vision.md` or vision section in README)")
        if not kc.business_overview:
            gaps.append("**Business overview** — not documented")
        if not kc.architecture_overview:
            gaps.append("**Architecture** — not documented (add `ARCHITECTURE.md`)")
        if not kc.decisions:
            gaps.append(
                "**Decision records** — none found (add ADRs in `/adr/` or `DECISION_LOG.md`)"
            )
        if not kc.next_priorities:
            gaps.append("**Priorities / roadmap** — not documented (add `ROADMAP.md`)")

        if not gaps:
            return []

        lines = ["## Knowledge Gaps", ""]
        lines.append("_The following knowledge items are missing or undocumented:_\n")
        for g in gaps:
            lines.append(f"- {g}")
        lines.append("")
        return lines

    def _section_sources(self, project: Project) -> list[str]:
        lines = [
            "## Knowledge Sources",
            "",
            "| Document | Category | Score |",
            "| --- | --- | --- |",
        ]
        for kd in project.documentation.knowledge_docs[:10]:
            lines.append(
                f"| `{kd.relative_path}` | {kd.category.value} | {kd.importance_score:.0f} |"
            )
        if len(project.documentation.knowledge_docs) > 10:
            lines.append(f"| _… {len(project.documentation.knowledge_docs) - 10} more_ | | |")
        lines += [
            "",
            "_See `TOP_KNOWLEDGE_SOURCES.md` for full ranked document list._",
            "_See `EVIDENCE_INDEX.md` for statement-level source tracking._",
        ]
        return lines
