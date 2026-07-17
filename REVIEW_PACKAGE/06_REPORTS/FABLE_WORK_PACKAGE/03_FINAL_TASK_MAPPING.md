# Eunoia Intelligence Pipeline — Final Task Mapping

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Implementation-ready tasks rewritten to fit the existing `ai-context-builder` repository. Every task is executable immediately, with concrete existing classes and files.

---

## 1. Task Legend

| Field | Meaning |
|-------|---------|
| **Priority** | P0 (critical), P1 (high value), P2 (enhancement) |
| **Dependencies** | Other tasks or existing AICB modules that must be in place first |
| **Implementation Location** | Existing directory or new file inside `ai-context-builder` |
| **Existing Classes** | Classes to reuse or extend |
| **Files to Modify** | Existing files that will be edited |
| **Required Tests** | Unit, integration, or property tests |
| **Expected Output** | Tangible artifact produced by the task |

---

## 2. P0 — Critical Path Tasks

### TASK-001 — Add EPOS Domain Entities to AICB

- **Priority:** P0
- **Dependencies:** None
- **Acceptance Criteria:**
  1. `Record`, `Identity`, `Reference`, `Pointer`, `Evidence`, `ConfidenceLevel`, `TrustDomain`, `ContextBundle`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord`, and `Event` are defined.
  2. `Record` base class supports `id`, `status` (`PROPOSED`/`RATIFIED`/`REJECTED`/`SUPERSEDED`), `proposed_by`, `proposed_at`, `confirmed_by`, `confirmed_at`, `supersedes`, `superseded_by`, `trust_domain`, `proposed_authority_tier`.
  3. Existing `Evidence` dataclass is extended to include `pointer` and `reference` fields.
- **Implementation Location:** `src/ai_context_builder/domain/entities.py`
- **Existing Classes:** `ConfidenceLevel`, `Evidence`, `DecisionRecord`, `KnowledgeContext`, `DomainConcept`, `Project`, `GeneratedOutput`, `ScanState`
- **Files to Modify:**
  - `src/ai_context_builder/domain/entities.py`
- **Required Tests:**
  - `test_record_lifecycle`
  - `test_identity_formats`
  - `test_reference_pointer_models`
- **Expected Output:** Extended `entities.py` with EPOS-compatible dataclasses.

### TASK-002 — Add Core Runtime Interfaces

- **Priority:** P0
- **Dependencies:** TASK-001
- **Acceptance Criteria:**
  1. `IRecordStore`, `IIdentityAllocator`, `IReferenceResolver`, `ITrustFilter`, `IEventLogger` are defined.
  2. Existing `IFileSystemReader`, `IGitReader`, `ILanguageDetector`, `IDependencyParser`, `IDocumentationDetector`, `IOutputGenerator` remain unchanged.
- **Implementation Location:** `src/ai_context_builder/domain/interfaces.py`
- **Existing Classes:** `IFileSystemReader`, `IGitReader`, `ILanguageDetector`, `IDependencyParser`, `IDocumentationDetector`, `IOutputGenerator`
- **Files to Modify:**
  - `src/ai_context_builder/domain/interfaces.py`
- **Required Tests:**
  - `test_core_interfaces`
- **Expected Output:** `interfaces.py` with Core runtime ABCs.

### TASK-003 — Implement Identity Allocator

- **Priority:** P0
- **Dependencies:** TASK-001, TASK-002
- **Acceptance Criteria:**
  1. Allocates `KB-YYYY-MM-DD-NNN`, `DL-YYYY-MM-DD-NNNN`, `REG-[TYPE]-[SHORT-NAME]`, `SES-YYYY-MM-DD-NNN`, `CTX-YYYY-MM-DD-NNN`, `EVT-YYYY-MM-DD-NNN`, `AGT-YYYY-MM-DD-NNN`.
  2. Collision detection across workspace.
  3. Stable re-run produces identical IDs for identical inputs.
- **Implementation Location:** `src/ai_context_builder/core/identity.py`
- **Existing Classes:** None
- **Files to Modify:**
  - New `src/ai_context_builder/core/identity.py`
- **Required Tests:**
  - `test_id_allocator_all_prefixes`
  - `test_id_collision_detection`
  - `test_id_stable_rerun`
- **Expected Output:** `IdentityAllocator` class and `tests/test_core_identity.py`.

### TASK-004 — Implement Core Record Store

- **Priority:** P0
- **Dependencies:** TASK-001, TASK-002
- **Acceptance Criteria:**
  1. Read/write EPOS Markdown records with YAML frontmatter.
  2. Append-only: never edits existing files.
  3. Supersession creates a new file with `supersedes` and updates old record with `superseded_by`.
- **Implementation Location:** `src/ai_context_builder/core/store.py`
- **Existing Classes:** None
- **Files to Modify:**
  - New `src/ai_context_builder/core/store.py`
  - New `src/ai_context_builder/core/__init__.py`
- **Required Tests:**
  - `test_store_append_only`
  - `test_store_supersession`
  - `test_store_read_record`
- **Expected Output:** `CoreRecordStore` class and tests.

### TASK-005 — Implement Reference & Pointer Resolver

- **Priority:** P0
- **Dependencies:** TASK-001, TASK-004
- **Acceptance Criteria:**
  1. Resolve `Reference` targets against `CoreRecordStore`.
  2. Resolve `Pointer` targets against file path + line range + commit.
  3. Detect broken references and pointers.
- **Implementation Location:** `src/ai_context_builder/core/references.py`
- **Existing Classes:** None
- **Files to Modify:**
  - New `src/ai_context_builder/core/references.py`
- **Required Tests:**
  - `test_reference_resolution`
  - `test_pointer_resolution`
  - `test_broken_reference_detection`
- **Expected Output:** `ReferenceResolver` class and tests.

### TASK-006 — Implement Trust Domain Filter

- **Priority:** P0
- **Dependencies:** TASK-001
- **Acceptance Criteria:**
  1. `TrustDomain` enum (`public`, `internal`, `restricted`, `ai_ready`).
  2. Filter records/files by session trust domain.
  3. Context bundle excludes out-of-domain records.
- **Implementation Location:** `src/ai_context_builder/core/trust.py`
- **Existing Classes:** None
- **Files to Modify:**
  - New `src/ai_context_builder/core/trust.py`
- **Required Tests:**
  - `test_trust_domain_filter`
  - `test_context_bundle_trust_domain`
- **Expected Output:** `TrustFilter` class and tests.

### TASK-007 — Implement Event Logger

- **Priority:** P0
- **Dependencies:** TASK-001, TASK-004
- **Acceptance Criteria:**
  1. Append `EVT-YYYY-MM-DD-NNN` events with type, severity, timestamp, record ID.
  2. Events are never edited.
- **Implementation Location:** `src/ai_context_builder/core/events.py`
- **Existing Classes:** None
- **Files to Modify:**
  - New `src/ai_context_builder/core/events.py`
- **Required Tests:**
  - `test_event_logger_append`
  - `test_event_immutability`
- **Expected Output:** `EventLogger` class and tests.

### TASK-008 — Implement Validation Gate

- **Priority:** P0
- **Dependencies:** TASK-003, TASK-004, TASK-005, TASK-006
- **Acceptance Criteria:**
  1. Validate ID format, reference integrity, trust domain, authority tier, evidence, and schema.
  2. Failures produce `ERROR` events and block write.
  3. `VALIDATION_REPORT.md` generated per run.
- **Implementation Location:** `src/ai_context_builder/core/validation.py`
- **Existing Classes:** `CoreRecordStore`, `ReferenceResolver`, `TrustFilter`, `EventLogger`, `IdentityAllocator`
- **Files to Modify:**
  - New `src/ai_context_builder/core/validation.py`
- **Required Tests:**
  - `test_validation_blocks_broken_reference`
  - `test_validation_passes_complete_proposal`
- **Expected Output:** `ValidationGate` class and tests.

### TASK-009 — Extend `KnowledgeExtractor` for Governance

- **Priority:** P0
- **Dependencies:** TASK-001, TASK-006
- **Acceptance Criteria:**
  1. Every extracted decision/knowledge entry has `proposed_authority_tier`, `proposed_by`, `proposed_at`, `status: PROPOSED`.
  2. AI agent is `participant`, not `principal`.
  3. No `RATIFIED` status is emitted.
- **Implementation Location:** `src/ai_context_builder/application/knowledge/extractor.py`
- **Existing Classes:** `KnowledgeExtractor`, `KnowledgeContext`, `DecisionRecord`, `Evidence`, `ConfidenceLevel`
- **Files to Modify:**
  - `src/ai_context_builder/application/knowledge/extractor.py`
- **Required Tests:**
  - `test_governance_filter_no_ratified`
  - `test_knowledge_extractor_proposed_fields`
- **Expected Output:** `KnowledgeExtractor` emits governed `KnowledgeContext`.

### TASK-010 — Extend `KnowledgeExtractor` for Hybrid Decision & Mission/Vision

- **Priority:** P0
- **Dependencies:** TASK-009
- **Acceptance Criteria:**
  1. ADR parser handles MADR, Nygard, and lightweight decision-log formats.
  2. Mission/vision extracted from explicit sections, frontmatter, and fallback paragraph.
  3. Optional LLM stage only extracts and proposes; never ratifies.
- **Implementation Location:** `src/ai_context_builder/application/knowledge/extractor.py`
- **Existing Classes:** `KnowledgeExtractor`, `_parse_adr`, `_extract_vision_mission`
- **Files to Modify:**
  - `src/ai_context_builder/application/knowledge/extractor.py`
- **Required Tests:**
  - `test_adr_madr_format`
  - `test_adr_nygard_format`
  - `test_mission_vision_multi_source`
- **Expected Output:** `KnowledgeContext` populated with high-recall mission, vision, and decisions.

### TASK-011 — Implement Proposal Builder

- **Priority:** P0
- **Dependencies:** TASK-003, TASK-009, TASK-010
- **Acceptance Criteria:**
  1. Convert `KnowledgeContext` into `proposals/` directory with Markdown frontmatter.
  2. Each proposal has `id`, `replaces`, `references`, `status: PROPOSED`.
  3. Supersession candidates linked to predecessor.
- **Implementation Location:** `src/ai_context_builder/application/extraction/proposal_builder.py`
- **Existing Classes:** `KnowledgeExtractor`, `IdentityAllocator`, `ReferenceResolver`
- **Files to Modify:**
  - New `src/ai_context_builder/application/extraction/proposal_builder.py`
- **Required Tests:**
  - `test_proposal_builder_creates_proposals`
  - `test_supersession_link`
- **Expected Output:** `proposals/` directory in `ai-ready` output.

### TASK-012 — Implement Knowledge Bridge

- **Priority:** P0
- **Dependencies:** TASK-004, TASK-011
- **Acceptance Criteria:**
  1. Transform `KnowledgeContext` proposals into `proposals/knowledge/`.
  2. Emit `KB-...` proposals with `Evidence` references.
  3. Bridge sets `status: PROPOSED`.
- **Implementation Location:** `src/ai_context_builder/bridges/knowledge_bridge.py`
- **Existing Classes:** `KnowledgeContext`, `CoreRecordStore`, `IdentityAllocator`
- **Files to Modify:**
  - New `src/ai_context_builder/bridges/knowledge_bridge.py`
- **Required Tests:**
  - `test_knowledge_bridge_proposal`
  - `test_knowledge_bridge_status_proposed`
- **Expected Output:** `proposals/knowledge/KB-YYYY-MM-DD-NNN.md` files.

### TASK-013 — Implement Decision Bridge

- **Priority:** P0
- **Dependencies:** TASK-011, TASK-012
- **Acceptance Criteria:**
  1. Transform `DecisionRecord` into `Decision` proposal with tier, status, reason, tradeoffs, alternatives.
  2. Route to correct authority tier.
  3. `status: PROPOSED`.
- **Implementation Location:** `src/ai_context_builder/bridges/decision_bridge.py`
- **Existing Classes:** `DecisionRecord`, `CoreRecordStore`, `IdentityAllocator`
- **Files to Modify:**
  - New `src/ai_context_builder/bridges/decision_bridge.py`
- **Required Tests:**
  - `test_decision_bridge_transform`
  - `test_decision_bridge_status_proposed`
- **Expected Output:** `proposals/decisions/DL-YYYY-MM-DD-NNNN.md` files.

### TASK-014 — Implement `eunoia` CLI with `init`, `scan`, `propose`, `confirm`, `reject`, `context`, `review`

- **Priority:** P0
- **Dependencies:** TASK-004, TASK-011, TASK-012, TASK-013
- **Acceptance Criteria:**
  1. `eunoia init <workspace>` creates EPOS directory structure and README.
  2. `eunoia scan <path>` produces `ai-ready` and proposals.
  3. `eunoia confirm --id KB-...` appends `RATIFIED` to `knowledge/`.
  4. `eunoia reject --id KB-... --reason "..."` writes `REJECTED`.
  5. `eunoia context --session SES-...` produces `EunoiaContextBundle`.
  6. `eunoia review` produces weekly summary.
- **Implementation Location:** `src/ai_context_builder/cli/eunoia.py`
- **Existing Classes:** `Orchestrator`, `CoreRecordStore`, `SessionRecordService`, `ContextBundleBuilder`
- **Files to Modify:**
  - New `src/ai_context_builder/cli/eunoia.py`
  - `pyproject.toml` (add `eunoia` script entry)
- **Required Tests:**
  - `test_cli_init`
  - `test_cli_scan`
  - `test_cli_confirm`
  - `test_cli_context`
  - `test_cli_review`
- **Expected Output:** `eunoia` CLI command installed and functional.

### TASK-015 — Implement Confirmation Workflow

- **Priority:** P0
- **Dependencies:** TASK-004, TASK-014
- **Acceptance Criteria:**
  1. `eunoia confirm --id <ID>` reads `proposals/`, writes `RATIFIED` to `knowledge/` or `decisions/`, sets `confirmed_by` and `confirmed_at`.
  2. `eunoia reject --id <ID> --reason "..."` writes `REJECTED` with reason.
  3. Human is required in `confirmed_by`; AI cannot confirm.
- **Implementation Location:** `src/ai_context_builder/cli/eunoia.py` + `src/ai_context_builder/core/`
- **Existing Classes:** `CoreRecordStore`, `KnowledgeBaseService`, `DecisionLogService`, `EventLogger`
- **Files to Modify:**
  - `src/ai_context_builder/cli/eunoia.py`
  - `src/ai_context_builder/core/knowledge.py`
  - `src/ai_context_builder/core/decisions.py`
- **Required Tests:**
  - `test_confirm_ratifies`
  - `test_reject_records_reason`
  - `test_ai_cannot_confirm`
- **Expected Output:** Ratified records in `knowledge/` and `decisions/`.

### TASK-016 — Implement Session Record Service

- **Priority:** P0
- **Dependencies:** TASK-004, TASK-007
- **Acceptance Criteria:**
  1. Each `eunoia scan` creates `sessions/SES-YYYY-MM-DD-NNN.md`.
  2. Session record contains scan root, config, completed projects, failures, and session ID.
  3. Resume state derived from `sessions/` and `events/`.
- **Implementation Location:** `src/ai_context_builder/core/sessions.py`
- **Existing Classes:** `CoreRecordStore`, `EventLogger`
- **Files to Modify:**
  - New `src/ai_context_builder/core/sessions.py`
  - `src/ai_context_builder/application/orchestrator.py`
- **Required Tests:**
  - `test_session_record_created`
  - `test_resume_from_session_record`
- **Expected Output:** `sessions/SES-...` records and event logs.

### TASK-017 — Implement Registry Auto-Discovery

- **Priority:** P0
- **Dependencies:** TASK-003, TASK-004
- **Acceptance Criteria:**
  1. Scan discovers projects and emits `REG-REPO-...` or `REG-PROJECT-...` proposals.
  2. Each proposal includes owner, lifecycle state, and `Pointer` to repo root.
  3. Registry entries are created before knowledge/decision records reference them.
- **Implementation Location:** `src/ai_context_builder/application/scanner.py`
- **Existing Classes:** `ProjectScanner`, `FileSystemReader`, `GitReader`, `ManifestGenerator`
- **Files to Modify:**
  - `src/ai_context_builder/application/scanner.py`
  - `src/ai_context_builder/application/generators/manifest_generator.py`
- **Required Tests:**
  - `test_auto_discovery`
  - `test_registry_entry_before_reference`
- **Expected Output:** `proposals/registry/REG-REPO-...` and `REG-PROJECT-...` files.

### TASK-018 — Extend `Settings` for `eunoia-config` and Legacy Migration

- **Priority:** P0
- **Dependencies:** None
- **Acceptance Criteria:**
  1. `Settings.load` supports `eunoia-config.yaml` (workspace + project + CLI precedence).
  2. Legacy `ai_context_config.yaml` loads with deprecation warning and migration log.
  3. `eunoia scan` logs config as Session Record.
- **Implementation Location:** `src/ai_context_builder/config/settings.py`
- **Existing Classes:** `Settings`, `OutputConfig`, `ScanConfig`, `KnowledgeConfig`, `LogConfig`
- **Files to Modify:**
  - `src/ai_context_builder/config/settings.py`
- **Required Tests:**
  - `test_config_workspace_project_cli_precedence`
  - `test_legacy_config_migration`
- **Expected Output:** `Settings` with `eunoia` section and migration support.

### TASK-019 — Extend `Evidence` and `EvidenceIndexGenerator` for EPOS References

- **Priority:** P0
- **Dependencies:** TASK-001, TASK-005
- **Acceptance Criteria:**
  1. Every `KnowledgeContext` field has a corresponding `Evidence`.
  2. `Evidence` becomes `Reference` (record target) or `Pointer` (file/line/commit).
  3. `EVIDENCE_INDEX.md` lists resolvable evidence IDs.
- **Implementation Location:** `src/ai_context_builder/application/generators/evidence_index_generator.py`
- **Existing Classes:** `Evidence`, `EvidenceIndexGenerator`, `ReferenceResolver`
- **Files to Modify:**
  - `src/ai_context_builder/domain/entities.py`
  - `src/ai_context_builder/application/generators/evidence_index_generator.py`
- **Required Tests:**
  - `test_evidence_reference_records`
  - `test_evidence_pointer_line_range`
- **Expected Output:** `EVIDENCE_INDEX.md` with resolvable `Reference`/`Pointer` records.

### TASK-020 — Implement `EunoiaContextBundle` Builder

- **Priority:** P0
- **Dependencies:** TASK-001, TASK-004, TASK-006
- **Acceptance Criteria:**
  1. `EunoiaContextBundle` schema valid and bounded by size/token config.
  2. Bundle contains session metadata, relevant KB, decisions, registry, files, concepts, evidence, guardrails.
  3. Excludes records outside session trust domain.
- **Implementation Location:** `src/ai_context_builder/application/context/bundle.py`
- **Existing Classes:** `ContextBundle`, `CoreRecordStore`, `TrustFilter`
- **Files to Modify:**
  - New `src/ai_context_builder/application/context/bundle.py`
- **Required Tests:**
  - `test_context_bundle_schema`
  - `test_bundle_respects_trust_domain`
  - `test_bundle_bounded_size`
- **Expected Output:** `contexts/CTX-YYYY-MM-DD-NNN.json` and `.md`.

### TASK-021 — Implement Decision Log Service

- **Priority:** P0
- **Dependencies:** TASK-004
- **Acceptance Criteria:**
  1. Append `Decision` records to `decisions/DL-YYYY-MM-DD-NNNN.md`.
  2. Support `PROPOSED`, `RATIFIED`, `REJECTED`, `SUPERSEDED` statuses.
  3. Supersession links preserved.
- **Implementation Location:** `src/ai_context_builder/core/decisions.py`
- **Existing Classes:** `CoreRecordStore`, `Decision`
- **Files to Modify:**
  - New `src/ai_context_builder/core/decisions.py`
- **Required Tests:**
  - `test_decision_log_append`
  - `test_decision_supersession`
- **Expected Output:** `DecisionLogService` class and tests.

### TASK-022 — Implement Knowledge Base Service

- **Priority:** P0
- **Dependencies:** TASK-004
- **Acceptance Criteria:**
  1. Append `KnowledgeEntry` records to `knowledge/KB-YYYY-MM-DD-NNN.md`.
  2. Support `PROPOSED`, `RATIFIED`, `REJECTED`, `SUPERSEDED` statuses.
  3. Supersession links preserved.
- **Implementation Location:** `src/ai_context_builder/core/knowledge.py`
- **Existing Classes:** `CoreRecordStore`, `KnowledgeEntry`
- **Files to Modify:**
  - New `src/ai_context_builder/core/knowledge.py`
- **Required Tests:**
  - `test_knowledge_base_append`
  - `test_knowledge_supersession`
- **Expected Output:** `KnowledgeBaseService` class and tests.

### TASK-023 — Extend `Orchestrator` for Append-Only Output

- **Priority:** P0
- **Dependencies:** TASK-004, TASK-008, TASK-016
- **Acceptance Criteria:**
  1. `Orchestrator` writes new `ai-ready` versions with `supersedes` frontmatter.
  2. Old versions preserved.
  3. Writes only after `ValidationGate` passes.
- **Implementation Location:** `src/ai_context_builder/application/orchestrator.py`
- **Existing Classes:** `Orchestrator`, `GeneratedOutput`, `ValidationGate`, `SessionRecordService`
- **Files to Modify:**
  - `src/ai_context_builder/application/orchestrator.py`
- **Required Tests:**
  - `test_orchestrator_no_overwrite`
  - `test_orchestrator_supersedes`
- **Expected Output:** `generated/ai-ready/<project>/AI_CONTEXT.md` with version history.

---

## 3. P1 — High-Value Integration Tasks

### TASK-101 — Chunked Knowledge Extraction

- **Priority:** P1
- **Dependencies:** TASK-009
- **Acceptance Criteria:**
  1. Files > `max_file_size_kb` are read in chunks and summarized.
  2. Each chunk has a `Pointer` (path + line range).
  3. `Evidence` references the chunk, not the whole file.
- **Implementation Location:** `src/ai_context_builder/infrastructure/filesystem.py`
- **Existing Classes:** `FileSystemReader`, `FileInfo`
- **Files to Modify:**
  - `src/ai_context_builder/infrastructure/filesystem.py`
- **Required Tests:**
  - `test_large_file_chunking`
  - `test_chunk_pointers_resolve`
- **Expected Output:** `ai-ready` no longer truncates large documents; `EVIDENCE_INDEX.md` points to line ranges.

### TASK-102 — Implement Registry Service

- **Priority:** P1
- **Dependencies:** TASK-004
- **Acceptance Criteria:**
  1. Read/write `registry/REG-...` records.
  2. Support `Repository` and `Project` entity types.
  3. Enforce quality gate on required fields.
- **Implementation Location:** `src/ai_context_builder/core/registry.py`
- **Existing Classes:** `CoreRecordStore`, `RegistryEntity`
- **Files to Modify:**
  - New `src/ai_context_builder/core/registry.py`
- **Required Tests:**
  - `test_registry_service_read_write`
  - `test_registry_quality_gate`
- **Expected Output:** `RegistryService` class and tests.

### TASK-103 — Repository Identity and Canonical Alias Resolution

- **Priority:** P1
- **Dependencies:** TASK-003, TASK-102
- **Acceptance Criteria:**
  1. Repository identity derived from git remote URL + local path + `REG-` ID.
  2. Canonical aliases resolved by `IdentityAllocator`.
  3. Same repo at different paths yields same Registry ID.
- **Implementation Location:** `src/ai_context_builder/infrastructure/git_reader.py`
- **Existing Classes:** `GitReader`, `IdentityAllocator`
- **Files to Modify:**
  - `src/ai_context_builder/infrastructure/git_reader.py`
- **Required Tests:**
  - `test_repo_identity`
  - `test_alias_resolution`
- **Expected Output:** `GitInfo` extended with `canonical_id` and `aliases`.

### TASK-104 — Project Registry Enrichment

- **Priority:** P1
- **Dependencies:** TASK-102, TASK-103
- **Acceptance Criteria:**
  1. Registry entries include languages, frameworks, package managers, dependencies, owner.
  2. Quality gate rejects proposal missing required fields.
  3. Tech stack metadata written to `registry/REG-REPO-...`.
- **Implementation Location:** `src/ai_context_builder/application/generators/tech_stack_generator.py`
- **Existing Classes:** `TechStackGenerator`, `DependenciesGenerator`, `TechStack`, `DependencySet`
- **Files to Modify:**
  - `src/ai_context_builder/application/generators/tech_stack_generator.py`
  - `src/ai_context_builder/application/generators/dependencies_generator.py`
- **Required Tests:**
  - `test_registry_enrichment`
  - `test_registry_quality_gate`
- **Expected Output:** `registry/REG-REPO-...` with `tech_stack`, `dependencies`, `owner`.

### TASK-105 — Cross-Project Relationship Extraction

- **Priority:** P1
- **Dependencies:** TASK-102, TASK-104
- **Acceptance Criteria:**
  1. Cross-project map includes shared dependencies and inferred `depends-on`/`shares-tech`.
  2. Each relationship is a `Relationship` record between `REG-...` entities.
  3. Types from Governance Charter Section 4.3.
- **Implementation Location:** `src/ai_context_builder/application/generators/cross_project_map_generator.py`
- **Existing Classes:** `CrossProjectMapGenerator`, `DependencyParser`, `DependencySet`
- **Files to Modify:**
  - `src/ai_context_builder/application/generators/cross_project_map_generator.py`
- **Required Tests:**
  - `test_cross_project_relationships`
  - `test_relationship_registry`
- **Expected Output:** `CROSS_PROJECT_MAP.md` and `proposals/registry/REL-...` records.

### TASK-106 — Portfolio Index Aligned with Registry

- **Priority:** P1
- **Dependencies:** TASK-102, TASK-105
- **Acceptance Criteria:**
  1. `COMPANY_INDEX.md` lists only entities in active trust domain.
  2. Links to `REG-...` IDs instead of folder names.
  3. Maturity score uses Registry metadata.
- **Implementation Location:** `src/ai_context_builder/application/generators/company_index_generator.py`
- **Existing Classes:** `CompanyIndexGenerator`, `TrustFilter`, `RegistryService`
- **Files to Modify:**
  - `src/ai_context_builder/application/generators/company_index_generator.py`
- **Required Tests:**
  - `test_company_index_trust_domain`
  - `test_company_index_registry_links`
- **Expected Output:** `generated/ai-ready/COMPANY_INDEX.md` with canonical `REG-` references.

### TASK-107 — Concept Bridge

- **Priority:** P1
- **Dependencies:** TASK-012, TASK-110
- **Acceptance Criteria:**
  1. `DomainConcept` normalized to `KB` entries with `kind`, `description`, `source`, `confidence`.
  2. Duplicates against canonical glossary detected and merged.
  3. Concepts link to source `Pointer` and related `Registry` entities.
- **Implementation Location:** `src/ai_context_builder/bridges/concept_bridge.py`
- **Existing Classes:** `ConceptBridge` (new), `DomainConcept`, `KnowledgeBaseService`
- **Files to Modify:**
  - New `src/ai_context_builder/bridges/concept_bridge.py`
- **Required Tests:**
  - `test_concept_bridge`
  - `test_glossary_deduplication`
- **Expected Output:** `proposals/knowledge/KB-...` for concepts and `DOMAIN_MODEL.md` with canonical IDs.

### TASK-108 — Evidence Bridge

- **Priority:** P1
- **Dependencies:** TASK-005, TASK-019
- **Acceptance Criteria:**
  1. Each `Evidence` becomes `Reference` (record target) or `Pointer` (file/line/commit).
  2. Evidence records resolvable by `ReferenceResolver`.
  3. `EVIDENCE_INDEX.md` with evidence IDs.
- **Implementation Location:** `src/ai_context_builder/bridges/evidence_bridge.py`
- **Existing Classes:** `EvidenceBridge` (new), `Evidence`, `ReferenceResolver`
- **Files to Modify:**
  - New `src/ai_context_builder/bridges/evidence_bridge.py`
- **Required Tests:**
  - `test_evidence_to_reference`
  - `test_pointer_resolution`
- **Expected Output:** `references/` directory and `EVIDENCE_INDEX.md` with resolvable IDs.

### TASK-109 — Manifest Bridge

- **Priority:** P1
- **Dependencies:** TASK-017
- **Acceptance Criteria:**
  1. Create Registry entries from `MANIFEST.json`.
  2. Registry entries valid and `status: PROPOSED`.
  3. Include owner, lifecycle, tech stack.
- **Implementation Location:** `src/ai_context_builder/bridges/manifest_bridge.py`
- **Existing Classes:** `ManifestBridge` (new), `ManifestGenerator`, `RegistryService`
- **Files to Modify:**
  - New `src/ai_context_builder/bridges/manifest_bridge.py`
- **Required Tests:**
  - `test_manifest_bridge`
  - `test_manifest_registry_valid`
- **Expected Output:** `proposals/registry/REG-...` from `MANIFEST.json`.

### TASK-110 — Typed Entity Extraction

- **Priority:** P1
- **Dependencies:** TASK-010
- **Acceptance Criteria:**
  1. Entities typed `entity|product|service|role|concept|term`.
  2. Entities canonicalized against existing Registry/KB.
  3. Ambiguous entities flagged `LOW` confidence.
- **Implementation Location:** `src/ai_context_builder/application/knowledge/extractor.py`
- **Existing Classes:** `KnowledgeExtractor`, `DomainConcept`, `DomainModelGenerator`
- **Files to Modify:**
  - `src/ai_context_builder/application/knowledge/extractor.py`
  - `src/ai_context_builder/application/generators/domain_model_generator.py`
- **Required Tests:**
  - `test_typed_entity_extraction`
  - `test_entity_canonicalization`
- **Expected Output:** `DOMAIN_MODEL.md` with typed, canonicalized entities and `REG-` references.

### TASK-111 — Entity Relationship Extraction

- **Priority:** P1
- **Dependencies:** TASK-110, TASK-105
- **Acceptance Criteria:**
  1. Relationships inferred from `ARCHITECTURE.md`, `DOMAIN_MODEL.md`, dependency manifests.
  2. Relationship types include `depends-on`, `composes`, `uses`, `owns`, `references`.
  3. Each relationship has source evidence and `Pointer`.
- **Implementation Location:** `src/ai_context_builder/application/generators/domain_model_generator.py`
- **Existing Classes:** `DomainModelGenerator`, `KnowledgeExtractor`
- **Files to Modify:**
  - `src/ai_context_builder/application/generators/domain_model_generator.py`
- **Required Tests:**
  - `test_relationship_extraction`
  - `test_relationship_evidence`
- **Expected Output:** `DOMAIN_MODEL.md` relationships section and `proposals/registry/REL-...` records.

### TASK-112 — Duplicate Detection and Canonical Object Generation

- **Priority:** P1
- **Dependencies:** TASK-003, TASK-110
- **Acceptance Criteria:**
  1. Identical entities/concepts/decisions merged with canonical ID.
  2. Duplicate detection uses name, kind, source, and semantic fingerprint.
  3. Duplicates produce `duplicate-of`/`replaces` reference.
- **Implementation Location:** `src/ai_context_builder/application/extraction/deduplicator.py`
- **Existing Classes:** `Deduplicator` (new), `IdentityAllocator`
- **Files to Modify:**
  - New `src/ai_context_builder/application/extraction/deduplicator.py`
- **Required Tests:**
  - `test_duplicate_detection`
  - `test_canonical_object_generation`
- **Expected Output:** `generated/ai-ready/<project>/CANONICAL_OBJECTS.md` and merged proposals.

### TASK-113 — Broken Reference / Pointer Detection and Repair

- **Priority:** P1
- **Dependencies:** TASK-005, TASK-008
- **Acceptance Criteria:**
  1. Detect broken `Reference` (missing record) and `Pointer` (missing file).
  2. Report as `EVT-...` with severity.
  3. Propose repair record or deprecation.
- **Implementation Location:** `src/ai_context_builder/core/references.py`
- **Existing Classes:** `ReferenceResolver`, `EventLogger`
- **Files to Modify:**
  - `src/ai_context_builder/core/references.py`
- **Required Tests:**
  - `test_broken_reference_detection`
  - `test_broken_pointer_detection`
- **Expected Output:** `audit/REFERENCES.md` report and `events/EVT-...`.

### TASK-114 — Portfolio Bridge

- **Priority:** P1
- **Dependencies:** TASK-105, TASK-109
- **Acceptance Criteria:**
  1. Update Registry relationships from `CROSS_PROJECT_MAP.md`.
  2. Relationships are valid.
  3. `status: PROPOSED`.
- **Implementation Location:** `src/ai_context_builder/bridges/portfolio_bridge.py`
- **Existing Classes:** `PortfolioBridge` (new), `CrossProjectMapGenerator`, `RegistryService`
- **Files to Modify:**
  - New `src/ai_context_builder/bridges/portfolio_bridge.py`
- **Required Tests:**
  - `test_portfolio_bridge`
  - `test_portfolio_relationships_valid`
- **Expected Output:** `proposals/registry/REL-...` records from cross-project map.

---

## 4. P2 — Enhancement Tasks

### TASK-201 — Project-Level `eunoia-config` Overrides

- **Priority:** P2
- **Dependencies:** TASK-018
- **Acceptance Criteria:**
  1. Project-level `eunoia-config.yaml` overrides workspace defaults.
  2. Overrides logged in Session Record.
  3. CLI `--config` overrides everything.
- **Implementation Location:** `src/ai_context_builder/config/settings.py`
- **Existing Classes:** `Settings`
- **Files to Modify:**
  - `src/ai_context_builder/config/settings.py`
- **Required Tests:**
  - `test_project_config_override`
  - `test_config_precedence`
- **Expected Output:** `eunoia-config` supports workspace + project + CLI levels.

### TASK-202 — Detector / Generator Plugin API

- **Priority:** P2
- **Dependencies:** TASK-002, TASK-014
- **Acceptance Criteria:**
  1. Custom detectors/generators loaded via entry points or `plugins/` directory.
  2. Plugin API matches existing `IFileSystemReader`, `IDocumentationDetector`, `IOutputGenerator`.
  3. CLI `eunoia plugin list` and `eunoia plugin load` work.
- **Implementation Location:** `src/ai_context_builder/application/plugins.py`
- **Existing Classes:** `IFileSystemReader`, `IDocumentationDetector`, `IOutputGenerator`
- **Files to Modify:**
  - New `src/ai_context_builder/application/plugins.py`
  - `src/ai_context_builder/cli/eunoia.py`
- **Required Tests:**
  - `test_custom_detector`
  - `test_custom_generator`
  - `test_plugin_list_load`
- **Expected Output:** `plugins/` directory support and `eunoia plugin` commands.

### TASK-203 — Keep `prepare-ai-context` Unchanged

- **Priority:** P2
- **Dependencies:** None
- **Acceptance Criteria:**
  1. `prepare-ai-context` still works as before.
  2. Diff test against baseline passes.
  3. Entry point remains in `pyproject.toml`.
- **Implementation Location:** `src/ai_context_builder/cli.py`
- **Existing Classes:** `main`
- **Files to Modify:**
  - None
- **Required Tests:**
  - `test_prepare_ai_context_baseline`
- **Expected Output:** Existing CLI unchanged.

---

## 5. Implementation Order

1. **Foundation:** TASK-001, TASK-002, TASK-003, TASK-004, TASK-005, TASK-006, TASK-007, TASK-008
2. **Extraction:** TASK-009, TASK-010, TASK-011, TASK-019, TASK-101, TASK-110, TASK-111, TASK-112
3. **Bridges & Core Services:** TASK-012, TASK-013, TASK-107, TASK-108, TASK-109, TASK-114, TASK-021, TASK-022, TASK-102
4. **Registry & Context:** TASK-017, TASK-018, TASK-103, TASK-104, TASK-105, TASK-106, TASK-020
5. **CLI & Workflow:** TASK-014, TASK-015, TASK-016, TASK-023, TASK-201, TASK-202

---

*End of 03_FINAL_TASK_MAPPING.md*
