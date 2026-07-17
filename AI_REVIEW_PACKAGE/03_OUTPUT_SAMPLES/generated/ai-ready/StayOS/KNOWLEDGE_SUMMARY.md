# Knowledge Summary — StayOS

_AI-optimised knowledge digest. Confidence levels reflect evidence quality._
_Overall confidence: **🟢 High**_

---

## Mission & Vision

**Mission** _🟢 High_

> To build the most trusted, intelligent, and locally-rooted accommodation platform in the MENA region — one that makes finding and booking the right place as reliable in Cairo as it is in London.

**Vision** _🟢 High_

> A world where every traveler in MENA can discover, trust, and book any accommodation — apartment, hotel, chalet, villa, or serviced unit — with the confidence that the property is real, the price is fair, the payment is safe, and the experience is culturally appropriate.

## Business Context

_🟡 Medium_

**The mistake:** The founder defines the product as the deliverable. "We're building an AI-powered booking platform." The platform is not the business. The platform is the tool. **How it kills you:** When the platform is built and no one uses it, the founder is confused — "but the platform works great." The platform was never the product. The trusted network of hosts and guests was the product. **The cure:** Define the business as the network, not the software. The software is a means to build …

## Architecture

_🟢 High_

**Read [`CONTEXT.md`](CONTEXT.md) before this file.** **This document describes the Phase 1 MVP architecture.** It is an engineering design specification, not a build instruction. Phase 1 build is gated behind Phase 0 validation. See [`ROADMAP.md`](ROADMAP.md). Source documents for this file: - [`docs/02_product/PRODUCT_NORMALIZATION_REPORT.md`](docs/02_product/PRODUCT_NORMALIZATION_REPORT.md) - [`docs/02_product/FEATURE_CATALOG.md`](docs/02_product/FEATURE_CATALOG.md) - [`docs/02_product/FLOWS.md`](docs/02_product/FLOWS.md) - [`docs/02_product/ENGINEERING_BACKLOG.md`](docs/02_product/ENGINEERING_BACKLOG.md) - [`MASTER_CONTEXT.md`](MASTER_CONTEXT.md) ---

## Current Status

_🟡 Medium_

| Phase | Status | Gate | |-------|--------|------| | Phase -1: Founder Discovery | ✅ Complete | Panel verdict: Conditional Go | | Phase 0: Customer Validation | 🔴 Locked | 10 transactions + 80 interviews | | Phase 1: MVP | ⏳ Pending | Phase 0 gates | | Phase 2: Market Expansion | ⏳ Future | Phase 1 gates | | Phase 3: GCC Entry | ⏳ Future | Phase 2 gates | | Phase 4: AI Platform | ⏳ Future | Phase 3 gates | ---

## Key Decisions

_🟡 Medium_

**ADR-001: Frontend Framework** [DECIDED]

Decision: **Next.js (App Router, TypeScript)** ---


**ADR-002: Backend Runtime** [DECIDED]

Decision: **Python 3.11+ with FastAPI (ASGI / uvicorn)** ORM: **SQLAlchemy 2.0** (async-capable, PostGIS-compatible via GeoAlchemy2) Validation: **Pydantic v2** (built into FastAPI) ---


**ADR-003: Payment Provider Architecture** [DECIDED]

Decision: **Paymob (primary) + Stripe (international cards only) — Hybrid Architecture** | Use Case | Processor | |---------|-----------| | Fawry (cash/kiosk) | Paymob | | Meeza (Egyptian debit) | Paymob | | Vodafone Cash (mobile wallet) | Paymob | | InstaPay (Egyptian bank transfer) | Paymob | | Egyptian Vis


**ADR-004: AI Provider Architecture** [DECIDED]

Decision: **Phase 1–2: Anthropic Claude API (claude-sonnet-4-6 or latest Sonnet model)** **Phase 3+: Evaluate Vertex AI (for MENA data residency) or self-hosted Arabic LLM (Jais) for at-scale Arabic NLP** **Phase 1 Implementation**: Zero AI. Rule-based pricing only. No Claude API calls in production Phase 1 c


**ADR-005: Database Strategy** [DECIDED]


_… and 13 more decisions. See `DECISION_HISTORY.md`._

## Known Risks

_🟡 Medium_

- **Likelihood**: Probability of occurrence (1–5 scale)
- 1: Very unlikely (< 10%)
- 2: Unlikely (10–30%)
- 3: Possible (30–50%)
- 4: Likely (50–70%)
- 5: Very likely (> 70%)
- **Impact**: Severity of consequences (1–5 scale)
- 1: Negligible
- 2: Minor
- 3: Moderate

## Open Questions / Unknowns

_⚪ Unknown_

_No open questions documented._

## Next Priorities

_⚪ Unknown_

_No priorities documented. Consider adding a `ROADMAP.md`._

## Knowledge Sources

| Document | Category | Score |
| --- | --- | --- |
| `ARCHITECTURE.md` | architecture | 100 |
| `ARCHITECTURE_FREEZE.md` | architecture | 100 |
| `DECISION_LOG.md` | decision | 100 |
| `PROJECT_VISION.md` | vision | 100 |
| `ROADMAP.md` | roadmap | 100 |
| `docs/system-design/11_DEPLOYMENT_ARCHITECTURE.md` | architecture | 100 |
| `README.md` | readme | 98 |
| `business/roadmap/roadmap_template.md` | roadmap | 95 |
| `docs/architecture/adr/ADR-001-frontend-framework.md` | decision | 93 |
| `docs/architecture/adr/ADR-002-backend-runtime.md` | decision | 93 |
| _… 81 more_ | | |

_See `TOP_KNOWLEDGE_SOURCES.md` for full ranked document list._
_See `EVIDENCE_INDEX.md` for statement-level source tracking._