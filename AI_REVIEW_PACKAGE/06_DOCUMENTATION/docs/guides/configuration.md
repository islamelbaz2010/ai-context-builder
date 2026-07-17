# Configuration Reference

AI Context Builder is configured via a YAML file.  By default it looks for:

1. `<scan_root>/ai_context_config.yaml`
2. `./ai_context_config.yaml` (current working directory)

Generate a starter file with:

```bash
prepare-ai-context . --generate-config
```

---

## Full Schema

```yaml
version: "1.0"

# ─── Output ──────────────────────────────────────────────────────────────────
output:
  # Where to write the ai-ready folder
  directory: "./ai-ready"

  # Create context.zip for each project
  generate_zip: true

  # Create COMPANY_INDEX.md at the root of ai-ready
  generate_company_index: true

  # Maximum size of a file to embed its content (KB)
  max_file_size_kb: 500

  # Maximum number of files to embed in IMPORTANT_FILES.md
  max_content_files: 30

  # Whether to embed file contents (set false for tree-only output)
  include_file_contents: true


# ─── Scan ─────────────────────────────────────────────────────────────────────
scan:
  # Number of parallel worker threads
  parallel_workers: 4

  # Resume an interrupted scan automatically
  resume: true

  # Maximum directory depth when discovering project roots
  max_project_depth: 5

  # Directories to ignore completely
  ignore_dirs:
    - .git
    - node_modules
    - .next
    - dist
    - build
    - coverage
    - vendor
    - tmp
    - cache
    - logs
    - __pycache__
    - .pytest_cache
    - venv
    - .venv

  # File patterns to ignore (gitignore-style wildcards)
  ignore_file_patterns:
    - "*.log"
    - "*.zip"
    - "*.tar.gz"
    - "*.sqlite"
    - "*.db"
    - "*.pyc"
    - ".DS_Store"
    - ".env"
    - ".env.*"


# ─── Logging ─────────────────────────────────────────────────────────────────
logging:
  # Log level: DEBUG | INFO | WARNING | ERROR
  level: "INFO"

  # Log file path (null to disable file logging)
  file: "./ai_context_builder.log"

  # Use Rich-styled log output
  rich_logging: true
```

---

## Configuration Options

### `output.directory`

Where all generated files land.  Supports `~` expansion and relative paths.

```yaml
output:
  directory: "~/Desktop/ai-ready"
```

### `scan.parallel_workers`

Higher = faster for large repositories but more RAM.  Recommended: `CPU count / 2` to `CPU count`.

```yaml
scan:
  parallel_workers: 8
```

### `scan.ignore_dirs`

Merged with built-in defaults.  Add any proprietary directories:

```yaml
scan:
  ignore_dirs:
    - .my-company-cache
    - generated
    - proto-generated
```

### `scan.ignore_file_patterns`

Gitignore-style.  Applied to file paths relative to each project root:

```yaml
scan:
  ignore_file_patterns:
    - "*.log"
    - "secrets/**"
    - "*.key"
    - "credentials.json"
```

### `output.max_file_size_kb`

Files larger than this are listed in IMPORTANT_FILES.md but their content is not embedded.

### `output.max_content_files`

Limits the number of files with embedded content in IMPORTANT_FILES.md.  Set to `0` to list files without content.

---

## Per-Project Config Override

Place an `ai_context_config.yaml` inside a specific project directory to apply overrides only to that project (future feature — on roadmap).
