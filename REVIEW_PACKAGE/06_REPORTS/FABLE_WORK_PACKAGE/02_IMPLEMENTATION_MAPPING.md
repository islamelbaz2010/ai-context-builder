# Eunoia Intelligence Pipeline — Implementation Mapping

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Concrete mapping of every planned task to the current `ai-context-builder` repository. No generic answers; each row maps to existing directories, files, and classes.

---

## 1. Mapping Convention

- **Existing directory:** A directory that already exists in `ai-context-builder`.
- **Existing file:** A file that already exists and must be modified.
- **Existing class:** The class to extend or reuse.
- **Modification required:** The exact change needed.
- **Estimated effort:** Refined hours for the integration in the existing repository.

---

## 2. Core Domain & Shared Capabilities

| Task | Existing Directory | Existing File | Existing Class | Modification Required | Estimated Effort |
|------|-------------------|---------------|----------------|----------------------|-----------------|
| Add EPOS domain types (Record, Identity, Reference, Pointer, Evidence, ConfidenceLevel, TrustDomain, ContextBundle, RegistryEntity, Decision, KnowledgeEntry, SessionRecord) | `src/ai_context_builder/domain/` | `src/ai_context_builder/domain/entities.py` | `ConfidenceLevel`, `Evidence`, `DecisionRecord`, `KnowledgeContext`, `DomainConcept`, `Project`, `GeneratedOutput`, `ScanState` | Extend dataclasses; add `Identity`, `Reference`, `Pointer`, `TrustDomain`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord`, `ContextBundle`, `Record` base class. Add `proposed_authority_tier`, `proposed_by`, `proposed_at`, `status` to extracted records. | 20h |
| Add `IRecordStore`, `IIdentityAllocator`, `IReferenceResolver`, `ITrustFilter` interfaces | `src/ai_context_builder/domain/` | `src/ai_context_builder/domain/interfaces.py` | `IFileSystemReader`, `IGitReader`, `ILanguageDetector`, `IDependencyParser`, `IDocumentationDetector`, `IOutputGenerator` | Add abstract base classes for Core runtime interfaces. | 6h |

---

## 3. Core Runtime Modules

| Task | Existing Directory | Existing File | Existing Class | Modification Required | Estimated Effort |
|------|-------------------|---------------|----------------|----------------------|-----------------|
| Implement identity allocation (`eunoia-identity`) | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/identity.py` | `IdentityAllocator` (new) | Implement `allocate(prefix, date, slug, sequence)` for `KB-`, `DL-`, `REG-`, `SES-`, `CTX-`, `EVT-`, `AGT-`; collision detection; stable re-run via content hash seed. | 20h |
| Implement reference/pointer resolution (`eunoia-references`) | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/references.py` | `ReferenceResolver` (new) | Implement `Reference` and `Pointer` dataclasses; validate target record or file existence; detect broken links; support line ranges and commit hashes. | 25h |
| Implement trust-domain filtering (`eunoia-trust`) | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/trust.py` | `TrustFilter` (new) | Implement `TrustDomain` enum; `filter_records(records, session_trust_domain)`; reject cross-domain reads and writes. | 15h |
| Implement append-only event log (`eunoia-events`) | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/events.py` | `EventLogger` (new) | Append `EVT-YYYY-MM-DD-NNN.json`/`events.log` with timestamp, type, severity, record ID. | 10h |
| Implement Core record store (`eunoia-core`) | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/store.py` | `CoreRecordStore` (new) | Read/write EPOS Markdown records with frontmatter; enforce append-only, supersession with `supersedes`/`superseded_by`, and immutability. | 30h |
| Implement validation gate (`eunoia-core` validation) | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/validation.py` | `ValidationGate` (new) | Validate ID format, reference integrity, trust domain, authority tier, evidence, schema. | 25h |
| Implement session record service | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/sessions.py` | `SessionRecordService` (new) | Wrap `CoreRecordStore` to write `sessions/SES-...` records from `Orchestrator` runs. | 12h |
| Implement registry service | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/registry.py` | `RegistryService` (new) | Wrap `CoreRecordStore` to read/write `registry/REG-...` records. | 12h |
| Implement decision-log service | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/decisions.py` | `DecisionLogService` (new) | Wrap `CoreRecordStore` to read/write `decisions/DL-...` records. | 10h |
| Implement knowledge-base service | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/knowledge.py` | `KnowledgeBaseService` (new) | Wrap `CoreRecordStore` to read/write `knowledge/KB-...` records. | 10h |
| Implement notification service | `src/ai_context_builder/core/` | New `src/ai_context_builder/core/notifications.py` | `NotificationService` (new) | Notify authority principals of pending proposals; write to event log. | 10h |

---

## 4. Extraction Pipeline

| Task | Existing Directory | Existing File | Existing Class | Modification Required | Estimated Effort |
|------|-------------------|---------------|----------------|----------------------|-----------------|
| PIPE-001 Governance-aware extraction | `src/ai_context_builder/application/knowledge/` | `src/ai_context_builder/application/knowledge/extractor.py` | `KnowledgeExtractor` | Add `GovernanceFilter` mixin; set `proposed_authority_tier`, `proposed_by="eunoia-context-engine"`, `proposed_at`, `status="PROPOSED"`; never emit `RATIFIED`. | 20h |
| PIPE-002 Hybrid decision / mission / vision extractor | `src/ai_context_builder/application/knowledge/` | `src/ai_context_builder/application/knowledge/extractor.py` | `KnowledgeExtractor`, `_parse_adr`, `_extract_vision_mission` | Add MADR and Nygard ADR templates; parse `status`, `deciders`, `context`, `consequences`; add frontmatter support; optional LLM stage only proposes. | 45h |
| PIPE-003 Identity, reference, and supersession pipeline | `src/ai_context_builder/application/extraction/` | New `src/ai_context_builder/application/extraction/proposal_builder.py` | `ProposalBuilder` (new) | Build `proposals/` from `KnowledgeContext`; allocate temp IDs via `IdentityAllocator`; detect supersession by title/concept similarity; add `references` frontmatter. | 35h |
| PIPE-005 EPOS ID assignment | `src/ai_context_builder/core/` | `src/ai_context_builder/core/identity.py` | `IdentityAllocator` | Expose `allocate_kb`, `allocate_dl`, `allocate_reg`, `allocate_ses`, `allocate_ctx`, `allocate_evt` methods. | 15h |
| PIPE-022 Multi-source mission & vision extraction | `src/ai_context_builder/application/knowledge/` | `src/ai_context_builder/application/knowledge/extractor.py` | `KnowledgeExtractor._extract_vision_mission`, `_extract_from_readme`, `_fallback_from_readme` | Add `MISSION.md`, `VISION.md`, `BUSINESS.md`, governance docs, and `package.json`/`pyproject.toml` description fields as sources; merge statements with highest confidence. | 30h |
| PIPE-023 Typed entity extraction | `src/ai_context_builder/application/knowledge/` | `src/ai_context_builder/application/knowledge/extractor.py` | `KnowledgeExtractor._extract_glossary`, `_extract_specification`, `_extract_governance` | Expand `DomainConcept.kind` inference to `entity|product|service|role|concept|term`; canonicalize against registry. | 25h |
| PIPE-024 Entity relationship extraction | `src/ai_context_builder/application/generators/` | `src/ai_context_builder/application/generators/domain_model_generator.py` | `DomainModelGenerator` | Parse `ARCHITECTURE.md` and `DOMAIN_MODEL.md` for dependency/ownership language; emit `Relationship` records with `depends-on`, `composes`, `uses`, `owns`, `references`. | 30h |
| PIPE-013 Domain model / glossary → KB bridge | `src/ai_context_builder/bridges/` | New `src/ai_context_builder/bridges/concept_bridge.py` | `ConceptBridge` (new) | Transform `DomainConcept` list into `proposals/knowledge/KB-...` records with `kind`, `description`, `source`, `confidence`. | 15h |
| PIPE-014 Evidence-to-reference / pointer normalization | `src/ai_context_builder/bridges/` | New `src/ai_context_builder/bridges/evidence_bridge.py` | `EvidenceBridge` (new) | Convert `Evidence` to `Reference` (target KB/DL/REG record) or `Pointer` (file path + line range + commit). Write `references/` and `EVIDENCE_INDEX.md`. | 20h |
| PIPE-019 Duplicate detection and canonical objects | `src/ai_context_builder/application/extraction/` | New `src/ai_context_builder/application/extraction/deduplicator.py` | `Deduplicator` (new) | Compare name, kind, source, and semantic fingerprint; group duplicates; emit `CANONICAL_OBJECTS.md` with `duplicate-of`/`replaces` references. | 30h |
| PIPE-007 Chunked knowledge extraction | `src/ai_context_builder/infrastructure/` | `src/ai_context_builder/infrastructure/filesystem.py` | `FileSystemReader` | Extend `read_file_info` to split large files into chunks, summarize each chunk, and return `Pointer` with line range. | 25h |
| PIPE-017 Trust-domain filtering | `src/ai_context_builder/core/` | `src/ai_context_builder/core/trust.py` | `TrustFilter` | Filter `KnowledgeDocument` and records during extraction; tag proposals with `trust_domain`. | 20h |

---

## 5. Registry & Portfolio

| Task | Existing Directory | Existing File | Existing Class | Modification Required | Estimated Effort |
|------|-------------------|---------------|----------------|----------------------|-----------------|
| PIPE-009 Registry auto-discovery | `src/ai_context_builder/application/` | `src/ai_context_builder/application/scanner.py` | `ProjectScanner`, `FileSystemReader` | After scanning, emit `REG-REPO-...`/`REG-PROJECT-...` proposals before knowledge/decision records. | 25h |
| PIPE-025 Repository identity and alias resolution | `src/ai_context_builder/infrastructure/` | `src/ai_context_builder/infrastructure/git_reader.py` | `GitReader` | Extend to derive canonical remote slug, local path, and `REG-` ID; resolve aliases via `IdentityAllocator`. | 20h |
| PIPE-020 Project registry enrichment | `src/ai_context_builder/application/generators/` | `src/ai_context_builder/application/generators/tech_stack_generator.py`, `src/ai_context_builder/application/generators/dependencies_generator.py` | `TechStackGenerator`, `DependenciesGenerator` | Write `registry/REG-REPO-...` files with `tech_stack`, `dependencies`, `owner`, `lifecycle`. | 25h |
| PIPE-015 Cross-project relationship extraction | `src/ai_context_builder/application/generators/` | `src/ai_context_builder/application/generators/cross_project_map_generator.py` | `CrossProjectMapGenerator` | Compare `DependencySet` across projects; infer `depends-on`/`shares-tech`; emit `registry/REL-...` records. | 30h |
| PIPE-016 Portfolio index aligned with registry | `src/ai_context_builder/application/generators/` | `src/ai_context_builder/application/generators/company_index_generator.py` | `CompanyIndexGenerator` | Use `REG-...` IDs instead of folder names; filter by `TrustFilter`; include maturity score. | 20h |
| PIPE-010 Governed `eunoia-config` migration | `src/ai_context_builder/config/` | `src/ai_context_builder/config/settings.py` | `Settings` | Add `eunoia` section; load `eunoia-config.yaml` with workspace + project + CLI precedence; migrate legacy `ai_context_config.yaml` and emit deprecation warning. | 20h |

---

## 6. Context Bundle & Output

| Task | Existing Directory | Existing File | Existing Class | Modification Required | Estimated Effort |
|------|-------------------|---------------|----------------|----------------------|-----------------|
| PIPE-006 Task-scoped context bundle and relevance | `src/ai_context_builder/application/context/` | New `src/ai_context_builder/application/context/bundle.py` | `ContextBundleBuilder` (new) | Load records from `CoreRecordStore`; compute relevance from session task, trust domain, and canonical references; enforce size bound. | 35h |
| PIPE-027 `EunoiaContextBundle` generation | `src/ai_context_builder/application/context/` | `src/ai_context_builder/application/context/bundle.py` | `ContextBundleBuilder` | Serialize `EunoiaContextBundle` to `contexts/CTX-YYYY-MM-DD-NNN.json` and `.md` on `eunoia context --session SES-...`. | 15h |
| PIPE-018 Append-only ai-ready output | `src/ai_context_builder/application/` | `src/ai_context_builder/application/orchestrator.py` | `Orchestrator._generate_output` | Write new versions with `supersedes` frontmatter; never overwrite existing files; preserve old versions. | 20h |
| PIPE-021 Pre-publish validation | `src/ai_context_builder/core/` | `src/ai_context_builder/core/validation.py` | `ValidationGate` | Run before `Orchestrator` writes `ai-ready`; produce `VALIDATION_REPORT.md` and `EVT-...` on failure. | 25h |
| PIPE-026 Broken reference/pointer detection | `src/ai_context_builder/core/` | `src/ai_context_builder/core/references.py` | `ReferenceResolver` | Add integrity scan; report broken `Reference` (missing record) and `Pointer` (missing file) as `EVT-...` with severity; propose repair. | 20h |

---

## 7. Bridges & Confirmation Workflow

| Task | Existing Directory | Existing File | Existing Class | Modification Required | Estimated Effort |
|------|-------------------|---------------|----------------|----------------------|-----------------|
| PIPE-004 Proposal + confirmation workflow | `src/ai_context_builder/bridges/` + `src/ai_context_builder/cli/` | New `src/ai_context_builder/bridges/knowledge_bridge.py`, `src/ai_context_builder/bridges/decision_bridge.py`, `src/ai_context_builder/cli/eunoia.py` | `KnowledgeBridge`, `DecisionBridge`, `EunoiaCLI` | Bridges write `proposals/`; `eunoia confirm --id ...` appends `RATIFIED` to `knowledge/`/`decisions/`; `eunoia reject` writes `REJECTED` with reason. | 35h |
| PIPE-012 Decision extraction → decision log bridge | `src/ai_context_builder/bridges/` | New `src/ai_context_builder/bridges/decision_bridge.py` | `DecisionBridge` | Map `DecisionRecord` to `Decision` proposal (tier, status, reason, tradeoffs, alternatives). | 20h |
| PIPE-008 Session-record-driven resume | `src/ai_context_builder/application/` | `src/ai_context_builder/application/orchestrator.py` | `Orchestrator` | Replace `.ai_context_state.json` with `SessionRecordService` + `EventLogger`; resume from `sessions/` and `events/`. | 20h |
| PIPE-011 EPOS-aligned confidence model and evidence index | `src/ai_context_builder/domain/` + `src/ai_context_builder/application/generators/` | `src/ai_context_builder/domain/entities.py`, `src/ai_context_builder/application/generators/evidence_index_generator.py` | `ConfidenceLevel`, `Evidence`, `EvidenceIndexGenerator` | Map `ConfidenceLevel` to EPOS values; ensure every `KnowledgeContext` field has `Evidence`; emit `Reference`/`Pointer` records. | 25h |
| PIPE-003 / PIPE-005 Identity and reference pipeline | `src/ai_context_builder/application/extraction/` | `src/ai_context_builder/application/extraction/proposal_builder.py` | `ProposalBuilder` | Integrate `IdentityAllocator` and `ReferenceResolver` to tag proposals. | 10h |

---

## 8. CLI & Packaging

| Task | Existing Directory | Existing File | Existing Class | Modification Required | Estimated Effort |
|------|-------------------|---------------|----------------|----------------------|-----------------|
| Add `eunoia` CLI | `src/ai_context_builder/cli/` | New `src/ai_context_builder/cli/eunoia.py` | `EunoiaCLI` (new) | Add `init`, `scan`, `propose`, `confirm`, `context`, `review` commands; group with `click`. | 30h |
| Preserve `prepare-ai-context` | `src/ai_context_builder/` | `src/ai_context_builder/cli.py` | `main` | No changes; keep existing entry point in `pyproject.toml`. | 0h |
| Add `eunoia` entry point | `src/ai_context_builder/` | `pyproject.toml` | — | Add `eunoia = "ai_context_builder.cli_eunoia:main"` to `[project.scripts]`. | 1h |
| PIPE-028 Package as `eunoia-context-engine` | `src/ai_context_builder/` | `pyproject.toml` | `ai_context_builder` package | Keep package name; no rename. Provide optional import alias via `__init__.py` if desired. | 0h |
| PIPE-029 Project-level config overrides | `src/ai_context_builder/config/` | `src/ai_context_builder/config/settings.py` | `Settings.load` | Search workspace `eunoia-config.yaml`, then project `eunoia-config.yaml`, then CLI `--config`. | 12h |
| PIPE-030 Detector / generator plugin API | `src/ai_context_builder/application/` | `src/ai_context_builder/domain/interfaces.py`, new `src/ai_context_builder/application/plugins.py` | `IFileSystemReader`, `IDocumentationDetector`, `IOutputGenerator`, `PluginLoader` | Load entry points and `plugins/` directory; expose `eunoia plugin list/load`. | 25h |

---

## 9. Existing AICB Assets to Reuse Without Change

| Asset | Path | Why it is reused |
|-------|------|------------------|
| `FileSystemReader` | `src/ai_context_builder/infrastructure/filesystem.py` | Project discovery, ignore rules, file reading, and `FileInfo` already exist. |
| `GitReader` | `src/ai_context_builder/infrastructure/git_reader.py` | Git metadata extraction already exists. |
| `LanguageDetector` | `src/ai_context_builder/application/detectors/language_detector.py` | Language detection already exists. |
| `FrameworkDetector` | `src/ai_context_builder/application/detectors/framework_detector.py` | Framework detection already exists. |
| `PackageManagerDetector` | `src/ai_context_builder/application/detectors/package_manager_detector.py` | Package manager detection already exists. |
| `DocumentationDetector` | `src/ai_context_builder/application/detectors/doc_detector.py` | Knowledge document classification already exists. |
| `DependencyParser` | `src/ai_context_builder/application/detectors/dependency_parser.py` | Parses 10+ dependency formats already. |
| `KnowledgeExtractor` | `src/ai_context_builder/application/knowledge/extractor.py` | Mission, vision, decision, concept, evidence extraction already exists. |
| `Orchestrator` | `src/ai_context_builder/application/orchestrator.py` | Multi-project scan, resume state, and output generation already exist. |
| `ContextGenerator` | `src/ai_context_builder/application/generators/context_generator.py` | `AI_CONTEXT.md` generation already exists. |
| `ManifestGenerator` | `src/ai_context_builder/application/generators/manifest_generator.py` | `MANIFEST.json` generation already exists. |
| `TechStackGenerator` | `src/ai_context_builder/application/generators/tech_stack_generator.py` | `TECH_STACK.md` generation already exists. |
| `CompanyIndexGenerator` | `src/ai_context_builder/application/generators/company_index_generator.py` | `COMPANY_INDEX.md` generation already exists. |
| `CrossProjectMapGenerator` | `src/ai_context_builder/application/generators/cross_project_map_generator.py` | Cross-project map generation already exists. |
| `DomainModelGenerator` | `src/ai_context_builder/application/generators/domain_model_generator.py` | `DOMAIN_MODEL.md` generation already exists. |
| `EvidenceIndexGenerator` | `src/ai_context_builder/application/generators/evidence_index_generator.py` | `EVIDENCE_INDEX.md` generation already exists. |
| `DecisionHistoryGenerator` | `src/ai_context_builder/application/generators/decision_history_generator.py` | `DECISION_HISTORY.md` generation already exists. |
| `KnowledgeSummaryGenerator` | `src/ai_context_builder/application/generators/knowledge_summary_generator.py` | `KNOWLEDGE_SUMMARY.md` generation already exists. |
| `TopKnowledgeSourcesGenerator` | `src/ai_context_builder/application/generators/top_knowledge_sources_generator.py` | `TOP_KNOWLEDGE_SOURCES.md` generation already exists. |
| `Archiver` | `src/ai_context_builder/infrastructure/archiver.py` | ZIP creation already exists. |
| `Settings` | `src/ai_context_builder/config/settings.py` | Config loading and migration already exist. |
| `pyproject.toml` | `pyproject.toml` | Package config already exists. |

---

## 10. Summary of New Modules (Inside `ai-context-builder`)

| New Module | Purpose | Estimated Effort |
|------------|---------|-----------------|
| `src/ai_context_builder/core/` | EPOS Core runtime, identity, references, trust, events, validation, store, services | 180h |
| `src/ai_context_builder/application/context/` | `EunoiaContextBundle` builder | 50h |
| `src/ai_context_builder/application/extraction/proposal_builder.py` | Proposal generation from `KnowledgeContext` | 35h |
| `src/ai_context_builder/application/extraction/deduplicator.py` | Duplicate detection and canonical objects | 30h |
| `src/ai_context_builder/bridges/` | Ingestion bridges (knowledge, decision, concept, evidence, manifest, portfolio) | 90h |
| `src/ai_context_builder/cli/eunoia.py` | `eunoia` CLI | 30h |
| `src/ai_context_builder/application/plugins.py` | Plugin loader | 25h |

**Total implementation effort in existing repository:** ~440h (core + new modules) + extensions to existing files.

---

*End of 02_IMPLEMENTATION_MAPPING.md*
