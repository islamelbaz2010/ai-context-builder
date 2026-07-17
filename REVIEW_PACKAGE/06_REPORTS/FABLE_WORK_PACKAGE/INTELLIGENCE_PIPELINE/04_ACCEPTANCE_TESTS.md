# Eunoia Intelligence Pipeline v1 — Acceptance Tests

**Version:** 1.0  
**Date:** 2026-07-16  
**Scope:** Executable acceptance tests for every focus area of the Intelligence Pipeline. All tests are concrete, runnable, and produce a binary pass/fail.

---

## 1. Test Strategy

- **Unit tests** cover individual extractors, filters, and bridges.
- **Integration tests** cover `scan → extract → propose → validate → context`.
- **Golden tests** compare generated output against `tests/fixtures/expected/`.
- **Property tests** verify immutability, append-only behavior, and reference integrity.
- **CLI tests** run `eunoia` commands in temporary directories.

All tests are authored in `pytest` and stored in `tests/` under `eunoia-platform`.

---

## 2. Foundation and Identity

| ID | Test | Input | Steps | Expected Output |
|----|------|-------|-------|-----------------|
| AT-001 | `test_id_allocator` | None | Allocate 100 `KB-`, 100 `DL-`, 100 `SES-`, 50 `REG-REPO-` IDs | IDs match Charter formats; no collisions; deterministic for same input |
| AT-002 | `test_collision_detection` | Existing `registry/REG-REPO-*.md` | Allocate a new ID for an already-existing registry short name | `identifier-service` raises `IdentityCollisionError` and suggests the next free index |
| AT-003 | `test_repo_identity` | Same repository at `/tmp/repo-a` and `/tmp/repo-b` | Derive identity using git remote URL + local path | Both paths resolve to the same `REG-REPO-...` alias set |
| AT-004 | `test_alias_resolution` | `aliases: ["ai-context-builder", "REG-REPO-AICB"]` | Resolve `ai-context-builder` and `REG-REPO-AICB` to `REG-REPO-AICB-001` | All aliases dereference to the same canonical Registry ID |
| AT-005 | `test_config_migration` | Legacy `ai_context_config.yaml` (version 1.x) | Load with `Settings.load` | `Settings.version == "2.2"`, missing keys injected, deprecation warning logged |
| AT-006 | `test_config_precedence` | Workspace `eunoia-config.yaml`, project `eunoia-config.yaml`, CLI `--config` | Run scanner with all three | CLI value overrides project, project overrides workspace |
| AT-007 | `test_session_record_created` | Any repo path | Run `eunoia scan` | `sessions/SES-YYYY-MM-DD-NNN.md` exists with `status: open`, task, and `proposed_by: AI` |
| AT-008 | `test_resume_from_session_record` | Incomplete session with one failed project | Run `eunoia scan --resume` | Only failed project re-scanned; previous successes reused |

---

## 3. Mission and Vision Extraction

| ID | Test | Input | Steps | Expected Output |
|----|------|-------|-------|-----------------|
| AT-009 | `test_multi_source_mission_vision` | `VISION.md`, `README.md`, `BUSINESS.md` | Run `mission_vision_extractor.extract()` | `KnowledgeContext.mission` and `vision` populated from highest-confidence source |
| AT-010 | `test_mission_vision_confidence` | README with weak mission paragraph, `VISION.md` with explicit mission section | Extract | Mission from `VISION.md` is `HIGH` confidence; fallback from README is `MEDIUM` or `LOW` |
| AT-011 | `test_mission_from_package_json` | `package.json` with `"description": "..."` | Scan Node.js project | Mission/vision populated from `description` if no markdown source exists |
| AT-012 | `test_mission_vision_gap` | Project with no mission/vision documents | Scan | Knowledge gap reported in `KNOWLEDGE_GAPS.md` with `confidence: UNKNOWN` |

---

## 4. Decision Extraction

| ID | Test | Input | Steps | Expected Output |
|----|------|-------|-------|-----------------|
| AT-013 | `test_adr_madr_parsing` | MADR-format ADR: `docs/adr/0001-use-postgresql.md` | Run `hybrid_extractor.extract_decisions()` | `DecisionRecord` with `title`, `decision`, `reason`, `tradeoffs`, `alternatives`, `status: accepted` |
| AT-014 | `test_adr_nygard_parsing` | Nygard-format ADR with `Context`, `Decision`, `Consequences` | Run extractor | Fields mapped correctly; `status` inferred from `Status` line |
| AT-015 | `test_decision_authority_routing` | Tactical decision extracted from `docs/adr/` | Transform via `decision-bridge` | `proposed_authority_tier: tactical` and `confirmed_by` requires `Repository Principal` |
| AT-016 | `test_decision_bridge_transform` | `DecisionRecord` with source ADR | Run `decision-bridge` | Proposed `DL-YYYY-MM-DD-NNNN.md` in `proposals/` with `status: PROPOSED` |
| AT-017 | `test_decision_ratification` | Proposed `DL-...` record | Run `eunoia confirm --id DL-...` | `decisions/DL-...` created with `status: RATIFIED`, `confirmed_by`, `confirmed_at` |
| AT-018 | `test_decision_supersession` | New ADR that supersedes `DL-2026-07-15-0001` | Propose and confirm new decision | New `DL-...` has `replaces: DL-2026-07-15-0001`; old record has `superseded_by` and remains intact |

---

## 5. Entity, Domain Model, and Relationship Extraction

| ID | Test | Input | Steps | Expected Output |
|----|------|-------|-------|-----------------|
| AT-019 | `test_typed_entity_extraction` | `DOMAIN_MODEL.md` with `**Customer**: ...` and `## Entities` | Run `entity_extractor` | Extracted entities have `kind` set to `entity`, `product`, `service`, `role`, `concept`, or `term` |
| AT-020 | `test_entity_canonicalization` | `Customer` entity in `project-a` and `project-b` | Run scan across workspace | One canonical `KB-...` entry with `duplicate-of` references from both projects |
| AT-021 | `test_domain_concept_bridge` | `GLOSSARY.md` with 5 terms | Run `concept-bridge` | 5 `KB-...` proposals with `kind: term`, `description`, and `source` pointer |
| AT-022 | `test_relationship_extraction` | `ARCHITECTURE.md` with `OrderService depends on PaymentService` | Run `relationship_extractor` | `Relationship` with `type: depends-on`, `source: OrderService`, `target: PaymentService`, `evidence` pointer |
| AT-023 | `test_relationship_from_dependencies` | `package.json` lists `lodash` in `dependencies` | Scan Node.js project and another project using `lodash` | `CROSS_PROJECT_MAP.md` contains `shares-tech` relationship between `REG-...` entities |
| AT-024 | `test_relationship_evidence` | Any inferred relationship | Inspect relationship record | Record has `source` pointer to file/line and `confidence` level |

---

## 6. Confidence, Evidence, and References

| ID | Test | Input | Steps | Expected Output |
|----|------|-------|-------|-----------------|
| AT-025 | `test_confidence_mapping` | Extraction from single source vs. multiple sources | Run `confidence.py` mapping | Single-source → `MEDIUM`; ratified or multi-source → `HIGH`; no evidence → `UNKNOWN` |
| AT-026 | `test_evidence_to_reference` | `Evidence(statement="...", source_path="docs/adr/001.md", line_range="12-18")` | Run `evidence-bridge` | `Reference` record for canonical target and `Pointer` with `path`, `line_range`, `commit` |
| AT-027 | `test_pointer_resolution` | `Pointer(path="src/main.py", line_range="10-20")` | Resolve through `reference-service` | Returns original file content and verifies commit hash; broken pointer emits `EVT-...` |
| AT-028 | `test_evidence_index_records` | Scan of project with mission, decisions, glossary | Generate `EVIDENCE_INDEX.md` | Each row has evidence ID, `Reference` or `Pointer` ID, statement, confidence |
| AT-029 | `test_broken_reference_detection` | `KB-...` references `KB-UNKNOWN-000` | Run `reference-service` integrity check | `EVT-...` event with `severity: error` and `audit/REFERENCES.md` entry |
| AT-030 | `test_broken_pointer_detection` | `Pointer(path="docs/adr/missing.md")` | Run pointer integrity | `EVT-...` event; repair proposal `KB-...` created with `deprecated: true` |

---

## 7. Governance, Trust Domain, and Immutability

| ID | Test | Input | Steps | Expected Output |
|----|------|-------|-------|-----------------|
| AT-031 | `test_governance_filter` | ADR, architecture doc, governance doc | Run `governance_filter.apply()` | All outputs have `proposed_authority_tier` and `status: PROPOSED`; no `RATIFIED` |
| AT-032 | `test_ai_participant_metadata` | Any extracted record | Inspect metadata | `agent_role: participant`, `proposed_by: eunoia-context-engine`, `proposed_at` timestamp |
| AT-033 | `test_trust_filter_extraction` | `restricted/` directory marked `trust_domain: internal` | Run `eunoia scan` with `trust_domain: public` | `restricted/` files excluded from `ai-ready` and proposals |
| AT-034 | `test_context_bundle_trust_domain` | `KB-...` records with `trust_domain: internal` and `public` | Run `eunoia context --session SES-... --trust-domain public` | Bundle contains only public records |
| AT-035 | `test_no_overwrite` | Existing `generated/ai-ready/<project>/AI_CONTEXT.md` | Run `eunoia scan` twice | Second run creates `AI_CONTEXT.md` with new version and `supersedes` frontmatter; old version preserved |
| AT-036 | `test_superseded_ai_ready` | Two scans of the same project | Compare `AI_CONTEXT.md` files | New version contains `supersedes: <previous version>`; previous version contains `superseded_by` |
| AT-037 | `test_reject_proposal` | Proposed `KB-...` record | Run `eunoia reject --id KB-... --reason "..."` | `proposals/KB-...` updated to `status: REJECTED` with `reason` preserved; no `RATIFIED` created |

---

## 8. Registry, Validation, and Context Bundle

| ID | Test | Input | Steps | Expected Output |
|----|------|-------|-------|-----------------|
| AT-038 | `test_registry_auto_discovery` | Workspace with 3 git repositories | Run `eunoia scan` | `registry/` contains `REG-REPO-...` for each with `owner`, `lifecycle`, `git_remote` |
| AT-039 | `test_registry_entry_before_reference` | Extracted knowledge referencing `REG-REPO-AICB` | Run extraction and bridge | `registry/REG-REPO-AICB-*.md` exists before `KB-...` records reference it |
| AT-040 | `test_registry_enrichment` | Python project with `pyproject.toml` | Run scan | `REG-REPO-...` contains `tech_stack`, `dependencies`, `package_managers` |
| AT-041 | `test_registry_quality_gate` | Registry proposal missing `owner` | Run `validation-service` | Validation fails; `ERROR` event; proposal not published |
| AT-042 | `test_duplicate_detection` | `Customer` concept in two projects | Run `deduplicator` | One canonical `KB-...` with `duplicate-of` references; second not created as separate KB |
| AT-043 | `test_canonical_object_generation` | Multiple `DomainConcept` with same name | Run `canonical-generator` | `generated/ai-ready/<project>/CANONICAL_OBJECTS.md` lists canonical IDs and aliases |
| AT-044 | `test_validation_blocks_broken_reference` | `KB-...` with `references: [KB-0000-00-00-000]` | Run `validation-service` | Publication blocked; `VALIDATION_REPORT.md` lists broken reference; `ERROR` event emitted |
| AT-045 | `test_validation_passes_complete_proposal` | Complete proposal with valid ID, evidence, trust domain, authority | Run `validation-service` | `VALIDATION_REPORT.md` generated; record allowed to publish/propose |
| AT-046 | `test_context_bundle_schema` | Existing session `SES-...` with KB, DL, REG | Run `eunoia context --session SES-...` | `contexts/CTX-YYYY-MM-DD-NNN.json` passes JSON schema and contains all required sections |
| AT-047 | `test_context_bundle_bounded` | Workspace with 100 KB records | Build bundle with `max_tokens` limit | Bundle size ≤ limit; relevance-ranked; includes `truncated` flag if entries omitted |
| AT-048 | `test_context_service_cli` | Any session ID | Run `eunoia context --session SES-...` | `contexts/CTX-...` file created and returned by CLI; exit code 0 |

---

## 9. End-to-End CLI Acceptance

| ID | Test | Command | Expected Output |
|----|------|---------|-----------------|
| AT-049 | `test_e2e_init` | `eunoia init` in empty temp directory | Creates `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/` |
| AT-050 | `test_e2e_scan` | `eunoia scan /tmp/workspace` | `generated/ai-ready/` generated; `proposals/` populated; `sessions/SES-...` created; `events/EVT-...` appended |
| AT-051 | `test_e2e_propose` | `eunoia propose --from ai-ready` | `proposals/` contains `KB-...` and `DL-...` files with `status: PROPOSED` |
| AT-052 | `test_e2e_confirm` | `eunoia confirm --id KB-2026-07-16-001` | `knowledge/KB-2026-07-16-001.md` created with `status: RATIFIED`, `confirmed_by`, `confirmed_at` |
| AT-053 | `test_e2e_context` | `eunoia context --session SES-2026-07-16-001` | `contexts/CTX-...` generated and valid |
| AT-054 | `test_e2e_review` | `eunoia review` | `reviews/WR-2026-W29.md` (or current week) with health summary and pending proposals |

---

## 10. Test Coverage Targets

| Layer | Target | Measurement |
|-------|--------|-------------|
| `eunoia-domain` / `eunoia-identity` / `eunoia-references` | 90% | `pytest --cov` |
| `eunoia-core` and Core services | 85% | `pytest --cov` |
| `eunoia-context-engine` extractors | 80% | `pytest --cov` |
| Ingestion bridges | 80% | `pytest --cov` |
| CLI end-to-end | Smoke tests | Temporary workspace fixtures |
| Property tests | 100% append-only / immutability | Hypothesis or parametrized tests |

---

## 11. Test Data and Fixtures

- `tests/fixtures/decisions/adr-madr.md`
- `tests/fixtures/decisions/adr-nygard.md`
- `tests/fixtures/decisions/adr-lightweight.md`
- `tests/fixtures/projects/python-project/`
- `tests/fixtures/projects/node-project/`
- `tests/fixtures/projects/empty-project/`
- `tests/fixtures/repositories/duplicates/`
- `tests/fixtures/trust-domain/restricted/`

All fixture repositories are real Git repositories with `git init` and at least one commit so `GitReader` returns metadata.

---

*End of 04_ACCEPTANCE_TESTS.md*
