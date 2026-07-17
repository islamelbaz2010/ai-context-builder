"""Orchestrator — discovers projects, runs parallel scans, writes output."""

from __future__ import annotations

import json
import logging
import shutil
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor, as_completed
from datetime import UTC, datetime
from pathlib import Path

from ..config.settings import Settings
from ..domain.entities import (
    GeneratedOutput,
    Project,
    ScanState,
)
from ..domain.identity import PersistentIdentityAllocator
from ..domain.trust import TrustDomain, TrustFilter
from ..infrastructure.archiver import Archiver
from ..infrastructure.core_store import CoreRecordStore
from ..infrastructure.filesystem import FileSystemReader
from ..infrastructure.git_reader import GitReader
from .detectors.doc_detector import DocumentationDetector
from .detectors.language_detector import LanguageDetector
from .generators.claude_project_ready_generator import ClaudeProjectReadyGenerator
from .generators.company_index_generator import CompanyIndexGenerator
from .generators.context_generator import ContextGenerator
from .generators.cross_project_map_generator import CrossProjectMapGenerator
from .generators.decision_history_generator import DecisionHistoryGenerator
from .generators.dependencies_generator import DependenciesGenerator
from .generators.domain_model_generator import DomainModelGenerator
from .generators.evidence_index_generator import EvidenceIndexGenerator
from .generators.file_tree_generator import FileTreeGenerator
from .generators.important_files_generator import ImportantFilesGenerator
from .generators.knowledge_summary_generator import KnowledgeSummaryGenerator
from .generators.manifest_generator import ManifestGenerator
from .generators.summary_generator import SummaryGenerator
from .generators.tech_stack_generator import TechStackGenerator
from .generators.top_knowledge_sources_generator import TopKnowledgeSourcesGenerator
from .scanner import ProjectScanner
from .services.cross_project_relationship_bridge import CrossProjectRelationshipBridge
from .services.evidence_bridge import EvidenceBridge
from .services.registry_service import RegistryService

logger = logging.getLogger(__name__)

_STATE_FILENAME = ".ai_context_state.json"


class Orchestrator:
    """Coordinates the full scan → generate → archive pipeline."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._fs_reader = FileSystemReader(settings.scan)
        self._git_reader = GitReader()
        self._lang_detector = LanguageDetector()
        self._doc_detector = DocumentationDetector()
        self._archiver = Archiver()
        self._trust_filter = TrustFilter(TrustDomain(settings.workspace.trust_domain))

        self._scanner = ProjectScanner(
            settings=settings,
            fs_reader=self._fs_reader,
            git_reader=self._git_reader,
            language_detector=self._lang_detector,
            doc_detector=self._doc_detector,
        )

        # V1 Generators
        self._ctx_gen = ContextGenerator()
        self._summary_gen = SummaryGenerator()
        self._tree_gen = FileTreeGenerator(settings.scan)
        self._important_gen = ImportantFilesGenerator()
        self._deps_gen = DependenciesGenerator()
        self._stack_gen = TechStackGenerator()
        self._manifest_gen = ManifestGenerator()
        self._company_gen = CompanyIndexGenerator()

        # V2 Knowledge Generators
        self._top_knowledge_gen = TopKnowledgeSourcesGenerator()
        self._knowledge_summary_gen = KnowledgeSummaryGenerator()
        self._decision_history_gen = DecisionHistoryGenerator()
        self._domain_model_gen = DomainModelGenerator()
        self._evidence_gen = EvidenceIndexGenerator()
        self._cross_project_gen = CrossProjectMapGenerator()

        # Claude Projects export generator
        self._claude_ready_gen = ClaudeProjectReadyGenerator()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def run(
        self,
        scan_root: Path,
        output_dir: Path,
        on_project_start: Callable[[str], None] | None = None,
        on_project_done: Callable[[str, bool], None] | None = None,
        dry_run: bool = False,
        force: bool = False,
    ) -> list[GeneratedOutput]:
        output_dir.mkdir(parents=True, exist_ok=True)

        # Discover projects
        logger.info("Discovering projects under %s …", scan_root)
        project_paths = self._fs_reader.discover_projects(
            scan_root, self._settings.scan.max_project_depth
        )

        if not project_paths:
            logger.warning("No projects found under %s", scan_root)
            return []

        logger.info("Found %d project(s)", len(project_paths))

        # Resume support
        state = self._load_state(output_dir, str(scan_root))
        state.total_discovered = len(project_paths)

        if not force and self._settings.scan.resume and state.completed_projects:
            completed_set = set(state.completed_projects)
            still_valid: list[Path] = []
            needs_regen: list[Path] = []
            for p in project_paths:
                if str(p) in completed_set and self._is_project_output_valid(p, output_dir):
                    still_valid.append(p)
                else:
                    needs_regen.append(p)
            logger.info(
                "Resume: skipping %d valid project(s), regenerating %d",
                len(still_valid),
                len(needs_regen),
            )
            project_paths = needs_regen

        if dry_run:
            logger.info("Dry run — would scan %d project(s)", len(project_paths))
            return []

        # B-03/B-05: wire RegistryService and EvidenceBridge into the scanner when a workspace exists.
        self._registry_service: RegistryService | None = None
        self._evidence_bridge: EvidenceBridge | None = None
        workspace_root = scan_root / Path(self._settings.workspace.eunoia_root)
        if workspace_root.exists():
            alloc = PersistentIdentityAllocator(workspace_root)
            store = CoreRecordStore(workspace_root)
            self._registry_service = RegistryService(store, alloc)
            self._evidence_bridge = EvidenceBridge(store, alloc, self._settings)
            self._scanner.set_proposal_services(
                registry_svc=self._registry_service,
                evidence_bridge=self._evidence_bridge,
            )

        # Parallel scan
        results: list[GeneratedOutput] = []
        workers = self._settings.scan.parallel_workers

        with ThreadPoolExecutor(max_workers=workers, thread_name_prefix="scanner") as pool:
            future_map: dict[Future[Project], Path] = {
                pool.submit(self._scanner.scan, path): path for path in project_paths
            }

            for future in as_completed(future_map):
                path = future_map[future]
                name = path.name

                if on_project_start:
                    on_project_start(name)

                try:
                    project = future.result()
                    out = self._generate_output(project, output_dir)
                    results.append(out)

                    if out.success:
                        state.completed_projects.append(str(path))
                    else:
                        state.failed_projects.append(str(path))
                    self._save_state(state, output_dir)

                    if on_project_done:
                        on_project_done(name, out.success)

                except Exception as exc:
                    logger.error("Failed processing %s: %s", path, exc, exc_info=True)
                    state.failed_projects.append(str(path))
                    self._save_state(state, output_dir)
                    results.append(
                        GeneratedOutput(
                            project_name=name,
                            output_dir=output_dir / name,
                            success=False,
                            errors=[str(exc)],
                        )
                    )
                    if on_project_done:
                        on_project_done(name, False)

        # Company index
        successful_projects: list[Project] = []
        for future in future_map:
            try:
                successful_projects.append(future.result())
            except Exception as exc:
                path = future_map[future]
                logger.warning("Project scan failed for %s and was recorded: %s", path, exc)

        if self._settings.output.generate_company_index and successful_projects:
            self._write_company_index(successful_projects, scan_root, output_dir)

        # Claude Projects export
        if self._settings.output.generate_claude_project_ready and successful_projects:
            self._write_claude_project_ready(successful_projects, scan_root, output_dir)

        # B-04: emit cross-project relationship proposals (REL-*) when a workspace exists.
        if self._registry_service is not None and successful_projects:
            bridge = CrossProjectRelationshipBridge(self._registry_service, self._settings)
            rel_result = bridge.emit(successful_projects)
            if rel_result.relationship_ids:
                logger.info(
                    "Emitted %d cross-project relationship proposal(s)",
                    len(rel_result.relationship_ids),
                )
            if rel_result.errors:
                for err in rel_result.errors:
                    logger.debug("Relationship proposal error: %s", err)

        return results

    # ------------------------------------------------------------------
    # Output generation
    # ------------------------------------------------------------------

    def _generate_output(self, project: Project, ai_ready_dir: Path) -> GeneratedOutput:
        out_dir = ai_ready_dir / project.name
        archive_dir = self._archive_project_output(project, out_dir, ai_ready_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        out = GeneratedOutput(project_name=project.name, output_dir=out_dir)

        # Apply session trust domain to all records that carry one.  Records
        # without an explicit trust_domain are treated as public by TrustFilter.
        self._apply_trust_filter(project)

        kn = self._settings.knowledge
        manifest_content = self._manifest_gen.generate(project)
        manifest_data = json.loads(manifest_content)
        manifest_data["trust_domain"] = self._settings.workspace.trust_domain
        if archive_dir is not None:
            manifest_data["supersedes"] = str(archive_dir.relative_to(ai_ready_dir))
            manifest_data["superseded_at"] = datetime.now(tz=UTC).isoformat()
        manifest_content = json.dumps(manifest_data, indent=2, ensure_ascii=False, default=str)

        writes = [
            ("AI_CONTEXT.md", self._ctx_gen.generate(project)),
            ("PROJECT_SUMMARY.md", self._summary_gen.generate(project)),
            ("FILE_TREE.md", self._tree_gen.generate(project.root_path)),
            (
                "IMPORTANT_FILES.md",
                self._important_gen.generate(project, self._settings.output.max_content_files),
            ),
            ("DEPENDENCIES.md", self._deps_gen.generate(project)),
            ("TECH_STACK.md", self._stack_gen.generate(project)),
            ("MANIFEST.json", manifest_content),
        ]

        # V2 knowledge outputs (each individually gated by config)
        if kn.enabled:
            if kn.generate_top_knowledge_sources:
                writes.append(
                    ("TOP_KNOWLEDGE_SOURCES.md", self._top_knowledge_gen.generate(project))
                )
            if kn.generate_knowledge_summary:
                writes.append(
                    ("KNOWLEDGE_SUMMARY.md", self._knowledge_summary_gen.generate(project))
                )
            if kn.generate_decision_history:
                writes.append(("DECISION_HISTORY.md", self._decision_history_gen.generate(project)))
            if kn.generate_domain_model:
                writes.append(("DOMAIN_MODEL.md", self._domain_model_gen.generate(project)))
            if kn.generate_evidence_index:
                writes.append(("EVIDENCE_INDEX.md", self._evidence_gen.generate(project)))

        for filename, content in writes:
            try:
                file_path = out_dir / filename
                file_path.write_text(content, encoding="utf-8")
                out.files_generated.append(filename)
                logger.debug("Wrote %s", file_path)
            except Exception as exc:
                logger.error("Failed writing %s for %s: %s", filename, project.name, exc)
                out.errors.append(f"{filename}: {exc}")

        # Create context.zip
        if self._settings.output.generate_zip:
            try:
                zip_path = ai_ready_dir / f"{project.name}_context.zip"
                self._archiver.create_zip(out_dir, zip_path)
                out.zip_path = zip_path
            except Exception as exc:
                logger.error("Failed creating zip for %s: %s", project.name, exc)
                out.errors.append(f"zip: {exc}")

        if project.errors:
            out.errors.extend(project.errors)

        out.success = len(out.errors) == 0
        return out

    def _apply_trust_filter(self, project: Project) -> None:
        """Filter project records to those accessible in the session trust domain."""
        kc = project.knowledge_context
        kc.evidences = self._trust_filter.filter_records(kc.evidences)
        kc.decisions = self._trust_filter.filter_records(kc.decisions)
        kc.domain_concepts = self._trust_filter.filter_records(kc.domain_concepts)
        project.important_files = self._trust_filter.filter_records(project.important_files)

    def _archive_project_output(
        self, project: Project, out_dir: Path, ai_ready_dir: Path
    ) -> Path | None:
        """Archive any existing AI_READY/<project> output before overwriting.

        Returns the archive directory if anything was archived, otherwise None.
        """
        zip_path = ai_ready_dir / f"{project.name}_context.zip"
        has_existing_output = out_dir.exists() and any(out_dir.iterdir())
        has_existing_zip = zip_path.exists()

        if not has_existing_output and not has_existing_zip:
            return None

        archive_dir = self._next_archive_dir(ai_ready_dir, project.name)
        archive_dir.mkdir(parents=True, exist_ok=True)

        if has_existing_output:
            for item in list(out_dir.iterdir()):
                target = archive_dir / item.name
                shutil.move(str(item), str(target))
            out_dir.rmdir()

        if has_existing_zip:
            shutil.move(str(zip_path), str(archive_dir / zip_path.name))

        logger.info("Archived previous output for %s to %s", project.name, archive_dir)
        return archive_dir

    def _next_archive_dir(self, ai_ready_dir: Path, project_name: str) -> Path:
        """Return the next versioned archive directory for a project."""
        archive_root = ai_ready_dir / ".archive" / project_name
        version = 1
        if archive_root.exists():
            existing = [
                p.name for p in archive_root.iterdir() if p.is_dir() and p.name.startswith("v")
            ]
            nums = [int(name[1:]) for name in existing if name[1:].isdigit()]
            if nums:
                version = max(nums) + 1
        return archive_root / f"v{version}"

    def _write_company_index(
        self,
        projects: list[Project],
        scan_root: Path,
        output_dir: Path,
    ) -> None:
        now = datetime.now(tz=UTC)
        try:
            content = self._company_gen.generate(projects, str(scan_root), now)
            index_path = output_dir / "COMPANY_INDEX.md"
            index_path.write_text(content, encoding="utf-8")
            logger.info("Wrote %s", index_path)
        except Exception as exc:
            logger.error("Failed writing COMPANY_INDEX.md: %s", exc)

        # V2: Cross-project map
        if self._settings.knowledge.enabled and self._settings.knowledge.generate_cross_project_map:
            try:
                cross_content = self._cross_project_gen.generate(projects, str(scan_root), now)
                cross_path = output_dir / "CROSS_PROJECT_MAP.md"
                cross_path.write_text(cross_content, encoding="utf-8")
                logger.info("Wrote %s", cross_path)
            except Exception as exc:
                logger.error("Failed writing CROSS_PROJECT_MAP.md: %s", exc)

    def _write_claude_project_ready(
        self,
        projects: list[Project],
        scan_root: Path,
        output_dir: Path,
    ) -> None:
        """Write the CLAUDE_PROJECT_READY export next to AI_READY."""
        claude_dir = output_dir.parent / self._settings.output.claude_project_ready_directory
        try:
            generated = self._claude_ready_gen.generate_all(projects, scan_root, claude_dir)
            for name in generated:
                logger.info("Wrote %s", claude_dir / name)
        except Exception as exc:
            logger.error("Failed writing CLAUDE_PROJECT_READY export: %s", exc)

    # ------------------------------------------------------------------
    # Resume state
    # ------------------------------------------------------------------

    def _state_path(self, output_dir: Path) -> Path:
        return output_dir / _STATE_FILENAME

    def _load_state(self, output_dir: Path, scan_root: str) -> ScanState:
        path = self._state_path(output_dir)
        if self._settings.scan.resume and path.exists():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                # Only resume if same root AND same generator schema version
                saved_version = data.get("schema_version", "")
                if data.get("scan_root") != scan_root:
                    logger.debug("Resume: scan_root changed — starting fresh")
                elif saved_version != self._settings.version:
                    logger.info(
                        "Resume: schema version changed (%s → %s) — starting fresh",
                        saved_version or "legacy",
                        self._settings.version,
                    )
                else:
                    return ScanState(
                        scan_root=data["scan_root"],
                        started_at=data.get("started_at", datetime.now(UTC).isoformat()),
                        completed_projects=data.get("completed_projects", []),
                        failed_projects=data.get("failed_projects", []),
                        total_discovered=data.get("total_discovered", 0),
                        schema_version=saved_version,
                    )
            except Exception as exc:
                logger.debug("Could not load state: %s", exc)

        return ScanState(
            scan_root=scan_root,
            started_at=datetime.now(UTC).isoformat(),
            schema_version=self._settings.version,
        )

    def _save_state(self, state: ScanState, output_dir: Path) -> None:
        try:
            data = {
                "scan_root": state.scan_root,
                "started_at": state.started_at,
                "completed_projects": state.completed_projects,
                "failed_projects": state.failed_projects,
                "total_discovered": state.total_discovered,
                "schema_version": state.schema_version or self._settings.version,
            }
            self._state_path(output_dir).write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception as exc:
            logger.debug("Could not save state: %s", exc)

    def _is_project_output_valid(self, project_path: Path, output_dir: Path) -> bool:
        """Return True only when all expected output files already exist."""
        project_out = output_dir / project_path.name

        # V1 core files always required
        required = [
            "AI_CONTEXT.md",
            "PROJECT_SUMMARY.md",
            "FILE_TREE.md",
            "IMPORTANT_FILES.md",
            "DEPENDENCIES.md",
            "TECH_STACK.md",
            "MANIFEST.json",
        ]

        # V2 knowledge files required when enabled
        kn = self._settings.knowledge
        if kn.enabled:
            if kn.generate_top_knowledge_sources:
                required.append("TOP_KNOWLEDGE_SOURCES.md")
            if kn.generate_knowledge_summary:
                required.append("KNOWLEDGE_SUMMARY.md")
            if kn.generate_decision_history:
                required.append("DECISION_HISTORY.md")
            if kn.generate_domain_model:
                required.append("DOMAIN_MODEL.md")
            if kn.generate_evidence_index:
                required.append("EVIDENCE_INDEX.md")

        for filename in required:
            if not (project_out / filename).exists():
                logger.debug(
                    "Resume: %s missing %s — will regenerate",
                    project_path.name,
                    filename,
                )
                return False
        return True
