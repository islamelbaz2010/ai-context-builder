"""Settings — loaded from YAML with typed dataclasses and sane defaults."""

from __future__ import annotations

import json
import logging
import sys
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import yaml
from jsonschema import ValidationError as JSONSchemaValidationError
from jsonschema import validate as jsonschema_validate

from ..exceptions import ConfigError


def _is_test_environment() -> bool:
    """Return True when pytest is running the current process."""
    return "pytest" in sys.modules


logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Defaults
# ---------------------------------------------------------------------------

_DEFAULT_IGNORE_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        "node_modules",
        ".next",
        ".nuxt",
        ".svelte-kit",
        "dist",
        "build",
        "out",
        ".output",
        "coverage",
        "vendor",
        "tmp",
        "temp",
        "cache",
        "logs",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        "venv",
        ".venv",
        "env",
        "target",
        ".cargo",
        ".gradle",
        ".idea",
        ".vscode",
        "storybook-static",
        ".turbo",
        ".vercel",
        ".serverless",
        "generated",
    }
)

_SEMI_HIDDEN_ALLOWED: frozenset[str] = frozenset(
    {
        ".github",
        ".gitlab",
        ".circleci",
        ".husky",
    }
)

_DEFAULT_IGNORE_FILE_PATTERNS: list[str] = [
    "*.log",
    "*.zip",
    "*.tar",
    "*.tar.gz",
    "*.tgz",
    "*.bz2",
    "*.xz",
    "*.gz",
    "*.rar",
    "*.sqlite",
    "*.db",
    "*.pyc",
    "*.pyo",
    "*.class",
    "*.o",
    "*.so",
    "*.dylib",
    "*.dll",
    "*.exe",
    "*.min.js",
    "*.min.css",
    ".DS_Store",
    "Thumbs.db",
    ".env",
    ".env.*",
]


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclass
class KnowledgeConfig:
    """V2: Controls knowledge extraction and output generation."""

    enabled: bool = True
    generate_top_knowledge_sources: bool = True
    generate_knowledge_summary: bool = True
    generate_decision_history: bool = True
    generate_domain_model: bool = True
    generate_evidence_index: bool = True
    generate_cross_project_map: bool = True
    max_doc_size_kb: int = 200
    summary_max_chars: int = 3000


@dataclass
class OutputConfig:
    directory: str = "./AI_READY"
    generate_zip: bool = True
    generate_company_index: bool = True
    max_file_size_kb: int = 500
    max_content_files: int = 30
    include_file_contents: bool = True
    # Additional export profiles
    generate_claude_project_ready: bool = True
    claude_project_ready_directory: str = "./CLAUDE_PROJECT_READY"


@dataclass
class ScanConfig:
    parallel_workers: int = 4
    resume: bool = True
    max_project_depth: int = 5
    ignore_dirs: set[str] = field(default_factory=lambda: set(_DEFAULT_IGNORE_DIRS))
    semi_hidden_allowed: set[str] = field(default_factory=lambda: set(_SEMI_HIDDEN_ALLOWED))
    ignore_file_patterns: list[str] = field(
        default_factory=lambda: list(_DEFAULT_IGNORE_FILE_PATTERNS)
    )


@dataclass
class LogConfig:
    level: str = "INFO"
    file: str | None = "./ai_context_builder.log"
    rich_logging: bool = True
    json_logging: bool = False


@dataclass
class WorkspaceConfig:
    """EPOS workspace integration settings (EXE-006)."""

    trust_domain: str = "public"
    eunoia_root: str = ".eunoia"
    authority_tier: str = "operational"


@dataclass
class Settings:
    version: str = "2.2"
    output: OutputConfig = field(default_factory=OutputConfig)
    scan: ScanConfig = field(default_factory=ScanConfig)
    logging: LogConfig = field(default_factory=LogConfig)
    knowledge: KnowledgeConfig = field(default_factory=KnowledgeConfig)
    workspace: WorkspaceConfig = field(default_factory=WorkspaceConfig)

    # ------------------------------------------------------------------
    # Factories
    # ------------------------------------------------------------------

    @classmethod
    def _load_schema(cls) -> dict[str, Any]:
        """Load the JSON schema for configuration validation.

        The schema is co-located with this module so it is packaged in the wheel.
        """
        schema_path = Path(__file__).with_name("config_schema.json")
        if not schema_path.exists():
            raise ConfigError(f"Configuration schema not found: {schema_path}")
        try:
            with schema_path.open(encoding="utf-8") as f:
                return cast(dict[str, Any], json.load(f))
        except Exception as exc:
            raise ConfigError(f"Could not load configuration schema: {exc}") from exc

    @classmethod
    def _validate_config(cls, data: dict[str, Any]) -> None:
        """Validate config against JSON schema and raise ConfigError on failure."""
        schema = cls._load_schema()
        if not schema:
            raise ConfigError("Configuration schema is empty")

        try:
            jsonschema_validate(instance=data, schema=schema)
        except JSONSchemaValidationError as exc:
            path_str = " -> ".join(str(p) for p in exc.path) if exc.path else "root"
            raise ConfigError(
                f"Configuration validation failed at '{path_str}': {exc.message}",
                context={"path": path_str, "value": str(exc.instance) if exc.instance else "N/A"},
            ) from exc

    @classmethod
    def _migrate_config(cls, data: dict[str, Any]) -> dict[str, Any]:
        """Migrate older config versions to the latest defaults in memory.

        Missing sections and options are injected with current defaults so that
        new features are never silently disabled by an old YAML file.
        """
        current_version = "2.2"
        loaded_version = str(data.get("version", "1.0"))

        if loaded_version != current_version:
            logger.warning(
                "Old configuration detected (version %s). Automatically upgrading to latest defaults.",
                loaded_version,
            )

        defaults = cls()._to_dict()

        # Inject missing top-level sections
        for section in ("output", "scan", "logging", "knowledge", "workspace"):
            if section not in data or not isinstance(data[section], dict):
                data[section] = {}

        # Inject missing options within each section using current defaults
        for section in ("output", "scan", "logging", "knowledge", "workspace"):
            for key, value in defaults[section].items():
                data[section].setdefault(key, value)

        data["version"] = current_version
        return data

    @classmethod
    def load(cls, path: Path | None = None) -> Settings:
        """Load settings from *path*, or return defaults when path is None."""
        if path is None:
            return cls()
        if path.name in ("ai_context_config.yaml", "ai_context_config.yml"):
            logger.warning(
                "Legacy config file '%s' detected. "
                "Rename to 'eunoia-config.yaml' to suppress this warning.",
                path.name,
            )
        try:
            with open(path, encoding="utf-8") as fh:
                data: dict[str, Any] = yaml.safe_load(fh) or {}

            # Migrate old configs in memory before validation
            data = cls._migrate_config(data)

            # Validate against schema
            cls._validate_config(data)

            return cls._from_dict(data)
        except FileNotFoundError:
            logger.warning("Config file not found: %s — using defaults", path)
            return cls()
        except yaml.YAMLError as exc:
            raise ConfigError(
                f"Invalid YAML in config file: {exc}", context={"file": str(path)}
            ) from exc
        except ConfigError:
            # Re-raise ConfigError as-is
            raise

    @classmethod
    def _from_dict(cls, data: dict[str, Any]) -> Settings:
        settings = cls()

        if out := data.get("output"):
            settings.output = OutputConfig(
                directory=out.get("directory", "./AI_READY"),
                generate_zip=out.get("generate_zip", True),
                generate_company_index=out.get("generate_company_index", True),
                max_file_size_kb=out.get("max_file_size_kb", 500),
                max_content_files=out.get("max_content_files", 30),
                include_file_contents=out.get("include_file_contents", True),
                generate_claude_project_ready=out.get("generate_claude_project_ready", False),
                claude_project_ready_directory=out.get(
                    "claude_project_ready_directory", "./CLAUDE_PROJECT_READY"
                ),
            )

        if scan := data.get("scan"):
            extra_ignore = set(scan.get("ignore_dirs", []))
            settings.scan = ScanConfig(
                parallel_workers=scan.get("parallel_workers", 4),
                resume=scan.get("resume", True),
                max_project_depth=scan.get("max_project_depth", 5),
                ignore_dirs=set(_DEFAULT_IGNORE_DIRS) | extra_ignore,
                ignore_file_patterns=scan.get(
                    "ignore_file_patterns", list(_DEFAULT_IGNORE_FILE_PATTERNS)
                ),
            )

        if log := data.get("logging"):
            settings.logging = LogConfig(
                level=log.get("level", "INFO"),
                file=log.get("file", "./ai_context_builder.log"),
                rich_logging=log.get("rich_logging", True),
                json_logging=log.get("json_logging", False),
            )

        if kn := data.get("knowledge"):
            settings.knowledge = KnowledgeConfig(
                enabled=kn.get("enabled", True),
                generate_top_knowledge_sources=kn.get("generate_top_knowledge_sources", True),
                generate_knowledge_summary=kn.get("generate_knowledge_summary", True),
                generate_decision_history=kn.get("generate_decision_history", True),
                generate_domain_model=kn.get("generate_domain_model", True),
                generate_evidence_index=kn.get("generate_evidence_index", True),
                generate_cross_project_map=kn.get("generate_cross_project_map", True),
                max_doc_size_kb=kn.get("max_doc_size_kb", 200),
                summary_max_chars=kn.get("summary_max_chars", 3000),
            )

        if ws := data.get("workspace"):
            settings.workspace = WorkspaceConfig(
                trust_domain=ws.get("trust_domain", "public"),
                eunoia_root=ws.get("eunoia_root", ".eunoia"),
                authority_tier=ws.get("authority_tier", "operational"),
            )

        return settings

    # ------------------------------------------------------------------
    # Serialisation
    # ------------------------------------------------------------------

    def to_yaml(self) -> str:
        return yaml.dump(self._to_dict(), default_flow_style=False, sort_keys=False)

    def _to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "output": {
                "directory": self.output.directory,
                "generate_zip": self.output.generate_zip,
                "generate_company_index": self.output.generate_company_index,
                "max_file_size_kb": self.output.max_file_size_kb,
                "max_content_files": self.output.max_content_files,
                "include_file_contents": self.output.include_file_contents,
                "generate_claude_project_ready": self.output.generate_claude_project_ready,
                "claude_project_ready_directory": self.output.claude_project_ready_directory,
            },
            "scan": {
                "parallel_workers": self.scan.parallel_workers,
                "resume": self.scan.resume,
                "max_project_depth": self.scan.max_project_depth,
                "ignore_dirs": sorted(self.scan.ignore_dirs),
                "ignore_file_patterns": self.scan.ignore_file_patterns,
            },
            "logging": {
                "level": self.logging.level,
                "file": self.logging.file,
                "rich_logging": self.logging.rich_logging,
                "json_logging": self.logging.json_logging,
            },
            "knowledge": {
                "enabled": self.knowledge.enabled,
                "generate_top_knowledge_sources": self.knowledge.generate_top_knowledge_sources,
                "generate_knowledge_summary": self.knowledge.generate_knowledge_summary,
                "generate_decision_history": self.knowledge.generate_decision_history,
                "generate_domain_model": self.knowledge.generate_domain_model,
                "generate_evidence_index": self.knowledge.generate_evidence_index,
                "generate_cross_project_map": self.knowledge.generate_cross_project_map,
                "max_doc_size_kb": self.knowledge.max_doc_size_kb,
                "summary_max_chars": self.knowledge.summary_max_chars,
            },
            "workspace": {
                "trust_domain": self.workspace.trust_domain,
                "eunoia_root": self.workspace.eunoia_root,
                "authority_tier": self.workspace.authority_tier,
            },
        }

    # ------------------------------------------------------------------
    # Logging setup helper
    # ------------------------------------------------------------------

    def configure_logging(self) -> None:
        numeric_level = getattr(logging, self.logging.level.upper(), logging.INFO)
        handlers: list[logging.Handler] = []

        if self.logging.file:
            if self.logging.json_logging:
                import json

                class JSONFormatter(logging.Formatter):
                    def format(self, record: logging.LogRecord) -> str:
                        timestamp = datetime.fromtimestamp(record.created, tz=UTC).strftime(
                            "%Y-%m-%dT%H:%M:%S.%fZ"
                        )
                        log_data = {
                            "timestamp": timestamp,
                            "level": record.levelname,
                            "logger": record.name,
                            "message": record.getMessage(),
                            "module": record.module,
                            "function": record.funcName,
                            "line": record.lineno,
                        }
                        if record.exc_info:
                            log_data["exception"] = self.formatException(record.exc_info)
                        return json.dumps(log_data)

                fh = logging.FileHandler(self.logging.file, encoding="utf-8")
                fh.setFormatter(JSONFormatter())
            else:
                fh = logging.FileHandler(self.logging.file, encoding="utf-8")
                fh.setFormatter(
                    logging.Formatter(
                        "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                        datefmt="%Y-%m-%d %H:%M:%S",
                    )
                )
            handlers.append(fh)

        logging.basicConfig(level=numeric_level, handlers=handlers)
