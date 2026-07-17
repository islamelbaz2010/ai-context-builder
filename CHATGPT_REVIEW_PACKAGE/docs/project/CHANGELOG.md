# Changelog

All notable changes to AI Context Builder will be documented in this file.

## [2.2.0] - 2026-07-16

### Added
- Eunoia CLI command group: `eunoia init`, `scan`, `propose`, `confirm`, `reject`, `context`, `review`, `audit`, `canonicalize`, `health`, and `plugin`.
- EPOS workspace support with `.eunoia` directory layout.
- Pre-publish validation pipeline (`PrepublishPipeline`) producing `VALIDATION_REPORT.md` and `VALIDATION_PASSED`/`VALIDATION_FAILED` events.
- Broken reference / pointer integrity audit (`ReferenceIntegrityService`) producing `audit/REFERENCES.md` and repair proposals.
- Cross-project duplicate detection and canonical object merging (`CanonicalObjectService`) producing `CANONICAL_OBJECTS.md`.
- Governance health score report (`GovernanceHealthScoreService`) producing `GOVERNANCE_HEALTH_SCORE.md`.
- Plugin loader and `PluginRegistry` for custom detectors, parsers, and generators.
- `ReviewService` weekly review report for pending, ratified, rejected, and superseded records.
- `ContextBundleService` and `eunoia context` for bounded, session-scoped context packages.
- `ConfirmationService` and `eunoia confirm`/`reject` for human ratification workflows.

### Changed
- `prepare-ai-context` is now exposed as `eunoia scan` in addition to the legacy entry point.
- Identity validation now accepts mixed-case registry IDs.

## [2.1.0] - 2026-07-16

### Added
- JSON schema validation for configuration files
- Custom exception hierarchy for better error handling
- Structured JSON logging option for production environments
- Configuration validation with detailed error messages
- `json_logging` option in logging configuration

### Changed
- Fixed deprecation warnings by replacing `datetime.utcnow()` with `datetime.now(timezone.utc)`
- Improved error messages with context information
- Enhanced configuration loading with schema validation
- Updated test suite to filter external library warnings

### Fixed
- Eliminated 9885 test warnings by adding pytest warning filters
- Fixed timezone handling for datetime operations
- Improved configuration error handling with proper exception types

### Security
- Added jsonschema dependency for configuration validation
- Improved input validation to prevent configuration errors

## [2.0.0] - Previous Release

### Added
- V2 knowledge extraction system
- Knowledge document detection and classification
- Decision history generation
- Domain model extraction
- Evidence index generation
- Cross-project mapping
- Knowledge summary generation
- Top knowledge sources identification

### Changed
- Enhanced documentation detection with V2 knowledge categories
- Improved AI_CONTEXT.md with knowledge integration
- Updated project scanning to include knowledge extraction

### Fixed
- Resume logic with schema version validation
- V2 output file validation

## [1.0.0] - Initial Release

### Added
- Project discovery across multiple languages
- Language, framework, and package manager detection
- Dependency parsing for multiple ecosystems
- Git metadata extraction
- Documentation detection
- Output generation (AI_CONTEXT.md, PROJECT_SUMMARY.md, FILE_TREE.md, etc.)
- Company index generation
- ZIP archive creation
- Parallel scanning with configurable workers
- Resume support for interrupted scans
- YAML configuration
- Rich CLI with progress bars
