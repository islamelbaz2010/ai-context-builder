"""EPOS Core record store and validation gate (EXE-007).

``CoreRecordStore`` reads and writes EPOS records as Markdown files with
YAML frontmatter under a workspace root directory.  All AICB-authored
records are written to ``proposals/``.  Session records go to ``sessions/``.

``ValidationGate`` validates record frontmatter before any write:
  - ID format must be a known EPOS pattern
  - Status must be writable by the context engine (PROPOSED / REJECTED / DEPRECATED)
  - Trust domain must be a recognised value
  - Authority tier must be a recognised value when present
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from ..domain.eunoia_entities import AuthorityTier, RecordStatus
from ..domain.identity import IdentityAllocator
from ..domain.trust import TrustDomain

# ---------------------------------------------------------------------------
# Directory routing
# ---------------------------------------------------------------------------

_PREFIX_TO_TYPE: dict[str, str] = {
    "KB": "knowledge",
    "DL": "decisions",
    "REG": "registry",
    "SES": "sessions",
    "CTX": "contexts",
    "REF": "references",
    "PTR": "references",
    "AGT": "agents",
    "REL": "registry",
}

_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n?(.*)", re.DOTALL)


# ---------------------------------------------------------------------------
# Frontmatter helpers
# ---------------------------------------------------------------------------


def _parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Split ``---\\nfm\\n---\\nbody`` into (frontmatter dict, body)."""
    m = _FRONTMATTER_RE.match(text)
    if not m:
        return {}, text
    try:
        fm: dict[str, Any] = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        fm = {}
    return fm, m.group(2).lstrip("\n")


def _render_record(frontmatter: dict[str, Any], body: str) -> str:
    """Render frontmatter dict + body string as a Markdown record."""
    fm_yaml = yaml.dump(
        frontmatter,
        default_flow_style=False,
        sort_keys=False,
        allow_unicode=True,
    )
    return f"---\n{fm_yaml}---\n\n{body}"


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


@dataclass
class ValidationResult:
    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class ValidationGate:
    """Validates EPOS record frontmatter before a write operation."""

    _WRITABLE_STATUSES: frozenset[str] = frozenset(
        {
            RecordStatus.PROPOSED.value,
            RecordStatus.REJECTED.value,
            RecordStatus.DEPRECATED.value,
            RecordStatus.SUPERSEDED.value,
        }
    )
    _VALID_TIERS: frozenset[str] = frozenset(t.value for t in AuthorityTier)
    _VALID_DOMAINS: frozenset[str] = frozenset(d.value for d in TrustDomain)

    def validate(self, record_id: str, frontmatter: dict[str, Any]) -> ValidationResult:
        errors: list[str] = []
        warnings: list[str] = []

        if not IdentityAllocator.is_valid_id(record_id):
            errors.append(f"invalid-id:{record_id}")

        status = str(frontmatter.get("status", ""))
        if status and status not in self._WRITABLE_STATUSES:
            errors.append(f"status-not-writable-by-engine:{status}")

        domain = str(frontmatter.get("trust_domain", "public"))
        if domain not in self._VALID_DOMAINS:
            errors.append(f"invalid-trust-domain:{domain}")

        tier = frontmatter.get("proposed_authority_tier")
        if tier is not None and str(tier) not in self._VALID_TIERS:
            errors.append(f"invalid-authority-tier:{tier}")

        prefix = record_id.split("-")[0] if record_id else ""
        if prefix in ("KB", "DL"):
            if not frontmatter.get("source") and not frontmatter.get("evidence_ids"):
                warnings.append("no-evidence-source-attached")

        return ValidationResult(valid=not errors, errors=errors, warnings=warnings)


# ---------------------------------------------------------------------------
# Core record store
# ---------------------------------------------------------------------------


class CoreRecordStore:
    """Reads and writes EPOS records as Markdown files with YAML frontmatter.

    Directory layout under *root*::

        proposals/
          knowledge/   KB-... proposals
          decisions/   DL-... proposals
          registry/    REG-... proposals
        sessions/      SES-... records (mutable — open/close lifecycle)
        knowledge/     KB-... ratified (immutable — written by humans, not AICB)
        decisions/     DL-... ratified
        registry/      REG-... ratified
        contexts/      CTX-... bundles
    """

    _IMMUTABLE_STATUSES: frozenset[str] = frozenset({RecordStatus.RATIFIED.value})

    def __init__(self, root: Path) -> None:
        self._root = root

    @property
    def root(self) -> Path:
        return self._root

    # ------------------------------------------------------------------
    # Write operations
    # ------------------------------------------------------------------

    def write_proposal(
        self,
        record_type: str,
        record_id: str,
        frontmatter: dict[str, Any],
        body: str = "",
    ) -> Path:
        """Write a new PROPOSED record to ``proposals/{record_type}/{record_id}.md``.

        Raises ``FileExistsError`` if the proposal already exists — proposals
        are append-only; supersession creates a *new* file.
        """
        target = self._root / "proposals" / record_type / f"{record_id}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            raise FileExistsError(f"Proposal already exists: {target}")
        target.write_text(_render_record(frontmatter, body), encoding="utf-8")
        return target

    def write_session(
        self,
        record_id: str,
        frontmatter: dict[str, Any],
        body: str = "",
    ) -> Path:
        """Write a new session record to ``sessions/{record_id}.md``."""
        target = self._root / "sessions" / f"{record_id}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            raise FileExistsError(f"Session record already exists: {target}")
        target.write_text(_render_record(frontmatter, body), encoding="utf-8")
        return target

    def write_context(
        self,
        record_id: str,
        frontmatter: dict[str, Any],
        body: str = "",
    ) -> Path:
        """Write a new context bundle record to ``contexts/{record_id}.md``."""
        target = self._root / "contexts" / f"{record_id}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            raise FileExistsError(f"Context bundle already exists: {target}")
        target.write_text(_render_record(frontmatter, body), encoding="utf-8")
        return target

    def update_session(
        self,
        record_id: str,
        frontmatter: dict[str, Any],
        body: str = "",
    ) -> Path:
        """Overwrite an existing session record (sessions track open/close state)."""
        target = self._root / "sessions" / f"{record_id}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_render_record(frontmatter, body), encoding="utf-8")
        return target

    # ------------------------------------------------------------------
    # Read operations
    # ------------------------------------------------------------------

    def read(self, path: Path) -> tuple[dict[str, Any], str]:
        """Parse a record file and return ``(frontmatter, body)``."""
        text = path.read_text(encoding="utf-8")
        return _parse_frontmatter(text)

    def find_by_id(self, record_id: str) -> Path | None:
        """Locate a record file by its ID.  Returns ``None`` if not found."""
        prefix = record_id.split("-")[0]
        record_type = _PREFIX_TO_TYPE.get(prefix, "")

        if record_type:
            for candidate in (
                self._root / "proposals" / record_type / f"{record_id}.md",
                self._root / record_type / f"{record_id}.md",
            ):
                if candidate.exists():
                    return candidate

        session_path = self._root / "sessions" / f"{record_id}.md"
        if session_path.exists():
            return session_path

        # Broad rglob fallback
        for md_file in self._root.rglob(f"{record_id}.md"):
            return md_file

        return None

    def list_proposals(self, record_type: str | None = None) -> list[Path]:
        """List all proposal files, optionally filtered by *record_type*."""
        proposals_dir = self._root / "proposals"
        if not proposals_dir.exists():
            return []
        if record_type:
            sub = proposals_dir / record_type
            return sorted(sub.glob("*.md")) if sub.exists() else []
        return sorted(proposals_dir.rglob("*.md"))

    def exists(self, record_id: str) -> bool:
        return self.find_by_id(record_id) is not None

    # ------------------------------------------------------------------
    # Ratification
    # ------------------------------------------------------------------

    def write_ratified(
        self,
        record_type: str,
        record_id: str,
        frontmatter: dict[str, Any],
        body: str = "",
    ) -> Path:
        """Write an immutable, human-ratified record under ``{record_type}/{record_id}.md``.

        This bypasses the engine-writable status gate because RATIFIED records
        are created by human confirmation workflows, not the context engine.
        """
        target = self._root / record_type / f"{record_id}.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            raise FileExistsError(f"Ratified record already exists: {target}")
        target.write_text(_render_record(frontmatter, body), encoding="utf-8")
        return target

    # ------------------------------------------------------------------
    # Supersession / rejection
    # ------------------------------------------------------------------

    def mark_superseded(self, record_path: Path, superseded_by: str) -> None:
        """Update a PROPOSED record's frontmatter to record its successor.

        Only non-immutable records can be superseded.  RATIFIED records raise
        ``PermissionError`` because they are managed by the EPOS governance
        layer, not by the context engine.
        """
        fm, body = self.read(record_path)
        status = str(fm.get("status", ""))
        if status in self._IMMUTABLE_STATUSES:
            raise PermissionError(f"Cannot modify immutable {status} record: {record_path}")
        fm["status"] = RecordStatus.SUPERSEDED.value
        fm["superseded_by"] = superseded_by
        record_path.write_text(_render_record(fm, body), encoding="utf-8")

    def mark_rejected(
        self,
        record_path: Path,
        reason: str,
        rejected_by: str = "human",
    ) -> None:
        """Update a proposal's status to REJECTED and preserve the reason."""
        fm, body = self.read(record_path)
        status = str(fm.get("status", ""))
        if status in self._IMMUTABLE_STATUSES:
            raise PermissionError(f"Cannot modify immutable {status} record: {record_path}")
        fm["status"] = RecordStatus.REJECTED.value
        fm["rejection_reason"] = reason
        fm["rejected_by"] = rejected_by
        fm["rejected_at"] = datetime.now(UTC).isoformat()
        record_path.write_text(_render_record(fm, body), encoding="utf-8")
