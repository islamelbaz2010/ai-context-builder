# Eunoia Intelligence Pipeline — Architecture Freeze Report

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Final architecture mapping for Phase 1 implementation. All planning decisions are frozen. No new repositories, packages, engines, or architecture will be introduced.

---

## 1. Freeze Principles

This report reclassifies every planned feature from `FABLE_WORK_PACKAGE/` and `INTELLIGENCE_PIPELINE/` against the **real** `ai-context-builder` source tree. The architecture is frozen as follows:

- The `ai-context-builder` repository is the only implementation workspace.
- All new code is added as modules under the existing `src/ai_context_builder/` package.
- Existing AICB classes are reused where they already exist.
- Gaps are filled by extending existing classes or adding new modules inside the existing package.
- No separate `eunoia-platform`, `eunoia-context-engine`, or `engines/` package is created.
- `prepare-ai-context` CLI is kept unchanged and operational.
- A new `eunoia` CLI command is added as an additional entry point in the same package.

---

## 2. Reuse / Extend / Merge / Remove / Keep Legend

| Classification | Meaning |
|---------------|---------|
| **REUSE** | Use an existing AICB class, module, or file without structural change. |
| **EXTEND** | Add capabilities to an existing AICB class or add a new module under `ai_context_builder`. |
| **MERGE** | Combine two planned concepts into one existing AICB concept. |
| **REMOVE** | Do not build; explicitly out of scope or already handled by existing AICB code. |
| **KEEP** | Preserve as-is. |

---

## 3. Feature Classification

### 3.1 Core Domain & Shared Libraries

| Planned Feature | Classification | Existing AICB Asset | Rationale |
|----------------|----------------|---------------------|-----------|
| `eunoia-domain` shared library | **EXTEND** | `src/ai_context_builder/domain/entities.py` | EPOS `Record`, `Identity`, `Reference`, `Pointer`, `Evidence`, `ConfidenceLevel`, `TrustDomain`, `ContextBundle`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord` are added to the existing domain module. |
| `eunoia-identity` library | **EXTEND** | New `src/ai_context_builder/core/identity.py` | ID allocation is a new capability but implemented as a module inside the existing package, not a separate library. |
| `eunoia-references` library | **EXTEND** | New `src/ai_context_builder/core/references.py` | Reference/pointer validation and integrity are new capabilities but live inside the existing package. |
| `eunoia-trust` library | **EXTEND** | New `src/ai_context_builder/core/trust.py` | Trust-domain rules are a new module, not a separate package. |
| `eunoia-events` library | **EXTEND** | New `src/ai_context_builder/core/events.py` | Append-only event log is a new module, not a separate package. |
| `eunoia-config` library | **EXTEND** | `src/ai_context_builder/config/settings.py` | Existing `Settings` already loads YAML and migrates old config. Add `eunoia` section and project-level override handling. |
| `eunoia-context` library | **EXTEND** | `src/ai_context_builder/domain/entities.py` + `src/ai_context_builder/application/context/` | `EunoiaContextBundle` schema is added to existing domain entities; context bundle builder is a new application module. |

### 3.2 Core Runtime & Services

| Planned Feature | Classification | Existing AICB Asset | Rationale |
|----------------|----------------|---------------------|-----------|
| `eunoia-core` runtime | **EXTEND** | New `src/ai_context_builder/core/` package | Core record read/write, immutability, and supersession are new capabilities but implemented inside `ai_context_builder.core`. |
| `identifier-service` | **EXTEND** | `src/ai_context_builder/core/identity.py` | Service is a thin wrapper around `IdentityAllocator`; not a separate package. |
| `reference-service` | **EXTEND** | `src/ai_context_builder/core/references.py` | Service is a thin wrapper around `ReferenceResolver` and integrity checks. |
| `registry-service` | **EXTEND** | `src/ai_context_builder/core/registry.py` | Reads/writes `registry/REG-...` records using `CoreRecordStore`. |
| `decision-log-service` | **EXTEND** | `src/ai_context_builder/core/decisions.py` | Reads/writes `decisions/DL-...` records using `CoreRecordStore`. |
| `knowledge-base-service` | **EXTEND** | `src/ai_context_builder/core/knowledge.py` | Reads/writes `knowledge/KB-...` records using `CoreRecordStore`. |
| `session-record-service` | **EXTEND** | `src/ai_context_builder/core/sessions.py` | Reads/writes `sessions/SES-...` records using `CoreRecordStore`. |
| `trust-domain-service` | **EXTEND** | `src/ai_context_builder/core/trust.py` | Trust-domain validation logic. |
| `notification-service` | **EXTEND** | `src/ai_context_builder/core/notifications.py` | Authority notification logic; writes pending proposals to a queue and logs events. |
| `context-service` | **EXTEND** | `src/ai_context_builder/application/context/bundle.py` | Builds `EunoiaContextBundle` from Core records. |
| `scan-service` | **REUSE** | `src/ai_context_builder/application/scanner.py` | `ProjectScanner` already performs scanning; CLI `eunoia scan` calls it. |
| `extraction-service` | **REUSE** | `src/ai_context_builder/application/knowledge/extractor.py` | `KnowledgeExtractor` already extracts knowledge, decisions, concepts, evidence. |
| `export-service` | **REUSE** | `src/ai_context_builder/application/orchestrator.py` + generators | Existing `Orchestrator` writes `ai-ready` and `CLAUDE_PROJECT_READY`. |

### 3.3 Ingestion Bridges

| Planned Feature | Classification | Existing AICB Asset | Rationale |
|----------------|----------------|---------------------|-----------|
| `knowledge-bridge` | **EXTEND** | New `src/ai_context_builder/bridges/knowledge_bridge.py` | New module; transforms `KnowledgeContext` into `proposals/knowledge/`. |
| `decision-bridge` | **EXTEND** | New `src/ai_context_builder/bridges/decision_bridge.py` | New module; transforms `DecisionRecord` into `proposals/decisions/`. |
| `concept-bridge` | **EXTEND** | New `src/ai_context_builder/bridges/concept_bridge.py` | New module; transforms `DomainConcept` into `proposals/knowledge/`. |
| `evidence-bridge` | **EXTEND** | New `src/ai_context_builder/bridges/evidence_bridge.py` | New module; transforms `Evidence` into `references/` and `pointers/`. |
| `manifest-bridge` | **EXTEND** | New `src/ai_context_builder/bridges/manifest_bridge.py` | New module; transforms `MANIFEST.json` output into `proposals/registry/`. |
| `portfolio-bridge` | **EXTEND** | New `src/ai_context_builder/bridges/portfolio_bridge.py` | New module; transforms `CROSS_PROJECT_MAP.md` into `proposals/registry/REL-...`. |

### 3.4 Extraction & Knowledge Pipeline

| Planned Feature | Classification | Existing AICB Asset | Rationale |
|----------------|----------------|---------------------|-----------|
| Governance-aware extraction | **EXTEND** | `src/ai_context_builder/application/knowledge/extractor.py` | Extend `KnowledgeExtractor` to emit `proposed_authority_tier`, `proposed_by`, `proposed_at`, `status: PROPOSED`. |
| Hybrid decision / mission / vision extractor | **EXTEND** | `src/ai_context_builder/application/knowledge/extractor.py` | Extend `_parse_adr` and `_extract_vision_mission` for MADR/Nygard/lightweight formats and multi-source mission/vision. |
| Identity, reference, and supersession pipeline | **EXTEND** | New `src/ai_context_builder/application/extraction/proposal_builder.py` | New module wraps `KnowledgeExtractor` and `IdentityAllocator` to build proposals. |
| EPOS ID assignment | **EXTEND** | `src/ai_context_builder/core/identity.py` | New module; not a separate package. |
| Multi-source mission & vision extraction | **EXTEND** | `src/ai_context_builder/application/knowledge/extractor.py` | Add `MISSION.md`, `VISION.md`, `BUSINESS.md`, governance, and `package.json`/`pyproject.toml` description sources. |
| Typed entity extraction | **EXTEND** | `src/ai_context_builder/application/knowledge/extractor.py` | Extend `DomainConcept` kind inference to `entity|product|service|role|concept|term`. |
| Entity relationship extraction | **EXTEND** | `src/ai_context_builder/application/generators/domain_model_generator.py` | Extend `DOMAIN_MODEL.md` relationships section. |
| Domain model / glossary → KB bridge | **EXTEND** | `src/ai_context_builder/bridges/concept_bridge.py` | Reuses `DomainConcept` extraction from `KnowledgeExtractor`. |
| Cross-project relationship extraction | **EXTEND** | `src/ai_context_builder/application/generators/cross_project_map_generator.py` | Reuse `DependencyParser` output to infer shared dependencies and `depends-on`/`shares-tech`. |
| Duplicate detection / canonical objects | **EXTEND** | New `src/ai_context_builder/application/extraction/deduplicator.py` | New module; called by `Orchestrator` after extraction. |
| Evidence-to-reference / pointer normalization | **EXTEND** | `src/ai_context_builder/bridges/evidence_bridge.py` | Converts `Evidence` to `Reference`/`Pointer`. |
| Broken reference / pointer detection | **EXTEND** | `src/ai_context_builder/core/references.py` | Integrity check on `references/` and `pointers/` after build. |
| Chunked knowledge extraction | **EXTEND** | `src/ai_context_builder/infrastructure/filesystem.py` | Extend `FileSystemReader.read_file_info` to summarize large files and emit line-range `Pointer`. |
| Trust-domain filtering | **EXTEND** | `src/ai_context_builder/core/trust.py` | Filter files and records during scan and context bundle build. |

### 3.5 Registry & Context

| Planned Feature | Classification | Existing AICB Asset | Rationale |
|----------------|----------------|---------------------|-----------|
| Registry auto-discovery | **EXTEND** | `src/ai_context_builder/application/scanner.py` + `src/ai_context_builder/application/generators/manifest_generator.py` | Reuse `FileSystemReader.discover_projects` and `ManifestGenerator` to emit `REG-REPO-...` proposals. |
| Repository identity and alias resolution | **EXTEND** | `src/ai_context_builder/infrastructure/git_reader.py` | Extend `GitReader` to derive canonical identity from remote URL + local path. |
| Project registry enrichment | **EXTEND** | `src/ai_context_builder/application/generators/tech_stack_generator.py` + `DependencyParser` | Reuse `TechStack` and `DependencySet` to populate `registry/REG-REPO-...`. |
| Task-scoped context bundle and relevance | **EXTEND** | `src/ai_context_builder/application/context/bundle.py` | New module; builds `EunoiaContextBundle` from `CoreRecordStore` with trust-domain and relevance filtering. |
| `EunoiaContextBundle` generation | **EXTEND** | `src/ai_context_builder/application/context/bundle.py` | Same as above; reused for `eunoia context`. |
| Portfolio index aligned with registry | **EXTEND** | `src/ai_context_builder/application/generators/company_index_generator.py` | Modify to use `REG-...` IDs and trust-domain filtering. |
| Append-only ai-ready output | **EXTEND** | `src/ai_context_builder/application/orchestrator.py` | Modify `Orchestrator` to write new versions with `supersedes` and never overwrite. |
| Pre-publish validation pipeline | **EXTEND** | New `src/ai_context_builder/core/validation.py` | Validation gate for ID, reference, trust, evidence, authority. |

### 3.6 CLI & Workspace

| Planned Feature | Classification | Existing AICB Asset | Rationale |
|----------------|----------------|---------------------|-----------|
| `eunoia` CLI (`init`, `scan`, `propose`, `confirm`, `context`, `review`) | **EXTEND** | New `src/ai_context_builder/cli/eunoia.py` | New entry point added to `pyproject.toml`; does not replace `prepare-ai-context`. |
| `prepare-ai-context` CLI | **KEEP** | `src/ai_context_builder/cli.py` | Kept unchanged as a separate command. |
| `eunoia init` workspace creation | **EXTEND** | `src/ai_context_builder/cli/eunoia.py` + `src/ai_context_builder/core/workspace.py` | Creates EPOS-like directory structure and README. |
| `ai_context_config.yaml` migration | **EXTEND** | `src/ai_context_builder/config/settings.py` | `Settings.load` accepts legacy `ai_context_config.yaml` and logs migration. |
| `automation/build-ai-context.sh` replacement | **REMOVE** | — | Replaced by `eunoia scan`; no code changes. |
| `eunoia-config` project-level overrides | **EXTEND** | `src/ai_context_builder/config/settings.py` | Add workspace + project + CLI precedence. |
| Detector / generator plugin API | **EXTEND** | `src/ai_context_builder/domain/interfaces.py` + `src/ai_context_builder/application/plugins.py` | Reuse existing `IFileSystemReader`, `IDocumentationDetector`, `IOutputGenerator`; add entry-point loader. |

### 3.7 Packaging & Workspace

| Planned Feature | Classification | Existing AICB Asset | Rationale |
|----------------|----------------|---------------------|-----------|
| `eunoia-context-engine` package | **MERGE** | `ai-context-builder` package | Keep package name `ai-context-builder`; do not rename or create a new package. |
| `eunoia-platform` workspace | **REMOVE** | — | Not a separate workspace; all new code lives in `ai-context-builder`. |
| `engines/context-engine/` directory | **REMOVE** | — | Not needed; `ai-context-builder` already contains the engine. |
| `libs/` directory | **REMOVE** | — | Shared libraries are submodules under `src/ai_context_builder/`, not separate `libs/`. |
| `services/` directory as separate packages | **REMOVE** | — | Services are submodules under `src/ai_context_builder/services/`, not separate packages. |
| `bridges/` directory as separate packages | **REMOVE** | — | Bridges are submodules under `src/ai_context_builder/bridges/`, not separate packages. |
| `ai-context-builder` package | **KEEP** | `pyproject.toml` | Package name and entry point `prepare-ai-context` are preserved. |

### 3.8 Out of Scope (Phase 1)

| Planned Feature | Classification | Rationale |
|----------------|----------------|-----------|
| Memory Engine | **REMOVE** | Out of scope; requires Phase 1 context service and event log. |
| Knowledge Graph | **REMOVE** | Out of scope; requires Core and extraction. |
| Intelligence Engine | **REMOVE** | Out of scope; requires Memory, Graph, Gateway. |
| AI Gateway | **REMOVE** | Out of scope; requires model routing and guardrails. |
| Agent runtime | **REMOVE** | Out of scope; requires Gateway and Core governance. |
| Dashboard / Web UI | **REMOVE** | Out of scope; visualization product. |
| SaaS / Marketplace | **REMOVE** | Out of scope; multi-tenant product. |
| MCP server | **REMOVE** | Out of scope; requires plugin ecosystem. |
| GitHub/Slack/Notion/IDE integrations | **REMOVE** | Out of scope; optional plugins. |
| Vector database | **REMOVE** | Out of scope; not needed for Git+Markdown core. |
| LLM from scratch | **REMOVE** | Never in scope; use model providers if needed. |
| New constitution / charter / conceptual architecture | **REMOVE** | EPOS already owns the canon; no edits. |

### 3.9 Repository Artifacts

| Planned Artifact | Classification | Existing AICB Asset | Rationale |
|------------------|----------------|---------------------|-----------|
| `00-Eunoia-Portfolio-OS/README.md` | **EXTEND** | Created by `eunoia init` in target workspace | Not a new project; the workspace initializer writes the README. |
| `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/` | **EXTEND** | Created by `eunoia init` in target workspace | Directories are created by the CLI; code lives in `ai-context-builder`. |
| `README.md` per library/service | **REMOVE** | — | No separate libraries/services; README will be one `docs/` folder in `ai-context-builder`. |
| `eunoia-platform/CONTRIBUTING.md` | **REMOVE** | — | No separate platform; add `CONTRIBUTING.md` to `ai-context-builder` if needed. |
| `eunoia-platform/ARCHITECTURE.md` | **REMOVE** | — | No separate platform; keep docs in `FABLE_WORK_PACKAGE/` and `docs/`. |
| `docs/api/` | **REMOVE** | — | Phase 1 APIs are internal Python modules; no public API docs required. |
| `docs/migration.md` | **EXTEND** | `ai-context-builder/docs/migration.md` | Optional migration guide for `ai_context_config.yaml`. |

---

## 4. Freeze Summary

| Classification | Count |
|---------------|-------|
| REUSE | 7 |
| EXTEND | 45 |
| MERGE | 1 |
| REMOVE | 24 |
| KEEP | 2 |
| **Total** | **79** |

**Architecture is frozen. No redesign, no new repositories, no new packages. The next phase is implementation execution only.**

---

*End of 01_ARCHITECTURE_FREEZE_REPORT.md*
