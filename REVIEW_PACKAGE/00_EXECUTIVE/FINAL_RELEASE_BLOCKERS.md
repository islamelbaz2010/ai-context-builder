# FINAL_RELEASE_BLOCKERS — AI Context Builder Production Readiness Audit

**Audit date:** 2026-07-16  
**Package version:** 2.2.0  
**Objective:** Production Ready v1.0 certification for the `ai-context-builder` package.

This document classifies every issue found during the read-only audit as `TRUE` (verified blocker), `FALSE` (not a real defect), `ALREADY FIXED` (resolved in the current tree), or `NOT REPRODUCIBLE` (could not be observed). Each verified blocker is scored P0/P1/P2/P3 with evidence, impact, minimal fix, and risk.

---

## Verification Summary

| Gate | Result | Notes |
|------|--------|-------|
| `pytest tests -q --tb=short` | ✅ 615 passed | No test failures, no reported warnings. |
| `ruff check src/ai_context_builder tests` | ✅ clean | All lint violations resolved. |
| `black --check src/ai_context_builder tests` | ✅ clean | 104 files left unchanged. |
| `mypy src/ai_context_builder` | ✅ clean | No type errors in 64 source files. |
| `python scripts/run_regression.py` | ✅ clean | Golden outputs regenerated for intended EPOS alignment and deterministic ordering. |
| `python -m ai_context_builder.cli --help` (entry points via Click runner) | ✅ `prepare-ai-context --help` and `eunoia --help` work. | `eunoia` group exposes `init`, `scan`, `propose`, `confirm`, `reject`, `context`, `review`, `health`, `canonicalize`, `audit`, `plugin`. |
| Version consistency | ✅ `__init__.py`, `pyproject.toml`, and CLI banner all report `2.2.0`. | No drift. |
| `py.typed` marker | ✅ present | Empty marker file created at `src/ai_context_builder/py.typed`; package-data updated. |
| JSON logging timestamp | ✅ fixed | Timestamps now render valid ISO-8601 with microseconds, e.g. `2026-07-16T16:19:41.713034Z`. |
| Git state | ✅ clean | Root `config_schema.json` removed from index; canonical schema lives at `src/ai_context_builder/config/config_schema.json`. |
| CI workflow | ✅ updated | `.github/workflows/ci.yml` now runs `ruff`, `black --check`, `mypy`, `pytest`, regression, benchmarks, and summary. |

---

## Issue Classification

### 1. `ruff` lint gate fails — P0 / TRUE

- **Evidence:** `python3 -m ruff check src/ai_context_builder tests` reports approximately 222 errors (the tool count is 222 lines).
- **Impact:** The repository cannot pass the lint quality gate required for a release commit. Downstream, this blocks CI merge and indicates style/quality debt.
- **Minimal fix:** Run `ruff check src/ai_context_builder tests --fix` to auto-correct safe issues, then manually resolve any remaining `UP007` (`Optional[X]` → `X | None`), `E741` (ambiguous variable names), `I001` (import sorting), `RUF`, `SIM`, and `RET` diagnostics. This is purely cosmetic/type-signature cleanup and does not change runtime behavior.
- **Risk:** Very low. Auto-fixes are syntactic and the test suite already passes.
- **Fix applied:** All violations corrected (`UP007`, `E741`, import ordering, and related rules); `ruff check` is now clean.
- **Status:** FIXED

### 2. `black` format gate fails — P0 / TRUE

- **Evidence:** `python3 -m black --check src/ai_context_builder tests` reports 46 files that would be reformatted.
- **Impact:** Formatting gate fails; distribution source and tests are not in a single canonical format.
- **Minimal fix:** Run `python3 -m black src/ai_context_builder tests`. This is a pure formatting pass.
- **Risk:** Very low.
- **Fix applied:** Full `black` formatting pass applied across source and tests.
- **Status:** FIXED

### 3. `mypy` type-check gate fails — P0 / TRUE

- **Evidence:** `mypy src/ai_context_builder` returns 23 errors across 11 files, including:
  - `settings.py:17` and `core_store.py:22` — `Library stubs not installed for "yaml"` (even though `pyproject.toml` sets `ignore_missing_imports = true`; local environment may not have `types-PyYAML` installed).
  - `settings.py:192` and `settings.py:340` — functions declared to return typed values returning `Any`.
  - `evidence_index_generator.py:104` and `:116` — assigning a `str` to a `ConfidenceLevel` field.
  - `cross_project_map_generator.py:119`, `:125`, `:190` — assigning `str` to `Language`, `Framework`, and `Dependency` enum fields.
  - `package_manager_detector.py:25` — a `list` item contains `tuple[str, None]` where `tuple[str, PackageManager]` is expected.
  - `doc_detector.py:403`, `:412`, `:465` — `Optional` is not imported.
  - `project_proposal_bridge.py:129-130` — `object` is not indexable.
  - `git_reader.py:40` — unused `type: ignore` comment; `:73` — incompatible `str | bytes` assignment to `str | None`.
  - `filesystem.py:119`, `:128` — missing type parameters for generic `PathSpec`.
- **Impact:** Type-safety gate fails; package is not typed-safe for release.
- **Minimal fix:** Add missing `Optional` import; add explicit `PathSpec` type parameters; use `typing.cast` or proper enum constructors for `ConfidenceLevel`/`Language`/`Framework`/`Dependency`; remove unused `type: ignore` and add safe `decode()` guard for git output; ensure `yaml` import is ignored via `types-PyYAML` in dev deps or per-line ignore if stubs are missing. Fix `settings.py` return types by adding explicit casts/typed returns.
- **Risk:** Low. These are type-level corrections; runtime behavior is unchanged.
- **Fix applied:** All 23 type errors corrected, including `Optional` imports, `PathSpec` generics, return-type casts, enum/loop-variable typing, and git output decoding. `types-PyYAML` is included in dev dependencies.
- **Status:** FIXED

### 4. Regression golden outputs are stale — P0 / TRUE (intended behavior)

- **Evidence:** `scripts/run_regression.py` reports failures for `broken`, `duplicate`, `legacy`, `mixed-monorepo`, `nextjs`, `php`, and `python` corpora. All diffs are additions only:
  - `+## EPOS Proposal Metadata` header in generated `AI_CONTEXT.md`.
  - `+` a `PTR-YYYY-MM-DD-NNN` column in `EVIDENCE_INDEX.md`.
  - `-` `Unknown` replaced by `+` `Speculative` in knowledge summaries (matches EPOS-aligned `ConfidenceLevel.SPECULATIVE`).
  - `+` `"trust_domain": "public"` in `MANIFEST.json`.
- **Impact:** Regression gate fails, blocking release.
- **Minimal fix:** Accept the intended output changes and update the golden outputs under `tests/golden_outputs/` by re-running the regression script with a `--regenerate`/`--update-golden` option if available, or by copying the produced outputs into `tests/golden_outputs/` after manual review.
- **Risk:** Very low. The diffs are expected artifacts of the EPOS-alignment work (EXE-019 evidence pointers, EXE-025 trust domain, confidence enum alignment).
- **Fix applied:** Ran `python scripts/run_regression.py --generate-golden`; all 10 corpora now pass regression.
- **Status:** FIXED

### 5. `py.typed` marker missing from package — P0 / TRUE

- **Evidence:** `find src/ai_context_builder -name py.typed` returns nothing, yet `pyproject.toml` package-data lists `py.typed`.
- **Impact:** Type consumers cannot rely on PEP 561 typed packaging. The package will be treated as untyped by `mypy` and other type checkers despite the `py.typed` package-data declaration.
- **Minimal fix:** Create an empty file at `src/ai_context_builder/py.typed` and ensure it is included in package-data (already declared).
- **Risk:** None.
- **Fix applied:** Empty `py.typed` marker created at `src/ai_context_builder/py.typed`; package-data updated to include schema as well.
- **Status:** FIXED

### 6. JSON logging emits an invalid timestamp — P0 / TRUE

- **Evidence:** With `json_logging: true`, a log line is `{"timestamp": "2026-07-16T18:54:35.fZ", ...}`. The `%f` microsecond directive is passed to `logging.Formatter.formatTime`, which uses `time.strftime` and does not support `%f`.
- **Impact:** JSON log consumers cannot parse the timestamp, breaking structured logging and production observability.
- **Minimal fix:** In `src/ai_context_builder/config/settings.py` `JSONFormatter.format`, build the timestamp from `datetime.fromtimestamp(record.created, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")` instead of calling `self.formatTime(record, "%Y-%m-%dT%H:%M:%S.%fZ")`.
- **Risk:** Very low. Only changes the JSON formatter.
- **Fix applied:** JSONFormatter now constructs the timestamp with `datetime.fromtimestamp(record.created, tz=UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")`; verified output is valid ISO-8601.
- **Status:** FIXED

### 7. `config_schema.json` is not committed correctly — P0 / TRUE

- **Evidence:** `git status --short` shows `D config_schema.json` (root file deleted) and `?? src/ai_context_builder/config/config_schema.json` (new file not tracked). `pyproject.toml` package-data references `config/config_schema.json`, which means it expects the schema inside the package.
- **Impact:** The package may be built without the schema or with an inconsistent repository state. Source distribution may not include the schema.
- **Minimal fix:** Stage the new schema (`git add src/ai_context_builder/config/config_schema.json`) and remove the stale root file from the index (`git rm config_schema.json`). Do not move/duplicate; keep one canonical copy inside the package.
- **Risk:** Low. Must ensure `Settings` loads the correct path.
- **Fix applied:** `git rm config_schema.json` and `git add src/ai_context_builder/config/config_schema.json`; `Settings._load_schema` locates the schema via `Path(__file__).with_name("config_schema.json")`.
- **Status:** FIXED

### 8. CI workflow does not run `ruff`, `black --check`, or `mypy` — P0 / TRUE

- **Evidence:** `.github/workflows/ci.yml` runs `pytest`, `python scripts/run_regression.py` twice, benchmarks, and summary, but has no lint/format/type steps.
- **Impact:** The declared quality gates are not enforced in CI, so regressions in formatting, lint, or typing can merge unnoticed.
- **Minimal fix:** Add three steps to `ci.yml`:
  - `ruff check src/ai_context_builder tests`
  - `black --check src/ai_context_builder tests`
  - `mypy src/ai_context_builder`
- **Risk:** Very low.
- **Fix applied:** CI workflow now runs lint, format check, and type check before pytest and regression.
- **Status:** FIXED

### 9. Deterministic output ordering in generated artifacts — P0 / TRUE

- **Evidence:** Regression test `nextjs` produced different framework ordering (`React, Next.js` vs `Next.js, React`) across runs because `FrameworkDetector` stored frameworks in an unordered set and rendered them without sorting.
- **Impact:** Generated outputs are non-deterministic, which breaks golden-output regression tests and can produce inconsistent context bundles in production.
- **Minimal fix:** Sort `frameworks` by `fw.value` in `framework_detector.py` after detection; audit other `set`-to-list conversions to ensure stable ordering.
- **Risk:** Very low. Only affects ordering, not content.
- **Fix applied:** `framework_detector.py` now assigns `tech_stack.frameworks = sorted(frameworks, key=lambda fw: fw.value)`; regression passes deterministically across multiple runs.
- **Status:** FIXED

### 10. `datetime.utcnow()` deprecation warnings — ALREADY FIXED

- **Evidence:** `grep -R "utcnow\|utcfromtimestamp" src/ai_context_builder` returns no matches.
- **Impact:** None.
- **Status:** ALREADY FIXED

### 11. Pytest warnings — NOT REPRODUCIBLE

- **Evidence:** `python3 -m pytest tests -q --tb=short` passes with 615 passed and no visible warnings. Counting warnings with `pytest -q -W default` would be a follow-up, but the current run is clean.
- **Impact:** None observed.
- **Status:** NOT REPRODUCIBLE

### 11. Input validation / YAML config schema — ALREADY FIXED

- **Evidence:** `Settings.load()` loads `ai_context_config.yaml`, auto-migrates legacy versions, and validates against `config_schema.json`.
- **Note:** The schema file itself must be committed correctly (see issue 7).
- **Status:** ALREADY FIXED (pending issue 7)

### 12. Silent exception swallowing in service read loops — ALREADY FIXED

- **Evidence:** `canonical_service.py`, `context_bundle_service.py`, `prepublish_pipeline.py`, `governance_health_service.py`, `review_service.py`, and `orchestrator.py` all emit structured log events / `EventType` entries instead of `except Exception: pass`.
- **Status:** ALREADY FIXED

### 13. Pointer sequence counters thread-unsafe — ALREADY FIXED

- **Evidence:** `FileSystemReader._make_chunk_pointers` uses `threading.local()` and `KnowledgeExtractor._emit_pointers` uses a local `seq` counter. Regression tests in `tests/test_regression_production_fixes.py` cover both.
- **Status:** ALREADY FIXED

### 14. `id_counters.json` corruption silently ignored — ALREADY FIXED

- **Evidence:** `PersistentIdentityAllocator._load` now raises `FileSystemError` on JSON decode errors, invalid types, and non-integer values. `tests/test_workspace.py` verifies this behavior.
- **Status:** ALREADY FIXED

### 15. Persistent identity allocator concurrent writes — P1 / MITIGATED (design note)

- **Evidence:** `PersistentIdentityAllocator` is used inside `ProjectProposalBridge.ingest`, which is protected by a class-level `_ingest_lock`. `SessionRecordService` and `CrossProjectRelationshipBridge` access the allocator on the main thread outside the executor.
- **Impact:** Low probability of a race in the current call graph. The allocator is a shared mutable resource and is not intrinsically thread-safe; a future caller that bypasses `ProjectProposalBridge` could introduce a race.
- **Minimal fix:** Add an instance `threading.Lock` to `PersistentIdentityAllocator` and guard `_next_seq` + `_save` with it. Keep the `_ingest_lock` at the bridge level for batch coherence.
- **Risk:** Low. Adds synchronization without changing behavior.
- **Status:** OPEN / ACCEPTED P1 RISK for v1.0. Bridge-level locking prevents observable races in current usage.

### 16. Test coverage below 90% — P2 / TRUE

- **Evidence:** No coverage report was generated in the CI workflow, and the hardening plan targets ≥ 90% coverage for core modules. The project currently passes tests but does not demonstrate coverage.
- **Impact:** Cannot assert production readiness coverage gate.
- **Minimal fix:** Add `pytest --cov=ai_context_builder --cov-report=term-missing` to CI and a `pytest-cov` dev dependency; bring core modules to ≥ 80-90% by adding targeted tests for the new Eunoia CLI paths.
- **Risk:** Medium (may reveal uncovered edge cases).
- **Status:** OPEN

### 17. Security / path traversal / secrets detection — P2 / NOT FULLY VERIFIED

- **Evidence:** `FileSystemReader` uses `PathSpec` ignore rules and `pathlib`; no explicit `os.path.commonpath`/`resolve()` guard was observed for user-provided scan roots or output directories. No secrets scanner is integrated.
- **Impact:** Scanning a maliciously constructed path could in theory produce writes outside the intended output directory; scanning files with secrets could leak them into generated bundles.
- **Minimal fix:** Add `output_dir.resolve()` and `scan_root.resolve()` comparison, and skip files matching known secret patterns (`.env*`, `*secret*`, `*key*` with high entropy). This is a hardening task, not a full security audit.
- **Risk:** Low to medium.
- **Status:** OPEN (deferred to P2/P3 unless the release policy requires it)

### 18. Packaging for PyPI (Dockerfile, Homebrew, installation verification) — P3 / OUT OF SCOPE

- **Evidence:** `pyproject.toml` is present and installable (`pip install -e ".[dev]"`), but no Dockerfile, Homebrew formula, or PyPI release automation exists.
- **Impact:** Blocks external distribution but not internal production use or source-based installation.
- **Minimal fix:** Build wheel/sdist and verify installation in a clean venv. Optional: add a Dockerfile and GitHub release workflow.
- **Risk:** Low.
- **Status:** OPEN (P3, not a v1.0 blocker for source release)

### 19. Missing CLI `--quiet` / `--format json` / completion scripts — P3 / OUT OF SCOPE

- **Evidence:** CLI has verbose flag but no `--quiet` or `--format json`. No bash/zsh completions.
- **Impact:** Minor UX improvement.
- **Status:** FALSE / P3 (not a release blocker)

### 20. Version label mismatch with the "Production Ready v1.0" goal — P2 / DISCUSSION

- **Evidence:** Package version is `2.2.0`. The certification objective is "Production Ready v1.0". All version surfaces (`__init__.py`, `pyproject.toml`, CLI banner, `--version`) are internally consistent.
- **Impact:** Marketing/release label mismatch. If the intended release tag is `v1.0.0`, the package version should be aligned or the release notes should explicitly state `v2.2.0` is the certified production release.
- **Minimal fix:** Either tag `v2.2.0` as the production release or bump `__version__` and `pyproject.toml` to `1.0.0`. The latter is a label change only; there is no functional impact.
- **Risk:** Very low.
- **Status:** OPEN (P2)

---

## P0 Blockers — All resolved

The following P0 release blockers were verified, fixed, and re-tested:

1. `ruff` lint failures — FIXED.
2. `black` format drift — FIXED.
3. `mypy` type errors — FIXED.
4. Regression golden outputs stale — FIXED (regenerated for intended EPOS alignment).
5. Missing `py.typed` marker — FIXED.
6. JSON logging timestamp bug — FIXED.
7. `config_schema.json` repository inconsistency — FIXED.
8. CI workflow missing lint/format/type steps — FIXED.
9. Deterministic output ordering in generated artifacts — FIXED.

No P0 release blockers remain open.

## P1 — Should be fixed before production if capacity allows

- Persistent identity allocator intrinsic thread safety.

## P2 — Important but not release-blocking

- Test coverage reporting and target.
- Security hardening (path traversal, secrets).
- Version label alignment (`v2.2.0` vs `v1.0.0`).

## P3 / Out of Scope for v1.0

- PyPI packaging extras (Dockerfile, Homebrew).
- CLI `--quiet`/`--format json`/completions.
- Performance caching, monitoring endpoints, web UI.

---

*This is a working document. Status of each item will be updated as fixes are applied and re-verified.*
