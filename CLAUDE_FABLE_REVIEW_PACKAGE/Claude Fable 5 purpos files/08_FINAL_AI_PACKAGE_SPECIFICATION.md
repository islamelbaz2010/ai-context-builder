# 08 — FINAL AI PACKAGE SPECIFICATION

**Version 1.0 · Permanent contract for AI Context Builder**

This document is the complete, implementation-independent definition of the AI Package. From ratification forward, the generator — in any language, any architecture, any rewrite — **must produce exactly this package and nothing else**. It is self-contained: it does not require documents 01–07 to be interpreted. Conformance is defined by this document alone.

**Optimization target:** maximum Claude Fable 5 understanding of a project per token of context consumed.

---

## Part I — Purpose and definitions

**§1. Purpose.** The AI Package is a curated substitute for uploading a repository. Its success criterion: given only the package, Claude can (a) correctly explain the project's purpose, architecture, and current state; (b) answer "why is it built this way" from real decisions; (c) locate the correct file for any task on the first attempt; and (d) refuse to fabricate anything beyond the package, citing a source path instead. The package is the product. Nothing else the generator does has product status.

**§2. Definitions.**
- *Package*: the set of files defined in Part II for one project, plus the workspace file when applicable.
- *Context-bearing file*: a file intended to be loaded into Claude's context.
- *Code-derived fact*: a statement extractable deterministically from source code, schemas, manifests, or VCS state.
- *Doc-derived claim*: a statement taken from prose documentation.
- *Synthesized statement*: a statement composed by the generator from one or more sources, carrying provenance.
- *Authority flag*: one of `canonical | historical | superseded | excluded`.
- *Token*: measured as characters ÷ 4 unless a native tokenizer is available; the measurement method must be stated in MANIFEST.json.

**§3. The four laws.** Every generation decision is subordinate to these, in order:
1. **Single-home law.** Every fact appears in exactly one context-bearing file. Cross-reference; never repeat.
2. **Truth-hierarchy law.** Code-derived facts outrank doc-derived claims. Where they conflict, code wins and the conflict is noted.
3. **Synthesis law.** One reconciled statement outranks parallel raw sources. Conflicts between documents are resolved by recency and provenance; the resolution is recorded, never silent.
4. **Calibrated-ignorance law.** Absent knowledge is declared, dated, and pointed at (`not in package — see path`), never simulated. An honest gap outranks a filled placeholder.

---

## Part II — Package contents

**§4. Files.** A project package consists of **at most five files**; a workspace adds one:

```
ai-package/
├── <project>/
│   ├── PROJECT_BRIEF.md      required, always
│   ├── SYSTEM_MAP.md         required for code repos; prohibited for doc-corpus repos
│   ├── DECISIONS.md          conditional: only if substantive decisions exist
│   ├── SOURCE_INDEX.md       required, always
│   └── MANIFEST.json         required; never context-bearing
└── PORTFOLIO_BRIEF.md        required iff workspace contains >1 project
```

No other files may be generated into the package. No subfolders. A zip may be produced as a distribution wrapper but is outside this contract and is never uploaded.

**§5. `PROJECT_BRIEF.md` — the spine.** Sections, in order:
1. **Consumption Contract** (≤200 tokens): what the package is/is not; one-line role of each present file; confidence calibration (§9); the standing instruction of §3.4.
2. **Identity** (≤10 lines): name, one-sentence purpose, repo type (§8), production URL, repo URL, status, last activity date.
3. **What it does** (200–400 words): synthesized plain-language narrative — users, core capability, business context. One reconciled statement; conflicts resolved per §3.3.
4. **How it works** (300–600 words): architecture narrative — major components, how a request/job flows through them, where state lives, external services — with inline `path` references. *(Doc-corpus repos: replaced by the Authority Map, §8.)*
5. **Ground truth**: stack; major dependencies **with the role each plays**; runtime/deploy target; test framework; CI. Stated once, here only.
6. **Current state**: what works, what is broken, in-flight work, known risks — **every claim dated**.
7. **Known gaps**: explicit list of what the repository does not document, and (if DECISIONS is absent) the one-line declaration of that absence.
8. **Owner Notes** *(optional, human-written)*: preserved byte-for-byte across regeneration.

**§6. `SYSTEM_MAP.md` — code-level truth.** Sections:
1. **Module map**: each top-level source directory → one-line responsibility (meaning, not file lists).
2. **Data model**: entities, key fields, relationships, access-control boundaries — derived from schemas/migrations/type definitions only.
3. **Interface surface**: table of routes / server actions / RPCs / CLI commands → purpose → auth requirement.
4. **Critical flows**: 3–7 flows that define the system, each 5–10 numbered steps referencing real modules.
5. **Invariants & sharp edges**: the warnings a maintainer would give verbally.
6. **Excerpts** *(sparingly)*: signatures and schemas only — never whole config files, never anything already summarized in Ground Truth.
7. **Maintainer Warnings** *(optional, human-written)*: preserved across regeneration.

**§7. `DECISIONS.md` — the why-record.** Entry schema: **Decision → Context → Alternatives considered → Consequence → Status (`decided | proposed | rejected | superseded-by:<ref> | human-confirmed`) → Date → Source path.** Rules: generated **only** if ≥1 entry has extractable substance beyond a title; conflicting verdicts resolved by recency with the resolution recorded as part of the winning entry; `human-confirmed` entries are never dropped or altered by regeneration; on budget overflow, oldest non-binding entries collapse to one-line index rows with source paths.

**§8. `SOURCE_INDEX.md` — navigation.** Sections:
1. **Annotated tree**: directories only, depth ≤3, each annotated with its responsibility; excludes everything on the prohibition list (§10).
2. **Document index**: one row per *distinct* knowledge asset — path, category, date, one-line summary, authority flag. N near-duplicate drafts = one `canonical` row + a single "N−1 earlier drafts at …" row. Template shells collapse to one `excluded` line. **No numeric scores.**
3. **Retrieval pointers**: "For X, read `path`" — the operational half of §3.4.
Human authority-flag overrides are preserved across regeneration.

**§9. Repo-type profiles.** The generator must classify the repository before generating and apply the matching profile:

| Type | Files | Profile deltas |
| --- | --- | --- |
| Product / service | all five | default |
| Library / package | all five | SYSTEM_MAP centers on public API, versioning, consumers |
| Documentation / governance corpus | BRIEF + DECISIONS* + SOURCE_INDEX + MANIFEST | **no SYSTEM_MAP**; BRIEF §4 becomes the **Authority Map**: which document governs which, versions, ratification/amendment state, authority chain; **no tech-stack table, no "Primary Language: Unknown"** |
| Data / content repo | BRIEF + SOURCE_INDEX + MANIFEST | BRIEF §3–4 describe content taxonomy and provenance |

**§10. `PORTFOLIO_BRIEF.md` — workspace layer.** One reconciled paragraph per project (≤120 tokens each; overflow projects become one-line entries — **never concatenate project statements into a combined narrative**); inter-project relationship and boundary map (consumes / shares / must-not-mix rules); shared-dependency and shared-terminology tables; portfolio-level gaps; links to project packages. Restates nothing from them.

**§11. `MANIFEST.json`.** Machine-only: stats, stack, full dependency pin list, git state, repo-type classification, per-file token counts vs. budgets, generation timestamp, input checksum, spec version (`"package_spec": "1.0"`), token-measurement method. Never context-bearing; excluded from every upload order.

---

## Part III — Budgets

**§12. Token ceilings** (hard; a smaller file that says everything is always superior):

| File | Small repo (<100 files) | Medium (<500) | Large (500+) |
| --- | --- | --- | --- |
| PROJECT_BRIEF | 3K | 6K | 10K |
| SYSTEM_MAP | 4K | 8K | 14K |
| DECISIONS | 3K | 5K | 5K |
| SOURCE_INDEX | 1K | 2.5K | 4K |
| **Package total** | **10K** | **20K** | **35K** |
| PORTFOLIO_BRIEF | — | — | 6K per workspace |

Compression order under pressure: SOURCE_INDEX first → DECISIONS prose → SYSTEM_MAP excerpts, then flows → BRIEF last. The BRIEF's narrative sections are never sacrificed to preserve tables elsewhere.

**§13. Declared cost.** Every context-bearing file begins with `<!-- tokens: <measured> / budget <ceiling> -->`. A file exceeding its ceiling is a conformance failure, not a warning.

**§14. Ceiling revision.** The 10/20/35K ceilings are v1.0 calibration values *(assumption, Moderate confidence)*. They may be revised only via the evaluation battery (§19) and a version bump of this specification — never ad hoc by the generator.

---

## Part IV — Content rules

**§15. Confidence calibration.** Three labels, strictly defined:
- 🟢 **High** — code-derived, or verified against code, or from a single unambiguous canonical source. *A 🟢 label on content that turns out to be wrong is a conformance failure of the same severity as a budget breach.*
- 🟡 **Medium** — doc-derived from a canonical or dated source; carry the date.
- 🔴 **Low** — inferred; must say "verify before relying".
When synthesis quality is uncertain, downgrade and say why. No fourth label; "Unknown" is expressed as a declared gap (§3.4), not a confidence level.

**§16. Provenance.** Every synthesized statement in BRIEF and every DECISIONS entry carries inline attribution: `— source: path (date)`. There is no separate evidence file.

**§17. Prohibitions.** A conforming package **never** contains:
1. Secrets or credentials of any kind, including demo/test credentials.
2. Vendored, generated, or build-output directories (`node_modules`, `.next`, `dist`, lockfile bodies, …) in any listing.
3. Per-file byte sizes.
4. Empty scaffolding files or padded placeholders of any kind.
5. Whole-file embeds of configuration already summarized in Ground Truth.
6. Numeric relevance/importance scores.
7. Mid-sentence truncation — summarize completely or link.
8. Harvested pseudo-concepts (pattern-matched bold/heading strings presented as domain knowledge).
9. Any fact stated in more than one context-bearing file.
10. Unresolved contradictions presented as parallel facts.
11. Concatenated multi-source narrative fragments presented as one statement.
12. Generator internals (pipeline names, scoring mechanics, processing logs).

**§18. Regeneration and preservation.** Regeneration replaces generated content fully and preserves, byte-for-byte: BRIEF `Owner Notes`, SYSTEM_MAP `Maintainer Warnings`, DECISIONS `human-confirmed` entries, SOURCE_INDEX authority overrides. A regeneration that loses any preserved section is a conformance failure.

**§19. Graceful degradation.** If the generator cannot produce a comprehension section truthfully, it must ship the section **explicitly incomplete** — a declared gap with pointers — rather than fill it. Deterministic Ground Truth + SOURCE_INDEX must always be complete; comprehension sections may be partial; they may never be simulated. *(This clause exists because the dominant historical failure mode of this product was confident structure around empty or wrong substance.)*

---

## Part V — Consumption

**§20. Upload order.**
- Single-project session: **1** PROJECT_BRIEF → **2** SYSTEM_MAP → **3** DECISIONS → **4** SOURCE_INDEX.
- Company-level session: **0** PORTFOLIO_BRIEF, then the sequence above per project in scope.
- Constrained context: PROJECT_BRIEF alone must suffice for orientation; add SYSTEM_MAP for technical work, DECISIONS for "why", SOURCE_INDEX for locating.
- MANIFEST.json: never.

**§21. Evaluation battery (conformance of understanding).** Each repo type has a fixed question battery covering the four success criteria of §1. A package release is validated by answering the battery from the package alone and grading (a) factual accuracy, (b) correct abstention with source-path citation on out-of-package questions. Regressions in the battery block release of a package format change. The battery, not intuition, is also the sole instrument for revising ceilings (§14).

**§22. Versioning.** This specification is versioned (`1.0`). Every MANIFEST.json declares the spec version it conforms to. Changes to Parts II–IV require a minor version; changes to the four laws (§3) require a major version and explicit human ratification. The generator may be rewritten freely in any language; a rewrite that emits a byte-different but §-conforming package is fully conformant — **conformance is defined by this document, never by the previous generator's output.**

---

**Ratified as the permanent product contract of AI Context Builder.**
*End of 08_FINAL_AI_PACKAGE_SPECIFICATION.md — v1.0*
