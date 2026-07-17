# Eunoia Platform Roadmap

**Version:** 1.0  
**Date:** 2026-07-16  
**Horizon:** 10 years  
**Principles:** Minimum duplicated work, maximum scalability, minimum maintenance, future AI agents, SaaS, automation, plugins, APIs, and products.

---

## 1. Roadmap Philosophy

This roadmap replaces the previous project-level work packages with a platform-level view. The goal is to build a coherent architecture that absorbs EPOS and AI Context Builder, then expands into future modules without redesign.

Each phase adds a stable layer. Later layers depend on earlier layers but are independent in release cadence.

---

## 2. Phase 0 — Foundation of Truth (Months 0–3)

**Goal:** Establish the Core and the integration framework.

**Deliverables:**
- `Eunoia Platform Architecture` (this document set) ratified.
- `eunoia-platform` repository initialized.
- `eunoia-domain`, `eunoia-identity`, `eunoia-references`, `eunoia-trust`, `eunoia-events`, `eunoia-config` libraries.
- `eunoia-core` runtime reading/writing EPOS records.
- Core services: `identifier`, `reference`, `registry`, `decision-log`, `knowledge-base`, `session-record`, `trust-domain`, `notification`.
- `EunoiaContextBundle` format.
- `eunoia` CLI skeleton.
- Repository Architecture populated in EPOS (`architecture/`, `docs/`, `registry/`, `portfolio/`, `projects/`, `sessions/`, `templates/`, `dashboard/`).
- EPOS `README.md`.

**Success Criteria:**
- A record can be created with a permanent ID.
- A record can be referenced by another record.
- A record can be superseded.
- The `eunoia` CLI can initialize a workspace.

---

## 3. Phase 1 — Context Engine Integration (Months 3–6)

**Goal:** Make AI Context Builder a platform citizen.

**Deliverables:**
- `eunoia-context-engine` package (refactored AICB using `eunoia-domain` and `eunoia-config`).
- `scan-service`, `extraction-service`, `export-service`, `context-service`.
- Ingestion bridges: `knowledge-bridge`, `decision-bridge`, `concept-bridge`, `evidence-bridge`, `manifest-bridge`, `portfolio-bridge`.
- Human confirmation workflow.
- `eunoia` CLI commands: `scan`, `context`, `propose`, `confirm`, `review`.
- Immutability and trust-domain controls for AICB output.
- Session auto-recording for AICB runs.
- Registry auto-discovery from AICB scanning.
- Tech stack and dependency metadata in Registry.
- `ai_context_config.yaml` and `automation/build-ai-context` migrated/removed.

**Success Criteria:**
- A user can scan a workspace and see proposals in the Core.
- A user can confirm a proposed knowledge entry.
- A user can generate a context bundle for a session.
- No AICB output is canonical without confirmation.

---

## 4. Phase 2 — Governance in Motion (Months 6–9)

**Goal:** Operationalize EPOS governance through the platform.

**Deliverables:**
- `eunoia-governance` library enforcing EPOS rules as code.
- Authority tier routing for proposals.
- `Weekly Review` automation and templates.
- Governance Health Score.
- Broken reference detection and repair workflow.
- Audit dashboard (text-based first).
- `eunoia` CLI commands: `review`, `health`, `audit`.
- Plugin loader and `custom-detector` / `custom-generator` APIs.
- `ai-ready-export-plugin` and `claude-export-plugin`.

**Success Criteria:**
- A decision can be proposed, routed to the right authority, and ratified.
- A weekly review can be generated and logged.
- Governance health is visible.
- Plugins can be loaded and used.

---

## 5. Phase 3 — Intelligence Layer (Months 9–18)

**Goal:** Add memory, knowledge graph, and reasoning without duplicating the Core.

**Deliverables:**
- `memory-engine` module.
- `knowledge-graph` module.
- `intelligence-engine` module.
- `gateway-service` for model routing and guardrails.
- `agent-service` for task-scoped agents.
- `mcp-plugin` for Model Context Protocol.
- `github-integration-plugin` and `gitlab-integration-plugin`.
- Advanced context relevance scoring.
- Multi-session memory.

**Success Criteria:**
- The platform can answer questions across sessions.
- The platform can recommend actions based on the knowledge graph.
- Agents can operate within trust domains and governance guardrails.
- MCP clients can consume context.

---

## 6. Phase 4 — Product Layer (Months 18–30)

**Goal:** Ship usable products.

**Deliverables:**
- `dashboard` product.
- `web-ui` product.
- `eunoia` API (REST/GraphQL).
- `slack-plugin`, `notion-plugin`, `vscode-plugin`, `cursor-plugin`.
- `eunoia` SDK for third-party integrations.
- Documentation site.
- Training materials.

**Success Criteria:**
- A non-technical user can use the dashboard.
- A developer can call the API.
- Plugins can be installed from a registry.
- The platform has a documented public API.

---

## 7. Phase 5 — Scale & SaaS (Months 30–48)

**Goal:** Multi-tenant, cloud, marketplace.

**Deliverables:**
- `saas` product (multi-tenant Eunoia).
- `marketplace` for plugins and templates.
- Managed hosting.
- Enterprise SSO, audit, billing.
- On-premise deployment option.
- SLA, support, and security certifications.

**Success Criteria:**
- Multiple organizations can use the platform.
- Plugins can be sold/distributed.
- Enterprise customers can self-host.

---

## 8. Phase 6 — Ecosystem (Months 48–120)

**Goal:** The platform becomes a standard.

**Deliverables:**
- `eunoia` protocol as an open standard.
- Community marketplace.
- Certified integrations.
- AI agent interoperability.
- Future products (desktop, mobile, embedded, etc.).

**Success Criteria:**
- Third-party products are `Eunoia-compatible`.
- The platform has a community of plugin authors.
- New AI products can be built on the platform without redesign.

---

## 9. Roadmap Table

| Phase | Time | Goal | Key Modules | P0 Outcomes |
|-------|------|------|-------------|-------------|
| 0 | M0–M3 | Foundation of Truth | Core libraries, Core services, CLI skeleton | Records with IDs, references, supersession |
| 1 | M3–M6 | Context Engine Integration | Context engine, services, bridges, CLI | Scan → propose → confirm → context bundle |
| 2 | M6–M9 | Governance in Motion | Governance library, weekly review, health score, plugins | Authority routing, review, audit, plugins |
| 3 | M9–M18 | Intelligence Layer | Memory, graph, intelligence, gateway, agents, MCP | Cross-session memory, reasoning, agents |
| 4 | M18–M30 | Product Layer | Dashboard, web UI, API, integrations, SDK | Usable products |
| 5 | M30–M48 | Scale & SaaS | SaaS, marketplace, enterprise, on-premise | Multi-tenant, commercial |
| 6 | M48–M120 | Ecosystem | Open protocol, community, certified integrations | Standard platform |

---

## 10. Dependency Graph

```text
Phase 0: Core libraries + Core services + CLI skeleton
  ↓
Phase 1: Context engine integration + bridges + human confirmation
  ↓
Phase 2: Governance as code + weekly review + plugins
  ↓
Phase 3: Memory + graph + intelligence + gateway + agents
  ↓
Phase 4: Dashboard + web UI + API + integrations
  ↓
Phase 5: SaaS + marketplace + enterprise
  ↓
Phase 6: Open protocol + ecosystem
```

---

## 11. Zero-Redesign Checkpoints

Before each phase, ask:

1. Does this duplicate a Core concept? If yes, move it to Core or reuse.
2. Does this duplicate AICB scanning/extraction? If yes, reuse AICB.
3. Does this require a new identity/reference model? If yes, use the existing one.
4. Does this bypass human confirmation? If yes, add confirmation.
5. Does this break existing EPOS documents or AICB output? If yes, redesign.

---

## 12. Resource Allocation (Order of Magnitude)

| Phase | Estimated Core Engineering | Estimated Total |
|-------|---------------------------|-----------------|
| 0 | 2–3 engineers × 3 months | 6–9 engineer-months |
| 1 | 2–3 engineers × 3 months | 6–9 engineer-months |
| 2 | 1–2 engineers × 3 months | 3–6 engineer-months |
| 3 | 3–4 engineers × 9 months | 27–36 engineer-months |
| 4 | 3–4 engineers × 12 months | 36–48 engineer-months |
| 5 | 4–5 engineers × 18 months | 72–90 engineer-months |
| 6 | Ongoing | Ongoing |

These are rough estimates. The reuse of AICB and EPOS should reduce Phase 0–1 effort by 50–70%.

---

## 13. Conclusion

The roadmap is staged to minimize duplicated work and maximize future scalability. The Core is built first, the context engine is integrated next, governance is operationalized, then intelligence, products, and scale follow. Each phase is self-contained enough to deliver value without waiting for the next.

The 10-year horizon is built into the architecture, not just the roadmap. Future modules (Memory, Graph, Intelligence, Gateway, Agents, SaaS, Marketplace) use the same Core, the same identity, the same references, and the same plugin API.

---

*End of Eunoia Platform Roadmap.*
