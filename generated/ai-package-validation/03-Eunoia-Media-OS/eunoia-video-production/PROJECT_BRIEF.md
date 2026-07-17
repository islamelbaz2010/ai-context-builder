<!-- tokens: 623 / budget 10000 -->

# Project Brief — eunoia-video-production

## Consumption Contract

This AI Package is a curated substitute for uploading the repository. Use the files in this order: PROJECT_BRIEF.md → SYSTEM_MAP.md → DECISIONS.md → SOURCE_INDEX.md → MANIFEST.json. MANIFEST.json is machine-only and never uploaded. Confidence labels: 🟢 High (code-derived or verified), 🟡 Medium (doc-derived, dated), 🔴 Low (inferred). Unknown claims are declared gaps with a source path.

## Identity

- **Name:** eunoia-video-production
- **Type:** Product Service
- **Purpose:** Goal ---- Deliver a five-minute investor demo that communicates the core value of Eunoia Media OS: an AI-orchestrated production engine that
- **Repo URL:** https://github.com/islamelbaz2010/eunoia-video-production.git
- **Status:** active (last activity 2026-07-07)

## What it does

🟢 Goal ---- Deliver a five-minute investor demo that communicates the core value of Eunoia Media OS: an AI-orchestrated production engine that discovers opportunities, scores investment, generates creative plans, and executes production pipelines — all driven by a versioned prompt library and event-first architecture. — source: docs/investor-demo/01_PRODUCT_VISION.md (2026-07-07)

## How it works

🟢 The AI routing system provides intelligent provider selection for AI requests across multiple providers (OpenAI, Claude, Gemini). The router supports multiple routing strategies based on cost, quality, latency, or manual selection, with automatic retry logic and observability. — source: architecture docs / SOURCE_INDEX.md

## Ground Truth

- **Primary language:** TypeScript
- **Languages:** TypeScript, Shell, CSS
- **Frameworks:** Next.js
- **Package managers:** npm
- **Major dependencies:**
  - `clsx` (^2.1.1) — source: package.json
  - `framer-motion` (^12.42.2) — source: package.json
  - `lucide-react` (^1.23.0) — source: package.json
  - `recharts` (^3.9.2) — source: package.json
- **Testing:** Jest
- **Branch:** `main`

## Current State

- Repository active as of 2026-07-07 — source: git last commit date.
- **Known risks:**
  - Sprint "Phase 0": Pipeline subscriber, DB migrations, ProductService wiring (4–5 days)
  - Sprint "Phase 1": HTTP server, auth middleware (8–15 days)
  - Sprint "Phase 2": Real execution adapters (12–18 days)
  - Sprint "Phase 3": Publishing domain — EES-003 implementation (20–28 days)
  - Architecture documents exist (`docs/architecture/` — 23 files)

## Known Gaps

- No roadmap or priorities documented