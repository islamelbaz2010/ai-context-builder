# 03 — Information Flow

## End-to-end pipeline

```
Repository
    ↓  (raw files on disk)
Scanner
    • walk filesystem
    • classify repo type
    • parse dependency manifests
    • detect tech stack
    • collect documentation metadata
    ↓
Knowledge Extraction
    • parse ADRs / decision logs
    • extract mission, vision, architecture overview
    • identify roadmap, risks, priorities
    • build KnowledgeContext
    ↓
Evidence
    • file paths, file content snippets, headings, bullets
    • parsed dependency/version strings
    • inferred categories and authority flags
    ↓
Intermediate Model
    • Project entity (all_files, tech_stack, dependency_sets, repo_type,
      documentation.knowledge_docs, knowledge_context)
    ↓
Generator
    • compose markdown sections
    • truncate / budget (intended, not enforced)
    • format confidence badges and citations
    ↓
Final Package
    • PROJECT_BRIEF.md
    • SOURCE_INDEX.md
    • SYSTEM_MAP.md
    • DECISIONS.md
    • MANIFEST.json
```

## Where each issue first appears

| Issue | First stage | Origin of generated statement | Failure mode |
|-------|-------------|-------------------------------|--------------|
| **P0-1** StayOS template ADR leak | D — Decision Extraction | `StayOS/docs/architecture/adr/ADR-template.md` (template) | **TEMPLATE LEAK**: `_parse_adr` accepts placeholder text as a decision. |
| **P1-2** eunoia-ai-os-platform wrong mission | A — Knowledge Extraction | Nested `knowledge/packs/demo-enterprise-v1/*/analytics/README.md` (not root README) | **HALLUCINATION**: `kc.mission` is captured from a demo-pack `README` instead of the product identity. |
| **P1-3** eunoia-ai-os-platform empty decisions | D — Decision Extraction | `docs/17_DECISIONS.md` (real ADR log) | **MISSED KNOWLEDGE**: `_parse_adr` cannot handle a single file with multiple `## ADR-###` sections. |
| **P1-4** SOURCE_INDEX token overruns | G — Generator Logic | Repository directory/filesystem listing | **UNSUPPORTED**: budget header is appended after the body; no truncation loop. |
| **P1-5** repo_type misclassified as `data_content` | C — Repository Scanner | File extension counts across the repo | **HALLUCINATION**: `_is_data_content_repo` counts `.md`/`.json`/`.csv` > code files and ignores product code. |
| **P1-6** High confidence with missing fields | D — Decision Extraction | ADR/decision-log content | **OVERCONFIDENT**: `_parse_adr` sets `ConfidenceLevel.HIGH` whenever `decision` is non-empty. |
| P2-7 Duplicate purpose/what-it-does | E — Package Synthesis | `kc.mission` / `README.md` | **DUPLICATE**: two sections draw from the same source. |
| P2-8 False “No roadmap or priorities” gap | E — Package Synthesis | `kc.next_priorities` absence vs. existing `ROADMAP.md` | **HALLUCINATION**: `_known_gaps()` does not consult its own `SOURCE_INDEX.md` document list. |
| P2-9 Generic critical flows | G — Generator Logic | Hard-coded fallback text in `system_map_generator.py` | **HALLUCINATION**: no evidence-derived flows. |
| P2-10 Data Model lists files | E — Package Synthesis | Path names matching `schema/model/migration` | **SYNTHESIS LOSS**: generator does not read the files; it prints paths. |
| P2-11 How it works copies header/cross-refs | E — Package Synthesis | `ARCHITECTURE.md` / `CONTEXT.md` first paragraph | **SYNTHESIS LOSS**: `_how_it_works()` truncates raw source text without cleaning navigation markers. |
| P2-12 Malformed dependency names | B — Evidence Collection | `pyproject.toml` PEP 621 dependencies | **SYNTHESIS LOSS**: regex strips brackets/quotes but concatenates extras. |
| P2-13 Wrong databases / cloud providers | B — Evidence Collection | `README.md`, `requirements.txt`, `.tf` files | **HALLUCINATION** / **MISSED KNOWLEDGE**: detector maps files/keywords incorrectly. |
| P2-14 Tree depth and noisy annotations | G — Generator Logic | Directory names and nested `README` files | **SYNTHESIS LOSS**: `_walk_tree` emits current dir before depth check; `_directory_annotation` uses long `README` first sentence. |
| P2-15 Duplicate retrieval pointer | G — Generator Logic | `project.documentation.readme_path` + a readme-category doc | **DUPLICATE**: pointer list is not deduplicated. |
| P3-16 Testing framework omitted | B — Evidence Collection | `vitest.config.ts`, `pytest.ini`, etc. | **MISSED KNOWLEDGE**: detector only looks at `package.json` scripts/devDeps in the root. |
| P3-17 Template files indexed | C — Repository Scanner | `docs/templates/*`, `*_template.md` | **TEMPLATE LEAK**: documentation detector does not exclude template paths. |

## Statement provenance for key generated sections

### StayOS `PROJECT_BRIEF.md`

| Section | Generated text | Where it came from | Quality |
|---------|---------------|--------------------|---------|
| `Identity / Name` | `StayOS` | `project_path.name` (scanner) | OK |
| `Identity / Type` | `Data Content` | `package_utils.classify_repo` (scanner) | **WRONG — should be product_service** |
| `Identity / Purpose` | `To build the most trusted, intelligent...` | `PROJECT_VISION.md` | OK |
| `What it does` | same as Purpose | `PROJECT_VISION.md` | **DUPLICATE** |
| `How it works` | `Read CONTEXT.md before this file...` | `CONTEXT.md` or `ARCHITECTURE.md` header | **SYNTHESIS LOSS** |
| `Ground Truth / Primary language` | `Python` | Tech-stack detector (`src/app/main.py`, `requirements.txt`) | OK |
| `Ground Truth / Frameworks` | `FastAPI, Next.js, React` | `requirements.txt` + `package.json` | OK |
| `Ground Truth / Databases` | `Alembic (SQLAlchemy), Django ORM` | Evidence collection inference | **HALLUCINATION** |
| `Ground Truth / CI/CD` | `GitHub Actions` | `.github/workflows/*.yml` | OK |
| `Current State` | Phase table | `PROJECT_VISION.md` `## Phase` section | OK |
| `Known Gaps` | `No roadmap or priorities documented` | Generator static check | **HALLUCINATION** |

### eunoia-ai-os-platform `PROJECT_BRIEF.md`

| Section | Generated text | Where it came from | Quality |
|---------|---------------|--------------------|---------|
| `Identity / Name` | `eunoia-ai-os-platform` | `project_path.name` | OK |
| `Identity / Type` | `Data Content` | `package_utils.classify_repo` | **WRONG** |
| `Identity / Purpose` | `KPI definitions, reporting structures...` | Demo-pack `analytics/README.md` | **HALLUCINATION** |
| `What it does` | same as Purpose, source `README.md` | Same wrong source, wrongly attributed | **HALLUCINATION + DUPLICATION** |
| `How it works` | `Eunoia AI OS uses a Stripe-based subscription billing system...` | `BILLING_ARCHITECTURE.md` | **OVERCONFIDENT** — one doc snippet used as entire architecture summary |
| `Ground Truth / Primary language` | `TypeScript` | Tech-stack detector | OK |
| `Ground Truth / Databases` | (none, in `MANIFEST.json: []`) | Evidence collection missed `Supabase/PostgreSQL` | **MISSED KNOWLEDGE** |
| `Known Gaps` | `No roadmap or priorities documented` | Generator static check | **HALLUCINATION** |

## Information loss/gain summary

| Stage | Information that was present in repo | Information that reached final package | Result |
|-------|--------------------------------------|----------------------------------------|--------|
| Scanner | Full file tree, all manifests, all docs | File tree, dependency sets, tech stack | Loss: repo-type misclassification, dependency extras corrupt |
| Knowledge Extraction | ADR log with 7 ADRs, decision log, vision, architecture, roadmap | One template ADR (StayOS), zero ADRs (eunoia-ai-os-platform), wrong mission | Severe loss and corruption |
| Evidence | Source paths, snippets, headings | Same, but confidence labels detached from completeness | Overconfidence |
| Package Synthesis | Intermediate model with wrong/incomplete data | Markdown with duplicated sections, false gaps, generic flows | Synthesis loss + hallucination |

## Key insight

The failures are **not random**; they form a pattern:

1. **Decision Extraction (D)** is the biggest single source of P0/P1 defects.
2. **Evidence Collection (B)** corrupts ground truth before synthesis begins.
3. **Package Synthesis (E)** then turns incomplete evidence into confident, duplicated, or fabricated claims.
4. **Generator Logic (G)** fails to enforce the output contract (budgets, depth, deduplication).
5. **Repository Scanner (C)** sets the wrong profile early, causing downstream generators to trust a `data_content` label.

The root causes are therefore concentrated in extraction and generator logic, not in the package specification itself.
