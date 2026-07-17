# Eunoia Intelligence Pipeline v1 — Product Backlog

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Convert every documented engineering weakness in the AI Context Builder (AICB) and EPOS integration into an executable, ordered task list for the Intelligence Pipeline sprint.

---

## 1. Backlog Philosophy

This backlog is derived from the findings in `docs/audits/AI_CONTEXT_BUILDER_AUDIT.md`, `docs/audits/EPOS_AUDIT.md`, `docs/audits/IMPLEMENTATION_PRIORITY.md`, and `docs/audits/REUSE_REPORT.md`.  
No architecture is redesigned; every task is a concrete fix, hardening step, or integration step for the pipeline that feeds EPOS and the future Company Brain.

Each task is implementation-ready and includes: **Priority**, **Estimated Effort**, **Dependencies**, **Acceptance Criteria**, **Implementation Location**, **Required Tests**, and **Expected Output**.

---

## 2. Engineering Weakness → Task Mapping

| # | Documented Weakness | Derived Task ID | Task Title |
|---|---------------------|-----------------|------------|
| 1 | AICB has no true governance awareness (authority tiers, immutability, decision status) | PIPE-001 | Governance-Aware Extraction Layer |
| 2 | Regex-only extraction misses complex ADRs and nuanced reasoning | PIPE-002 | Hybrid Decision / Mission / Vision Extractor |
| 3 | AICB output is a static snapshot; no references, supersession, or living memory | PIPE-003 | Identity, Reference and Supersession Pipeline |
| 4 | No human confirmation; every output is final | PIPE-004 | Proposal + Confirmation Workflow for Extracted Records |
| 5 | No cross-record identity; decisions cannot be linked across projects | PIPE-005 | EPOS ID Assignment for Extracted Records |
| 6 | Context selection uses fixed `EMBED_PRIORITY`; no task relevance | PIPE-006 | Task-Scoped Context Bundle and Relevance Scoring |
| 7 | File-size/content limits truncate large knowledge docs | PIPE-007 | Chunked Knowledge Extraction and Long-Document Handling |
| 8 | Resume state is local `.ai_context_state.json`; not a governance artifact | PIPE-008 | Session-Record-Driven Resume and Replay |
| 9 | No identity/portfolio model; AICB cannot map ownership or accountability | PIPE-009 | Registry Auto-Discovery and Project Identity |
| 10 | `ai_context_config.yaml` and `automation/build-ai-context` are ungoverned | PIPE-010 | Governed `eunoia-config` Migration and CLI Integration |
| 11 | `KnowledgeExtractor` confidence is coarse and not aligned with EPOS | PIPE-011 | EPOS-Aligned Confidence Model and Evidence Index |
| 12 | `DecisionRecord` status values are not mapped to EPOS lifecycle | PIPE-012 | Decision Extraction → EPOS Decision Log Bridge |
| 13 | Domain concepts / glossary are not normalized into canonical KB terms | PIPE-013 | Domain Model / Glossary → KB Concept Bridge |
| 14 | Evidence tracking is lightweight; not formal Reference/Pointer | PIPE-014 | Evidence-to-Reference / Pointer Normalization |
| 15 | Cross-project map is tech-only, not governance-relationship aware | PIPE-015 | Cross-Project Relationship Extraction and Registry Relationships |
| 16 | Company/Portfolio index is not aligned with EPOS portfolio view | PIPE-016 | Portfolio Index aligned with Registry and Trust Domains |
| 17 | No trust-domain controls on AICB output | PIPE-017 | Trust-Domain Filtering for Extraction and Context |
| 18 | AICB overwrites files; no append-only immutability | PIPE-018 | Append-Only Output and Immutable ai-ready Artifacts |
| 19 | No duplicate detection for entities, concepts, or decisions | PIPE-019 | Duplicate Detection and Canonical Object Generation |
| 20 | Project registry quality is low (no ownership, lifecycle, classification) | PIPE-020 | Project Registry Enrichment and Quality Gates |
| 21 | No validation before ai-ready is published | PIPE-021 | Pre-Publish Validation Pipeline |
| 22 | Mission / Vision extraction is brittle and single-source | PIPE-022 | Multi-Source Mission & Vision Extraction |
| 23 | Entity extraction does not distinguish products, services, roles, terms | PIPE-023 | Typed Entity Extraction and Canonicalization |
| 24 | Relationship extraction between entities is missing | PIPE-024 | Entity Relationship Extraction from Architecture Docs |
| 25 | No repository identity (projects are identified by folder name only) | PIPE-025 | Repository Identity and Canonical Alias Resolution |
| 26 | Broken references/pointers are not detected | PIPE-026 | Broken Reference / Pointer Detection and Repair |
| 27 | No session context bundle generation for `eunoia context` | PIPE-027 | `EunoiaContextBundle` Generation from Context Service |
| 28 | AI Context Builder is not packaged as `eunoia-context-engine` | PIPE-028 | Package and Rename AICB as `eunoia-context-engine` |
| 29 | Per-project config overrides are not supported | PIPE-029 | Project-Level `eunoia-config` Overrides |
| 30 | Plugin API for custom detectors/generators is not exposed | PIPE-030 | Detector / Generator Plugin API |

---

## 3. Tasks

### PIPE-001 — Governance-Aware Extraction Layer
- **Priority:** P0
- **Estimated Effort:** 40 hours
- **Dependencies:** `eunoia-domain`, `eunoia-governance` (read-only EPOS rules), `EPOS_GOVERNANCE_CHARTER_v1.1.md`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/extraction/governance_filter.py` (new); refactor `knowledge_extractor.py`
- **Acceptance Criteria:**
  1. Every extracted decision/knowledge entry is tagged with a proposed EPOS authority tier.
  2. AICB never assigns `RATIFIED` status; outputs are `PROPOSED`.
  3. AI agents are classified as `participant` not `principal` in metadata.
- **Required Tests:**
  - Unit: `test_governance_filter` with ADR, README, architecture doc inputs.
  - Integration: scan a repo containing `GOVERNANCE_CHARTER_v1.1.md` and assert no `RATIFIED` records.
- **Expected Output:** AICB extractors emit records with `proposed_authority_tier`, `proposed_by`, `proposed_at`, `status: PROPOSED`.

### PIPE-002 — Hybrid Decision / Mission / Vision Extractor
- **Priority:** P0
- **Estimated Effort:** 80 hours
- **Dependencies:** PIPE-001, optional LLM provider plugin (local or remote), `eunoia-config`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/extraction/hybrid_extractor.py` (new); extend `knowledge_extractor.py`
- **Acceptance Criteria:**
  1. ADR parser correctly handles MADR, Nygard, and lightweight decision-log formats.
  2. Mission/vision extracted from explicit sections, frontmatter, and fallback paragraph.
  3. Optional LLM stage is governed (no LLM ratifies; only extracts and proposes).
- **Required Tests:**
  - Golden tests against `tests/fixtures/decisions/adr-*`.
  - `test_mission_vision_extraction` with noisy, implicit, and missing inputs.
- **Expected Output:** `KnowledgeContext.mission`, `vision`, `decisions[]` populated with higher recall and explicit source span.

### PIPE-003 — Identity, Reference and Supersession Pipeline
- **Priority:** P0
- **Estimated Effort:** 60 hours
- **Dependencies:** `eunoia-identity`, `eunoia-references`, `eunoia-core`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/extraction/proposal_builder.py` (new); `eunoia-core` proposal queue
- **Acceptance Criteria:**
  1. Each extracted canonical candidate carries a temporary `EPOS` ID before confirmation.
  2. Supersession candidates are detected by title/concept similarity and linked to predecessor.
  3. References use `Reference` objects with target type and ID, not just file paths.
- **Required Tests:**
  - Property tests for append-only proposal queue.
  - `test_supersession_link` with two versions of the same decision.
- **Expected Output:** `generated/ai-ready/<project>/proposals/` directory containing Markdown with frontmatter including `id`, `replaces`, `references`, `status: PROPOSED`.

### PIPE-004 — Proposal + Confirmation Workflow for Extracted Records
- **Priority:** P0
- **Estimated Effort:** 50 hours
- **Dependencies:** PIPE-003, `knowledge-base-service`, `decision-log-service`, `notification-service`
- **Implementation Location:** `services/knowledge-bridge`, `services/decision-bridge`, `eunoia-core` proposal queue, `cli/eunoia/commands/confirm.py`
- **Acceptance Criteria:**
  1. Bridges create `PROPOSED` records in `proposals/`.
  2. `eunoia confirm --id KB-...` appends `RATIFIED` record in `knowledge/` or `decisions/`.
  3. Rejections are recorded with `REJECTED` status and reason.
- **Required Tests:**
  - End-to-end: `scan` → `propose` → `confirm` → verify `RATIFIED`.
  - `test_reject_proposal` with reason preserved.
- **Expected Output:** `eunoia confirm` and `eunoia reject` commands; ratified records in `knowledge/` and `decisions/`.

### PIPE-005 — EPOS ID Assignment for Extracted Records
- **Priority:** P0
- **Estimated Effort:** 40 hours
- **Dependencies:** `eunoia-identity`, `identifier-service`, `eunoia-config`
- **Implementation Location:** `libs/eunoia-identity/src/eunoia_identity/allocator.py`; `engines/context-engine/src/eunoia_context_engine/application/extraction/id_assignment.py`
- **Acceptance Criteria:**
  1. IDs follow Charter formats: `KB-YYYY-MM-DD-NNN`, `DL-YYYY-MM-DD-NNNN`, `SES-YYYY-MM-DD-NNN`, `REG-[TYPE]-[SHORT-NAME]`.
  2. Collision detection across the workspace.
  3. Stable re-run produces identical IDs for identical inputs.
- **Required Tests:**
  - `test_id_allocator` for all prefixes.
  - `test_collision_detection`.
- **Expected Output:** `identifier-service` endpoint; `AICB` uses `eunoia-identity` for every proposal.

### PIPE-006 — Task-Scoped Context Bundle and Relevance Scoring
- **Priority:** P0
- **Estimated Effort:** 60 hours
- **Dependencies:** `eunoia-context`, `context-service`, `EPOS_GOVERNANCE_CHARTER_v1.1.md` Section 6.1 Phase 2 Relevance Criteria
- **Implementation Location:** `services/context-service/src/context_service/bundle_builder.py`; `engines/context-engine/src/eunoia_context_engine/application/generators/context_bundle_generator.py`
- **Acceptance Criteria:**
  1. `EunoiaContextBundle` schema is valid and bounded (max tokens/size configurable).
  2. Relevance score uses session task, trust domain, and canonical record references.
  3. Bundle excludes records outside the session trust domain.
- **Required Tests:**
  - `test_bundle_respects_trust_domain`.
  - `test_relevance_ranking` with mocked KB records.
- **Expected Output:** `EunoiaContextBundle` JSON/Markdown file under `contexts/CTX-...`.

### PIPE-007 — Chunked Knowledge Extraction and Long-Document Handling
- **Priority:** P1
- **Estimated Effort:** 40 hours
- **Dependencies:** `eunoia-scanner`, `eunoia-extractor`, `eunoia-config`
- **Implementation Location:** `libs/eunoia-scanner/src/eunoia_scanner/file_reader.py`; `engines/context-engine/src/eunoia_context_engine/application/extraction/chunker.py`
- **Acceptance Criteria:**
  1. Files > `max_file_size_kb` are read in chunks and summarized, not truncated.
  2. Every chunk carries a `Pointer` (file path + line range).
  3. Evidence index references the chunk, not the whole file.
- **Required Tests:**
  - `test_large_file_chunking`.
  - `test_chunk_pointers_resolve`.
- **Expected Output:** `ai-ready` no longer truncates large documents; `EVIDENCE_INDEX.md` points to line ranges.

### PIPE-008 — Session-Record-Driven Resume and Replay
- **Priority:** P1
- **Estimated Effort:** 30 hours
- **Dependencies:** `session-record-service`, `eunoia-events`, `eunoia-context-engine`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/orchestrator.py`; `services/session-record-service`
- **Acceptance Criteria:**
  1. Each scan creates a `SES-...` record in `sessions/`.
  2. Resume state is derived from `sessions/` and `events/` instead of `.ai_context_state.json`.
  3. Interrupted scans can be replayed deterministically from session record.
- **Required Tests:**
  - `test_session_record_created` after `eunoia scan`.
  - `test_resume_from_session_record`.
- **Expected Output:** `sessions/SES-YYYY-MM-DD-NNN.md` and `events/EVT-...` log for every scan.

### PIPE-009 — Registry Auto-Discovery and Project Identity
- **Priority:** P0
- **Estimated Effort:** 50 hours
- **Dependencies:** `eunoia-scanner`, `registry-service`, `eunoia-identity`, `manifest-bridge`
- **Implementation Location:** `services/registry-service/src/registry_service/auto_discovery.py`; `engines/context-engine/src/eunoia_context_engine/application/scanner.py`
- **Acceptance Criteria:**
  1. Scan discovers projects and emits `REG-REPO-...` or `REG-PROJECT-...` proposals.
  2. Each proposal includes owner, lifecycle state, and Pointer to repository root.
  3. Registry entries are created before knowledge/decision records reference them.
- **Required Tests:**
  - `test_auto_discovery` on fixture workspace.
  - `test_registry_entry_before_reference`.
- **Expected Output:** `registry/` populated with `Repository` and `Project` proposals.

### PIPE-010 — Governed `eunoia-config` Migration and CLI Integration
- **Priority:** P0
- **Estimated Effort:** 30 hours
- **Dependencies:** `eunoia-config`, `eunoia` CLI, `EPOS_GOVERNANCE_CHARTER_v1.1.md`
- **Implementation Location:** `libs/eunoia-config/src/eunoia_config/settings.py`; `cli/eunoia/commands/scan.py`; remove `ai_context_config.yaml` and `automation/build-ai-context` after migration
- **Acceptance Criteria:**
  1. `eunoia scan` loads `eunoia-config` (workspace + project-level) and logs config as a Session Record.
  2. Legacy `ai_context_config.yaml` is migrated with a deprecation warning.
  3. `automation/build-ai-context` is replaced by `eunoia scan`.
- **Required Tests:**
  - `test_config_migration`.
  - `test_cli_scan` with legacy config.
- **Expected Output:** `eunoia-config` schema; `eunoia scan` working; old artifacts removed.

### PIPE-011 — EPOS-Aligned Confidence Model and Evidence Index
- **Priority:** P0
- **Estimated Effort:** 40 hours
- **Dependencies:** `eunoia-domain` `ConfidenceLevel`, `eunoia-references`, `eunoia-evidence` model
- **Implementation Location:** `libs/eunoia-domain/src/eunoia_domain/confidence.py`; `engines/context-engine/src/eunoia_context_engine/application/generators/evidence_index_generator.py`
- **Acceptance Criteria:**
  1. AICB `ConfidenceLevel` enum maps to EPOS `High/Medium/Low/Unknown` with explicit rules.
  2. Every `KnowledgeContext` field has a corresponding `Evidence` entry.
  3. Evidence index is emitted as `Reference` and `Pointer` records, not just a Markdown list.
- **Required Tests:**
  - `test_confidence_mapping`.
  - `test_evidence_reference_records`.
- **Expected Output:** `EVIDENCE_INDEX.md` with evidence IDs and `references/` records.

### PIPE-012 — Decision Extraction → EPOS Decision Log Bridge
- **Priority:** P0
- **Estimated Effort:** 50 hours
- **Dependencies:** PIPE-002, PIPE-005, `decision-log-service`
- **Implementation Location:** `services/decision-bridge/src/decision_bridge/transform.py`; `engines/context-engine/src/eunoia_context_engine/application/extraction/decision_extractor.py`
- **Acceptance Criteria:**
  1. `DecisionRecord` maps to EPOS `Decision` required fields (tier, status, reason, tradeoffs, alternatives).
  2. Bridge sets `status: PROPOSED` and routes to the correct authority tier.
  3. Confirmed decisions are appended to `decisions/DL-...` with full history.
- **Required Tests:**
  - `test_decision_bridge_transform`.
  - `test_decision_ratification`.
- **Expected Output:** `decisions/DL-YYYY-MM-DD-NNNN.md` files for confirmed decisions.

### PIPE-013 — Domain Model / Glossary → KB Concept Bridge
- **Priority:** P1
- **Estimated Effort:** 40 hours
- **Dependencies:** `eunoia-domain`, `knowledge-base-service`, `concept-bridge`
- **Implementation Location:** `services/concept-bridge/src/concept_bridge/transform.py`; `engines/context-engine/src/eunoia_context_engine/application/extraction/domain_extractor.py`
- **Acceptance Criteria:**
  1. `DomainConcept` normalized to `KB` entries with `kind`, `description`, `source`, `confidence`.
  2. Duplicates against canonical glossary are detected and merged.
  3. Concepts link to source `Pointer` and related `Registry` entities.
- **Required Tests:**
  - `test_concept_bridge`.
  - `test_glossary_deduplication`.
- **Expected Output:** `knowledge/KB-...` for concepts and `DOMAIN_MODEL.md` with canonical IDs.

### PIPE-014 — Evidence-to-Reference / Pointer Normalization
- **Priority:** P1
- **Estimated Effort:** 35 hours
- **Dependencies:** `eunoia-references`, `eunoia-identity`, `evidence-bridge`
- **Implementation Location:** `services/evidence-bridge/src/evidence_bridge/transform.py`; `libs/eunoia-references/src/eunoia_references/pointer.py`
- **Acceptance Criteria:**
  1. Each `Evidence` becomes a `Reference` (when target is a Record) or `Pointer` (when target is a file/URL).
  2. File pointers include `line_range`, `commit`, `path`.
  3. Evidence records are resolvable by `reference-service`.
- **Required Tests:**
  - `test_evidence_to_reference`.
  - `test_pointer_resolution`.
- **Expected Output:** `references/` directory and `EVIDENCE_INDEX.md` with resolvable IDs.

### PIPE-015 — Cross-Project Relationship Extraction and Registry Relationships
- **Priority:** P1
- **Estimated Effort:** 50 hours
- **Dependencies:** PIPE-009, `eunoia-references`, `portfolio-bridge`, `cross_project_map_generator.py`
- **Implementation Location:** `services/portfolio-bridge/src/portfolio_bridge/transform.py`; `engines/context-engine/src/eunoia_context_engine/application/generators/cross_project_map_generator.py`
- **Acceptance Criteria:**
  1. Cross-project map includes shared dependencies and inferred `depends-on` / `shares-tech` relationships.
  2. Each relationship is a `Relationship` Record between `REG-...` entities.
  3. Relationship types are from Governance Charter Section 4.3.
- **Required Tests:**
  - `test_cross_project_relationships`.
  - `test_relationship_registry`.
- **Expected Output:** `CROSS_PROJECT_MAP.md` and `registry/REL-...` records.

### PIPE-016 — Portfolio Index aligned with Registry and Trust Domains
- **Priority:** P1
- **Estimated Effort:** 35 hours
- **Dependencies:** PIPE-009, PIPE-015, `trust-domain-service`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/generators/company_index_generator.py`
- **Acceptance Criteria:**
  1. `COMPANY_INDEX.md` lists only entities visible in the active trust domain.
  2. Maturity scoring uses Registry metadata and Governance Health Score inputs.
  3. Index links to `REG-...` IDs instead of folder names.
- **Required Tests:**
  - `test_company_index_trust_domain`.
  - `test_company_index_registry_links`.
- **Expected Output:** `generated/ai-ready/COMPANY_INDEX.md` with canonical `REG-` references.

### PIPE-017 — Trust-Domain Filtering for Extraction and Context
- **Priority:** P1
- **Estimated Effort:** 40 hours
- **Dependencies:** `eunoia-trust`, `trust-domain-service`, `context-service`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/extraction/trust_filter.py`; `services/context-service`
- **Acceptance Criteria:**
  1. AICB filters files, records, and context bundle content by trust domain.
  2. Proposals include `trust_domain` field.
  3. Context service rejects records outside session trust domain.
- **Required Tests:**
  - `test_trust_filter_extraction`.
  - `test_context_bundle_trust_domain`.
- **Expected Output:** `ai-ready` and `EunoiaContextBundle` respect `trust_domain`.

### PIPE-018 — Append-Only Output and Immutable ai-ready Artifacts
- **Priority:** P1
- **Estimated Effort:** 30 hours
- **Dependencies:** `eunoia-core`, `eunoia-events`, `session-record-service`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/orchestrator.py`; `libs/eunoia-generator/src/eunoia_generator/writers.py`
- **Acceptance Criteria:**
  1. AICB never overwrites an existing `ai-ready` file; it appends a new version with a backlink.
  2. Old versions are preserved and superseded.
  3. Output is written through `eunoia-core` proposal/append API.
- **Required Tests:**
  - `test_no_overwrite`.
  - `test_superseded_ai_ready`.
- **Expected Output:** `generated/ai-ready/<project>/AI_CONTEXT.md` with version history and `supersedes` frontmatter.

### PIPE-019 — Duplicate Detection and Canonical Object Generation
- **Priority:** P1
- **Estimated Effort:** 50 hours
- **Dependencies:** `eunoia-identity`, `eunoia-references`, `registry-service`, `knowledge-base-service`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/extraction/deduplicator.py`; `services/canonical-generator` (new)
- **Acceptance Criteria:**
  1. Identical entities/concepts/decisions across projects are merged with a canonical ID.
  2. Duplicate detection uses name, kind, source, and semantic fingerprint.
  3. Duplicates produce a `replaces` or `duplicate-of` reference, not multiple KB entries.
- **Required Tests:**
  - `test_duplicate_detection`.
  - `test_canonical_object_generation`.
- **Expected Output:** `generated/ai-ready/<project>/CANONICAL_OBJECTS.md` and merged proposals.

### PIPE-020 — Project Registry Enrichment and Quality Gates
- **Priority:** P1
- **Estimated Effort:** 40 hours
- **Dependencies:** PIPE-009, `TechStackGenerator`, `DependencyParser`, `ManifestGenerator`
- **Implementation Location:** `services/registry-service/src/registry_service/enrichment.py`; `engines/context-engine/src/eunoia_context_engine/application/generators/tech_stack_generator.py`
- **Acceptance Criteria:**
  1. Registry entries include languages, frameworks, package managers, dependencies, and owner.
  2. Quality gate rejects a Registry proposal missing required fields.
  3. Tech stack metadata is written to `registry/REG-REPO-...`.
- **Required Tests:**
  - `test_registry_enrichment`.
  - `test_registry_quality_gate`.
- **Expected Output:** `registry/REG-REPO-...` with `tech_stack`, `dependencies`, `owner`.

### PIPE-021 — Pre-Publish Validation Pipeline
- **Priority:** P0
- **Estimated Effort:** 50 hours
- **Dependencies:** All bridges, `eunoia-core`, `reference-service`, `eunoia-governance`
- **Implementation Location:** `services/validation-service` (new) or `eunoia-core` validation gate; `engines/context-engine/src/eunoia_context_engine/application/publish_validator.py`
- **Acceptance Criteria:**
  1. Every `ai-ready` artifact is validated before write: ID validity, reference integrity, trust domain, authority tier, evidence.
  2. Validation failures produce `ERROR` events and block publication.
  3. Validation output is a `VALIDATION-...` record.
- **Required Tests:**
  - `test_validation_blocks_broken_reference`.
  - `test_validation_passes_complete_proposal`.
- **Expected Output:** `generated/ai-ready/<project>/VALIDATION_REPORT.md` and `events/EVT-...`.

### PIPE-022 — Multi-Source Mission & Vision Extraction
- **Priority:** P0
- **Estimated Effort:** 40 hours
- **Dependencies:** PIPE-002, `eunoia-domain`, `KnowledgeExtractor`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/extraction/mission_vision_extractor.py` (new)
- **Acceptance Criteria:**
  1. Mission and vision are extracted from `VISION.md`, `README.md`, `BUSINESS.md`, governance docs, and `package.json`/`pyproject.toml` description.
  2. Multi-source extraction merges statements and keeps highest-confidence source.
  3. Missing mission/vision is reported as a knowledge gap.
- **Required Tests:**
  - `test_multi_source_mission_vision`.
  - `test_mission_vision_confidence`.
- **Expected Output:** `KnowledgeContext.mission` and `vision` with evidence list per source.

### PIPE-023 — Typed Entity Extraction and Canonicalization
- **Priority:** P1
- **Estimated Effort:** 45 hours
- **Dependencies:** PIPE-013, `DomainModelGenerator`, `eunoia-identity`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/extraction/entity_extractor.py` (new)
- **Acceptance Criteria:**
  1. Entities are typed: `entity`, `product`, `service`, `role`, `concept`, `term`.
  2. Entities are canonicalized against existing Registry / KB.
  3. Ambiguous entities are flagged with `LOW` confidence.
- **Required Tests:**
  - `test_typed_entity_extraction`.
  - `test_entity_canonicalization`.
- **Expected Output:** `DOMAIN_MODEL.md` with typed, canonicalized entities and `REG-` references.

### PIPE-024 — Entity Relationship Extraction from Architecture Docs
- **Priority:** P1
- **Estimated Effort:** 40 hours
- **Dependencies:** PIPE-023, PIPE-015, `eunoia-references`
- **Implementation Location:** `engines/context-engine/src/eunoia_context_engine/application/extraction/relationship_extractor.py` (new)
- **Acceptance Criteria:**
  1. Relationships between extracted entities are inferred from `ARCHITECTURE.md`, `DOMAIN_MODEL.md`, and dependency manifests.
  2. Relationship types include `depends-on`, `composes`, `uses`, `owns`, `references`.
  3. Each relationship has source evidence and a Pointer.
- **Required Tests:**
  - `test_relationship_extraction`.
  - `test_relationship_evidence`.
- **Expected Output:** `DOMAIN_MODEL.md` relationships section and `relationships/` records.

### PIPE-025 — Repository Identity and Canonical Alias Resolution
- **Priority:** P0
- **Estimated Effort:** 35 hours
- **Dependencies:** `eunoia-identity`, `GitReader`, `registry-service`
- **Implementation Location:** `libs/eunoia-git/src/eunoia_git/identity.py` (new); `engines/context-engine/src/eunoia_context_engine/application/scanner.py`
- **Acceptance Criteria:**
  1. Repository identity is derived from git remote URL + local path + `REG-` ID.
  2. Canonical aliases (folder name, remote slug, `REG-` ID) are resolved by `identifier-service`.
  3. Same repo at different paths produces the same Registry ID.
- **Required Tests:**
  - `test_repo_identity`.
  - `test_alias_resolution`.
- **Expected Output:** `registry/REG-REPO-...` with `aliases` and `git_remote`.

### PIPE-026 — Broken Reference / Pointer Detection and Repair
- **Priority:** P1
- **Estimated Effort:** 30 hours
- **Dependencies:** `reference-service`, `eunoia-events`, `eunoia-core`
- **Implementation Location:** `services/reference-service/src/reference_service/integrity.py`; `eunoia-core` audit command
- **Acceptance Criteria:**
  1. Scan detects broken `Reference` (target record missing) and broken `Pointer` (file/URL not resolvable).
  2. Broken references are reported as `EVT-...` events with severity.
  3. Repair workflow proposes a `KB-` or `DL-` record to fix or deprecate the reference.
- **Required Tests:**
  - `test_broken_reference_detection`.
  - `test_broken_pointer_detection`.
- **Expected Output:** `audit/REFERENCES.md` report and `events/EVT-...`.

### PIPE-027 — `EunoiaContextBundle` Generation from Context Service
- **Priority:** P0
- **Estimated Effort:** 50 hours
- **Dependencies:** PIPE-006, `eunoia-context`, `context-service`, `export-service`
- **Implementation Location:** `services/context-service/src/context_service/bundle.py`; `libs/eunoia-context/src/eunoia_context/schema.py`
- **Acceptance Criteria:**
  1. `EunoiaContextBundle` is valid JSON/Markdown and bounded.
  2. Bundle contains session metadata, relevant KB, decisions, registry, files, concepts, evidence, guardrails.
  3. `eunoia context --session SES-...` produces the bundle.
- **Required Tests:**
  - `test_context_bundle_schema`.
  - `test_context_service_cli`.
- **Expected Output:** `contexts/CTX-YYYY-MM-DD-NNN.json` and `CTX-...md`.

### PIPE-028 — Package and Rename AICB as `eunoia-context-engine`
- **Priority:** P0
- **Estimated Effort:** 30 hours
- **Dependencies:** `eunoia-domain`, `eunoia-config`, `eunoia-identity`
- **Implementation Location:** `engines/context-engine/` (new package); `pyproject.toml` updates
- **Acceptance Criteria:**
  1. AICB is importable as `eunoia_context_engine`.
  2. Existing `prepare-ai-context` CLI still works.
  3. `eunoia-context-engine` depends on `eunoia-domain`, `eunoia-config`, `eunoia-identity`.
- **Required Tests:**
  - `pip install -e engines/context-engine` and `import eunoia_context_engine`.
  - `prepare-ai-context` diff test against baseline.
- **Expected Output:** `eunoia-context-engine` package in `engines/context-engine/`.

### PIPE-029 — Project-Level `eunoia-config` Overrides
- **Priority:** P2
- **Estimated Effort:** 20 hours
- **Dependencies:** `eunoia-config`, `FileSystemReader`
- **Implementation Location:** `libs/eunoia-config/src/eunoia_config/loader.py`; `engines/context-engine/src/eunoia_context_engine/application/scanner.py`
- **Acceptance Criteria:**
  1. A project-level `eunoia-config.yaml` overrides workspace defaults.
  2. Overrides are logged in the Session Record.
  3. CLI `--config` still overrides everything.
- **Required Tests:**
  - `test_project_config_override`.
  - `test_config_precedence`.
- **Expected Output:** `eunoia-config` supports workspace + project + CLI levels.

### PIPE-030 — Detector / Generator Plugin API
- **Priority:** P2
- **Estimated Effort:** 40 hours
- **Dependencies:** `eunoia-domain` interfaces, `export-service`, `scan-service`
- **Implementation Location:** `libs/eunoia-domain/src/eunoia_domain/interfaces.py`; `services/export-service/src/export_service/plugin_loader.py`
- **Acceptance Criteria:**
  1. Custom detectors and generators can be loaded via entry points or `plugins/` directory.
  2. Plugin API matches existing `IFileSystemReader`, `IDocumentationDetector`, `IOutputGenerator`.
  3. CLI `eunoia plugin list` and `eunoia plugin load` work.
- **Required Tests:**
  - `test_custom_detector`.
  - `test_custom_generator`.
- **Expected Output:** `plugins/` directory with `ai-ready-export-plugin` and `claude-export-plugin` as first-class plugins.

---

## 4. Backlog Summary

- **P0 tasks:** 14
- **P1 tasks:** 13
- **P2 tasks:** 3
- **Total estimated effort:** ~1,245 engineering hours

---

*End of 01_PIPELINE_BACKLOG.md*
