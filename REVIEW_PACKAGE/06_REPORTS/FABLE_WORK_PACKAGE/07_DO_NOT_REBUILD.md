# 07 Do Not Rebuild

This is an explicit list of what Fable must not rebuild. If it already exists, it is reused.

---

## A. Do Not Rebuild from AI Context Builder

| # | Capability | Why It Already Exists | Existing Source |
|---|------------|----------------------|-----------------|
| 1 | Project discovery and file system walking | `FileSystemReader` handles ignore rules, binary detection, and path traversal. | `ai-context-builder/src/infrastructure/readers/file_system_reader.py` |
| 2 | Git metadata extraction | `GitReader` reads branch, commit, remote, and history. | `ai-context-builder/src/infrastructure/readers/git_reader.py` |
| 3 | Language detection | `LanguageDetector` maps file extensions to languages. | `ai-context-builder/src/infrastructure/detectors/language_detector.py` |
| 4 | Framework detection | `FrameworkDetector` identifies frameworks from code and config. | `ai-context-builder/src/infrastructure/detectors/framework_detector.py` |
| 5 | Package manager detection | `PackageManagerDetector` identifies package manager files. | `ai-context-builder/src/infrastructure/detectors/package_manager_detector.py` |
| 6 | Documentation classification | `DocumentationDetector` classifies 17+ documentation categories. | `ai-context-builder/src/infrastructure/detectors/documentation_detector.py` |
| 7 | Dependency parsing | `DependencyParser` parses 10+ dependency formats. | `ai-context-builder/src/infrastructure/parsers/dependency_parser.py` |
| 8 | Knowledge extraction | `KnowledgeExtractor` extracts mission, vision, architecture, decisions, risks, priorities. | `ai-context-builder/src/application/extraction/knowledge_extractor.py` |
| 9 | Decision extraction | `DecisionHistoryGenerator` extracts ADRs and decisions. | `ai-context-builder/src/application/generators/decision_history_generator.py` |
| 10 | Domain concept extraction | `DomainModelGenerator` extracts domain concepts and glossary terms. | `ai-context-builder/src/application/generators/domain_model_generator.py` |
| 11 | Evidence/source tracking | `EvidenceIndexGenerator` tracks statements to sources. | `ai-context-builder/src/application/generators/evidence_index_generator.py` |
| 12 | `AI_CONTEXT.md` generation | `ContextGenerator` assembles the main context file. | `ai-context-builder/src/application/generators/context_generator.py` |
| 13 | `PROJECT_SUMMARY.md` generation | `SummaryGenerator` produces project summaries. | `ai-context-builder/src/application/generators/summary_generator.py` |
| 14 | `FILE_TREE.md` generation | `FileTreeGenerator` produces directory trees. | `ai-context-builder/src/application/generators/file_tree_generator.py` |
| 15 | `IMPORTANT_FILES.md` generation | `ImportantFilesGenerator` embeds key files. | `ai-context-builder/src/application/generators/important_files_generator.py` |
| 16 | `DEPENDENCIES.md` generation | `DependenciesGenerator` summarizes dependencies. | `ai-context-builder/src/application/generators/dependencies_generator.py` |
| 17 | `TECH_STACK.md` generation | `TechStackGenerator` summarizes tech stack. | `ai-context-builder/src/application/generators/tech_stack_generator.py` |
| 18 | `MANIFEST.json` generation | `ManifestGenerator` produces project manifest. | `ai-context-builder/src/application/generators/manifest_generator.py` |
| 19 | `KNOWLEDGE_SUMMARY.md` generation | `KnowledgeSummaryGenerator` synthesizes knowledge. | `ai-context-builder/src/application/generators/knowledge_summary_generator.py` |
| 20 | `TOP_KNOWLEDGE_SOURCES.md` generation | `TopKnowledgeSourcesGenerator` ranks sources. | `ai-context-builder/src/application/generators/top_knowledge_sources_generator.py` |
| 21 | `CROSS_PROJECT_MAP.md` generation | `CrossProjectMapGenerator` maps cross-project relationships. | `ai-context-builder/src/application/generators/cross_project_map_generator.py` |
| 22 | `COMPANY_INDEX.md` generation | `CompanyIndexGenerator` produces portfolio index. | `ai-context-builder/src/application/generators/company_index_generator.py` |
| 23 | `CLAUDE_PROJECT_READY` bundle | `ClaudeProjectReadyGenerator` produces Claude-optimized artifacts. | `ai-context-builder/src/application/generators/claude_project_ready_generator.py` |
| 24 | Parallel orchestration | `Orchestrator` and `ProjectScanner` manage multi-project scans and resume state. | `ai-context-builder/src/application/orchestrator.py`, `scanner.py` |
| 25 | Configuration loading | `Settings` and `config_schema.json` define and validate configuration. | `ai-context-builder/src/config/settings.py`, `config_schema.json` |
| 26 | CLI entry point | `prepare-ai-context` is a working CLI. | `ai-context-builder/src/cli/main.py` |

---

## B. Do Not Rebuild from EPOS

| # | Capability | Why It Already Exists | Existing Source |
|---|------------|----------------------|-----------------|
| 27 | Governance constitution | `EPOS_CONSTITUTION_v1.2.md` defines authority and AI limits. | `EPOS_CONSTITUTION_v1.2.md` |
| 28 | Governance charter | `EPOS_GOVERNANCE_CHARTER_v1.1.md` defines roles and decision matrix. | `EPOS_GOVERNANCE_CHARTER_v1.1.md` |
| 29 | Conceptual architecture | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` defines identity, reference, pointer, lifecycle. | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` |
| 30 | Identity model | Unique, permanent identifiers with type prefixes. | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` |
| 31 | Reference/pointer model | Typed links and external pointers. | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` |
| 32 | Trust domain concept | Visibility and ownership boundaries. | `EPOS_GOVERNANCE_CHARTER_v1.1.md` |
| 33 | Decision log concept | Append-only, immutable decisions. | `EPOS_GOVERNANCE_CHARTER_v1.1.md` |
| 34 | Knowledge base concept | Append-only, lifecycle-managed knowledge. | `EPOS_GOVERNANCE_CHARTER_v1.1.md` |
| 35 | Registry concept | Repository/product/person/company records. | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` |
| 36 | Weekly review process | Defined governance process. | `EPOS_GOVERNANCE_CHARTER_v1.1.md` |
| 37 | Session record concept | Record of every session. | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` |
| 38 | Authority tiers | Constitutional, architectural, strategic, tactical, operational. | `EPOS_GOVERNANCE_CHARTER_v1.1.md` |

---

## C. Do Not Build as Part of Phase 1

| # | Capability | Why It Is Out of Scope | When It Becomes Relevant |
|---|------------|----------------------|--------------------------|
| 39 | Memory Engine | Requires Phase 1 context service and event log. | Phase 3 |
| 40 | Knowledge Graph | Requires Phase 1 Core and extraction. | Phase 3 |
| 41 | Intelligence Engine | Requires Memory, Graph, and Gateway. | Phase 3 |
| 42 | AI Gateway | Requires model routing and guardrails. | Phase 3 |
| 43 | Agent runtime | Requires Gateway and Core governance. | Phase 3 |
| 44 | Dashboard | Requires Core and context service. | Phase 4 |
| 45 | Web UI | Requires dashboard and API. | Phase 4 |
| 46 | SaaS product | Requires multi-tenancy and security. | Phase 5 |
| 47 | Marketplace | Requires plugin ecosystem. | Phase 5 |
| 48 | MCP server | Requires gateway and plugin API. | Phase 3 |
| 49 | GitHub/GitLab/Slack/Notion integrations | Optional plugins. | Phase 3+ |
| 50 | VS Code / Cursor / JetBrains plugins | IDE integration. | Phase 4 |
| 51 | Vector database | Not needed for Git+Markdown core. | Phase 3 (optional) |
| 52 | LLM from scratch | Use model providers. | Never |
| 53 | New constitution or charter | EPOS already exists. | Never |

---

## D. Do Not Reintroduce

| # | Anti-Pattern | Why |
|---|--------------|-----|
| 54 | Direct AICB writes to Core | Violates human confirmation. |
| 55 | AI ratifying decisions | Violates EPOS authority. |
| 56 | Deleting records | Violates immutability. |
| 57 | Multiple sources of truth | Violates canon. |
| 58 | Hardcoded paths or config | Violates portability. |
| 59 | Ungoverned integration scripts | `ai_context_config.yaml` and `automation/build-ai-context.sh` are replaced by `eunoia` CLI. |

---

**End of 07_DO_NOT_REBUILD.md**
