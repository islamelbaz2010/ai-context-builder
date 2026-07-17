#!/usr/bin/env python3
"""Verify that the expected export files were generated for each project."""

from __future__ import annotations

from verify_common import discover_project_dirs, parse_output_arg, report

EXPECTED_FILES = [
    "AI_CONTEXT.md",
    "PROJECT_SUMMARY.md",
    "FILE_TREE.md",
    "IMPORTANT_FILES.md",
    "DEPENDENCIES.md",
    "TECH_STACK.md",
    "MANIFEST.json",
]


def main() -> int:
    output_dir = parse_output_arg()
    project_dirs = discover_project_dirs(output_dir)
    if not project_dirs:
        return report("verify_exports", [("No project outputs found", False)])

    all_checks: list[tuple[str, bool]] = []
    for project_dir in project_dirs:
        for filename in EXPECTED_FILES:
            path = project_dir / filename
            all_checks.append((f"{project_dir.name}/{filename} exists", path.exists()))
    return report("verify_exports", all_checks)


if __name__ == "__main__":
    raise SystemExit(main())
