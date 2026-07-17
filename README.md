# AI Context Builder

> Automatically generate AI-ready context from every software project in your workspace.

## What it does

Point it at a folder full of projects and it will:

1. Discover every software project (Python, JS/TS, Go, Rust, Java, Ruby, PHP, …)
2. Detect languages, frameworks, package managers, CI/CD, databases, containerization
3. Read git history and contributors
4. Find README, architecture docs, API specs, changelogs
5. Parse all dependency manifests
6. Generate 7 structured output files per project
7. Create a master `COMPANY_INDEX.md` across all projects
8. Archive everything into per-project `context.zip` files
9. Emit EPOS governance proposals and run pre-publish validation, integrity audits, canonicalization, and health scoring

## Quick Start

```bash
pip install -e .
prepare-ai-context ~/Documents/Projects
```

Output lands in `./generated/ai-ready/`.

### Eunoia Governance Workflow

```bash
eunoia init ~/Documents/Projects               # create .eunoia workspace
eunoia scan ~/Documents/Projects               # scan and emit proposals
eunoia propose ~/Documents/Projects            # emit KB/DL/REG proposals
eunoia audit ~/Documents/Projects              # broken reference/pointer scan
eunoia canonicalize ~/Documents/Projects       # cross-project duplicate detection
eunoia health ~/Documents/Projects            # governance health score
eunoia review ~/Documents/Projects             # weekly review report
```

## Output per project

| File | Purpose |
| --- | --- |
| `AI_CONTEXT.md` | Primary AI prompt document — paste directly into any LLM |
| `PROJECT_SUMMARY.md` | Human-readable narrative summary |
| `FILE_TREE.md` | Full directory tree |
| `IMPORTANT_FILES.md` | Key files with their contents embedded |
| `DEPENDENCIES.md` | All dependencies in sortable tables |
| `TECH_STACK.md` | Complete technology breakdown |
| `MANIFEST.json` | Machine-readable project descriptor |
| `context.zip` | Archive of all the above |

Plus `COMPANY_INDEX.md` at the root describing all discovered projects.

### Governance Reports (EPOS)

| File | Purpose |
| --- | --- |
| `VALIDATION_REPORT.md` | Pre-publish validation results |
| `audit/REFERENCES.md` | Broken reference / pointer integrity audit |
| `CANONICAL_OBJECTS.md` | Cross-project duplicate detection & canonical objects |
| `GOVERNANCE_HEALTH_SCORE.md` | Workspace governance health score |
| `reviews/WEEKLY_REVIEW-*.md` | Weekly review of pending and ratified records |

## Features

- **Parallel scanning** — configurable worker pool
- **Resume support** — interrupted scans continue where they left off
- **Rich CLI** — coloured output, progress bars, summary table
- **YAML configuration** — fully customisable ignore patterns, output paths, workers
- **Comprehensive detection** — 20+ languages, 40+ frameworks, 15+ package managers
- **Clean Architecture** — domain / application / infrastructure layers
- **Fully typed** — `mypy --strict` clean
- **Tested** — pytest suite with fixtures for Python, Node, and Go projects

## Installation

```bash
pip install -e .           # production
pip install -e ".[dev]"    # development (includes test/lint tools)
```

## Usage

```bash
# Basic
prepare-ai-context ~/Documents/Projects

# Custom output dir and more workers
prepare-ai-context ~/Projects --output ~/Desktop/ai-ready --workers 8

# Dry run (discover only, no files written)
prepare-ai-context ~/Projects --dry-run

# Generate a default config
prepare-ai-context . --generate-config
```

## Architecture

```
src/ai_context_builder/
├── cli.py
├── domain/           entities.py, interfaces.py
├── config/           settings.py
├── infrastructure/   filesystem.py, git_reader.py, archiver.py
└── application/
    ├── scanner.py
    ├── orchestrator.py
    ├── detectors/    language, framework, package_manager, doc, dependency
    └── generators/   one module per output file
```

## Documentation

- [Architecture](docs/architecture/EUNOIA_CANON_SPEC.md)
- [Installation](docs/guides/installation.md)
- [Usage](docs/guides/usage.md)
- [Configuration](docs/guides/configuration.md)
- [Canonical Document Registry](docs/CANONICAL_DOCUMENT_REGISTRY.md)
- [CHANGELOG](CHANGELOG.md)

## Generate AI Package

```bash
# Discover all projects in a directory and emit AI-ready packages
prepare-ai-context ~/Documents/Projects --output ./AI_READY

# Use more workers for large workspaces
prepare-ai-context ~/Documents/Projects --output ./AI_READY --workers 8

# Dry run (discover only, no files written)
prepare-ai-context ~/Documents/Projects --dry-run
```

Output is written to `./AI_READY/<project-name>/` and includes:

- `PROJECT_BRIEF.md`
- `SYSTEM_MAP.md`
- `SOURCE_INDEX.md`
- `DECISIONS.md` (when governance docs are present)
- `MANIFEST.json`

## Example Output

```bash
$ prepare-ai-context ~/Documents/Projects --output ./AI_READY
Discovered 3 projects
Wrote AI_READY/StayOS/SYSTEM_MAP.md
Wrote AI_READY/StayOS/SOURCE_INDEX.md
Wrote AI_READY/StayOS/PROJECT_BRIEF.md
Wrote AI_READY/StayOS/MANIFEST.json
Wrote AI_READY/eunoia-ai-os-platform/SYSTEM_MAP.md
...
Wrote AI_READY/COMPANY_INDEX.md
Done
```

## Requirements

- Python 3.11+
- `git` (for repository metadata extraction)
- A writable output directory

## Limitations

- Code analysis is heuristic-based; deep semantic parsing is not performed.
- Very large repositories are truncated to configured token budgets.
- Secret and credential detection relies on existing ignore patterns; always review generated packages before sharing.
- Container, PyPI, and Homebrew distribution automation are not included in this release.

## Contributing

Contributions are welcome. Please open issues or pull requests with:

1. A clear description of the change.
2. Tests or updated test fixtures.
3. Passing `pytest`, `ruff`, `black`, and `mypy`.

## Roadmap

- Strengthen language-specific model extraction.
- Add plugin registry and community detectors.
- Improve secret-scanning and confidence scoring.
- Distribution packaging (Docker, PyPI).

## License

MIT
