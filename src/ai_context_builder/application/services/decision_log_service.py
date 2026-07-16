"""Decision Log CRUD service (EXE-011).

Thin wrapper over ``CoreRecordStore`` for ``DL-*`` records.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from ...domain.eunoia_entities import Decision, RecordStatus
from ...domain.identity import IdentityAllocator
from ...infrastructure.core_store import CoreRecordStore, ValidationGate, ValidationResult


class DecisionLogService:
    """Create and retrieve EPOS decision log entries."""

    def __init__(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        self._store = store
        self._allocator = allocator
        self._gate = ValidationGate()

    def propose(
        self,
        title: str,
        decision_text: str,
        trust_domain: str = "public",
        evidence_ids: Optional[list[str]] = None,
        alternatives: Optional[list[str]] = None,
        reason: str = "",
        tradeoffs: str = "",
        body: str = "",
    ) -> tuple[Decision, Path, ValidationResult]:
        """Create a PROPOSED decision record and write it to the store."""
        record_id = self._allocator.allocate_dl()
        fm: dict[str, Any] = {
            "id": record_id,
            "status": RecordStatus.PROPOSED.value,
            "title": title,
            "trust_domain": trust_domain,
        }
        if evidence_ids:
            fm["evidence_ids"] = evidence_ids
        if alternatives:
            fm["alternatives"] = alternatives
        if reason:
            fm["reason"] = reason
        if tradeoffs:
            fm["tradeoffs"] = tradeoffs

        result = self._gate.validate(record_id, fm)
        if not result.valid:
            raise ValueError(f"Invalid decision proposal {record_id}: {result.errors}")
        path = self._store.write_proposal("decisions", record_id, fm, body)
        decision = Decision(
            id=record_id,
            title=title,
            decision=decision_text,
            alternatives=alternatives or [],
            reason=reason,
            tradeoffs=tradeoffs,
        )
        return decision, path, result

    def get(self, record_id: str) -> Optional[tuple[dict[str, Any], str]]:
        """Return ``(frontmatter, body)`` for a decision record, or ``None``."""
        path = self._store.find_by_id(record_id)
        if path is None:
            return None
        return self._store.read(path)

    def list_all(self) -> list[Path]:
        return self._store.list_proposals("decisions")

    def supersede(self, old_id: str, new_id: str) -> None:
        """Mark *old_id* as superseded by *new_id*."""
        path = self._store.find_by_id(old_id)
        if path is None:
            raise FileNotFoundError(f"Decision not found: {old_id}")
        self._store.mark_superseded(path, new_id)
