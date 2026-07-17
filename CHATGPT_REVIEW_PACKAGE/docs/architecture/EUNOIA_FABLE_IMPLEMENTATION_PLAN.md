# Eunoia Fable Implementation Plan

**Version:** 1.0  
**Date:** 2026-07-16  
**Purpose:** The single document Fable should read before writing code. It defines what Fable must build, what already exists, what must be reused, what must never be built, and how everything fits together.

---

## 1. Fable's Mandate

Fable is the first implementation team. Fable does not design from scratch. Fable builds the integration layer and the Core runtime that turns EPOS and AI Context Builder into one platform.

**Fable's goal:** Build the minimum coherent platform that
- preserves EPOS as canon,
- reuses AI Context Builder as the context engine,
- adds the shared libraries and services needed for future modules,
- and produces a working `eunoia` CLI.

---

## 2. What Fable MUST NOT Build

| Do Not Build | Reason | Existing Solution |
|--------------|--------|-------------------|
| A new context engine | `ai-context-builder` already scans, extracts, and generates context. | Reuse AICB. |
| A new project scanner | `FileSystemReader` and `ProjectScanner` work. | Reuse AICB. |
| A new git reader | `GitReader` works. | Reuse AICB. |
| New language/framework/package detectors | `LanguageDetector`, `FrameworkDetector`, `PackageManagerDetector` work. | Reuse AICB. |
| New dependency parsers | `DependencyParser` covers 10+ formats. | Reuse AICB. |
| New documentation classifier | `DocumentationDetector` classifies 17+ categories. | Reuse AICB. |
| New knowledge extraction pipeline | `KnowledgeExtractor` extracts mission, vision, architecture, decisions, concepts, risks, priorities. | Reuse AICB. |
| New decision extraction logic | `DecisionHistoryGenerator` and ADR parser work. | Reuse AICB. |
| New domain concept extraction | `DomainModelGenerator` and glossary extraction work. | Reuse AICB. |
| New evidence/source tracking | `EvidenceIndexGenerator` exists. | Reuse AICB. |
| New generators for `AI_CONTEXT.md`, `PROJECT_SUMMARY.md`, etc. | AICB generators already produce these. | Reuse AICB. |
| A new governance system | EPOS Constitution/Charter/Conceptual Architecture already define governance. | Reuse EPOS. |
| A new constitution | `EPOS_CONSTITUTION_v1.2.md` is authoritative. | Reuse EPOS. |
| A new charter | `EPOS_GOVERNANCE_CHARTER_v1.1.md` is authoritative. | Reuse EPOS. |
| A new identity/reference model | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` defines it. | Reuse EPOS. |
| A new vector database | Not needed for the first platform. | Use Git + Markdown. |
| A new LLM | Use model providers. | Claude, OpenAI, etc. as plugins. |
| A new web framework | Not needed for the first phase. | Build CLI first. |
| A new dashboard framework | Not needed for the first phase. | Build services first. |
| A new SaaS billing system | Not needed for the first phase. | Future product. |
| A new marketplace | Not needed for the first phase. | Future product. |
| A new desktop app | Not needed for the first phase. | Future product. |
| A new MCP server | Not needed for the first phase. | Plugin, future. |
| A new AI Gateway | Not needed for the first phase. | Service, future. |
| A new Agent runtime | Not needed for the first phase. | Service, future. |
| A new Memory Engine | Not needed for the first phase. | Module, future. |
| A new Knowledge Graph | Not needed for the first phase. | Module, future. |
| A new Intelligence Engine | Not needed for the first phase. | Module, future. |

---

## 3. What Fable MUST Build

### 3.1 P0 — Core Foundation

| # | Component | What It Does | Why Fable Must Build It |
|---|-----------|--------------|--------------------------|
| 1 | `eunoia-domain` library | Shared entities, interfaces, value objects, enums. | AICB and Core must speak the same language. |
| 2 | `eunoia-identity` library | ID allocation, validation, dereference. | Every record needs a permanent ID. |
| 3 | `eunoia-references` library | Reference/pointer model, validation, traversal. | Cross-record provenance and links. |
| 4 | `eunoia-trust` library | Trust domain rules, visibility checks. | Boundaries for access. |
| 5 | `eunoia-events` library | Append-only event log. | Audit every significant action. |
| 6 | `eunoia-config` library | YAML/JSON schema loading, validation, migration. | AICB config becomes platform-wide. |
| 7 | `eunoia-core` runtime | Read, validate, write EPOS records. Enforce governance. | The canonical source of truth. |
| 8 | `registry-service` | CRUD for Registry Entities. | EPOS Registry is conceptual; needs implementation. |
| 9 | `decision-log-service` | Append-only Decision Log. | EPOS Decision Log is conceptual; needs implementation. |
| 10 | `knowledge-base-service` | Append-only Knowledge Base. | EPOS Knowledge Base is conceptual; needs implementation. |
| 11 | `session-record-service` | Create/close/query Session Records. | EPOS Session Record is conceptual; needs implementation. |
| 12 | `trust-domain-service` | Runtime visibility checks. | Enforce who can see what. |
| 13 | `identifier-service` | Runtime ID allocation. | Allocate `REG-`, `DL-`, `KB-`, `SES-`, `WR-` IDs. |
| 14 | `reference-service` | Runtime reference creation/validation. | Cross-record links. |
| 15 | `notification-service` | Notify humans of pending confirmations. | Human confirmation is required by EPOS. |
| 16 | `context-service` | Generate context bundles for sessions. | EPOS protocol + AICB engine = context service. |
| 17 | `scan-service` | Discover and scan repositories. | Wrap AICB scanning. |
| 18 | `extraction-service` | Extract knowledge/decisions/concepts. | Wrap AICB extraction. |
| 19 | `export-service` | Generate `ai-ready`, `CLAUDE_PROJECT_READY`, etc. | Wrap AICB generators. |
| 20 | `eunoia` CLI | Single command for scan, context, propose, confirm, review. | Developer experience. |
| 21 | Ingestion bridges | AICB outputs → Core proposals (`knowledge-bridge`, `decision-bridge`, `concept-bridge`, `evidence-bridge`, `manifest-bridge`, `portfolio-bridge`). | Connect AICB to EPOS. |
| 22 | `EunoiaContextBundle` format | Standard task-scoped context bundle. | All AI sessions consume the same bundle. |
| 23 | Human confirmation workflow | Propose → Review → Confirm → Ratify. | EPOS requires human ratification. |
| 24 | Repository Architecture | Populate `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `templates/`, `dashboard/` directories. | EPOS WP-10. |
| 25 | README.md for EPOS | Project orientation. | Currently empty. |

### 3.2 P1 — Hardening and Integration

| # | Component | What It Does | Why |
|---|-----------|--------------|-----|
| 26 | `eunoia-context-engine` package | Refactored `ai-context-builder` using `eunoia-domain` and `eunoia-config`. | Make AICB a platform citizen. |
| 27 | Immutability for AICB output | Append-only, no overwrites. | EPOS principle. |
| 28 | Trust-domain controls for AICB | Filter output by visibility. | EPOS principle. |
| 29 | Registry auto-discovery | AICB discovery → Registry entries. | Link code to governance. |
| 30 | Tech stack metadata for Registry | AICB detection → Registry metadata. | Enrich entities. |
| 31 | Dependency metadata for Registry | AICB parsing → Registry metadata. | Enrich entities. |
| 32 | Governance Health Score | Implement Charter Section 12. | Weekly review input. |
| 33 | `eunoia` plugin loader | Standard plugin API. | Enable future plugins. |
| 34 | `claude-export-plugin` | Existing AICB output as plugin. | Decouple export formats. |
| 35 | `ai-ready-export-plugin` | Existing AICB output as plugin. | Decouple export formats. |
| 36 | `custom-detector-plugin` API | Add new detectors. | AICB extensibility. |
| 37 | `custom-generator-plugin` API | Add new generators. | AICB extensibility. |
| 38 | Session auto-recording | AICB runs recorded as Session Records. | EPOS requirement. |
| 39 | Broken reference detection | Validate references/pointers. | Data integrity. |
| 40 | `eunoia` workspace initializer | `eunoia init` creates a new platform workspace. | Onboarding. |

### 3.3 P2 — Future Foundations

| # | Component | What It Does | Why |
|---|-----------|--------------|-----|
| 41 | `memory-engine` module | Store and retrieve context-derived memory. | Future Intelligence layer. |
| 42 | `knowledge-graph` module | Graph of entities and concepts. | Future Intelligence layer. |
| 43 | `intelligence-engine` module | Reasoning, synthesis, recommendations. | Future Intelligence layer. |
| 44 | `gateway-service` | Route prompts to models, enforce guardrails. | Future AI Gateway. |
| 45 | `agent-service` | Spawn and supervise agents. | Future Agents. |
| 46 | `dashboard` product | Visualize health, reviews, portfolio. | Future Dashboard. |
| 47 | `web-ui` product | Browser interface. | Future Web UI. |
| 48 | `mcp-plugin` | Model Context Protocol integration. | Future MCP. |
| 49 | `github-integration-plugin` | Pull PR/issue metadata. | AICB backlog. |
| 50 | `saas` product | Multi-tenant cloud. | Future SaaS. |

---

## 4. What Fable Reuses

| Source | What to Reuse | Destination | Estimated Hours Saved |
|--------|---------------|-------------|----------------------|
| AICB `FileSystemReader` | Project discovery, file walking, ignore rules | `eunoia-scanner` library + `scan-service` | 50 |
| AICB `DocumentationDetector` | Documentation classification | `eunoia-scanner` + `extraction-service` | 40 |
| AICB `LanguageDetector` | Language detection | `eunoia-scanner` | 30 |
| AICB `FrameworkDetector` | Framework detection | `eunoia-scanner` | 30 |
| AICB `PackageManagerDetector` | Package manager detection | `eunoia-scanner` | 20 |
| AICB `DependencyParser` | Dependency parsing | `eunoia-scanner` | 30 |
| AICB `GitReader` | Git metadata | `eunoia-git` library | 20 |
| AICB `KnowledgeExtractor` | Knowledge extraction | `eunoia-extractor` library | 120 |
| AICB `DecisionHistoryGenerator` | Decision extraction | `eunoia-extractor` | 40 |
| AICB `DomainModelGenerator` | Concept extraction | `eunoia-extractor` | 40 |
| AICB `EvidenceIndexGenerator` | Evidence tracking | `eunoia-extractor` | 30 |
| AICB `ContextGenerator` | `AI_CONTEXT.md` generation | `eunoia-context-engine` | 60 |
| AICB `ImportantFilesGenerator` | Important files embedding | `eunoia-context-engine` | 25 |
| AICB `SummaryGenerator` | `PROJECT_SUMMARY.md` | `eunoia-context-engine` | 15 |
| AICB `FileTreeGenerator` | `FILE_TREE.md` | `eunoia-context-engine` | 15 |
| AICB `DependenciesGenerator` | `DEPENDENCIES.md` | `eunoia-context-engine` | 15 |
| AICB `TechStackGenerator` | `TECH_STACK.md` | `eunoia-context-engine` | 15 |
| AICB `ManifestGenerator` | `MANIFEST.json` | `eunoia-context-engine` | 15 |
| AICB `CompanyIndexGenerator` | Portfolio index | `eunoia-context-engine` + `dashboard` | 40 |
| AICB `CrossProjectMapGenerator` | Cross-project map | `eunoia-context-engine` + `knowledge-graph` | 40 |
| AICB `ClaudeProjectReadyGenerator` | Claude export | `claude-export-plugin` | 30 |
| AICB `Settings` + `config_schema.json` | Configuration loading | `eunoia-config` | 30 |
| AICB `Orchestrator` + `ProjectScanner` | Parallel scan, resume | `scan-service` | 60 |
| AICB `Archiver` | ZIP output | `export-service` | 10 |
| AICB CLI (`prepare-ai-context`) | Command-line entry point | `eunoia` CLI subcommand | 35 |
| EPOS Constitution/Charter | Governance, authority, identity, trust | `eunoia-core`, `eunoia-governance` | 100+ |
| EPOS Conceptual Architecture | Record, identity, reference, pointer model | `eunoia-domain`, `eunoia-identity`, `eunoia-references` | 80+ |
| EPOS Master Execution Plan | Work package structure | `eunoia-platform` roadmap | 20 |

**Total estimated hours saved by reuse:** ~800+ engineering hours.

---

## 5. What Becomes Libraries, Services, APIs, and Plugins

### Libraries

| Library | Source | Built From |
|---------|--------|------------|
| `eunoia-domain` | New | EPOS Conceptual Architecture + AICB entities |
| `eunoia-identity` | New | EPOS ID formats |
| `eunoia-references` | New | EPOS Reference/Pointer model |
| `eunoia-trust` | New | EPOS Trust Domain |
| `eunoia-events` | New | EPOS event log |
| `eunoia-config` | AICB `Settings` | Refactor and extend |
| `eunoia-scanner` | AICB `FileSystemReader`, detectors, parser | Extract and package |
| `eunoia-git` | AICB `GitReader` | Extract and package |
| `eunoia-extractor` | AICB `KnowledgeExtractor`, generators | Extract and package |
| `eunoia-generator` | AICB generators | Extract and package |
| `eunoia-context` | New | `EunoiaContextBundle` format |
| `eunoia-connector` | New | HTTP/GraphQL/MCP adapters |
| `eunoia-security` | New | Auth, tokens, SSO |

### Services

| Service | Built From | Notes |
|---------|------------|-------|
| `context-service` | AICB `ContextGenerator` + EPOS relevance protocol | Main integration point |
| `scan-service` | AICB `Orchestrator` / `ProjectScanner` | |
| `extraction-service` | AICB `KnowledgeExtractor` + `DecisionHistoryGenerator` | |
| `export-service` | AICB generators + `EunoiaContextBundle` | |
| `registry-service` | New EPOS implementation | |
| `decision-log-service` | New EPOS implementation | |
| `knowledge-base-service` | New EPOS implementation | |
| `session-record-service` | New EPOS implementation | |
| `trust-domain-service` | New EPOS implementation | |
| `identifier-service` | New EPOS implementation | |
| `reference-service` | New EPOS implementation | |
| `notification-service` | New | |
| `gateway-service` | Future | Not for Fable Phase 1 |
| `agent-service` | Future | Not for Fable Phase 1 |

### APIs

| API | Type | Built From |
|-----|------|------------|
| Core API | Internal (Python) + optional REST | `eunoia-core` |
| Context API | Internal/REST | `context-service` |
| Scan API | Internal | `scan-service` |
| Extraction API | Internal | `extraction-service` |
| Export API | Internal | `export-service` |
| Registry API | Internal/REST | `registry-service` |
| Decision Log API | Internal/REST | `decision-log-service` |
| Knowledge Base API | Internal/REST | `knowledge-base-service` |
| Session Record API | Internal/REST | `session-record-service` |
| Trust Domain API | Internal | `trust-domain-service` |
| Gateway API | Future/REST | `gateway-service` |
| Agent API | Future/REST | `agent-service` |

### Plugins

| Plugin | Built From | Host |
|--------|------------|------|
| `ai-ready-export-plugin` | AICB core generators | `export-service` |
| `claude-export-plugin` | AICB `ClaudeProjectReadyGenerator` | `export-service` |
| `custom-detector-plugin` | AICB detector interface | `scan-service` |
| `custom-generator-plugin` | AICB generator interface | `export-service` |
| `github-integration-plugin` | New | `scan-service` / `agent-service` |
| `mcp-plugin` | Future | `gateway-service` |
| `slack-plugin` | Future | `notification-service` |

---

## 6. Fable Phase 1 Deliverables

By the end of Fable Phase 1, the following must exist and be tested:

1. `eunoia-platform` repository initialized with `eunoia-domain`, `eunoia-identity`, `eunoia-references`, `eunoia-trust`, `eunoia-events`, `eunoia-config` libraries.
2. `eunoia-core` runtime that reads/writes EPOS records.
3. Core services: `registry-service`, `decision-log-service`, `knowledge-base-service`, `session-record-service`, `trust-domain-service`, `identifier-service`, `reference-service`, `notification-service`.
4. `eunoia-context-engine` package (refactored AICB).
5. Context services: `context-service`, `scan-service`, `extraction-service`, `export-service`.
6. Ingestion bridges: `knowledge-bridge`, `decision-bridge`, `concept-bridge`, `evidence-bridge`, `manifest-bridge`, `portfolio-bridge`.
7. `eunoia` CLI with `scan`, `context`, `propose`, `confirm`, `review`, `init` commands.
8. `EunoiaContextBundle` format.
9. Human confirmation workflow.
10. Repository Architecture populated (`architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `templates/`, `dashboard/`).
11. EPOS `README.md`.
12. Integration tests for all critical paths.

---

## 7. Fable Phase 2 Deliverables

1. `eunoia-context-engine` published as a package.
2. Immutability and trust-domain controls for AICB output.
3. Registry auto-discovery from AICB scanning.
4. Tech stack and dependency metadata in Registry.
5. Governance Health Score.
6. Plugin loader and `custom-detector-plugin` / `custom-generator-plugin` APIs.
7. Session auto-recording for AICB runs.
8. Broken reference detection.
9. `eunoia` workspace initializer.

---

## 8. Fable Phase 3 Deliverables (Future)

1. `memory-engine` module.
2. `knowledge-graph` module.
3. `intelligence-engine` module.
4. `gateway-service` and `agent-service`.
5. `dashboard` and `web-ui`.
6. `mcp-plugin` and `github-integration-plugin`.
7. `saas` product.

---

## 9. What Fable Should Import

| Import | From | As |
|--------|------|-----|
| EPOS governance documents | `00-Eunoia-Portfolio-OS` (submodule) | `canon/EPOS` |
| AI Context Builder source | `ai-context-builder` (package or submodule) | `engines/context-engine` / `eunoia-context-engine` package |
| Python packaging | `pyproject.toml` patterns | `eunoia-platform` workspace |
| JSON schema validation | `jsonschema` (AICB dependency) | `eunoia-config` |
| CLI framework | `click` + `rich` (AICB dependencies) | `eunoia` CLI |
| Git interaction | `GitPython` / `git` CLI (AICB) | `eunoia-git` |
| File detection | `chardet` (AICB) | `eunoia-scanner` |

---

## 10. Critical Constraints

1. **No AICB output is canonical until confirmed by a human principal.** AICB produces proposals, not records.
2. **No Core record is ever deleted.** Only superseded.
3. **Every AICB run is a Session Record.**
4. **Every proposal has a source reference.** Evidence must be traceable.
5. **Trust domains are enforced at the service layer.**
6. **The `eunoia` CLI must work without a web UI or database.** Git + Markdown is enough.

---

## 11. Definition of Done for Fable Phase 1

A working demo where:

1. A user runs `eunoia init` in a new workspace.
2. A user runs `eunoia scan /path/to/projects`.
3. AICB scans projects and outputs `generated/ai-ready/`.
4. AICB proposes knowledge and decision entries to the Core.
5. A user runs `eunoia confirm --id KB-...` and the record is ratified.
6. A user runs `eunoia context --session SES-...` and receives an `EunoiaContextBundle`.
7. A user runs `eunoia review` and sees a weekly review summary.
8. All actions are recorded in the Event Log.

---

## 12. Conclusion

Fable's job is not to invent. It is to **assemble the platform** from existing pieces and add the missing Core runtime and integration layer. The AICB engine does the heavy lifting on context. EPOS provides the governance. Fable connects them.

By following this plan, Fable saves 800+ hours and produces a foundation that supports all future Eunoia products.

---

*End of Eunoia Fable Implementation Plan.*
