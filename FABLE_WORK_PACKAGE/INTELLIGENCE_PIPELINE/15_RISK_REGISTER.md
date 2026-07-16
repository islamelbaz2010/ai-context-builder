# Eunoia Intelligence Pipeline v1 — Risk Register

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Identified risks for the Intelligence Pipeline implementation, their impact, probability, mitigation, and owners.

---

## 1. Risk Scoring

| Probability | Description | Weight |
|-------------|-------------|--------|
| Low | Unlikely to occur | 1 |
| Medium | Possible | 2 |
| High | Likely to occur | 3 |

| Impact | Description | Weight |
|--------|-------------|--------|
| Low | Minor delay or quality issue | 1 |
| Medium | Significant delay or rework | 2 |
| High | Blocks milestone or violates core principle | 3 |

**Risk Score = Probability × Impact.**

---

## 2. Risk Register

| ID | Risk | Description | Probability | Impact | Score | Mitigation | Owner | Trigger / Early Warning |
|----|------|-------------|-------------|--------|-------|------------|-------|-------------------------|
| R-001 | Refactor AICB too broadly | Team attempts to redesign or rewrite the context engine instead of packaging and extending it. | Medium | High | 6 | Enforce `EUNOIA_FABLE_IMPLEMENTATION_PLAN.md` "Do Not Build" list; code review against reuse matrix; reuse AICB `FileSystemReader`, `KnowledgeExtractor`, generators. | Principal Engineer | PRs adding new scanner/extractor not in reuse matrix |
| R-002 | EPOS identity model not adopted | Proposed IDs diverge from `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` formats, causing collision or invalid references. | Medium | High | 6 | Use `eunoia-identity` library for all ID allocation; validate against `identifier-service`; golden tests for ID formats. | Platform Engineer | IDs not matching `KB-YYYY-MM-DD-NNN` pattern |
| R-003 | AI ratifies a decision | A bug or prompt allows the context engine to set `status: RATIFIED` or `confirmed_by: eunoia-context-engine`. | Low | High | 3 | `GovernanceFilter` sets `status: PROPOSED`; `ValidationGate` rejects `confirmed_by` starting with `eunoia-`; unit and property tests. | Governance Lead | `knowledge/` or `decisions/` with `confirmed_by` containing AI agent name |
| R-004 | Core record overwritten | AICB or bridge writes directly to `knowledge/` or `decisions/` instead of `proposals/`. | Medium | High | 6 | `export-service` uses append-only writers; `ValidationGate` rejects paths outside `proposals/` for AI; file permission and CI checks. | Platform Engineer | New files in `knowledge/`/`decisions/` without `confirmed_by` |
| R-005 | Broken references go undetected | Pointers to moved files or deleted records are not validated before publish. | Medium | Medium | 4 | `reference-service` integrity checks on every scan; `ValidationGate` blocks broken references; `audit/REFERENCES.md` report. | Reference Service Owner | `VALIDATION_REPORT.md` showing missing reference target errors |
| R-006 | Trust domain leak | AICB includes `internal` records in `public` context bundle or `ai-ready`. | Medium | High | 6 | `TrustFilter` in extraction; `TrustDomainService` in context; validation gate rejects mismatch; bundle tests. | Trust Domain Owner | `EunoiaContextBundle` contains `trust_domain: internal` when session is `public` |
| R-007 | Duplicate detection misses duplicates | Canonical object generation fails; registry/KB flooded with duplicate records. | Medium | Medium | 4 | `Deduplicator` with name + kind + fingerprint matching; `CANONICAL_OBJECTS.md` review; manual sample audit. | Data Quality Owner | Spike in `KB-`/`REG-` count for same concept/repo |
| R-008 | Extraction recall too low | Mission/vision/decisions/entities not extracted from supported sources. | Medium | Medium | 4 | Golden fixtures for all ADR formats; multi-source mission/vision; iterative recall testing; fallback heuristics. | ML Engineer | Recall metric below target in weekly report |
| R-009 | LLM dependency not governed | Decision to use optional LLM stage leads to uncontrolled cost or hallucination. | Low | Medium | 2 | LLM stage is optional and governed; no LLM ratification; confidence downgraded for LLM-only evidence; cost caps. | ML Engineer | LLM stage produces `confidence: High` without human evidence |
| R-010 | Performance degradation with large repos | Chunking or scanning is too slow for large monorepos. | Medium | Medium | 4 | Chunked file reader; parallel project scanning; configurable `max_file_size_kb`; benchmarks. | Performance Owner | Scan time > 2× baseline on benchmark repo |
| R-011 | Plugin API breaks AICB | Custom detectors/generators destabilize existing AICB output. | Low | Medium | 2 | Plugin API matches existing `IFileSystemReader` / `IOutputGenerator`; contract tests; version pinning. | Context Engine Engineer | Plugin tests fail or AICB diff test regresses |
| R-012 | Human confirmation bottleneck | Proposals accumulate because authority principals are not confirming. | Medium | Medium | 4 | `notification-service` alerts; clear authority matrix; `eunoia review` surfaces pending proposals; escalation. | Program Manager | Pending proposals > 50 at end of sprint |
| R-013 | Config migration missed | Legacy `ai_context_config.yaml` in EPOS root is not migrated, causing stale behavior. | Medium | Low | 2 | `eunoia-config` loader supports legacy with deprecation warning; `eunoia init` warns; delete `ai_context_config.yaml` per migration plan. | Config Owner | CI or user reports `ai_context_config.yaml` still being used |
| R-014 | Test fixtures insufficient | Golden fixtures do not cover edge cases (missing docs, large files, non-English docs, malformed ADRs). | Medium | Medium | 4 | Expand fixture set to include empty project, large file, MADR/Nygard/lightweight ADRs, trust-domain repo, duplicate projects. | QA Engineer | Acceptance tests pass but recall low on real repos |
| R-015 | Cross-project dependencies not discovered | Internal packages between repositories are not linked as `uses` or `depends-on`. | Medium | Medium | 4 | `DependencyParser` extracts internal package names; `CrossProjectMapGenerator` compares dependencies; relationship extractor. | Context Engine Engineer | `CROSS_PROJECT_MAP.md` missing known inter-repo dependencies |
| R-016 | Session record state lost | Resume state relies on old `.ai_context_state.json` instead of `sessions/`. | Low | Medium | 2 | `Orchestrator` reads `SessionRecord` and `events/` for resume; delete old state file; tests. | Session Record Owner | `.ai_context_state.json` still present in repo |
| R-017 | Validation gate too strict | Too many valid artifacts rejected, causing friction. | Low | Medium | 2 | Tunable validation rules; warnings vs errors; `ValidationGate` severity configuration; human review of rejected artifacts. | QA Engineer | Validation failure rate > 10% |
| R-018 | Documentation drift | Deliverables become outdated as implementation changes. | Medium | Low | 2 | Docs in `FABLE_WORK_PACKAGE/INTELLIGENCE_PIPELINE/` are updated at end of each sprint; README in `eunoia-platform` references canonical docs. | Technical Writer | Implementation details not matching docs at sprint review |

---

## 3. Risk Heat Map

| Probability \ Impact | Low | Medium | High |
|----------------------|-----|--------|------|
| **High** | — | — | R-001 (scope), R-004 (immutability) |
| **Medium** | R-013 (config), R-016 (session) | R-005 (refs), R-007 (dupes), R-008 (recall), R-010 (perf), R-012 (bottleneck), R-014 (fixtures), R-015 (cross-project), R-017 (validation strict), R-018 (docs) | R-002 (identity), R-006 (trust domain) |
| **Low** | R-009 (LLM) | R-011 (plugin), R-003 (AI ratify) | — |

---

## 4. Top Risks (Score ≥ 6)

1. **R-001** — Refactor AICB too broadly.
2. **R-002** — EPOS identity model not adopted.
3. **R-004** — Core record overwritten.
4. **R-006** — Trust domain leak.

These four risks are tracked in every sprint review and have acceptance tests explicitly covering them.

---

## 5. Risk Mitigation Actions

| Action | Risk IDs | Implementation Location | Due |
|--------|----------|-------------------------|-----|
| Enforce reuse matrix in code review | R-001 | `docs/architecture/EUNOIA_REUSE_MATRIX.md` | S1 |
| `eunoia-identity` ID format unit tests | R-002 | `libs/eunoia-identity/tests/` | S1 |
| `GovernanceFilter` + `ValidationGate` AI ratification check | R-003 | `engines/context-engine/src/.../governance_filter.py`, `services/validation-service/` | S1 |
| Append-only writers and path guards | R-004 | `libs/eunoia-generator/src/.../writers.py`, `eunoia-core` | S2 |
| `reference-service` integrity checks | R-005 | `services/reference-service/` | S3 |
| `TrustFilter` and `TrustDomainService` | R-006 | `engines/context-engine/.../trust_filter.py`, `services/context-service/` | S3 |
| `Deduplicator` and `CANONICAL_OBJECTS.md` | R-007 | `engines/context-engine/.../deduplicator.py` | S4 |
| Golden fixture expansion | R-008, R-014 | `tests/fixtures/` | S2–S3 |
| Large repo benchmark | R-010 | `tests/benchmarks/` | S3 |
| Notification and escalation workflow | R-012 | `services/notification-service/`, `eunoia review` | S5 |
| Legacy config migration test | R-013 | `libs/eunoia-config/tests/` | S1 |
| Plugin contract tests | R-011 | `plugins/` | S6 |

---

## 6. Risk Review Cadence

| Review | Frequency | Participants |
|--------|-----------|--------------|
| Sprint planning | Every 2 weeks | TPM, Principal Engineer, Tech Lead |
| Sprint retrospective | Every 2 weeks | Whole team |
| Milestone risk review | End of each phase | TPM, Principal Engineer, Engineering Manager |
| Governance audit | Weekly | Governance Lead |

---

*End of 15_RISK_REGISTER.md*
