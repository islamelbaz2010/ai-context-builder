"""Cross-project duplicate detection and canonical object merging (B-11 / EXE-035).

Reuses CoreRecordStore, KnowledgeBaseService, and EventLogger to identify
duplicate knowledge records across projects, merge them into a canonical
KB-* record, and mark duplicates with canonical_id and duplicate_of.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ...domain.entities import ConfidenceLevel
from ...domain.eunoia_entities import EventSeverity, EventType
from ...domain.events import EventLogger
from ...domain.identity import IdentityAllocator
from ...infrastructure.core_store import CoreRecordStore, _render_record
from .knowledge_base_service import KnowledgeBaseService

logger = logging.getLogger(__name__)


def _normalize_name(name: str) -> str:
    return name.lower().strip().replace("_", " ").replace("-", " ")


def _extract_aliases(fm: dict[str, Any]) -> list[str]:
    aliases = fm.get("aliases")
    if not aliases:
        return []
    if isinstance(aliases, str):
        return [a.strip() for a in aliases.split(",") if a.strip()]
    return [str(a).strip() for a in aliases if str(a).strip()]


@dataclass
class DuplicateGroup:
    """A set of duplicate knowledge records and the chosen canonical ID."""

    canonical_id: str = ""
    canonical_name: str = ""
    canonical_kind: str = ""
    record_ids: list[str] = field(default_factory=list)
    aliases: list[str] = field(default_factory=list)


class CanonicalObjectService:
    """Detect cross-project duplicates and produce canonical objects."""

    def __init__(
        self,
        store: CoreRecordStore,
        allocator: IdentityAllocator,
        event_logger: EventLogger | None = None,
    ) -> None:
        self._store = store
        self._allocator = allocator
        self._event_logger = event_logger
        self._kb = KnowledgeBaseService(store, allocator)

    def canonicalize(
        self,
        output_dir: Path,
    ) -> tuple[Path, list[DuplicateGroup]]:
        """Detect duplicates, merge canonical records, and write a report.

        Returns the report path and the list of duplicate groups.
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        records = self._collect_kb_records()
        groups = self._build_duplicate_groups(records)
        merged_groups = self._merge_and_mark(groups, records)
        report_path = self._write_report(output_dir, merged_groups)
        return report_path, merged_groups

    def _collect_kb_records(self) -> list[dict[str, Any]]:
        """Read all KB-* records from proposals and ratified directories."""
        records: list[dict[str, Any]] = []
        for directory in (
            self._store.root / "proposals" / "knowledge",
            self._store.root / "knowledge",
        ):
            if not directory.exists():
                continue
            for path in directory.glob("KB-*.md"):
                try:
                    fm, body = self._store.read(path)
                except Exception as exc:
                    logger.warning("Cannot read KB record %s: %s", path, exc)
                    if self._event_logger is not None:
                        self._event_logger.log(
                            EventType.ACCESS_DENIED,
                            severity=EventSeverity.WARNING,
                            message=f"Cannot read KB record {path}: {exc}",
                            metadata={"path": str(path)},
                        )
                    continue
                record_id = str(fm.get("id", ""))
                if not record_id:
                    continue
                records.append(
                    {
                        "id": record_id,
                        "path": path,
                        "frontmatter": fm,
                        "body": body,
                        "is_proposal": "proposals" in str(path.relative_to(self._store.root)),
                    }
                )
        return records

    def _build_duplicate_groups(
        self,
        records: list[dict[str, Any]],
    ) -> list[DuplicateGroup]:
        """Group records by normalized name/kind and alias overlap."""
        # Map every normalized key (name or alias) to record ids.
        key_to_ids: dict[str, set[str]] = {}
        record_by_id: dict[str, dict[str, Any]] = {r["id"]: r for r in records}

        for record in records:
            fm = record["frontmatter"]
            name = str(fm.get("name", ""))
            kind = str(fm.get("kind", ""))
            keys = {_normalize_name(name)}
            for alias in _extract_aliases(fm):
                keys.add(_normalize_name(alias))
            for key in keys:
                # include kind in the key so e.g. "user-service" product != concept
                full_key = f"{kind}::{key}"
                key_to_ids.setdefault(full_key, set()).add(record["id"])

        # Union-Find across all keys that have >1 record.
        parent: dict[str, str] = {}

        def find(x: str) -> str:
            parent.setdefault(x, x)
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(x: str, y: str) -> None:
            rx, ry = find(x), find(y)
            if rx != ry:
                parent[rx] = ry

        for ids in key_to_ids.values():
            if len(ids) < 2:
                continue
            ids_list = sorted(ids)
            for other_id in ids_list[1:]:
                union(ids_list[0], other_id)

        # Build groups from connected components.
        groups: dict[str, DuplicateGroup] = {}
        for record_id, root in parent.items():
            if find(root) != root:
                root = find(root)
            if root not in groups:
                groups[root] = DuplicateGroup()
            groups[root].record_ids.append(record_id)

        result: list[DuplicateGroup] = []
        for group in groups.values():
            group.record_ids = sorted(set(group.record_ids))
            if len(group.record_ids) < 2:
                continue
            # Choose canonical member: prefer one that already has canonical_id set,
            # otherwise highest confidence, otherwise first by id.
            canonical_record_id = self._select_canonical(group.record_ids, record_by_id)
            canonical_record = record_by_id[canonical_record_id]
            canonical_fm = canonical_record["frontmatter"]
            group.canonical_id = canonical_record_id
            group.canonical_name = str(canonical_fm.get("name", ""))
            group.canonical_kind = str(canonical_fm.get("kind", ""))
            all_aliases: set[str] = set()
            for rid in group.record_ids:
                all_aliases.update(_extract_aliases(record_by_id[rid]["frontmatter"]))
            all_aliases.discard(_normalize_name(group.canonical_name))
            group.aliases = sorted(all_aliases)
            result.append(group)

        return result

    def _select_canonical(
        self,
        record_ids: list[str],
        record_by_id: dict[str, dict[str, Any]],
    ) -> str:
        """Return the ID that should be the canonical representative."""
        # Prefer an existing canonical target if present.
        for rid in record_ids:
            fm = record_by_id[rid]["frontmatter"]
            if fm.get("canonical_id"):
                return str(fm["canonical_id"])

        # Prefer highest confidence, then RATIFIED over PROPOSED, then earliest id.
        confidence_order = {
            ConfidenceLevel.HIGH: 3,
            ConfidenceLevel.MEDIUM: 2,
            ConfidenceLevel.LOW: 1,
            ConfidenceLevel.SPECULATIVE: 0,
        }

        def _score(rid: str) -> tuple[int, int, str]:
            fm = record_by_id[rid]["frontmatter"]
            conf = str(fm.get("confidence", "SPECULATIVE"))
            try:
                conf_obj = ConfidenceLevel(conf)
            except ValueError:
                conf_obj = ConfidenceLevel.SPECULATIVE
            conf_score = confidence_order.get(conf_obj, 0)
            status = str(fm.get("status", ""))
            ratified_score = 1 if status == "RATIFIED" else 0
            return (conf_score, ratified_score, rid)

        return max(record_ids, key=_score)

    def _merge_and_mark(
        self,
        groups: list[DuplicateGroup],
        records: list[dict[str, Any]],
    ) -> list[DuplicateGroup]:
        """Create canonical records where needed and mark duplicates."""
        record_by_id = {r["id"]: r for r in records}
        merged: list[DuplicateGroup] = []

        for group in groups:
            canonical_id = group.canonical_id
            canonical_record = record_by_id.get(canonical_id)
            if canonical_record is None:
                continue

            # If the canonical record is itself a duplicate of another group,
            # do not re-canonicalize here.
            canonical_fm = canonical_record["frontmatter"]
            if (
                canonical_fm.get("canonical_id")
                and canonical_fm.get("canonical_id") != canonical_id
            ):
                continue

            # If the canonical record is a proposal, ensure it is the most complete
            # merged version. If it is ratified, leave it immutable.
            if canonical_record["is_proposal"]:
                self._update_canonical_body(canonical_record, group, record_by_id)

            # Mark all non-canonical members.
            for rid in group.record_ids:
                if rid == canonical_id:
                    continue
                member = record_by_id.get(rid)
                if member is None or not member["is_proposal"]:
                    continue
                self._mark_duplicate(rid, canonical_id)

            self._emit_event(
                EventType.RECORD_CREATED,
                canonical_id,
                f"Canonical object {canonical_id} merged from {len(group.record_ids)} duplicates",
            )
            merged.append(group)

        return merged

    def _update_canonical_body(
        self,
        canonical_record: dict[str, Any],
        group: DuplicateGroup,
        record_by_id: dict[str, dict[str, Any]],
    ) -> None:
        """Rewrite the canonical record body to include merged aliases and sources."""
        canonical_fm = canonical_record["frontmatter"]
        descriptions: list[str] = []
        sources: list[str] = []
        for rid in group.record_ids:
            fm = record_by_id[rid]["frontmatter"]
            desc = str(fm.get("description", "") or "").strip()
            if desc:
                descriptions.append(f"- {desc}")
            src = str(fm.get("source", "") or "").strip()
            if src:
                sources.append(f"- {src}")

        aliases = group.aliases[:10]
        if aliases:
            canonical_fm["aliases"] = aliases

        body_lines = ["## Merged description", ""]
        body_lines.extend(descriptions if descriptions else ["_No description available._"])
        body_lines.extend(["", "## Sources", ""])
        body_lines.extend(sources if sources else ["_No sources recorded._"])
        new_body = "\n".join(body_lines)
        canonical_record["path"].write_text(
            _render_record(canonical_fm, new_body),
            encoding="utf-8",
        )

    def _mark_duplicate(self, record_id: str, canonical_id: str) -> None:
        """Update a knowledge proposal to reference its canonical record."""
        path = self._store.find_by_id(record_id)
        if path is None or "proposals" not in str(path.relative_to(self._store.root)):
            return
        fm, body = self._store.read(path)
        fm["canonical_id"] = canonical_id
        fm["duplicate_of"] = canonical_id
        path.write_text(_render_record(fm, body), encoding="utf-8")
        self._emit_event(
            EventType.RECORD_UPDATED,
            record_id,
            f"Marked {record_id} as duplicate of {canonical_id}",
        )

    def _emit_event(self, event_type: EventType, record_id: str, message: str) -> None:
        """Emit an event when the event logger is configured."""
        if self._event_logger is None:
            return
        self._event_logger.log(
            event_type,
            severity=EventSeverity.INFO,
            record_id=record_id,
            message=message,
        )

    def _write_report(
        self,
        output_dir: Path,
        groups: list[DuplicateGroup],
    ) -> Path:
        """Write the CANONICAL_OBJECTS.md report."""
        report_path = output_dir / "CANONICAL_OBJECTS.md"

        now = datetime.now(UTC)
        lines = [
            f"# Canonical Objects — {now.strftime('%Y-%m-%d %H:%M UTC')}",
            "",
            "## Summary",
            "",
            f"- **Duplicate groups detected:** {len(groups)}",
            "",
        ]

        if groups:
            lines.extend(["## Groups", ""])
            for group in groups:
                lines.append(f"### {group.canonical_name} (`{group.canonical_kind}`)")
                lines.append(f"- **Canonical ID:** {group.canonical_id}")
                lines.append(f"- **Members:** {', '.join(group.record_ids)}")
                if group.aliases:
                    lines.append(f"- **Aliases:** {', '.join(group.aliases)}")
                lines.append("")
        else:
            lines.extend(["## Groups", "", "_No duplicate objects detected._", ""])

        report_path.write_text("\n".join(lines), encoding="utf-8")
        return report_path
