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
    "models.py": "Django ORM",
    "schema.prisma": "Prisma",
}


class FrameworkDetector:
    """Enriches a TechStack with framework, CI, container, and cloud information."""

    def detect(self, tech_stack: TechStack, files: list[FileInfo], project_path: Path) -> TechStack:
        file_names = {f.path.name for f in files}
        relative_paths = {str(f.relative_path) for f in files}
        file_map = {f.path.name: f for f in files}

        frameworks: set[Framework] = set()

        # Config-file based detection
        for cfg_file, fws in CONFIG_FILE_MAP.items():
            if cfg_file in file_names:
                frameworks.update(fws)

        # package.json dependency scanning
        if "package.json" in file_map:
            pkg_fw = self._scan_package_json(file_map["package.json"])
            frameworks.update(pkg_fw)

        # Python requirements.txt scanning
        for req_file in ("requirements.txt", "requirements-dev.txt", "requirements/base.txt"):
            if req_file in file_names or any(req_file in rp for rp in relative_paths):
                for f in files:
                    if f.path.name == "requirements.txt" and f.content:
                        py_fw = self._scan_requirements(f.content)
                        frameworks.update(py_fw)
                        break

        # pyproject.toml dependency scanning
        if "pyproject.toml" in file_map:
            f = file_map["pyproject.toml"]
            if f.content:
                for key, fw in PY_PYPROJECT_MAP.items():
                    if key in f.content.lower():
                        frameworks.add(fw)

        # go.mod scanning
        if "go.mod" in file_map:
            f = file_map["go.mod"]
            if f.content:
                for mod_path, fw in GO_MOD_MAP.items():
                    if mod_path in f.content:
                        frameworks.add(fw)

        # Cargo.toml scanning
        if "Cargo.toml" in file_map:
            f = file_map["Cargo.toml"]
            if f.content:
                for dep, fw in RUST_DEP_MAP.items():
                    if dep in f.content:
                        frameworks.add(fw)

        # Gemfile scanning
        if "Gemfile" in file_map:
            f = file_map["Gemfile"]
            if f.content:
                for gem, fw in RUBY_GEM_MAP.items():
                    if gem in f.content:
                        frameworks.add(fw)

        # pom.xml / build.gradle scanning
        for build_file in ("pom.xml", "build.gradle", "build.gradle.kts"):
            if build_file in file_map:
                f = file_map[build_file]
                if f.content:
                    for artifact, fw in JVM_DEP_MAP.items():
                        if artifact in f.content.lower():
                            frameworks.add(fw)
                    break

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

        # Cloud providers
        cloud: set[str] = set()
        for pattern, name in CLOUD_PATTERNS.items():
            if any(pattern in rp for rp in relative_paths) or pattern in file_names:
                cloud.add(name)
        tech_stack.cloud_providers = sorted(cloud)

        # Testing frameworks
        tests: set[str] = set()
        for pattern, name in TEST_PATTERNS.items():
            if any(pattern in rp for rp in relative_paths) or pattern in file_names:
                tests.add(name)
        # Also check package.json devDependencies
        if "package.json" in file_map:
            f = file_map["package.json"]
            if f.content:
                content_lower = f.content.lower()
                for t in ("jest", "vitest", "mocha", "jasmine", "ava", "karma"):
                    if '"' + t + '"' in content_lower:
                        tests.add(t.capitalize())
        tech_stack.testing_frameworks = sorted(tests)

        # Database detection
        dbs: set[str] = set()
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
