# 07 — NEW FILES

**Files (and mandatory file-sections) that should exist but do not exist today.** Ordered by priority. Token costs are additions to the package budget for a large repo; all fit inside the 35K ceiling defined in 03.

---

## N1 — `SYSTEM_MAP.md` · **Priority: P0 (the critical addition)**

- **Purpose:** Code-level truth. Module responsibility map, data model derived from schemas/migrations/types, interface surface (routes / server actions / RPCs / CLI), 3–7 critical flows in numbered steps referencing real modules, invariants & sharp edges, and minimal signature/schema excerpts.
- **Value:** Closes the single dominant gap identified in 01/04: today Claude can *describe* a project but cannot *reason about* it. This file is the difference between the failing question classes ("how does it work", "help me modify/debug") and the passing ones. Every other improvement in this program is second-order next to it. It also finally surfaces assets the current product discovers but never uses (the repo's own `api-inventory.md`, migration files, type definitions).
- **Estimated token cost:** ≤14K (large) / 8K (medium) / 4K (small). The single biggest line in the budget — deliberately, because it is the highest value-per-token content in the package.
- **Risk note:** Also the hardest file to produce truthfully (04 §6). Graceful-degradation rule applies: an honest partial SYSTEM_MAP with gaps declared beats a complete-looking simulated one.

## N2 — Consumption Contract *(mandatory preamble section of PROJECT_BRIEF)* · **Priority: P0**

- **Purpose:** ≤200 tokens telling Claude what the package is, what each file is for, how confidence labels are calibrated, and the standing instruction: *answer from the package or say "not in package — see `path`"; never infer file contents.*
- **Value:** Converts a pile of documents into an instrument. It is the cheapest anti-hallucination and anti-misuse mechanism available — the current package's total absence of usage instructions (01 W9) means even good content is consumed badly. Also absorbs and retires two whole legacy files (`SESSION_BOOTSTRAP`, `UPLOAD_ORDER`).
- **Estimated token cost:** ≤0.2K.

## N3 — `DECISIONS.md` *(with substance — new in content, not in name)* · **Priority: P1**

- **Purpose:** Real decision entries: decision → context → alternatives → consequence → status (incl. superseded-by) → date → source path; conflicting verdicts resolved by recency with the resolution recorded. Generated only when substantive decisions exist.
- **Value:** Institutional "why" is the knowledge class with the longest half-life — it is exactly what the Permanent Intelligence Layer exists to preserve. The repositories already contain it (15+ real ADRs in StayOS, a 1,109-word final-decision document in eunoia-platform); today it is discovered, ranked, and then thrown away as titles. This file is where the company's reasoning survives personnel and rewrites.
- **Estimated token cost:** ≤5K.

## N4 — Authority Map *(mandatory section of PROJECT_BRIEF for documentation/governance repos)* · **Priority: P1**

- **Purpose:** For doc-corpus repos: which document governs which, current versions, amendment/ratification state, the authority chain — replacing the software template that currently produces "Primary Language: Unknown".
- **Value:** Eunoia's own most important repository (EPOS / Portfolio-OS) is a governance corpus, and it is the repo the current product understands *worst*. For a company whose core asset is a governed document hierarchy, this section is the difference between Claude respecting the constitution's authority chain and Claude treating a stress-test draft as equal to the ratified constitution.
- **Estimated token cost:** ≤1.5K (within the BRIEF budget, replacing the tech-stack block for this repo type).

## N5 — Current State & Recency section *(mandatory section of PROJECT_BRIEF)* · **Priority: P1**

- **Purpose:** What works, what is broken, in-flight work, last-activity dating — with every claim dated. The place where "the build currently fails because X" and "investor verdict superseded on date Y" live.
- **Value:** The current package's status extraction is its lowest-confidence output (🔴 in every sample: a bare commit message). Undated knowledge decays silently; dated knowledge decays visibly. This section is what keeps a permanent package honest as it ages between regenerations.
- **Estimated token cost:** ≤0.8K.

## N6 — `PORTFOLIO_BRIEF.md` · **Priority: P2**

- **Purpose & value:** Specified in 03 §2.6 and Merge 4; listed here because as a *coherent single document* it does not exist today — the workspace layer currently exists only as twelve fragments. Its unique new content (beyond consolidation) is the **inter-project boundary map**: which project consumes which, shared infrastructure, and the "never mix these repos" rules that today survive only inside one README's Notes field.
- **Estimated token cost:** ≤6K *(workspace, not per-project)*.

## N7 — Per-file declared token cost *(header line in every file)* · **Priority: P2**

- **Purpose:** `<!-- tokens: 8,412 / budget 10,000 -->` in each file header; totals in MANIFEST.json.
- **Value:** Makes the budget a visible, enforceable product property instead of an aspiration, and lets both Claude and the human plan context before loading. Near-zero cost; permanent discipline.
- **Estimated token cost:** ~0.01K per file.

---

## Budget check (large repo)

| Addition | Tokens |
| --- | --- |
| N1 SYSTEM_MAP | ≤14K |
| N3 DECISIONS | ≤5K |
| N2 + N5 + N7 (sections) | ≤1.1K |
| BRIEF itself (transformed, incl. N4 where applicable) | ≤10K |
| SOURCE_INDEX (transformed) | ≤4K |
| **Package total** | **≤34.1K < 35K ceiling ✓** |

Everything new fits *because of* what 05 and 06 removed. That is the intended shape of this program: the deletions fund the comprehension layer. Nothing on this list is additive luxury — N1–N5 map one-to-one onto the failing question classes in 01 §4, and nothing was added that does not.

---
*End of 07_NEW_FILES.md*
