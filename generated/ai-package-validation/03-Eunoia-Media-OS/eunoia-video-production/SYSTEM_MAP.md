<!-- tokens: 782 / budget 14000 -->

# System Map — eunoia-video-production

## Module Map

- `apps/` — apps module (cjs, css, json files)
- `assets/` — static assets
- `audit/` — audit module (csv, md files)
- `docs/` — docs module (, md, png files)
- `n8n/` — n8n module ( files)
- `prompts/` — prompts module ( files)
- `scripts/` — scripts module (, sh files)
- `sql/` — sql module (, sql files)
- `src/` — main source code
- `supabase/` — supabase module (, toml files)
- `tests/` — test suite
- `workflows/` — workflows module ( files)

## Data Model

Entities and structures derived from schema/model files:
- `docs/architecture/C4_MODEL.md` — candidate schema/model file
- `sql/001_schema.sql` — candidate schema/model file
- `src/plugins/marketplace/MarketplaceModels.ts` — candidate schema/model file
- `src/revenue/domain/models/CostModel.ts` — candidate schema/model file
- `src/revenue/domain/models/RevenueModel.ts` — candidate schema/model file
- `src/revenue/extensions/IMLPredictionModel.ts` — candidate schema/model file
- `tests/execution/domain/ExecutionModels.test.ts` — candidate schema/model file
- `tests/plugins/marketplace/MarketplaceModels.test.ts` — candidate schema/model file

## Interface Surface

| Surface | Purpose | Auth |
| --- | --- | --- |
| `apps/web/app/api/demo/route.ts` | entry / routing file | — |
| `apps/web/app/api/demo/[...slug]/route.ts` | entry / routing file | — |
| `src/ai/routing/AIRouter.ts` | entry / routing file | — |
| `tests/ai/routing/AIRouter.test.ts` | entry / routing file | — |

## Critical Flows

1. **Request handling** — entry point (`main.py` / `app.py`) → routing layer → business logic → data access → response.
2. **Development / test** — tests in `tests/` exercise source modules; see Ground Truth for the test framework.

## Invariants & Sharp Edges

_No explicit invariants discovered from a quick scan._

## Excerpts

### `src/index.ts`
```ts
export * from './core';
export * from './ai';
export * from './campaign';
export * from './revenue';
export * from './creative';
export * from './execution';
export * from './media';
export * from './discovery';
export * from './plugins';
export { createApp } from './app';
export type { AppDependencies, AppServices } from './app';
```

### `src/ai/index.ts`
```ts
export * from './domain/types/TaskType';
export * from './domain/types/ProviderType';
export * from './domain/types/ProviderStatus';
export * from './domain/types/ProviderCapabilities';
export * from './domain/types/ProviderHealth';
export * from './domain/types/ProviderCost';
export * from './domain/types/ProviderLimits';
export * from './domain/models/AIRequest';
export * from './domain/models/AIResponse';
export * from './domain/models/AIUsage';
export * from './domain/errors/AIError';
export * from './application/IAIProvider';
export * from './application/CostEstimator';
export * from './application/AIService';
export * from './routing/RoutingStrategy';
export * from './routing/RoutingPolicy';
export * from './routing/AIRouter';
export * from './memory/IMemoryStore';
export * from './memory/InMemoryMemoryStore';
export * from './memory/ConversationMemory';
```
