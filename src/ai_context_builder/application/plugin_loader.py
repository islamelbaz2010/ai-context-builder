"""Plugin loader for custom detectors, parsers, and generators (B-13 / EXE-038).

Plugins are Python modules discovered from a ``plugins/`` directory. A plugin
may optionally expose a ``register(registry)`` function that adds custom
components to the shared ``PluginRegistry``.
"""

from __future__ import annotations

import importlib.util
import logging
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Any

logger = logging.getLogger(__name__)


class PluginRegistry:
    """Shared registry where plugins register their components."""

    def __init__(self) -> None:
        self.detectors: list[Any] = []
        self.parsers: list[Any] = []
        self.generators: list[Any] = []

    def register_detector(self, detector: Any) -> None:
        """Register a custom language or documentation detector."""
        self.detectors.append(detector)

    def register_parser(self, parser: Any) -> None:
        """Register a custom dependency parser."""
        self.parsers.append(parser)

    def register_generator(self, generator: Any) -> None:
        """Register a custom output generator."""
        self.generators.append(generator)


@dataclass
class PluginInfo:
    """Metadata for a discovered plugin."""

    name: str
    version: str
    path: Path
    module_name: str = ""


@dataclass
class LoadResult:
    """Result of loading a plugin."""

    module: ModuleType | None = None
    registry: PluginRegistry = field(default_factory=PluginRegistry)
    errors: list[str] = field(default_factory=list)


class PluginLoader:
    """Discover and load ``eunoia`` plugins from a directory."""

    def __init__(self, plugins_dir: Path) -> None:
        self.plugins_dir = plugins_dir
        self.registry = PluginRegistry()

    def discover(self) -> list[PluginInfo]:
        """Return metadata for every ``.py`` plugin in the directory."""
        if not self.plugins_dir.exists():
            return []

        plugins: list[PluginInfo] = []
        for path in sorted(self.plugins_dir.glob("*.py")):
            if path.name.startswith("_"):
                continue
            plugins.append(
                PluginInfo(
                    name=path.stem,
                    version="0.1.0",
                    path=path,
                    module_name=f"eunoia_plugin_{path.stem}",
                )
            )
        return plugins

    def load(self, name: str) -> LoadResult:
        """Load a single plugin by name and call ``register`` if present."""
        result = LoadResult(registry=self.registry)

        plugin_path = self.plugins_dir / f"{name}.py"
        if not plugin_path.exists():
            result.errors.append(f"Plugin not found: {name}")
            return result

        module_name = f"eunoia_plugin_{name}"
        try:
            spec = importlib.util.spec_from_file_location(module_name, plugin_path)
            if spec is None or spec.loader is None:
                result.errors.append(f"Cannot create module spec for {plugin_path}")
                return result

            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            result.module = module

            if hasattr(module, "__version__"):
                version = str(getattr(module, "__version__"))
            else:
                version = "0.1.0"
            logger.info("Loaded plugin %s (%s)", name, version)

            register_func = getattr(module, "register", None)
            if callable(register_func):
                register_func(self.registry)
                logger.info("Plugin %s registered components", name)

        except Exception as exc:  # pragma: no cover - defensive
            result.errors.append(f"Failed to load plugin {name}: {exc}")
            logger.exception("Plugin load failed: %s", name)

        return result

    def load_all(self) -> list[LoadResult]:
        """Load every discovered plugin."""
        return [self.load(info.name) for info in self.discover()]
