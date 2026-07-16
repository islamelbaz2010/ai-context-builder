#!/usr/bin/env python3
"""Benchmark the full export pipeline (prepare-ai-context) across all corpus projects."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from benchmarks.common import find_corpus_projects, print_summary, save_report

CLI = "prepare-ai-context"


def benchmark_project(project_path: Path) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="aicb_export_") as tmp:
        output_path = Path(tmp) / "output"
        command = [
            shutil.which(CLI) or CLI,
            str(project_path),
            "--output",
            str(output_path),
            "--workers",
            "2",
            "--no-resume",
        ]
        start = time.perf_counter()
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
        )
        elapsed = time.perf_counter() - start
        if result.returncode != 0:
            raise RuntimeError(
                f"prepare-ai-context failed for {project_path.name}: {result.stderr}"
            )
        return {
            "name": "export",
            "project": project_path.name,
            "elapsed_seconds": elapsed,
        }


def main() -> int:
    projects = find_corpus_projects()
    rows = []
    for project in projects:
        try:
            rows.append(benchmark_project(project))
        except Exception as exc:
            print(f"Skipping {project.name}: {exc}", file=sys.stderr)
    save_report("benchmark_export", rows)
    print_summary(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
