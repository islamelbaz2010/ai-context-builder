"""Reference and Pointer model (EXE-003 / EXE-009).

``Reference`` links two canonical EPOS records.
``Pointer`` links to an external location (file, URL, commit).
``ReferenceResolver`` resolves Pointers to file content.

EXE-009 extends ``ReferenceResolver`` with optional ``EventLogger``
integration: broken pointer resolutions now emit a ``POINTER_BROKEN``
event when an event logger is provided.

URL and git-commit resolution are deferred to a future sprint.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Optional

from .entities import Evidence
from .eunoia_entities import Identifier

if TYPE_CHECKING:
    from .events import EventLogger

# ---------------------------------------------------------------------------
# Reference type enumeration
# ---------------------------------------------------------------------------


class ReferenceType(str, Enum):
    SUPPORTS = "supports"
    DEFINES = "defines"
    CONTRADICTS = "contradicts"
    SUPERSEDES = "supersedes"
    DUPLICATE_OF = "duplicate-of"
    REPLACES = "replaces"
    DEPENDS_ON = "depends-on"
    DOCUMENTED_IN = "documented-in"


# ---------------------------------------------------------------------------
# Reference (canonical record link)
# ---------------------------------------------------------------------------


@dataclass
class Reference:
    """An EPOS core link between two canonical records."""

    id: Identifier               # REF-YYYY-MM-DD-NNN
    source: Identifier           # record that makes the claim
    target: Identifier           # record being referenced
    reference_type: ReferenceType
    evidence: list[Evidence] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Pointer (external location)
# ---------------------------------------------------------------------------


@dataclass
class Pointer:
    """An external link to a file, URL, line range, or commit."""

    id: Identifier               # PTR-YYYY-MM-DD-NNN
    path: str                    # file path (relative to project root) or URL
    line_range: Optional[str] = None   # e.g. "12-18" (1-indexed, inclusive)
    commit: Optional[str] = None       # git commit hash
    url: Optional[str] = None          # HTTP URL (if not a filesystem path)
    is_broken: bool = False


# ---------------------------------------------------------------------------
# Resolution result
# ---------------------------------------------------------------------------


@dataclass
class ResolutionResult:
    resolved: bool
    content: Optional[str] = None
    error: Optional[str] = None


# ---------------------------------------------------------------------------
# ReferenceResolver
# ---------------------------------------------------------------------------


class ReferenceResolver:
    """Resolves Pointers to file content and validates Reference integrity.

    EXE-009: pass an ``EventLogger`` to emit ``POINTER_BROKEN`` events
    when a pointer cannot be resolved.
    """

    def __init__(
        self,
        project_root: Optional[Path] = None,
        event_logger: "Optional[EventLogger]" = None,
    ) -> None:
        self._root = project_root
        self._event_logger = event_logger

    # ------------------------------------------------------------------
    # Pointer resolution
    # ------------------------------------------------------------------

    def resolve_pointer(self, pointer: Pointer) -> ResolutionResult:
        """Attempt to resolve *pointer* to its content.

        When resolution fails and an ``EventLogger`` is attached, a
        ``POINTER_BROKEN`` event is emitted automatically (EXE-009).
        """
        if pointer.url:
            result = ResolutionResult(resolved=False, error="url-resolution-deferred")
            self._emit_broken(pointer, result)
            return result

        if not self._root:
            result = ResolutionResult(resolved=False, error="no-project-root")
            self._emit_broken(pointer, result)
            return result

        target = self._root / pointer.path
        try:
            target.resolve().relative_to(self._root.resolve())
        except ValueError:
            result = ResolutionResult(
                resolved=False, error=f"path-traversal-denied:{pointer.path}"
            )
            self._emit_broken(pointer, result)
            return result
        if not target.exists():
            result = ResolutionResult(
                resolved=False, error=f"file-not-found:{pointer.path}"
            )
            self._emit_broken(pointer, result)
            return result

        try:
            content = target.read_text(encoding="utf-8", errors="replace")
            if pointer.line_range:
                content = self._extract_lines(content, pointer.line_range)
            return ResolutionResult(resolved=True, content=content)
        except OSError as exc:
            result = ResolutionResult(resolved=False, error=str(exc))
            self._emit_broken(pointer, result)
            return result

    def _emit_broken(self, pointer: Pointer, result: ResolutionResult) -> None:
        """Emit a POINTER_BROKEN event if an event logger is configured."""
        if self._event_logger is None:
            return
        from .eunoia_entities import EventSeverity, EventType
        self._event_logger.log(
            event_type=EventType.POINTER_BROKEN,
            severity=EventSeverity.WARNING,
            message=result.error or "pointer-broken",
            metadata={"pointer_id": pointer.id, "path": pointer.path},
        )

    # ------------------------------------------------------------------
    # Reference validation
    # ------------------------------------------------------------------

    def validate_reference(
        self, ref: Reference, known_ids: set[Identifier]
    ) -> list[str]:
        """Return a list of validation error strings (empty = valid)."""
        errors: list[str] = []
        if ref.source not in known_ids:
            errors.append(f"source-not-found:{ref.source}")
        if ref.target not in known_ids:
            errors.append(f"target-not-found:{ref.target}")
        return errors

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _extract_lines(content: str, line_range: str) -> str:
        """Return lines [start, end] (1-indexed, inclusive) from *content*."""
        lines = content.splitlines()
        try:
            parts = line_range.split("-")
            start = int(parts[0]) - 1
            end = int(parts[1]) if len(parts) > 1 else start + 1
            return "\n".join(lines[max(0, start):end])
        except (ValueError, IndexError):
            return content
