"""Trust Domain service (EXE-014).

Application-layer service that combines ``TrustFilter`` (domain filtering)
with ``CoreRecordStore`` access to provide trust-aware record retrieval.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from ...domain.trust import TrustDomain, TrustFilter
from ...infrastructure.core_store import CoreRecordStore


class TrustDomainService:
    """Wraps CoreRecordStore with trust-domain-aware read access."""

    def __init__(self, store: CoreRecordStore, session_domain: TrustDomain) -> None:
        self._store = store
        self._filter = TrustFilter(session_domain)
        self.session_domain = session_domain

    def can_read(self, record_domain: str) -> bool:
        """Return True if the current session may access *record_domain* records."""
        return self._filter.is_accessible(record_domain)

    def read_if_accessible(
        self, record_id: str
    ) -> Optional[tuple[dict[str, Any], str]]:
        """Return ``(frontmatter, body)`` only if the record is trust-accessible.

        Returns ``None`` if the record does not exist or is above the session
        trust domain.
        """
        path = self._store.find_by_id(record_id)
        if path is None:
            return None
        fm, body = self._store.read(path)
        record_domain = str(fm.get("trust_domain", "public"))
        if not self._filter.is_accessible(record_domain):
            return None
        return fm, body

    def filter_paths(self, paths: list[Path]) -> list[Path]:
        """Return only those paths whose records are trust-accessible."""
        accessible: list[Path] = []
        for p in paths:
            fm, _ = self._store.read(p)
            record_domain = str(fm.get("trust_domain", "public"))
            if self._filter.is_accessible(record_domain):
                accessible.append(p)
        return accessible
