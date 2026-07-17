"""Custom exception hierarchy for AI Context Builder."""

from __future__ import annotations


class AIContextBuilderError(Exception):
    """Base exception for all AI Context Builder errors."""

    def __init__(self, message: str, *, context: dict[str, str] | None = None) -> None:
        super().__init__(message)
        self.context = context or {}

    def __str__(self) -> str:
        base_msg = super().__str__()
        if self.context:
            ctx_str = " | ".join(f"{k}={v}" for k, v in self.context.items())
            return f"{base_msg} ({ctx_str})"
        return base_msg


class ConfigError(AIContextBuilderError):
    """Configuration-related errors."""

    pass


class ScanError(AIContextBuilderError):
    """Project scanning errors."""

    pass


class FileSystemError(AIContextBuilderError):
    """File system operation errors."""

    pass


class GitError(AIContextBuilderError):
    """Git repository access errors."""

    pass


class GenerationError(AIContextBuilderError):
    """Output generation errors."""

    pass


class ValidationError(AIContextBuilderError):
    """Data validation errors."""

    pass


class DependencyParseError(AIContextBuilderError):
    """Dependency parsing errors."""

    pass


class KnowledgeExtractionError(AIContextBuilderError):
    """Knowledge extraction errors."""

    pass
