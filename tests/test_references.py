"""Tests for the Reference/Pointer model and ReferenceResolver (EXE-003)."""

from __future__ import annotations

from pathlib import Path

import pytest

from ai_context_builder.domain.entities import ConfidenceLevel, Evidence
from ai_context_builder.domain.references import (
    Pointer,
    Reference,
    ReferenceResolver,
    ReferenceType,
    ResolutionResult,
)


# ---------------------------------------------------------------------------
# ReferenceType
# ---------------------------------------------------------------------------


def test_reference_type_values() -> None:
    assert ReferenceType.SUPPORTS.value == "supports"
    assert ReferenceType.SUPERSEDES.value == "supersedes"
    assert ReferenceType.DUPLICATE_OF.value == "duplicate-of"
    assert ReferenceType.DEPENDS_ON.value == "depends-on"


# ---------------------------------------------------------------------------
# Reference
# ---------------------------------------------------------------------------


def test_reference_creation() -> None:
    ref = Reference(
        id="REF-2026-07-16-001",
        source="KB-2026-07-16-001",
        target="DL-2026-07-16-0001",
        reference_type=ReferenceType.SUPPORTS,
    )
    assert ref.id == "REF-2026-07-16-001"
    assert ref.source == "KB-2026-07-16-001"
    assert ref.target == "DL-2026-07-16-0001"
    assert ref.reference_type == ReferenceType.SUPPORTS
    assert ref.evidence == []


def test_reference_with_evidence() -> None:
    ev = Evidence(
        statement="Eunoia uses PostgreSQL.",
        source_path="docs/adr/0001.md",
        confidence=ConfidenceLevel.HIGH,
        category="decision",
        line_range="4-6",
        commit="a1b2c3d",
    )
    ref = Reference(
        id="REF-2026-07-16-002",
        source="DL-2026-07-16-0001",
        target="KB-2026-07-16-042",
        reference_type=ReferenceType.DEFINES,
        evidence=[ev],
    )
    assert len(ref.evidence) == 1
    assert ref.evidence[0].line_range == "4-6"


# ---------------------------------------------------------------------------
# Pointer
# ---------------------------------------------------------------------------


def test_pointer_defaults() -> None:
    ptr = Pointer(id="PTR-2026-07-16-001", path="README.md")
    assert ptr.line_range is None
    assert ptr.commit is None
    assert ptr.url is None
    assert ptr.is_broken is False


def test_pointer_with_line_range() -> None:
    ptr = Pointer(
        id="PTR-2026-07-16-002",
        path="docs/adr/0001.md",
        line_range="4-6",
        commit="a1b2c3d",
    )
    assert ptr.line_range == "4-6"
    assert ptr.commit == "a1b2c3d"


def test_pointer_url() -> None:
    ptr = Pointer(
        id="PTR-2026-07-16-003",
        path="",
        url="https://example.com/docs/glossary",
    )
    assert ptr.url == "https://example.com/docs/glossary"


# ---------------------------------------------------------------------------
# ReferenceResolver — line extraction helper
# ---------------------------------------------------------------------------


def test_extract_lines_range(tmp_path: Path) -> None:
    (tmp_path / "readme.md").write_text(
        "line 1\nline 2\nline 3\nline 4\nline 5\n"
    )
    resolver = ReferenceResolver(project_root=tmp_path)
    ptr = Pointer(id="PTR-001", path="readme.md", line_range="2-4")
    result = resolver.resolve_pointer(ptr)
    assert result.resolved
    assert result.content == "line 2\nline 3\nline 4"


def test_extract_single_line(tmp_path: Path) -> None:
    (tmp_path / "config.py").write_text("a = 1\nb = 2\nc = 3\n")
    resolver = ReferenceResolver(project_root=tmp_path)
    ptr = Pointer(id="PTR-001", path="config.py", line_range="2-2")
    result = resolver.resolve_pointer(ptr)
    assert result.resolved
    assert result.content == "b = 2"


def test_resolve_pointer_file_exists(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("# Hello\n\nWorld.\n")
    resolver = ReferenceResolver(project_root=tmp_path)
    ptr = Pointer(id="PTR-001", path="README.md")
    result = resolver.resolve_pointer(ptr)
    assert result.resolved
    assert "Hello" in (result.content or "")
    assert result.error is None


def test_resolve_pointer_file_missing(tmp_path: Path) -> None:
    resolver = ReferenceResolver(project_root=tmp_path)
    ptr = Pointer(id="PTR-001", path="nonexistent.md")
    result = resolver.resolve_pointer(ptr)
    assert not result.resolved
    assert result.error is not None
    assert "file-not-found" in result.error


def test_resolve_pointer_url_deferred(tmp_path: Path) -> None:
    resolver = ReferenceResolver(project_root=tmp_path)
    ptr = Pointer(id="PTR-001", path="", url="https://example.com")
    result = resolver.resolve_pointer(ptr)
    assert not result.resolved
    assert result.error == "url-resolution-deferred"


def test_resolve_pointer_no_root() -> None:
    resolver = ReferenceResolver(project_root=None)
    ptr = Pointer(id="PTR-001", path="README.md")
    result = resolver.resolve_pointer(ptr)
    assert not result.resolved
    assert result.error == "no-project-root"


# ---------------------------------------------------------------------------
# ReferenceResolver — validate_reference
# ---------------------------------------------------------------------------


def test_validate_reference_valid() -> None:
    ref = Reference(
        id="REF-001",
        source="KB-2026-07-16-001",
        target="DL-2026-07-16-0001",
        reference_type=ReferenceType.SUPPORTS,
    )
    resolver = ReferenceResolver()
    known = {"KB-2026-07-16-001", "DL-2026-07-16-0001"}
    errors = resolver.validate_reference(ref, known)
    assert errors == []


def test_validate_reference_broken_source() -> None:
    ref = Reference(
        id="REF-001",
        source="KB-MISSING",
        target="DL-2026-07-16-0001",
        reference_type=ReferenceType.SUPPORTS,
    )
    resolver = ReferenceResolver()
    known = {"DL-2026-07-16-0001"}
    errors = resolver.validate_reference(ref, known)
    assert any("source-not-found" in e for e in errors)


def test_validate_reference_broken_target() -> None:
    ref = Reference(
        id="REF-001",
        source="KB-2026-07-16-001",
        target="DL-MISSING",
        reference_type=ReferenceType.SUPPORTS,
    )
    resolver = ReferenceResolver()
    known = {"KB-2026-07-16-001"}
    errors = resolver.validate_reference(ref, known)
    assert any("target-not-found" in e for e in errors)


def test_validate_reference_both_missing() -> None:
    ref = Reference(
        id="REF-001",
        source="KB-MISSING-1",
        target="DL-MISSING-2",
        reference_type=ReferenceType.SUPPORTS,
    )
    resolver = ReferenceResolver()
    errors = resolver.validate_reference(ref, set())
    assert len(errors) == 2


# ---------------------------------------------------------------------------
# ResolutionResult
# ---------------------------------------------------------------------------


def test_resolution_result_resolved() -> None:
    r = ResolutionResult(resolved=True, content="some content")
    assert r.resolved
    assert r.content == "some content"
    assert r.error is None


def test_resolution_result_failed() -> None:
    r = ResolutionResult(resolved=False, error="file-not-found:foo.md")
    assert not r.resolved
    assert "file-not-found" in (r.error or "")
