"""CLI smoke tests for `eunoia confirm` and `eunoia reject` (B-07)."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from ai_context_builder.application.services.knowledge_base_service import (
    KnowledgeBaseService,
)
from ai_context_builder.cli import eunoia_group
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def test_eunoia_confirm_cli_smoke(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)

    store = CoreRecordStore(workspace)
    allocator = PersistentIdentityAllocator(workspace)
    kb_service = KnowledgeBaseService(store, allocator)
    entry, _, _ = kb_service.propose(kind="concept", name="Foo", trust_domain="public")

    runner = CliRunner()
    result = runner.invoke(
        eunoia_group,
        [
            "confirm",
            str(tmp_path),
            "--id",
            entry.id,
            "--confirmed-by",
            "Test User",
        ],
    )

    assert result.exit_code == 0, result.output
    assert "Ratified:" in result.output
    assert entry.id in result.output

    ratified_path = workspace / "knowledge" / f"{entry.id}.md"
    assert ratified_path.exists()
    proposal_path = workspace / "proposals" / "knowledge" / f"{entry.id}.md"
    assert "SUPERSEDED" in proposal_path.read_text(encoding="utf-8")


def test_eunoia_reject_cli_smoke(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)

    store = CoreRecordStore(workspace)
    allocator = PersistentIdentityAllocator(workspace)
    kb_service = KnowledgeBaseService(store, allocator)
    entry, proposal_path, _ = kb_service.propose(kind="concept", name="Bar", trust_domain="public")

    runner = CliRunner()
    result = runner.invoke(
        eunoia_group,
        [
            "reject",
            str(tmp_path),
            "--id",
            entry.id,
            "--reason",
            "Out of scope",
            "--rejected-by",
            "Reviewer",
        ],
    )

    assert result.exit_code == 0, result.output
    assert "Rejected:" in result.output
    assert entry.id in result.output
    text = proposal_path.read_text(encoding="utf-8")
    assert "REJECTED" in text
    assert "Out of scope" in text
