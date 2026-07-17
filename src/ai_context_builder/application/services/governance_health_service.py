"""Governance Health Score report (B-12 / EXE-037).

Aggregates outputs from ReviewService, PrepublishPipeline,
ReferenceIntegrityService, and CanonicalObjectService into a single
per-workspace governance health score and markdown report.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from ...domain.eunoia_entities import AuthorityTier, EventSeverity, EventType
from ...domain.events import EventLogger
from ...domain.identity import IdentityAllocator
from ...domain.trust import TrustDomain
from ...infrastructure.core_store import CoreRecordStore, ValidationGate
from .canonical_service import CanonicalObjectService
from .prepublish_pipeline import PrepublishPipeline
from .reference_integrity_service import ReferenceIntegrityService
from .review_service import ReviewService

logger = logging.getLogger(__name__)


@dataclass
class HealthScore:
    """Governance health score per dimension and overall."""

    overall: int = 0
    registry_completeness: int = 0
    decision_coverage: int = 0
    ratification_rate: int = 0
    trust_authority_coverage: int = 0
    integrity_score: int = 0
    duplicate_score: int = 0
    details: list[str] = field(default_factory=list)


class GovernanceHealthScoreService:
    """Compute a governance health score for an EPOS workspace."""

    _REGISTRY_FIELDS: tuple[str, ...] = ("owner", "lifecycle", "tech_stack")

    def __init__(
        self,
        store: CoreRecordStore,
        allocator: IdentityAllocator,
        event_logger: EventLogger | None = None,
    ) -> None:
        self._store = store
        self._allocator = allocator
        self._event_logger = event_logger
        self._gate = ValidationGate()

    def generate_report(
        self,
        output_dir: Path,
    ) -> tuple[Path, HealthScore]:
        """Run all governance checks and write ``GOVERNANCE_HEALTH_SCORE.md``.

        Returns the report path and the health score.
        """
        output_dir.mkdir(parents=True, exist_ok=True)

        review_path, review_summary = ReviewService(self._store).generate_report()
        _, validation_summary = PrepublishPipeline(
            self._store,
            event_logger=None,
        ).validate(output_dir)

        integrity_report_path, integrity_report = ReferenceIntegrityService(
            self._store,
            self._allocator,
            event_logger=None,
        ).scan(repair=False)

        _, duplicate_groups = CanonicalObjectService(
            self._store,
            self._allocator,
            event_logger=None,
        ).canonicalize(output_dir)

        records = self._collect_records()

        score = HealthScore()
        score.registry_completeness = self._registry_completeness_score()
        score.decision_coverage = self._decision_coverage_score(review_summary)
        score.ratification_rate = self._ratification_rate_score(review_summary)
        score.trust_authority_coverage = self._trust_authority_coverage_score(records)
        score.integrity_score = self._integrity_score(integrity_report)
        score.duplicate_score = self._duplicate_score(duplicate_groups)
        score.overall = self._overall(score)

        score.details = [
            f"Registry completeness: {score.registry_completeness}/100",
            f"Decision coverage: {score.decision_coverage}/100",
            f"Ratification rate: {score.ratification_rate}/100",
            f"Trust/authority coverage: {score.trust_authority_coverage}/100",
            f"Reference/pointer integrity: {score.integrity_score}/100",
            f"Duplicate object state: {score.duplicate_score}/100",
            f"Weekly review report: {review_path}",
            f"Validation report: {output_dir / 'VALIDATION_REPORT.md'}",
            f"Integrity report: {integrity_report_path}",
        ]

        report_path = self._write_report(output_dir, score)
        self._emit_event(score)
        return report_path, score

    def _collect_records(self) -> list[dict[str, Any]]:
        """Read every EPOS record under the workspace."""
        found: list[dict[str, Any]] = []
        for subdir in (
            "proposals",
            "knowledge",
            "decisions",
            "registry",
            "references",
            "sessions",
            "contexts",
        ):
            directory = self._store.root / subdir
            if not directory.exists():
                continue
            for path in directory.rglob("*.md"):
                try:
                    fm, _ = self._store.read(path)
                except Exception as exc:
                    logger.warning("Cannot read record %s for health score: %s", path, exc)
                    if self._event_logger is not None:
                        self._event_logger.log(
                            EventType.ACCESS_DENIED,
                            severity=EventSeverity.WARNING,
                            message=f"Cannot read record {path}: {exc}",
                            metadata={"path": str(path)},
                        )
                    continue
                record_id = str(fm.get("id", ""))
                if not record_id:
                    continue
                found.append(fm)
        return found

    def _registry_completeness_score(self) -> int:
        """Score registry entries on required metadata fields."""
        records: list[dict[str, Any]] = []
        for directory in (
            self._store.root / "proposals" / "registry",
            self._store.root / "registry",
        ):
            if not directory.exists():
                continue
            for path in directory.glob("REG-*.md"):
                try:
                    fm, _ = self._store.read(path)
                except Exception as exc:
                    logger.warning("Cannot read registry record %s: %s", path, exc)
                    if self._event_logger is not None:
                        self._event_logger.log(
                            EventType.ACCESS_DENIED,
                            severity=EventSeverity.WARNING,
                            message=f"Cannot read registry record {path}: {exc}",
                            metadata={"path": str(path)},
                        )
                    continue
                records.append(fm)

        if not records:
            return 100

        total: float = 0.0
        for fm in records:
            present = sum(1 for f in self._REGISTRY_FIELDS if fm.get(f))
            total += (present / len(self._REGISTRY_FIELDS)) * 100
        return int(total / len(records))

    def _decision_coverage_score(self, review_summary: Any) -> int:
        """Score decision coverage relative to knowledge records."""
        kb_count = review_summary.total_ratified + review_summary.total_proposed
        dl_count = len(list((self._store.root / "decisions").glob("DL-*.md"))) + len(
            list((self._store.root / "proposals" / "decisions").glob("DL-*.md"))
        )
        if kb_count == 0:
            return 100 if dl_count == 0 else 100
        ratio = dl_count / kb_count
        return min(100, int(ratio * 100))

    def _ratification_rate_score(self, review_summary: Any) -> int:
        """Score the proportion of ratified records."""
        total = (
            review_summary.total_proposed
            + review_summary.total_rejected
            + review_summary.total_superseded
            + review_summary.total_ratified
        )
        if total == 0:
            return 100
        return int((review_summary.total_ratified / total) * 100)

    def _trust_authority_coverage_score(self, records: list[dict[str, Any]]) -> int:
        """Score valid trust_domain and proposed_authority_tier coverage."""
        if not records:
            return 100

        valid_domains = {d.value for d in TrustDomain}
        valid_tiers = {t.value for t in AuthorityTier}

        valid = 0
        for fm in records:
            domain = str(fm.get("trust_domain", ""))
            tier = str(fm.get("proposed_authority_tier", ""))
            if domain in valid_domains and tier in valid_tiers:
                valid += 1
        return int((valid / len(records)) * 100)

    def _integrity_score(self, integrity_report: Any) -> int:
        """Reduce score for broken references/pointers."""
        issues = len(integrity_report.issues)
        penalty = min(50, issues * 5)
        return max(0, 100 - penalty)

    def _duplicate_score(self, duplicate_groups: list[Any]) -> int:
        """Reduce score for unresolved duplicate groups."""
        groups = len(duplicate_groups)
        penalty = min(30, groups * 3)
        return max(0, 100 - penalty)

    def _overall(self, score: HealthScore) -> int:
        """Weighted overall governance health score."""
        return int(
            score.registry_completeness * 0.20
            + score.decision_coverage * 0.15
            + score.ratification_rate * 0.20
            + score.trust_authority_coverage * 0.15
            + score.integrity_score * 0.15
            + score.duplicate_score * 0.15
        )

    def _write_report(self, output_dir: Path, score: HealthScore) -> Path:
        """Render the health score report."""
        report_path = output_dir / "GOVERNANCE_HEALTH_SCORE.md"

        now = datetime.now(UTC)
        lines = [
            f"# Governance Health Score — {now.strftime('%Y-%m-%d %H:%M UTC')}",
            "",
            f"## Overall Score: **{score.overall}/100**",
            "",
            "| Dimension | Score |",
            "| --- | --- |",
            f"| Registry completeness | {score.registry_completeness} |",
            f"| Decision coverage | {score.decision_coverage} |",
            f"| Ratification rate | {score.ratification_rate} |",
            f"| Trust/authority coverage | {score.trust_authority_coverage} |",
            f"| Reference/pointer integrity | {score.integrity_score} |",
            f"| Duplicate object state | {score.duplicate_score} |",
            "",
            "## Details",
            "",
        ]
        for detail in score.details:
            lines.append(f"- {detail}")
        lines.append("")

        report_path.write_text("\n".join(lines), encoding="utf-8")
        return report_path

    def _emit_event(self, score: HealthScore) -> None:
        """Emit a governance health score event."""
        if self._event_logger is None:
            return
        self._event_logger.log(
            EventType.RECORD_CREATED,
            severity=EventSeverity.INFO,
            message=f"Governance health score computed: {score.overall}/100",
            metadata={
                "registry_completeness": score.registry_completeness,
                "decision_coverage": score.decision_coverage,
                "ratification_rate": score.ratification_rate,
                "trust_authority_coverage": score.trust_authority_coverage,
                "integrity_score": score.integrity_score,
                "duplicate_score": score.duplicate_score,
                "overall": score.overall,
            },
        )
