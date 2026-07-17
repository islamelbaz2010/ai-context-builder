"""CLI entry point — `prepare-ai-context <root_path>`."""

from __future__ import annotations

import logging
import signal
import sys
import time
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TaskID,
    TextColumn,
    TimeElapsedColumn,
)
from rich.table import Table

from . import __version__
from .application.orchestrator import Orchestrator
from .application.plugin_loader import PluginLoader
from .application.services.canonical_service import CanonicalObjectService
from .application.services.confirmation_service import ConfirmationService
from .application.services.context_bundle_service import ContextBundleService
from .application.services.governance_health_service import GovernanceHealthScoreService
from .application.services.notification_service import NotificationService
from .application.services.prepublish_pipeline import PrepublishPipeline
from .application.services.reference_integrity_service import ReferenceIntegrityService
from .application.services.review_service import ReviewService
from .application.workspace_initializer import WorkspaceInitializer
from .config.settings import Settings
from .domain.entities import GeneratedOutput

console = Console(stderr=True)
logger = logging.getLogger(__name__)

# Banner
_BANNER = f"""[bold cyan]
  ╔══════════════════════════════════════════╗
  ║      AI Context Builder v{__version__}      ║
  ║  Generate AI-ready context + knowledge   ║
  ╚══════════════════════════════════════════╝
[/bold cyan]"""


@click.command(name="prepare-ai-context")
@click.argument(
    "root_path",
    type=click.Path(exists=True, file_okay=False, resolve_path=True, path_type=Path),
    required=False,
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Path to YAML config file (default: ./ai_context_config.yaml).",
    envvar="AI_CONTEXT_CONFIG",
)
@click.option(
    "--output",
    "-o",
    "output_dir",
    type=click.Path(path_type=Path),
    default=None,
    help="Output directory (overrides config).",
)
@click.option(
    "--workers",
    "-w",
    type=click.IntRange(min=1, max=32),
    default=None,
    help="Number of parallel workers (overrides config).",
)
@click.option(
    "--resume/--no-resume",
    default=None,
    help="Resume a previous scan (default: true).",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    default=False,
    help="Enable verbose / debug logging.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Discover projects but do not generate any output.",
)
@click.option(
    "--force",
    is_flag=True,
    default=False,
    help="Ignore the resume cache and regenerate all projects.",
)
@click.option(
    "--generate-config",
    is_flag=True,
    default=False,
    help="Write a default ai_context_config.yaml and exit.",
)
@click.version_option(version=__version__, prog_name="prepare-ai-context")
def main(
    root_path: Path | None,
    config_path: Path | None,
    output_dir: Path | None,
    workers: int | None,
    resume: bool | None,
    verbose: bool,
    dry_run: bool,
    force: bool,
    generate_config: bool,
) -> None:
    """Generate AI-ready context files for every project under ROOT_PATH.

    \b
    Examples:
        prepare-ai-context ~/Documents/Projects
        prepare-ai-context ~/Projects --output ~/AI_READY --workers 8
        prepare-ai-context ~/Projects --config custom.yaml --no-resume
        prepare-ai-context . --dry-run
        prepare-ai-context ~/Projects --force
    """
    console.print(_BANNER)

    # ------------------------------------------------------------------ #
    # Generate-config shortcut                                             #
    # ------------------------------------------------------------------ #
    if generate_config:
        target = Path("ai_context_config.yaml")
        settings = Settings()
        target.write_text(settings.to_yaml(), encoding="utf-8")
        console.print(f"[green]✓[/green] Default config written to [bold]{target}[/bold]")
        sys.exit(0)

    if root_path is None:
        console.print("[red]Error: Missing argument 'ROOT_PATH'.[/red]")
        sys.exit(2)

    # ------------------------------------------------------------------ #
    # Load settings                                                        #
    # ------------------------------------------------------------------ #
    resolved_config = config_path or _find_config(root_path)
    settings = Settings.load(resolved_config)

    # CLI overrides
    if output_dir is not None:
        settings.output.directory = str(output_dir)
    if workers is not None:
        settings.scan.parallel_workers = workers
    if resume is not None:
        settings.scan.resume = resume
    if verbose:
        settings.logging.level = "DEBUG"

    settings.configure_logging()
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    final_output_dir = Path(settings.output.directory).expanduser().resolve()

    # ------------------------------------------------------------------ #
    # Display configuration                                                #
    # ------------------------------------------------------------------ #
    cfg_table = Table(title="Configuration", show_header=True, header_style="bold cyan")
    cfg_table.add_column("Setting", style="dim")
    cfg_table.add_column("Value")
    cfg_table.add_row("Scan root", str(root_path))
    cfg_table.add_row("Output directory", str(final_output_dir))
    cfg_table.add_row("Parallel workers", str(settings.scan.parallel_workers))
    cfg_table.add_row("Resume", "✗ (--force)" if force else ("✓" if settings.scan.resume else "✗"))
    cfg_table.add_row("Generate ZIP", "✓" if settings.output.generate_zip else "✗")
    cfg_table.add_row("Config file", str(resolved_config) if resolved_config else "defaults")
    if dry_run:
        cfg_table.add_row("[yellow]Mode[/yellow]", "[yellow]DRY RUN[/yellow]")
    console.print(cfg_table)
    console.print()

    # ------------------------------------------------------------------ #
    # Signal handling                                                      #
    # ------------------------------------------------------------------ #
    _install_signal_handlers()

    # ------------------------------------------------------------------ #
    # Session record — log effective config when workspace is present     #
    # EXE-018: opens a PROPOSED session record before the scan and       #
    # closes it on completion; silently skipped if workspace not init'd. #
    # ------------------------------------------------------------------ #
    _session_svc = None
    _session_id = None
    _workspace_for_session = root_path / settings.workspace.eunoia_root
    if _workspace_for_session.exists():
        try:
            from .application.services.session_record_service import SessionRecordService
            from .domain.identity import PersistentIdentityAllocator
            from .infrastructure.core_store import CoreRecordStore as _CoreStore

            _alloc = PersistentIdentityAllocator(_workspace_for_session)
            _store = _CoreStore(_workspace_for_session)
            _session_svc = SessionRecordService(_store, _alloc)
            _session_rec, _, _ = _session_svc.open_session(
                trust_domain=settings.workspace.trust_domain,
                metadata={
                    "scan_root": str(root_path),
                    "output_dir": str(final_output_dir),
                    "workers": settings.scan.parallel_workers,
                    "resume": settings.scan.resume,
                    "dry_run": dry_run,
                    "config_file": str(resolved_config) if resolved_config else None,
                    "authority_tier": settings.workspace.authority_tier,
                },
            )
            _session_id = _session_rec.id
            logger.debug("EPOS session opened: %s", _session_id)
        except Exception as _exc:
            logger.debug("Session logging skipped: %s", _exc)

    # ------------------------------------------------------------------ #
    # Run                                                                  #
    # ------------------------------------------------------------------ #
    orchestrator = Orchestrator(settings)
    start_time = time.perf_counter()

    completed_count = 0
    failed_count = 0

    progress = Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
        transient=False,
    )

    overall_task: TaskID | None = None

    def on_project_start(name: str) -> None:
        progress.log(f"[cyan]→[/cyan] Scanning [bold]{name}[/bold] …")

    def on_project_done(name: str, success: bool) -> None:
        nonlocal completed_count, failed_count
        if success:
            completed_count += 1
            progress.log(f"[green]✓[/green] [bold]{name}[/bold]")
        else:
            failed_count += 1
            progress.log(f"[red]✗[/red] [bold]{name}[/bold] (errors)")
        if overall_task is not None:
            progress.advance(overall_task)

    with progress:
        # We don't know total yet — discover first
        discovery_task = progress.add_task("[cyan]Discovering projects …", total=None)

        try:
            results = orchestrator.run(
                scan_root=root_path,
                output_dir=final_output_dir,
                on_project_start=on_project_start,
                on_project_done=on_project_done,
                dry_run=dry_run,
                force=force,
            )
        except KeyboardInterrupt:
            console.print("\n[yellow]⚠ Interrupted by user. Partial results saved.[/yellow]")
            sys.exit(130)
        except Exception as exc:
            console.print(f"\n[red]✗ Fatal error: {exc}[/red]")
            logger.exception("Fatal error during scan")
            sys.exit(1)

        progress.remove_task(discovery_task)

    # Pre-publish validation (B-09)
    if failed_count == 0 and not dry_run and _workspace_for_session.exists():
        if not _run_prepublish_validation(
            _workspace_for_session,
            final_output_dir,
            settings,
            project_root=root_path,
        ):
            if _session_svc is not None and _session_id is not None:
                try:
                    _session_svc.close_session(_session_id)
                except Exception as _exc:
                    logger.debug("Session close skipped: %s", _exc)
            sys.exit(1)

    # Close EPOS session (EXE-018)
    if _session_svc is not None and _session_id is not None:
        try:
            _session_svc.close_session(_session_id)
            logger.debug("EPOS session closed: %s", _session_id)
        except Exception as _exc:
            logger.debug("Session close skipped: %s", _exc)

    # ------------------------------------------------------------------ #
    # Summary                                                              #
    # ------------------------------------------------------------------ #
    elapsed = time.perf_counter() - start_time
    _print_summary(results, final_output_dir, elapsed, dry_run)

    if failed_count > 0:
        sys.exit(1)


def _find_config(root_path: Path) -> Path | None:
    """Auto-discover config file next to the scan root or in cwd.

    eunoia-config.yaml is checked before the legacy ai_context_config.yaml.
    """
    candidates = [
        root_path / "eunoia-config.yaml",
        root_path / "eunoia-config.yml",
        Path.cwd() / "eunoia-config.yaml",
        Path.cwd() / "eunoia-config.yml",
        root_path / "ai_context_config.yaml",
        root_path / "ai_context_config.yml",
        Path.cwd() / "ai_context_config.yaml",
        Path.cwd() / "ai_context_config.yml",
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


def _run_prepublish_validation(
    workspace_root: Path,
    output_dir: Path,
    settings: Settings,
    project_root: Path | None = None,
) -> bool:
    """Run pre-publish validation, write the report, and emit events.

    Returns ``True`` when validation passes.  When it fails, the report is
    printed and this function returns ``False``; the caller should exit
    with a non-zero code to block publication.
    """
    if not workspace_root.exists():
        return True

    from .domain.events import EventLogger
    from .domain.identity import PersistentIdentityAllocator
    from .infrastructure.core_store import CoreRecordStore as _CoreStore

    alloc = PersistentIdentityAllocator(workspace_root)
    store = _CoreStore(workspace_root)
    event_logger = EventLogger(
        log_path=workspace_root / "events" / "events.log",
        allocator=alloc,
    )
    pipeline = PrepublishPipeline(
        store,
        event_logger=event_logger,
        session_domain=settings.workspace.trust_domain,
        project_root=project_root,
    )
    report_path, summary = pipeline.validate(output_dir)

    if summary.valid:
        console.print(f"[green]✓[/green] Pre-publish validation passed: {report_path}")
        return True

    console.print(f"[red]✗ Pre-publish validation failed:[/red] {report_path}")
    console.print(f"  [dim]Errors:[/dim] {len(summary.errors)}")
    console.print(f"  [dim]Warnings:[/dim] {len(summary.warnings)}")
    if summary.errors:
        for err in summary.errors[:10]:
            console.print(f"  [red]•[/red] {err}")
        if len(summary.errors) > 10:
            console.print(f"  … and {len(summary.errors) - 10} more")
    return False


def _print_summary(
    results: list[GeneratedOutput],
    output_dir: Path,
    elapsed: float,
    dry_run: bool,
) -> None:
    console.print()

    if dry_run:
        console.print(
            Panel(
                "[yellow]Dry run complete — no files were written.[/yellow]",
                title="Result",
                border_style="yellow",
            )
        )
        return

    succeeded = [r for r in results if r.success]
    failed = [r for r in results if not r.success]

    summary_table = Table(show_header=False, box=None, padding=(0, 1))
    summary_table.add_column("", style="bold")
    summary_table.add_column("")

    summary_table.add_row("Projects scanned", str(len(results)))
    summary_table.add_row("[green]Succeeded[/green]", str(len(succeeded)))
    if failed:
        summary_table.add_row("[red]Failed[/red]", str(len(failed)))
    summary_table.add_row("Output directory", str(output_dir))
    summary_table.add_row("Time elapsed", f"{elapsed:.1f}s")

    zips = [r for r in succeeded if r.zip_path]
    if zips:
        summary_table.add_row("ZIP archives", str(len(zips)))

    console.print(
        Panel(
            summary_table,
            title=(
                "[bold green]✓ Scan Complete[/bold green]"
                if not failed
                else "[bold yellow]⚠ Scan Complete (with errors)[/bold yellow]"
            ),
            border_style="green" if not failed else "yellow",
        )
    )

    # Files generated per project
    if succeeded:
        console.print()
        console.print("[bold]Output files per project:[/bold]")
        for r in succeeded[:10]:  # cap display to 10
            files_str = ", ".join(r.files_generated)
            zip_str = f"  + {r.zip_path.name}" if r.zip_path else ""
            console.print(f"  [cyan]{r.project_name}[/cyan]  →  {files_str}{zip_str}")
        if len(succeeded) > 10:
            console.print(f"  … and {len(succeeded) - 10} more")

    # Failed projects
    if failed:
        console.print()
        console.print("[bold red]Failed projects:[/bold red]")
        for r in failed:
            for err in r.errors:
                console.print(f"  [red]✗[/red] {r.project_name}: {err}")

    console.print()
    portfolio_brief = output_dir / "PORTFOLIO_BRIEF.md"
    if portfolio_brief.exists():
        console.print(f"[bold]Portfolio brief:[/bold] {portfolio_brief}")
    console.print(f"[bold]AI_READY folder:[/bold] {output_dir}")


def _install_signal_handlers() -> None:
    def _graceful_exit(signum: int, frame: object) -> None:
        console.print("\n[yellow]⚠ Signal received — shutting down gracefully …[/yellow]")
        sys.exit(130)

    signal.signal(signal.SIGINT, _graceful_exit)
    signal.signal(signal.SIGTERM, _graceful_exit)


# ---------------------------------------------------------------------------
# eunoia CLI group (EXE-016)
# ---------------------------------------------------------------------------


@click.group(name="eunoia")
@click.version_option(version=__version__, prog_name="eunoia")
def eunoia_group() -> None:
    """Eunoia workspace management commands."""


@eunoia_group.command(name="init")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--eunoia-root",
    default=None,
    help="Workspace subdirectory name (default: .eunoia).",
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Settings file to load.",
    envvar="AI_CONTEXT_CONFIG",
)
@click.option(
    "--no-config",
    is_flag=True,
    default=False,
    help="Skip writing eunoia-config.yaml.",
)
def eunoia_init(
    project_root: Path,
    eunoia_root: str | None,
    config_path: Path | None,
    no_config: bool,
) -> None:
    """Initialise an EPOS workspace under PROJECT_ROOT.

    \b
    Examples:
        eunoia init
        eunoia init ~/Projects/my-app
        eunoia init . --eunoia-root .epos
    """
    resolved_config = config_path or _find_config(project_root)
    settings = Settings.load(resolved_config)

    initializer = WorkspaceInitializer(settings)
    result = initializer.init(
        project_root=project_root,
        eunoia_root=eunoia_root,
        write_config=not no_config,
    )

    console.print(f"[bold cyan]Workspace:[/bold cyan] {result.workspace_root}")
    if result.directories_created:
        for d in result.directories_created:
            console.print(f"  [green]+[/green] {d.relative_to(project_root)}")
    else:
        console.print("  [dim]Already initialised — nothing created.[/dim]")

    if result.config_path:
        console.print(f"[bold cyan]Config:[/bold cyan]   {result.config_path}")

    console.print("[green]✓[/green] Done.")


@eunoia_group.command(name="context")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--session",
    "-s",
    required=True,
    help="Session ID to bind the context bundle to.",
)
@click.option(
    "--task",
    "-t",
    default="",
    help="Task description to scope the bundle.",
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Settings file to load.",
    envvar="AI_CONTEXT_CONFIG",
)
@click.option(
    "--eunoia-root",
    default=None,
    help="Workspace subdirectory name (default: .eunoia).",
)
def eunoia_context(
    project_root: Path,
    session: str,
    task: str,
    config_path: Path | None,
    eunoia_root: str | None,
) -> None:
    """Generate a bounded context bundle (CTX-*) for a session.

    \b
    Examples:
        eunoia context --session SES-2026-07-16-001
        eunoia context ~/Projects --session SES-2026-07-16-001 --task "refactor auth"
    """
    resolved_config = config_path or _find_config(project_root)
    settings = Settings.load(resolved_config)

    workspace_root = project_root / (eunoia_root or settings.workspace.eunoia_root)
    if not workspace_root.exists():
        console.print(
            f"[red]Error: workspace not found at {workspace_root}. Run `eunoia init` first.[/red]"
        )
        sys.exit(2)

    from .domain.identity import PersistentIdentityAllocator
    from .infrastructure.core_store import CoreRecordStore as _CoreStore

    alloc = PersistentIdentityAllocator(workspace_root)
    store = _CoreStore(workspace_root)
    bundle_svc = ContextBundleService(store, alloc, settings)

    try:
        bundle, md_path, json_path = bundle_svc.create_bundle(
            session_id=session,
            task_description=task,
        )
    except FileNotFoundError as exc:
        console.print(f"[red]Error: {exc}[/red]")
        sys.exit(2)
    except ValueError as exc:
        console.print(f"[red]Error: {exc}[/red]")
        sys.exit(1)

    console.print(f"[bold cyan]Context bundle:[/bold cyan] {bundle.id}")
    console.print(f"  [green]Markdown:[/green] {md_path}")
    console.print(f"  [green]JSON:[/green]     {json_path}")
    console.print(
        f"  [dim]Records:[/dim] {len(bundle.knowledge_entry_ids)} KB, "
        f"{len(bundle.decision_ids)} DL, "
        f"{len(bundle.registry_entity_ids)} REG, "
        f"{len(bundle.relationship_ids)} REL, "
        f"{len(bundle.pointer_ids)} PTR, "
        f"{len(bundle.files)} files"
    )
    console.print("[green]✓[/green] Done.")


@eunoia_group.command(name="confirm")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--id",
    "record_id",
    required=True,
    help="EPOS ID of the proposal to confirm.",
)
@click.option(
    "--confirmed-by",
    default="human",
    help="Principal who is ratifying the record.",
)
@click.option(
    "--session",
    "session_id",
    default=None,
    help="Optional session ID to log with the confirmation event.",
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Settings file to load.",
    envvar="AI_CONTEXT_CONFIG",
)
@click.option(
    "--eunoia-root",
    default=None,
    help="Workspace subdirectory name (default: .eunoia).",
)
def eunoia_confirm(
    project_root: Path,
    record_id: str,
    confirmed_by: str,
    session_id: str | None,
    config_path: Path | None,
    eunoia_root: str | None,
) -> None:
    """Ratify a proposal, creating an immutable RATIFIED record.

    \b
    Examples:
        eunoia confirm --id KB-2026-07-16-001
        eunoia confirm . --id DL-2026-07-16-0001 --confirmed-by "Ada Lovelace"
    """
    resolved_config = config_path or _find_config(project_root)
    settings = Settings.load(resolved_config)

    workspace_root = project_root / (eunoia_root or settings.workspace.eunoia_root)
    if not workspace_root.exists():
        console.print(
            f"[red]Error: workspace not found at {workspace_root}. Run `eunoia init` first.[/red]"
        )
        sys.exit(2)

    from .domain.events import EventLogger
    from .domain.identity import PersistentIdentityAllocator
    from .infrastructure.core_store import CoreRecordStore as _CoreStore

    alloc = PersistentIdentityAllocator(workspace_root)
    store = _CoreStore(workspace_root)
    event_logger = EventLogger(
        log_path=workspace_root / "events" / "events.log",
        allocator=alloc,
    )
    notification_svc = NotificationService(event_logger)
    confirmation_svc = ConfirmationService(store, notification_svc)

    try:
        ratified_path = confirmation_svc.confirm(
            record_id=record_id,
            confirmed_by=confirmed_by,
            session_id=session_id,
        )
    except (FileNotFoundError, ValueError, PermissionError) as exc:
        console.print(f"[red]Error: {exc}[/red]")
        sys.exit(1)

    console.print(f"[bold cyan]Ratified:[/bold cyan] {record_id}")
    console.print(f"  [green]Record:[/green] {ratified_path}")
    console.print("[green]✓[/green] Done.")


@eunoia_group.command(name="reject")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--id",
    "record_id",
    required=True,
    help="EPOS ID of the proposal to reject.",
)
@click.option(
    "--reason",
    required=True,
    help="Reason for rejection.",
)
@click.option(
    "--rejected-by",
    default="human",
    help="Principal who is rejecting the record.",
)
@click.option(
    "--session",
    "session_id",
    default=None,
    help="Optional session ID to log with the rejection event.",
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Settings file to load.",
    envvar="AI_CONTEXT_CONFIG",
)
@click.option(
    "--eunoia-root",
    default=None,
    help="Workspace subdirectory name (default: .eunoia).",
)
def eunoia_reject(
    project_root: Path,
    record_id: str,
    reason: str,
    rejected_by: str,
    session_id: str | None,
    config_path: Path | None,
    eunoia_root: str | None,
) -> None:
    """Reject a proposal and record the reason.

    \b
    Examples:
        eunoia reject --id KB-2026-07-16-001 --reason "Out of scope"
        eunoia reject . --id DL-2026-07-16-0001 --reason "Needs more data"
    """
    resolved_config = config_path or _find_config(project_root)
    settings = Settings.load(resolved_config)

    workspace_root = project_root / (eunoia_root or settings.workspace.eunoia_root)
    if not workspace_root.exists():
        console.print(
            f"[red]Error: workspace not found at {workspace_root}. Run `eunoia init` first.[/red]"
        )
        sys.exit(2)

    from .domain.events import EventLogger
    from .domain.identity import PersistentIdentityAllocator
    from .infrastructure.core_store import CoreRecordStore as _CoreStore

    alloc = PersistentIdentityAllocator(workspace_root)
    store = _CoreStore(workspace_root)
    event_logger = EventLogger(
        log_path=workspace_root / "events" / "events.log",
        allocator=alloc,
    )
    notification_svc = NotificationService(event_logger)
    confirmation_svc = ConfirmationService(store, notification_svc)

    try:
        proposal_path = confirmation_svc.reject(
            record_id=record_id,
            reason=reason,
            rejected_by=rejected_by,
            session_id=session_id,
        )
    except (FileNotFoundError, ValueError) as exc:
        console.print(f"[red]Error: {exc}[/red]")
        sys.exit(1)

    console.print(f"[bold cyan]Rejected:[/bold cyan] {record_id}")
    console.print(f"  [yellow]Proposal:[/yellow] {proposal_path}")
    console.print("[green]✓[/green] Done.")


@eunoia_group.command(name="propose")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--from",
    "from_path",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=None,
    help="Path to scan for projects (defaults to PROJECT_ROOT).",
)
@click.option(
    "--output",
    "-o",
    "output_dir",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=None,
    help="Output directory (overrides config).",
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Settings file to load.",
    envvar="AI_CONTEXT_CONFIG",
)
@click.option(
    "--workers",
    "-w",
    type=click.IntRange(min=1, max=32),
    default=None,
    help="Parallel workers (overrides config).",
)
@click.option(
    "--force",
    is_flag=True,
    default=False,
    help="Ignore resume cache and regenerate all projects.",
)
@click.option(
    "--verbose",
    "-v",
    is_flag=True,
    default=False,
    help="Enable verbose logging.",
)
def eunoia_propose(
    project_root: Path,
    from_path: Path | None,
    output_dir: Path | None,
    config_path: Path | None,
    workers: int | None,
    force: bool,
    verbose: bool,
) -> None:
    """Scan projects and emit KB/DL/REG proposals.

    \b
    Examples:
        eunoia propose
        eunoia propose /path/to/projects --output /path/to/ai-ready
        eunoia propose --from /path/to/projects
    """
    resolved_config = config_path or _find_config(project_root)
    settings = Settings.load(resolved_config)

    if output_dir is not None:
        settings.output.directory = str(output_dir)
    if workers is not None:
        settings.scan.parallel_workers = workers
    if verbose:
        settings.logging.level = "DEBUG"

    settings.configure_logging()
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    scan_root = from_path or project_root
    final_output_dir = Path(settings.output.directory).expanduser().resolve()

    orchestrator = Orchestrator(settings)
    results = orchestrator.run(
        scan_root=scan_root,
        output_dir=final_output_dir,
        force=force,
    )

    succeeded = [r for r in results if r.success]
    failed = [r for r in results if not r.success]

    for r in succeeded:
        console.print(f"[green]✓[/green] {r.project_name}")
    for r in failed:
        for err in r.errors:
            console.print(f"[red]✗[/red] {r.project_name}: {err}")

    if failed:
        sys.exit(1)

    workspace_root = scan_root / settings.workspace.eunoia_root
    if not _run_prepublish_validation(
        workspace_root,
        final_output_dir,
        settings,
        project_root=scan_root,
    ):
        sys.exit(1)

    console.print("[green]✓[/green] Proposals emitted.")


@eunoia_group.command(name="review")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--eunoia-root",
    default=None,
    help="Workspace subdirectory name (default: .eunoia).",
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Settings file to load.",
    envvar="AI_CONTEXT_CONFIG",
)
def eunoia_review(
    project_root: Path,
    eunoia_root: str | None,
    config_path: Path | None,
) -> None:
    """Generate a weekly review summary and pending-proposal list."""
    resolved_config = config_path or _find_config(project_root)
    settings = Settings.load(resolved_config)

    workspace_root = project_root / (eunoia_root or settings.workspace.eunoia_root)
    if not workspace_root.exists():
        console.print(
            f"[red]Error: workspace not found at {workspace_root}. Run `eunoia init` first.[/red]"
        )
        sys.exit(2)

    from .infrastructure.core_store import CoreRecordStore as _CoreStore

    store = _CoreStore(workspace_root)
    review_svc = ReviewService(store)
    report_path, summary = review_svc.generate_report()

    console.print(f"[bold cyan]Weekly review:[/bold cyan] {report_path}")
    console.print(f"  [dim]Pending proposals:[/dim] {summary.total_proposed}")
    console.print(f"  [dim]Ratified records:[/dim] {summary.total_ratified}")
    console.print(f"  [dim]Rejected proposals:[/dim] {summary.total_rejected}")
    console.print(f"  [dim]Sessions:[/dim] {len(summary.sessions)}")
    console.print(f"  [dim]Context bundles:[/dim] {len(summary.contexts)}")
    console.print("[green]✓[/green] Done.")


@eunoia_group.command(name="audit")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--eunoia-root",
    default=None,
    help="Workspace subdirectory name (default: .eunoia).",
)
@click.option(
    "--project-source",
    default=None,
    help="Root path for resolving file pointers (default: project_root).",
)
@click.option(
    "--repair",
    is_flag=True,
    default=False,
    help="Generate KB-* repair proposals for each broken reference/pointer.",
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Settings file to load.",
    envvar="AI_CONTEXT_CONFIG",
)
def eunoia_audit(
    project_root: Path,
    eunoia_root: str | None,
    project_source: str | None,
    repair: bool,
    config_path: Path | None,
) -> None:
    """Scan for broken references and pointers and write an audit report."""
    resolved_config = config_path or _find_config(project_root)
    settings = Settings.load(resolved_config)

    workspace_root = project_root / (eunoia_root or settings.workspace.eunoia_root)
    if not workspace_root.exists():
        console.print(
            f"[red]Error: workspace not found at {workspace_root}. Run `eunoia init` first.[/red]"
        )
        sys.exit(2)

    from .domain.events import EventLogger
    from .domain.identity import PersistentIdentityAllocator
    from .infrastructure.core_store import CoreRecordStore as _CoreStore

    alloc = PersistentIdentityAllocator(workspace_root)
    store = _CoreStore(workspace_root)
    event_logger = EventLogger(
        log_path=workspace_root / "events" / "events.log",
        allocator=alloc,
    )
    source_root = Path(project_source) if project_source else project_root
    integrity_svc = ReferenceIntegrityService(
        store,
        alloc,
        event_logger=event_logger,
        project_root=source_root,
    )
    report_path, report = integrity_svc.scan(repair=repair)

    console.print(f"[bold cyan]Reference audit:[/bold cyan] {report_path}")
    console.print(f"  [dim]Broken references/pointers:[/dim] {len(report.issues)}")
    console.print(f"  [dim]Repair proposals:[/dim] {len(report.repair_ids)}")
    if report.broken:
        console.print("[red]✗[/red] Broken references/pointers detected.")
        sys.exit(1)
    console.print("[green]✓[/green] No broken references or pointers.")


@eunoia_group.command(name="canonicalize")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--eunoia-root",
    default=None,
    help="Workspace subdirectory name (default: .eunoia).",
)
@click.option(
    "--output",
    "-o",
    "output_dir",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=None,
    help="Output directory for the canonical objects report (overrides config).",
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Settings file to load.",
    envvar="AI_CONTEXT_CONFIG",
)
def eunoia_canonicalize(
    project_root: Path,
    eunoia_root: str | None,
    output_dir: Path | None,
    config_path: Path | None,
) -> None:
    """Detect cross-project duplicate KB records and produce canonical objects."""
    resolved_config = config_path or _find_config(project_root)
    settings = Settings.load(resolved_config)

    workspace_root = project_root / (eunoia_root or settings.workspace.eunoia_root)
    if not workspace_root.exists():
        console.print(
            f"[red]Error: workspace not found at {workspace_root}. Run `eunoia init` first.[/red]"
        )
        sys.exit(2)

    final_output_dir = (
        output_dir
        if output_dir is not None
        else Path(settings.output.directory).expanduser().resolve()
    )

    from .domain.events import EventLogger
    from .domain.identity import PersistentIdentityAllocator
    from .infrastructure.core_store import CoreRecordStore as _CoreStore

    alloc = PersistentIdentityAllocator(workspace_root)
    store = _CoreStore(workspace_root)
    event_logger = EventLogger(
        log_path=workspace_root / "events" / "events.log",
        allocator=alloc,
    )
    canonical_svc = CanonicalObjectService(store, alloc, event_logger=event_logger)
    report_path, groups = canonical_svc.canonicalize(final_output_dir)

    console.print(f"[bold cyan]Canonical objects:[/bold cyan] {report_path}")
    console.print(f"  [dim]Duplicate groups:[/dim] {len(groups)}")
    for group in groups:
        console.print(
            f"  [dim]Canonical {group.canonical_id}[/dim] — {', '.join(group.record_ids)}"
        )
    console.print("[green]✓[/green] Done.")


@eunoia_group.command(name="health")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--eunoia-root",
    default=None,
    help="Workspace subdirectory name (default: .eunoia).",
)
@click.option(
    "--output",
    "-o",
    "output_dir",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=None,
    help="Output directory for the health score report (overrides config).",
)
@click.option(
    "--config",
    "-c",
    "config_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="Settings file to load.",
    envvar="AI_CONTEXT_CONFIG",
)
def eunoia_health(
    project_root: Path,
    eunoia_root: str | None,
    output_dir: Path | None,
    config_path: Path | None,
) -> None:
    """Compute and write the governance health score report."""
    resolved_config = config_path or _find_config(project_root)
    settings = Settings.load(resolved_config)

    workspace_root = project_root / (eunoia_root or settings.workspace.eunoia_root)
    if not workspace_root.exists():
        console.print(
            f"[red]Error: workspace not found at {workspace_root}. Run `eunoia init` first.[/red]"
        )
        sys.exit(2)

    final_output_dir = (
        output_dir
        if output_dir is not None
        else Path(settings.output.directory).expanduser().resolve()
    )

    from .domain.events import EventLogger
    from .domain.identity import PersistentIdentityAllocator
    from .infrastructure.core_store import CoreRecordStore as _CoreStore

    alloc = PersistentIdentityAllocator(workspace_root)
    store = _CoreStore(workspace_root)
    event_logger = EventLogger(
        log_path=workspace_root / "events" / "events.log",
        allocator=alloc,
    )
    health_svc = GovernanceHealthScoreService(store, alloc, event_logger=event_logger)
    report_path, score = health_svc.generate_report(final_output_dir)

    console.print(f"[bold cyan]Governance health score:[/bold cyan] {report_path}")
    console.print(f"  [dim]Overall:[/dim] {score.overall}/100")
    console.print(f"  [dim]Registry completeness:[/dim] {score.registry_completeness}")
    console.print(f"  [dim]Decision coverage:[/dim] {score.decision_coverage}")
    console.print(f"  [dim]Ratification rate:[/dim] {score.ratification_rate}")
    console.print(f"  [dim]Trust/authority coverage:[/dim] {score.trust_authority_coverage}")
    console.print(f"  [dim]Integrity score:[/dim] {score.integrity_score}")
    console.print(f"  [dim]Duplicate score:[/dim] {score.duplicate_score}")
    console.print("[green]✓[/green] Done.")


@eunoia_group.group(name="plugin")
def plugin_group() -> None:
    """Manage custom eunoia plugins."""


@plugin_group.command(name="list")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.option(
    "--plugins-dir",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=None,
    help="Directory containing plugin .py files (default: <project_root>/plugins).",
)
def eunoia_plugin_list(
    project_root: Path,
    plugins_dir: Path | None,
) -> None:
    """List discovered eunoia plugins."""
    plugins_dir = plugins_dir or (project_root / "plugins")
    loader = PluginLoader(plugins_dir)
    plugins = loader.discover()
    if not plugins:
        console.print(f"[dim]No plugins found in {plugins_dir}.[/dim]")
        return

    table = Table(title=f"Plugins — {plugins_dir}")
    table.add_column("Name")
    table.add_column("Version")
    table.add_column("Path")
    for plugin in plugins:
        table.add_row(plugin.name, plugin.version, str(plugin.path))
    console.print(table)


@plugin_group.command(name="load")
@click.argument(
    "project_root",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=".",
)
@click.argument("plugin_name")
@click.option(
    "--plugins-dir",
    type=click.Path(file_okay=False, resolve_path=True, path_type=Path),
    default=None,
    help="Directory containing plugin .py files (default: <project_root>/plugins).",
)
def eunoia_plugin_load(
    project_root: Path,
    plugin_name: str,
    plugins_dir: Path | None,
) -> None:
    """Load a plugin and register its detectors/generators."""
    plugins_dir = plugins_dir or (project_root / "plugins")
    loader = PluginLoader(plugins_dir)
    result = loader.load(plugin_name)

    if result.errors:
        for error in result.errors:
            console.print(f"[red]✗[/red] {error}")
        sys.exit(1)

    console.print(f"[green]✓[/green] Loaded plugin {plugin_name}")
    console.print(f"  [dim]Detectors registered:[/dim] {len(result.registry.detectors)}")
    console.print(f"  [dim]Parsers registered:[/dim] {len(result.registry.parsers)}")
    console.print(f"  [dim]Generators registered:[/dim] {len(result.registry.generators)}")


# EXE-017/018: expose `eunoia scan` as an alias for prepare-ai-context
eunoia_group.add_command(main, name="scan")
