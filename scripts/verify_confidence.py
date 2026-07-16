#!/usr/bin/env python3
"""Verify that confidence levels are present and consistent in evidence outputs."""

from __future__ import annotations

from verify_common import discover_project_dirs, parse_output_arg, report


def main() -> int:
    output_dir = parse_output_arg()
    project_dirs = discover_project_dirs(output_dir)
    if not project_dirs:
        return report("verify_confidence", [("No project outputs found", False)])

    all_checks: list[tuple[str, bool]] = []
    for project_dir in project_dirs:
        evidence = project_dir / "EVIDENCE_INDEX.md"
        knowledge = project_dir / "KNOWLEDGE_SUMMARY.md"
        ev_text = evidence.read_text(encoding="utf-8") if evidence.exists() else ""
        ks_text = knowledge.read_text(encoding="utf-8") if knowledge.exists() else ""
        has_confidence = any(
            marker in ev_text for marker in ["🟢 High", "🟡 Medium", "🔴 Low", "⚪ Unknown"]
        )
        all_checks.append(
            (
                f"{project_dir.name} EVIDENCE_INDEX reports confidence",
                "Confidence" in ev_text or "confidence" in ev_text,
            )
        )
        all_checks.append(
            (f"{project_dir.name} has at least one confidence marker", has_confidence)
        )
        all_checks.append(
            (
                f"{project_dir.name} KNOWLEDGE_SUMMARY has confidence section",
                "Confidence" in ks_text or "confidence" in ks_text,
            )
        )
    return report("verify_confidence", all_checks)


if __name__ == "__main__":
    raise SystemExit(main())
