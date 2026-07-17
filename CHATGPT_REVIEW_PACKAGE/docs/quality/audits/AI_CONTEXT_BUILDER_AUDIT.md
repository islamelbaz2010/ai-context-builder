# AI Context Builder Audit

**Date:** 2026-07-16  
**Scope:** `/Users/ahmed/Documents/AI-TOOLS/ai-context-builder` — architecture, pipeline, engines, generators, extraction, outputs, CLI, configuration, extension points, and limitations.  
**Method:** Source-code and configuration document read; no code execution, no modifications.

---

## 1. Overview

AI Context Builder is a Python 3.11+ CLI tool (`prepare-ai-context`) that scans a directory of software projects, detects their technology stack, extracts knowledge from documentation, and emits a structured set of AI-ready context files.

It is split into a "V1" core (project discovery, language/dependency detection, file trees, and per-project summaries) and a "V2" knowledge layer (document classification, knowledge extraction, decision registers, domain models, evidence, and cross-project maps).

---

## 2. Repository Structure

| Path | Role |
|------|------|
| `pyproject.toml` | Package metadata, dependencies, entry point, dev extras |
| `config_schema.json` | JSON Schema for `ai_context_config.yaml` validation |
| `ai_context_config.yaml` | Default user-facing config |
| `src/ai_context_builder/` | Main source tree |
| `src/ai_context_builder/cli.py` | CLI entry point (Click + Rich) |
| `src/ai_context_builder/domain/` | Entities and abstract interfaces |
| `src/ai_context_builder/config/` | `Settings` dataclass, YAML/JSON schema loading |
| `src/ai_context_builder/infrastructure/` | `FileSystemReader`, `GitReader`, `Archiver` |
| `src/ai_context_builder/application/` | `Orchestrator`, `ProjectScanner`, `detectors/`, `generators/`, `knowledge/` |
| `tests/` | pytest fixtures (not read in this audit) |
| `docs/` | `installation.md`, `usage.md`, `configuration.md` |
| `generated/ai-ready/` | Generated output directory (per project + `COMPANY_INDEX.md`) |
| `generated/claude-project-ready/` | Optional Claude Projects export bundle |

---

## 3. Architecture

### 3.1 Clean Architecture / Layering

```text
CLI
  ↓
Orchestrator / ProjectScanner (Application)
  ↓
Detectors, Generators, KnowledgeExtractor (Application)
  ↓
FileSystemReader, GitReader, Archiver (Infrastructure)
  ↓
Entities / Interfaces (Domain)
```

- **Domain** — pure dataclasses and ABCs (`entities.py`, `interfaces.py`). No external dependencies.
- **Config** — `Settings` loads YAML, migrates older versions, validates against `config_schema.json`.
- **Infrastructure** — `FileSystemReader`, `GitReader`, `Archiver`.
- **Application** — detectors, scanners, generators, knowledge extractor.
- **CLI** — Click argument/option parsing, Rich progress UI, summary tables.

### 3.2 Key Entities

| Entity | Purpose |
|--------|---------|
| `Project` | Aggregate root: files, tech stack, dependencies, documentation, git info, knowledge context |
| `FileInfo` | One file with content, size, binary flag, line count |
| `TechStack` | Languages, frameworks, package managers, runtimes, databases, cloud, CI/CD, containerization |
| `DependencySet` / `Dependency` | Parsed manifest dependencies |
| `Documentation` | README, CHANGELOG, architecture docs, API docs, knowledge docs |
| `KnowledgeDocument` | Classified markdown document with category, score, summary, confidence |
| `KnowledgeContext` | Synthesized mission, vision, business, architecture, decisions, risks, priorities, concepts, evidence |
| `DecisionRecord` | Extracted ADR/decision with title, decision, reason, tradeoffs, alternatives, status |
| `DomainConcept` | Extracted concept/term with kind, description, confidence |
| `Evidence` | Statement-level source tracking |
| `GitInfo` | Branch, remote, last commit, contributors, tags, dirty flag |
| `ScanState` | Resume state persisted as `.ai_context_state.json` |
| `GeneratedOutput` | Result of one project run |

---

## 4. Engines / Pipeline

### 4.1 Orchestrator `Orchestrator.run(scan_root, output_dir, …)`

1. Discover projects under `scan_root` (max depth configurable).
2. Load `ScanState`; optionally skip projects whose output is already valid.
3. `ProjectScanner.scan` each project in a `ThreadPoolExecutor`.
4. Generate per-project output files.
5. Write `COMPANY_INDEX.md` (and `CROSS_PROJECT_MAP.md` if knowledge enabled).
6. Optionally write `CLAUDE_PROJECT_READY` bundle.

### 4.2 ProjectScanner `ProjectScanner.scan(project_path)`

1. `_collect_files` — walk project, respect ignore rules, build `FileInfo` list, tag important files.
2. `_detect_tech_stack` — `LanguageDetector`, `FrameworkDetector`, `PackageManagerDetector`.
3. `_parse_dependencies` — `DependencyParser`.
4. `_detect_documentation` — `DocumentationDetector` (finds README/CHANGELOG/architecture/API/knowledge docs).
5. `_promote_knowledge_docs_to_important` — ensures top knowledge docs are embedded in `IMPORTANT_FILES.md` / `AI_CONTEXT.md`.
6. `_read_git_info` — `GitReader`.
7. `_extract_knowledge` — `KnowledgeExtractor`.

### 4.3 FileSystemReader (`infrastructure/filesystem.py`)

- `discover_projects(root, max_depth)` — locates project roots by looking for `.git` or manifest files. Allows the root itself to be a project if it has indicators.
- `walk_project(root)` — yields file paths, skipping ignored directories and patterns.
- `read_file_info(path, root, max_size_kb)` — reads text via `chardet`, returns `FileInfo` or `None` for binary/unreadable files.

Default ignored directories: `.git`, `node_modules`, `.next`, `.nuxt`, `.svelte-kit`, `dist`, `build`, `out`, `coverage`, `vendor`, `venv`, `.venv`, `target`, `.cargo`, `.gradle`, `.idea`, `.vscode`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, etc.

Default ignored file patterns: `*.log`, `*.zip`, archives, `*.pyc`, `*.class`, `*.o`, `*.so`, `*.exe`, `*.min.js`, `.DS_Store`, `.env*`, etc.

### 4.4 GitReader (`infrastructure/git_reader.py`)

- Uses `GitPython` if installed; falls back to `git` CLI subprocess.
- Reads branch, remote URL, last commit hash/message/date, total commits, contributors, tags, dirty flag.
- Limited to 200 commits for contributor/last commit analysis.

### 4.5 Detectors

| Detector | File | What it does |
|----------|------|--------------|
| `LanguageDetector` | `detectors/language_detector.py` | Extension counting + manifest boosts for 21 languages |
| `FrameworkDetector` | `detectors/framework_detector.py` | Config files + dependency scanning for 30+ frameworks |
| `PackageManagerDetector` | `detectors/package_manager_detector.py` | Lockfile / manifest detection for 18 package managers |
| `DependencyParser` | `detectors/dependency_parser.py` | Parses `package.json`, `requirements.txt`, `pyproject.toml`, `Pipfile`, `go.mod`, `Cargo.toml`, `Gemfile`, `composer.json`, `pubspec.yaml`, `pom.xml` |
| `DocumentationDetector` | `detectors/doc_detector.py` | Finds README, CHANGELOG, architecture docs, API specs, and classifies knowledge docs |

### 4.6 Knowledge Extraction (`knowledge/extractor.py`)

- Algorithmic, no LLM calls.
- Uses regex heading parsing, bullet extraction, definition patterns, ADR format detection.
- Extracts per document category:
  - `VISION` → mission, vision
  - `ARCHITECTURE` → architecture overview
  - `ROADMAP` → status, priorities, unknowns
  - `DECISION` → ADR/decision records
  - `GLOSSARY` → domain concepts/terms
  - `BUSINESS` → business overview
  - `SPECIFICATION` → domain entities
  - `INTERVIEW` → vision/mission/priorities/risks
  - `RISK` → known risks
  - `GOVERNANCE` / `CHARTER` → vision/mission/roles
  - `CHANGELOG` → current status
  - `README` → fallback for mission/business/architecture
- Populates `KnowledgeContext` with `mission`, `vision`, `business_overview`, `architecture_overview`, `current_status`, `next_priorities`, `known_risks`, `open_questions`, `decisions`, `domain_concepts`, `evidences`.

---

## 5. Generators

### 5.1 V1 Core Generators

| Generator | Output | Purpose |
|-----------|--------|---------|
| `ContextGenerator` | `AI_CONTEXT.md` | Primary LLM prompt document |
| `SummaryGenerator` | `PROJECT_SUMMARY.md` | Human-readable narrative |
| `FileTreeGenerator` | `FILE_TREE.md` | Directory tree with sizes |
| `ImportantFilesGenerator` | `IMPORTANT_FILES.md` | Key files with embedded content |
| `DependenciesGenerator` | `DEPENDENCIES.md` | Dependencies in tables |
| `TechStackGenerator` | `TECH_STACK.md` | Technology breakdown |
| `ManifestGenerator` | `MANIFEST.json` | Machine-readable JSON descriptor |

### 5.2 V2 Knowledge Generators

| Generator | Output | Purpose |
|-----------|--------|---------|
| `KnowledgeSummaryGenerator` | `KNOWLEDGE_SUMMARY.md` | Synthesized knowledge digest with confidence badges |
| `TopKnowledgeSourcesGenerator` | `TOP_KNOWLEDGE_SOURCES.md` | Ranked knowledge document index |
| `DecisionHistoryGenerator` | `DECISION_HISTORY.md` | Decisions grouped by status |
| `DomainModelGenerator` | `DOMAIN_MODEL.md` | Extracted concepts/terms/entities |
| `EvidenceIndexGenerator` | `EVIDENCE_INDEX.md` | Statement-level source tracking |
| `CrossProjectMapGenerator` | `CROSS_PROJECT_MAP.md` | Shared tech, dependencies, patterns across projects |

### 5.3 Portfolio / Export Generators

| Generator | Output | Purpose |
|-----------|--------|---------|
| `CompanyIndexGenerator` | `COMPANY_INDEX.md` | Workspace-wide index, portfolio overview, maturity |
| `ClaudeProjectReadyGenerator` | `generated/claude-project-ready/*.md` | 10 high-signal files for Claude Projects |

### 5.4 ClaudeProjectReady Outputs

1. `MASTER_CONTEXT.md`
2. `COMPANY_OVERVIEW.md`
3. `PROJECT_REGISTRY.md`
4. `DOCUMENT_REGISTRY.md`
5. `DECISION_REGISTRY.md`
6. `CROSS_PROJECT_MAP.md`
7. `KNOWLEDGE_GAPS.md`
8. `SESSION_BOOTSTRAP.md`
9. `UPLOAD_ORDER.md`
10. `PROJECT_HEALTH.md`

---

## 6. Output Files

### 6.1 Per Project (`generated/ai-ready/<project_name>/`)

V1:
- `AI_CONTEXT.md`
- `PROJECT_SUMMARY.md`
- `FILE_TREE.md`
- `IMPORTANT_FILES.md`
- `DEPENDENCIES.md`
- `TECH_STACK.md`
- `MANIFEST.json`
- `<project_name>_context.zip` (optional)

V2 (when `knowledge.enabled`):
- `KNOWLEDGE_SUMMARY.md`
- `TOP_KNOWLEDGE_SOURCES.md`
- `DECISION_HISTORY.md`
- `DOMAIN_MODEL.md`
- `EVIDENCE_INDEX.md`

### 6.2 Workspace Level (`generated/ai-ready/`)

- `COMPANY_INDEX.md`
- `CROSS_PROJECT_MAP.md` (V2 knowledge enabled)

### 6.3 Optional Export (`generated/claude-project-ready/`)

The 10 files listed above.

---

## 7. CLI

Entry point: `prepare-ai-context <ROOT_PATH> [OPTIONS]`

| Option | Description |
|--------|-------------|
| `--config / -c` | Path to YAML config |
| `--output / -o` | Output directory |
| `--workers / -w` | Parallel workers (1-32) |
| `--resume / --no-resume` | Resume from state file |
| `--dry-run` | Discover only, no output |
| `--force` | Ignore resume cache and regenerate |
| `--verbose / -v` | Debug logging |
| `--generate-config` | Write default `ai_context_config.yaml` |
| `--version` | Show version |

Features:
- Banner, configuration table, progress bar, per-project status.
- Graceful `SIGINT`/`SIGTERM` handling.
- Final summary with succeeded/failed counts, output paths, ZIP archives.

---

## 8. Configuration

### 8.1 `Settings` Structure (`config/settings.py`)

| Section | Key Fields |
|---------|-----------|
| `version` | `"2.2"` |
| `output` | `directory`, `generate_zip`, `generate_company_index`, `max_file_size_kb`, `max_content_files`, `include_file_contents`, `generate_claude_project_ready`, `claude_project_ready_directory` |
| `scan` | `parallel_workers`, `resume`, `max_project_depth`, `ignore_dirs`, `semi_hidden_allowed`, `ignore_file_patterns` |
| `logging` | `level`, `file`, `rich_logging`, `json_logging` |
| `knowledge` | `enabled`, `generate_*` flags, `max_doc_size_kb`, `summary_max_chars` |

### 8.2 Loading Rules

- Default config at `ai_context_config.yaml` (cwd or scan root).
- CLI flags override config values.
- Older config versions are migrated in memory to current defaults.
- Config is validated against `config_schema.json`.

### 8.3 Default Config

- Output: `./ai-ready`
- Workers: `4`
- Resume: `true`
- Max project depth: `5`
- Max file size: `500 KB`
- Max content files: `30`
- Knowledge: `enabled` with all V2 generators on.

---

## 9. Extension Points

### 9.1 Abstract Interfaces

| Interface | What to implement |
|-----------|-------------------|
| `IFileSystemReader` | Project discovery and file walking |
| `IGitReader` | Git metadata extraction |
| `ILanguageDetector` | Language/framework detection |
| `IDependencyParser` | Manifest parsing |
| `IDocumentationDetector` | Documentation and knowledge doc discovery |
| `IOutputGenerator` | Custom output generation |

### 9.2 Backlog Items (from `TASKS.md`)

- Per-project config overrides (`ai_context_config.yaml` inside project).
- GitHub / GitLab API integration (PRs, issues).
- LLM-powered project description generation.
- HTML output format.
- Watch mode (re-scan on file changes).
- PyPI publication.
- Homebrew formula.
- Plugin system for custom detectors/generators.
- Web UI for browsing `ai-ready` output.

---

## 10. Strengths

- Clean, typed, layered architecture.
- Comprehensive language/framework/package manager coverage.
- Good CLI UX with progress and resume.
- V2 knowledge layer is explicitly source-grounded (`Evidence`, `ConfidenceLevel`).
- Document classification and importance scoring are useful for governance-heavy repos.
- Cross-project map and company index provide portfolio-level visibility.
- `CLAUDE_PROJECT_READY` is a useful export abstraction for LLM context.

---

## 11. Limitations

1. **No true governance awareness.** It extracts decisions, risks, roles, etc., but it does not enforce authority tiers, immutability, or decision statuses. It treats a document like `governance.md` as a knowledge document, not as a record in a governed system.
2. **Regex-based extraction.** No LLM parsing; complex ADRs, implicit decisions, and nuanced reasoning may be missed or misclassified.
3. **Static snapshot.** It does not maintain references between records, track supersessions, or update a permanent decision log. It is a read-time generator, not a living institutional memory.
4. **No human confirmation.** Every extracted "decision" or "concept" is produced by the tool without a human ratification step.
5. **No cross-record identity.** It does not assign persistent IDs to extracted records, so it cannot link a decision in one project to a later supersession in another.
6. **Limited context selection.** AI_CONTEXT.md uses fixed `EMBED_PRIORITY` and a fallback to knowledge docs; it does not yet implement relevance scoring based on a session task.
7. **File-size/content limits.** Large documents are truncated (`_MAX_EMBED_CHARS` = 3,000, `_MAX_CONTENT_CHARS` = 4,000, `max_file_size_kb` = 500).
8. **Resume state is local.** The `.ai_context_state.json` file is tied to the output directory and generator version; it is not a governance artifact.
9. **No identity/portfolio model.** It can map shared tech and dependencies, but not ownership, accountability, or portfolio hierarchy.
10. **Integration artifacts in EPOS are ungoverned.** The `ai_context_config.yaml` and `automation/build-ai-context` in EPOS were created ad-hoc without Charter approval.

---

## 12. Relation to EPOS

AI Context Builder is a **read-only context-generation tool**. It scans, classifies, and summarizes. EPOS is a **governance system** for institutional intelligence, human accountability, and decision immutability.

The two projects overlap conceptually around:
- Knowledge extraction and summarization.
- Decision record identification.
- Domain concept / glossary extraction.
- Cross-project / portfolio mapping.
- AI context loading for sessions.

But they differ architecturally:
- AI Context Builder produces ephemeral snapshots; EPOS records permanent, immutable, human-confirmed records.
- AI Context Builder has no authority model; EPOS is built around authority tiers.
- AI Context Builder has no identity/referencing system; EPOS has a canonical identity and reference/pointer architecture.
- AI Context Builder is a tool; EPOS is a constitutionally governed intelligence layer.

---

*End of AI Context Builder Audit.*
