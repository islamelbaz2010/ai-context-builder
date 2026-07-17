# Eunoia Intelligence Pipeline v1 — Evidence Model

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Evidence model for the Intelligence Pipeline: how statements, sources, confidence, references, and pointers are represented and tracked.

---

## 1. Evidence Definition

**Evidence** is a statement plus its source and a confidence level. It is the provenance that supports an extracted fact, a decision, an entity, a relationship, or a knowledge entry.

---

## 2. Core Types

### 2.1 `Evidence` (AICB extraction-time)

```python
@dataclass
class Evidence:
    statement: str
    source_path: str
    line_range: Optional[str] = None
    commit: Optional[str] = None
    confidence: ConfidenceLevel = ConfidenceLevel.UNKNOWN
    category: str = ""  # mission, vision, decision, architecture, risk, priority, concept
```

### 2.2 `Reference` (EPOS Core link)

```python
@dataclass
class Reference:
    id: Identifier
    source: Identifier
    target: Identifier
    type: str             # supports, defines, contradicts, supersedes, duplicate-of
    evidence: list[Evidence]
```

### 2.3 `Pointer` (External link)

```python
@dataclass
class Pointer:
    id: Identifier
    path: str             # file path, relative to project root
    line_range: Optional[str]
    commit: Optional[str]
    url: Optional[str]
```

---

## 3. Evidence-to-Reference / Pointer Mapping

| Evidence Target | Becomes | ID Prefix | Resolver |
|-----------------|---------|-----------|----------|
| A canonical record (KB, DL, REG, REL) | `Reference` | `REF-` | `reference-service` |
| A file in the scanned repo | `Pointer` | `PTR-` | `reference-service` |
| A URL (GitHub, Notion, etc.) | `Pointer` | `PTR-` | `reference-service` |
| A commit range | `Pointer` | `PTR-` | `eunoia-git` |

---

## 4. Evidence Generation Rules

### 4.1 Mission / Vision

| Source | Confidence | Evidence Category |
|--------|------------|-------------------|
| `VISION.md` explicit section | `High` | `mission` / `vision` |
| `README.md` mission/vision section | `Medium` | `mission` / `vision` |
| `package.json` / `pyproject.toml` description | `Medium` | `mission` / `vision` |
| README first paragraph fallback | `Low` | `mission` / `vision` |

### 4.2 Decisions

| Source | Confidence | Evidence Category |
|--------|------------|-------------------|
| MADR/Nygard `Decision` section | `High` | `decision` |
| Lightweight decision log bullet | `Medium` | `decision` |
| Implicit prose | `Low` | `decision` |

### 4.3 Architecture

| Source | Confidence | Evidence Category |
|--------|------------|-------------------|
| `ARCHITECTURE.md` section | `High` | `architecture` |
| README architecture section | `Medium` | `architecture` |
| First paragraph fallback | `Low` | `architecture` |

### 4.4 Entities / Concepts

| Source | Confidence | Evidence Category |
|--------|------------|-------------------|
| Glossary definition | `High` | `concept` |
| Domain model section | `Medium` | `concept` / `entity` |
| Inline bold definition | `Medium` | `concept` |
| README first paragraph | `Low` | `concept` |

### 4.5 Risks / Priorities

| Source | Confidence | Evidence Category |
|--------|------------|-------------------|
| Explicit risk/priority section | `Medium` | `risk` / `priority` |
| Bullet list fallback | `Low` | `risk` / `priority` |

---

## 5. Evidence Index

`EVIDENCE_INDEX.md` is generated per project and lists all evidence supporting the extracted knowledge.

### 5.1 Format

```markdown
# Evidence Index

| Evidence ID | Statement | Source | Line Range | Commit | Confidence | Category |
|-------------|-----------|--------|------------|--------|------------|----------|
| EV-2026-07-16-001 | Eunoia is the company's AI operating system. | README.md | 3-5 | a1b2c3d | High | mission |
| EV-2026-07-16-002 | We will use PostgreSQL. | docs/adr/0001-use-postgresql.md | 4-6 | a1b2c3d | High | decision |
```

### 5.2 Evidence Index to Reference/Pointer Bridge

For each evidence row, the `evidence-bridge` creates:

- A `Pointer` (or `Reference`) record with `PTR-...` or `REF-...` ID.
- The `Pointer`/`Reference` is attached to the proposal it supports.

---

## 6. Reference Model

### 6.1 Reference Types

| Type | Use |
|------|-----|
| `supports` | Evidence supports a knowledge/decision entry |
| `defines` | Glossary/domain concept defines a term |
| `contradicts` | Evidence contradicts another entry (flags review) |
| `supersedes` | New record replaces an old record |
| `duplicate-of` | Record is a duplicate of a canonical record |
| `replaces` | Record is a newer version of an old record |
| `depends-on` | Relationship (for `Relationship` records) |

### 6.2 Reference Validation

- `source` must exist in `proposals/` or `knowledge/` or `decisions/` or `registry/`.
- `target` must exist in the same or be a `Pointer`.
- `reference-service` resolves `REF-` IDs and validates bidirectional links.

---

## 7. Pointer Model

### 7.1 Pointer Resolution

A `Pointer` resolves to a concrete location:

| Pointer Type | Resolution |
|--------------|------------|
| Local file | `git show <commit>:<path>` or filesystem read |
| File line range | Read file and return lines `start-end` |
| URL | HTTP GET with caching |
| Git commit | `git show <commit>` |

### 7.2 Broken Pointer Detection

`reference-service` checks:

- File exists in the scanned commit.
- Line range is within file bounds.
- URL is reachable (optional, may be skipped in CI).

If broken, an `EVT-...` event is emitted and the `VALIDATION_REPORT.md` records the failure.

---

## 8. Evidence in Proposals

Every proposal must have an `evidence` section:

```markdown
---
evidence:
  - id: EV-2026-07-16-001
    statement: "Eunoia is the company's AI operating system."
    source: README.md
    line_range: 3-5
    commit: a1b2c3d
    confidence: High
    category: mission
    pointer: PTR-2026-07-16-001
---
```

---

## 9. Confidence Model

### 9.1 EPOS-Aligned Confidence Levels

| Level | Meaning | When to use |
|-------|---------|-------------|
| `High` | Strong, explicit evidence | Explicit section, multiple sources, or ratified by human |
| `Medium` | One or two sources | Explicit mention, single source, or decision log |
| `Low` | Weak or indirect evidence | Fallback, inferred, or implicit prose |
| `Unknown` | No evidence | Missing source or empty field |

### 9.2 Confidence Computation

Confidence is computed per field in `KnowledgeContext`:

```python
def field_confidence(evidences: list[Evidence]) -> ConfidenceLevel:
    if any(ev.confidence == ConfidenceLevel.HIGH for ev in evidences):
        return ConfidenceLevel.HIGH
    if evidences:
        return max(ev.confidence for ev in evidences, default=ConfidenceLevel.UNKNOWN)
    return ConfidenceLevel.UNKNOWN
```

### 9.3 Overall Knowledge Confidence

```python
def overall_confidence(kc: KnowledgeContext) -> ConfidenceLevel:
    filled = sum(bool(x) for x in (kc.mission, kc.vision, kc.business_overview, kc.architecture_overview))
    if filled >= 3:
        return ConfidenceLevel.HIGH
    if filled >= 1 or kc.decisions or kc.domain_concepts:
        return ConfidenceLevel.MEDIUM
    return ConfidenceLevel.LOW
```

---

## 10. Evidence Collection Pipeline

```text
Extractor produces Evidence
  ↓
Evidence index generator collects all evidence
  ↓
evidence-bridge converts Evidence to Pointer/Reference
  ↓
reference-service validates Pointers and References
  ↓
Validation Gate checks evidence presence before publish
  ↓
Proposals include evidence section
  ↓
On ratification, Core stores evidence with the record
```

---

## 11. Acceptance Tests

| Test | Input | Expected |
|------|-------|----------|
| `test_evidence_to_reference` | `Evidence` with canonical target | `Reference` created with `REF-` ID |
| `test_evidence_to_pointer` | `Evidence` with file source | `Pointer` created with `PTR-` ID and line range |
| `test_pointer_resolution` | `Pointer(path, line_range, commit)` | Returns file content and verifies commit |
| `test_broken_pointer_detection` | `Pointer` to missing file | `EVT-...` event and validation error |
| `test_evidence_index_records` | Scan with multiple sources | `EVIDENCE_INDEX.md` with one row per evidence |
| `test_confidence_mapping` | Single-source vs multi-source evidence | Correct `ConfidenceLevel` assigned |
| `test_no_evidence_rejection` | Proposal without evidence | Validation gate rejects |

---

*End of 11_EVIDENCE_MODEL.md*
