"""Regression tests for GitReader error propagation (HP-4)."""

from __future__ import annotations

from pathlib import Path

import pytest
from ai_context_builder.exceptions import GitError
from ai_context_builder.infrastructure.git_reader import GitReader


class TestGitReaderErrorPropagation:
    def test_read_returns_not_git_repo_for_missing_dotgit(self, tmp_path: Path) -> None:
        reader = GitReader()
        info = reader.read(tmp_path)
        assert info.is_git_repo is False

    def test_run_raises_git_error_on_non_zero_exit(self, tmp_path: Path) -> None:
        """GitReader._run must surface non-zero git CLI return codes."""
        reader = GitReader()
        with pytest.raises(GitError):
            reader._run(["rev-parse", "--git-dir"], tmp_path)

    def test_run_includes_stderr_in_git_error(self, tmp_path: Path) -> None:
        reader = GitReader()
        with pytest.raises(GitError) as exc_info:
            reader._run(["rev-parse", "--git-dir"], tmp_path)
        assert "fatal" in str(exc_info.value).lower() or "not a git" in str(exc_info.value).lower()
