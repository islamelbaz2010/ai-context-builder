# 06 — MERGE LIST

**Files that become one file.** A merge here means: multiple current outputs whose *useful* content consolidates into a single ideal file, with duplication eliminated at the moment of merging. (Files whose content is discarded rather than consolidated are in 05_DELETE_LIST; the two lists are disjoint by intent but reference each other.)

Savings are per large-repo package unless marked *workspace*.

---

## Merge 1 — The Orientation Merge → `PROJECT_BRIEF.md`

**Merging:** `AI_CONTEXT.md` + `PROJECT_SUMMARY.md` + `TECH_STACK.md` + `KNOWLEDGE_SUMMARY.md` + the role-relevant slice of `DEPENDENCIES.md`.

**Benefit:** Today the same project identity, stack, git state, and mission fragments exist in 4–5 places, forcing Claude to reconcile its own inputs. One spine document means one statement of every fact, read once, trusted once. It also creates the *place* where synthesis can live — a narrative can only be coherent if it has a single home. The brief becomes self-sufficient for orientation, which is what makes the tiered upload order (brief alone → add files per task) possible at all.

**Duplication eliminated:** identity/stack/git stated 3–5× → 1×; mission/vision stated 4× → 1×; dependency list stated 3× → 1× (roles only).

**Estimated savings:** ~4–6K tokens of cross-file repetition, **plus** the un-measurable but larger gain: Claude stops spending reasoning tokens reconciling five partial views of the same project.

---

## Merge 2 — The Navigation Merge → `SOURCE_INDEX.md`

**Merging:** the useful residue of `FILE_TREE.md` (structure) + the useful residue of `TOP_KNOWLEDGE_SOURCES.md` (document inventory) + the discovery half of `EVIDENCE_INDEX.md` (source paths).

**Benefit:** Three current files answer fragments of one question — *"where do I find things?"* — and none answers it well. Merged, deduplicated (one row per distinct asset; N drafts collapse to one canonical entry), authority-flagged, and stripped of byte sizes and saturated scores, the answer becomes one small file whose entire job is making calibrated ignorance actionable ("For X, read `path`"). This is also where the current product's genuinely good discovery capability finally becomes legible instead of being buried under 292 rows.

**Estimated savings:** the merged file is ≤4K tokens versus ~49K across its three sources — but most of that reduction is claimed by 05_DELETE_LIST. The savings attributable to the *merge itself* (removing tree/doc-list overlap between the three files and with AI_CONTEXT's directory section): **~2–3K tokens**, plus the retrieval-accuracy gain of a single navigation surface.

---

## Merge 3 — The Provenance Merge → inline citations in `PROJECT_BRIEF.md` / `DECISIONS.md`

**Merging:** `EVIDENCE_INDEX.md` (the attribution half) into the statements it supports.

**Benefit:** Evidence detached from claims forces a join Claude must perform mentally across files; evidence inline (`— source: path (date)`) costs ~8 tokens per claim and travels with the claim forever. This converts the current evidence-theater file into the strongest anti-hallucination mechanism in the package at near-zero cost.

**Estimated savings:** ~0.2K direct; the real value is eliminating a whole file-class and the cross-referencing overhead.

---

## Merge 4 — The Workspace Merge → `PORTFOLIO_BRIEF.md` *(workspace)*

**Merging:** both workspace families — `COMPANY_INDEX.md` + ai-ready `CROSS_PROJECT_MAP.md` + all 10 `claude-project-ready/*` files — into one document.

**Benefit:** Twelve files currently describe one workspace, twice, at two fidelities, with the same registries repeated and one actively harmful artifact (the concatenated eight-mission paragraph). One portfolio brief gives Claude: one reconciled paragraph per project, the relationship/boundary map (the "never mix this repo with AI OS / Media OS" knowledge that today lives only inside a README), the two valuable shared-tech tables, and portfolio gaps — then *links* to project packages instead of restating them. Company-level sessions start from one 6K-token file instead of a 26K-token pile.

**Duplication eliminated:** project registry stated 3× → 1×; cross-project map 2× → 1×; per-project summaries restated at workspace level → replaced by links; upload/bootstrap instructions → 4 lines of the consumption contract.

**Estimated savings:** *workspace:* **~20K tokens** (26.5K → ≤6K; shared accounting with 05 #12–13 — counted once across both documents).

---

## Consolidated effect

| Merge | Files in → out | Direct token savings |
| --- | --- | --- |
| 1 Orientation | 5 → 1 | ~4–6K |
| 2 Navigation | 3 → 1 | ~2–3K (+deletions in 05) |
| 3 Provenance | 1 → 0 (property) | ~0.2K |
| 4 Workspace | 12 → 1 | ~20K *(workspace)* |

**Structural result:** ~24 context-bearing outputs → **4 per project + 1 per workspace.** The merges contribute roughly 6–9K per-project tokens on top of the deletions, but their principal product is not savings — it is that every question now has exactly one place where its answer lives. Single-home facts are what make a package trustworthy; the token savings are the by-product.

---
*End of 06_MERGE_LIST.md*
