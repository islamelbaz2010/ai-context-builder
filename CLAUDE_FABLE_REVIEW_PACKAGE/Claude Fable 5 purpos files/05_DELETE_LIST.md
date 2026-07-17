# 05 — DELETE LIST

**Every generated file that should disappear forever.** Savings are per large-repo package (measured baseline ~85K tokens, `eunoia-ai-os-platform`) unless marked *workspace*. "Disappear" means: never generated again, never uploaded again. Where a *capability* survives, its new home is named — the file still dies.

| # | File | Why it must disappear | Capability survives as | Token savings |
| --- | --- | --- | --- | --- |
| 1 | `TOP_KNOWLEDGE_SOURCES.md` | 132 KB / ~33K tokens; 292 rows of which 143 are empty template shells; scores saturate at 87–100 (rank nothing); summaries duplicate content found in 3 other files. The single largest waste object in the product. | Deduplicated, authority-flagged document index inside `SOURCE_INDEX.md` (~1.5K tokens) | **~31K** |
| 2 | `IMPORTANT_FILES.md` | 112 KB / ~28K tokens of whole-file config embeds (already summarized in the brief) and, in doc-repos, entire governance documents verbatim. Wrong selection principle: embeds what is easy, not what informs. | Signature/schema excerpts inside `SYSTEM_MAP.md` (~3K tokens of the budget) | **~25K** |
| 3 | `FILE_TREE.md` | 65 KB / ~16K tokens: every file with byte sizes, including generated dirs and empty shells. Geography without meaning. | Depth-≤3 annotated tree inside `SOURCE_INDEX.md` (~1K tokens) | **~15K** |
| 4 | `DOMAIN_MODEL.md` | Negative signal: bolded-string harvesting produced `bash`, `curl`, `Estimated total time`, and **plaintext demo credentials**. Actively teaches Claude wrong "concepts" and creates a secrets-exposure channel. Delete with prejudice. | Code-derived data model inside `SYSTEM_MAP.md` | ~1.7K (+ removal of misleading content, worth more than the tokens) |
| 5 | `PROJECT_SUMMARY.md` | Pure subset of the brief. Zero unique facts in all three samples. | — | ~0.3K |
| 6 | `TECH_STACK.md` | Pure subset, third copy of the same facts. | Ground-truth block of `PROJECT_BRIEF.md` | ~0.1K |
| 7 | `DEPENDENCIES.md` | Third home for the same dependency list; full pin tables are tooling data, not comprehension data. | Major deps *with roles* in the brief; full pins in `MANIFEST.json` (never uploaded) | ~0.3K |
| 8 | `EVIDENCE_INDEX.md` | 3–4 entries, some with empty statement fields — evidence theater. A separate provenance file detached from the claims it supports is the wrong shape at any size. | Inline `— source: path (date)` on claims in BRIEF/DECISIONS | ~0.3K |
| 9 | `DECISION_HISTORY.md` | 1 title, no decision content, in every sample. An empty scaffold that signals coverage that doesn't exist. | `DECISIONS.md` — generated **only when substantive decisions exist** | ~0.15K (the gain is honesty, not tokens) |
| 10 | `KNOWLEDGE_SUMMARY.md` | Right skeleton, wrong content (mislabeled missions), and fully absorbed by the brief's what-it-does / current-state / gaps sections. Two orientation files is one too many. | `PROJECT_BRIEF.md` | ~0.7K |
| 11 | `AI_CONTEXT.md` *(as currently constituted)* | Dies as an assembled-fragments file; its role is inherited, not its content model. Listed here so no legacy generator output survives by name. | `PROJECT_BRIEF.md` | (net accounted under merges) |
| 12 | `claude-project-ready/` — all 10 files (`MASTER_CONTEXT`, `COMPANY_OVERVIEW`, `PROJECT_REGISTRY`, `DOCUMENT_REGISTRY`, `DECISION_REGISTRY`, `CROSS_PROJECT_MAP`, `KNOWLEDGE_GAPS`, `PROJECT_HEALTH`, `SESSION_BOOTSTRAP`, `UPLOAD_ORDER`) | *(workspace)* An entire parallel output family duplicating the per-project family at lower fidelity. `DOCUMENT_REGISTRY` alone is ~15K tokens re-listing per-project indexes; `COMPANY_OVERVIEW` concatenates eight missions into one incoherent paragraph; `SESSION_BOOTSTRAP`/`UPLOAD_ORDER` become 4 lines of the consumption contract; `PROJECT_HEALTH`'s 0–10 scores are internal mechanics, not comprehension. | `PORTFOLIO_BRIEF.md` (≤6K) + consumption contract | ***workspace:* ~22K → ~6K, saving ~16K** |
| 13 | `COMPANY_INDEX.md` + ai-ready `CROSS_PROJECT_MAP.md` | *(workspace)* Second workspace family; overlaps #12 heavily. Its two genuinely valuable tables (shared deps, shared terminology) move. | `PORTFOLIO_BRIEF.md` | *workspace:* ~4.5K |
| 14 | `context.zip` *(from the contract)* | Not a context object. May persist as a download convenience, but it leaves the specification so it can never be "uploaded as the package". | distribution wrapper, out of contract | 0 (prevents accidental double-upload) |

---

## Totals

| Scope | Deleted outright | Survives transformed | Net context savings |
| --- | --- | --- | --- |
| Per large project | ~74K tokens of legacy output | ~5.5K re-homed into the 4-file package | **~55K tokens (−65%) before adding new comprehension content; −59% net after** |
| Workspace layer | ~26.5K across two families | ~6K as PORTFOLIO_BRIEF | **~20K tokens (−77%)** |

Two deletions matter beyond tokens: **#4 (DOMAIN_MODEL)** removes a misleading-content and secrets channel, and **#9/#8** remove the empty-scaffold pattern that made the current package *look* more knowledgeable than it is. Deleting them raises trust, which is the currency the whole product trades in.

---
*End of 05_DELETE_LIST.md*
