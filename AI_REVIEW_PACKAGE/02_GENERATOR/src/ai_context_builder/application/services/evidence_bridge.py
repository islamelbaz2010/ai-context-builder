"""Evidence bridge — persists Evidence/Pointer objects as resolvable PTR-* records (B-05).

This bridge does **not** duplicate extraction logic.  It consumes the in-memory
``Pointer`` objects already produced by ``KnowledgeExtractor._emit_pointers``
(and optionally ``Evidence`` objects when no pointers are present) and writes
them to the EPOS core store as ``proposals/references/PTR-*.md`` records.

The emitted pointer IDs are then reused by ``ProjectProposalBridge`` as
``evidence_ids`` on KB/DL proposals.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ...config.settings import Settings
from ...domain.entities import KnowledgeContext, Project
from ...domain.eunoia_entities import Identifier, RecordStatus
from ...domain.identity import IdentityAllocator
from ...domain.references import Pointer
from ...infrastructure.core_store import CoreRecordStore


@dataclass
class EvidenceBridgeResult:
    """Summary of PTR-* records created by the evidence bridge."""

    pointer_ids: list[Identifier] = field(default_factory=list)
    path_to_pointer_id: dict[str, Identifier] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


class EvidenceBridge:
    """Thin adapter that turns in-memory Evidence/Pointers into EPOS pointer records.

    Reuses ``CoreRecordStore`` and ``IdentityAllocator``; no new database or
    parallel CRUD layer is introduced.
    """

    def __init__(
        self,
        store: CoreRecordStore,
        allocator: IdentityAllocator,
        settings: Settings,
    ) -> None:
        self._store = store
        self._allocator = allocator
        self._settings = settings

    def emit(self, project: Project) -> EvidenceBridgeResult:
        """Persist all pointers for *project* and return path-to-ID mapping."""
        result = EvidenceBridgeResult()
        kc = project.knowledge_context

        pointers = self._collect_pointers(kc)
        if not pointers:
            return result

        for pointer in pointers:
            try:
                ptr_id = self._persist_pointer(pointer)
                result.pointer_ids.append(ptr_id)
                result.path_to_pointer_id[pointer.path] = ptr_id
                pointer.id = ptr_id
                for ev in kc.evidences:
                    if ev.source_path == pointer.path:
                        ev.pointer_id = ptr_id
            except Exception as exc:
                result.errors.append(f"PTR {pointer.path}: {exc}")

        return result

    def _collect_pointers(self, kc: KnowledgeContext) -> list[Pointer]:
        """Return a deduplicated list of Pointer objects to persist.

        Reuses existing ``kc.pointers`` where present and augments them with
        source paths referenced by evidences, domain concepts, and decisions so
        that every KB/DL proposal can attach a resolvable ``evidence_ids`` list.
        """
        seen: set[str] = set()
        pointers: list[Pointer] = []

        def _add(path: str, line_range: str | None = None, commit: str | None = None) -> None:
            if not path or path in seen:
                return
            seen.add(path)
            existing = next((p for p in kc.pointers if p.path == path), None)
            if existing is not None:
                pointers.append(existing)
                return
            ev = next((e for e in kc.evidences if e.source_path == path), None)
            pointers.append(
                Pointer(
                    id=(ev.pointer_id or "") if ev else "",
                    path=path,
                    line_range=line_range or (ev.line_range if ev else None),
                    commit=commit or (ev.commit if ev else None),
                )
            )

        for ptr in kc.pointers:
            _add(ptr.path, ptr.line_range, ptr.commit)
        for ev in kc.evidences:
            _add(ev.source_path, ev.line_range, ev.commit)
        for src in kc.mission_sources:
            _add(src)
        for src in kc.vision_sources:
            _add(src)
        for concept in kc.domain_concepts:
            _add(concept.source)
        for decision in kc.decisions:
            _add(decision.source)

        return pointers

    def _persist_pointer(self, pointer: Pointer) -> Identifier:
        """Write a single PTR-* proposal record for *pointer*."""
        ptr_id = self._allocator.allocate_ptr()
        fm: dict[str, Any] = {
            "id": ptr_id,
            "status": RecordStatus.PROPOSED.value,
            "trust_domain": self._settings.workspace.trust_domain,
            "path": pointer.path,
            "kind": "pointer",
            "proposed_by": "eunoia-context-engine",
            "proposed_authority_tier": "operational",
        }
        if pointer.line_range:
            fm["line_range"] = pointer.line_range
        if pointer.commit:
            fm["commit"] = pointer.commit
        if pointer.url:
            fm["url"] = pointer.url

        self._store.write_proposal("references", ptr_id, fm, body="")
        return ptr_id
