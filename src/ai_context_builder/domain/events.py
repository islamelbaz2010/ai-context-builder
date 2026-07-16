"""Append-only event log (EXE-005).

``EventLogger`` is thread-safe and never overwrites existing entries.
Each logged event is appended as one JSON line to the log file and
retained in memory.

File-backed persistence across restarts is wired by the
``identifier-service`` (EXE-008); this module manages only the
in-process log and file-append behaviour.
"""

from __future__ import annotations

import json
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from .eunoia_entities import Event, EventSeverity, EventType, Identifier
from .identity import IdentityAllocator


class EventLogger:
    """Thread-safe, append-only event logger."""

    def __init__(
        self,
        log_path: Optional[Path] = None,
        allocator: Optional[IdentityAllocator] = None,
    ) -> None:
        self._path = log_path
        self._allocator = allocator or IdentityAllocator()
        self._events: list[Event] = []
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def log(
        self,
        event_type: EventType,
        severity: EventSeverity = EventSeverity.INFO,
        record_id: Optional[Identifier] = None,
        session_id: Optional[Identifier] = None,
        message: str = "",
        metadata: Optional[dict[str, object]] = None,
    ) -> Event:
        """Append an event entry and return it.

        The entry is written to the log file (if configured) and kept
        in memory.  Neither the file nor the in-memory list is ever
        modified after the append.
        """
        with self._lock:
            evt_id = self._allocator.allocate_evt()
            event = Event(
                id=evt_id,
                event_type=event_type,
                severity=severity,
                record_id=record_id,
                session_id=session_id,
                message=message,
                occurred_at=datetime.now(timezone.utc),
                metadata=metadata or {},
            )
            self._events.append(event)
            if self._path is not None:
                self._append_to_file(event)
        return event

    @property
    def events(self) -> list[Event]:
        """Snapshot of all logged events (read-only)."""
        with self._lock:
            return list(self._events)

    def events_for_session(self, session_id: Identifier) -> list[Event]:
        """Return events belonging to *session_id*."""
        with self._lock:
            return [e for e in self._events if e.session_id == session_id]

    def events_for_record(self, record_id: Identifier) -> list[Event]:
        """Return events referencing *record_id*."""
        with self._lock:
            return [e for e in self._events if e.record_id == record_id]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _append_to_file(self, event: Event) -> None:
        """Write one JSON line; never truncates or rewrites the file."""
        entry = {
            "id": event.id,
            "type": event.event_type.value,
            "severity": event.severity.value,
            "record_id": event.record_id,
            "session_id": event.session_id,
            "message": event.message,
            "occurred_at": event.occurred_at.isoformat(),
            "metadata": event.metadata,
        }
        self._path.parent.mkdir(parents=True, exist_ok=True)  # type: ignore[union-attr]
        with open(self._path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")
