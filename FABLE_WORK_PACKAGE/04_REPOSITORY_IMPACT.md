# Eunoia Intelligence Pipeline — Repository Impact

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Verify that all planned Phase 1 work fits inside the existing `ai-context-builder` repository without creating new repositories, packages, engines, or architecture.

---

## 1. Verification Statement

After reviewing `FABLE_WORK_PACKAGE/`, `INTELLIGENCE_PIPELINE/`, and the real `ai-context-builder` source tree, the implementation is strictly contained within the existing repository.

| Question | Answer |
|----------|--------|
| New repositories required? | **NO** |
| New packages (separate `pyproject.toml`) required? | **NO** |
| New engines (separate scan/extract/generate runtime) required? | **NO** |
| New architecture (new layers, new conceptual models) required? | **NO** |
| New top-level modules inside `ai_context_builder`? | **YES** — `core`, `context`, `bridges`, new extraction modules, and a new CLI entry point. |
| New files in existing directories? | **YES** — extensions to existing `domain/entities.py`, `domain/interfaces.py`, `config/settings.py`, `application/knowledge/extractor.py`, `application/orchestrator.py`, `infrastructure/filesystem.py`, `application/generators/`, and `cli.py` equivalent. |

---

## 2. Repository Topology (Frozen)

```text
ai-context-builder/
├── pyproject.toml                 # keep package name; add `eunoia` script entry
├── README.md                      # keep; update only if needed
├── src/
│   └── ai_context_builder/
│       ├── __init__.py            # keep; optional `eunoia_context_engine` alias
│       ├── cli.py                 # KEEP — `prepare-ai-context` entry point
│       ├── cli_eunoia.py          # NEW — `eunoia` CLI entry point
│       ├── config/
│       │   ├── __init__.py
│       │   ├── settings.py        # EXTEND — add eunoia config section and migration
│       │   └── config_schema.json # EXTEND — add eunoia schema
│       ├── domain/
│       │   ├── __init__.py
│       │   ├── entities.py        # EXTEND — add EPOS record types
│       │   ├── interfaces.py      # EXTEND — add Core runtime interfaces
│       │   └── exceptions.py      # KEEP
│       ├── core/                  # NEW — EPOS Core runtime and services
│       │   ├── __init__.py
│       │   ├── identity.py        # IdentityAllocator
│       │   ├── store.py           # CoreRecordStore
│       │   ├── references.py      # ReferenceResolver
│       │   ├── trust.py           # TrustFilter
│       │   ├── events.py          # EventLogger
│       │   ├── validation.py      # ValidationGate
│       │   ├── sessions.py        # SessionRecordService
│       │   ├── registry.py        # RegistryService
│       │   ├── decisions.py       # DecisionLogService
│       │   ├── knowledge.py       # KnowledgeBaseService
│       │   └── notifications.py   # NotificationService
│       ├── application/
│       │   ├── __init__.py
│       │   ├── scanner.py         # EXTEND — emit registry proposals
│       │   ├── orchestrator.py    # EXTEND — append-only, session records, validation gate
│       │   ├── knowledge/
│       │   │   ├── __init__.py
│       │   │   └── extractor.py   # EXTEND — governance, ADR formats, multi-source, typed entities
│       │   ├── extraction/
│       │   │   ├── __init__.py
│       │   │   ├── proposal_builder.py  # NEW
│       │   │   └── deduplicator.py      # NEW
│       │   ├── context/
│       │   │   ├── __init__.py
│       │   │   └── bundle.py      # NEW — ContextBundleBuilder
│       │   ├── detectors/
│       │   │   ├── __init__.py
│       │   │   ├── dependency_parser.py # REUSE
│       │   │   ├── doc_detector.py      # REUSE
│       │   │   ├── framework_detector.py# REUSE
│       │   │   ├── language_detector.py # REUSE
│       │   │   └── package_manager_detector.py # REUSE
│       │   ├── generators/
│       │   │   ├── __init__.py
│       │   │   ├── context_generator.py       # REUSE
│       │   │   ├── company_index_generator.py # EXTEND
│       │   │   ├── cross_project_map_generator.py # EXTEND
│       │   │   ├── domain_model_generator.py  # EXTEND
│       │   │   ├── evidence_index_generator.py# EXTEND
│       │   │   ├── manifest_generator.py      # EXTEND
│       │   │   ├── tech_stack_generator.py    # EXTEND
│       │   │   └── ... (remaining generators REUSE)
│       │   └── plugins.py         # NEW — plugin loader
│       ├── bridges/               # NEW — ingestion bridges
│       │   ├── __init__.py
│       │   ├── knowledge_bridge.py
│       │   ├── decision_bridge.py
│       │   ├── concept_bridge.py
│       │   ├── evidence_bridge.py
│       │   ├── manifest_bridge.py
│       │   └── portfolio_bridge.py
│       ├── infrastructure/
│       │   ├── __init__.py
│       │   ├── filesystem.py      # EXTEND — chunked reading
│       │   ├── git_reader.py      # EXTEND — canonical repo identity
│       │   └── archiver.py        # REUSE
│       └── tests/                 # EXTEND — tests for all new modules
├── FABLE_WORK_PACKAGE/            # KEEP — planning documents
│   ├── 01_ARCHITECTURE_FREEZE_REPORT.md
│   ├── 02_IMPLEMENTATION_MAPPING.md
│   ├── 03_FINAL_TASK_MAPPING.md
│   └── 04_REPOSITORY_IMPACT.md
└── docs/                          # OPTIONAL — migration guide, architecture notes
```

---

## 3. Why Each Proposed Separate Component is NOT a New Package

| Proposed Component | Disposition | Why it stays inside `ai-context-builder` |
|-------------------|-------------|------------------------------------------|
| `eunoia-platform` workspace | **REMOVED** | Not a separate workspace; all new code is in `ai-context-builder`. |
| `eunoia-domain` library | **MERGED** | Domain types added to `src/ai_context_builder/domain/entities.py`. |
| `eunoia-identity` library | **MODULE** | `src/ai_context_builder/core/identity.py` inside existing package. |
| `eunoia-references` library | **MODULE** | `src/ai_context_builder/core/references.py` inside existing package. |
| `eunoia-trust` library | **MODULE** | `src/ai_context_builder/core/trust.py` inside existing package. |
| `eunoia-events` library | **MODULE** | `src/ai_context_builder/core/events.py` inside existing package. |
| `eunoia-config` library | **EXTEND** | `Settings` already in `src/ai_context_builder/config/settings.py`. |
| `eunoia-context` library | **MODULE** | `ContextBundle` added to `domain/entities.py`; builder in `application/context/bundle.py`. |
| `eunoia-core` runtime | **MODULE** | `src/ai_context_builder/core/` package directory inside `ai_context_builder`. |
| `identifier-service` | **MODULE** | `src/ai_context_builder/core/identity.py` (no separate service process). |
| `reference-service` | **MODULE** | `src/ai_context_builder/core/references.py` (no separate service process). |
| `registry-service` | **MODULE** | `src/ai_context_builder/core/registry.py` (no separate service process). |
| `decision-log-service` | **MODULE** | `src/ai_context_builder/core/decisions.py` (no separate service process). |
| `knowledge-base-service` | **MODULE** | `src/ai_context_builder/core/knowledge.py` (no separate service process). |
| `session-record-service` | **MODULE** | `src/ai_context_builder/core/sessions.py` (no separate service process). |
| `trust-domain-service` | **MODULE** | `src/ai_context_builder/core/trust.py` (no separate service process). |
| `notification-service` | **MODULE** | `src/ai_context_builder/core/notifications.py` (no separate service process). |
| `context-service` | **MODULE** | `src/ai_context_builder/application/context/bundle.py`. |
| `scan-service` | **REUSE** | `ProjectScanner` already exists. |
| `extraction-service` | **REUSE** | `KnowledgeExtractor` already exists. |
| `export-service` | **REUSE** | `Orchestrator` and generators already exist. |
| `knowledge-bridge` | **MODULE** | `src/ai_context_builder/bridges/knowledge_bridge.py`. |
| `decision-bridge` | **MODULE** | `src/ai_context_builder/bridges/decision_bridge.py`. |
| `concept-bridge` | **MODULE** | `src/ai_context_builder/bridges/concept_bridge.py`. |
| `evidence-bridge` | **MODULE** | `src/ai_context_builder/bridges/evidence_bridge.py`. |
| `manifest-bridge` | **MODULE** | `src/ai_context_builder/bridges/manifest_bridge.py`. |
| `portfolio-bridge` | **MODULE** | `src/ai_context_builder/bridges/portfolio_bridge.py`. |
| `engines/context-engine/` | **REMOVED** | `ai-context-builder` already is the engine. |
| `eunoia-context-engine` package | **MERGED** | Keep `ai-context-builder` package name; no rename. |

---

## 4. What Will Change in the Existing Repository

### 4.1 New Directories

| Directory | Reason | Contains |
|-----------|--------|----------|
| `src/ai_context_builder/core/` | EPOS Core runtime and services | identity, store, references, trust, events, validation, sessions, registry, decisions, knowledge, notifications |
| `src/ai_context_builder/application/context/` | `EunoiaContextBundle` builder | `bundle.py` |
| `src/ai_context_builder/application/extraction/` | Extraction pipeline helpers | `proposal_builder.py`, `deduplicator.py` |
| `src/ai_context_builder/bridges/` | Ingestion bridges | knowledge, decision, concept, evidence, manifest, portfolio bridges |
| `src/ai_context_builder/tests/` (or `tests/`) | Tests for new modules | unit and integration tests |

### 4.2 Modified Existing Files

| File | Change |
|------|--------|
| `src/ai_context_builder/domain/entities.py` | Add EPOS record dataclasses (`Record`, `Identity`, `Reference`, `Pointer`, `TrustDomain`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord`, `ContextBundle`, `Event`). Extend `Evidence`, `ConfidenceLevel`, `KnowledgeContext`, `DomainConcept`, `DecisionRecord`. |
| `src/ai_context_builder/domain/interfaces.py` | Add `IRecordStore`, `IIdentityAllocator`, `IReferenceResolver`, `ITrustFilter`, `IEventLogger`. |
| `src/ai_context_builder/config/settings.py` | Add `EunoiaConfig` section; support workspace/project/CLI precedence; migrate legacy `ai_context_config.yaml`. |
| `src/ai_context_builder/config/config_schema.json` | Add `eunoia` section schema. |
| `src/ai_context_builder/application/knowledge/extractor.py` | Add governance fields, MADR/Nygard ADR parsing, multi-source mission/vision, typed entity extraction. |
| `src/ai_context_builder/application/scanner.py` | Emit registry proposals after scan. |
| `src/ai_context_builder/application/orchestrator.py` | Append-only output, session record creation, validation gate, supersession. |
| `src/ai_context_builder/infrastructure/filesystem.py` | Chunked reading and pointer generation for large files. |
| `src/ai_context_builder/infrastructure/git_reader.py` | Canonical repo identity and alias resolution. |
| `src/ai_context_builder/application/generators/company_index_generator.py` | Use `REG-` IDs and trust-domain filtering. |
| `src/ai_context_builder/application/generators/cross_project_map_generator.py` | Emit `Relationship` records and `REG-` references. |
| `src/ai_context_builder/application/generators/domain_model_generator.py` | Add relationship extraction section. |
| `src/ai_context_builder/application/generators/evidence_index_generator.py` | Emit `Reference`/`Pointer` records. |
| `src/ai_context_builder/application/generators/manifest_generator.py` | Include `REG-` ID and owner/lifecycle fields. |
| `src/ai_context_builder/application/generators/tech_stack_generator.py` | Write registry tech stack metadata. |
| `pyproject.toml` | Add `eunoia` script entry point; keep `prepare-ai-context` entry. |

### 4.3 Unchanged Existing Files

| File | Why it stays unchanged |
|------|------------------------|
| `src/ai_context_builder/cli.py` | `prepare-ai-context` must keep working as-is. |
| `src/ai_context_builder/application/detectors/dependency_parser.py` | Already parses 10+ dependency formats; no change needed. |
| `src/ai_context_builder/application/detectors/language_detector.py` | Already detects languages; no change needed. |
| `src/ai_context_builder/application/detectors/framework_detector.py` | Already detects frameworks; no change needed. |
| `src/ai_context_builder/application/detectors/package_manager_detector.py` | Already detects package managers; no change needed. |
| `src/ai_context_builder/application/detectors/doc_detector.py` | Already classifies documentation; no change needed. |
| `src/ai_context_builder/application/generators/context_generator.py` | `AI_CONTEXT.md` template remains valid. |
| `src/ai_context_builder/application/generators/summary_generator.py` | Project summary remains valid. |
| `src/ai_context_builder/application/generators/file_tree_generator.py` | File tree generation remains valid. |
| `src/ai_context_builder/application/generators/important_files_generator.py` | Important files selection remains valid. |
| `src/ai_context_builder/infrastructure/archiver.py` | ZIP creation remains valid. |

---

## 5. Why No New Module is Required for Future Out-of-Scope Components

| Future Component | Current AICB Capability | Why it is not needed now |
|------------------|------------------------|--------------------------|
| Memory Engine | `EunoiaContextBundle` + Event log | Phase 1 context service is sufficient. |
| Knowledge Graph | Core records and `Reference`/`Pointer` | Relationships can be stored as records; no graph DB needed. |
| Intelligence Engine | `KnowledgeExtractor` + `ContextBundle` | Reasoning is not required for Phase 1. |
| AI Gateway | Optional LLM stage in `KnowledgeExtractor` | Model routing is not required. |
| Agent Runtime | `eunoia` CLI + context bundles | No long-running agents needed. |
| Dashboard / Web UI | CLI outputs | Visualization is Phase 2+. |
| SaaS / Marketplace | Local CLI | Multi-tenancy is Phase 2+. |
| MCP Server | Plugin API | IDE/agent protocol is optional. |
| Vector Database | File+Markdown core | Retrieval uses file system and indexes. |
| LLM from scratch | Use model providers | Not needed. |

---

## 6. Final Impact Summary

| Impact Type | Count | Notes |
|-------------|-------|-------|
| New directories | 4 | `core`, `application/context`, `application/extraction`, `bridges` |
| New modules | 18 | identity, store, references, trust, events, validation, sessions, registry, decisions, knowledge, notifications, bundle builder, proposal builder, deduplicator, 6 bridges, plugin loader |
| Modified existing files | 16 | domain, config, scanner, orchestrator, filesystem, git_reader, generators, pyproject.toml |
| Unchanged existing files | 11 | CLI, detectors, generators, archiver |
| New repositories | 0 | All code in `ai-context-builder` |
| New packages | 0 | Package name remains `ai-context-builder` |
| New engines | 0 | Engine is AICB itself |
| New architecture | 0 | Architecture documents are frozen; implementation follows them |

---

## 7. Conclusion

The implementation is **strictly contained within the existing `ai-context-builder` repository**. No new repositories, packages, or engines are required. New functionality is added as modules and extensions inside the existing package, while existing `ProjectScanner`, `KnowledgeExtractor`, `Orchestrator`, and generators are reused and extended. The repository is ready for immediate implementation execution.

---

*End of 04_REPOSITORY_IMPACT.md*
