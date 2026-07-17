"""DECISION_HISTORY.md generator — major decisions, reasons, tradeoffs (V2)."""

from __future__ import annotations

from ...domain.entities import ConfidenceLevel, DecisionRecord, Project

_CONF_BADGE = {
    ConfidenceLevel.HIGH: "🟢 High",
    ConfidenceLevel.MEDIUM: "🟡 Medium",
    ConfidenceLevel.LOW: "🔴 Low",
    ConfidenceLevel.SPECULATIVE: "⚪ Speculative",
}

_STATUS_EMOJI = {
    "decided": "✅",
    "accepted": "✅",
    "proposed": "🔵",
    "rejected": "❌",
    "deprecated": "🟠",
    "superseded": "🔄",
}


class DecisionHistoryGenerator:
    def generate(self, project: Project) -> str:
        kc = project.knowledge_context
        decisions = kc.decisions

        lines: list[str] = [
            f"# Decision History — {project.name}",
            "",
            "_Architectural and business decisions extracted from ADRs, decision logs, and "
            "other knowledge documents (V2)._",
            "",
        ]

        if not decisions:
            lines += [
                "> No decision records found.",
                "",
                "To populate this file, add:",
                "- Architecture Decision Records (ADRs) in `/adr/` directory",
                "- A `DECISION_LOG.md` or `decisions.md` file",
                "- A `CHANGELOG.md` with decision context",
            ]
            return "\n".join(lines)

        # Group by status
        decided = [d for d in decisions if d.status in ("decided", "accepted")]
        proposed = [d for d in decisions if d.status == "proposed"]
        rejected = [d for d in decisions if d.status == "rejected"]
        other = [
            d for d in decisions if d.status not in ("decided", "accepted", "proposed", "rejected")
        ]

        lines += [
            f"**Total decisions:** {len(decisions)}  ",
            f"| Decided: {len(decided)} | Proposed: {len(proposed)} "
            f"| Rejected: {len(rejected)} | Other: {len(other)} |",
            "",
            "---",
            "",
        ]

        # Quick reference table
        lines += [
            "## Quick Reference",
            "",
            "| # | Decision | Status | Confidence | Source |",
            "| --- | --- | --- | --- | --- |",
        ]
        for i, dec in enumerate(decisions, start=1):
            emoji = _STATUS_EMOJI.get(dec.status, "•")
            conf = _CONF_BADGE.get(dec.confidence, dec.confidence.value)
            title_short = dec.title[:60] + ("…" if len(dec.title) > 60 else "")
            lines.append(
                f"| {i} | {title_short} | {emoji} {dec.status} | {conf} | `{dec.source}` |"
            )
        lines += ["", "---", ""]

        # Detailed sections
        if decided:
            lines += ["## Decided / Accepted", ""]
            for dec in decided:
                lines += self._decision_section(dec)

        if proposed:
            lines += ["## Open / Proposed", ""]
            for dec in proposed:
                lines += self._decision_section(dec)

        if rejected:
            lines += ["## Rejected", ""]
            for dec in rejected:
                lines += self._decision_section(dec)

        if other:
            lines += ["## Other", ""]
            for dec in other:
                lines += self._decision_section(dec)

        return "\n".join(lines)

    def _decision_section(self, dec: DecisionRecord) -> list[str]:
        emoji = _STATUS_EMOJI.get(dec.status, "•")
        conf = _CONF_BADGE.get(dec.confidence, dec.confidence.value)
        lines: list[str] = [
            f"### {emoji} {dec.title}",
            "",
            f"- **Status:** {dec.status}",
            f"- **Confidence:** {conf}",
            f"- **Source:** `{dec.source}`",
        ]
        if dec.date:
            lines.append(f"- **Date:** {dec.date}")
        lines.append("")

        if dec.decision:
            lines += ["**Decision:**", "", dec.decision, ""]

        if dec.reason:
            lines += ["**Reason / Context:**", "", dec.reason, ""]

        if dec.tradeoffs:
            lines += ["**Tradeoffs / Consequences:**", "", dec.tradeoffs, ""]

        if dec.alternatives:
            lines += ["**Alternatives Considered:**", ""]
            for alt in dec.alternatives:
                lines.append(f"- {alt}")
            lines.append("")

        lines += ["---", ""]
        return lines
