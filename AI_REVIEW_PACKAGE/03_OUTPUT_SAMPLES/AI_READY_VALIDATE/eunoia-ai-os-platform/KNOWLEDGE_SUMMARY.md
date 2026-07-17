# Knowledge Summary — eunoia-ai-os-platform

_AI-optimised knowledge digest. Confidence levels reflect evidence quality._
_Overall confidence: **🟢 High**_

---

## Mission & Vision

**Mission** _🟢 High_

> KPI definitions, reporting structures, and performance metric frameworks

**Vision** _🟢 High_

> Become the AI operating system of choice for hospitality businesses across the MENA region — the platform that hotels, resorts, and hospitality groups use to manage knowledge, serve guests intelligently, and operate more efficiently.

## Business Context

_🟡 Medium_

INVESTOR READINESS **Eunoia AI OS — Pre-Seed Investment Technical Due Diligence**

## Architecture

_🟢 High_

Eunoia AI OS uses a Stripe-based subscription billing system designed for multi-tenant SaaS. This document describes every layer. ---

## Current Status

_🔴 Low_

Latest commit: `e6c64504` — fix(exhibition): harden all automation — fix 13 bugs, make seed idempotent, pass verify 5x (2026-07-12)

## Key Decisions

_🟡 Medium_

**— Architecture Decision Records** [DECIDED]


## Known Risks

_🟡 Medium_

- **Counters reset on restart** — Use `increase()` or `rate()` in Prometheus queries, not raw counter values.
- **No HTTP request metrics** — HTTP request counting requires persistent state not available in serverless. For full HTTP metrics, consider Datadog APM or New Relic.
- **Single-process** — Metrics reflect one Node.js process. For multi-instance deployments, Prometheus aggregates across all instances automatically.
- **Provider status is buffered** — `/api/metrics` reads from the ring buffer, not from live infrastructure. If no health checks have run (fresh restart), provider metrics are omitted.

## Open Questions / Unknowns

_⚪ Speculative_

_No open questions documented._

## Next Priorities

_⚪ Speculative_

_No priorities documented. Consider adding a `ROADMAP.md`._

## Knowledge Sources

| Document | Category | Score |
| --- | --- | --- |
| `BILLING_ARCHITECTURE.md` | architecture | 100 |
| `audit/architecture.md` | architecture | 100 |
| `docs/04_ARCHITECTURE.md` | architecture | 100 |
| `docs/KNOWLEDGE_ARCHITECTURE.md` | architecture | 100 |
| `docs/MULTITENANT_ARCHITECTURE.md` | architecture | 100 |
| `docs/architecture/AI_OS_ALIGNMENT_REPORT.md` | architecture | 100 |
| `docs/architecture/AI_OS_KNOWLEDGE_ALIGNMENT.md` | architecture | 100 |
| `docs/architecture/BOUNDARY_RULES.md` | architecture | 100 |
| `docs/architecture/KNOWLEDGE_CONSUMER_SPEC.md` | architecture | 100 |
| `docs/architecture/KNOWLEDGE_RESOLVER.md` | architecture | 100 |
| _… 282 more_ | | |

_See `TOP_KNOWLEDGE_SOURCES.md` for full ranked document list._
_See `EVIDENCE_INDEX.md` for statement-level source tracking._
## Knowledge Gaps

_The following knowledge items are missing or undocumented:_

- **Priorities / roadmap** — not documented (add `ROADMAP.md`)
