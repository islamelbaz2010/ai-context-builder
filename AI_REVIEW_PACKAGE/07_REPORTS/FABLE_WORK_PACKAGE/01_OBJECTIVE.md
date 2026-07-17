# 01 Objective

## Mission for Claude Fable

Implement the first phase of the Eunoia Intelligence Platform by integrating the existing EPOS governance Core and the existing AI Context Builder engine into a single, working platform.

The architecture is final. Do not redesign it. Do not rebuild existing capabilities. Build only the missing integration pieces and the Core runtime.

---

## Scope for This Work Package

### In Scope

1. **Core runtime (`eunoia-core`)**
   - Read, validate, write, and append EPOS records.
   - Enforce identity, references, immutability, and trust-domain rules.

2. **Shared libraries**
   - `eunoia-domain`
   - `eunoia-identity`
   - `eunoia-references`
   - `eunoia-trust`
   - `eunoia-events`
   - `eunoia-config`

3. **Core services**
   - `identifier-service`
   - `reference-service`
   - `registry-service`
   - `decision-log-service`
   - `knowledge-base-service`
   - `session-record-service`
   - `trust-domain-service`
   - `notification-service`

4. **Context engine services**
   - `context-service`
   - `scan-service`
   - `extraction-service`
   - `export-service`

5. **Ingestion bridges**
   - `knowledge-bridge`
   - `decision-bridge`
   - `concept-bridge`
   - `evidence-bridge`
   - `manifest-bridge`
   - `portfolio-bridge`

6. **`EunoiaContextBundle` format**
7. **Human confirmation workflow**
8. **`eunoia` CLI**
   - `init`, `scan`, `context`, `propose`, `confirm`, `review`

9. **Repository Architecture population**
   - Populate `architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/` with canonical structure and content.

10. **EPOS README.md**

### Out of Scope

- Memory Engine
- Knowledge Graph
- Intelligence Engine
- AI Gateway
- Agent runtime
- Dashboard/Web UI/SaaS/Marketplace
- MCP server
- GitHub/Slack/Notion/IDE integrations
- Vector databases
- LLM training
- Rewriting EPOS governance documents
- Rewriting AI Context Builder

---

## End State

A single `eunoia` CLI that can:

1. Initialize a workspace (`eunoia init`).
2. Scan a directory (`eunoia scan /path`).
3. Generate context bundles (`eunoia context --session SES-...`).
4. Propose records to EPOS (`eunoia propose`).
5. Confirm records (`eunoia confirm --id KB-...`).
6. Run a weekly review (`eunoia review`).

All actions are recorded in the EPOS Session and Event logs.

---

## Success Statement

Fable is not building a new platform. Fable is assembling the existing EPOS Core and AI Context Builder Engine into a working, governed Eunoia Platform.

**End of 01_OBJECTIVE.md**
