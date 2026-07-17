# Eunoia Intelligence Pipeline v1 — Decision Extraction

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Decision extraction from Architecture Decision Records (ADRs), decision logs, and implicit decision prose, plus conversion to EPOS Decision Log proposals.

---

## 1. Decision Model

```python
@dataclass
class DecisionRecord:
    id: Optional[Identifier]             # DL-... (allocated later)
    title: str
    decision: str
    reason: str
    tradeoffs: str
    alternatives: list[str]
    status: str                          # proposed | accepted | rejected | deprecated | superseded
    confidence: ConfidenceLevel
    source: Pointer
    date: Optional[str]
    proposed_authority_tier: str
    proposed_by: str = "eunoia-context-engine"
    proposed_at: datetime
    trust_domain: str = "public"
```

---

## 2. Supported ADR Formats

### 2.1 MADR

```markdown
# 1. Use PostgreSQL for persistence

## Decision

We will use PostgreSQL as the primary database.

## Consequences

- Strong consistency
- Operational overhead

## Alternatives

- MySQL
- SQLite
```

**Mapping:** `Decision` → `decision`, `Consequences` → `tradeoffs`, `Alternatives` → `alternatives`, `Status` → `status`.

### 2.2 Nygard

```markdown
# Use PostgreSQL

## Status

Accepted

## Context

The team has deep PostgreSQL expertise.

## Decision

Use PostgreSQL.

## Consequences

Need to manage backups and migrations.
```

**Mapping:** `Context` → `reason`, `Decision` → `decision`, `Consequences` → `tradeoffs`, `Status` → `status`.

### 2.3 Lightweight Decision Log

```markdown
# Decisions

- **2026-07-15** Adopt PostgreSQL for persistence. We have used Postgres for five years.
- **2026-07-16** Reject MongoDB due to lack of operational experience.
```

**Extraction:** Each bullet becomes a `DecisionRecord` with `title` from first sentence, `decision` from the bullet, `reason` from remainder, `status: decided`.

### 2.4 Implicit Decision Prose

```markdown
## Architecture

We decided to use PostgreSQL because the team has the most experience with it.
```

**Extraction:** Detect `decided`, `chose`, `will use`, `adopted` keywords. Extract sentence as `decision` and surrounding context as `reason`.

---

## 3. Extraction Pipeline

```text
KnowledgeDocument (category == DECISION or ARCHITECTURE)
  ↓
DecisionExtractor
  ├─ Try MADR parser
  ├─ Try Nygard parser
  ├─ Try lightweight decision-log parser
  ├─ Fallback to implicit decision prose
  ├─ Extract title, decision, reason, tradeoffs, alternatives, status, date
  ├─ Create Evidence with source pointer
  ├─ Determine confidence
  └─ Determine authority tier
  ↓
Decision Deduplicator
  ├─ Compare title + decision + source
  ├─ Link to predecessor if superseded
  └─ Flag duplicates
  ↓
GovernanceFilter
  ├─ Set status: PROPOSED
  └─ Set proposed_authority_tier
  ↓
Decision Bridge
  ├─ Map DecisionRecord to EPOS Decision format
  ├─ Allocate DL-... ID
  ├─ Add evidence references
  └─ Write proposals/DL-YYYY-MM-DD-NNNN.md
```

---

## 4. Field Extraction Rules

| Field | Extraction Rule | Confidence |
|-------|-----------------|------------|
| `title` | First H1 heading, or first sentence of decision | High if H1, Medium if sentence |
| `decision` | `Decision` / `Resolution` section, or `We will ...` sentence | High if explicit section |
| `reason` | `Context` / `Motivation` / `Problem Statement` / `Background` | High if explicit section |
| `tradeoffs` | `Consequences` / `Implications` / `Trade-offs` | High if explicit section |
| `alternatives` | `Alternatives` / `Options` / `Options Considered` bullets | Medium |
| `status` | `Status` line; default `decided` | High if explicit |
| `date` | Frontmatter `date` or filename `YYYYMMDD` or section date | Medium |

---

## 5. Authority Tier Mapping

| Decision Content | Proposed Authority Tier |
|------------------|--------------------------|
| Constitution/Charter amendment | `constitutional` |
| Cross-entity architecture (e.g., platform, core, identity) | `architectural` |
| Portfolio or business direction | `strategic` |
| Project scope, tech stack, dependency choice | `tactical` |
| CI/CD, tooling, code style | `operational` |

### 5.1 Automatic Signals

| Signal | Tier |
|--------|------|
| Document path contains `architecture/` or `docs/adr/` and affects multiple services | `architectural` |
| Decision mentions `EPOS`, `Eunoia Core`, `platform` | `architectural` or `strategic` |
| Decision mentions `product`, `portfolio`, `business` | `strategic` |
| Decision is about a single repository's technology | `tactical` |
| Decision is about a build/test tool | `operational` |

---

## 6. Status Mapping

| Input Status | Normalized Status | Meaning |
|--------------|-------------------|---------|
| `accepted` | `accepted` | Decision accepted and in force |
| `decided` | `decided` | Decision made (default) |
| `proposed` | `proposed` | Decision not yet ratified |
| `rejected` | `rejected` | Alternative rejected |
| `deprecated` | `deprecated` | Decision no longer applicable |
| `superseded` | `superseded` | Replaced by a later decision |

**Pipeline output status:** Always `PROPOSED` until human confirmation. The extracted `status` is stored as `extracted_status` metadata, then `status` is set to `PROPOSED` for the proposal.

---

## 7. Confidence Rules

| Condition | Confidence |
|-----------|------------|
| MADR/Nygard with all fields present | `High` |
| Lightweight decision log with explicit date | `Medium` |
| Implicit prose with decision keyword | `Low` |
| Missing `decision` or `reason` | `Unknown` |

---

## 8. Decision Deduplication

### 8.1 Match Criteria

| Field | Weight |
|-------|--------|
| Normalized title | 0.4 |
| Normalized decision text | 0.4 |
| Source | 0.1 |
| Date | 0.1 |

### 8.2 Actions

| Score | Action |
|-------|--------|
| > 0.9 | Same decision; keep one as canonical, mark others `duplicate-of` |
| 0.7–0.9 | Similar decision; create `supersedes` or `related-to` relationship |
| < 0.7 | Different decision; create separate `DL-...` |

---

## 9. Decision Bridge

### 9.1 Bridge Transform

```python
class DecisionBridge:
    def transform(self, decision: DecisionRecord) -> Decision:
        return Decision(
            id=Identifier("DL", date=decision.date),
            title=decision.title,
            decision=decision.decision,
            reason=decision.reason,
            tradeoffs=decision.tradeoffs,
            alternatives=decision.alternatives,
            status="PROPOSED",
            extracted_status=decision.status,
            proposed_authority_tier=decision.proposed_authority_tier,
            evidence=decision.evidence,
            trust_domain=decision.trust_domain,
        )
```

### 9.2 Output File

```markdown
---
id: DL-2026-07-16-0001
status: PROPOSED
type: Decision
title: Use PostgreSQL for persistence
extracted_status: accepted
proposed_authority_tier: tactical
proposed_by: eunoia-context-engine
proposed_at: 2026-07-16T05:25:00Z
trust_domain: public
confidence: High
evidence:
  - id: EV-2026-07-16-005
    statement: "We will use PostgreSQL as the primary database."
    source: docs/adr/0001-use-postgresql.md
    line_range: 4-6
    commit: a1b2c3d
    confidence: High
references:
  - id: REG-REPO-AICB-001
    type: Repository
    relationship: documented-in
---

# Use PostgreSQL for persistence

## Decision

We will use PostgreSQL as the primary database.

## Reason

The team has deep PostgreSQL expertise.

## Tradeoffs

- Strong consistency
- Operational overhead

## Alternatives

- MySQL
- SQLite
```

---

## 10. Human Confirmation

| Authority Tier | Confirmer | Command |
|----------------|-----------|---------|
| Constitutional | `Constitutional Authority Holder` | `eunoia confirm --id DL-... --authority CAH` |
| Architectural | `Executive Principal` or `CAH` | `eunoia confirm --id DL-... --authority EP` |
| Strategic | `Executive Principal` or `CAH` | `eunoia confirm --id DL-... --authority EP` |
| Tactical | `Repository Principal` or `EP` | `eunoia confirm --id DL-... --authority RP` |
| Operational | `Repository Principal` | `eunoia confirm --id DL-... --authority RP` |

On confirmation, the record is appended to `decisions/DL-YYYY-MM-DD-NNNN.md` with `status: RATIFIED`, `confirmed_by`, and `confirmed_at`.

---

## 11. Acceptance Tests

| Test | Input | Expected |
|------|-------|----------|
| `test_adr_madr_parsing` | MADR ADR | `DecisionRecord` with all fields, `confidence: High` |
| `test_adr_nygard_parsing` | Nygard ADR | `DecisionRecord` with `reason` from Context, `status` from Status |
| `test_adr_lightweight_parsing` | Decision log bullets | Multiple `DecisionRecord` objects, `status: decided` |
| `test_decision_authority_routing` | ADR about platform architecture | `proposed_authority_tier: architectural` |
| `test_decision_bridge_transform` | `DecisionRecord` | `proposals/DL-...` with `status: PROPOSED` |
| `test_decision_ratification` | Proposed `DL-...` | `decisions/DL-...` with `status: RATIFIED` |
| `test_decision_supersession` | Newer ADR referencing old ID | New `DL-...` has `replaces`; old has `superseded_by` |

---

*End of 10_DECISION_EXTRACTION.md*
