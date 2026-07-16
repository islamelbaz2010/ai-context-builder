"""Tests for the human confirmation workflow (B-07 / EXE-040)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from ai_context_builder.application.services.confirmation_service import (
    ConfirmationService,
)
from ai_context_builder.application.services.knowledge_base_service import (
    KnowledgeBaseService,
)
from ai_context_builder.application.services.notification_service import (
    NotificationService,
)
from ai_context_builder.domain.eunoia_entities import EventType
from ai_context_builder.domain.events import EventLogger
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _parse_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if len(parts) >= 3:
        return yaml.safe_load(parts[1]) or {}
    return {}


@pytest.fixture()
def confirm_setup(tmp_path: Path) -> tuple[CoreRecordStore, ConfirmationService, EventLogger]:
    eunoia_root = tmp_path / ".eunoia"
    eunoia_root.mkdir(parents=True, exist_ok=True)
    store = CoreRecordStore(eunoia_root)
    allocator = PersistentIdentityAllocator(eunoia_root)
    event_logger = EventLogger(
        log_path=eunoia_root / "events" / "events.log",
        allocator=allocator,
    )
    notification_svc = NotificationService(event_logger)
    return store, ConfirmationService(store, notification_svc), event_logger


class TestConfirmationService:
    def test_confirm_creates_ratified_record(
        self,
        confirm_setup: tuple[CoreRecordStore, ConfirmationService, EventLogger],
        tmp_path: Path,
    ) -> None:
        store, confirmation_svc, _ = confirm_setup
        eunoia_root = tmp_path / ".eunoia"
        allocator = PersistentIdentityAllocator(eunoia_root)
        kb_service = KnowledgeBaseService(store, allocator)
        entry, proposal_path, _ = kb_service.propose(
            kind="concept",
            name="ContextEngine",
            trust_domain="internal",
            body="A concept.",
        )

        ratified_path = confirmation_svc.confirm(entry.id, confirmed_by="Test User")

        assert ratified_path.exists()
        assert ratified_path.parent.name == "knowledge"
        fm = _parse_frontmatter(ratified_path)
        assert fm["status"] == "RATIFIED"
        assert fm["confirmed_by"] == "Test User"
        assert "confirmed_at" in fm

        # Original proposal is now SUPERSEDED
        proposal_fm = _parse_frontmatter(proposal_path)
        assert proposal_fm["status"] == "SUPERSEDED"
        assert proposal_fm["superseded_by"] == entry.id

    def test_confirm_blocks_ai_ratification(
        self,
        confirm_setup: tuple[CoreRecordStore, ConfirmationService, EventLogger],
        tmp_path: Path,
    ) -> None:
        store, confirmation_svc, _ = confirm_setup
        eunoia_root = tmp_path / ".eunoia"
        allocator = PersistentIdentityAllocator(eunoia_root)
        kb_service = KnowledgeBaseService(store, allocator)
        entry, _, _ = kb_service.propose(kind="mission", name="Mission", body="Mission")

        with pytest.raises(PermissionError):
            confirmation_svc.confirm(entry.id, confirmed_by="eunoia-context-engine")

    def test_confirm_emits_notification(
        self,
        confirm_setup: tuple[CoreRecordStore, ConfirmationService, EventLogger],
        tmp_path: Path,
    ) -> None:
        store, confirmation_svc, event_logger = confirm_setup
        eunoia_root = tmp_path / ".eunoia"
        allocator = PersistentIdentityAllocator(eunoia_root)
        kb_service = KnowledgeBaseService(store, allocator)
        entry, _, _ = kb_service.propose(kind="mission", name="M", body="M")

        confirmation_svc.confirm(entry.id, session_id="SES-2026-07-16-001")

        ratified_events = [
            e
            for e in event_logger.events
            if e.event_type == EventType.RECORD_RATIFIED and e.record_id == entry.id
        ]
        assert len(ratified_events) == 1
        assert ratified_events[0].metadata["confirmed_by"] == "human"
        assert ratified_events[0].session_id == "SES-2026-07-16-001"

    def test_reject_updates_proposal(
        self,
        confirm_setup: tuple[CoreRecordStore, ConfirmationService, EventLogger],
        tmp_path: Path,
    ) -> None:
        store, confirmation_svc, _ = confirm_setup
        eunoia_root = tmp_path / ".eunoia"
        allocator = PersistentIdentityAllocator(eunoia_root)
        kb_service = KnowledgeBaseService(store, allocator)
        entry, proposal_path, _ = kb_service.propose(kind="mission", name="M", body="M")

        returned_path = confirmation_svc.reject(
            entry.id,
            reason="Out of scope",
            rejected_by="Reviewer",
            session_id="SES-2026-07-16-001",
        )

        assert returned_path == proposal_path
        fm = _parse_frontmatter(proposal_path)
        assert fm["status"] == "REJECTED"
        assert fm["rejection_reason"] == "Out of scope"
        assert fm["rejected_by"] == "Reviewer"
        assert "rejected_at" in fm

    def test_reject_requires_reason(
        self,
        confirm_setup: tuple[CoreRecordStore, ConfirmationService, EventLogger],
        tmp_path: Path,
    ) -> None:
        store, confirmation_svc, _ = confirm_setup
        eunoia_root = tmp_path / ".eunoia"
        allocator = PersistentIdentityAllocator(eunoia_root)
        kb_service = KnowledgeBaseService(store, allocator)
        entry, _, _ = kb_service.propose(kind="mission", name="M", body="M")

        with pytest.raises(ValueError):
            confirmation_svc.reject(entry.id, reason="")

    def test_confirm_prevents_double_confirm(
        self,
        confirm_setup: tuple[CoreRecordStore, ConfirmationService, EventLogger],
        tmp_path: Path,
    ) -> None:
        store, confirmation_svc, _ = confirm_setup
        eunoia_root = tmp_path / ".eunoia"
        allocator = PersistentIdentityAllocator(eunoia_root)
        kb_service = KnowledgeBaseService(store, allocator)
        entry, _, _ = kb_service.propose(kind="mission", name="M", body="M")

        confirmation_svc.confirm(entry.id)
        with pytest.raises(ValueError):
            confirmation_svc.confirm(entry.id)

    def test_confirm_registry_record(
        self,
        confirm_setup: tuple[CoreRecordStore, ConfirmationService, EventLogger],
        tmp_path: Path,
    ) -> None:
        store, confirmation_svc, _ = confirm_setup
        eunoia_root = tmp_path / ".eunoia"
        allocator = PersistentIdentityAllocator(eunoia_root)
        from ai_context_builder.application.services.registry_service import (
            RegistryService,
        )
        from ai_context_builder.domain.eunoia_entities import RegistryEntityType

        registry_svc = RegistryService(store, allocator)
        repo, _, _ = registry_svc.propose(
            entity_type=RegistryEntityType.REPOSITORY,
            short_name="DEMO",
            name="demo",
            trust_domain="internal",
        )

        ratified_path = confirmation_svc.confirm(repo.id, confirmed_by="Admin")

        assert ratified_path.parent.name == "registry"
        fm = _parse_frontmatter(ratified_path)
        assert fm["status"] == "RATIFIED"
