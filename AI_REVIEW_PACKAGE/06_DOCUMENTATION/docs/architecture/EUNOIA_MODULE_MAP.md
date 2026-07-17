# Eunoia Module Map

**Version:** 1.0  
**Date:** 2026-07-16  
**Purpose:** Define every module, its responsibilities, dependencies, and owner.

---

## Module Categories

| Category | Description | Examples |
|----------|-------------|----------|
| `core` | Canonical source of truth. No external dependencies. | Eunoia Kernel, Identity, References |
| `engine` | Read-only or compute-heavy engines that feed the Core. | Context Engine, Memory Engine, Intelligence Engine |
| `service` | Runtime API consumed by other modules or products. | Context Service, Registry Service |
| `plugin` | Optional extension to an engine or service. | Claude Export, GitHub Integration |
| `library` | Shared code used by modules. | eunoia-domain, eunoia-identity |
| `product` | End-user-facing application. | Dashboard, Web UI, SaaS |
| `integration` | Adapter to an external system. | MCP, GitHub, Slack |

---

## Core Modules

| Module | Responsibilities | Dependencies | Owner | Notes |
|--------|------------------|--------------|-------|-------|
| `eunoia-core` | Read, validate, write canonical EPOS records. Enforce governance rules. | `eunoia-identity`, `eunoia-references`, `eunoia-trust`, `eunoia-events` | EPOS | The kernel. Lives in EPOS governance repo. |
| `eunoia-identity` | ID allocation, ID validation, dereference, collision detection. | None | EPOS | Universal ID format. |
| `eunoia-references` | Reference/pointer creation, validation, traversal, integrity checks. | `eunoia-identity` | EPOS | Cross-record links. |
| `eunoia-trust` | Trust domain definitions, visibility rules, access checks. | `eunoia-identity` | EPOS | Enforces who can see what. |
| `eunoia-events` | Append-only event log, audit trail, event streaming. | `eunoia-identity` | EPOS | Every significant action emits an event. |
| `eunoia-governance` | Constitution/Charter rules as executable guardrails. | `eunoia-core`, `eunoia-trust` | EPOS | Prevents AI from exceeding authority. |
| `eunoia-registry` | CRUD and lifecycle for Registry Entities. | `eunoia-core`, `eunoia-identity`, `eunoia-references` | EPOS | Repositories, products, companies, principals, agents. |
| `eunoia-decision-log` | Append-only decision records, supersession, retrieval. | `eunoia-core`, `eunoia-identity` | EPOS | Immutable decisions. |
| `eunoia-knowledge-base` | Append-only knowledge entries, confidence, lifecycle, supersession. | `eunoia-core`, `eunoia-identity` | EPOS | Canonical knowledge. |
| `eunoia-session-records` | Create, close, query session records. | `eunoia-core`, `eunoia-identity` | EPOS | Record of every session. |
| `eunoia-weekly-review` | Weekly review templates, health score, escalation. | `eunoia-core`, `eunoia-registry`, `eunoia-knowledge-base`, `eunoia-decision-log` | EPOS | Human-led process. |

---

## Engine Modules

| Module | Responsibilities | Dependencies | Owner | Notes |
|--------|------------------|--------------|-------|-------|
| `eunoia-context-engine` | Scan, classify, extract, and generate context bundles. | `eunoia-scanner`, `eunoia-extractor`, `eunoia-generator`, `eunoia-git`, `eunoia-config` | AI Context Builder | Evolved from `ai-context-builder`. |
| `eunoia-memory-engine` | Persist, retrieve, and surface context-derived memory. | `eunoia-core`, `eunoia-context-engine` | Eunoia | Future. |
| `eunoia-knowledge-graph` | Build and query a graph of entities, concepts, and relationships. | `eunoia-core`, `eunoia-identity`, `eunoia-references` | Eunoia | Future. |
| `eunoia-intelligence-engine` | Synthesize, reason, recommend, detect risks, propose actions. | `eunoia-core`, `eunoia-context-engine`, `eunoia-memory-engine`, `eunoia-knowledge-graph` | Eunoia | Future. |

---

## Service Modules

| Module | Responsibilities | Dependencies | Owner | Notes |
|--------|------------------|--------------|-------|-------|
| `identity-service` | Runtime identity allocation and resolution. | `eunoia-identity` | EPOS / Core | |
| `reference-service` | Runtime reference creation and validation. | `eunoia-references` | EPOS / Core | |
| `registry-service` | Runtime Registry Entity API. | `eunoia-registry` | EPOS / Core | |
| `decision-log-service` | Runtime Decision Log API. | `eunoia-decision-log` | EPOS / Core | |
| `knowledge-base-service` | Runtime Knowledge Base API. | `eunoia-knowledge-base` | EPOS / Core | |
| `session-record-service` | Runtime Session Record API. | `eunoia-session-records` | EPOS / Core | |
| `trust-domain-service` | Runtime visibility and access checks. | `eunoia-trust` | EPOS / Core | |
| `context-service` | Generate context bundles for tasks/sessions. | `eunoia-context-engine`, `eunoia-core` | Context Engine | The main integration point. |
| `scan-service` | Discover and scan repositories. | `eunoia-scanner`, `eunoia-git` | Context Engine | |
| `extraction-service` | Extract knowledge, decisions, concepts, evidence. | `eunoia-extractor` | Context Engine | |
| `export-service` | Generate ai-ready, Claude, MCP, and custom exports. | `eunoia-generator`, `eunoia-context` | Context Engine | |
| `memory-service` | Store and retrieve memory. | `eunoia-memory-engine` | Memory Engine | Future. |
| `graph-service` | Query the knowledge graph. | `eunoia-knowledge-graph` | Knowledge Graph | Future. |
| `intelligence-service` | Runtime reasoning and recommendations. | `eunoia-intelligence-engine` | Intelligence Engine | Future. |
| `gateway-service` | Route AI prompts, enforce guardrails, log usage. | `eunoia-governance`, `eunoia-events` | AI Gateway | Future. |
| `agent-service` | Spawn and supervise agents. | `eunoia-core`, `eunoia-context-engine`, `gateway-service` | Agents | Future. |
| `notification-service` | Notify humans of pending confirmations, reviews, risks. | `eunoia-core` | Shared | |

---

## Library Modules

| Module | Responsibilities | Dependencies | Owner | Notes |
|--------|------------------|--------------|-------|-------|
| `eunoia-domain` | Shared entities, interfaces, value objects, enums. | None | Shared | Used by all modules. |
| `eunoia-config` | YAML/JSON schema loading, validation, migration. | None | Context Engine | Evolved from AICB `Settings`. |
| `eunoia-scanner` | File system walking, project discovery, ignore rules, binary detection. | `eunoia-domain` | Context Engine | Evolved from AICB `FileSystemReader`. |
| `eunoia-git` | Git metadata extraction. | `eunoia-domain` | Context Engine | Evolved from AICB `GitReader`. |
| `eunoia-extractor` | Knowledge, decision, concept, evidence extraction. | `eunoia-domain`, `eunoia-identity` | Context Engine | Evolved from AICB `KnowledgeExtractor`. |
| `eunoia-generator` | Output templates (Markdown, JSON, HTML). | `eunoia-domain` | Context Engine | Evolved from AICB generators. |
| `eunoia-context` | Context bundle schema and loader. | `eunoia-domain`, `eunoia-identity` | Context Engine | New shared component. |
| `eunoia-connector` | HTTP/REST/GraphQL/MCP adapters. | `eunoia-domain` | Shared | For integrations. |
| `eunoia-events` | Event log and audit trail. | `eunoia-identity` | Core | |
| `eunoia-security` | Auth, tokens, API keys, SSO. | `eunoia-trust` | Shared | Future. |

---

## Product Modules

| Module | Responsibilities | Dependencies | Owner | Notes |
|--------|------------------|--------------|-------|-------|
| `eunoia-cli` | Command-line interface for the whole platform. | All core and context services | Eunoia | Wraps `prepare-ai-context` and EPOS commands. |
| `eunoia-dashboard` | Human-readable portfolio, health, and review views. | `dashboard-service`, `eunoia-core` | Eunoia | Future. |
| `eunoia-web-ui` | Browser-based platform interface. | All services | Eunoia | Future. |
| `eunoia-desktop` | Desktop application. | `eunoia-web-ui` / `eunoia-cli` | Eunoia | Optional, future. |
| `eunoia-saas` | Multi-tenant cloud product. | All services | Eunoia | Future. |
| `eunoia-marketplace` | Plugin and template marketplace. | `eunoia-plugin-api` | Eunoia | Future. |

---

## Plugin Modules

| Module | Responsibilities | Host | Owner | Notes |
|--------|------------------|------|-------|-------|
| `claude-export-plugin` | Generate `CLAUDE_PROJECT_READY` bundles. | `export-service` | Context Engine | Existing AICB output. |
| `ai-ready-export-plugin` | Generate `ai-ready` Markdown/JSON output. | `export-service` | Context Engine | Existing AICB output. |
| `mcp-plugin` | Model Context Protocol server. | `gateway-service` | Eunoia | Future. |
| `github-integration-plugin` | Read PRs, issues, commits, comments. | `scan-service` / `agent-service` | Eunoia | AICB backlog. |
| `gitlab-integration-plugin` | Read MRs, issues, commits. | `scan-service` / `agent-service` | Eunoia | Future. |
| `slack-plugin` | Send notifications and accept confirmations. | `notification-service` | Eunoia | Future. |
| `notion-plugin` | Sync documents and knowledge. | `knowledge-base-service` | Eunoia | Future. |
| `vscode-plugin` | Load context in the editor. | `context-service` | Eunoia | Future. |
| `cursor-plugin` | Load context in Cursor. | `context-service` | Eunoia | Future. |
| `custom-detector-plugin` | Add new language/framework detectors. | `scan-service` | Context Engine | AICB interface. |
| `custom-generator-plugin` | Add new output templates. | `export-service` | Context Engine | AICB interface. |
| `prompt-template-plugin` | Add prompt packs for specific use cases. | `gateway-service` | Eunoia | Future. |
| `auth-provider-plugin` | Add SSO/OAuth provider. | `eunoia-security` | Eunoia | Future. |

---

## Integration Modules

| Module | Responsibilities | Dependencies | Owner | Notes |
|--------|------------------|--------------|-------|-------|
| `mcp-integration` | Expose platform context via MCP. | `context-service`, `gateway-service` | Eunoia | Future. |
| `github-integration` | Pull metadata and events from GitHub. | `eunoia-connector` | Eunoia | AICB backlog. |
| `gitlab-integration` | Pull metadata and events from GitLab. | `eunoia-connector` | Eunoia | Future. |
| `slack-integration` | Send/receive Slack messages. | `eunoia-connector` | Eunoia | Future. |
| `notion-integration` | Sync with Notion. | `eunoia-connector` | Eunoia | Future. |
| `jira-integration` | Sync issues and decisions. | `eunoia-connector` | Eunoia | Future. |

---

## Dependency Graph

```text
core
  ├── identity
  ├── references
  ├── trust
  ├── events
  ├── governance
  ├── registry
  ├── decision-log
  ├── knowledge-base
  ├── session-records
  └── weekly-review

libraries
  ├── domain
  ├── config
  ├── scanner
  ├── git
  ├── extractor
  ├── generator
  ├── context
  ├── connector
  └── security

context-engine
  ├── scanner
  ├── git
  ├── extractor
  ├── generator
  ├── context
  └── config

services
  ├── identity-service (identity)
  ├── reference-service (references)
  ├── registry-service (registry)
  ├── decision-log-service (decision-log)
  ├── knowledge-base-service (knowledge-base)
  ├── session-record-service (session-records)
  ├── trust-domain-service (trust)
  ├── context-service (context-engine + core)
  ├── scan-service (scanner)
  ├── extraction-service (extractor)
  ├── export-service (generator + context)
  └── notification-service (events)

future engines
  ├── memory-engine (context-engine + core)
  ├── knowledge-graph (core + references)
  └── intelligence-engine (memory + graph + context)

products
  ├── cli
  ├── dashboard
  ├── web-ui
  ├── desktop
  ├── saas
  └── marketplace
```

---

## Ownership Summary

| Owner | Modules |
|-------|---------|
| **EPOS / Core** | `eunoia-core`, `eunoia-identity`, `eunoia-references`, `eunoia-trust`, `eunoia-events`, `eunoia-governance`, `eunoia-registry`, `eunoia-decision-log`, `eunoia-knowledge-base`, `eunoia-session-records`, `eunoia-weekly-review` |
| **AI Context Builder** | `eunoia-context-engine`, `eunoia-scanner`, `eunoia-git`, `eunoia-extractor`, `eunoia-generator`, `eunoia-config`, `claude-export-plugin`, `ai-ready-export-plugin` |
| **Eunoia Platform** | `eunoia-cli`, `eunoia-memory-engine`, `eunoia-knowledge-graph`, `eunoia-intelligence-engine`, `eunoia-dashboard`, `eunoia-web-ui`, `eunoia-desktop`, `eunoia-saas`, `eunoia-marketplace`, `eunoia-mcp`, `eunoia-gateway`, `eunoia-agents`, all future integrations |

---

## Rules

1. **Core modules never depend on engine or product modules.**
2. **Engines never write to Core without human confirmation at the right tier.**
3. **Services expose Core or Engine capabilities through a stable API.**
4. **Plugins depend only on their host module's plugin API.**
5. **Libraries have no runtime dependencies on modules; they are shared primitives.**
6. **Products depend on services, never on Core directly.**

---

*End of Eunoia Module Map.*
