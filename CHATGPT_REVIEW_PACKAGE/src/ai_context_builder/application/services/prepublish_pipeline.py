"""Pre-publish validation pipeline (B-09 / EXE-034).

Reuses ValidationGate, CoreRecordStore, TrustFilter, and ReferenceResolver
to validate every written EPOS record and cross-record reference before
publication.  Produces a VALIDATION_REPORT.md and emits validation events.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ...domain.eunoia_entities import AuthorityTier, EventSeverity, EventType, RecordStatus
from ...domain.events import EventLogger
from ...domain.identity import IdentityAllocator
from ...domain.references import Pointer, ReferenceResolver
from ...domain.trust import TrustDomain, TrustFilter
from ...infrastructure.core_store import CoreRecordStore, ValidationGate

logger = logging.getLogger(__name__)


@dataclass
class ValidationSummary:
    """Summary of a pre-publish validation run."""

    total_records: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return not self.errors


class PrepublishPipeline:
    """Validate an EPOS workspace before publication."""

    _RECORD_DIRS: tuple[str, ...] = (
        "proposals",
        "knowledge",
        "decisions",
        "registry",
        "references",
        "sessions",
        "contexts",
    )

    _REFERENCE_FIELDS: tuple[str, ...] = (
        "supersedes",
        "superseded_by",
        "source_registry_id",
        "target_registry_id",
        "evidence_ids",
        "pointer_ids",
        "relationship_ids",
        "canonical_id",
        "duplicate_of",
        "ratified_from",
    )

    def __init__(
        self,
        store: CoreRecordStore,
        event_logger: EventLogger | None = None,
        session_domain: str = "public",
        project_root: Path | None = None,
    ) -> None:
        self._store = store
        self._event_logger = event_logger
        self._gate = ValidationGate()
        self._trust_filter = TrustFilter(TrustDomain(session_domain))
        self._resolver = ReferenceResolver(project_root=project_root) if project_root else None

    def collect_integrity_issues(
        self,
    ) -> list[dict[str, str]]:
        """Scan records and return only broken reference/pointer issues.

        Each issue is a dict with keys: ``record_id``, ``kind``
        (``reference`` or ``pointer``), ``field`` (for references) or
        ``details`` (for pointers), and ``target``.
        """
        records = self._collect_records()
        known_ids = {record_id for record_id, _, _ in records if record_id}
        issues: list[dict[str, str]] = []

        for record_id, path, fm in records:
            record_errors, _ = self._validate_record(record_id, path, fm, known_ids)
            for error in record_errors:
                if error.startswith("broken-reference:"):
                    payload = error.split(":", 1)[1]
                    if " -> " in payload:
                        field, target = payload.split(" -> ", 1)
                    else:
                        field, target = payload, ""
                    issues.append(
                        {
                            "record_id": record_id,
                            "kind": "reference",
                            "field": field,
                            "target": target,
                        }
                    )
                elif error.startswith("broken-pointer:"):
                    details = error.split(":", 1)[1]
                    issues.append(
                        {
                            "record_id": record_id,
                            "kind": "pointer",
                            "field": "path",
                            "target": details,
                        }
                    )

        return issues

    def validate(
        self,
        output_dir: Path,
    ) -> tuple[Path, ValidationSummary]:
        """Validate all records in the workspace and write a report.

        Returns the report path and a summary.  The summary is ``valid`` only
        when no errors were found.  Broken references are reported as errors.
        """
        summary = ValidationSummary()
        records = self._collect_records()
        summary.total_records = len(records)

        known_ids = {record_id for record_id, _, _ in records if record_id}
        per_record_issues: list[tuple[str, list[str], list[str]]] = []

        for record_id, path, fm in records:
            record_errors, record_warnings = self._validate_record(record_id, path, fm, known_ids)
            if record_errors:
                summary.errors.extend(f"{record_id}: {err}" for err in record_errors)
            if record_warnings:
                summary.warnings.extend(f"{record_id}: {warn}" for warn in record_warnings)
            per_record_issues.append((record_id, record_errors, record_warnings))

        report_path = self._write_report(output_dir, summary, per_record_issues)
        self._emit_event(summary)
        return report_path, summary

    def _collect_records(self) -> list[tuple[str, Path, dict[str, Any]]]:
        """Read every EPOS record under the workspace."""
        found: list[tuple[str, Path, dict[str, Any]]] = []
        for record_dir in self._RECORD_DIRS:
            directory = self._store.root / record_dir
            if not directory.exists():
                continue
            for path in directory.rglob("*.md"):
                try:
                    fm, _ = self._store.read(path)
                except Exception as exc:
                    logger.warning("Cannot read record %s during validation: %s", path, exc)
                    if self._event_logger is not None:
                        self._event_logger.log(
                            EventType.VALIDATION_FAILED,
                            severity=EventSeverity.WARNING,
                            message=f"Cannot read record {path}: {exc}",
                            metadata={"path": str(path)},
                        )
                    continue
                record_id = str(fm.get("id", ""))
                if not record_id:
                    continue
                found.append((record_id, path, fm))
        return found

    def _validate_record(
        self,
        record_id: str,
        path: Path,
        fm: dict[str, Any],
        known_ids: set[str],
    ) -> tuple[list[str], list[str]]:
        """Return (errors, warnings) for a single record."""
        errors: list[str] = []
        warnings: list[str] = []

        # ID format
        if not IdentityAllocator.is_valid_id(record_id):
            errors.append(f"invalid-id:{record_id}")

        # Frontmatter validity via ValidationGate, ignoring the engine-writable
        # status restriction for RATIFIED/SUPERSEDED/REJECTED records.
        status = str(fm.get("status", ""))
        temp_fm = {**fm, "status": RecordStatus.PROPOSED.value}
        gate_result = self._gate.validate(record_id, temp_fm)

        def _is_status_error(error: str) -> bool:
            return error.startswith("status-not-writable-by-engine")

        for error in gate_result.errors:
            if _is_status_error(error):
                # Re-validate status manually: must be a known EPOS status.
                if status and status not in {s.value for s in RecordStatus}:
                    errors.append(f"invalid-status:{status}")
            else:
                errors.append(error)

        warnings.extend(gate_result.warnings)

        # Trust domain value and rank
        record_domain = str(fm.get("trust_domain", "public"))
        if record_domain not in {d.value for d in TrustDomain}:
            errors.append(f"invalid-trust-domain:{record_domain}")
        elif not self._trust_filter.is_accessible(record_domain):
            warnings.append(f"record-trust-domain-restricted:{record_domain}")

        # Authority tier
        tier = fm.get("proposed_authority_tier")
        if tier is not None and str(tier) not in {t.value for t in AuthorityTier}:
            errors.append(f"invalid-authority-tier:{tier}")

        # Cross-record reference integrity
        for field_name in self._REFERENCE_FIELDS:
            value = fm.get(field_name)
            if value is None:
                continue
            ref_ids = value if isinstance(value, list) else [value]
            for ref_id in ref_ids:
                if not ref_id or not isinstance(ref_id, str):
                    continue
                if ref_id not in known_ids:
                    errors.append(f"broken-reference:{field_name} -> {ref_id}")

        # Evidence presence for knowledge/decision proposals
        prefix = record_id.split("-")[0] if record_id else ""
        if prefix in ("KB", "DL"):
            source = fm.get("source")
            evidence_ids = fm.get("evidence_ids") or []
            if not source and not evidence_ids:
                warnings.append("no-evidence-source-attached")

        # Pointer resolution for PTR records
        if prefix == "PTR" and self._resolver is not None:
            pointer = Pointer(
                id=record_id,
                path=str(fm.get("path", "")),
                line_range=fm.get("line_range"),
                commit=fm.get("commit"),
                url=fm.get("url"),
                is_broken=bool(fm.get("is_broken", False)),
            )
            resolution = self._resolver.resolve_pointer(pointer)
            if not resolution.resolved:
                if resolution.error not in ("url-resolution-deferred", "no-project-root"):
                    errors.append(f"broken-pointer:{resolution.error}")

        return errors, warnings

    def _write_report(
        self,
        output_dir: Path,
        summary: ValidationSummary,
        per_record_issues: list[tuple[str, list[str], list[str]]],
    ) -> Path:
        """Write a markdown validation report to *output_dir*."""
        output_dir.mkdir(parents=True, exist_ok=True)
        report_path = output_dir / "VALIDATION_REPORT.md"

        lines = [
            f"# Pre-Publish Validation Report — {datetime.now(UTC).strftime('%Y-%m-%d %H:%M UTC')}",
            "",
            "## Summary",
            "",
            f"- **Total records validated:** {summary.total_records}",
            f"- **Result:** {'PASS' if summary.valid else 'FAIL'}",
            f"- **Errors:** {len(summary.errors)}",
            f"- **Warnings:** {len(summary.warnings)}",
            "",
        ]

        if summary.errors:
            lines.extend(["## Errors", ""])
            for err in summary.errors:
                lines.append(f"- {err}")
            lines.append("")

        if summary.warnings:
            lines.extend(["## Warnings", ""])
            for warn in summary.warnings:
                lines.append(f"- {warn}")
            lines.append("")

        lines.extend(["## Per-record findings", ""])
        for record_id, record_errors, record_warnings in per_record_issues:
            if not record_errors and not record_warnings:
                continue
            lines.append(f"### {record_id}")
            if record_errors:
                lines.append("**Errors**")
                for err in record_errors:
                    lines.append(f"- {err}")
            if record_warnings:
                lines.append("**Warnings**")
                for warn in record_warnings:
                    lines.append(f"- {warn}")
            lines.append("")

        if summary.valid:
            lines.extend(["## Publication status", "", "All checks passed. Ready for publication."])
        else:
            lines.extend(
                [
                    "## Publication status",
                    "",
                    "Validation failed. Publication is blocked until errors are resolved.",
                ]
            )
        lines.append("")

        report_path.write_text("\n".join(lines), encoding="utf-8")
        return report_path

    def _emit_event(self, summary: ValidationSummary) -> None:
        """Emit a VALIDATION_PASSED or VALIDATION_FAILED event."""
        if self._event_logger is None:
            return
        if summary.valid:
            self._event_logger.log(
                EventType.VALIDATION_PASSED,
                severity=EventSeverity.INFO,
                message="Pre-publish validation passed",
                metadata={
                    "records_checked": summary.total_records,
                    "warnings": len(summary.warnings),
                },
            )
        else:
            self._event_logger.log(
                EventType.VALIDATION_FAILED,
                severity=EventSeverity.ERROR,
                message="Pre-publish validation failed",
                metadata={
                    "records_checked": summary.total_records,
                    "errors": len(summary.errors),
                    "warnings": len(summary.warnings),
                },
            )
