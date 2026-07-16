"""Lightweight property / invariant tests for validation and trust primitives (B-14)."""

from __future__ import annotations

import pytest

from ai_context_builder.domain.eunoia_entities import AuthorityTier
from ai_context_builder.domain.identity import IdentityAllocator
from ai_context_builder.domain.trust import TrustDomain, TrustFilter
from ai_context_builder.infrastructure.core_store import ValidationGate


class TestValidationGateInvariants:
    """Invariant checks for ValidationGate.validate."""

    @pytest.mark.parametrize(
        ("status", "expected"),
        [
            ("PROPOSED", True),
            ("REJECTED", True),
            ("SUPERSEDED", True),
            ("RATIFIED", False),
        ],
    )
    def test_gate_allows_only_writable_statuses(self, status: str, expected: bool) -> None:
        gate = ValidationGate()
        result = gate.validate(
            "KB-2026-07-15-001",
            {
                "status": status,
                "trust_domain": "public",
                "kind": "concept",
                "name": "Foo",
                "proposed_authority_tier": "tactical",
            },
        )
        assert result.valid is expected

    @pytest.mark.parametrize(
        ("domain", "expected"),
        [
            ("public", True),
            ("internal", True),
            ("confidential", True),
            ("restricted", True),
            ("secret", False),
            ("", False),
        ],
    )
    def test_gate_rejects_unknown_trust_domains(self, domain: str, expected: bool) -> None:
        gate = ValidationGate()
        result = gate.validate(
            "KB-2026-07-15-001",
            {
                "status": "PROPOSED",
                "trust_domain": domain,
                "kind": "concept",
                "name": "Foo",
                "proposed_authority_tier": "tactical",
            },
        )
        assert result.valid is expected

    @pytest.mark.parametrize(
        ("tier", "expected"),
        [(t.value, True) for t in AuthorityTier] + [("UNKNOWN", False), ("TACTICAL", False)],
    )
    def test_gate_rejects_unknown_authority_tiers(self, tier: str, expected: bool) -> None:
        gate = ValidationGate()
        result = gate.validate(
            "KB-2026-07-15-001",
            {
                "status": "PROPOSED",
                "trust_domain": "public",
                "kind": "concept",
                "name": "Foo",
                "proposed_authority_tier": tier,
            },
        )
        assert result.valid is expected


class TestTrustFilterInvariants:
    """Invariant checks for TrustFilter visibility."""

    @pytest.mark.parametrize(
        ("session", "record", "expected"),
        [
            ("public", "public", True),
            ("internal", "public", True),
            ("internal", "internal", True),
            ("confidential", "internal", True),
            ("public", "internal", False),
            ("public", "restricted", False),
            ("restricted", "public", True),
        ],
    )
    def test_accessibility_follows_domain_rank(
        self, session: str, record: str, expected: bool
    ) -> None:
        tf = TrustFilter(TrustDomain(session))
        assert tf.is_accessible(record) is expected

    @pytest.mark.parametrize("domain", ["public", "internal", "confidential", "restricted"])
    def test_domain_is_accessible_to_itself(self, domain: str) -> None:
        tf = TrustFilter(TrustDomain(domain))
        assert tf.is_accessible(domain) is True


class TestIdentityAllocatorInvariants:
    """Invariant checks for EPOS ID validation."""

    @pytest.mark.parametrize(
        ("id_", "expected"),
        [
            ("KB-2026-07-15-001", True),
            ("DL-2026-07-15-0001", True),
            ("REG-SVC-user-service-001", True),
            ("PTR-2026-07-15-001", True),
            ("SES-2026-07-15-001", True),
            ("KB-2026-07-15", False),
            ("KB-2026-07-15-", False),
            ("KB-2026-07-15-1", False),
            ("invalid", False),
            ("", False),
        ],
    )
    def test_is_valid_id(self, id_: str, expected: bool) -> None:
        assert IdentityAllocator.is_valid_id(id_) is expected
