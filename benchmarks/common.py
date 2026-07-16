"""Shared utilities for benchmarks."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "tests" / "corpus"
RESULTS_DIR = ROOT / "tests" / "benchmark_results"


def find_corpus_projects() -> list[Path]:
    """Return all corpus directories that look like projects."""
    return sorted(d for d in CORPUS_DIR.iterdir() if d.is_dir())


def timed(name: str, project: Path, func: Any) -> dict[str, Any]:
    """Run a callable and return benchmark metadata."""
    start = time.perf_counter()
    result = func()
    elapsed = time.perf_counter() - start
    return {
        "name": name,
        "project": project.name,
        "elapsed_seconds": elapsed,
        "result_count": len(result) if hasattr(result, "__len__") else None,
    }


def save_report(name: str, rows: list[dict[str, Any]]) -> Path:
    """Write a JSON report and print a short summary."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / f"{name}.json"
    path.write_text(json.dumps(rows, indent=2, sort_keys=True), encoding="utf-8")
    print(f"Wrote {path}")
    for row in rows:
        print(f"  {row['project']}: {row['elapsed_seconds']:.4f}s")
    return path


def print_summary(rows: list[dict[str, Any]]) -> None:
    """Print a console summary of benchmark results."""
    total = sum(r["elapsed_seconds"] for r in rows)
    print(f"\nTotal: {total:.4f}s across {len(rows)} projects")
    print(f"Average: {total / len(rows):.4f}s")
