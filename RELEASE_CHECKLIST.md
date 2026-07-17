# Release Checklist — AI Context Builder v1.0.0

**Version:** `1.0.0`  
**Date:** 2026-07-17

## Quality Gates

- [x] Tests — `pytest tests -q` passes (609 passed)
- [x] Lint — `ruff check src/ai_context_builder tests scripts` clean
- [x] Format — `black --check src/ai_context_builder tests scripts` clean
- [x] Type check — `mypy src/ai_context_builder` clean
- [x] Regression — `python scripts/run_regression.py --workers 2` (baseline maintained)
- [x] CI workflow — `.github/workflows/ci.yml` configured

## Documentation

- [x] `README.md` updated with overview, features, architecture, installation, quick start, usage, example output, requirements, limitations, contributing, roadmap, and license
- [x] `CHANGELOG.md` created with sprint summaries, hardening, production patch, improvements, breaking changes, and known limitations
- [x] `PRODUCTION_AUDIT.md` generated
- [x] `CLEANUP_REPORT.md` generated
- [x] `BACKUP.md` generated

## Repository

- [x] Working tree clean (non-shipping artifacts removed)
- [x] No temporary files, debug logs, or stale generated outputs in tracked tree
- [x] No duplicated external project documentation
- [x] Source code, tests, benchmarks, scripts, and canonical docs preserved
- [x] Version bumped to `1.0.0` in `pyproject.toml` and `src/ai_context_builder/__init__.py`

## License

- [x] MIT license declared in `pyproject.toml` and `README.md`

## Release Status

**Production Ready.** The only remaining manual step is to add a remote and push/tag.
