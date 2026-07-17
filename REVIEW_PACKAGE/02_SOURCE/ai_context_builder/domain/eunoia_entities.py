"""EPOS-aligned domain entities.

These extend the existing AICB extraction layer with the governance types
required by the Eunoia Intelligence Platform (EXE-001).  No existing
AICB entities are replaced; this module introduces new canonical types.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from .entities import ConfidenceLevel

# ---------------------------------------------------------------------------
# Core type alias
# ---------------------------------------------------------------------------

Identifier = str
"""EPOS canonical ID string — e.g. 'KB-2026-07-16-001', 'DL-2026-07-16-0001'."""


# ---------------------------------------------------------------------------
# Status and governance enumerations
# ---------------------------------------------------------------------------


class RecordStatus(StrEnum):
    PROPOSED = "PROPOSED"
    RATIFIED = "RATIFIED"
    REJECTED = "REJECTED"
    SUPERSEDED = "SUPERSEDED"
    DEPRECATED = "DEPRECATED"


class AuthorityTier(StrEnum):
    CONSTITUTIONAL = "constitutional"
    ARCHITECTURAL = "architectural"
    STRATEGIC = "strategic"
    TACTICAL = "tactical"
    OPERATIONAL = "operational"


class RegistryEntityType(StrEnum):
    REPOSITORY = "Repository"
    PROJECT = "Project"
    PRODUCT = "Product"
    SERVICE = "Service"
    COMPANY = "Company"
    BUSINESS_UNIT = "BusinessUnit"
    PRINCIPAL = "Principal"
    AGENT = "Agent"
    EPOS_INSTANCE = "EposInstance"
    RELATIONSHIP = "Relationship"


class EventSeverity(StrEnum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class EventType(StrEnum):
    RECORD_CREATED = "record_created"
    RECORD_UPDATED = "record_updated"
    RECORD_SUPERSEDED = "record_superseded"
    RECORD_RATIFIED = "record_ratified"
    RECORD_REJECTED = "record_rejected"
    REFERENCE_BROKEN = "reference_broken"
    POINTER_BROKEN = "pointer_broken"
    VALIDATION_FAILED = "validation_failed"
    VALIDATION_PASSED = "validation_passed"
    ACCESS_DENIED = "access_denied"
    SESSION_STARTED = "session_started"
    SESSION_CLOSED = "session_closed"
    SCAN_STARTED = "scan_started"
    SCAN_COMPLETED = "scan_completed"


# ---------------------------------------------------------------------------
# Core record (base)
# ---------------------------------------------------------------------------


@dataclass
class Record:
    """Base EPOS record — common governance fields shared by all canonical records."""

    id: Identifier
    status: RecordStatus = RecordStatus.PROPOSED
    proposed_by: str = "eunoia-context-engine"
    proposed_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    proposed_authority_tier: AuthorityTier = AuthorityTier.TACTICAL
    trust_domain: str = "public"
    supersedes: Identifier | None = None
    superseded_by: Identifier | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Registry entity
# ---------------------------------------------------------------------------


@dataclass
class RegistryEntity:
    """An entry in the Eunoia Registry (repository, project, product, etc.)."""

    id: Identifier
    name: str
    entity_type: RegistryEntityType
    description: str = ""
    aliases: list[str] = field(default_factory=list)
    owner: str = ""
    lifecycle: str = "active"
    trust_domain: str = "public"
    status: RecordStatus = RecordStatus.PROPOSED
    proposed_by: str = "eunoia-context-engine"
    proposed_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    proposed_authority_tier: AuthorityTier = AuthorityTier.TACTICAL
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Decision (EPOS-aligned)
# ---------------------------------------------------------------------------


@dataclass
class Decision:
    """An EPOS-aligned Decision proposal ready for human confirmation.

    Distinct from the extraction-side ``DecisionRecord`` in ``entities.py``.
    A ``DecisionRecord`` is what the extractor produces; a ``Decision`` is
    what the decision-bridge writes as a governance proposal.
    """

    id: Identifier
    title: str
    decision: str
    reason: str = ""
    tradeoffs: str = ""
    alternatives: list[str] = field(default_factory=list)
    status: RecordStatus = RecordStatus.PROPOSED
    extracted_status: str = "decided"
    proposed_authority_tier: AuthorityTier = AuthorityTier.TACTICAL
    proposed_by: str = "eunoia-context-engine"
    proposed_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    trust_domain: str = "public"
    supersedes: Identifier | None = None
    superseded_by: Identifier | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Knowledge entry (EPOS KB)
# ---------------------------------------------------------------------------


@dataclass
class KnowledgeEntry:
    """An EPOS Knowledge Base entry — concept, term, entity, product, role."""

    id: Identifier
    kind: str
    name: str
    description: str = ""
    source: str = ""
    confidence: ConfidenceLevel = ConfidenceLevel.SPECULATIVE
    status: RecordStatus = RecordStatus.PROPOSED
    proposed_by: str = "eunoia-context-engine"
    proposed_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    proposed_authority_tier: AuthorityTier = AuthorityTier.TACTICAL
    trust_domain: str = "public"
    canonical_id: Identifier | None = None
    duplicate_of: Identifier | None = None
    supersedes: Identifier | None = None
    superseded_by: Identifier | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Session record
# ---------------------------------------------------------------------------


@dataclass
class SessionRecord:
    """Persists the state of an engineering or analysis session (SES-...)."""

    id: Identifier
    started_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    closed_at: datetime | None = None
    scan_root: str = ""
    task_description: str = ""
    status: str = "open"
    trust_domain: str = "public"
    event_ids: list[Identifier] = field(default_factory=list)
    context_bundle_ids: list[Identifier] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Context bundle (minimal — full schema implemented in EXE-039)
# ---------------------------------------------------------------------------


@dataclass
class ContextBundle:
    """A bounded, task-scoped package of relevant knowledge (CTX-...)."""

    id: Identifier
    session_id: Identifier
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    trust_domain: str = "public"
    knowledge_entry_ids: list[Identifier] = field(default_factory=list)
    decision_ids: list[Identifier] = field(default_factory=list)
    registry_entity_ids: list[Identifier] = field(default_factory=list)
    pointer_ids: list[Identifier] = field(default_factory=list)
    relationship_ids: list[Identifier] = field(default_factory=list)
    concept_ids: list[Identifier] = field(default_factory=list)
    evidence_ids: list[Identifier] = field(default_factory=list)
    files: list[str] = field(default_factory=list)
    guardrails: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Event
# ---------------------------------------------------------------------------


@dataclass
class Event:
    """An immutable event entry in the append-only event log (EVT-...)."""

    id: Identifier
    event_type: EventType
    severity: EventSeverity = EventSeverity.INFO
    record_id: Identifier | None = None
    session_id: Identifier | None = None
    message: str = ""
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    metadata: dict[str, Any] = field(default_factory=dict)
