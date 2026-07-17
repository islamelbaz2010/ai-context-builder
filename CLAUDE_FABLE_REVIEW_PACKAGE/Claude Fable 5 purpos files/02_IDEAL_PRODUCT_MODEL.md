# 02 — IDEAL PRODUCT MODEL

**The AI Package designed from zero. One purpose: maximize Claude's understanding of a project per token of context consumed.**

This document describes the *product* — the artifact Claude receives — not how it is produced.

---

## 0. The design axiom

Claude does not need the repository. Claude needs **what a senior engineer who knows the repository would tell a capable new colleague** — plus the ability to say precisely where any claim came from and what it does *not* know.

Everything below follows from four rules:

1. **Every fact appears exactly once.** Cross-reference; never repeat.
2. **Synthesis over inventory.** One reconciled answer beats five ranked source documents.
3. **Code-derived truth outranks doc-derived claims.** Schemas, routes, and types cannot be stale; prose can.
4. **Calibrated ignorance is a feature.** "Not in this package — lives at `path`" is a correct answer and must be cheap for Claude to give.

---

## 1. Package shape: one spine, layered appendices

The ideal package is **one primary document plus a small set of load-on-demand appendices**, with an explicit consumption contract at the top.

```
PACKAGE/
├── PROJECT_BRIEF.md        ← the spine. Always loaded. ~8–15K tokens.
├── SYSTEM_MAP.md           ← code-level truth. Loaded for technical work.
├── DECISIONS.md            ← the "why" record. Loaded when reasoning about change.
├── SOURCE_INDEX.md         ← navigation + retrieval pointers. Loaded to locate things.
└── MANIFEST.json           ← machine-readable facts for tooling. Never for reading.
```

Five files, not twelve. Each has one job; no file restates another. Total budget target: **≤35K tokens for a large repository** (versus ~85K today), tiered by repo size (small repo ≤10K, medium ≤20K, large ≤35K). The budget is a product property: the package declares its own token cost per file in its header so the consumer can plan context.

---

## 2. PROJECT_BRIEF.md — the spine

Opens with the **consumption contract** (~150 tokens):

> *What this package is, what each file is for, what is authoritative vs. indexed, how confidence labels are calibrated, and the standing instruction: if the answer isn't here, say so and point to the source path — never infer file contents.*

Then, in order:

1. **Identity** — name, one-sentence purpose, repo type (see §6), production URL, repo URL, status, last activity. Ten lines.
2. **What it does** — a synthesized 200–400 word narrative of the product/system in plain language: users, core capability, business context. Written as *one reconciled statement*, not extracted fragments. If sources conflict, the brief states the current truth and notes the conflict once.
3. **How it works** — a 300–600 word architecture narrative: major components, how a request/job flows through them, where state lives, what external services it touches. Prose a human architect would write, with inline `path` references.
4. **Ground truth block** — the deterministic facts, stated once: stack, key dependencies *with the role each major one plays* ("Prisma — ORM over Supabase Postgres; Upstash — rate limiting, fails open"), runtime/deploy target, test framework, CI.
5. **Current state** — what works, what is broken, known risks, in-flight work — with dates and recency. This is where "build currently fails because X" lives.
6. **What Claude should know is missing** — explicit gaps: no roadmap, no glossary, tests not runnable, etc.

The brief alone must let Claude answer every "what/why/how at system level" question correctly, and answer every deeper question with an accurate pointer.

## 3. SYSTEM_MAP.md — code-level truth

The layer entirely absent today, and the highest-value addition:

- **Module map**: each top-level source directory with a one-line *responsibility* statement, not a file list.
- **Data model**: entities, key fields, relationships, and access-control boundaries (e.g., RLS on all tenant tables) — derived from schemas/migrations/types, stated once, compactly.
- **Interface surface**: API routes / server actions / RPCs / CLI commands in a table: path → purpose → auth requirement.
- **Critical flows**: the 3–7 flows that define the system (signup, ingestion, billing, query pipeline), each as 5–10 numbered steps referencing real modules.
- **Invariants and sharp edges**: the things a maintainer would warn you about ("`server-only` imports must stay on `dal.ts`", "quota checks fail open when Redis is down").
- **Selected source excerpts** only where a signature or schema says more than prose — never whole config files that the ground-truth block already summarizes.

## 4. DECISIONS.md — the "why" record

Actual decisions, not document titles. Each entry: **decision → context → alternatives considered → consequence → status → date → source path.** Superseded decisions are marked superseded, with a pointer to what replaced them. Where the repository contains conflicting verdicts (audit says NO-GO, later review says GO), the package resolves by recency and provenance and records the resolution — the conflict is information, the unresolved contradiction is noise. If a repo genuinely has no decision records, the file says so in one line and does not exist as a padded shell.

## 5. SOURCE_INDEX.md — navigation, not duplication

- A **directory-level** tree (depth-limited, no byte sizes, no vendored/generated/empty-template directories), annotated with responsibilities.
- A **deduplicated document index**: one row per *distinct* knowledge asset, with category, date, one-line summary, and an authority flag (canonical / historical / superseded / template-shell-excluded). Five near-identical architecture docs become one canonical entry plus "4 earlier drafts at …". 143 empty template shells become one line.
- **Retrieval pointers**: "For X, read `path`" — the map that makes the package's calibrated ignorance actionable.

## 6. Repo-type awareness

The package's shape adapts to what the repository *is*, because forcing one template onto everything is how a governance repo ends up with "Primary Language: Unknown":

| Repo type | Spine emphasis | SYSTEM_MAP becomes |
| --- | --- | --- |
| Product/service | as above | as above |
| Documentation / governance corpus | document hierarchy, authority chain, amendment state | an **authority map**: which document governs which, current versions, ratification status |
| Library/package | public API, versioning, consumers | API reference summary |
| Data/content repo | content taxonomy and provenance | schema of the content |

## 7. Quality bar (what makes a package succeed or fail)

**A package succeeds when** Claude, given only the package, can: explain the system's purpose and architecture correctly; answer "why is it built this way" from real decisions; locate the right file for any change on the first try; state current status including known breakage; and refuse to fabricate anything beyond the package — citing the source path instead. Success is testable: a fixed question battery per repo type, answered against the package, graded for accuracy and calibrated abstention.

**A package fails when it contains any of:** duplicated content; extracted fragments presented as synthesized truth; wrong content under high-confidence labels; empty scaffolding files; unresolved contradictions presented as parallel facts; template noise; or anything from the exclusion list.

**Never in a package:** secrets or credentials of any kind (including "demo" passwords); vendored/generated directories; per-file byte sizes; empty template shells; whole-file config embeds whose facts are already summarized; mid-sentence truncations (summarize completely or link, never cut); low-value harvested "concepts"; multiple copies of the same statement; and internal scoring mechanics (scores that saturate at 87–100 carry no information — the package ships authority flags and dates, not scores).

## 8. Confidence, evidence, and honesty (kept — and fixed)

The current product's confidence/evidence *structure* is correct and is retained, with two changes:

- **Calibration over coverage.** A 🟢 High label may only attach to synthesized statements verified against code-derived truth or a single unambiguous source. Wrong-but-confident is the worst possible package output; when synthesis quality is uncertain, the package downgrades the label and says why.
- **Evidence woven in, not siloed.** Inline `— source: path (date)` on claims in the brief and decisions replaces a separate near-empty EVIDENCE_INDEX. Provenance travels with the statement it supports.

## 9. Company layer

One workspace document — a **portfolio brief** — that does at company level what PROJECT_BRIEF does at repo level: one reconciled paragraph per project (never concatenated mission fragments), the relationship map between projects (which consumes which, shared infrastructure, boundary rules), shared-dependency and shared-terminology tables (already good today), and a cross-portfolio gap list. It links to per-project packages; it never restates their contents.

---

## Self-challenge (per standing review discipline)

- *Is one spine file riskier than twelve small files?* The twelve-file model was tried; the observed result is fragmentation, duplication, and no orientation. A single spine with a consumption contract matches how a context window is actually read. Risk accepted; mitigated by the appendix split. **Confidence: High.**
- *Does synthesis violate "never invent facts"?* Only if unsourced. Every synthesized sentence carries provenance and calibrated confidence; conflicts are resolved *visibly* (resolution + note), never silently. Synthesis without provenance would indeed be the failure mode — the provenance rule is therefore non-negotiable, not decorative.
- *Is 35K tokens the right ceiling?* **Assumption, Moderate confidence.** The correct number depends on Fable 5's effective working window and how much room user tasks need. The product property that matters is that the package *declares and respects a budget* — the specific ceiling should be validated empirically with the question battery in §7.
- *Biggest execution risk of this model:* the comprehension layer (narratives, decisions, flows) requires genuine understanding, not pattern-matching — it is the hardest part to produce well and the easiest to produce badly. A package that ships §2's ground-truth + §5's index honestly, with the comprehension layer marked incomplete, is more valuable than one that fills the comprehension layer with confident noise. Honesty degrades gracefully; simulation doesn't.

---
*End of 02_IDEAL_PRODUCT_MODEL.md*
