"""Trust domain definitions and filtering (EXE-004).

A session operating in domain D may access records with trust_domain D
or any domain of lower restriction (lower rank).

Hierarchy (most to least accessible):
  public < internal < confidential < restricted
"""

from __future__ import annotations

from enum import Enum
from typing import Any


class TrustDomain(str, Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"


_RANK: dict[TrustDomain, int] = {
    TrustDomain.PUBLIC: 0,
    TrustDomain.INTERNAL: 1,
    TrustDomain.CONFIDENTIAL: 2,
    TrustDomain.RESTRICTED: 3,
}


def _rank(domain: TrustDomain) -> int:
    return _RANK[domain]


class TrustFilter:
    """Filters records to only those accessible within the session trust domain.

    Records with ``trust_domain`` equal to or less restricted than the
    session domain are allowed; more restricted records are rejected.
    """

    def __init__(self, session_domain: TrustDomain = TrustDomain.PUBLIC) -> None:
        self.session_domain = session_domain

    def is_accessible(self, record_domain: str) -> bool:
        """Return True if a record with *record_domain* is visible in this session."""
        try:
            rd = TrustDomain(record_domain)
        except ValueError:
            return False
        return _rank(rd) <= _rank(self.session_domain)

    def filter_records(self, records: list[Any]) -> list[Any]:
        """Return only records accessible in the current session domain.

        Each record must expose a ``trust_domain`` attribute (str).
        Records missing the attribute are treated as ``public``.
        """
        return [
            r for r in records
            if self.is_accessible(getattr(r, "trust_domain", "public"))
        ]
