"""Notification service (EXE-015).

Bridges ``EventLogger`` to human-readable governance notifications.
Currently writes structured log entries; future sprints can extend
this with email, Slack, or webhook delivery.
"""

from __future__ import annotations

import logging

from ...domain.eunoia_entities import EventSeverity, EventType, Identifier
from ...domain.events import EventLogger

logger = logging.getLogger(__name__)


class NotificationService:
    """Converts EPOS events into human-readable governance notifications."""

    def __init__(
        self,
        event_logger: EventLogger,
        log_notifications: bool = True,
    ) -> None:
        self._event_logger = event_logger
        self._log_notifications = log_notifications

    # ------------------------------------------------------------------
    # Proposal lifecycle
    # ------------------------------------------------------------------

    def notify_proposal_created(
        self,
        record_id: Identifier,
        session_id: Identifier | None = None,
    ) -> None:
        """Emit and log a notification when a new proposal is created."""
        self._emit(
            event_type=EventType.RECORD_CREATED,
            severity=EventSeverity.INFO,
            record_id=record_id,
            session_id=session_id,
            message=f"New proposal created: {record_id}",
        )

    def notify_proposal_superseded(
        self,
        old_id: Identifier,
        new_id: Identifier,
        session_id: Identifier | None = None,
    ) -> None:
        """Emit and log a notification when a proposal is superseded."""
        self._emit(
            event_type=EventType.RECORD_SUPERSEDED,
            severity=EventSeverity.INFO,
            record_id=old_id,
            session_id=session_id,
            message=f"Record {old_id} superseded by {new_id}",
            metadata={"superseded_by": new_id},
        )

    def notify_validation_failed(
        self,
        record_id: Identifier,
        errors: list[str],
        session_id: Identifier | None = None,
    ) -> None:
        """Emit and log a notification when validation fails."""
        self._emit(
            event_type=EventType.VALIDATION_FAILED,
            severity=EventSeverity.WARNING,
            record_id=record_id,
            session_id=session_id,
            message=f"Validation failed for {record_id}: {'; '.join(errors)}",
            metadata={"errors": errors},
        )

    def notify_proposal_ratified(
        self,
        record_id: Identifier,
        confirmed_by: str = "human",
        session_id: Identifier | None = None,
    ) -> None:
        """Emit and log a notification when a proposal is ratified by a human."""
        self._emit(
            event_type=EventType.RECORD_RATIFIED,
            severity=EventSeverity.INFO,
            record_id=record_id,
            session_id=session_id,
            message=f"Proposal {record_id} ratified by {confirmed_by}",
            metadata={"confirmed_by": confirmed_by},
        )

    def notify_proposal_rejected(
        self,
        record_id: Identifier,
        reason: str,
        rejected_by: str = "human",
        session_id: Identifier | None = None,
    ) -> None:
        """Emit and log a notification when a proposal is rejected."""
        self._emit(
            event_type=EventType.RECORD_REJECTED,
            severity=EventSeverity.WARNING,
            record_id=record_id,
            session_id=session_id,
            message=f"Proposal {record_id} rejected by {rejected_by}: {reason}",
            metadata={"rejected_by": rejected_by, "reason": reason},
        )

    def notify_access_denied(
        self,
        record_id: Identifier,
        session_domain: str,
        record_domain: str,
    ) -> None:
        """Emit and log a notification when a trust-domain access is denied."""
        self._emit(
            event_type=EventType.ACCESS_DENIED,
            severity=EventSeverity.WARNING,
            record_id=record_id,
            message=(
                f"Access denied: {record_id} requires '{record_domain}' "
                f"but session is '{session_domain}'"
            ),
            metadata={"session_domain": session_domain, "record_domain": record_domain},
        )

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _emit(
        self,
        event_type: EventType,
        severity: EventSeverity,
        record_id: Identifier | None = None,
        session_id: Identifier | None = None,
        message: str = "",
        metadata: dict[str, object] | None = None,
    ) -> None:
        self._event_logger.log(
            event_type=event_type,
            severity=severity,
            record_id=record_id,
            session_id=session_id,
            message=message,
            metadata=metadata,
        )
        if self._log_notifications:
            log_level = logging.WARNING if severity != EventSeverity.INFO else logging.INFO
            logger.log(log_level, "[EPOS notification] %s", message)
