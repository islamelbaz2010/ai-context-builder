# Decision History — StayOS

_Architectural and business decisions extracted from ADRs, decision logs, and other knowledge documents (V2)._

**Total decisions:** 18  
| Decided: 18 | Proposed: 0 | Rejected: 0 | Other: 0 |

---

## Quick Reference

| # | Decision | Status | Confidence | Source |
| --- | --- | --- | --- | --- |
| 1 | Decision Log — StayOS | ✅ decided | 🟢 High | `DECISION_LOG.md` |
| 2 | ADR-001: Frontend Framework | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-001-frontend-framework.md` |
| 3 | ADR-002: Backend Runtime | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-002-backend-runtime.md` |
| 4 | ADR-003: Payment Provider Architecture | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-003-payment-provider.md` |
| 5 | ADR-004: AI Provider Architecture | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-004-ai-provider.md` |
| 6 | ADR-005: Database Strategy | ✅ decided | 🟡 Medium | `docs/architecture/adr/ADR-005-database-strategy.md` |
| 7 | ADR-006: Authentication Strategy | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-006-authentication-strategy.md` |
| 8 | ADR-007: Deployment Strategy | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-007-deployment-strategy.md` |
| 9 | ADR-008: Realtime Architecture | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-008-realtime-architecture.md` |
| 10 | ADR-009: Storage Strategy | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-009-storage-strategy.md` |
| 11 | ADR-010: Search Architecture | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-010-search-architecture.md` |
| 12 | ADR-011: Notification Architecture | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-011-notification-architecture.md` |
| 13 | ADR-012: Queue and Background Jobs | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-012-queue-background-jobs.md` |
| 14 | ADR-013: Event-Driven Architecture | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-013-event-driven-architecture.md` |
| 15 | ADR-014: API Style | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-014-api-style.md` |
| 16 | ADR-015: Multi-Region Expansion Strategy | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-015-multi-region-expansion.md` |
| 17 | ADR-XXXX: [Decision Title] | ✅ decided | 🟢 High | `docs/architecture/adr/ADR-template.md` |
| 18 | STAYOS — 18: KEY DECISIONS | ✅ decided | 🟡 Medium | `docs/phase--1/reports/18_KEY_DECISIONS.md` |

---

## Decided / Accepted

### ✅ Decision Log — StayOS

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `DECISION_LOG.md`

**Decision:**

WhatsApp is the primary communication channel for all guest–host interaction, booking notifications, check-in instructions, and customer support. Phase 0 manual operations run entirely through WhatsApp. Phase 1 integrates WhatsApp Business API for automated notifications and support escalation. Platform-native messaging is supplementary, not primary.

**Reason / Context:**

Two primary revenue models are available: (1) commission-only marketplace (take rate on each booking) and (2) B2B SaaS subscription (monthly fee from property managers for platform access). Each has different implications for host acquisition, pricing strategy, and investor narrative. The Phase -1 panel identified commission tolerance as an unknown that must be validated through host interviews.

**Tradeoffs / Consequences:**

- **Positive**: Two revenue streams; aligned incentives with hosts; predictable baseline from SaaS. - **Negative**: More complex product (must build SaaS features in Phase 2). - **Neutral**: Commission structure validated by host interviews before launch commitment.

**Alternatives Considered:**

- **Commission-only**: Standard marketplace model. Simpler. Accepted as the core revenue. - **SaaS-only**: Predictable recurring revenue. Rejected as primary — reduces supply motivation to maximize bookings. - **Hybrid (proposed)**: Combines booking-aligned commission with recurring SaaS for property managers who want advanced tools.

---

### ✅ ADR-001: Frontend Framework

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-001-frontend-framework.md`

**Decision:**

**Next.js (App Router, TypeScript)** ---

---

### ✅ ADR-002: Backend Runtime

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-002-backend-runtime.md`

**Decision:**

**Python 3.11+ with FastAPI (ASGI / uvicorn)** ORM: **SQLAlchemy 2.0** (async-capable, PostGIS-compatible via GeoAlchemy2) Validation: **Pydantic v2** (built into FastAPI) ---

---

### ✅ ADR-003: Payment Provider Architecture

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-003-payment-provider.md`

**Decision:**

**Paymob (primary) + Stripe (international cards only) — Hybrid Architecture** | Use Case | Processor | |---------|-----------| | Fawry (cash/kiosk) | Paymob | | Meeza (Egyptian debit) | Paymob | | Vodafone Cash (mobile wallet) | Paymob | | InstaPay (Egyptian bank transfer) | Paymob | | Egyptian Visa/Mastercard (local banks) | Paymob | | International Visa/Mastercard (GCC, tourist) | Stripe | | Apple Pay / Google Pay (international) | Stripe | **Fawry is routed through Paymob's Fawry …

---

### ✅ ADR-004: AI Provider Architecture

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-004-ai-provider.md`

**Decision:**

**Phase 1–2: Anthropic Claude API (claude-sonnet-4-6 or latest Sonnet model)** **Phase 3+: Evaluate Vertex AI (for MENA data residency) or self-hosted Arabic LLM (Jais) for at-scale Arabic NLP** **Phase 1 Implementation**: Zero AI. Rule-based pricing only. No Claude API calls in production Phase 1 code. **Phase 2 First Use**: Claude API for: - Arabic property description generation (host onboarding) - Structured pricing recommendations (rule-based → ML-assisted transition) - Support ticket …

---

### ✅ ADR-005: Database Strategy

- **Status:** decided
- **Confidence:** 🟡 Medium
- **Source:** `docs/architecture/adr/ADR-005-database-strategy.md`

---

### ✅ ADR-006: Authentication Strategy

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-006-authentication-strategy.md`

**Decision:**

**Social OAuth**: Firebase Authentication (Google + Apple Sign-In) **OTP**: Twilio Verify API (confirmed) **Session tokens**: Stateless JWT (RS256) + Redis refresh token store **KYC Document Verification**: AWS Rekognition + Textract (Phase 1) — upgrade to Sumsub if CBE compliance requires AML reporting in Phase 2 ---

---

### ✅ ADR-007: Deployment Strategy

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-007-deployment-strategy.md`

**Decision:**

**AWS as primary cloud provider** + **Vercel for Next.js frontend** **Primary AWS Region**: `me-central-1` (UAE — Abu Dhabi) **Secondary AWS Region (DR only)**: `me-south-1` (Bahrain) **Rationale for Hybrid**: - Vercel is the optimal host for Next.js (ADR-001) — zero-config deployment, ISR, edge functions - AWS hosts all backend services, databases, and file storage in Middle East region - Data never leaves AWS Middle East; Vercel only serves the frontend (no sensitive data)

---

### ✅ ADR-008: Realtime Architecture

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-008-realtime-architecture.md`

**Decision:**

**Server-Sent Events (SSE) for Phase 1** - Calendar availability changes → SSE stream on listing detail page - Booking confirmation → SSE stream on checkout page - OpsManager ticket assignments → SSE stream on field staff app **Redis pub/sub** (from ADR-005) serves as the message bus between FastAPI instances and SSE streams. **If Phase 2 introduces live guest-host chat**: Upgrade to WebSocket at that point. The SSE abstraction layer makes this migration additive (add WebSocket handler; keep …

---

### ✅ ADR-009: Storage Strategy

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-009-storage-strategy.md`

**Decision:**

**AWS S3 with three-bucket architecture** (listings / kyc / ops) in `me-central-1` (UAE, per ADR-007). ---

---

### ✅ ADR-010: Search Architecture

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-010-search-architecture.md`

**Decision:**

**Phase 1**: PostgreSQL full-text search with `pg_trgm` (trigram similarity) + Arabic `unaccent` normalization + English `english` dictionary. **Phase 2** (at 10K+ listings or when Arabic search quality is a retention signal): Migrate to **Algolia** for full-text search (Arabic morphological stemming). **Geo-spatial always**: PostGIS (confirmed — not changing). **Map rendering always**: Google Maps API with Arabic locale (confirmed — not changing). ---

---

### ✅ ADR-011: Notification Architecture

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-011-notification-architecture.md`

**Decision:**

**WhatsApp Business API (primary) + AWS SES email (secondary) + Twilio (OTP only) + Firebase Cloud Messaging (in-app push)** All notification dispatch is **asynchronous** — dispatched via Celery tasks (ADR-012), never blocking the primary request path. ---

---

### ✅ ADR-012: Queue and Background Jobs

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-012-queue-background-jobs.md`

**Decision:**

**Celery 5.x + Redis (message broker) + Celery Beat (scheduler)** Redis persistence: AOF (append-only file) enabled — tasks survive Redis restart. ---

---

### ✅ ADR-013: Event-Driven Architecture

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-013-event-driven-architecture.md`

**Decision:**

**Celery task chains as the internal event bus** for Phase 1. **Pattern**: 1. Domain state change occurs in PostgreSQL (within a transaction) 2. After successful commit, a Celery task is dispatched (`task.apply_async`) 3. Celery task represents the event and triggers all downstream consumers **Phase 3 upgrade path**: When StayOS splits into physical microservices, replace Celery event tasks with AWS EventBridge or Kafka. The consumer logic (the code inside each task) is unchanged — only the …

---

### ✅ ADR-014: API Style

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-014-api-style.md`

**Decision:**

**REST API with OpenAPI 3.0 (auto-generated by FastAPI)**

---

### ✅ ADR-015: Multi-Region Expansion Strategy

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-015-multi-region-expansion.md`

**Decision:**

**Locale-aware, multi-currency, pluggable payment architecture from Phase 1 Sprint 1.** ---

---

### ✅ ADR-XXXX: [Decision Title]

- **Status:** decided
- **Confidence:** 🟢 High
- **Source:** `docs/architecture/adr/ADR-template.md`

**Decision:**

[The decision we made. A clear statement of the decision in one or two sentences.]

**Reason / Context:**

[Background and problem statement. What is the issue we're facing that requires a decision? What are the driving forces? What is the impact of not making a decision?]

---

### ✅ STAYOS — 18: KEY DECISIONS

- **Status:** decided
- **Confidence:** 🟡 Medium
- **Source:** `docs/phase--1/reports/18_KEY_DECISIONS.md`

---
