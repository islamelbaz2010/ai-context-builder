"""Tests for the plugin loader and ``eunoia plugin`` CLI commands (B-13)."""

from __future__ import annotations

from pathlib import Path

from ai_context_builder.application.plugin_loader import PluginLoader


def test_plugin_loader_lists_plugins(tmp_path: Path) -> None:
    plugins_dir = tmp_path / "plugins"
    plugins_dir.mkdir()
    (plugins_dir / "dummy.py").write_text("\n", encoding="utf-8")
    (plugins_dir / "_hidden.py").write_text("\n", encoding="utf-8")

    loader = PluginLoader(plugins_dir)
    plugins = loader.discover()
    assert len(plugins) == 1
    assert plugins[0].name == "dummy"


def test_plugin_loader_loads_and_registers(tmp_path: Path) -> None:
    plugins_dir = tmp_path / "plugins"
    plugins_dir.mkdir()
    (plugins_dir / "my_plugin.py").write_text(
        """
def register(registry):
    class FakeDetector:
        name = "fake"
    registry.register_detector(FakeDetector())
""",
        encoding="utf-8",
    )

    loader = PluginLoader(plugins_dir)
    result = loader.load("my_plugin")

    assert not result.errors
    assert result.module is not None
    assert len(result.registry.detectors) == 1


def test_plugin_load_missing(tmp_path: Path) -> None:
    loader = PluginLoader(tmp_path / "plugins")
    result = loader.load("missing")
    assert result.errors
