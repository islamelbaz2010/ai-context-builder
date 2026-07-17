# Eunoia Intelligence Pipeline v1 — Implementation Sprint

**Version:** 1.0  
**Date:** 2026-07-16  
**Duration:** 12 weeks (6 × 2-week sprints)  
**Sprint capacity:** 2 senior engineers + 1 ML engineer + 1 QA engineer (~160 hours/person/sprint = 1,280 total hours).  
**Scope:** Close every documented engineering weakness in the Intelligence Extraction Pipeline that feeds EPOS and the future Company Brain. No architecture redesign. No new specification.

---

## 1. Sprint Goal

Deliver a governed, identity-aware, reference-validated, confidence-scored, human-confirmed Intelligence Pipeline that extracts mission, vision, decisions, entities, relationships, domain concepts, and evidence from repositories and produces validated `ai-ready` artifacts and `EunoiaContextBundle` proposals.

---

## 2. Sprint Schedule

| Sprint | Dates | Theme | Top deliverables |
|--------|-------|-------|------------------|
| **S1 — Foundation** | Week 1–2 | Shared libraries and identity | `eunoia-domain`, `eunoia-identity`, `eunoia-references`, `eunoia-config`, repository identity, id allocation |
| **S2 — Core extraction hardening** | Week 3–4 | Extraction engine | `eunoia-context-engine` package, chunked file reading, mission/vision extractor, typed entity extractor |
| **S3 — Decision, entity, relationship extraction** | Week 5–6 | Structured knowledge | Hybrid decision extractor, decision bridge, relationship extractor, entity canonicalization |
| **S4 — Governance and confidence** | Week 7–8 | Governance and evidence | Governance filter, EPOS-aligned confidence, evidence-to-reference, trust-domain filtering |
| **S5 — Validation and registry** | Week 9–10 | Quality gates | Pre-publish validation, registry auto-discovery/enrichment, duplicate detection, project registry quality |
| **S6 — Context and closure** | Week 11–12 | Context bundle, CLI, acceptance | `EunoiaContextBundle` generation, context service CLI, end-to-end demo, acceptance tests |

---

## 3. Epic Mapping

| Epic | Task IDs | Sprints |
|------|----------|---------|
| Foundation and identity | PIPE-005, PIPE-009, PIPE-010, PIPE-025, PIPE-028 | S1, S2 |
| Extraction quality | PIPE-002, PIPE-007, PIPE-022, PIPE-023, PIPE-024 | S2, S3 |
| Governance and confidence | PIPE-001, PIPE-011, PIPE-017, PIPE-018 | S4, S5 |
| Record lifecycle and bridges | PIPE-003, PIPE-004, PIPE-012, PIPE-013, PIPE-014, PIPE-021 | S3, S4, S5 |
| Registry and relationships | PIPE-015, PIPE-016, PIPE-019, PIPE-020, PIPE-026 | S3, S5 |
| Context bundle and CLI | PIPE-006, PIPE-027, PIPE-029, PIPE-030 | S2, S6 |

---

## 4. Sprint Backlogs

### Sprint 1 — Foundation (Week 1–2)

**Goal:** All shared libraries are installable, identity/reference models are validated, and AICB is packaged as `eunoia-context-engine`.

| Task | Priority | Owner | Story points |
|------|----------|-------|--------------|
| PIPE-005 — EPOS ID Assignment for Extracted Records | P0 | Platform | 13 |
| PIPE-025 — Repository Identity and Canonical Alias Resolution | P0 | Platform | 8 |
| PIPE-010 — Governed `eunoia-config` Migration and CLI Integration | P0 | Context Engine | 8 |
| PIPE-028 — Package and Rename AICB as `eunoia-context-engine` | P0 | Context Engine | 8 |
| PIPE-009 — Registry Auto-Discovery and Project Identity | P0 | Platform | 13 |

**Sprint acceptance criteria**

1. `pip install -e engines/context-engine` succeeds.
2. `identifier-service` allocates `KB-`, `DL-`, `SES-`, `REG-` IDs with collision detection.
3. `eunoia-config` loads workspace and legacy `ai_context_config.yaml`.
4. `eunoia scan` creates a session record and registry proposals.

**Definition of Done**

- Unit tests pass for `eunoia-identity`, `eunoia-references`, `eunoia-config`.
- No new duplicate scanner or extractor.
- CI job runs `pytest` on every commit.

---

### Sprint 2 — Core Extraction Hardening (Week 3–4)

**Goal:** The extraction engine handles large documents, extracts mission/vision from multiple sources, and types entities.

| Task | Priority | Owner | Story points |
|------|----------|-------|--------------|
| PIPE-007 — Chunked Knowledge Extraction and Long-Document Handling | P1 | Context Engine | 8 |
| PIPE-022 — Multi-Source Mission & Vision Extraction | P0 | Context Engine | 13 |
| PIPE-023 — Typed Entity Extraction and Canonicalization | P1 | Context Engine | 13 |
| PIPE-006 — Task-Scoped Context Bundle and Relevance Scoring | P0 | Context Engine | 13 |
| PIPE-029 — Project-Level `eunoia-config` Overrides | P2 | Context Engine | 5 |

**Sprint acceptance criteria**

1. Files > 500 KB are chunked with line-range pointers.
2. Mission and vision are populated from `VISION.md`, `README.md`, `pyproject.toml`/`package.json`.
3. Entities receive `entity|product|service|role|concept|term` kind.
4. `EunoiaContextBundle` schema is valid and bounded.

**Definition of Done**

- Extraction golden tests pass for mission/vision and typed entities.
- Context bundle excludes records outside the session trust domain.
- Documentation updated.

---

### Sprint 3 — Decision, Entity, Relationship Extraction (Week 5–6)

**Goal:** Structured decisions, entities, relationships, and domain concepts are extracted and proposed to EPOS.

| Task | Priority | Owner | Story points |
|------|----------|-------|--------------|
| PIPE-002 — Hybrid Decision / Mission / Vision Extractor | P0 | Context Engine | 21 |
| PIPE-012 — Decision Extraction → EPOS Decision Log Bridge | P0 | Platform | 13 |
| PIPE-013 — Domain Model / Glossary → KB Concept Bridge | P1 | Context Engine | 8 |
| PIPE-024 — Entity Relationship Extraction from Architecture Docs | P1 | Context Engine | 13 |
| PIPE-015 — Cross-Project Relationship Extraction and Registry Relationships | P1 | Context Engine | 13 |

**Sprint acceptance criteria**

1. ADR parser supports MADR, Nygard, and lightweight formats.
2. `decision-bridge` emits `PROPOSED` `DL-` records.
3. `concept-bridge` emits `KB-` proposals for domain concepts.
4. Relationship extractor emits `depends-on`, `composes`, `uses`, `owns`, `references` with evidence.

**Definition of Done**

- Decision golden tests pass for all fixture formats.
- Cross-project map includes governance relationships.
- All bridges produce `PROPOSED` status only.

---

### Sprint 4 — Governance and Confidence (Week 7–8)

**Goal:** Extraction is authority-aware, confidence is EPOS-aligned, and evidence becomes formal references.

| Task | Priority | Owner | Story points |
|------|----------|-------|--------------|
| PIPE-001 — Governance-Aware Extraction Layer | P0 | Platform | 13 |
| PIPE-011 — EPOS-Aligned Confidence Model and Evidence Index | P0 | Context Engine | 13 |
| PIPE-014 — Evidence-to-Reference / Pointer Normalization | P1 | Platform | 8 |
| PIPE-017 — Trust-Domain Filtering for Extraction and Context | P1 | Platform | 13 |
| PIPE-018 — Append-Only Output and Immutable ai-ready Artifacts | P1 | Context Engine | 8 |

**Sprint acceptance criteria**

1. No extracted record has `status: RATIFIED`.
2. Confidence maps to `High/Medium/Low/Unknown` with explicit evidence.
3. `Evidence` objects become `Reference`/`Pointer` records.
4. AICB output is append-only with `supersedes` links.

**Definition of Done**

- `test_governance_filter` passes for all authority tiers.
- `test_evidence_to_reference` passes.
- `test_no_overwrite` passes.

---

### Sprint 5 — Validation and Registry (Week 9–10)

**Goal:** Pre-publication quality gates block invalid records and the registry is enriched and deduplicated.

| Task | Priority | Owner | Story points |
|------|----------|-------|--------------|
| PIPE-021 — Pre-Publish Validation Pipeline | P0 | Platform | 13 |
| PIPE-019 — Duplicate Detection and Canonical Object Generation | P1 | Platform | 13 |
| PIPE-020 — Project Registry Enrichment and Quality Gates | P1 | Platform | 8 |
| PIPE-026 — Broken Reference / Pointer Detection and Repair | P1 | Platform | 8 |
| PIPE-008 — Session-Record-Driven Resume and Replay | P1 | Platform | 5 |

**Sprint acceptance criteria**

1. Validation blocks broken references and missing evidence.
2. Duplicate detection merges identical entities with `duplicate-of` references.
3. Registry entries include tech stack, dependencies, and owner.
4. Broken references create `EVT-` events.

**Definition of Done**

- `VALIDATION_REPORT.md` is generated for every project.
- `CANONICAL_OBJECTS.md` is generated.
- Registry quality gate rejects incomplete proposals.

---

### Sprint 6 — Context Bundle and Closure (Week 11–12)

**Goal:** The `eunoia context` command produces a valid, bounded, trust-domain-aware `EunoiaContextBundle` and the full demo sequence runs.

| Task | Priority | Owner | Story points |
|------|----------|-------|--------------|
| PIPE-027 — `EunoiaContextBundle` Generation from Context Service | P0 | Platform | 13 |
| PIPE-004 — Proposal + Confirmation Workflow for Extracted Records | P0 | Platform | 13 |
| PIPE-016 — Portfolio Index aligned with Registry and Trust Domains | P1 | Context Engine | 8 |
| PIPE-030 — Detector / Generator Plugin API | P2 | Platform | 8 |
| PIPE-003 — Identity, Reference and Supersession Pipeline | P0 | Platform | 8 |

**Sprint acceptance criteria**

1. `eunoia context --session SES-...` returns `CTX-...` bundle.
2. `eunoia confirm --id KB-...` appends `RATIFIED` record.
3. `eunoia review` produces a weekly summary.
4. Full `init → scan → propose → confirm → context → review` demo passes.

**Definition of Done**

- Integration tests pass.
- Test coverage ≥ 80% for Core and Context services.
- All actions recorded in `sessions/` and `events/`.

---

## 5. Sprint Dependency Diagram

```text
S1: Foundation
  │ provides eunoia-identity, eunoia-references, eunoia-config
  ▼
S2: Core Extraction
  │ provides chunked extraction, mission/vision, typed entities, bundle schema
  ▼
S3: Structured Knowledge
  │ provides decision/entity/relationship extraction, bridges
  ▼
S4: Governance
  │ provides governance filter, confidence, evidence, trust domain
  ▼
S5: Validation
  │ provides validation gate, duplicate detection, registry enrichment
  ▼
S6: Context & Closure
  │ produces EunoiaContextBundle CLI and full demo
```

---

## 6. Roles and Responsibilities

| Role | Responsibilities |
|------|------------------|
| **Senior Platform Engineer** | `eunoia-domain`, `eunoia-identity`, `eunoia-references`, `eunoia-core`, bridges, validation |
| **Context Engine Engineer** | Refactor AICB, chunked extraction, mission/vision, decision/entity/relationship extractors |
| **QA / Automation Engineer** | Golden fixtures, acceptance tests, CLI end-to-end, coverage, CI |
| **Principal Engineer** | Architecture review, acceptance of `RATIFIED` records, weekly review |

---

## 7. Sprint Ceremonies

| Ceremony | Cadence | Output |
|----------|---------|--------|
| Sprint planning | Every 2 weeks on Monday | Sprint backlog, story points |
| Daily stand-up | Daily 15 min | Blockers, task handoffs |
| Acceptance review | Every Friday | Ratified records and demo |
| Retrospective | End of sprint | Process improvements, risk update |

---

## 8. Exit Criteria

1. All P0 tasks completed and tested.
2. Full demo `eunoia init → scan → propose → confirm → context → review` runs in a clean environment.
3. No AICB output is canonical without human confirmation.
4. No record is deleted.
5. Coverage ≥ 80% for Core and Context services.

---

*End of 02_IMPLEMENTATION_SPRINT.md*
