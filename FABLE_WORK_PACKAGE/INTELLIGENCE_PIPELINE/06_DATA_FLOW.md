# Eunoia Intelligence Pipeline v1 — Data Flow

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Data flow through the Intelligence Pipeline from raw repositories to EPOS proposals and context bundles.

---

## 1. Normal Scan Flow

```text
User: eunoia scan /path/to/projects

  eunoia CLI
    ↓ load eunoia-config (workspace → project → CLI)
    ↓ allocate SES-... session ID
    ↓ create Session Record in sessions/
    Context Service
      ↓
    Scan Service
      ├─ FileSystemReader discovers projects
      ├─ GitReader reads git metadata
      ├─ LanguageDetector / FrameworkDetector / PackageManagerDetector
      ├─ DependencyParser parses manifest files
      └─ DocumentationDetector classifies knowledge docs
      ↓
    Extraction Service
      ├─ KnowledgeExtractor (mission, vision, business, architecture, risks, priorities)
      ├─ MissionVisionExtractor (multi-source, confidence)
      ├─ DecisionExtractor (MADR, Nygard, lightweight ADR)
      ├─ EntityExtractor (typed entities)
      ├─ RelationshipExtractor (depends-on, composes, uses, owns, references)
      ├─ DomainExtractor (glossary, concepts)
      ├─ Deduplicator (canonical object generation)
      ├─ GovernanceFilter (authority tier, PROPOSED status)
      └─ TrustFilter (trust-domain visibility)
      ↓
    Export Service
      ├─ generated/ai-ready/<project>/AI_CONTEXT.md
      ├─ generated/ai-ready/<project>/PROJECT_SUMMARY.md
      ├─ generated/ai-ready/<project>/DECISION_HISTORY.md
      ├─ generated/ai-ready/<project>/DOMAIN_MODEL.md
      ├─ generated/ai-ready/<project>/EVIDENCE_INDEX.md
      ├─ generated/ai-ready/<project>/CROSS_PROJECT_MAP.md
      ├─ generated/ai-ready/<project>/MANIFEST.json
      ├─ generated/ai-ready/<project>/VALIDATION_REPORT.md
      ├─ generated/ai-ready/COMPANY_INDEX.md
      └─ contexts/CTX-... (optional)
      ↓
    Ingestion Bridges
      ├─ knowledge-bridge → proposals/KB-...
      ├─ decision-bridge → proposals/DL-...
      ├─ concept-bridge → proposals/KB-...
      ├─ evidence-bridge → references/ and pointers/
      ├─ manifest-bridge → proposals/REG-...
      └─ portfolio-bridge → registry/REL-...
      ↓
    Validation Gate
      ├─ ID validity
      ├─ Reference integrity
      ├─ Trust domain match
      ├─ Authority tier present
      └─ Evidence present
      ↓
    Core (EPOS) proposal queue
      └─ status: PROPOSED
    Event Log
      └─ EVT-... for each significant action
    Session Record
      └─ updated with completed_at, artifacts, result
```

---

## 2. Human Confirmation Flow

```text
AICB proposes KB-2026-07-16-001

  Core stores as PROPOSED in proposals/KB-2026-07-16-001.md
    ↓
  Notification Service alerts authority (Repository Principal / Executive Principal)
    ↓
  Human reviews source and proposal
    ↓
  Human: eunoia confirm --id KB-2026-07-16-001 --authority RP
    ↓
  Core appends record to knowledge/KB-2026-07-16-001.md as RATIFIED
    ↓
  Event Service logs EVT-... confirmation
    ↓
  Reference Service resolves all references in the new record
```

---

## 3. Session Context Flow

```text
User: eunoia context --session SES-2026-07-16-001

  eunoia CLI
    ↓
  Context Service
    ├─ Load Session Record SES-2026-07-16-001
    ├─ Load trust domain and task from session
    ├─ Query Core for relevant KB, DL, REG, REL records
    ├─ Filter by trust domain
    ├─ Score relevance to task
    ├─ Build bounded EunoiaContextBundle
    ├─ Include governance guardrails
    ↓
  contexts/CTX-2026-07-16-001.json
  contexts/CTX-2026-07-16-001.md
    ↓
  AI / Agent consumes bundle
    ↓
  Agent proposes outputs back to Core as PROPOSED
    ↓
  Human confirms → RATIFIED
```

---

## 4. Data Types at Each Stage

| Stage | Input | Output | Record Format |
|-------|-------|--------|---------------|
| Scan | File system, Git, manifests | `Project` aggregate with `FileInfo`, `GitInfo`, `TechStack`, `DependencySet`, `Documentation` | `eunoia-domain` dataclasses |
| Extraction | `Project` + `KnowledgeDocument` | `KnowledgeContext`, `DecisionRecord`, `DomainConcept`, `Evidence`, `Reference`/`Pointer` | `eunoia-domain` dataclasses |
| Deduplication | Raw extracted entities/decisions | Canonical objects with `canonical_id` and `duplicate-of` references | `eunoia-domain` dataclasses |
| Governance filter | Extracted records | Records with `proposed_authority_tier`, `proposed_by`, `proposed_at`, `status: PROPOSED` | `Proposal` objects |
| Export | `Project` + `KnowledgeContext` + `Proposal` | `generated/ai-ready/` Markdown/JSON files, `EunoiaContextBundle` | Markdown + JSON |
| Validation | `generated/ai-ready/` artifacts + `Proposal` | `ValidationResult` (OK/ERROR) and `VALIDATION_REPORT.md` | Markdown + events |
| Bridges | `generated/ai-ready/` Markdown/JSON | `proposals/KB-...`, `proposals/DL-...`, `proposals/REG-...`, `references/...`, `pointers/...` | Markdown + frontmatter |
| Core | `Proposal` | `RATIFIED` records in `knowledge/`, `decisions/`, `registry/`, `relationships/` | Markdown + frontmatter |

---

## 5. Reference and Pointer Flow

```text
Extracted statement
  ↓
Evidence(statement, source_path, confidence, category)
  ↓
evidence-bridge
  ├─ If source is a canonical record → Reference(target_id, source_id, evidence_id)
  └─ If source is a file/URL/commit → Pointer(path, line_range, commit, url)
  ↓
Reference Service validates Reference and Pointer
  ├─ Reference target must exist in Core or proposals
  └─ Pointer target must resolve to existing file or URL
  ↓
Validation Gate checks reference integrity before publish
  ↓
Core stores Reference/Pointer with the ratified record
```

---

## 6. Trust Domain Flow

```text
Repository or file has trust_domain: "internal"
  ↓
TrustFilter in Extraction Service
  ├─ If session trust_domain is "public" → exclude file/record
  └─ If session trust_domain is "internal" → include
  ↓
Trust Domain Service in Context Service
  ├─ Filter bundle records by session trust_domain
  └─ Reject query if record is outside scope
  ↓
Proposal includes trust_domain field
  ↓
Validation Gate ensures trust_domain is valid and declared
```

---

## 7. Immutability and Supersession Flow

```text
Existing generated/ai-ready/<project>/AI_CONTEXT.md v1
  ↓
eunoia scan runs again
  ↓
Export Service detects existing file
  ├─ Creates AI_CONTEXT.md v2
  ├─ v2 frontmatter: supersedes: v1
  ├─ v1 metadata updated: superseded_by: v2
  └─ Old v1 content preserved
  ↓
Validation Gate confirms both versions exist and backlinks are valid
  ↓
Core stores supersession record if proposal is ratified
```

---

## 8. Event Log Flow

Every significant action emits an event:

| Event | Source | Payload | Storage |
|-------|--------|---------|---------|
| `scan.started` | `scan-service` | session_id, scan_root, config | `events/EVT-...` |
| `scan.project.completed` | `scan-service` | project_id, duration, errors | `events/EVT-...` |
| `extraction.completed` | `extraction-service` | session_id, knowledge, decisions, entities | `events/EVT-...` |
| `proposal.created` | `bridge` | proposal_id, type, authority | `events/EVT-...` |
| `validation.passed` | `validation-service` | artifact_path, validation_id | `events/EVT-...` |
| `validation.failed` | `validation-service` | artifact_path, errors | `events/EVT-...` |
| `record.ratified` | `core` | record_id, authority, session_id | `events/EVT-...` |
| `record.rejected` | `core` | proposal_id, reason | `events/EVT-...` |
| `context.bundle.generated` | `context-service` | session_id, context_id | `events/EVT-...` |

---

## 9. Error and Failure Flow

| Failure | Source | Handling | Output |
|---------|--------|----------|--------|
| Project cannot be read | `FileSystemReader` | Log error, continue scan | `EVT-...` error, `Project.errors` |
| Git metadata unavailable | `GitReader` | Return `GitInfo(is_git_repo=False)` | `LOW` confidence provenance |
| ADR parse fails | `DecisionExtractor` | Log and fallback to bullet extraction | `DecisionRecord` with `LOW` confidence |
| Broken reference | `ReferenceService` | Emit `EVT-...` and block validation | `VALIDATION_REPORT.md` error |
| Trust domain violation | `TrustFilter` | Exclude file/record | `EVT-...` warning |
| Validation failure | `ValidationGate` | Block publication | `ERROR` event and report |
| Confirmation authority mismatch | `eunoia-core` | Reject confirmation | `REJECTED` with reason |

---

*End of 06_DATA_FLOW.md*
