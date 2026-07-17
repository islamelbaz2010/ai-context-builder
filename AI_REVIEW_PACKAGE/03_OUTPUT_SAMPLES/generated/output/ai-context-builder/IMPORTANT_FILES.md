# Important Files — ai-context-builder

_Generated: 2026-07-15 20:55 UTC_

## `pyproject.toml`

- **Size:** 1.6 KB
- **Lines:** 72

```toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "ai-context-builder"
version = "1.0.0"
description = "Automatically generate AI-ready context from software projects"
readme = "README.md"
requires-python = ">=3.11"
license = { text = "MIT" }
keywords = ["ai", "context", "llm", "code-analysis", "cli", "developer-tools"]
classifiers = [
    "Development Status :: 5 - Production/Stable",
    "Environment :: Console",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: MIT License",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Topic :: Software Development :: Libraries :: Python Modules",
    "Topic :: Utilities",
]
dependencies = [
    "click>=8.1",
    "rich>=13.7",
    "pyyaml>=6.0",
    "gitpython>=3.1",
    "pathspec>=0.11",
    "chardet>=5.2",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4",
    "pytest-cov>=4.1",
    "pytest-mock>=3.12",
    "black>=23.0",
    "ruff>=0.1",
    "mypy>=1.5",
    "types-PyYAML>=6.0",
]

[project.scripts]
prepare-ai-context = "ai_context_builder.cli:main"

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
ai_context_builder = ["py.typed"]

[tool.black]
line-length = 100
target-version = ["py311"]

[tool.ruff]
line-length = 100
target-version = "py311"
select = ["E", "W", "F", "I", "B", "C4", "UP"]
ignore = ["B008", "E501"]

[tool.mypy]
python_version = "3.11"
strict = true
ignore_missing_imports = true
warn_return_any = true
warn_unused_configs = true

[tool.pytest.ini_options]
testpaths = ["tests"]
addopts = "-v --tb=short"

```

## `Makefile`

- **Size:** 1.7 KB
- **Lines:** 56

```
.PHONY: install install-dev test lint format typecheck clean build run help

PYTHON := python3
PIP := pip3
PROJECT := ai-context-builder
SRC := src/ai_context_builder
TESTS := tests

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install production dependencies
	$(PIP) install -e .

install-dev: ## Install all dependencies including dev
	$(PIP) install -e ".[dev]"

test: ## Run tests
	pytest $(TESTS) -v --tb=short

test-cov: ## Run tests with coverage report
	pytest $(TESTS) -v --tb=short --cov=$(SRC) --cov-report=term-missing --cov-report=html

lint: ## Lint code with ruff
	ruff check $(SRC) $(TESTS)

format: ## Format code with black
	black $(SRC) $(TESTS)

format-check: ## Check formatting without modifying
	black --check $(SRC) $(TESTS)

typecheck: ## Run type checking with mypy
	mypy $(SRC)

clean: ## Remove build artifacts and caches
	rm -rf build dist *.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name htmlcov -exec rm -rf {} + 2>/dev/null || true
	find . -name "*.pyc" -delete 2>/dev/null || true
	find . -name ".coverage" -delete 2>/dev/null || true

build: ## Build distribution packages
	$(PYTHON) -m build

ci: lint format-check typecheck test ## Run all CI checks

run-example: ## Run on the current directory as example
	prepare-ai-context . --output ./AI_READY_EXAMPLE --workers 2

generate-config: ## Generate a default config file
	@echo "Generating default ai_context_config.yaml..."
	prepare-ai-context --generate-config

```
