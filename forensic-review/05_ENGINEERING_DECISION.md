# 05 — Engineering Decision

## Decision statement

**The AI Package Generator must not be promoted to production or allowed to replace the legacy `AI_READY` generator until the P0 and P1 extraction/generator-logic defects identified in this forensic review are resolved.**

The next engineering effort should be directed first at **Decision Extraction (D)** and second at **Package Synthesis / Generator Logic (E / G)**, because these stages are responsible for the only trust-destroying failures and for the budget/contract violations that make the output unusable as a substitute for the repository.

## Context

A forensic review of `StayOS_context.zip` and `eunoia-ai-os-platform_context.zip` found that the packages have the correct *shape* (six specified files, no legacy artifacts) but contain factually incorrect or fabricated statements, missing decision history, wrong repo-type classification, and violated token budgets. The worst defect is a **template ADR being emitted as a real architectural decision** in the StayOS package.

## Options considered

| Option | Rationale | Conclusion |
|--------|-----------|------------|
| **A. Release now and patch later** | The file set matches the spec and most packages generate quickly. | **Rejected.** P0 defects (template leak, wrong mission, repo-type misclassification) will mislead downstream consumers and damage trust in the Eunoia Intelligence Platform. |
| **B. Fix only the P0 defect and re-validate** | Stops the most dangerous failure (template ADR leak). | **Rejected in isolation.** The P1 defects (empty ADR log, wrong product purpose, budget overrun, wrong repo type) are still contract-breaking and would fail a second validation. |
| **C. Fix P0 + P1 defects in extraction and generator logic, then re-validate on the same two repos** | Addresses trust-destroying and context-breaking failures before any further feature work. | **Selected.** This is the minimum viable path to production readiness. |
| **D. Re-architect the generator before fixing defects** | Could produce a cleaner long-term solution. | **Rejected.** The spec and generators already exist; the defects are localized in extraction/synthesis logic, not in architecture. Forensic review should not trigger redesign. |

## Decision

Select **Option C**. The forensic engineering decision is:

1. **Do not merge to production.** Block release until the stopping criteria in `04_PRIORITY_FIX_ORDER.md` are met.
2. **First fix Decision Extraction (D):**
   - Filter out template/placeholder ADRs.
   - Support single-file ADR logs with multiple `## ADR-###` sections.
   - Calibrate confidence labels to the completeness of extracted fields.
3. **Second fix Generator Logic (G):**
   - Enforce per-file token budgets in `SOURCE_INDEX.md`.
   - Stop emitting hard-coded `Critical Flows` unless evidence supports them.
   - Deduplicate retrieval pointers and cap tree depth.
4. **Third fix Evidence Collection (B) and Repository Scanner (C):**
   - Parse dependency names/extras correctly.
   - Correctly map tech stack to databases, cloud providers, and frameworks.
   - Authoritatively classify repos with code + manifests as `product_service`.
5. **Finally fix Package Synthesis (E):**
   - Clean architecture excerpts and remove navigation/header text.
   - Derive `Known Gaps` from the actual document index.
   - Remove `Purpose`/`What it does` duplication and separate identity from narrative.
6. **Re-validate** on the same two repositories plus the original four repositories from `REAL_WORLD_VALIDATION_REPORT.md`.

## Tradeoffs

- **Time vs. trust:** Fixing P0/P1 before release delays production but prevents false information from entering the Eunoia context pipeline.
- **Scope vs. correctness:** Option C scopes the first pass to extraction/synthesis only, avoiding speculative re-architecture that would delay fixes.
- **Validation load:** Re-validation requires re-running the generator on six repositories, but the cost is small compared to deploying incorrect packages.

## Consequences

- **Positive:** Consumers will receive factually grounded, budget-compliant packages.
- **Negative:** Additional engineering cycles are required before production replacement.
- **Risk:** If the fixes are not validated against the original six repos, new regressions may be introduced.

## Status

- **Decision:** Approve Option C.
- **Production release:** **Blocked** until forensic stopping criteria are met.
- **Next action:** Engineering team to address issues in the order specified in `04_PRIORITY_FIX_ORDER.md`.
