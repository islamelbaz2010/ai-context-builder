# Eunoia Intelligence Pipeline v1 — Extraction Pipeline

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Step-by-step extraction pipeline from raw project files to structured knowledge, decisions, entities, relationships, and domain concepts.

---

## 1. Pipeline Stages

```text
1. File Discovery
2. Project Assembly
3. Document Classification
4. Knowledge Extraction
5. Mission / Vision Extraction
6. Decision Extraction
7. Entity Extraction
8. Relationship Extraction
9. Domain Concept / Glossary Extraction
10. Evidence Collection
11. Deduplication and Canonicalization
12. Governance and Trust Filtering
13. Confidence Scoring
14. Proposal Generation
15. Validation
```

---

## 2. Stage 1 — File Discovery

**Responsibility:** Locate projects, walk files, collect metadata, and read content.

| Component | Input | Output | Key Rules |
|-----------|-------|--------|-----------|
| `FileSystemReader.discover_projects(root, max_depth)` | File system root | `list[Path]` | Stop at `.git`, `node_modules`, `venv`, etc. Use `max_project_depth`. |
| `FileSystemReader.walk_project(root)` | Project root | `Iterator[Path]` | Respect `ignore_dirs` and `ignore_file_patterns`. |
| `FileSystemReader.read_file_info(path, root, max_size_kb)` | File path | `FileInfo` or `None` | Binary detection via `chardet`; skip unreadable; chunk if over `max_file_size_kb`. |
| `GitReader.read(project_path)` | Project root | `GitInfo` | Branch, remote URL, commit hash/date, contributors, dirty flag. |

**Chunking rule:** Files larger than `max_file_size_kb` are split into `Chunk` objects with `line_start`, `line_end`, and `summary` pointers. The `FileInfo` retains the list of chunks.

---

## 3. Stage 2 — Project Assembly

**Responsibility:** Build the `Project` aggregate root.

| Sub-stage | Action | Output field |
|-----------|--------|--------------|
| Detect tech stack | Language, framework, package manager detection | `Project.tech_stack` |
| Parse dependencies | `package.json`, `pyproject.toml`, etc. | `Project.dependency_sets` |
| Detect documentation | README, architecture, API, glossary, ADR, etc. | `Project.documentation` |
| Tag important files | Knowledge docs + top files | `Project.important_files` |
| Collect all files | Full file list with metadata | `Project.all_files` |
| Compute aggregates | File count, total size, scan duration | `Project.file_count`, `Project.total_size_bytes` |

---

## 4. Stage 3 — Document Classification

**Responsibility:** Classify each knowledge document by type and importance.

| Document Category | Detection Signals | Example Files |
|-------------------|-------------------|---------------|
| `VISION` | `VISION.md`, `VISION*`, sections with "Vision" | `VISION.md` |
| `ARCHITECTURE` | `ARCHITECTURE.md`, `DESIGN.md`, `SYSTEM_DESIGN.md` | `ARCHITECTURE.md` |
| `ROADMAP` | `ROADMAP.md`, `PLAN.md`, `NOW-NEXT-LATER.md` | `ROADMAP.md` |
| `DECISION` | `adr/`, `decisions/`, `DECISION*`, `ADR*` | `docs/adr/0001-use-postgresql.md` |
| `GLOSSARY` | `GLOSSARY.md`, `TERMS.md`, `DOMAIN_LANGUAGE.md` | `GLOSSARY.md` |
| `BUSINESS` | `BUSINESS.md`, `COMPANY.md`, `ABOUT.md` | `BUSINESS.md` |
| `SPECIFICATION` | `SPEC.md`, `SPECIFICATION.md`, `RFC*.md` | `SPEC.md` |
| `INTERVIEW` | `INTERVIEW*.md`, `DISCOVERY*.md` | `INTERVIEW_2026.md` |
| `RISK` | `RISK*.md`, `RISK_REGISTER.md` | `RISK_REGISTER.md` |
| `GOVERNANCE` / `CHARTER` | `GOVERNANCE*.md`, `CHARTER*.md`, `EPOS_*.md` | `EPOS_GOVERNANCE_CHARTER_v1.1.md` |
| `CHANGELOG` | `CHANGELOG.md`, `HISTORY.md` | `CHANGELOG.md` |
| `README` | `README*.md` | `README.md` |

**Importance score:** Based on filename match, category, position in docs, and explicit `EMBED_PRIORITY` frontmatter.

---

## 5. Stage 4 — Knowledge Extraction

**Responsibility:** Extract high-level knowledge context from each classified document.

| Extractor | Document Category | Output |
|-----------|-------------------|--------|
| `KnowledgeExtractor.extract()` | All | `KnowledgeContext` with mission, vision, business, architecture, status, priorities, risks, questions |
| `_extract_vision_mission` | `VISION` | `mission`, `vision` |
| `_extract_architecture` | `ARCHITECTURE` | `architecture_overview` |
| `_extract_roadmap` | `ROADMAP` | `current_status`, `next_priorities`, `open_questions` |
| `_extract_business` | `BUSINESS` | `business_overview` |
| `_extract_risks` | `RISK` | `known_risks` |
| `_extract_interview` | `INTERVIEW` | mission, vision, priorities, risks, business |
| `_extract_changelog_status` | `CHANGELOG` | `current_status` |

**Fallback:** `README` is mined for mission, vision, architecture, business, risks, and questions if other categories do not populate them.

---

## 6. Stage 5 — Mission / Vision Extraction

**Responsibility:** Combine explicit and implicit sources into a single canonical mission and vision.

### Sources

1. `VISION.md` explicit sections (highest confidence)
2. `README.md` mission/vision sections
3. `BUSINESS.md` / `ABOUT.md` mission/vision
4. `EPOS_GOVERNANCE_CHARTER_v1.1.md` and `EPOS_CONSTITUTION_v1.2.md` mission/vision
5. `package.json` or `pyproject.toml` `description` field
6. First substantive paragraph of README (lowest confidence)

### Merge rules

- If a higher-confidence source exists, keep it.
- If multiple sources differ, keep all as evidence and flag the conflict with `LOW` confidence.
- If missing entirely, record a knowledge gap.

---

## 7. Stage 6 — Decision Extraction

**Responsibility:** Extract structured decisions from ADRs and decision logs.

### ADR formats supported

| Format | Required Sections | Status Mapping |
|--------|-------------------|----------------|
| MADR | `Decision`, `Consequences`, `Context` | `accepted` → `accepted` |
| Nygard | `Context`, `Decision`, `Consequences`, `Status` | `Status` line → `accepted/proposed/deprecated/superseded` |
| Lightweight | `# Title`, bullets, optional `Status` | `decided` if no status |
| Decision log | `## Decisions` with bullet list | `decided` |

### Output fields

- `title`
- `decision`
- `reason` (from `Context`, `Motivation`, or `Problem Statement`)
- `tradeoffs` (from `Consequences`, `Implications`, `Trade-offs`)
- `alternatives` (from `Alternatives` or `Options`)
- `status` (`decided`, `proposed`, `rejected`, `deprecated`, `superseded`, `accepted`)
- `confidence`
- `source`
- `date`

### Governance filter

- Map `decision` status to `proposed_authority_tier`:
  - Architectural / cross-entity → `architectural`
  - Tactical / project scope → `tactical`
  - Operational / tooling → `operational`
- Never set `status: RATIFIED`.

---

## 8. Stage 7 — Entity Extraction

**Responsibility:** Identify and type entities in documents and code.

### Typed entity kinds

| Kind | Detection Source | Example |
|------|------------------|---------|
| `entity` | `## Entities` sections, `DOMAIN_MODEL.md`, `SPECIFICATION.md` | `Customer`, `Order` |
| `product` | `README.md` product description, `package.json` name | `Eunoia`, `ai-context-builder` |
| `service` | `ARCHITECTURE.md` service names, `docker-compose.yml` | `OrderService`, `PaymentService` |
| `role` | `GOVERNANCE_CHARTER.md` roles, `TEAM.md` | `Repository Principal`, `Executive Principal` |
| `concept` | `GLOSSARY.md` definitions, domain language | `Trust Domain`, `Context Bundle` |
| `term` | Inline definitions, `**Term**: definition` | `Bounded Context` |

### Canonicalization

1. Normalize name (strip bold, lowercase)
2. Lookup existing Registry / KB by name or alias
3. If match, assign existing `KB-...` or `REG-...` ID and set `duplicate-of` or `same-as` reference
4. If ambiguous, flag `LOW` confidence and keep as proposal
5. If new, request new ID from `identifier-service`

---

## 9. Stage 8 — Relationship Extraction

**Responsibility:** Infer relationships between extracted entities and registry entries.

### Relationship types

| Type | Signal | Example |
|------|--------|---------|
| `depends-on` | Dependency manifests, "depends on" in docs | `OrderService` depends on `PaymentService` |
| `composes` | "is part of", "consists of" | `Order` composes `OrderLine` |
| `uses` | "uses", "calls", import statements | `WebApp` uses `AuthService` |
| `owns` | "owns", "responsible for" | `Repository Principal` owns `ai-context-builder` |
| `references` | Mentions, cross-links | `EPOS` references `ai-context-builder` |
| `shares-tech` | Shared language/framework/dependency across projects | `project-a` and `project-b` both use `FastAPI` |

### Extraction inputs

- `ARCHITECTURE.md` and `DOMAIN_MODEL.md` prose
- `CROSS_PROJECT_MAP.md` generated tech overlaps
- Dependency manifest import graph
- Code-level import statements (optional, P1)

### Output

- `Relationship` record with `source`, `target`, `type`, `evidence` (Pointer), `confidence`
- Stored in `registry/REL-...` or `relationships/`
- `DOMAIN_MODEL.md` relationships section

---

## 10. Stage 9 — Domain Concept / Glossary Extraction

**Responsibility:** Extract terms and concepts and link them to canonical KB entries.

### Patterns

- `**Term**: definition`
- `- Term: definition`
- `Term — definition`
- `## Glossary` sections
- `## Domain Language` sections

### Normalization

- `kind` inferred: `term` for glossary, `concept` for domain language, `entity` for domain model
- Compare against canonical `GOVERNANCE_GLOSSARY.md` and existing `KB-...` concepts
- Merge duplicates with `duplicate-of` references
- Link to source `Pointer` and related `Registry` entities

---

## 11. Stage 10 — Evidence Collection

**Responsibility:** Every extracted statement must have a source and confidence.

### Evidence model

| Field | Meaning |
|-------|---------|
| `statement` | The extracted text or summary |
| `source_path` | File path relative to project root |
| `line_range` | `start-end` if available |
| `commit` | Git commit hash at scan time |
| `confidence` | `High`, `Medium`, `Low`, `Unknown` |
| `category` | `mission`, `vision`, `decision`, `architecture`, `risk`, `priority`, `concept` |

### Evidence generation rules

- Explicit section → `HIGH` confidence
- Explicit mention but not section → `MEDIUM`
- Fallback or inferred → `LOW`
- No source or empty → `UNKNOWN`

---

## 12. Stage 11 — Deduplication and Canonicalization

**Responsibility:** Merge duplicate entities, decisions, and concepts across projects.

### Matching keys

| Record Type | Matching key |
|-------------|--------------|
| Entity | normalized name + kind + source fingerprint |
| Decision | title + decision text + source |
| Concept | normalized name + kind + description |
| Registry entry | git remote URL + short name + aliases |

### Fingerprint

- Normalize case, punctuation, whitespace
- Compute semantic hash of description (optional: sentence embeddings P2)
- Compare against existing canonical objects

### Output

- `CANONICAL_OBJECTS.md` with canonical ID, aliases, sources
- `duplicate-of` or `same-as` references in proposals
- No duplicate `KB-...` or `DL-...` proposals for the same concept

---

## 13. Stage 12 — Governance and Trust Filtering

**Responsibility:** Ensure extracted records are proposals, not ratified records, and respect trust boundaries.

### Governance filter

- Set `status: PROPOSED`
- Set `proposed_authority_tier` based on content type
- Set `proposed_by: eunoia-context-engine`
- Set `proposed_at: ISO-8601 timestamp`
- Set `agent_role: participant`
- Never allow `confirmed_by` or `confirmed_at` from an agent

### Trust filter

- Read `trust_domain` from project `eunoia-config.yaml` or `registry` metadata
- If record/file trust_domain is not in session scope, exclude it
- Add `trust_domain` field to every proposal

---

## 14. Stage 13 — Confidence Scoring

**Responsibility:** Align AICB `ConfidenceLevel` with EPOS confidence model.

### Mapping

| AICB Evidence | EPOS Confidence | Condition |
|---------------|-----------------|-----------|
| `HIGH` | `High` | Multiple sources or explicit ratified section |
| `MEDIUM` | `Medium` | One or two sources |
| `LOW` | `Low` | Weak or indirect evidence |
| `UNKNOWN` | `Unknown` | No evidence |

### Important note

`High` confidence from an AI extraction is still a proposal until a human principal confirms it. Confidence does not imply ratification.

---

## 15. Stage 14 — Proposal Generation

**Responsibility:** Convert extraction results into `Proposal` objects with IDs and references.

### Proposal fields

| Field | Source |
|-------|--------|
| `id` | `identifier-service` |
| `type` | `KnowledgeEntry`, `Decision`, `RegistryEntity`, `Relationship` |
| `status` | `PROPOSED` |
| `proposed_authority_tier` | `GovernanceFilter` |
| `proposed_by` | `eunoia-context-engine` |
| `proposed_at` | timestamp |
| `trust_domain` | `TrustFilter` |
| `evidence` | list of `Evidence` |
| `references` | list of `Reference` |
| `pointers` | list of `Pointer` |
| `replaces` | supersession predecessor ID if applicable |

---

## 16. Stage 15 — Validation

**Responsibility:** Block invalid or incomplete proposals before they are written.

### Validation rules

| Rule | Failure | Action |
|------|---------|--------|
| ID format | `KB-00-00-000` | Reject |
| ID collision | Duplicate ID | Reject |
| Missing evidence | No `Evidence` | Reject |
| Broken reference | Target not in Core/proposals | Reject |
| Broken pointer | File/URL not resolvable | Reject |
| Missing authority tier | `proposed_authority_tier` missing | Reject |
| Trust domain mismatch | Record outside session scope | Reject |
| Supersession missing backlink | `replaces` without predecessor | Reject |

### Output

- `VALIDATION_REPORT.md` per project
- `ERROR` or `WARNING` events
- Validated artifacts are passed to Export and Bridges

---

*End of 07_EXTRACTION_PIPELINE.md*
