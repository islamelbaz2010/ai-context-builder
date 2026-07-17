# 01 — CURRENT PRODUCT MODEL

**What AI Context Builder actually produces today, evaluated only against the product goal:**
*"Upload the package into Claude Fable 5. Claude should understand the project almost as if the entire repository had been uploaded."*

**Evidence basis:** 3 complete per-project sample packages (`eunoia-platform`, `eunoia-ai-os-platform`, `00-Eunoia-Portfolio-OS`), 2 workspace-level artifacts (`COMPANY_INDEX.md`, `CROSS_PROJECT_MAP.md`), the full `claude-project-ready` set (10 files), and the internal validation report (`AI_READY_REAL_WORLD_VALIDATION.md`).

**Note (Fact):** The review package's MANIFEST lists 8 sample projects; only 3 are present in the zip. All conclusions below are drawn from the 3 present samples plus cross-project artifacts. Confidence: High — the 3 samples cover all three repo archetypes the tool encounters (production SaaS, large multi-doc platform, documentation-only governance repo), and every weakness recurs across at least two of them.

---

## 1. What the product currently is

The AI Package today is **two families of auto-generated Markdown artifacts**:

### Family A — `ai-ready/` (per project, ~12 files + MANIFEST.json + context.zip)

| File | What it actually contains | Signal quality |
| --- | --- | --- |
| `AI_CONTEXT.md` | README excerpt (often truncated), tech-stack table, git info, a compressed "Knowledge Summary", 3–5 embedded config files, top-level directory list, top-20 dependency list | Mixed — the only narrative document, but assembled from fragments |
| `PROJECT_SUMMARY.md` | Same facts as AI_CONTEXT, shorter | Redundant |
| `TECH_STACK.md` | Same facts again, as a standalone list | Redundant |
| `DEPENDENCIES.md` | Full dependency tables from manifests | Reliable, duplicated |
| `FILE_TREE.md` | Every file with byte sizes (65 KB for a 1,040-file repo) | Reliable, far too granular |
| `IMPORTANT_FILES.md` | Full contents of ~30 files — almost entirely top-level config (`package.json`, `tsconfig.json`, `Dockerfile`) or, in doc-repos, entire governance documents verbatim (79 KB) | Reliable but wrong selection — zero `src/` code |
| `KNOWLEDGE_SUMMARY.md` | Mission/Vision/Architecture/Status/Risks with confidence labels | Structure is good; content extraction frequently wrong (see §3) |
| `TOP_KNOWLEDGE_SOURCES.md` | Every discovered doc, ranked 0–100 with category/confidence/summary (292 rows / 132 KB in the largest sample) | Index is useful; ranking saturates, no dedup, dominated by template shells |
| `DECISION_HISTORY.md` | "Decisions" — in all 3 samples: **1 decision, which is a document title with no decision content** | Near-zero signal |
| `DOMAIN_MODEL.md` | Bolded markdown strings harvested as "concepts" — includes `bash`, `curl`, `Estimated total time`, demo login credentials with plaintext password | Negative signal |
| `EVIDENCE_INDEX.md` | 3–4 evidence entries per project, some with empty statement fields | Evidence theater — the structure exists, the substance doesn't |
| `MANIFEST.json` | Machine-readable stats/stack/git — repeats other files | Reliable, redundant |

### Family B — `claude-project-ready/` (workspace level, 10 files)

Registries and rollups: `MASTER_CONTEXT`, `COMPANY_OVERVIEW`, `PROJECT_REGISTRY`, `DOCUMENT_REGISTRY`, `DECISION_REGISTRY`, `CROSS_PROJECT_MAP`, `KNOWLEDGE_GAPS`, `PROJECT_HEALTH`, `SESSION_BOOTSTRAP`, `UPLOAD_ORDER`. These are useful as an inventory concept, but they inherit every per-project extraction defect and add one of their own: `COMPANY_OVERVIEW` **concatenates all eight projects' "missions" into a single incoherent paragraph** that mixes a governance amendment, a KPI framework definition, and three genuine product missions as if they were one company statement.

---

## 2. What genuinely works (recurring strengths)

1. **The deterministic factual layer is trustworthy.** Languages, frameworks, package managers, dependency versions, git state, file counts. Facts, machine-derived, consistently correct across all samples.
2. **The compression premise is proven.** 35.4 MB / 1,040 files → ~340 KB (~104:1). The concept is viable.
3. **Evidence and confidence discipline exists as a structure.** Confidence labels (🟢🟡🔴⚪), source attribution per statement, explicit "no X documented" statements. This scaffolding is exactly right for AI consumption — it is the *content filling it* that fails.
4. **Absence detection works.** `KNOWLEDGE_GAPS.md` and the "No risks documented / Consider adding ROADMAP.md" pattern correctly report what is missing instead of inventing it.
5. **Document discovery is broad.** 292 knowledge docs found and categorized in the largest repo. Discovery is not the problem.
6. **Cross-project dependency and technology overlap tables** are accurate and are the kind of company-level view no single-repo upload provides.

---

## 3. What fails (recurring weaknesses, ranked by damage to the product goal)

**W1 — The package contains no code understanding.**
Claude receives config files, a file tree, and documentation *about* the code — never the code's actual structure. No API route map, no data model, no schema, no module responsibilities, no data flow, no key `src/` files. The validation report confirms it; every sample confirms it. Against the goal ("as if the entire repository had been uploaded"), this is the single largest gap: Claude can describe the project but cannot reason about it, debug it, or safely propose changes.

**W2 — Extraction is pattern-matching, not comprehension, and it produces confidently-labeled wrong answers.**
- Portfolio-OS "Mission" (labeled 🟢 High): a paragraph from a Charter amendment about governance gaps.
- AI-OS-platform "Mission" (labeled 🟢 High): *"KPI definitions, reporting structures, and performance metric frameworks"* — a schema description.
- The Domain Model harvests every `**bolded**: text` pair as a concept.
- This is worse than missing data: **high-confidence labels attached to wrong content teach Claude to trust the wrong things.** The confidence system is currently miscalibrated at its most visible points.

**W3 — Decisions and evidence are structurally present, substantively empty.**
Repos containing 15+ real ADRs (StayOS, per `DECISION_REGISTRY`) and a 1,109-word "FINAL DECISION" document yield decision entries with **no decision text** ("Decision: —"). The single most valuable class of institutional knowledge — *why things are the way they are* — is discovered, ranked, indexed… and never extracted.

**W4 — Systematic duplication (~25–30% of package bytes, per the internal validation).**
Same config files embedded twice in full; dependencies in 3 places; mission/vision/architecture sentences in 4 files each; TECH_STACK/PROJECT_SUMMARY subsets of AI_CONTEXT; 143 near-identical empty template-shell rows consuming ~38% of the largest package. Every duplicated token is context Claude cannot spend on the repository.

**W5 — No synthesis, no authority, no recency.**
`eunoia-platform` contains five architecture documents (all scored 100) and four generations of investor material including directly contradictory verdicts ("NO - Do not present this" vs. "GO WITH CONDITIONS"). The package surfaces all of them side by side, undifferentiated. Claude is handed the raw contradiction and left to guess which document is current. A package is supposed to *resolve* exactly this.

**W6 — One template for every repo type.**
A documentation-only governance repo (Portfolio-OS) is forced through a software-project template: "Primary Language: Unknown," a tech-stack table of nothing, and governance charters shredded into a fake domain model. The template describes what the tool looks for, not what the repository is.

**W7 — Score saturation.** Nearly everything scores 87–100. A ranking in which 13 documents tie at 100 ranks nothing.

**W8 — Content safety gaps.** Demo credentials (email + plaintext password) are extracted into `DOMAIN_MODEL.md`. Text is truncated mid-sentence at fixed character limits. `node_modules/` appears in directory listings.

**W9 — No consumption contract.** Files end with "see 11 other files for details" but there is no instruction telling Claude *how to use the package*: what is authoritative, what is index, what to trust at which confidence, when to say "not in package." The package is an inventory, not an orientation.

---

## 4. Honest verdict against the product goal

| Question class | Can Claude answer from the current package? |
| --- | --- |
| "What is this project and what stack does it use?" | ✅ Yes, reliably |
| "What are its dependencies / git state / file layout?" | ✅ Yes |
| "What documentation exists and where?" | ✅ Yes (with noise) |
| "How does the system actually work — data model, API, flows?" | ❌ No |
| "Why was X decided? What were the alternatives?" | ❌ No (decisions are titles) |
| "What is the *current* truth when documents conflict?" | ❌ No |
| "Help me modify / debug / extend this code" | ❌ No |

The product today is a **repository inventory with a knowledge-extraction façade**. It delivers roughly the first 20% of the goal (identity, stack, map) at high fidelity, and simulates the remaining 80% (comprehension, decisions, evidence, domain) with structurally correct but substantively empty or wrong artifacts. The internal validation report reached the same conclusion independently, which raises confidence in this assessment.

**Confidence: High** for every weakness above (each observed directly in ≥2 samples). **Assumption flagged:** I have not run a live Fable 5 comprehension test on a package; the question-class table is an evaluated inference from package contents, not a measured result.

---
*End of 01_CURRENT_PRODUCT_MODEL.md*
