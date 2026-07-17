# Eunoia Integration Plan

**Version:** 1.0  
**Date:** 2026-07-16  
**Purpose:** Define exactly how EPOS, AI Context Builder, and future repositories become one coherent Eunoia Platform without breaking anything.

---

## 1. Integration Philosophy

1. **Do not move the canon.** EPOS remains the authoritative source of governance, identity, and records.
2. **Do not rewrite the engine.** AI Context Builder remains the engine for scanning, extraction, and context generation.
3. **Add a thin integration layer.** The platform is born by connecting EPOS and AICB through a shared framework, libraries, and services.
4. **No breaking changes.** Existing `prepare-ai-context` and existing EPOS documents continue to work.
5. **One source of truth per record.** AICB proposes; EPOS confirms and stores.

---

## 2. Current State

```text
EPOS (00-Eunoia-Portfolio-OS)
├── Constitution, Charter, Conceptual Architecture
├── Empty directories: architecture/, dashboard/, docs/, portfolio/, projects/, registry/, sessions/, templates/
└── Ad-hoc integration artifacts: ai_context_config.yaml, automation/build-ai-context

AI Context Builder
├── Python CLI: prepare-ai-context
├── Clean architecture: domain, config, infrastructure, application, CLI
├── Outputs: ai-ready, CLAUDE_PROJECT_READY
└── No governance, identity, or immutability
```

---

## 3. Target State

```text
Eunoia Platform
├── Eunoia Core (EPOS)
│   ├── Canon documents
│   ├── Identity, References, Trust
│   ├── Registry, Decision Log, Knowledge Base, Session Records
│   └── Weekly Review
├── Eunoia Context Engine (AI Context Builder)
│   ├── Scan, Extract, Generate
│   └── Proposes records to Core
├── Eunoia Integration Layer
│   ├── Shared libraries (eunoia-domain, eunoia-identity, eunoia-references, eunoia-context)
│   ├── Services (context-service, registry-service, etc.)
│   └── Ingestion bridges (AICB → EPOS)
├── Eunoia CLI
└── Future modules (Memory, Graph, Intelligence, Gateway, Agents, Dashboard, SaaS)
```

---

## 4. Integration Layers

### Layer 1 — Shared Domain Model

Create `eunoia-domain` library. It defines the common types:

- `Record` (base for all canonical records)
- `Identity` / `Identifier`
- `Reference` / `Pointer`
- `Evidence`
- `ConfidenceLevel`
- `TrustDomain`
- `ContextBundle`
- `RegistryEntity`
- `Decision`
- `KnowledgeEntry`
- `SessionRecord`

**Action:** EPOS and AICB import `eunoia-domain`. AICB's `entities.py` is refactored to extend `eunoia-domain` classes.

### Layer 2 — Identity and Reference

EPOS Identity/Reference becomes `eunoia-identity` and `eunoia-references` libraries.

**Action:** AICB uses `eunoia-identity` to generate IDs for proposed records and `eunoia-references` to cite source files.

### Layer 3 — Core API

The Core exposes a read-only and append-only API:

- `get_record(id)`
- `propose_record(record, proposer)`
- `confirm_record(id, authority)`
- `supersede_record(old_id, new_record, authority)`
- `get_context(task, scope, trust_domain)`
- `append_event(event)`

**Action:** AICB never writes directly to Core. It calls `propose_record` and waits for confirmation.

### Layer 4 — Context Engine Adapter

AICB is wrapped as `eunoia-context-engine`.

**Action:**
- Rename/publish `ai-context-builder` as `eunoia-context-engine` package.
- Replace `Settings` with `eunoia-config`.
- Replace `entities.py` with `eunoia-domain`.
- Add `EunoiaContextBundle` output.
- Add `propose_to_core` step after extraction.

### Layer 5 — Ingestion Bridges

For each AICB output, define a bridge to Core:

| AICB Output | Core Destination | Bridge Name |
|-------------|------------------|-------------|
| `KNOWLEDGE_SUMMARY.md` | `Knowledge Base` proposals | `knowledge-bridge` |
| `DECISION_HISTORY.md` | `Decision Log` proposals | `decision-bridge` |
| `DOMAIN_MODEL.md` | `Registry` / `Knowledge Base` proposals | `concept-bridge` |
| `EVIDENCE_INDEX.md` | `Reference` / `Evidence` records | `evidence-bridge` |
| `CROSS_PROJECT_MAP.md` | `Registry` relationships | `portfolio-bridge` |
| `AI_CONTEXT.md` | `Session` context bundle | `context-bridge` |
| `MANIFEST.json` | `Registry` entity metadata | `manifest-bridge` |

### Layer 6 — Eunoia CLI

A new `eunoia` CLI orchestrates the whole platform:

```bash
eunoia scan /path/to/repos          # run context engine
eunoia context --session SES-...    # generate context bundle for a session
eunoia propose --from ai_ready/     # propose extracted records to Core
eunoia confirm --id KB-...          # human confirms a proposed record
eunoia review                       # run weekly review
eunoia dashboard                    # start dashboard
```

### Layer 7 — Future Module Hooks

Future modules use the Core API and Context Service. They do not reimplement identity, references, or governance.

---

## 5. Data Flow

### 5.1 Normal Scan Flow

```text
User runs: eunoia scan /projects

  Eunoia CLI
    ↓
  Context Service
    ↓
  Context Engine (AICB)
    ├── Scan Service → discovers projects
    ├── Extraction Service → extracts knowledge/decisions/concepts
    └── Export Service → generates ai-ready + Context Bundle
    ↓
  Ingestion Bridges
    ├── Propose knowledge entries to Knowledge Base Service
    ├── Propose decisions to Decision Log Service
    ├── Propose concepts to Registry / Knowledge Base Service
    ├── Add references/evidence to Reference Service
    └── Update Registry metadata via Registry Service
    ↓
  Core (EPOS)
    ├── Stores proposals with status = proposed
    ├── Awaits human confirmation
    └── On confirmation, appends ratified record
```

### 5.2 Session Context Flow

```text
User starts session

  Eunoia CLI
    ↓
  Context Service
    ├── Loads session parameters from Core
    ├── Reads relevance criteria from Charter
    ├── Calls Context Engine to build bundle
    └── Returns Eunoia Context Bundle
    ↓
  AI Gateway / Agent
    ├── Receives context bundle
    ├── Operates under governance guardrails
    └── Proposes outputs back to Core
```

### 5.3 Human Confirmation Flow

```text
AICB proposes KB-2026-07-16-001

  Core stores it as PROPOSED
    ↓
  Notification Service alerts the right authority
    ↓
  Human reviews source and proposal
    ↓
  Human runs: eunoia confirm --id KB-2026-07-16-001
    ↓
  Core appends record as RATIFIED
    ↓
  Event Service logs the confirmation
```

---

## 6. Integration Steps

### Phase A — Foundation (P0)

1. Finalize `Eunoia Platform Architecture` and `Eunoia Canon Spec`.
2. Create `eunoia-domain` library (schemas, entities, interfaces).
3. Create `eunoia-identity` and `eunoia-references` libraries.
4. Implement EPOS Core API (read, propose, confirm, supersede).
5. Implement Registry, Decision Log, Knowledge Base, Session Records, Weekly Review templates.
6. Implement `eunoia-config` (based on AICB `Settings`).

### Phase B — Context Engine Integration (P0)

1. Package `ai-context-builder` as `eunoia-context-engine`.
2. Replace AICB domain entities with `eunoia-domain`.
3. Add `EunoiaContextBundle` output format.
4. Add `propose` mode: AICB outputs proposals instead of final records.
5. Build `context-service` that loads relevance criteria from Core and calls Context Engine.
6. Build `scan-service` and `export-service`.

### Phase C — Ingestion Bridges (P1)

1. Build `knowledge-bridge`, `decision-bridge`, `concept-bridge`, `evidence-bridge`, `portfolio-bridge`, `manifest-bridge`.
2. Add human confirmation workflow.
3. Add trust-domain filtering.
4. Add event logging.

### Phase D — Eunoia CLI and Developer Experience (P1)

1. Build `eunoia` CLI.
2. Add `scan`, `context`, `propose`, `confirm`, `review`, `dashboard` commands.
3. Add `eunoia init` to create a new Eunoia-compatible workspace.
4. Add `eunoia plugin` commands.

### Phase E — Future Modules (P2+)

1. `memory-engine` stores context-derived memory.
2. `knowledge-graph` exposes entity relationships.
3. `intelligence-engine` adds reasoning and recommendations.
4. `gateway-service` and `agent-service` enable AI agents.
5. `dashboard`, `web-ui`, `saas`, `marketplace` products.

---

## 7. Backward Compatibility

| Existing Artifact | How It Continues to Work |
|-------------------|--------------------------|
| `prepare-ai-context` | Kept as a low-level command. `eunoia scan` calls it internally. |
| `generated/ai-ready/` output | Still generated. In addition, proposals are sent to Core. |
| `generated/claude-project-ready/` | Kept as a plugin export. |
| EPOS Markdown files | Continue to be the canon. New Core API reads/writes them. |
| `ai_context_config.yaml` | Migrated to `eunoia-config` format. Old format supported with deprecation warning. |
| `automation/build-ai-context` | Replaced by `eunoia scan` or `eunoia run-context`. |

---

## 8. Governance Integration

Every AICB action must be governed:

1. AICB cannot propose a decision above its authority.
2. AICB cannot overwrite Core records.
3. AICB cannot access records outside its trust domain.
4. AICB cannot generate context without a session ID.
5. Every AICB run is recorded as a Session Record.

The Core enforces these rules. The Context Engine is a `participant`, not a `principal`.

---

## 9. Testing Integration

| Integration Point | Test Strategy |
|-------------------|---------------|
| `eunoia-domain` schemas | Unit tests against all record types. |
| Core API | Property tests for append-only, immutability, supersession. |
| AICB → Core proposals | Golden tests for every AICB output mapped to Core. |
| Context bundles | Fuzz tests with different sessions and trust domains. |
| CLI | End-to-end tests with temporary workspaces. |
| Plugin API | Contract tests for every plugin. |

---

## 10. Migration from Ad-Hoc Integration

Current EPOS root has `ai_context_config.yaml` and `automation/build-ai-context` that are ungoverned.

**Migration steps:**

1. Delete `ai_context_config.yaml` from EPOS root once `eunoia-config` is in place.
2. Delete `automation/build-ai-context` once `eunoia scan` is available.
3. Move `eunoia` platform config to `eunoia-platform` repository or `~/.config/eunoia/`.
4. Ensure all configuration changes are logged as Session Records.

---

## 11. Success Criteria

After integration:

1. A single `eunoia` command can scan a workspace and produce both AICB output and Core proposals.
2. Every AICB-extracted record is a proposal in the Core awaiting human confirmation.
3. Every AI session gets a context bundle from the Context Service.
4. No record is duplicated in two canonical places.
5. Existing EPOS documents and AICB output formats still work.

---

*End of Eunoia Integration Plan.*
