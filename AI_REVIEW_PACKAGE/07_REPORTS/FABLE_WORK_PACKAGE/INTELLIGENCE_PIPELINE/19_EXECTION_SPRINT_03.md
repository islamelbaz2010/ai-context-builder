# EXECTION Sprint 03 — Bridges, Validation, Context Bundle, CLI, and Demo

**Sprint ID:** EXECTION_SPRINT_03  
**Theme:** Complete ingestion bridges, validation, context bundle generation, human confirmation, `eunoia` CLI, EPOS repository population, tests, and documentation.  
**Version:** 1.0  
**Date:** 2026-07-16  
**Estimated Effort:** ~440h  
**Scope:** Source-code-free planning document only.

---

## 1. Goal

Close Phase 1. All ingestion bridges transform AICB outputs into Core proposals, the validation gate blocks bad records, the `EunoiaContextBundle` service assembles task-scoped context, the human confirmation workflow ratifies or rejects proposals, and the `eunoia` CLI exposes `init`, `scan`, `propose`, `confirm`, `context`, and `review`. The final demo sequence must pass in a clean environment.

---

## 2. Sprint Backlog

| ID | Title | Priority | Effort | Dependencies | Acceptance Criteria | Expected Output |
|----|-------|----------|--------|--------------|---------------------|-----------------|
| EXE-029 | `decision-bridge` ingestion bridge | P0 | 25h | EXE-011, EXE-023 | Maps `DecisionRecord` to `Decision` proposal with tier, status, reason, tradeoffs, alternatives; routes to correct authority tier. | `proposals/decisions/DL-...` files. |
| EXE-030 | `concept-bridge` ingestion bridge | P1 | 20h | EXE-012, EXE-025 | Normalizes `DomainConcept` to `KB-` entries with `kind`, `description`, `source`, `confidence`; links to `Pointer` and Registry. | `proposals/knowledge/KB-...` for concepts. |
| EXE-032 | `manifest-bridge` ingestion bridge | P0 | 15h | EXE-010, EXE-017 | Emits `REG-...` proposals for project manifests including tech stack, dependencies, owner, and lifecycle. | Enriched `registry/REG-...` entries. |
| EXE-033 | `portfolio-bridge` and cross-project relationships | P1 | 25h | EXE-010, EXE-017, EXE-019 | Compares `DependencySet` across projects; infers `depends-on`/`shares-tech` relationships; emits `registry/REL-...` records. | `CROSS_PROJECT_MAP.md` and relationship records. |
| EXE-034 | Pre-publish validation pipeline | P0 | 35h | EXE-007, EXE-028 to EXE-033 | Validates every `ai-ready`/proposal artifact before write: ID validity, reference integrity, trust domain, authority tier, evidence; failures produce `ERROR` events and block publication. | `generated/ai-ready/<project>/VALIDATION_REPORT.md` and `events/EVT-...`. |
| EXE-035 | Duplicate detection and canonical objects | P1 | 35h | EXE-002, EXE-003, EXE-010, EXE-025 | Identical entities/concepts/decisions across projects merged with canonical ID; uses name, kind, source, and semantic fingerprint; produces `duplicate-of` references. | `generated/ai-ready/<project>/CANONICAL_OBJECTS.md` and merged proposals. |
| EXE-036 | Broken reference / pointer detection | P1 | 25h | EXE-009, EXE-005 | Integrity scan detects missing `Reference` targets and unresolved `Pointer` files/URLs; emits `EVT-...` with severity and proposes repair. | `audit/REFERENCES.md` report and events. |
| EXE-037 | Governance Health Score | P1 | 25h | EXE-010, EXE-011, EXE-012 | Implements Charter Section 12 scoring using Registry metadata, pending proposals, and decision coverage; output feeds weekly review. | Health score report per project and workspace. |
| EXE-038 | Plugin loader and export plugins | P1 | 30h | EXE-001, EXE-017 | Custom detectors/generators loaded via entry points or `plugins/` directory; CLI `eunoia plugin list` and `eunoia plugin load` work. | `plugins/` directory and loader API. |
| EXE-039 | `EunoiaContextBundle` format and `context-service` | P0 | 45h | EXE-001, EXE-006, EXE-010 to EXE-014, EXE-022, EXE-026 | Schema valid and bounded; bundle contains session metadata, relevant KB, decisions, registry, files, concepts, evidence, guardrails; `eunoia context --session SES-...` produces `contexts/CTX-...`. | `contexts/CTX-YYYY-MM-DD-NNN.json` and `.md`. |
| EXE-040 | Human confirmation workflow | P0 | 40h | EXE-007, EXE-010 to EXE-012, EXE-029, EXE-030 | `eunoia confirm --id KB-...` appends `RATIFIED` record; `eunoia reject --id KB-...` updates proposal to `REJECTED` with reason; notifications logged. | Ratified records in `knowledge/`/`decisions/` and rejected proposals. |
| EXE-041 | `eunoia` CLI commands | P0 | 40h | EXE-016, EXE-018, EXE-028 to EXE-040 | CLI supports `init`, `scan`, `propose`, `confirm`, `context`, `review`, `--help`; commands succeed against fixture workspace. | Working `eunoia` entry point. |
| EXE-042 | EPOS repository architecture population and README | P0 | 20h | EXE-016, EXE-010 | `00-Eunoia-Portfolio-OS/README.md` created; `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/`, `dashboard/` populated with canonical structure. | Populated EPOS directories and README. |
| EXE-043 | Integration, property, and CLI tests | P0 | 40h | EXE-001 to EXE-042 | Unit coverage ≥ 80% for Core/Context services; integration tests cover `scan → propose → confirm → context`; property tests verify immutability, append-only, supersession, reference integrity; CLI smoke tests pass. | CI-ready test suite in `tests/`. |
| EXE-044 | Documentation and migration guide | P1 | 20h | EXE-041, EXE-042 | README per library/service, `ARCHITECTURE.md`, `CONTRIBUTING.md`, `docs/migration.md`, API docs skeleton; no duplication of governance canon. | Developer and operator documentation. |

---

## 3. Sprint Acceptance Criteria

1. `eunoia scan /tmp/workspace` produces `generated/ai-ready/`, `proposals/`, `sessions/SES-...`, and `events/EVT-...`.
2. `eunoia propose --from /tmp/workspace/ai-ready` creates `proposals/knowledge/KB-...` and `proposals/decisions/DL-...` with `status: PROPOSED`.
3. `eunoia confirm --id KB-YYYY-MM-DD-NNN` appends a `RATIFIED` record to `knowledge/` and updates the proposal.
4. `eunoia reject --id DL-YYYY-MM-DD-NNNN --reason "..."` updates the proposal to `REJECTED` with the reason preserved.
5. `eunoia context --session SES-YYYY-MM-DD-NNN` produces a valid, bounded `contexts/CTX-...` bundle that respects the session trust domain.
6. `eunoia review` produces a weekly review summary and pending-proposal list.
7. The full demo sequence succeeds end-to-end in a clean environment:
   ```text
   eunoia init
   eunoia scan /path/to/projects
   eunoia propose --from /path/to/ai-ready
   eunoia confirm --id KB-YYYY-MM-DD-NNN
   eunoia context --session SES-YYYY-MM-DD-NNN
   eunoia review
   ```
8. The validation gate blocks a proposal with a broken reference and emits an `ERROR` event.
9. `eunoia plugin list` and `eunoia plugin load <plugin>` function for custom detectors/generators.
10. Test coverage ≥ 80% for Core and Context services.

---

## 4. Definition of Done

- All P0 tasks are implemented, tested, and reviewed.
- The full demo sequence passes in a fresh temporary workspace.
- No AICB output is canonical without human confirmation.
- No Core record is deleted; only superseded with `supersedes`/`superseded_by` links.
- All CLI commands are documented and covered by smoke tests.
- EPOS repository directories are populated with canonical structure and a `README.md`.
- The implementation is source-code-free in planning documents and respects the FABLE no-rebuild constraints.

---

*End of 19_EXECTION_SPRINT_03.md*
