# Release Notes - AI Context Builder v2.1.0

## Overview

AI Context Builder v2.1.0 is a production hardening release focused on stability, error handling, and operational readiness. This release introduces configuration validation, structured logging, and improved error handling while maintaining full backward compatibility with v2.0.0.

## Key Improvements

### 1. Configuration Validation
- **JSON Schema Validation**: All configuration files are now validated against a JSON schema before use
- **Detailed Error Messages**: Configuration errors now include the exact path and value that caused validation failure
- **Early Failure**: Invalid configurations are detected immediately with clear, actionable error messages

### 2. Enhanced Error Handling
- **Custom Exception Hierarchy**: New exception classes for different error types (ConfigError, ScanError, FileSystemError, GitError, GenerationError, ValidationError, DependencyParseError, KnowledgeExtractionError)
- **Context-Rich Errors**: Exceptions include contextual information to aid debugging
- **Better Error Messages**: Improved error messages with specific guidance for resolution

### 3. Structured Logging
- **JSON Logging Option**: New `json_logging` configuration option for production environments
- **Structured Log Format**: JSON logs include timestamp, level, logger, message, module, function, line number, and exception details
- **Production Ready**: JSON logs are machine-parseable for log aggregation systems

### 4. Deprecation Fixes
- **Timezone-Aware Datetime**: Replaced deprecated `datetime.utcnow()` with `datetime.now(timezone.utc)`
- **Future-Proof**: Code is now compatible with Python 3.14+ and future versions

### 5. Test Suite Improvements
- **Zero Warnings**: Test suite now runs without warnings (filtered external library warnings)
- **Clean CI**: Improved CI/CD experience with clean test output

## Breaking Changes

**None** - This release maintains full backward compatibility with v2.0.0.

## Migration Guide

### From v2.0.0 to v2.1.0

No migration required. Simply upgrade the package:

```bash
pip install --upgrade ai-context-builder
```

### New Configuration Option

If you want to enable JSON logging, add to your `ai_context_config.yaml`:

```yaml
logging:
  json_logging: true
```

## Dependency Changes

### Added
- `jsonschema>=4.17` - For configuration validation

### Updated
- No dependency removals or major version updates

## Compatibility

- **Python**: 3.11+
- **Previous Versions**: Fully compatible with v2.0.0 configurations and output formats
- **CLI**: All existing CLI options remain unchanged
- **Output Format**: ai-ready format unchanged

## Testing

- **Test Coverage**: 194 tests passing
- **Test Warnings**: 0 (external warnings filtered)
- **Test Duration**: ~1.8 seconds

## Known Issues

None

## Upgrade Recommendations

1. **Review Configuration**: Run with `--generate-config` to see the new `json_logging` option
2. **Enable JSON Logging**: For production environments, enable `json_logging: true` for better log aggregation
3. **Monitor Errors**: New exception hierarchy provides better error context for monitoring systems

## Support

For issues or questions:
- Review the [Configuration Reference](../guides/configuration.md)
- Check the [Migration Guide](MIGRATION_GUIDE.md)
- Open an issue on the project repository

## Acknowledgments

This release focuses on production hardening based on internal platform requirements. Special thanks to the team for feedback on error handling and logging needs.
