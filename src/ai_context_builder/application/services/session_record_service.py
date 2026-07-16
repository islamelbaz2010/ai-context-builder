"""Session Record CRUD service (EXE-013).

Thin wrapper over ``CoreRecordStore`` for ``SES-*`` records.
Sessions are mutable (open → closed) so they use write_session /
update_session rather than write_proposal.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from ...domain.eunoia_entities import RecordStatus, SessionRecord
from ...domain.identity import IdentityAllocator
from ...infrastructure.core_store import CoreRecordStore, ValidationGate, ValidationResult


class SessionRecordService:
    """Open, update, and close EPOS session records."""

    def __init__(self, store: CoreRecordStore, allocator: IdentityAllocator) -> None:
        self._store = store
        self._allocator = allocator
        self._gate = ValidationGate()

    def open_session(
        self,
        trust_domain: str = "public",
        metadata: Optional[dict[str, Any]] = None,
        body: str = "",
    ) -> tuple[SessionRecord, Path, ValidationResult]:
        """Create a new open session record."""
        record_id = self._allocator.allocate_ses()
        opened_at = datetime.now(timezone.utc).isoformat()
        fm: dict[str, Any] = {
            "id": record_id,
            "status": "open",
            "trust_domain": trust_domain,
            "opened_at": opened_at,
        }
        if metadata:
            fm["metadata"] = metadata

        # Sessions are not subject to PROPOSED/RATIFIED lifecycle so we
        # skip normal status validation — only validate id and domain.
        result = self._gate.validate(record_id, {**fm, "status": RecordStatus.PROPOSED.value})
        if not result.valid:
            raise ValueError(f"Invalid session record {record_id}: {result.errors}")
        path = self._store.write_session(record_id, fm, body)
        session = SessionRecord(id=record_id)
        return session, path, result

    def close_session(self, record_id: str, body: str = "") -> Path:
        """Mark a session as closed and record the close timestamp."""
        path = self._store.find_by_id(record_id)
        if path is None:
            raise FileNotFoundError(f"Session not found: {record_id}")
        fm, existing_body = self._store.read(path)
        fm["status"] = "closed"
        fm["closed_at"] = datetime.now(timezone.utc).isoformat()
        return self._store.update_session(record_id, fm, body or existing_body)

    def get(self, record_id: str) -> Optional[tuple[dict[str, Any], str]]:
        """Return ``(frontmatter, body)`` for a session record, or ``None``."""
        path = self._store.find_by_id(record_id)
        if path is None:
            return None
        return self._store.read(path)

    def append_event_id(self, record_id: str, event_id: str) -> None:
        """Append an event ID to the session's event_ids list."""
        path = self._store.find_by_id(record_id)
        if path is None:
            raise FileNotFoundError(f"Session not found: {record_id}")
        fm, body = self._store.read(path)
        event_ids: list[str] = fm.get("event_ids", []) or []
        event_ids.append(event_id)
        fm["event_ids"] = event_ids
        self._store.update_session(record_id, fm, body)
