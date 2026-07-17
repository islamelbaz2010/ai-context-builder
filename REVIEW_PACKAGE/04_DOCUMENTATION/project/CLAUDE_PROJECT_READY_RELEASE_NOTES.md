# Release Notes — CLAUDE_PROJECT_READY Export

## Summary

Added a new export profile, `CLAUDE_PROJECT_READY`, optimized for loading into Claude Projects. It produces 10 concise, high-value knowledge artifacts with minimal duplication and explicit confidence markers.

## New Output

When enabled, the following files are written to the configured `claude_project_ready_directory` (default: `./CLAUDE_PROJECT_READY`):

1. `MASTER_CONTEXT.md` — Workspace summary and document usage guide.
2. `COMPANY_OVERVIEW.md` — Mission, vision, business areas, and portfolio snapshot.
3. `PROJECT_REGISTRY.md` — Project inventory with language, frameworks, and health.
4. `DOCUMENT_REGISTRY.md` — Knowledge document index with importance and confidence.
5. `DECISION_REGISTRY.md` — Architecture and design decisions.
6. `CROSS_PROJECT_MAP.md` — Project relationships and shared dependencies.
7. `KNOWLEDGE_GAPS.md` — Missing documentation and recommended priorities.
8. `SESSION_BOOTSTRAP.md` — Copy-paste prompt block for new Claude sessions.
9. `UPLOAD_ORDER.md` — Recommended order for uploading into a Claude Project.
10. `PROJECT_HEALTH.md` — Health score and indicators per project.

## Configuration

Enable in `ai_context_config.yaml`:

```yaml
output:
  generate_claude_project_ready: true
  claude_project_ready_directory: "./CLAUDE_PROJECT_READY"
```

`ai-ready` output is unchanged and continues to be generated.

## Backward Compatibility

- Fully backward compatible.
- `generate_claude_project_ready` defaults to `false`.
- No existing files or CLI behavior changed.

## Testing

- 200 tests passing, including 6 new tests for `CLAUDE_PROJECT_READY`.
- No regressions.

## Implementation Notes

- New export is an additional profile; it does not replace `ai-ready`.
- Documents are concise and avoid duplication with existing `ai-ready` output.
- Confidence markers are included where appropriate.
