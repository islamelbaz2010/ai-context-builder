"""Domain layer — pure business entities and interfaces."""

from .eunoia_entities import (
    AuthorityTier,
    ContextBundle,
    Decision,
    Event,
    EventSeverity,
    EventType,
    Identifier,
    KnowledgeEntry,
    Record,
    RecordStatus,
    RegistryEntity,
    RegistryEntityType,
    SessionRecord,
)
from .events import EventLogger
from .identity import (
    PREFIX_AGENT,
    PREFIX_CONTEXT,
    PREFIX_DECISION,
    PREFIX_EVENT,
    PREFIX_KNOWLEDGE,
    PREFIX_POINTER,
    PREFIX_REFERENCE,
    PREFIX_REGISTRY,
    PREFIX_SESSION,
    IdentityAllocator,
)
from .references import Pointer, Reference, ReferenceResolver, ReferenceType, ResolutionResult
from .trust import TrustDomain, TrustFilter

__all__ = [
    # eunoia_entities
    "Identifier",
    "RecordStatus",
    "AuthorityTier",
    "RegistryEntityType",
    "EventSeverity",
    "EventType",
    "Record",
    "RegistryEntity",
    "Decision",
    "KnowledgeEntry",
    "SessionRecord",
    "ContextBundle",
    "Event",
    # identity
    "IdentityAllocator",
    "PREFIX_KNOWLEDGE",
    "PREFIX_DECISION",
    "PREFIX_SESSION",
    "PREFIX_REGISTRY",
    "PREFIX_CONTEXT",
    "PREFIX_EVENT",
    "PREFIX_AGENT",
    "PREFIX_POINTER",
    "PREFIX_REFERENCE",
    # references
    "ReferenceType",
    "Reference",
    "Pointer",
    "ResolutionResult",
    "ReferenceResolver",
    # trust
    "TrustDomain",
    "TrustFilter",
    # events
    "EventLogger",
]
