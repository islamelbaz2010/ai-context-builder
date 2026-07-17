"""EVIDENCE_INDEX.md generator — source tracking for every generated statement (V2)."""

from __future__ import annotations

from collections import defaultdict

from ...domain.entities import ConfidenceLevel, Evidence, Project

_CONF_BADGE = {
    ConfidenceLevel.HIGH: "🟢 High",
    ConfidenceLevel.MEDIUM: "🟡 Medium",
    ConfidenceLevel.LOW: "🔴 Low",
    ConfidenceLevel.SPECULATIVE: "⚪ Speculative",
}


class EvidenceIndexGenerator:
    def generate(self, project: Project) -> str:
        kc = project.knowledge_context
        evidences = kc.evidences

        lines: list[str] = [
            f"# Evidence Index — {project.name}",
            "",
            "_Source tracking for every statement in the generated knowledge outputs (V2)._",
            "_Never invent information — every entry here is grounded in a real file._",
            "",
        ]

        # EXE-021/022: EPOS governance metadata block
        tag = kc.epos_tag
        lines += [
            "## EPOS Proposal Metadata",
            "",
            "| Field | Value |",
            "| --- | --- |",
            f"| proposed_by | `{tag.proposed_by}` |",
            f"| proposed_by_role | `{tag.proposed_by_role}` |",
            f"| proposed_authority_tier | `{tag.proposed_authority_tier}` |",
            f"| status | `{tag.status}` |",
            f"| proposed_at | `{tag.proposed_at or 'not set'}` |",
            "",
            "---",
            "",
        ]

        if not evidences:
            lines += [
                "> No evidence collected. This means either:",
                "> - No knowledge documents were found in this project, or",
                "> - All documents were empty / unreadable.",
                "",
                "Knowledge outputs will have **Speculative** confidence for all statements.",
            ]
            return "\n".join(lines)

        # Summary
        by_confidence: dict[ConfidenceLevel, int] = defaultdict(int)
        for ev in evidences:
            by_confidence[ev.confidence] += 1

        lines += [
            f"**Total evidence entries:** {len(evidences)}",
            "",
            "| Confidence | Count |",
            "| --- | --- |",
        ]
        for conf in (
            ConfidenceLevel.HIGH,
            ConfidenceLevel.MEDIUM,
            ConfidenceLevel.LOW,
            ConfidenceLevel.SPECULATIVE,
        ):
            count = by_confidence.get(conf, 0)
            if count:
                lines.append(f"| {_CONF_BADGE.get(conf, conf.value)} | {count} |")
        lines += ["", "---", ""]

        # Group by category
        by_category: dict[str, list[Evidence]] = defaultdict(list)
        for ev in evidences:
            by_category[ev.category or "general"].append(ev)

        category_order = [
            "mission",
            "vision",
            "business",
            "architecture",
            "status",
            "priority",
            "decision",
            "risk",
            "general",
        ]

        for cat in category_order:
            if cat not in by_category:
                continue
            entries = by_category[cat]
            lines += [f"## {cat.title()}", ""]
            lines += [
                "| Statement (excerpt) | Source | Pointer | Confidence |",
                "| --- | --- | --- | --- |",
            ]
            for ev in entries[:20]:
                stmt = ev.statement[:80].replace("|", "\\|")
                if len(ev.statement) > 80:
                    stmt += " …"
                source_short = ev.source_path.split("/")[-1] if ev.source_path else "—"
                ptr = f"`{ev.pointer_id}`" if ev.pointer_id else "—"
                badge = _CONF_BADGE.get(ev.confidence, ev.confidence.value)
                lines.append(f"| {stmt} | `{source_short}` | {ptr} | {badge} |")
            if len(entries) > 20:
                lines.append(f"| _… {len(entries) - 20} more entries_ | | |")
            lines.append("")

        # Any remaining categories not in the ordered list
        for cat, entries in by_category.items():
            if cat in category_order:
                continue
            lines += [f"## {cat.title()}", ""]
            for ev in entries[:10]:
                badge = _CONF_BADGE.get(ev.confidence, ev.confidence.value)
                lines.append(f"- {ev.statement[:100]} — `{ev.source_path}` ({badge})")
            lines.append("")

        # Source files used
        all_sources = sorted({ev.source_path for ev in evidences})
        lines += [
            "## Source Files",
            "",
            f"_{len(all_sources)} files contributed evidence:_",
            "",
        ]
        for src in all_sources:
            lines.append(f"- `{src}`")
        lines.append("")

        return "\n".join(lines)
