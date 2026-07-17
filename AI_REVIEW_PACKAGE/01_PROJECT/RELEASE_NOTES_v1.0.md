# Release Notes — AI Context Builder Production Ready v1.0

**Release:** Production Ready v1.0  
**Package version:** `2.2.0`  
**Release date:** 2026-07-16  
**Repository:** `ai-context-builder`

---

## Summary

This release certifies the `ai-context-builder` source package as production-ready. The release contains no new features; it hardens the existing codebase by closing all P0 quality, packaging, and observability blockers identified during the production-readiness audit.

---

## Quality Gates (all passing)

| Gate | Result |
|---|---|
| `pytest tests -q --tb=short` | ✅ 615 passed |
| `ruff check src/ai_context_builder tests` | ✅ clean |
| `black --check src/ai_context_builder tests` | ✅ clean |
| `mypy src/ai_context_builder` | ✅ clean (64 source files) |
| `python scripts/run_regression.py --workers 2` | ✅ 10/10 corpora pass |
| `prepare-ai-context --version` / `eunoia --version` | ✅ 2.2.0 |

---

## Fixes and Improvements

### Code quality and type safety

- Resolved all `ruff` lint violations (~222 original errors), including `UP007` union type annotations, `E741` ambiguous variable names, import ordering, and related diagnostics.
- Re-formatted 46 files with `black` so the entire source tree is canonical.
- Corrected 23 `mypy` errors across 11 files:
  - Added missing `Optional` imports / converted to PEP 604 `X | None` unions.
  - Added proper generic type parameters for `pathspec.PathSpec`.
  - Fixed return-type `Any` issues in `Settings._load_schema` and `Settings.to_yaml`.
  - Fixed enum/loop-variable type conflicts in `evidence_index_generator.py`, `cross_project_map_generator.py`, and `package_manager_detector.py`.
  - Fixed unused `type: ignore` and `str | bytes` decode handling in `git_reader.py`.
  - Improved type annotations in `project_proposal_bridge.py` and `domain/interfaces.py`.

### Packaging and configuration

- Created the missing `src/ai_context_builder/py.typed` marker so consumers can rely on PEP 561 typed packaging.
- Moved the canonical `config_schema.json` into `src/ai_context_builder/config/` and removed the stale root copy from the git index; `package-data` was updated accordingly.
- Verified `Settings.load()` works with the relocated schema and legacy config migration path.

### Observability

- Fixed the JSON logging timestamp bug: logs previously emitted invalid values such as `2026-07-16T18:54:35.fZ`. They now emit valid ISO-8601 UTC timestamps with microseconds (e.g. `2026-07-16T16:19:41.713034Z`).

### Deterministic output

- Fixed non-deterministic framework ordering in generated `AI_CONTEXT.md`, `PROJECT_SUMMARY.md`, `MANIFEST.json`, and `COMPANY_INDEX.md`. Frameworks are now sorted by their display value, making golden-output regression tests stable across runs.

### Regression baselines

- Regenerated all golden outputs under `tests/golden_outputs/` for the following intended EPOS-alignment changes:
  - `## EPOS Proposal Metadata` header in `AI_CONTEXT.md`.
  - `PTR-YYYY-MM-DD-NNN` evidence column in `EVIDENCE_INDEX.md`.
  - `ConfidenceLevel.SPECULATIVE` replacing `Unknown` in knowledge summaries.
  - `"trust_domain": "public"` in `MANIFEST.json`.

### CI/CD

- Updated `.github/workflows/ci.yml` to enforce the full quality gate matrix:
  1. `ruff check src/ai_context_builder tests`
  2. `black --check src/ai_context_builder tests`
  3. `mypy src/ai_context_builder`
  4. `pytest tests -v --tb=short`
  5. `python scripts/run_regression.py --workers 2`
  6. benchmarks
  7. `python scripts/ci_summary.py`

---

## Known Limitations and Accepted Risks

The following items are documented and accepted for v1.0:

- **P1 — Persistent identity allocator intrinsic locking:** the allocator is currently serialized at the `ProjectProposalBridge` level. This is safe for the current call graph; an instance-level lock should be added if the allocator is ever called concurrently outside the bridge.
- **P2 — Test coverage reporting:** no coverage threshold is enforced in CI; `pytest-cov` is available as a dev dependency.
- **P2 — Security hardening:** no dedicated path-traversal guard or secret-pattern skip list is implemented beyond `PathSpec` ignore rules.
- **P2 — Version label:** the package version is `2.2.0`; this release is certified as "Production Ready v1.0". Internal version surfaces are consistent; the release tag should be `v2.2.0` or documented equivalently.
- **P3 — Distribution packaging:** Docker, Homebrew, and PyPI release automation are out of scope for this source release.

---

## Installation and Upgrade

Install or upgrade from source:

```bash
pip install -e ".[dev]"
```

Run the full quality gate locally:

```bash
python3 -m ruff check src/ai_context_builder tests
python3 -m black --check src/ai_context_builder tests
python3 -m mypy src/ai_context_builder
python3 -m pytest tests -q --tb=short
python3 scripts/run_regression.py --workers 2
```

---

## References

- `FINAL_RELEASE_BLOCKERS.md` — full audit classification and resolution status.
- `FINAL_PRODUCTION_CERTIFICATION.md` — formal production certification.
- `FINAL_EXECUTIVE_SUMMARY.md` — executive summary of audit outcomes.
