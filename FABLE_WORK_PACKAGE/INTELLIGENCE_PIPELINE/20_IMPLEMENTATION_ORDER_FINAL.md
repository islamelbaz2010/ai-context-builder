# Implementation Order — Final

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Dependency-ordered execution sequence for all Phase 1 tasks in `16_MASTER_EXECUTION_BACKLOG.md`. Source-code-free planning document only.

---

## 1. Ordering Principles

1. **Foundation before extraction.** Shared domain types, identity, references, trust, events, and configuration must exist before the Core runtime or AICB wrapping can use them.
2. **Core before bridges.** `eunoia-core` and Core services must read, write, validate, and append records before ingestion bridges publish proposals.
3. **Extraction before bridges.** AICB must produce governed, evidence-backed, ID-tagged output before bridges can transform it into Core proposals.
4. **Validation before closure.** The validation gate must exist before the CLI can confirm or context bundle generation can rely on canonical records.
5. **Context and CLI last.** The `EunoiaContextBundle` and `eunoia` CLI depend on all preceding components and the demo sequence.
6. **No circular dependencies.** P0 tasks do not depend on P1 tasks.

---

## 2. Phase 0 — Foundation (EXE-001 to EXE-016)

| Order | Task ID | Title | Immediate Dependencies | Output |
|-------|---------|-------|------------------------|--------|
| 1 | EXE-001 | `eunoia-domain` shared entities and interfaces | None | `libs/eunoia-domain/` |
| 2 | EXE-002 | `eunoia-identity` ID allocator and validation | EXE-001 | `libs/eunoia-identity/` |
| 3 | EXE-003 | `eunoia-references` reference and pointer model | EXE-001, EXE-002 | `libs/eunoia-references/` |
| 4 | EXE-004 | `eunoia-trust` trust-domain rules | EXE-001 | `libs/eunoia-trust/` |
| 5 | EXE-005 | `eunoia-events` append-only event log | EXE-001, EXE-002 | `libs/eunoia-events/` |
| 6 | EXE-006 | `eunoia-config` migration and schema | EXE-001 | `libs/eunoia-config/` |
| 7 | EXE-007 | `eunoia-core` Core record store and validation gate | EXE-001 to EXE-006 | `core/eunoia-core/` |
| 8 | EXE-008 | `identifier-service` runtime wrapper | EXE-002, EXE-007 | `services/identifier-service/` |
| 9 | EXE-009 | `reference-service` runtime wrapper | EXE-003, EXE-007 | `services/reference-service/` |
| 10 | EXE-010 | `registry-service` runtime wrapper | EXE-007, EXE-008 | `services/registry-service/` |
| 11 | EXE-011 | `decision-log-service` runtime wrapper | EXE-007, EXE-008 | `services/decision-log-service/` |
| 12 | EXE-012 | `knowledge-base-service` runtime wrapper | EXE-007, EXE-008 | `services/knowledge-base-service/` |
| 13 | EXE-013 | `session-record-service` runtime wrapper | EXE-007, EXE-008 | `services/session-record-service/` |
| 14 | EXE-014 | `trust-domain-service` runtime wrapper | EXE-004, EXE-007 | `services/trust-domain-service/` |
| 15 | EXE-015 | `notification-service` runtime wrapper | EXE-005, EXE-007 | `services/notification-service/` |
| 16 | EXE-016 | `eunoia init` workspace initializer | EXE-006, EXE-007 | CLI `init` command, workspace skeleton |

---

## 3. Phase 1 — Context Engine Integration (EXE-017 to EXE-033)

| Order | Task ID | Title | Immediate Dependencies | Output |
|-------|---------|-------|------------------------|--------|
| 17 | EXE-017 | `eunoia-context-engine` package refactor | EXE-001, EXE-006, EXE-002 | `engines/context-engine/` |
| 18 | EXE-018 | Governed `eunoia-config` integration with AICB | EXE-006, EXE-017 | AICB uses governed config loader |
| 19 | EXE-019 | Registry auto-discovery and repository identity | EXE-002, EXE-010, EXE-017 | `registry/` proposals |
| 20 | EXE-020 | Chunked file reading and pointer generation | EXE-017, EXE-003 | Chunked `ai-ready` output |
| 21 | EXE-021 | Governance-aware extraction layer | EXE-017, EXE-004 | `status: PROPOSED` extraction records |
| 22 | EXE-022 | EPOS-aligned confidence model and evidence index | EXE-001, EXE-003, EXE-017 | `EVIDENCE_INDEX.md`, `references/` |
| 23 | EXE-023 | Hybrid decision / mission / vision extractor | EXE-017, EXE-021 | `KnowledgeContext.mission/vision/decisions` |
| 24 | EXE-024 | Multi-source mission and vision extraction | EXE-023 | Merged mission/vision evidence |
| 25 | EXE-025 | Typed entity extraction and canonicalization | EXE-017, EXE-002, EXE-010 | `DOMAIN_MODEL.md` typed entities |
| 26 | EXE-026 | Trust-domain filtering for extraction and context | EXE-004, EXE-017, EXE-014 | Trust-aware output |
| 27 | EXE-027 | Append-only output and immutable ai-ready artifacts | EXE-007, EXE-017 | Versioned `ai-ready` with history |
| 28 | EXE-028 | `knowledge-bridge` ingestion bridge | EXE-012, EXE-021, EXE-022 | `proposals/knowledge/KB-...` |
| 29 | EXE-029 | `decision-bridge` ingestion bridge | EXE-011, EXE-023 | `proposals/decisions/DL-...` |
| 30 | EXE-030 | `concept-bridge` ingestion bridge | EXE-012, EXE-025 | `proposals/knowledge/KB-...` for concepts |
| 31 | EXE-031 | `evidence-bridge` ingestion bridge | EXE-003, EXE-009, EXE-022 | Resolvable evidence records |
| 32 | EXE-032 | `manifest-bridge` ingestion bridge | EXE-010, EXE-017 | Enriched `registry/REG-...` |
| 33 | EXE-033 | `portfolio-bridge` and cross-project relationships | EXE-010, EXE-017, EXE-019 | `CROSS_PROJECT_MAP.md`, `registry/REL-...` |

---

## 4. Phase 2 — Validation and Governance Hardening (EXE-034 to EXE-038)

| Order | Task ID | Title | Immediate Dependencies | Output |
|-------|---------|-------|------------------------|--------|
| 34 | EXE-034 | Pre-publish validation pipeline | EXE-007, EXE-028 to EXE-033 | `VALIDATION_REPORT.md`, `events/EVT-...` |
| 35 | EXE-035 | Duplicate detection and canonical objects | EXE-002, EXE-003, EXE-010, EXE-025 | `CANONICAL_OBJECTS.md`, merged proposals |
| 36 | EXE-036 | Broken reference / pointer detection | EXE-009, EXE-005 | `audit/REFERENCES.md`, events |
| 37 | EXE-037 | Governance Health Score | EXE-010, EXE-011, EXE-012 | Health score reports |
| 38 | EXE-038 | Plugin loader and export plugins | EXE-001, EXE-017 | `plugins/` directory and loader API |

---

## 5. Phase 3 — Context Bundle, CLI, and Closure (EXE-039 to EXE-044)

| Order | Task ID | Title | Immediate Dependencies | Output |
|-------|---------|-------|------------------------|--------|
| 39 | EXE-039 | `EunoiaContextBundle` format and `context-service` | EXE-001, EXE-006, EXE-010 to EXE-014, EXE-022, EXE-026 | `contexts/CTX-...` |
| 40 | EXE-040 | Human confirmation workflow | EXE-007, EXE-010 to EXE-012, EXE-029, EXE-030 | Ratified/rejected records |
| 41 | EXE-041 | `eunoia` CLI commands | EXE-016, EXE-018, EXE-028 to EXE-040 | Working `eunoia` CLI entry point |
| 42 | EXE-042 | EPOS repository architecture population and README | EXE-016, EXE-010 | Populated EPOS directories and README |
| 43 | EXE-043 | Integration, property, and CLI tests | EXE-001 to EXE-042 | CI-ready test suite |
| 44 | EXE-044 | Documentation and migration guide | EXE-041, EXE-042 | Developer and operator docs |

---

## 6. Dependency Graph

```text
Foundation (EXE-001 to EXE-016)
  ├─ domain, identity, references, trust, events, config
  ├─ eunoia-core store + validation gate
  ├─ Core services (identifier, reference, registry, decision-log, knowledge-base, session-record, trust-domain, notification)
  └─ eunoia init
        │
        ▼
Context Engine (EXE-017 to EXE-033)
  ├─ eunoia-context-engine package refactor
  ├─ governed config + registry auto-discovery
  ├─ extraction hardening (chunked reading, governance filter, confidence, evidence, mission/vision, typed entities, trust filter, append-only)
  └─ ingestion bridges (knowledge, decision, concept, evidence, manifest, portfolio)
        │
        ▼
Validation and Hardening (EXE-034 to EXE-038)
  ├─ pre-publish validation pipeline
  ├─ duplicate detection and canonical objects
  ├─ broken reference/pointer detection
  ├─ governance health score
  └─ plugin loader
        │
        ▼
Closure (EXE-039 to EXE-044)
  ├─ EunoiaContextBundle and context-service
  ├─ human confirmation workflow
  ├─ eunoia CLI
  ├─ EPOS repository population and README
  ├─ integration, property, and CLI tests
  └─ documentation and migration guide
```

---

## 7. Final Demo Sequence

The following command sequence must succeed after `EXE-044`:

```text
eunoia init
eunoia scan /path/to/projects
eunoia propose --from /path/to/ai-ready
eunoia confirm --id KB-YYYY-MM-DD-NNN
eunoia context --session SES-YYYY-MM-DD-NNN
eunoia review
```

---

*End of 20_IMPLEMENTATION_ORDER_FINAL.md*
