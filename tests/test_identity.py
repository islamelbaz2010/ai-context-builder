"""Tests for IdentityAllocator (EXE-002)."""

from __future__ import annotations

from datetime import date

import pytest

from ai_context_builder.domain.identity import (
    PREFIX_AGENT,
    PREFIX_CONTEXT,
    PREFIX_DECISION,
    PREFIX_EVENT,
    PREFIX_KNOWLEDGE,
    PREFIX_POINTER,
    PREFIX_REFERENCE,
    PREFIX_SESSION,
    IdentityAllocator,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def alloc() -> IdentityAllocator:
    return IdentityAllocator(today=date(2026, 7, 16))


# ---------------------------------------------------------------------------
# Basic allocation
# ---------------------------------------------------------------------------


def test_allocate_kb(alloc: IdentityAllocator) -> None:
    id_ = alloc.allocate_kb()
    assert id_ == "KB-2026-07-16-001"


def test_allocate_dl_uses_4_digit_sequence(alloc: IdentityAllocator) -> None:
    id_ = alloc.allocate_dl()
    assert id_ == "DL-2026-07-16-0001"


def test_allocate_ses(alloc: IdentityAllocator) -> None:
    id_ = alloc.allocate_ses()
    assert id_ == "SES-2026-07-16-001"


def test_allocate_ctx(alloc: IdentityAllocator) -> None:
    assert alloc.allocate_ctx() == "CTX-2026-07-16-001"


def test_allocate_evt(alloc: IdentityAllocator) -> None:
    assert alloc.allocate_evt() == "EVT-2026-07-16-001"


def test_allocate_ptr(alloc: IdentityAllocator) -> None:
    assert alloc.allocate_ptr() == "PTR-2026-07-16-001"


def test_allocate_ref(alloc: IdentityAllocator) -> None:
    assert alloc.allocate_ref() == "REF-2026-07-16-001"


def test_allocate_agt(alloc: IdentityAllocator) -> None:
    assert alloc.allocate_agt() == "AGT-2026-07-16-001"


# ---------------------------------------------------------------------------
# Sequential allocation
# ---------------------------------------------------------------------------


def test_sequential_kb_ids(alloc: IdentityAllocator) -> None:
    ids = [alloc.allocate_kb() for _ in range(5)]
    expected = [f"KB-2026-07-16-{n:03d}" for n in range(1, 6)]
    assert ids == expected


def test_sequential_dl_ids(alloc: IdentityAllocator) -> None:
    ids = [alloc.allocate_dl() for _ in range(3)]
    expected = [f"DL-2026-07-16-{n:04d}" for n in range(1, 4)]
    assert ids == expected


# ---------------------------------------------------------------------------
# Collision detection
# ---------------------------------------------------------------------------


def test_collision_detection_across_buckets(alloc: IdentityAllocator) -> None:
    """IDs from different prefixes must not collide even on the same date."""
    kb = alloc.allocate_kb()
    evt = alloc.allocate_evt()
    ses = alloc.allocate_ses()
    assert len({kb, evt, ses}) == 3


def test_collision_detection_same_bucket(alloc: IdentityAllocator) -> None:
    ids = {alloc.allocate_kb() for _ in range(20)}
    assert len(ids) == 20


def test_no_id_reuse_across_multiple_calls(alloc: IdentityAllocator) -> None:
    all_ids: list[str] = []
    for _ in range(10):
        all_ids.append(alloc.allocate_kb())
        all_ids.append(alloc.allocate_dl())
        all_ids.append(alloc.allocate_evt())
    assert len(all_ids) == len(set(all_ids))


# ---------------------------------------------------------------------------
# Registry allocator
# ---------------------------------------------------------------------------


def test_allocate_reg_repo(alloc: IdentityAllocator) -> None:
    id_ = alloc.allocate_reg("REPO", "AICB")
    assert id_ == "REG-REPO-AICB-001"


def test_allocate_reg_project(alloc: IdentityAllocator) -> None:
    id_ = alloc.allocate_reg("PROJECT", "EPOS")
    assert id_ == "REG-PROJECT-EPOS-001"


def test_allocate_reg_sequential(alloc: IdentityAllocator) -> None:
    id1 = alloc.allocate_reg("REPO", "AICB")
    id2 = alloc.allocate_reg("REPO", "AICB")
    assert id1 == "REG-REPO-AICB-001"
    assert id2 == "REG-REPO-AICB-002"


def test_allocate_reg_slug_uppercase(alloc: IdentityAllocator) -> None:
    id_ = alloc.allocate_reg("repo", "aicb")
    assert id_ == "REG-REPO-AICB-001"


def test_allocate_reg_slug_space_to_hyphen(alloc: IdentityAllocator) -> None:
    id_ = alloc.allocate_reg("PRODUCT", "AI Context Builder")
    assert id_ == "REG-PRODUCT-AI-CONTEXT-BUILDER-001"


def test_allocate_reg_different_types_same_slug(alloc: IdentityAllocator) -> None:
    repo = alloc.allocate_reg("REPO", "EUNOIA")
    product = alloc.allocate_reg("PRODUCT", "EUNOIA")
    assert repo == "REG-REPO-EUNOIA-001"
    assert product == "REG-PRODUCT-EUNOIA-001"


# ---------------------------------------------------------------------------
# Unknown prefix
# ---------------------------------------------------------------------------


def test_allocate_unknown_prefix_raises(alloc: IdentityAllocator) -> None:
    with pytest.raises(ValueError, match="Unknown simple prefix"):
        alloc.allocate("UNKNOWN")


# ---------------------------------------------------------------------------
# is_valid_id
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("id_", [
    "KB-2026-07-16-001",
    "DL-2026-07-16-0001",
    "SES-2026-07-16-001",
    "CTX-2026-07-16-001",
    "EVT-2026-07-16-001",
    "PTR-2026-07-16-001",
    "REF-2026-07-16-001",
    "AGT-2026-07-16-001",
    "REG-REPO-AICB-001",
    "REG-PROJECT-EPOS-001",
])
def test_is_valid_id_valid(id_: str) -> None:
    assert IdentityAllocator.is_valid_id(id_) is True


@pytest.mark.parametrize("id_", [
    "",
    "KB-001",
    "kb-2026-07-16-001",
    "KB-20260716-001",
    "UNKNOWN-2026-07-16-001",
    "KB 2026-07-16 001",
    "KB-2026-07-16",
])
def test_is_valid_id_invalid(id_: str) -> None:
    assert IdentityAllocator.is_valid_id(id_) is False


# ---------------------------------------------------------------------------
# extract_prefix
# ---------------------------------------------------------------------------


def test_extract_prefix_kb() -> None:
    assert IdentityAllocator.extract_prefix("KB-2026-07-16-001") == "KB"


def test_extract_prefix_dl() -> None:
    assert IdentityAllocator.extract_prefix("DL-2026-07-16-0001") == "DL"


def test_extract_prefix_reg() -> None:
    assert IdentityAllocator.extract_prefix("REG-REPO-AICB-001") == "REG"


def test_extract_prefix_invalid() -> None:
    assert IdentityAllocator.extract_prefix("not-an-id") is None
