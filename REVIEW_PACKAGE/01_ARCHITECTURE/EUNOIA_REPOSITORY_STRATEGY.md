# Eunoia Repository Strategy

**Version:** 1.0  
**Date:** 2026-07-16  
**Purpose:** Decide the repository topology for the Eunoia Platform and justify every choice.

---

## 1. Principles

1. **Preserve the canon.** The EPOS governance repository must remain standalone, human-readable, and Git-native.
2. **Preserve provenance.** AI Context Builder has a working, tested codebase. Do not lose its history.
3. **Enable platform evolution.** Future modules must be easy to add without reworking existing repositories.
4. **Avoid lock-in.** No single vendor, no single language, no single CI/CD system.
5. **No duplication across repositories.** Each responsibility lives in one repository.
6. **Clear dependency direction.** Core repos are consumed by engine/product repos, not the reverse.

---

## 2. Decision

**Recommended strategy: Hybrid — Polyrepo for existing canonical/engine repositories, monorepo for future platform modules, with a platform umbrella workspace.**

| Repository | Type | Role | Relationship |
|------------|------|------|--------------|
| `00-Eunoia-Portfolio-OS` | Canon repository | EPOS governance, constitution, charter, architecture, source of truth | **Kept independent** as `canon/EPOS` |
| `ai-context-builder` | Engine repository | Scanning, extraction, context generation | **Kept independent** as `engine/context` (or renamed to `eunoia-context-engine`) |
| `eunoia-platform` | Platform monorepo | Integration layer, libraries, services, products, future modules | **New** umbrella workspace |

The platform monorepo imports the two existing repositories as **git submodules** (or pinned via package manager) and adds the new shared layers on top.

---

## 3. Why Not a Single Monorepo?

A single monorepo would force EPOS and AI Context Builder to share a Git history, release cadence, and CI/CD. This violates the principles:

- **EPOS must be human-readable without tools.** A Python monorepo would bury it in tooling.
- **EPOS must be technology-agnostic.** It should not depend on `pyproject.toml`, `node_modules`, or CI config.
- **AI Context Builder is a Python package.** It can be versioned and released independently.
- **Different review cycles.** Constitutional amendments are slow; context engine releases can be fast.

A single monorepo also creates risk: a force push or bad merge in the engine could affect the Constitution.

---

## 4. Why Not Fully Separate Polyrepos?

Fully separate repositories with no umbrella would require every developer to clone multiple repos, manage cross-repo dependencies, and run the platform from a script. This is brittle and slows adoption.

A platform needs a single place where:

- The whole system is built and tested together.
- Shared libraries and services live.
- Documentation and roadmap are unified.
- Future modules are added without new repositories.

---

## 5. Recommended Topology

```text
eunoia-platform/                  (platform monorepo, new)
├── canon/
│   └── EPOS/                     (git submodule, 00-Eunoia-Portfolio-OS)
├── engines/
│   └── context-engine/           (git submodule or pip dependency, ai-context-builder)
├── libs/
│   ├── eunoia-domain/
│   ├── eunoia-identity/
│   ├── eunoia-references/
│   ├── eunoia-trust/
│   ├── eunoia-events/
│   ├── eunoia-config/
│   ├── eunoia-context/
│   ├── eunoia-connector/
│   └── eunoia-security/
├── services/
│   ├── context-service/
│   ├── scan-service/
│   ├── extraction-service/
│   ├── export-service/
│   ├── registry-service/
│   ├── decision-log-service/
│   ├── knowledge-base-service/
│   ├── session-record-service/
│   ├── trust-domain-service/
│   ├── notification-service/
│   ├── gateway-service/          (future)
│   └── agent-service/            (future)
├── modules/
│   ├── memory-engine/            (future)
│   ├── knowledge-graph/          (future)
│   ├── intelligence-engine/      (future)
│   ├── dashboard/                (future)
│   ├── web-ui/                   (future)
│   ├── desktop/                  (future)
│   ├── saas/                     (future)
│   ├── marketplace/              (future)
│   └── mcp/                      (future)
├── plugins/
│   ├── claude-export/
│   ├── ai-ready-export/
│   ├── github-integration/
│   ├── slack-integration/
│   └── ...
├── cli/
│   └── eunoia/
├── docs/
├── tests/
├── scripts/
├── pyproject.toml                (workspace)
├── workspace.toml                (workspace registry)
├── README.md
└── ROADMAP.md
```

---

## 6. Submodule vs. Package vs. Subtree

### Existing Repositories

| Approach | EPOS | AI Context Builder | Recommendation |
|----------|------|--------------------|----------------|
| **Git Submodule** | Keeps full independence, pins version, easy to update | Keeps full independence, pins version | **Use for EPOS** as `canon/EPOS` |
| **Package dependency** (pip) | Not appropriate for Markdown canon | Releases can be installed via pip | **Use for AI Context Builder** as `engine/context` (vendored path or `eunoia-context-engine` package) |
| **Git Subtree** | Merges history into platform repo; loses independence | Merges history; harder to push back | **Avoid** for both |
| **Monorepo merge** | Violates canon principles | Loses provenance | **Avoid** for both |

### Decision

- **EPOS** → **git submodule** in `canon/EPOS`.
  - Rationale: EPOS must be editable, reviewable, and ratified as a separate constitution. The platform only reads it.
- **AI Context Builder** → **package dependency** or **git submodule** in `engines/context-engine`.
  - Rationale: It is a Python package. It can be installed via pip (`eunoia-context-engine`) or pinned as a submodule during development. The recommended path is to publish it as a package and consume it.

---

## 7. Versioning and Release Strategy

| Repository | Versioning | Release Trigger |
|------------|------------|-----------------|
| `EPOS` | Document versions: `v1.2`, `v1.3`, etc. | Constitutional/Charter amendment or Conceptual Architecture update. |
| `ai-context-builder` / `eunoia-context-engine` | Semantic versioning: `2.x.x` | Feature, fix, or plugin update. |
| `eunoia-platform` | Semantic versioning: `0.x` then `1.x` | Stable integration of Core + Engine + new modules. |
| `eunoia-*` libraries | Semantic versioning per library | API change or new shared capability. |

**Pinning:** Platform monorepo pins EPOS submodule commit and `eunoia-context-engine` package version. A `workspace.toml` records the compatible set.

---

## 8. Dependency Flow

```text
EPOS (canon/EPOS)
  ↓ read-only
Eunoia Core libraries (eunoia-domain, eunoia-identity, eunoia-references, eunoia-trust)
  ↓
AI Context Builder / eunoia-context-engine
  ↓ produces proposals
Eunoia services and integration layer
  ↓
Products (CLI, Dashboard, Web UI, SaaS, Agents)
```

No product or engine may write to EPOS directly. They propose through Core services.

---

## 9. Repository Boundaries

| Responsibility | Repository | Notes |
|----------------|------------|-------|
| Constitution, Charter, Governance | `EPOS` | Never duplicated. |
| Conceptual Architecture, Identity, Reference | `EPOS` | Shared as `eunoia-domain` library. |
| Scanning, extraction, context generation | `eunoia-context-engine` | Can be used outside the platform. |
| Shared libraries | `eunoia-platform/libs/` | Versioned and published. |
| Services, CLI, products, future modules | `eunoia-platform/` | Single workspace for the platform. |
| Plugins | `eunoia-platform/plugins/` or separate repos | Core plugins in workspace; marketplace plugins separate. |
| Documentation | `eunoia-platform/docs/` + `EPOS` docs | EPOS owns governance docs; platform owns product docs. |
| Tests | Per repository | Platform monorepo runs integration tests. |

---

## 10. Migration Path

### Phase 1 — Create `eunoia-platform`

1. Initialize `eunoia-platform` repository.
2. Add `canon/EPOS` as a git submodule.
3. Add `engines/context-engine` as a git submodule or pip dependency.
4. Create `libs/eunoia-domain`, `eunoia-identity`, `eunoia-references`, `eunoia-trust`, `eunoia-events`.
5. Create `workspace.toml`.

### Phase 2 — Extract Libraries

1. Move `eunoia-config` from AICB `Settings`.
2. Move shared scanner/extractor/generator code into `eunoia-scanner`, `eunoia-extractor`, `eunoia-generator`.
3. Refactor AICB to use `eunoia-domain`.
4. Publish `eunoia-context-engine` package.

### Phase 3 — Build Services and CLI

1. Build Core services in `eunoia-platform/services/`.
2. Build `eunoia` CLI.
3. Add ingestion bridges.
4. Add integration tests.

### Phase 4 — Deprecate Ad-Hoc Artifacts

1. Remove `ai_context_config.yaml` from `EPOS` root.
2. Remove `automation/build-ai-context` from `EPOS` root.
3. Document the migration in a Session Record.

### Phase 5 — Add Future Modules

1. Add `memory-engine`, `knowledge-graph`, `intelligence-engine` as modules.
2. Add `dashboard`, `web-ui`, `gateway`, `agents`.
3. Add plugins and marketplace.

---

## 11. Pros and Cons

### Pros

- EPOS remains independent and authoritative.
- AICB remains a focused, reusable engine.
- Future modules live in one workspace with shared tooling.
- Clear dependency direction.
- Easy to version and release.
- No single repository becomes too big to reason about.

### Cons

- Two or three repositories to clone.
- Git submodules require discipline.
- Need a `workspace.toml` or `eunoia` CLI to manage the full system.

**Mitigation:** The `eunoia` CLI can initialize the workspace and update submodules automatically.

---

## 12. Final Recommendation

1. **Keep `00-Eunoia-Portfolio-OS` as the EPOS canon repository.** Add it to `eunoia-platform` as a git submodule.
2. **Keep `ai-context-builder` as the context engine.** Evolve it into `eunoia-context-engine` package and pin it in the platform.
3. **Create `eunoia-platform` as a monorepo** for all integration layers, libraries, services, products, and future modules.
4. **Use git submodules for EPOS and package dependencies for the engine.**
5. **No merge of EPOS into a code monorepo. No rewrite of AICB. No loss of history.**

---

*End of Eunoia Repository Strategy.*
