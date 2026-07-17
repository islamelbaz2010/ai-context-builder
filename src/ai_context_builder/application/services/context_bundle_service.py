"""Eunoia context bundle service (B-06 / EXE-039).

Assembles a task-scoped, trust-domain-filtered ``ContextBundle`` from the
records produced in a session and persists it as ``contexts/CTX-*.json``
(machine-readable) plus ``contexts/CTX-*.md`` (human-readable frontmatter).
"""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ...config.settings import Settings
from ...domain.eunoia_entities import ContextBundle
from ...domain.identity import IdentityAllocator
from ...domain.trust import TrustDomain, TrustFilter
from ...infrastructure.core_store import CoreRecordStore, ValidationGate

logger = logging.getLogger(__name__)


class ContextBundleService:
    """Create EPOS context bundles from a session's workspace records."""

    def __init__(
        self,
        store: CoreRecordStore,
        allocator: IdentityAllocator,
        settings: Settings,
    ) -> None:
        self._store = store
        self._allocator = allocator
        self._settings = settings
        self._gate = ValidationGate()

    def create_bundle(
        self,
        session_id: str,
        task_description: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> tuple[ContextBundle, Path, Path]:
        """Build and persist a CTX-* bundle bound to *session_id*."""
        session_path = self._store.find_by_id(session_id)
        if session_path is None:
            raise FileNotFoundError(f"Session not found: {session_id}")

        session_fm, _ = self._store.read(session_path)
        session_meta = session_fm.get("metadata", {}) or {}
        session_domain = str(session_fm.get("trust_domain", "public"))
        try:
            trust_filter = TrustFilter(TrustDomain(session_domain))
        except ValueError:
            trust_filter = TrustFilter(TrustDomain.PUBLIC)

        # Collect all workspace records accessible within the session trust domain.
        records = self._collect_records(trust_filter)

        # Collect generated files from the session output directory, if known.
        files = self._collect_files(session_meta.get("output_dir"))

        ctx_id = self._allocator.allocate_ctx()
        created_at = datetime.now(UTC)

        guardrails = self._build_guardrails(session_domain, records)

        bundle = ContextBundle(
            id=ctx_id,
            session_id=session_id,
            created_at=created_at,
            trust_domain=session_domain,
            knowledge_entry_ids=records["knowledge_entry_ids"],
            decision_ids=records["decision_ids"],
            registry_entity_ids=records["registry_entity_ids"],
            pointer_ids=records["pointer_ids"],
            relationship_ids=records["relationship_ids"],
            concept_ids=records["concept_ids"],
            evidence_ids=records["pointer_ids"][:],
            files=files,
            guardrails=guardrails,
            metadata={
                "task_description": task_description,
                "session_metadata": session_meta,
                "record_counts": {
                    "knowledge": len(records["knowledge_entry_ids"]),
                    "decisions": len(records["decision_ids"]),
                    "registry": len(records["registry_entity_ids"]),
                    "relationships": len(records["relationship_ids"]),
                    "pointers": len(records["pointer_ids"]),
                    "concepts": len(records["concept_ids"]),
                    "files": len(files),
                },
                "runtime_metadata": metadata or {},
            },
        )

        md_path, json_path = self._write_bundle(bundle)
        self._append_to_session(session_id, ctx_id)
        return bundle, md_path, json_path

    def _collect_records(self, trust_filter: TrustFilter) -> dict[str, list[str]]:
        """Read every proposal and group IDs by record type, filtering by trust domain."""
        result: dict[str, list[str]] = {
            "knowledge_entry_ids": [],
            "decision_ids": [],
            "registry_entity_ids": [],
            "relationship_ids": [],
            "pointer_ids": [],
            "concept_ids": [],
            "reference_ids": [],
        }

        for path in self._store.list_proposals():
            if not path.is_file():
                continue
            try:
                fm, _ = self._store.read(path)
            except Exception as exc:
                logger.warning("Cannot read proposal %s for context bundle: %s", path, exc)
                continue

            record_domain = str(fm.get("trust_domain", "public"))
            if not trust_filter.is_accessible(record_domain):
                continue

            record_id = str(fm.get("id", ""))
            if not record_id:
                continue
            prefix = record_id.split("-")[0]

            if prefix == "KB":
                result["knowledge_entry_ids"].append(record_id)
                if fm.get("kind") == "concept":
                    result["concept_ids"].append(record_id)
            elif prefix == "DL":
                result["decision_ids"].append(record_id)
            elif prefix == "REG":
                result["registry_entity_ids"].append(record_id)
            elif prefix == "REL":
                result["relationship_ids"].append(record_id)
            elif prefix == "PTR":
                result["pointer_ids"].append(record_id)
            elif prefix == "REF":
                result["reference_ids"].append(record_id)

        return result

    @staticmethod
    def _collect_files(output_dir_str: str | None) -> list[str]:
        """List files under the session output directory (relative paths)."""
        if not output_dir_str:
            return []
        output_dir = Path(output_dir_str).expanduser().resolve()
        if not output_dir.exists():
            return []

        files: list[str] = []
        for file_path in sorted(output_dir.rglob("*")):
            if file_path.is_file():
                try:
                    files.append(str(file_path.relative_to(output_dir)))
                except ValueError:
                    files.append(str(file_path))
        return files

    @staticmethod
    def _build_guardrails(session_domain: str, records: dict[str, list[str]]) -> list[str]:
        """Return guardrail tags describing the bundle boundaries."""
        guardrails = [
            f"trust_domain:{session_domain}",
            "session_bound",
            "ai_generated_records_only",
        ]
        if records["relationship_ids"]:
            guardrails.append("cross_project_relationships_included")
        if records["pointer_ids"]:
            guardrails.append("evidence_pointers_resolvable")
        return guardrails

    def _write_bundle(self, bundle: ContextBundle) -> tuple[Path, Path]:
        """Persist the bundle as markdown + JSON under ``contexts/``."""
        frontmatter: dict[str, Any] = {
            "id": bundle.id,
            "session_id": bundle.session_id,
            "created_at": bundle.created_at.isoformat(),
            "trust_domain": bundle.trust_domain,
            "knowledge_entry_ids": bundle.knowledge_entry_ids,
            "decision_ids": bundle.decision_ids,
            "registry_entity_ids": bundle.registry_entity_ids,
            "pointer_ids": bundle.pointer_ids,
            "relationship_ids": bundle.relationship_ids,
            "concept_ids": bundle.concept_ids,
            "evidence_ids": bundle.evidence_ids,
            "files": bundle.files,
            "guardrails": bundle.guardrails,
            "metadata": bundle.metadata,
        }

        result = self._gate.validate(bundle.id, frontmatter)
        if not result.valid:
            raise ValueError(f"Invalid context bundle {bundle.id}: {result.errors}")

        body = self._render_bundle_body(bundle)
        md_path = self._store.write_context(bundle.id, frontmatter, body)

        json_path = self._store.root / "contexts" / f"{bundle.id}.json"
        json_path.write_text(
            json.dumps(
                {
                    "id": bundle.id,
                    "session_id": bundle.session_id,
                    "created_at": bundle.created_at.isoformat(),
                    "trust_domain": bundle.trust_domain,
                    "knowledge_entry_ids": bundle.knowledge_entry_ids,
                    "decision_ids": bundle.decision_ids,
                    "registry_entity_ids": bundle.registry_entity_ids,
                    "pointer_ids": bundle.pointer_ids,
                    "relationship_ids": bundle.relationship_ids,
                    "concept_ids": bundle.concept_ids,
                    "evidence_ids": bundle.evidence_ids,
                    "files": bundle.files,
                    "guardrails": bundle.guardrails,
                    "metadata": bundle.metadata,
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        return md_path, json_path

    @staticmethod
    def _render_bundle_body(bundle: ContextBundle) -> str:
        """Render a human-readable markdown summary of the bundle."""
        lines = [f"# Context Bundle {bundle.id}", ""]
        lines.append(f"- **Session:** {bundle.session_id}")
        lines.append(f"- **Trust domain:** {bundle.trust_domain}")
        lines.append(f"- **Created at:** {bundle.created_at.isoformat()}")
        lines.append(f"- **Guardrails:** {', '.join(bundle.guardrails) or 'none'}")
        lines.append("")

        counts = bundle.metadata.get("record_counts", {})
        lines.append("## Record counts")
        for key, value in counts.items():
            lines.append(f"- {key}: {value}")
        lines.append("")

        if bundle.knowledge_entry_ids:
            lines.append("## Knowledge entries")
            for kid in bundle.knowledge_entry_ids:
                lines.append(f"- {kid}")
            lines.append("")
        if bundle.decision_ids:
            lines.append("## Decisions")
            for did in bundle.decision_ids:
                lines.append(f"- {did}")
            lines.append("")
        if bundle.registry_entity_ids:
            lines.append("## Registry entities")
            for rid in bundle.registry_entity_ids:
                lines.append(f"- {rid}")
            lines.append("")
        if bundle.relationship_ids:
            lines.append("## Relationships")
            for rel in bundle.relationship_ids:
                lines.append(f"- {rel}")
            lines.append("")
        if bundle.pointer_ids:
            lines.append("## Evidence pointers")
            for ptr in bundle.pointer_ids:
                lines.append(f"- {ptr}")
            lines.append("")
        if bundle.files:
            lines.append("## Files")
            for f in bundle.files[:50]:
                lines.append(f"- {f}")
            if len(bundle.files) > 50:
                lines.append(f"- … and {len(bundle.files) - 50} more")
            lines.append("")

        task = bundle.metadata.get("task_description", "")
        if task:
            lines.append("## Task description")
            lines.append(task)
            lines.append("")

        return "\n".join(lines)

    def _append_to_session(self, session_id: str, context_bundle_id: str) -> None:
        """Record the new context bundle ID on the parent session record."""
        session_path = self._store.find_by_id(session_id)
        if session_path is None:
            return
        fm, body = self._store.read(session_path)
        bundle_ids: list[str] = fm.get("context_bundle_ids", []) or []
        bundle_ids.append(context_bundle_id)
        fm["context_bundle_ids"] = bundle_ids
        self._store.update_session(session_id, fm, body)
