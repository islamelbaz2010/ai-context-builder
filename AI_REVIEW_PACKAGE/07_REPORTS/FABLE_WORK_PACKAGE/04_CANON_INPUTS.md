# 04 Canon Inputs

These are the authoritative documents and codebases Fable must reference. Do not edit them. Do not duplicate them. Use them as ground truth.

---

## A. Final Architecture (most authoritative for implementation)

| # | File | What It Defines |
|---|------|-----------------|
| 1 | `docs/architecture/EUNOIA_FABLE_IMPLEMENTATION_PLAN.md` | What Fable builds, reuses, and must not build. |
| 2 | `docs/architecture/EUNOIA_PLATFORM_ARCHITECTURE.md` | Core, modules, services, plugins, framework, product. |
| 3 | `docs/architecture/EUNOIA_MODULE_MAP.md` | Every module, responsibilities, dependencies, owner. |
| 4 | `docs/architecture/EUNOIA_INTEGRATION_PLAN.md` | How EPOS and AICB become one platform. |
| 5 | `docs/architecture/EUNOIA_REPOSITORY_STRATEGY.md` | Repository topology and migration path. |
| 6 | `docs/architecture/EUNOIA_REUSE_MATRIX.md` | Reusable items, hours saved, risk, priority, owner. |
| 7 | `docs/architecture/EUNOIA_PLATFORM_ROADMAP.md` | 10-year roadmap, phases, milestones. |
| 8 | `docs/architecture/EUNOIA_CANON_SPEC.md` | Canonical definitions of Eunoia, EPOS, AICB, Knowledge, Intelligence, Context, Memory, Canon. |

---

## B. Architecture Inputs (audits)

| # | File | What It Contains |
|---|------|------------------|
| 1 | `docs/audits/EPOS_AUDIT.md` | EPOS repository structure, governance hierarchy, documents, and AI-related artifacts. |
| 2 | `docs/audits/AI_CONTEXT_BUILDER_AUDIT.md` | AICB architecture, pipeline, generators, configuration, and limitations. |
| 3 | `docs/audits/MODULE_OVERLAP_MATRIX.md` | Capability overlap between EPOS and AICB with disposition recommendations. |
| 4 | `docs/audits/FOUNDATION_ANALYSIS.md` | Which project serves as canon, knowledge, context, intelligence, and platform foundation. |
| 5 | `docs/audits/REUSE_REPORT.md` | Duplicated work and reusable components with engineering-hour estimates. |
| 6 | `docs/audits/IMPLEMENTATION_PRIORITY.md` | Missing capabilities and phased implementation sequence. |

---

## C. EPOS Governance Canon

| # | File | Authority |
|---|------|-----------|
| 1 | `EPOS_CONSTITUTION_v1.2.md` | Highest authority: principles, immutable rules, authority hierarchy. |
| 2 | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Operational governance: roles, tiers, decision matrix, AI limits. |
| 3 | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Canonical object model, identity, references, pointers, records, lifecycle. |
| 4 | `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` | Work package structure and execution sequence. |
| 5 | `CHARTER_CHANGELOG_v1.1.md` | Charter version history. |
| 6 | `CONSTITUTION_CHANGELOG_v1.2.md` | Constitution version history. |
| 7 | `CONSTITUTION_REPAIR_REPORT.md` | Constitution repair log. |

---

## D. AI Context Builder Source

Root: `~/Documents/AI-TOOLS/ai-context-builder`

| # | Path | What It Contains |
|---|------|------------------|
| 1 | `pyproject.toml` / `setup.py` | Package configuration, dependencies, entry point. |
| 2 | `src/ai_context_builder/application/scanner.py` | `ProjectScanner`. |
| 3 | `src/ai_context_builder/application/orchestrator.py` | `Orchestrator`. |
| 4 | `src/ai_context_builder/infrastructure/readers/file_system_reader.py` | `FileSystemReader`. |
| 5 | `src/ai_context_builder/infrastructure/readers/git_reader.py` | `GitReader`. |
| 6 | `src/ai_context_builder/infrastructure/detectors/` | Language, framework, package manager, documentation detectors. |
| 7 | `src/ai_context_builder/infrastructure/parsers/dependency_parser.py` | `DependencyParser`. |
| 8 | `src/ai_context_builder/application/extraction/knowledge_extractor.py` | `KnowledgeExtractor`. |
| 9 | `src/ai_context_builder/application/generators/` | All generators. |
| 10 | `src/ai_context_builder/config/` | `Settings` and `config_schema.json`. |
| 11 | `src/ai_context_builder/cli/` | `prepare-ai-context` CLI. |
| 12 | `README.md` | AICB usage and capabilities. |

---

## E. Current EPOS Repository State

| # | Path | Current State |
|---|------|---------------|
| 1 | `architecture/` | Contains the 8 final architecture documents. |
| 2 | `audits/` | Contains the 6 audit documents. |
| 3 | `README.md` | Empty (must be created). |
| 4 | `ai_context_config.yaml` | Ungoverned AICB config (must be migrated). |
| 5 | `automation/build-ai-context.sh` | Ungoverned AICB wrapper (must be replaced). |
| 6 | `architecture/`, `dashboard/`, `docs/`, `portfolio/`, `projects/`, `registry/`, `sessions/`, `templates/` | Empty directories (must be populated with canonical structure). |
| 7 | `governance/`, `reviews/` | Empty. |

---

## Reading Order for Canonical Inputs

1. Read the final architecture files in `docs/architecture/`.
2. Read the audit files in `docs/audits/` only when a specific question arises.
3. Read `EPOS_CONSTITUTION_v1.2.md`, `EPOS_GOVERNANCE_CHARTER_v1.1.md`, and `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` for governance details.
4. Read AICB source files only when implementing a specific integration or reuse point.

---

**End of 04_CANON_INPUTS.md**
