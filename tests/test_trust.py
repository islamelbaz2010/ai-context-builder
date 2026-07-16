"""Tests for TrustDomain and TrustFilter (EXE-004)."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from ai_context_builder.domain.trust import TrustDomain, TrustFilter, _rank


# ---------------------------------------------------------------------------
# TrustDomain
# ---------------------------------------------------------------------------


def test_trust_domain_values() -> None:
    assert TrustDomain.PUBLIC.value == "public"
    assert TrustDomain.INTERNAL.value == "internal"
    assert TrustDomain.CONFIDENTIAL.value == "confidential"
    assert TrustDomain.RESTRICTED.value == "restricted"


def test_trust_domain_is_str_enum() -> None:
    assert TrustDomain.PUBLIC == "public"


# ---------------------------------------------------------------------------
# Rank ordering
# ---------------------------------------------------------------------------


def test_rank_ordering() -> None:
    assert _rank(TrustDomain.PUBLIC) < _rank(TrustDomain.INTERNAL)
    assert _rank(TrustDomain.INTERNAL) < _rank(TrustDomain.CONFIDENTIAL)
    assert _rank(TrustDomain.CONFIDENTIAL) < _rank(TrustDomain.RESTRICTED)


# ---------------------------------------------------------------------------
# TrustFilter.is_accessible
# ---------------------------------------------------------------------------


def test_public_session_allows_public() -> None:
    f = TrustFilter(TrustDomain.PUBLIC)
    assert f.is_accessible("public") is True


def test_public_session_rejects_internal() -> None:
    f = TrustFilter(TrustDomain.PUBLIC)
    assert f.is_accessible("internal") is False


def test_public_session_rejects_confidential() -> None:
    f = TrustFilter(TrustDomain.PUBLIC)
    assert f.is_accessible("confidential") is False


def test_internal_session_allows_public() -> None:
    f = TrustFilter(TrustDomain.INTERNAL)
    assert f.is_accessible("public") is True


def test_internal_session_allows_internal() -> None:
    f = TrustFilter(TrustDomain.INTERNAL)
    assert f.is_accessible("internal") is True


def test_internal_session_rejects_confidential() -> None:
    f = TrustFilter(TrustDomain.INTERNAL)
    assert f.is_accessible("confidential") is False


def test_restricted_session_allows_all() -> None:
    f = TrustFilter(TrustDomain.RESTRICTED)
    for domain in ("public", "internal", "confidential", "restricted"):
        assert f.is_accessible(domain) is True


def test_unknown_domain_string_rejected() -> None:
    f = TrustFilter(TrustDomain.RESTRICTED)
    assert f.is_accessible("unknown-domain") is False


def test_default_session_domain_is_public() -> None:
    f = TrustFilter()
    assert f.session_domain == TrustDomain.PUBLIC


# ---------------------------------------------------------------------------
# TrustFilter.filter_records
# ---------------------------------------------------------------------------


@dataclass
class _FakeRecord:
    trust_domain: str
    name: str


def _make_records() -> list[_FakeRecord]:
    return [
        _FakeRecord(trust_domain="public", name="public-record"),
        _FakeRecord(trust_domain="internal", name="internal-record"),
        _FakeRecord(trust_domain="confidential", name="confidential-record"),
        _FakeRecord(trust_domain="restricted", name="restricted-record"),
    ]


def test_filter_public_session() -> None:
    f = TrustFilter(TrustDomain.PUBLIC)
    result = f.filter_records(_make_records())
    assert len(result) == 1
    assert result[0].name == "public-record"


def test_filter_internal_session() -> None:
    f = TrustFilter(TrustDomain.INTERNAL)
    result = f.filter_records(_make_records())
    names = {r.name for r in result}
    assert names == {"public-record", "internal-record"}


def test_filter_confidential_session() -> None:
    f = TrustFilter(TrustDomain.CONFIDENTIAL)
    result = f.filter_records(_make_records())
    assert len(result) == 3


def test_filter_restricted_session() -> None:
    f = TrustFilter(TrustDomain.RESTRICTED)
    result = f.filter_records(_make_records())
    assert len(result) == 4


def test_filter_rejects_cross_domain_reads() -> None:
    """A public-domain session must not see internal records."""
    f = TrustFilter(TrustDomain.PUBLIC)
    records = [_FakeRecord(trust_domain="internal", name="secret")]
    result = f.filter_records(records)
    assert result == []


def test_filter_empty_list() -> None:
    f = TrustFilter(TrustDomain.RESTRICTED)
    assert f.filter_records([]) == []


def test_filter_missing_trust_domain_attr_treated_as_public() -> None:
    """Objects without trust_domain default to public."""
    class NoAttr:
        name = "no-attr"

    f = TrustFilter(TrustDomain.PUBLIC)
    result = f.filter_records([NoAttr()])
    assert len(result) == 1
