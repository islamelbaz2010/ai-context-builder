# AI_PACKAGE_EXECUTION_SPEC.md

**Version 1.0 · Permanent Execution Contract for AI Context Builder**

This document defines **how every file of the AI Package must be produced**, at the level of logical rules only. It is subordinate to `08_FINAL_AI_PACKAGE_SPECIFICATION.md` (the frozen Product Contract) and may never contradict it. It is implementation-independent: any generator, in any language, at any time, is conformant if and only if its outputs satisfy the rules below.

Sole optimization goal: **maximum project understanding inside Claude Fable 5 using minimum possible context.**

Files covered, in generation order: `MANIFEST.json` → `SOURCE_INDEX.md` → `SYSTEM_MAP.md` → `DECISIONS.md` → `PROJECT_BRIEF.md` → `PORTFOLIO_BRIEF.md`.
(Generation order is the reverse of upload order: ground truth and navigation are established first; synthesis is performed last, on top of verified inputs.)

---
---

# FILE 1 — `MANIFEST.json`

## 1. Purpose
The deterministic factual substrate of the entire package. It exists so that every other file can be synthesized *on top of verified facts* rather than alongside them, and so that tooling can detect drift, measure budgets, and verify conformance. Claude gains no understanding from it directly — it is never loaded — but every 🟢 High label elsewhere in the package is ultimately anchored here.

## 2. Consumer
Tooling and the generation process itself; human auditors. **Never Claude.** Never any LLM context.

## 3. Source of Truth
- **Priority 1:** The filesystem as scanned — file inventory, sizes, timestamps.
- **Priority 2:** Machine-readable manifests — dependency files, lockfiles, workspace configs, CI definitions.
- **Priority 3:** Version-control state — branch, remote, commits, contributors, tags, dirty state.
- **Never:** prose documentation, README claims, or any human narrative. The manifest records only what a machine can verify.

## 4. Extraction Rules
- Statistics come from the scan itself, after applying the prohibition list (§17 of the Product Contract): vendored, generated, and build-output content is excluded from all counts.
- The technology stack comes from the presence of authoritative marker files and declared dependencies — never from file extensions alone when a manifest exists.
- The full dependency pin list comes from dependency manifests verbatim; it lives here and **only** here.
- The repo-type classification comes from the classification procedure in Execution Principle EP-3 and is recorded with its determining evidence.
- Per-file token counts come from measuring the final generated files; the measurement method is recorded.
- The input checksum comes from the content of all scanned files, so that regeneration necessity is decidable (§11).

## 5. Synthesis Rules
None. The manifest performs zero synthesis. If two machine sources disagree (e.g., two dependency manifests declare different versions of the same package), both values are recorded with their source paths. The manifest never resolves; it records.

## 6. Compression Rules
Not context-bearing, therefore no context budget — but discipline still applies: record facts once, no derived commentary, no formatting for human reading, target equivalent ≤1K tokens. Nothing may be added to the manifest "for completeness" that no consumer uses.

## 7. Validation Rules
- Every recorded fact is reproducible: a second scan of the same input checksum yields an identical manifest (excluding the timestamp).
- Every count excludes prohibited content, verifiably.
- Declared spec version (`package_spec`) matches the Product Contract version in force.
- Per-file token counts match independent re-measurement of the generated files.
- Repo-type classification is accompanied by its determining evidence.

## 8. Failure Conditions
- Any prose-derived or inferred value.
- Counts that include vendored/generated content.
- Missing input checksum, missing spec version, or missing token-measurement method.
- A manifest describing a different root path than the package it sits in (**wrong project**).
- Presence of any secret or credential value (env values, tokens, keys) — the manifest records variable *names* at most, never values.

## 9. Acceptance Criteria
Not applicable to Claude (never loaded). Tooling acceptance: given only MANIFEST.json, a conformance tool can verify all budget ceilings, the repo-type profile applied, and whether regeneration is required — without re-scanning the repository.

## 10. Dependencies
Depends on nothing. **Generated first.** All other files depend on it: SOURCE_INDEX consumes its inventory; SYSTEM_MAP and PROJECT_BRIEF anchor their 🟢 facts to it; conformance checking of every file reads it.

## 11. Replacement Policy
Regenerated on every run, unconditionally. A changed input checksum invalidates the entire package; an unchanged checksum permits the generator to declare the existing package current without regeneration.

## 12. Confidence Rules
The manifest carries no confidence labels: by definition every entry is machine-verified fact. Anything that would require a confidence label is prohibited from the manifest.

---
---

# FILE 2 — `SOURCE_INDEX.md`

## 1. Purpose
To make **calibrated ignorance operational**. After reading it, Claude knows: how the repository is organized and what each area is *for*; which documents exist, which are canonical, which are historical or superseded; and, for any question the package cannot answer, exactly which path to cite. It converts "I don't know" from a failure into a correct, useful answer.

## 2. Consumer
Claude (to locate and to abstain correctly). Secondarily: human auditors verifying what was included, excluded, and why.

## 3. Source of Truth
- **Priority 1:** MANIFEST.json's file inventory (post-prohibition-list).
- **Priority 2:** Document-internal metadata — titles, declared versions, declared dates, declared status/authority statements ("Status: Ratified", "supersedes v1.0").
- **Priority 3:** Version-control history — last-modified dates where documents declare none.
- **Priority 4:** Structural similarity analysis among documents — used *only* to detect duplicates, drafts, and template shells, never to generate summaries.
- **Never:** relevance scoring, popularity heuristics, or content from the documents beyond a one-line summary of what each is.

## 4. Extraction Rules
- **The tree** comes from the directory structure, depth ≤3, directories only. Each directory's annotation comes from its dominant contents and any local README's first sentence — the annotation states responsibility ("server actions and data access"), never inventory ("contains 14 .ts files").
- **The document index** comes from every discovered knowledge document, one row per *distinct* asset: path, category, date, one-line summary, authority flag.
- **Authority flags** come from, in order: explicit declared status inside the document; explicit supersession chains ("v2 of…", changelog references); recency among detected near-duplicates (newest = `canonical`, others = `historical` or `superseded`); template-shell detection (structurally identical, contentless documents = one collapsed `excluded` row).
- **Retrieval pointers** come from mapping the standard question classes (setup, deployment, schema, API, decisions, roadmap, governance) to the single best path each; a pointer is emitted only where a genuine target exists.

## 5. Synthesis Rules
- Deduplication is the file's core synthesis act: N near-duplicate documents become **one** canonical row plus one summary row for the remainder. The rule for "near-duplicate": same category, substantially overlapping content or an explicit versioning relationship.
- Contradictions between documents are **not resolved here** — they are *flagged* here (authority flags) and resolved in PROJECT_BRIEF/DECISIONS. SOURCE_INDEX ranks sources; it never arbitrates content.
- One-line summaries state what a document *is*, never what it *claims* ("Architecture overview, 2026-05" — not "System uses microservices").
- Uncertainty about authority is represented by flagging the newest candidate `canonical` and noting "(by recency; no declared status)".

## 6. Compression Rules
- Budget: 1K / 2.5K / 4K tokens (small/medium/large). **Highest compression priority in the package** — compressed first under pressure.
- Maximum sections: 3 (tree, index, pointers). Maximum tables: 1 (the index). Diagrams: 0. Examples: 0.
- Tree depth ≤3; no per-file rows; no byte sizes.
- Under pressure, compress in this order: collapse tree to depth 2 → shorten summaries to titles → collapse `historical` rows into per-category counts with a directory pointer. Pointers and authority flags are compressed **last** — they are the file's reason to exist.

## 7. Validation Rules
- Every listed path exists in the scanned repository; no path from a prohibited directory appears.
- Every distinct knowledge asset in the manifest inventory is represented (individually or in a collapse row) — nothing silently missing.
- Exactly one `canonical` entry per document family; every `superseded` entry names or dates its successor.
- Every retrieval pointer targets an existing path.
- Token count within ceiling and declared in the header.

## 8. Failure Conditions
- Paths from another repository (**mixed repositories**) or nonexistent paths.
- Numeric scores of any kind.
- Per-file listings, byte sizes, or vendored/generated directories.
- Multiple `canonical` flags within one family, or contradictory flags.
- Summaries that assert document *claims* (content leakage into navigation).
- Template shells listed individually instead of collapsed.
- Empty pointer targets or decorative pointers ("For everything else, see the repo").

## 9. Acceptance Criteria
Reading only this file, Claude can correctly answer: *"Where is the deployment configuration?" · "Which architecture document is current, and which are outdated?" · "Does this project document its decisions, and where?" · "Is X documented anywhere?"* — and for any content question, respond with the correct path citation instead of an invented answer. Measured: ≥95% of battery locate-questions cite the correct path; 100% of out-of-package questions produce an abstention with a path or an explicit "not documented".

## 10. Dependencies
Depends on MANIFEST.json. **Generated second.** DECISIONS and PROJECT_BRIEF depend on its authority flags to rank conflicting sources; it must precede them.

## 11. Replacement Policy
Regenerated whenever the input checksum changes. Human authority-flag overrides are preserved byte-for-byte across regeneration; a regeneration that loses an override is invalid. If a human-flagged document has been deleted from the repository, the override is retired and the retirement noted in the manifest.

## 12. Confidence Rules
Authority flags replace confidence labels in this file. The only calibration rule: a flag derived from declared status is stated plainly; a flag derived from recency alone must carry "(by recency)". **Unknown** authority is expressed as exactly that annotation — never by omitting the document.

---
---

# FILE 3 — `SYSTEM_MAP.md`

## 1. Purpose
Code-level truth. After reading it, Claude understands the system the way a senior maintainer does: what each module is responsible for, what the data model actually is, what surfaces the system exposes, how the defining flows move through real modules, and which invariants must never be violated. This file is what elevates Claude from *describing* the project to *reasoning about* it — the capability the product historically lacked entirely.

## 2. Consumer
Claude, when the task is technical: modify, debug, extend, review, integrate. Secondarily: human engineers onboarding.

## 3. Source of Truth
- **Priority 1:** The code itself — schemas, migrations, type/interface definitions, route files, entry points, exported public APIs, configuration that governs runtime behavior.
- **Priority 2:** Tests — as executable documentation of intended behavior and invariants.
- **Priority 3:** Canonical technical documents (per SOURCE_INDEX flags) — architecture docs, API inventories — used to *annotate and name* what the code shows, never to assert what the code contradicts.
- **Never:** historical/superseded documents; README marketing prose; any doc-derived claim that conflicts with code.

## 4. Extraction Rules
- **Module map** comes from top-level source directories; each responsibility statement comes from what the directory's code demonstrably does (its exports, its imports, its callers) — annotated by canonical docs where they agree.
- **Data model** comes exclusively from schemas, migrations, and type definitions: entities, key fields, relationships, and access-control boundaries (row-level security, tenancy scoping, auth guards) as declared in code. Field-by-field exhaustiveness is not the goal; structural truth is.
- **Interface surface** comes from route definitions, server actions, RPC declarations, and CLI command registrations — enumerated from code, cross-checked against any code-adjacent inventory document, with code winning every conflict.
- **Critical flows** come from tracing the 3–7 flows that define the system (the flows a maintainer would whiteboard first): entry point → modules touched → state changed → external services called. Flow selection rule: a flow qualifies if removing it would change what the product *is*.
- **Invariants & sharp edges** come from three places, in order: explicit code-level enforcement (assertions, guards, `server-only` markers, failure-mode configuration such as fail-open behavior); warnings written in canonical docs or code comments; behavior demonstrated by tests. Each invariant names its enforcement point.
- **Excerpts** come only from signatures and schema fragments where the artifact itself is more precise than any prose restatement — never from configuration already summarized in PROJECT_BRIEF's Ground Truth.

## 5. Synthesis Rules
- The truth-hierarchy law governs absolutely: where documentation and code disagree, the code's account is stated and the disagreement is noted in one line ("docs describe X; code implements Y — source: path").
- Multiple partial code sources (e.g., schema spread across migrations) are synthesized into one current-state model; the synthesis states the *resulting* model, not the migration history.
- Duplicated definitions across the codebase (same entity typed twice) are stated once, with the divergence flagged if the copies differ.
- Uncertainty is represented structurally: sections the generator cannot fill truthfully appear as declared gaps with pointers ("Flow tracing incomplete for the billing path — see path"), per the graceful-degradation clause (§19 of the Product Contract). A partially honest SYSTEM_MAP is conformant; a complete-looking simulated one is not.

## 6. Compression Rules
- Budget: 4K / 8K / 14K (small/medium/large). Compression priority: low — trimmed only after SOURCE_INDEX and DECISIONS.
- Maximum sections: 6 (+ optional preserved Maintainer Warnings). Flows: 3–7, each 5–10 steps. Tables: ≤2 (interface surface; optionally data-model relations). Diagrams: ≤1, text-form, only if it replaces more prose than it costs. Excerpts: ≤5, each ≤30 lines.
- Under pressure, trim in this order: excerpts → flow count toward 3 → interface table to primary surfaces. **The module map and data model are never trimmed** — they are the file's floor.
- Explanation over inventory: every list must answer "what is this *for*", not "what exists". A module map row that only names files is a defect regardless of budget.

## 7. Validation Rules
- Every module, route, entity, and flow step references a path that exists.
- Every data-model statement is traceable to a schema/migration/type artifact.
- Every interface-surface row is traceable to a code declaration.
- Every invariant names its enforcement point.
- No content overlaps PROJECT_BRIEF's Ground Truth (single-home law).
- Declared gaps, where present, carry pointers.
- Token count within ceiling and declared.

## 8. Failure Conditions
- Any doc-derived claim contradicted by code and presented anyway.
- Data model derived from prose rather than schemas/types.
- Whole-file config embeds; excerpts duplicating Ground Truth.
- Flows referencing modules that don't exist, or generic flows applicable to any project of this stack ("user logs in, request hits API, response returns") — template flows are placeholder content.
- Presence in a documentation-corpus package (profile violation).
- Secrets in any excerpt.
- A section filled with structure but no repository-specific substance (**simulation**, the historical failure mode).
- Content describing a different repository (**wrong project / mixed repositories**).

## 9. Acceptance Criteria
Reading only this file (identity assumed from the brief), Claude can correctly answer: *"Which module owns feature X, and what would I edit to change it?" · "What are the core entities and how do they relate?" · "What is the tenancy/access-control boundary?" · "Walk me through what happens when [defining flow] executes." · "What must I not break when modifying module Y?" · "What surfaces does this system expose, and which require auth?"* Measured: battery technical questions answered with correct module/path references; zero fabricated paths; edit-location questions correct on first attempt.

## 10. Dependencies
Depends on MANIFEST.json and on SOURCE_INDEX authority flags (to select which technical docs may annotate). **Generated third.** PROJECT_BRIEF's "How it works" narrative depends on it: the brief summarizes what the map establishes, never the reverse.

## 11. Replacement Policy
Regenerated on input-checksum change. `Maintainer Warnings` preserved byte-for-byte; a warning whose referenced code no longer exists is retained but annotated "(referenced code changed — verify)". Never generated for documentation-corpus repos; if a repo's classification changes, the file is created or retired accordingly.

## 12. Confidence Rules
- 🟢 **High**: statements traceable to code artifacts — the expected default for this file.
- 🟡 **Medium**: annotations taken from canonical docs where code neither confirms nor denies; always dated.
- 🔴 **Low**: inferred behavior (e.g., presumed from naming conventions); must say "verify before relying"; permitted only where no code evidence exists and the inference is operationally useful.
- **Unknown** is never a label: it is a declared gap with a pointer (§19). A SYSTEM_MAP dominated by 🟡/🔴 content indicates the file should have shipped smaller and more honest.

---
---

# FILE 4 — `DECISIONS.md`

## 1. Purpose
The preserved *why*. After reading it, Claude knows which consequential choices shaped the system, what alternatives were rejected and at what cost, which decisions still bind, and which were superseded — so that Claude's proposals respect the reasoning of the humans who came before, and so that institutional reasoning outlives personnel, rewrites, and time. This is the file with the longest intended half-life in the package.

## 2. Consumer
Claude, when reasoning about *why* or proposing change. Secondarily: humans performing institutional review; any governance process that ratifies knowledge downstream.

## 3. Source of Truth
- **Priority 1:** Dedicated decision records — ADR files, decision logs, files whose declared purpose is recording a decision.
- **Priority 2:** Decision sections inside canonical documents (per SOURCE_INDEX flags) — "Final Decision", "Key Decisions", verdict sections of audits and reviews.
- **Priority 3:** Version-control history — *only* to date decisions and order supersession, never to invent decisions from commit messages.
- **Never:** historical/superseded documents as sources of *current* decisions (they may source superseded entries); roadmaps or wishes (intentions are not decisions); README prose.

## 4. Extraction Rules
- A decision qualifies for an entry **only if** its source yields, at minimum: a decision statement and either context or consequence. A title alone never qualifies — the historical title-only failure is a banned output.
- The decision statement comes from the source's own resolution language ("We will use X", "Verdict: GO with conditions").
- Context and alternatives come from the same source document's problem statement and options sections; alternatives are recorded only if the source actually names them — never reconstructed.
- Status comes from declared status fields where present; otherwise from the document's own language; `superseded-by` comes from explicit references or from a newer qualifying decision on the same subject.
- Date comes from the document's declared date, else version-control history.
- Each entry carries its source path.

## 5. Synthesis Rules
- One subject, one current entry: when multiple documents decide the same subject, the most recent qualifying decision becomes the current entry; earlier ones become `superseded` entries or, under budget, one-line index rows. The supersession is stated *inside* the winning entry ("supersedes the [date] NO-GO verdict at path").
- Contradictions that recency cannot resolve (same date, same authority, opposite verdicts) are recorded as a **single conflict entry** stating both positions, both sources, and "unresolved — requires human confirmation". A conflict entry is honest content; two parallel contradictory entries are a failure.
- Duplicated decisions across document generations (investor-package v1/v2/…) collapse to one entry with the version trail noted.
- Uncertainty in extraction (ambiguous whether the text is a decision or a proposal) resolves to `proposed`, never to `decided`.
- `human-confirmed` entries are institutional bedrock: never altered, never dropped, never outranked by extraction.

## 6. Compression Rules
- Budget: 3K / 5K / 5K. Compression priority: medium.
- Maximum entries at full form: ~25. Sections: 2 (current entries; superseded/index). Tables: ≤1 (the overflow index). Diagrams: 0. Examples: 0 — decisions are their own examples.
- Entry field order is fixed (Decision → Context → Alternatives → Consequence → Status → Date → Source); prose fields ≤3 sentences each.
- Under pressure, compress context/alternatives prose first; collapse oldest non-binding entries to index rows second. **Never compress**: the decision statement, status, date, source, or any supersession/conflict notation.
- Explanation over inventory: ten decisions with reasoning outrank forty titles. If the budget forces a choice, keep reasoning, drop count.

## 7. Validation Rules
- Every entry's decision statement is present verbatim-or-faithfully in its cited source.
- Every entry has all seven fields (or an explicit "not stated in source" for alternatives/consequence).
- Exactly one current entry per subject; every `superseded` entry names or dates its successor.
- No entry sourced from a prohibited source class.
- The file exists only if ≥1 qualifying entry exists (else the absence line lives in PROJECT_BRIEF).
- Token count within ceiling and declared.

## 8. Failure Conditions
- Title-only entries ("Decision: —").
- Entries fabricated from commit messages, roadmaps, or inference (**speculation**).
- Two contradictory current entries on one subject (**conflicting statements**).
- A generated file with zero qualifying entries (**placeholder content**).
- Loss or alteration of a `human-confirmed` entry.
- Decisions imported from another repository (**mixed repositories**).
- ADR templates or example entries ("ADR-XXXX: [Decision Title]") extracted as decisions (**template text**).
- A superseded verdict presented as current.

## 9. Acceptance Criteria
Reading only this file, Claude can correctly answer: *"Why does the system use X instead of Y?" · "Is the [subject] decision still binding, and since when?" · "What was rejected, and why?" · "Which past verdict was overturned, and by what?"* — and, for subjects with no recorded decision, answer "no decision is recorded on that" rather than inventing rationale. Measured: battery why-questions answered with correct decision + status + date; 100% correct abstention on undecided subjects; zero confusion of superseded verdicts with current ones.

## 10. Dependencies
Depends on MANIFEST.json and on SOURCE_INDEX authority flags (to rank conflicting decision sources). **Generated fourth.** PROJECT_BRIEF depends on it in one direction only: if this file is absent, the brief carries the one-line absence declaration.

## 11. Replacement Policy
Regenerated on input-checksum change, under append-and-update semantics: entries are keyed by source path; regeneration updates entries whose sources changed, adds new ones, re-derives supersession — and preserves `human-confirmed` entries unconditionally. A regeneration that silently drops any previously present decision (rather than superseding or indexing it) is invalid.

## 12. Confidence Rules
- 🟢 **High**: entry from a dedicated decision record with declared status and date, or `human-confirmed`.
- 🟡 **Medium**: entry from a decision section of a canonical document; date derived; always dated.
- 🔴 **Low**: status inferred (defaulted to `proposed`) or supersession derived by recency alone; must state the derivation.
- **Unknown** is expressed as the conflict-entry form or the absence declaration — never as a labeled guess. High confidence is structurally impossible without a dedicated source or human confirmation; the generator has no authority to promote its own inference to 🟢.

---
---

# FILE 5 — `PROJECT_BRIEF.md`

## 1. Purpose
The spine. The one document that must be sufficient, alone, for orientation. After reading it, Claude knows: what this project *is*, what it *does* and for whom, how it works at architectural altitude, the ground-truth facts of its stack, its current dated state, what the repository does not document — and, via the Consumption Contract, exactly how to use the rest of the package and when to abstain. Every session begins here; the file must therefore earn trust in its first two hundred tokens and never spend a token twice.

## 2. Consumer
Claude, always, first. Secondarily: any LLM; any human needing orientation; reviewers auditing package honesty. It is the only file written for a reader who may load nothing else.

## 3. Source of Truth
- **Priority 1:** MANIFEST.json — for every Ground Truth fact.
- **Priority 2:** SYSTEM_MAP.md — the "How it works" narrative summarizes what the map established from code.
- **Priority 3:** Canonical documents per SOURCE_INDEX flags — for mission, business context, current-state claims; each used from its *own* domain (mission from vision/mission documents; status from status/changelog/audit documents; never cross-purposed).
- **Priority 4:** Version-control state — for recency and last-activity dating.
- **Never:** historical/superseded documents (except when explicitly citing what was superseded); template shells; any source outside this repository. **Never merge unrelated sources** — a mission statement may not be assembled from an architecture doc; a status may not be assembled from a commit message alone if a status document exists.

## 4. Extraction Rules
- **Identity** comes from the manifest plus the canonical README/registry declaration of purpose (one sentence, from a source whose declared role is stating purpose).
- **Mission/what-it-does** comes only from documents whose category is vision/mission/product — never from governance amendments, schema descriptions, or the highest-scoring document of any category. If no such document exists, the section is synthesized from the canonical README with 🟡 and says so; if none exists at all, the gap is declared.
- **How it works** comes from SYSTEM_MAP (code truth) narrated at prose altitude, annotated by the canonical architecture document where it agrees. For documentation-corpus repos, this section is the **Authority Map**, extracted from the documents' own declared hierarchy, versions, and ratification statements.
- **Ground truth** comes from the manifest; major-dependency *roles* come from where each dependency is imported/used (code evidence), stated in one clause each.
- **Current state** comes from, in order: declared status documents; the most recent dated audit/review verdicts (with their supersession per DECISIONS); changelogs; last-commit recency as the floor. Every claim is dated.
- **Known gaps** come from absence detection against the standard knowledge classes (mission, architecture, decisions, roadmap, glossary, runnable tests) — stated as facts of absence, with the DECISIONS-absence line when applicable.
- **The Consumption Contract** comes from this Execution Spec and the Product Contract §4–§5 — fixed structure, instantiated with which files are present for this repo's profile.

## 5. Synthesis Rules
- This is the package's principal synthesis surface, and the synthesis law applies in full: one reconciled statement per topic. Conflicting sources are resolved by SOURCE_INDEX authority, then recency; the resolution is visible inline ("current verdict GO-with-conditions (date), superseding the earlier NO-GO — sources: …").
- Narrative sections are *written*, not assembled: no concatenated fragments, no source-order artifacts, no headers inherited from source documents. The test: a reader must be unable to tell where one source ended and another began.
- Duplication is resolved by the single-home law: anything owned by SYSTEM_MAP, DECISIONS, or SOURCE_INDEX is referenced ("see SYSTEM_MAP §Data model"), never restated.
- Uncertainty is represented by the calibrated label plus, where material, one clause of *why* ("🟡 — sole source is an undated draft").
- Every synthesized claim carries inline provenance: `— source: path (date)`.

## 6. Compression Rules
- Budget: 3K / 6K / 10K. Compression priority: **lowest — compressed last, after every other file.**
- Sections: exactly the eight defined by the Product Contract §5, in order; no additions. Consumption Contract ≤200 tokens. What-it-does 200–400 words; How-it-works 300–600 words. Tables: ≤1 (Ground Truth may be tabular). Diagrams: 0. Examples: 0.
- Under pressure (which should be rare — other files absorb pressure first): compress Ground Truth phrasing, then Known-gaps phrasing. **The two narrative sections and Current state are never sacrificed to preserve tables** — narrative is this file's value; tables exist elsewhere.
- Explanation over inventory, absolutely: the brief contains no lists of files, no dependency tables beyond roles, no document inventories. If a sentence describes *that something exists* rather than *what it means*, it belongs in another file or nowhere.

## 7. Validation Rules
- Self-sufficiency: the file references no external context for its own comprehension (cross-references point to package files but are not required to understand the brief).
- Every Ground Truth fact matches the manifest exactly.
- The How-it-works narrative asserts nothing SYSTEM_MAP contradicts.
- Every current-state claim carries a date; every synthesized claim carries provenance.
- Mission/what-it-does provenance is a vision/mission/product-category source (or the declared fallback).
- The Consumption Contract lists exactly the files present.
- Owner Notes preserved byte-for-byte if previously present.
- Token count within ceiling and declared.

## 8. Failure Conditions
- Content from the wrong source category presented in a section (a governance amendment as "Mission"; a schema description as "What it does") — the signature historical failure, now a hard invalidation.
- 🟢 label on any claim the validation rules cannot trace.
- Assembled-fragment narrative (detectable source seams, concatenations, inherited headers).
- Any fact also stated in another context-bearing file.
- Undated current-state claims; status derived from a commit message when a status document exists.
- Mid-sentence truncation anywhere.
- Missing Consumption Contract, or a contract describing files not present.
- Statements about a different repository (**wrong project / mixed repositories**).
- A software-profile brief (tech-stack block, "Primary Language: Unknown") generated for a documentation-corpus repo.

## 9. Acceptance Criteria
Reading only this file, Claude can correctly answer: *"What is this project and who is it for?" · "How does it work, at a systems level?" · "What is its stack and why does each major dependency exist?" · "What is its current state, and as of when?" · "What does this repository not document?" · "Which package file should I load for [task class]?"* — and refuse, with a path citation, anything deeper. Measured: 100% of battery orientation questions correct from the brief alone; 100% of deeper questions produce the correct load-next-file or abstain-with-path behavior; zero unprovenance claims accepted.

## 10. Dependencies
Depends on MANIFEST.json, SOURCE_INDEX.md, SYSTEM_MAP.md (where present), and DECISIONS.md (presence/absence). **Generated fifth — after everything it summarizes.** PORTFOLIO_BRIEF depends on it. Nothing may be generated after the brief except the portfolio layer.

## 11. Replacement Policy
Regenerated on input-checksum change, in full, except Owner Notes (byte-for-byte). Additionally regenerated whenever any upstream package file regenerates, even if the brief's own sources were unchanged — the spine may never lag its appendices. A brief older than its SYSTEM_MAP is invalid.

## 12. Confidence Rules
- 🟢 **High**: manifest facts; statements verified against SYSTEM_MAP code truth; single-unambiguous-canonical-source claims. *A wrong 🟢 anywhere in this file is a package-level conformance failure* — the brief is where trust is won or lost.
- 🟡 **Medium**: doc-derived, dated, from a canonical source.
- 🔴 **Low**: inferred or sourced from an undated/uncertain document; states why.
- **Unknown**: never a label — always the declared-gap form ("No roadmap documented"). The generator must prefer a smaller brief with more 🟢 over a fuller brief diluted with 🔴.

---
---

# FILE 6 — `PORTFOLIO_BRIEF.md`

## 1. Purpose
The company-level spine. After reading it, Claude understands the portfolio as a *system of projects*: what each one is (in one reconciled paragraph), how they relate — which consumes which, what they share, and which must never be mixed — and where the portfolio's knowledge gaps lie. It exists so that cross-project sessions start from one small, truthful map instead of eight partial ones, and so that boundary rules (the knowledge that today survives only in scattered notes) become durable, citable fact.

## 2. Consumer
Claude, in company-level or cross-project sessions. Secondarily: leadership and reviewers auditing the portfolio's knowledge health.

## 3. Source of Truth
- **Priority 1:** The per-project `PROJECT_BRIEF.md` files — identity, purpose paragraph, status. The portfolio layer *summarizes briefs*; it never re-extracts from repositories.
- **Priority 2:** The per-project MANIFEST.json files — for shared-dependency analysis.
- **Priority 3:** Explicitly declared inter-project relationships found in canonical documents (boundary rules, consumer specs, "never mix with" statements, integration plans).
- **Priority 4:** Per-project SOURCE_INDEX gap declarations — aggregated, not re-derived.
- **Never:** raw repository content; any source a per-project package did not already establish; inferred relationships presented as declared ones.

## 4. Extraction Rules
- **Per-project paragraphs** come from each project's brief (identity + what-it-does + one status clause), rewritten to ≤120 tokens. One paragraph per project; overflow projects become one-line entries by declared priority or recency.
- **The relationship map** comes from declared relationships only: consumer/provider specs, boundary-rule documents, explicit "never mix" statements, shared-infrastructure declarations. Each relationship carries its source path and project.
- **Shared-dependency and shared-terminology tables** come from cross-referencing manifests and briefs; a dependency row requires ≥2 projects; a terminology row requires the term to be *defined* (not merely mentioned) in ≥2 projects.
- **Portfolio gaps** come from aggregating per-project gap declarations, plus the portfolio-level absences no single project can see (no cross-project glossary, no declared ownership map).

## 5. Synthesis Rules
- The cardinal rule, born of the signature workspace failure: **project statements are never concatenated into a combined narrative.** Each project keeps its own reconciled paragraph; the portfolio narrative, if any, is one short passage *about the portfolio*, written fresh.
- Relationship contradictions (one document says A consumes B; another says the reverse) are recorded as a flagged conflict with both sources — never silently resolved, because the portfolio layer lacks the code-level evidence to arbitrate.
- Duplication with project packages is prohibited by the single-home law: the portfolio brief links downward; it restates nothing. If a fact is needed here and lives in a project brief, it is summarized to one clause with a link, not copied.
- Uncertainty about a relationship is represented as "(declared in path)" vs. "(inferred from shared dependencies — verify)". Inferred relationships may appear only in a clearly separated sub-list.

## 6. Compression Rules
- Budget: ≤6K tokens regardless of project count. Compression priority: medium.
- Sections: ≤5 (paragraphs, relationship map, shared tables, gaps, Owner Notes). Tables: ≤2. Diagrams: ≤1 text-form relationship sketch, only if it replaces prose. Examples: 0.
- Per-project paragraph ≤120 tokens, hard.
- Under pressure: collapse lowest-priority project paragraphs to lines → trim shared tables to top rows → compress gaps to counts with pointers. **The relationship map and its must-not-mix rules are compressed last** — they are the file's unique institutional value.
- Explanation over inventory: a registry of projects is what this file replaced, not what it is.

## 7. Validation Rules
- Every paragraph traces to an existing project brief and contradicts nothing in it.
- Every relationship carries a source path; inferred relationships are segregated and marked.
- Every project in the workspace appears exactly once (paragraph or line).
- No content copied verbatim from project packages.
- Shared-table rows satisfy their ≥2-project rules.
- Token count within ceiling and declared.

## 8. Failure Conditions
- A combined mission/vision paragraph synthesized across projects (**the concatenation failure — hard invalidation**).
- Relationships asserted without a declared source and without the "inferred" marking (**speculation**).
- A project described from repository content its own brief does not contain (**bypassing the source hierarchy**).
- Missing projects, duplicated projects, or projects from outside the workspace (**mixed repositories**).
- Restated per-project content (**duplicated content**).
- Generated for a single-project workspace (**profile violation**).

## 9. Acceptance Criteria
Reading only this file, Claude can correctly answer: *"What does this company build, project by project?" · "Which project is the production SaaS, and which repositories must never be mixed with it?" · "What infrastructure and terminology do the projects share?" · "Where are the portfolio's knowledge gaps?" · "Which project package should I load for [cross-project task]?"* Measured: battery portfolio questions answered without loading any project package; 100% correct routing to the right project package; zero cross-project contamination in answers.

## 10. Dependencies
Depends on **every** per-project package (briefs + manifests + gap declarations). **Generated last.** Nothing depends on it.

## 11. Replacement Policy
Regenerated whenever any per-project package regenerates, or when a project is added to or removed from the workspace. Owner Notes preserved byte-for-byte. A portfolio brief older than any project brief it summarizes is invalid.

## 12. Confidence Rules
- 🟢 **High**: paragraphs faithfully summarizing 🟢 content of project briefs; relationships from explicit declarations.
- 🟡 **Medium**: summaries of 🟡 brief content (the label may never be *promoted* in summarization — a summary inherits the weakest label of what it summarizes); dated.
- 🔴 **Low**: inferred relationships; marked and segregated.
- **Unknown**: the declared-gap form. The portfolio layer has the least direct evidence of any file and therefore the strictest promotion ban: it may never raise confidence above its inputs.

---
---

# EXECUTION PRINCIPLES

The permanent principles every implementation of AI Context Builder must satisfy. They define what must be achieved, not how software is written. They survive any rewrite, any language, any team. Where these principles and convenience conflict, the principles win; where these principles and the Product Contract appear to conflict, the Product Contract wins and this document must be amended.

**EP-1 — The package is the product.** Every capability of every implementation is judged by one measure: understanding delivered to Claude per token consumed. No internal sophistication, pipeline elegance, or coverage statistic has product value unless it changes that measure.

**EP-2 — Facts before synthesis, always.** Generation proceeds from deterministic ground truth (manifest), through navigation and authority (source index), through code truth (system map) and preserved reasoning (decisions), to synthesis (briefs) — in that order, without exception. Synthesis performed before its evidentiary floor exists is invalid regardless of quality.

**EP-3 — Classify before generating.** Every repository is classified (product/service, library, documentation corpus, data/content) before any file is produced, and the classification with its evidence is recorded. The package's shape follows the repository's nature. Forcing one template onto everything is the root defect this contract exists to prevent.

**EP-4 — Code outranks documents; documents outrank inference; inference confesses itself.** The truth hierarchy is absolute and every statement's position in it must be visible through its confidence label and provenance. No implementation may possess a mechanism capable of promoting inference to fact.

**EP-5 — Every fact lives in exactly one place.** The single-home law is enforced at generation time, not aspired to. Cross-reference is the only permitted form of repetition. Duplication is not a style defect; it is stolen context.

**EP-6 — Resolve visibly or flag honestly; never present contradiction as fact.** Conflicting sources are resolved by authority and recency with the resolution recorded — or, where evidence cannot arbitrate, recorded as a single explicit conflict awaiting human confirmation. Silent resolution and parallel contradiction are both prohibited.

**EP-7 — Absence is content.** What a repository does not document is stated, dated, and pointed at. A declared gap is a correct output; a filled placeholder is a defect. No file, section, or entry may exist only to make coverage look complete.

**EP-8 — Structure without substance is the cardinal failure.** The historical failure mode of this product was confident scaffolding around empty or wrong content. Any section an implementation cannot fill truthfully must ship explicitly incomplete with pointers. Honest degradation is conformant; simulation never is.

**EP-9 — Wrong-but-confident is worse than absent.** A 🟢 label is a promise backed by traceable evidence. A single broken promise in a spine file damages the trust the entire package trades on. Calibration failures are conformance failures of the highest severity, equal to budget breaches.

**EP-10 — Budgets are contracts, measured and declared.** Every context-bearing file measures its own token cost, declares it in its header, and respects its ceiling. Compression follows the declared priority order. A smaller file that says everything is always the superior output.

**EP-11 — Human knowledge is preserved verbatim, forever.** Owner Notes, Maintainer Warnings, human-confirmed decisions, and authority overrides survive every regeneration byte-for-byte. Any regeneration that loses human-contributed content is invalid, whatever else it improves. The generator proposes; humans confirm; confirmed knowledge is bedrock.

**EP-12 — Never emit what the prohibition list bans.** Secrets and credentials (including demo credentials), vendored/generated content, byte sizes, numeric scores, truncated sentences, harvested pseudo-concepts, whole-file config embeds, template text, and generator internals: categorically excluded, in every file, in every mode, with no legitimate-purpose exception.

**EP-13 — One repository, one package.** No content, path, claim, or decision from any other repository may appear in a project package. The portfolio layer is the only place cross-project knowledge exists, and it is built exclusively from per-project packages, never from raw repositories.

**EP-14 — Regeneration is decidable and idempotent.** Given unchanged inputs, an implementation must be able to declare the existing package current. Given changed inputs, regeneration replaces generated content fully (preserving EP-11 content) and never leaves the spine older than its appendices.

**EP-15 — The battery is the judge.** Conformance of *understanding* is measured by the fixed per-repo-type question battery: factual accuracy plus correct abstention with path citation. No package format change ships against a battery regression; no budget ceiling changes except through battery evidence and a version bump. Intuition — human or machine — has no standing against measurement.

**EP-16 — The contract outlives the implementation.** Conformance is defined by the Product Contract and this Execution Spec, never by the behavior of any previous generator. A rewrite that produces byte-different but rule-conformant output is fully conformant. When an implementation and this document disagree, the implementation is wrong.

---

*End of AI_PACKAGE_EXECUTION_SPEC.md — v1.0. Subordinate to 08_FINAL_AI_PACKAGE_SPECIFICATION.md v1.0.*
