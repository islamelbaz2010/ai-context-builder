"""Shared helpers for verification scripts."""

from __future__ import annotations

import argparse
from pathlib import Path


def default_output_dir() -> Path:
    return Path("AI_READY")


def parse_output_arg() -> Path:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=default_output_dir(),
        help="Output directory from prepare-ai-context",
    )
    return parser.parse_args().output


def discover_project_dirs(output_dir: Path) -> list[Path]:
    """Return subdirectories containing AI_CONTEXT.md."""
    if not output_dir.exists():
        return []
    return sorted(d for d in output_dir.iterdir() if d.is_dir() and (d / "AI_CONTEXT.md").exists())


def report(name: str, checks: list[tuple[str, bool]]) -> int:
    """Print a verification report and return 0 if all checks passed."""
    print(f"# {name}")
    all_ok = True
    for label, ok in checks:
        mark = "✅" if ok else "❌"
        print(f"  {mark} {label}")
        if not ok:
            all_ok = False
    return 0 if all_ok else 1
