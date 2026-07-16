# Eunoia Platform Architecture

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Final architecture for the entire Eunoia ecosystem before Fable resumes development.  
**Principle:** Design for the company, not for any repository. Repository boundaries are implementation details.

---

## 1. Vision

`Eunoia Intelligence Platform` is the company's AI operating system. It is the single, coherent foundation that will power:

- EPOS governance and institutional intelligence
- AI Context Builder context generation
- Future Memory Engine
- Future Knowledge Graph
- Future Intelligence Engine
- Future Dashboard
- Future AI Gateway
- Future Agents
- Future SaaS products

It is not a project. It is a platform. It is not a collection of tools. It is a system of record, context, and memory.

---

## 2. Core Architectural Idea

```text
┌─────────────────────────────────────────────────────────────┐
│                         EUNOIA PLATFORM                      │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              CORE: EUNOIA KERNEL (EPOS)               │  │
│  │  Canon │ Governance │ Identity │ Reference │ Memory    │  │
│  │  Decision Log │ Knowledge Base │ Registry │ Session     │  │
│  └───────────────────────────────────────────────────────┘  │
│                            │                                 │
│  ┌─────────────────────────┼─────────────────────────────┐   │
│  │         MODULES / SERVICES / PLUGINS                  │   │
│  │  Context Engine  Memory Engine  Knowledge Graph       │   │
│  │  Intelligence Engine  Dashboard  AI Gateway  Agents   │   │
│  │  Web UI  Desktop  SaaS  Marketplace  MCP  APIs        │   │
│  └───────────────────────────────────────────────────────┘   │
│                            │                                 │
│  ┌─────────────────────────┴─────────────────────────────┐   │
│  │              FRAMEWORK & SHARED COMPONENTS             │   │
│  │  Identity, References, Session Protocol, Plugin API,   │   │
│  │  Event Log, Trust Domain, Context Bundle, Export Schema│   │
│  └───────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

The `Core` is the only source of truth. Everything else is a consumer, producer, or adapter of the Core.

---

## 3. What Becomes Core

The Core is the `Eunoia Kernel` (EPOS). It is the canonical, immutable, human-accountable foundation.

| Core Capability | Owner | Why |
|-----------------|-------|-----|
| Canon | EPOS | Authoritative source of truth. Constitution, Charter, Glossary, Conceptual Architecture. |
| Governance | EPOS | Authority tiers, decision matrix, human accountability, AI limits, trust domains. |
| Identity | EPOS | Permanent, unique identifiers for every record, entity, concept, session, decision. |
| Reference / Pointer | EPOS | Cross-record links, provenance, evidence, supersession. |
| Decision Log | EPOS | Immutable, append-only record of ratified decisions. |
| Knowledge Base | EPOS | Canonical, ratified knowledge with lifecycle, confidence, and evidence. |
| Registry | EPOS | Repository, product, business unit, company, principal, agent, instance records. |
| Session Records | EPOS | Permanent records of all sessions and outcomes. |
| Weekly Review | EPOS | Human-led periodic review process and health scoring. |
| Event Log | EPOS | Append-only log of all significant platform events. |
| Trust Domain | EPOS | Visibility, access, and ownership boundaries. |
| Immutability | EPOS | No destructive edits; only supersession. |

**Rule:** Core has no external runtime dependencies. It is human-readable Markdown + JSON schema, and it is consumed by all other layers.

---

## 4. What Becomes Modules

Modules are independently deployable capabilities that build on the Core. They are not canonical but they can produce proposals for the Core.

| Module | Source | Role |
|--------|--------|------|
| `eunoia-context-engine` | AI Context Builder | Scan, classify, extract, and generate context bundles. |
| `eunoia-memory-engine` | New | Persist, retrieve, and surface context-derived memory. |
| `eunoia-knowledge-graph` | New | Graph representation of entities, concepts, and relationships. |
| `eunoia-intelligence-engine` | New | Reasoning, synthesis, recommendation, risk detection. |
| `eunoia-dashboard` | New | Human-readable views, health score, weekly review UI. |
| `eunoia-ai-gateway` | New | API gateway for all AI model interactions and prompt governance. |
| `eunoia-agents` | New | Long-running and task-scoped agent runtime. |
| `eunoia-web-ui` | New | Browser-based platform interface. |
| `eunoia-desktop` | New | Desktop application (optional). |
| `eunoia-saas` | New | Multi-tenant cloud product. |
| `eunoia-marketplace` | New | Plugin and template marketplace. |
| `eunoia-mcp` | New | Model Context Protocol integration. |

---

## 5. What Becomes Services

Services are runtime interfaces that modules expose to each other and to products.

| Service | Layer | Responsibilities |
|---------|-------|------------------|
| `Identity Service` | Core | Allocate, resolve, validate, and dereference permanent IDs. |
| `Reference Service` | Core | Create, validate, and traverse references and pointers. |
| `Registry Service` | Core | CRUD operations on Registry Entities (with governance). |
| `Decision Log Service` | Core | Append, retrieve, and search ratified decisions. |
| `Knowledge Base Service` | Core | Append, retrieve, and search ratified knowledge. |
| `Session Record Service` | Core | Create, close, and query session records. |
| `Trust Domain Service` | Core | Enforce visibility and access rules. |
| `Context Service` | Context Engine | Generate context bundles for a task or session. |
| `Scan Service` | Context Engine | Discover and scan repositories and projects. |
| `Extraction Service` | Context Engine | Extract knowledge, decisions, concepts, and evidence. |
| `Export Service` | Context Engine | Produce ai-ready, Claude, MCP, and custom exports. |
| `Memory Service` | Memory Engine | Store and retrieve context-derived memory. |
| `Graph Service` | Knowledge Graph | Query and traverse entity/concept relationships. |
| `Intelligence Service` | Intelligence Engine | Synthesize, recommend, and flag risks. |
| `Gateway Service` | AI Gateway | Route prompts to models, enforce guardrails, log usage. |
| `Agent Service` | Agents | Spawn, supervise, and terminate agents. |
| `Notification Service` | Shared | Notify humans of pending confirmations, reviews, risks. |

---

## 6. What Becomes Plugins

Plugins are optional, third-party or internal extensions that fit a standard interface.

| Plugin Type | Examples | Why Plugin |
|-------------|----------|------------|
| AI Model Provider | Claude, OpenAI, Gemini, local LLM | Decouple model choice from platform logic. |
| Export Format | Claude Project Ready, Markdown, JSON, HTML, MCP | Different consumers need different bundles. |
| Integration | GitHub, GitLab, Slack, Notion, Jira | External systems vary per company. |
| IDE | VS Code, Cursor, JetBrains | Bring context into the editor. |
| Detector | Custom language/framework detectors | Extend scanning without core changes. |
| Generator | Custom output templates | Custom reports without forking the engine. |
| Auth Provider | SSO, OAuth, API keys | Security boundary. |
| Prompt Template | EPOS-specific prompt packs | Standardize prompts per use case. |
| Marketplace | Community plugins | Enable ecosystem. |

---

## 7. What Becomes Optional

Optional components are valuable but not required for the platform to function.

| Optional Component | When to Use |
|--------------------|-------------|
| `Claude Project Ready` export | When the team uses Claude Projects. |
| `HTML output` | When a non-technical audience needs a view. |
| `Web UI` | When browser-based interaction is needed. |
| `Desktop app` | When local-first experience is needed. |
| `SaaS` | When multi-tenant or cloud-hosted is needed. |
| `Marketplace` | When external/community plugins are needed. |
| `LLM-powered description` | When heuristic summaries are insufficient. |
| `Watch mode` | When live context refresh is needed. |
| `GitHub/GitLab API integration` | When PR/issue metadata is relevant. |
| `Dashboard` | When portfolio health needs visualization. |

---

## 8. What Becomes Reusable Libraries

Libraries are shared, versioned packages used by multiple modules and services.

| Library | Contents | Consumers |
|---------|----------|-----------|
| `eunoia-domain` | Entities, interfaces, value objects, enums | All modules |
| `eunoia-identity` | ID generation, validation, dereference | Core + all modules |
| `eunoia-references` | Reference/pointer model, validation, traversal | Core + all modules |
| `eunoia-trust` | Trust domain, visibility, access rules | Core + services |
| `eunoia-config` | YAML/JSON schema loading, migration, validation | Context Engine + future modules |
| `eunoia-scanner` | File system, git, project discovery | Context Engine + Dashboard |
| `eunoia-extractor` | Knowledge, decision, concept, evidence extraction | Context Engine + Intelligence Engine |
| `eunoia-generator` | Output templates (Markdown, JSON, HTML) | Context Engine + Export Service |
| `eunoia-git` | Git metadata reading | Context Engine + Memory Engine |
| `eunoia-governance` | EPOS governance rules as code (guardrails) | Agents + Gateway |
| `eunoia-connector` | API/HTTP/GraphQL/MCP adapters | Integrations + Gateway |
| `eunoia-events` | Event log and audit trail | Core + all modules |
| `eunoia-context` | Context bundle schema and loader | Context Engine + Agents + Gateway |

---

## 9. What Becomes Shared Components

Shared components are cross-cutting conventions and schemas that all modules must respect.

| Component | Definition |
|-----------|------------|
| `Eunoia ID Format` | `REG-`, `DL-`, `KB-`, `SES-`, `WR-`, `EVT-`, `CTX-`, `AGT-`, etc. |
| `Eunoia Reference` | Typed link between two records with provenance. |
| `Eunoia Pointer` | Link to external information (file, URL, commit, line range). |
| `Eunoia Session Protocol` | Phases, authority, context loading, confirmation, closure. |
| `Eunoia Context Bundle` | Standard container for AI-ready context (task-scoped, bounded). |
| `Eunoia Event Log` | Append-only audit of platform events. |
| `Eunoia Plugin API` | Standard interface for plugins. |
| `Eunoia Governance Guardrails` | Hard rules every AI/agent must follow. |
| `Eunoia Export Schema` | Machine-readable description of generated outputs. |
| `Eunoia Confidence Model` | Standard confidence levels with source evidence. |

---

## 10. What Becomes Framework

The `Eunoia Framework` is the contract for building any product on the platform.

It defines:

1. How to allocate an identity.
2. How to create a reference.
3. How to append a record.
4. How to supersede a record.
5. How to load context for a session.
6. How to propose a decision or knowledge entry.
7. How to confirm a proposal at the right authority tier.
8. How to enforce a trust domain.
9. How to write a plugin.
10. How to emit an event.

The Framework is not code. It is a set of rules, schemas, and protocols. Products that obey the Framework are `Eunoia-compatible`.

---

## 11. What Becomes Product

The `Eunoia Intelligence Platform` is the product. Future products include:

- `Eunoia for Teams` — context and governance for internal teams.
- `Eunoia Agent Runtime` — hosted agent execution.
- `Eunoia Context API` — context-as-a-service for external tools.
- `Eunoia Governance` — EPOS governance as a product.
- `Eunoia SaaS` — multi-tenant cloud offering.

Each product is built from the same modules, libraries, and framework. Products do not own canonical data. They consume and enrich the Core.

---

## 12. What Remains Independent

Nothing is fully independent once it is part of the platform. However, the following are intentionally loosely coupled:

- `EPOS` governance repository — it is the canon and must remain standalone, human-readable, and tool-agnostic. It is read by the Core, not embedded in it.
- `AI Context Builder` — it becomes `eunoia-context-engine`, but its scanning algorithms can be reused outside the platform if needed.
- Third-party models (Claude, OpenAI, etc.) — they are providers, not part of the platform.
- External systems (GitHub, Slack, Notion) — they are integrated via plugins.

---

## 13. Capability Disposition Matrix

For every major capability, the action and justification.

| Capability | Action | Justification |
|------------|--------|---------------|
| Knowledge Extraction | **Merge** | AICB extracts knowledge; Eunoia Core stores canonical knowledge. The extraction logic becomes a library; the records become Core. |
| Decision Extraction | **Merge** | AICB extracts `DecisionRecord`; Core's Decision Log stores ratified decisions. Extraction logic becomes a library. |
| Context Generation | **Merge** | AICB is the engine; EPOS defines relevance protocol. Together they become the `Context Service`. |
| Company Index | **Merge** | AICB's `CompanyIndexGenerator` becomes a Core-aligned portfolio index. |
| Project Scanner | **Reuse** | AICB's `ProjectScanner` already works. Expose it through the `Scan Service`. |
| Registry | **Keep** | EPOS Registry is the canonical owner. Add auto-discovery from AICB. |
| Decision Log | **Keep** | EPOS Decision Log is the canonical owner. Ingest proposals from AICB. |
| Knowledge Base | **Keep** | EPOS Knowledge Base is the canonical owner. Ingest proposals from AICB. |
| Evidence | **Merge** | AICB `Evidence` aligns with EPOS `Reference`/`Pointer`. Unify into `Eunoia Evidence`.
| References | **Keep** | EPOS Reference/Pointer architecture is the canonical model. |
| Identity | **Keep** | EPOS Identity/Identifier is the canonical model. |
| Repository Scanner | **Reuse** | AICB `FileSystemReader` is the engine. It feeds the Registry Service. |
| Git Reader | **Reuse** | AICB `GitReader` is complete. It feeds provenance and metadata. |
| Dashboard | **New** | No existing dashboard. Build on Core and Context Engine. |
| Governance | **Keep** | EPOS Constitution/Charter is the canon. |
| Context Loading | **Merge** | EPOS protocol + AICB engine = `Context Service`. |
| Prompt Generation | **New** | Future capability, built on Context Service and Gateway. |
| Session Management | **Keep** | EPOS Session Record is canonical. Add tooling. |
| Architecture Reviews | **Keep** | EPOS review process is the governance process. |
| Cross Project Map | **Merge** | AICB maps tech; Core maps governance relationships. Combine. |
| AI Ready Export | **Keep** | AICB output becomes `Eunoia Context Bundle` format. |
| Claude Export | **Plugin** | One of many export plugins. |
| Future MCP | **Plugin** | Standard protocol adapter. |
| Future APIs | **Service** | Expose Core + Context Engine as APIs. |
| Future Web UI | **Product** | Browser interface on top of services. |
| Future Desktop | **Product** | Optional product. |
| Future SaaS | **Product** | Multi-tenant product. |
| Future Marketplace | **Product** | Plugin marketplace. |
| Future Plugins | **Plugin** | Standard extension mechanism. |
| Memory Engine | **New** | Future module, built on Core. |
| Knowledge Graph | **New** | Future module, built on Core. |
| Intelligence Engine | **New** | Future module, built on Context + Memory + Graph. |
| AI Gateway | **New** | Future service, routes model calls and enforces guardrails. |
| Agents | **New** | Future runtime, constrained by Core governance. |

---

## 14. Zero-Duplication Strategy

1. **One canonical source for every record.** The Core is the only place for ratified decisions, knowledge, registry, identity, and references.
2. **Extraction is not storage.** AICB extracts, but does not store canonical records. Extraction results are `proposals` until confirmed and appended to the Core.
3. **Context is not memory.** A context bundle is task-scoped and ephemeral. Memory is derived from context and stored in the Core.
4. **One scanner.** AICB's scanning and detection logic is the only project scanner.
5. **One identity model.** EPOS Identity is the only identity model.
6. **One reference model.** EPOS Reference/Pointer is the only reference model.
7. **One governance framework.** EPOS Constitution/Charter is the only governance framework.
8. **One plugin interface.** All future plugins use the same API.
9. **One context bundle format.** All AI sessions consume the same `Eunoia Context Bundle`.
10. **One event log.** Every action is recorded once.

---

## 15. Conclusion

The Eunoia Platform is a single architecture with three layers:

- **Core (EPOS):** Canon, governance, identity, memory, intelligence, trust.
- **Context Engine (AI Context Builder):** Scan, extract, generate context.
- **Future Modules:** Memory, graph, intelligence, gateway, agents, dashboard, SaaS, marketplace.

Repository boundaries do not matter. The architecture matters. The Core owns truth. The Context Engine feeds it. Everything else builds on top.

---

*End of Eunoia Platform Architecture.*
