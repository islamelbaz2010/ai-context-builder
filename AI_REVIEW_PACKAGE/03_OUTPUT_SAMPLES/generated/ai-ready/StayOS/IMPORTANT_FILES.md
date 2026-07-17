# Important Files — StayOS

_Generated: 2026-07-16 00:02 UTC_

## `apps/web/package.json`

- **Size:** 0.7 KB
- **Lines:** 31

```json
{
  "name": "stayos-web",
  "version": "0.1.0",
  "private": true,
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start",
    "lint": "next lint",
    "type-check": "tsc --noEmit"
  },
  "dependencies": {
    "next": "14.0.4",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "clsx": "^2.0.0",
    "tailwind-merge": "^2.0.0"
  },
  "devDependencies": {
    "@types/node": "^20.10.0",
    "@types/react": "^18.2.39",
    "@types/react-dom": "^18.2.17",
    "autoprefixer": "^10.4.16",
    "eslint": "^8.54.0",
    "eslint-config-next": "14.0.4",
    "postcss": "^8.4.31",
    "tailwindcss": "^3.3.5",
    "typescript": "^5.3.2"
  }
}

```

## `pyproject.toml`

- **Size:** 1.9 KB
- **Lines:** 86

```toml
[project]
name = "stayos"
version = "0.1.0"
description = "StayOS - AI-powered accommodation marketplace for MENA"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "sqlalchemy[asyncio]>=2.0.23",
    "asyncpg>=0.29.0",
    "alembic>=1.13.0",
    "pydantic>=2.5.0",
    "pydantic-settings>=2.1.0",
    "redis>=5.0.0",
    "celery>=5.3.4",
    "httpx>=0.25.0",
    "python-jose[cryptography]>=3.3.0",
    "passlib[bcrypt]>=1.7.4",
    "python-multipart>=0.0.6",
    "boto3>=1.34.0",
    "firebase-admin>=6.3.0",
    "twilio>=8.10.0",
    "sentry-sdk[fastapi]>=1.39.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.3",
    "pytest-asyncio>=0.21.1",
    "pytest-cov>=4.1.0",
    "ruff>=0.1.8",
    "mypy>=1.7.0",
    "bandit>=1.7.6",
    "safety>=2.3.5",
    "types-redis>=4.6.0.11",
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.ruff]
line-length = 100
target-version = "py311"
select = ["E", "F", "I", "N", "W", "UP"]
ignore = ["E501"]

[tool.ruff.per-file-ignores]
"__init__.py" = ["F401"]

[tool.mypy]
python_version = "3.11"
strict = true
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
disallow_any_unimported = true
no_implicit_optional = true
warn_redundant_casts = true
warn_unused_ignores = true
warn_no_return = true
follow_imports = "silent"
ignore_missing_imports = true

[tool.pytest.ini_options]
testpaths = ["src"]
asyncio_mode = "auto"
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = "--cov=app --cov-report=term-missing --cov-report=html"

[tool.coverage.run]
source = ["src"]
omit = ["*/tests/*", "*/conftest.py"]

[tool.coverage.report]
exclude_lines = [
    "pragma: no cover",
    "def __repr__",
    "raise AssertionError",
    "raise NotImplementedError",
    "if __name__ == .__main__.:",
    "if TYPE_CHECKING:",
]

```

## `requirements.txt`

- **Size:** 0.3 KB
- **Lines:** 18

```txt
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
sqlalchemy[asyncio]>=2.0.23
asyncpg>=0.29.0
alembic>=1.13.0
pydantic>=2.5.0
pydantic-settings>=2.1.0
redis>=5.0.0
celery>=5.3.4
httpx>=0.25.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.6
boto3>=1.34.0
firebase-admin>=6.3.0
twilio>=8.10.0
sentry-sdk[fastapi]>=1.39.0

```

## `apps/web/.eslintrc.json`

- **Size:** 0.1 KB
- **Lines:** 7

```json
{
  "extends": "next/core-web-vitals",
  "rules": {
    "no-console": ["warn", { "allow": ["warn", "error"] }]
  }
}

```

## `infra/docker/api/Dockerfile`

- **Size:** 0.7 KB
- **Lines:** 37

```
FROM python:3.11-slim as builder

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY src/ ./src/
COPY alembic.ini .
COPY alembic/ ./alembic/

ENV PYTHONPATH=/app
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

USER nobody

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]

```

## `docker-compose.yml`

- **Size:** 1.8 KB
- **Lines:** 85

```yml
version: "3.8"

services:
  postgres:
    image: postgis/postgis:16-3.3-alpine
    container_name: stayos_postgres
    environment:
      POSTGRES_USER: stayos
      POSTGRES_PASSWORD: stayos
      POSTGRES_DB: stayos
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - stayos_dev
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U stayos"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: stayos_redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    networks:
      - stayos_dev
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  api:
    build:
      context: .
      dockerfile: infra/docker/api/Dockerfile
    container_name: stayos_api
    ports:
      - "8000:8000"
    volumes:
      - ./src:/app/src
      - ./alembic:/app/alembic
      - ./alembic.ini:/app/alembic.ini
    env_file:
      - .env
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - stayos_dev
    command: ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]

  worker:
    build:
      context: .
      dockerfile: infra/docker/api/Dockerfile
    container_name: stayos_worker
    volumes:
      - ./src:/app/src
    env_file:
      - .env
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - stayos_dev
    command: ["celery", "-A", "app.celery_app", "worker", "--loglevel=info", "-Q", "high,default,low", "--concurrency=4"]

volumes:
  postgres_data:
  redis_data:

networks:
  stayos_dev:
    driver: bridge

```

## `src/app/main.py`

- **Size:** 1.3 KB
- **Lines:** 59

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


app = FastAPI(
    title="StayOS API",
    description="AI-powered accommodation marketplace for MENA",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health_check(session: AsyncSession = Depends(get_session)):
    db_status = "ok"
    redis_status = "ok"

    try:
        await session.execute(text("SELECT 1"))
    except Exception:
        db_status = "error"

    try:
        if redis_client:
            await redis_client.ping()
    except Exception:
        redis_status = "error"

    overall_status = "ok" if db_status == "ok" and redis_status == "ok" else "error"

    return {
        "status": overall_status,
        "database": db_status,
        "redis": redis_status,
    }


@app.get("/")
async def root():
    return {"message": "StayOS API", "version": "0.1.0"}

```

## `apps/web/next.config.ts`

- **Size:** 0.2 KB
- **Lines:** 13

```ts
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  swcMinify: true,
  i18n: {
    locales: ["ar", "en"],
    defaultLocale: "ar",
  },
};

export default nextConfig;

```

## `apps/web/tsconfig.json`

- **Size:** 0.6 KB
- **Lines:** 28

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "lib": ["dom", "dom.iterable", "esnext"],
    "allowJs": true,
    "skipLibCheck": true,
    "strict": true,
    "noEmit": true,
    "esModuleInterop": true,
    "module": "esnext",
    "moduleResolution": "bundler",
    "resolveJsonModule": true,
    "isolatedModules": true,
    "jsx": "preserve",
    "incremental": true,
    "plugins": [
      {
        "name": "next"
      }
    ],
    "paths": {
      "@/*": ["./*"]
    }
  },
  "include": ["next-env.d.ts", "**/*.ts", "**/*.tsx", ".next/types/**/*.ts"],
  "exclude": ["node_modules"]
}

```

## `.github/workflows/ci.yml`

- **Size:** 3.2 KB
- **Lines:** 130

```yml
name: CI

on:
  pull_request:
    branches: [ develop, main ]

jobs:
  backend:
    name: Backend — Lint, Type Check, Security, Test
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgis/postgis:16-3.3-alpine
        env:
          POSTGRES_USER: test
          POSTGRES_PASSWORD: test
          POSTGRES_DB: stayos_test
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379
        options: >-
          --health-cmd "redis-cli ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python 3.11
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Cache pip dependencies
        uses: actions/cache@v3
        with:
          path: ~/.cache/pip
          key: ${{ runner.os }}-pip-${{ hashFiles('requirements.txt') }}
          restore-keys: |
            ${{ runner.os }}-pip-

      - name: Install dependencies
        run: |
          pip install --upgrade pip
          pip install -r requirements-dev.txt

      - name: Lint with ruff
        run: ruff check src/

      - name: Type check with mypy
        run: mypy src/

      - name: Security check with bandit
        run: bandit -r src/ -ll

      - name: Dependency vulnerability scan
        run: safety check

      - name: Run Alembic migrations
        env:
          DATABASE_URL: postgresql+asyncpg://test:test@localhost:5432/stayos_test
        run: alembic upgrade head

      - name: Run tests with coverage
        env:
          DATABASE_URL: postgresql+asyncpg://test:test@localhost:5432/stayos_test
          REDIS_URL: redis://localhost:6379/1
        run: pytest src/ --cov=app --cov-report=term-missing --cov-fail-under=80

      - name: Upload coverage to PR
        uses: actions/github-script@v6
        if: always()
        with:
          script: |
            const fs = require('fs');
            if (fs.existsSync('coverage.xml')) {
              const coverage = fs.readFileSync('coverage.xml', 'utf8');
              // Parse and comment coverage summary on PR
            }

  frontend:
    name: Frontend — Lint, Type Check, Build
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Node.js 20
        uses: actions/setup-node@v3
        with:
          node-version: '20'

      - name: Install pnpm
        run: npm install -g pnpm

      - name: Cache pnpm dependencies
        uses: actions/cache@v3
        with:
          path: apps/web/node_modules
          key: ${{ runner.os }}-pnpm-${{ hashFiles('apps/web/package.json') }}
          restore-keys: |
            ${{ runner.os }}-pnpm-

      - name: Install dependencies
        working-directory: apps/web
        run: pnpm install

      - name: Lint with ESLint
        working-directory: apps/web
        run: pnpm lint

      - name: Type check with TypeScript
        working-directory: apps/web
        run: pnpm type-check

      - name: Build Next.js
        working-directory: apps/web
        run: pnpm build

```

## `.github/workflows/deploy-prod.yml`

- **Size:** 2.8 KB
- **Lines:** 94

```yml
name: Deploy to Production

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    name: Deploy to ECS Production
    runs-on: ubuntu-latest
    environment:
      name: production

    steps:
      - uses: actions/checkout@v3

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          role-to-assume: ${{ secrets.AWS_ROLE_ARN_PROD }}
          aws-region: me-south-1

      - name: Login to ECR
        uses: aws-actions/amazon-ecr-login@v1

      - name: Build and push Docker image
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          ECR_REPOSITORY: stayos-prod-api
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker build -f infra/docker/api/Dockerfile -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG .
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG

      - name: Run Alembic migrations
        run: |
          aws ecs run-task \
            --cluster stayos-prod-cluster \
            --task-definition stayos-prod-migrations \
            --launch-type FARGATE \
            --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=DISABLED}" \
            --overrides "containerOverrides=[{name=migrations,command=[alembic,upgrade,head]}]"

      - name: Update ECS API service
        run: |
          aws ecs update-service \
            --cluster stayos-prod-cluster \
            --service stayos-prod-api \
            --force-new-deployment

      - name: Update ECS worker service
        run: |
          aws ecs update-service \
            --cluster stayos-prod-cluster \
            --service stayos-prod-worker \
            --force-new-deployment

      - name: Wait for services stable
        run: |
          aws ecs wait services-stable \
            --cluster stayos-prod-cluster \
            --services stayos-prod-api stayos-prod-worker

      - name: Smoke test
        run: |
          curl -f https://api.stayos.com/health || exit 1

      - name: Deploy Next.js to Vercel
        uses: amondnet/vercel-action@v20
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.VERCEL_ORG_ID }}
          vercel-project-id: ${{ secrets.VERCEL_PROJECT_ID }}
          vercel-args: '--prod'

      - name: Create GitHub Release
        uses: actions/create-release@v1
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        with:
          tag_name: v${{ github.run_number }}
          release_name: Release v${{ github.run_number }}
          draft: false
          prerelease: false

      - name: Notify Sentry
        uses: getsentry/action-release@v1
        env:
          SENTRY_AUTH_TOKEN: ${{ secrets.SENTRY_AUTH_TOKEN }}
          SENTRY_ORG: stayos
          SENTRY_PROJECT: stayos-api
        with:
          environment: production

```

## `.github/workflows/release.yml`

- **Size:** 2.2 KB
- **Lines:** 61

```yml
name: Release

on:
  push:
    tags:
      - 'v*'

jobs:
  release-documentation:
    name: Package Documentation Release
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python 3.11
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Validate release prerequisites
        run: |
          echo "Validating documentation state for release ${{ github.ref }}"
          REQUIRED=(
            "README.md"
            "MASTER_CONTEXT.md"
            "PROJECT_VISION.md"
            "ROADMAP.md"
            "docs/phase--1/INDEX.md"
          )
          for f in "${REQUIRED[@]}"; do
            [ -f "$f" ] && echo "✅ $f" || (echo "❌ Missing: $f" && exit 1)
          done

      - name: Generate release notes
        run: |
          echo "# StayOS Release ${{ github.ref_name }}" > release_notes.md
          echo "" >> release_notes.md
          echo "**StayOS — AI-Powered Accommodation Operating System for MENA**" >> release_notes.md
          echo "" >> release_notes.md
          echo "## Repository State" >> release_notes.md
          echo "" >> release_notes.md
          echo "| Section | Documents |" >> release_notes.md
          echo "|---------|-----------|" >> release_notes.md
          echo "| Phase -1: Founder Discovery | $(find docs/phase--1 -name '*.md' | wc -l) documents |" >> release_notes.md
          echo "| Product Specifications | $(find docs/02_product -name '*.md' 2>/dev/null | wc -l) documents |" >> release_notes.md
          echo "| Customer Experience | $(find docs/03_customer_experience -name '*.md' 2>/dev/null | wc -l) documents |" >> release_notes.md
          echo "| Research | $(find research -name '*.md' 2>/dev/null | wc -l) templates |" >> release_notes.md
          cat release_notes.md

      - name: Create GitHub Release
        uses: actions/create-release@v1
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        with:
          tag_name: ${{ github.ref }}
          release_name: StayOS ${{ github.ref_name }}
          body_path: release_notes.md
          draft: false
          prerelease: ${{ contains(github.ref, '-rc') || contains(github.ref, '-beta') || contains(github.ref, '-alpha') }}

```

## `.github/workflows/deploy-staging.yml`

- **Size:** 2.0 KB
- **Lines:** 65

```yml
name: Deploy to Staging

on:
  push:
    branches: [ develop ]

jobs:
  deploy:
    name: Deploy to ECS Staging
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          role-to-assume: ${{ secrets.AWS_ROLE_ARN_STAGING }}
          aws-region: me-south-1

      - name: Login to ECR
        uses: aws-actions/amazon-ecr-login@v1

      - name: Build and push Docker image
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          ECR_REPOSITORY: stayos-staging-api
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker build -f infra/docker/api/Dockerfile -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG .
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG

      - name: Run Alembic migrations
        run: |
          aws ecs run-task \
            --cluster stayos-staging-cluster \
            --task-definition stayos-staging-migrations \
            --launch-type FARGATE \
            --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=DISABLED}" \
            --overrides "containerOverrides=[{name=migrations,command=[alembic,upgrade,head]}]"

      - name: Update ECS API service
        run: |
          aws ecs update-service \
            --cluster stayos-staging-cluster \
            --service stayos-staging-api \
            --force-new-deployment

      - name: Update ECS worker service
        run: |
          aws ecs update-service \
            --cluster stayos-staging-cluster \
            --service stayos-staging-worker \
            --force-new-deployment

      - name: Wait for services stable
        run: |
          aws ecs wait services-stable \
            --cluster stayos-staging-cluster \
            --services stayos-staging-api stayos-staging-worker

      - name: Smoke test
        run: |
          curl -f https://api-staging.stayos.com/health || exit 1

```

## `.github/workflows/security.yml`

- **Size:** 1.8 KB
- **Lines:** 75

```yml
name: Security

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main, develop ]
  schedule:
    - cron: '0 6 * * 1'

jobs:
  python-security:
    name: Python — Security Scan
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python 3.11
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'

      - name: Install security tools
        run: |
          pip install --upgrade pip
          pip install bandit safety

      - name: Run bandit (static security analysis)
        run: |
          if [ -d "tools/" ] && [ "$(ls -A tools/*.py 2>/dev/null)" ]; then
            bandit -r tools/ -ll --format txt
          else
            echo "No Python files to scan in tools/"
          fi
        continue-on-error: true

      - name: Check dependencies for known vulnerabilities
        run: |
          if [ -f "requirements.txt" ]; then
            safety check -r requirements.txt
          else
            echo "No requirements.txt — skipping dependency scan (Phase 0)"
          fi
        continue-on-error: true

  secrets-scan:
    name: Secrets — Scan for Exposed Credentials
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3
        with:
          fetch-depth: 0

      - name: Scan for hardcoded secrets
        uses: trufflesecurity/trufflehog@main
        with:
          path: ./
          base: main
          extra_args: --only-verified
        continue-on-error: true

  dependency-review:
    name: Dependency Review
    runs-on: ubuntu-latest
    if: github.event_name == 'pull_request'

    steps:
      - uses: actions/checkout@v3

      - name: Dependency Review
        uses: actions/dependency-review-action@v3
        continue-on-error: true

```

## `docker-compose.test.yml`

- **Size:** 0.7 KB
- **Lines:** 37

```yml
version: "3.8"

services:
  postgres:
    image: postgis/postgis:16-3.3-alpine
    container_name: stayos_postgres_test
    environment:
      POSTGRES_USER: test
      POSTGRES_PASSWORD: test
      POSTGRES_DB: stayos_test
    ports:
      - "5433:5432"
    networks:
      - stayos_test
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U test"]
      interval: 5s
      timeout: 3s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: stayos_redis_test
    ports:
      - "6380:6379"
    networks:
      - stayos_test
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 5

networks:
  stayos_test:
    driver: bridge

```

## `.github/workflows/docs.yml`

- **Size:** 0.6 KB
- **Lines:** 33

```yml
name: Documentation

on:
  push:
    branches: [ main, develop ]
    paths:
      - 'docs/**'
      - '*.md'
  pull_request:
    branches: [ main, develop ]
    paths:
      - 'docs/**'
      - '*.md'

jobs:
  build-docs:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Check markdown links
      uses: gaurav-nelson/github-action-markdown-link-check@v1
      with:
        use-quiet-mode: 'yes'
        config-file: '.github/markdown-link-check.json'
    
    - name: Check markdown linting
      uses: avto-dev/markdown-lint@v1
      with:
        config: '.github/markdown-lint.json'
        args: 'docs/**/*.md *.md'

```
