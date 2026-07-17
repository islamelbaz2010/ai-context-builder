# FABLE_WORK_PACKAGE — Read First

**Purpose:** This package is the only input Claude Fable needs to start implementing the Eunoia Intelligence Platform.

**Assumption:** The architecture is final. Do not redesign. Do not rebuild existing assets. Build only the missing pieces.

**How to use this package:**

1. Read the files in the order listed below.
2. Reference the canonical documents by path; do not re-read the entire repository.
3. Use the upload order when creating a Claude Project.
4. Complete the final checklist before declaring the work done.

---

## Reading Order

1. `00_READ_FIRST.md` (this file)
2. `01_OBJECTIVE.md`
3. `02_NON_NEGOTIABLE_RULES.md`
4. `03_CURRENT_ARCHITECTURE.md`
5. `04_CANON_INPUTS.md`
6. `05_REPOSITORY_MAP.md`
7. `06_EXISTING_ASSETS.md`
8. `07_DO_NOT_REBUILD.md`
9. `08_EXPECTED_OUTPUTS.md`
10. `09_ACCEPTANCE_CRITERIA.md`
11. `10_FINAL_CHECKLIST.md`

After reading this package, read the files in `docs/architecture/` in this order:

1. `EUNOIA_FABLE_IMPLEMENTATION_PLAN.md`
2. `EUNOIA_PLATFORM_ARCHITECTURE.md`
3. `EUNOIA_MODULE_MAP.md`
4. `EUNOIA_INTEGRATION_PLAN.md`
5. `EUNOIA_REPOSITORY_STRATEGY.md`
6. `EUNOIA_REUSE_MATRIX.md`
7. `EUNOIA_PLATFORM_ROADMAP.md`
8. `EUNOIA_CANON_SPEC.md`

---

## Minimal Upload Order for Claude Projects

Upload the FABLE_WORK_PACKAGE files first, in order:

- `00_READ_FIRST.md`
- `01_OBJECTIVE.md`
- `02_NON_NEGOTIABLE_RULES.md`
- `03_CURRENT_ARCHITECTURE.md`
- `04_CANON_INPUTS.md`
- `05_REPOSITORY_MAP.md`
- `06_EXISTING_ASSETS.md`
- `07_DO_NOT_REBUILD.md`
- `08_EXPECTED_OUTPUTS.md`
- `09_ACCEPTANCE_CRITERIA.md`
- `10_FINAL_CHECKLIST.md`

Then add only these canonical architecture files:

- `docs/architecture/EUNOIA_FABLE_IMPLEMENTATION_PLAN.md`
- `docs/architecture/EUNOIA_PLATFORM_ARCHITECTURE.md`
- `docs/architecture/EUNOIA_MODULE_MAP.md`
- `docs/architecture/EUNOIA_INTEGRATION_PLAN.md`
- `docs/architecture/EUNOIA_REPOSITORY_STRATEGY.md`

Add only these audits if context allows:

- `docs/audits/EPOS_AUDIT.md`
- `docs/audits/AI_CONTEXT_BUILDER_AUDIT.md`
- `docs/audits/FOUNDATION_ANALYSIS.md`

Do **not** upload entire repositories, generated outputs, or vendor directories.

---

## Quick Reference

| Concept | Location | What It Is |
|---------|----------|------------|
| Final architecture | `docs/architecture/` | 8 specification documents. |
| Architecture inputs | `docs/audits/` | 6 audit documents. |
| EPOS canon | `EPOS_CONSTITUTION_v1.2.md`, `EPOS_GOVERNANCE_CHARTER_v1.1.md`, `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Governance and conceptual authority. |
| AI Context Builder | `~/Documents/AI-TOOLS/ai-context-builder` | Working context engine. |
| This package | `FABLE_WORK_PACKAGE/` | Execution instructions for Fable. |

---

## What Fable Must Know Before Coding

- **EPOS is the Core.** It owns identity, references, governance, decisions, knowledge, registry, sessions, and the weekly review.
- **AI Context Builder is the engine.** It owns scanning, extraction, and context generation.
- **Eunoia Platform is the integration.** It adds the shared libraries, services, CLI, and bridges that connect Core and Engine.
- **Nothing from AICB is canonical until a human confirms it.** AICB proposes; EPOS confirms.
- **Fable's first goal is a working demo:** `eunoia init` → `eunoia scan` → `eunoia confirm` → `eunoia context` → `eunoia review`.

---

**End of 00_READ_FIRST.md**
