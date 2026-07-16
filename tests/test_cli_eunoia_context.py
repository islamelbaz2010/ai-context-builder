"""CLI smoke test for `eunoia context` (B-06)."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from ai_context_builder.application.services.session_record_service import (
    SessionRecordService,
)
from ai_context_builder.cli import eunoia_group
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def test_eunoia_context_cli_smoke(tmp_path: Path) -> None:
    workspace = tmp_path / ".eunoia"
    workspace.mkdir(parents=True, exist_ok=True)

    store = CoreRecordStore(workspace)
    allocator = PersistentIdentityAllocator(workspace)
    session_svc = SessionRecordService(store, allocator)
    session, _, _ = session_svc.open_session(
        trust_domain="public",
        metadata={"output_dir": str(tmp_path / "ai-ready")},
    )

    (tmp_path / "ai-ready").mkdir(parents=True, exist_ok=True)

    runner = CliRunner()
    result = runner.invoke(
        eunoia_group,
        [
            "context",
            str(tmp_path),
            "--session",
            session.id,
            "--task",
            "smoke test",
        ],
    )

    assert result.exit_code == 0, result.output
    assert "Context bundle:" in result.output
    assert "CTX-" in result.output

    ctx_files = sorted((workspace / "contexts").glob("*.md"))
    assert len(ctx_files) == 1
    json_files = sorted((workspace / "contexts").glob("*.json"))
    assert len(json_files) == 1

    data = json.loads(json_files[0].read_text(encoding="utf-8"))
    assert data["session_id"] == session.id
    assert data["metadata"]["task_description"] == "smoke test"

    # Session record should reference the new bundle.
    fm, _ = store.read(workspace / "sessions" / f"{session.id}.md")
    assert data["id"] in fm["context_bundle_ids"]
