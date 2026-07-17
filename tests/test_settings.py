"""Tests for Settings configuration loading and migration."""

from __future__ import annotations

from pathlib import Path

import pytest
from ai_context_builder.config.settings import Settings


class TestSettingsMigration:
    def test_fresh_config_loads_all_defaults(self, tmp_path: Path) -> None:
        config = tmp_path / "ai_context_config.yaml"
        config.write_text(
            'version: "2.2"\n'
            "output:\n"
            '  directory: "./AI_READY"\n'
            "  generate_zip: true\n"
            "  generate_company_index: true\n"
            "  max_file_size_kb: 500\n"
            "  max_content_files: 30\n"
            "  include_file_contents: true\n"
            "  generate_claude_project_ready: true\n"
            '  claude_project_ready_directory: "./CLAUDE_PROJECT_READY"\n'
            "scan:\n"
            "  parallel_workers: 4\n"
            "  resume: true\n"
            "  max_project_depth: 5\n"
            "logging:\n"
            '  level: "INFO"\n'
            '  file: "./ai_context_builder.log"\n'
            "  rich_logging: true\n"
            "  json_logging: false\n"
            "knowledge:\n"
            "  enabled: true\n"
            "  generate_top_knowledge_sources: true\n"
            "  generate_knowledge_summary: true\n"
            "  generate_decision_history: true\n"
            "  generate_domain_model: true\n"
            "  generate_evidence_index: true\n"
            "  generate_cross_project_map: true\n"
            "  max_doc_size_kb: 200\n"
            "  summary_max_chars: 3000\n"
        )

        settings = Settings.load(config)
        assert settings.version == "2.2"
        assert settings.output.generate_claude_project_ready is True
        assert settings.output.claude_project_ready_directory == "./CLAUDE_PROJECT_READY"
        assert settings.logging.json_logging is False
        assert settings.knowledge.enabled is True

    def test_old_config_migrated_in_memory(
        self, tmp_path: Path, capsys: pytest.CaptureFixture
    ) -> None:
        config = tmp_path / "ai_context_config.yaml"
        config.write_text('version: "1.0"\n')

        settings = Settings.load(config)

        assert settings.version == "2.2"
        assert settings.output.generate_claude_project_ready is True
        assert settings.output.claude_project_ready_directory == "./CLAUDE_PROJECT_READY"
        assert settings.knowledge.enabled is True
        assert settings.logging.json_logging is False

    def test_missing_options_are_injected(self, tmp_path: Path) -> None:
        config = tmp_path / "ai_context_config.yaml"
        config.write_text('version: "1.0"\n' "output:\n" '  directory: "./AI_READY"\n')

        settings = Settings.load(config)
        assert settings.output.generate_zip is True
        assert settings.output.generate_company_index is True
        assert settings.output.max_file_size_kb == 500
        assert settings.output.max_content_files == 30
        assert settings.output.generate_claude_project_ready is True
        assert settings.output.claude_project_ready_directory == "./CLAUDE_PROJECT_READY"
        assert settings.knowledge.enabled is True
        assert settings.knowledge.generate_cross_project_map is True

    def test_missing_output_section_gets_full_defaults(self, tmp_path: Path) -> None:
        config = tmp_path / "ai_context_config.yaml"
        config.write_text('version: "1.0"\n' "scan:\n" "  parallel_workers: 2\n")

        settings = Settings.load(config)
        assert settings.output.directory == "./AI_READY"
        assert settings.output.generate_zip is True
        assert settings.output.generate_claude_project_ready is True
        assert settings.scan.parallel_workers == 2

    def test_existing_options_are_not_overwritten(self, tmp_path: Path) -> None:
        config = tmp_path / "ai_context_config.yaml"
        config.write_text(
            'version: "1.0"\n'
            "output:\n"
            '  directory: "./CUSTOM_OUTPUT"\n'
            "  generate_claude_project_ready: false\n"
            "  max_content_files: 15\n"
        )

        settings = Settings.load(config)
        assert settings.output.directory == "./CUSTOM_OUTPUT"
        assert settings.output.generate_claude_project_ready is False
        assert settings.output.max_content_files == 15
        assert settings.output.generate_zip is True

    def test_generate_config_produces_latest_config(self, tmp_path: Path) -> None:
        settings = Settings()
        yaml_output = settings.to_yaml()

        assert "version: '2.2'" in yaml_output
        assert "generate_claude_project_ready: true" in yaml_output
        assert "claude_project_ready_directory: ./CLAUDE_PROJECT_READY" in yaml_output
        assert "json_logging: false" in yaml_output
        assert "knowledge:" in yaml_output

    def test_default_settings_enable_claude_ready(self) -> None:
        settings = Settings()
        assert settings.output.generate_claude_project_ready is True
        assert settings.output.claude_project_ready_directory == "./CLAUDE_PROJECT_READY"

    def test_old_config_warning_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        config = tmp_path / "ai_context_config.yaml"
        config.write_text('version: "1.0"\n')

        with caplog.at_level("WARNING"):
            Settings.load(config)

        assert "Old configuration detected" in caplog.text
        assert "version 1.0" in caplog.text
        assert "Automatically upgrading to latest defaults" in caplog.text


class TestWorkspaceConfig:
    """EXE-006: WorkspaceConfig and eunoia-config.yaml integration."""

    def test_workspace_config_defaults(self) -> None:
        settings = Settings()
        assert settings.workspace.trust_domain == "public"
        assert settings.workspace.eunoia_root == ".eunoia"
        assert settings.workspace.authority_tier == "operational"

    def test_workspace_section_in_yaml_output(self) -> None:
        settings = Settings()
        yaml_out = settings.to_yaml()
        assert "workspace:" in yaml_out
        assert "trust_domain: public" in yaml_out
        assert "eunoia_root: .eunoia" in yaml_out
        assert "authority_tier: operational" in yaml_out

    def test_workspace_config_loaded_from_file(self, tmp_path: Path) -> None:
        config = tmp_path / "eunoia-config.yaml"
        config.write_text(
            'version: "2.2"\n'
            "workspace:\n"
            "  trust_domain: confidential\n"
            "  eunoia_root: .eunoia-prod\n"
            "  authority_tier: strategic\n"
        )
        settings = Settings.load(config)
        assert settings.workspace.trust_domain == "confidential"
        assert settings.workspace.eunoia_root == ".eunoia-prod"
        assert settings.workspace.authority_tier == "strategic"

    def test_legacy_config_deprecation_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        config = tmp_path / "ai_context_config.yaml"
        config.write_text('version: "2.2"\n')

        with caplog.at_level("WARNING"):
            Settings.load(config)

        assert "Legacy config file" in caplog.text
        assert "eunoia-config.yaml" in caplog.text

    def test_eunoia_config_no_deprecation_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        config = tmp_path / "eunoia-config.yaml"
        config.write_text('version: "2.2"\n')

        with caplog.at_level("WARNING"):
            Settings.load(config)

        assert "Legacy config file" not in caplog.text

    def test_workspace_defaults_injected_on_migration(self, tmp_path: Path) -> None:
        config = tmp_path / "ai_context_config.yaml"
        config.write_text('version: "1.0"\n')

        settings = Settings.load(config)
        assert settings.workspace.trust_domain == "public"
        assert settings.workspace.eunoia_root == ".eunoia"
        assert settings.workspace.authority_tier == "operational"


class TestConfigSchemaLoading:
    """Regression tests for P0-1 config schema packaging and loading."""

    def test_schema_loaded_from_package_contains_workspace(self) -> None:
        schema = Settings._load_schema()
        assert isinstance(schema, dict)
        assert "workspace" in schema.get("properties", {})

    def test_default_workspace_config_validates(self, tmp_path: Path) -> None:
        config = tmp_path / "eunoia-config.yaml"
        settings = Settings()
        config.write_text(settings.to_yaml())

        loaded = Settings.load(config)
        assert loaded.workspace.trust_domain == "public"
        assert loaded.workspace.eunoia_root == ".eunoia"

    def test_unknown_top_level_property_raises_config_error(self, tmp_path: Path) -> None:
        from ai_context_builder.exceptions import ConfigError

        config = tmp_path / "eunoia-config.yaml"
        config.write_text('version: "2.2"\nunknown_key: true\n')

        with pytest.raises(ConfigError):
            Settings.load(config)
