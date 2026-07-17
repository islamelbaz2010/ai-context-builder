# 02 Portfolio Reuse Audit — Eunoia Platform Phase 1

**Date:** 2026-07-16  
**Scope:** `EXE-001`–`EXE-044` from `16_MASTER_EXECUTION_BACKLOG.md` audited against both repositories:
- `AI-TOOLS/ai-context-builder`
- `00-Eunoia-Portfolio-OS`
**Objective:** Identify existing reusable code, governance definitions, conceptual models, and canonical assets to prevent duplicate engineering.

---

## 1. Executive Summary

- **44 EXE tasks** were audited against both repositories.
- **42 tasks** are `MERGE` — extend existing `ai-context-builder` code or EPOS canonical definitions.
- **2 tasks** remain `IMPLEMENT` — no reusable runtime model or specification exists.
- **0 tasks** are pure `REUSE` as-is; every Phase 1 deliverable requires at least EPOS-specific adaptation.
- **22 tasks** were converted from `IMPLEMENT` to `MERGE` because `00-Eunoia-Portfolio-OS` already contains the governance, identity, reference, trust, decision, knowledge, session, and context models those tasks were going to invent.
- Estimated engineering saved by reuse/merge: **~579.6 hours** out of **1,145 hours** (~50.6%).
- Remaining implementation effort: **~565.4 hours**.

**Final status:** `ONE FINAL CHANGE REQUIRED` before coding.  
The canonical EPOS confidence scale uses `High / Medium / Low / Speculative` (EPOS_GOVERNANCE_CHARTER_v1.1.md Section 5.6, GOVERNANCE_GLOSSARY.md), while `EXE-022` and the AICB `ConfidenceLevel` enum use `High / Medium / Low / Unknown`. This must be reconciled before Sprint 1 so the `eunoia` confidence model is EPOS-compliant. All other tasks are ready to merge or implement.

---

## 2. Repository Comparison

| Repository | Role | Existing Reusable Assets | Gaps | Reuse Strategy |
|---|---|---|---|---|
| `AI-TOOLS/ai-context-builder` | Context engine | Python domain entities, config loader (`Settings`/`config_schema.json`), `ProjectScanner`, `FileSystemReader`, `GitReader`, `KnowledgeExtractor`, all generators, `Orchestrator`, `prepare-ai-context` CLI, tests and fixtures. | No EPOS governance, identity allocator, reference/pointer resolver, trust enforcement, append-only event store, human-confirmation workflow, or Core record store. | Extend AICB classes with EPOS canonical models (`MERGE`). Do not rebuild the scanner/extractor/generator stack. |
| `00-Eunoia-Portfolio-OS` | EPOS canon & architecture | Constitution, Governance Charter, Conceptual Architecture, Master Execution Plan, Governance Glossary, Decision Matrix, Traceability, Canon Spec, Integration Plan, Module Map, Repository Strategy, Reuse Matrix, pre-operational session record, empty directory skeleton. | No runnable libraries/services, no filled templates, README is empty, `ai_context_config.yaml` is an ungoverned ad-hoc integration artifact. | Use as the authoritative source of truth for domain/identity/reference/trust/session/registry/decision/knowledge/context models. Implementations must map to these definitions (`MERGE`). |

---

## 3. EXE Task Matrix

| Task | Current Decision | Reusable Asset | Repository | File / Section | Reuse % | Eng. Saved | Final Decision |
|---|---|---|---|---|---|---|---|
| EXE-001 `eunoia-domain` shared entities | MERGE | AICB `entities.py`/`interfaces.py`; EPOS canonical object types, identity, reference/pointer models | AICB + EPOS | `src/ai_context_builder/domain/entities.py`, `src/ai_context_builder/domain/interfaces.py`, `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Sections 2.1–2.7, 3, 4, 5), `architecture/EUNOIA_CANON_SPEC.md` (Section 11) | 70% | 14.0h | MERGE |
| EXE-002 `eunoia-identity` ID allocator | IMPLEMENT | EPOS identity/identifier formats and ID conventions | EPOS | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 3), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 3.2), `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` (WP-08), `architecture/EUNOIA_MODULE_MAP.md` (`eunoia-identity`) | 35% | 8.75h | MERGE |
| EXE-003 `eunoia-references` reference/pointer model | IMPLEMENT | EPOS Reference/Pointer structural model | EPOS | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 4 Reference, Section 4.2 Pointer) | 35% | 10.5h | MERGE |
| EXE-004 `eunoia-trust` trust-domain rules | IMPLEMENT | EPOS Trust Domain concept and trust-domain membership | EPOS | `EPOS_CONSTITUTION_v1.2.md` (Article VI Principle 10), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Appendix A), `governance/GOVERNANCE_GLOSSARY.md` (Trust Domain) | 35% | 5.25h | MERGE |
| EXE-005 `eunoia-events` append-only event log | IMPLEMENT | NO — no EPOS event model or structured event store exists | — | N/A | 0% | 0.0h | IMPLEMENT |
| EXE-006 `eunoia-config` migration and schema | MERGE | AICB `Settings`/`config_schema.json`; EPOS legacy `ai_context_config.yaml` | AICB + EPOS | `src/ai_context_builder/config/settings.py`, `config_schema.json`, `ai_context_config.yaml` (EPOS root) | 65% | 16.25h | MERGE |
| EXE-007 `eunoia-core` Core record store and validation gate | IMPLEMENT | EPOS Record/Identity/Reference/Pointer structural model; AICB `Project`/`ScanState` persistence patterns | EPOS + AICB | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Sections 2–5), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Sections 3, 4, 5, 6), `src/ai_context_builder/domain/entities.py` (`Project`, `ScanState`) | 45% | 18.0h | MERGE |
| EXE-008 `identifier-service` runtime wrapper | IMPLEMENT | EPOS identity/identifier model | EPOS | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 3), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 3.2), `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` (WP-08) | 35% | 5.25h | MERGE |
| EXE-009 `reference-service` runtime wrapper | IMPLEMENT | EPOS Reference/Pointer model | EPOS | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 4) | 35% | 7.0h | MERGE |
| EXE-010 `registry-service` runtime wrapper | IMPLEMENT | EPOS Registry Entity model; AICB `Project`/`GitInfo` | EPOS + AICB | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.2), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 4), `governance/GOVERNANCE_GLOSSARY.md` (Entity), `src/ai_context_builder/domain/entities.py` (`Project`, `GitInfo`) | 40% | 10.0h | MERGE |
| EXE-011 `decision-log-service` runtime wrapper | IMPLEMENT | EPOS Decision model; AICB `DecisionRecord` | EPOS + AICB | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.3), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 3.1), `src/ai_context_builder/domain/entities.py` (`DecisionRecord`) | 40% | 8.0h | MERGE |
| EXE-012 `knowledge-base-service` runtime wrapper | IMPLEMENT | EPOS Knowledge Entry model; AICB `KnowledgeContext`/`Evidence`/`DomainConcept` | EPOS + AICB | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.4), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 5), `src/ai_context_builder/domain/entities.py` (`KnowledgeContext`, `Evidence`, `DomainConcept`) | 40% | 8.0h | MERGE |
| EXE-013 `session-record-service` runtime wrapper | IMPLEMENT | EPOS Session Record model; pre-operational session record template | EPOS | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.5), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 6.2), `sessions/SES-2026-07-15-001.md` | 40% | 8.0h | MERGE |
| EXE-014 `trust-domain-service` runtime wrapper | IMPLEMENT | EPOS Trust Domain concept; AICB ignore-dir/file patterns | EPOS + AICB | `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Appendix A, Section 2.1), `governance/GOVERNANCE_GLOSSARY.md` (Trust Domain), `src/ai_context_builder/config/settings.py` (ignore dirs/patterns) | 35% | 5.25h | MERGE |
| EXE-015 `notification-service` runtime wrapper | IMPLEMENT | NO — no notification model exists in either repo | — | N/A | 0% | 0.0h | IMPLEMENT |
| EXE-016 `eunoia init` workspace initializer | IMPLEMENT | EPOS/Integration Plan directory skeleton and target-state architecture; AICB config generation | EPOS + AICB | `architecture/EUNOIA_INTEGRATION_PLAN.md` (Section 3, Phase A), `architecture/EUNOIA_REPOSITORY_STRATEGY.md` (Sections 5, 10), `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` (WP-10), `src/ai_context_builder/config/settings.py` | 30% | 4.5h | MERGE |
| EXE-017 `eunoia-context-engine` package refactor | MERGE | AICB entire package | AICB | `src/ai_context_builder/`, `pyproject.toml` (entry point `prepare-ai-context`) | 80% | 24.0h | MERGE |
| EXE-018 Governed `eunoia-config` integration with AICB | MERGE | AICB `Settings`/`cli.py`; EPOS legacy config to migrate | AICB + EPOS | `src/ai_context_builder/config/settings.py`, `src/ai_context_builder/cli.py`, `config_schema.json`, `ai_context_config.yaml` (EPOS root) | 60% | 9.0h | MERGE |
| EXE-019 Registry auto-discovery and repository identity | MERGE | AICB `ProjectScanner`/`FileSystemReader`/`GitReader`; EPOS Registry Entity model | AICB + EPOS | `src/ai_context_builder/application/scanner.py`, `src/ai_context_builder/infrastructure/filesystem.py`, `src/ai_context_builder/infrastructure/git_reader.py`, `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.2), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 4) | 55% | 16.5h | MERGE |
| EXE-020 Chunked file reading and pointer generation | MERGE | AICB `FileSystemReader`/`ScanConfig`/`OutputConfig` | AICB | `src/ai_context_builder/infrastructure/filesystem.py`, `src/ai_context_builder/config/settings.py` (`ScanConfig.max_file_size_kb`, `OutputConfig.max_file_size_kb`) | 65% | 16.25h | MERGE |
| EXE-021 Governance-aware extraction layer | MERGE | AICB `KnowledgeExtractor`; EPOS authority tiers and AI participant rules | AICB + EPOS | `src/ai_context_builder/application/knowledge/extractor.py`, `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 1.1, 2.1), `governance/GOVERNANCE_DECISION_MATRIX.md` | 70% | 21.0h | MERGE |
| EXE-022 EPOS-aligned confidence model and evidence index | MERGE | AICB `ConfidenceLevel`/`Evidence`/`EvidenceIndexGenerator`; EPOS confidence/evidence rules | AICB + EPOS | `src/ai_context_builder/domain/entities.py` (`ConfidenceLevel`, `Evidence`), `src/ai_context_builder/application/generators/evidence_index_generator.py`, `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 5.6/5.7), `governance/GOVERNANCE_GLOSSARY.md` (Confidence Level), `architecture/EUNOIA_CANON_SPEC.md` (Section 4.5) | 65% | 19.5h | MERGE |
| EXE-023 Hybrid decision / mission / vision extractor | MERGE | AICB `KnowledgeExtractor`/`DecisionHistoryGenerator`; EPOS Decision model | AICB + EPOS | `src/ai_context_builder/application/knowledge/extractor.py`, `src/ai_context_builder/application/generators/decision_history_generator.py`, `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.3), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 3.1) | 55% | 27.5h | MERGE |
| EXE-024 Multi-source mission and vision extraction | MERGE | AICB `KnowledgeExtractor`/`KnowledgeSummaryGenerator` | AICB | `src/ai_context_builder/application/knowledge/extractor.py`, `src/ai_context_builder/application/generators/knowledge_summary_generator.py`, `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 5.2/5.7) | 55% | 16.5h | MERGE |
| EXE-025 Typed entity extraction and canonicalization | MERGE | AICB `DomainConcept`/`DomainModelGenerator`; EPOS Registry Entity types | AICB + EPOS | `src/ai_context_builder/domain/entities.py` (`DomainConcept`), `src/ai_context_builder/application/generators/domain_model_generator.py`, `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.2, 2.7), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 4.1) | 55% | 19.25h | MERGE |
| EXE-026 Trust-domain filtering for extraction and context | MERGE | AICB `FileSystemReader`/`KnowledgeExtractor`/`ContextGenerator`; EPOS Trust Domain | AICB + EPOS | `src/ai_context_builder/infrastructure/filesystem.py`, `src/ai_context_builder/application/knowledge/extractor.py`, `src/ai_context_builder/application/generators/context_generator.py`, `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Appendix A) | 55% | 13.75h | MERGE |
| EXE-027 Append-only output and immutable ai-ready artifacts | MERGE | AICB `Orchestrator`; EPOS immutability/supersession rules | AICB + EPOS | `src/ai_context_builder/application/orchestrator.py`, `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.1 immutability, Section 5 Structural Model/supersession), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 3.3 status) | 60% | 15.0h | MERGE |
| EXE-028 `knowledge-bridge` ingestion bridge | IMPLEMENT | AICB `KnowledgeContext`/`Evidence`; EPOS Knowledge Entry model; Integration Plan bridge mapping | AICB + EPOS | `src/ai_context_builder/domain/entities.py` (`KnowledgeContext`, `Evidence`), `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.4), `architecture/EUNOIA_INTEGRATION_PLAN.md` (Layer 5) | 40% | 8.0h | MERGE |
| EXE-029 `decision-bridge` ingestion bridge | IMPLEMENT | AICB `DecisionRecord`; EPOS Decision model; Integration Plan mapping | AICB + EPOS | `src/ai_context_builder/domain/entities.py` (`DecisionRecord`), `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.3), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 3), `architecture/EUNOIA_INTEGRATION_PLAN.md` (Layer 5) | 40% | 10.0h | MERGE |
| EXE-030 `concept-bridge` ingestion bridge | IMPLEMENT | AICB `DomainConcept`; EPOS Knowledge Entry model; Integration Plan mapping | AICB + EPOS | `src/ai_context_builder/domain/entities.py` (`DomainConcept`), `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.4), `architecture/EUNOIA_INTEGRATION_PLAN.md` (Layer 5) | 40% | 8.0h | MERGE |
| EXE-031 `evidence-bridge` ingestion bridge | IMPLEMENT | AICB `Evidence`; EPOS Reference/Pointer model; Integration Plan mapping | AICB + EPOS | `src/ai_context_builder/domain/entities.py` (`Evidence`), `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 4), `architecture/EUNOIA_INTEGRATION_PLAN.md` (Layer 5) | 40% | 10.0h | MERGE |
| EXE-032 `manifest-bridge` ingestion bridge | MERGE | AICB `ManifestGenerator`/`TechStackGenerator`/`DependenciesGenerator`/`scanner.py`; EPOS Registry Entity types | AICB + EPOS | `src/ai_context_builder/application/generators/manifest_generator.py`, `src/ai_context_builder/application/generators/tech_stack_generator.py`, `src/ai_context_builder/application/generators/dependencies_generator.py`, `src/ai_context_builder/application/scanner.py`, `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 4.1) | 65% | 9.75h | MERGE |
| EXE-033 `portfolio-bridge` and cross-project relationships | MERGE | AICB `CrossProjectMapGenerator`/`CompanyIndexGenerator`/`DependencySet`; EPOS Relationship model | AICB + EPOS | `src/ai_context_builder/application/generators/cross_project_map_generator.py`, `src/ai_context_builder/application/generators/company_index_generator.py`, `src/ai_context_builder/domain/entities.py` (`DependencySet`), `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 2.7 Relationship), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 4.3) | 65% | 16.25h | MERGE |
| EXE-034 Pre-publish validation pipeline | IMPLEMENT | EPOS governance rules for ID/reference/trust/authority/evidence; AICB config validation | EPOS + AICB | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Sections 2–5), `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Sections 2.1, 3, 4, 5), `src/ai_context_builder/config/settings.py`, `config_schema.json` | 45% | 15.75h | MERGE |
| EXE-035 Duplicate detection and canonical objects | IMPLEMENT | EPOS identity/One Home structural model; AICB `DomainConcept`/`DependencySet` | EPOS + AICB | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 3 Identity, Section 5 Structural Model), `EPOS_CONSTITUTION_v1.2.md` (One Home), `src/ai_context_builder/domain/entities.py` | 30% | 10.5h | MERGE |
| EXE-036 Broken reference / pointer detection | IMPLEMENT | EPOS Reference/Pointer model; AICB `Evidence.source_path` strings | EPOS + AICB | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` (Section 4), `src/ai_context_builder/domain/entities.py` (`Evidence`) | 40% | 10.0h | MERGE |
| EXE-037 Governance Health Score | IMPLEMENT | EPOS Governance Health Score formula; AICB `CompanyIndexGenerator` maturity scoring | EPOS + AICB | `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Section 12), `governance/GOVERNANCE_GLOSSARY.md` (Governance Health Score), `src/ai_context_builder/application/generators/company_index_generator.py` | 65% | 16.25h | MERGE |
| EXE-038 Plugin loader and export plugins | MERGE | AICB `domain/interfaces.py`; `pyproject.toml` entry points | AICB | `src/ai_context_builder/domain/interfaces.py`, `pyproject.toml` | 65% | 19.5h | MERGE |
| EXE-039 `EunoiaContextBundle` format and `context-service` | IMPLEMENT | AICB `ContextGenerator`/`ImportantFilesGenerator`; EPOS Context Bundle definition | AICB + EPOS | `src/ai_context_builder/application/generators/context_generator.py`, `src/ai_context_builder/application/generators/important_files_generator.py`, `architecture/EUNOIA_CANON_SPEC.md` (Section 6.4), `architecture/EUNOIA_INTEGRATION_PLAN.md` (Layer 4/5) | 55% | 24.75h | MERGE |
| EXE-040 Human confirmation workflow | IMPLEMENT | EPOS Governance Decision Matrix confirm/reject/escalate rules; Integration Plan flow | EPOS | `governance/GOVERNANCE_DECISION_MATRIX.md`, `EPOS_GOVERNANCE_CHARTER_v1.1.md` (Sections 2.1, 2.4, 2.5, 2.7, 3.3), `architecture/EUNOIA_INTEGRATION_PLAN.md` (Section 5.3) | 45% | 18.0h | MERGE |
| EXE-041 `eunoia` CLI commands | MERGE | AICB `cli.py`/`prepare-ai-context`; Integration Plan command list | AICB + EPOS | `src/ai_context_builder/cli.py`, `pyproject.toml`, `architecture/EUNOIA_INTEGRATION_PLAN.md` (Section 4/6) | 70% | 28.0h | MERGE |
| EXE-042 EPOS repository architecture population and README | MERGE | EPOS empty directory skeleton; Integration Plan/Repository Strategy target state | EPOS | `architecture/EUNOIA_REPOSITORY_STRATEGY.md` (Sections 5, 10), `architecture/EUNOIA_INTEGRATION_PLAN.md` (Section 3), `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` (WP-10), `00-Eunoia-Portfolio-OS` empty dirs, `README.md` | 60% | 12.0h | MERGE |
| EXE-043 Integration, property, and CLI tests | MERGE | AICB tests and fixtures | AICB | `tests/`, `tests/fixtures/` | 60% | 24.0h | MERGE |
| EXE-044 Documentation and migration guide | MERGE | AICB `README.md`/`docs/`; EPOS governance docs (do not duplicate) | AICB + EPOS | `README.md`, `docs/`, `EPOS_CONSTITUTION_v1.2.md`, `EPOS_GOVERNANCE_CHARTER_v1.1.md`, `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | 60% | 12.0h | MERGE |

---

## 4. Duplicate Knowledge Found

The following concepts are defined in both repositories. The resolution is always to use the EPOS canonical definition as the source of truth and merge/adapt the AICB implementation to it.

| Duplicate Concept | AICB Definition | EPOS Canonical Definition | Resolution |
|---|---|---|---|
| **Confidence / ConfidenceLevel** | `ConfidenceLevel` enum: `High / Medium / Low / Unknown` (`src/ai_context_builder/domain/entities.py`) | `Confidence Level`: `High / Medium / Low / Speculative` (`EPOS_GOVERNANCE_CHARTER_v1.1.md` Section 5.6, `governance/GOVERNANCE_GLOSSARY.md`) | **Final change required.** `EXE-022` acceptance criteria must be aligned to EPOS `Speculative`; AICB `UNKNOWN` maps to EPOS `Speculative`. |
| **Decision** | `DecisionRecord` dataclass (`src/ai_context_builder/domain/entities.py`) | `Decision` canonical object type (`EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` Section 2.3) | MERGE: extend `DecisionRecord` to EPOS `Decision` fields and status lifecycle. |
| **Knowledge / Knowledge Entry** | `KnowledgeContext`, `DomainConcept`, `Evidence` (`src/ai_context_builder/domain/entities.py`) | `Knowledge Entry` canonical object type (`EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` Section 2.4) | MERGE: bridge AICB extraction outputs to EPOS Knowledge Entry records. |
| **Evidence** | `Evidence` dataclass with `source_path` string | `Evidence` (Knowledge Base) concept with traceable source material (`governance/GOVERNANCE_GLOSSARY.md`) | MERGE: convert `Evidence.source_path` into typed EPOS `Reference`/`Pointer` records. |
| **Session / Session Record** | `ScanState`, session artifacts (`sessions/SES-2026-07-15-001.md` is an EPOS pre-operational template, not AICB) | `Session Record` canonical object type (`EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` Section 2.5) | MERGE: build `session-record-service` from EPOS Session Record format. |
| **Context / Context Bundle** | `ContextGenerator` output and `AI_CONTEXT.md` | `Eunoia Context Bundle` (`architecture/EUNOIA_CANON_SPEC.md` Section 6.4) | MERGE: evolve AICB context generation to emit the EPOS-defined `EunoiaContextBundle`. |
| **Registry / Project** | `Project`, `GitInfo`, `DependencySet` (`src/ai_context_builder/domain/entities.py`) | `Registry Entity` canonical object type (`EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` Section 2.2, `EPOS_GOVERNANCE_CHARTER_v1.1.md` Section 4.1) | MERGE: map AICB `Project` metadata to EPOS Registry Entity proposals. |
| **Reference / Pointer** | `Evidence.source_path` and plain path strings | `Reference` (Section 4.1) and `Pointer` (Section 4.2) canonical types (`EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md`) | MERGE: replace plain source paths with typed `Reference`/`Pointer` objects. |
| **Trust Domain** | `ignore_dirs`/`ignore_file_patterns` in `Settings` | `Trust Domain` and `Trust Domain Membership` (`EPOS_GOVERNANCE_CHARTER_v1.1.md` Appendix A, `governance/GOVERNANCE_GLOSSARY.md`) | MERGE: extend file/record filtering with EPOS trust-domain semantics. |
| **Identity / Identifier** | Project names and file paths | Permanent identifiers assigned at creation (`EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` Section 3, `EPOS_GOVERNANCE_CHARTER_v1.1.md` Section 3.2) | MERGE: add `IdentityAllocator` that follows EPOS ID formats. |
| **Event / Append-only log** | Plain text log and `.ai_context_state.json` | No EPOS `Event` canonical type defined beyond `Record` and `Session Record` | IMPLEMENT: create new `eunoia-events` append-only structured event store. |

---

## 5. Reusable Canonical Models

The following EPOS/Portfolio-OS assets are reusable as the authoritative source of truth for Sprint 1 implementation.

| Model | Source File | Section | What It Defines |
|---|---|---|---|
| **Record** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 2.1 | Base canonical object: permanent identifier, authorizing principal, date, type, immutability, references. |
| **Registry Entity** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 2.2 | Entity types, owner, lifecycle state, pointers, relationships. |
| **Decision** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 2.3 | Tier, status, reasoning, references to other records. |
| **Knowledge Entry** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 2.4 | Lifecycle state, confidence, applicability conditions, references. |
| **Session Record** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 2.5 | Session ID, sponsoring principal, date, references to decisions/knowledge. |
| **Weekly Review Record** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 2.6 | Review ID, period, session references, Governance Health Score. |
| **Relationship** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 2.7 | Directed link between two Registry Entities, type, direction, authorizing principal. |
| **Identity** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 3 | Permanent, unique, assigned-at-creation, never-changed identifiers. |
| **Reference** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 4.1 | Typed link from one EPOS Record to another by permanent ID. |
| **Pointer** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 4.2 | Link to an external location (file, URL, line range, commit). |
| **Structural Model** | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Section 5 | How Registry, Decision Log, Knowledge Base, and Session Records relate. |
| **Authority Tiers** | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Section 2.1 | Constitutional, Architectural, Strategic, Tactical, Operational, AI Agent, Observer. |
| **Decision Log Record Types** | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Section 3.1 | Required fields and 14 record types for Decision Log entries. |
| **ID Format Conventions** | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Section 3.2 | `DL-`, `REG-[TYPE]-...`, `KB-`, `SES-`, `WR-` formats. |
| **Registry Governance** | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Section 4 | Entity types, lifecycle, ownership, modification log. |
| **Knowledge Base Governance** | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Section 5 | Entry fields, status lifecycle, confidence levels, evidence, correction/supersession/retirement. |
| **Session Governance** | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Section 6 | Five session phases, Session Record format, abandonment/failure. |
| **Weekly Review** | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Section 7 | Review process, Escalation List, Open Items List, schedule. |
| **Governance Health Score** | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Section 12 | Composite score and four component formulas. |
| **Trust Domain Membership** | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Appendix A | Current trust domain members and instance ID. |
| **Governance Glossary** | `governance/GOVERNANCE_GLOSSARY.md` | All terms | Canonical definitions of every EPOS governance term. |
| **Governance Decision Matrix** | `governance/GOVERNANCE_DECISION_MATRIX.md` | All sections | Authority matrix: who may do what with each object type. |
| **Identifier System** | `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` | WP-08 (Section 5) | ID scheme for all EPOS record types. |
| **Repository Architecture** | `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` | WP-10 (Section 5) | Folder hierarchy, naming conventions, branch strategy. |
| **Eunoia / EPOS / AICB Definitions** | `architecture/EUNOIA_CANON_SPEC.md` | Sections 1–4, 8–11 | Canonical definitions of platform concepts and Context Bundle contents. |
| **Context Bundle** | `architecture/EUNOIA_CANON_SPEC.md` | Section 6.4 | Standard container: session metadata, knowledge, decisions, registry, files, concepts, evidence, guardrails. |
| **Confidence Levels** | `architecture/EUNOIA_CANON_SPEC.md` | Section 4.5 | `High / Medium / Low / Unknown` (Canon Spec) — see duplicate note above. |
| **Module Map** | `architecture/EUNOIA_MODULE_MAP.md` | Core / Service / Library tables | Responsibilities and dependencies for every module. |
| **Integration Plan** | `architecture/EUNOIA_INTEGRATION_PLAN.md` | Sections 3–5 | Target state, data flows, bridge mapping, CLI commands, migration steps. |
| **Repository Strategy** | `architecture/EUNOIA_REPOSITORY_STRATEGY.md` | Sections 5, 10, 12 | Repo topology, versioning, dependency flow. |
| **Reuse Matrix** | `architecture/EUNOIA_REUSE_MATRIX.md` | Reuse Matrix table | Already maps AICB/EPOS assets to platform modules. |
| **Session Record Template** | `sessions/SES-2026-07-15-001.md` | Entire file | Pre-operational Session Record following Charter Section 6.2 format. |
| **Directory Skeleton** | `00-Eunoia-Portfolio-OS` root | `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/`, `dashboard/` | Empty canonical directories to be populated by `eunoia init`. |

---

## 6. Tasks Converted

### IMPLEMENT → MERGE

The following 22 tasks were `IMPLEMENT` in the `01_IMPLEMENTATION_AUDIT` but now become `MERGE` because `00-Eunoia-Portfolio-OS` already defines the canonical models, ID formats, trust-domain rules, record types, or bridge mappings they would otherwise have to invent:

- EXE-002 `eunoia-identity`
- EXE-003 `eunoia-references`
- EXE-004 `eunoia-trust`
- EXE-007 `eunoia-core`
- EXE-008 `identifier-service`
- EXE-009 `reference-service`
- EXE-010 `registry-service`
- EXE-011 `decision-log-service`
- EXE-012 `knowledge-base-service`
- EXE-013 `session-record-service`
- EXE-014 `trust-domain-service`
- EXE-016 `eunoia init`
- EXE-028 `knowledge-bridge`
- EXE-029 `decision-bridge`
- EXE-030 `concept-bridge`
- EXE-031 `evidence-bridge`
- EXE-034 pre-publish validation pipeline
- EXE-035 duplicate detection and canonical objects
- EXE-036 broken reference / pointer detection
- EXE-037 Governance Health Score
- EXE-039 `EunoiaContextBundle` and `context-service`
- EXE-040 human confirmation workflow

### IMPLEMENT → REUSE

- None. Every Phase 1 task requires EPOS-specific adaptation, so no EXE task can be taken as-is without modification.

---

## 7. Estimated Engineering Saved

| Decision | Count | Estimated Hours Saved | Remaining Effort |
|---|---|---|---|
| MERGE | 42 | 579.6 h | 565.4 h (derived from original 1,145 h minus saved) |
| IMPLEMENT | 2 | 0.0 h | 30.0 h |
| REUSE | 0 | 0.0 h | 0.0 h |
| **Total** | **44** | **579.6 h** | **565.4 h** |

- **Original Phase 1 backlog effort:** 1,145 h
- **Percentage saved by reuse/merge:** ~50.6%
- **Largest savings:** EXE-017 (24 h), EXE-041 (28 h), EXE-023 (27.5 h), EXE-039 (24.75 h), EXE-043 (24 h).

---

## 8. Final Recommendation

**ONE FINAL CHANGE REQUIRED**

Sprint 1 may begin immediately after this single alignment:

1. **Align `EXE-022` confidence levels with EPOS.**  
   - `EPOS_GOVERNANCE_CHARTER_v1.1.md` Section 5.6 and `governance/GOVERNANCE_GLOSSARY.md` define the canonical confidence scale as `High / Medium / Low / Speculative`.
   - AICB `ConfidenceLevel` (`src/ai_context_builder/domain/entities.py`) and `EXE-022` acceptance criteria currently use `High / Medium / Low / Unknown`.
   - **Final change:** Update `EXE-022` to emit an EPOS-aligned `ConfidenceLevel` of `High / Medium / Low / Speculative` and map AICB `ConfidenceLevel.UNKNOWN` to EPOS `Speculative` (or an equivalent pre-proposal state that is converted before a KB entry is created).

After this change:
- All 42 `MERGE` tasks can start by extending existing AICB code against EPOS canonical definitions.
- The 2 `IMPLEMENT` tasks (`EXE-005 eunoia-events`, `EXE-015 notification-service`) can be built fresh because no runtime model exists for either.
- No AICB runtime capability needs to be rebuilt; no EPOS governance document needs to be rewritten.

**Then status becomes `READY FOR CODING`.**

---

*End of 02_PORTFOLIO_REUSE_AUDIT.md*
