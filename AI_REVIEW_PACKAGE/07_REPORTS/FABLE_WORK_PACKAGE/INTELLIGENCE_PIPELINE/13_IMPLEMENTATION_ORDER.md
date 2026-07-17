# Eunoia Intelligence Pipeline v1 — Implementation Order

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Execution order and dependency graph for all Intelligence Pipeline tasks.

---

## 1. Ordering Principles

1. **Foundation before extraction.** Identity, references, configuration, and registry must be in place before extraction can produce meaningful proposals.
2. **Extraction before bridges.** The extraction engine must produce stable, governed, and evidence-backed output before bridges can transform them.
3. **Validation before publish.** The validation gate must be implemented before any `ai-ready` or proposal artifacts are published.
4. **Context bundle last.** The `EunoiaContextBundle` depends on all preceding components.
5. **No circular dependencies.** No P0 task depends on a P1 task.

---

## 2. Phase-by-Phase Order

### Phase 0 — Foundation (Week 1–2)

| Order | Task | Why first? | Output |
|-------|------|------------|--------|
| 1 | `eunoia-domain` library | All other code shares these types | `libs/eunoia-domain` |
| 2 | `eunoia-identity` library | Every record needs a permanent ID | `libs/eunoia-identity` |
| 3 | `eunoia-references` library | Cross-record links and pointers | `libs/eunoia-references` |
| 4 | `eunoia-config` migration | Centralize workspace/project settings | `libs/eunoia-config` |
| 5 | `eunoia-context-engine` packaging | Refactor AICB as platform module | `engines/context-engine` |
| 6 | Repository identity / alias resolution | Canonical IDs for repositories | `REG-REPO-...` |
| 7 | Registry auto-discovery | Discovered projects before extraction | `registry/` proposals |
| 8 | Session record creation | Every scan becomes a Session Record | `sessions/SES-...` |

### Phase 1 — Core Extraction (Week 3–4)

| Order | Task | Dependencies | Output |
|-------|------|--------------|--------|
| 9 | Chunked file reader | `eunoia-scanner`, `eunoia-config` | Large file handling |
| 10 | Multi-source mission/vision extractor | `KnowledgeExtractor`, `DocumentationDetector` | `KnowledgeContext.mission/vision` |
| 11 | Typed entity extraction | `KnowledgeExtractor`, `eunoia-identity` | `DomainConcept` with kind |
| 12 | Entity canonicalization | `eunoia-identity`, `registry-service` | Canonical `KB-`/`REG-` IDs |
| 13 | Confidence model | `eunoia-domain`, `Evidence` | EPOS-aligned `ConfidenceLevel` |

### Phase 2 — Structured Knowledge (Week 5–6)

| Order | Task | Dependencies | Output |
|-------|------|--------------|--------|
| 14 | Decision extractor (MADR, Nygard, lightweight) | `DocumentationDetector` | `DecisionRecord` |
| 15 | Decision bridge | `DecisionRecord`, `DecisionLogService` | `proposals/DL-...` |
| 16 | Domain concept / glossary bridge | `DomainConcept`, `KnowledgeBaseService` | `proposals/KB-...` |
| 17 | Relationship extractor | `EntityExtractor`, `eunoia-references` | `Relationship` |
| 18 | Cross-project relationship extraction | `CrossProjectMapGenerator`, `DependencyParser` | `CROSS_PROJECT_MAP.md` |

### Phase 3 — Governance and Evidence (Week 7–8)

| Order | Task | Dependencies | Output |
|-------|------|--------------|--------|
| 19 | Governance filter | `EPOS_GOVERNANCE_CHARTER`, `DecisionRecord` | `status: PROPOSED`, `authority_tier` |
| 20 | Evidence-to-reference/pointer mapping | `Evidence`, `eunoia-references` | `Reference`/`Pointer` records |
| 21 | Evidence index generator | `Evidence` | `EVIDENCE_INDEX.md` |
| 22 | Trust-domain filter | `eunoia-trust`, `eunoia-config` | Trust-aware extraction |
| 23 | Append-only output | `eunoia-core`, `export-service` | Versioned `ai-ready` artifacts |

### Phase 4 — Validation and Registry (Week 9–10)

| Order | Task | Dependencies | Output |
|-------|------|--------------|--------|
| 24 | Validation gate | `eunoia-identity`, `reference-service`, `trust-domain-service` | `ValidationGate` |
| 25 | Pre-publish validation pipeline | `ValidationGate`, `export-service`, bridges | `VALIDATION_REPORT.md` |
| 26 | Duplicate detection | `EntityExtractor`, `Deduplicator` | `CANONICAL_OBJECTS.md` |
| 27 | Registry enrichment | `registry-service`, `TechStackGenerator`, `DependencyParser` | Rich `REG-...` entries |
| 28 | Broken reference/pointer detection | `reference-service`, `eunoia-events` | `audit/REFERENCES.md` |
| 29 | Project registry quality gate | `registry-service`, `validation gate` | Registry completeness checks |

### Phase 5 — Context Bundle and Closure (Week 11–12)

| Order | Task | Dependencies | Output |
|-------|------|--------------|--------|
| 30 | `EunoiaContextBundle` schema | `eunoia-context`, `eunoia-domain` | `contexts/CTX-...` |
| 31 | Context service | `EunoiaContextBundle`, `knowledge-base-service`, `registry-service` | `eunoia context` command |
| 32 | Proposal + confirmation workflow | All bridges, `eunoia-core` | `eunoia confirm`/`reject` |
| 33 | Portfolio index alignment | `CompanyIndexGenerator`, `trust-domain-service` | `COMPANY_INDEX.md` |
| 34 | Plugin API (P2) | `eunoia-domain` interfaces, `export-service` | `eunoia plugin list/load` |
| 35 | Full end-to-end demo | All above | Working CLI demo |

---

## 3. Dependency Graph

```text
eunoia-domain
  ├─ eunoia-identity
  ├─ eunoia-references
  ├─ eunoia-trust
  ├─ eunoia-events
  └─ eunoia-config

        eunoia-identity + eunoia-references
                  ↓
        eunoia-context-engine (AICB refactored)
                  ↓
        ┌─────────┼─────────┐
        ↓         ↓         ↓
  Scan Service  Extraction Service  Export Service
        │         │         │
        └─────────┼─────────┘
                  ↓
        Ingestion Bridges
                  ↓
        Validation Gate
                  ↓
        Core (EPOS) proposal queue
                  ↓
        Human Confirmation
                  ↓
        Context Service / EunoiaContextBundle
```

---

## 4. Task Dependencies Table

| Task | Direct Dependencies | Must be ready before |
|------|---------------------|----------------------|
| PIPE-001 | `eunoia-domain`, `EPOS_GOVERNANCE_CHARTER` | PIPE-002, PIPE-012, PIPE-021 |
| PIPE-002 | PIPE-001, `eunoia-config` | PIPE-012, PIPE-021 |
| PIPE-003 | `eunoia-identity`, `eunoia-references` | PIPE-004, PIPE-012, PIPE-021 |
| PIPE-004 | PIPE-003, `knowledge-base-service`, `decision-log-service` | PIPE-027 |
| PIPE-005 | `eunoia-identity` | PIPE-002, PIPE-009, PIPE-012, PIPE-013, PIPE-019, PIPE-023 |
| PIPE-006 | `eunoia-context`, `context-service` | PIPE-027 |
| PIPE-007 | `eunoia-scanner`, `eunoia-config` | PIPE-002, PIPE-022 |
| PIPE-008 | `session-record-service`, `eunoia-events` | — |
| PIPE-009 | `eunoia-scanner`, `registry-service`, `eunoia-identity` | PIPE-015, PIPE-016, PIPE-020, PIPE-024 |
| PIPE-010 | `eunoia-config`, `eunoia` CLI | All CLI-driven tasks |
| PIPE-011 | `eunoia-domain`, `eunoia-references` | PIPE-021, PIPE-027 |
| PIPE-012 | PIPE-002, PIPE-005, `decision-log-service` | PIPE-004 |
| PIPE-013 | `eunoia-domain`, `knowledge-base-service` | PIPE-019 |
| PIPE-014 | `eunoia-references`, `evidence-bridge` | PIPE-021 |
| PIPE-015 | PIPE-009, `eunoia-references` | PIPE-016, PIPE-021 |
| PIPE-016 | PIPE-009, PIPE-015, `trust-domain-service` | PIPE-027 |
| PIPE-017 | `eunoia-trust`, `context-service` | PIPE-006, PIPE-027 |
| PIPE-018 | `eunoia-core`, `eunoia-events` | `ai-ready` output from all generators |
| PIPE-019 | `eunoia-identity`, `eunoia-references`, `registry-service` | PIPE-020, PIPE-021 |
| PIPE-020 | PIPE-009, `TechStackGenerator`, `DependencyParser` | PIPE-021 |
| PIPE-021 | All bridges, `eunoia-core`, `reference-service` | Final export and proposal steps |
| PIPE-022 | PIPE-002, `eunoia-domain` | PIPE-006 |
| PIPE-023 | PIPE-013, `eunoia-identity` | PIPE-024 |
| PIPE-024 | PIPE-023, PIPE-015, `eunoia-references` | PIPE-021 |
| PIPE-025 | `eunoia-identity`, `GitReader`, `registry-service` | PIPE-009 |
| PIPE-026 | `reference-service`, `eunoia-events` | PIPE-021 |
| PIPE-027 | PIPE-006, `eunoia-context`, `export-service` | Final demo |
| PIPE-028 | `eunoia-domain`, `eunoia-config`, `eunoia-identity` | PIPE-002, PIPE-007, PIPE-022 |
| PIPE-029 | `eunoia-config`, `FileSystemReader` | PIPE-002 |
| PIPE-030 | `eunoia-domain` interfaces, `export-service` | — |

---

## 5. Milestones

| Milestone | Phase | Definition of Done |
|-----------|-------|---------------------|
| **M1: Foundation complete** | End of Phase 0 | `eunoia init` and `eunoia scan` create sessions and registry proposals; all shared libraries pass tests |
| **M2: Extraction hardened** | End of Phase 1 | Mission/vision, entities, and confidence produced from all fixture projects |
| **M3: Structured knowledge** | End of Phase 2 | Decisions, concepts, relationships extracted and proposed to Core |
| **M4: Governance and evidence** | End of Phase 3 | All proposals are `PROPOSED`; evidence is `Reference`/`Pointer`; trust-domain filtering works |
| **M5: Validation and registry** | End of Phase 4 | Validation gate blocks broken records; registry enriched; canonical objects generated |
| **M6: Pipeline complete** | End of Phase 5 | `eunoia context` produces `EunoiaContextBundle`; full demo passes; acceptance tests green |

---

*End of 13_IMPLEMENTATION_ORDER.md*
