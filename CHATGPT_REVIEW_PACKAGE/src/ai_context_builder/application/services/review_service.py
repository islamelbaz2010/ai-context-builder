"""Weekly review report generator (B-08 / EXE-041).

Produces a human-readable governance summary of pending proposals,
ratified records, and recent activity in an EPOS workspace.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from ...infrastructure.core_store import CoreRecordStore

logger = logging.getLogger(__name__)


@dataclass
class ReviewSummary:
    """Summary data for a weekly review report."""

    total_proposed: int = 0
    total_rejected: int = 0
    total_superseded: int = 0
    total_ratified: int = 0
    pending_ids: list[str] = field(default_factory=list)
    rejected_ids: list[str] = field(default_factory=list)
    superseded_ids: list[str] = field(default_factory=list)
    ratified_ids: list[str] = field(default_factory=list)
    sessions: list[str] = field(default_factory=list)
    contexts: list[str] = field(default_factory=list)


class ReviewService:
    """Scan an EPOS workspace and render a weekly review report."""

    def __init__(self, store: CoreRecordStore) -> None:
        self._store = store

    def generate_report(self) -> tuple[Path, ReviewSummary]:
        """Write a weekly review markdown report and return its path plus summary."""
        summary = self._gather_summary()
        report_path = self._write_report(summary)
        return report_path, summary

    def _gather_summary(self) -> ReviewSummary:
        """Read all workspace records and compute review counts."""
        summary = ReviewSummary()

        for proposal_path in self._store.list_proposals():
            fm, _ = self._store.read(proposal_path)
            record_id = str(fm.get("id", ""))
            status = str(fm.get("status", "")).upper()
            if status == "PROPOSED":
                summary.total_proposed += 1
                if record_id:
                    summary.pending_ids.append(record_id)
            elif status == "REJECTED":
                summary.total_rejected += 1
                if record_id:
                    summary.rejected_ids.append(record_id)
            elif status == "SUPERSEDED":
                summary.total_superseded += 1
                if record_id:
                    summary.superseded_ids.append(record_id)

        for ratified_path in self._ratified_records():
            fm, _ = self._store.read(ratified_path)
            record_id = str(fm.get("id", ""))
            summary.total_ratified += 1
            if record_id:
                summary.ratified_ids.append(record_id)

        summary.sessions = self._list_record_ids("sessions")
        summary.contexts = self._list_record_ids("contexts")

        return summary

    def _ratified_records(self) -> list[Path]:
        """Return all ratified records under the immutable root directories."""
        paths: list[Path] = []
        for record_type in ("knowledge", "decisions", "registry"):
            directory = self._store.root / record_type
            if directory.exists():
                paths.extend(sorted(directory.glob("*.md")))
        return paths

    def _list_record_ids(self, record_type: str) -> list[str]:
        """Return record IDs for a top-level mutable directory (sessions/contexts)."""
        directory = self._store.root / record_type
        if not directory.exists():
            return []
        ids: list[str] = []
        for path in sorted(directory.glob("*.md")):
            try:
                fm, _ = self._store.read(path)
                record_id = str(fm.get("id", ""))
                if record_id:
                    ids.append(record_id)
            except Exception as exc:
                logger.warning("Cannot read %s record %s: %s", record_type, path, exc)
                continue
        return ids

    def _write_report(self, summary: ReviewSummary) -> Path:
        """Render the review summary as a markdown report."""
        now = datetime.now(UTC)
        report_name = f"WEEKLY_REVIEW-{now.strftime('%Y-%m-%d')}.md"
        reviews_dir = self._store.root / "reviews"
        reviews_dir.mkdir(parents=True, exist_ok=True)
        report_path = reviews_dir / report_name

        lines = [
            f"# Weekly Review — {now.strftime('%Y-%m-%d %H:%M UTC')}",
            "",
            "## Summary",
            "",
            f"- **Pending proposals:** {summary.total_proposed}",
            f"- **Ratified records:** {summary.total_ratified}",
            f"- **Rejected proposals:** {summary.total_rejected}",
            f"- **Superseded proposals:** {summary.total_superseded}",
            f"- **Sessions:** {len(summary.sessions)}",
            f"- **Context bundles:** {len(summary.contexts)}",
            "",
            "## Pending proposals",
            "",
        ]
        if summary.pending_ids:
            for record_id in summary.pending_ids:
                lines.append(f"- {record_id}")
        else:
            lines.append("_No pending proposals._")
        lines.append("")

        lines.append("## Ratified records")
        lines.append("")
        if summary.ratified_ids:
            for record_id in summary.ratified_ids:
                lines.append(f"- {record_id}")
        else:
            lines.append("_No ratified records._")
        lines.append("")

        lines.append("## Rejected proposals")
        lines.append("")
        if summary.rejected_ids:
            for record_id in summary.rejected_ids:
                lines.append(f"- {record_id}")
        else:
            lines.append("_No rejected proposals._")
        lines.append("")

        lines.append("## Superseded proposals")
        lines.append("")
        if summary.superseded_ids:
            for record_id in summary.superseded_ids:
                lines.append(f"- {record_id}")
        else:
            lines.append("_No superseded proposals._")
        lines.append("")

        lines.append("## Sessions")
        lines.append("")
        if summary.sessions:
            for record_id in summary.sessions:
                lines.append(f"- {record_id}")
        else:
            lines.append("_No sessions._")
        lines.append("")

        lines.append("## Context bundles")
        lines.append("")
        if summary.contexts:
            for record_id in summary.contexts:
                lines.append(f"- {record_id}")
        else:
            lines.append("_No context bundles._")
        lines.append("")

        report_path.write_text("\n".join(lines), encoding="utf-8")
        return report_path
