"""CLI smoke tests for B-10..B-13 eunoia commands."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from click.testing import CliRunner

from ai_context_builder.cli import eunoia_group


def _write_record(path: Path, frontmatter: dict[str, Any], body: str = "") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fm_yaml = yaml.safe_dump(frontmatter, sort_keys=False, allow_unicode=True)
    path.write_text(f"---\n{fm_yaml}---\n\n{body}", encoding="utf-8")


def _init_workspace(tmp_path: Path) -> Path:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)
    for subdir in (
        "proposals",
        "proposals/knowledge",
        "proposals/decisions",
        "proposals/registry",
        "proposals/references",
        "knowledge",
        "decisions",
        "registry",
        "references",
        "sessions",
        "contexts",
        "events",
        "reviews",
        "audit",
    ):
        (workspace / subdir).mkdir(parents=True, exist_ok=True)
    return workspace


def test_eunoia_audit_cli_smoke(tmp_path: Path) -> None:
    workspace = _init_workspace(tmp_path)
    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md",
        {
            "id": "KB-2026-07-15-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "concept",
            "name": "User",
            "confidence": "MEDIUM",
            "proposed_authority_tier": "tactical",
            "evidence_ids": ["PTR-2026-07-15-999"],
        },
    )

    runner = CliRunner()
    result = runner.invoke(eunoia_group, ["audit", str(tmp_path)])

    assert result.exit_code == 1, result.output
    assert "Reference audit:" in result.output
    assert "Broken references/pointers:" in result.output
    assert (workspace / "audit" / "REFERENCES.md").exists()


def test_eunoia_canonicalize_cli_smoke(tmp_path: Path) -> None:
    workspace = _init_workspace(tmp_path)
    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md",
        {
            "id": "KB-2026-07-15-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "concept",
            "name": "User Service",
            "confidence": "MEDIUM",
            "proposed_authority_tier": "tactical",
        },
    )
    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-002.md",
        {
            "id": "KB-2026-07-15-002",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "concept",
            "name": "user service",
            "aliases": ["User Service"],
            "confidence": "HIGH",
            "proposed_authority_tier": "tactical",
        },
    )

    output_dir = tmp_path / "ai-ready"
    runner = CliRunner()
    result = runner.invoke(
        eunoia_group,
        ["canonicalize", str(tmp_path), "--output", str(output_dir)],
    )

    assert result.exit_code == 0, result.output
    assert "Canonical objects:" in result.output
    assert (output_dir / "CANONICAL_OBJECTS.md").exists()


def test_eunoia_health_cli_smoke(tmp_path: Path) -> None:
    workspace = _init_workspace(tmp_path)
    _write_record(
        workspace / "proposals" / "knowledge" / "KB-2026-07-15-001.md",
        {
            "id": "KB-2026-07-15-001",
            "status": "PROPOSED",
            "trust_domain": "public",
            "kind": "concept",
            "name": "User",
            "confidence": "MEDIUM",
            "proposed_authority_tier": "tactical",
        },
    )

    output_dir = tmp_path / "ai-ready"
    runner = CliRunner()
    result = runner.invoke(
        eunoia_group,
        ["health", str(tmp_path), "--output", str(output_dir)],
    )

    assert result.exit_code == 0, result.output
    assert "Governance health score:" in result.output
    assert (output_dir / "GOVERNANCE_HEALTH_SCORE.md").exists()


def test_eunoia_plugin_cli_smoke(tmp_path: Path) -> None:
    plugins_dir = tmp_path / "plugins"
    plugins_dir.mkdir()
    (plugins_dir / "my_plugin.py").write_text(
        """
def register(registry):
    class DummyDetector:
        name = "dummy"
    registry.register_detector(DummyDetector())
""",
        encoding="utf-8",
    )

    runner = CliRunner()
    list_result = runner.invoke(
        eunoia_group,
        ["plugin", "list", str(tmp_path), "--plugins-dir", str(plugins_dir)],
    )
    assert list_result.exit_code == 0, list_result.output
    assert "my_plugin" in list_result.output

    load_result = runner.invoke(
        eunoia_group,
        ["plugin", "load", str(tmp_path), "my_plugin", "--plugins-dir", str(plugins_dir)],
    )
    assert load_result.exit_code == 0, load_result.output
    assert "Loaded plugin my_plugin" in load_result.output
    assert "1" in load_result.output
