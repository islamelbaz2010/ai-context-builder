# Eunoia Intelligence Pipeline v1 — Validation Pipeline

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Pre-publish validation pipeline for `ai-ready` artifacts and EPOS proposals. Ensures no broken references, missing evidence, invalid authority, or trust-domain violations.

---

## 1. Validation Pipeline Stages

```text
1. Identity Validation
2. Reference Integrity
3. Pointer Integrity
4. Evidence Validation
5. Authority Tier Validation
6. Trust Domain Validation
7. Duplicate Detection
8. Schema Validation
9. Output: Validation Report
```

---

## 2. Validation Gate

The `ValidationGate` is a `eunoia-core` component called by `export-service` before any `ai-ready` artifact is written and by each ingestion bridge before a proposal is accepted.

```python
class ValidationGate:
    def validate(self, artifact: Artifact) -> ValidationResult:
        """
        Validate an artifact. Return ValidationResult with errors and warnings.
        """
```

---

## 3. Validation Rules

### 3.1 Identity Validation

| Rule | Error | Severity |
|------|-------|----------|
| ID is not empty | `missing-id` | error |
| ID prefix matches record type (KB, DL, REG, REL, SES, CTX) | `id-prefix-mismatch` | error |
| ID format matches `PREFIX-YYYY-MM-DD-NNN` | `id-format-invalid` | error |
| ID does not collide with existing record | `id-collision` | error |
| `supersedes` / `replaces` ID exists and is older | `invalid-supersession` | error |

### 3.2 Reference Integrity

| Rule | Error | Severity |
|------|-------|----------|
| Every `Reference.target` resolves to a record in `proposals/` or `knowledge/` or `decisions/` or `registry/` | `broken-reference` | error |
| `Reference.type` is in allowed enum | `invalid-reference-type` | error |
| Self-reference is not allowed except `duplicate-of` | `self-reference` | error |

### 3.3 Pointer Integrity

| Rule | Error | Severity |
|------|-------|----------|
| `Pointer.path` resolves to a file in the scanned commit or workspace | `broken-pointer` | error |
| `Pointer.line_range` is within file bounds | `line-range-out-of-bounds` | warning |
| `Pointer.commit` matches the git commit of the scanned project | `commit-mismatch` | warning |
| `Pointer.url` is reachable (optional) | `broken-url` | warning |

### 3.4 Evidence Validation

| Rule | Error | Severity |
|------|-------|----------|
| Every proposal has at least one `Evidence` | `missing-evidence` | error |
| Every `Evidence` has a `source` | `missing-evidence-source` | error |
| Every `Evidence` has a `confidence` | `missing-evidence-confidence` | error |
| `Evidence.confidence` matches record confidence | `confidence-mismatch` | warning |

### 3.5 Authority Tier Validation

| Rule | Error | Severity |
|------|-------|----------|
| `proposed_authority_tier` is in allowed enum | `missing-authority-tier` | error |
| `proposed_authority_tier` is appropriate for content type | `authority-tier-mismatch` | warning |
| AI agent is not listed as `confirmed_by` | `ai-ratification` | error |

### 3.6 Trust Domain Validation

| Rule | Error | Severity |
|------|-------|----------|
| `trust_domain` is declared | `missing-trust-domain` | error |
| `trust_domain` is in allowed enum | `invalid-trust-domain` | error |
| Record trust_domain is compatible with session trust_domain | `trust-domain-mismatch` | error |

### 3.7 Duplicate Detection

| Rule | Error | Severity |
|------|-------|----------|
| No duplicate KB/DL/REG records with same normalized name + kind | `unresolved-duplicate` | warning |
| Duplicate detected has `canonical_id` or `duplicate-of` | `missing-canonical-link` | warning |

### 3.8 Schema Validation

| Rule | Error | Severity |
|------|-------|----------|
| Frontmatter contains all required fields | `missing-required-field` | error |
| Markdown JSON/YAML valid | `schema-validation-error` | error |
| `EunoiaContextBundle` passes JSON schema | `bundle-schema-error` | error |

---

## 4. Validation Result

```python
@dataclass
class ValidationResult:
    artifact: Identifier
    status: str                       # PASSED / FAILED
    errors: list[ValidationError]
    warnings: list[ValidationWarning]
    timestamp: datetime

@dataclass
class ValidationError:
    code: str
    message: str
    severity: str = "error"

@dataclass
class ValidationWarning:
    code: str
    message: str
    severity: str = "warning"
```

---

## 5. Validation Pipeline Sequence

```text
Artifact (proposal or ai-ready output)
  ↓
Identity Validation
  ↓
Schema Validation
  ↓
Evidence Validation
  ↓
Reference / Pointer Integrity
  ↓
Authority Tier Validation
  ↓
Trust Domain Validation
  ↓
Duplicate Detection
  ↓
ValidationResult
  ├─ PASSED → write to ai-ready / proposals
  └─ FAILED → block write, emit EVT-..., update VALIDATION_REPORT.md
```

---

## 6. Validation Reports

### 6.1 `VALIDATION_REPORT.md` per Project

```markdown
# Validation Report — ai-context-builder

**Generated:** 2026-07-16T05:25:00Z
**Session:** SES-2026-07-16-001
**Status:** FAILED

## Errors

| Code | Message | Record |
|------|---------|--------|
| broken-reference | `KB-2026-07-16-001` references unknown `KB-2026-07-15-000` | KB-2026-07-16-001 |

## Warnings

| Code | Message | Record |
|------|---------|--------|
| confidence-mismatch | Evidence confidence Low but record confidence High | KB-2026-07-16-002 |
```

### 6.2 Event Log

Every validation failure emits an `EVT-...` event:

```markdown
---
id: EVT-2026-07-16-001
type: validation.failed
session: SES-2026-07-16-001
artifact: generated/ai-ready/ai-context-builder/AI_CONTEXT.md
errors:
  - code: broken-reference
    message: "..."
---
```

---

## 7. Validation in Export Service

Before writing any `ai-ready` artifact:

1. `ExportService` assembles the artifact.
2. Calls `ValidationGate.validate(artifact)`.
3. If `FAILED`, the artifact is not written; a `VALIDATION_REPORT.md` is produced with errors.
4. If `PASSED`, the artifact is written and a `VALIDATION_REPORT.md` with status `PASSED` is produced.

---

## 8. Validation in Bridges

Before a bridge writes a proposal to `proposals/`:

1. Bridge assembles `Proposal`.
2. Calls `ValidationGate.validate(proposal)`.
3. If `FAILED`, the proposal is rejected and an error event is emitted.
4. If `PASSED`, the proposal is written to `proposals/`.

---

## 9. Validation of `EunoiaContextBundle`

| Rule | Error |
|------|-------|
| Bundle schema is valid JSON | `bundle-schema-error` |
| Session ID exists and is open | `invalid-session` |
| All records in bundle are within session trust domain | `trust-domain-mismatch` |
| Bundle size is within configured limit | `bundle-size-exceeded` |
| All references resolve to canonical records or pointers | `broken-reference` |

---

## 10. Acceptance Tests

| Test | Input | Expected |
|------|-------|----------|
| `test_validation_blocks_broken_reference` | Proposal with `references: [KB-0000-00-00-000]` | Validation fails; `ERROR` event; `VALIDATION_REPORT.md` lists error |
| `test_validation_passes_complete_proposal` | Complete proposal with valid ID, evidence, trust domain, authority | Validation passes; proposal written |
| `test_validation_missing_evidence` | Proposal without evidence | Validation fails with `missing-evidence` |
| `test_validation_missing_authority_tier` | Proposal without `proposed_authority_tier` | Validation fails with `missing-authority-tier` |
| `test_validation_trust_domain_mismatch` | Record with `trust_domain: internal` in public session | Validation fails with `trust-domain-mismatch` |
| `test_validation_ai_ratification` | Proposal with `confirmed_by: eunoia-context-engine` | Validation fails with `ai-ratification` |
| `test_validation_bundle_schema` | Generated `EunoiaContextBundle` | Passes JSON schema validation |
| `test_validation_broken_pointer` | Pointer to missing file | Validation fails with `broken-pointer` |

---

## 11. Validation Frequency

| Trigger | Validation Run |
|---------|----------------|
| `eunoia scan` completion | Per project and aggregate `ai-ready` |
| `eunoia propose` | Per proposal |
| `eunoia context` | Per `EunoiaContextBundle` |
| `eunoia review` | Per weekly review artifacts |
| CI/CD | All `ai-ready` artifacts and proposals |

---

*End of 12_VALIDATION_PIPELINE.md*
