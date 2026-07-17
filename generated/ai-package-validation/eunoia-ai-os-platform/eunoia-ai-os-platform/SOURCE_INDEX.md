<!-- tokens: 8490 / budget 4000 -->

# Source Index — eunoia-ai-os-platform

## Annotated Tree

`eunoia-ai-os-platform/` — project root
  └── `.github/` — CI/CD and repository automation
      └── `.github/workflows/` — project directory
  └── `audit/` — project directory
  └── `docs/` — # Eunoia AI OS — Engineering Knowledge Base  > **Single Source of Truth
      └── `docs/architecture/` — project directory
      └── `docs/devops/` — project directory
      └── `docs/exhibition-audit/` — project directory
      └── `docs/exhibition-final/` — project directory
      └── `docs/exhibition-live/` — project directory
      └── `docs/knowledge/` — project directory
      └── `docs/operations/` — project directory
          └── `docs/operations/grafana/` — project directory
      └── `docs/runbooks/` — project directory
      └── `docs/sprint-0.9/` — project directory
      └── `docs/sprint-0.95/` — project directory
      └── `docs/workspace-intelligence/` — project directory
  └── `downloads/` — project directory
      └── `downloads/reference/` — project directory
  └── `knowledge/` — project directory
      └── `knowledge/archive/` — project directory
      └── `knowledge/assets/` — static assets
          └── `knowledge/assets/brand/` — project directory
          └── `knowledge/assets/clients/` — project directory
          └── `knowledge/assets/company/` — project directory
          └── `knowledge/assets/contracts/` — project directory
          └── `knowledge/assets/faqs/` — project directory
          └── `knowledge/assets/marketing/` — project directory
          └── `knowledge/assets/media/` — project directory
          └── `knowledge/assets/projects/` — project directory
          └── `knowledge/assets/raw/` — project directory
          └── `knowledge/assets/reference/` — project directory
          └── `knowledge/assets/services/` — project directory
          └── `knowledge/assets/sops/` — project directory
      └── `knowledge/checksums/` — project directory
      └── `knowledge/contracts/` — # Contracts  This directory contains API contract definitions for the Knowledge Cloud API
      └── `knowledge/dictionaries/` — project directory
          └── `knowledge/dictionaries/ai/` — project directory
          └── `knowledge/dictionaries/business/` — project directory
          └── `knowledge/dictionaries/cities/` — project directory
          └── `knowledge/dictionaries/companies/` — project directory
          └── `knowledge/dictionaries/countries/` — project directory
          └── `knowledge/dictionaries/crm/` — project directory
          └── `knowledge/dictionaries/industries/` — project directory
          └── `knowledge/dictionaries/marketing/` — project directory
          └── `knowledge/dictionaries/people/` — project directory
          └── `knowledge/dictionaries/products/` — project directory
          └── `knowledge/dictionaries/services/` — project directory
          └── `knowledge/dictionaries/system/` — project directory
          └── `knowledge/dictionaries/technologies/` — project directory
      └── `knowledge/docs/` — documentation and guides
      └── `knowledge/embeddings/` — project directory
      └── `knowledge/extracted/` — project directory
          └── `knowledge/extracted/clients/` — project directory
          └── `knowledge/extracted/company/` — project directory
          └── `knowledge/extracted/entities/` — project directory
          └── `knowledge/extracted/faqs/` — project directory
          └── `knowledge/extracted/projects/` — project directory
          └── `knowledge/extracted/relationships/` — project directory
          └── `knowledge/extracted/services/` — project directory
          └── `knowledge/extracted/sops/` — project directory
          └── `knowledge/extracted/taxonomy/` — project directory
      └── `knowledge/generator/` — project directory
      └── `knowledge/glossary/` — project directory
      └── `knowledge/graph/` — project directory
      └── `knowledge/index/` — project directory
      └── `knowledge/manifests/` — project directory
      └── `knowledge/objects/` — project directory
      └── `knowledge/packs/` — project directory
          └── `knowledge/packs/demo-enterprise-v1/` — project directory
      └── `knowledge/processed/` — project directory
          └── `knowledge/processed/assets/` — static assets
          └── `knowledge/processed/chunks/` — project directory
          └── `knowledge/processed/entities/` — project directory
          └── `knowledge/processed/index/` — project directory
          └── `knowledge/processed/search/` — project directory
      └── `knowledge/prompts/` — project directory
      └── `knowledge/reports/` — project directory
          └── `knowledge/reports/duplicates/` — project directory
          └── `knowledge/reports/imports/` — project directory
          └── `knowledge/reports/quality/` — project directory
          └── `knowledge/reports/statistics/` — project directory
      └── `knowledge/schemas/` — project directory
      └── `knowledge/scripts/` — # Scripts  This directory contains automation scripts for Knowledge Cloud operations
      └── `knowledge/taxonomy/` — project directory
      └── `knowledge/templates/` — project directory
          └── `knowledge/templates/import/` — project directory
      └── `knowledge/tools/` — # Tools  This directory contains CLI tools and utilities for managing the Knowledge Cloud
      └── `knowledge/uploads/` — project directory
  └── `ops/` — project directory
      └── `ops/backup/` — project directory
      └── `ops/deploy/` — project directory
      └── `ops/docs/` — documentation and guides
      └── `ops/maintenance/` — project directory
      └── `ops/monitoring/` — project directory
      └── `ops/restore/` — project directory
      └── `ops/scripts/` — scripts and executables
  └── `public/` — static assets
  └── `scripts/` — scripts and executables
      └── `scripts/exhibition/` — # Exhibition Scripts  Automation suite for Eunoia AI OS exhibition readiness
      └── `scripts/knowledge/` — project directory
      └── `scripts/launch/` — # Launch Automation Scripts  **Purpose**: Reduce manual production launch work to <30 minutes   **Created**: 2026-07-07 
  └── `secrets/` — project directory
  └── `src/` — source code and implementation
      └── `src/app/` — source code and implementation
          └── `src/app/_landing/` — project directory
          └── `src/app/api/` — source code and implementation
          └── `src/app/auth/` — project directory
          └── `src/app/dashboard/` — project directory
          └── `src/app/invite/` — project directory
          └── `src/app/login/` — project directory
          └── `src/app/onboarding/` — project directory
          └── `src/app/privacy/` — project directory
          └── `src/app/signup/` — project directory
          └── `src/app/terms/` — project directory
      └── `src/lib/` — source code and implementation
          └── `src/lib/ai/` — project directory
          └── `src/lib/auth/` — project directory
          └── `src/lib/health/` — project directory
          └── `src/lib/knowledge/` — project directory
          └── `src/lib/logger/` — project directory
          └── `src/lib/stripe/` — project directory
          └── `src/lib/supabase/` — project directory
  └── `supabase/` — project directory
      └── `supabase/migrations/` — project directory
  └── `tools/` — project directory
      └── `tools/bootstrap/` — project directory

## Document Index

| Path | Category | Date | Summary | Authority |
| --- | --- | --- | --- | --- |
| `BILLING_ARCHITECTURE.md` | architecture | — | Eunoia AI OS uses a Stripe-based subscription billing system designed for multi- | canonical (by recency; no declared status) |
| `FIRST_CUSTOMER_RISK_REPORT.md` | risk | 2026-07-07 | FIRST CUSTOMER RISK REPORT **Repository**: eunoia-ai-os-platform   **Date**: 202 | canonical (by recency; no declared status) |
| `INVESTOR_READINESS.md` | business | 2026-07-07 | INVESTOR READINESS **Eunoia AI OS — Pre-Seed Investment Technical Due Diligence* | canonical (by recency; no declared status) |
| `README.md` | readme | — | AI Operating System for hotels, resorts, hospitality groups, and diving centers  | canonical (by recency; no declared status) |
| `audit/architecture.md` | architecture | — | Architecture Audit — Eunoia AI OS | superseded |
| `audit/roadmap.md` | roadmap | — | Recommended Roadmap — Eunoia AI OS | canonical (by recency; no declared status) |
| `docs/00_PROJECT_MASTER_CONTEXT.md` | other | — | > The single reference document for anyone joining this project cold. | canonical (by recency; no declared status) |
| `docs/01_EXECUTIVE_SUMMARY.md` | other | — | Eunoia AI OS is a multi-tenant SaaS platform that gives hospitality businesses i | canonical (by recency; no declared status) |
| `docs/02_PRODUCT.md` | other | — | Complete documentation of every page, feature, and user workflow. | historical |
| `docs/03_BUSINESS.md` | other | — | Become the AI operating system of choice for hospitality businesses across the M | canonical (by recency; no declared status) |
| `docs/04_ARCHITECTURE.md` | architecture | — | PUBLIC_ROUTES = ["/login", "/signup", "/auth/callback", "/"] ``` | canonical (by recency; no declared status) |
| `docs/05_SYSTEM_DESIGN.md` | other | — | All 8 user-facing tables have `organization_id` as a foreign key. RLS policies r | canonical (by recency; no declared status) |
| `docs/06_DATABASE.md` | other | — | All database objects are in the `public` schema on a Supabase-managed PostgreSQL | historical |
| `docs/07_AI.md` | other | — | The AI system is a RAG (Retrieval-Augmented Generation) pipeline. It allows user | canonical (by recency; no declared status) |
| `docs/08_SECURITY.md` | other | — | **Application type**: Multi-tenant SaaS with organizational data isolation. | canonical (by recency; no declared status) |
| `docs/09_INFRASTRUCTURE.md` | other | — | The application is designed for Vercel deployment (evidenced by `.vercelignore`, | canonical (by recency; no declared status) |
| `docs/10_DEPLOYMENT.md` | other | — | Step-by-step guide to deploy Eunoia AI OS to production. | canonical (by recency; no declared status) |
| `docs/11_DEVOPS.md` | other | — | There is **no GitHub Actions CI pipeline**. Deployments happen via Vercel's buil | canonical (by recency; no declared status) |
| `docs/12_TESTING.md` | other | — | \| Test type \| Framework \| Files \| Coverage \| \|-----------\|-----------\|-- | canonical (by recency; no declared status) |
| `docs/13_PERFORMANCE.md` | other | — | Dashboard page fetches 3 datasets in parallel: ```typescript const [kpis, usageO | canonical (by recency; no declared status) |
| `docs/14_TECHNICAL_DEBT.md` | other | 2026-06-28 | All known technical debt verified against current source code (2026-06-28). Cate | canonical (by recency; no declared status) |
| `docs/15_ROADMAP.md` | roadmap | — | Core platform — everything a single property needs to get value from AI. | historical |
| `docs/16_CHANGELOG.md` | other | 2026-06-23 | Complete commit history with context on what changed and why. | canonical (by recency; no declared status) |
| `docs/17_DECISIONS.md` | decision | — | 17 — Architecture Decision Records | canonical (by recency; no declared status) |
| `docs/18_FILE_INVENTORY.md` | other | — | Every file in `eunoia-ai-os-platform`, its purpose, and status. | canonical (by recency; no declared status) |
| `docs/19_API_REFERENCE.md` | other | — | All routes, server actions, and Supabase RPCs in the application. | canonical (by recency; no declared status) |
| `docs/20_ENVIRONMENT.md` | other | — | Complete documentation of every environment variable. | canonical (by recency; no declared status) |
| `docs/21_OPERATIONS.md` | other | — | If `status` is `degraded`: - `checks.db = "unreachable"` → Supabase is down or U | canonical (by recency; no declared status) |
| `docs/22_INCIDENT_RESPONSE.md` | other | — | \| Level \| Description \| Response Time \| \|-------\|-------------\|---------- | canonical (by recency; no declared status) |
| `docs/23_BACKUP_RECOVERY.md` | other | — | No automated backups on the free tier. | canonical (by recency; no declared status) |
| `docs/24_RELEASE_PROCESS.md` | other | — | Eunoia AI OS uses continuous deployment via Vercel: | canonical (by recency; no declared status) |
| `docs/25_FUTURE_IDEAS.md` | other | — | Unscoped ideas for future exploration. Not committed to any timeline. | canonical (by recency; no declared status) |
| `docs/CODE_DOC_DIFF.md` | other | 2026-06-28 | CODE ↔ DOCUMENTATION DIFF ## Eunoia AI OS — Discrepancies, Dead Code, and Gaps | historical |
| `docs/COMMERCIAL_READINESS.md` | other | 2026-06-28 | COMMERCIAL READINESS ## Eunoia AI OS — Can This Product Be Sold Today? | canonical (by recency; no declared status) |
| `docs/CRM_MANUAL_QA.md` | other | — | CRM Manual QA Matrix — Sprint 1 | historical |
| `docs/CRM_RELEASE_NOTES.md` | other | 2026-07-03 | Complete CRM Production Platform | historical |
| `docs/DEPENDENCY_GRAPH.md` | other | 2026-06-28 | **Generated**: 2026-06-28   **Verified from**: package.json + source imports (no | canonical (by recency; no declared status) |
| `docs/FEATURE_COMPLETENESS.md` | other | 2026-06-28 | FEATURE COMPLETENESS ## Eunoia AI OS — Phase Completion by Feature | historical |
| `docs/FINAL_CTO_REPORT.md` | other | 2026-06-28 | FINAL CTO REPORT ## Eunoia AI OS — Complete Engineering Audit | canonical (by recency; no declared status) |
| `docs/FINAL_SCORE.md` | other | 2026-06-28 | FINAL SCORE ## Eunoia AI OS — Recalculated from Source Code | canonical (by recency; no declared status) |
| `docs/FOUNDER_REPORT.md` | interview | 2026-06-28 | FOUNDER REPORT ## Eunoia AI OS — Plain English Status as of 2026-06-28 | canonical (by recency; no declared status) |
| `docs/IMPLEMENTATION_MATRIX.md` | other | 2026-06-28 | IMPLEMENTATION MATRIX ## Eunoia AI OS — Feature Verification Audit | canonical (by recency; no declared status) |
| `docs/KNOWLEDGE_ARCHITECTURE.md` | architecture | — | The Knowledge Brain is the single source of truth for all content ingested into  | canonical (by recency; no declared status) |
| `docs/KNOWLEDGE_ASSET_LIFECYCLE.md` | other | — | \| State \| `AssetLifecycleStatus` \| Who sets it \| Description \| \|-------\|- | historical |
| `docs/KNOWLEDGE_EXTRACTION.md` | other | — | Knowledge Brain — Extraction Reference | historical |
| `docs/KNOWLEDGE_IMPORT_PIPELINE.md` | other | — | The Import Pipeline ingests raw content from heterogeneous sources (PDFs, CRM re | canonical (by recency; no declared status) |
| `docs/KNOWLEDGE_MODELS.md` | other | — | Knowledge Brain — Domain Models | historical |
| `docs/KNOWLEDGE_PIPELINE.md` | other | — | Knowledge Brain — Processing Pipeline | historical |
| `docs/KNOWLEDGE_REPOSITORY.md` | other | — | Knowledge Repository — Architecture & API Reference | historical |
| `docs/KNOWLEDGE_VERSIONING.md` | other | — | Knowledge Versioning — Immutable History Design | canonical (by recency; no declared status) |
| `docs/MASTER_CTO_HANDBOOK.md` | other | 2026-06-28 | MASTER CTO HANDBOOK ## Eunoia AI OS — Single Source of Truth | superseded |
| `docs/MASTER_FILE_INDEX.md` | other | 2026-06-28 | **Generated**: 2026-06-28   **Verified against**: Local source code (not from me | canonical (by recency; no declared status) |
| `docs/MASTER_TODO.md` | other | 2026-06-28 | MASTER TODO ## Eunoia AI OS — Complete Task List | canonical (by recency; no declared status) |
| `docs/MULTITENANT_ARCHITECTURE.md` | architecture | 2026-06-29 | Multi-Tenant Architecture — Eunoia AI OS | canonical (by recency; no declared status) |
| `docs/PROJECT_HEALTH.md` | other | 2026-06-28 | **Generated**: 2026-06-28   **Method**: Direct source code audit — zero assumpti | canonical (by recency; no declared status) |
| `docs/PROJECT_TIMELINE.md` | other | 2026-06-28 | PROJECT TIMELINE ## Eunoia AI OS — What Has Been Built, What Remains | canonical (by recency; no declared status) |
| `docs/QUICK_START_FOR_NEW_DEVELOPER.md` | other | — | Quick Start for New Developer ## Eunoia AI OS — Productive in 60 Minutes | canonical (by recency; no declared status) |
| `docs/RBAC_DESIGN.md` | other | 2026-06-29 | **Date**: 2026-06-29   **Sprint**: 4 — Enterprise Multi-Tenant Core   **Status** | canonical (by recency; no declared status) |
| `docs/RC1_CLEANUP_REPORT.md` | other | 2026-07-03 | **Date**: 2026-07-03   **Branch**: main   **Trigger**: All 13 migration verifica | canonical (by recency; no declared status) |
| `docs/RLS_AUDIT_REPORT.md` | other | 2026-06-29 | **Date**: 2026-06-29   **Auditor**: Claude Engineering OS (Principal Security En | canonical (by recency; no declared status) |
| `docs/SPRINT1_PRODUCTION_CHECKLIST.md` | other | — | Sprint 1 — Production Validation Checklist | historical |
| `docs/VERIFICATION_SUMMARY.md` | other | 2026-06-28 | VERIFICATION SUMMARY ## Eunoia AI OS — Final Documentation Audit Report | canonical (by recency; no declared status) |
| `docs/architecture/AI_OS_ALIGNMENT_REPORT.md` | architecture | — | AI OS — Knowledge Alignment Report | superseded |
| `docs/architecture/AI_OS_KNOWLEDGE_ALIGNMENT.md` | architecture | — | Purpose ------- This document defines which responsibilities remain in Eunoia AI | canonical (by recency; no declared status) |
| `docs/architecture/BOUNDARY_RULES.md` | architecture | — | Boundary Rules — AI OS ↔ Knowledge Cloud | canonical (by recency; no declared status) |
| `docs/architecture/INSTALLATION_PIPELINE.md` | architecture | — | Purpose ------- Describe the step-by-step install-time pipeline used by the KPM  | canonical (by recency; no declared status) |
| `docs/architecture/KNOWLEDGE_CONSUMER_SPEC.md` | architecture | — | Knowledge Consumer Specification | canonical (by recency; no declared status) |
| `docs/architecture/KNOWLEDGE_PACK_LIFECYCLE.md` | architecture | — | Overview -------- Defines the stages a Knowledge Pack traverses from authoring i | superseded |
| `docs/architecture/KNOWLEDGE_RESOLVER.md` | architecture | — | Purpose ------- Define how AI OS maps queries and context to installed Knowledge | canonical (by recency; no declared status) |
| `docs/architecture/MIGRATION_PLAN_FROM_KB2.md` | architecture | — | Migration Plan — KB2 → Knowledge Cloud + AI OS Consumer | superseded |
| `docs/architecture/PACKAGE_MANAGER_SPEC.md` | architecture | — | Knowledge Package Manager (KPM) — Spec | canonical (by recency; no declared status) |
| `docs/devops/BOOTSTRAP.md` | other | — | Single-command production environment configuration from a single source of trut | canonical (by recency; no declared status) |
| `docs/exhibition-audit/BUG_REPORT.md` | other | 2026-07-12 | BUG REPORT **Eunoia AI OS — All Issues Found During Audit**   **Date**: 2026-07- | canonical (by recency; no declared status) |
| `docs/exhibition-audit/COMPETITIVE_ANALYSIS.md` | other | 2026-07-12 | COMPETITIVE ANALYSIS **Eunoia AI OS vs. Major Alternatives**   **Date**: 2026-07 | canonical (by recency; no declared status) |
| `docs/exhibition-audit/CUSTOMER_DEMO_REPORT.md` | other | 2026-07-12 | CUSTOMER DEMO REPORT **Eunoia AI OS — Full Customer Journey Simulation**   **Dat | canonical (by recency; no declared status) |
| `docs/exhibition-audit/DEMO_SCRIPT.md` | other | — | DEMO SCRIPT **Eunoia AI OS — 5-Minute Exhibition Demo**   **Format**: Live walkt | historical |
| `docs/exhibition-audit/EXECUTIVE_SUMMARY.md` | other | 2026-07-12 | EXECUTIVE SUMMARY **Eunoia AI OS — Exhibition Readiness Audit**   **Date**: 2026 | canonical (by recency; no declared status) |
| `docs/exhibition-audit/FINAL_VERDICT.md` | other | 2026-07-12 | FINAL VERDICT **Eunoia AI OS — Tuesday Exhibition Readiness**   **Date**: 2026-0 | canonical (by recency; no declared status) |
| `docs/exhibition-audit/PRODUCT_SCORECARD.md` | other | 2026-07-12 | PRODUCT SCORECARD **Eunoia AI OS — Exhibition Readiness Assessment**   **Date**: | canonical (by recency; no declared status) |
| `docs/exhibition-audit/SALES_PLAYBOOK.md` | playbook | 2026-07-12 | SALES PLAYBOOK **Eunoia AI OS — Industry-Specific Presentation Guide**   **Date* | canonical (by recency; no declared status) |
| `docs/exhibition-audit/TOP_100_FIXES.md` | other | 2026-07-12 | TOP 100 FIXES **Eunoia AI OS — Ranked by Priority**   **Date**: 2026-07-12 | canonical (by recency; no declared status) |
| `docs/exhibition-final/02_FIXES_IMPLEMENTED.md` | other | 2026-07-12 | FIXES IMPLEMENTED **Session**: 2026-07-12 — Active Fixer Session   **Rule**: If  | canonical (by recency; no declared status) |
| `docs/exhibition-final/03_INFRASTRUCTURE_BLOCKERS.md` | other | — | INFRASTRUCTURE BLOCKERS **Priority-ordered list of non-code actions that must be | canonical (by recency; no declared status) |
| `docs/exhibition-final/04_SECURITY_AUDIT.md` | other | 2026-07-12 | SECURITY AUDIT **Date**: 2026-07-12   **Scope**: Full production codebase securi | canonical (by recency; no declared status) |
| `docs/exhibition-final/05_FEATURE_VERIFICATION.md` | other | 2026-07-12 | FEATURE VERIFICATION **Date**: 2026-07-12   **Method**: Source code verification | canonical (by recency; no declared status) |
| `docs/exhibition-final/06_DEMO_PLAYBOOK.md` | playbook | 2026-07-12 | DEMO PLAYBOOK **Exhibition Edition — 5-Minute Flow**   **Updated**: 2026-07-12 ( | historical |
| `docs/exhibition-final/07_VERTICAL_SCORING.md` | other | — | VERTICAL SCORING **Would you demo this product to each vertical? YES or NO with  | canonical (by recency; no declared status) |
| `docs/exhibition-final/08_INVESTOR_PITCH.md` | business | 2026-07-12 | INVESTOR PITCH **Technical Due Diligence Brief — Eunoia AI OS**   **Date**: 2026 | canonical (by recency; no declared status) |
| `docs/exhibition-final/09_PRODUCTION_READINESS.md` | other | 2026-07-12 | PRODUCTION READINESS **Date**: 2026-07-12   **Score**: 84/100 (up from 79/100 be | canonical (by recency; no declared status) |
| `docs/exhibition-final/10_ARCHITECTURE_REVIEW.md` | architecture | 2026-07-12 | ARCHITECTURE REVIEW **Date**: 2026-07-12   **Perspective**: Principal Architect  | superseded |
| `docs/exhibition-final/11_UX_ASSESSMENT.md` | other | 2026-07-12 | UX ASSESSMENT **Date**: 2026-07-12   **Perspective**: First-time user at exhibit | canonical (by recency; no declared status) |
| `docs/exhibition-final/12_BUG_REPORT.md` | other | 2026-07-12 | BUG REPORT **Date**: 2026-07-12   **Scope**: All bugs found during source-code a | superseded |
| `docs/exhibition-final/13_POST_EXHIBITION_ROADMAP.md` | roadmap | 2026-07-12 | POST-EXHIBITION ROADMAP **Date**: 2026-07-12   **Horizon**: 90 days after Tuesda | superseded |
| `docs/exhibition-final/14_COMPETITIVE_POSITIONING.md` | other | 2026-07-12 | COMPETITIVE POSITIONING **Date**: 2026-07-12   **For**: Exhibition booth convers | canonical (by recency; no declared status) |
| `docs/exhibition-final/15_FINAL_GO_NO_GO.md` | other | 2026-07-12 | FINAL GO / NO GO VERDICT **Eunoia AI OS — Tuesday Exhibition Readiness**   **Iss | canonical (by recency; no declared status) |
| `docs/exhibition-final/EXHIBITION_DAY.md` | other | — | Exhibition Day Checklist **Eunoia AI OS — Live Demo Day** | historical |
| `docs/exhibition-final/FINAL_RELEASE_REPORT.md` | other | 2026-07-13 | Eunoia AI OS — Final Exhibition Release Report | historical |
| `docs/exhibition-live/FINAL_EXHIBITION_STATUS.md` | other | 2026-07-12 | Final Exhibition Status — Eunoia AI OS | canonical (by recency; no declared status) |
| `docs/exhibition-live/LAUNCH_REPORT.md` | other | 2026-07-13 | Exhibition Launch Report **Generated**: 2026-07-13 00:53:37 EEST **Duration**: 1 | canonical (by recency; no declared status) |
| `docs/exhibition-live/PREPARE_REPORT.md` | other | 2026-07-13 | Exhibition Preparation Report **Generated**: 2026-07-13 00:57:38 EEST **Duration | canonical (by recency; no declared status) |
| `docs/operations/grafana.md` | other | — | Eunoia AI OS includes a ready-to-import Grafana dashboard that visualises system | canonical (by recency; no declared status) |
| `docs/operations/logging.md` | other | — | Structured Logging — Operations Guide | canonical (by recency; no declared status) |
| `docs/operations/prometheus.md` | other | — | Prometheus Metrics — Operations Guide | canonical (by recency; no declared status) |
| `docs/operations/sentry.md` | other | — | Sentry Error Tracking — Operations Guide | canonical (by recency; no declared status) |
| `docs/operations/uptime-monitoring.md` | other | — | Uptime Monitoring — Operations Guide | canonical (by recency; no declared status) |
| `docs/runbooks/cache-down.md` | playbook | — | **Trigger**: `health_provider_up{provider="cache"} == 0` | canonical (by recency; no declared status) |
| `docs/runbooks/database-down.md` | playbook | — | **Trigger**: `health_provider_up{provider="database"} == 0` or `health_provider_ | canonical (by recency; no declared status) |
| `docs/runbooks/database-lost.md` | playbook | — | **Scenario**: Supabase database is irreversibly lost or corrupted. | canonical (by recency; no declared status) |
| `docs/runbooks/deployment-failure.md` | playbook | — | **Trigger**: Deploy completes but health checks fail, or users report a broken f | canonical (by recency; no declared status) |
| `docs/runbooks/dns-failure.md` | playbook | — | **Scenario**: Domain is not resolving, or DNS propagation is broken. | canonical (by recency; no declared status) |
| `docs/runbooks/email-down.md` | playbook | — | **Trigger**: `health_provider_up{provider="email"} == 0`   OR users report invit | canonical (by recency; no declared status) |
| `docs/runbooks/high-cpu.md` | playbook | — | **Trigger**: CPU usage sustained above 80% for 5+ minutes   OR `process_uptime_s | canonical (by recency; no declared status) |
| `docs/runbooks/high-memory.md` | playbook | — | **Trigger**: `process_memory_heap_used_bytes / process_memory_heap_total_bytes > | canonical (by recency; no declared status) |
| `docs/runbooks/incident-response.md` | playbook | — | Use this runbook for any severity-1 (customer-impacting) incident. | canonical (by recency; no declared status) |
| `docs/runbooks/openai-down.md` | playbook | — | **Trigger**: `health_provider_up{provider="openai"} == 0` OR users report "Assis | canonical (by recency; no declared status) |
| `docs/runbooks/queue-down.md` | playbook | — | **Trigger**: `health_provider_up{provider="queue"} == 0` | canonical (by recency; no declared status) |
| `docs/runbooks/recovery-checklist.md` | playbook | — | Use this checklist after resolving any SEV1 or SEV2 incident to confirm full sys | canonical (by recency; no declared status) |
| `docs/runbooks/region-failure.md` | playbook | — | **Scenario**: Cloud provider region (AWS, GCP, Vercel edge region) is experienci | canonical (by recency; no declared status) |
| `docs/runbooks/rollback.md` | playbook | — | Use this runbook to revert a broken production deployment. | canonical (by recency; no declared status) |
| `docs/runbooks/secrets-lost.md` | playbook | — | **Scenario**: `.env.local` is lost, corrupted, or accidentally committed and rot | canonical (by recency; no declared status) |
| `docs/runbooks/server-lost.md` | playbook | — | **Scenario**: The application server is completely unresponsive or destroyed. Al | canonical (by recency; no declared status) |
| `docs/runbooks/ssl-failure.md` | playbook | — | **Scenario**: SSL certificate expired or is invalid. Browsers show security warn | canonical (by recency; no declared status) |
| `docs/runbooks/storage-down.md` | playbook | — | **Trigger**: `health_provider_up{provider="storage"} == 0` | canonical (by recency; no declared status) |
| `docs/runbooks/storage-lost.md` | playbook | — | **Scenario**: Supabase Storage bucket is deleted, corrupted, or files are lost. | canonical (by recency; no declared status) |
| `docs/sprint-0.9/PRODUCTION_READINESS.md` | other | 2026-07-02 | Production Readiness Report — Sprint 0.9 | canonical (by recency; no declared status) |
| `docs/sprint-0.9/QA_REPORT.md` | other | 2026-07-02 | QA Report — Sprint 0.9 (Production Hardening) | canonical (by recency; no declared status) |
| `docs/sprint-0.9/RELEASE_NOTES.md` | other | 2026-07-02 | Release Notes — Sprint 0.9 (Production Hardening) | canonical (by recency; no declared status) |
| `docs/sprint-0.9/TECH_DEBT.md` | other | 2026-07-02 | Technical Debt Register — Sprint 0.9 | canonical (by recency; no declared status) |
| `docs/sprint-0.95/APPLY_0009.md` | other | — | How to Apply Migration 0009 — Enterprise Multi-Tenant | canonical (by recency; no declared status) |
| `docs/sprint-0.95/APPLY_FIXED_0009.md` | other | — | How to Apply 0009 — Fixed Migration | superseded |
| `docs/sprint-0.95/COMPATIBILITY_REMOVAL_PLAN.md` | other | 2026-07-02 | Compatibility Code Removal Plan — Sprint 0.95 | canonical (by recency; no declared status) |
| `docs/sprint-0.95/DATABASE_ALIGNMENT.md` | other | 2026-07-02 | Database Alignment Report — Sprint 0.95 | canonical (by recency; no declared status) |
| `docs/sprint-0.95/PRODUCTION_CHECKLIST.md` | other | — | Production Checklist — Sprint 0.95 | canonical (by recency; no declared status) |
| `docs/sprint-0.95/RC_INFRASTRUCTURE_REPORT.md` | other | 2026-07-02 | RC Infrastructure Report — Sprint 0.95 | canonical (by recency; no declared status) |
| `docs/sprint-0.95/RELEASE_CANDIDATE.md` | other | 2026-07-02 | Release Candidate Assessment — Sprint 0.95 | canonical (by recency; no declared status) |
| `docs/sprint-0.95/REQUIRED_ENVIRONMENT.md` | other | 2026-07-02 | Required Environment Variables — Sprint 0.95 | canonical (by recency; no declared status) |
| `docs/workspace-intelligence/AI_OS_INDEX.md` | other | 2026-07-13 | **Generated**: 2026-07-13 **Scope**: All functional domains of eunoia-ai-os-plat | canonical (by recency; no declared status) |
| `docs/workspace-intelligence/KNOWLEDGE_INDEX.md` | other | 2026-07-13 | **Generated**: 2026-07-13 **Scope**: All knowledge artefacts across both reposit | historical |
| `docs/workspace-intelligence/MIGRATION_MAP.md` | other | 2026-07-13 | **Generated**: 2026-07-13 **Method**: Evidence-based only — derived from directo | canonical (by recency; no declared status) |
| `docs/workspace-intelligence/MODULE_INDEX.md` | other | 2026-07-13 | **Generated**: 2026-07-13 **Scope**: All identifiable modules across both reposi | canonical (by recency; no declared status) |
| `docs/workspace-intelligence/NEXT_ANALYSIS_PLAN.md` | other | 2026-07-13 | **Generated**: 2026-07-13 **Audience**: Gemini (or any subsequent AI agent) cont | canonical (by recency; no declared status) |
| `docs/workspace-intelligence/REPOSITORY_INDEX.md` | other | 2026-07-13 | **Generated**: 2026-07-13 **Scope**: Both repositories treated as one workspace | canonical (by recency; no declared status) |
| `docs/workspace-intelligence/SOURCE_OF_TRUTH_MAP.md` | other | 2026-07-13 | **Generated**: 2026-07-13 **Method**: Evidence-based from directory structure, p | canonical (by recency; no declared status) |
| `docs/workspace-intelligence/WORKSPACE_MAP.md` | other | 2026-07-13 | **Generated**: 2026-07-13 **Scope**: Two-repository enterprise workspace — Eunoi | canonical (by recency; no declared status) |
| `docs/workspace-intelligence/WORKSPACE_STATISTICS.md` | other | 2026-07-13 | **Generated**: 2026-07-13 **Method**: `find` and `wc -l` counts — no source file | canonical (by recency; no declared status) |
| `knowledge/docs/BEST_PRACTICES.md` | other | — | - **Prefer required over optional** — if a field is always meaningful, require i | historical |
| `knowledge/docs/CONTENT_GUIDELINES.md` | standards | — | The Demo Enterprise Pack v1 is a **framework shell**. It contains: | canonical (by recency; no declared status) |
| `knowledge/docs/HOW_IMPORT_WORKS.md` | other | — | The Eunoia AI OS Knowledge Cloud accepts content from multiple formats and norma | canonical (by recency; no declared status) |
| `knowledge/docs/NAMING_CONVENTION.md` | other | — | 1. **Lowercase only** — all file and directory names use lowercase 2. **Hyphens  | canonical (by recency; no declared status) |
| `knowledge/docs/PACK_STRUCTURE.md` | other | — | A Knowledge Pack is a structured collection of documents organized by industry a | canonical (by recency; no declared status) |
| `knowledge/docs/QUALITY_CHECKLIST.md` | other | — | Use this checklist before publishing any document or importing any batch. | canonical (by recency; no declared status) |
| `knowledge/docs/VERSIONING.md` | other | — | All schemas use Semantic Versioning (SemVer): `MAJOR.MINOR.PATCH` | canonical (by recency; no declared status) |
| `knowledge/packs/demo-enterprise-v1/hotels/playbooks/README.md` | playbook | — | **Pack**: Demo Enterprise Pack v1 (`demo-enterprise-v1`) **Industry**: Hotels (` | canonical (by recency; no declared status) |
| `knowledge/packs/demo-enterprise-v1/hotels/prompts/README.md` | prompt_library | — | **Pack**: Demo Enterprise Pack v1 (`demo-enterprise-v1`) **Industry**: Hotels (` | canonical (by recency; no declared status) |
| `ops/docs/deployment-guide.md` | other | — | Eunoia AI OS supports three deployment targets: 1. **Vercel** (recommended for p | canonical (by recency; no declared status) |
| `ops/docs/launch-checklist.md` | other | — | Run this checklist before going live with Eunoia AI OS. | canonical (by recency; no declared status) |
| `ops/docs/operations-manual.md` | other | — | Operations Manual — Eunoia AI OS | canonical (by recency; no declared status) |
| _77 earlier/historical draft(s) at `01-executive-summary`, `bug-report`, `investor-readiness`, `readme_` | | | | historical |
| _58 template shell / empty document(s) excluded_ | | | | excluded |

## Retrieval Pointers

- For orientation: `README.md`
- For architecture / system design: `BILLING_ARCHITECTURE.md`
- For roadmap / priorities: `audit/roadmap.md`
- For decisions / ADRs: `docs/17_DECISIONS.md`
- For orientation: `README.md`