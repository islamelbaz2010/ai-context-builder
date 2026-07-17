# 03 Current Architecture

This is a summary of the final Eunoia Platform architecture. The full authority is in `docs/architecture/`.

---

## Three Layers

```text
┌─────────────────────────────────────────────────────────────┐
│                      FUTURE PRODUCT LAYER                    │
│  Dashboard │ Web UI │ Desktop │ SaaS │ Marketplace          │
└─────────────────────────────────────────────────────────────┘
                            (out of scope for Phase 1)

┌─────────────────────────────────────────────────────────────┐
│                      CONTEXT ENGINE LAYER                    │
│  Scan Service │ Extraction Service │ Export Service         │
│  Context Service                                             │
└─────────────────────────────────────────────────────────────┘
                  (AI Context Builder becomes this)

┌─────────────────────────────────────────────────────────────┐
│                       EUNOIA CORE LAYER                      │
│  Registry │ Decision Log │ Knowledge Base │ Session Record  │
│  Identity │ References │ Trust Domain │ Event Log │ Weekly  │
└─────────────────────────────────────────────────────────────┘
                  (EPOS is the Core)
```

---

## Core (EPOS)

The Core is the single source of truth. It is authoritative, immutable, and human-governed.

| Component | Owner | Source |
|-----------|-------|--------|
| Constitution | EPOS | `EPOS_CONSTITUTION_v1.2.md` |
| Governance Charter | EPOS | `EPOS_GOVERNANCE_CHARTER_v1.1.md` |
| Conceptual Architecture | EPOS | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` |
| Decision Log | EPOS | `decision-log-service` |
| Knowledge Base | EPOS | `knowledge-base-service` |
| Registry | EPOS | `registry-service` |
| Session Records | EPOS | `session-record-service` |
| Identity / References | EPOS | `eunoia-identity` / `eunoia-references` |
| Trust Domain | EPOS | `eunoia-trust` |
| Event Log | EPOS | `eunoia-events` |

---

## Context Engine (AI Context Builder)

The Context Engine scans projects, extracts knowledge and decisions, and generates context bundles.

| Component | Existing Source |
|-----------|-----------------|
| `ProjectScanner` / `FileSystemReader` | `ai-context-builder` `src/application/scanner.py` |
| `Orchestrator` | `ai-context-builder` `src/application/orchestrator.py` |
| `GitReader` | `ai-context-builder` `src/infrastructure/readers/git_reader.py` |
| Detectors (language, framework, package manager, documentation) | `ai-context-builder` `src/infrastructure/detectors/` |
| `DependencyParser` | `ai-context-builder` `src/infrastructure/parsers/` |
| `KnowledgeExtractor` | `ai-context-builder` `src/application/extraction/knowledge_extractor.py` |
| Generators | `ai-context-builder` `src/application/generators/` |

After Phase 1, these are exposed through:

- `scan-service`
- `extraction-service`
- `export-service`
- `context-service`

---

## Integration Layer

The Integration Layer is new. Fable builds it.

| Component | Purpose |
|-----------|---------|
| `eunoia-domain` | Shared entities and interfaces |
| `eunoia-identity` | Permanent ID allocation and validation |
| `eunoia-references` | References and pointers |
| `eunoia-trust` | Trust-domain rules |
| `eunoia-events` | Append-only event log |
| `eunoia-config` | Configuration loading |
| `eunoia-context` | Context bundle schema |
| Ingestion bridges | AICB outputs → EPOS proposals |
| `eunoia` CLI | Single command interface |

---

## Data Flow

```text
User runs: eunoia scan /path/to/projects

  eunoia CLI
    → context-service
      → scan-service (AICB scanner)
      → extraction-service (AICB extractor)
      → export-service (AICB generators)
    → ingestion bridges
      → registry-service (proposals)
      → knowledge-base-service (proposals)
      → decision-log-service (proposals)
    → Core (EPOS)
      → human confirmation
      → ratified records
    → session-record-service (log)
    → event log
```

For an AI session:

```text
User starts session

  context-service
    → loads relevant records from Core
    → calls Context Engine to bundle
    → returns EunoiaContextBundle
    → AI / Agent uses bundle
    → Agent proposes outputs back to Core
    → Human confirms
```

---

## What Is Not in Phase 1

| Future Layer | Components |
|--------------|------------|
| Memory Engine | context-derived memory |
| Knowledge Graph | entity/concept graph |
| Intelligence Engine | reasoning, recommendations, risk detection |
| AI Gateway | model routing and guardrails |
| Agents | long-running and task-scoped agents |
| Dashboard | portfolio visualization |
| Web UI | browser interface |
| SaaS | multi-tenant product |
| Marketplace | plugins and templates |
| MCP | Model Context Protocol server |

These are defined in the architecture but not built now.

---

## Reference

- Full architecture: `docs/architecture/EUNOIA_PLATFORM_ARCHITECTURE.md`
- Full module map: `docs/architecture/EUNOIA_MODULE_MAP.md`
- Integration plan: `docs/architecture/EUNOIA_INTEGRATION_PLAN.md`
- Repository strategy: `docs/architecture/EUNOIA_REPOSITORY_STRATEGY.md`
- Fable implementation plan: `docs/architecture/EUNOIA_FABLE_IMPLEMENTATION_PLAN.md`

**End of 03_CURRENT_ARCHITECTURE.md**
