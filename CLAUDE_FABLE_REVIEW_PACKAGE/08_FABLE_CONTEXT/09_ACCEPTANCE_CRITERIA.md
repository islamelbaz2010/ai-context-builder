# 09 Acceptance Criteria

Fable's work is complete when all the following criteria are met. Each criterion is binary: pass or fail.

---

## 1. Core Libraries

| # | Criterion | Verification |
|---|-----------|--------------|
| 1.1 | `eunoia-domain` defines `Record`, `Identity`, `Reference`, `Pointer`, `Evidence`, `ConfidenceLevel`, `TrustDomain`, `ContextBundle`, `RegistryEntity`, `Decision`, `KnowledgeEntry`, `SessionRecord`. | Unit tests pass. |
| 1.2 | `eunoia-identity` allocates valid IDs for all type prefixes (`REG-`, `DL-`, `KB-`, `SES-`, `WR-`, `CTX-`, `EVT-`, `AGT-`). | Unit tests pass. |
| 1.3 | `eunoia-identity` rejects invalid or colliding IDs. | Unit tests pass. |
| 1.4 | `eunoia-references` validates references and pointers, detects broken links. | Unit tests pass. |
| 1.5 | `eunoia-trust` enforces visibility and access rules. | Unit tests pass. |
| 1.6 | `eunoia-events` appends events with timestamps and IDs. | Unit tests pass. |
| 1.7 | `eunoia-config` loads, validates, and migrates configuration. | Unit tests pass. |
| 1.8 | `eunoia-context` defines a valid `ContextBundle` schema. | Unit tests pass. |

---

## 2. Core Runtime and Services

| # | Criterion | Verification |
|---|-----------|--------------|
| 2.1 | `eunoia-core` reads and writes EPOS Markdown records. | Integration tests pass. |
| 2.2 | `eunoia-core` enforces immutability: records are appended, never edited. | Integration tests pass. |
| 2.3 | `eunoia-core` supports supersession with full history. | Integration tests pass. |
| 2.4 | `registry-service` can create, retrieve, and update Registry Entities. | Integration tests pass. |
| 2.5 | `decision-log-service` can append and retrieve Decision Log entries. | Integration tests pass. |
| 2.6 | `knowledge-base-service` can append and retrieve Knowledge Base entries. | Integration tests pass. |
| 2.7 | `session-record-service` can create and close Session Records. | Integration tests pass. |
| 2.8 | `trust-domain-service` rejects cross-domain access. | Integration tests pass. |
| 2.9 | `identifier-service` and `reference-service` are available at runtime. | Integration tests pass. |
| 2.10 | `notification-service` can notify the correct authority of pending proposals. | Integration tests pass. |

---

## 3. Context Engine Integration

| # | Criterion | Verification |
|---|-----------|--------------|
| 3.1 | `eunoia-context-engine` (refactored AICB) can be installed and imported. | `pip install` and `import` succeed. |
| 3.2 | `scan-service` returns the same results as `prepare-ai-context` for a test project. | Diff test passes. |
| 3.3 | `extraction-service` extracts knowledge, decisions, concepts, and evidence. | Output files match AICB baseline. |
| 3.4 | `export-service` produces `ai-ready`, `CLAUDE_PROJECT_READY`, and `EunoiaContextBundle` outputs. | Output files are generated and valid. |
| 3.5 | `context-service` builds a context bundle for a given session ID. | Bundle is produced and contains expected sections. |
| 3.6 | `context-service` respects trust domains and relevance criteria. | Bundle excludes records outside the session trust domain. |

---

## 4. Ingestion Bridges

| # | Criterion | Verification |
|---|-----------|--------------|
| 4.1 | `knowledge-bridge` creates Knowledge Base proposals from `KNOWLEDGE_SUMMARY.md`. | Proposed records have correct IDs and evidence. |
| 4.2 | `decision-bridge` creates Decision Log proposals from `DECISION_HISTORY.md`. | Proposed records have correct IDs and evidence. |
| 4.3 | `concept-bridge` creates Registry/Knowledge proposals from `DOMAIN_MODEL.md`. | Proposed records are correct. |
| 4.4 | `evidence-bridge` creates references and evidence from `EVIDENCE_INDEX.md`. | References are valid. |
| 4.5 | `manifest-bridge` creates Registry entries from `MANIFEST.json`. | Registry entries are valid. |
| 4.6 | `portfolio-bridge` updates Registry relationships from `CROSS_PROJECT_MAP.md`. | Relationships are valid. |
| 4.7 | All bridges produce `PROPOSED` status, not `RATIFIED`. | Status field is verified. |

---

## 5. Human Confirmation Workflow

| # | Criterion | Verification |
|---|-----------|--------------|
| 5.1 | Proposed records have a `proposed_by` and `proposed_at` field. | Manual inspection. |
| 5.2 | Confirmation requires the correct authority tier for the record type. | Integration tests pass. |
| 5.3 | Confirmed records are appended as `RATIFIED` with `confirmed_by` and `confirmed_at`. | Integration tests pass. |
| 5.4 | Superseded records retain history and link to their successor. | Integration tests pass. |
| 5.5 | Rejected proposals are recorded as `REJECTED` with reason. | Integration tests pass. |

---

## 6. CLI

| # | Criterion | Verification |
|---|-----------|--------------|
| 6.1 | `eunoia init` creates a workspace with canonical directories. | Run command and inspect output. |
| 6.2 | `eunoia scan <path>` produces AICB outputs and proposals. | Run command and inspect output. |
| 6.3 | `eunoia propose` sends proposals to Core. | Run command and inspect proposal queue. |
| 6.4 | `eunoia confirm --id <ID>` confirms a proposal. | Run command and inspect ratified record. |
| 6.5 | `eunoia context --session <SES-ID>` produces a context bundle. | Run command and inspect bundle. |
| 6.6 | `eunoia review` produces a weekly review summary. | Run command and inspect output. |
| 6.7 | `eunoia --help` works. | Run command. |

---

## 7. Repository Artifacts

| # | Criterion | Verification |
|---|-----------|--------------|
| 7.1 | `00-Eunoia-Portfolio-OS/README.md` exists and is non-empty. | Manual inspection. |
| 7.2 | `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/` contain canonical structure or content. | Manual inspection. |
| 7.3 | `ai_context_config.yaml` is removed or migrated once `eunoia` CLI is functional. | Manual inspection. |
| 7.4 | `automation/build-ai-context.sh` is replaced by `eunoia scan` or removed. | Manual inspection. |

---

## 8. Tests

| # | Criterion | Verification |
|---|-----------|--------------|
| 8.1 | Unit tests pass for all libraries. | `pytest` passes. |
| 8.2 | Integration tests pass for end-to-end flows. | `pytest` passes. |
| 8.3 | Property tests pass for immutability, append-only, and reference integrity. | `pytest` passes. |
| 8.4 | CLI tests pass for all commands. | `pytest` passes. |
| 8.5 | Test coverage is ≥ 80% for Core and Context services. | Coverage report. |

---

## 9. Non-Negotiables

| # | Criterion | Verification |
|---|-----------|--------------|
| 9.1 | No AICB output is canonical without human confirmation. | Inspect proposal/ratification flow. |
| 9.2 | No record is deleted. | Test supersession. |
| 9.3 | No AI ratifies decisions. | Test authority routing. |
| 9.4 | No duplicate scanner/extractor/generator is built. | Code review. |
| 9.5 | No EPOS governance document is edited. | Git diff. |
| 9.6 | Future modules (Memory, Graph, Intelligence, Gateway, Agents, Dashboard, Web UI, SaaS, Marketplace) are not built in Phase 1. | Code review. |

---

## 10. Final Demo

| # | Criterion | Verification |
|---|-----------|--------------|
| 10.1 | The full sequence `init → scan → propose → confirm → context → review` runs in a clean environment and produces all expected outputs. | Run on a temporary workspace. |
| 10.2 | All outputs are recorded in Session and Event logs. | Inspect logs. |

---

**End of 09_ACCEPTANCE_CRITERIA.md**
