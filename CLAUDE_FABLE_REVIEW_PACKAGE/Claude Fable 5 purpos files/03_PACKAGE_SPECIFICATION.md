# 03 — PACKAGE SPECIFICATION

**The ideal AI Package, file by file.** Every element passed one filter: *"Will this help Claude understand the project better with fewer tokens?"* Anything that failed is absent.

Token figures use the 1 token ≈ 4 characters heuristic. All budgets are **hard ceilings**, not targets — a smaller file that says everything is always superior.

---

## 1. Folder hierarchy

```
ai-package/
├── <project-name>/                  ← one folder per project
│   ├── PROJECT_BRIEF.md             ← the spine (required)
│   ├── SYSTEM_MAP.md                ← code-level truth (required for code repos)
│   ├── DECISIONS.md                 ← the "why" record (conditional)
│   ├── SOURCE_INDEX.md              ← navigation + retrieval pointers (required)
│   └── MANIFEST.json                ← machine facts (required, never uploaded)
└── PORTFOLIO_BRIEF.md               ← workspace layer (required if >1 project)
```

Flat. No subfolders inside a project package. No zip inside the reading path (a zip may exist as a *distribution* convenience but is never part of the context contract).

**Maximum file count per project: 5. Minimum: 3** (BRIEF + SOURCE_INDEX + MANIFEST — the doc-repo and tiny-repo case).

---

## 2. File specifications

### 2.1 `PROJECT_BRIEF.md`

| Property | Value |
| --- | --- |
| **Purpose** | The single self-sufficient orientation document. Identity → what it does → how it works → ground-truth facts → current state → known gaps. Opens with the Consumption Contract (§4). |
| **Consumer** | Claude, always. First file read in every session. |
| **Required / Optional** | **Required** — the only universally mandatory narrative file. |
| **Generated / Human-written** | Generated, with an optional human-authored `## Owner Notes` section that survives regeneration verbatim. |
| **Source of Truth** | Synthesis over: code-derived facts (authoritative) + canonical documents (per SOURCE_INDEX authority flags) + git state. Conflicts resolved by recency + provenance; resolution stated inline. |
| **Replacement Policy** | Fully regenerated on every run **except** `## Owner Notes`, which is preserved byte-for-byte. |
| **Max Token Budget** | Small repo 3K · Medium 6K · Large **10K**. Consumption Contract ≤200 of those. |
| **Dependencies** | None. Must be readable in total isolation. |
| **Upload Priority** | **1** |
| **Compression Priority** | **Lowest** (compress last) — this is where tokens buy the most understanding. |

### 2.2 `SYSTEM_MAP.md`

| Property | Value |
| --- | --- |
| **Purpose** | Code-level truth: module responsibilities, data model, interface surface (routes/actions/RPCs/CLI), 3–7 critical flows, invariants & sharp edges, minimal high-signal excerpts (signatures/schemas only). |
| **Consumer** | Claude, when the task is technical (modify, debug, extend, review). |
| **Required / Optional** | **Required** for product/service/library repos. **Prohibited** for documentation-only repos (its slot is taken by the Authority Map inside PROJECT_BRIEF — see §5). |
| **Generated / Human-written** | Generated. Human `## Maintainer Warnings` section preserved on regeneration. |
| **Source of Truth** | The code itself: schemas, migrations, type definitions, route files, entry points. Docs may annotate; only code may assert. |
| **Replacement Policy** | Fully regenerated except preserved human section. |
| **Max Token Budget** | Small 4K · Medium 8K · Large **14K**. |
| **Dependencies** | Assumes PROJECT_BRIEF identity is known; never restates it. |
| **Upload Priority** | **2** |
| **Compression Priority** | Low. Trim excerpts first, flows second, never the module map or data model. |

### 2.3 `DECISIONS.md`

| Property | Value |
| --- | --- |
| **Purpose** | Real decisions with substance: decision → context → alternatives → consequence → status (incl. superseded-by) → date → source path. Conflicting verdicts resolved by recency, resolution recorded. |
| **Consumer** | Claude, when reasoning about *why* or proposing change. |
| **Required / Optional** | **Conditional**: exists only if ≥1 genuine decision with extractable content exists. **An empty or title-only DECISIONS.md must not be generated** — absence is declared in one line inside PROJECT_BRIEF ("No decision records; consider ADRs"). |
| **Generated / Human-written** | Generated from ADRs/decision logs; human corrections via `status: human-confirmed` field preserved. |
| **Source of Truth** | ADR files, decision logs, decision sections of canonical docs. |
| **Replacement Policy** | Append-and-update: entries are keyed by source path; regeneration updates entries, never silently drops human-confirmed ones. |
| **Max Token Budget** | **5K** (≈15–25 substantive decisions). Overflow → keep most recent + still-binding; older ones become one-line index entries with source paths. |
| **Dependencies** | SOURCE_INDEX authority flags (to rank conflicting sources). |
| **Upload Priority** | **3** |
| **Compression Priority** | Medium. Compress context/alternatives prose; never the decision statement, status, or date. |

### 2.4 `SOURCE_INDEX.md`

| Property | Value |
| --- | --- |
| **Purpose** | Navigation and calibrated ignorance: depth-limited annotated directory tree; deduplicated document index with authority flags (canonical / historical / superseded / excluded-shell) and dates; retrieval pointers ("For X, read `path`"). Makes "not in package — lives at `path`" a cheap, correct answer. |
| **Consumer** | Claude, to locate; humans, to audit what was included/excluded. |
| **Required / Optional** | **Required.** |
| **Generated / Human-written** | Generated. Authority flags may be human-overridden; overrides preserved. |
| **Source of Truth** | Filesystem + document metadata + dedup/recency analysis. |
| **Replacement Policy** | Fully regenerated except human authority overrides. |
| **Max Token Budget** | Small 1K · Medium 2.5K · Large **4K**. Tree depth ≤3; one row per *distinct* asset (N drafts = 1 canonical row + "N−1 earlier drafts at …"). |
| **Dependencies** | None. |
| **Upload Priority** | **4** |
| **Compression Priority** | **Highest** (compress first) — pointers survive aggressive trimming. |

### 2.5 `MANIFEST.json`

| Property | Value |
| --- | --- |
| **Purpose** | Machine-readable facts for tooling: stats, stack, git, budgets consumed per file, package version, generation timestamp, checksum of inputs. |
| **Consumer** | Tools and the generator itself (drift detection). **Never Claude** — it is excluded from upload order. |
| **Required / Optional** | Required (in the folder), **prohibited in context**. |
| **Generated / Human-written** | Generated only. |
| **Source of Truth** | Deterministic scan. |
| **Replacement Policy** | Fully regenerated. |
| **Max Token Budget** | 1K equivalent (not counted against the context budget — it is never loaded). |
| **Dependencies** | None. |
| **Upload Priority** | **Never uploaded.** |
| **Compression Priority** | n/a |

### 2.6 `PORTFOLIO_BRIEF.md` (workspace root)

| Property | Value |
| --- | --- |
| **Purpose** | Company layer: one reconciled paragraph per project (never concatenated fragments); inter-project relationship map (consumes / shares / must-not-mix boundary rules); shared dependencies & terminology; portfolio-level gaps. Links to project packages; restates nothing from them. |
| **Consumer** | Claude, for cross-project or company-level sessions. |
| **Required / Optional** | Required when workspace has >1 project; otherwise not generated. |
| **Generated / Human-written** | Generated; `## Owner Notes` preserved. |
| **Source of Truth** | The per-project PROJECT_BRIEFs + cross-project dependency analysis. |
| **Replacement Policy** | Fully regenerated except Owner Notes. |
| **Max Token Budget** | **6K** regardless of project count (per-project paragraph ≤120 tokens; overflow projects collapse to one-line entries). |
| **Dependencies** | Per-project packages must exist first. |
| **Upload Priority** | **0** for company-level sessions; omitted for single-project sessions. |
| **Compression Priority** | Medium. |

---

## 3. Package-level limits

| Limit | Small repo (<100 files) | Medium (<500) | Large (500+) |
| --- | --- | --- | --- |
| **Max package context budget** | **10K tokens** | **20K tokens** | **35K tokens** |
| Max package size on disk | 60 KB | 120 KB | 200 KB |
| Max files loaded into context | 4 | 4 | 4 (+PORTFOLIO_BRIEF when relevant) |

**Rationale for 35K ceiling** *(assumption, Moderate confidence, flagged in 02 §Self-challenge)*: leaves the large majority of Fable 5's working context free for the actual task, user files, and reasoning. The ceiling must be revalidated with the comprehension battery (08 §7); the *contract* is that the package declares and respects a budget, whatever the calibrated number becomes.

Every file's header line declares its own measured token cost: `<!-- tokens: 8,412 / budget 10,000 -->` — so Claude and the human can plan context before loading.

---

## 4. Consumption Contract (mandatory preamble of PROJECT_BRIEF)

≤200 tokens, fixed structure:

1. What this package is and is not (a curated brief, not the repository).
2. File roles in one line each; which are present for this repo type.
3. Confidence calibration: 🟢 = code-verified or single unambiguous source · 🟡 = doc-derived, dated · 🔴 = inferred, verify before relying.
4. Standing instruction: *"If the answer is not in this package, say so and cite the source path from SOURCE_INDEX. Never infer file contents."*

---

## 5. Repo-type profiles

| Repo type | Files generated | Notes |
| --- | --- | --- |
| Product / service | BRIEF + SYSTEM_MAP + DECISIONS* + SOURCE_INDEX + MANIFEST | The default profile. |
| Library / package | Same; SYSTEM_MAP centers on public API + versioning + consumers | |
| Documentation / governance corpus | BRIEF (with embedded **Authority Map**: which doc governs which, versions, ratification state) + DECISIONS* + SOURCE_INDEX + MANIFEST | **No SYSTEM_MAP, no tech-stack table, no "Primary Language: Unknown".** |
| Data / content repo | BRIEF (content taxonomy + provenance) + SOURCE_INDEX + MANIFEST | |

\* DECISIONS only when substantive decisions exist (§2.3).

---

## 6. Upload order

**Single-project session:** 1 `PROJECT_BRIEF` → 2 `SYSTEM_MAP` → 3 `DECISIONS` → 4 `SOURCE_INDEX`.
**Company-level session:** 0 `PORTFOLIO_BRIEF` → then the sequence above for each project actually in scope.
**Context-constrained session:** PROJECT_BRIEF alone is designed to be sufficient for orientation; add files only as the task demands (SYSTEM_MAP for technical work, DECISIONS for "why", SOURCE_INDEX for locating).

`MANIFEST.json` and any zip: never uploaded.

---
*End of 03_PACKAGE_SPECIFICATION.md*
