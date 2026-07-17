# 08 Expected Outputs

This is the complete list of what Fable must produce by the end of Phase 1. No code is required in this package; this is the specification of deliverables.

---

## 1. Source Code Repositories / Workspaces

| # | Output | Location | Notes |
|---|--------|----------|-------|
| 1 | `eunoia-platform` workspace | `~/Documents/Projects/eunoia-platform/` (recommended) or equivalent | Contains all new libraries, services, CLI, and tests. |
| 2 | `eunoia` CLI package | `cli/eunoia/` in `eunoia-platform` | Entry point for all platform commands. |
| 3 | Shared libraries | `libs/eunoia-domain/`, `eunoia-identity/`, `eunoia-references/`, `eunoia-trust/`, `eunoia-events/`, `eunoia-config/`, `eunoia-context/` | Reusable packages used by all modules. |
| 4 | Core runtime | `core/eunoia-core/` in `eunoia-platform` | Reads, validates, writes, appends EPOS records. |
| 5 | Core services | `services/identifier-service/`, `reference-service/`, `registry-service/`, `decision-log-service/`, `knowledge-base-service/`, `session-record-service/`, `trust-domain-service/`, `notification-service/` | Runtime APIs for Core capabilities. |
| 6 | Context services | `services/context-service/`, `scan-service/`, `extraction-service/`, `export-service/` | Runtime APIs for Context Engine. |
| 7 | Ingestion bridges | `bridges/` or `services/bridges/` | AICB outputs → EPOS proposals. |
| 8 | Refactored AICB package | `engines/context-engine/` or published as `eunoia-context-engine` | AICB using `eunoia-domain` and `eunoia-config`. |

---

## 2. CLI Commands

The `eunoia` CLI must support these commands in Phase 1:

| Command | Purpose |
|---------|---------|
| `eunoia init` | Create a new Eunoia workspace with canonical directories. |
| `eunoia scan <path>` | Scan a directory and produce AICB outputs + Core proposals. |
| `eunoia propose <path>` | Propose AICB-extracted records to Core. |
| `eunoia confirm --id <ID>` | Confirm a proposed record at the correct authority tier. |
| `eunoia context --session <SES-ID>` | Generate a context bundle for a session. |
| `eunoia review` | Generate weekly review summary. |
| `eunoia --help` | Show available commands and options. |

---

## 3. Data Formats

| # | Output | Format | Notes |
|---|--------|--------|-------|
| 9 | `EunoiaContextBundle` | JSON/Markdown | Standard task-scoped context bundle. |
| 10 | Proposed records | Markdown + frontmatter | Staged in Core proposal queue. |
| 11 | Ratified records | Markdown + frontmatter | Appended to Core. |
| 12 | Session records | Markdown | `sessions/SES-YYYY-MM-DD-NNN.md` |
| 13 | Event log | Append-only JSON/CSV | `events/EVT-...` or `events.log` |
| 14 | Registry entries | Markdown | `registry/REG-...` |
| 15 | Knowledge base entries | Markdown | `knowledge/KB-...` |
| 16 | Decision log entries | Markdown | `decisions/DL-...` |

---

## 4. Repository Artifacts

| # | Output | Location | Notes |
|---|--------|----------|-------|
| 17 | `README.md` | `00-Eunoia-Portfolio-OS/README.md` | Project orientation for EPOS. |
| 18 | `architecture/` populated | `00-Eunoia-Portfolio-OS/architecture/` | Already contains final architecture. |
| 19 | `docs/` structure | `00-Eunoia-Portfolio-OS/docs/` | Platform documentation skeleton. |
| 20 | `registry/` structure | `00-Eunoia-Portfolio-OS/registry/` | Registry entries. |
| 21 | `portfolio/` structure | `00-Eunoia-Portfolio-OS/portfolio/` | Portfolio entities. |
| 22 | `projects/` structure | `00-Eunoia-Portfolio-OS/projects/` | Project entities. |
| 23 | `sessions/` structure | `00-Eunoia-Portfolio-OS/sessions/` | Session records. |
| 24 | `templates/` structure | `00-Eunoia-Portfolio-OS/templates/` | Templates. |
| 25 | `docs/` in `eunoia-platform` | `eunoia-platform/docs/` | Developer and API docs. |

---

## 5. Tests

| # | Output | Type | Notes |
|---|--------|------|-------|
| 26 | Unit tests | Per library/service | Cover core logic, identity, references, trust, events, config. |
| 27 | Integration tests | `tests/integration/` | End-to-end scan → propose → confirm → context flow. |
| 28 | Property tests | `core/` | Immutability, append-only, supersession, reference integrity. |
| 29 | CLI tests | `tests/cli/` | Command-line smoke tests. |
| 30 | Plugin contract tests | `tests/plugins/` | Plugin loading and API compliance. |

---

## 6. Documentation

| # | Output | Location | Notes |
|---|--------|----------|-------|
| 31 | `README.md` per library/service | `libs/*/README.md`, `services/*/README.md` | Usage and API. |
| 32 | `CONTRIBUTING.md` | `eunoia-platform/CONTRIBUTING.md` | Development conventions. |
| 33 | `ARCHITECTURE.md` | `eunoia-platform/ARCHITECTURE.md` | High-level architecture of the workspace. |
| 34 | API docs | `docs/api/` | Internal/REST API documentation. |
| 35 | Migration guide | `docs/migration.md` | How to migrate `ai_context_config.yaml` and `automation/build-ai-context.sh`. |

---

## 7. Workspace Configuration

| # | Output | Location | Notes |
|---|--------|----------|-------|
| 36 | `pyproject.toml` | `eunoia-platform/pyproject.toml` | Workspace package config. |
| 37 | `workspace.toml` | `eunoia-platform/workspace.toml` | Pin EPOS and AICB versions/commits. |
| 38 | `.gitignore` | `eunoia-platform/.gitignore` | Standard Python ignores, context bundles, generated outputs. |
| 39 | `pytest.ini` | `eunoia-platform/pytest.ini` | Test config. |
| 40 | `tox.ini` or `noxfile.py` (optional) | `eunoia-platform/` | Multi-environment testing. |

---

## 8. What Should Not Be Output by Phase 1

| Output | Reason |
|--------|--------|
| Dashboard UI | Out of scope. |
| Web UI | Out of scope. |
| SaaS | Out of scope. |
| Marketplace | Out of scope. |
| Memory Engine | Out of scope. |
| Knowledge Graph | Out of scope. |
| Intelligence Engine | Out of scope. |
| AI Gateway | Out of scope. |
| Agent Runtime | Out of scope. |
| MCP Server | Out of scope. |

---

## 9. Final Demonstration Script

Fable must be able to run this sequence:

```text
eunoia init
eunoia scan /path/to/projects
eunoia propose --from /path/to/ai_ready
eunoia confirm --id KB-YYYY-MM-DD-NNN
eunoia context --session SES-YYYY-MM-DD-NNN
eunoia review
```

All commands must succeed and produce the expected outputs.

---

**End of 08_EXPECTED_OUTPUTS.md**
