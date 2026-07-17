"""Tests for WorkspaceInitializer and eunoia CLI (EXE-016)."""

from __future__ import annotations

from pathlib import Path

import pytest
from ai_context_builder.application.workspace_initializer import WorkspaceInitializer
from ai_context_builder.cli import eunoia_group
from ai_context_builder.config.settings import Settings
from ai_context_builder.infrastructure.core_store import CoreRecordStore
from click.testing import CliRunner

# ---------------------------------------------------------------------------
# WorkspaceInitializer
# ---------------------------------------------------------------------------


class TestWorkspaceInitializer:
    def test_init_creates_required_directories(self, tmp_path: Path) -> None:
        initializer = WorkspaceInitializer()
        initializer.init(tmp_path)

        workspace = tmp_path / ".eunoia"
        assert workspace.exists()
        assert (workspace / "proposals" / "knowledge").is_dir()
        assert (workspace / "proposals" / "decisions").is_dir()
        assert (workspace / "proposals" / "registry").is_dir()
        assert (workspace / "sessions").is_dir()
        assert (workspace / "contexts").is_dir()
        assert (workspace / "knowledge").is_dir()
        assert (workspace / "decisions").is_dir()
        assert (workspace / "registry").is_dir()
        assert (workspace / "agents").is_dir()
        assert (workspace / "references").is_dir()

    def test_init_returns_workspace_root(self, tmp_path: Path) -> None:
        initializer = WorkspaceInitializer()
        result = initializer.init(tmp_path)
        assert result.workspace_root == tmp_path / ".eunoia"

    def test_init_writes_default_config(self, tmp_path: Path) -> None:
        initializer = WorkspaceInitializer()
        result = initializer.init(tmp_path, write_config=True)
        config = tmp_path / "eunoia-config.yaml"
        assert config.exists()
        assert result.config_path == config

    def test_init_skips_config_if_exists(self, tmp_path: Path) -> None:
        existing = tmp_path / "eunoia-config.yaml"
        existing.write_text("version: '2.2'\n")
        initializer = WorkspaceInitializer()
        result = initializer.init(tmp_path, write_config=True)
        assert result.config_path is None  # not written again

    def test_init_no_config_flag(self, tmp_path: Path) -> None:
        initializer = WorkspaceInitializer()
        result = initializer.init(tmp_path, write_config=False)
        assert not (tmp_path / "eunoia-config.yaml").exists()
        assert result.config_path is None

    def test_init_custom_eunoia_root(self, tmp_path: Path) -> None:
        initializer = WorkspaceInitializer()
        result = initializer.init(tmp_path, eunoia_root=".epos")
        assert result.workspace_root == tmp_path / ".epos"
        assert (tmp_path / ".epos" / "sessions").is_dir()

    def test_init_idempotent(self, tmp_path: Path) -> None:
        initializer = WorkspaceInitializer()
        initializer.init(tmp_path)
        result2 = initializer.init(tmp_path)
        assert result2.already_existed is True
        assert result2.directories_created == []

    def test_directories_created_reported(self, tmp_path: Path) -> None:
        initializer = WorkspaceInitializer()
        result = initializer.init(tmp_path)
        assert len(result.directories_created) > 0

    def test_settings_eunoia_root_used(self, tmp_path: Path) -> None:
        from ai_context_builder.config.settings import WorkspaceConfig

        settings = Settings()
        settings.workspace = WorkspaceConfig(eunoia_root=".custom-eunoia")
        initializer = WorkspaceInitializer(settings)
        result = initializer.init(tmp_path)
        assert result.workspace_root == tmp_path / ".custom-eunoia"

    def test_get_store_returns_core_record_store(self, tmp_path: Path) -> None:
        initializer = WorkspaceInitializer()
        initializer.init(tmp_path)
        store = initializer.get_store(tmp_path)
        assert isinstance(store, CoreRecordStore)
        assert store.root == tmp_path / ".eunoia"


# ---------------------------------------------------------------------------
# EXE-008: PersistentIdentityAllocator
# ---------------------------------------------------------------------------


class TestPersistentIdentityAllocator:
    def test_allocates_kb_id(self, tmp_path: Path) -> None:
        from datetime import date

        from ai_context_builder.domain.identity import PersistentIdentityAllocator

        alloc = PersistentIdentityAllocator(tmp_path, today=date(2026, 7, 16))
        id1 = alloc.allocate_kb()
        assert id1.startswith("KB-2026-07-16-")

    def test_counters_persisted(self, tmp_path: Path) -> None:
        from datetime import date

        from ai_context_builder.domain.identity import PersistentIdentityAllocator

        today = date(2026, 7, 16)
        alloc1 = PersistentIdentityAllocator(tmp_path, today=today)
        id1 = alloc1.allocate_kb()

        alloc2 = PersistentIdentityAllocator(tmp_path, today=today)
        id2 = alloc2.allocate_kb()

        assert id1 != id2
        assert id2.endswith("-002")

    def test_counter_file_created(self, tmp_path: Path) -> None:
        from ai_context_builder.domain.identity import PersistentIdentityAllocator

        alloc = PersistentIdentityAllocator(tmp_path)
        alloc.allocate_kb()
        assert (tmp_path / "id_counters.json").exists()

    def test_rel_prefix_valid(self, tmp_path: Path) -> None:
        from ai_context_builder.domain.identity import (
            IdentityAllocator,
            PersistentIdentityAllocator,
        )

        alloc = PersistentIdentityAllocator(tmp_path)
        rel_id = alloc.allocate_rel()
        assert rel_id.startswith("REL-")
        assert IdentityAllocator.is_valid_id(rel_id)

    def test_counter_file_corrupt_raises_and_does_not_overwrite(self, tmp_path: Path) -> None:
        from ai_context_builder.domain.identity import PersistentIdentityAllocator
        from ai_context_builder.exceptions import FileSystemError

        counter_file = tmp_path / "id_counters.json"
        counter_file.write_text("NOT VALID JSON", encoding="utf-8")
        with pytest.raises(FileSystemError):
            PersistentIdentityAllocator(tmp_path)
        assert counter_file.read_text(encoding="utf-8") == "NOT VALID JSON"

    def test_counter_file_non_numeric_values_raises_and_is_preserved(self, tmp_path: Path) -> None:
        from ai_context_builder.domain.identity import PersistentIdentityAllocator
        from ai_context_builder.exceptions import FileSystemError

        counter_file = tmp_path / "id_counters.json"
        counter_file.write_text('{"KB-2026-07-16": ["not", "a", "number"]}', encoding="utf-8")
        with pytest.raises(FileSystemError):
            PersistentIdentityAllocator(tmp_path)
        assert "KB-2026-07-16" in counter_file.read_text(encoding="utf-8")


# ---------------------------------------------------------------------------
# EXE-009: ReferenceResolver + EventLogger integration
# ---------------------------------------------------------------------------


class TestReferenceResolverWithEventLogger:
    def test_broken_pointer_emits_event(self, tmp_path: Path) -> None:
        from ai_context_builder.domain.eunoia_entities import EventType
        from ai_context_builder.domain.events import EventLogger
        from ai_context_builder.domain.references import Pointer, ReferenceResolver

        event_logger = EventLogger()
        resolver = ReferenceResolver(project_root=tmp_path, event_logger=event_logger)
        pointer = Pointer(id="PTR-2026-07-16-001", path="nonexistent.md")
        result = resolver.resolve_pointer(pointer)
        assert not result.resolved
        events = event_logger.events
        assert len(events) == 1
        assert events[0].event_type == EventType.POINTER_BROKEN

    def test_successful_resolution_emits_no_event(self, tmp_path: Path) -> None:
        from ai_context_builder.domain.events import EventLogger
        from ai_context_builder.domain.references import Pointer, ReferenceResolver

        (tmp_path / "existing.md").write_text("# Content", encoding="utf-8")
        event_logger = EventLogger()
        resolver = ReferenceResolver(project_root=tmp_path, event_logger=event_logger)
        pointer = Pointer(id="PTR-2026-07-16-001", path="existing.md")
        result = resolver.resolve_pointer(pointer)
        assert result.resolved
        assert event_logger.events == []

    def test_no_logger_no_crash_on_broken(self, tmp_path: Path) -> None:
        from ai_context_builder.domain.references import Pointer, ReferenceResolver

        resolver = ReferenceResolver(project_root=tmp_path)
        pointer = Pointer(id="PTR-2026-07-16-001", path="missing.md")
        result = resolver.resolve_pointer(pointer)
        assert not result.resolved

    def test_url_pointer_emits_event(self, tmp_path: Path) -> None:
        from ai_context_builder.domain.eunoia_entities import EventType
        from ai_context_builder.domain.events import EventLogger
        from ai_context_builder.domain.references import Pointer, ReferenceResolver

        event_logger = EventLogger()
        resolver = ReferenceResolver(project_root=tmp_path, event_logger=event_logger)
        pointer = Pointer(id="PTR-2026-07-16-001", path="n/a", url="https://example.com")
        result = resolver.resolve_pointer(pointer)
        assert not result.resolved
        assert event_logger.events[0].event_type == EventType.POINTER_BROKEN


# ---------------------------------------------------------------------------
# eunoia CLI (EXE-016)
# ---------------------------------------------------------------------------


class TestEunoiaCliInit:
    def test_init_command_creates_workspace(self, tmp_path: Path) -> None:
        runner = CliRunner()
        result = runner.invoke(eunoia_group, ["init", str(tmp_path), "--no-config"])
        assert result.exit_code == 0
        assert (tmp_path / ".eunoia" / "sessions").is_dir()

    def test_init_command_writes_config(self, tmp_path: Path) -> None:
        runner = CliRunner()
        result = runner.invoke(eunoia_group, ["init", str(tmp_path)])
        assert result.exit_code == 0
        assert (tmp_path / "eunoia-config.yaml").exists()

    def test_init_command_custom_root(self, tmp_path: Path) -> None:
        runner = CliRunner()
        result = runner.invoke(eunoia_group, ["init", str(tmp_path), "--eunoia-root", ".epos"])
        assert result.exit_code == 0
        assert (tmp_path / ".epos" / "sessions").is_dir()

    def test_init_command_output_mentions_workspace(self, tmp_path: Path) -> None:
        runner = CliRunner()
        result = runner.invoke(eunoia_group, ["init", str(tmp_path), "--no-config"])
        assert "Workspace" in result.output or "Done" in result.output

    def test_eunoia_group_version(self) -> None:
        runner = CliRunner()
        result = runner.invoke(eunoia_group, ["--version"])
        assert result.exit_code == 0
