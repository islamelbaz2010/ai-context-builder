# EXECTION Sprint 01 — Foundation

**Sprint ID:** EXECTION_SPRINT_01  
**Theme:** Shared libraries, Core runtime, Core services, and workspace initialization.  
**Version:** 1.0  
**Date:** 2026-07-16  
**Estimated Effort:** ~335h  
**Scope:** Source-code-free planning document only.

---

## 1. Goal

Establish the platform foundation so that every later sprint has stable identity, references, records, trust, events, and configuration. By the end of this sprint the `eunoia init` command must create a valid workspace and the Core services must be able to read, validate, append, and supersede EPOS records.

---

## 2. Sprint Backlog

| ID | Title | Priority | Effort | Dependencies | Acceptance Criteria | Expected Output |
|----|-------|----------|--------|--------------|---------------------|-----------------|
| EXE-001 | `eunoia-domain` shared entities and interfaces | P0 | 20h | None | `Record`, `Identity`, `Reference`, `Pointer`, `TrustDomain`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord`, `ContextBundle`, `Event` dataclasses exist; enums align with EPOS. | `libs/eunoia-domain/` installable and unit-tested. |
| EXE-002 | `eunoia-identity` ID allocator and validation | P0 | 25h | EXE-001 | `allocate(prefix, date, slug, sequence)` supports `KB-`, `DL-`, `SES-`, `REG-`, `CTX-`, `EVT-`, `AGT-`; collision detection; stable re-run. | `libs/eunoia-identity/` with `IdentityAllocator`. |
| EXE-003 | `eunoia-references` reference and pointer model | P0 | 30h | EXE-001, EXE-002 | `Reference` and `Pointer` support records, files, URLs, line ranges, commit hashes; broken links flagged. | `libs/eunoia-references/` with `ReferenceResolver`. |
| EXE-004 | `eunoia-trust` trust-domain rules | P0 | 15h | EXE-001 | `TrustDomain` enum and `TrustFilter.filter_records` reject cross-domain reads/writes. | `libs/eunoia-trust/` with `TrustFilter`. |
| EXE-005 | `eunoia-events` append-only event log | P0 | 15h | EXE-001, EXE-002 | `EventLogger` appends `EVT-...` entries with timestamp, type, severity, record ID; never overwrites. | `libs/eunoia-events/` and `events/` populated. |
| EXE-006 | `eunoia-config` migration and schema | P0 | 25h | EXE-001 | `Settings` loads `eunoia-config.yaml` with workspace + project + CLI precedence; migrates legacy `ai_context_config.yaml` with deprecation warning. | `libs/eunoia-config/` with schema and loader. |
| EXE-007 | `eunoia-core` Core record store and validation gate | P0 | 40h | EXE-001 to EXE-006 | `CoreRecordStore` reads/writes EPOS Markdown records with frontmatter; enforces append-only writes, supersession, immutability; `ValidationGate` validates IDs, references, trust domain, authority, evidence. | `core/eunoia-core/` store and validation modules. |
| EXE-008 | `identifier-service` runtime wrapper | P0 | 15h | EXE-002, EXE-007 | Exposes `allocate_kb`, `allocate_dl`, `allocate_reg`, `allocate_ses`, `allocate_ctx`, `allocate_evt` over `eunoia-core` store; persists counter state. | `services/identifier-service/` runtime module. |
| EXE-009 | `reference-service` runtime wrapper | P0 | 20h | EXE-003, EXE-007 | Exposes `resolve(reference)` and `validate_pointer(pointer)`; returns target content or broken-link events. | `services/reference-service/` runtime module. |
| EXE-010 | `registry-service` runtime wrapper | P0 | 25h | EXE-007, EXE-008 | CRUD for `registry/REG-...` records; supports all Charter entity types. | `services/registry-service/` runtime module. |
| EXE-011 | `decision-log-service` runtime wrapper | P0 | 20h | EXE-007, EXE-008 | Append-only `decisions/DL-...` records with tier, status, reason, tradeoffs, alternatives, supersession links. | `services/decision-log-service/` runtime module. |
| EXE-012 | `knowledge-base-service` runtime wrapper | P0 | 20h | EXE-007, EXE-008 | Append-only `knowledge/KB-...` entries with kind, description, source, confidence, supersession links. | `services/knowledge-base-service/` runtime module. |
| EXE-013 | `session-record-service` runtime wrapper | P0 | 20h | EXE-007, EXE-008 | Creates/closes/queries `sessions/SES-...` records; derives resume state from events. | `services/session-record-service/` runtime module. |
| EXE-014 | `trust-domain-service` runtime wrapper | P0 | 15h | EXE-004, EXE-007 | Runtime visibility checks for records and bundles; logs access violations. | `services/trust-domain-service/` runtime module. |
| EXE-015 | `notification-service` runtime wrapper | P0 | 15h | EXE-005, EXE-007 | Notifies authority principals of pending proposals; writes to event log. | `services/notification-service/` runtime module. |
| EXE-016 | `eunoia init` workspace initializer | P0 | 15h | EXE-006, EXE-007 | `eunoia init` creates all canonical directories and a `workspace.toml`. | CLI `init` command and workspace skeleton. |

---

## 3. Sprint Acceptance Criteria

1. `eunoia init` in a temporary directory creates `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/`, `dashboard/`, `knowledge/`, `decisions/`, `events/`, `proposals/`, `contexts/`, and `workspace.toml`.
2. `pytest` passes for all shared libraries and Core modules.
3. The Core record store can write a `KB-` record, read it back, supersede it, and preserve both versions.
4. The `identifier-service` allocates unique IDs with no collisions across repeated runs on the same workspace.
5. The `trust-domain-service` rejects a read of a record outside the active trust domain.
6. The `reference-service` resolves a valid `Pointer` and emits an event for a broken one.

---

## 4. Definition of Done

- All P0 tasks in this sprint are implemented and unit-tested.
- No direct dependency on Phase 2+ modules or product UI code.
- No AICB engine code is reimplemented; only Core runtime and shared libraries are built.
- Documentation skeletons exist for each library/service.

---

*End of 17_EXECTION_SPRINT_01.md*
