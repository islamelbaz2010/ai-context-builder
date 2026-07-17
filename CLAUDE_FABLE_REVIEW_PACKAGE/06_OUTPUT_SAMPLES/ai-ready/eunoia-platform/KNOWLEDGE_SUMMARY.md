# Knowledge Summary — eunoia-platform

_AI-optimised knowledge digest. Confidence levels reflect evidence quality._
_Overall confidence: **🟢 High**_

---

## Mission & Vision

**Mission** _🟢 High_

> AI Marketing Intelligence Platform

**Vision** _🟢 High_

> "Our vision is to become the go-to intelligence platform for emerging markets. We're starting with Egypt, but the opportunity extends across MENA and beyond. We're democratizing access to market intelligence, making it affordable and reliable for businesses that have been underserved by enterprise tools and cannot rely on generic AI."

## Business Context

_🟡 Medium_

Eunoia Intelligence Platform — Final Investor-Grade Audit (Confirmed Production Reality)

## Architecture

_🟢 High_

**Evidence basis:** All source files, config files, SQL schemas, dependency graph. ---

## Current Status

_🔴 Low_

Latest commit: `c41fda8d` — tools: add pre-exhibition helper scripts in tools/demo/ (2026-07-12)

## Key Decisions

_🟡 Medium_

**20 — FINAL DECISION** [DECIDED]


## Known Risks

_🟡 Medium_

- Build failure.
- Tests not runnable in current checkout.
- Supabase env mismatch.
- Demo generation depends on external proxy.
- Public demo lead data risk.
- Lead Finder logs boolean presence of server API keys.
- `demo_leads` table policies allow broad access if applied as written.
- Resend and service-role key use are not fully documented in env examples.
- Rate limits and quotas fail open when Redis is unavailable.
- Dependency audit shows one high-severity production vulnerability in `form-data`.

## Open Questions / Unknowns

_⚪ Unknown_

_No open questions documented._

## Next Priorities

_⚪ Unknown_

_No priorities documented. Consider adding a `ROADMAP.md`._

## Knowledge Sources

| Document | Category | Score |
| --- | --- | --- |
| `MASTER_EXECUTION_PLAN.md` | roadmap | 100 |
| `Investor Package/03_ARCHITECTURE.md` | architecture | 100 |
| `audit/07-architecture.md` | architecture | 100 |
| `investor-package/05_ARCHITECTURE.md` | architecture | 100 |
| `investor-review-v2/03_ARCHITECTURE.md` | architecture | 100 |
| `audit/04-roadmap.md` | roadmap | 99 |
| `investor-package/13_PRODUCT_ROADMAP.md` | roadmap | 99 |
| `investor-review-v2/16_ROADMAP.md` | roadmap | 99 |
| `investor-review-v2/20_FINAL_DECISION.md` | decision | 97 |
| `README.md` | readme | 93 |
| _… 19 more_ | | |

_See `TOP_KNOWLEDGE_SOURCES.md` for full ranked document list._
_See `EVIDENCE_INDEX.md` for statement-level source tracking._