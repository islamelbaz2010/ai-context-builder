# AI Package Generator — Real-World Validation Report

**Validation date:** 2026-07-17  
**Generator:** `ai-context-builder` AI Package Generator (`package_spec: 1.0`)  
**Validator role:** Lead AI Package Validation Engineer  
**Scope:** Product and Execution Contract validation on six selected Eunoia repositories.  
**Generated packages:** `generated/ai-package-validation/`

---

## Executive Summary

The new AI Package Generator successfully produced the correct file set (`PROJECT_BRIEF.md`, `SYSTEM_MAP.md`, `DECISIONS.md`, `SOURCE_INDEX.md`, `MANIFEST.json`) on all six repositories and stopped emitting legacy artifacts (`AI_CONTEXT.md`, `PROJECT_SUMMARY.md`, `FILE_TREE.md`, `IMPORTANT_FILES.md`, `DEPENDENCIES.md`, `TECH_STACK.md`, `COMPANY_INDEX.md`, `CROSS_PROJECT_MAP.md`, `CLAUDE_PROJECT_READY`).

However, **the generator is not yet ready to replace the legacy AI_READY generator for production usage** because it contains **one P0 defect** (template content emitted as a real decision record), multiple **P1 contract violations** (token budgets exceeded, repo-type misclassification, decision records missing, confidence labels misapplied), and several **P2/P3 quality gaps** in synthesis and evidence mapping.

**Bottom line:** the package *format* is correct, but the *content confidence* and *contract fidelity* need hardening before production use.

---

## Validation Method

For each repository the generator was invoked with:

```python
from ai_context_builder.config.settings import Settings
from ai_context_builder.application.orchestrator import Orchestrator

settings = Settings()
settings.scan.parallel_workers = 4
orchestrator = Orchestrator(settings)
orchestrator.run(scan_root=<repo_root>, output_dir=<generated/ai-package-validation/<name>>)
```

Generated outputs were then scored against the Product/Execution Contract criteria:

- **Understanding quality:** can a reader understand what the project does from the package?
- **Evidence quality:** are claims backed by source paths, file names, or extracted data?
- **Decision quality:** are decisions real ADRs or placeholders?
- **System comprehension:** does `SYSTEM_MAP.md` reflect actual modules, data model, interfaces, and flows?
- **Token efficiency:** do files stay within their declared budgets?
- **Duplication:** is the single-home law respected?
- **Hallucination risk:** are template/placeholder/inferred claims labelled and not promoted as fact?
- **Missing knowledge:** are gaps declared with source or inferred absent?
- **Production readiness:** can the package be used as a substitute for the repo?

---

## 1. 00-Eunoia-Investor-Package

**Repo type detected:** `doc_corpus`  
**Files generated:** `PROJECT_BRIEF.md`, `SOURCE_INDEX.md`, `DECISIONS.md`, `MANIFEST.json`  
**System map:** correctly skipped for doc corpus  
**Package path:** `generated/ai-package-validation/00-Eunoia-Investor-Package/00-Eunoia-Investor-Package/`

| Criterion | Score | Notes |
|-----------|-------|-------|
| Overall | 62 | Correct package shape, but token contract violated and decisions missing. |
| Understanding | 65 | Mission is extracted from `01-Company/02_VISION.md`, but `What it does` repeats the same text. |
| Evidence | 60 | Source paths are cited, but `Primary language: Unknown` and `Ground Truth` is thin. |
| Decision | 15 | `DECISIONS.md` is empty (5 lines, 17 tokens). Decision documents exist but are not extracted. |
| System comprehension | N/A | Doc corpus — `Authority Map` correctly redirects to `SOURCE_INDEX.md`. |
| Token efficiency | 45 | `SOURCE_INDEX.md` is **1,173 / 1,000** tokens, over budget for a small doc corpus. |
| Duplication | 60 | `Purpose` and `What it does` are almost identical. |
| Hallucination risk | 80 | No false claims; missing data is declared. |
| Missing knowledge | 55 | `Known Gaps` only reports "No roadmap"; ignores missing architecture/dependencies. |
| Production readiness | 50 | Usable as a high-level index, but not a substitute for the corpus. |

**Key observations**

- `SOURCE_INDEX.md` is over the 1,000-token small-doc-corpus budget by ~17%. The tree and document index are not being compressed/truncated.
- `Known Gaps` is too generic; it does not use the categorized knowledge docs that are actually listed in `SOURCE_INDEX.md`.

---

## 2. 00-Eunoia-Portfolio-OS

**Repo type detected:** `doc_corpus`  
**Files generated:** `PROJECT_BRIEF.md`, `SOURCE_INDEX.md`, `DECISIONS.md`, `MANIFEST.json`  
**System map:** correctly skipped for doc corpus  
**Package path:** `generated/ai-package-validation/00-Eunoia-Portfolio-OS/00-Eunoia-Portfolio-OS/`

| Criterion | Score | Notes |
|-----------|-------|-------|
| Overall | 60 | Similar to Investor Package, with a slightly better purpose extraction. |
| Understanding | 70 | Purpose comes from README and is readable. |
| Evidence | 65 | Source paths present; `What it does` correctly cites `README.md`. |
| Decision | 15 | `DECISIONS.md` is empty. |
| System comprehension | N/A | `Authority Map` is correct. |
| Token efficiency | 40 | `SOURCE_INDEX.md` is **1,338 / 1,000**, 34% over budget. |
| Duplication | 65 | `Purpose` and `What it does` share the same README paragraph. |
| Hallucination risk | 85 | No invented claims. |
| Missing knowledge | 55 | Generic gap list; does not reference existing governance docs. |
| Production readiness | 50 | Package summarises governance intent, but omits the decisions that shape it. |

---

## 3. 01-Eunoia-Platform (`eunoia-platform`)

**Repo type detected:** `data_content` *(expected: `product_service`)*  
**Files generated:** `PROJECT_BRIEF.md`, `SYSTEM_MAP.md`, `DECISIONS.md`, `SOURCE_INDEX.md`, `MANIFEST.json`  
**Package path:** `generated/ai-package-validation/01-Eunoia-Platform/eunoia-platform/`

| Criterion | Score | Notes |
|-----------|-------|-------|
| Overall | 58 | Strong ground truth, but repo-type mislabel, empty decisions, and shallow system map. |
| Understanding | 70 | README-driven purpose and architecture snippet are clear. |
| Evidence | 75 | Tech stack, dependencies, and git branch are accurate. |
| Decision | 10 | `DECISIONS.md` is empty (`# Decisions\n\n## Current Entries\n\n`). ADR-like docs exist in `Investor Package/` and `audit/` but are not extracted. |
| System comprehension | 55 | Module map lists directories; interface surface lists route files; `Critical Flows` and `Data Model` are generic placeholders. |
| Token efficiency | 90 | All files within budget (`SOURCE_INDEX` 1,968 / 2,500). |
| Duplication | 60 | `What it does` overlaps `Purpose`. |
| Hallucination risk | 70 | `How it works` marks a generic architecture sentence with 🟢 High, which overstates certainty. |
| Missing knowledge | 50 | `Known Gaps` ignores the build/test failures that are documented in `INVESTOR_RISKS.md`. |
| Production readiness | 55 | Could help Claude navigate, but does not yet explain how the platform actually works. |

**Key observations**

- Repository is a Next.js/SaaS product but is classified as `data_content`. This does not currently change the emitted files, but it weakens the trust signal and may affect downstream portfolio aggregation.
- `SOURCE_INDEX.md` contains a 4-level deep tree (`app/` → `app/(auth)/` → `app/(auth)/forgot-password/`), violating the spec’s depth ≤ 3 rule.
- `Ground Truth` major dependencies includes only the first 10 from `package.json`; no `devDependencies` or backend packages are shown.

---

## 4. 02-Eunoia-AI-OS (`eunoia-ai-os-platform`)

**Repo type detected:** `data_content` *(expected: `product_service` / `library`)*  
**Files generated:** `PROJECT_BRIEF.md`, `SYSTEM_MAP.md`, `DECISIONS.md`, `SOURCE_INDEX.md`, `MANIFEST.json`  
**Package path:** `generated/ai-package-validation/eunoia-ai-os-platform/eunoia-ai-os-platform/`

| Criterion | Score | Notes |
|-----------|-------|-------|
| Overall | 55 | Same shape issues as 01-Eunoia-Platform, but `SOURCE_INDEX` is severely over budget. |
| Understanding | 70 | Purpose from README is concise and accurate. |
| Evidence | 70 | Good ground truth on TypeScript stack, Supabase, Docker, GitHub Actions. |
| Decision | 10 | `DECISIONS.md` is empty. |
| System comprehension | 55 | Module map is directory-driven; `Data Model` just lists candidate files; `Critical Flows` is generic. |
| Token efficiency | 35 | `SOURCE_INDEX.md` is **8,499 / 4,000** tokens, ~112% over budget for a large project. |
| Duplication | 60 | Purpose vs. `What it does` overlap. |
| Hallucination risk | 70 | `How it works` claims a billing system scope with 🟢 High from one architecture doc, which is over-confident for a large repo. |
| Missing knowledge | 50 | `Known Gaps` only reports roadmap; ignores the metrics/observability scope in `docs/ops/`. |
| Production readiness | 50 | Budget overrun alone disqualifies it from the product contract. |

---

## 5. 03-Eunoia-Media-OS (`eunoia-video-production`)

**Repo type detected:** `product_service`  
**Files generated:** `PROJECT_BRIEF.md`, `SYSTEM_MAP.md`, `DECISIONS.md`, `SOURCE_INDEX.md`, `MANIFEST.json`  
**Package path:** `generated/ai-package-validation/03-Eunoia-Media-OS/eunoia-video-production/`

| Criterion | Score | Notes |
|-----------|-------|-------|
| Overall | 50 | Correct repo-type, but token contract broken and decision record is poor. |
| Understanding | 75 | `What it does` from `docs/investor-demo/01_PRODUCT_VISION.md` is strong. |
| Evidence | 70 | `How it works` cites architecture docs. |
| Decision | 25 | One decision extracted, but **context/alternatives/consequence fields are marked `_Not stated in source._` yet labelled 🟢 High** — a confidence-label contract violation. |
| System comprehension | 60 | Module map and interface surface are reasonable; `Critical Flows` is generic template text. |
| Token efficiency | 40 | `SOURCE_INDEX.md` is **6,726 / 4,000** tokens, 68% over budget. |
| Duplication | 65 | Minor overlap between `Purpose` and `What it does`. |
| Hallucination risk | 45 | No invented facts, but **confidence labels are not justified** — the only real hallucination risk is over-trust. |
| Missing knowledge | 55 | `Known Gaps` still generic. |
| Production readiness | 50 | Decision confidence bug undermines trust in the whole package. |

---

## 6. StayOS

**Repo type detected:** `data_content` *(expected: `product_service`)*  
**Files generated:** `PROJECT_BRIEF.md`, `SYSTEM_MAP.md`, `DECISIONS.md`, `SOURCE_INDEX.md`, `MANIFEST.json`  
**Package path:** `generated/ai-package-validation/StayOS/StayOS/`

| Criterion | Score | Notes |
|-----------|-------|-------|
| Overall | 42 | Best decision extraction, but contains a **P0 template-ADR hallucination** and major token overrun. |
| Understanding | 70 | Mission from `PROJECT_VISION.md` is clear. |
| Evidence | 65 | Ground truth captures FastAPI + Next.js stack, dependencies, Docker. |
| Decision | 30 | One valid revenue-model decision from `DECISION_LOG.md`; **one template ADR (`ADR-XXXX: [Decision Title]`) is emitted as a real decision** from `docs/architecture/adr/ADR-template.md`. |
| System comprehension | 55 | Module map and data model file list are helpful; `Critical Flows` is generic. |
| Token efficiency | 35 | `SOURCE_INDEX.md` is **4,731 / 2,500** tokens, 89% over budget. |
| Duplication | 50 | `Purpose` vs. `What it does` duplication; `Current State` repeats phase table already in `PROJECT_VISION.md`. |
| Hallucination risk | 35 | **Template ADR promoted as fact** is a direct Product Contract violation. |
| Missing knowledge | 45 | `Known Gaps` says "No roadmap or priorities documented" while the package itself extracted a phase table. |
| Production readiness | 40 | Not usable until template filtering and budget enforcement are fixed. |

**Key observations**

- `DependencySet` parsing produced malformed dependency names `uvicornstandard` and `sqlalchemyasyncio` from `uvicorn[standard]` and `sqlalchemy[asyncio]` extra specifiers.
- The `SOURCE_INDEX.md` document index contains 17 bracket placeholders (`[...]`), showing the markdown parser is including table-of-contents / link fragments.

---

## Cross-Project Observations

### What improved vs. legacy AI_READY

- **Package shape is correct.** Only the six specified files are emitted per project; no `AI_CONTEXT.md`, `PROJECT_SUMMARY.md`, `TECH_STACK.md`, `DECISIONS.md` duplicates, `CROSS_PROJECT_MAP.md`, `COMPANY_INDEX.md`, or `CLAUDE_PROJECT_READY` artifacts.
- **Size discipline is partially working.** `PROJECT_BRIEF.md` and `SYSTEM_MAP.md` stay well within budgets. The small-project package is 4 files / ~3 KB instead of 12 files / ~30 KB.
- **Ground truth is strong.** Primary language, frameworks, package managers, and major dependencies are extracted correctly from `package.json`, `requirements.txt`, and `pyproject.toml`.
- **Confidence labels are defined** in the consumption contract and applied in `PROJECT_BRIEF.md`.

### Most common failures

1. **SOURCE_INDEX token budgets are exceeded** in 4/6 projects (Investor, Portfolio, Media-OS, AI-OS, StayOS — actually 5 if counting the 1,173 case). Root cause: the annotated tree and document index are not truncated/compressed to the size-profile ceiling.
2. **Repo-type classifier is wrong** for 3/6 code projects (`01-Eunoia-Platform`, `eunoia-ai-os-platform`, `StayOS` all labelled `data_content`). Root cause: the heuristic over-weights the presence of `.md`/`.sql`/`.csv` files and does not sufficiently reward `package.json`, `requirements.txt`, runnable source, and route files.
3. **Decision extraction is broken.** Four of six projects produced an empty `DECISIONS.md`. The extractor fails to find ADR-style files unless they match an exact `DECISION_LOG.md` filename. When it does find content, it does not filter template/placeholder ADRs and assigns 🟢 High confidence to records with missing fields.
4. **SYSTEM_MAP synthesis is shallow.** `Critical Flows` is a two-item template for every project; `Data Model` lists candidate files but does not parse Prisma schemas, SQL DDL, or TypeScript interfaces; `Interface Surface` only reports file paths, not method signatures or OpenAPI specs.
5. **PROJECT_BRIEF duplication.** `Purpose` and `What it does` frequently contain the same README/VISION paragraph.
6. **Known Gaps are generic.** The generator does not cross-reference the document index it already built; it repeats a static list.

---

## Priority Bug List

### P0 — Blocking production

| # | Defect | Affected generator | Specification violated | Evidence | Recommended implementation |
|---|--------|-------------------|------------------------|----------|---------------------------|
| 1 | **Template ADR emitted as a real decision** in StayOS `DECISIONS.md` (`ADR-XXXX: [Decision Title]`). | `DecisionsGenerator` | Product Contract: "Never promote template content as fact"; Execution Contract: decision records must be evidence-backed. | `generated/ai-package-validation/StayOS/StayOS/DECISIONS.md` lines 27-44 cite `docs/architecture/adr/ADR-template.md` and contain bracket placeholders. | Add a template detector that rejects decision records containing placeholder tokens (`[Decision Title]`, `[The decision we made]`, `[Background and problem statement]`) or labels them as `draft/template` and omits them. |
| 2 | **🟢 High confidence assigned to records whose context/alternatives/consequence are `_Not stated in source._`** in `03-Eunoia-Media-OS`. | `DecisionsGenerator` | Execution Contract: "Confidence labels must be justified by evidence." | `generated/ai-package-validation/03-Eunoia-Media-OS/eunoia-video-production/DECISIONS.md` lines 7-22. | If any required ADR field is missing, set confidence to `🟡 Medium` (doc-derived) or `🔴 Low` (inferred), never `🟢`. |

### P1 — Major contract violation

| # | Defect | Affected generator | Specification violated | Evidence | Recommended implementation |
|---|--------|-------------------|------------------------|----------|---------------------------|
| 3 | **SOURCE_INDEX token budget exceeded** on 5/6 projects. | `SourceIndexGenerator` | Execution Contract: "Token budgets per size profile are absolute." | Manifest `per_file_tokens`: Investor 1,173/1,000; Portfolio 1,338/1,000; Media-OS 6,726/4,000; AI-OS 8,499/4,000; StayOS 4,731/2,500. | Implement per-size-profile truncation: keep tree depth ≤ 3, cap document index to top-N authoritative docs, and omit non-knowledge file types before the budget is exceeded. |
| 4 | **Repo type misclassification** for `01-Eunoia-Platform`, `eunoia-ai-os-platform`, and `StayOS`. | `package_utils.classify_repo` | Product Contract: "repo_type must reflect the dominant purpose of the repository." | Manifests show `repo_type: data_content` for Next.js/FastAPI products. | Revise classifier to prioritize runnable code artifacts (`package.json` + `src/app/`, `requirements.txt` + `main.py`) and downgrade `data_content` to a fallback when no framework/package manager is found. |
| 5 | **DECISIONS.md empty** for 4/6 projects despite ADR/decision files existing. | `DecisionsGenerator` / knowledge extraction | Execution Contract: "Extract decision records from ADRs, decision logs, and architecture docs." | `01-Eunoia-Platform`, `eunoia-ai-os-platform`, Investor, Portfolio all produce empty decisions. | Broaden decision source discovery to files matching `*DECISION*`, `*ADR*`, `*decision*`, `*architecture*`; parse status headers; extract a plain decision statement. |
| 6 | **Source Index tree depth exceeds 3** in `01-Eunoia-Platform`. | `SourceIndexGenerator` | Execution Contract: "Annotated directory tree, depth ≤ 3." | Tree shows `app/(auth)/forgot-password/` (4 levels). | Cap tree rendering at depth 3 and compress deeper levels into a single annotated entry. |
| 7 | **Dependency parser strips extras**, producing names like `uvicornstandard` and `sqlalchemyasyncio` in StayOS. | dependency parser | Execution Contract: dependencies must be "full pin list, exact name and version." | `PROJECT_BRIEF.md` and `MANIFEST.json` list `uvicornstandard (*)` and `sqlalchemyasyncio (*)` from `pyproject.toml`. | Preserve package name and extras separately; do not concatenate name with extra slug. |

### P2 — Quality / synthesis gaps

| # | Defect | Affected generator | Specification violated | Evidence | Recommended implementation |
|---|--------|-------------------|------------------------|----------|---------------------------|
| 8 | **SYSTEM_MAP `Critical Flows` is generic** for every project. | `SystemMapGenerator` | Product Contract: "One reconciled statement per critical flow, grounded in code or docs." | Identical "Content ingestion" and "Development / test" flows across all projects. | Derive critical flows from route handlers, service entry points, and README architecture sections; emit only evidence-backed flows. |
| 9 | **PROJECT_BRIEF `Purpose` and `What it does` overlap** across all projects. | `ProjectBriefGenerator` | Product Contract: "Single-home law — each fact in exactly one place." | Both sections pull from the same README/VISION paragraph. | Use `Purpose` as one-line identity and `What it does` as the expanded narrative; suppress duplication. |
| 10 | **`Known Gaps` does not use the document index** it just built. | `ProjectBriefGenerator` | Product Contract: "Unknown claims are declared gaps with a source path." | `Known Gaps` is always a static 4-item list (mission, architecture, decisions, roadmap). | Cross-reference `SOURCE_INDEX.md` categories and emit only gaps that are actually missing for the repo type. |
| 11 | **Evidence pointers are file paths only**, no stable IDs or line ranges. | all markdown generators | Execution Contract: "Evidence mapping." | All sources are `<filename>` or `README.md (date)`. | Add excerpt-level evidence tokens (e.g., file + start line + hash) for verifiable claims. |

### P3 — Polish

| # | Defect | Affected generator | Specification violated | Evidence | Recommended implementation |
|---|--------|-------------------|------------------------|----------|---------------------------|
| 12 | **Doc-corpus projects report `Primary language: Unknown`.** | `ProjectBriefGenerator` | Product Contract: calibrated ignorance should omit irrelevant fields. | Investor and Portfolio ground truth list `Unknown`. | Omit language/ground-truth for `RepoType.DOC_CORPUS` packages. |
| 13 | **PORTFOLIO_BRIEF.md not generated** because each scan root produced one project. | `Orchestrator` | Not strictly applicable unless monorepo root should contain multiple projects. | No multi-project output observed. | Evaluate whether the selected roots are true monorepos; if so, the scanner should surface multiple subprojects. |

---

## Recommended Sprint 2 Implementation Order

1. **P0: Decision template/placeholder filtering and confidence calibration.** Merge this first; it is the only true production blocker.
2. **P1: Enforce SOURCE_INDEX token budgets and tree depth ≤ 3.** This affects 5/6 packages.
3. **P1: Fix `repo_type` classification.** This improves trust and downstream portfolio aggregation.
4. **P1: Broaden and harden ADR/decision extraction.** Raise decision coverage from 2/6 to ≥5/6 projects.
5. **P1: Fix dependency extra parsing** (`uvicorn[standard]` → name `uvicorn`, extras `standard`).
6. **P2: Replace generic `SYSTEM_MAP` critical flows** with evidence-derived flows.
7. **P2: Deduplicate `PROJECT_BRIEF` purpose narrative and derive `Known Gaps` from `SOURCE_INDEX`.**
8. **P2: Add stable evidence pointers** (file + excerpt id) to synthesized claims.
9. **P3: Suppress irrelevant ground-truth fields for doc-corpus packages.**

---

## Production-Readiness Verdict

**The AI Package Generator is not ready to replace the legacy AI_READY generator for production usage.**

**Blockers:**

- P0: Template content promoted as a real decision in StayOS.
- P0: High confidence assigned to missing evidence in `03-Eunoia-Media-OS`.
- P1: Token budgets violated by `SOURCE_INDEX.md` in the majority of projects.
- P1: Wrong `repo_type` classification for three repositories.
- P1: Decision records missing in four repositories.

Once **all P0 and P1 issues** above are resolved and the remaining items are **P2/P3**, the generator should be re-validated on these same six repositories. If the re-validation shows budget compliance, correct repo types, no template hallucinations, and decision coverage ≥ 80%, it can be approved to replace the legacy `AI_READY` generator.

---

## Generated AI Package Locations

| Repository | Generated package directory |
|------------|----------------------------|
| `00-Eunoia-Investor-Package` | `generated/ai-package-validation/00-Eunoia-Investor-Package/00-Eunoia-Investor-Package/` |
| `00-Eunoia-Portfolio-OS` | `generated/ai-package-validation/00-Eunoia-Portfolio-OS/00-Eunoia-Portfolio-OS/` |
| `01-Eunoia-Platform` | `generated/ai-package-validation/01-Eunoia-Platform/eunoia-platform/` |
| `02-Eunoia-AI-OS` | `generated/ai-package-validation/eunoia-ai-os-platform/eunoia-ai-os-platform/` |
| `03-Eunoia-Media-OS` | `generated/ai-package-validation/03-Eunoia-Media-OS/eunoia-video-production/` |
| `StayOS` | `generated/ai-package-validation/StayOS/StayOS/` |

Each directory contains the generated `MANIFEST.json`, `PROJECT_BRIEF.md`, `SOURCE_INDEX.md`, `DECISIONS.md`, and (for code projects) `SYSTEM_MAP.md`, plus the per-project context zip in the parent validation directory.
