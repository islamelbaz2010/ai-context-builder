#!/usr/bin/env python3
"""Verify that AI_CONTEXT.md contains the expected sections and context."""

from __future__ import annotations

from verify_common import discover_project_dirs, parse_output_arg, report


def main() -> int:
    output_dir = parse_output_arg()
    project_dirs = discover_project_dirs(output_dir)
    if not project_dirs:
        return report("verify_context", [("No AI_CONTEXT.md found in output", False)])

    all_checks: list[tuple[str, bool]] = []
    for project_dir in project_dirs:
        ai_context = project_dir / "AI_CONTEXT.md"
        text = ai_context.read_text(encoding="utf-8") if ai_context.exists() else ""
        all_checks.append((f"{project_dir.name}/AI_CONTEXT.md exists", ai_context.exists()))
        all_checks.append((f"{project_dir.name} contains README section", "## README" in text))
        all_checks.append(
            (f"{project_dir.name} contains Tech Stack section", "## Tech Stack" in text)
        )
        all_checks.append(
            (
                f"{project_dir.name} contains Knowledge Summary section",
                "## Knowledge Summary" in text,
            )
        )
        all_checks.append(
            (
                f"{project_dir.name} references key files",
                "PROJECT_SUMMARY.md" in text and "TECH_STACK.md" in text,
            )
        )
    return report("verify_context", all_checks)


if __name__ == "__main__":
    raise SystemExit(main())
