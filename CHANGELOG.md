# Changelog

## [1.0.0] — 2026-07-17

Official production release of AI Context Builder.

### Sprint 1 — Foundation

- Project discovery across Python, JS/TS, Go, Rust, Java, Ruby, PHP, and more.
- Filesystem scanning, git metadata extraction, and dependency manifest parsing.
- Core domain/application/infrastructure architecture.
- Initial CLI (`prepare-ai-context`) with parallel workers and resume support.
- Generator modules for `AI_CONTEXT.md`, `PROJECT_SUMMARY.md`, `FILE_TREE.md`, `IMPORTANT_FILES.md`, `DEPENDENCIES.md`, `TECH_STACK.md`, and `MANIFEST.json`.

### Sprint 2 — Context Engine Hardening

- Knowledge context extraction and document classification.
- EPOS governance proposal flow: `eunoia init`, `scan`, `propose`, `audit`, `canonicalize`, `health`, `review`.
- Canonical object service and cross-project duplicate detection.
- Decision history generation and evidence indexing.
- Workspace health scoring and pre-publish validation.

### Hardening

- Resolved all `ruff` lint violations and re-formatted the source tree with `black`.
- Corrected `mypy` errors across 11 files, including union type annotations, `PathSpec` generics, and return-type issues.
- Added `src/ai_context_builder/py.typed` for typed package consumers.
- Relocated `config_schema.json` into `src/ai_context_builder/config/` with updated `package-data`.
- Fixed JSON logging timestamp bug (invalid microsecond suffix).
- Made framework ordering deterministic in `AI_CONTEXT.md`, `PROJECT_SUMMARY.md`, `MANIFEST.json`, and `COMPANY_INDEX.md`.
- Regenerated regression baselines under `tests/golden_outputs/`.
- Updated `.github/workflows/ci.yml` to enforce the full quality gate matrix.

### Production Patch

- **SYSTEM_MAP improvements**: better Module Map directory labels, richer Business Flow descriptions with route hints and handler names, and named Domain Entity extraction from schema/model files.
- **SOURCE_INDEX noise reduction**: skip common temporary/archive directories, better directory annotations, authority-flagged document index, and retrieval pointers.
- **PROJECT_BRIEF paragraph shortening**: convert long purpose and architecture paragraphs into concise confidence-labeled bullets.

### Major Improvements

- Parallel scanning with configurable worker pool.
- Resume support for interrupted scans.
- Rich CLI with coloured output and summary tables.
- YAML-driven configuration for ignore patterns, output paths, and workers.
- 20+ languages, 40+ frameworks, and 15+ package managers detected.
- Fully typed domain model with `mypy` clean source.
- 609 tests covering detectors, generators, orchestration, and services.

### Breaking Changes

- Package version unified at `1.0.0` across `pyproject.toml` and `src/ai_context_builder/__init__.py`.
- Obsolete generated output archives and review packages removed from the repository; generated content is now produced on demand in `AI_READY/` and `CLAUDE_PROJECT_READY/` (gitignored).
- Legacy top-level `RELEASE_NOTES_v1.0.md` and duplicate project reports superseded by this `CHANGELOG.md`.

### Known Limitations

- Code analysis is heuristic-based; deep semantic parsing is not performed.
- Large repositories are truncated to configured token budgets.
- Secret and credential detection relies on existing ignore patterns; always review generated packages before sharing.
- Persistent identity allocator is serialized at the `ProjectProposalBridge` level. It is safe for the current call graph, but an instance-level lock should be added if called concurrently outside the bridge.
- No enforced test coverage threshold in CI; `pytest-cov` is available as a dev dependency.
- Container, PyPI, and Homebrew distribution automation are out of scope for this source release.
