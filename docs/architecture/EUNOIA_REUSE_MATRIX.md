# Eunoia Reuse Matrix

**Version:** 1.0  
**Date:** 2026-07-16  
**Purpose:** List everything reusable across the Eunoia ecosystem, with estimated hours saved, risk, priority, owner, and destination.

---

## Legend

| Action | Meaning |
|--------|---------|
| `reuse` | Use as-is, with minimal packaging. |
| `improve` | Extend or harden before use. |
| `merge` | Combine with another component to form a unified capability. |
| `new` | Build from scratch; no reusable source exists. |
| `keep` | Already in the right place; no move. |

| Risk | Meaning |
|------|---------|
| **Low** | Proven, tested, low integration effort. |
| **Medium** | Requires refactoring, alignment, or new tests. |
| **High** | Requires significant architectural work or governance approval. |

| Priority | Meaning |
|----------|---------|
| **P0** | Blocks platform foundation. |
| **P1** | High-value integration or hardening. |
| **P2** | Future or enhancement. |

---

## Reuse Matrix

| # | Item | Source | Action | Destination | Hours Saved | Risk | Priority | Owner |
|---|------|--------|--------|-------------|-------------|------|----------|-------|
| 1 | `FileSystemReader` | AICB | `reuse` | `eunoia-scanner` library | 50 | Low | P0 | AICB |
| 2 | `ProjectScanner` | AICB | `reuse` | `scan-service` | 60 | Low | P0 | AICB |
| 3 | `LanguageDetector` | AICB | `reuse` | `eunoia-scanner` | 30 | Low | P0 | AICB |
| 4 | `FrameworkDetector` | AICB | `reuse` | `eunoia-scanner` | 30 | Low | P0 | AICB |
| 5 | `PackageManagerDetector` | AICB | `reuse` | `eunoia-scanner` | 20 | Low | P0 | AICB |
| 6 | `DependencyParser` | AICB | `reuse` | `eunoia-scanner` | 30 | Low | P0 | AICB |
| 7 | `DocumentationDetector` | AICB | `reuse` | `eunoia-scanner` / `extraction-service` | 40 | Low | P0 | AICB |
| 8 | `GitReader` | AICB | `reuse` | `eunoia-git` library | 20 | Low | P0 | AICB |
| 9 | `KnowledgeExtractor` | AICB | `improve` | `eunoia-extractor` library | 120 | Medium | P0 | AICB |
| 10 | `DecisionHistoryGenerator` | AICB | `improve` | `eunoia-extractor` | 40 | Medium | P0 | AICB |
| 11 | `DomainModelGenerator` | AICB | `improve` | `eunoia-extractor` | 40 | Medium | P0 | AICB |
| 12 | `EvidenceIndexGenerator` | AICB | `improve` | `eunoia-extractor` | 30 | Medium | P0 | AICB |
| 13 | `ContextGenerator` | AICB | `improve` | `eunoia-context-engine` / `context-service` | 60 | Medium | P0 | AICB |
| 14 | `ImportantFilesGenerator` | AICB | `reuse` | `eunoia-context-engine` | 25 | Low | P0 | AICB |
| 15 | `SummaryGenerator` | AICB | `reuse` | `eunoia-context-engine` | 15 | Low | P0 | AICB |
| 16 | `FileTreeGenerator` | AICB | `reuse` | `eunoia-context-engine` | 15 | Low | P0 | AICB |
| 17 | `DependenciesGenerator` | AICB | `reuse` | `eunoia-context-engine` | 15 | Low | P0 | AICB |
| 18 | `TechStackGenerator` | AICB | `reuse` | `eunoia-context-engine` | 15 | Low | P0 | AICB |
| 19 | `ManifestGenerator` | AICB | `reuse` | `eunoia-context-engine` | 15 | Low | P0 | AICB |
| 20 | `CompanyIndexGenerator` | AICB | `improve` | `eunoia-context-engine` / `dashboard` | 40 | Medium | P1 | AICB |
| 21 | `CrossProjectMapGenerator` | AICB | `improve` | `eunoia-context-engine` / `knowledge-graph` | 40 | Medium | P1 | AICB |
| 22 | `ClaudeProjectReadyGenerator` | AICB | `improve` | `claude-export-plugin` | 30 | Medium | P1 | AICB |
| 23 | `Orchestrator` + `ScanState` | AICB | `reuse` | `scan-service` | 60 | Low | P0 | AICB |
| 24 | `Archiver` | AICB | `reuse` | `export-service` | 10 | Low | P0 | AICB |
| 25 | `Settings` + `config_schema.json` | AICB | `improve` | `eunoia-config` library | 30 | Medium | P0 | AICB |
| 26 | `AICB CLI` (`prepare-ai-context`) | AICB | `reuse` | `eunoia` CLI subcommand | 35 | Low | P0 | AICB |
| 27 | `AICB domain entities` | AICB | `merge` | `eunoia-domain` library | 40 | Medium | P0 | AICB |
| 28 | `AICB interfaces` (`IFileSystemReader`, etc.) | AICB | `reuse` | `eunoia-domain` plugin API | 20 | Low | P0 | AICB |
| 29 | `EPOS_CONSTITUTION_v1.2.md` | EPOS | `keep` | `canon/EPOS` | N/A | Low | P0 | EPOS |
| 30 | `EPOS_GOVERNANCE_CHARTER_v1.1.md` | EPOS | `keep` | `canon/EPOS` | N/A | Low | P0 | EPOS |
| 31 | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | EPOS | `keep` | `canon/EPOS` | N/A | Low | P0 | EPOS |
| 32 | Identity/Identifier model | EPOS | `reuse` | `eunoia-identity` library | 80 | Medium | P0 | EPOS |
| 33 | Reference/Pointer model | EPOS | `reuse` | `eunoia-references` library | 80 | Medium | P0 | EPOS |
| 34 | Trust Domain concept | EPOS | `reuse` | `eunoia-trust` library | 40 | Medium | P0 | EPOS |
| 35 | Registry Entity types | EPOS | `reuse` | `registry-service` | 30 | Medium | P0 | EPOS |
| 36 | Decision Log concept | EPOS | `reuse` | `decision-log-service` | 30 | Medium | P0 | EPOS |
| 37 | Knowledge Base concept | EPOS | `reuse` | `knowledge-base-service` | 30 | Medium | P0 | EPOS |
| 38 | Session Record concept | EPOS | `reuse` | `session-record-service` | 30 | Medium | P0 | EPOS |
| 39 | Weekly Review concept | EPOS | `reuse` | `eunoia-weekly-review` | 20 | Medium | P0 | EPOS |
| 40 | `GOVERNANCE_DECISION_MATRIX.md` | EPOS | `reuse` | `eunoia-governance` library | 30 | Medium | P0 | EPOS |
| 41 | `GOVERNANCE_GLOSSARY.md` | EPOS | `reuse` | `eunoia-domain` / `knowledge-base-service` | 15 | Low | P0 | EPOS |
| 42 | `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` | EPOS | `keep` | Project planning | N/A | Low | P0 | EPOS |
| 43 | `eunoia-domain` library | New | `new` | `libs/eunoia-domain` | 0 | Medium | P0 | Eunoia |
| 44 | `eunoia-identity` library | New | `new` | `libs/eunoia-identity` | 0 | Medium | P0 | Eunoia |
| 45 | `eunoia-references` library | New | `new` | `libs/eunoia-references` | 0 | Medium | P0 | Eunoia |
| 46 | `eunoia-trust` library | New | `new` | `libs/eunoia-trust` | 0 | Medium | P0 | Eunoia |
| 47 | `eunoia-events` library | New | `new` | `libs/eunoia-events` | 0 | Medium | P0 | Eunoia |
| 48 | `eunoia-core` runtime | New | `new` | `eunoia-platform` | 0 | High | P0 | Eunoia |
| 49 | `registry-service` | New | `new` | `services/registry-service` | 0 | High | P0 | Eunoia |
| 50 | `decision-log-service` | New | `new` | `services/decision-log-service` | 0 | High | P0 | Eunoia |
| 51 | `knowledge-base-service` | New | `new` | `services/knowledge-base-service` | 0 | High | P0 | Eunoia |
| 52 | `session-record-service` | New | `new` | `services/session-record-service` | 0 | High | P0 | Eunoia |
| 53 | `trust-domain-service` | New | `new` | `services/trust-domain-service` | 0 | High | P0 | Eunoia |
| 54 | `identifier-service` | New | `new` | `services/identifier-service` | 0 | High | P0 | Eunoia |
| 55 | `reference-service` | New | `new` | `services/reference-service` | 0 | High | P0 | Eunoia |
| 56 | `notification-service` | New | `new` | `services/notification-service` | 0 | Medium | P0 | Eunoia |
| 57 | `context-service` | New | `new` | `services/context-service` | 0 | High | P0 | Eunoia |
| 58 | `eunoia` CLI | New | `new` | `cli/eunoia` | 0 | Medium | P0 | Eunoia |
| 59 | Ingestion bridges | New | `new` | `services/bridges` | 0 | High | P1 | Eunoia |
| 60 | `EunoiaContextBundle` format | New | `new` | `libs/eunoia-context` | 0 | Medium | P0 | Eunoia |
| 61 | Human confirmation workflow | New | `new` | `eunoia-core` / `services` | 0 | High | P1 | Eunoia |
| 62 | `memory-engine` | New | `new` | `modules/memory-engine` | 0 | High | P2 | Eunoia |
| 63 | `knowledge-graph` | New | `new` | `modules/knowledge-graph` | 0 | High | P2 | Eunoia |
| 64 | `intelligence-engine` | New | `new` | `modules/intelligence-engine` | 0 | High | P2 | Eunoia |
| 65 | `gateway-service` | New | `new` | `services/gateway-service` | 0 | High | P2 | Eunoia |
| 66 | `agent-service` | New | `new` | `services/agent-service` | 0 | High | P2 | Eunoia |
| 67 | `dashboard` | New | `new` | `products/dashboard` | 0 | Medium | P2 | Eunoia |
| 68 | `web-ui` | New | `new` | `products/web-ui` | 0 | Medium | P2 | Eunoia |
| 69 | `saas` | New | `new` | `products/saas` | 0 | High | P2 | Eunoia |
| 70 | `marketplace` | New | `new` | `products/marketplace` | 0 | Medium | P2 | Eunoia |
| 71 | `mcp-plugin` | New | `new` | `plugins/mcp-plugin` | 0 | Medium | P2 | Eunoia |
| 72 | `github-integration-plugin` | AICB backlog | `new` | `plugins/github-integration` | 40 | Medium | P2 | Eunoia |
| 73 | `slack-integration-plugin` | New | `new` | `plugins/slack-integration` | 0 | Medium | P2 | Eunoia |
| 74 | `notion-integration-plugin` | New | `new` | `plugins/notion-integration` | 0 | Medium | P2 | Eunoia |
| 75 | `vscode-plugin` | New | `new` | `plugins/vscode-plugin` | 0 | Medium | P2 | Eunoia |
| 76 | `ai_context_config.yaml` | EPOS root | `delete` | Replaced by `eunoia-config` | 0 | Low | P0 | Eunoia |
| 77 | `automation/build-ai-context` | EPOS root | `delete` | Replaced by `eunoia scan` | 0 | Low | P0 | Eunoia |
| 78 | `README.md` | EPOS root | `new` | `README.md` | 0 | Low | P1 | Eunoia |
| 79 | Empty `architecture/` directory | EPOS | `new` | Populated with architecture docs | 0 | Low | P0 | Eunoia |
| 80 | Empty `dashboard/` directory | EPOS | `new` | Future dashboard product | 0 | Medium | P2 | Eunoia |
| 81 | Empty `docs/` directory | EPOS | `new` | Platform docs | 0 | Low | P1 | Eunoia |
| 82 | Empty `portfolio/` directory | EPOS | `new` | Portfolio entities | 0 | Medium | P1 | Eunoia |
| 83 | Empty `projects/` directory | EPOS | `new` | Project entities | 0 | Medium | P1 | Eunoia |
| 84 | Empty `registry/` directory | EPOS | `new` | Registry entries | 0 | Medium | P0 | Eunoia |
| 85 | Empty `sessions/` directory | EPOS | `new` | Session records | 0 | Medium | P0 | Eunoia |
| 86 | Empty `templates/` directory | EPOS | `new` | Templates | 0 | Low | P1 | Eunoia |

---

## Summary by Action

| Action | Count | Total Hours Saved |
|--------|-------|-------------------|
| `reuse` | 22 | ~600 |
| `improve` | 10 | ~400 |
| `merge` | 2 | ~80 |
| `keep` | 5 | N/A |
| `new` | 49 | — |
| `delete` | 2 | — |

**Estimated total hours saved by reuse/improve/merge:** ~1,080 engineering hours.

---

## Summary by Risk

| Risk | Count |
|------|-------|
| Low | 35 |
| Medium | 35 |
| High | 16 |

**Highest-risk items:** Core runtime, Core services, context service, ingestion bridges, human confirmation, future `gateway-service`, `agent-service`, `saas`.

---

## Summary by Priority

| Priority | Count |
|----------|-------|
| P0 | 45 |
| P1 | 12 |
| P2 | 29 |

---

## Ownership Summary

| Owner | Items |
|-------|-------|
| AICB | 1–28 (scanning, extraction, context, generators, CLI) |
| EPOS | 29–42 (canon, governance, identity, reference, concepts) |
| Eunoia | 43–86 (libraries, services, modules, products, new features) |

---

*End of Eunoia Reuse Matrix.*
