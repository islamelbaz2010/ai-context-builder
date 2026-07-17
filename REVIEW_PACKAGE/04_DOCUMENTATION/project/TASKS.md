# Tasks

## Completed

- [x] Project scaffolding and directory structure
- [x] `pyproject.toml` with all dependencies and entry point
- [x] `Makefile` for development commands
- [x] Default `ai_context_config.yaml`
- [x] Domain entities (Project, TechStack, GitInfo, FileInfo, etc.)
- [x] Abstract interfaces (ports)
- [x] YAML-backed Settings with typed dataclasses
- [x] FileSystemReader — project discovery + file walking + ignore rules
- [x] GitReader — GitPython + CLI subprocess fallback
- [x] Archiver — ZIP creation
- [x] LanguageDetector — extension counting + manifest boosts
- [x] FrameworkDetector — config files + dependency scanning
- [x] PackageManagerDetector — lockfile + manifest analysis
- [x] DocumentationDetector — README, CHANGELOG, architecture docs, API specs
- [x] DependencyParser — package.json, requirements.txt, Pipfile, pyproject.toml, go.mod, Cargo.toml, Gemfile, composer.json, pubspec.yaml, pom.xml
- [x] AI_CONTEXT.md generator
- [x] PROJECT_SUMMARY.md generator
- [x] FILE_TREE.md generator
- [x] IMPORTANT_FILES.md generator
- [x] DEPENDENCIES.md generator
- [x] TECH_STACK.md generator
- [x] MANIFEST.json generator
- [x] COMPANY_INDEX.md generator
- [x] ProjectScanner (single-project orchestration)
- [x] Orchestrator (multi-project, parallel, resume)
- [x] CLI (`prepare-ai-context`) with Click + Rich
- [x] Unit tests — detectors, generators, filesystem, scanner
- [x] docs/installation.md
- [x] docs/usage.md
- [x] docs/configuration.md
- [x] README.md
- [x] PROJECT_SPEC.md

## Backlog / Future

- [ ] Per-project config overrides (`ai_context_config.yaml` inside a project)
- [ ] GitHub / GitLab API integration (fetch PR descriptions, issues)
- [ ] LLM-powered project description generation
- [ ] HTML output format
- [ ] Watch mode (re-scan on file changes)
- [ ] PyPI publication (`pip install ai-context-builder`)
- [ ] Homebrew formula
- [ ] Plugin system for custom detectors/generators
- [ ] Web UI for browsing ai-ready output
