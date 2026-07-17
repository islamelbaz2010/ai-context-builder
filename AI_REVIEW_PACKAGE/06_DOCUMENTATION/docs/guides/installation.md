# Installation Guide

## Requirements

- Python 3.11 or later
- Git (optional — required for git metadata extraction)

---

## Quick Install (recommended)

```bash
pip install -e .
```

This installs the `prepare-ai-context` command globally in your Python environment.

---

## Development Install

For contributing or running tests:

```bash
# Clone the repo
git clone <repo-url>
cd ai-context-builder

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate      # macOS / Linux
# .venv\Scripts\activate       # Windows

# Install with dev extras
pip install -e ".[dev]"

# Verify
prepare-ai-context --version
```

---

## pipx (isolated tool install)

```bash
pipx install .
# or from PyPI once published:
# pipx install ai-context-builder
```

---

## Verify Installation

```bash
prepare-ai-context --version
# AI Context Builder, version 1.0.0

prepare-ai-context --help
```

---

## Updating

```bash
pip install --upgrade ai-context-builder
# or if installed from source:
git pull && pip install -e .
```

---

## Troubleshooting

### `prepare-ai-context: command not found`

Your Python `bin` / `Scripts` directory is not on `PATH`.  Add it:

```bash
# macOS / Linux — add to ~/.bashrc or ~/.zshrc
export PATH="$(python3 -m site --user-base)/bin:$PATH"
```

### `chardet` not installed

```bash
pip install chardet
```

### GitPython errors

Git operations are optional. If `gitpython` fails, the tool falls back to the `git` CLI automatically. Ensure `git` is installed:

```bash
git --version
```
