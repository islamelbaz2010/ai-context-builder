# Duplicate Implementation Check

**Rule:** none of the remaining work may duplicate EPOS, `ai-context-builder`, existing services, existing generators, or existing infrastructure.  
**Method:** every remaining backlog item (B-01 to B-15) was cross-checked against the actual code files listed below.

## Existing components that are NOT duplicated

| Component | Existing file(s) | Why it should not be rebuilt |
|-----------|------------------|------------------------------|
| **EPOS identity model** | `src/ai_context_builder/domain/identity.py` | `IdentityAllocator` + `PersistentIdentityAllocator` generate all EPOS ID prefixes (`KB-`, `DL-`, `REG-`, `SES-`, `CTX-`, `EVT-`, `PTR-`, `AGT-`). Reuse for all new `CTX-` and `REL-` records. |
| **EPOS reference/pointer model** | `src/ai_context_builder/domain/references.py` | `Pointer`, `Reference`, and `ReferenceResolver` already model provenance and resolution. Reuse for evidence bridge and integrity scan. |
| **Trust domain enforcement** | `src/ai_context_builder/domain/trust.py`, `src/ai_context_builder/application/services/trust_domain_service.py` | `TrustFilter` and `TrustDomainService` already implement public < internal < confidential < restricted filtering. Reuse for context bundle and validation. |
| **Event logging** | `src/ai_context_builder/domain/events.py` | `EventLogger` is thread-safe and append-only; `EventType.RECORD_RATIFIED`, `RECORD_REJECTED`, `POINTER_BROKEN`, `VALIDATION_FAILED` already exist. Reuse for confirmation, validation, and integrity flows. |
| **Core record store + validation gate** | `src/ai_context_builder/infrastructure/core_store.py` | `CoreRecordStore` writes and routes Markdown/YAML frontmatter records to `proposals/`, `sessions/`, `knowledge/`, `decisions/`, `registry/`, `contexts/`; `ValidationGate` validates ID/status/trust/authority. Reuse for all proposal writes. |
| **Knowledge base service** | `src/ai_context_builder/application/services/knowledge_base_service.py` | Already creates `proposals/knowledge/KB-...` records, supports `mark_canonical`, and validates through `ValidationGate`. Do not build a separate KB bridge implementation. |
| **Decision log service** | `src/ai_context_builder/application/services/decision_log_service.py` | Already creates `proposals/decisions/DL-...` records and supersedes decisions. Do not build a separate DL bridge implementation. |
| **Registry service** | `src/ai_context_builder/application/services/registry_service.py` | Already creates `proposals/registry/REG-...` records. Do not build a separate registry bridge implementation. |
| **Session record service** | `src/ai_context_builder/application/services/session_record_service.py` | Already opens/closes `SES-...` records. Reuse for context bundle lifecycle. |
| **Notification service** | `src/ai_context_builder/application/services/notification_service.py` | Already bridges `EventLogger` to human-readable governance notifications. Reuse for confirmation/rejection/validation events. |
| **Knowledge extraction** | `src/ai_context_builder/application/knowledge/extractor.py` | `KnowledgeExtractor` extracts mission/vision/business/architecture/priorities/risks/decisions/concepts and canonicalizes concepts. Reuse via bridge adapter. |
| **AI-ready generators** | `src/ai_context_builder/application/generators/*.py` | `ContextGenerator`, `KnowledgeSummaryGenerator`, `DecisionHistoryGenerator`, `DomainModelGenerator`, `EvidenceIndexGenerator`, `CrossProjectMapGenerator`, `ClaudeProjectReadyGenerator` already produce Markdown. Reuse for reports, not rebuild. |
| **Project scanning** | `src/ai_context_builder/application/scanner.py`, `src/ai_context_builder/infrastructure/filesystem.py`, `src/ai_context_builder/infrastructure/git_reader.py` | Already discover projects, read files, chunk large files, and emit `PTR-...` records. Reuse; do not reimplement. |
| **Orchestration** | `src/ai_context_builder/application/orchestrator.py` | Already coordinates scan → generate → archive. Reuse by adding proposal/bridge steps. |
| **Settings / config** | `src/ai_context_builder/config/settings.py` | Already loads `eunoia-config.yaml`, migrates legacy configs, validates against schema, and exposes `WorkspaceConfig` (trust domain, eunoia root, authority tier). Reuse for all new config options. |
| **CLI framework** | `src/ai_context_builder/cli.py` | `eunoia` click group and `prepare-ai-context` already exist. Add subcommands; do not create a new CLI entry point. |
| **Compatibility shim** | `src/eunoia_context_engine/__init__.py` | Already provides `import eunoia_context_engine`. Do not create a second shim. |

## Proposed / remaining work and its duplication risk

| Backlog item | Risk of duplication | Mitigation |
|--------------|---------------------|------------|
| **B-01** Trust-aware, immutable `AI_READY` output | Low | Extends `Orchestrator` output phase only; `TrustFilter` and `ValidationGate` are reused. No second file writer is introduced. |
| **B-02** Ingestion bridge pipeline | Low | Is an adapter module that calls `KnowledgeBaseService`, `DecisionLogService`, and `RegistryService` methods. No new record-store semantics. |
| **B-03** Manifest / registry bridge wiring | Low | Reuses `ProjectScanner._emit_registry_proposal`; only adds CLI dependency injection. |
| **B-04** Cross-project relationship bridge | Low | Reuses `CrossProjectMapGenerator` calculations and only adds `RegistryService.propose` calls for `REL-...` records. |
| **B-05** Evidence bridge | Low | Reuses `EvidenceIndexGenerator` / `ReferenceResolver`; no new evidence model. |
| **B-06** Context bundle service | Low | Reuses existing `ContextBundle` dataclass, `TrustDomainService`, `SessionRecordService`, and `CoreRecordStore`. |
| **B-07** Human confirmation workflow | Low | Reuses `KnowledgeBaseService`, `DecisionLogService`, `NotificationService`, `EventLogger`. Adds only CLI and state transition logic. |
| **B-08** `eunoia propose` / `review` CLI | Low | Reuses `Orchestrator` and all bridge services. No new CLI entry point. |
| **B-09** Pre-publish validation pipeline | Low | Reuses `ValidationGate` and `ReferenceResolver`. Adds orchestration/report layer. |
| **B-10** Broken reference / pointer integrity scan | Low | Reuses `ReferenceResolver` and `EventLogger` and adds a report generator. |
| **B-11** Duplicate detection & canonical objects | Low | Reuses `KnowledgeExtractor._canonicalize_concepts`; extends deduplication cross-project. |
| **B-12** Governance Health Score | Low | Reuses `ClaudeProjectReadyGenerator._health_score` as the scoring foundation; adds EPOS report emission. |
| **B-13** Plugin loader | Medium | Must not reimplement Python entry-point discovery; should use `importlib.metadata` and a `plugins/` directory convention, then delegate to `ProjectScanner`/`Orchestrator` extension points. |
| **B-14** Tests | Low | Extends existing `tests/` suite; no new test framework. |
| **B-15** Documentation | Low | Adds developer docs without rewriting EPOS canon or duplicating `README.md` content. |

## Eliminated / out-of-scope items

| Original task | Disposition | Rationale |
|---------------|-------------|-----------|
| **EXE-042** EPOS repository architecture population and README | **REMOVED** | This task describes creating content inside an external `00-Eunoia-Portfolio-OS` EPOS repository. Fable is explicitly forbidden from authoring or editing EPOS governance documents (`00_READ_FIRST.md`, `02_NON_NEGOTIABLE_RULES.md`). The `ai-context-builder` repo already contains its own canonical architecture docs under `docs/architecture/`. Building an EPOS repo here would be a parallel implementation of the external EPOS canon. |

## Conclusion

- **No remaining backlog item requires rebuilding any existing service, generator, or infrastructure component.**
- The only potential overlap is the plugin loader (B-13), which must be implemented as a thin discovery layer over standard Python mechanisms and must plug into the existing `Orchestrator`/`ProjectScanner` extension points rather than reimplementing them.
- All bridge work should be expressed as adapters that call existing services; no second `CoreRecordStore`, `KnowledgeBaseService`, `ValidationGate`, or `EventLogger` should be created.
