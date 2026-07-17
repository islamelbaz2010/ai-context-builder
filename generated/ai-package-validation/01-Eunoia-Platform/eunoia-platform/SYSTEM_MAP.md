<!-- tokens: 635 / budget 8000 -->

# System Map — eunoia-platform

## Module Map

- `Investor Package/` — Investor Package module (md files)
- `app/` — application / API layer
- `audit/` — audit module (csv, md files)
- `components/` — components module (tsx files)
- `core/` — shared library / core utilities
- `hooks/` — hooks module (ts files)
- `i18n/` — i18n module (ts files)
- `investor-package/` — investor-package module (md files)
- `investor-review/` — investor-review module (md files)
- `investor-review-v2/` — investor-review-v2 module (md files)
- `lib/` — shared library / core utilities
- `prisma/` — prisma module (prisma files)
- `services/` — services module (md, ts files)
- `supabase/` — supabase module (sql files)
- `tools/` — tools module (js files)
- `types/` — types module (ts files)

## Data Model

Entities and structures derived from schema/model files:
- `SERPAPI_MIGRATION_PLAN.md` — candidate schema/model file
- `investor-package/09_BUSINESS_MODEL.md` — candidate schema/model file
- `prisma/schema.prisma` — candidate schema/model file

## Interface Surface

| Surface | Purpose | Auth |
| --- | --- | --- |
| `app/api/debug-env/route.ts` | entry / routing file | — |
| `app/api/demo/route.ts` | entry / routing file | — |
| `app/api/demo/generate/route.ts` | entry / routing file | — |
| `app/api/intelligence/route.ts` | entry / routing file | — |
| `app/api/research/leads/route.ts` | entry / routing file | — |
| `app/api/research/talent/route.ts` | entry / routing file | — |
| `app/api/users/init/route.test.ts` | entry / routing file | — |
| `app/api/users/init/route.ts` | entry / routing file | — |
| `app/api/workspace/route.ts` | entry / routing file | — |
| `app/auth/callback/route.ts` | entry / routing file | — |

## Critical Flows

1. **Content ingestion** — data files read → transformed → output produced.
2. **Development / test** — tests in `tests/` exercise source modules; see Ground Truth for the test framework.

## Invariants & Sharp Edges

- Server-only boundary enforced in `SERPAPI_ROOT_CAUSE_ANALYSIS.md` — source: SERPAPI_ROOT_CAUSE_ANALYSIS.md
- Server-only boundary enforced in `investor-review-v2/09_SECURITY_STATUS.md` — source: investor-review-v2/09_SECURITY_STATUS.md

## Excerpts

### `lib/research/acquisition/index.ts`
```ts
export * from './types'
export * from './quota'
export * from './search-provider'
export * from './source-collector'
export * from './normalizer'
export * from './ranker'
export * from './apollo-adapter'
export * from './ai-analysis'
export * from './research-service'
```
