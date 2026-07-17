# 01 Implementation Readiness Audit — Eunoia Intelligence Platform Phase 1

**Date:** 2026-07-16  
**Scope:** `EXE-001` through `EXE-044` from `16_MASTER_EXECUTION_BACKLOG.md` and supporting freeze documents.  
**Objective:** Eliminate unnecessary implementation by verifying every task against existing `ai-context-builder`, `00-Eunoia-Portfolio-OS`, EPOS governance, and previously implemented reusable assets.  
**Classification Legend:** `IMPLEMENT` = build new, `REUSE` = use as-is, `MERGE` = extend/adapt existing, `REMOVE` = out of scope/do not build.

---

## 1. Executive Summary

The Phase 1 execution backlog contains **44 tasks** (`EXE-001`–`EXE-044`) totaling **~1,145 engineering hours**. After auditing each task against the current codebase and governance repository:

- **20 tasks are `MERGE`** — extend existing `ai-context-builder` classes, modules, or EPOS governance definitions.
- **24 tasks are `IMPLEMENT`** — build new modules for which no runtime implementation exists in the workspace.
- **0 tasks are `REUSE` (as-is at the feature level)** — every Phase 1 feature requires at least EPOS-specific adaptation.
- **0 tasks are `REMOVE` (within the EXE set)** — out-of-scope items were already excluded from `16_MASTER_EXECUTION_BACKLOG.md` and are listed in the Remove Analysis.

The audit confirms the architecture freeze: all implementation stays in `ai-context-builder`, `prepare-ai-context` is preserved, and the `eunoia` CLI is added alongside it. No new repositories, separate `libs/`, `services/`, or `engines/context-engine/` packages are required. Existing AICB scanning, detection, extraction, and generation capabilities are reused or extended rather than rebuilt.

---

## 2. Task Matrix

| Task ID | Title | Status | Existing Implementation? | Existing Implementation (Repository / Folder / Files / Classes / Functions / Modules) | Can be Reused Directly? | Needs Modification? | Mod Size | Decision | Reason |
|---------|-------|--------|----------------------------|----------------------------------------------------------------------------------------|--------------------------|----------------------|----------|----------|--------|
| EXE-001 | `eunoia-domain` shared entities and interfaces | `PLANNED` (0%) | YES — partial | `ai-context-builder/src/ai_context_builder/domain/entities.py` (`Language`, `Framework`, `PackageManager`, `ConfidenceLevel`, `DocumentCategory`, `GitInfo`, `FileInfo`, `TechStack`, `Dependency`, `DependencySet`, `KnowledgeDocument`, `Evidence`, `DomainConcept`, `DecisionRecord`, `KnowledgeContext`, `Documentation`, `Project`, `ScanState`, `GeneratedOutput`); `ai-context-builder/src/ai_context_builder/domain/interfaces.py` (`IFileSystemReader`, `IGitReader`, `ILanguageDetector`, `IDependencyParser`, `IDocumentationDetector`, `IOutputGenerator`); `00-Eunoia-Portfolio-OS/EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (canonical object definitions) | NO | YES | Medium | `MERGE` | AICB domain primitives and EPOS conceptual architecture already define most context/governance atoms. Extend `entities.py`/`interfaces.py` with EPOS-specific `Record`, `Identity`, `Reference`, `Pointer`, `TrustDomain`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord`, `ContextBundle`, `Event`; do not create a separate `libs/eunoia-domain/` package. |
| EXE-002 | `eunoia-identity` ID allocator and validation | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | No ID allocator exists in AICB or EPOS. Must implement `IdentityAllocator` with `KB-/DL-/SES-/REG-/CTX-/EVT-/AGT-` prefixes, collision detection, and stable re-run semantics. |
| EXE-003 | `eunoia-references` reference and pointer model | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | AICB `Evidence` only stores source path strings. EPOS conceptual architecture describes references/pointers but no runtime exists. Implement `Reference`/`Pointer` dataclasses and `ReferenceResolver`. |
| EXE-004 | `eunoia-trust` trust-domain rules | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | EPOS Charter defines trust domains; no runtime `TrustFilter` exists. Implement domain enforcement for reads/writes and context bundles. |
| EXE-005 | `eunoia-events` append-only event log | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | AICB writes a plain text log via `Settings.configure_logging` and `.ai_context_state.json`, but there is no structured, append-only `EVT-YYYY-MM-DD-NNN` event store. Implement new `EventLogger`. |
| EXE-006 | `eunoia-config` migration and schema | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/config/settings.py` (`Settings`, `OutputConfig`, `ScanConfig`, `KnowledgeConfig`, `LogConfig`, `load`, `_migrate_config`, `_validate_config`, `_from_dict`, `_to_dict`, `to_yaml`, `configure_logging`); `ai-context-builder/config_schema.json`; `ai-context-builder/ai_context_config.yaml`; `ai-context-builder/pyproject.toml` | NO | YES | Medium | `MERGE` | Existing `Settings` already loads YAML, migrates older versions, validates against schema, and applies CLI overrides. Extend it to support `eunoia-config.yaml` workspace/project/CLI precedence and deprecation migration from `ai_context_config.yaml`. |
| EXE-007 | `eunoia-core` Core record store and validation gate | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | No runtime exists for EPOS Markdown frontmatter records, append-only writes, supersession, or validation gate. Implement `CoreRecordStore` and `ValidationGate` inside `ai-context-builder`. |
| EXE-008 | `identifier-service` runtime wrapper | `PLANNED` (0%) | NO | N/A (depends on EXE-002) | N/A | N/A | N/A | `IMPLEMENT` | New service wrapper around `IdentityAllocator` and `CoreRecordStore` to persist counters and expose `allocate_kb`, `allocate_dl`, etc. |
| EXE-009 | `reference-service` runtime wrapper | `PLANNED` (0%) | NO | N/A (depends on EXE-003) | N/A | N/A | N/A | `IMPLEMENT` | New service wrapper exposing `resolve(reference)` and `validate_pointer(pointer)` using `ReferenceResolver` and event logging. |
| EXE-010 | `registry-service` runtime wrapper | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | New CRUD service for `registry/REG-...` records across Repository, Product, Business Unit, Company, Principal, Agent, EPOS Instance. |
| EXE-011 | `decision-log-service` runtime wrapper | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | New append-only service for `decisions/DL-...` records with tier, status, reason, tradeoffs, alternatives, supersession. |
| EXE-012 | `knowledge-base-service` runtime wrapper | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | New append-only service for `knowledge/KB-...` entries with kind, description, source, confidence, supersession. |
| EXE-013 | `session-record-service` runtime wrapper | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | New service for `sessions/SES-...` records and resume state derived from events. |
| EXE-014 | `trust-domain-service` runtime wrapper | `PLANNED` (0%) | NO | N/A (depends on EXE-004) | N/A | N/A | N/A | `IMPLEMENT` | New runtime visibility check service for records and context bundles; logs violations. |
| EXE-015 | `notification-service` runtime wrapper | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | New authority notification queue/log service for pending proposals. |
| EXE-016 | `eunoia init` workspace initializer | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | AICB `prepare-ai-context --generate-config` only writes a config file; no EPOS workspace initializer exists. Implement `eunoia init` command and workspace builder. |
| EXE-017 | `eunoia-context-engine` package refactor | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/` (entire package); `ai-context-builder/pyproject.toml` (entry point `prepare-ai-context`); `ai-context-builder/src/ai_context_builder/application/scanner.py` (`ProjectScanner`); `ai-context-builder/src/ai_context_builder/application/orchestrator.py` (`Orchestrator`); `ai-context-builder/src/ai_context_builder/application/knowledge/extractor.py` (`KnowledgeExtractor`); `ai-context-builder/src/ai_context_builder/application/generators/` (all V1/V2 generators) | YES | YES | Small | `MERGE` | AICB already is the context engine. Per architecture freeze, do **not** create a separate `engines/context-engine/` package or `eunoia_context_engine` package. Keep `ai-context-builder`; add a small compatibility shim/alias if import `eunoia_context_engine` is required. |
| EXE-018 | Governed `eunoia-config` integration with AICB | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/config/settings.py` (`Settings`); `ai-context-builder/src/ai_context_builder/cli.py` (`main`, `_find_config`); `ai-context-builder/config_schema.json` | NO | YES | Medium | `MERGE` | Reuse existing `Settings` loader/validator and CLI option plumbing; extend `eunoia-config.yaml` integration and session-record logging of effective config. |
| EXE-019 | Registry auto-discovery and repository identity | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/infrastructure/filesystem.py` (`FileSystemReader.discover_projects`, `_project_score`, `PROJECT_INDICATORS`); `ai-context-builder/src/ai_context_builder/infrastructure/git_reader.py` (`GitReader.read`, remote URL parsing); `ai-context-builder/src/ai_context_builder/application/scanner.py` (`ProjectScanner.scan`) | NO | YES | Medium | `MERGE` | Discovery and git metadata already exist. Extend to derive canonical `REG-REPO-...`/`REG-PROJECT-...` identities and emit registry proposals. |
| EXE-020 | Chunked file reading and pointer generation | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/infrastructure/filesystem.py` (`FileSystemReader.read_file_info`, `FileInfo`); `ai-context-builder/src/ai_context_builder/config/settings.py` (`ScanConfig.max_file_size_kb`, `OutputConfig.max_file_size_kb`) | NO | YES | Medium | `MERGE` | `FileSystemReader` currently reads full files up to `max_file_size_kb`. Extend to chunk large files, summarize chunks, and emit `Pointer` line-range records. |
| EXE-021 | Governance-aware extraction layer | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/application/knowledge/extractor.py` (`KnowledgeExtractor.extract`, `_extract_decisions`, `_extract_governance`, `_overall_confidence`, etc.); `ai-context-builder/src/ai_context_builder/domain/entities.py` (`DecisionRecord`, `KnowledgeContext`, `DomainConcept`) | NO | YES | Medium | `MERGE` | Existing extractor already parses decisions, governance, concepts. Extend to tag every extracted item with `proposed_authority_tier`, `proposed_by`, `proposed_at`, `status: PROPOSED`, and classify AI agents as `participant` (never `RATIFIED`). |
| EXE-022 | EPOS-aligned confidence model and evidence index | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/domain/entities.py` (`ConfidenceLevel`, `Evidence`, `KnowledgeContext.evidences`); `ai-context-builder/src/ai_context_builder/application/knowledge/extractor.py` (`_overall_confidence`); `ai-context-builder/src/ai_context_builder/application/generators/evidence_index_generator.py` (`EvidenceIndexGenerator`) | NO | YES | Medium | `MERGE` | AICB already has `ConfidenceLevel` and `Evidence`. Extend to EPOS `High/Medium/Low/Unknown` rules, attach evidence to every `KnowledgeContext` field, and emit `Reference`/`Pointer` records. |
| EXE-023 | Hybrid decision / mission / vision extractor | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/application/knowledge/extractor.py` (`_extract_vision_mission`, `_extract_decisions`, `_extract_from_readme`, `_extract_governance`, `_extract_interview`); `ai-context-builder/src/ai_context_builder/domain/entities.py` (`KnowledgeContext.mission`, `vision`, `decisions[]`) | NO | YES | Large | `MERGE` | Existing regex-based extraction covers README and generic docs. Extend to handle MADR, Nygard, and lightweight ADR formats; add source spans and optional governed LLM stage. |
| EXE-024 | Multi-source mission and vision extraction | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/application/knowledge/extractor.py` (`_extract_vision_mission`, `_fallback_from_readme`); `ai-context-builder/src/ai_context_builder/application/generators/knowledge_summary_generator.py` (`_section_mission_vision`) | NO | YES | Medium | `MERGE` | Current fallback is README-only. Extend to merge `VISION.md`, `README.md`, `BUSINESS.md`, governance docs, and `package.json`/`pyproject.toml` descriptions, with per-source confidence and knowledge-gap reporting. |
| EXE-025 | Typed entity extraction and canonicalization | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/domain/entities.py` (`DomainConcept` with kind: entity/product/service/role/concept/term); `ai-context-builder/src/ai_context_builder/application/knowledge/extractor.py` (`_extract_glossary`, `_extract_specification`); `ai-context-builder/src/ai_context_builder/application/generators/domain_model_generator.py` (`DomainModelGenerator`) | NO | YES | Medium | `MERGE` | `DomainConcept` already supports typed kinds. Extend with canonicalization against registry/KB and `LOW` confidence for ambiguous entities. |
| EXE-026 | Trust-domain filtering for extraction and context | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/infrastructure/filesystem.py` (`FileSystemReader`, ignore rules); `ai-context-builder/src/ai_context_builder/application/knowledge/extractor.py` (`KnowledgeExtractor`); `ai-context-builder/src/ai_context_builder/application/generators/context_generator.py` (`ContextGenerator`) | NO | YES | Medium | `MERGE` | File walking and context selection exist. Integrate new `TrustFilter` (EXE-004/014) to filter files, records, and bundle content by trust domain and add `trust_domain` fields. |
| EXE-027 | Append-only output and immutable ai-ready artifacts | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/application/orchestrator.py` (`Orchestrator._generate_output`, `_write_company_index`, `_write_claude_project_ready`, `_is_project_output_valid`); `ai-context-builder/src/ai_context_builder/domain/entities.py` (`GeneratedOutput`, `ScanState`) | NO | YES | Medium | `MERGE` | Existing `Orchestrator` overwrites output files. Extend output logic to write new versions with `supersedes`/`superseded_by` frontmatter and preserve prior artifacts. |
| EXE-028 | `knowledge-bridge` ingestion bridge | `PLANNED` (0%) | NO | N/A (depends on EXE-012, EXE-021, EXE-022) | N/A | N/A | N/A | `IMPLEMENT` | No bridge exists to transform `KnowledgeContext` entries into `proposals/knowledge/KB-...` records. Implement new module. |
| EXE-029 | `decision-bridge` ingestion bridge | `PLANNED` (0%) | NO | N/A (depends on EXE-011, EXE-023) | N/A | N/A | N/A | `IMPLEMENT` | No bridge exists to map `DecisionRecord` to EPOS `Decision` proposals. Implement new module. |
| EXE-030 | `concept-bridge` ingestion bridge | `PLANNED` (0%) | NO | N/A (depends on EXE-012, EXE-025) | N/A | N/A | N/A | `IMPLEMENT` | No bridge exists to normalize `DomainConcept` to `KB-...` knowledge entries with `Reference`/`Pointer` links. Implement new module. |
| EXE-031 | `evidence-bridge` ingestion bridge | `PLANNED` (0%) | NO | N/A (depends on EXE-003, EXE-009, EXE-022) | N/A | N/A | N/A | `IMPLEMENT` | No bridge exists to convert `Evidence` to `Reference`/`Pointer` records and write `references/` plus `EVIDENCE_INDEX.md`. Implement new module. |
| EXE-032 | `manifest-bridge` ingestion bridge | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/application/generators/manifest_generator.py` (`ManifestGenerator.generate`); `ai-context-builder/src/ai_context_builder/application/generators/tech_stack_generator.py` (`TechStackGenerator.generate`); `ai-context-builder/src/ai_context_builder/application/generators/dependencies_generator.py` (`DependenciesGenerator.generate`); `ai-context-builder/src/ai_context_builder/application/scanner.py` (`_detect_tech_stack`, `_parse_dependencies`) | NO | YES | Medium | `MERGE` | Existing generators and scanner already collect manifest data. Extend to emit `REG-...` registry proposals with tech stack, dependencies, owner, lifecycle. |
| EXE-033 | `portfolio-bridge` and cross-project relationships | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/application/generators/cross_project_map_generator.py` (`CrossProjectMapGenerator.generate`, `_dependency_overlap`, `_shared_tech_analysis`); `ai-context-builder/src/ai_context_builder/application/generators/company_index_generator.py` (`CompanyIndexGenerator`); `ai-context-builder/src/ai_context_builder/domain/entities.py` (`DependencySet`, `Dependency`) | NO | YES | Medium | `MERGE` | Cross-project dependency/tech overlap already analyzed. Extend to infer `depends-on`/`shares-tech` and emit `registry/REL-...` records. |
| EXE-034 | Pre-publish validation pipeline | `PLANNED` (0%) | NO | N/A (depends on EXE-007 and bridges) | N/A | N/A | N/A | `IMPLEMENT` | No validation gate exists for EPOS ID, reference, trust, authority, and evidence checks prior to write. Implement `ValidationGate` workflow. |
| EXE-035 | Duplicate detection and canonical objects | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | AICB has no cross-project deduplication or canonical-ID merging. Implement `Deduplicator` with semantic fingerprints and `duplicate-of` references. |
| EXE-036 | Broken reference / pointer detection | `PLANNED` (0%) | NO | N/A (depends on EXE-005, EXE-009) | N/A | N/A | N/A | `IMPLEMENT` | No integrity scan exists for missing `Reference` targets or unresolved `Pointer` files/URLs. Implement integrity workflow reusing `ReferenceResolver`. |
| EXE-037 | Governance Health Score | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | `CompanyIndexGenerator._maturity_scores` is not an EPOS Charter Section 12 governance score. Implement new health scoring service. |
| EXE-038 | Plugin loader and export plugins | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/domain/interfaces.py` (`IFileSystemReader`, `IGitReader`, `ILanguageDetector`, `IDependencyParser`, `IDocumentationDetector`, `IOutputGenerator`); `ai-context-builder/pyproject.toml` (entry points) | NO | YES | Medium | `MERGE` | Abstract plugin interfaces already exist. Add entry-point/`plugins/` directory loader and CLI commands (`eunoia plugin list`, `eunoia plugin load`). |
| EXE-039 | `EunoiaContextBundle` format and `context-service` | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | AICB produces `AI_CONTEXT.md` prompts and `CLAUDE_PROJECT_READY` bundles, but no bounded EPOS `EunoiaContextBundle` with session metadata, KB, decisions, registry, guardrails. Implement new bundle builder and `context-service`. |
| EXE-040 | Human confirmation workflow | `PLANNED` (0%) | NO | N/A | N/A | N/A | N/A | `IMPLEMENT` | No `eunoia confirm`/`reject` workflow exists. Implement ratification/rejection commands, `RATIFIED`/`REJECTED` record updates, and notifications. |
| EXE-041 | `eunoia` CLI commands | `PLANNED` (0%) | YES | `ai-context-builder/src/ai_context_builder/cli.py` (`prepare-ai-context` command, Click + Rich progress UI, signal handling); `ai-context-builder/pyproject.toml` (existing entry point); `ai-context-builder/src/ai_context_builder/application/orchestrator.py` (`Orchestrator.run`) | NO | YES | Large | `MERGE` | Existing `prepare-ai-context` CLI is fully functional; preserve it and add a new `eunoia` Click group with `init`, `scan`, `propose`, `confirm`, `context`, `review`. Do **not** replace the existing CLI. |
| EXE-042 | EPOS repository architecture population and README | `PLANNED` (0%) | YES — partial | `00-Eunoia-Portfolio-OS/` (empty `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/`, `dashboard/` placeholders); `00-Eunoia-Portfolio-OS/README.md` (empty) | NO | YES | Small | `MERGE` | Directory placeholders already exist; `eunoia init` (EXE-016) will generate canonical structure and README. Do not create a separate populator. |
| EXE-043 | Integration, property, and CLI tests | `PLANNED` (0%) | YES | `ai-context-builder/tests/` (`test_detectors.py`, `test_filesystem.py`, `test_generators.py`, `test_knowledge_extractors.py`, `test_knowledge_generators.py`, `test_orchestrator.py`, `test_scanner.py`, `test_settings.py`, `test_claude_project_ready.py`, `conftest.py`, `fixtures/sample_python_project`, `fixtures/sample_node_project`, `fixtures/sample_go_project`) | NO | YES | Medium | `MERGE` | Existing AICB test suite and fixtures provide scaffolding. Add tests for Core services, bridges, context bundle, `eunoia` CLI, property tests for immutability/append-only/supersession/reference integrity. |
| EXE-044 | Documentation and migration guide | `PLANNED` (0%) | YES | `ai-context-builder/README.md`; `ai-context-builder/docs/installation.md`; `ai-context-builder/docs/usage.md`; `ai-context-builder/docs/configuration.md`; `ai-context-builder/CHANGELOG.md` | NO | YES | Small | `MERGE` | Existing user docs are a base. Add `docs/migration.md`, `CONTRIBUTING.md`, operator docs, and architecture summary. Do not duplicate EPOS governance canon; no `docs/api/` skeleton per architecture freeze. |

---

## 3. Duplicate Analysis

The following duplicate or overlapping concepts were identified across the planned work and existing repositories. All are resolved by `MERGE` (extend/adapt) or `REMOVE` (out of scope/do not build) rather than `IMPLEMENT` (rebuild).

| Duplicate Concept | Locations | Resolution |
|-------------------|-----------|------------|
| `eunoia-context-engine` package vs. `ai-context-builder` | Original plan proposed `engines/context-engine/`; architecture freeze says `ai-context-builder` **is** the context engine. | `MERGE` (EXE-017) — keep `ai-context-builder`; add compatibility shim only. |
| `eunoia-domain` library vs. AICB `domain/entities.py` | Original plan proposed `libs/eunoia-domain/`. | `MERGE` (EXE-001) — extend existing `domain/entities.py` and `interfaces.py`. |
| `eunoia-config` vs. AICB `Settings`/`ai_context_config.yaml` | Original plan proposed `libs/eunoia-config/`. | `MERGE` (EXE-006, EXE-018) — extend `Settings` and support `eunoia-config.yaml` migration. |
| Registry auto-discovery vs. AICB `FileSystemReader`/`GitReader` | Original plan proposed new discovery service. | `MERGE` (EXE-019) — reuse `FileSystemReader.discover_projects` and `GitReader.read`. |
| Knowledge extraction vs. AICB `KnowledgeExtractor` | Original plan included new extraction service. | `MERGE` (EXE-021–025) — extend `KnowledgeExtractor`; do not rewrite. |
| Manifest/Cross-project data vs. AICB generators | `ManifestGenerator`, `CrossProjectMapGenerator`, `CompanyIndexGenerator` already collect the same raw data. | `MERGE` (EXE-032, EXE-033) — bridge existing generator output to EPOS registry/relationship records. |
| Context bundle vs. `AI_CONTEXT.md`/`CLAUDE_PROJECT_READY` | Both produce LLM-ready context. | `MERGE` (EXE-039) — new `EunoiaContextBundle` reuses selection logic from `ContextGenerator`/`ImportantFilesGenerator`. |
| `eunoia` `scan` vs. `prepare-ai-context` | Both trigger project scanning. | `MERGE` (EXE-041) — `eunoia scan` calls existing `Orchestrator`; `prepare-ai-context` is kept. |
| `ai_context_config.yaml` and `automation/build-ai-context` in EPOS | Ungoverned integration artifacts in `00-Eunoia-Portfolio-OS`. | `REMOVE` — replaced by governed `eunoia-config` and `eunoia` CLI. |
| Separate `libs/`, `services/`, `bridges/` packages | Original plan used separate packages. | `REMOVE` — all live as submodules under `src/ai_context_builder/`. |

---

## 4. Reuse Analysis

The following AICB assets are reused either as-is (`REUSE`) or as the base for a `MERGE`. No asset is rebuilt.

| Reused Asset | Location | How It Is Used in Phase 1 |
|--------------|----------|-----------------------------|
| `ProjectScanner` | `src/ai_context_builder/application/scanner.py` | Reused/extended for governed extraction and registry proposal generation (EXE-019, EXE-021). |
| `FileSystemReader` | `src/ai_context_builder/infrastructure/filesystem.py` | Reused/extended for project discovery, ignore rules, and chunked file reading (EXE-019, EXE-020). |
| `GitReader` | `src/ai_context_builder/infrastructure/git_reader.py` | Reused for repository identity and commit metadata (EXE-019). |
| `LanguageDetector` | `src/ai_context_builder/application/detectors/language_detector.py` | Reused as-is for tech-stack detection. |
| `FrameworkDetector` | `src/ai_context_builder/application/detectors/framework_detector.py` | Reused as-is for framework detection. |
| `PackageManagerDetector` | `src/ai_context_builder/application/detectors/package_manager_detector.py` | Reused as-is for package manager detection. |
| `DependencyParser` | `src/ai_context_builder/application/detectors/dependency_parser.py` | Reused as-is for 10+ manifest formats. |
| `DocumentationDetector` | `src/ai_context_builder/application/detectors/doc_detector.py` | Reused as-is for knowledge document classification. |
| `KnowledgeExtractor` | `src/ai_context_builder/application/knowledge/extractor.py` | Reused/extended for governance-aware, multi-format extraction (EXE-021–025). |
| `Orchestrator` | `src/ai_context_builder/application/orchestrator.py` | Reused/extended for append-only output, resume state, and cross-project indexing (EXE-027). |
| V1/V2 Generators | `src/ai_context_builder/application/generators/*.py` | Reused/extended as bridges and output sources (EXE-022, EXE-023, EXE-024, EXE-025, EXE-032, EXE-033). |
| `Settings` / `config_schema.json` | `src/ai_context_builder/config/settings.py`, `config_schema.json` | Reused/extended for `eunoia-config` migration and precedence (EXE-006, EXE-018). |
| `prepare-ai-context` CLI | `src/ai_context_builder/cli.py`, `pyproject.toml` | Kept unchanged; new `eunoia` CLI is added alongside it (EXE-041). |
| `Archiver` | `src/ai_context_builder/infrastructure/archiver.py` | Reused as-is for ZIP creation. |
| AICB test fixtures | `tests/fixtures/sample_*`, `tests/*.py` | Reused/extended for Core/CLI integration tests (EXE-043). |
| EPOS governance canon | `00-Eunoia-Portfolio-OS/EPOS_CONSTITUTION_v1.2.md`, `EPOS_GOVERNANCE_CHARTER_v1.1.md`, `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Reused as authoritative source of truth for domain model, identity, reference, trust, and authority rules; not rewritten. |

---

## 5. Merge Analysis

`MERGE` tasks extend existing AICB classes rather than building parallel implementations. The table below maps each `MERGE` task to the existing class/module being extended and the net new behavior added.

| Task | Existing Class/Module | New Behavior Added |
|------|----------------------|--------------------|
| EXE-001 | `domain/entities.py`, `domain/interfaces.py` | Add EPOS `Record`, `Identity`, `Reference`, `Pointer`, `TrustDomain`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord`, `ContextBundle`, `Event` and service interfaces. |
| EXE-006 | `config/settings.py`, `config_schema.json` | Add `eunoia-config.yaml` workspace/project/CLI precedence and migration path from `ai_context_config.yaml`. |
| EXE-017 | Entire `ai-context-builder` package | Keep package name; add optional `eunoia_context_engine` compatibility shim without creating a new package. |
| EXE-018 | `config/settings.py`, `cli.py` | Integrate governed config loading and session-record logging of effective config. |
| EXE-019 | `FileSystemReader`, `GitReader`, `ProjectScanner` | Emit `REG-REPO-...`/`REG-PROJECT-...` proposals; derive canonical repo identity from remote URL + local path. |
| EXE-020 | `FileSystemReader.read_file_info`, `FileInfo` | Chunk large files, summarize chunks, generate `Pointer` line ranges. |
| EXE-021 | `KnowledgeExtractor` | Add `proposed_authority_tier`, `proposed_by`, `proposed_at`, `status: PROPOSED`, AI-agent `participant` classification. |
| EXE-022 | `ConfidenceLevel`, `Evidence`, `EvidenceIndexGenerator` | Map to EPOS confidence rules; attach evidence to every `KnowledgeContext` field; emit `Reference`/`Pointer` records. |
| EXE-023 | `KnowledgeExtractor` (`_extract_vision_mission`, `_extract_decisions`) | Support MADR, Nygard, lightweight ADR formats; multi-source mission/vision with source spans. |
| EXE-024 | `KnowledgeExtractor`, `KnowledgeSummaryGenerator` | Merge mission/vision from `VISION.md`, `README.md`, `BUSINESS.md`, governance docs, `package.json`/`pyproject.toml`; per-source confidence. |
| EXE-025 | `DomainConcept`, `KnowledgeExtractor._extract_glossary`, `DomainModelGenerator` | Canonicalize typed entities against registry/KB; flag ambiguous `LOW` confidence. |
| EXE-026 | `FileSystemReader`, `KnowledgeExtractor`, `ContextGenerator` | Apply `TrustFilter` to file selection, extracted records, and context bundle content. |
| EXE-027 | `Orchestrator` | Never overwrite `ai-ready` files; write superseded versions with `supersedes`/`superseded_by`; preserve history. |
| EXE-032 | `ManifestGenerator`, `TechStackGenerator`, `DependenciesGenerator` | Convert manifest output to `REG-...` registry proposals. |
| EXE-033 | `CrossProjectMapGenerator`, `CompanyIndexGenerator`, `DependencySet` | Infer `depends-on`/`shares-tech` and emit `registry/REL-...` records. |
| EXE-038 | `domain/interfaces.py` | Add entry-point/`plugins/` loader and `eunoia plugin list/load` commands. |
| EXE-041 | `cli.py` (`prepare-ai-context`) | Add new `eunoia` Click command group while preserving `prepare-ai-context`. |
| EXE-042 | `00-Eunoia-Portfolio-OS` directory placeholders + EXE-016 `eunoia init` | Populate EPOS directory structure and README using `eunoia init`. |
| EXE-043 | `tests/*.py`, `tests/fixtures` | Add Core/bridge/CLI/integration/property tests; reuse fixtures. |
| EXE-044 | `README.md`, `docs/*.md` | Add migration guide, contributing guide, operator docs; no API docs. |

---

## 6. Remove Analysis

The following planned items are **removed** from Phase 1. They are either out of scope, already excluded from the EXE backlog, or covered by existing EPOS governance documents and should not be implemented.

| Removed Item | Original Location / Plan | Rationale |
|--------------|--------------------------|-----------|
| Constitution Amendment (WP-01) | EPOS governance work | EPOS canon is owned by EPOS; Fable must not edit `EPOS_CONSTITUTION.md` or Charter. |
| Governance Charter Amendment (WP-02) | EPOS governance work | Charter amendments are EPOS governance work, not implementation work. |
| `memory-engine` | Future Phase 2+ | Out of scope; requires context service and event log first. |
| `knowledge-graph` | Future Phase 2+ | Out of scope; relationships stored as records in Phase 1. |
| `intelligence-engine` | Future Phase 2+ | Out of scope; requires Memory, Graph, Gateway. |
| `gateway-service` | Future Phase 2+ | Out of scope; requires model routing and guardrails. |
| `agent-service` | Future Phase 2+ | Out of scope; requires Gateway and Core governance. |
| `dashboard` / `web-ui` / `saas` / `marketplace` | Product layer Phase 2+ | Out of scope; visualization/SaaS deliverables. |
| `mcp-plugin` | Future Phase 2+ | Out of scope; requires plugin ecosystem. |
| GitHub / Slack / Notion / IDE integrations | External integrations Phase 2+ | Out of scope; optional future plugins. |
| Vector database | Future Phase 2+ | Out of scope; Git + Markdown is the Phase 1 store. |
| LLM training / new LLM | Never in scope | Use existing model providers as optional plugins. |
| `eunoia-platform` workspace | Original packaging plan | All Phase 1 code lives in `ai-context-builder`. |
| `engines/context-engine/` package | Original packaging plan | Not needed; AICB already contains the engine. |
| `libs/` directory (separate packages) | Original packaging plan | Shared libraries are submodules under `src/ai_context_builder/`. |
| `services/` as separate packages | Original packaging plan | Services are submodules under `src/ai_context_builder/services/`. |
| `bridges/` as separate packages | Original packaging plan | Bridges are submodules under `src/ai_context_builder/bridges/`. |
| `ai_context_config.yaml` + `automation/build-ai-context` in EPOS | `00-Eunoia-Portfolio-OS` root | Ungoverned integration artifacts; replaced by governed `eunoia-config` and `eunoia` CLI. |
| Per-project `eunoia-config` overrides (PIPE-029) | Deferred | Workspace-level and CLI-level config sufficient for Phase 1 demo. |
| `README.md` per separate library/service | Original doc plan | No separate libraries; docs consolidated in `ai-context-builder/docs/`. |
| `eunoia-platform/CONTRIBUTING.md` | Original doc plan | No separate `eunoia-platform` repo. |
| `eunoia-platform/ARCHITECTURE.md` | Original doc plan | Architecture docs kept in `FABLE_WORK_PACKAGE/` and `docs/`. |
| `docs/api/` | Original doc plan | Phase 1 APIs are internal Python modules; no public API docs required. |

---

## 7. Implementation Summary

### 7.1 What Must Be Implemented

The `IMPLEMENT` tasks form the **new** EPOS Core and governance runtime that does not yet exist in `ai-context-builder` or EPOS:

- Shared services: `eunoia-identity` (EXE-002), `eunoia-references` (EXE-003), `eunoia-trust` (EXE-004), `eunoia-events` (EXE-005).
- Core runtime: `eunoia-core` record store and validation gate (EXE-007).
- Runtime service wrappers: identifier (EXE-008), reference (EXE-009), registry (EXE-010), decision-log (EXE-011), knowledge-base (EXE-012), session-record (EXE-013), trust-domain (EXE-014), notification (EXE-015).
- Workspace initializer (EXE-016).
- Ingestion bridges: knowledge (EXE-028), decision (EXE-029), concept (EXE-030), evidence (EXE-031).
- Validation and integrity: pre-publish validation pipeline (EXE-034), duplicate detection/canonicalization (EXE-035), broken reference/pointer detection (EXE-036).
- Governance scoring: governance health score (EXE-037).
- Context and confirmation: `EunoiaContextBundle` / `context-service` (EXE-039), human confirmation workflow (EXE-040).

### 7.2 What Is Merged / Extended

`MERGE` tasks adapt existing AICB capabilities and EPOS governance concepts:

- Domain model and interfaces (EXE-001).
- Config migration/loading (EXE-006, EXE-017, EXE-018).
- Scanning, discovery, git reading, chunked file reading (EXE-019, EXE-020).
- Knowledge extraction and confidence/evidence (EXE-021–026).
- Append-only output and cross-project relationships (EXE-027, EXE-032, EXE-033).
- Plugin loader, `eunoia` CLI, tests, documentation (EXE-038, EXE-041–044).

### 7.3 What Is Removed / Out of Scope

No EXE task is removed, but the Phase 1 boundary excludes memory/knowledge-graph/intelligence engines, gateway/agent services, dashboard/SaaS/MCP, external integrations, vector DB, LLM training, and any edits to EPOS Constitution/Charter/Conceptual Architecture. Separate `libs/`, `services/`, `bridges/`, and `engines/context-engine/` packages are also removed; all code remains in `ai-context-builder`.

---

## 8. Final Sprint 1 Changes

Sprint 1 focus: Foundation — shared domain, Core runtime, services, and `eunoia init`.

| Task | Original Plan | Audit Decision | Sprint 1 Change |
|------|---------------|----------------|-----------------|
| EXE-001 | Create `libs/eunoia-domain/` | `MERGE` | Extend `src/ai_context_builder/domain/entities.py` and `interfaces.py` instead. |
| EXE-002 | Create `libs/eunoia-identity/` | `IMPLEMENT` | Implement as `src/ai_context_builder/core/identity.py` + service wrapper. |
| EXE-003 | Create `libs/eunoia-references/` | `IMPLEMENT` | Implement as `src/ai_context_builder/core/references.py` + service wrapper. |
| EXE-004 | Create `libs/eunoia-trust/` | `IMPLEMENT` | Implement as `src/ai_context_builder/core/trust.py` + service wrapper. |
| EXE-005 | Create `libs/eunoia-events/` | `IMPLEMENT` | Implement as `src/ai_context_builder/core/events.py` + service wrapper. |
| EXE-006 | Create `libs/eunoia-config/` | `MERGE` | Extend existing `Settings` in `src/ai_context_builder/config/settings.py`. |
| EXE-007 | Create `core/eunoia-core/` | `IMPLEMENT` | Implement as `src/ai_context_builder/core/store.py` and `validation.py`. |
| EXE-008 | Create `services/identifier-service/` | `IMPLEMENT` | Implement as `src/ai_context_builder/services/identifier_service.py`. |
| EXE-009 | Create `services/reference-service/` | `IMPLEMENT` | Implement as `src/ai_context_builder/services/reference_service.py`. |
| EXE-010 | Create `services/registry-service/` | `IMPLEMENT` | Implement as `src/ai_context_builder/services/registry_service.py`. |
| EXE-011 | Create `services/decision-log-service/` | `IMPLEMENT` | Implement as `src/ai_context_builder/services/decision_log_service.py`. |
| EXE-012 | Create `services/knowledge-base-service/` | `IMPLEMENT` | Implement as `src/ai_context_builder/services/knowledge_base_service.py`. |
| EXE-013 | Create `services/session-record-service/` | `IMPLEMENT` | Implement as `src/ai_context_builder/services/session_record_service.py`. |
| EXE-014 | Create `services/trust-domain-service/` | `IMPLEMENT` | Implement as `src/ai_context_builder/services/trust_domain_service.py`. |
| EXE-015 | Create `services/notification-service/` | `IMPLEMENT` | Implement as `src/ai_context_builder/services/notification_service.py`. |
| EXE-016 | `eunoia init` workspace initializer | `IMPLEMENT` | Implement as `src/ai_context_builder/cli/eunoia.py` `init` command + `src/ai_context_builder/core/workspace.py`. |

---

## 9. Final Sprint 2 Changes

Sprint 2 focus: Context engine hardening — packaging, extraction, registry, confidence, evidence, initial bridges.

| Task | Original Plan | Audit Decision | Sprint 2 Change |
|------|---------------|----------------|-----------------|
| EXE-017 | Refactor AICB into `engines/context-engine/` package | `MERGE` | Keep `ai-context-builder`; add optional `eunoia_context_engine` compatibility shim. |
| EXE-018 | Governed `eunoia-config` integration | `MERGE` | Extend `Settings` and CLI; log effective config as session record. |
| EXE-019 | Registry auto-discovery | `MERGE` | Extend `FileSystemReader`/`GitReader`/`ProjectScanner` to emit registry proposals. |
| EXE-020 | Chunked file reading and pointer generation | `MERGE` | Extend `FileSystemReader.read_file_info` for chunking and `Pointer` emission. |
| EXE-021 | Governance-aware extraction | `MERGE` | Extend `KnowledgeExtractor` with EPOS proposal metadata. |
| EXE-022 | EPOS-aligned confidence and evidence | `MERGE` | Extend `ConfidenceLevel`/`Evidence`/`EvidenceIndexGenerator` with `Reference`/`Pointer` records. |
| EXE-023 | Hybrid decision / mission / vision extractor | `MERGE` | Extend `KnowledgeExtractor` for MADR/Nygard/lightweight ADR and source spans. |
| EXE-024 | Multi-source mission and vision | `MERGE` | Extend `KnowledgeExtractor` to merge multiple sources and report gaps. |
| EXE-025 | Typed entity extraction and canonicalization | `MERGE` | Extend `DomainConcept` extraction and `DomainModelGenerator` with registry canonicalization. |
| EXE-026 | Trust-domain filtering | `MERGE` | Integrate new `TrustFilter` into scanning, extraction, and context generation. |
| EXE-027 | Append-only ai-ready output | `MERGE` | Extend `Orchestrator._generate_output` for supersession and immutability. |
| EXE-028 | `knowledge-bridge` | `IMPLEMENT` | New `src/ai_context_builder/bridges/knowledge_bridge.py`. |
| EXE-031 | `evidence-bridge` | `IMPLEMENT` | New `src/ai_context_builder/bridges/evidence_bridge.py`. |

---

## 10. Final Sprint 3 Changes

Sprint 3 focus: Bridges, validation, context bundle, CLI, demo, docs.

| Task | Original Plan | Audit Decision | Sprint 3 Change |
|------|---------------|----------------|-----------------|
| EXE-029 | `decision-bridge` | `IMPLEMENT` | New `src/ai_context_builder/bridges/decision_bridge.py`. |
| EXE-030 | `concept-bridge` | `IMPLEMENT` | New `src/ai_context_builder/bridges/concept_bridge.py`. |
| EXE-032 | `manifest-bridge` | `MERGE` | Extend `ManifestGenerator`/`TechStackGenerator`/`DependenciesGenerator` to emit `REG-...` proposals. |
| EXE-033 | `portfolio-bridge` | `MERGE` | Extend `CrossProjectMapGenerator`/`CompanyIndexGenerator` to emit `REL-...` records. |
| EXE-034 | Pre-publish validation pipeline | `IMPLEMENT` | New `src/ai_context_builder/core/validation.py` pipeline. |
| EXE-035 | Duplicate detection and canonical objects | `IMPLEMENT` | New `src/ai_context_builder/application/extraction/deduplicator.py`. |
| EXE-036 | Broken reference / pointer detection | `IMPLEMENT` | New integrity workflow reusing `ReferenceResolver`. |
| EXE-037 | Governance Health Score | `IMPLEMENT` | New `src/ai_context_builder/services/governance_health_service.py`. |
| EXE-038 | Plugin loader and export plugins | `MERGE` | Extend `domain/interfaces.py` with entry-point loader + `eunoia plugin` commands. |
| EXE-039 | `EunoiaContextBundle` and `context-service` | `IMPLEMENT` | New `src/ai_context_builder/application/context/bundle.py` and `context_service.py`. |
| EXE-040 | Human confirmation workflow | `IMPLEMENT` | New `eunoia confirm`/`reject` commands + ratification logic. |
| EXE-041 | `eunoia` CLI commands | `MERGE` | New `src/ai_context_builder/cli/eunoia.py` Click group; keep `prepare-ai-context` untouched. |
| EXE-042 | EPOS repo README and structure | `MERGE` | Run `eunoia init` in `00-Eunoia-Portfolio-OS`; do not create a separate populator. |
| EXE-043 | Integration/property/CLI tests | `MERGE` | Add Core/bridge/CLI tests to `tests/`; reuse existing fixtures. |
| EXE-044 | Documentation and migration guide | `MERGE` | Extend existing `README.md`/`docs/`; add `docs/migration.md`, `CONTRIBUTING.md`. |

---

## 11. Final Numbers

| Metric | Count |
|--------|-------|
| Total EXE tasks audited | 44 |
| `IMPLEMENT` | 24 |
| `REUSE` | 0 |
| `MERGE` | 20 |
| `REMOVE` (within EXE set) | 0 |
| Out-of-scope/removed components (non-EXE) | 22 |
| Top-level repository/package boundaries avoided | 6 |
| Conceptual sub-package directories avoided | 16 |
| Existing AICB source files not rebuilt | 39 |
| Existing AICB classes not reimplemented | 65 |
| Estimated engineering hours saved by reuse | ~1,200 h |
| Phase 1 remaining implementation effort | ~1,145 h |

*Savings estimate derived from `06_EXISTING_ASSETS.md` and the AICB/EPOS audits: ~600 h for scanning/detection/parsing/extraction, ~300 h for generators/output templates, ~100 h for CLI/config/orchestration, and ~200+ h for EPOS governance/domain model definitions that do not need to be re-specified in code.*

---

## 12. FINAL GO / NO GO Decision

**GO.**

The project is implementation-ready. The architecture is frozen, the codebase and governance repository have been audited, and every `EXE-001`–`EXE-044` task has a clear `IMPLEMENT`/`MERGE` classification. No existing AICB runtime capability is rebuilt; existing detectors, extractors, generators, orchestrator, and CLI are reused or extended. EPOS governance canon is reused as the source of truth and is not rewritten. Out-of-scope future modules (memory engine, knowledge graph, gateway, agent, dashboard, SaaS, MCP, external integrations) remain excluded. All new code is scoped to the existing `ai-context-builder` repository; no new repositories or separate packages are required.

**No further planning sessions are required. Coding may begin immediately.**

---

*End of 01_IMPLEMENTATION_AUDIT.md*
