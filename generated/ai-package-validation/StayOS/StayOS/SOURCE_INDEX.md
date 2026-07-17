<!-- tokens: 4722 / budget 2500 -->

# Source Index — StayOS

## Annotated Tree

`StayOS/` — project root
  └── `.github/` — CI/CD and repository automation
      └── `.github/ISSUE_TEMPLATE/` — project directory
      └── `.github/labels/` — project directory
      └── `.github/PULL_REQUEST_TEMPLATE/` — project directory
      └── `.github/workflows/` — project directory
  └── `ai_agents/` — project directory
  └── `alembic/` — project directory
      └── `alembic/versions/` — project directory
  └── `apps/` — project directory
      └── `apps/web/` — project directory
          └── `apps/web/app/` — source code and implementation
          └── `apps/web/lib/` — source code and implementation
          └── `apps/web/messages/` — project directory
  └── `archive/` — project directory
      └── `archive/legacy/` — project directory
          └── `archive/legacy/phase-2-product/` — project directory
          └── `archive/legacy/phase-3-customer/` — project directory
          └── `archive/legacy/phase-4-egypt/` — project directory
      └── `archive/raw-ai-output/` — project directory
      └── `archive/raw-prompts/` — project directory
  └── `business/` — project directory
      └── `business/financial/` — project directory
      └── `business/product/` — project directory
      └── `business/roadmap/` — project directory
      └── `business/sprint/` — project directory
  └── `docs/` — documentation and guides
      └── `docs/02_product/` — project directory
      └── `docs/03_customer_experience/` — project directory
      └── `docs/architecture/` — project directory
          └── `docs/architecture/adr/` — project directory
      └── `docs/archive/` — project directory
      └── `docs/phase--1/` — project directory
          └── `docs/phase--1/reports/` — project directory
          └── `docs/phase--1/risks/` — project directory
      └── `docs/standards/` — project directory
      └── `docs/system-design/` — project directory
      └── `docs/templates/` — project directory
  └── `infra/` — project directory
      └── `infra/docker/` — project directory
          └── `infra/docker/api/` — source code and implementation
      └── `infra/terraform/` — project directory
  └── `research/` — project directory
      └── `research/competitor/` — project directory
      └── `research/feature_evaluation/` — project directory
      └── `research/interviews/` — project directory
      └── `research/market/` — project directory
      └── `research/risk/` — project directory
  └── `scripts/` — scripts and executables
  └── `src/` — source code and implementation
      └── `src/app/` — source code and implementation
          └── `src/app/shared/` — project directory
  └── `tests/` — test suite
  └── `tools/` — # Documentation Extraction Utility  ## Purpose This tool parses exported conversation files and splits them into individ
      └── `tools/repository_intelligence/` — # Repository Intelligence Toolkit  A modular Python suite for deep repository analysis

## Document Index

| Path | Category | Date | Summary | Authority |
| --- | --- | --- | --- | --- |
| `ARCHITECTURE.md` | architecture | — | ARCHITECTURE.md — System Architecture | canonical (by recency; no declared status) |
| `ARCHITECTURE_FREEZE.md` | architecture | 2026-07-13 | **Status**: FROZEN **Date**: 2026-07-13 **Authority**: Islam Elbaz (Founder) **P | canonical (by recency; no declared status) |
| `DECISION_LOG.md` | decision | 2026-07-13 | **Version**: 2.0.0 **Last Updated**: 2026-07-13 **Maintainer**: Islam Elbaz (Fou | superseded |
| `PROJECT_VISION.md` | vision | 2026-07-13 | **Version**: 2.0.0 **Last Updated**: 2026-07-13 **Maintainer**: Islam Elbaz (Fou | canonical (by recency; no declared status) |
| `README.md` | readme | — | **The AI-Powered Accommodation Operating System for MENA** | canonical (by recency; no declared status) |
| `RISKS.md` | risk | 2026-07-13 | **Version**: 2.0.0 **Last Updated**: 2026-07-13 **Maintainer**: Islam Elbaz (Fou | historical |
| `ROADMAP.md` | roadmap | 2026-07-13 | **Version**: 2.0.0 **Last Updated**: 2026-07-13 **Maintainer**: Islam Elbaz (Fou | canonical (by recency; no declared status) |
| `business/roadmap/roadmap_template.md` | roadmap | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: Product Team | historical |
| `docs/02_product/BUSINESS_RULES.md` | other | — | 1. Core Identity & Platform Compliance (KYC) | canonical (by recency; no declared status) |
| `docs/02_product/ENGINEERING_BACKLOG.md` | other | — | 1. EPIC: Core Identity & Universal Authentication (P0) | canonical (by recency; no declared status) |
| `docs/02_product/FEATURE_CATALOG.md` | other | — | FC-01: Universal AuthGate & Identity Profiler | canonical (by recency; no declared status) |
| `docs/02_product/FEATURE_DEPENDENCY_MAP.md` | other | — | \| Identifier & Feature Title \| Direct Structural Dependencies \| Blocks Downst | canonical (by recency; no declared status) |
| `docs/02_product/FLOWS.md` | other | — | 1. Unified Search, Booking, and Payment Processing Flow | canonical (by recency; no declared status) |
| `docs/02_product/LEAN_PRODUCT.md` | other | — | 1. Context Strategy: Technical Debt for Growth | canonical (by recency; no declared status) |
| `docs/02_product/MVP_FREEZE.md` | other | — | 1. Executive Summary: Core Scope Freeze | canonical (by recency; no declared status) |
| `docs/02_product/PRODUCT_NORMALIZATION_REPORT.md` | other | — | PRODUCT_NORMALIZATION_REPORT.md | canonical (by recency; no declared status) |
| `docs/02_product/USER_STORIES.md` | other | — | * **US-G01 (Discovery):** As an unauthenticated or authenticated guest, I want t | canonical (by recency; no declared status) |
| `docs/03_customer_experience/CUSTOMER_JOURNEY_BIBLE.md` | other | — | 1. Actor Profiles: The Human Foundation | canonical (by recency; no declared status) |
| `docs/03_customer_experience/DELIGHT_ENGINE.md` | other | — | As Chief Customer Experience Officer, the Delight Engine is our secret weapon. T | canonical (by recency; no declared status) |
| `docs/03_customer_experience/EXPERIENCE_RULES.md` | other | — | As Chief Customer Experience Officer, I am establishing these non-negotiable per | canonical (by recency; no declared status) |
| `docs/03_customer_experience/TRUST_FRAMEWORK.md` | other | — | As Chief Customer Experience Officer, I am establishing the StayOS Trust Framewo | canonical (by recency; no declared status) |
| `docs/DEPENDENCY_GRAPH.md` | other | 2026-07-13 | **Version**: 1.0.0 **Sprint**: 2 — Repository Intelligence Layer **Generated**:  | canonical (by recency; no declared status) |
| `docs/DOCUMENT_MAP.md` | other | 2026-07-13 | **Version**: 1.0.0 **Sprint**: 2 — Repository Intelligence Layer **Generated**:  | canonical (by recency; no declared status) |
| `docs/ENGINEERING_MASTER_PLAN.md` | other | 2026-07-13 | **Status**: ACTIVE — Engineering Mode Entry Document   **Scope**: MVP v1 (65 SP) | canonical (by recency; no declared status) |
| `docs/ENGINEERING_PROGRESS.md` | other | 2026-07-13 | ENGINEERING_PROGRESS.md — Sprint 0 Progress Report | canonical (by recency; no declared status) |
| `docs/MANIFEST.md` | other | 2026-07-13 | **Version**: 1.0.0 **Sprint**: 2 — Repository Intelligence Layer **Generated**:  | canonical (by recency; no declared status) |
| `docs/MVP_SLICE.md` | other | 2026-07-13 | MVP_SLICE.md — Implementation Contract | superseded |
| `docs/OWNERSHIP_MATRIX.md` | other | 2026-07-13 | **Version**: 1.0.0 **Sprint**: 2 — Repository Intelligence Layer **Generated**:  | canonical (by recency; no declared status) |
| `docs/SINGLE_SOURCE_OF_TRUTH.md` | other | 2026-07-13 | Single Source of Truth — StayOS | canonical (by recency; no declared status) |
| `docs/architecture/adr/ADR-001-frontend-framework.md` | decision | 2026-07-13 | **Status**: Accepted **Date**: 2026-07-13 **Decision Maker**: Founder (Islam Elb | historical |
| `docs/architecture/adr/ADR-002-backend-runtime.md` | decision | 2026-07-13 | **Status**: Accepted **Date**: 2026-07-13 **Decision Maker**: Founder (Islam Elb | historical |
| `docs/architecture/adr/ADR-003-payment-provider.md` | decision | 2026-07-13 | ADR-003: Payment Provider Architecture | historical |
| `docs/architecture/adr/ADR-004-ai-provider.md` | decision | 2026-07-13 | ADR-004: AI Provider Architecture | historical |
| `docs/architecture/adr/ADR-005-database-strategy.md` | decision | 2026-07-13 | **Status**: Accepted **Date**: 2026-07-13 **Decision Maker**: Founder (Islam Elb | historical |
| `docs/architecture/adr/ADR-006-authentication-strategy.md` | decision | 2026-07-13 | ADR-006: Authentication Strategy | historical |
| `docs/architecture/adr/ADR-007-deployment-strategy.md` | decision | 2026-07-13 | **Status**: Accepted **Date**: 2026-07-13 **Decision Maker**: Founder (Islam Elb | historical |
| `docs/architecture/adr/ADR-008-realtime-architecture.md` | decision | 2026-07-13 | **Status**: Accepted **Date**: 2026-07-13 **Decision Maker**: Founder (Islam Elb | historical |
| `docs/architecture/adr/ADR-009-storage-strategy.md` | decision | 2026-07-13 | **Status**: Accepted **Date**: 2026-07-13 **Decision Maker**: Founder (Islam Elb | historical |
| `docs/architecture/adr/ADR-010-search-architecture.md` | decision | 2026-07-13 | **Status**: Accepted **Date**: 2026-07-13 **Decision Maker**: Founder (Islam Elb | historical |
| `docs/architecture/adr/ADR-011-notification-architecture.md` | decision | 2026-07-13 | ADR-011: Notification Architecture | historical |
| `docs/architecture/adr/ADR-012-queue-background-jobs.md` | decision | 2026-07-13 | ADR-012: Queue and Background Jobs | historical |
| `docs/architecture/adr/ADR-013-event-driven-architecture.md` | decision | 2026-07-13 | ADR-013: Event-Driven Architecture | historical |
| `docs/architecture/adr/ADR-014-api-style.md` | decision | 2026-07-13 | **Status**: Accepted **Date**: 2026-07-13 **Decision Maker**: Founder (Islam Elb | historical |
| `docs/architecture/adr/ADR-015-multi-region-expansion.md` | decision | 2026-07-13 | ADR-015: Multi-Region Expansion Strategy | historical |
| `docs/architecture/adr/ADR-template.md` | decision | — | **Status**: [Proposed \| Accepted \| Rejected \| Deprecated \| Superseded]   **D | superseded |
| `docs/phase--1/INDEX.md` | other | 2026-07-13 | STAYOS — PHASE -1: MASTER INDEX **Date:** 2026-07-13 **Version:** 1.0 **Status:* | canonical (by recency; no declared status) |
| `docs/phase--1/reports/01_EXECUTIVE_SUMMARY.md` | other | 2026-07-13 | STAYOS — PHASE -1: EXECUTIVE SUMMARY **Classification:** CONFIDENTIAL — FOUNDER  | canonical (by recency; no declared status) |
| `docs/phase--1/reports/02_PRE_MORTEM.md` | other | 2026-07-13 | STAYOS — 02: PRE-MORTEM ANALYSIS **Classification:** CONFIDENTIAL **Date:** 2026 | canonical (by recency; no declared status) |
| `docs/phase--1/reports/03_STARTUP_KILL_REPORT.md` | other | 2026-07-13 | STAYOS — 03: STARTUP KILL REPORT **Classification:** CONFIDENTIAL **Date:** 2026 | historical |
| `docs/phase--1/reports/04_ASSUMPTION_ANALYSIS.md` | other | 2026-07-13 | STAYOS — 04: ASSUMPTION ANALYSIS **Classification:** CONFIDENTIAL **Date:** 2026 | canonical (by recency; no declared status) |
| `docs/phase--1/reports/05_MARKET_HYPOTHESES.md` | other | 2026-07-13 | STAYOS — 05: MARKET HYPOTHESES **Classification:** CONFIDENTIAL **Date:** 2026-0 | canonical (by recency; no declared status) |
| `docs/phase--1/reports/13_FOUNDER_MISTAKES.md` | interview | 2026-07-13 | STAYOS — 13: FOUNDER MISTAKES **Classification:** CONFIDENTIAL **Date:** 2026-07 | canonical (by recency; no declared status) |
| `docs/phase--1/reports/14_FAILURE_SCENARIOS.md` | other | 2026-07-13 | STAYOS — 14: FAILURE SCENARIOS **Classification:** CONFIDENTIAL **Date:** 2026-0 | canonical (by recency; no declared status) |
| `docs/phase--1/reports/15_SUCCESS_FACTORS.md` | other | 2026-07-13 | STAYOS — 15: SUCCESS FACTORS **Classification:** CONFIDENTIAL **Date:** 2026-07- | canonical (by recency; no declared status) |
| `docs/phase--1/reports/16_REQUIRED_VALIDATIONS.md` | other | 2026-07-13 | STAYOS — 16: REQUIRED VALIDATIONS **Classification:** CONFIDENTIAL **Date:** 202 | canonical (by recency; no declared status) |
| `docs/phase--1/reports/17_UNKNOWNS.md` | other | 2026-07-13 | STAYOS — 17: UNKNOWNS **Classification:** CONFIDENTIAL **Date:** 2026-07-13 **Pu | canonical (by recency; no declared status) |
| `docs/phase--1/reports/18_KEY_DECISIONS.md` | decision | 2026-07-13 | STAYOS — 18: KEY DECISIONS **Classification:** CONFIDENTIAL **Date:** 2026-07-13 | canonical (by recency; no declared status) |
| `docs/phase--1/reports/19_EXECUTION_ORDER.md` | other | 2026-07-13 | STAYOS — 19: EXECUTION ORDER **Classification:** CONFIDENTIAL **Date:** 2026-07- | historical |
| `docs/phase--1/reports/20_NEXT_PHASE.md` | other | 2026-07-13 | STAYOS — 20: NEXT PHASE (PHASE 0) **Classification:** CONFIDENTIAL **Date:** 202 | canonical (by recency; no declared status) |
| `docs/phase--1/risks/06_RISK_REGISTER.md` | risk | 2026-07-13 | STAYOS — 06: MASTER RISK REGISTER **Classification:** CONFIDENTIAL **Date:** 202 | canonical (by recency; no declared status) |
| `docs/phase--1/risks/07_BUSINESS_RISKS.md` | risk | 2026-07-13 | STAYOS — 07: BUSINESS RISKS (100) **Classification:** CONFIDENTIAL **Date:** 202 | historical |
| `docs/phase--1/risks/08_TECHNICAL_RISKS.md` | risk | 2026-07-13 | STAYOS — 08: TECHNICAL RISKS (100) **Classification:** CONFIDENTIAL **Date:** 20 | historical |
| `docs/phase--1/risks/09_LEGAL_RISKS.md` | risk | 2026-07-13 | STAYOS — 09: LEGAL RISKS (100) **Classification:** CONFIDENTIAL **Date:** 2026-0 | historical |
| `docs/phase--1/risks/10_MARKETPLACE_RISKS.md` | risk | 2026-07-13 | STAYOS — 10: MARKETPLACE RISKS (100) **Classification:** CONFIDENTIAL **Date:**  | canonical (by recency; no declared status) |
| `docs/phase--1/risks/11_FINANCIAL_RISKS.md` | risk | 2026-07-13 | STAYOS — 11: FINANCIAL RISKS (100) **Classification:** CONFIDENTIAL **Date:** 20 | canonical (by recency; no declared status) |
| `docs/phase--1/risks/12_COMPETITIVE_RISKS.md` | risk | 2026-07-13 | STAYOS — 12: COMPETITIVE RISKS (100) **Classification:** CONFIDENTIAL **Date:**  | canonical (by recency; no declared status) |
| `docs/standards/commit_conventions.md` | standards | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: Technical Le | canonical (by recency; no declared status) |
| `docs/standards/documentation_guide.md` | standards | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: Documentatio | historical |
| `docs/standards/folder_conventions.md` | standards | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: Technical Le | canonical (by recency; no declared status) |
| `docs/standards/markdown_standards.md` | standards | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: Documentatio | superseded |
| `docs/standards/naming_conventions.md` | standards | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: Technical Le | canonical (by recency; no declared status) |
| `docs/standards/repository_standards.md` | standards | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: Technical Le | canonical (by recency; no declared status) |
| `docs/system-design/01_SYSTEM_OVERVIEW.md` | other | — | **Cross-references**: [ARCHITECTURE.md](../../ARCHITECTURE.md) · [MASTER_CONTEXT | canonical (by recency; no declared status) |
| `docs/system-design/02_DOMAIN_DRIVEN_DESIGN.md` | other | — | **Cross-references**: [01_SYSTEM_OVERVIEW.md](01_SYSTEM_OVERVIEW.md) · [05_DATAB | canonical (by recency; no declared status) |
| `docs/system-design/03_MICROSERVICES.md` | other | — | 03 — Services (Modular Monolith → Microservices Roadmap) | canonical (by recency; no declared status) |
| `docs/system-design/04_API_SPECIFICATION.md` | specification | — | **Cross-references**: [03_MICROSERVICES.md](03_MICROSERVICES.md) · [08_RBAC.md]( | superseded |
| `docs/system-design/05_DATABASE_DESIGN.md` | other | — | **Cross-references**: [02_DOMAIN_DRIVEN_DESIGN.md](02_DOMAIN_DRIVEN_DESIGN.md) · | canonical (by recency; no declared status) |
| `docs/system-design/06_EVENT_CATALOG.md` | other | — | **Cross-references**: [02_DOMAIN_DRIVEN_DESIGN.md](02_DOMAIN_DRIVEN_DESIGN.md) · | canonical (by recency; no declared status) |
| `docs/system-design/07_SEQUENCE_DIAGRAMS.md` | other | — | **Cross-references**: [06_EVENT_CATALOG.md](06_EVENT_CATALOG.md) · [03_MICROSERV | canonical (by recency; no declared status) |
| `docs/system-design/08_RBAC.md` | other | — | 08 — Role-Based Access Control (RBAC) | canonical (by recency; no declared status) |
| `docs/system-design/09_EXTERNAL_SERVICES.md` | other | — | **Cross-references**: [01_SYSTEM_OVERVIEW.md](01_SYSTEM_OVERVIEW.md) · [ADR-003] | canonical (by recency; no declared status) |
| `docs/system-design/10_SECURITY_MODEL.md` | other | — | **Cross-references**: [08_RBAC.md](08_RBAC.md) · [09_EXTERNAL_SERVICES.md](09_EX | canonical (by recency; no declared status) |
| `docs/system-design/11_DEPLOYMENT_ARCHITECTURE.md` | architecture | — | **Cross-references**: [01_SYSTEM_OVERVIEW.md](01_SYSTEM_OVERVIEW.md) · [ADR-007] | canonical (by recency; no declared status) |
| `docs/system-design/12_SCALABILITY_PLAN.md` | other | — | **Cross-references**: [11_DEPLOYMENT_ARCHITECTURE.md](11_DEPLOYMENT_ARCHITECTURE | canonical (by recency; no declared status) |
| `docs/system-design/13_IMPLEMENTATION_ORDER.md` | other | — | **Cross-references**: [14_ENGINEERING_BACKLOG.md](14_ENGINEERING_BACKLOG.md) · [ | canonical (by recency; no declared status) |
| `docs/system-design/14_ENGINEERING_BACKLOG.md` | other | — | **Cross-references**: [13_IMPLEMENTATION_ORDER.md](13_IMPLEMENTATION_ORDER.md) · | canonical (by recency; no declared status) |
| `docs/system-design/15_MASTER_BLUEPRINT.md` | other | 2026-07-13 | **Status**: Implementation-Ready Engineering Blueprint   **Phase**: Phase 1 MVP  | canonical (by recency; no declared status) |
| `docs/templates/prompt_template.md` | other | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: AI Team   ** | historical |
| `research/interviews/interview_template.md` | interview | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: Research Tea | canonical (by recency; no declared status) |
| `research/risk/risk_template.md` | risk | 2026-07-12 | **Version**: 1.0.0   **Last Updated**: 2026-07-12   **Maintainer**: Project Lead | canonical (by recency; no declared status) |
| _1 earlier/historical draft(s) at `readme_` | | | | historical |

## Retrieval Pointers

- For orientation: `README.md`
- For architecture / system design: `ARCHITECTURE.md`
- For roadmap / priorities: `ROADMAP.md`
- For decisions / ADRs: `DECISION_LOG.md`
- For orientation: `README.md`