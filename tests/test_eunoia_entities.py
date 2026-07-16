"""Tests for EPOS-aligned domain entities (EXE-001)."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from ai_context_builder.domain.eunoia_entities import (
    AuthorityTier,
    ContextBundle,
    Decision,
    Event,
    EventSeverity,
    EventType,
    KnowledgeEntry,
    Record,
    RecordStatus,
    RegistryEntity,
    RegistryEntityType,
    SessionRecord,
)


# ---------------------------------------------------------------------------
# RecordStatus
# ---------------------------------------------------------------------------


def test_record_status_values() -> None:
    assert RecordStatus.PROPOSED.value == "PROPOSED"
    assert RecordStatus.RATIFIED.value == "RATIFIED"
    assert RecordStatus.REJECTED.value == "REJECTED"
    assert RecordStatus.SUPERSEDED.value == "SUPERSEDED"
    assert RecordStatus.DEPRECATED.value == "DEPRECATED"


def test_record_status_is_str_enum() -> None:
    assert RecordStatus.PROPOSED == "PROPOSED"


# ---------------------------------------------------------------------------
# AuthorityTier
# ---------------------------------------------------------------------------


def test_authority_tier_values() -> None:
    tiers = {t.value for t in AuthorityTier}
    assert tiers == {"constitutional", "architectural", "strategic", "tactical", "operational"}


def test_authority_tier_is_str_enum() -> None:
    assert AuthorityTier.TACTICAL == "tactical"


# ---------------------------------------------------------------------------
# RegistryEntityType
# ---------------------------------------------------------------------------


def test_registry_entity_type_values() -> None:
    assert RegistryEntityType.REPOSITORY.value == "Repository"
    assert RegistryEntityType.PROJECT.value == "Project"
    assert RegistryEntityType.PRODUCT.value == "Product"
    assert RegistryEntityType.PRINCIPAL.value == "Principal"
    assert RegistryEntityType.AGENT.value == "Agent"
    assert RegistryEntityType.EPOS_INSTANCE.value == "EposInstance"


# ---------------------------------------------------------------------------
# EventSeverity and EventType
# ---------------------------------------------------------------------------


def test_event_severity_values() -> None:
    assert {s.value for s in EventSeverity} == {"INFO", "WARNING", "ERROR", "CRITICAL"}


def test_event_type_contains_expected_values() -> None:
    assert EventType.RECORD_CREATED.value == "record_created"
    assert EventType.REFERENCE_BROKEN.value == "reference_broken"
    assert EventType.ACCESS_DENIED.value == "access_denied"
    assert EventType.SCAN_COMPLETED.value == "scan_completed"


# ---------------------------------------------------------------------------
# Record
# ---------------------------------------------------------------------------


def test_record_defaults() -> None:
    r = Record(id="KB-2026-07-16-001")
    assert r.status == RecordStatus.PROPOSED
    assert r.proposed_by == "eunoia-context-engine"
    assert r.proposed_authority_tier == AuthorityTier.TACTICAL
    assert r.trust_domain == "public"
    assert r.supersedes is None
    assert r.superseded_by is None
    assert r.metadata == {}


def test_record_supersession_link() -> None:
    old = Record(id="KB-2026-07-15-001")
    new = Record(id="KB-2026-07-16-001", supersedes="KB-2026-07-15-001")
    old.superseded_by = new.id
    assert new.supersedes == old.id
    assert old.superseded_by == new.id


# ---------------------------------------------------------------------------
# RegistryEntity
# ---------------------------------------------------------------------------


def test_registry_entity_defaults() -> None:
    entity = RegistryEntity(
        id="REG-REPO-AICB-001",
        name="ai-context-builder",
        entity_type=RegistryEntityType.REPOSITORY,
    )
    assert entity.status == RecordStatus.PROPOSED
    assert entity.lifecycle == "active"
    assert entity.trust_domain == "public"
    assert entity.aliases == []


def test_registry_entity_with_aliases() -> None:
    entity = RegistryEntity(
        id="REG-REPO-AICB-001",
        name="ai-context-builder",
        entity_type=RegistryEntityType.REPOSITORY,
        aliases=["AICB", "ai-context-builder"],
    )
    assert "AICB" in entity.aliases


# ---------------------------------------------------------------------------
# Decision
# ---------------------------------------------------------------------------


def test_decision_defaults() -> None:
    d = Decision(
        id="DL-2026-07-16-0001",
        title="Use PostgreSQL",
        decision="We will use PostgreSQL as the primary database.",
    )
    assert d.status == RecordStatus.PROPOSED
    assert d.extracted_status == "decided"
    assert d.proposed_by == "eunoia-context-engine"
    assert d.alternatives == []


def test_decision_status_is_always_proposed() -> None:
    d = Decision(
        id="DL-2026-07-16-0001",
        title="Use PostgreSQL",
        decision="Use PostgreSQL.",
        extracted_status="accepted",
    )
    assert d.status == RecordStatus.PROPOSED
    assert d.extracted_status == "accepted"


def test_decision_with_alternatives() -> None:
    d = Decision(
        id="DL-2026-07-16-0002",
        title="Choose DB",
        decision="Use PostgreSQL.",
        alternatives=["MySQL", "SQLite"],
        reason="Team expertise.",
        tradeoffs="Operational overhead.",
    )
    assert len(d.alternatives) == 2
    assert d.reason == "Team expertise."


# ---------------------------------------------------------------------------
# KnowledgeEntry
# ---------------------------------------------------------------------------


def test_knowledge_entry_defaults() -> None:
    ke = KnowledgeEntry(
        id="KB-2026-07-16-001",
        kind="concept",
        name="Trust Domain",
    )
    assert ke.confidence == "Speculative"
    assert ke.status == RecordStatus.PROPOSED
    assert ke.trust_domain == "public"
    assert ke.canonical_id is None
    assert ke.duplicate_of is None


def test_knowledge_entry_deduplication_fields() -> None:
    ke = KnowledgeEntry(
        id="KB-2026-07-16-002",
        kind="term",
        name="Context Bundle",
        canonical_id="KB-2026-07-15-001",
        duplicate_of="KB-2026-07-15-001",
    )
    assert ke.canonical_id == "KB-2026-07-15-001"
    assert ke.duplicate_of == "KB-2026-07-15-001"


# ---------------------------------------------------------------------------
# SessionRecord
# ---------------------------------------------------------------------------


def test_session_record_defaults() -> None:
    ses = SessionRecord(id="SES-2026-07-16-001")
    assert ses.status == "open"
    assert ses.closed_at is None
    assert ses.event_ids == []
    assert ses.context_bundle_ids == []


def test_session_record_close() -> None:
    ses = SessionRecord(id="SES-2026-07-16-001")
    ses.status = "closed"
    ses.closed_at = datetime.now(timezone.utc)
    assert ses.status == "closed"
    assert ses.closed_at is not None


# ---------------------------------------------------------------------------
# ContextBundle
# ---------------------------------------------------------------------------


def test_context_bundle_defaults() -> None:
    bundle = ContextBundle(
        id="CTX-2026-07-16-001",
        session_id="SES-2026-07-16-001",
    )
    assert bundle.trust_domain == "public"
    assert bundle.knowledge_entry_ids == []
    assert bundle.decision_ids == []
    assert bundle.registry_entity_ids == []


# ---------------------------------------------------------------------------
# Event
# ---------------------------------------------------------------------------


def test_event_defaults() -> None:
    ev = Event(id="EVT-2026-07-16-001", event_type=EventType.RECORD_CREATED)
    assert ev.severity == EventSeverity.INFO
    assert ev.record_id is None
    assert ev.session_id is None
    assert ev.message == ""
    assert ev.metadata == {}


def test_event_with_all_fields() -> None:
    ev = Event(
        id="EVT-2026-07-16-002",
        event_type=EventType.VALIDATION_FAILED,
        severity=EventSeverity.ERROR,
        record_id="KB-2026-07-16-001",
        session_id="SES-2026-07-16-001",
        message="Reference target not found",
        metadata={"rule": "reference-integrity"},
    )
    assert ev.severity == EventSeverity.ERROR
    assert ev.record_id == "KB-2026-07-16-001"
    assert ev.metadata["rule"] == "reference-integrity"


# ---------------------------------------------------------------------------
# Evidence backward compatibility (merge check)
# ---------------------------------------------------------------------------


def test_evidence_backward_compat_positional() -> None:
    """Existing positional construction still works after adding line_range/commit."""
    from ai_context_builder.domain.entities import ConfidenceLevel, Evidence

    ev = Evidence("Mission statement", "README.md", ConfidenceLevel.HIGH, "mission")
    assert ev.statement == "Mission statement"
    assert ev.source_path == "README.md"
    assert ev.confidence == ConfidenceLevel.HIGH
    assert ev.category == "mission"
    assert ev.line_range is None
    assert ev.commit is None


def test_evidence_with_line_range_and_commit() -> None:
    from ai_context_builder.domain.entities import ConfidenceLevel, Evidence

    ev = Evidence(
        statement="We decided to use PostgreSQL.",
        source_path="docs/adr/0001.md",
        confidence=ConfidenceLevel.HIGH,
        category="decision",
        line_range="4-6",
        commit="a1b2c3d",
    )
    assert ev.line_range == "4-6"
    assert ev.commit == "a1b2c3d"
