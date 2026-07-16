# Benchmarks Guide

Benchmarks measure `ai-context-builder` performance across the `tests/corpus/` fixtures.

## Benchmarks

- `benchmarks/benchmark_scan.py` — measures `ProjectScanner.scan()` per project.
- `benchmarks/benchmark_extraction.py` — measures `KnowledgeExtractor.extract()` per project.
- `benchmarks/benchmark_export.py` — measures the full `prepare-ai-context` export pipeline per project.

## Running Benchmarks

```bash
python benchmarks/benchmark_scan.py
python benchmarks/benchmark_extraction.py
python benchmarks/benchmark_export.py
```

Results are written as JSON to `tests/benchmark_results/<benchmark_name>.json`.

## Using `make`

```bash
make benchmark
```

This runs all three benchmarks and then prints the aggregate summary.

## Interpreting Results

Each benchmark reports elapsed time per corpus project and total/average time. Use these numbers to:

- Detect regressions after code changes.
- Identify slow projects or phases.
- Tune `parallel_workers` and `max_file_size_kb` for large workspaces.
