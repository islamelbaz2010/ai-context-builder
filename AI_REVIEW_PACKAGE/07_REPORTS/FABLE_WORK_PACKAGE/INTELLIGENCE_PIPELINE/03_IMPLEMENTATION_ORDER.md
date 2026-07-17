# Implementation Order — Smallest Path to Production Ready

**Goal:** reach the Phase 1 demo `eunoia init → scan → propose → confirm → context → review` with no unnecessary work.

## Phase 1 — Trust & Output Hardening (2–3 days)

| # | Task | Why it must be first | Existing modules to reuse |
|---|------|----------------------|---------------------------|
| 1 | **B-01:** Trust-aware scan output & ai-ready immutability | All downstream `propose`/`context` work must consume trustworthy, non-overwritten artifacts. | `TrustFilter`, `Orchestrator`, `ValidationGate`, `Settings.workspace` |
| 2 | **B-10 (initial):** Integrity scan of existing `.eunoia` records | Before any new writes, verify the workspace is reference-consistent. | `ReferenceResolver`, `EventLogger`, `CoreRecordStore.list_records` |

**Outcome:** `eunoia scan` produces deterministic, trust-filtered, versioned `AI_READY/<project>` directories; the workspace baseline is clean.

## Phase 2 — Proposal Bridge Pipeline (3–4 days)

| # | Task | Why | Existing modules to reuse |
|---|------|-----|---------------------------|
| 3 | **B-02:** Ingestion bridge pipeline — project-level proposals | Converts extracted `KnowledgeContext` into EPOS `proposals/` records. | `KnowledgeBaseService`, `DecisionLogService`, `RegistryService`, `KnowledgeExtractor` |
| 4 | **B-03:** Manifest / registry bridge wiring in CLI scan | Makes `ProjectScanner._emit_registry_proposal` actually run during `eunoia scan`. | `ProjectScanner`, `RegistryService`, `PersistentIdentityAllocator`, `CoreRecordStore` |
| 5 | **B-05:** Evidence bridge | Links every KB/DL proposal to resolvable `Pointer`/`Reference` records. | `EvidenceIndexGenerator`, `ReferenceResolver`, `FileSystemReader` |

**Outcome:** After `eunoia scan`, `proposals/knowledge/`, `proposals/decisions/`, and `proposals/registry/` are populated for every discovered project.

## Phase 3 — Context Bundle & Confirmation (3–4 days)

| # | Task | Why | Existing modules to reuse |
|---|------|-----|---------------------------|
| 6 | **B-06:** `EunoiaContextBundle` service & `eunoia context` CLI | Allows a session to be turned into a bounded, trust-filtered context package. | `ContextBundle` (entity), `TrustDomainService`, `SessionRecordService`, `CoreRecordStore` |
| 7 | **B-07:** Human confirmation workflow — `eunoia confirm` / `reject` | Makes EPOS records canonical (or rejected) with full audit. | `KnowledgeBaseService`, `DecisionLogService`, `NotificationService`, `EventLogger` |

**Outcome:** Human can ratify or reject proposals; `eunoia context --session SES-...` returns a valid `contexts/CTX-...` bundle.

## Phase 4 — CLI Surface (1–2 days)

| # | Task | Why | Existing modules to reuse |
|---|------|-----|---------------------------|
| 8 | **B-08:** `eunoia propose` and `eunoia review` CLI commands | Completes the interactive demo surface. | `Orchestrator`, B-02 ingestion bridge, B-06 context service, `SessionRecordService` |

**Outcome:** Full CLI command set is wired and smoke-testable.

## Phase 5 — Validation & Integrity (2–3 days)

| # | Task | Why | Existing modules to reuse |
|---|------|-----|---------------------------|
| 9 | **B-09:** Pre-publish validation pipeline | Blocks broken records from being written and emits `VALIDATION_REPORT.md`. | `ValidationGate`, `ReferenceResolver`, `EventLogger` |
| 10 | **B-10 (complete):** Broken reference / pointer integrity scan | Produces `audit/REFERENCES.md` on demand. | `ReferenceResolver`, `EventLogger`, `CoreRecordStore` |

**Outcome:** Every write is validated; integrity audit is available.

## Phase 6 — Cross-Project Analysis (2 days)

| # | Task | Why | Existing modules to reuse |
|---|------|-----|---------------------------|
| 11 | **B-04:** Cross-project relationship bridge | Emits `REL-...` records for portfolio-level dependencies. | `CrossProjectMapGenerator`, `RegistryService` |
| 12 | **B-11:** Duplicate detection & canonical objects | Dedupes concepts across projects and records canonical IDs. | `KnowledgeExtractor._canonicalize_concepts`, `KnowledgeBaseService`, `RegistryService` |
| 13 | **B-12:** Governance Health Score report | Adds weekly-review-ready health metric. | `ClaudeProjectReadyGenerator._health_score`, `RegistryService`, `KnowledgeBaseService`, `DecisionLogService` |

**Outcome:** Portfolio-level intelligence and governance reports are produced.

## Phase 7 — Extensibility & Documentation (2–3 days)

| # | Task | Why | Existing modules to reuse |
|---|------|-----|---------------------------|
| 14 | **B-13:** Plugin loader & `eunoia plugin` commands | Optional P1 capability; required before declaring extensibility complete. | `Settings`, `Orchestrator`, `ProjectScanner` |
| 15 | **B-15:** Documentation & migration guide | Required for production hand-off and operator onboarding. | `README.md`, `PROJECT_SPEC.md`, `docs/architecture/` |

## Phase 8 — Test Hardening (2 days)

| # | Task | Why | Existing modules to reuse |
|---|------|-----|---------------------------|
| 16 | **B-14:** Integration, property, and CLI smoke tests | Final gate: coverage ≥80%, `init → scan → propose → confirm → context → review` passes end-to-end. | All existing `tests/` fixtures and suites |

## Critical path summary

```text
B-01 → B-02 → B-05 → B-03 → B-06 → B-07 → B-08 → B-09 → B-14
```

`B-04`, `B-10`, `B-11`, `B-12`, `B-13`, and `B-15` can run in parallel after the critical path reaches `B-08`.

## Estimated total calendar time

- Engineering: **~150 hours** of focused work across the redefined backlog.  
- Calendar: **4–5 weeks** with one senior engineer, assuming existing code remains untouched and all work is additive.
