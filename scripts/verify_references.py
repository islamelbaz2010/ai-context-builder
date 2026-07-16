#!/usr/bin/env python3
"""Verify that generated outputs reference source files and key documents."""

from __future__ import annotations

from verify_common import discover_project_dirs, parse_output_arg, report


def main() -> int:
    output_dir = parse_output_arg()
    project_dirs = discover_project_dirs(output_dir)
    if not project_dirs:
        return report("verify_references", [("No project outputs found", False)])

    all_checks: list[tuple[str, bool]] = []
    for project_dir in project_dirs:
        ai_context = project_dir / "AI_CONTEXT.md"
        important = project_dir / "IMPORTANT_FILES.md"
        text = ai_context.read_text(encoding="utf-8") if ai_context.exists() else ""
        important_text = important.read_text(encoding="utf-8") if important.exists() else ""
        all_checks.append((f"{project_dir.name} AI_CONTEXT references README", "README" in text))
        all_checks.append(
            (
                f"{project_dir.name} IMPORTANT_FILES references source files",
                "`" in important_text
                and ("README.md" in important_text or "main" in important_text),
            )
        )
    return report("verify_references", all_checks)


if __name__ == "__main__":
    raise SystemExit(main())
