# Reuse Report — EPOS / AI Context Builder

**Date:** 2026-07-16  
**Purpose:** Identify duplicated work, reusable modules, documents, engines, architecture, and concepts between EPOS and AI Context Builder, and estimate engineering hours saved by reuse.

---

## 1. Duplicated Work

| Duplicated Area | EPOS | AI Context Builder | Notes |
|-----------------|------|--------------------|-------|
| Knowledge capture intent | `Knowledge Base` (Constitution, Charter) | `KnowledgeContext`, `KnowledgeDocument`, `KnowledgeExtractor` | Both aim to preserve knowledge, but EPOS is canonical and AICB is extractive. |
| Decision record intent | `Decision Log` (Charter Section 3) | `DecisionRecord`, `DecisionHistoryGenerator`, ADR parser | Both identify decisions; EPOS governs, AICB extracts. |
| Glossary / concept intent | `GOVERNANCE_GLOSSARY.md`, Registry Entity types | `DomainModelGenerator`, glossary extraction | Both maintain domain vocabulary; EPOS is canonical, AICB extracts. |
| Evidence / provenance intent | `References` and `Pointers` (Conceptual Architecture) | `Evidence` objects, `EvidenceIndexGenerator` | Both track source; EPOS has formal Reference architecture, AICB has lightweight evidence. |
| Cross-project mapping intent | `Portfolio Hierarchy` (Constitution Principle 12) | `CrossProjectMapGenerator`, `CompanyIndexGenerator` | Both see value in portfolio-wide awareness; EPOS is governance, AICB is tech-based. |
| Context loading for AI | `Charter Section 6.1 Phase 2 Relevance Criteria` | `ContextGenerator`, `EMBED_PRIORITY`, knowledge fallback | Both address context loading; EPOS governs, AICB executes. |
| Ad-hoc integration files | `ai_context_config.yaml`, `automation/build-ai-context` in EPOS root | — | These files implement a one-off integration without Charter approval. They duplicate the AICB config mechanism and should be governed. |

---

## 2. Reusable Modules

### 2.1 Reusable from AI Context Builder

| Module | What it does | Reuse in EPOS | Estimated Hours Saved |
|--------|--------------|---------------|----------------------|
| `FileSystemReader` | Project discovery, file walking, ignore rules, binary detection | Populate EPOS Registry with repository/project metadata; collect files for session context | 40–60 |
| `DocumentationDetector` | Classifies README, CHANGELOG, architecture docs, API specs, knowledge docs | Ingest documentation into EPOS Knowledge Base / Registry | 30–50 |
| `KnowledgeExtractor` | Extracts mission, vision, architecture, decisions, glossary, risks, priorities | Propose EPOS Knowledge Base and Decision Log entries | 80–120 |
| `DecisionHistoryGenerator` | Formats decision records from extracted ADRs | Render EPOS Decision Log views and AI session context | 20–30 |
| `DomainModelGenerator` | Extracts and groups concepts/terms/entities | Bootstrap EPOS Glossary / Knowledge Base entries | 25–40 |
| `EvidenceIndexGenerator` | Source tracking for every extracted statement | Basis for EPOS `Reference`/`Evidence` records and provenance | 20–30 |
| `CrossProjectMapGenerator` | Shared tech, dependencies, and architecture patterns across projects | Portfolio-level Registry relationship discovery | 30–50 |
| `CompanyIndexGenerator` | Workspace-level index and maturity scoring | EPOS portfolio dashboard / weekly review inputs | 30–50 |
| `ContextGenerator` | Assembles `AI_CONTEXT.md` | EPOS AI session context bundle generation | 40–60 |
| `ImportantFilesGenerator` | Embeds key files in context | EPOS session context file embedding | 15–25 |
| `GitReader` | Reads git metadata | EPOS Registry provenance / Session Record metadata | 15–25 |
| `DependencyParser` | Parses dependency manifests | EPOS Registry entity dependency metadata | 20–30 |
| `LanguageDetector` / `FrameworkDetector` / `PackageManagerDetector` | Tech stack detection | EPOS Registry entity tech metadata | 30–50 |
| `Orchestrator` + `ProjectScanner` | Parallel scan, resume, state management | EPOS workspace scanning / periodic re-indexing | 40–60 |
| `Archiver` | ZIP output | EPOS session artifact archiving | 5–10 |
| `CLI` (`prepare-ai-context`) | User-facing command | EPOS context-generation command | 25–35 |
| `Settings` + `config_schema.json` | YAML config loading, migration, validation | EPOS tool configuration layer | 15–25 |

### 2.2 Reusable from EPOS

| Module | What it does | Reuse in AI Context Builder | Estimated Hours Saved |
|--------|--------------|----------------------------|----------------------|
| `EPOS_CONSTITUTION_v1.2.md` | Authority, AI limits, immutability | Define AICB's operating constraints (e.g. do not modify, flag conflicts) | 20–30 |
| `EPOS_GOVERNANCE_CHARTER_v1.1.md` | Procedures, ID schemes, decision tiers, relevance criteria | Improve AICB context-loading protocol and output formatting | 30–50 |
| `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | Record, Identity, Reference, Pointer, Structural Model | Align AICB `Evidence`/`KnowledgeDocument` with EPOS identity/referencing | 40–60 |
| `governance/GOVERNANCE_GLOSSARY.md` | Canonical definitions | Improve AICB document classification and knowledge extraction | 15–25 |
| `governance/GOVERNANCE_DECISION_MATRIX.md` | Authority matrix | Future AICB plugin for "who may confirm this extracted decision" | 10–20 |
| `EPOS_MASTER_EXECUTION_PLAN_v1.0.md` | Project execution and work packages | Plan AICB integration work as a governed EPOS work package | 10–20 |

---

## 3. Reusable Documents

| Document | Source | Reuse Target | Estimated Hours Saved |
|----------|--------|--------------|----------------------|
| `EPOS_CONSTITUTION_v1.2.md` | EPOS | AICB operating constraints, session prompt guardrails | 20–30 |
| `EPOS_GOVERNANCE_CHARTER_v1.1.md` | EPOS | AICB context-relevance protocol, ID format, decision templates | 30–50 |
| `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | EPOS | AICB knowledge/identity model alignment | 40–60 |
| `governance/GOVERNANCE_GLOSSARY.md` | EPOS | AICB knowledge document classification | 10–20 |
| `README.md`, `ARCHITECTURE.md`, `ROADMAP.md`, `DECISION_LOG.md`, `GLOSSARY.md` | Projects | AICB already extracts and summarizes these | 0 (already exists) |
| `AI_CONTEXT.md` output | AICB | EPOS session context bundle | 40–60 |
| `KNOWLEDGE_SUMMARY.md`, `DECISION_HISTORY.md`, `DOMAIN_MODEL.md`, `EVIDENCE_INDEX.md` | AICB | EPOS draft record generation | 80–120 |

---

## 4. Reusable Engines / Architecture

| Engine / Architecture | Source | Reuse Target | Estimated Hours Saved |
|-----------------------|--------|--------------|----------------------|
| Knowledge extraction engine | AICB | Feed EPOS Knowledge Base and Decision Log | 100–150 |
| Context generation engine | AICB | EPOS AI session context bundles | 60–90 |
| Project scanning / discovery engine | AICB | EPOS Registry population | 50–80 |
| Tech stack detection engine | AICB | EPOS Registry entity metadata | 40–60 |
| Git metadata reader | AICB | EPOS Registry provenance | 15–25 |
| Identity / Reference / Pointer architecture | EPOS | Harden AICB evidence and cross-project references | 60–90 |
| Authority tier / decision matrix | EPOS | Route AICB-extracted decisions to correct human confirmers | 40–60 |

---

## 5. Reusable Concepts

| Concept | EPOS | AI Context Builder | Reuse Path |
|---------|------|--------------------|------------|
| Record | `Record` (abstract, canonical) | `KnowledgeDocument`, `DecisionRecord`, `Evidence` | Map AICB extracted records to EPOS `Record` with permanent IDs. |
| Knowledge | `Knowledge Entry` | `KnowledgeContext` | Promote AICB-extracted knowledge to EPOS `Knowledge Entry` with human confirmation. |
| Decision | `Decision` | `DecisionRecord` | Promote AICB-extracted decisions to EPOS `Decision` with required authority. |
| Identity | `Identity` / `Identifier` | File paths | Adopt EPOS identifier scheme for extracted records in EPOS context. |
| Reference | `Reference` | `Evidence` | Convert AICB evidence into EPOS `Reference` between records. |
| Pointer | `Pointer` | File paths | Use AICB file paths as EPOS `Pointer` to external/full info. |
| Confidence | Confidence classification (Charter 5) | `ConfidenceLevel` | Align AICB `High/Medium/Low/Unknown` with EPOS confidence levels. |
| Session | `Session` / `Session Record` | CLI scan run | Each AICB run could be wrapped as an EPOS Session with a Session Record. |
| Trust Domain | `Trust Domain` | — | AICB output must respect EPOS trust domain visibility. |
| Registry | `Registry Entity` | Discovered projects | Use AICB discovery to create/update EPOS `Repository` and `Project` registry entries. |

---

## 6. Estimated Engineering Hours Saved

### 6.1 If EPOS builds from scratch

| Capability | Hours | Justification |
|------------|-------|---------------|
| Project discovery + file walking | 50 | `FileSystemReader` is complete and tested. |
| Documentation classification | 40 | `DocumentationDetector` already classifies 17+ categories. |
| Knowledge extraction | 120 | `KnowledgeExtractor` is a full algorithmic pipeline. |
| Decision extraction / ADR parsing | 40 | `DecisionHistoryGenerator` and `_parse_adr` already exist. |
| Domain concept / glossary extraction | 40 | `DomainModelGenerator` and glossary regex already exist. |
| Evidence / source tracking | 30 | `EvidenceIndexGenerator` already exists. |
| Cross-project / portfolio mapping | 50 | `CrossProjectMapGenerator` and `CompanyIndexGenerator` already exist. |
| Context generation | 60 | `ContextGenerator` and `ImportantFilesGenerator` already exist. |
| Tech stack detection | 40 | `LanguageDetector`, `FrameworkDetector`, `PackageManagerDetector` exist. |
| Dependency parsing | 30 | `DependencyParser` covers 10+ manifest formats. |
| Git metadata reading | 20 | `GitReader` is complete. |
| CLI / configuration / resume | 60 | `cli.py`, `Settings`, `Archiver`, `Orchestrator` exist. |
| **Subtotal** | **620** | |

### 6.2 If AI Context Builder hardens to EPOS standards

| Capability | Hours | Justification |
|------------|-------|---------------|
| Identity / Reference / Pointer alignment | 80 | Add EPOS-style IDs and references to extracted records. |
| Authority tier routing for extracted decisions | 40 | Route proposed decisions to correct confirmers. |
| Immutability / versioning of generated records | 60 | Append-only output, no overwrites without supersession. |
| Human confirmation workflow | 80 | Propose → Confirm → Ratify pipeline for extracted records. |
| Trust domain / visibility controls | 40 | Respect EPOS instance trust domains. |
| **Subtotal** | **300** | |

### 6.3 Net Estimate

| Scenario | Hours |
|----------|-------|
| Reuse AICB modules in EPOS | ~620 engineering hours saved |
| Harden AICB to EPOS governance | ~300 engineering hours needed |
| **Net savings if AICB is integrated into EPOS** | **~320 engineering hours** |

These are rough order-of-magnitude estimates. Actual savings depend on implementation scope, test coverage, and integration complexity.

---

## 7. Conclusion

The AI Context Builder contains a significant amount of reusable machinery for EPOS, especially in the areas of project discovery, documentation classification, knowledge extraction, decision extraction, context generation, and portfolio mapping. EPOS, in turn, provides the governance, identity, and authority concepts that AI Context Builder lacks.

The most efficient path is:

1. Reuse AI Context Builder's scanning, extraction, and generation engines as-is.
2. Harden the boundary where AICB outputs enter EPOS by adding EPOS identity, references, authority routing, and human confirmation.
3. Avoid duplicating the ad-hoc `ai_context_config.yaml` / `automation/build-ai-context` integration; replace it with a governed EPOS work package that uses AICB as a service.

---

*End of Reuse Report.*
