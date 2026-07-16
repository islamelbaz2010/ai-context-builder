# Usage Guide

## Basic Usage

```bash
prepare-ai-context ~/Documents/Projects
```

Scans every project under `~/Documents/Projects` and writes output to `./generated/ai-ready/`.

---

## Command Reference

### Legacy Entry Point

```
prepare-ai-context [OPTIONS] ROOT_PATH

Arguments:
  ROOT_PATH   Directory to scan for projects  [required]

Options:
  -c, --config PATH          YAML config file path
  -o, --output PATH          Output directory (overrides config)
  -w, --workers INTEGER      Parallel workers (1–32, default: 4)
  --resume / --no-resume     Resume a previous scan (default: --resume)
  -v, --verbose              Enable debug logging
  --dry-run                  Discover projects but don't write output
  --generate-config          Write default ai_context_config.yaml and exit
  --version                  Show version and exit
  --help                     Show this message and exit
```

### Eunoia Governance CLI

`eunoia` is the new EPOS governance command group. `eunoia scan` is an alias for `prepare-ai-context`.

```
eunoia [COMMAND] [OPTIONS] [PROJECT_ROOT]

Commands:
  init [ROOT] [--eunoia-root NAME] [--no-config]
       Create a `.eunoia` workspace in ROOT.

  scan [ROOT] [OPTIONS]
       Alias for prepare-ai-context. Scan projects and emit proposals.

  propose [ROOT] [--output PATH]
       Run the proposal pipeline and emit KB/DL/REG records.

  confirm <record_id> [--workspace PATH]
       Ratify a PROPOSED record.

  reject <record_id> --reason TEXT [--workspace PATH]
       Reject a PROPOSED record.

  context [ROOT] --session SES-... --task TEXT
       Generate an EunoiaContextBundle for a session.

  review [ROOT]
       Generate a weekly review report.

  audit [ROOT] [--project-source PATH]
       Scan for broken references and pointers.

  canonicalize [ROOT] [--output PATH]
       Detect cross-project duplicates and produce canonical objects.

  health [ROOT] [--output PATH]
       Compute the governance health score.

  plugin list [ROOT] [--plugins-dir PATH]
       List discovered plugin .py files.

  plugin load [ROOT] <plugin_name> [--plugins-dir PATH]
       Load a plugin and register its detectors/generators.
```

---

## Common Examples

### Initialise a workspace

```bash
eunoia init ~/Documents/Projects
# Creates ~/Documents/Projects/.eunoia and eunoia-config.yaml
```

### Scan and emit proposals

```bash
eunoia scan ~/Documents/Projects
eunoia propose ~/Documents/Projects
```

### Run governance checks

```bash
eunoia audit ~/Documents/Projects              # reports broken references/pointers
eunoia canonicalize ~/Documents/Projects       # merges duplicate KB records
eunoia health ~/Documents/Projects             # governance health score report
```

### Review and confirm

```bash
eunoia review ~/Documents/Projects
eunoia confirm KB-2026-07-15-001 --workspace ~/Documents/Projects/.eunoia
```

### Scan a single workspace

```bash
prepare-ai-context ~/Documents/Projects
```

### Custom output directory

```bash
prepare-ai-context ~/Projects --output ~/Desktop/ai-ready
```

### Faster scan with more workers

```bash
prepare-ai-context ~/Projects --workers 8
```

### Use a custom config file

```bash
prepare-ai-context ~/Projects --config ./my_config.yaml
```

### Fresh scan (ignore previous resume state)

```bash
prepare-ai-context ~/Projects --no-resume
```

### Preview without writing files

```bash
prepare-ai-context ~/Projects --dry-run
```

### Generate a default config to customise

```bash
prepare-ai-context . --generate-config
# Writes ai_context_config.yaml
```

---

## Output Structure

After scanning, the `generated/ai-ready/` folder contains:

```
generated/ai-ready/
├── COMPANY_INDEX.md              ← master index of all projects
├── my-project/
│   ├── AI_CONTEXT.md             ← primary AI prompt document
│   ├── PROJECT_SUMMARY.md        ← human-readable narrative
│   ├── FILE_TREE.md              ← directory tree
│   ├── IMPORTANT_FILES.md        ← key files with contents
│   ├── DEPENDENCIES.md           ← all dependencies in tables
│   ├── TECH_STACK.md             ← framework/language breakdown
│   └── MANIFEST.json             ← machine-readable descriptor
├── my-project_context.zip        ← archive of the above
├── another-project/
│   └── …
└── .ai_context_state.json        ← resume state (internal)
```

---

## Resume Support

If a scan is interrupted (Ctrl+C, system sleep, etc.), re-running the same command resumes automatically:

```bash
# First run — 100 projects, interrupted at 40
prepare-ai-context ~/Projects

# Second run — picks up at project 41
prepare-ai-context ~/Projects
```

To force a fresh start:

```bash
prepare-ai-context ~/Projects --no-resume
```

---

## Environment Variables

| Variable | Description |
| --- | --- |
| `AI_CONTEXT_CONFIG` | Path to YAML config (equivalent to `--config`) |

---

## Using AI_CONTEXT.md with LLMs

The generated `AI_CONTEXT.md` is designed to be pasted directly into any LLM context window.  Example prompts:

```
<paste AI_CONTEXT.md contents>

Q: What is the main purpose of this project?
Q: How do I run the development server?
Q: Explain the authentication flow.
Q: What tests exist and how do I run them?
```

Or reference MANIFEST.json for programmatic use:

```python
import json
manifest = json.loads(open("generated/ai-ready/my-project/MANIFEST.json").read())
print(manifest["tech_stack"]["primary_language"])
```
