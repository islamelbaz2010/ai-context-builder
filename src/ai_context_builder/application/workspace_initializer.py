"""EPOS workspace initializer (EXE-016).

``WorkspaceInitializer`` creates the canonical directory structure under
``{project_root}/{eunoia_root}`` so that ``CoreRecordStore`` has a valid
filesystem home.

Directory layout created::

    {eunoia_root}/
      proposals/
        knowledge/
        decisions/
        registry/
      sessions/
      contexts/
      knowledge/
      decisions/
      registry/
      agents/
      references/
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from ..config.settings import Settings
from ..infrastructure.core_store import CoreRecordStore

logger = logging.getLogger(__name__)

_DIRECTORIES: list[str] = [
    "proposals/knowledge",
    "proposals/decisions",
    "proposals/registry",
    "sessions",
    "contexts",
    "knowledge",
    "decisions",
    "registry",
    "agents",
    "references",
]


@dataclass
class InitResult:
    workspace_root: Path
    directories_created: list[Path]
    already_existed: bool
    config_path: Optional[Path]


class WorkspaceInitializer:
    """Creates the EPOS workspace directory structure."""

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or Settings()

    def init(
        self,
        project_root: Path,
        eunoia_root: Optional[str] = None,
        write_config: bool = True,
    ) -> InitResult:
        """Initialise the workspace under *project_root*.

        If *eunoia_root* is not given, the value from ``settings.workspace.eunoia_root``
        is used (default: ``.eunoia``).

        When *write_config* is True and no ``eunoia-config.yaml`` exists yet,
        a default one is written to *project_root*.
        """
        root_name = eunoia_root or self._settings.workspace.eunoia_root
        workspace = project_root / root_name
        already_existed = workspace.exists()
        created: list[Path] = []

        for rel in _DIRECTORIES:
            d = workspace / rel
            if not d.exists():
                d.mkdir(parents=True, exist_ok=True)
                created.append(d)
                logger.debug("Created workspace directory: %s", d)

        config_path: Optional[Path] = None
        if write_config:
            config_path = project_root / "eunoia-config.yaml"
            if not config_path.exists():
                config_path.write_text(self._settings.to_yaml(), encoding="utf-8")
                logger.info("Written default config: %s", config_path)
            else:
                config_path = None  # already existed; not written

        if already_existed and not created:
            logger.info("Workspace already initialised at %s", workspace)
        else:
            logger.info(
                "Workspace initialised at %s (%d directories created)",
                workspace,
                len(created),
            )

        return InitResult(
            workspace_root=workspace,
            directories_created=created,
            already_existed=already_existed,
            config_path=config_path,
        )

    def get_store(self, project_root: Path, eunoia_root: Optional[str] = None) -> CoreRecordStore:
        """Return a ``CoreRecordStore`` rooted at the workspace."""
        root_name = eunoia_root or self._settings.workspace.eunoia_root
        return CoreRecordStore(project_root / root_name)
