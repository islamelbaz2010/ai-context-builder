"""Project scanner — reads a single project directory and builds a Project entity."""

from __future__ import annotations

import logging
import re
import time
from pathlib import Path
from typing import TYPE_CHECKING

from ..config.settings import Settings
from ..domain.entities import FileInfo, Project
from ..domain.interfaces import (
    IDocumentationDetector,
    IFileSystemReader,
    IGitReader,
    ILanguageDetector,
)
from ..infrastructure.filesystem import FileSystemReader  # noqa: F401
from .detectors.dependency_parser import DependencyParser
from .detectors.framework_detector import FrameworkDetector
from .detectors.package_manager_detector import PackageManagerDetector
from .generators.package_utils import classify_repo
from .knowledge.extractor import KnowledgeExtractor
from .services.project_proposal_bridge import ProjectProposalBridge

if TYPE_CHECKING:
    from .services.decision_log_service import DecisionLogService
    from .services.evidence_bridge import EvidenceBridge
    from .services.knowledge_base_service import KnowledgeBaseService
    from .services.registry_service import RegistryService

logger = logging.getLogger(__name__)


_REMOTE_URL_RE = re.compile(r"[:/](?P<owner>[^/:]+)/(?P<repo>[^/]+?)(?:\.git)?$")


def _derive_repo_short_name(remote_url: str | None, project_name: str) -> str:
    """Derive a canonical registry short name from git remote URL or project name (EXE-019)."""
    if remote_url:
        m = _REMOTE_URL_RE.search(remote_url)
        if m:
            repo = re.sub(r"[^A-Za-z0-9]", "-", m.group("repo")).upper()
            return repo or project_name.upper()
    return re.sub(r"[^A-Za-z0-9]", "-", project_name).upper()


class ProjectScanner:
    def __init__(
        self,
        settings: Settings,
        fs_reader: IFileSystemReader,
        git_reader: IGitReader,
        language_detector: ILanguageDetector,
        doc_detector: IDocumentationDetector,
        registry_svc: RegistryService | None = None,
        kb_service: KnowledgeBaseService | None = None,
        dl_service: DecisionLogService | None = None,
        evidence_bridge: EvidenceBridge | None = None,
    ) -> None:
        self._settings = settings
        self._fs = fs_reader
        self._git = git_reader
        self._lang = language_detector
        self._doc = doc_detector
        self._fw_detector = FrameworkDetector()
        self._pm_detector = PackageManagerDetector()
        self._dep_parser = DependencyParser()
        self._knowledge_extractor = KnowledgeExtractor()
        self._registry_svc = registry_svc  # EXE-019: optional registry service
        self._kb_service = kb_service  # B-02: optional KB proposal bridge
        self._dl_service = dl_service  # B-02: optional DL proposal bridge
        self._evidence_bridge = evidence_bridge  # B-05: evidence pointer bridge

    def set_proposal_services(
        self,
        kb_service: KnowledgeBaseService | None = None,
        dl_service: DecisionLogService | None = None,
        registry_svc: RegistryService | None = None,
        evidence_bridge: EvidenceBridge | None = None,
    ) -> None:
        """Attach proposal services after construction (B-03/B-05 wiring)."""
        self._kb_service = kb_service
        self._dl_service = dl_service
        self._registry_svc = registry_svc
        self._evidence_bridge = evidence_bridge

    def scan(self, project_path: Path) -> Project:
        start = time.perf_counter()
        project = Project(
            name=project_path.name,
            root_path=project_path,
        )

        try:
            self._collect_files(project)
            self._detect_tech_stack(project)
            self._parse_dependencies(project)
            self._classify_repo(project)
            self._detect_documentation(project)
            self._promote_knowledge_docs_to_important(project)
            self._read_git_info(project)
            self._extract_knowledge(project)
            self._emit_proposals(project)  # B-02: KB/DL proposals + EXE-019 registry
        except Exception as exc:
            logger.error("Scan failed for %s: %s", project_path, exc, exc_info=True)
            project.errors.append(f"Scan error: {exc}")

        project.scan_duration_seconds = time.perf_counter() - start
        return project

    # ------------------------------------------------------------------
    # Phases
    # ------------------------------------------------------------------

    def _collect_files(self, project: Project) -> None:
        cfg = self._settings.output
        all_files: list[FileInfo] = []
        important: list[FileInfo] = []
        total_size = 0

        for file_path in self._fs.walk_project(project.root_path):
            info = self._fs.read_file_info(
                file_path,
                project.root_path,
                max_size_kb=cfg.max_file_size_kb,
            )
            if info is None:
                continue

            all_files.append(info)
            total_size += info.size_bytes

            if self._is_important(info):
                important.append(info)

        project.all_files = all_files
        project.important_files = important
        project.file_count = len(all_files)
        project.total_size_bytes = total_size

        logger.debug(
            "Collected %d files (%d important) from %s",
            len(all_files),
            len(important),
            project.root_path,
        )

    def _detect_tech_stack(self, project: Project) -> None:
        ts = self._lang.detect(project.all_files, project.root_path)
        ts = self._fw_detector.detect(ts, project.all_files, project.root_path)
        ts = self._pm_detector.detect(ts, project.all_files, project.root_path)
        project.tech_stack = ts

    def _parse_dependencies(self, project: Project) -> None:
        project.dependency_sets = self._dep_parser.parse(project.root_path, project.all_files)

    def _classify_repo(self, project: Project) -> None:
        project.repo_type, project.repo_type_evidence = classify_repo(project)

    def _detect_documentation(self, project: Project) -> None:
        project.documentation = self._doc.detect(project.all_files, project.root_path)

    def _read_git_info(self, project: Project) -> None:
        try:
            project.git_info = self._git.read(project.root_path)
        except Exception as exc:
            logger.warning("Git read failed for %s: %s", project.root_path, exc)
            project.errors.append(f"Git read error: {exc}")

    def _extract_knowledge(self, project: Project) -> None:
        try:
            self._knowledge_extractor.extract(project)
        except Exception as exc:
            logger.warning("Knowledge extraction failed for %s: %s", project.root_path, exc)
            project.errors.append(f"Knowledge extraction error: {exc}")

    def _emit_proposals(self, project: Project) -> None:
        """Emit KB/DL proposals and the REG-REPO proposal for a project (B-02 / EXE-019)."""
        remote_url = project.git_info.remote_url if project.git_info else None
        short_name = _derive_repo_short_name(remote_url, project.name)

        if self._kb_service or self._dl_service or self._registry_svc or self._evidence_bridge:
            bridge = ProjectProposalBridge(
                settings=self._settings,
                kb_service=self._kb_service,
                dl_service=self._dl_service,
                registry_service=self._registry_svc,
                evidence_bridge=self._evidence_bridge,
            )
            metadata = {
                "remote_url": remote_url,
                "root_path": str(project.root_path),
                "primary_language": (
                    project.tech_stack.primary_language.value
                    if project.tech_stack.primary_language
                    else None
                ),
            }
            result = bridge.ingest(
                project,
                registry_short_name=short_name,
                registry_metadata=metadata,
            )
            if result.registry_id:
                logger.debug("Registry proposal emitted: %s → %s", project.name, result.registry_id)
            elif result.errors:
                for err in result.errors:
                    logger.debug("Proposal failed for %s: %s", project.name, err)

        if project.registry_id is None:
            # Derive a deterministic identity string without writing a proposal
            project.registry_id = f"REG-REPO-{short_name}"

    def _promote_knowledge_docs_to_important(self, project: Project) -> None:
        """Make high-value knowledge docs available as important files for embedding."""
        knowledge = project.documentation.knowledge_docs
        if not knowledge or not project.all_files:
            return

        max_files = self._settings.output.max_content_files
        info_by_path = {info.path: info for info in project.all_files if not info.is_binary}
        existing_paths = {info.path for info in project.important_files}

        for kdoc in knowledge[:max_files]:
            info = info_by_path.get(kdoc.path)
            if info is not None and info.path not in existing_paths:
                project.important_files.append(info)
                existing_paths.add(info.path)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _is_important(self, info: FileInfo) -> bool:
        from .generators.important_files_generator import IMPORTANT_FILENAMES as GEN_NAMES

        if info.path.name in GEN_NAMES:
            return True
        # Config files matching patterns
        rel = str(info.relative_path)
        important_patterns = (
            ".github/workflows/",
            "Dockerfile",
            ".env.example",
            ".env.template",
            "docker-compose",
            "Makefile",
        )
        return any(pat in rel for pat in important_patterns)
