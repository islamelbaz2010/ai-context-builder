# Migration Guide - AI Context Builder v2.2.0

## Overview

This guide helps you migrate from AI Context Builder v2.0.x to v2.2.0. The v2.2.0 release introduces the **Eunoia EPOS governance pipeline**, a new `eunoia` CLI command group, EPOS workspace support, pre-publish validation, broken reference/pointer audits, canonical object detection, governance health scoring, and plugin loading.

If you only used the legacy `prepare-ai-context` entry point, no migration is required — it continues to work. To take advantage of the new governance features, initialise an EPOS workspace and use the `eunoia` commands described below.

## Summary of Changes

### What's New in v2.2.0
- New `eunoia` CLI command group (`init`, `scan`, `propose`, `confirm`, `reject`, `context`, `review`, `audit`, `canonicalize`, `health`, `plugin`).
- EPOS workspace support (`.eunoia` directory with `proposals/`, `knowledge/`, `decisions/`, `registry/`, `events/`, `sessions/`, `contexts/`, `reviews/`, `audit/`).
- Pre-publish validation pipeline producing `VALIDATION_REPORT.md` and `VALIDATION_PASSED`/`VALIDATION_FAILED` events.
- Broken reference/pointer integrity scan producing `audit/REFERENCES.md`.
- Cross-project duplicate detection and canonical objects producing `CANONICAL_OBJECTS.md`.
- Governance health score report producing `GOVERNANCE_HEALTH_SCORE.md`.
- Weekly review report and human `confirm`/`reject` ratification workflow.
- Eunoia context bundle generation via `eunoia context`.
- Plugin loader and `eunoia plugin list`/`load` for custom detectors, parsers, and generators.

### What's New in v2.1.0
- JSON schema validation for configuration files
- Custom exception hierarchy for better error handling
- Structured JSON logging option for production environments
- Improved error messages with context information
- Fixed deprecation warnings for future Python compatibility

### What's Unchanged
- CLI interface remains identical
- Output file format (ai-ready) unchanged
- Configuration file structure (additions only)
- All existing functionality preserved

## Migrating to the Eunoia EPOS Workflow

### Step 1: Initialise an EPOS workspace

```bash
eunoia init /path/to/workspace
```

This creates `/path/to/workspace/.eunoia` and a default `eunoia-config.yaml`.

### Step 2: Scan and emit proposals

```bash
eunoia scan /path/to/workspace
eunoia propose /path/to/workspace
```

### Step 3: Run governance checks

```bash
eunoia audit /path/to/workspace              # broken references / pointers
eunoia canonicalize /path/to/workspace     # merge duplicate KB records
eunoia health /path/to/workspace           # governance health score
```

### Step 4: Review and ratify

```bash
eunoia review /path/to/workspace
# After human review, ratify or reject proposals:
eunoia confirm KB-2026-07-15-001 --workspace /path/to/workspace/.eunoia
eunoia reject DL-2026-07-15-0001 --reason "superseded" --workspace /path/to/workspace/.eunoia
```

### Step 5: Load custom plugins (optional)

Place plugin `.py` files in `plugins/` and run:

```bash
eunoia plugin list /path/to/workspace
eunoia plugin load /path/to/workspace my_plugin
```

## Generated EPOS Reports

| Report | Command | Location |
|---|---|---|
| `VALIDATION_REPORT.md` | implicit in `audit`, `canonicalize`, `health` | `output_dir/` |
| `audit/REFERENCES.md` | `eunoia audit` | `.eunoia/audit/` |
| `CANONICAL_OBJECTS.md` | `eunoia canonicalize` | `output_dir/` |
| `GOVERNANCE_HEALTH_SCORE.md` | `eunoia health` | `output_dir/` |
| `reviews/WEEKLY_REVIEW-*.md` | `eunoia review` | `.eunoia/reviews/` |

## Migration Steps

### Step 1: Upgrade the Package

```bash
pip install --upgrade ai-context-builder
```

Or if using a development environment:

```bash
pip install -e .
```

### Step 2: Review Configuration (Optional)

The v2.1.0 configuration adds one new optional field. Your existing configuration will continue to work without changes.

To see the new option, generate a fresh config file:

```bash
prepare-ai-context . --generate-config
```

### Step 3: Enable JSON Logging (Optional for Production)

For production environments, you may want to enable JSON logging for better log aggregation:

```yaml
logging:
  level: "INFO"
  file: "./ai_context_builder.log"
  rich_logging: true
  json_logging: true  # New option
```

**Note**: `json_logging` defaults to `false`, so existing behavior is preserved unless explicitly enabled.

### Step 4: Test Your Configuration

The new version validates your configuration against a JSON schema. If your configuration has issues, you'll see detailed error messages:

```bash
prepare-ai-context /path/to/project --config ai_context_config.yaml
```

If you encounter validation errors, the error message will include:
- The specific field that failed validation
- The invalid value
- The expected format

### Step 5: Run Your Workflows

Your existing workflows should work identically:

```bash
# Single project
prepare-ai-context /path/to/project

# Multi-project scan
prepare-ai-context /path/to/workspace

# With resume
prepare-ai-context /path/to/workspace --resume

# Force regeneration
prepare-ai-context /path/to/workspace --force
```

## Configuration Changes

### New Configuration Option

| Section | Option | Type | Default | Description |
|---------|--------|------|---------|-------------|
| `logging` | `json_logging` | boolean | `false` | Enable JSON-formatted log output |

### Example Updated Configuration

```yaml
version: "2.0"

output:
  directory: "./ai-ready"
  generate_zip: true
  generate_company_index: true
  max_file_size_kb: 500
  max_content_files: 30
  include_file_contents: true

scan:
  parallel_workers: 4
  resume: true
  max_project_depth: 5
  ignore_dirs:
    - .git
    - node_modules
  ignore_file_patterns:
    - "*.log"
    - "*.zip"

logging:
  level: "INFO"
  file: "./ai_context_builder.log"
  rich_logging: true
  json_logging: true  # NEW

knowledge:
  enabled: true
  generate_top_knowledge_sources: true
  generate_knowledge_summary: true
  generate_decision_history: true
  generate_domain_model: true
  generate_evidence_index: true
  generate_cross_project_map: true
  max_doc_size_kb: 200
  summary_max_chars: 3000
```

## Error Handling Changes

### New Exception Types

v2.1.0 introduces a custom exception hierarchy. If you catch exceptions in your code, you may want to update:

**Before (v2.0.0):**
```python
try:
    # run ai context builder
except Exception as e:
    print(f"Error: {e}")
```

**After (v2.1.0):**
```python
from ai_context_builder.exceptions import (
    ConfigError,
    ScanError,
    FileSystemError,
    GitError,
    GenerationError,
    ValidationError,
    DependencyParseError,
    KnowledgeExtractionError,
)

try:
    # run ai context builder
except ConfigError as e:
    print(f"Configuration error: {e}")
except ScanError as e:
    print(f"Scan error: {e}")
except FileSystemError as e:
    print(f"File system error: {e}")
except GitError as e:
    print(f"Git error: {e}")
except GenerationError as e:
    print(f"Generation error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

### Enhanced Error Messages

Error messages now include contextual information:

```
Configuration validation failed at 'scan -> parallel_workers': must be >= 1 and <= 32 (path: scan -> parallel_workers, value: 100)
```

## Dependency Changes

### New Dependency

- `jsonschema>=4.17` - Required for configuration validation

This dependency is automatically installed when you upgrade.

## Backward Compatibility

### Fully Compatible

- **CLI Arguments**: All existing CLI options work unchanged
- **Configuration**: Existing config files work without modification
- **Output Format**: ai-ready output format unchanged
- **API**: If using as a library, the public API remains stable

### Validation

Existing configurations are validated but only new fields are optional. Your current config will pass validation unless it contains errors that were previously silently accepted.

## Rollback Plan

If you need to rollback to v2.0.0:

```bash
pip install ai-context-builder==2.0.0
```

**Note**: If you enabled `json_logging`, you'll need to remove that option from your config file before rolling back.

## Testing Your Migration

### 1. Validate Configuration

```bash
# Generate a test config
prepare-ai-context . --generate-config

# Test with your actual config
prepare-ai-context /path/to/test/project --config your_config.yaml
```

### 2. Check Output

Verify that output files are generated correctly:

```bash
ls -la generated/ai-ready/
```

Expected files:
- `AI_CONTEXT.md`
- `PROJECT_SUMMARY.md`
- `FILE_TREE.md`
- `IMPORTANT_FILES.md`
- `DEPENDENCIES.md`
- `TECH_STACK.md`
- `MANIFEST.json`
- V2 knowledge files (if enabled)

### 3. Test JSON Logging (if enabled)

```bash
# Enable JSON logging
# Run a scan
prepare-ai-context /path/to/project

# Check log format
cat ai_context_builder.log | head -5
```

Expected JSON format:
```json
{"timestamp": "2026-07-16T01:00:00.000000Z", "level": "INFO", "logger": "ai_context_builder.cli", "message": "Starting scan", "module": "cli", "function": "main", "line": 42}
```

## Troubleshooting

### Configuration Validation Errors

**Problem**: Configuration validation fails

**Solution**: Check the error message for the specific field and expected format. Compare with a generated config:

```bash
prepare-ai-context . --generate-config
```

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'jsonschema'`

**Solution**: Reinstall the package:

```bash
pip install --upgrade ai-context-builder
```

### Log Format Issues

**Problem**: Logs appear in unexpected format

**Solution**: Check your `json_logging` setting. Set to `false` for traditional text logs.

## Support

For migration assistance:
- Review the [Configuration Reference](../guides/configuration.md)
- Check the [Release Notes](RELEASE_NOTES.md)
- Open an issue on the project repository

## Checklist

- [ ] Upgrade package to v2.1.0
- [ ] Review configuration changes
- [ ] Test with a sample project
- [ ] Verify output files are correct
- [ ] (Optional) Enable JSON logging for production
- [ ] Update error handling code if catching exceptions
- [ ] Run full integration tests
