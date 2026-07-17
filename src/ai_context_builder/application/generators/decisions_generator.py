"""DECISIONS.md generator — the why-record of the AI Package."""

from __future__ import annotations

from ...domain.entities import DecisionRecord, Project
from .package_utils import budget_for, token_count


def _badge(decision: DecisionRecord) -> str:
    if decision.confidence.value == "High":
        return "🟢 High"
    if decision.confidence.value == "Medium":
        return "🟡 Medium"
    if decision.confidence.value == "Low":
        return "🔴 Low"
    return "🟡 Medium"


class DecisionsGenerator:
    """Emit DECISIONS.md per AI_PACKAGE_EXECUTION_SPEC.md # FILE 4.

    Entry schema fixed:
    Decision → Context → Alternatives considered → Consequence → Status → Date → Source path.
    """

    def __init__(self) -> None:
        self.section_name = "Decisions"

    def generate(self, project: Project) -> str:
        body = self._build_body(project)
        text = f"# {self.section_name}\n\n{body}"
        header = f"<!-- tokens: {token_count(text)} / budget {budget_for('DECISIONS.md', project.file_count)} -->"
        return f"{header}\n\n{text}"

    def _build_body(self, project: Project) -> str:
        decisions = project.knowledge_context.decisions

        if not decisions:
            return (
                "_No qualifying decision records found in this repository._\n\n"
                "To populate this file, add ADRs, a `decisions.md`, or "
                "documented decision sections with a decision statement and consequence."
            )

        lines: list[str] = [
            "## Current Entries",
            "",
        ]

        # Qualifying decisions: must have decision statement + (context or consequence)
        qualifying = [
            d for d in decisions if d.decision and (d.reason or d.tradeoffs or d.alternatives)
        ]
        if not qualifying:
            # Fallback: if only title, still render a minimal but honest section
            qualifying = [d for d in decisions if d.decision]

        for dec in qualifying:
            lines.extend(self._entry_lines(dec))

        superseded = [d for d in decisions if d.status in ("superseded", "deprecated")]
        if superseded:
            lines += ["", "## Superseded / Historical", ""]
            for dec in superseded:
                lines.extend(self._index_line(dec))

        return "\n".join(lines)

    def _entry_lines(self, dec: DecisionRecord) -> list[str]:
        lines: list[str] = [
            f"### {dec.title or 'Untitled decision'}",
            "",
            f"**Decision:** {dec.decision}",
            "",
            "**Context:**",
            dec.reason or "_Not stated in source._",
            "",
            "**Alternatives considered:**",
        ]
        if dec.alternatives:
            for alt in dec.alternatives:
                lines.append(f"- {alt}")
        else:
            lines.append("_Not stated in source._")
        lines += [
            "",
            "**Consequence:**",
            dec.tradeoffs or "_Not stated in source._",
            "",
            f"**Status:** `{dec.status}`",
            f"**Date:** {dec.date or '_Not stated in source._'}",
            f"**Confidence:** {_badge(dec)}",
            f"**Source:** `{dec.source}`",
            "",
            "---",
            "",
        ]
        return lines

    def _index_line(self, dec: DecisionRecord) -> list[str]:
        return [
            f"- `{dec.title}` — `{dec.status}` ({dec.date or 'unknown date'}) — source: `{dec.source}`",
            "",
        ]
