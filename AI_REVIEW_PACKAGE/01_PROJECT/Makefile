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

regression: ## Run regression tests against golden outputs
	python scripts/run_regression.py --workers 2

golden: ## Regenerate golden outputs
	python scripts/run_regression.py --generate-golden --workers 2

benchmark: ## Run all benchmarks
	python -m benchmarks.benchmark_scan
	python -m benchmarks.benchmark_extraction
	python -m benchmarks.benchmark_export

verify: ## Run verification scripts against AI_READY output
	python scripts/verify_context.py
	python scripts/verify_exports.py
	python scripts/verify_evidence.py
	python scripts/verify_references.py
	python scripts/verify_confidence.py

summary: ## Aggregate CI reports into a summary
	python scripts/ci_summary.py

ci: test regression benchmark summary ## Run CI pipeline (pytest, regression, benchmarks, summary)

run-example: ## Run on the current directory as example
	prepare-ai-context . --output ./AI_READY_EXAMPLE --workers 2

generate-config: ## Generate a default config file
	@echo "Generating default ai_context_config.yaml..."
	prepare-ai-context --generate-config
