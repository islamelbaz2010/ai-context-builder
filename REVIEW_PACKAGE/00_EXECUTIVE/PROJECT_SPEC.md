# Project Specification — AI Context Builder

## Purpose

Produce a production-quality CLI tool that scans a directory tree of software projects and generates structured, AI-readable context files for each project, plus a master index of all projects.

## CLI

```
prepare-ai-context <ROOT_PATH> [OPTIONS]
```

## Detections

### Languages
Python, JavaScript, TypeScript, Java, Go, Rust, Ruby, PHP, C, C++, C#, Swift, Kotlin, Dart, HTML, CSS, Shell, Scala, Elixir, Haskell, R

### Frameworks
Next.js, React, Vue, Nuxt, Angular, Svelte/SvelteKit, Express, NestJS, Fastify, Hono, Astro, Remix, Vite, Django, Flask, FastAPI, Starlette, Tornado, Spring, Quarkus, Micronaut, Rails, Sinatra, Laravel, Symfony, Gin, Echo, Fiber, Chi, Actix, Axum, Warp, React Native, Flutter, Expo

### Package Managers
npm, Yarn, pnpm, Bun, pip, Poetry, Pipenv, uv, Conda, Cargo, Go Modules, Maven, Gradle, Composer, Bundler, pub, NuGet, Swift Package Manager

### Extra Detections
- CI/CD: GitHub Actions, GitLab CI, CircleCI, Jenkins, Travis CI, Azure Pipelines, Bitbucket Pipelines
- Containers: Docker, Docker Compose, Kubernetes, Helm
- Cloud: Vercel, Netlify, Fly.io, Render, Railway, Heroku, AWS, GCP, Terraform
- Testing: Jest, Vitest, Mocha, Cypress, Playwright, pytest
- Databases: PostgreSQL, MySQL, MongoDB, Redis, SQLite, Prisma, Drizzle, TypeORM

## Output Files (per project)

| File | Description |
| --- | --- |
| `AI_CONTEXT.md` | Master AI-ready document, self-contained for LLM prompts |
| `PROJECT_SUMMARY.md` | Narrative summary including git, tech, docs, deps |
| `FILE_TREE.md` | Directory tree with file sizes |
| `IMPORTANT_FILES.md` | Key config/entry-point files with embedded content |
| `DEPENDENCIES.md` | All dependencies from all manifests in Markdown tables |
| `TECH_STACK.md` | Detailed tech stack breakdown |
| `MANIFEST.json` | Machine-readable JSON descriptor |
| `context.zip` | ZIP archive of all above files |

Plus `COMPANY_INDEX.md` at the `generated/ai-ready/` root.

## Architecture

Clean Architecture with four layers:

```
Domain          → Entities, Interfaces (no external deps)
Config          → Settings (pyyaml)
Infrastructure  → FileSystem, Git, Archiver (gitpython, chardet, pathspec)
Application     → Detectors, Generators, Scanner, Orchestrator
CLI             → Click + Rich
```

## Non-Functional Requirements

- Python 3.11+
- Type-safe (`mypy --strict`)
- Parallelism via `concurrent.futures.ThreadPoolExecutor`
- Resume via JSON state file
- Logging to file + Rich console
- pytest unit tests with fixtures
- `make ci` runs lint + format-check + typecheck + tests
