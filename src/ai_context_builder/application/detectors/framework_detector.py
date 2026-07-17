"""Framework detector — inspects config files and dependency manifests."""

from __future__ import annotations

import json
import logging
from pathlib import Path

from ...domain.entities import FileInfo, Framework, TechStack

logger = logging.getLogger(__name__)

# Config files that unambiguously identify a framework
CONFIG_FILE_MAP: dict[str, list[Framework]] = {
    "next.config.js": [Framework.NEXT_JS],
    "next.config.ts": [Framework.NEXT_JS],
    "next.config.mjs": [Framework.NEXT_JS],
    "nuxt.config.js": [Framework.NUXT],
    "nuxt.config.ts": [Framework.NUXT],
    "angular.json": [Framework.ANGULAR],
    "svelte.config.js": [Framework.SVELTE, Framework.SVELTEKIT],
    "svelte.config.ts": [Framework.SVELTE, Framework.SVELTEKIT],
    "astro.config.mjs": [Framework.ASTRO],
    "astro.config.ts": [Framework.ASTRO],
    "remix.config.js": [Framework.REMIX],
    "vite.config.js": [Framework.VITE],
    "vite.config.ts": [Framework.VITE],
    "manage.py": [Framework.DJANGO],
    "artisan": [Framework.LARAVEL],
    "mix.exs": [],  # Elixir/Phoenix — detected via language detector
}

# package.json dependency key → Framework
NPM_DEP_MAP: dict[str, Framework] = {
    "react": Framework.REACT,
    "react-dom": Framework.REACT,
    "next": Framework.NEXT_JS,
    "vue": Framework.VUE,
    "@nuxtjs/composition-api": Framework.NUXT,
    "nuxt": Framework.NUXT,
    "@angular/core": Framework.ANGULAR,
    "svelte": Framework.SVELTE,
    "@sveltejs/kit": Framework.SVELTEKIT,
    "express": Framework.EXPRESS,
    "@nestjs/core": Framework.NEST_JS,
    "fastify": Framework.FASTIFY,
    "hono": Framework.HONO,
    "astro": Framework.ASTRO,
    "@remix-run/react": Framework.REMIX,
    "vite": Framework.VITE,
    "react-native": Framework.REACT_NATIVE,
    "expo": Framework.EXPO,
}

# Python requirements strings → Framework
PY_DEP_MAP: dict[str, Framework] = {
    "django": Framework.DJANGO,
    "flask": Framework.FLASK,
    "fastapi": Framework.FASTAPI,
    "starlette": Framework.STARLETTE,
    "tornado": Framework.TORNADO,
}

# pyproject.toml / setup.py dependency strings → Framework
PY_PYPROJECT_MAP: dict[str, Framework] = {**PY_DEP_MAP}

# Gradle / Maven artifact IDs → Framework
JVM_DEP_MAP: dict[str, Framework] = {
    "spring-boot": Framework.SPRING,
    "spring-core": Framework.SPRING,
    "spring-web": Framework.SPRING,
    "quarkus": Framework.QUARKUS,
    "micronaut": Framework.MICRONAUT,
}

# Go module paths → Framework
GO_MOD_MAP: dict[str, Framework] = {
    "github.com/gin-gonic/gin": Framework.GIN,
    "github.com/labstack/echo": Framework.ECHO,
    "github.com/gofiber/fiber": Framework.FIBER,
    "github.com/go-chi/chi": Framework.CHI,
}

# Cargo.toml dependencies → Framework
RUST_DEP_MAP: dict[str, Framework] = {
    "actix-web": Framework.ACTIX,
    "axum": Framework.AXUM,
    "warp": Framework.WARP,
}

# Ruby Gemfile gems → Framework
RUBY_GEM_MAP: dict[str, Framework] = {
    "rails": Framework.RAILS,
    "sinatra": Framework.SINATRA,
}

# CI/CD file patterns
CI_PATTERNS: dict[str, str] = {
    ".github/workflows": "GitHub Actions",
    ".gitlab-ci.yml": "GitLab CI",
    ".circleci/config.yml": "CircleCI",
    "Jenkinsfile": "Jenkins",
    ".travis.yml": "Travis CI",
    "bitbucket-pipelines.yml": "Bitbucket Pipelines",
    "azure-pipelines.yml": "Azure Pipelines",
    ".drone.yml": "Drone CI",
    "appveyor.yml": "AppVeyor",
}

# Containerization indicators
CONTAINER_PATTERNS: dict[str, str] = {
    "Dockerfile": "Docker",
    "docker-compose.yml": "Docker Compose",
    "docker-compose.yaml": "Docker Compose",
    ".dockerignore": "Docker",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "helm": "Helm",
    "skaffold.yaml": "Skaffold",
}

# Cloud provider hints
CLOUD_PATTERNS: dict[str, str] = {
    "serverless.yml": "Serverless Framework",
    "serverless.yaml": "Serverless Framework",
    "vercel.json": "Vercel",
    "vercel.ts": "Vercel",
    ".vercel": "Vercel",
    "netlify.toml": "Netlify",
    "_redirects": "Netlify",
    "fly.toml": "Fly.io",
    "render.yaml": "Render",
    "railway.json": "Railway",
    "Procfile": "Heroku",
    "app.yaml": "Google App Engine",
    "cloudbuild.yaml": "Google Cloud Build",
    ".ebextensions": "AWS Elastic Beanstalk",
    "amplify.yml": "AWS Amplify",
    "terraform": "Terraform",
    "main.tf": "Terraform",
}

# Testing framework hints
TEST_PATTERNS: dict[str, str] = {
    "jest.config.js": "Jest",
    "jest.config.ts": "Jest",
    "jest.config.mjs": "Jest",
    "vitest.config.js": "Vitest",
    "vitest.config.ts": "Vitest",
    "cypress.json": "Cypress",
    "cypress.config.js": "Cypress",
    "cypress.config.ts": "Cypress",
    "playwright.config.js": "Playwright",
    "playwright.config.ts": "Playwright",
    ".mocharc.js": "Mocha",
    ".mocharc.yml": "Mocha",
    "pytest.ini": "pytest",
    "setup.cfg": "pytest",
    "conftest.py": "pytest",
}

# Database hints
DB_PATTERNS: dict[str, str] = {
    "prisma": "Prisma",
    "drizzle.config.ts": "Drizzle ORM",
    "drizzle.config.js": "Drizzle ORM",
    "knexfile.js": "Knex",
    "knexfile.ts": "Knex",
    "sequelize": "Sequelize",
    "typeorm": "TypeORM",
    "alembic.ini": "Alembic (SQLAlchemy)",
    "schema.prisma": "Prisma",
}

# Dependency-name → database / data-store hints (manifest-content scan)
PYTHON_DB_DEPS: dict[str, str] = {
    "asyncpg": "PostgreSQL",
    "psycopg2": "PostgreSQL",
    "psycopg": "PostgreSQL",
    "pg8000": "PostgreSQL",
    "sqlalchemy": "SQLAlchemy",
    "alembic": "Alembic (SQLAlchemy)",
    "pymongo": "MongoDB",
    "mongoengine": "MongoDB",
    "redis": "Redis",
    "aioredis": "Redis",
    "pymysql": "MySQL/MariaDB",
    "aiomysql": "MySQL/MariaDB",
    "mysql-connector-python": "MySQL/MariaDB",
    "sqlite3": "SQLite",
    "aiosqlite": "SQLite",
    "django": "Django ORM",
    "firebase-admin": "Firebase",
}

NPM_DB_DEPS: dict[str, str] = {
    "@supabase/supabase-js": "Supabase (PostgreSQL)",
    "pg": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mongoose": "MongoDB",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "ioredis": "Redis",
    "mysql2": "MySQL/MariaDB",
    "mysql": "MySQL/MariaDB",
    "better-sqlite3": "SQLite",
    "sqlite3": "SQLite",
    "firebase": "Firebase",
    "@prisma/client": "Prisma",
}

# Dependency-name → testing framework hints
PYTHON_TEST_DEPS: dict[str, str] = {
    "pytest": "pytest",
    "pytest-asyncio": "pytest",
    "pytest-cov": "pytest",
    "nose": "nose",
    "unittest": "unittest",
}

NPM_TEST_DEPS: dict[str, str] = {
    "jest": "Jest",
    "vitest": "Vitest",
    "mocha": "Mocha",
    "cypress": "Cypress",
    "playwright": "Playwright",
    "jasmine": "Jasmine",
    "ava": "Ava",
    "karma": "Karma",
}

# Dependency-name → cloud provider hints
CLOUD_DEP_DEPS: dict[str, str] = {
    "boto3": "AWS",
    "botocore": "AWS",
    "aws-sdk": "AWS",
    "@aws-sdk/": "AWS",
    "@azure/": "Azure",
    "google-cloud-": "Google Cloud",
    "@google-cloud/": "Google Cloud",
    "firebase": "Firebase",
    "firebase-admin": "Firebase",
    "@supabase/": "Supabase",
    "netlify": "Netlify",
    "vercel": "Vercel",
    "cloudflare": "Cloudflare",
    "@cloudflare/": "Cloudflare",
    "heroku": "Heroku",
}

# Files that should be scanned for dependency-derived evidence
_MANIFEST_NAMES = {
    "package.json",
    "requirements.txt",
    "requirements-dev.txt",
    "pyproject.toml",
    "go.mod",
    "cargo.toml",
    "gemfile",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "composer.json",
    "pubspec.yaml",
}


class FrameworkDetector:
    """Enriches a TechStack with framework, CI, container, and cloud information."""

    def detect(self, tech_stack: TechStack, files: list[FileInfo], project_path: Path) -> TechStack:
        file_names = {f.path.name for f in files}
        relative_paths = {str(f.relative_path) for f in files}

        frameworks: set[Framework] = set()
        dbs: set[str] = set()
        tests: set[str] = set()
        cloud: set[str] = set()

        manifest_names = _MANIFEST_NAMES

        for f in files:
            if not f.content:
                continue
            name_lower = f.path.name.lower()
            content = f.content
            content_lower = content.lower()

            # Only scan dependency manifests for dependency-derived evidence
            is_manifest = name_lower in manifest_names or any(
                name_lower.endswith(ext)
                for ext in (
                    ".txt",
                    ".toml",
                    ".json",
                    ".mod",
                    ".gradle",
                    ".kts",
                    ".xml",
                    ".yaml",
                    ".yml",
                )
            )
            if not is_manifest:
                continue

            # package.json scanning
            if name_lower == "package.json":
                try:
                    data = json.loads(content)
                except (json.JSONDecodeError, ValueError):
                    data = {}
                deps: dict[str, str] = {}
                for key in ("dependencies", "devDependencies", "peerDependencies"):
                    deps.update(data.get(key, {}))
                for dep_name in deps:
                    fw = NPM_DEP_MAP.get(dep_name)
                    if fw:
                        frameworks.add(fw)
                    db = NPM_DB_DEPS.get(dep_name)
                    if db:
                        dbs.add(db)
                    test = NPM_TEST_DEPS.get(dep_name)
                    if test:
                        tests.add(test)
                    cp = CLOUD_DEP_DEPS.get(dep_name)
                    if cp:
                        cloud.add(cp)
                continue

            # requirements.txt scanning
            if name_lower.startswith("requirements") and name_lower.endswith(".txt"):
                for line in content.splitlines():
                    pkg = (
                        line.strip()
                        .lower()
                        .split("#", 1)[0]
                        .split("==")[0]
                        .split(">=")[0]
                        .split("[")[0]
                        .strip()
                    )
                    if not pkg:
                        continue
                    fw = PY_DEP_MAP.get(pkg)
                    if fw:
                        frameworks.add(fw)
                    db = PYTHON_DB_DEPS.get(pkg)
                    if db:
                        dbs.add(db)
                    test = PYTHON_TEST_DEPS.get(pkg)
                    if test:
                        tests.add(test)
                    cp = CLOUD_DEP_DEPS.get(pkg)
                    if cp:
                        cloud.add(cp)
                continue

            # pyproject.toml scanning (both Poetry and PEP 621 sections)
            if name_lower == "pyproject.toml":
                for key, fw in PY_PYPROJECT_MAP.items():
                    if key in content_lower:
                        frameworks.add(fw)
                for dep, db in PYTHON_DB_DEPS.items():
                    if dep in content_lower:
                        dbs.add(db)
                for dep, test in PYTHON_TEST_DEPS.items():
                    if dep in content_lower:
                        tests.add(test)
                for dep, cp in CLOUD_DEP_DEPS.items():
                    if dep in content_lower:
                        cloud.add(cp)
                continue

            # go.mod scanning
            if name_lower == "go.mod":
                for mod_path, fw in GO_MOD_MAP.items():
                    if mod_path in content:
                        frameworks.add(fw)
                continue

            # Cargo.toml scanning
            if name_lower == "cargo.toml":
                for dep, fw in RUST_DEP_MAP.items():
                    if dep in content_lower:
                        frameworks.add(fw)
                continue

            # Gemfile scanning
            if name_lower == "gemfile":
                for gem, fw in RUBY_GEM_MAP.items():
                    if gem in content_lower:
                        frameworks.add(fw)
                continue

            # pom.xml / build.gradle scanning
            if name_lower in ("pom.xml", "build.gradle", "build.gradle.kts"):
                for artifact, fw in JVM_DEP_MAP.items():
                    if artifact in content_lower:
                        frameworks.add(fw)

        # Config-file based framework detection
        for cfg_file, fws in CONFIG_FILE_MAP.items():
            if cfg_file in file_names:
                frameworks.update(fws)

        tech_stack.frameworks = sorted(frameworks, key=lambda fw: fw.value)

        # CI/CD detection
        ci: set[str] = set()
        for pattern, name in CI_PATTERNS.items():
            if any(pattern in rp for rp in relative_paths) or pattern in file_names:
                ci.add(name)
        tech_stack.ci_cd = sorted(ci)

        # Containerization detection
        containers: set[str] = set()
        for pattern, name in CONTAINER_PATTERNS.items():
            if any(pattern in rp for rp in relative_paths) or pattern in file_names:
                containers.add(name)
        tech_stack.containerization = sorted(containers)

        # Cloud providers: combine file-path patterns with dependency-derived evidence
        for pattern, name in CLOUD_PATTERNS.items():
            if any(pattern in rp for rp in relative_paths) or pattern in file_names:
                cloud.add(name)
        tech_stack.cloud_providers = sorted(cloud)

        # Testing frameworks: combine config-file patterns with dependency-derived evidence
        for pattern, name in TEST_PATTERNS.items():
            if any(pattern in rp for rp in relative_paths) or pattern in file_names:
                tests.add(name)
        tech_stack.testing_frameworks = sorted(tests)

        # Database detection: combine file-path patterns, env files, and dependency-derived evidence
        for pattern, name in DB_PATTERNS.items():
            if any(pattern in rp for rp in relative_paths) or pattern in file_names:
                dbs.add(name)
        # Check env-like files for database URLs
        for f in files:
            if f.path.name in (".env.example", ".env.template", ".env.sample") and f.content:
                c = f.content.lower()
                if "postgres" in c or "postgresql" in c:
                    dbs.add("PostgreSQL")
                if "mysql" in c or "mariadb" in c:
                    dbs.add("MySQL/MariaDB")
                if "mongodb" in c or "mongo" in c:
                    dbs.add("MongoDB")
                if "redis" in c:
                    dbs.add("Redis")
                if "sqlite" in c:
                    dbs.add("SQLite")
        tech_stack.databases = sorted(dbs)

        return tech_stack

    def _scan_package_json(self, file_info: FileInfo) -> set[Framework]:
        found: set[Framework] = set()
        if not file_info.content:
            return found
        try:
            data = json.loads(file_info.content)
        except (json.JSONDecodeError, ValueError):
            return found

        all_deps: dict[str, str] = {}
        all_deps.update(data.get("dependencies", {}))
        all_deps.update(data.get("devDependencies", {}))
        all_deps.update(data.get("peerDependencies", {}))

        for dep_name in all_deps:
            fw = NPM_DEP_MAP.get(dep_name)
            if fw:
                found.add(fw)

        return found

    def _scan_requirements(self, content: str) -> set[Framework]:
        found: set[Framework] = set()
        for line in content.splitlines():
            line = line.strip().lower()
            if not line or line.startswith("#"):
                continue
            # Strip version specifiers
            pkg = line.split("==")[0].split(">=")[0].split("<=")[0].split("[")[0].strip()
            fw = PY_DEP_MAP.get(pkg)
            if fw:
                found.add(fw)
        return found
