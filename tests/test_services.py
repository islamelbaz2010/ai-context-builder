"""Tests for Wave 1 application services (EXE-010 through EXE-015)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest
from ai_context_builder.application.services.decision_log_service import DecisionLogService
from ai_context_builder.application.services.knowledge_base_service import KnowledgeBaseService
from ai_context_builder.application.services.notification_service import NotificationService
from ai_context_builder.application.services.registry_service import RegistryService
from ai_context_builder.application.services.session_record_service import SessionRecordService
from ai_context_builder.application.services.trust_domain_service import TrustDomainService
from ai_context_builder.domain.entities import ConfidenceLevel
from ai_context_builder.domain.eunoia_entities import RegistryEntityType
from ai_context_builder.domain.events import EventLogger
from ai_context_builder.domain.identity import IdentityAllocator
from ai_context_builder.domain.trust import TrustDomain
from ai_context_builder.infrastructure.core_store import CoreRecordStore

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def store(tmp_path: Path) -> CoreRecordStore:
    return CoreRecordStore(tmp_path)


@pytest.fixture
def allocator() -> IdentityAllocator:
    return IdentityAllocator(today=date(2026, 7, 16))


# ---------------------------------------------------------------------------
# RegistryService (EXE-010)
# ---------------------------------------------------------------------------


class TestRegistryService:
    def test_propose_creates_file(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = RegistryService(store, allocator)
        entity, path, result = svc.propose(
            RegistryEntityType.REPOSITORY, "AICB", "AI Context Builder"
        )
        assert path.exists()
        assert entity.name == "AI Context Builder"
        assert result.valid

    def test_propose_uses_reg_id(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = RegistryService(store, allocator)
        entity, _, _ = svc.propose(RegistryEntityType.PROJECT, "MYPROJ", "My Project")
        assert entity.id.startswith("REG-")

    def test_get_returns_frontmatter(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = RegistryService(store, allocator)
        entity, _, _ = svc.propose(RegistryEntityType.REPOSITORY, "AICB", "AI Context Builder")
        result = svc.get(entity.id)
        assert result is not None
        fm, _ = result
        assert fm["name"] == "AI Context Builder"

    def test_get_missing_returns_none(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = RegistryService(store, allocator)
        assert svc.get("REG-REPO-AICB-999") is None

    def test_list_all_returns_files(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = RegistryService(store, allocator)
        svc.propose(RegistryEntityType.REPOSITORY, "A", "Project A")
        svc.propose(RegistryEntityType.REPOSITORY, "B", "Project B")
        assert len(svc.list_all()) == 2

    def test_propose_invalid_domain_raises(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = RegistryService(store, allocator)
        with pytest.raises(ValueError, match="invalid-trust-domain"):
            svc.propose(RegistryEntityType.REPOSITORY, "AICB", "AICB", trust_domain="galaxy-brain")


# ---------------------------------------------------------------------------
# DecisionLogService (EXE-011)
# ---------------------------------------------------------------------------


class TestDecisionLogService:
    def test_propose_creates_file(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = DecisionLogService(store, allocator)
        decision, path, result = svc.propose("Use PostgreSQL", "We will use PostgreSQL.")
        assert path.exists()
        assert result.valid
        assert decision.title == "Use PostgreSQL"

    def test_propose_uses_dl_id(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        svc = DecisionLogService(store, allocator)
        decision, _, _ = svc.propose("Use Redis", "Use Redis for caching.")
        assert decision.id.startswith("DL-")

    def test_propose_with_evidence_no_warning(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = DecisionLogService(store, allocator)
        _, _, result = svc.propose(
            "Use Redis",
            "Use Redis for caching.",
            evidence_ids=["KB-2026-07-16-001"],
        )
        assert result.valid
        assert not any("no-evidence" in w for w in result.warnings)

    def test_get_returns_frontmatter(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = DecisionLogService(store, allocator)
        decision, _, _ = svc.propose("Use PostgreSQL", "Use PostgreSQL.")
        result = svc.get(decision.id)
        assert result is not None
        fm, _ = result
        assert fm["title"] == "Use PostgreSQL"

    def test_list_all(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        svc = DecisionLogService(store, allocator)
        svc.propose("D1", "Decision 1.")
        svc.propose("D2", "Decision 2.")
        assert len(svc.list_all()) == 2

    def test_supersede(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        svc = DecisionLogService(store, allocator)
        old, _, _ = svc.propose("Old decision", "Old.")
        new, _, _ = svc.propose("New decision", "New.")
        svc.supersede(old.id, new.id)
        result = svc.get(old.id)
        assert result is not None
        fm, _ = result
        assert fm["status"] == "SUPERSEDED"
        assert fm["superseded_by"] == new.id

    def test_supersede_missing_raises(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = DecisionLogService(store, allocator)
        with pytest.raises(FileNotFoundError):
            svc.supersede("DL-2099-01-01-9999", "DL-2026-07-16-0001")

    def test_propose_invalid_domain_raises(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = DecisionLogService(store, allocator)
        with pytest.raises(ValueError, match="invalid-trust-domain"):
            svc.propose("Bad Decision", "Text.", trust_domain="top-secret")


# ---------------------------------------------------------------------------
# KnowledgeBaseService (EXE-012)
# ---------------------------------------------------------------------------


class TestKnowledgeBaseService:
    def test_propose_creates_file(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = KnowledgeBaseService(store, allocator)
        entry, path, result = svc.propose("concept", "Trust Domain")
        assert path.exists()
        assert result.valid
        assert entry.name == "Trust Domain"

    def test_propose_uses_kb_id(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        svc = KnowledgeBaseService(store, allocator)
        entry, _, _ = svc.propose("concept", "Trust Domain")
        assert entry.id.startswith("KB-")

    def test_propose_with_source_no_warning(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = KnowledgeBaseService(store, allocator)
        _, _, result = svc.propose("concept", "Trust Domain", source="docs/adr.md")
        assert not any("no-evidence" in w for w in result.warnings)

    def test_default_confidence_is_speculative(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = KnowledgeBaseService(store, allocator)
        entry, _, _ = svc.propose("concept", "Trust Domain")
        assert entry.confidence == ConfidenceLevel.SPECULATIVE

    def test_high_confidence_stored(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = KnowledgeBaseService(store, allocator)
        entry, _, _ = svc.propose(
            "concept", "Trust Domain", confidence=ConfidenceLevel.HIGH, source="arch.md"
        )
        assert entry.confidence == ConfidenceLevel.HIGH

    def test_list_all(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        svc = KnowledgeBaseService(store, allocator)
        svc.propose("concept", "A")
        svc.propose("term", "B")
        assert len(svc.list_all()) == 2

    def test_mark_canonical(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        svc = KnowledgeBaseService(store, allocator)
        entry, _, _ = svc.propose("concept", "Trust Domain")
        svc.mark_canonical(entry.id, "KB-2026-07-15-001")
        result = svc.get(entry.id)
        assert result is not None
        fm, _ = result
        assert fm["canonical_id"] == "KB-2026-07-15-001"


# ---------------------------------------------------------------------------
# SessionRecordService (EXE-013)
# ---------------------------------------------------------------------------


class TestSessionRecordService:
    def test_open_session_creates_file(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = SessionRecordService(store, allocator)
        session, path, result = svc.open_session()
        assert path.exists()
        assert path.parent.name == "sessions"
        assert result.valid

    def test_open_session_status_open(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = SessionRecordService(store, allocator)
        session, path, _ = svc.open_session()
        fm, _ = store.read(path)
        assert fm["status"] == "open"

    def test_close_session(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        svc = SessionRecordService(store, allocator)
        session, _, _ = svc.open_session()
        path = svc.close_session(session.id)
        fm, _ = store.read(path)
        assert fm["status"] == "closed"
        assert "closed_at" in fm

    def test_close_missing_raises(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        svc = SessionRecordService(store, allocator)
        with pytest.raises(FileNotFoundError):
            svc.close_session("SES-2099-01-01-001")

    def test_get_session(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        svc = SessionRecordService(store, allocator)
        session, _, _ = svc.open_session()
        result = svc.get(session.id)
        assert result is not None
        fm, _ = result
        assert fm["id"] == session.id

    def test_append_event_id(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        svc = SessionRecordService(store, allocator)
        session, path, _ = svc.open_session()
        svc.append_event_id(session.id, "EVT-2026-07-16-001")
        fm, _ = store.read(path)
        assert "EVT-2026-07-16-001" in fm["event_ids"]


# ---------------------------------------------------------------------------
# TrustDomainService (EXE-014)
# ---------------------------------------------------------------------------


class TestTrustDomainService:
    def test_can_read_public_from_internal(self, store: CoreRecordStore) -> None:
        svc = TrustDomainService(store, TrustDomain.INTERNAL)
        assert svc.can_read("public") is True
        assert svc.can_read("internal") is True
        assert svc.can_read("confidential") is False

    def test_read_if_accessible_allows(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        kb_svc = KnowledgeBaseService(store, allocator)
        entry, _, _ = kb_svc.propose("concept", "Test", trust_domain="public", source="x.md")

        trust_svc = TrustDomainService(store, TrustDomain.PUBLIC)
        result = trust_svc.read_if_accessible(entry.id)
        assert result is not None

    def test_read_if_accessible_blocks(
        self, store: CoreRecordStore, allocator: IdentityAllocator
    ) -> None:
        kb_svc = KnowledgeBaseService(store, allocator)
        entry, _, _ = kb_svc.propose("concept", "Secret", trust_domain="restricted", source="x.md")

        trust_svc = TrustDomainService(store, TrustDomain.PUBLIC)
        result = trust_svc.read_if_accessible(entry.id)
        assert result is None

    def test_read_if_accessible_missing(self, store: CoreRecordStore) -> None:
        svc = TrustDomainService(store, TrustDomain.PUBLIC)
        assert svc.read_if_accessible("KB-2099-01-01-001") is None

    def test_filter_paths(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        kb_svc = KnowledgeBaseService(store, allocator)
        pub_entry, _, _ = kb_svc.propose("concept", "Public", trust_domain="public", source="x.md")
        sec_entry, _, _ = kb_svc.propose(
            "concept", "Secret", trust_domain="restricted", source="y.md"
        )

        all_paths = store.list_proposals("knowledge")
        trust_svc = TrustDomainService(store, TrustDomain.PUBLIC)
        visible = trust_svc.filter_paths(all_paths)
        visible_ids = [p.stem for p in visible]
        assert pub_entry.id in visible_ids
        assert sec_entry.id not in visible_ids


# ---------------------------------------------------------------------------
# NotificationService (EXE-015)
# ---------------------------------------------------------------------------


class TestNotificationService:
    @pytest.fixture
    def event_logger(self) -> EventLogger:
        return EventLogger()

    def test_notify_proposal_created_emits_event(self, event_logger: EventLogger) -> None:
        from ai_context_builder.domain.eunoia_entities import EventType

        svc = NotificationService(event_logger, log_notifications=False)
        svc.notify_proposal_created("KB-2026-07-16-001")
        events = event_logger.events
        assert len(events) == 1
        assert events[0].event_type == EventType.RECORD_CREATED

    def test_notify_proposal_superseded(self, event_logger: EventLogger) -> None:
        from ai_context_builder.domain.eunoia_entities import EventType

        svc = NotificationService(event_logger, log_notifications=False)
        svc.notify_proposal_superseded("KB-2026-07-16-001", "KB-2026-07-16-002")
        events = event_logger.events
        assert events[0].event_type == EventType.RECORD_SUPERSEDED

    def test_notify_validation_failed(self, event_logger: EventLogger) -> None:
        from ai_context_builder.domain.eunoia_entities import EventType

        svc = NotificationService(event_logger, log_notifications=False)
        svc.notify_validation_failed("KB-2026-07-16-001", ["invalid-id:BAD"])
        events = event_logger.events
        assert events[0].event_type == EventType.VALIDATION_FAILED

    def test_notify_access_denied(self, event_logger: EventLogger) -> None:
        from ai_context_builder.domain.eunoia_entities import EventType

        svc = NotificationService(event_logger, log_notifications=False)
        svc.notify_access_denied("KB-2026-07-16-001", "public", "restricted")
        events = event_logger.events
        assert events[0].event_type == EventType.ACCESS_DENIED

    def test_multiple_notifications_accumulated(self, event_logger: EventLogger) -> None:
        svc = NotificationService(event_logger, log_notifications=False)
        svc.notify_proposal_created("KB-2026-07-16-001")
        svc.notify_proposal_created("KB-2026-07-16-002")
        assert len(event_logger.events) == 2
