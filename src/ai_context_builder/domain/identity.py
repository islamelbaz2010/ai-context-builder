"""EPOS-aligned identity allocator (EXE-002 / EXE-008).

ID formats:
  KB-YYYY-MM-DD-NNN       — KnowledgeEntry
  DL-YYYY-MM-DD-NNNN      — Decision  (4-digit sequence)
  SES-YYYY-MM-DD-NNN      — SessionRecord
  REG-[TYPE]-[SLUG]-NNN   — RegistryEntity
  CTX-YYYY-MM-DD-NNN      — ContextBundle
  EVT-YYYY-MM-DD-NNN      — Event
  AGT-YYYY-MM-DD-NNN      — Agent
  PTR-YYYY-MM-DD-NNN      — Pointer
  REF-YYYY-MM-DD-NNN      — Reference
  REL-YYYY-MM-DD-NNN      — Relationship (EXE-008)
"""

from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from ..exceptions import FileSystemError
from .eunoia_entities import Identifier

# ---------------------------------------------------------------------------
# Prefix constants
# ---------------------------------------------------------------------------

PREFIX_KNOWLEDGE = "KB"
PREFIX_DECISION = "DL"
PREFIX_SESSION = "SES"
PREFIX_REGISTRY = "REG"
PREFIX_CONTEXT = "CTX"
PREFIX_EVENT = "EVT"
PREFIX_AGENT = "AGT"
PREFIX_POINTER = "PTR"
PREFIX_REFERENCE = "REF"
PREFIX_RELATIONSHIP = "REL"  # EXE-008

_SIMPLE_PREFIXES: frozenset[str] = frozenset(
    {
        PREFIX_KNOWLEDGE,
        PREFIX_DECISION,
        PREFIX_SESSION,
        PREFIX_CONTEXT,
        PREFIX_EVENT,
        PREFIX_AGENT,
        PREFIX_POINTER,
        PREFIX_REFERENCE,
        PREFIX_RELATIONSHIP,
    }
)

# DL uses a 4-digit sequence number; all others use 3.
_WIDE_SEQUENCE_PREFIXES: frozenset[str] = frozenset({PREFIX_DECISION})

_KNOWN_PREFIXES_PATTERN = "|".join(sorted(_SIMPLE_PREFIXES, key=len, reverse=True))
_SIMPLE_ID_RE = re.compile(rf"^({_KNOWN_PREFIXES_PATTERN})-(\d{{4}}-\d{{2}}-\d{{2}})-(\d{{3,4}})$")
_REGISTRY_ID_RE = re.compile(r"^REG-([A-Za-z]+)-([A-Za-z0-9\-]+)-(\d{3,4})$")


# ---------------------------------------------------------------------------
# IdentityAllocator
# ---------------------------------------------------------------------------


class IdentityAllocator:
    """Allocates unique EPOS-format IDs within a workspace.

    Counter state is held in memory.  A file-backed persistence layer
    is added by the ``identifier-service`` (EXE-008).
    """

    def __init__(self, today: date | None = None) -> None:
        self._today = today or date.today()
        self._counters: dict[str, int] = {}
        self._allocated: set[Identifier] = set()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _date_str(self) -> str:
        return self._today.strftime("%Y-%m-%d")

    def _next_seq(self, bucket: str) -> int:
        self._counters[bucket] = self._counters.get(bucket, 0) + 1
        return self._counters[bucket]

    def _build_simple_id(self, prefix: str, date_str: str, seq: int) -> Identifier:
        width = 4 if prefix in _WIDE_SEQUENCE_PREFIXES else 3
        return f"{prefix}-{date_str}-{seq:0{width}d}"

    def _claim(self, id_: Identifier, bucket: str, seq: int) -> tuple[Identifier, int]:
        """Advance seq until id_ is not already allocated; return (id_, seq)."""
        prefix = id_.split("-")[0]
        date_str = "-".join(id_.split("-")[1:4])
        while id_ in self._allocated:
            seq += 1
            id_ = self._build_simple_id(prefix, date_str, seq)
        self._allocated.add(id_)
        self._counters[bucket] = seq
        return id_, seq

    # ------------------------------------------------------------------
    # Simple prefix allocators
    # ------------------------------------------------------------------

    def allocate(self, prefix: str) -> Identifier:
        """Allocate a ``PREFIX-YYYY-MM-DD-NNN`` identifier."""
        if prefix not in _SIMPLE_PREFIXES:
            raise ValueError(f"Unknown simple prefix: {prefix!r}")
        date_str = self._date_str()
        bucket = f"{prefix}-{date_str}"
        seq = self._next_seq(bucket)
        id_ = self._build_simple_id(prefix, date_str, seq)
        id_, _ = self._claim(id_, bucket, seq)
        return id_

    def allocate_kb(self) -> Identifier:
        return self.allocate(PREFIX_KNOWLEDGE)

    def allocate_dl(self) -> Identifier:
        return self.allocate(PREFIX_DECISION)

    def allocate_ses(self) -> Identifier:
        return self.allocate(PREFIX_SESSION)

    def allocate_ctx(self) -> Identifier:
        return self.allocate(PREFIX_CONTEXT)

    def allocate_evt(self) -> Identifier:
        return self.allocate(PREFIX_EVENT)

    def allocate_ptr(self) -> Identifier:
        return self.allocate(PREFIX_POINTER)

    def allocate_ref(self) -> Identifier:
        return self.allocate(PREFIX_REFERENCE)

    def allocate_agt(self) -> Identifier:
        return self.allocate(PREFIX_AGENT)

    def allocate_rel(self) -> Identifier:
        return self.allocate(PREFIX_RELATIONSHIP)

    # ------------------------------------------------------------------
    # Registry allocator
    # ------------------------------------------------------------------

    def allocate_reg(self, entity_type: str, short_name: str) -> Identifier:
        """Allocate ``REG-TYPE-SLUG-NNN``.

        entity_type: "REPO" | "PROJECT" | "PRODUCT" | "PRINCIPAL" | …
        short_name:  human-readable slug, e.g. "AICB"
        """
        slug = short_name.upper().replace(" ", "-")
        bucket = f"REG-{entity_type.upper()}-{slug}"
        seq = self._next_seq(bucket)
        id_ = f"{bucket}-{seq:03d}"
        while id_ in self._allocated:
            seq += 1
            id_ = f"{bucket}-{seq:03d}"
        self._allocated.add(id_)
        self._counters[bucket] = seq
        return id_

    # ------------------------------------------------------------------
    # Validation helpers
    # ------------------------------------------------------------------

    @staticmethod
    def is_valid_id(id_: str) -> bool:
        """Return True if *id_* matches a known EPOS ID pattern."""
        return bool(_SIMPLE_ID_RE.match(id_) or _REGISTRY_ID_RE.match(id_))

    @staticmethod
    def extract_prefix(id_: str) -> str | None:
        """Return the prefix portion of a valid EPOS ID, or None."""
        m = _SIMPLE_ID_RE.match(id_)
        if m:
            return m.group(1)
        if id_.startswith("REG-"):
            return "REG"
        return None


# ---------------------------------------------------------------------------
# PersistentIdentityAllocator (EXE-008)
# ---------------------------------------------------------------------------


class PersistentIdentityAllocator(IdentityAllocator):
    """``IdentityAllocator`` with file-backed counter persistence (EXE-008).

    Counters are stored in ``{eunoia_root}/id_counters.json`` so that IDs
    remain unique across process restarts and multiple AICB sessions.

    The file is read on construction and written after every allocation.
    Concurrent writes are not guarded — callers should use a single
    allocator instance per process.
    """

    def __init__(self, eunoia_root: Path, today: date | None = None) -> None:
        super().__init__(today=today)
        self._counter_file = eunoia_root / "id_counters.json"
        self._load()

    # ------------------------------------------------------------------
    # Persistence helpers
    # ------------------------------------------------------------------

    def _load(self) -> None:
        """Read persisted counters from disk; raise on corruption so IDs are never reused.

        A corrupted ``id_counters.json`` is never overwritten; callers must repair it
        manually. This protects any existing EPOS records from accidental ID reuse.
        """
        if not self._counter_file.exists():
            return

        try:
            data = json.loads(self._counter_file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise FileSystemError(
                f"Corrupted identity counter file: {exc}",
                context={"path": str(self._counter_file)},
            ) from exc

        if not isinstance(data, dict):
            raise FileSystemError(
                "Corrupted identity counter file: expected JSON object",
                context={"path": str(self._counter_file)},
            )

        counters: dict[str, int] = {}
        for key, value in data.items():
            if not isinstance(key, str):
                raise FileSystemError(
                    f"Corrupted identity counter file: non-string key {key!r}",
                    context={"path": str(self._counter_file)},
                )
            try:
                counters[key] = int(value)
            except (TypeError, ValueError) as exc:
                raise FileSystemError(
                    f"Corrupted identity counter file: invalid value for {key!r}: {exc}",
                    context={"path": str(self._counter_file)},
                ) from exc

        self._counters = counters

    def _save(self) -> None:
        """Write current counter state to disk atomically via a temp file."""
        self._counter_file.parent.mkdir(parents=True, exist_ok=True)
        tmp = self._counter_file.with_suffix(".tmp")
        tmp.write_text(
            json.dumps(self._counters, sort_keys=True, indent=2),
            encoding="utf-8",
        )
        tmp.replace(self._counter_file)

    # ------------------------------------------------------------------
    # Override allocation to persist after each call
    # ------------------------------------------------------------------

    def _next_seq(self, bucket: str) -> int:
        seq = super()._next_seq(bucket)
        self._save()
        return seq
