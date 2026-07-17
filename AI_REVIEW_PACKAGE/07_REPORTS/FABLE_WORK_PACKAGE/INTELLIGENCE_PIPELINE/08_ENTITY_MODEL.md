# Eunoia Intelligence Pipeline v1 — Entity Model

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Entity model for the Intelligence Pipeline: extracted entities, registry entries, canonical objects, and their attributes, types, identity, and canonicalization rules.

---

## 1. Entity Kinds

The pipeline extracts and canonicalizes the following kinds of entities.

| Kind | Definition | Example | Output ID Prefix |
|------|------------|---------|------------------|
| `entity` | Domain or technical object described in specifications | `Customer`, `Order`, `User` | `KB-` or `REG-` |
| `product` | Product, application, or service offered by the company | `Eunoia`, `EPOS`, `AI Context Builder` | `REG-PRODUCT-` |
| `service` | Runtime service or microservice | `OrderService`, `PaymentService` | `REG-PRODUCT-` or `KB-` |
| `role` | Governance or organizational role | `Repository Principal`, `AI Agent` | `KB-` or `REG-PRINCIPAL-` |
| `concept` | Business or technical concept | `Trust Domain`, `Context Bundle` | `KB-` |
| `term` | Glossary term | `Bounded Context`, `Canon` | `KB-` |
| `repository` | Git repository / codebase | `ai-context-builder`, `00-Eunoia-Portfolio-OS` | `REG-REPO-` |
| `project` | Scoped work within a repository or portfolio | `Eunoia Platform Phase 1` | `REG-PROJECT-` |
| `decision` | Architectural or business decision | `Use PostgreSQL for persistence` | `DL-` |
| `relationship` | Link between two entities | `OrderService depends on PaymentService` | `REL-` |

---

## 2. Core Entity: `ExtractedEntity`

```python
@dataclass
class ExtractedEntity:
    id: Optional[Identifier]             # allocated by identifier-service
    name: str
    kind: str                            # entity|product|service|role|concept|term|repository|project|decision
    description: str
    aliases: list[str] = field(default_factory=list)
    confidence: ConfidenceLevel = ConfidenceLevel.UNKNOWN
    evidence: list[Evidence] = field(default_factory=list)
    source: list[Pointer] = field(default_factory=list)
    trust_domain: str = "public"
    proposed_authority_tier: str = "tactical"
    status: str = "PROPOSED"
    canonical_id: Optional[Identifier] = None
    duplicate_of: Optional[Identifier] = None
    replaces: Optional[Identifier] = None
    metadata: dict[str, Any] = field(default_factory=dict)
```

---

## 3. Entity Attributes by Kind

### 3.1 `repository`

| Attribute | Required | Source | Example |
|-----------|----------|--------|---------|
| `id` | Yes | `identifier-service` | `REG-REPO-AICB-001` |
| `name` | Yes | Git remote slug or folder name | `ai-context-builder` |
| `aliases` | Yes | Folder name, remote slug, previous IDs | `["ai-context-builder", "AICB"]` |
| `git_remote` | Yes | `GitReader` | `https://github.com/eunoia/ai-context-builder.git` |
| `local_path` | Yes | `FileSystemReader` | `/Users/ahmond/projects/ai-context-builder` |
| `owner` | Yes | `eunoia-config` or `GOVERNANCE_CHARTER` | `Repository Principal` |
| `lifecycle` | Yes | `eunoia-config` or inferred | `active` |
| `trust_domain` | Yes | `eunoia-config` | `public` |
| `tech_stack` | No | Detectors | `{ languages: [Python], frameworks: [FastAPI] }` |
| `dependencies` | No | `DependencyParser` | `[{ name: "pydantic", version: "^2.0" }]` |
| `documentation` | No | `DocumentationDetector` | `[README.md, ARCHITECTURE.md]` |

### 3.2 `project`

| Attribute | Required | Source | Example |
|-----------|----------|--------|---------|
| `id` | Yes | `identifier-service` | `REG-PROJECT-EPOS-001` |
| `name` | Yes | `eunoia-config` or folder name | `EPOS Governance` |
| `parent` | Yes | `registry-service` | `REG-REPO-EPOS-001` |
| `owner` | Yes | `GOVERNANCE_CHARTER` | `Executive Principal` |
| `lifecycle` | Yes | `eunoia-config` | `active` |
| `trust_domain` | Yes | `eunoia-config` | `internal` |

### 3.3 `product` / `service`

| Attribute | Required | Source | Example |
|-----------|----------|--------|---------|
| `id` | Yes | `identifier-service` | `REG-PRODUCT-EUNOIA-001` |
| `name` | Yes | `README.md` or `package.json` | `Eunoia` |
| `description` | Yes | `README.md` or `package.json` | `Company AI operating system` |
| `owner` | Yes | `GOVERNANCE_CHARTER` | `Executive Principal` |
| `repositories` | No | `manifest-bridge` | `[REG-REPO-AICB-001, REG-REPO-EPOS-001]` |
| `dependencies` | No | `DependencyParser` | list of `REG-PRODUCT-` or package names |

### 3.4 `role`

| Attribute | Required | Source | Example |
|-----------|----------|--------|---------|
| `id` | Yes | `identifier-service` | `KB-2026-07-16-001` or `REG-PRINCIPAL-...` |
| `name` | Yes | `GOVERNANCE_CHARTER` or `TEAM.md` | `Repository Principal` |
| `description` | Yes | `GOVERNANCE_CHARTER` | `Owns repository-level decisions` |
| `authority_tier` | Yes | `GOVERNANCE_CHARTER` | `tactical` |

### 3.5 `concept` / `term`

| Attribute | Required | Source | Example |
|-----------|----------|--------|---------|
| `id` | Yes | `identifier-service` | `KB-2026-07-16-042` |
| `name` | Yes | `GLOSSARY.md` | `Trust Domain` |
| `kind` | Yes | `domain_extractor` | `concept` or `term` |
| `description` | Yes | `GLOSSARY.md` | `A visibility boundary` |
| `source` | Yes | `Pointer` | `docs/glossary.md:12-18` |
| `confidence` | Yes | `confidence.py` | `High` |
| `canonical_id` | No | `deduplicator` | `KB-2026-07-16-001` |

### 3.6 `decision`

| Attribute | Required | Source | Example |
|-----------|----------|--------|---------|
| `id` | Yes | `identifier-service` | `DL-2026-07-16-0001` |
| `title` | Yes | ADR or decision log | `Use PostgreSQL for persistence` |
| `decision` | Yes | ADR | `We will use PostgreSQL` |
| `reason` | Yes | ADR `Context` | `Team has PostgreSQL expertise` |
| `tradeoffs` | No | ADR `Consequences` | `Operational overhead` |
| `alternatives` | No | ADR `Alternatives` | `MySQL`, `SQLite` |
| `status` | Yes | ADR `Status` | `accepted` |
| `confidence` | Yes | `confidence.py` | `High` |
| `proposed_authority_tier` | Yes | `GovernanceFilter` | `architectural` |

---

## 4. Canonicalization Rules

### 4.1 Name Normalization

1. Strip surrounding markdown bold (`**`)
2. Lowercase
3. Remove punctuation except internal hyphens
4. Collapse whitespace
5. Trim leading/trailing articles (`the`, `a`, `an`)

### 4.2 Alias Rules

- Git remote slug: `ai-context-builder` from `https://github.com/eunoia/ai-context-builder.git`
- Folder name: `ai-context-builder`
- Human-readable short name: `AICB` (from `eunoia-config` or `GOVERNANCE_GLOSSARY.md`)
- Historical ID: `REG-REPO-AICB-001`
- Same repo at different paths must resolve to the same canonical ID

### 4.3 Duplicate Detection

| Match Type | Behavior |
|------------|----------|
| Exact name + kind + similar description | Set `canonical_id` to existing; produce `duplicate-of` reference |
| Same name + different kind | Flag `LOW` confidence; create new `KB-` with `ambiguous: true` |
| Same repository at different path | Merge aliases; do not create new `REG-REPO-` |
| Decision with same title and same decision | Merge with `duplicate-of` |
| Decision with same title but different decision | Create new `DL-`; link with `supersedes` if date newer |

### 4.4 Canonical Object Output

`CANONICAL_OBJECTS.md` lists:

| Field | Value |
|-------|-------|
| `canonical_id` | ID of the canonical record |
| `kind` | Entity kind |
| `canonical_name` | Preferred name |
| `aliases` | List of aliases |
| `sources` | List of source pointers |
| `duplicates` | List of `duplicate-of` IDs |
| `confidence` | Highest confidence among duplicates |

---

## 5. Entity Lifecycle

```text
Extracted
   │
   ▼
Canonicalized (deduplication/alias resolution)
   │
   ▼
Proposed (ID assigned, status = PROPOSED, authority tier assigned)
   │
   ▼
Validated (reference integrity, evidence, trust domain)
   │
   ▼
Published to ai-ready / Proposals
   │
   ▼
Confirmed by human → Ratified (KB/DL/REG/...)
   │
   ▼
Superseded by a new version (history preserved)
```

---

## 6. Mapping to EPOS Core Records

| Extracted Entity Kind | EPOS Core Record | ID Prefix | Bridge |
|-----------------------|------------------|-----------|--------|
| `repository` | `RegistryEntity` (type `Repository`) | `REG-REPO-` | `manifest-bridge` / `registry-service` |
| `project` | `RegistryEntity` (type `Project`) | `REG-PROJECT-` | `manifest-bridge` / `registry-service` |
| `product` | `RegistryEntity` (type `Product`) | `REG-PRODUCT-` | `manifest-bridge` |
| `service` | `RegistryEntity` (type `Product` or `Service`) | `REG-PRODUCT-` | `manifest-bridge` |
| `role` | `RegistryEntity` (type `Principal`) or `KnowledgeEntry` | `REG-PRINCIPAL-` / `KB-` | `concept-bridge` |
| `concept` | `KnowledgeEntry` | `KB-` | `concept-bridge` |
| `term` | `KnowledgeEntry` | `KB-` | `concept-bridge` |
| `entity` | `KnowledgeEntry` | `KB-` | `concept-bridge` |
| `decision` | `Decision` | `DL-` | `decision-bridge` |
| `relationship` | `Relationship` | `REL-` | `portfolio-bridge` |

---

## 7. Validation Rules for Entities

| Rule | Error | Severity |
|------|-------|----------|
| `name` must be non-empty | `missing-name` | error |
| `kind` must be in allowed enum | `invalid-kind` | error |
| `id` must match kind prefix | `id-prefix-mismatch` | error |
| `evidence` must contain at least one source pointer | `missing-evidence` | error |
| `trust_domain` must be declared | `missing-trust-domain` | error |
| `proposed_authority_tier` must be in allowed enum | `invalid-authority-tier` | error |
| `repository` must have `git_remote` or `local_path` | `missing-repo-identity` | error |
| `decision` must have `title` and `decision` | `missing-decision-fields` | error |
| `product` must have `owner` | `missing-owner` | warning |
| Duplicate `name` + `kind` without `canonical_id` | `unresolved-duplicate` | warning |

---

## 8. Example Record

```markdown
---
id: KB-2026-07-16-042
status: PROPOSED
type: KnowledgeEntry
kind: concept
proposed_authority_tier: tactical
proposed_by: eunoia-context-engine
proposed_at: 2026-07-16T05:25:00Z
trust_domain: public
confidence: High
evidence:
  - id: EV-2026-07-16-001
    statement: "A Trust Domain is a visibility boundary."
    source: docs/glossary.md
    line_range: 12-18
    commit: a1b2c3d
    confidence: High
references:
  - id: REG-REPO-EPOS-001
    type: RegistryEntity
    relationship: defined-in
---

# Trust Domain

A Trust Domain is a visibility, access, and ownership boundary.
```

---

*End of 08_ENTITY_MODEL.md*
