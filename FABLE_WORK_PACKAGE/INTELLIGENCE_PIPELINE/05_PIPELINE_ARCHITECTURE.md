# Eunoia Intelligence Pipeline v1 — Pipeline Architecture

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Static architecture of the Intelligence Extraction Pipeline. No redesign of EPOS, Governance, or Company Brain.

---

## 1. Design Principles

1. **Reuse AICB.** The existing `ProjectScanner`, `KnowledgeExtractor`, and generators are reused, not rewritten.
2. **Governed boundary.** The pipeline extracts and proposes; EPOS Core confirms and ratifies.
3. **Identity first.** Every extracted candidate receives an ID before it is written.
4. **Reference everything.** Source files, commits, and line ranges are `Pointer` objects; canonical links are `Reference` objects.
5. **Confidence is explicit.** Every statement carries `ConfidenceLevel` and `Evidence`.
6. **Validate before publish.** No `ai-ready` artifact is written until it passes the validation gate.
7. **Append-only.** Existing outputs are superseded, never overwritten.

---

## 2. Architecture Overview

```text
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Eunoia CLI / API                                │
│   eunoia init │ eunoia scan │ eunoia propose │ eunoia confirm │ eunoia context│
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           Context Service                                    │
│  Session loading ── Relevance scoring ── Bundle orchestration                │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                    ┌──────────────────┼──────────────────┐
                    ▼                  ▼                  ▼
┌──────────────────────┐  ┌──────────────────────┐  ┌──────────────────────┐
│   Scan Service       │  │  Extraction Service  │  │   Export Service     │
│  FileSystemReader    │  │  KnowledgeExtractor  │  │  ai-ready generators │
│  GitReader           │  │  Decision extractor  │  │  EunoiaContextBundle │
│  Detectors / Parser  │  │  Entity/Relationship │  │  Claude export       │
└──────────────────────┘  └──────────────────────┘  └──────────────────────┘
                    │                  │                  │
                    └──────────────────┼──────────────────┘
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Ingestion Bridges (PROPOSED)                         │
│  knowledge-bridge │ decision-bridge │ concept-bridge │ evidence-bridge      │
│  manifest-bridge  │ portfolio-bridge                                    │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Eunoia Core (EPOS)                              │
│  Registry Service │ Decision Log Service │ Knowledge Base Service           │
│  Session Record Service │ Identifier Service │ Reference Service            │
│  Trust Domain Service │ Notification Service │ Validation Gate              │
└─────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           Human Confirmation Layer                           │
│  Propose → Review → Confirm / Reject → Ratify / Supersede                    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Layer Responsibilities

### 3.1 CLI / API Layer

| Component | Responsibility | Implementation |
|-----------|----------------|----------------|
| `eunoia init` | Create workspace directory structure | `cli/eunoia/commands/init.py` |
| `eunoia scan <path>` | Trigger scan and generate outputs | `cli/eunoia/commands/scan.py` |
| `eunoia propose` | Stage AICB outputs as Core proposals | `cli/eunoia/commands/propose.py` |
| `eunoia confirm --id <ID>` | Ratify a proposal at correct authority tier | `cli/eunoia/commands/confirm.py` |
| `eunoia context --session <ID>` | Build task-scoped context bundle | `cli/eunoia/commands/context.py` |
| `eunoia review` | Generate weekly review summary | `cli/eunoia/commands/review.py` |

### 3.2 Context Service

| Component | Responsibility | Implementation |
|-----------|----------------|----------------|
| `SessionLoader` | Load session metadata and trust domain | `services/context-service/src/context_service/session.py` |
| `RelevanceScorer` | Rank records by task, trust domain, references | `services/context-service/src/context_service/relevance.py` |
| `BundleBuilder` | Assemble `EunoiaContextBundle` | `services/context-service/src/context_service/bundle.py` |
| `BundleWriter` | Write JSON/Markdown bundle to `contexts/` | `services/context-service/src/context_service/writer.py` |

### 3.3 Scan Service

| Component | Responsibility | Implementation |
|-----------|----------------|----------------|
| `FileSystemReader` | Discover projects, walk files, apply ignore rules | `libs/eunoia-scanner/src/eunoia_scanner/file_system_reader.py` |
| `GitReader` | Read branch, remote, commit, contributors | `libs/eunoia-git/src/eunoia_git/reader.py` |
| `LanguageDetector` | Detect primary language from extensions | `libs/eunoia-scanner/src/eunoia_scanner/detectors/language_detector.py` |
| `FrameworkDetector` | Detect frameworks from config and dependencies | `libs/eunoia-scanner/src/eunoia_scanner/detectors/framework_detector.py` |
| `PackageManagerDetector` | Detect package manager files | `libs/eunoia-scanner/src/eunoia_scanner/detectors/package_manager_detector.py` |
| `DependencyParser` | Parse `package.json`, `pyproject.toml`, etc. | `libs/eunoia-scanner/src/eunoia_scanner/parsers/dependency_parser.py` |
| `DocumentationDetector` | Classify README, ADR, glossary, architecture docs | `libs/eunoia-scanner/src/eunoia_scanner/detectors/documentation_detector.py` |

### 3.4 Extraction Service

| Component | Responsibility | Implementation |
|-----------|----------------|----------------|
| `KnowledgeExtractor` | Extract mission, vision, business, architecture, risks, priorities | `libs/eunoia-extractor/src/eunoia_extractor/knowledge_extractor.py` |
| `MissionVisionExtractor` | Multi-source mission/vision extraction | `libs/eunoia-extractor/src/eunoia_extractor/mission_vision_extractor.py` |
| `DecisionExtractor` | Parse ADR and decision log formats | `libs/eunoia-extractor/src/eunoia_extractor/decision_extractor.py` |
| `EntityExtractor` | Typed entity extraction and canonicalization | `libs/eunoia-extractor/src/eunoia_extractor/entity_extractor.py` |
| `RelationshipExtractor` | Infer relationships between entities | `libs/eunoia-extractor/src/eunoia_extractor/relationship_extractor.py` |
| `DomainExtractor` | Extract glossary/domain concepts | `libs/eunoia-extractor/src/eunoia_extractor/domain_extractor.py` |
| `Deduplicator` | Detect duplicate entities and generate canonical objects | `libs/eunoia-extractor/src/eunoia_extractor/deduplicator.py` |
| `GovernanceFilter` | Tag authority tier and `PROPOSED` status | `libs/eunoia-extractor/src/eunoia_extractor/governance_filter.py` |
| `TrustFilter` | Filter content by trust domain | `libs/eunoia-extractor/src/eunoia_extractor/trust_filter.py` |

### 3.5 Export Service

| Component | Responsibility | Implementation |
|-----------|----------------|----------------|
| `AIReadyGenerator` | Generate `AI_CONTEXT.md`, `PROJECT_SUMMARY.md`, etc. | `libs/eunoia-generator/src/eunoia_generator/ai_ready_generator.py` |
| `ContextBundleGenerator` | Generate `EunoiaContextBundle` | `libs/eunoia-generator/src/eunoia_generator/context_bundle_generator.py` |
| `ClaudeProjectReadyGenerator` | Generate `CLAUDE_PROJECT_READY` bundle | `plugins/claude-export/...` |
| `Writers` | Append-only file writing with supersession | `libs/eunoia-generator/src/eunoia_generator/writers.py` |

### 3.6 Ingestion Bridges

| Bridge | Source AICB Output | Destination | Proposed Record |
|--------|-------------------|-------------|-----------------|
| `knowledge-bridge` | `KNOWLEDGE_SUMMARY.md` | `proposals/KB-...` | `Knowledge Entry` |
| `decision-bridge` | `DECISION_HISTORY.md` | `proposals/DL-...` | `Decision` |
| `concept-bridge` | `DOMAIN_MODEL.md` | `proposals/KB-...` | `Domain Concept` |
| `evidence-bridge` | `EVIDENCE_INDEX.md` | `references/`, `pointers/` | `Reference`/`Pointer` |
| `manifest-bridge` | `MANIFEST.json` | `proposals/REG-...` | `Registry Entity` |
| `portfolio-bridge` | `CROSS_PROJECT_MAP.md` | `registry/REL-...` | `Relationship` |

### 3.7 Core Services

| Service | Responsibility | Implementation |
|---------|----------------|----------------|
| `registry-service` | CRUD and lifecycle for `REG-` entities | `services/registry-service/...` |
| `decision-log-service` | Append-only `DL-` records | `services/decision-log-service/...` |
| `knowledge-base-service` | Append-only `KB-` records | `services/knowledge-base-service/...` |
| `session-record-service` | Create/close `SES-` records | `services/session-record-service/...` |
| `identifier-service` | Allocate and validate IDs | `services/identifier-service/...` |
| `reference-service` | Validate and resolve references/pointers | `services/reference-service/...` |
| `trust-domain-service` | Visibility checks | `services/trust-domain-service/...` |
| `validation-service` | Pre-publish quality gate | `services/validation-service/...` |
| `notification-service` | Notify human authorities | `services/notification-service/...` |

---

## 4. Shared Libraries

| Library | Contents | Usage |
|---------|----------|-------|
| `eunoia-domain` | `Record`, `Identity`, `Reference`, `Pointer`, `Evidence`, `ConfidenceLevel`, `TrustDomain`, `ContextBundle`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord` | All modules |
| `eunoia-identity` | ID allocation, validation, collision detection, alias resolution | Core + Context Engine |
| `eunoia-references` | `Reference`, `Pointer`, `Evidence` creation, validation, traversal | Core + Context Engine |
| `eunoia-trust` | Trust domain definitions, visibility checks | Core + Context Engine |
| `eunoia-events` | Append-only event log | Core + all services |
| `eunoia-config` | YAML/JSON schema loading, validation, migration, project overrides | Context Engine + CLI |
| `eunoia-context` | `EunoiaContextBundle` schema and loader | Context Service + Agents |

---

## 5. Key Interfaces

### 5.1 Extraction Pipeline Interface

```python
class IExtractionPipeline(ABC):
    @abstractmethod
    def run(self, project: Project, config: ExtractionConfig) -> ExtractionResult:
        """Return extraction result with knowledge, decisions, entities, relationships, evidence."""

class IExtractionResult(ABC):
    knowledge: KnowledgeContext
    proposals: list[Proposal]
    evidence: list[Evidence]
    references: list[Reference]
    pointers: list[Pointer]
```

### 5.2 Bridge Interface

```python
class IIngestionBridge(ABC):
    @abstractmethod
    def transform(self, aicb_output: Path) -> list[Proposal]:
        """Return proposed records with status PROPOSED."""

    @abstractmethod
    def validate(self, proposals: list[Proposal]) -> ValidationResult:
        """Return validation errors before write."""
```

### 5.3 Validation Gate Interface

```python
class IValidationGate(ABC):
    @abstractmethod
    def validate(self, artifact: Artifact) -> ValidationResult:
        """Return OK or ERROR with severity and reason."""
```

---

## 6. Deployment View

The pipeline runs in two modes:

1. **Local CLI mode** (`eunoia scan`, `eunoia context`) — no server; services are in-process Python classes.
2. **Service mode** (future) — `context-service` and `scan-service` expose HTTP/REST APIs for dashboards/agents.

Phase 1 requires only **local CLI mode**. Service mode uses the same classes, so the architecture is ready for both.

---

## 7. Constraints

- No AICB output is canonical until a human principal confirms it.
- No record is deleted; only superseded.
- No engine module depends on a product module.
- No product depends on a Context Engine implementation detail directly; only on `eunoia-context` and `eunoia-domain`.
- Trust domain checks occur at the service layer and in the extraction pipeline.

---

*End of 05_PIPELINE_ARCHITECTURE.md*
