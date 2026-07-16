#!/usr/bin/env python3
"""Regression harness for ai-context-builder.

Usage:
    python scripts/run_regression.py --generate-golden
    python scripts/run_regression.py --corpus python
    python scripts/run_regression.py
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import cast

ROOT = Path(__file__).resolve().parent.parent
CORPUS_DIR = ROOT / "tests" / "corpus"
GOLDEN_DIR = ROOT / "tests" / "golden_outputs"
REPORT_PATH = ROOT / "tests" / "regression_report.md"

CLI_COMMAND = "prepare-ai-context"

TIMESTAMP_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(:\d{2})?(\.\d+)?(UTC|Z|\\+\d{2}:?\d{2})?"
)
DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
DURATION_RE = re.compile(r"Duration: \d+\.\d+s")
SCAN_DURATION_RE = re.compile(r'"scan_duration_seconds": \d+\.?\d*')
TIME_ELAPSED_RE = re.compile(r"Time elapsed: \d+\.\d+s")
SCAN_COMPLETED_RE = re.compile(r"Scan completed in \d+\.\d+s")
FILE_SIZE_RE = re.compile(r"\d+ B\)|\(\d+ B\)|\d+\.\d+ KB|\d+\.\d+ MB")


def find_cli() -> list[str]:
    """Return the command to run prepare-ai-context."""
    if shutil.which(CLI_COMMAND):
        return [CLI_COMMAND]
    # fallback: execute the package CLI via the installed package
    return [sys.executable, "-c", "import ai_context_builder.cli as c; import sys; c.main()"]


def normalize(text: str, corpus_path: Path, output_path: Path) -> str:
    """Remove volatile timestamps/paths/durations from generated text."""
    text = text.replace(str(corpus_path), "CORPUS_PATH")
    text = text.replace(str(corpus_path.resolve()), "CORPUS_PATH")
    text = text.replace(str(output_path), "OUTPUT_PATH")
    text = text.replace(str(output_path.resolve()), "OUTPUT_PATH")
    text = TIMESTAMP_RE.sub("TIMESTAMP", text)
    text = DURATION_RE.sub("Duration: DURATION", text)
    text = SCAN_COMPLETED_RE.sub("Scan completed in DURATION", text)
    text = SCAN_DURATION_RE.sub('"scan_duration_seconds": DURATION', text)
    text = TIME_ELAPSED_RE.sub("Time elapsed: DURATION", text)
    # normalize file sizes in trees (e.g. "129 B" -> "SIZE B")
    text = re.sub(r"(\d+\.)?\d+ B", "SIZE B", text)
    text = re.sub(r"(\d+\.)?\d+ KB", "SIZE KB", text)
    text = re.sub(r"(\d+\.)?\d+ MB", "SIZE MB", text)
    return text


def run_prepare(root: Path, output: Path, workers: int = 2) -> subprocess.CompletedProcess[str]:
    """Execute prepare-ai-context on a corpus root."""
    cmd = [
        *find_cli(),
        str(root),
        "--output",
        str(output),
        "--workers",
        str(workers),
        "--no-resume",
    ]
    return subprocess.run(
        cmd,
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def collect_outputs(output_dir: Path) -> dict[str, str]:
    """Collect all text files under output_dir as a relative-path -> text map."""
    files: dict[str, str] = {}
    for path in output_dir.rglob("*"):
        if path.is_file() and not path.name.endswith(".zip"):
            try:
                rel = path.relative_to(output_dir)
                # Versioned archives are an implementation detail, not golden output.
                if ".archive" in rel.parts:
                    continue
                files[str(rel)] = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                files[str(rel)] = "<binary>"
    return files


def load_golden(corpus_name: str) -> dict[str, str] | None:
    golden_file = GOLDEN_DIR / corpus_name / "golden.json"
    if not golden_file.exists():
        return None
    with golden_file.open(encoding="utf-8") as fh:
        return cast(dict[str, str], json.load(fh))


def save_golden(corpus_name: str, files: dict[str, str]) -> None:
    golden_path = GOLDEN_DIR / corpus_name
    golden_path.mkdir(parents=True, exist_ok=True)
    golden_file = golden_path / "golden.json"
    golden_file.write_text(json.dumps(files, indent=2, sort_keys=True), encoding="utf-8")


def compare_outputs(golden: dict[str, str], generated: dict[str, str]) -> list[str]:
    """Return a list of human-readable differences."""
    diffs: list[str] = []
    golden_keys = set(golden.keys())
    generated_keys = set(generated.keys())

    missing = sorted(golden_keys - generated_keys)
    extra = sorted(generated_keys - golden_keys)

    if missing:
        diffs.append(f"Missing files: {', '.join(missing)}")
    if extra:
        diffs.append(f"Extra files: {', '.join(extra)}")

    for key in sorted(golden_keys & generated_keys):
        if golden[key] != generated[key]:
            # Show a unified diff summary
            golden_lines = golden[key].splitlines()
            generated_lines = generated[key].splitlines()
            diff = list(
                difflib.unified_diff(
                    golden_lines,
                    generated_lines,
                    fromfile=f"golden/{key}",
                    tofile=f"generated/{key}",
                    lineterm="",
                    n=2,
                )
            )
            snippet = "\n".join(diff[:40]) if diff else "(content differs but no diff produced)"
            diffs.append(f"Content diff for {key}:\n{snippet}")

    return diffs


def run_corpus(
    corpus_name: str,
    generate: bool,
    workers: int = 2,
) -> tuple[str, list[str]]:
    corpus_path = CORPUS_DIR / corpus_name
    if not corpus_path.is_dir():
        return corpus_name, [f"Corpus path not found: {corpus_path}"]

    with tempfile.TemporaryDirectory(prefix="aicb_regression_") as tmp:
        output_path = Path(tmp) / "output"
        proc = run_prepare(corpus_path, output_path, workers)
        if proc.returncode != 0:
            return corpus_name, [
                f"prepare-ai-context failed with {proc.returncode}:\n{proc.stderr}"
            ]

        generated = collect_outputs(output_path)
        normalized = {
            path: normalize(text, corpus_path, output_path) for path, text in generated.items()
        }

        if generate:
            save_golden(corpus_name, normalized)
            return corpus_name, []

        golden = load_golden(corpus_name)
        if golden is None:
            return corpus_name, [
                f"No golden output for {corpus_name}; run with --generate-golden first."
            ]

        diffs = compare_outputs(golden, normalized)
        return corpus_name, diffs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run ai-context-builder regression tests.")
    parser.add_argument("--generate-golden", action="store_true", help="Generate golden outputs.")
    parser.add_argument("--corpus", help="Run only one corpus.")
    parser.add_argument(
        "--workers", type=int, default=2, help="Parallel workers for prepare-ai-context."
    )
    args = parser.parse_args(argv)

    corpora = (
        [args.corpus] if args.corpus else sorted(d.name for d in CORPUS_DIR.iterdir() if d.is_dir())
    )

    results: list[tuple[str, list[str]]] = []
    for name in corpora:
        results.append(run_corpus(name, args.generate_golden, args.workers))

    lines = ["# Regression Report\n"]
    all_ok = True
    for name, diffs in results:
        if diffs:
            all_ok = False
            lines.append(f"## ❌ {name}\n")
            for d in diffs:
                lines.append(f"```\n{d}\n```\n")
        else:
            lines.append(f"## ✅ {name}\n")
            if args.generate_golden:
                lines.append("Golden output regenerated.\n")
            else:
                lines.append("Output matches golden baseline.\n")

    report = "\n".join(lines)
    REPORT_PATH.write_text(report, encoding="utf-8")
    print(report)

    if all_ok:
        print("\nAll regression tests passed.")
        return 0
    print("\nRegression failures detected.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
