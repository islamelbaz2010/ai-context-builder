#!/usr/bin/env python3
"""Generate the realistic test corpus for ai-context-builder."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "tests" / "corpus"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def clean() -> None:
    if CORPUS.exists():
        shutil.rmtree(CORPUS)
    CORPUS.mkdir(parents=True, exist_ok=True)


def python_repo() -> None:
    base = CORPUS / "python"
    write(base / "README.md", "# Python Service\n\nA FastAPI-based microservice.\n")
    write(
        base / "pyproject.toml",
        '[project]\nname = "python-service"\nversion = "0.3.0"\nrequires-python = ">=3.11"\n',
    )
    write(
        base / "requirements.txt",
        "fastapi>=0.100\nuvicorn[standard]>=0.22\nhttpx>=0.24\npydantic>=2.0\n",
    )
    write(
        base / "Dockerfile",
        'FROM python:3.11-slim\nWORKDIR /app\nCOPY . .\nRUN pip install -r requirements.txt\nCMD ["uvicorn", "main:app", "--host", "0.0.0.0"]\n',
    )
    write(
        base / "src" / "app" / "main.py",
        'from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get("/")\ndef read_root():\n    return {"message": "hello"}\n',
    )
    write(base / "src" / "app" / "__init__.py", "")
    write(
        base / "tests" / "test_main.py",
        'from fastapi.testclient import TestClient\nfrom app.main import app\nclient = TestClient(app)\n\ndef test_root():\n    r = client.get("/")\n    assert r.status_code == 200\n',
    )
    write(
        base / "docs" / "ARCHITECTURE.md",
        "# Architecture\n\nThe service exposes an HTTP API and uses FastAPI.\n",
    )
    write(
        base / "docs" / "ROADMAP.md",
        "# Roadmap\n\n- v0.4: Add user endpoints\n- v1.0: Stable release\n",
    )


def nextjs_repo() -> None:
    base = CORPUS / "nextjs"
    pkg = {
        "name": "nextjs-app",
        "version": "1.0.0",
        "private": True,
        "dependencies": {
            "next": "14.0.0",
            "react": "18.2.0",
            "react-dom": "18.2.0",
        },
        "devDependencies": {
            "typescript": "5.0.0",
            "jest": "29.0.0",
            "@types/react": "18.0.0",
        },
    }
    write(base / "package.json", json.dumps(pkg, indent=2) + "\n")
    write(
        base / "next.config.js", "/** @type {import('next').NextConfig} */\nmodule.exports = {};\n"
    )
    write(base / "tsconfig.json", '{"compilerOptions": {"strict": true, "jsx": "react-jsx"}}\n')
    write(base / "README.md", "# Next.js App\n\nA React application with TypeScript.\n")
    write(
        base / "src" / "app" / "page.tsx",
        "export default function Home() {\n  return <h1>Hello Next.js</h1>;\n}\n",
    )
    write(
        base / "src" / "app" / "layout.tsx",
        "export default function Layout({ children }: { children: React.ReactNode }) {\n  return <html><body>{children}</body></html>;\n}\n",
    )
    write(
        base / "src" / "components" / "Button.tsx",
        "export function Button({ label }: { label: string }) {\n  return <button>{label}</button>;\n}\n",
    )


def php_repo() -> None:
    base = CORPUS / "php"
    write(base / "README.md", "# PHP API\n\nA PHP application using Composer.\n")
    composer = {
        "name": "example/php-api",
        "description": "A simple PHP API",
        "require": {"php": ">=8.1", "slim/slim": "^4.0"},
        "require-dev": {"phpunit/phpunit": "^10.0"},
    }
    write(base / "composer.json", json.dumps(composer, indent=2) + "\n")
    write(
        base / "public" / "index.php",
        "<?php\nrequire '../vendor/autoload.php';\n\n$app = new Slim\\App();\n$app->get('/', function ($request, $response) {\n    return $response->write('Hello PHP');\n});\n$app->run();\n",
    )
    write(
        base / "src" / "Controller.php",
        "<?php\nnamespace App;\n\nclass Controller {\n    public function hello(): string {\n        return 'hello';\n    }\n}\n",
    )
    write(
        base / "tests" / "ControllerTest.php",
        "<?php\nuse PHPUnit\\Framework\\TestCase;\nuse App\\Controller;\n\nclass ControllerTest extends TestCase {\n    public function testHello() {\n        $c = new Controller();\n        $this->assertEquals('hello', $c->hello());\n    }\n}\n",
    )


def docs_only_repo() -> None:
    base = CORPUS / "docs-only"
    write(base / "README.md", "# Documentation\n\nThis repository contains only documentation.\n")
    write(base / "VISION.md", "# Vision\n\nBuild the most reliable platform for AI governance.\n")
    write(base / "MISSION.md", "# Mission\n\nEmpower teams with canonical context.\n")
    write(
        base / "STRATEGY.md",
        "# Strategy\n\n1. Standardize identity.\n2. Trust all records.\n3. Ship context bundles.\n",
    )
    write(
        base / "ARCHITECTURE.md", "# Architecture\n\nThe system uses a git-native record store.\n"
    )
    write(
        base / "DECISIONS.md",
        "# Decisions\n\n## ADR-001: Use Markdown for records\n\nStatus: accepted\n\nWe will store all records as Markdown with frontmatter.\n",
    )
    write(
        base / "GLOSSARY.md",
        "# Glossary\n\n- **Record**: a versioned document with a canonical ID.\n- **Context**: a selection of records for an AI session.\n",
    )


def mixed_monorepo() -> None:
    base = CORPUS / "mixed-monorepo"
    write(
        base / "README.md",
        "# Mixed Monorepo\n\nA monorepo containing Python and TypeScript packages.\n",
    )
    write(
        base / "package.json",
        '{"name": "monorepo", "private": true, "workspaces": ["packages/*"]}\n',
    )
    write(base / "pyproject.toml", '[project]\nname = "monorepo"\nversion = "0.1.0"\n')
    write(
        base / "docker-compose.yml",
        "version: '3'\nservices:\n  api:\n    build: packages/python-api\n  web:\n    build: packages/web\n",
    )
    write(
        base / "packages" / "python-api" / "pyproject.toml",
        '[project]\nname = "python-api"\nversion = "0.1.0"\n',
    )
    write(
        base / "packages" / "python-api" / "main.py",
        'from fastapi import FastAPI\napp = FastAPI()\n\n@app.get("/")\ndef root():\n    return {"ok": true}\n',
    )
    write(
        base / "packages" / "web" / "package.json",
        '{"name": "web", "version": "1.0.0", "dependencies": {"next": "14.0.0"}}\n',
    )
    write(
        base / "packages" / "web" / "src" / "index.tsx",
        "export default function App() { return <h1>Monorepo Web</h1>; }\n",
    )
    write(
        base / "packages" / "shared" / "types.ts",
        "export interface User { id: string; name: string; }\n",
    )
    write(
        base / "docs" / "ARCHITECTURE.md",
        "# Monorepo Architecture\n\nThe monorepo is divided into `packages/`.\n",
    )


def legacy_repo() -> None:
    base = CORPUS / "legacy"
    write(base / "README.md", "# Legacy Service\n\nAn older Python service with setup.py.\n")
    write(
        base / "setup.py",
        "from setuptools import setup\nsetup(name='legacy-service', version='0.1.0')\n",
    )
    write(base / "requirements.txt", "flask==0.12.5\nrequests\n")
    write(
        base / "app" / "main.py",
        "from flask import Flask\napp = Flask(__name__)\n\n@app.route('/')\ndef home():\n    return 'hello'\n\nif __name__ == '__main__':\n    app.run()\n",
    )
    write(base / "app" / "__init__.py", "")
    write(
        base / "tests" / "test_main.py",
        "import unittest\nfrom app.main import app\n\nclass TestMain(unittest.TestCase):\n    def test_home(self):\n        client = app.test_client()\n        r = client.get('/')\n        self.assertEqual(r.status_code, 200)\n",
    )


def broken_repo() -> None:
    base = CORPUS / "broken"
    write(base / "README.md", "# Broken Repo\n\nThis repository is intentionally malformed.\n")
    write(base / "package.json", '{"name": "broken", "version": "1.0.0", "dependencies": {')
    write(base / "pyproject.toml", '[project\nname = broken\nversion = "0.1.0"')
    write(base / "src" / "main.py", "def broken(\n")
    write(base / "src" / "main.js", "import { missing } from 'no-such-module';\n")


def duplicate_repo() -> None:
    base = CORPUS / "duplicate"
    write(base / "README.md", "# Python Service\n\nA FastAPI-based microservice.\n")
    write(
        base / "pyproject.toml",
        '[project]\nname = "python-service"\nversion = "0.3.0"\nrequires-python = ">=3.11"\n',
    )
    write(
        base / "requirements.txt",
        "fastapi>=0.100\nuvicorn[standard]>=0.22\nhttpx>=0.24\npydantic>=2.0\n",
    )
    write(
        base / "src" / "app" / "main.py",
        'from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get("/")\ndef read_root():\n    return {"message": "hello"}\n',
    )


def governance_repo() -> None:
    base = CORPUS / "governance"
    write(
        base / "README.md",
        "# Governance Repository\n\nCanonical governance for the DemoPortfolio.\n",
    )
    write(
        base / "CONSTITUTION.md",
        "# Constitution\n\nThis is the highest authority for DemoPortfolio.\n",
    )
    write(base / "CHARTER.md", "# Charter\n\nThe operating charter for the portfolio.\n")
    write(
        base / "ARCHITECTURE.md",
        "# Conceptual Architecture\n\nThe system has identity, reference, trust, and context layers.\n",
    )
    write(
        base / "DECISIONS.md",
        "# Decision Log\n\n## DL-001: Adopt Markdown records\n\nStatus: ratified\n\nDecision: use Markdown with frontmatter for all records.\n",
    )
    write(
        base / "GLOSSARY.md",
        "# Glossary\n\n- **Identity**: a canonical, collision-free identifier.\n- **Reference**: a stable link to a record or file.\n",
    )
    (base / "registry").mkdir(parents=True, exist_ok=True)
    (base / "projects").mkdir(parents=True, exist_ok=True)
    (base / "sessions").mkdir(parents=True, exist_ok=True)


def investor_package_repo() -> None:
    base = CORPUS / "investor-package"
    write(base / "README.md", "# Investor Package\n\nDocuments for the Series A round.\n")
    write(base / "PITCH.md", "# Pitch\n\nEunoia helps teams build trustworthy AI context.\n")
    write(
        base / "BUSINESS_MODEL.md",
        "# Business Model\n\nRevenue comes from enterprise SaaS and support.\n",
    )
    write(
        base / "FINANCIALS.md",
        "# Financials\n\n- ARR: $1M\n- Burn: $150k/month\n- Runway: 18 months\n",
    )
    write(
        base / "PROJECT_PLAN.md",
        "# Project Plan\n\nPhase 1: Intelligence Pipeline.\nPhase 2: Memory and Knowledge Graph.\n",
    )
    write(
        base / "MARKET.md",
        "# Market\n\nThe AI context tooling market is expected to grow rapidly.\n",
    )
    write(base / "TEAM.md", "# Team\n\n- CEO: Pat Example\n- CTO: Chris Sample\n")
    write(base / "docs" / "RISK.md", "# Risks\n\n- Adoption risk\n- Execution risk\n")


def main() -> None:
    clean()
    python_repo()
    nextjs_repo()
    php_repo()
    docs_only_repo()
    mixed_monorepo()
    legacy_repo()
    broken_repo()
    duplicate_repo()
    governance_repo()
    investor_package_repo()
    (CORPUS / ".gitignore").write_text(
        "# Ignore any generated AI_READY/CLAUDE_PROJECT_READY inside corpus fixtures\nAI_READY/\nCLAUDE_PROJECT_READY/\n*.zip\n",
        encoding="utf-8",
    )
    print(f"Corpus generated at {CORPUS}")


if __name__ == "__main__":
    main()
