# 01 — Root Cause Analysis

## Scope

Packages reviewed:

- `StayOS_context.zip` (unzipped: `generated/ai-package-validation/StayOS/StayOS/`)
- `eunoia-ai-os-platform_context.zip` (unzipped: `generated/ai-package-validation/eunoia-ai-os-platform/eunoia-ai-os-platform/`)

Reference input: `REAL_WORLD_VALIDATION_REPORT.md`

For every defect below, the label is one of:

- **TEMPLATE LEAK** — a placeholder or template string was emitted as if it were repository fact.
- **OVERCONFIDENT** — a confidence label is stronger than the evidence shown.
- **UNSUPPORTED** — a generated statement cannot be traced to any source file.
- **HALLUCINATION** — the generator invented information not present in the repository.
- **MISSED KNOWLEDGE** — the repository contained relevant information that was not extracted.
- **DUPLICATE** — the same fact appears in more than one section.
- **SYNTHESIS LOSS** — extraction succeeded but the generator distorted the content while composing the output.

Primary root-cause category (one only):

- **A — Knowledge Extraction** (`application/knowledge/extractor.py`)
- **B — Evidence Collection** (`application/detectors/*`, dependency parsing, tech-stack detection)
- **C — Repository Scanner** (file discovery, repo-type classification)
- **D — Decision Extraction** (ADR/decision-log parsing)
- **E — Package Synthesis** (markdown generator composition)
- **F — Prompt Construction** (not applicable here; no LLM prompts are used)
- **G — Generator Logic** (budget enforcement, section ordering, template filtering)
- **H — Package Specification** (spec ambiguity or contradiction)

---

## P0 — Production blockers

### P0-1. StayOS `DECISIONS.md` emits a template ADR as a real decision

| Field | Value |
|-------|-------|
| **Issue** | `ADR-XXXX: [Decision Title]` is written to `DECISIONS.md` with `[The decision we made...]`, `[Background and problem statement...]`, and `[Alternative Name]` placeholders. |
| **Label** | **TEMPLATE LEAK** + **HALLUCINATION** |
| **Severity** | P0 |
| **Primary root cause** | **D — Decision Extraction** |
| **Source (generated)** | `StayOS/DECISIONS.md` lines 27–44. Source field: `docs/architecture/adr/ADR-template.md`. |
| **Source (repo)** | `StayOS/docs/architecture/adr/ADR-template.md` is a literal boilerplate (`# ADR-XXXX: [Decision Title]`, `## Context [Background...]`, etc.). |
| **Evidence** | Generated decision string contains the literal placeholder sentence `[The decision we made. A clear statement of the decision in one or two sentences.]` and source attribution to the template file. |
| **Expected behavior** | A file with `template` in its name, `XXXX` in its title, or bracketed placeholder tokens should not produce a `DecisionRecord`; if it is kept, the `DECISIONS.md` generator must refuse to emit records whose `decision` field consists of template text. |
| **Material impact** | A consumer would treat the placeholder as an actual architectural decision, corrupting reasoning about the project. |

---

## P1 — Major contract / correctness failures

### P1-2. eunoia-ai-os-platform `PROJECT_BRIEF.md` misstates the product purpose as “KPI definitions…”

| Field | Value |
|-------|-------|
| **Issue** | Both `Purpose:` and `What it does` describe the repository as `KPI definitions, reporting structures, and performance metric frameworks`, contradicting the actual README and all project docs. |
| **Label** | **HALLUCINATION** |
| **Severity** | P1 |
| **Primary root cause** | **A — Knowledge Extraction** |
| **Source (generated)** | `eunoia-ai-os-platform/PROJECT_BRIEF.md` lines 13, 19. |
| **Source (repo)** | `README.md` lines 3–4: `AI Operating System for hotels, resorts, hospitality groups, and diving centers across Egypt, the UAE, and Saudi Arabia.` The generated phrase matches the first sentence of nested demo pack analytics `README.md` files (`knowledge/packs/demo-enterprise-v1/*/analytics/README.md`). |
| **Evidence** | The generated package cites `README.md` as the source, but the root `README.md` does not contain the emitted text. The matching text appears in nested data-pack `README` files that were mis-prioritised as the mission source. |
| **Expected behavior** | Mission extraction should prefer the root `README.md` or a document explicitly categorized as `vision`/`mission` over arbitrary nested `README` files inside demo data packs. |
| **Material impact** | The package fundamentally misidentifies what the application does; downstream Fable reasoning would be about analytics dashboards, not a hospitality operating system. |

### P1-3. eunoia-ai-os-platform `DECISIONS.md` is empty despite a dedicated `docs/17_DECISIONS.md` ADR file

| Field | Value |
|-------|-------|
| **Issue** | `DECISIONS.md` contains only the header and `## Current Entries`; no decision records are produced. |
| **Label** | **MISSED KNOWLEDGE** |
| **Severity** | P1 |
| **Primary root cause** | **D — Decision Extraction** |
| **Source (generated)** | `eunoia-ai-os-platform/DECISIONS.md` lines 1–6. |
| **Source (repo)** | `docs/17_DECISIONS.md` contains 7+ structured ADRs (`## ADR-001: Next.js 16 App Router`, `**Decision**:`, `**Why**:`, `**Consequence**:`, `**Alternatives considered**:`). `SOURCE_INDEX.md` (generated) correctly categorizes this file as `decision` (line 162). |
| **Evidence** | The extractor recognizes `17 — Architecture Decision Records` as the file title but does not split the subsequent `## ADR-###` sections into separate `DecisionRecord` objects; `_parse_adr` returns a single record with an empty `decision` field, which the generator then drops. |
| **Expected behavior** | A decision-log file containing multiple `## ADR-###` sections should emit one decision per ADR section. |
| **Material impact** | The package hides the entire architecture decision history of the platform. |

### P1-4. Both packages exceed `SOURCE_INDEX.md` token budgets

| Field | Value |
|-------|-------|
| **Issue** | `SOURCE_INDEX.md` token counts are higher than declared budgets. |
| **Label** | **UNSUPPORTED** (contract violation, not a factual claim) |
| **Severity** | P1 |
| **Primary root cause** | **G — Generator Logic** |
| **Source (generated)** | `eunoia-ai-os-platform/SOURCE_INDEX.md` header `<!-- tokens: 8490 / budget 4000 -->`; `StayOS/SOURCE_INDEX.md` header `<!-- tokens: 4722 / budget 2500 -->`. |
| **Source (repo)** | N/A — this is a generator output contract failure. |
| **Evidence** | The generator builds the full annotated tree and full document index before computing the token header; it never truncates or compresses the body to fit the budget. |
| **Expected behavior** | A file whose measured tokens exceed the budget must be truncated, ranked, or summarized until it fits the ceiling declared by the spec. |
| **Material impact** | Consumers relying on budget guarantees will receive oversized context; the package cannot be used where token budgets are hard constraints. |

### P1-5. Both repositories are misclassified as `data_content`

| Field | Value |
|-------|-------|
| **Issue** | `RepoType` is `data_content` for StayOS (FastAPI + Next.js marketplace) and eunoia-ai-os-platform (Next.js + Supabase hospitality OS). |
| **Label** | **HALLUCINATION** |
| **Severity** | P1 |
| **Primary root cause** | **C — Repository Scanner** |
| **Source (generated)** | `StayOS/MANIFEST.json` line 6; `eunoia-ai-os-platform/MANIFEST.json` line 6. |
| **Source (repo)** | Both repositories contain `package.json`, `src/app/`, Next.js/React route files, and Python/FastAPI backend code; they are products, not data corpora. `package_utils.py` `_is_data_content_repo` counts `.md`/`.json`/`.csv` files and finds more than code files. |
| **Evidence** | `eunoia-ai-os-platform` has 134 `.ts` + 81 `.tsx` files and a `package.json` with `next` and `react`; `StayOS` has `apps/web/`, `src/app/main.py`, `alembic`, `docker-compose.yml`. The manifest evidence string is `Repository contains mostly data files and few source-code files`, which is false. |
| **Expected behavior** | Product/service classification should take precedence when executable code and a framework manifest are present, even if documentation and JSON assets outnumber source files. |
| **Material impact** | The package profile is wrong; it may trigger doc-corpus-only output paths and mislead downstream consumers about project type. |

### P1-6. `DECISIONS.md` assigns 🟢 High confidence to a record with missing fields

| Field | Value |
|-------|-------|
| **Issue** | `03-Eunoia-Media-OS/eunoia-video-production/DECISIONS.md` (also observed in the validation corpus) marks a decision as 🟢 High while `Context`, `Alternatives`, and `Consequence` are `_Not stated in source._`. The same pattern applies to StayOS records whose `Date` is missing. |
| **Label** | **OVERCONFIDENT** |
| **Severity** | P1 |
| **Primary root cause** | **D — Decision Extraction** |
| **Source (generated)** | `StayOS/DECISIONS.md` line 22 (`Date: _Not stated in source._` + `Confidence: 🟢 High`); validation report for `eunoia-video-production` shows all three ADR body fields as `_Not stated in source._` with 🟢 High. |
| **Source (repo)** | `StayOS/DECISION_LOG.md` line 42 contains `**Date**: 2026-07-13` under `### DEC-001`; the extractor did not capture it. |
| **Evidence** | `decisions_generator.py` `_badge()` trusts `decision.confidence` set by `_parse_adr()`; `_parse_adr()` sets `ConfidenceLevel.HIGH` whenever a `decision` string is non-empty, regardless of whether required fields (`context`, `alternatives`, `consequence`, `date`) are present. |
| **Expected behavior** | Missing required ADR fields should downgrade confidence to 🟡 Medium or 🔴 Low; High is only justified when all core fields are extracted. |
| **Material impact** | A High-confidence record with missing context trains the consumer to trust incomplete information, eroding the confidence-label contract. |

---

## P2 — Quality / synthesis failures

### P2-7. `PROJECT_BRIEF.md` `Purpose` and `What it does` are duplicated

| Field | Value |
|-------|-------|
| **Issue** | `Purpose` and `What it does` often contain the same sentence, violating the single-home rule. |
| **Label** | **DUPLICATE** |
| **Severity** | P2 |
| **Primary root cause** | **E — Package Synthesis** |
| **Source (generated)** | `StayOS/PROJECT_BRIEF.md` lines 13 and 19; `eunoia-ai-os-platform/PROJECT_BRIEF.md` lines 13 and 19. |
| **Source (repo)** | N/A — this is a generator composition problem. |
| **Evidence** | `_purpose()` and `_what_it_does()` both draw from `kc.mission` or the same README paragraph; when `kc.mission` exists the two sections differ only by length and a confidence badge. |
| **Expected behavior** | `Purpose` should be a one-line identity; `What it does` should expand with business context, user, and value, or be omitted if it adds no new information. |
| **Material impact** | Wastes token budget on redundant text and trains consumers to expect duplicated content. |

### P2-8. `PROJECT_BRIEF.md` `Known Gaps` claims “No roadmap or priorities documented” when roadmaps exist

| Field | Value |
|-------|-------|
| **Issue** | `Known Gaps` emits a static list and asserts missing roadmap/priorities even though both repositories contain `ROADMAP.md`, `docs/15_ROADMAP.md` / `docs/phase--1/reports/19_EXECUTION_ORDER.md`, and extracted phase tables. |
| **Label** | **UNSUPPORTED** / **HALLUCINATION** |
| **Severity** | P2 |
| **Primary root cause** | **E — Package Synthesis** |
| **Source (generated)** | `StayOS/PROJECT_BRIEF.md` line 66; `eunoia-ai-os-platform/PROJECT_BRIEF.md` line 58. |
| **Source (repo)** | `StayOS/ROADMAP.md` exists; `eunoia-ai-os-platform/docs/15_ROADMAP.md` is listed in `SOURCE_INDEX.md` as `roadmap` category. `StayOS/PROJECT_BRIEF.md` `Current State` already contains a phase table extracted from `PROJECT_VISION.md`. |
| **Evidence** | `_known_gaps()` in `project_brief_generator.py` checks `kc.next_priorities` and `kc.roadmap` fields, not the existence of roadmap documents in the generated `SOURCE_INDEX.md`. It never cross-references its own document index. |
| **Expected behavior** | `Known Gaps` should be derived from the document index produced for the same package; if a roadmap doc is indexed, the gap should not be reported. |
| **Material impact** | Consumers are told the project has no roadmap, which is false, undermining the package’s authority. |

### P2-9. `SYSTEM_MAP.md` `Critical Flows` are hard-coded, not evidence-derived

| Field | Value |
|-------|-------|
| **Issue** | Both packages list the same two flows: `Content ingestion` and `Development / test`, regardless of actual project functionality. |
| **Label** | **HALLUCINATION** |
| **Severity** | P2 |
| **Primary root cause** | **G — Generator Logic** |
| **Source (generated)** | `StayOS/SYSTEM_MAP.md` lines 37–38; `eunoia-ai-os-platform/SYSTEM_MAP.md` lines 48–49. |
| **Source (repo)** | N/A — the text is not extracted from any repo file. |
| **Evidence** | `system_map_generator.py` emits the same fallback flows for every repository; the phrase `Content ingestion` is inappropriate for a hospitality marketplace or OS. |
| **Expected behavior** | `Critical Flows` should be derived from `README.md` features, route handlers, and documented user flows; if none can be extracted, the section should state the gap. |
| **Material impact** | The system map does not explain how the product actually works; it is generic boilerplate. |

### P2-10. `SYSTEM_MAP.md` `Data Model` lists files rather than entities and includes a template file

| Field | Value |
|-------|-------|
| **Issue** | `Data Model` is a bullet list of candidate file paths such as `MIGRATION_PLAN.md`, `business/financial/financial_model_template.md`. |
| **Label** | **SYNTHESIS LOSS** + **TEMPLATE LEAK** |
| **Severity** | P2 |
| **Primary root cause** | **E — Package Synthesis** |
| **Source (generated)** | `StayOS/SYSTEM_MAP.md` lines 22–27; `eunoia-ai-os-platform/SYSTEM_MAP.md` lines 22–29. |
| **Source (repo)** | Files with `schema`, `model`, `migration` in their names exist, but the generator does not read them to extract table/entity definitions; `financial_model_template.md` is a template. |
| **Evidence** | `system_map_generator.py` matches path names and prints the path with the label “candidate schema/model file”; no parsing of `schema.prisma`, `*.sql` DDL, or TypeScript interfaces occurs. |
| **Expected behavior** | The data model section should either extract named entities/tables or admit the gap; template files must not be presented as data sources. |
| **Material impact** | The consumer cannot understand the actual domain model. |

### P2-11. `PROJECT_BRIEF.md` `How it works` copies metadata/cross-references from source instead of summarising architecture

| Field | Value |
|-------|-------|
| **Issue** | StayOS `How it works` contains a raw blob of cross-references and meta-instructions from the first architecture doc (`Read [CONTEXT.md] before this file … Source documents for this file: …`). |
| **Label** | **SYNTHESIS LOSS** |
| **Severity** | P2 |
| **Primary root cause** | **E — Package Synthesis** |
| **Source (generated)** | `StayOS/PROJECT_BRIEF.md` line 23. |
| **Source (repo)** | The text is the header of `ARCHITECTURE.md` or `CONTEXT.md`, which the extractor treats as the architecture overview. |
| **Evidence** | `project_brief_generator.py` `_how_it_works()` takes `kc.architecture_overview` and truncates it; it does not remove markdown cross-references, table-of-contents fragments, or meta-instructions. |
| **Expected behavior** | The generator should strip navigation markers and produce a plain-language architecture summary, or downgrade confidence and declare a gap. |
| **Material impact** | The section is hard to read and includes internal document instructions, not an architecture explanation. |

### P2-12. `MANIFEST.json` dependency names are corrupted by `pyproject.toml` extra specifiers

| Field | Value |
|-------|-------|
| **Issue** | `uvicorn[standard]` becomes `uvicornstandard`, `sqlalchemy[asyncio]` becomes `sqlalchemyasyncio`, `sentry-sdk[fastapi]` becomes `sentry-sdkfastapi`, etc. |
| **Label** | **SYNTHESIS LOSS** |
| **Severity** | P2 |
| **Primary root cause** | **B — Evidence Collection** |
| **Source (generated)** | `StayOS/MANIFEST.json` lines 228–268; `StayOS/PROJECT_BRIEF.md` lines 47–48. |
| **Source (repo)** | `StayOS/pyproject.toml` PEP 621 dependencies list entries such as `uvicorn = { extras = ["standard"], version = "*" }`. |
| **Evidence** | `dependency_parser.py` `_parse_pyproject()` regex `re.sub(r'["\'\[\],]', "", stripped).split(">=")[0].split("==")[0].strip()` removes quotes and commas but concatenates the extra specifier with the package name. |
| **Expected behavior** | Dependency names should be the canonical package name, with extras recorded separately or omitted; malformed entries should not be emitted. |
| **Material impact** | Consumers cannot map dependencies to real PyPI packages; ground truth is corrupted. |

### P2-13. `MANIFEST.json` and `PROJECT_BRIEF.md` contain incorrect tech-stack inferences

| Field | Value |
|-------|-------|
| **Issue** | StayOS lists `Django ORM` and `Terraform` as a cloud provider; eunoia-ai-os-platform lists an empty `databases` array. |
| **Label** | **HALLUCINATION** (StayOS) / **MISSED KNOWLEDGE** (eunoia-ai-os-platform) |
| **Severity** | P2 |
| **Primary root cause** | **B — Evidence Collection** |
| **Source (generated)** | `StayOS/MANIFEST.json` lines 61–64 (`databases`) and 58–60 (`cloud_providers`); `eunoia-ai-os-platform/MANIFEST.json` lines 69 (`databases: []`). |
| **Source (repo)** | StayOS uses SQLAlchemy/Alembic and FastAPI, not Django. `infra/terraform/` contains `.tf` files, but Terraform is not a cloud provider. eunoia-ai-os-platform uses Supabase/PostgreSQL (explicit in README line 6 and migrations). |
| **Evidence** | `README.md` for eunoia-ai-os-platform states `Supabase (PostgreSQL + pgvector)` yet the manifest has `databases: []`; StayOS evidence is from a misclassification of `alembic`/`alembic.ini` or `.tf` files. |
| **Expected behavior** | Tech-stack detection should map `Supabase`, `PostgreSQL`, `SQLAlchemy` correctly and not infer `Django ORM` or `Terraform` as cloud provider. |
| **Material impact** | Misleading ground truth about the data layer and deployment target. |

### P2-14. `SOURCE_INDEX.md` annotated tree exceeds depth 3 and contains document text as directory annotations

| Field | Value |
|-------|-------|
| **Issue** | The tree renders depth 4 (`apps/web/app/[locale]`) and pulls entire `README` first sentences into parenthetical annotations. |
| **Label** | **SYNTHESIS LOSS** |
| **Severity** | P2 |
| **Primary root cause** | **G — Generator Logic** |
| **Source (generated)** | `eunoia-ai-os-platform/SOURCE_INDEX.md` lines 18–120; `StayOS/SOURCE_INDEX.md` lines 17–61. |
| **Source (repo)** | Directory names and nested `README` files. |
| **Evidence** | `source_index_generator.py` `_walk_tree` recurses while `depth >= 3` (actually stops at depth 3, but each call prints the current directory, so the output shows four levels for deeply nested dirs); `_directory_annotation()` reads a local `README` and returns its first sentence up to 120 chars, sometimes including document headers. |
| **Expected behavior** | Tree depth should stop at 3 levels; annotations should be short role labels, not document excerpts. |
| **Material impact** | Tree becomes noisy and budget-overrun. |

### P2-15. `SOURCE_INDEX.md` `Retrieval Pointers` duplicates `README.md` as orientation

| Field | Value |
|-------|-------|
| **Issue** | `For orientation: README.md` is emitted twice. |
| **Label** | **DUPLICATE** |
| **Severity** | P2 |
| **Primary root cause** | **G — Generator Logic** |
| **Source (generated)** | `eunoia-ai-os-platform/SOURCE_INDEX.md` lines 301 and 305; `StayOS/SOURCE_INDEX.md` lines 161 and 165. |
| **Evidence** | `_retrieval_pointers()` adds a pointer if an `architecture`/`readme` category doc exists and then adds a second README fallback because `project.documentation.readme_path` is set. |
| **Expected behavior** | Each pointer category should appear once. |
| **Material impact** | Minor duplication but indicates the pointer logic is not deduplicated. |

---

## P3 — Polish / minor

### P3-16. `PROJECT_BRIEF.md` `Ground Truth` omits or mislabels testing frameworks

| Field | Value |
|-------|-------|
| **Issue** | StayOS does not list Vitest/Jest/pytest; eunoia-ai-os-platform correctly lists Vitest. |
| **Label** | **MISSED KNOWLEDGE** |
| **Severity** | P3 |
| **Primary root cause** | **B — Evidence Collection** |
| **Source (generated)** | `StayOS/PROJECT_BRIEF.md` lines 25–51. |
| **Evidence** | `apps/web/package.json` includes `typescript`, `tailwindcss`, etc., but the tech-stack detector may not see `vitest.config.ts` or `pytest` config in the root. |
| **Expected behavior** | Detect test framework config files (`vitest.config.*`, `pytest.ini`, etc.) across monorepo packages. |

### P3-17. `SOURCE_INDEX.md` includes template documents in the document index

| Field | Value |
|-------|-------|
| **Issue** | Files named `*_template.md` or in `docs/templates/` appear in the index. |
| **Label** | **TEMPLATE LEAK** |
| **Severity** | P3 |
| **Primary root cause** | **C — Repository Scanner** |
| **Source (generated)** | `StayOS/SOURCE_INDEX.md` lines 154, 174, 178. |
| **Evidence** | Template paths (`docs/templates/prompt_template.md`, `research/risk/risk_template.md`) are not filtered by the documentation detector. |
| **Expected behavior** | Template files should be excluded from the knowledge document corpus or flagged as `historical`/`excluded`. |

