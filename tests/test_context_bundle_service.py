"""Tests for the Eunoia context bundle service (B-06 / EXE-039)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml

from ai_context_builder.application.services.context_bundle_service import (
    ContextBundleService,
)
from ai_context_builder.application.services.knowledge_base_service import (
    KnowledgeBaseService,
)
from ai_context_builder.application.services.registry_service import RegistryService
from ai_context_builder.application.services.session_record_service import (
    SessionRecordService,
)
from ai_context_builder.config.settings import Settings
from ai_context_builder.domain.eunoia_entities import RegistryEntityType
from ai_context_builder.domain.identity import PersistentIdentityAllocator
from ai_context_builder.infrastructure.core_store import CoreRecordStore


def _parse_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    parts = text.split("---\n", 2)
    if len(parts) >= 3:
        return yaml.safe_load(parts[1]) or {}
    return {}


@pytest.fixture()
def bundle_setup(tmp_path: Path) -> tuple[Settings, ContextBundleService, CoreRecordStore, Path]:
    eunoia_root = tmp_path / ".eunoia"
    eunoia_root.mkdir(parents=True, exist_ok=True)
    settings = Settings()
    settings.workspace.trust_domain = "internal"
    store = CoreRecordStore(eunoia_root)
    allocator = PersistentIdentityAllocator(eunoia_root)
    return settings, ContextBundleService(store, allocator, settings), store, eunoia_root


def _open_session(
    store: CoreRecordStore, allocator: PersistentIdentityAllocator, trust_domain: str = "internal"
) -> str:
    svc = SessionRecordService(store, allocator)
    session, _, _ = svc.open_session(trust_domain=trust_domain, metadata={"output_dir": "/tmp"})
    return session.id


class TestContextBundleService:
    def test_create_bundle_from_empty_session(
        self,
        bundle_setup: tuple[Settings, ContextBundleService, CoreRecordStore, Path],
        tmp_path: Path,
    ) -> None:
        settings, bundle_svc, store, eunoia_root = bundle_setup
        allocator = PersistentIdentityAllocator(eunoia_root)
        session_id = _open_session(store, allocator, settings.workspace.trust_domain)

        bundle, md_path, json_path = bundle_svc.create_bundle(
            session_id, task_description="empty test"
        )

        assert bundle.id.startswith("CTX-")
        assert bundle.session_id == session_id
        assert md_path.exists()
        assert json_path.exists()
        assert md_path.parent.name == "contexts"
        assert json_path.parent.name == "contexts"

        fm = _parse_frontmatter(md_path)
        assert fm["id"] == bundle.id
        assert fm["session_id"] == session_id
        assert fm["guardrails"]

        data = json.loads(json_path.read_text(encoding="utf-8"))
        assert data["id"] == bundle.id
        assert data["session_id"] == session_id

    def test_create_bundle_collects_records_by_type(
        self,
        bundle_setup: tuple[Settings, ContextBundleService, CoreRecordStore, Path],
        tmp_path: Path,
    ) -> None:
        settings, bundle_svc, store, eunoia_root = bundle_setup
        allocator = PersistentIdentityAllocator(eunoia_root)
        session_id = _open_session(store, allocator, settings.workspace.trust_domain)

        kb_service = KnowledgeBaseService(store, allocator)
        kb1, _, _ = kb_service.propose(
            kind="concept", name="Foo", trust_domain="internal", body="Foo concept"
        )
        kb2, _, _ = kb_service.propose(
            kind="mission", name="Mission", trust_domain="internal", body="Mission text"
        )

        registry_service = RegistryService(store, allocator)
        repo, _, _ = registry_service.propose(
            entity_type=RegistryEntityType.REPOSITORY,
            short_name="DEMO",
            name="demo-repo",
            trust_domain="internal",
        )
        rel, _, _ = registry_service.propose_relationship(
            source_registry_id=repo.id,
            target_registry_id=repo.id,
            relationship_type="depends-on",
            name="self",
            trust_domain="internal",
        )

        bundle, _, json_path = bundle_svc.create_bundle(session_id)

        assert kb1.id in bundle.knowledge_entry_ids
        assert kb2.id in bundle.knowledge_entry_ids
        assert kb1.id in bundle.concept_ids
        assert kb2.id not in bundle.concept_ids
        assert repo.id in bundle.registry_entity_ids
        assert rel.id in bundle.relationship_ids

        data = json.loads(json_path.read_text(encoding="utf-8"))
        assert data["metadata"]["record_counts"]["knowledge"] == 2
        assert data["metadata"]["record_counts"]["registry"] == 1
        assert data["metadata"]["record_counts"]["relationships"] == 1

    def test_create_bundle_filters_by_trust_domain(
        self,
        bundle_setup: tuple[Settings, ContextBundleService, CoreRecordStore, Path],
        tmp_path: Path,
    ) -> None:
        settings, bundle_svc, store, eunoia_root = bundle_setup
        allocator = PersistentIdentityAllocator(eunoia_root)
        session_id = _open_session(store, allocator, "public")

        kb_service = KnowledgeBaseService(store, allocator)
        kb_public, _, _ = kb_service.propose(
            kind="mission", name="Public", trust_domain="public", body="Public mission"
        )
        kb_internal, _, _ = kb_service.propose(
            kind="mission", name="Internal", trust_domain="internal", body="Internal mission"
        )

        bundle, _, _ = bundle_svc.create_bundle(session_id)

        assert kb_public.id in bundle.knowledge_entry_ids
        assert kb_internal.id not in bundle.knowledge_entry_ids
        assert bundle.trust_domain == "public"

    def test_create_bundle_updates_session(
        self,
        bundle_setup: tuple[Settings, ContextBundleService, CoreRecordStore, Path],
        tmp_path: Path,
    ) -> None:
        settings, bundle_svc, store, eunoia_root = bundle_setup
        allocator = PersistentIdentityAllocator(eunoia_root)
        session_id = _open_session(store, allocator, settings.workspace.trust_domain)

        bundle, _, _ = bundle_svc.create_bundle(session_id)

        session_path = store.find_by_id(session_id)
        assert session_path is not None
        fm = _parse_frontmatter(session_path)
        assert bundle.id in fm["context_bundle_ids"]

    def test_create_bundle_rejects_missing_session(
        self,
        bundle_setup: tuple[Settings, ContextBundleService, CoreRecordStore, Path],
    ) -> None:
        _, bundle_svc, _, _ = bundle_setup
        with pytest.raises(FileNotFoundError):
            bundle_svc.create_bundle("SES-2026-07-16-999")
