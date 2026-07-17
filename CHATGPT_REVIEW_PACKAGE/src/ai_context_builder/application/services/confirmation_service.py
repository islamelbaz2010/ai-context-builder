"""Human confirmation workflow (B-07 / EXE-040).

Provides ``confirm`` and ``reject`` operations for EPOS proposals.
- ``confirm`` writes an immutable RATIFIED record under ``knowledge/``,
  ``decisions/``, or ``registry/`` and marks the original proposal as SUPERSEDED.
- ``reject`` updates the proposal's status to REJECTED and preserves the reason.

Both paths emit governance notifications.
"""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ...domain.eunoia_entities import RecordStatus
from ...domain.identity import IdentityAllocator
from ...infrastructure.core_store import CoreRecordStore, ValidationGate
from .notification_service import NotificationService


class ConfirmationService:
    """Ratify or reject EPOS proposals on behalf of a human principal."""

    _CONFIRMABLE_PREFIXES: frozenset[str] = frozenset({"KB", "DL", "REG", "REL"})

    def __init__(
        self,
        store: CoreRecordStore,
        notification_service: NotificationService | None = None,
    ) -> None:
        self._store = store
        self._notification_service = notification_service
        self._gate = ValidationGate()

    def confirm(
        self,
        record_id: str,
        confirmed_by: str = "human",
        session_id: str | None = None,
    ) -> Path:
        """Ratify a proposal, creating an immutable RATIFIED record.

        The original proposal is marked SUPERSEDED and linked to the new
        ratified record via ``superseded_by``.
        """
        if confirmed_by == "eunoia-context-engine":
            raise PermissionError("AI agents cannot ratify EPOS records.")

        proposal_path, fm, body = self._load_proposal(record_id)
        prefix = record_id.split("-")[0]
        record_type = self._record_type_for_prefix(prefix)

        ratified_fm = {**fm}
        ratified_fm["status"] = RecordStatus.RATIFIED.value
        ratified_fm["confirmed_by"] = confirmed_by
        ratified_fm["confirmed_at"] = datetime.now(UTC).isoformat()
        ratified_fm["ratified_from"] = record_id

        # Reuse the validation gate for ID/trust-domain checks; ratified status
        # is not engine-writable, so we validate a temporary copy as PROPOSED.
        temp_fm = {**ratified_fm, "status": RecordStatus.PROPOSED.value}
        result = self._gate.validate(record_id, temp_fm)
        if not result.valid:
            raise ValueError(f"Invalid ratified record {record_id}: {result.errors}")

        ratified_path = self._store.write_ratified(record_type, record_id, ratified_fm, body)
        self._store.mark_superseded(proposal_path, record_id)

        if self._notification_service is not None:
            self._notification_service.notify_proposal_ratified(
                record_id=record_id,
                confirmed_by=confirmed_by,
                session_id=session_id,
            )

        return ratified_path

    def reject(
        self,
        record_id: str,
        reason: str,
        rejected_by: str = "human",
        session_id: str | None = None,
    ) -> Path:
        """Reject a proposal, preserving the reason in the proposal frontmatter."""
        if not reason or not reason.strip():
            raise ValueError("A rejection reason is required")

        proposal_path, _, _ = self._load_proposal(record_id)
        self._store.mark_rejected(proposal_path, reason, rejected_by)

        if self._notification_service is not None:
            self._notification_service.notify_proposal_rejected(
                record_id=record_id,
                reason=reason,
                rejected_by=rejected_by,
                session_id=session_id,
            )

        return proposal_path

    def _load_proposal(self, record_id: str) -> tuple[Path, dict[str, Any], str]:
        """Locate and read a confirmable proposal record."""
        if not IdentityAllocator.is_valid_id(record_id):
            raise ValueError(f"Invalid EPOS ID: {record_id}")

        prefix = record_id.split("-")[0]
        if prefix not in self._CONFIRMABLE_PREFIXES:
            raise ValueError(f"Record type {prefix} cannot be confirmed or rejected")

        path = self._store.find_by_id(record_id)
        if path is None:
            raise FileNotFoundError(f"Proposal not found: {record_id}")

        # Ensure we are reading a proposal, not an already-ratified root record.
        if "proposals" not in str(path.relative_to(self._store.root)):
            raise ValueError(f"Record {record_id} is not a proposal")

        fm, body = self._store.read(path)
        status = str(fm.get("status", ""))
        if status != RecordStatus.PROPOSED.value:
            raise ValueError(
                f"Record {record_id} is not open for confirmation/rejection (status: {status})"
            )

        return path, fm, body

    @staticmethod
    def _record_type_for_prefix(prefix: str) -> str:
        """Map an EPOS ID prefix to the ratified directory name."""
        mapping = {
            "KB": "knowledge",
            "DL": "decisions",
            "REG": "registry",
            "REL": "registry",
        }
        return mapping[prefix]
