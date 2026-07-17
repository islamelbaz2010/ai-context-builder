# Master Execution Backlog — Eunoia Platform Phase 1

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Implementation-ready tasks for the first phase of the Eunoia Intelligence Platform. Source-code-free planning document only.

---

## 1. Backlog Summary

| Priority | Count | Estimated Effort |
|----------|-------|------------------|
| P0 | 31 | ~745h |
| P1 | 13 | ~400h |
| **Total** | **44** | **~1,145h** |

| Sprint | Theme | Tasks | Estimated Effort |
|--------|-------|-------|------------------|
| Sprint 1 | Foundation — shared libraries, Core runtime, Core services, workspace init | EXE-001 to EXE-016 | ~335h |
| Sprint 2 | Context Engine Hardening — AICB integration, extraction, registry, confidence, initial bridges | EXE-017 to EXE-028, EXE-031 | ~370h |
| Sprint 3 | Bridges, Validation, Context Bundle, CLI, Demo, Docs | EXE-029 to EXE-030, EXE-032 to EXE-044 | ~440h |

---

## 2. Legend

- **P0** — Blocks the platform foundation or the final demo.
- **P1** — High-value integration, hardening, or scale enabler.
- **Effort** — Order-of-magnitude engineering hours (design + implementation + tests + review).
- **Dependencies** — Hard prerequisites that must be complete before work can be considered done.
- **Source Mapping** — Traceability to `EUNOIA_FABLE_IMPLEMENTATION_PLAN` (`FABLE-P0/P1/P2`) and/or `INTELLIGENCE_PIPELINE` (`PIPE-xxx`) items.

---

## 3. Master Backlog

| ID | Title | Priority | Effort | Sprint | Dependencies | Acceptance Criteria | Required Tests | Expected Output | Source Mapping |
|----|-------|----------|--------|--------|--------------|---------------------|----------------|-----------------|----------------|
| EXE-001 | `eunoia-domain` shared entities and interfaces | P0 | 20h | S1 | None | `Record`, `Identity`, `Reference`, `Pointer`, `TrustDomain`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord`, `ContextBundle`, `Event` dataclasses exist; enums for `ConfidenceLevel` and status align with EPOS. | `test_domain_entities`, `test_confidence_enum` | `libs/eunoia-domain/` installable and unit-tested. | FABLE-P0#1, PIPE-001/011 |
| EXE-002 | `eunoia-identity` ID allocator and validation | P0 | 25h | S1 | EXE-001 | `allocate(prefix, date, slug, sequence)` supports `KB-`, `DL-`, `SES-`, `REG-`, `CTX-`, `EVT-`, `AGT-`; collision detection across workspace; stable re-run produces identical IDs for identical inputs. | `test_id_allocator`, `test_collision_detection` | `libs/eunoia-identity/` with `IdentityAllocator`. | FABLE-P0#2, PIPE-005 |
| EXE-003 | `eunoia-references` reference and pointer model | P0 | 30h | S1 | EXE-001, EXE-002 | `Reference` and `Pointer` dataclasses support target records, files, URLs, line ranges, and commit hashes; validation resolves or flags broken links. | `test_reference_resolution`, `test_pointer_line_range` | `libs/eunoia-references/` with `ReferenceResolver`. | FABLE-P0#3, PIPE-003/014 |
| EXE-004 | `eunoia-trust` trust-domain rules | P0 | 15h | S1 | EXE-001 | `TrustDomain` enum and `TrustFilter.filter_records(records, session_domain)` reject cross-domain reads/writes; default and named domains supported. | `test_trust_filter`, `test_default_domain` | `libs/eunoia-trust/` with `TrustFilter`. | FABLE-P0#4, PIPE-017 |
| EXE-005 | `eunoia-events` append-only event log | P0 | 15h | S1 | EXE-001, EXE-002 | `EventLogger` appends `EVT-YYYY-MM-DD-NNN.json`/`events.log` entries with timestamp, type, severity, record ID; never overwrites. | `test_event_append_only`, `test_event_format` | `libs/eunoia-events/` and `events/` directory populated. | FABLE-P0#5, PIPE-008/018 |
| EXE-006 | `eunoia-config` migration and schema | P0 | 25h | S1 | EXE-001 | `Settings` loads `eunoia-config.yaml` with workspace + project + CLI precedence; migrates legacy `ai_context_config.yaml` with deprecation warning; validates against schema. | `test_config_migration`, `test_config_precedence` | `libs/eunoia-config/` with schema and loader. | FABLE-P0#6, PIPE-010 |
| EXE-007 | `eunoia-core` Core record store and validation gate | P0 | 40h | S1 | EXE-001 to EXE-006 | `CoreRecordStore` reads/writes EPOS Markdown records with frontmatter; enforces append-only writes, supersession with `supersedes`/`superseded_by`, and immutability; `ValidationGate` checks ID format, references, trust domain, authority tier, evidence. | `test_core_store_append_only`, `test_supersession`, `test_validation_blocks_broken_reference` | `core/eunoia-core/` with store and validation. | FABLE-P0#7, PIPE-021 |
| EXE-008 | `identifier-service` runtime wrapper | P0 | 15h | S1 | EXE-002, EXE-007 | Exposes `allocate_kb`, `allocate_dl`, `allocate_reg`, `allocate_ses`, `allocate_ctx`, `allocate_evt` over `eunoia-core` store; persists counter state. | `test_identifier_service` | `services/identifier-service/` runtime module. | FABLE-P0#13, PIPE-005 |
| EXE-009 | `reference-service` runtime wrapper | P0 | 20h | S1 | EXE-003, EXE-007 | Exposes `resolve(reference)` and `validate_pointer(pointer)`; returns target content or broken-link events. | `test_reference_service` | `services/reference-service/` runtime module. | FABLE-P0#14, PIPE-014/026 |
| EXE-010 | `registry-service` runtime wrapper | P0 | 25h | S1 | EXE-007, EXE-008 | CRUD for `registry/REG-...` records; supports Repository, Product, Business Unit, Company, Principal, Agent, EPOS Instance entity types. | `test_registry_service` | `services/registry-service/` runtime module. | FABLE-P0#8, PIPE-009 |
| EXE-011 | `decision-log-service` runtime wrapper | P0 | 20h | S1 | EXE-007, EXE-008 | Append-only `decisions/DL-...` records with tier, status, reason, tradeoffs, alternatives, and supersession links. | `test_decision_log_service` | `services/decision-log-service/` runtime module. | FABLE-P0#9, PIPE-012 |
| EXE-012 | `knowledge-base-service` runtime wrapper | P0 | 20h | S1 | EXE-007, EXE-008 | Append-only `knowledge/KB-...` entries with kind, description, source, confidence, and supersession links. | `test_knowledge_base_service` | `services/knowledge-base-service/` runtime module. | FABLE-P0#10, PIPE-013 |
| EXE-013 | `session-record-service` runtime wrapper | P0 | 20h | S1 | EXE-007, EXE-008 | Creates/closes/queries `sessions/SES-...` records; derives resume state from events. | `test_session_record_created`, `test_resume_from_session_record` | `services/session-record-service/` runtime module. | FABLE-P0#11, PIPE-008 |
| EXE-014 | `trust-domain-service` runtime wrapper | P0 | 15h | S1 | EXE-004, EXE-007 | Runtime visibility checks for records and context bundles; logs access violations. | `test_trust_domain_service` | `services/trust-domain-service/` runtime module. | FABLE-P0#12, PIPE-017 |
| EXE-015 | `notification-service` runtime wrapper | P0 | 15h | S1 | EXE-005, EXE-007 | Notifies authority principals of pending proposals; writes to event log. | `test_notification_service` | `services/notification-service/` runtime module. | FABLE-P0#15 |
| EXE-016 | `eunoia init` workspace initializer | P0 | 15h | S1 | EXE-006, EXE-007 | `eunoia init` in an empty directory creates `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/`, `dashboard/`, `knowledge/`, `decisions/`, `events/`, `proposals/`, `contexts/` and a `workspace.toml`. | `test_e2e_init` | CLI command and workspace skeleton. | FABLE-P1#40, PIPE-010 |
| EXE-017 | `eunoia-context-engine` package refactor | P0 | 30h | S2 | EXE-001, EXE-006, EXE-002 | AICB is importable as `eunoia_context_engine`; existing `prepare-ai-context` CLI still works; depends on `eunoia-domain`, `eunoia-config`, `eunoia-identity`. | `pip install -e engines/context-engine`, `import eunoia_context_engine`, `prepare-ai-context` diff test | `engines/context-engine/` package. | FABLE-P1#1, PIPE-028 |
| EXE-018 | Governed `eunoia-config` integration with AICB | P0 | 15h | S2 | EXE-006, EXE-017 | `eunoia scan` loads `eunoia-config` and logs effective config as a Session Record; legacy `ai_context_config.yaml` migrated with deprecation warning. | `test_config_migration`, `test_cli_scan` | AICB uses governed config loader. | FABLE-P0#6, PIPE-010 |
| EXE-019 | Registry auto-discovery and repository identity | P0 | 30h | S2 | EXE-002, EXE-010, EXE-017 | Scan discovers projects and emits `REG-REPO-...`/`REG-PROJECT-...` proposals; repository identity derived from git remote URL + local path + `REG-` ID; same repo at different paths produces same ID. | `test_registry_auto_discovery`, `test_repo_identity`, `test_alias_resolution` | `registry/` populated with repository/project proposals. | FABLE-P0#24, FABLE-P1#4, PIPE-009/025 |
| EXE-020 | Chunked file reading and pointer generation | P1 | 25h | S2 | EXE-017, EXE-003 | Files > `max_file_size_kb` are read in chunks and summarized, not truncated; every chunk carries a `Pointer` with line range; evidence index references chunks. | `test_large_file_chunking`, `test_chunk_pointers_resolve` | `ai-ready` no longer truncates large documents. | PIPE-007 |
| EXE-021 | Governance-aware extraction layer | P0 | 30h | S2 | EXE-017, EXE-004 | Every extracted decision/knowledge entry tagged with a proposed EPOS authority tier; AICB never assigns `RATIFIED`; AI agents classified as `participant`. | `test_governance_filter`, `test_no_ratified` | Extracted records include `proposed_authority_tier`, `proposed_by`, `proposed_at`, `status: PROPOSED`. | FABLE-P1#2, PIPE-001 |
| EXE-022 | EPOS-aligned confidence model and evidence index | P0 | 30h | S2 | EXE-001, EXE-003, EXE-017 | `ConfidenceLevel` maps to `High/Medium/Low/Unknown` with explicit rules; every `KnowledgeContext` field has an `Evidence` entry; evidence emitted as `Reference`/`Pointer` records. | `test_confidence_mapping`, `test_evidence_reference_records` | `EVIDENCE_INDEX.md` with evidence IDs and `references/` records. | FABLE-P1#3, PIPE-011 |
| EXE-023 | Hybrid decision / mission / vision extractor | P0 | 50h | S2 | EXE-017, EXE-021 | ADR parser handles MADR, Nygard, and lightweight decision-log formats; mission/vision extracted from explicit sections, frontmatter, and fallback paragraph; optional LLM stage governed. | Golden tests `tests/fixtures/decisions/adr-*`, `test_mission_vision_extraction` | `KnowledgeContext.mission`, `vision`, `decisions[]` populated with source spans. | PIPE-002 |
| EXE-024 | Multi-source mission and vision extraction | P0 | 30h | S2 | EXE-023 | Mission/vision merged from `VISION.md`, `README.md`, `BUSINESS.md`, governance docs, and `package.json`/`pyproject.toml` description; highest-confidence source kept; missing values reported as knowledge gaps. | `test_multi_source_mission_vision`, `test_mission_vision_confidence` | `KnowledgeContext.mission`/`vision` with evidence per source. | PIPE-022 |
| EXE-025 | Typed entity extraction and canonicalization | P1 | 35h | S2 | EXE-017, EXE-002, EXE-010 | Entities typed `entity|product|service|role|concept|term`; canonicalized against existing Registry/KB; ambiguous entities flagged `LOW` confidence. | `test_typed_entity_extraction`, `test_entity_canonicalization` | `DOMAIN_MODEL.md` with typed, canonicalized entities. | PIPE-023/024 |
| EXE-026 | Trust-domain filtering for extraction and context | P1 | 25h | S2 | EXE-004, EXE-017, EXE-014 | AICB filters files, records, and context bundle content by trust domain; proposals include `trust_domain` field; context service rejects cross-domain records. | `test_trust_filter_extraction`, `test_context_bundle_trust_domain` | `ai-ready` and bundles respect `trust_domain`. | FABLE-P1#5, PIPE-017 |
| EXE-027 | Append-only output and immutable ai-ready artifacts | P1 | 25h | S2 | EXE-007, EXE-017 | AICB never overwrites an existing `ai-ready` file; new versions written with `supersedes` frontmatter; old versions preserved and marked `superseded_by`. | `test_no_overwrite`, `test_superseded_ai_ready` | Versioned `ai-ready` with history. | FABLE-P1#3, PIPE-018 |
| EXE-028 | `knowledge-bridge` ingestion bridge | P1 | 20h | S2 | EXE-012, EXE-021, EXE-022 | Transforms `KnowledgeContext` entries into `proposals/knowledge/KB-...` records with evidence and authority tier; never `RATIFIED`. | `test_knowledge_bridge_transform` | `proposals/knowledge/KB-...` files. | FABLE-P0#21 |
| EXE-029 | `decision-bridge` ingestion bridge | P0 | 25h | S3 | EXE-011, EXE-023 | Maps `DecisionRecord` to `Decision` proposal with tier, status, reason, tradeoffs, alternatives; routes to correct authority tier. | `test_decision_bridge_transform`, `test_decision_ratification` | `proposals/decisions/DL-...` files. | FABLE-P0#21, PIPE-012 |
| EXE-030 | `concept-bridge` ingestion bridge | P1 | 20h | S3 | EXE-012, EXE-025 | Normalizes `DomainConcept` to `KB-` entries with `kind`, `description`, `source`, `confidence`; links to `Pointer` and Registry. | `test_concept_bridge`, `test_glossary_deduplication` | `proposals/knowledge/KB-...` for concepts. | FABLE-P0#21, PIPE-013 |
| EXE-031 | `evidence-bridge` ingestion bridge | P1 | 25h | S2 | EXE-003, EXE-009, EXE-022 | Converts `Evidence` to `Reference` (canonical target) or `Pointer` (file path + line range + commit); writes `references/` and `EVIDENCE_INDEX.md`. | `test_evidence_to_reference`, `test_pointer_resolution` | Resolvable evidence records. | FABLE-P0#21, PIPE-014 |
| EXE-032 | `manifest-bridge` ingestion bridge | P0 | 15h | S3 | EXE-010, EXE-017 | Emits `REG-...` proposals for project manifests including tech stack, dependencies, owner, and lifecycle. | `test_manifest_bridge` | Enriched `registry/REG-...` entries. | FABLE-P0#21 |
| EXE-033 | `portfolio-bridge` and cross-project relationships | P1 | 25h | S3 | EXE-010, EXE-017, EXE-019 | Compares `DependencySet` across projects; infers `depends-on`/`shares-tech` relationships; emits `registry/REL-...` records. | `test_cross_project_relationships`, `test_relationship_registry` | `CROSS_PROJECT_MAP.md` and relationship records. | FABLE-P0#21, PIPE-015/016 |
| EXE-034 | Pre-publish validation pipeline | P0 | 35h | S3 | EXE-007, EXE-028 to EXE-033 | Validates every `ai-ready`/proposal artifact before write: ID validity, reference integrity, trust domain, authority tier, evidence; failures produce `ERROR` events and block publication. | `test_validation_blocks_broken_reference`, `test_validation_passes_complete_proposal` | `generated/ai-ready/<project>/VALIDATION_REPORT.md` and `events/EVT-...`. | FABLE-P0#7, PIPE-021 |
| EXE-035 | Duplicate detection and canonical objects | P1 | 35h | S3 | EXE-002, EXE-003, EXE-010, EXE-025 | Identical entities/concepts/decisions across projects merged with canonical ID; uses name, kind, source, and semantic fingerprint; produces `duplicate-of` references. | `test_duplicate_detection`, `test_canonical_object_generation` | `generated/ai-ready/<project>/CANONICAL_OBJECTS.md` and merged proposals. | PIPE-019 |
| EXE-036 | Broken reference / pointer detection | P1 | 25h | S3 | EXE-009, EXE-005 | Integrity scan detects missing `Reference` targets and unresolved `Pointer` files/URLs; emits `EVT-...` with severity and proposes repair. | `test_broken_reference_detection`, `test_broken_pointer_detection` | `audit/REFERENCES.md` report and events. | FABLE-P1#10, PIPE-026 |
| EXE-037 | Governance Health Score | P1 | 25h | S3 | EXE-010, EXE-011, EXE-012 | Implements Charter Section 12 scoring using Registry metadata, pending proposals, and decision coverage; output feeds weekly review. | `test_governance_health_score` | Health score report per project and workspace. | FABLE-P1#7 |
| EXE-038 | Plugin loader and export plugins | P1 | 30h | S3 | EXE-001, EXE-017 | Custom detectors/generators loaded via entry points or `plugins/` directory; CLI `eunoia plugin list` and `eunoia plugin load` work. | `test_custom_detector`, `test_custom_generator` | `plugins/` directory and loader API. | FABLE-P1#8-13, PIPE-030 |
| EXE-039 | `EunoiaContextBundle` format and `context-service` | P0 | 45h | S3 | EXE-001, EXE-006, EXE-010 to EXE-014, EXE-022, EXE-026 | Schema valid and bounded; bundle contains session metadata, relevant KB, decisions, registry, files, concepts, evidence, guardrails; `eunoia context --session SES-...` produces `contexts/CTX-...`. | `test_context_bundle_schema`, `test_context_service_cli` | `contexts/CTX-YYYY-MM-DD-NNN.json` and `.md`. | FABLE-P0#22, PIPE-006/027 |
| EXE-040 | Human confirmation workflow | P0 | 40h | S3 | EXE-007, EXE-010 to EXE-012, EXE-029, EXE-030 | `eunoia confirm --id KB-...` appends `RATIFIED` record; `eunoia reject --id KB-...` updates proposal to `REJECTED` with reason; notifications logged. | `test_e2e_confirm`, `test_e2e_reject`, `test_reject_proposal` | Ratified records in `knowledge/`/`decisions/` and rejected proposals. | FABLE-P0#23, PIPE-004 |
| EXE-041 | `eunoia` CLI commands | P0 | 40h | S3 | EXE-016, EXE-018, EXE-028 to EXE-040 | CLI supports `init`, `scan`, `propose`, `confirm`, `context`, `review`, `--help`; commands succeed against fixture workspace. | `test_e2e_init`, `test_e2e_scan`, `test_e2e_propose`, `test_e2e_confirm`, `test_e2e_context`, `test_e2e_review` | Working `eunoia` entry point in `pyproject.toml`. | FABLE-P0#20, PIPE-010/004/027 |
| EXE-042 | EPOS repository architecture population and README | P0 | 20h | S3 | EXE-016, EXE-010 | `00-Eunoia-Portfolio-OS/README.md` created; `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/`, `dashboard/` populated with canonical structure. | Manual inspection, `test_e2e_init` | Populated EPOS directories and README. | FABLE-P0#24/25 |
| EXE-043 | Integration, property, and CLI tests | P0 | 40h | S3 | EXE-001 to EXE-042 | Unit coverage ≥ 80% for Core/Context services; integration tests cover `scan → propose → confirm → context`; property tests verify immutability, append-only, supersession, reference integrity; CLI smoke tests pass. | `pytest` suite, coverage report | CI-ready test suite in `tests/`. | FABLE-P0#12, 08_EXPECTED_OUTPUTS#26-30 |
| EXE-044 | Documentation and migration guide | P1 | 20h | S3 | EXE-041, EXE-042 | README per library/service, `ARCHITECTURE.md`, `CONTRIBUTING.md`, `docs/migration.md`, API docs skeleton; no duplication of governance canon. | Manual inspection | Developer and operator documentation. | 08_EXPECTED_OUTPUTS#31-35 |

---

## 4. Excluded, EPOS-Covered, Completed, or Out-of-Scope Tasks

These items were reviewed and intentionally removed from the Phase 1 execution backlog.

| ID / Source | Title | Disposition | Rationale |
|-------------|-------|-------------|-----------|
| WP-01 | Constitution Amendment | **EPOS-covered** | Governance documents are owned by EPOS; Fable must not edit the Constitution or Charter. |
| WP-02 | Governance Charter Amendment | **EPOS-covered** | Charter amendments are EPOS governance work, not implementation work. |
| FABLE-P0#1-6 | Domain/Identity/Reference/Trust/Events/Config libraries | **Completed/planning → included as EXE-001 to EXE-006** | These are the missing shared libraries to build; the EPOS *concepts* exist, implementations do not. |
| AICB `ProjectScanner` / `FileSystemReader` | Project scanning and file walking | **Reuse — do not rebuild** | Existing AICB code is reused inside `eunoia-context-engine`. |
| AICB `GitReader` | Git metadata reading | **Reuse — do not rebuild** | Existing AICB code is reused. |
| AICB detectors and `DependencyParser` | Language/framework/package/dependency detection | **Reuse — do not rebuild** | Existing AICB detectors cover 21+ languages, 30+ frameworks, 18+ package managers, 10+ manifests. |
| AICB `KnowledgeExtractor` | Knowledge/decision/concept/evidence extraction | **Reuse — do not rebuild** | Existing algorithmic pipeline is wrapped and extended, not reimplemented. |
| AICB generators | `AI_CONTEXT.md`, `PROJECT_SUMMARY.md`, `FILE_TREE.md`, etc. | **Reuse — do not rebuild** | Existing generators reused; output hardened to be append-only. |
| AICB `Orchestrator` + `Settings` + `prepare-ai-context` | Multi-project orchestration, config, CLI | **Reuse — do not rebuild** | `prepare-ai-context` preserved; `eunoia` CLI added alongside it. |
| `memory-engine` | Context-derived memory | **Out of scope (Phase 2+)** | Future Intelligence layer per `EUNOIA_FABLE_IMPLEMENTATION_PLAN` P2/P3. |
| `knowledge-graph` | Entity/concept graph | **Out of scope (Phase 2+)** | Future module; relationships in Phase 1 are stored as records. |
| `intelligence-engine` | Reasoning, recommendations, risk detection | **Out of scope (Phase 2+)** | Future module; no reasoning required for Phase 1. |
| `gateway-service` | Model routing and guardrails | **Out of scope (Phase 2+)** | Future AI Gateway. |
| `agent-service` | Long-running/task-scoped agents | **Out of scope (Phase 2+)** | Future Agent runtime. |
| `dashboard` / `web-ui` / `saas` / `marketplace` | Product layer | **Out of scope (Phase 2+)** | Future product deliverables. |
| `mcp-plugin` | Model Context Protocol server | **Out of scope (Phase 2+)** | Future plugin. |
| GitHub / Slack / Notion / IDE integrations | External system integrations | **Out of scope (Phase 2+)** | Listed in FABLE objective as out of scope. |
| LLM training / new LLM | Training or hosting models | **Out of scope** | Use existing model providers as optional plugins. |
| Rewriting EPOS governance documents | Canon authorship | **Forbidden** | Fable may not rewrite Constitution, Charter, or Conceptual Architecture. |
| Rewriting AI Context Builder | Engine replacement | **Forbidden** | AICB is reused, not replaced. |
| PIPE-029 | Project-level `eunoia-config` overrides | **Deferred to Phase 2** | Workspace-level and CLI-level config are sufficient for Phase 1 demo; per-project overrides are a P2 enhancement. |

---

## 5. Definition of Done (Global)

1. All P0 tasks are implemented, tested, and reviewed.
2. The full demo sequence succeeds in a clean environment:
   ```text
   eunoia init
   eunoia scan /path/to/projects
   eunoia propose --from /path/to/ai-ready
   eunoia confirm --id KB-YYYY-MM-DD-NNN
   eunoia context --session SES-YYYY-MM-DD-NNN
   eunoia review
   ```
3. No AICB output is canonical without human confirmation.
4. No Core record is deleted; only superseded.
5. Test coverage ≥ 80% for Core and Context services.
6. All actions are recorded in Session Records and the Event Log.

---

*End of 16_MASTER_EXECUTION_BACKLOG.md*
