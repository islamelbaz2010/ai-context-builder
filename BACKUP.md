# Backup and Archive Recommendations — AI Context Builder v1.0.0

**Version:** `1.0.0`  
**Date:** 2026-07-17

## 1. Local ZIP Archive

Create a reproducible source archive from the clean working tree:

```bash
git archive --format=zip --prefix=ai-context-builder-1.0.0/ -o ai-context-builder-1.0.0.zip HEAD
```

This captures the exact source, tests, docs, and scripts that pass the v1.0.0 quality gates.

## 2. GitHub Release

After pushing the tag, create a GitHub release from `v1.0.0`:

1. Go to **Releases > Draft a new release**.
2. Choose tag `v1.0.0`.
3. Title: `AI Context Builder v1.0.0`.
4. Attach `ai-context-builder-1.0.0.zip` or let GitHub auto-generate source archives.
5. Paste the highlights from `CHANGELOG.md` into the release notes.

## 3. Repository Archive

For long-term preservation, archive the repository on an external drive or cloud storage:

```bash
# Full bare mirror (includes full git history)
git clone --mirror /path/to/ai-context-builder ai-context-builder-1.0.0.git
tar czvf ai-context-builder-1.0.0.git.tar.gz ai-context-builder-1.0.0.git
```

## 4. Verification Checksum

Generate a checksum for the release archive:

```bash
shasum -a 256 ai-context-builder-1.0.0.zip > ai-context-builder-1.0.0.zip.sha256
```

Store the `.sha256` file alongside the archive for integrity verification.

## 5. What Not to Archive

Do not include the following in the release archive:

- `.venv/`
- `.mypy_cache/`, `.pytest_cache/`, `.ruff_cache/`
- `__pycache__/`
- `*.pyc`, `*.pyo`
- `AI_READY/`, `CLAUDE_PROJECT_READY/` (runtime output directories)
- `ai_context_builder.log`
- Local IDE directories (`.claude/`, `.vscode/`, `.idea/`)

`git archive` automatically respects `.gitignore` and the git index, so it will exclude these.
