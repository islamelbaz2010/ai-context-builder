"""Knowledge Base CRUD service (EXE-012).

Thin wrapper over ``CoreRecordStore`` for ``KB-*`` records.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from ...domain.entities import ConfidenceLevel
from ...domain.eunoia_entities import KnowledgeEntry, RecordStatus
from ...domain.identity import IdentityAllocator
from ...infrastructure.core_store import CoreRecordStore, ValidationGate, ValidationResult, _render_record


class KnowledgeBaseService:
    """Create and retrieve EPOS knowledge base entries."""

    def __init__(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        self._store = store
        self._allocator = allocator
        self._gate = ValidationGate()

    def propose(
        self,
        kind: str,
        name: str,
        trust_domain: str = "public",
        confidence: ConfidenceLevel = ConfidenceLevel.SPECULATIVE,
        source: Optional[str] = None,
        evidence_ids: Optional[list[str]] = None,
        canonical_id: Optional[str] = None,
        body: str = "",
    ) -> tuple[KnowledgeEntry, Path, ValidationResult]:
        """Create a PROPOSED knowledge entry and write it to the store."""
        record_id = self._allocator.allocate_kb()
        fm: dict[str, Any] = {
            "id": record_id,
            "status": RecordStatus.PROPOSED.value,
            "kind": kind,
            "name": name,
            "confidence": confidence.value,
            "trust_domain": trust_domain,
        }
        if source:
            fm["source"] = source
        if evidence_ids:
            fm["evidence_ids"] = evidence_ids
        if canonical_id:
            fm["canonical_id"] = canonical_id

        result = self._gate.validate(record_id, fm)
        if not result.valid:
            raise ValueError(f"Invalid knowledge proposal {record_id}: {result.errors}")
        path = self._store.write_proposal("knowledge", record_id, fm, body)
        entry = KnowledgeEntry(
            id=record_id,
            kind=kind,
            name=name,
            confidence=confidence,
            trust_domain=trust_domain,
            canonical_id=canonical_id,
        )
        return entry, path, result

    def get(self, record_id: str) -> Optional[tuple[dict[str, Any], str]]:
        """Return ``(frontmatter, body)`` for a knowledge entry, or ``None``."""
        path = self._store.find_by_id(record_id)
        if path is None:
            return None
        return self._store.read(path)

    def list_all(self) -> list[Path]:
        return self._store.list_proposals("knowledge")

    def mark_canonical(self, record_id: str, canonical_id: str) -> None:
        """Update a proposal to reference a canonical entry."""
        path = self._store.find_by_id(record_id)
        if path is None:
            raise FileNotFoundError(f"Knowledge entry not found: {record_id}")
        fm, body = self._store.read(path)
        fm["canonical_id"] = canonical_id
        path.write_text(_render_record(fm, body), encoding="utf-8")
