# File Tree

`StayOS/`

├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md  (1.1 KB)
│   │   ├── documentation.md  (1007 B)
│   │   └── feature_request.md  (1.2 KB)
│   ├── labels/
│   │   └── labels.md  (7.4 KB)
│   ├── PULL_REQUEST_TEMPLATE/
│   │   └── pr_template.md  (1.7 KB)
│   └── workflows/
│       ├── ci.yml  (3.2 KB)
│       ├── deploy-prod.yml  (2.8 KB)
│       ├── deploy-staging.yml  (2.0 KB)
│       ├── docs.yml  (665 B)
│       ├── release.yml  (2.2 KB)
│       └── security.yml  (1.8 KB)
├── ai_agents/
│   └── ai_agent_documentation.md  (8.3 KB)
├── alembic/
│   ├── versions/
│   │   └── 001_create_schemas.py  (1.4 KB)
│   ├── env.py  (2.0 KB)
│   └── script.py.mako  (635 B)
├── apps/
│   └── web/
│       ├── app/
│       │   ├── [locale]/
│       │   │   ├── search/
│       │   │   │   └── page.tsx  (280 B)
│       │   │   ├── layout.tsx  (462 B)
│       │   │   └── page.tsx  (112 B)
│       │   └── layout.tsx  (105 B)
│       ├── lib/
│       │   └── utils.ts  (533 B)
│       ├── messages/
│       │   ├── ar.json  (228 B)
│       │   └── en.json  (193 B)
│       ├── next.config.ts  (216 B)
│       ├── package-lock.json  (199.5 KB)
│       ├── package.json  (677 B)
│       ├── tailwind.config.ts  (283 B)
│       └── tsconfig.json  (598 B)
├── archive/
│   ├── legacy/
│   │   ├── phase-2-product/
│   │   ├── phase-3-customer/
│   │   │   ├── raw-gemini-prompts/
│   │   │   ├── ENGINEERING_BACKLOG.md  (3.0 KB)
│   │   │   ├── EXPERIENCE_RULES.md  (1.9 KB)
│   │   │   ├── LEAN_PRODUCT.md  (1.7 KB)
│   │   │   └── MVP_FREEZE.md  (2.1 KB)
│   │   └── phase-4-egypt/
│   ├── raw-ai-output/
│   │   ├── Pasted markdown (2)(1)(1).md  (35.2 KB)
│   │   ├── Pasted markdown (2)(1).md  (35.2 KB)
│   │   ├── Pasted markdown (2)(2).md  (31.2 KB)
│   │   └── Pasted markdown(23).md  (14.9 KB)
│   ├── raw-prompts/
│   │   ├── # STAYOS_# PHASE 0_# DECISION INTELLIGENCE ENGINE... - # STAYOS_# PHASE 0_# DECISION INTELLIGENCE ENGINE... (1).csv  (1.0 KB)
│   │   ├── # STAYOS_# PHASE 0_# DECISION INTELLIGENCE ENGINE... - # STAYOS_# PHASE 0_# DECISION INTELLIGENCE ENGINE....csv  (1.8 KB)
│   │   ├── # STAYOS_# PRODUCT WAR ROOM_# BOARD OF DIRECTORS... - # STAYOS_# PRODUCT WAR ROOM_# BOARD OF DIRECTORS....csv  (10.2 KB)
│   │   ├── Act as 20 former Airbnb executives.__Review the S... - Act as 20 former Airbnb executives.__Review the S....csv  (1.6 KB)
│   │   ├── MISSION__Create dependency mapping.__Every featur... - MISSION__Create dependency mapping.__Every featur....csv  (822 B)
│   │   ├── MISSION__Imagine tomorrow__100 engineers__20 desi... - MISSION__Imagine tomorrow__100 engineers__20 desi....csv  (312 B)
│   │   ├── MISSION__Your mission is to redesign StayOS from... - MISSION__Your mission is to redesign StayOS from... (1).csv  (1.0 KB)
│   │   ├── MISSION__Your mission is to redesign StayOS from... - MISSION__Your mission is to redesign StayOS from....csv  (853 B)
│   │   ├── You are now the Product Owner.__Forget everything... - You are now the Product Owner.__Forget everything... (1).csv  (1.2 KB)
│   │   ├── You are now the Product Owner.__Forget everything... - You are now the Product Owner.__Forget everything... (2).csv  (791 B)
│   │   └── You are now the Product Owner.__Forget everything... - You are now the Product Owner.__Forget everything....csv  (2.8 KB)
│   └── CLEANUP_REPORT.md  (5.2 KB)
├── business/
│   ├── financial/
│   │   └── financial_model_template.md  (7.6 KB)
│   ├── product/
│   │   └── product_template.md  (5.4 KB)
│   ├── roadmap/
│   │   └── roadmap_template.md  (4.2 KB)
│   └── sprint/
│       └── sprint_template.md  (5.1 KB)
├── docs/
│   ├── 02_product/
│   │   ├── BUSINESS_RULES.md  (3.0 KB)
│   │   ├── ENGINEERING_BACKLOG.md  (4.9 KB)
│   │   ├── FEATURE_CATALOG.md  (2.2 KB)
│   │   ├── FEATURE_DEPENDENCY_MAP.md  (3.7 KB)
│   │   ├── FLOWS.md  (2.7 KB)
│   │   ├── LEAN_PRODUCT.md  (4.4 KB)
│   │   ├── MVP_FREEZE.md  (3.1 KB)
│   │   ├── PRODUCT_NORMALIZATION_REPORT.md  (2.4 KB)
│   │   └── USER_STORIES.md  (4.5 KB)
│   ├── 03_customer_experience/
│   │   ├── CUSTOMER_JOURNEY_BIBLE.md  (3.7 KB)
│   │   ├── DELIGHT_ENGINE.md  (6.1 KB)
│   │   ├── EXPERIENCE_RULES.md  (1.9 KB)
│   │   └── TRUST_FRAMEWORK.md  (3.0 KB)
│   ├── architecture/
│   │   └── adr/
│   │       ├── ADR-001-frontend-framework.md  (6.9 KB)
│   │       ├── ADR-002-backend-runtime.md  (8.5 KB)
│   │       ├── ADR-003-payment-provider.md  (9.3 KB)
│   │       ├── ADR-004-ai-provider.md  (9.7 KB)
│   │       ├── ADR-005-database-strategy.md  (7.3 KB)
│   │       ├── ADR-006-authentication-strategy.md  (8.1 KB)
│   │       ├── ADR-007-deployment-strategy.md  (8.8 KB)
│   │       ├── ADR-008-realtime-architecture.md  (8.8 KB)
│   │       ├── ADR-009-storage-strategy.md  (7.7 KB)
│   │       ├── ADR-010-search-architecture.md  (8.7 KB)
│   │       ├── ADR-011-notification-architecture.md  (8.1 KB)
│   │       ├── ADR-012-queue-background-jobs.md  (8.9 KB)
│   │       ├── ADR-013-event-driven-architecture.md  (10.3 KB)
│   │       ├── ADR-014-api-style.md  (8.6 KB)
│   │       ├── ADR-015-multi-region-expansion.md  (11.3 KB)
│   │       └── ADR-template.md  (2.3 KB)
│   ├── archive/
│   ├── phase--1/
│   │   ├── reports/
│   │   │   ├── 01_EXECUTIVE_SUMMARY.md  (9.5 KB)
│   │   │   ├── 02_PRE_MORTEM.md  (9.9 KB)
│   │   │   ├── 03_STARTUP_KILL_REPORT.md  (25.0 KB)
│   │   │   ├── 04_ASSUMPTION_ANALYSIS.md  (18.5 KB)
│   │   │   ├── 05_MARKET_HYPOTHESES.md  (11.5 KB)
│   │   │   ├── 13_FOUNDER_MISTAKES.md  (16.5 KB)
│   │   │   ├── 14_FAILURE_SCENARIOS.md  (13.0 KB)
│   │   │   ├── 15_SUCCESS_FACTORS.md  (11.3 KB)
│   │   │   ├── 16_REQUIRED_VALIDATIONS.md  (11.7 KB)
│   │   │   ├── 17_UNKNOWNS.md  (13.5 KB)
│   │   │   ├── 18_KEY_DECISIONS.md  (11.4 KB)
│   │   │   ├── 19_EXECUTION_ORDER.md  (10.3 KB)
│   │   │   └── 20_NEXT_PHASE.md  (7.0 KB)
│   │   ├── risks/
│   │   │   ├── 06_RISK_REGISTER.md  (5.1 KB)
│   │   │   ├── 07_BUSINESS_RISKS.md  (20.1 KB)
│   │   │   ├── 08_TECHNICAL_RISKS.md  (19.5 KB)
│   │   │   ├── 09_LEGAL_RISKS.md  (19.4 KB)
│   │   │   ├── 10_MARKETPLACE_RISKS.md  (20.7 KB)
│   │   │   ├── 11_FINANCIAL_RISKS.md  (19.3 KB)
│   │   │   └── 12_COMPETITIVE_RISKS.md  (22.4 KB)
│   │   └── INDEX.md  (5.6 KB)
│   ├── standards/
│   │   ├── commit_conventions.md  (6.7 KB)
│   │   ├── documentation_guide.md  (8.5 KB)
│   │   ├── folder_conventions.md  (8.5 KB)
│   │   ├── markdown_standards.md  (7.9 KB)
│   │   ├── naming_conventions.md  (8.3 KB)
│   │   └── repository_standards.md  (8.7 KB)
│   ├── system-design/
│   │   ├── 01_SYSTEM_OVERVIEW.md  (8.7 KB)
│   │   ├── 02_DOMAIN_DRIVEN_DESIGN.md  (10.1 KB)
│   │   ├── 03_MICROSERVICES.md  (10.9 KB)
│   │   ├── 04_API_SPECIFICATION.md  (11.1 KB)
│   │   ├── 05_DATABASE_DESIGN.md  (15.8 KB)
│   │   ├── 06_EVENT_CATALOG.md  (11.0 KB)
│   │   ├── 07_SEQUENCE_DIAGRAMS.md  (14.6 KB)
│   │   ├── 08_RBAC.md  (8.1 KB)
│   │   ├── 09_EXTERNAL_SERVICES.md  (10.2 KB)
│   │   ├── 10_SECURITY_MODEL.md  (9.9 KB)
│   │   ├── 11_DEPLOYMENT_ARCHITECTURE.md  (11.3 KB)
│   │   ├── 12_SCALABILITY_PLAN.md  (7.6 KB)
│   │   ├── 13_IMPLEMENTATION_ORDER.md  (12.0 KB)
│   │   ├── 14_ENGINEERING_BACKLOG.md  (12.8 KB)
│   │   └── 15_MASTER_BLUEPRINT.md  (12.0 KB)
│   ├── templates/
│   │   └── prompt_template.md  (2.6 KB)
│   ├── DEPENDENCY_GRAPH.md  (12.8 KB)
│   ├── DOCUMENT_MAP.md  (16.0 KB)
│   ├── ENGINEERING_MASTER_PLAN.md  (66.3 KB)
│   ├── ENGINEERING_PROGRESS.md  (9.5 KB)
│   ├── MANIFEST.md  (36.1 KB)
│   ├── MVP_SLICE.md  (36.5 KB)
│   ├── OWNERSHIP_MATRIX.md  (13.7 KB)
│   └── SINGLE_SOURCE_OF_TRUTH.md  (18.5 KB)
├── infra/
│   ├── docker/
│   │   └── api/
│   │       └── Dockerfile  (760 B)
│   └── terraform/
│       ├── alb.tf  (3.1 KB)
│       ├── ecr.tf  (693 B)
│       ├── ecs.tf  (5.9 KB)
│       ├── elasticache.tf  (1.3 KB)
│       ├── iam.tf  (2.0 KB)
│       ├── main.tf  (594 B)
│       ├── rds.tf  (1.6 KB)
│       ├── s3.tf  (1.4 KB)
│       ├── secrets.tf  (1.9 KB)
│       ├── variables.tf  (1.1 KB)
│       └── vpc.tf  (2.9 KB)
├── research/
│   ├── competitor/
│   │   └── competitor_research_template.md  (5.9 KB)
│   ├── feature_evaluation/
│   │   └── feature_evaluation_template.md  (6.8 KB)
│   ├── interviews/
│   │   └── interview_template.md  (4.5 KB)
│   ├── market/
│   │   └── market_research_template.md  (5.1 KB)
│   └── risk/
│       └── risk_template.md  (5.4 KB)
├── scripts/
├── src/
│   └── app/
│       ├── shared/
│       │   ├── __init__.py  (0 B)
│       │   ├── exceptions.py  (1.1 KB)
│       │   ├── middleware.py  (592 B)
│       │   ├── models.py  (732 B)
│       │   ├── outbox.py  (761 B)
│       │   └── schemas.py  (400 B)
│       ├── __init__.py  (0 B)
│       ├── celery_app.py  (1.0 KB)
│       ├── config.py  (2.1 KB)
│       ├── database.py  (721 B)
│       └── main.py  (1.3 KB)
├── tests/
├── tools/
│   ├── repository_intelligence/
│   │   ├── README.md  (517 B)
│   │   ├── repository_dependencies.py  (460 B)
│   │   ├── repository_graph.py  (385 B)
│   │   ├── repository_health.py  (409 B)
│   │   ├── repository_indexer.py  (913 B)
│   │   ├── repository_metrics.py  (394 B)
│   │   ├── repository_search.py  (254 B)
│   │   ├── repository_snapshot.py  (412 B)
│   │   ├── repository_timeline.py  (422 B)
│   │   ├── repository_validator.py  (514 B)
│   │   └── shared.py  (808 B)
│   ├── cto_ai.py  (1.5 KB)
│   ├── extract_docs.py  (2.8 KB)
│   ├── README_extract_docs.md  (579 B)
│   ├── repository_auditor.py  (2.1 KB)
│   ├── repository_cleanup.py  (2.0 KB)
│   ├── repository_dashboard.py  (1.7 KB)
│   └── repository_indexer.py  (2.2 KB)
├── AGENTS.md  (7.3 KB)
├── AI_RULES.md  (7.9 KB)
├── alembic.ini  (2.7 KB)
├── ARCHITECTURE.md  (10.3 KB)
├── ARCHITECTURE_FREEZE.md  (13.5 KB)
├── ASSUMPTIONS.md  (21.6 KB)
├── CLAUDE.md  (4.8 KB)
├── CODEOWNERS  (1.5 KB)
├── CODEX.md  (4.9 KB)
├── CONTEXT.md  (7.1 KB)
├── CONTRIBUTING.md  (8.8 KB)
├── DECISION_LOG.md  (22.8 KB)
├── DEVIN.md  (5.6 KB)
├── docker-compose.test.yml  (704 B)
├── docker-compose.yml  (1.8 KB)
├── ENGINEERING_RULES.md  (7.3 KB)
├── GEMINI.md  (3.5 KB)
├── LICENSE  (1.0 KB)
├── MASTER_CONTEXT.md  (13.3 KB)
├── MIGRATION_PLAN.md  (16.3 KB)
├── PRODUCT_CANON.md  (11.1 KB)
├── PROJECT_RULES.md  (7.3 KB)
├── PROJECT_VISION.md  (8.9 KB)
├── pyproject.toml  (1.9 KB)
├── README.md  (7.2 KB)
├── REPOSITORY_AUDIT.md  (16.9 KB)
├── REPOSITORY_CLASSIFICATION.md  (13.9 KB)
├── REPOSITORY_REFACTOR_PLAN.md  (13.8 KB)
├── requirements-dev.txt  (149 B)
├── requirements.txt  (344 B)
├── RISKS.md  (27.5 KB)
├── ROADMAP.md  (12.2 KB)
├── SPRINT_1_REPORT.md  (6.8 KB)
├── StayOS-main.zip  (459.5 KB)
├── TASKS.md  (21.0 KB)
└── TECH_STACK.md  (5.6 KB)