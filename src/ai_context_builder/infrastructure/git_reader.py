"""Git adapter — reads repository metadata via GitPython with subprocess fallback."""

from __future__ import annotations

import logging
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from ..domain.entities import GitInfo
from ..domain.interfaces import IGitReader

logger = logging.getLogger(__name__)


class GitReader(IGitReader):
    """Reads git metadata.  Requires git CLI; GitPython used when available."""

    def read(self, project_path: Path) -> GitInfo:
        git_dir = project_path / ".git"
        if not git_dir.exists():
            return GitInfo(is_git_repo=False)

        try:
            return self._read_with_gitpython(project_path)
        except ImportError:
            pass
        except Exception as exc:
            logger.debug("GitPython failed for %s: %s — falling back to CLI", project_path, exc)

        try:
            return self._read_with_cli(project_path)
        except Exception as exc:
            logger.warning("git CLI failed for %s: %s", project_path, exc)
            return GitInfo(is_git_repo=True)

    # ------------------------------------------------------------------
    # GitPython path (preferred)
    # ------------------------------------------------------------------

    def _read_with_gitpython(self, path: Path) -> GitInfo:
        import git  # type: ignore[import]

        repo = git.Repo(path, search_parent_directories=False)

        branch: Optional[str] = None
        try:
            branch = repo.active_branch.name
        except TypeError:
            # Detached HEAD
            try:
                branch = repo.head.commit.hexsha[:8]
            except Exception:
                pass

        remote_url: Optional[str] = None
        try:
            if repo.remotes:
                remote_url = repo.remotes[0].url
        except Exception:
            pass

        last_hash: Optional[str] = None
        last_msg: Optional[str] = None
        last_date: Optional[datetime] = None
        contributors: list[str] = []
        total_commits = 0

        try:
            commits = list(repo.iter_commits(max_count=200))
            total_commits = len(commits)
            if commits:
                head = commits[0]
                last_hash = head.hexsha[:8]
                last_msg = head.message.strip().splitlines()[0][:120]
                last_date = datetime.fromtimestamp(
                    head.committed_date, tz=timezone.utc
                )
            seen: set[str] = set()
            for c in commits:
                author = c.author.name or c.author.email or "Unknown"
                if author not in seen:
                    seen.add(author)
                    contributors.append(author)
        except Exception as exc:
            logger.debug("Error reading commits for %s: %s", path, exc)

        tags: list[str] = []
        try:
            tags = [str(t.name) for t in repo.tags][-10:]  # latest 10
        except Exception:
            pass

        is_dirty = False
        try:
            is_dirty = repo.is_dirty(untracked_files=True)
        except Exception:
            pass

        return GitInfo(
            is_git_repo=True,
            current_branch=branch,
            remote_url=remote_url,
            last_commit_hash=last_hash,
            last_commit_message=last_msg,
            last_commit_date=last_date,
            total_commits=total_commits,
            contributors=contributors[:20],
            tags=tags,
            is_dirty=is_dirty,
        )

    # ------------------------------------------------------------------
    # subprocess / CLI fallback
    # ------------------------------------------------------------------

    def _run(self, args: list[str], cwd: Path) -> str:
        result = subprocess.run(
            ["git"] + args,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=15,
        )
        return result.stdout.strip()

    def _read_with_cli(self, path: Path) -> GitInfo:
        branch: Optional[str] = None
        try:
            branch = self._run(["rev-parse", "--abbrev-ref", "HEAD"], path) or None
        except Exception:
            pass

        remote_url: Optional[str] = None
        try:
            remote_url = self._run(["remote", "get-url", "origin"], path) or None
        except Exception:
            pass

        last_hash: Optional[str] = None
        last_msg: Optional[str] = None
        last_date: Optional[datetime] = None
        try:
            log_out = self._run(
                ["log", "-1", "--pretty=format:%h||%s||%ci"], path
            )
            if log_out:
                parts = log_out.split("||", 2)
                if len(parts) == 3:
                    last_hash = parts[0]
                    last_msg = parts[1][:120]
                    try:
                        last_date = datetime.fromisoformat(parts[2])
                    except ValueError:
                        pass
        except Exception:
            pass

        total_commits = 0
        try:
            count_str = self._run(["rev-list", "--count", "HEAD"], path)
            total_commits = int(count_str) if count_str.isdigit() else 0
        except Exception:
            pass

        contributors: list[str] = []
        try:
            shortlog = self._run(
                ["shortlog", "-sn", "--no-merges", "-100"], path
            )
            for line in shortlog.splitlines():
                parts = line.strip().split("\t", 1)
                if len(parts) == 2:
                    contributors.append(parts[1].strip())
        except Exception:
            pass

        tags: list[str] = []
        try:
            tag_out = self._run(["tag", "--sort=-creatordate"], path)
            tags = [t for t in tag_out.splitlines() if t][:10]
        except Exception:
            pass

        return GitInfo(
            is_git_repo=True,
            current_branch=branch,
            remote_url=remote_url,
            last_commit_hash=last_hash,
            last_commit_message=last_msg,
            last_commit_date=last_date,
            total_commits=total_commits,
            contributors=contributors[:20],
            tags=tags,
        )
