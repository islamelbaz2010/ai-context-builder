# 05 Repository Map

This map defines which repository owns each responsibility. It is the contract Fable must follow.

---

## Existing Repositories

### 1. `00-Eunoia-Portfolio-OS` (EPOS)

**Root:** `/Users/ahmed/Documents/Projects/00-Eunoia-Portfolio-OS`

**Role:** The canonical governance and intelligence Core of the Eunoia Platform.

**Owned responsibilities:**

- Constitution and Charter
- Conceptual Architecture
- Identity and reference models
- Registry, Decision Log, Knowledge Base, Session Records, Weekly Review
- Trust domain definitions
- Governance guardrails
- Architecture diagrams and final architecture documents
- Audit documents

**Fable may:**

- Read all documents.
- Create the `eunoia-core` runtime that reads/writes these documents.
- Add files to `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/`.
- Create `README.md`.
- Remove ungoverned artifacts (`ai_context_config.yaml`, `automation/build-ai-context.sh`) once `eunoia` CLI is ready.

**Fable must not:**

- Edit the Constitution, Charter, or Conceptual Architecture.
- Change governance authority rules.
- Create a competing canon.

---

### 2. `ai-context-builder`

**Root:** `/Users/ahmed/Documents/AI-TOOLS/ai-context-builder`

**Role:** The context-generation engine of the Eunoia Platform.

**Owned responsibilities:**

- Project scanning and discovery
- File system reading and ignore rules
- Git metadata reading
- Language/framework/package manager/dependency detection
- Documentation classification
- Knowledge extraction
- Decision extraction
- Domain concept extraction
- Evidence/source extraction
- Markdown/JSON/MANIFEST/Claude export generation
- `prepare-ai-context` CLI

**Fable may:**

- Read the entire codebase.
- Reuse classes as modules or libraries.
- Package it as `eunoia-context-engine`.
- Refactor it to use `eunoia-domain`, `eunoia-config`, and `eunoia-context`.
- Add `propose` mode and `EunoiaContextBundle` output.

**Fable must not:**

- Delete the existing CLI.
- Break existing output formats.
- Reimplement the scanner, extractor, or generators from scratch.

---

## New Repository / Workspace

### 3. `eunoia-platform`

**Role:** The integration platform, services, CLI, and future modules.

**Fable must create or populate this workspace.** It is not yet a repository.

**Recommended location for Phase 1:** A new top-level workspace at the same level as the existing repositories, or as a `platform/` directory outside `00-Eunoia-Portfolio-OS`.

**Owned responsibilities:**

- `eunoia-domain` library
- `eunoia-identity` library
- `eunoia-references` library
- `eunoia-trust` library
- `eunoia-events` library
- `eunoia-config` library
- `eunoia-context` library
- `eunoia-core` runtime
- Core services (`registry`, `decision-log`, `knowledge-base`, `session-record`, `trust-domain`, `identifier`, `reference`, `notification`)
- Context services (`context`, `scan`, `extraction`, `export`)
- Ingestion bridges
- `eunoia` CLI
- Integration tests
- Future modules and products (Phase 2+)

**Dependency direction:**

```text
EPOS (canon) → eunoia-platform Core libraries / services
AI Context Builder → eunoia-platform Context Engine
Future modules → eunoia-platform Core + Context services
```

---

## Responsibility Summary

| Responsibility | Owner Repository | Notes |
|----------------|------------------|-------|
| Canon | EPOS | `EPOS_CONSTITUTION_v1.2.md`, `EPOS_GOVERNANCE_CHARTER_v1.1.md`, `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md` |
| Governance | EPOS | Authority tiers, decision matrix, trust domains |
| Identity / References | EPOS / `eunoia-identity` / `eunoia-references` | Canonical model from EPOS |
| Registry | EPOS / `eunoia-platform` | Canonical format in EPOS; runtime in `eunoia-platform` |
| Decision Log | EPOS / `eunoia-platform` | Canonical format in EPOS; runtime in `eunoia-platform` |
| Knowledge Base | EPOS / `eunoia-platform` | Canonical format in EPOS; runtime in `eunoia-platform` |
| Session Records | EPOS / `eunoia-platform` | Canonical format in EPOS; runtime in `eunoia-platform` |
| Weekly Review | EPOS / `eunoia-platform` | Process defined in EPOS; tooling in `eunoia-platform` |
| Event Log | `eunoia-platform` | Runtime only |
| Project Scanning | `ai-context-builder` | `ProjectScanner` / `FileSystemReader` |
| Git Reading | `ai-context-builder` | `GitReader` |
| Detection / Parsing | `ai-context-builder` | Detectors and `DependencyParser` |
| Knowledge Extraction | `ai-context-builder` | `KnowledgeExtractor` |
| Generators | `ai-context-builder` | All Markdown/JSON/MANIFEST/Claude generators |
| Context Bundle | `eunoia-platform` | `EunoiaContextBundle` format |
| Ingestion Bridges | `eunoia-platform` | AICB outputs → EPOS proposals |
| CLI | `eunoia-platform` | `eunoia` CLI |
| Future Memory/Graph/Intelligence/Gateway/Agents | `eunoia-platform` | Phase 2+ |
| Dashboard / Web UI / SaaS / Marketplace | `eunoia-platform` | Phase 2+ |

---

## File System Reference

```text
/Users/ahmed/Documents/
├── Projects/
│   └── 00-Eunoia-Portfolio-OS/
│       ├── architecture/           (final Eunoia architecture)
│       ├── audits/                 (audit inputs)
│       ├── EPOS_CONSTITUTION_v1.2.md
│       ├── EPOS_GOVERNANCE_CHARTER_v1.1.md
│       ├── EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md
│       ├── EPOS_MASTER_EXECUTION_PLAN_v1.0.md
│       └── FABLE_WORK_PACKAGE/     (this package)
│
├── AI-TOOLS/
│   └── ai-context-builder/         (context engine source)
│
└── eunoia-platform/                (new workspace to be created by Fable)
```

---

**End of 05_REPOSITORY_MAP.md**
