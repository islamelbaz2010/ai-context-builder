# Document Reorganization Plan

This plan is based on `docs/CANONICAL_DOCUMENT_REGISTRY.md` and `docs/DOCUMENT_DUPLICATES.md`.
No files have been modified; this is a planning document only.

## 1. Current State

- **Total indexed documents:** 211
- **Status distribution:**
  - Generated: 109
  - Supporting: 53
  - Canonical: 49
  - Archive: 0
- **Top categories by volume:**
  - `FABLE Intelligence Pipeline` (21)
  - `FABLE Work Package` (17)
  - `AI Ready:*` per-project packages (8 packages × 11 files + 2 top-level files)
  - `Project Root` (11)
  - `Claude Project Ready` (10)
  - `Architecture` (8)
  - `Test Corpus:*` and `Audits` / `Output` clusters
- **Duplicate title groups detected:** 4
  - `File Tree` — 9 occurrences (AI Ready packages + output)
  - `Architecture` — 2 occurrences (test corpus)
  - `Glossary` — 2 occurrences (test corpus)
  - `Python Service` — 2 occurrences (test corpus)

## 2. Guiding Principles

1. **Canonical documents remain authoritative** and stay in `docs/architecture/` and `FABLE_WORK_PACKAGE/`.
2. **Generated artifacts** (AI Ready, Claude Project Ready, `output/`) are consolidated and clearly labeled as generated.
3. **Supporting documents** (reports, guides, audits, tests) are grouped by function, not by root folder.
4. **Duplicate titles** are resolved by either disambiguating titles or merging/collapsing redundant files.
5. **Test corpus fixtures** are renamed only where their titles collide in the registry.
6. **Registry hygiene:** update `docs/CANONICAL_DOCUMENT_REGISTRY.md` after any move/rename and regenerate `docs/DOCUMENT_DUPLICATES.md`.

## 3. Proposed Reorganization Actions

### 3.1 Consolidate Generated Output Artifacts

- Designate a single top-level generated folder, e.g. `generated/`, containing:
  - `generated/ai-ready/` (move `AI_READY/` contents here)
  - `generated/claude-project-ready/` (move `CLAUDE_PROJECT_READY/` contents here)
  - `generated/output/` (move `output/` contents here, or merge into `generated/ai-ready/`)
- If per-project `AI_READY` packages are kept, append the project name to generic titles such as `File Tree` to prevent duplicate title entries.
- Deduplicate top-level generated indexes (`COMPANY_INDEX.md`, `CROSS_PROJECT_MAP.md`) so only one canonical generated index remains.

### 3.2 Restructure Root-Level Supporting Documents

- Move non-canonical root files into `docs/project/` or `docs/reports/`:
  - `CHANGELOG.md`
  - `RELEASE_NOTES.md`
  - `MIGRATION_GUIDE.md`
  - `PERFORMANCE_REPORT.md`
  - `PRODUCTION_HARDENING_PLAN.md`
  - `QUALITY_REPORT.md`
  - `TASKS.md`
  - `FINAL_ARCHITECTURE_REVIEW.md`
  - `CLAUDE_PROJECT_READY_RELEASE_NOTES.md`
- Keep at root:
  - `README.md` (Canonical)
  - `PROJECT_SPEC.md` (Canonical)

### 3.3 Clean `docs/` Taxonomy

- Keep `docs/architecture/` as Canonical.
- Create `docs/guides/` and move:
  - `docs/configuration.md`
  - `docs/installation.md`
  - `docs/usage.md`
- Create `docs/quality/` and move:
  - `docs/benchmarks/README.md`
  - `docs/testing/README.md`
  - `docs/regression/README.md`
  - `docs/audits/` (AI Context Builder audit, EPOS audit, etc.)
- Move `docs/integration/MIGRATION_REPORT.md` to `docs/reports/` or `docs/quality/`.

### 3.4 Resolve Duplicate Titles

- **File Tree (9 occurrences)**
  - Update generated per-project `FILE_TREE.md` headings to include the project name, e.g. `# File Tree — eunoia-platform`.
- **Architecture (2 occurrences in test corpus)**
  - Rename or re-title:
    - `tests/corpus/docs-only/ARCHITECTURE.md` → `Architecture (Docs-Only Corpus)`
    - `tests/corpus/python/docs/ARCHITECTURE.md` → `Architecture (Python Corpus)`
- **Glossary (2 occurrences in test corpus)**
  - Re-title with corpus prefix.
- **Python Service (2 occurrences in test corpus)**
  - `tests/corpus/duplicate/README.md` currently titled `Python Service`; rename to `Duplicate Python Service` or `Python Service (Duplicate Fixture)`.

### 3.5 FABLE Work Package Organization

- Keep `FABLE_WORK_PACKAGE/` as Canonical.
- Optional: move `FABLE_WORK_PACKAGE/INTELLIGENCE_PIPELINE/` into `FABLE_WORK_PACKAGE/execution/` if the package grows, but keep current numbering stable for active execution.

### 3.6 Test Corpus

- `tests/corpus/` is intentionally varied; do not flatten it.
- Only rename fixture titles that collide in the registry; leave folder structure unchanged.

## 4. Suggested Target Structure (High-Level)

```
.
├── README.md                          # Canonical
├── PROJECT_SPEC.md                    # Canonical
├── docs/
│   ├── CANONICAL_DOCUMENT_REGISTRY.md # Canonical
│   ├── DOCUMENT_DUPLICATES.md         # Generated analysis
│   ├── DOCUMENT_REORGANIZATION_PLAN.md# Supporting (this file)
│   ├── architecture/                  # Canonical
│   ├── guides/                        # Supporting: configuration, installation, usage
│   ├── project/                       # Supporting: root reports
│   ├── quality/                       # Supporting: audits, benchmarks, testing, regression
│   └── reports/                       # Supporting: integration migration, release notes
├── FABLE_WORK_PACKAGE/                # Canonical
│   └── INTELLIGENCE_PIPELINE/
└── generated/                         # Generated (formerly AI_READY, CLAUDE_PROJECT_READY, output)
    ├── ai-ready/
    ├── claude-project-ready/
    └── output/
```

## 5. Rollout Order

1. **Phase 0 — Decision:** Approve target structure and generated-folder naming.
2. **Phase 1 — Generated consolidation:** Move `AI_READY/`, `CLAUDE_PROJECT_READY/`, and `output/` into `generated/`, regenerate indexes, update titles.
3. **Phase 2 — Root cleanup:** Move root supporting documents to `docs/project/`.
4. **Phase 3 — `docs/` taxonomy:** Move guides, quality, and report files to new subfolders.
5. **Phase 4 — Deduplication:** Rename test-corpus and generated titles that collide.
6. **Phase 5 — Registry refresh:** Regenerate `docs/CANONICAL_DOCUMENT_REGISTRY.md` and `docs/DOCUMENT_DUPLICATES.md`; verify zero unexpected duplicate titles.

## 6. Constraints

- This plan is advisory only.
- No file moves, renames, deletions, or content edits have been performed.
- Any implementation should preserve canonical status tags and keep `docs/CANONICAL_DOCUMENT_REGISTRY.md` in sync.
