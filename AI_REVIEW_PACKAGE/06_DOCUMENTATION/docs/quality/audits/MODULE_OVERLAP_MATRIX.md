# Module Overlap Matrix — EPOS vs AI Context Builder

**Date:** 2026-07-16  
**Purpose:** Compare EPOS capabilities against AI Context Builder capabilities, estimate overlap, and give a recommendation for each capability.

---

## Legend

| Recommendation | Meaning |
|---------------|---------|
| **Reuse** | Use the existing AI Context Builder capability as-is. |
| **Improve** | Use the existing capability, but extend or harden it to meet EPOS governance requirements. |
| **Merge** | Combine the best of both; the capability is split between the two projects and should be integrated into a single feature. |
| **Replace** | The AI Context Builder capability should be replaced by EPOS (or vice versa). |
| **Keep Separate** | The two projects serve different scopes; do not merge. |

---

## Matrix

| Capability | EPOS | AI Context Builder | Overlap | Recommendation | Notes |
|------------|------|--------------------|---------|----------------|-------|
| Governance / Authority Hierarchy | Full (Constitution, Charter, Decision Matrix) | None | 0% | **Keep Separate** | EPOS owns authority; AICB is a tool, not a principal. |
| Constitution / Charter Management | Full (v1.2, v1.1, amendments, changelogs) | None | 0% | **Keep Separate** | AICB may extract governance docs but does not amend them. |
| Decision Log (immutable, append-only, IDs) | Conceptual + Charter requirements | Extracts `DECISION_HISTORY.md` from docs | 40% | **Merge / Improve** | AICB can be a feeder for proposed decisions; EPOS Decision Log provides the canonical, ratified record. |
| Knowledge Base | Conceptual + Charter requirements | Extracts `KNOWLEDGE_SUMMARY.md`, `DOMAIN_MODEL.md` | 55% | **Merge / Improve** | AICB extracts knowledge; EPOS Knowledge Base should be the canonical, versioned store. |
| Session Records | Required by Constitution/Charter | No session record concept | 10% | **Keep Separate / Improve** | AICB outputs are consumed by EPOS sessions; AICB is not an EPOS session record. |
| Weekly Review | Charter-required process | None | 0% | **Keep Separate** | EPOS human-only governance process. |
| Registry of Entities | Seven entity types (Charter 4.1) | Project-level discovery | 20% | **Keep Separate** | EPOS Registry is canonical entity ownership; AICB discovers project folders. |
| Identity / Reference / Pointer Architecture | Defined in Conceptual Architecture | None | 0% | **Keep Separate** | EPOS identity model is canonical; AICB has no persistent IDs. |
| Conceptual Architecture | `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` | None | 0% | **Keep Separate** | EPOS architecture layer; AICB is an implementation tool. |
| Human Confirmation / Accountability | Constitutional requirement | None | 0% | **Keep Separate** | AICB is automated; EPOS requires human ratification. |
| AI Authority Limits | Constitution Article VIII | No authority model | 0% | **Keep Separate** | EPOS limits govern AICB usage. |
| AI Session Protocol | `EPOS_ARCHITECTURE_REVIEW_V2.md` | None | 5% | **Keep Separate** | AICB can supply context bundles; EPOS governs session protocol. |
| Context Loading / Relevance | Charter Relevance Criteria + V2 review | `EMBED_PRIORITY` + knowledge fallback | 30% | **Improve / Merge** | AICB context selection is heuristic; should adopt EPOS relevance criteria and reference-aware loading. |
| Documentation Scanning / Classification | None | `DocumentationDetector` + `DocumentCategory` | 0% | **Reuse** | AICB can feed EPOS documentation ingestion. |
| Project Discovery | None | `FileSystemReader.discover_projects` | 0% | **Reuse** | AICB can discover EPOS-managed repositories as Registry inputs. |
| Language / Framework / Package Detection | None | `LanguageDetector`, `FrameworkDetector`, `PackageManagerDetector` | 0% | **Reuse** | AICB can enrich Registry Entity metadata. |
| Dependency Parsing | None | `DependencyParser` | 0% | **Reuse** | AICB can populate dependency metadata for Registry entries. |
| Git Metadata Extraction | Git is foundation; metadata not a feature | `GitReader` | 25% | **Reuse / Improve** | AICB can record git provenance in Session Records or Knowledge sources. |
| File Tree Generation | None | `FileTreeGenerator` | 0% | **Reuse** | AICB output can be embedded in EPOS session artifacts. |
| AI Context Generation (`AI_CONTEXT.md`) | None | `ContextGenerator` | 0% | **Reuse / Improve** | AICB is the engine; EPOS should configure it and consume output as session context. |
| Project Summary | None | `SummaryGenerator` | 0% | **Reuse** | AICB can generate EPOS-friendly project summaries. |
| Important Files Embedding | None | `ImportantFilesGenerator` | 0% | **Reuse** | AICB can embed key files for EPOS session context. |
| Knowledge Extraction | Conceptual concept | `KnowledgeExtractor` + `KnowledgeContext` | 50% | **Merge / Improve** | AICB extracts knowledge; EPOS should govern and store the extracted records. |
| Decision Extraction | Decision Log concept | `DecisionHistoryGenerator` | 45% | **Merge / Improve** | AICB finds decisions; EPOS must confirm/assign IDs and record them. |
| Domain Concept / Glossary Extraction | Glossary concept | `DomainModelGenerator` + `Glossary` extraction | 60% | **Merge / Improve** | AICB can populate EPOS Knowledge Base entries and glossary terms. |
| Evidence / Source Tracking | References in Conceptual Architecture | `EvidenceIndexGenerator` | 50% | **Merge / Improve** | AICB evidence tracking is close to EPOS Reference concept; should align with EPOS Reference/Pointer architecture. |
| Cross-Project Mapping | Portfolio hierarchy concept | `CrossProjectMapGenerator`, `CompanyIndexGenerator` | 35% | **Merge / Improve** | AICB maps shared tech; EPOS should map shared ownership, dependencies, and governance relationships. |
| Risk / Priority Extraction | Knowledge Base concept | `KnowledgeExtractor` extracts risks/priorities | 50% | **Merge / Improve** | AICB can surface risks/priorities for EPOS review. |
| Portfolio Maturity Scoring | Governance Health Score (Charter) | Maturity scores in `CompanyIndexGenerator` | 40% | **Merge / Improve** | AICB can compute input metrics; EPOS defines the governance health formula. |
| ZIP / Archiving | None | `Archiver` | 0% | **Reuse** | AICB can archive EPOS session artifacts. |
| Resume / Parallel Scan | None | `Orchestrator` + `ThreadPoolExecutor` + `ScanState` | 0% | **Reuse** | AICB can scan EPOS workspaces efficiently. |
| CLI | `prepare-ai-context` only | `Click` + `Rich` CLI | 5% | **Reuse / Keep Separate** | AICB CLI is for its own use; EPOS may use it as a subprocess. |
| Configuration Management | `ai_context_config.yaml` (ad-hoc) | `Settings` + JSON schema | 30% | **Improve / Reuse** | AICB config system is reusable; EPOS should have governed config. |
| Versioning / Immutability | Constitutional principles | No immutability | 0% | **Keep Separate** | EPOS immutability must be enforced by EPOS, not by AICB. |
| Repository / Folder Structure | WP-10 Repository Architecture planned | `FileSystemReader` discovers structure | 15% | **Keep Separate** | AICB reads structure; EPOS defines the canonical repository structure. |
| Output Formats | Markdown governance documents | 13+ Markdown/JSON output files | 20% | **Improve / Reuse** | AICB output formats can be adapted to EPOS record templates. |

---

## Summary

| Category | Count |
|----------|-------|
| Reuse | 12 |
| Improve / Merge | 14 |
| Keep Separate | 8 |
| Replace | 0 |

**Interpretation:** The two projects are highly complementary. AI Context Builder is a **read-only context and knowledge extraction engine** that overlaps most strongly with EPOS's **Knowledge Base, Decision Log, Registry metadata, and context-loading** layers. It should not replace EPOS governance. The recommended pattern is:

- **EPOS remains the canonical governance layer** (authority, identity, immutability, human confirmation, weekly review, registry, decision log).
- **AI Context Builder is reused as an ingestion and context-generation tool** that feeds EPOS and prepares AI session context.
- **Overlap areas need a thin integration layer** that maps AICB outputs (decisions, knowledge, concepts, evidence) into EPOS canonical records, rather than duplicating them.

---

*End of Module Overlap Matrix.*
