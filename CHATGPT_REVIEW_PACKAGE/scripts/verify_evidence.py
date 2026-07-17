#!/usr/bin/env python3
"""Verify that EVIDENCE_INDEX.md exists and contains evidence entries."""

from __future__ import annotations

from verify_common import discover_project_dirs, parse_output_arg, report


def main() -> int:
    output_dir = parse_output_arg()
    project_dirs = discover_project_dirs(output_dir)
    if not project_dirs:
        return report("verify_evidence", [("No project outputs found", False)])

    all_checks: list[tuple[str, bool]] = []
    for project_dir in project_dirs:
        evidence = project_dir / "EVIDENCE_INDEX.md"
        if evidence.exists():
            text = evidence.read_text(encoding="utf-8")
            all_checks.append((f"{project_dir.name}/EVIDENCE_INDEX.md exists", True))
            all_checks.append(
                (f"{project_dir.name} has evidence entries", "Total evidence entries" in text)
            )
            all_checks.append(
                (
                    f"{project_dir.name} has source files",
                    "Source Files" in text or "files contributed evidence" in text,
                )
            )
        else:
            all_checks.append((f"{project_dir.name}/EVIDENCE_INDEX.md exists", False))
    return report("verify_evidence", all_checks)


if __name__ == "__main__":
    raise SystemExit(main())
