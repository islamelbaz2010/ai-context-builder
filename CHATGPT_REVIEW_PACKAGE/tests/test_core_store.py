"""Tests for CoreRecordStore and ValidationGate (EXE-007)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from ai_context_builder.infrastructure.core_store import (
    CoreRecordStore,
    ValidationGate,
    ValidationResult,
    _parse_frontmatter,
    _render_record,
)

# ---------------------------------------------------------------------------
# Frontmatter helpers
# ---------------------------------------------------------------------------


class TestFrontmatterHelpers:
    def test_parse_frontmatter_with_body(self) -> None:
        text = "---\nid: KB-2026-07-16-001\nstatus: PROPOSED\n---\n\nSome body text."
        fm, body = _parse_frontmatter(text)
        assert fm["id"] == "KB-2026-07-16-001"
        assert fm["status"] == "PROPOSED"
        assert body == "Some body text."

    def test_parse_frontmatter_no_frontmatter(self) -> None:
        text = "Just a plain body with no frontmatter."
        fm, body = _parse_frontmatter(text)
        assert fm == {}
        assert body == text

    def test_parse_frontmatter_empty_body(self) -> None:
        text = "---\nid: KB-2026-07-16-001\n---\n"
        fm, body = _parse_frontmatter(text)
        assert fm["id"] == "KB-2026-07-16-001"
        assert body == ""

    def test_render_record_roundtrip(self) -> None:
        fm: dict[str, Any] = {"id": "KB-2026-07-16-001", "status": "PROPOSED"}
        body = "## Summary\n\nTest knowledge entry."
        rendered = _render_record(fm, body)
        assert rendered.startswith("---\n")
        assert "id: KB-2026-07-16-001" in rendered
        assert "## Summary" in rendered

    def test_parse_render_roundtrip(self) -> None:
        original_fm: dict[str, Any] = {
            "id": "DL-2026-07-16-0001",
            "status": "PROPOSED",
            "trust_domain": "internal",
        }
        original_body = "Decision body."
        rendered = _render_record(original_fm, original_body)
        parsed_fm, parsed_body = _parse_frontmatter(rendered)
        assert parsed_fm["id"] == original_fm["id"]
        assert parsed_fm["trust_domain"] == "internal"
        assert parsed_body.strip() == original_body


# ---------------------------------------------------------------------------
# ValidationResult
# ---------------------------------------------------------------------------


class TestValidationResult:
    def test_valid_result(self) -> None:
        result = ValidationResult(valid=True)
        assert result.valid is True
        assert result.errors == []
        assert result.warnings == []

    def test_invalid_result(self) -> None:
        result = ValidationResult(valid=False, errors=["invalid-id:BAD"])
        assert result.valid is False
        assert "invalid-id:BAD" in result.errors


# ---------------------------------------------------------------------------
# ValidationGate
# ---------------------------------------------------------------------------


class TestValidationGate:
    def setup_method(self) -> None:
        self.gate = ValidationGate()

    def test_valid_kb_record(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "PROPOSED", "trust_domain": "public", "source": "README.md"},
        )
        assert result.valid is True
        assert result.errors == []

    def test_valid_dl_record(self) -> None:
        result = self.gate.validate(
            "DL-2026-07-16-0001",
            {
                "status": "PROPOSED",
                "trust_domain": "internal",
                "evidence_ids": ["KB-2026-07-16-001"],
            },
        )
        assert result.valid is True

    def test_invalid_id(self) -> None:
        result = self.gate.validate("INVALID-001", {"status": "PROPOSED"})
        assert not result.valid
        assert any("invalid-id" in e for e in result.errors)

    def test_ratified_status_rejected(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "RATIFIED", "trust_domain": "public"},
        )
        assert not result.valid
        assert any("status-not-writable-by-engine" in e for e in result.errors)

    def test_proposed_status_accepted(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "PROPOSED", "trust_domain": "public"},
        )
        assert result.valid

    def test_rejected_status_accepted(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "REJECTED", "trust_domain": "public"},
        )
        assert result.valid

    def test_deprecated_status_accepted(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "DEPRECATED", "trust_domain": "public"},
        )
        assert result.valid

    def test_superseded_status_accepted(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "SUPERSEDED", "trust_domain": "public"},
        )
        assert result.valid

    def test_invalid_trust_domain(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "PROPOSED", "trust_domain": "ultra-secret"},
        )
        assert not result.valid
        assert any("invalid-trust-domain" in e for e in result.errors)

    def test_valid_trust_domains(self) -> None:
        for domain in ("public", "internal", "confidential", "restricted"):
            result = self.gate.validate(
                "KB-2026-07-16-001",
                {"status": "PROPOSED", "trust_domain": domain},
            )
            assert result.valid, f"Expected {domain!r} to be valid"

    def test_invalid_authority_tier(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {
                "status": "PROPOSED",
                "trust_domain": "public",
                "proposed_authority_tier": "supreme",
            },
        )
        assert not result.valid
        assert any("invalid-authority-tier" in e for e in result.errors)

    def test_valid_authority_tier(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {
                "status": "PROPOSED",
                "trust_domain": "public",
                "proposed_authority_tier": "tactical",
            },
        )
        assert result.valid

    def test_no_authority_tier_is_ok(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "PROPOSED", "trust_domain": "public"},
        )
        assert result.valid

    def test_kb_without_evidence_emits_warning(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "PROPOSED", "trust_domain": "public"},
        )
        assert result.valid
        assert any("no-evidence-source-attached" in w for w in result.warnings)

    def test_kb_with_source_no_warning(self) -> None:
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"status": "PROPOSED", "trust_domain": "public", "source": "docs/arch.md"},
        )
        assert result.valid
        assert not any("no-evidence" in w for w in result.warnings)

    def test_empty_status_is_permitted(self) -> None:
        """An empty status field means the caller hasn't set it yet — not an error."""
        result = self.gate.validate(
            "KB-2026-07-16-001",
            {"trust_domain": "public"},
        )
        assert result.valid

    def test_reg_id_is_valid(self) -> None:
        result = self.gate.validate(
            "REG-REPO-AICB-001",
            {"status": "PROPOSED", "trust_domain": "public"},
        )
        assert result.valid


# ---------------------------------------------------------------------------
# CoreRecordStore
# ---------------------------------------------------------------------------


class TestCoreRecordStore:
    @pytest.fixture
    def store(self, tmp_path: Path) -> CoreRecordStore:
        return CoreRecordStore(tmp_path)

    def test_write_proposal_creates_file(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "KB-2026-07-16-001", "status": "PROPOSED"}
        path = store.write_proposal("knowledge", "KB-2026-07-16-001", fm, "Body text.")
        assert path.exists()
        assert path.name == "KB-2026-07-16-001.md"
        assert "proposals" in str(path)
        assert "knowledge" in str(path)

    def test_write_proposal_idempotency_raises(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "KB-2026-07-16-001", "status": "PROPOSED"}
        store.write_proposal("knowledge", "KB-2026-07-16-001", fm)
        with pytest.raises(FileExistsError):
            store.write_proposal("knowledge", "KB-2026-07-16-001", fm)

    def test_write_session_creates_file(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "SES-2026-07-16-001", "status": "open"}
        path = store.write_session("SES-2026-07-16-001", fm, "Session started.")
        assert path.exists()
        assert path.parent.name == "sessions"

    def test_write_session_duplicate_raises(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "SES-2026-07-16-001"}
        store.write_session("SES-2026-07-16-001", fm)
        with pytest.raises(FileExistsError):
            store.write_session("SES-2026-07-16-001", fm)

    def test_update_session_overwrites(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "SES-2026-07-16-001", "status": "open"}
        store.write_session("SES-2026-07-16-001", fm)
        updated_fm: dict[str, Any] = {"id": "SES-2026-07-16-001", "status": "closed"}
        path = store.update_session("SES-2026-07-16-001", updated_fm, "Closed.")
        parsed_fm, _ = store.read(path)
        assert parsed_fm["status"] == "closed"

    def test_update_session_creates_if_absent(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "SES-2026-07-16-001", "status": "open"}
        path = store.update_session("SES-2026-07-16-001", fm)
        assert path.exists()

    def test_read_returns_frontmatter_and_body(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "KB-2026-07-16-001", "status": "PROPOSED"}
        path = store.write_proposal("knowledge", "KB-2026-07-16-001", fm, "Body text.")
        read_fm, read_body = store.read(path)
        assert read_fm["id"] == "KB-2026-07-16-001"
        assert "Body text." in read_body

    def test_find_by_id_proposal(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "KB-2026-07-16-001", "status": "PROPOSED"}
        store.write_proposal("knowledge", "KB-2026-07-16-001", fm)
        found = store.find_by_id("KB-2026-07-16-001")
        assert found is not None
        assert found.name == "KB-2026-07-16-001.md"

    def test_find_by_id_session(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "SES-2026-07-16-001"}
        store.write_session("SES-2026-07-16-001", fm)
        found = store.find_by_id("SES-2026-07-16-001")
        assert found is not None

    def test_find_by_id_missing_returns_none(self, store: CoreRecordStore) -> None:
        assert store.find_by_id("KB-2099-01-01-001") is None

    def test_exists_true(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "KB-2026-07-16-001"}
        store.write_proposal("knowledge", "KB-2026-07-16-001", fm)
        assert store.exists("KB-2026-07-16-001") is True

    def test_exists_false(self, store: CoreRecordStore) -> None:
        assert store.exists("KB-2099-01-01-001") is False

    def test_list_proposals_all(self, store: CoreRecordStore) -> None:
        for rid in ("KB-2026-07-16-001", "KB-2026-07-16-002"):
            store.write_proposal("knowledge", rid, {"id": rid})
        store.write_proposal("decisions", "DL-2026-07-16-0001", {"id": "DL-2026-07-16-0001"})
        all_proposals = store.list_proposals()
        assert len(all_proposals) == 3

    def test_list_proposals_filtered_by_type(self, store: CoreRecordStore) -> None:
        for rid in ("KB-2026-07-16-001", "KB-2026-07-16-002"):
            store.write_proposal("knowledge", rid, {"id": rid})
        store.write_proposal("decisions", "DL-2026-07-16-0001", {"id": "DL-2026-07-16-0001"})
        kb_proposals = store.list_proposals("knowledge")
        assert len(kb_proposals) == 2
        dl_proposals = store.list_proposals("decisions")
        assert len(dl_proposals) == 1

    def test_list_proposals_empty_store(self, store: CoreRecordStore) -> None:
        assert store.list_proposals() == []

    def test_list_proposals_unknown_type_returns_empty(self, store: CoreRecordStore) -> None:
        store.write_proposal("knowledge", "KB-2026-07-16-001", {"id": "KB-2026-07-16-001"})
        assert store.list_proposals("nonexistent") == []

    def test_mark_superseded(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "KB-2026-07-16-001", "status": "PROPOSED"}
        path = store.write_proposal("knowledge", "KB-2026-07-16-001", fm)
        store.mark_superseded(path, "KB-2026-07-16-002")
        read_fm, _ = store.read(path)
        assert read_fm["status"] == "SUPERSEDED"
        assert read_fm["superseded_by"] == "KB-2026-07-16-002"

    def test_mark_superseded_ratified_raises(self, store: CoreRecordStore) -> None:
        fm: dict[str, Any] = {"id": "KB-2026-07-16-001", "status": "RATIFIED"}
        path = store.write_proposal("knowledge", "KB-2026-07-16-001", fm)
        with pytest.raises(PermissionError):
            store.mark_superseded(path, "KB-2026-07-16-002")

    def test_root_property(self, store: CoreRecordStore, tmp_path: Path) -> None:
        assert store.root == tmp_path
