# 02 Non-Negotiable Rules

These rules are not suggestions. They are constraints derived from the EPOS Constitution and the final Eunoia architecture.

---

## Governance

1. **EPOS is the only source of truth.** No module, service, or product may create a competing canon.
2. **AI cannot ratify.** A human at the correct authority tier must confirm every canonical record.
3. **Immutability is absolute.** Records are never deleted. They are superseded with full history.
4. **All authority tiers are preserved.** Constitutional, architectural, strategic, tactical, and operational decisions are routed to the correct tier.
5. **Trust domains are enforced.** No AI, agent, or service may access or emit records outside its trust domain.

---

## Identity and References

6. **Every record has a permanent, unique ID.** No exceptions.
7. **Every record has a type prefix.** Examples: `REG-`, `DL-`, `KB-`, `SES-`, `WR-`, `CTX-`, `EVT-`, `AGT-`.
8. **Every reference includes provenance.** A reference must have a source and a confidence level.
9. **Pointers to external data are valid.** Pointers to files, URLs, commits, and line ranges must be resolvable.
10. **Broken references are errors.** The platform must detect and report broken references, not ignore them.

---

## Context Engine

11. **AI Context Builder is not replaced.** It is wrapped, packaged, and integrated as `eunoia-context-engine`.
12. **AICB output is not canonical.** AICB extracts and proposes. EPOS confirms.
13. **AICB cannot write to the Core directly.** It produces proposals through ingestion bridges.
14. **Every AICB run is a Session Record.** Each scan or generation is logged.
15. **Context bundles are task-scoped and bounded.** They do not contain the entire Core.

---

## Code and Architecture

16. **Do not change the architecture.** The architecture documents in `docs/architecture/` are the final authority.
17. **Do not rewrite AICB.** Reuse the existing `ProjectScanner`, `FileSystemReader`, `GitReader`, `KnowledgeExtractor`, and generators.
18. **Do not rewrite EPOS governance.** Reuse `EPOS_CONSTITUTION_v1.2.md`, `EPOS_GOVERNANCE_CHARTER_v1.1.md`, and `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md`.
19. **No new duplication.** If a capability exists in AICB or EPOS, it is reused, not rebuilt.
20. **Libraries are shared.** `eunoia-domain`, `eunoia-identity`, `eunoia-references`, `eunoia-trust`, `eunoia-events`, `eunoia-config` are used by all modules.

---

## Development Discipline

21. **No production code in this package.** This package is for instruction only.
22. **Tests are mandatory.** Every library and service must have unit tests and integration tests.
23. **Documentation is mandatory.** Every module and service must have a README.
24. **All changes are recorded.** Every significant change is a Session Record in EPOS.
25. **No hardcoded secrets.** API keys, tokens, and credentials are externalized.

---

## Scope

26. **Future modules are out of scope.** Do not build Memory Engine, Knowledge Graph, Intelligence Engine, AI Gateway, Agent runtime, Dashboard, Web UI, SaaS, Marketplace, or MCP server in Phase 1.
27. **Plugins are optional in Phase 1.** Only the existing `ai-ready-export` and `claude-export` plugins are required.
28. **Repository boundaries matter.** Keep EPOS as canon. Keep AICB as engine. Add platform layers in `eunoia-platform`.

---

**End of 02_NON_NEGOTIABLE_RULES.md**
