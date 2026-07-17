# Implementation Priority — EPOS / AI Context Builder

**Date:** 2026-07-16  
**Purpose:** List missing capabilities, classify each as `existing`, `reuse`, `improve`, `merge`, or `new`, and assign priority for the next implementation phase.

---

## Classification Legend

| Classification | Meaning |
|---------------|---------|
| `existing` | Concept already exists in EPOS; implementation is the missing piece. |
| `reuse` | Capability already exists in AI Context Builder; use it as-is. |
| `improve` | Capability exists in AI Context Builder but must be extended or hardened. |
| `merge` | Capability is split between EPOS and AI Context Builder; integrate both. |
| `new` | Build from scratch; neither project currently provides it. |

---

## Priority Legend

| Priority | Meaning |
|----------|---------|
| **P0** | Blocks core EPOS operations or next Work Packages. |
| **P1** | High-value integration capability; needed for scale. |
| **P2** | Enhancement or backlog item; can follow initial integration. |

---

## Missing Capabilities

| # | Capability | Missing In | Classification | Priority | Rationale | Suggested Source / Path |
|---|------------|------------|----------------|----------|-----------|--------------------------|
| 1 | Registry implementation (schemas, templates, entity lifecycle) | EPOS | `existing` | P0 | WP-03 is planned. Registry is a constitutional permanent concept. | EPOS Charter Section 4, Conceptual Architecture Section 2.2 |
| 2 | Decision Log implementation (templates, ID scheme, immutability) | EPOS | `existing` | P0 | WP-04 is planned. Decision Log is required by Constitution Article V. | EPOS Charter Section 3.1, Conceptual Architecture Section 2.3 |
| 3 | Knowledge Base implementation (templates, lifecycle, confidence) | EPOS | `existing` | P0 | WP-05 is planned. Knowledge Base is a constitutional permanent concept. | EPOS Charter Section 5, Conceptual Architecture Section 2.4 |
| 4 | Session Record implementation (templates, phases, abandonment) | EPOS | `existing` | P0 | WP-06 is planned. Session Records are required by Constitution Article VIII. | EPOS Charter Section 6, Conceptual Architecture Section 2.5 |
| 5 | Identifier System (DL-, KB-, SES-, WR-, REG- formats) | EPOS | `existing` | P0 | WP-08 is planned and blocks WP-03–06. | EPOS Charter Section 3.2, MEP |
| 6 | Reference System (cross-record references, pointer validation) | EPOS | `existing` | P0 | WP-09 is planned; missing foundation identified in Phase 4 Readiness Assessment. | EPOS Conceptual Architecture Section 4 |
| 7 | Repository Architecture (folder structure, file naming, branch strategy) | EPOS | `existing` | P0 | WP-10 is planned and blocks WP-03–06. | EPOS MEP WP-10, CA Scope Review |
| 8 | Weekly Review implementation (template, health score, escalation) | EPOS | `existing` | P0 | WP-07 is planned; human-only requirement. | EPOS Charter Section 7, 12 |
| 9 | Context loading relevance protocol (what "relevant" means per session) | EPOS | `merge` | P0 | Amendment 1 Gap 9 added Relevance Criteria to Charter Section 6.1 Phase 2, but full protocol is not implemented. | EPOS Charter Section 6.1 + AICB `ContextGenerator` |
| 10 | AI Context Builder integration as a context-generation service | EPOS | `reuse` | P0 | Ad-hoc `ai_context_config.yaml` / `automation/build-ai-context` exist but are not governed. | AICB `Orchestrator`, `ContextGenerator`, `Settings` |
| 11 | Knowledge extraction → EPOS Knowledge Base ingestion pipeline | EPOS | `merge` | P1 | AICB extracts knowledge; EPOS needs a canonical, confirmed store. | AICB `KnowledgeExtractor` + EPOS KB |
| 12 | Decision extraction → EPOS Decision Log ingestion pipeline | EPOS | `merge` | P1 | AICB extracts `DecisionRecord`; EPOS needs a ratified `Decision`. | AICB `DecisionHistoryGenerator` + EPOS Decision Log |
| 13 | Domain concept / glossary extraction → EPOS Glossary | EPOS | `merge` | P1 | AICB `DomainModelGenerator` extracts concepts; EPOS Glossary is canonical. | AICB `DomainModelGenerator` + EPOS `governance/GOVERNANCE_GLOSSARY.md` |
| 14 | Evidence / source tracking aligned with EPOS References | EPOS | `merge` | P1 | AICB `Evidence` is lightweight; EPOS `Reference`/`Pointer` is formal. | AICB `EvidenceIndexGenerator` + EPOS Conceptual Architecture Section 4 |
| 15 | Registry auto-discovery from project scanning | EPOS | `improve` | P1 | AICB `FileSystemReader` discovers projects; EPOS Registry needs entity ownership and lifecycle. | AICB `FileSystemReader` → EPOS Registry templates |
| 16 | Tech stack / dependency metadata for Registry Entities | EPOS | `improve` | P1 | AICB `TechStackGenerator`, `DependencyParser` can populate Registry metadata. | AICB `TechStackGenerator`, `DependencyParser`, `ManifestGenerator` |
| 17 | Human confirmation workflow for extracted decisions/knowledge | EPOS | `new` | P1 | AICB extracts automatically; EPOS requires human ratification. | EPOS Charter Decision Matrix, authority tiers |
| 18 | Immutability and append-only output for AICB-generated EPOS artifacts | AICB | `improve` | P1 | AICB overwrites files; EPOS requires immutable records. | AICB `Orchestrator._generate_output` |
| 19 | Trust domain / visibility controls for AICB output | AICB | `improve` | P1 | AICB outputs are file-system based; EPOS requires trust-domain visibility. | AICB `Settings` + EPOS `Trust Domain` |
| 20 | Portfolio cross-project map (governance relationships) | EPOS | `merge` | P1 | AICB `CrossProjectMapGenerator` maps tech; EPOS needs ownership/dependency relationships. | AICB `CrossProjectMapGenerator` + EPOS Registry Relationships |
| 21 | Workspace / Company Index aligned with EPOS portfolio view | EPOS | `reuse` | P1 | AICB `CompanyIndexGenerator` is close; needs EPOS governance lens. | AICB `CompanyIndexGenerator` |
| 22 | Session context bundle generation (`AI_CONTEXT.md`) | EPOS | `reuse` | P1 | AICB already produces `AI_CONTEXT.md`; EPOS should configure it. | AICB `ContextGenerator` |
| 23 | Governance Health Score implementation | EPOS | `merge` | P1 | Charter Section 12 defines a score; AICB `CompanyIndexGenerator` has maturity scoring. | AICB maturity + EPOS Charter Section 12 |
| 24 | Project / portfolio dashboard | EPOS | `new` | P2 | `dashboard/` directory is empty; no implementation. | EPOS MEP, Dashboard design |
| 25 | `README.md` and project-level orientation for EPOS | EPOS | `new` | P2 | `README.md` is empty. | EPOS docs/ |
| 26 | Per-project config overrides (`ai_context_config.yaml` inside project) | AICB | `improve` | P2 | AICB backlog item; useful for EPOS-managed project-specific scanning. | AICB `Settings` |
| 27 | LLM-powered project description generation | AICB | `improve` | P2 | AICB backlog; could improve `AI_CONTEXT.md` preamble. | AICB `ContextGenerator` |
| 28 | Plugin system for custom detectors/generators | AICB | `improve` | P2 | AICB backlog; would let EPOS add custom EPOS-specific detectors. | AICB `interfaces.py` + plugin loader |
| 29 | Watch mode (re-scan on file changes) | AICB | `improve` | P2 | AICB backlog; useful for live EPOS session context. | AICB `Orchestrator` |
| 30 | GitHub / GitLab API integration (PRs, issues) | AICB | `improve` | P2 | AICB backlog; could enrich Session Records and Knowledge Base. | AICB `GitReader` |
| 31 | AI agent session record auto-generation | EPOS | `new` | P2 | AICB runs are not yet recorded as EPOS Session Records. | EPOS `Session Record` + AICB `Orchestrator` |
| 32 | Weekly Review compilation automation | EPOS | `improve` | P2 | AICB can gather session inputs; human principal must review. | AICB aggregators + EPOS Weekly Review template |
| 33 | Broken reference / pointer detection | EPOS | `new` | P2 | Reference system is planned; validation tooling is missing. | EPOS WP-09 |
| 34 | PyPI / distribution packaging for AI Context Builder | AICB | `improve` | P2 | AICB backlog; would make reuse easier. | `pyproject.toml` |

---

## Priority Buckets

### P0 — Critical Path (before EPOS Operational)

1. Registry implementation
2. Decision Log implementation
3. Knowledge Base implementation
4. Session Record implementation
5. Identifier System
6. Reference System
7. Repository Architecture
8. Weekly Review implementation
9. Context loading relevance protocol
10. AI Context Builder integration as a context-generation service

### P1 — High-Value Integration

11. Knowledge extraction → EPOS Knowledge Base ingestion
12. Decision extraction → EPOS Decision Log ingestion
13. Domain concept extraction → EPOS Glossary
14. Evidence / source tracking alignment
15. Registry auto-discovery
16. Tech stack / dependency metadata for Registry
17. Human confirmation workflow
18. Immutability for AICB output
19. Trust domain controls
20. Portfolio cross-project map
21. Workspace / Company Index
22. Session context bundle generation
23. Governance Health Score

### P2 — Enhancements

24. Project / portfolio dashboard
25. EPOS `README.md`
26. Per-project config overrides
27. LLM-powered description generation
28. Plugin system
29. Watch mode
30. GitHub / GitLab API integration
31. AI agent session record auto-generation
32. Weekly Review compilation automation
33. Broken reference detection
34. PyPI packaging

---

## Recommended Sequence

```text
Phase A — EPOS Foundation (P0)
  WP-10 Repository Architecture
  WP-08 Identifier System
  WP-09 Reference System
  WP-03 Registry
  WP-04 Decision Log
  WP-05 Knowledge Base
  WP-06 Session Record
  WP-07 Weekly Review

Phase B — AICB Integration (P0/P1)
  Governed AICB configuration
  Context loading relevance protocol
  Knowledge/decision extraction ingestion
  Registry auto-discovery

Phase C — Hardening (P1)
  Human confirmation workflow
  Immutability / trust domain controls
  Evidence / reference alignment
  Portfolio cross-project map

Phase D — Enhancements (P2)
  Dashboard, plugins, watch mode, API integrations
```

---

## Conclusion

The immediate implementation priority is to complete the EPOS foundation (P0 Work Packages) and simultaneously integrate AI Context Builder as a governed context-generation service. Overlapping capabilities (knowledge extraction, decision extraction, context generation, cross-project mapping) should be addressed through `merge` or `improve` work, not by rebuilding AICB. EPOS-only governance capabilities (human confirmation, immutability, authority tiers, trust domains) are `new` or `existing` EPOS work and must not be delegated to AICB.

---

*End of Implementation Priority.*
