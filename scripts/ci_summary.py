#!/usr/bin/env python3
"""Aggregate CI results into a readable summary report."""

from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "tests"
BENCHMARK_DIR = REPORT_DIR / "benchmark_results"
SUMMARY_PATH = REPORT_DIR / "CI_SUMMARY.md"


def section(title: str) -> str:
    return f"\n## {title}\n"


def load_regression() -> str:
    report = REPORT_DIR / "regression_report.md"
    if report.exists():
        return report.read_text(encoding="utf-8")
    return "No regression report found."


def load_benchmarks() -> list[tuple[str, float, float]]:
    rows: list[tuple[str, float, float]] = []
    if not BENCHMARK_DIR.exists():
        return rows
    for path in sorted(BENCHMARK_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            total = sum(r["elapsed_seconds"] for r in data)
            avg = total / len(data) if data else 0
            rows.append((path.stem, total, avg))
        except Exception:
            rows.append((path.stem, 0.0, 0.0))
    return rows


def main() -> int:
    lines = ["# CI Summary Report", ""]

    regression = load_regression()
    passed = regression.count("✅")
    failed = regression.count("❌")
    lines.append(f"- Regression: {passed} passed, {failed} failed")

    benchmarks = load_benchmarks()
    if benchmarks:
        lines.append("- Benchmarks:")
        for name, total, avg in benchmarks:
            lines.append(f"  - {name}: {total:.4f}s total, {avg:.4f}s avg")
    else:
        lines.append("- Benchmarks: no results")

    lines.append(section("Regression Report"))
    lines.append(regression)

    if benchmarks:
        lines.append(section("Benchmark Summary"))
        for name, total, avg in benchmarks:
            lines.append(f"- **{name}**: {total:.4f}s total, {avg:.4f}s avg")

    summary = "\n".join(lines)
    SUMMARY_PATH.write_text(summary, encoding="utf-8")
    print(summary)

    # Append to GitHub Actions step summary if available
    github_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if github_summary:
        with open(github_summary, "a", encoding="utf-8") as fh:
            fh.write(summary)
            fh.write("\n")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
