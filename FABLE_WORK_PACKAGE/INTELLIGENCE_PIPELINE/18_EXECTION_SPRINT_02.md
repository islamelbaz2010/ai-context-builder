# EXECTION Sprint 02 — Context Engine Hardening

**Sprint ID:** EXECTION_SPRINT_02  
**Theme:** Package and harden AI Context Builder as the `eunoia-context-engine`, extend extraction with EPOS governance, identity, confidence, and evidence, and wire registry auto-discovery and bridges.  
**Version:** 1.0  
**Date:** 2026-07-16  
**Estimated Effort:** ~370h  
**Scope:** Source-code-free planning document only.

---

## 1. Goal

Turn AI Context Builder into a governed platform citizen. By the end of this sprint the context engine must emit `PROPOSED` records with stable EPOS IDs, confidence scores, evidence references, trust-domain tags, and append-only outputs, while the registry service begins to auto-discover repository and project entities.

---

## 2. Sprint Backlog

| ID | Title | Priority | Effort | Dependencies | Acceptance Criteria | Expected Output |
|----|-------|----------|--------|--------------|---------------------|-----------------|
| EXE-017 | `eunoia-context-engine` package refactor | P0 | 30h | EXE-001, EXE-006, EXE-002 | AICB importable as `eunoia_context_engine`; existing `prepare-ai-context` CLI still works; depends on `eunoia-domain`, `eunoia-config`, `eunoia-identity`. | `engines/context-engine/` package. |
| EXE-018 | Governed `eunoia-config` integration with AICB | P0 | 15h | EXE-006, EXE-017 | `eunoia scan` loads governed config and logs effective config as a Session Record; legacy `ai_context_config.yaml` migrated with deprecation warning. | AICB uses governed config loader. |
| EXE-019 | Registry auto-discovery and repository identity | P0 | 30h | EXE-002, EXE-010, EXE-017 | Scan discovers projects and emits `REG-REPO-...`/`REG-PROJECT-...` proposals; identity derived from git remote URL + local path + `REG-` ID; same repo at different paths gets same ID. | `registry/` populated with repository/project proposals. |
| EXE-020 | Chunked file reading and pointer generation | P1 | 25h | EXE-017, EXE-003 | Files > `max_file_size_kb` read in chunks, summarized, not truncated; each chunk carries a `Pointer` (path + line range); evidence references chunks. | `ai-ready` no longer truncates large documents. |
| EXE-021 | Governance-aware extraction layer | P0 | 30h | EXE-017, EXE-004 | Every extracted decision/knowledge entry tagged with proposed EPOS authority tier; AICB never assigns `RATIFIED`; AI agents classified as `participant`. | Extracted records include `proposed_authority_tier`, `proposed_by`, `proposed_at`, `status: PROPOSED`. |
| EXE-022 | EPOS-aligned confidence model and evidence index | P0 | 30h | EXE-001, EXE-003, EXE-017 | `ConfidenceLevel` maps to `High/Medium/Low/Unknown` with explicit rules; every `KnowledgeContext` field has an `Evidence` entry; evidence emitted as `Reference`/`Pointer` records. | `EVIDENCE_INDEX.md` with evidence IDs and `references/` records. |
| EXE-023 | Hybrid decision / mission / vision extractor | P0 | 50h | EXE-017, EXE-021 | ADR parser handles MADR, Nygard, and lightweight decision-log formats; mission/vision extracted from explicit sections, frontmatter, fallback paragraph; optional LLM stage governed. | `KnowledgeContext.mission`, `vision`, `decisions[]` with source spans. |
| EXE-024 | Multi-source mission and vision extraction | P0 | 30h | EXE-023 | Mission/vision merged from `VISION.md`, `README.md`, `BUSINESS.md`, governance docs, and `package.json`/`pyproject.toml` description; highest-confidence source kept; missing values reported as knowledge gaps. | `KnowledgeContext.mission`/`vision` with evidence per source. |
| EXE-025 | Typed entity extraction and canonicalization | P1 | 35h | EXE-017, EXE-002, EXE-010 | Entities typed `entity|product|service|role|concept|term`; canonicalized against existing Registry/KB; ambiguous entities flagged `LOW` confidence. | `DOMAIN_MODEL.md` with typed, canonicalized entities. |
| EXE-026 | Trust-domain filtering for extraction and context | P1 | 25h | EXE-004, EXE-017, EXE-014 | AICB filters files, records, and context bundle content by trust domain; proposals include `trust_domain` field; context service rejects cross-domain records. | `ai-ready` and bundles respect `trust_domain`. |
| EXE-027 | Append-only output and immutable ai-ready artifacts | P1 | 25h | EXE-007, EXE-017 | AICB never overwrites an existing `ai-ready` file; new versions written with `supersedes` frontmatter; old versions preserved and marked `superseded_by`. | Versioned `ai-ready` with history. |
| EXE-028 | `knowledge-bridge` ingestion bridge | P1 | 20h | EXE-012, EXE-021, EXE-022 | Transforms `KnowledgeContext` entries into `proposals/knowledge/KB-...` records with evidence and authority tier; never `RATIFIED`. | `proposals/knowledge/KB-...` files. |
| EXE-031 | `evidence-bridge` ingestion bridge | P1 | 25h | EXE-003, EXE-009, EXE-022 | Converts `Evidence` to `Reference` (canonical target) or `Pointer` (file path + line range + commit); writes `references/` and `EVIDENCE_INDEX.md`. | Resolvable evidence records. |

---

## 3. Sprint Acceptance Criteria

1. `pip install -e engines/context-engine` succeeds and `import eunoia_context_engine` works.
2. `eunoia scan /tmp/fixture_workspace` creates `generated/ai-ready/`, `sessions/SES-...`, `registry/REG-REPO-...` proposals, and `events/EVT-...`.
3. Extracted records contain `proposed_authority_tier`, `status: PROPOSED`, `proposed_by: eunoia-context-engine`, and `proposed_at`.
4. No extracted record has `status: RATIFIED`.
5. `EVIDENCE_INDEX.md` links every major `KnowledgeContext` field to a `Reference` or `Pointer`.
6. Files larger than the configured `max_file_size_kb` are represented by chunks with line-range `Pointer`s.
7. Running `eunoia scan` twice on the same project produces a new `AI_CONTEXT.md` with `supersedes` and preserves the previous version.
8. `knowledge-bridge` and `evidence-bridge` emit only `PROPOSED` proposals in the correct directory.

---

## 4. Definition of Done

- All P0 tasks in this sprint are implemented, tested, and integrated with Sprint 1 Core services.
- Golden tests pass for ADR MADR, Nygard, and lightweight formats.
- No AICB generator is reimplemented; only governance, identity, evidence, trust, and append-only behavior are added.
- Bridges produce only `PROPOSED` records; no Core record is created without human confirmation.

---

*End of 18_EXECTION_SPRINT_02.md*
