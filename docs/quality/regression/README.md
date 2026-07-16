# Regression Testing Guide

Regression tests ensure `prepare-ai-context` produces stable, expected output for the `tests/corpus/` fixtures.

## How it Works

`scripts/run_regression.py`:

1. Runs `prepare-ai-context` for each corpus repository.
2. Normalizes volatile output (timestamps, durations, absolute paths, file sizes).
3. Compares generated output against `tests/golden_outputs/<corpus>/golden.json`.
4. Writes a readable diff report to `tests/regression_report.md`.

## Generating Golden Outputs

Golden outputs are committed to the repository and regenerated only when output format intentionally changes:

```bash
python scripts/run_regression.py --generate-golden --workers 2
```

## Running Regression

```bash
python scripts/run_regression.py --workers 2
```

Exit code `0` means all corpora match their golden baselines.

## Normalization

The regression harness normalizes:

- ISO timestamps and `YYYY-MM-DD HH:MM UTC` strings
- `Duration: X.XXs` and `Scan completed in X.XXs` values
- `scan_duration_seconds` JSON values
- Absolute corpus/output paths
- File sizes in file trees (e.g., `129 B` becomes `SIZE B`)

This keeps the comparison stable across runs and machines.
