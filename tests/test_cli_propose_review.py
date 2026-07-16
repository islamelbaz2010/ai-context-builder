"""CLI smoke tests for `eunoia propose` and `eunoia review` (B-08)."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from ai_context_builder.cli import eunoia_group
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def test_eunoia_propose_cli_smoke(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)
    for subdir in ("proposals", "knowledge", "decisions", "registry", "references"):
        (workspace / subdir).mkdir(parents=True, exist_ok=True)

    # Make tmp_path a project root.
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "demo"\n', encoding="utf-8")
    (tmp_path / "README.md").write_text("# Demo\n", encoding="utf-8")
    output_dir = tmp_path / "ai-ready"

    runner = CliRunner()
    result = runner.invoke(
        eunoia_group,
        [
            "propose",
            str(tmp_path),
            "--output",
            str(output_dir),
            "--force",
        ],
    )

    assert result.exit_code == 0, result.output
    assert "Proposals emitted" in result.output

    store = CoreRecordStore(workspace)
    proposals = store.list_proposals()
    assert any("KB-" in p.name for p in proposals) or any("REG-" in p.name for p in proposals)


def test_eunoia_review_cli_smoke(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)
    for subdir in ("proposals", "proposals/knowledge", "knowledge", "reviews"):
        (workspace / subdir).mkdir(parents=True, exist_ok=True)

    # Create a proposed and a ratified record.
    (workspace / "proposals" / "knowledge" / "KB-2026-07-16-001.md").write_text(
        "---\nid: KB-2026-07-16-001\nstatus: PROPOSED\ntrust_domain: public\nkind: concept\nname: Foo\nconfidence: HIGH\n---\n",
        encoding="utf-8",
    )
    (workspace / "knowledge" / "KB-2026-07-16-002.md").write_text(
        "---\nid: KB-2026-07-16-002\nstatus: RATIFIED\ntrust_domain: public\nkind: concept\nname: Bar\nconfidence: HIGH\n---\n",
        encoding="utf-8",
    )

    runner = CliRunner()
    result = runner.invoke(eunoia_group, ["review", str(tmp_path)])

    assert result.exit_code == 0, result.output
    assert "Weekly review:" in result.output
    assert "Pending proposals: 1" in result.output
    assert "Ratified records: 1" in result.output

    report_files = sorted((workspace / "reviews").glob("WEEKLY_REVIEW-*.md"))
    assert len(report_files) == 1
