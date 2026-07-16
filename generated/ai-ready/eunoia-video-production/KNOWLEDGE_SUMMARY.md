# Knowledge Summary — eunoia-video-production

_AI-optimised knowledge digest. Confidence levels reflect evidence quality._
_Overall confidence: **🟢 High**_

---

## Mission & Vision

**Mission** _🟢 High_

> Goal ---- Deliver a five-minute investor demo that communicates the core value of Eunoia Media OS: an AI-orchestrated production engine that discovers opportunities, scores investment, generates creative plans, and executes production pipelines — all driven by a versioned prompt library and event-first architecture.

**Vision** _⚪ Unknown_

_Not documented. Consider adding a `vision.md` file._

## Business Context

_🟡 Medium_

**Q: What's the go-to-market strategy?** A: Initial market: video production agencies and content teams that currently manage productions manually in spreadsheets and project management tools. SaaS model, $299–$2,499/month per workspace depending on AI usage tier. **Q: Who are the competitors?** A: Monday.com, HubSpot, Buffer, and Runway each solve one piece of this. No competitor has: AI creative planning + execution orchestration + multi-platform publishing in a single DDD-architected system. We're building the vertical product for the video production use case. **Q: What's the revenue …

## Architecture

_🟢 High_

The AI routing system provides intelligent provider selection for AI requests across multiple providers (OpenAI, Claude, Gemini). The router supports multiple routing strategies based on cost, quality, latency, or manual selection, with automatic retry logic and observability.

## Current Status

_🔴 Low_

Latest commit: `78946ebb` — feat(api): add execution, campaign-transition, and discovery API endpoints (2026-07-07)

## Key Decisions

_🟡 Medium_

**Final Decision** [DECIDED]

Decision: ``` ╔══════════════════════════════════════════════════════════════════╗ ║ ║ ║ REQUIRES CHANGES ║ ║ ║ ║ Sprint 3B may proceed on stabilisation deliverables, ║ ║ but the Product layer must be scoped explicitly. ║ ║ ║ ╚══════════════════════════════════════════════════════════════════╝ ``` ---


## Known Risks

_🟡 Medium_

- Sprint "Phase 0": Pipeline subscriber, DB migrations, ProductService wiring (4–5 days)
- Sprint "Phase 1": HTTP server, auth middleware (8–15 days)
- Sprint "Phase 2": Real execution adapters (12–18 days)
- Sprint "Phase 3": Publishing domain — EES-003 implementation (20–28 days)
- Architecture documents exist (`docs/architecture/` — 23 files)
- EES specs define each feature formally
- PROJECT_CONTEXT.md and AI_START_CHECKLIST.md exist for onboarding
- Recommend: pair programming sessions; knowledge transfer plan

## Open Questions / Unknowns

_⚪ Unknown_

_No open questions documented._

## Next Priorities

_⚪ Unknown_

_No priorities documented. Consider adding a `ROADMAP.md`._

## Knowledge Sources

| Document | Category | Score |
| --- | --- | --- |
| `audit/architecture.md` | architecture | 100 |
| `docs/ARCHITECTURE.md` | architecture | 100 |
| `docs/architecture/AI_ROUTING.md` | architecture | 100 |
| `docs/architecture/API_INVENTORY.md` | architecture | 100 |
| `docs/architecture/ARCHITECTURE_OVERVIEW.md` | architecture | 100 |
| `docs/architecture/C4_MODEL.md` | architecture | 100 |
| `docs/architecture/CLASS_RELATIONSHIPS.md` | architecture | 100 |
| `docs/architecture/COMPONENTS.md` | architecture | 100 |
| `docs/architecture/DATABASE.md` | architecture | 100 |
| `docs/architecture/DATA_FLOW.md` | architecture | 100 |
| _… 93 more_ | | |

_See `TOP_KNOWLEDGE_SOURCES.md` for full ranked document list._
_See `EVIDENCE_INDEX.md` for statement-level source tracking._