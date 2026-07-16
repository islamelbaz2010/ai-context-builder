# Final Backlog — Eunoia Context Engine Phase 1

**Scope:** only work required to make the current `ai-context-builder` implementation Production Ready.  
**Rules applied:** obsolete tasks removed, duplicated work merged, oversized tasks split, remaining work ordered by engineering dependency.  
**Source of truth:** the existing code under `src/ai_context_builder`.

| ID | Final Task | Priority | Est. Effort | Depends On | Existing Modules to Reuse | What Must Still Be Built |
|----|------------|----------|-------------|------------|---------------------------|--------------------------|
| **B-01** | **Trust-aware scan output & ai-ready immutability** | P0 | 12h | EXE-017, EXE-020 | `TrustFilter` (`domain/trust.py`), `Orchestrator` (`application/orchestrator.py`), `ValidationGate` (`infrastructure/core_store.py`) | Wire `TrustFilter` into `Orchestrator._generate_output` so `AI_READY/*.md` is filtered by session trust domain; make `AI_READY/<project>` append-only by versioning directories/files and adding `supersedes` metadata instead of overwriting. |
| **B-02** | **Ingestion bridge pipeline — project-level proposals** | P0 | 18h | B-01 | `KnowledgeBaseService` (`application/services/knowledge_base_service.py`), `DecisionLogService` (`application/services/decision_log_service.py`), `RegistryService` (`application/services/registry_service.py`), `KnowledgeExtractor` (`application/knowledge/extractor.py`) | Single bridge module that converts `KnowledgeContext` (mission/vision/business/architecture/priorities/risks), `DecisionRecord`s, and `DomainConcept`s into `proposals/knowledge/KB-...`, `proposals/decisions/DL-...`, and `proposals/registry/REG-...` records. Replaces EXE-028/029/030/032. |
| **B-03** | **Manifest / registry bridge wiring in CLI scan** | P0 | 6h | B-02 | `ProjectScanner._emit_registry_proposal` (`application/scanner.py`), `PersistentIdentityAllocator` (`domain/identity.py`), `CoreRecordStore` (`infrastructure/core_store.py`) | Update `prepare-ai-context`/`eunoia scan` to instantiate `RegistryService` and pass it to `ProjectScanner` so `REG-REPO-...` proposals are actually written. |
| **B-04** | **Cross-project relationship bridge** | P0 | 12h | B-02 | `CrossProjectMapGenerator` (`application/generators/cross_project_map_generator.py`), `RegistryService` | Emit `proposals/registry/REL-...` records for `depends-on`/`shares-tech` relationships inferred from `DependencySet`s and tech stacks. |
| **B-05** | **Evidence bridge — from `Evidence`/`Pointer` to resolvable records** | P0 | 10h | B-02 | `EvidenceIndexGenerator` (`application/generators/evidence_index_generator.py`), `ReferenceResolver` (`domain/references.py`) | Persist evidence as `references/` records or link each `KB-...`/`DL-...` proposal to `Pointer` entries; ensure all pointers can be resolved. |
| **B-06** | **EunoiaContextBundle service & `eunoia context` CLI** | P0 | 20h | B-02, B-05 | `ContextBundle` (`domain/eunoia_entities.py`), `TrustDomainService` (`application/services/trust_domain_service.py`), `SessionRecordService` (`application/services/session_record_service.py`), `CoreRecordStore` | Implement `ContextBundleService` that, given a `SES-...` id, collects relevant `KB`/`DL`/`REG` records filtered by trust domain, serializes a bounded JSON bundle, and writes `contexts/CTX-...` (`.json` + `.md`). Add `eunoia context --session SES-...`. |
| **B-07** | **Human confirmation workflow — `eunoia confirm` / `reject`** | P0 | 14h | B-02, B-06 | `KnowledgeBaseService`, `DecisionLogService`, `NotificationService` (`application/services/notification_service.py`), `EventLogger` (`domain/events.py`) | Add CLI commands that load a `PROPOSED` record, create a `RATIFIED` copy in `knowledge/`/`decisions/` (or set `REJECTED` with reason), log `record_ratified`/`record_rejected` events, and emit notifications. |
| **B-08** | **`eunoia propose` and `eunoia review` CLI commands** | P0 | 10h | B-02, B-04, B-07 | `Orchestrator`, ingestion bridge, `ContextBundleService` | `propose` runs B-02/B-04/B-05 over a scan output directory; `review` prints a workspace summary of pending proposals, sessions, and latest events. |
| **B-09** | **Pre-publish validation pipeline** | P0 | 16h | B-02, B-05, B-06 | `ValidationGate`, `ReferenceResolver`, `EventLogger` | Run validation over every `ai-ready` and `proposals/*` artifact before write: ID format, reference/pointer integrity, trust domain, authority tier, evidence presence. Failures produce `events/EVT-VALIDATION_FAILED-...` and block the write; successes produce `generated/ai-ready/<project>/VALIDATION_REPORT.md`. |
| **B-10** | **Broken reference / pointer integrity scan** | P0 | 10h | B-09 | `ReferenceResolver`, `EventLogger`, `CoreRecordStore` | Walk all `proposals/` and `knowledge/` records, resolve every `Pointer`/`Reference`, emit `POINTER_BROKEN`/`REFERENCE_BROKEN` events, and write `audit/REFERENCES.md`. |
| **B-11** | **Cross-project duplicate detection & canonical objects** | P1 | 14h | B-02, B-04 | `KnowledgeExtractor._canonicalize_concepts` (`application/knowledge/extractor.py`), `KnowledgeBaseService`, `RegistryService` | Extend concept deduplication across all scanned projects; generate `generated/ai-ready/<project>/CANONICAL_OBJECTS.md` and write `duplicate-of` relationships into `proposals/registry/REL-...` records. |
| **B-12** | **Governance Health Score report** | P1 | 10h | B-02, B-04, B-07 | `ClaudeProjectReadyGenerator._health_score` (`application/generators/claude_project_ready_generator.py`), `RegistryService`, `KnowledgeBaseService`, `DecisionLogService` | Compute per-project and workspace health scores from registry coverage, pending proposals, and decision coverage; output `generated/ai-ready/<project>/HEALTH_SCORE.md` and workspace `GOVERNANCE_HEALTH.md`. |
| **B-13** | **Plugin loader & `eunoia plugin` commands** | P1 | 18h | B-08 | `Settings`, `Orchestrator`, `ProjectScanner` | Load custom detectors/generators from entry points and a `plugins/` directory; add `eunoia plugin list` and `eunoia plugin load`. |
| **B-14** | **Integration, property, and CLI smoke tests** | P0 | 24h | B-01 to B-13 | All existing test fixtures (`tests/test_wave2.py`, `tests/test_wave3.py`, `tests/test_core_store.py`, `tests/test_services.py`) | Add `tests/test_e2e_cli.py` covering `init → scan → propose → confirm → context → review`; property tests for immutability, append-only writes, supersession chains, reference integrity; raise core/context service coverage to ≥80%. |
| **B-15** | **Documentation & migration guide** | P1 | 12h | B-14 | `README.md`, `PROJECT_SPEC.md`, existing `docs/architecture/` | Add per-service READMEs, top-level `ARCHITECTURE.md` for the runtime, `CONTRIBUTING.md`, and `docs/migration.md` (AICB v1 → v2 / `ai_context_config.yaml` → `eunoia-config.yaml`). |

## Merged / removed tasks

| Original ID(s) | Disposition | Rationale |
|----------------|-------------|-----------|
| EXE-026 | **Merged into B-01** | Trust filtering already works for records; the gap is applying it to `AI_READY` output and the context bundle. |
| EXE-027 | **Merged into B-01** | Append-only CoreRecordStore exists; the gap is making `AI_READY` directories/files immutable/versioned. |
| EXE-028, EXE-029, EXE-030, EXE-032 | **Merged into B-02** | All four bridges are thin adapters over the same `KnowledgeBaseService`, `DecisionLogService`, and `RegistryService` calls. Splitting them creates duplicated service-layer work. |
| EXE-031 | **Merged into B-05** | Evidence generation and pointer resolution already exist; missing piece is persistence/linkage into proposals. |
| EXE-033 | **Becomes B-04** | `CrossProjectMapGenerator` already computes relationships; only the EPOS `REL-...` record emission is missing. |
| EXE-034 | **Becomes B-09** | `ValidationGate` already validates Core record writes; missing piece is the full pre-publish pipeline and report. |
| EXE-035 | **Becomes B-11** | Same deduplication engine exists per-project; only cross-project and reporting layer missing. |
| EXE-036 | **Becomes B-10** | Pointer/reference resolution exists; missing piece is the integrity scan and `audit/REFERENCES.md` report. |
| EXE-037 | **Becomes B-12** | Health score logic exists in `ClaudeProjectReadyGenerator`; only EPOS report emission missing. |
| EXE-038 | **Becomes B-13** | No existing plugin loader; deferred to P1 because it is not on the critical production path. |
| EXE-039 | **Becomes B-06** | `ContextBundle` entity exists; missing piece is the service, CLI, and actual `contexts/CTX-...` write. |
| EXE-040 | **Merged into B-07** | Confirmation logic is missing; reuse Core store immutability and existing service `propose`/`mark_canonical` methods. |
| EXE-041 | **Split into B-06, B-07, B-08** | One CLI task is too large; commands have different dependencies and should ship incrementally. |
| EXE-042 | **Removed** | Population of an external `00-Eunoia-Portfolio-OS` EPOS repository is outside the `ai-context-builder` implementation scope and forbidden by the non-negotiable rules. |
| EXE-043 | **Becomes B-14** | Tests remain, but only meaningful after the backlog above is implemented. |
| EXE-044 | **Becomes B-15** | Documentation remains but depends on final CLI surface. |

## Ordering rule

1. Core correctness (trust, append-only output) → **B-01**  
2. Proposal generation (bridges) → **B-02, B-03, B-04, B-05**  
3. Context bundle & confirmation → **B-06, B-07**  
4. CLI surface → **B-08**  
5. Validation & integrity → **B-09, B-10**  
6. Cross-project analysis → **B-11, B-12**  
7. Extension / polish → **B-13, B-15**  
8. Test hardening → **B-14**
