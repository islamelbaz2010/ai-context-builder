# Eunoia Intelligence Pipeline v1 — Relationship Model

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Relationship model for the Intelligence Pipeline: relationship types, extraction, evidence, validation, and canonicalization.

---

## 1. Relationship Definition

A `Relationship` is a typed, directed link between two `Entity` records with provenance and confidence. It is stored in `registry/REL-...` and surfaced in `DOMAIN_MODEL.md` and `CROSS_PROJECT_MAP.md`.

---

## 2. Relationship Dataclass

```python
@dataclass
class Relationship:
    id: Identifier                       # REL-...
    source: Identifier                   # Source entity ID
    target: Identifier                   # Target entity ID
    type: str                            # depends-on, composes, uses, owns, references, shares-tech
    evidence: list[Evidence]
    pointers: list[Pointer]
    confidence: ConfidenceLevel
    trust_domain: str
    proposed_authority_tier: str
    status: str = "PROPOSED"
    proposed_by: str = "eunoia-context-engine"
    proposed_at: datetime
    metadata: dict[str, Any] = field(default_factory=dict)
```

---

## 3. Relationship Types

| Type | Direction | Meaning | Example | Governance Tier |
|------|-----------|---------|---------|-----------------|
| `depends-on` | A → B | Source cannot function without target | `OrderService` depends on `PaymentService` | tactical |
| `composes` | A → B | Source is composed of target | `Order` composes `OrderLine` | tactical |
| `uses` | A → B | Source uses target as a dependency | `WebApp` uses `AuthService` | operational |
| `owns` | A → B | Source has ownership or accountability for target | `Repository Principal` owns `ai-context-builder` | tactical |
| `references` | A → B | Source mentions or links to target | `EPOS` references `AICB` | operational |
| `shares-tech` | A ↔ B | Both entities share a technology or dependency | `project-a` and `project-b` share `FastAPI` | operational |
| `supersedes` | A → B | Source replaces target (version/evolution) | `DL-2026-07-16-0002` supersedes `DL-2026-07-16-0001` | depends on record type |
| `duplicate-of` | A → B | Source is a duplicate of canonical target | `Customer` duplicate of `Client` KB entry | tactical |

---

## 4. Relationship Extraction Sources

### 4.1 Architecture Documents

| Pattern | Extracted Relationship | Example |
|---------|------------------------|---------|
| `A depends on B` | `A depends-on B` | `OrderService depends on PaymentService` |
| `A is composed of B` | `A composes B` | `Order is composed of OrderLine` |
| `A uses B` | `A uses B` | `WebApp uses AuthService` |
| `A owns B` | `A owns B` | `Platform team owns Eunoia` |
| `A references B` | `A references B` | `EPOS references AI Context Builder` |

### 4.2 Dependency Manifests

| Manifest | Field | Relationship |
|----------|-------|--------------|
| `package.json` | `dependencies` | `project uses package` |
| `pyproject.toml` | `dependencies` | `project uses package` |
| `go.mod` | `require` | `project uses module` |
| `Cargo.toml` | `dependencies` | `project uses crate` |
| `docker-compose.yml` | `services` | `service depends-on service` |

### 4.3 Cross-Project Map

| Signal | Relationship |
|--------|--------------|
| Shared `dependency` | `project-a shares-tech project-b` |
| Shared `language` | `project-a shares-tech project-b` |
| Shared `framework` | `project-a shares-tech project-b` |
| Git submodule | `project-a references project-b` |
| Import from another repo | `project-a uses project-b` |

### 4.4 Code-Level Imports (optional P2)

| Language | Import Statement | Relationship |
|----------|------------------|--------------|
| Python | `from other_project.module import X` | `project-a uses project-b` |
| TypeScript | `import { X } from '@company/other-project'` | `project-a uses project-b` |
| Go | `import "github.com/company/other-project"` | `project-a uses project-b` |

---

## 5. Relationship Extraction Pipeline

```text
Project + KnowledgeContext + DomainConcepts
  ↓
RelationshipExtractor
  ├─ Parse ARCHITECTURE.md / DOMAIN_MODEL.md with regex patterns
  ├─ Parse dependency manifests for internal package references
  ├─ Compare tech stacks across projects for shared dependencies
  ├─ Resolve source/target names to canonical entity IDs
  ├─ Filter by trust domain
  ├─ Generate Evidence and Pointer for each relationship
  └─ Assign confidence
  ↓
Deduplicator
  ├─ Merge duplicate relationships (same source, target, type)
  └─ Link with `duplicate-of` if appropriate
  ↓
GovernanceFilter
  ├─ Set `status: PROPOSED`
  └─ Set `proposed_authority_tier`
  ↓
Portfolio Bridge
  ├─ Transform into `Relationship` proposals
  └─ Write `registry/REL-...` and update `CROSS_PROJECT_MAP.md`
```

---

## 6. Relationship Canonicalization

### 6.1 Identity Resolution

Before a relationship is created, the source and target names must be resolved to canonical IDs:

1. Normalize name.
2. Search `registry/` and `knowledge/` by `name` and `aliases`.
3. If found, use existing `Identifier`.
4. If not found, create a `PROPOSED` entity first, then use its ID.
5. If ambiguous, flag `LOW` confidence and require human confirmation.

### 6.2 Deduplication

| Condition | Action |
|-----------|--------|
| Same source + target + type + similar evidence | Merge evidence; keep one relationship |
| Inverse relationship exists (e.g., `A depends-on B` and `B is-depended-on-by A`) | Decide canonical direction based on type; add `inverse` metadata |
| Relationship conflicts with existing ratified relationship | Create new `REL-...` with `supersedes` link |

---

## 7. Evidence and Pointers

Every relationship must have:

| Field | Value | Example |
|-------|-------|---------|
| `statement` | Natural language sentence that implies the relationship | `OrderService depends on PaymentService` |
| `source_path` | Path of the document or manifest | `docs/architecture.md` |
| `line_range` | Line numbers | `45-47` |
| `commit` | Git commit hash at scan time | `a1b2c3d` |
| `confidence` | `High` / `Medium` / `Low` | `High` for explicit prose; `Medium` for dependency manifest; `Low` for inferred cross-project |

---

## 8. Relationship Validation

| Rule | Failure | Severity |
|------|---------|----------|
| `source` and `target` must exist or be PROPOSED | `unresolved-entity` | error |
| `type` must be in allowed enum | `invalid-relationship-type` | error |
| `evidence` must be non-empty | `missing-relationship-evidence` | error |
| Relationship must not duplicate an existing `REL-` with same source/target/type | `duplicate-relationship` | warning |
| `source` and `target` cannot be the same for `depends-on` / `composes` | `self-referential-relationship` | error |
| Trust domain of source and target must be compatible | `trust-domain-mismatch` | error |

---

## 9. Output Artifacts

### 9.1 `registry/REL-...` Records

```markdown
---
id: REL-2026-07-16-001
status: PROPOSED
type: Relationship
source: REG-PRODUCT-ORDER-SERVICE-001
target: REG-PRODUCT-PAYMENT-SERVICE-001
relationship_type: depends-on
proposed_authority_tier: tactical
proposed_by: eunoia-context-engine
proposed_at: 2026-07-16T05:25:00Z
trust_domain: public
confidence: High
evidence:
  - id: EV-2026-07-16-010
    statement: "OrderService depends on PaymentService for charge capture."
    source: docs/architecture.md
    line_range: 45-47
    commit: a1b2c3d
    confidence: High
---

# OrderService depends on PaymentService

This relationship was inferred from `docs/architecture.md`.
```

### 9.2 `DOMAIN_MODEL.md` Relationships Section

| Source | Type | Target | Evidence |
|--------|------|--------|----------|
| OrderService | depends-on | PaymentService | docs/architecture.md:45-47 |
| Order | composes | OrderLine | docs/domain_model.md:12-15 |
| WebApp | uses | AuthService | package.json dependencies |

### 9.3 `CROSS_PROJECT_MAP.md`

| Project A | Relationship | Project B | Shared Signal |
|-----------|--------------|-----------|---------------|
| ai-context-builder | shares-tech | eunoia-platform | `FastAPI` |
| eunoia-platform | depends-on | ai-context-builder | import of `eunoia_context_engine` |

---

## 10. Relationship Service API

```python
class RelationshipService:
    def create(
        self,
        source: Identifier,
        target: Identifier,
        type: str,
        evidence: list[Evidence],
        trust_domain: str,
    ) -> Relationship:
        """Create a PROPOSED relationship."""

    def resolve_entities(
        self, name: str, context: ResolutionContext
    ) -> list[Identifier]:
        """Resolve a name to one or more canonical entity IDs."""

    def find_duplicates(self, relationship: Relationship) -> list[Relationship]:
        """Find existing relationships with same source/target/type."""

    def validate(self, relationship: Relationship) -> ValidationResult:
        """Return validation errors for a relationship."""
```

---

*End of 09_RELATIONSHIP_MODEL.md*
