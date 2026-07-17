# Eunoia Intelligence Pipeline v1 — Success Metrics

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Measurable success metrics for the Intelligence Pipeline initiative.

---

## 1. Metric Categories

| Category | Purpose |
|----------|---------|
| **Extraction Quality** | How well the pipeline extracts mission, vision, decisions, entities, and relationships |
| **Governance & Trust** | Whether AI outputs are governed, proposal-only, and trust-domain-aware |
| **Data Quality** | Completeness, accuracy, and integrity of records and references |
| **Pipeline Health** | Throughput, reliability, and test coverage |
| **Adoption & Usability** | How effectively the CLI and context bundle are used |

---

## 2. Extraction Quality Metrics

| Metric | Definition | Target | Measurement |
|--------|------------|--------|-------------|
| Mission recall | Fraction of projects with explicit `VISION.md` or `README.md` where mission is extracted | ≥ 90% | Golden test fixture set |
| Vision recall | Fraction of projects with explicit vision section where vision is extracted | ≥ 85% | Golden test fixture set |
| Decision recall | Fraction of ADRs and decision logs parsed into `DecisionRecord` | ≥ 90% | Golden test fixture set |
| Decision format coverage | Supported ADR formats (MADR, Nygard, lightweight, decision log) | 4/4 | Test fixture set |
| Entity type accuracy | Fraction of entities with correct `kind` (entity, product, service, role, concept, term) | ≥ 80% | Manual review of sample |
| Relationship extraction recall | Fraction of explicit relationships in architecture docs extracted | ≥ 70% | Manual review of sample |
| Domain concept recall | Fraction of glossary terms extracted | ≥ 85% | Golden test fixture set |
| Average confidence score | Mean `ConfidenceLevel` across extracted records | ≥ `Medium` | Extraction report |
| High-confidence evidence ratio | Fraction of extracted records with `High` confidence evidence | ≥ 40% | Extraction report |

---

## 3. Governance & Trust Metrics

| Metric | Definition | Target | Measurement |
|--------|------------|--------|-------------|
| Proposal-only rate | Fraction of AI-extracted records with `status: PROPOSED` | 100% | Audit of `proposals/` |
| Ratification rate | Fraction of proposed records that are confirmed by human | ≥ 30% (early) | Core records |
| No AI ratification | No `RATIFIED` record has `confirmed_by` starting with `eunoia-context-engine` | 0 violations | Audit of `knowledge/`, `decisions/`, `registry/` |
| Authority tier coverage | Fraction of proposals with explicit `proposed_authority_tier` | 100% | Validation report |
| Trust-domain compliance | Fraction of records respecting session trust domain | 100% | `EunoiaContextBundle` audit |
| Immutability violations | Number of overwritten Core records | 0 | Event log audit |
| Supersession backlink rate | Fraction of superseded records with `superseded_by` link | 100% | Audit of `knowledge/`, `decisions/` |

---

## 4. Data Quality Metrics

| Metric | Definition | Target | Measurement |
|--------|------------|--------|-------------|
| Reference integrity | Fraction of `Reference` targets that resolve | ≥ 99% | `reference-service` integrity check |
| Pointer integrity | Fraction of `Pointer` files that resolve in scanned commit | ≥ 95% | `reference-service` integrity check |
| Evidence coverage | Fraction of extracted records with at least one `Evidence` | 100% | Validation report |
| Duplicate detection precision | Fraction of flagged duplicates that are true duplicates | ≥ 90% | Manual review sample |
| Duplicate detection recall | Fraction of true duplicates that are merged | ≥ 80% | Manual review sample |
| Registry completeness | Fraction of registry entries with `owner`, `lifecycle`, `tech_stack` | ≥ 90% | Registry quality gate |
| Broken reference detection | Fraction of broken references detected before publish | 100% | Validation report |
| Canonical object coverage | Fraction of projects with `CANONICAL_OBJECTS.md` | 100% | Scan output audit |

---

## 5. Pipeline Health Metrics

| Metric | Definition | Target | Measurement |
|--------|------------|--------|-------------|
| Scan throughput | Projects scanned per minute | ≥ 2/min | Benchmark workspace |
| Extraction success rate | Fraction of projects scanned without fatal extraction error | ≥ 95% | Session records |
| Test coverage | Lines covered by tests | Core ≥ 85%, Extractors ≥ 80%, Bridges ≥ 80% | `pytest --cov` |
| Acceptance test pass rate | Fraction of acceptance tests passing | 100% | CI pipeline |
| Validation failure rate | Fraction of artifacts failing validation | ≤ 5% | Validation reports |
| CI build time | Total CI build time | ≤ 10 min | CI logs |
| Mean time to context bundle | Time from `eunoia context` to output | ≤ 5 sec | CLI benchmark |

---

## 6. Adoption & Usability Metrics

| Metric | Definition | Target | Measurement |
|--------|------------|--------|-------------|
| CLI command success rate | Fraction of `eunoia` commands completing without error | ≥ 98% | CLI telemetry / test logs |
| Context bundle usage | Number of `EunoiaContextBundle` generated per week | ≥ 10/week | Session/context records |
| Weekly review completion | Fraction of weeks with `eunoia review` output | 100% | `reviews/` directory |
| Human confirmation latency | Median time from proposal to confirm/reject | ≤ 5 business days | Event log |
| Rejection rate | Fraction of proposals rejected | ≤ 20% | Core records |
| Knowledge base growth | Number of new `KB-` records per sprint | ≥ 10/sprint | Core records |
| Decision log growth | Number of new `DL-` records per sprint | ≥ 5/sprint | Core records |

---

## 7. Reporting Cadence

| Report | Frequency | Owner | Content |
|--------|-----------|-------|---------|
| Extraction Quality Report | Weekly | ML Engineer | Recall, precision, confidence distribution |
| Data Quality Dashboard | Weekly | Platform Engineer | Reference integrity, duplicate detection, registry completeness |
| Governance Audit | Weekly | Principal Engineer | Proposal-only rate, no AI ratification, trust-domain compliance |
| Pipeline Health Report | Sprint end | QA Engineer | Test coverage, CI times, validation failure rate |
| Sprint Success Scorecard | Sprint end | TPM | All KPIs against targets |

---

## 8. Targets by Milestone

| Milestone | Must-Have Metrics at Target |
|-----------|------------------------------|
| M1: Foundation | Identity allocation 100%, session records created, config migration works |
| M2: Extraction Hardened | Mission/vision recall ≥ 85%, entity type accuracy ≥ 70%, confidence model aligned |
| M3: Structured Knowledge | Decision recall ≥ 90%, relationship recall ≥ 60%, concept recall ≥ 80% |
| M4: Governance & Evidence | 100% PROPOSED, 100% evidence coverage, 100% trust-domain compliance |
| M5: Validation & Registry | Reference integrity ≥ 99%, duplicate detection precision ≥ 90%, registry completeness ≥ 90% |
| M6: Pipeline Complete | Acceptance tests 100%, CLI demo passes, context bundle latency ≤ 5 sec |

---

## 9. Measurement Tools

- `pytest --cov` for coverage.
- `tests/fixtures/golden/` for recall/precision.
- `reference-service` integrity check for reference/pointer integrity.
- `validation-service` reports for validation metrics.
- `eunoia review` weekly scorecard for governance metrics.
- `events/` and `sessions/` for adoption metrics.

---

*End of 14_SUCCESS_METRICS.md*
