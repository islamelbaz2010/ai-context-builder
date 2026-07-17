# 02 — Failure Map

This map links every generated output file to the defects found during forensic review. Issue IDs reference `01_ROOT_CAUSE_ANALYSIS.md`.

## StayOS package

| Generated file | Issue ID | Defect summary | Label | Severity | Primary root cause |
|---------------|----------|----------------|-------|----------|-------------------|
| `PROJECT_BRIEF.md` | P2-7 | `Purpose` and `What it does` repeat the same mission text. | DUPLICATE | P2 | E — Package Synthesis |
| `PROJECT_BRIEF.md` | P2-8 | `Known Gaps` falsely claims no roadmap/priorities. | UNSUPPORTED / HALLUCINATION | P2 | E — Package Synthesis |
| `PROJECT_BRIEF.md` | P2-11 | `How it works` copies cross-reference/header text from source doc. | SYNTHESIS LOSS | P2 | E — Package Synthesis |
| `SYSTEM_MAP.md` | P2-9 | `Critical Flows` are hard-coded, identical to other repos. | HALLUCINATION | P2 | G — Generator Logic |
| `SYSTEM_MAP.md` | P2-10 | `Data Model` lists file paths, includes a template file. | SYNTHESIS LOSS + TEMPLATE LEAK | P2 | E — Package Synthesis |
| `DECISIONS.md` | **P0-1** | `ADR-template.md` emitted as a real decision. | **TEMPLATE LEAK + HALLUCINATION** | **P0** | **D — Decision Extraction** |
| `DECISIONS.md` | P1-6 | `Date: _Not stated in source._` with `Confidence: 🟢 High`. | OVERCONFIDENT | P1 | D — Decision Extraction |
| `SOURCE_INDEX.md` | P1-4 | Token count `4722 / 2500`; exceeds medium budget. | UNSUPPORTED | P1 | G — Generator Logic |
| `SOURCE_INDEX.md` | P2-14 | Tree shows depth 4 and uses README excerpts as annotations. | SYNTHESIS LOSS | P2 | G — Generator Logic |
| `SOURCE_INDEX.md` | P2-15 | `For orientation: README.md` duplicated. | DUPLICATE | P2 | G — Generator Logic |
| `SOURCE_INDEX.md` | P3-17 | `*_template.md` files appear in the index. | TEMPLATE LEAK | P3 | C — Repository Scanner |
| `MANIFEST.json` | P1-5 | `repo_type: data_content` for a FastAPI/Next.js product. | HALLUCINATION | P1 | C — Repository Scanner |
| `MANIFEST.json` | P2-12 | `pyproject.toml` extras create malformed dependency names. | SYNTHESIS LOSS | P2 | B — Evidence Collection |
| `MANIFEST.json` | P2-13 | `Django ORM` and `Terraform` (cloud provider) are wrong. | HALLUCINATION | P2 | B — Evidence Collection |
| `MANIFEST.json` | P3-16 | Testing framework not detected. | MISSED KNOWLEDGE | P3 | B — Evidence Collection |

## eunoia-ai-os-platform package

| Generated file | Issue ID | Defect summary | Label | Severity | Primary root cause |
|---------------|----------|----------------|-------|----------|-------------------|
| `PROJECT_BRIEF.md` | **P1-2** | `Purpose`/`What it does` describe the OS as analytics “KPI definitions…”. | **HALLUCINATION** | **P1** | **A — Knowledge Extraction** |
| `PROJECT_BRIEF.md` | P2-7 | `Purpose` and `What it does` are duplicated. | DUPLICATE | P2 | E — Package Synthesis |
| `PROJECT_BRIEF.md` | P2-8 | `Known Gaps` claims no roadmap/priorities. | UNSUPPORTED / HALLUCINATION | P2 | E — Package Synthesis |
| `PROJECT_BRIEF.md` | P2-11 (variant) | `How it works` over-simplifies to Stripe billing and marks it 🟢 High. | OVERCONFIDENT | P2 | E — Package Synthesis |
| `SYSTEM_MAP.md` | P2-9 | `Critical Flows` are hard-coded. | HALLUCINATION | P2 | G — Generator Logic |
| `SYSTEM_MAP.md` | P2-10 | `Data Model` lists file paths, not entities. | SYNTHESIS LOSS | P2 | E — Package Synthesis |
| `DECISIONS.md` | **P1-3** | Empty despite `docs/17_DECISIONS.md` containing 7+ ADRs. | **MISSED KNOWLEDGE** | **P1** | **D — Decision Extraction** |
| `SOURCE_INDEX.md` | P1-4 | Token count `8490 / 4000`; exceeds large budget. | UNSUPPORTED | P1 | G — Generator Logic |
| `SOURCE_INDEX.md` | P2-14 | Tree exceeds depth 3 and embeds README text. | SYNTHESIS LOSS | P2 | G — Generator Logic |
| `SOURCE_INDEX.md` | P2-15 | `For orientation: README.md` duplicated. | DUPLICATE | P2 | G — Generator Logic |
| `MANIFEST.json` | P1-5 | `repo_type: data_content` for a Next.js/Supabase product. | HALLUCINATION | P1 | C — Repository Scanner |
| `MANIFEST.json` | P2-13 | `databases: []` despite explicit Supabase/PostgreSQL usage. | MISSED KNOWLEDGE | P2 | B — Evidence Collection |

## Defect density by root-cause category

| Category | Count | % of issues | Most severe |
|----------|-------|-------------|-------------|
| A — Knowledge Extraction | 1 | 6% | P1-2 (mission hallucination) |
| B — Evidence Collection | 5 | 29% | P2-12, P2-13 (dependency / tech-stack errors) |
| C — Repository Scanner | 4 | 24% | P1-5 (repo-type misclassification) |
| D — Decision Extraction | 3 | 18% | **P0-1** (template leak), P1-3 (missed ADRs), P1-6 (overconfident) |
| E — Package Synthesis | 6 | 35% | P2-8 (false gap), P2-10 (data model not parsed) |
| G — Generator Logic | 5 | 29% | P1-4 (budget overrun) |
| F / H | 0 | 0% | — |

## Defect density by generated file

| File | StayOS | eunoia-ai-os-platform | Total |
|------|--------|----------------------|-------|
| `PROJECT_BRIEF.md` | 3 | 4 | 7 |
| `SYSTEM_MAP.md` | 2 | 2 | 4 |
| `DECISIONS.md` | **2** (incl. P0) | 1 (P1) | 3 |
| `SOURCE_INDEX.md` | 4 | 3 | 7 |
| `MANIFEST.json` | 4 | 2 | 6 |

## Observations

- `SOURCE_INDEX.md` and `MANIFEST.json` carry the most defects, but the most dangerous defects are in `DECISIONS.md` (P0) and `PROJECT_BRIEF.md` (P1-2).
- Decision extraction (D) is responsible for the only P0 and two P1 issues.
- Package synthesis (E) and generator logic (G) together account for most quality issues.
- Evidence collection (B) consistently corrupts ground truth (dependencies, tech stack, databases).
