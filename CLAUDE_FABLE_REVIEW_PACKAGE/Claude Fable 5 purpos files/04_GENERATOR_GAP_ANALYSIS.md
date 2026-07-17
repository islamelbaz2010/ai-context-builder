# 04 — GENERATOR GAP ANALYSIS

**Current package vs. ideal package. Outputs only.** Reference baselines: 01 (current, approved) and 03 (ideal spec). Token figures from the measured large-repo sample (`eunoia-ai-os-platform`, ~85K tokens current) unless noted.

---

## 1. File-level disposition map

| Current output | Ideal destination | Gap type |
| --- | --- | --- |
| `AI_CONTEXT.md` | `PROJECT_BRIEF.md` | **Transform** — right role, wrong content model (assembled fragments → synthesized narrative; loses embedded config files, gains "how it works" + current state + contract) |
| `PROJECT_SUMMARY.md` | absorbed into BRIEF | **Delete** (pure subset) |
| `TECH_STACK.md` | absorbed into BRIEF ground-truth block | **Delete** (pure subset) |
| `DEPENDENCIES.md` | absorbed into BRIEF (major deps *with roles*); full pin list stays in MANIFEST.json only | **Delete** as context file |
| `KNOWLEDGE_SUMMARY.md` | absorbed into BRIEF §what-it-does / §current-state | **Merge** — structure survives, extraction model replaced |
| `FILE_TREE.md` | `SOURCE_INDEX.md` annotated tree (depth ≤3, no sizes) | **Transform + 90% shrink** |
| `IMPORTANT_FILES.md` | `SYSTEM_MAP.md` excerpts (signatures/schemas only) | **Replace** — the concept inverts: from "embed whole config files" to "excerpt only what prose can't say" |
| `TOP_KNOWLEDGE_SOURCES.md` | `SOURCE_INDEX.md` document index (deduplicated, authority-flagged, no scores) | **Transform + ~95% shrink** |
| `DECISION_HISTORY.md` | `DECISIONS.md` | **Replace** — same intent, currently empty of substance |
| `DOMAIN_MODEL.md` | `SYSTEM_MAP.md` data model (code-derived) | **Replace** — current version is negative-signal and is deleted outright |
| `EVIDENCE_INDEX.md` | inline `— source: path (date)` provenance woven into BRIEF/DECISIONS | **Delete as file**, keep as property |
| `MANIFEST.json` | `MANIFEST.json` | **Keep**, extend (budgets, checksums), and formally exclude from upload |
| `context.zip` | distribution wrapper only | **Demote** out of the contract |
| `COMPANY_INDEX.md` + `CROSS_PROJECT_MAP.md` + all 10 `claude-project-ready/*` | `PORTFOLIO_BRIEF.md` | **Collapse 12 → 1** |

**Net: ~24 context-bearing outputs → 4 per project + 1 workspace file.**

---

## 2. Content-capability gaps (what the ideal package contains that no current output has)

| Missing capability | Ideal home | Why it matters for Claude |
| --- | --- | --- |
| Synthesized "what it does / how it works" narrative | BRIEF | Currently Claude reassembles the project from fragments; the single largest comprehension cost |
| Module responsibility map | SYSTEM_MAP | Turns the file tree from geography into meaning |
| Data model (entities, relations, access boundaries) from schemas/types | SYSTEM_MAP | Zero coverage today; prerequisite for any modification task |
| Interface surface (routes / actions / RPCs / CLI) | SYSTEM_MAP | Zero coverage today; the repo's own `api-inventory.md` was discovered but never surfaced |
| Critical flows (3–7, step-numbered, module-referenced) | SYSTEM_MAP | The difference between describing a system and reasoning about it |
| Invariants & sharp edges | SYSTEM_MAP | The knowledge a maintainer transfers verbally; highest value-per-token content that exists |
| Decision *content* (context, alternatives, consequence, supersession) | DECISIONS | Current output captures titles only |
| Conflict resolution + authority flags (canonical/historical/superseded) | SOURCE_INDEX + BRIEF | Current output surfaces contradictions (NO-GO vs GO) side by side, unresolved |
| Consumption contract + calibrated-ignorance instruction | BRIEF preamble | Current package has no usage instructions at all |
| Per-file declared token cost | all file headers | Enables context planning; absent today |
| Repo-type profiles | package shape | Current single template produces "Primary Language: Unknown" governance packages |
| Preserved human sections across regeneration | BRIEF/SYSTEM_MAP/DECISIONS | No mechanism today; human knowledge is lost on every rerun |

## 3. Content-defect gaps (current outputs that actively harm and have no ideal counterpart)

- **Wrong content under 🟢 High labels** (amendment text as "Mission") — ideal calibration rule (03 §4.3) makes this a contract violation, not a quality issue.
- **Harvested pseudo-concepts** incl. plaintext demo credentials — the exclusion list bans the entire content class.
- **Score saturation (87–100)** — scores are removed from the product; authority flags + dates replace them.
- **Mid-sentence truncation** — banned; summarize completely or link.
- **Empty scaffolding files** (1-decision DECISION_HISTORY, 4-row EVIDENCE_INDEX) — banned; absence is declared in one line inside BRIEF instead.
- **Concatenated multi-project "mission"** in COMPANY_OVERVIEW — replaced by one reconciled paragraph per project.

## 4. Quantified token gap (large-repo case)

| | Current | Ideal | Δ |
| --- | --- | --- | --- |
| Context-bearing files | 11 md + zip | 4 md | −7 |
| Total context tokens | ~85K | ≤35K | **≥ −50K (−59%)** |
| Tokens of duplication | ~20–30K | 0 (contract rule) | −20–30K |
| Tokens of code-level truth | ~0 | ~14K | **+14K of the highest-value content** |
| Decisions with substance | 0–1 titles | 15–25 full entries | qualitative jump |

The gap is therefore **not primarily subtraction**. Roughly 55K tokens of duplication and noise are removed, and ~15–19K tokens of currently-nonexistent comprehension content are added. The package gets smaller *and* dramatically denser.

## 5. What carries over unchanged (confirmed, not gaps)

Deterministic fact detection (stack/deps/git), absence detection ("no roadmap documented"), broad document discovery, cross-project dependency/terminology tables, and the confidence-labeling *structure*. These are the current product's proven assets; the ideal package keeps all of them and fixes only their placement and calibration.

## 6. The one gap that dominates all others

Every gap above is bounded except one: **the comprehension layer (narratives, flows, decisions, resolution) requires understanding, not pattern-matching.** The current outputs demonstrate exactly what pattern-matching produces when asked for understanding — confident, structured, wrong. The ideal spec's graceful-degradation rule (ship honest ground-truth + index, mark comprehension incomplete, never simulate it) exists specifically because this gap cannot be closed by formatting. **Confidence: High** that this is the critical path; every other gap is mechanical by comparison.

---
*End of 04_GENERATOR_GAP_ANALYSIS.md*
