"""DOMAIN_MODEL.md generator — entities, products, services, concepts, glossary (V2)."""

from __future__ import annotations

from ...domain.entities import ConfidenceLevel, DomainConcept, Project

_CONF_BADGE = {
    ConfidenceLevel.HIGH: "🟢",
    ConfidenceLevel.MEDIUM: "🟡",
    ConfidenceLevel.LOW: "🔴",
    ConfidenceLevel.SPECULATIVE: "⚪",
}

# Ordered kind groups for display
_KIND_ORDER = ["entity", "product", "service", "role", "concept", "term", "other"]
_KIND_LABELS = {
    "entity": "Entities",
    "product": "Products",
    "service": "Services",
    "role": "Roles",
    "concept": "Concepts",
    "term": "Glossary Terms",
}


class DomainModelGenerator:
    def generate(self, project: Project) -> str:
        kc = project.knowledge_context
        concepts = kc.domain_concepts

        lines: list[str] = [
            f"# Domain Model — {project.name}",
            "",
            "_Business and technical concepts extracted from project documentation (V2)._",
            "",
        ]

        if not concepts:
            lines += [
                "> No domain concepts detected.",
                "",
                "To populate this file, add:",
                "- A `glossary.md` file with term definitions",
                "- A `DOMAIN_MODEL.md` or domain specification",
                "- Domain entity definitions in your architecture docs",
            ]
            return "\n".join(lines)

        # Summary
        kinds_found = {c.kind for c in concepts}
        lines += [
            f"**Total concepts:** {len(concepts)}  ",
            f"**Categories:** {', '.join(sorted(kinds_found))}",
            "",
            "---",
            "",
        ]

        # Group by kind
        by_kind: dict[str, list[DomainConcept]] = {}
        for concept in concepts:
            by_kind.setdefault(concept.kind, []).append(concept)

        # Render in priority order
        for kind in _KIND_ORDER:
            if kind not in by_kind:
                continue
            group = by_kind[kind]
            label = _KIND_LABELS.get(kind, kind.title() + "s")
            lines += [f"## {label}", ""]

            # Sort by confidence (high first), then alphabetically
            _conf_order = {
                ConfidenceLevel.HIGH: 0,
                ConfidenceLevel.MEDIUM: 1,
                ConfidenceLevel.LOW: 2,
                ConfidenceLevel.SPECULATIVE: 3,
            }
            sorted_group = sorted(
                group,
                key=lambda c: (_conf_order.get(c.confidence, 4), c.name.lower()),
            )

            # Table format (EXE-025: added Aliases and Canonical columns)
            lines += [
                "| Concept | Aliases | Description | Confidence | Source | Canonical |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
            for c in sorted_group:
                badge = _CONF_BADGE.get(c.confidence, "")
                desc = c.description[:100].replace("|", "\\|")
                if len(c.description) > 100:
                    desc += " …"
                source_short = c.source.split("/")[-1] if c.source else "—"
                aliases_str = ", ".join(c.aliases[:3]) if c.aliases else "—"
                canonical_str = f"`{c.canonical_id}`" if c.canonical_id else "—"
                lines.append(
                    f"| **{c.name}** | {aliases_str} | {desc} | {badge} {c.confidence.value}"
                    f" | `{source_short}` | {canonical_str} |"
                )
            lines.append("")

        # Remaining kinds not in the ordered list
        for kind, group in by_kind.items():
            if kind in _KIND_ORDER:
                continue
            lines += [f"## {kind.title()}s", ""]
            for c in group:
                badge = _CONF_BADGE.get(c.confidence, "")
                lines.append(f"- **{c.name}**: {c.description[:150]} {badge}")
            lines.append("")

        # Relationships section (inferred from architecture_overview)
        arch = kc.architecture_overview
        if arch and len(arch) > 30:
            lines += [
                "## Architecture Context",
                "",
                f"_{_CONF_BADGE.get(ConfidenceLevel.MEDIUM)} Medium confidence — inferred from architecture docs._",
                "",
                arch[:600],
                "",
            ]
            if len(arch) > 600:
                lines.append("_[See `ARCHITECTURE.md` for full context.]_\n")

        return "\n".join(lines)
