<!-- tokens: 485 / budget 8000 -->

# System Map — StayOS

## Module Map

- `.github/` — .github module (md, yml files)
- `ai_agents/` — ai_agents module (md files)
- `alembic/` — alembic module (mako, py files)
- `apps/` — apps module (json, ts, tsx files)
- `archive/` — archive module (csv, md files)
- `business/` — business module (md files)
- `docs/` — docs module (md files)
- `infra/` — infra module (, tf files)
- `research/` — research module (md files)
- `src/` — main source code
- `tools/` — tools module (md, py files)

## Data Model

Entities and structures derived from schema/model files:
- `MIGRATION_PLAN.md` — candidate schema/model file
- `alembic/versions/001_create_schemas.py` — candidate schema/model file
- `business/financial/financial_model_template.md` — candidate schema/model file
- `docs/system-design/10_SECURITY_MODEL.md` — candidate schema/model file
- `src/app/shared/models.py` — candidate schema/model file
- `src/app/shared/schemas.py` — candidate schema/model file

## Interface Surface

| Surface | Purpose | Auth |
| --- | --- | --- |
| `src/app/main.py` | entry / routing file | — |

## Critical Flows

1. **Content ingestion** — data files read → transformed → output produced.
2. **Development / test** — tests in `tests/` exercise source modules; see Ground Truth for the test framework.

## Invariants & Sharp Edges

_No explicit invariants discovered from a quick scan._

## Excerpts

### `src/app/main.py`
```py
from contextlib import asynccontextmanager

import redis.asyncio as aioredis
from fastapi import Depends, FastAPI
from redis import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_session

redis_client: Redis | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global redis_client
    redis_client = await aioredis.from_url(str(settings.REDIS_URL))
    yield
    await redis_client.close()
```
