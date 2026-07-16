# 06 Existing Assets

This file lists everything that already exists and should be reused. Do not rebuild these.

---

## EPOS Existing Assets

### Governance Documents

| # | File | What It Provides |
|---|------|------------------|
| 1 | `EPOS_CONSTITUTION_v1.2.md` | Constitutional authority, principles, hierarchy, AI limits. |
| 2 | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Roles, decision tiers, trust domains, operational rules. |
| 3 | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Identity, reference, pointer, record, lifecycle, object model. |
| 4 | `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` | Work packages and execution priorities. |
| 5 | `CHARTER_CHANGELOG_v1.1.md` | Charter version history. |
| 6 | `CONSTITUTION_CHANGELOG_v1.2.md` | Constitution version history. |
| 7 | `CONSTITUTION_REPAIR_REPORT.md` | Repair history and amendments. |

### Architecture and Audit Documents

| # | File | What It Provides |
|---|------|------------------|
| 8 | `docs/architecture/EUNOIA_PLATFORM_ARCHITECTURE.md` | Final platform architecture. |
| 9 | `docs/architecture/EUNOIA_MODULE_MAP.md` | Module map and ownership. |
| 10 | `docs/architecture/EUNOIA_INTEGRATION_PLAN.md` | Integration plan. |
| 11 | `docs/architecture/EUNOIA_REPOSITORY_STRATEGY.md` | Repository strategy. |
| 12 | `docs/architecture/EUNOIA_FABLE_IMPLEMENTATION_PLAN.md` | Fable implementation plan. |
| 13 | `docs/architecture/EUNOIA_REUSE_MATRIX.md` | Reuse matrix. |
| 14 | `docs/architecture/EUNOIA_PLATFORM_ROADMAP.md` | 10-year roadmap. |
| 15 | `docs/architecture/EUNOIA_CANON_SPEC.md` | Canon spec. |
| 16 | `docs/audits/EPOS_AUDIT.md` | EPOS audit. |
| 17 | `docs/audits/AI_CONTEXT_BUILDER_AUDIT.md` | AICB audit. |
| 18 | `docs/audits/MODULE_OVERLAP_MATRIX.md` | Overlap analysis. |
| 19 | `docs/audits/FOUNDATION_ANALYSIS.md` | Foundation decisions. |
| 20 | `docs/audits/REUSE_REPORT.md` | Reuse report. |
| 21 | `docs/audits/IMPLEMENTATION_PRIORITY.md` | Implementation priorities. |

### Directory Structure

| # | Directory | Intended Use |
|---|-----------|--------------|
| 22 | `architecture/` | Platform architecture artifacts (already populated). |
| 23 | `audits/` | Audit and analysis documents (already populated). |
| 24 | `dashboard/` | Future dashboard product (empty). |
| 25 | `docs/` | Platform documentation (empty). |
| 26 | `portfolio/` | Portfolio entities (empty). |
| 27 | `projects/` | Project entities (empty). |
| 28 | `registry/` | Registry entries (empty). |
| 29 | `reviews/` | Weekly review records (empty). |
| 30 | `sessions/` | Session records (empty). |
| 31 | `templates/` | Templates (empty). |
| 32 | `governance/` | Governance artifacts (empty). |

---

## AI Context Builder Existing Assets

Root: `~/Documents/AI-TOOLS/ai-context-builder`

### Source Code

| # | Module | File | Purpose |
|---|--------|------|---------|
| 1 | `ProjectScanner` | `src/ai_context_builder/application/scanner.py` | Orchestrates project scanning. |
| 2 | `Orchestrator` | `src/ai_context_builder/application/orchestrator.py` | Scans multiple projects in parallel. |
| 3 | `FileSystemReader` | `src/ai_context_builder/infrastructure/readers/file_system_reader.py` | Reads file system with ignore rules. |
| 4 | `GitReader` | `src/ai_context_builder/infrastructure/readers/git_reader.py` | Reads git metadata. |
| 5 | `LanguageDetector` | `src/ai_context_builder/infrastructure/detectors/language_detector.py` | Detects programming languages. |
| 6 | `FrameworkDetector` | `src/ai_context_builder/infrastructure/detectors/framework_detector.py` | Detects frameworks. |
| 7 | `PackageManagerDetector` | `src/ai_context_builder/infrastructure/detectors/package_manager_detector.py` | Detects package managers. |
| 8 | `DocumentationDetector` | `src/ai_context_builder/infrastructure/detectors/documentation_detector.py` | Classifies documentation files. |
| 9 | `DependencyParser` | `src/ai_context_builder/infrastructure/parsers/dependency_parser.py` | Parses 10+ dependency formats. |
| 10 | `KnowledgeExtractor` | `src/ai_context_builder/application/extraction/knowledge_extractor.py` | Extracts knowledge, decisions, concepts, evidence. |

### Generators

| # | Generator | File | Output |
|---|-----------|------|--------|
| 11 | `ContextGenerator` | `src/application/generators/context_generator.py` | `AI_CONTEXT.md` |
| 12 | `ImportantFilesGenerator` | `src/application/generators/important_files_generator.py` | `IMPORTANT_FILES.md` |
| 13 | `SummaryGenerator` | `src/application/generators/summary_generator.py` | `PROJECT_SUMMARY.md` |
| 14 | `FileTreeGenerator` | `src/application/generators/file_tree_generator.py` | `FILE_TREE.md` |
| 15 | `DependenciesGenerator` | `src/application/generators/dependencies_generator.py` | `DEPENDENCIES.md` |
| 16 | `TechStackGenerator` | `src/application/generators/tech_stack_generator.py` | `TECH_STACK.md` |
| 17 | `ManifestGenerator` | `src/application/generators/manifest_generator.py` | `MANIFEST.json` |
| 18 | `KnowledgeSummaryGenerator` | `src/application/generators/knowledge_summary_generator.py` | `KNOWLEDGE_SUMMARY.md` |
| 19 | `TopKnowledgeSourcesGenerator` | `src/application/generators/top_knowledge_sources_generator.py` | `TOP_KNOWLEDGE_SOURCES.md` |
| 20 | `DecisionHistoryGenerator` | `src/application/generators/decision_history_generator.py` | `DECISION_HISTORY.md` |
| 21 | `DomainModelGenerator` | `src/application/generators/domain_model_generator.py` | `DOMAIN_MODEL.md` |
| 22 | `EvidenceIndexGenerator` | `src/application/generators/evidence_index_generator.py` | `EVIDENCE_INDEX.md` |
| 23 | `CrossProjectMapGenerator` | `src/application/generators/cross_project_map_generator.py` | `CROSS_PROJECT_MAP.md` |
| 24 | `CompanyIndexGenerator` | `src/application/generators/company_index_generator.py` | `COMPANY_INDEX.md` |
| 25 | `ClaudeProjectReadyGenerator` | `src/application/generators/claude_project_ready_generator.py` | `CLAUDE_PROJECT_READY` bundle |

### Configuration and CLI

| # | Asset | File | Purpose |
|---|-------|------|---------|
| 26 | `Settings` | `src/ai_context_builder/config/settings.py` | Configuration dataclass. |
| 27 | `config_schema.json` | `src/ai_context_builder/config/config_schema.json` | JSON schema for validation. |
| 28 | `prepare-ai-context` | `src/ai_context_builder/cli/main.py` | CLI entry point. |
| 29 | `pyproject.toml` | `pyproject.toml` | Package config and dependencies. |
| 30 | `README.md` | `README.md` | User-facing documentation. |

---

## Estimated Reuse Value

| Source | Capability | Hours Saved |
|--------|------------|-------------|
| AICB | Scanning, detection, parsing, extraction | ~600 |
| AICB | Generators and output templates | ~300 |
| AICB | CLI, configuration, orchestration | ~100 |
| EPOS | Governance, identity, reference, trust model | ~200+ |
| Architecture documents | Final design and integration plan | N/A |

**Total saved by reuse:** ~1,200+ engineering hours.

---

## What Is Missing (Fable Builds)

- `eunoia-domain`, `eunoia-identity`, `eunoia-references`, `eunoia-trust`, `eunoia-events`, `eunoia-config`, `eunoia-context` libraries.
- `eunoia-core` runtime.
- Core services.
- Context services.
- Ingestion bridges.
- `EunoiaContextBundle` format.
- Human confirmation workflow.
- `eunoia` CLI.
- Repository architecture population.
- EPOS README.

---

**End of 06_EXISTING_ASSETS.md**
