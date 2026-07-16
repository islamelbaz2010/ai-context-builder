"""Tests for EventLogger (EXE-005)."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest

from ai_context_builder.domain.events import EventLogger
from ai_context_builder.domain.eunoia_entities import EventSeverity, EventType
from ai_context_builder.domain.identity import IdentityAllocator


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def alloc() -> IdentityAllocator:
    return IdentityAllocator(today=date(2026, 7, 16))


@pytest.fixture()
def logger(alloc: IdentityAllocator) -> EventLogger:
    return EventLogger(allocator=alloc)


@pytest.fixture()
def file_logger(tmp_path: Path, alloc: IdentityAllocator) -> EventLogger:
    return EventLogger(log_path=tmp_path / "events" / "events.log", allocator=alloc)


# ---------------------------------------------------------------------------
# In-memory logging
# ---------------------------------------------------------------------------


def test_log_returns_event(logger: EventLogger) -> None:
    ev = logger.log(EventType.RECORD_CREATED, message="KB record created")
    assert ev.id == "EVT-2026-07-16-001"
    assert ev.event_type == EventType.RECORD_CREATED
    assert ev.message == "KB record created"
    assert ev.severity == EventSeverity.INFO


def test_log_sequential_ids(logger: EventLogger) -> None:
    ev1 = logger.log(EventType.RECORD_CREATED)
    ev2 = logger.log(EventType.RECORD_UPDATED)
    ev3 = logger.log(EventType.SCAN_COMPLETED)
    assert ev1.id == "EVT-2026-07-16-001"
    assert ev2.id == "EVT-2026-07-16-002"
    assert ev3.id == "EVT-2026-07-16-003"


def test_log_all_fields(logger: EventLogger) -> None:
    ev = logger.log(
        EventType.VALIDATION_FAILED,
        severity=EventSeverity.ERROR,
        record_id="KB-2026-07-16-001",
        session_id="SES-2026-07-16-001",
        message="Reference broken",
        metadata={"rule": "reference-integrity"},
    )
    assert ev.severity == EventSeverity.ERROR
    assert ev.record_id == "KB-2026-07-16-001"
    assert ev.session_id == "SES-2026-07-16-001"
    assert ev.metadata["rule"] == "reference-integrity"


def test_events_property_snapshot(logger: EventLogger) -> None:
    logger.log(EventType.RECORD_CREATED)
    logger.log(EventType.RECORD_RATIFIED)
    snapshot = logger.events
    assert len(snapshot) == 2


def test_events_property_is_copy(logger: EventLogger) -> None:
    logger.log(EventType.SCAN_STARTED)
    snapshot = logger.events
    snapshot.clear()
    assert len(logger.events) == 1


# ---------------------------------------------------------------------------
# Append-only guarantee
# ---------------------------------------------------------------------------


def test_event_log_is_append_only(file_logger: EventLogger, tmp_path: Path) -> None:
    file_logger.log(EventType.SCAN_STARTED, message="start")
    file_logger.log(EventType.SCAN_COMPLETED, message="done")

    log_path = tmp_path / "events" / "events.log"
    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2


def test_event_log_never_overwrites(tmp_path: Path) -> None:
    """Logging across two separate EventLogger instances preserves prior entries."""
    log_path = tmp_path / "events.log"
    a1 = IdentityAllocator(today=date(2026, 7, 16))
    logger1 = EventLogger(log_path=log_path, allocator=a1)
    logger1.log(EventType.SCAN_STARTED, message="first run")

    a2 = IdentityAllocator(today=date(2026, 7, 16))
    logger2 = EventLogger(log_path=log_path, allocator=a2)
    logger2.log(EventType.SCAN_COMPLETED, message="second run")

    lines = log_path.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    first = json.loads(lines[0])
    second = json.loads(lines[1])
    assert first["message"] == "first run"
    assert second["message"] == "second run"


# ---------------------------------------------------------------------------
# File format
# ---------------------------------------------------------------------------


def test_event_format_is_valid_json(file_logger: EventLogger, tmp_path: Path) -> None:
    file_logger.log(
        EventType.RECORD_CREATED,
        severity=EventSeverity.INFO,
        record_id="KB-2026-07-16-001",
        message="test event",
    )
    log_path = tmp_path / "events" / "events.log"
    lines = log_path.read_text(encoding="utf-8").splitlines()
    entry = json.loads(lines[0])
    assert entry["id"] == "EVT-2026-07-16-001"
    assert entry["type"] == "record_created"
    assert entry["severity"] == "INFO"
    assert entry["record_id"] == "KB-2026-07-16-001"
    assert entry["message"] == "test event"
    assert "occurred_at" in entry


def test_event_log_directory_created_automatically(
    tmp_path: Path, alloc: IdentityAllocator
) -> None:
    nested = tmp_path / "a" / "b" / "c" / "events.log"
    logger = EventLogger(log_path=nested, allocator=alloc)
    logger.log(EventType.SESSION_STARTED)
    assert nested.exists()


# ---------------------------------------------------------------------------
# Session and record filtering
# ---------------------------------------------------------------------------


def test_events_for_session(logger: EventLogger) -> None:
    logger.log(EventType.SCAN_STARTED, session_id="SES-001")
    logger.log(EventType.SCAN_COMPLETED, session_id="SES-001")
    logger.log(EventType.RECORD_CREATED, session_id="SES-002")

    ses1_events = logger.events_for_session("SES-001")
    assert len(ses1_events) == 2
    ses2_events = logger.events_for_session("SES-002")
    assert len(ses2_events) == 1


def test_events_for_record(logger: EventLogger) -> None:
    logger.log(EventType.RECORD_CREATED, record_id="KB-001")
    logger.log(EventType.RECORD_RATIFIED, record_id="KB-001")
    logger.log(EventType.RECORD_CREATED, record_id="KB-002")

    kb1_events = logger.events_for_record("KB-001")
    assert len(kb1_events) == 2


def test_events_for_nonexistent_session(logger: EventLogger) -> None:
    logger.log(EventType.RECORD_CREATED)
    assert logger.events_for_session("SES-NONE") == []


# ---------------------------------------------------------------------------
# No-file logger (in-memory only)
# ---------------------------------------------------------------------------


def test_no_file_logger_works(alloc: IdentityAllocator) -> None:
    logger = EventLogger(allocator=alloc)
    ev = logger.log(EventType.RECORD_CREATED, message="no file")
    assert ev.id == "EVT-2026-07-16-001"
    assert len(logger.events) == 1
