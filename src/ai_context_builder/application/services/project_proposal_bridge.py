"""Project-level proposal ingestion bridge (B-02).

Converts extracted ``KnowledgeContext`` and ``DecisionRecord`` objects into
EPOS ``proposals/knowledge/KB-...`` and ``proposals/decisions/DL-...``
records.  Optionally emits the project's ``proposals/registry/REG-REPO-...``
record when a ``RegistryService`` is supplied.

This is a thin adapter over the existing ``KnowledgeBaseService``,
``DecisionLogService``, and ``RegistryService`` — it adds no new store
and no parallel CRUD logic.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from ...config.settings import Settings
from ...domain.entities import (
    DecisionRecord,
    DomainConcept,
    Project,
)
from ...domain.eunoia_entities import Identifier, RegistryEntityType

if TYPE_CHECKING:
    from .decision_log_service import DecisionLogService
    from .evidence_bridge import EvidenceBridge
    from .knowledge_base_service import KnowledgeBaseService
    from .registry_service import RegistryService


@dataclass
class IngestionResult:
    """Summary of records created by a project proposal ingestion run."""

    knowledge_ids: list[Identifier] = field(default_factory=list)
    decision_ids: list[Identifier] = field(default_factory=list)
    pointer_ids: list[Identifier] = field(default_factory=list)
    registry_id: Identifier | None = None
    errors: list[str] = field(default_factory=list)


class ProjectProposalBridge:
    """Bridge extracted project knowledge into EPOS proposal records."""

    # The underlying IdentityAllocator / CoreRecordStore are not thread-safe;
    # serialize all proposal ingestion so parallel scans never allocate
    # duplicate EPOS identifiers or overwrite proposal files.
    _ingest_lock = threading.RLock()

    def __init__(
        self,
        settings: Settings,
        kb_service: KnowledgeBaseService | None = None,
        dl_service: DecisionLogService | None = None,
        registry_service: RegistryService | None = None,
        evidence_bridge: EvidenceBridge | None = None,
    ) -> None:
        self._settings = settings
        self._kb = kb_service
        self._dl = dl_service
        self._registry = registry_service
        self._evidence_bridge = evidence_bridge

    def ingest(
        self,
        project: Project,
        registry_short_name: str = "",
        registry_metadata: dict[str, Any] | None = None,
    ) -> IngestionResult:
        """Convert *project* knowledge into EPOS proposals.

        Only the proposal services supplied to the constructor are invoked.
        Registry proposals require ``registry_short_name`` to be provided.
        """
        result = IngestionResult()
        trust_domain = self._settings.workspace.trust_domain
        path_to_ptr: dict[str, str] = {}

        with self._ingest_lock:
            if self._evidence_bridge is not None:
                ev_result = self._evidence_bridge.emit(project)
                result.pointer_ids = ev_result.pointer_ids
                result.errors.extend(ev_result.errors)
                path_to_ptr = ev_result.path_to_pointer_id

            if self._kb is not None:
                self._ingest_knowledge(project, result, trust_domain, path_to_ptr)
            if self._dl is not None:
                self._ingest_decisions(project, result, trust_domain, path_to_ptr)
            if self._registry is not None and registry_short_name:
                self._ingest_registry(
                    project,
                    result,
                    trust_domain,
                    registry_short_name,
                    registry_metadata or {},
                )

        return result

    def _ingest_knowledge(
        self,
        project: Project,
        result: IngestionResult,
        trust_domain: str,
        path_to_ptr: dict[str, str],
    ) -> None:
        """Create KB proposals for the fields of ``project.knowledge_context``."""
        if self._kb is None:
            return

        kc = project.knowledge_context

        # Single-value knowledge fields
        single_fields: list[tuple[str, str, str, list[str]]] = [
            ("mission", "Mission", kc.mission, kc.mission_sources),
            ("vision", "Vision", kc.vision, kc.vision_sources),
            ("business", "Business Overview", kc.business_overview, []),
            ("architecture", "Architecture Overview", kc.architecture_overview, []),
            ("status", "Current Status", kc.current_status, []),
        ]

        for kind, label, value, sources in single_fields:
            if not value or not str(value).strip():
                continue
            source = sources[0] if sources else None
            evidence_ids = self._pointer_ids_for(sources, path_to_ptr)
            try:
                entry, _, _ = self._kb.propose(
                    kind=kind,
                    name=f"{project.name} {label}",
                    trust_domain=trust_domain,
                    confidence=kc.confidence,
                    source=source,
                    evidence_ids=evidence_ids,
                    body=str(value).strip(),
                )
                result.knowledge_ids.append(entry.id)
            except Exception as exc:
                result.errors.append(f"KB {kind}: {exc}")

        # Multi-value knowledge fields rendered as markdown lists
        list_fields = [
            ("priority", "Next Priorities", kc.next_priorities),
            ("risk", "Known Risks", kc.known_risks),
            ("question", "Open Questions", kc.open_questions),
        ]

        for kind, label, items in list_fields:
            if not items:
                continue
            body = _bullet_list(items)
            try:
                entry, _, _ = self._kb.propose(
                    kind=kind,
                    name=f"{project.name} {label}",
                    trust_domain=trust_domain,
                    confidence=kc.confidence,
                    body=body,
                )
                result.knowledge_ids.append(entry.id)
            except Exception as exc:
                result.errors.append(f"KB {kind}: {exc}")

        # Domain concepts
        for concept in kc.domain_concepts:
            try:
                concept_evidence = self._pointer_ids_for(
                    [concept.source] if concept.source else [], path_to_ptr
                )
                entry, _, _ = self._kb.propose(
                    kind=concept.kind or "concept",
                    name=concept.name,
                    trust_domain=trust_domain,
                    confidence=concept.confidence,
                    source=concept.source or None,
                    evidence_ids=concept_evidence,
                    canonical_id=concept.canonical_id,
                    body=_format_concept(concept),
                )
                result.knowledge_ids.append(entry.id)
            except Exception as exc:
                result.errors.append(f"KB concept {concept.name}: {exc}")

    def _ingest_decisions(
        self,
        project: Project,
        result: IngestionResult,
        trust_domain: str,
        path_to_ptr: dict[str, str],
    ) -> None:
        """Create DL proposals for every extracted ``DecisionRecord``."""
        if self._dl is None:
            return

        for decision in project.knowledge_context.decisions:
            try:
                decision_evidence = self._pointer_ids_for(
                    [decision.source] if decision.source else [], path_to_ptr
                )
                d, _, _ = self._dl.propose(
                    title=decision.title,
                    decision_text=decision.decision or decision.title,
                    trust_domain=trust_domain,
                    evidence_ids=decision_evidence,
                    reason=decision.reason,
                    tradeoffs=decision.tradeoffs,
                    alternatives=decision.alternatives,
                    body=_format_decision(decision),
                )
                result.decision_ids.append(d.id)
            except Exception as exc:
                result.errors.append(f"DL {decision.title}: {exc}")

    @staticmethod
    def _pointer_ids_for(sources: list[str], path_to_ptr: dict[str, str]) -> list[str] | None:
        """Return the pointer IDs for a list of source paths, or None if none exist."""
        ids = [path_to_ptr[s] for s in sources if s and s in path_to_ptr]
        return ids or None

    def _ingest_registry(
        self,
        project: Project,
        result: IngestionResult,
        trust_domain: str,
        short_name: str,
        metadata: dict[str, Any],
    ) -> None:
        """Create the REG-REPO proposal for the project itself."""
        if self._registry is None:
            return

        try:
            entity, _, _ = self._registry.propose(
                entity_type=RegistryEntityType.REPOSITORY,
                short_name=short_name,
                name=project.name,
                trust_domain=trust_domain,
                metadata=metadata,
            )
            project.registry_id = entity.id
            result.registry_id = entity.id
        except Exception as exc:
            result.errors.append(f"REG {short_name}: {exc}")


def _bullet_list(items: list[str]) -> str:
    """Render a list of strings as a markdown bullet list."""
    return "\n".join(f"- {item.strip()}" for item in items if item.strip())


def _format_concept(concept: DomainConcept) -> str:
    """Render a DomainConcept as a proposal body."""
    lines: list[str] = []
    if concept.description:
        lines.append(concept.description.strip())
    if concept.aliases:
        lines.append("")
        lines.append("Aliases: " + ", ".join(concept.aliases))
    return "\n".join(lines).strip()


def _format_decision(decision: DecisionRecord) -> str:
    """Render a DecisionRecord as a markdown decision body."""
    lines: list[str] = []
    if decision.decision and decision.decision != decision.title:
        lines.append(f"**Decision:** {decision.decision.strip()}")
    if decision.reason:
        lines.append(f"**Reason:** {decision.reason.strip()}")
    if decision.tradeoffs:
        lines.append(f"**Tradeoffs:** {decision.tradeoffs.strip()}")
    if decision.alternatives:
        lines.append("**Alternatives:**")
        for alt in decision.alternatives:
            lines.append(f"- {alt.strip()}")
    if decision.status:
        lines.append("")
        lines.append(f"Extracted status: `{decision.status}`")
    if decision.source:
        lines.append(f"Source: `{decision.source}`")
    if decision.date:
        lines.append(f"Date: {decision.date}")
    return "\n".join(lines).strip()
