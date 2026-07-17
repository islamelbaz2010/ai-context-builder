# 10 Final Checklist

Use this checklist to verify that Fable's work is complete. Every item must be checked before delivery.

---

## Package Reading

- [ ] `00_READ_FIRST.md` has been read.
- [ ] `01_OBJECTIVE.md` has been read.
- [ ] `02_NON_NEGOTIABLE_RULES.md` has been read.
- [ ] `03_CURRENT_ARCHITECTURE.md` has been read.
- [ ] `04_CANON_INPUTS.md` has been read.
- [ ] `05_REPOSITORY_MAP.md` has been read.
- [ ] `06_EXISTING_ASSETS.md` has been read.
- [ ] `07_DO_NOT_REBUILD.md` has been read.
- [ ] `08_EXPECTED_OUTPUTS.md` has been read.
- [ ] `09_ACCEPTANCE_CRITERIA.md` has been read.
- [ ] `10_FINAL_CHECKLIST.md` (this file) has been read.

---

## Architecture Authority

- [ ] `docs/architecture/EUNOIA_FABLE_IMPLEMENTATION_PLAN.md` is the final implementation plan.
- [ ] `docs/architecture/EUNOIA_PLATFORM_ARCHITECTURE.md` is the final platform architecture.
- [ ] `docs/architecture/EUNOIA_MODULE_MAP.md` is the final module map.
- [ ] `docs/architecture/EUNOIA_INTEGRATION_PLAN.md` is the final integration plan.
- [ ] `docs/architecture/EUNOIA_REPOSITORY_STRATEGY.md` is the final repository strategy.
- [ ] `docs/architecture/EUNOIA_REUSE_MATRIX.md` is the final reuse matrix.
- [ ] `docs/architecture/EUNOIA_PLATFORM_ROADMAP.md` is the final roadmap.
- [ ] `docs/architecture/EUNOIA_CANON_SPEC.md` is the final canon spec.

---

## Core Libraries

- [ ] `eunoia-domain` exists and has tests.
- [ ] `eunoia-identity` exists and has tests.
- [ ] `eunoia-references` exists and has tests.
- [ ] `eunoia-trust` exists and has tests.
- [ ] `eunoia-events` exists and has tests.
- [ ] `eunoia-config` exists and has tests.
- [ ] `eunoia-context` exists and has tests.

---

## Core Runtime and Services

- [ ] `eunoia-core` runtime exists and passes integration tests.
- [ ] `identifier-service` exists and passes tests.
- [ ] `reference-service` exists and passes tests.
- [ ] `registry-service` exists and passes tests.
- [ ] `decision-log-service` exists and passes tests.
- [ ] `knowledge-base-service` exists and passes tests.
- [ ] `session-record-service` exists and passes tests.
- [ ] `trust-domain-service` exists and passes tests.
- [ ] `notification-service` exists and passes tests.

---

## Context Engine

- [ ] `eunoia-context-engine` package is created from AICB.
- [ ] `scan-service` exists and matches AICB baseline.
- [ ] `extraction-service` exists and matches AICB baseline.
- [ ] `export-service` exists and matches AICB baseline.
- [ ] `context-service` exists and produces `EunoiaContextBundle`.
- [ ] Existing AICB CLI (`prepare-ai-context`) still works.

---

## Ingestion Bridges

- [ ] `knowledge-bridge` produces `PROPOSED` knowledge records.
- [ ] `decision-bridge` produces `PROPOSED` decision records.
- [ ] `concept-bridge` produces `PROPOSED` concept records.
- [ ] `evidence-bridge` creates valid references.
- [ ] `manifest-bridge` creates Registry entries.
- [ ] `portfolio-bridge` updates Registry relationships.

---

## Human Confirmation Workflow

- [ ] Proposals can be created.
- [ ] Proposals are routed to the correct authority.
- [ ] Proposals can be confirmed and become ratified.
- [ ] Proposals can be rejected with a reason.
- [ ] Supersession creates a new record with a backlink to the old record.
- [ ] No record is deleted.

---

## CLI

- [ ] `eunoia init` works.
- [ ] `eunoia scan <path>` works.
- [ ] `eunoia propose` works.
- [ ] `eunoia confirm --id <ID>` works.
- [ ] `eunoia context --session <SES-ID>` works.
- [ ] `eunoia review` works.
- [ ] `eunoia --help` works.

---

## Repository Artifacts

- [ ] `00-Eunoia-Portfolio-OS/README.md` is created and non-empty.
- [ ] `architecture/` contains final architecture documents.
- [ ] `docs/` has a canonical structure.
- [ ] `registry/` has a canonical structure.
- [ ] `portfolio/` has a canonical structure.
- [ ] `projects/` has a canonical structure.
- [ ] `sessions/` has a canonical structure.
- [ ] `templates/` has a canonical structure.
- [ ] `ai_context_config.yaml` is migrated or removed.
- [ ] `automation/build-ai-context.sh` is replaced or removed.

---

## Tests

- [ ] All unit tests pass.
- [ ] All integration tests pass.
- [ ] All property tests pass.
- [ ] All CLI tests pass.
- [ ] Test coverage is ≥ 80% for Core and Context services.

---

## Final Demo

- [ ] `eunoia init` runs in a clean temp directory.
- [ ] `eunoia scan <path>` runs successfully.
- [ ] `eunoia propose` creates Core proposals.
- [ ] `eunoia confirm --id <ID>` ratifies a proposal.
- [ ] `eunoia context --session <SES-ID>` returns a valid bundle.
- [ ] `eunoia review` produces a weekly review.
- [ ] All commands are recorded in Session and Event logs.

---

## Non-Negotiable Verification

- [ ] No AICB output is canonical without confirmation.
- [ ] No AI ratifies decisions.
- [ ] No records are deleted.
- [ ] No duplicate scanner/extractor/generator exists.
- [ ] EPOS Constitution/Charter/Conceptual Architecture are unchanged.
- [ ] Future modules are not built in Phase 1.

---

## Documentation

- [ ] Every library has a `README.md`.
- [ ] Every service has a `README.md`.
- [ ] `eunoia-platform/CONTRIBUTING.md` exists.
- [ ] `eunoia-platform/ARCHITECTURE.md` exists.
- [ ] `docs/api/` is created.
- [ ] `docs/migration.md` is created.

---

## Completion Statement

- [ ] All items above are checked.
- [ ] This checklist is committed with the work or saved in the delivery summary.
- [ ] A handoff summary is written describing what was built, what was reused, and what is next.

---

**End of 10_FINAL_CHECKLIST.md**
