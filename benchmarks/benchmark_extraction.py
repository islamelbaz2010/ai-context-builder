#!/usr/bin/env python3
"""Benchmark the KnowledgeExtractor phase across all corpus projects."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from ai_context_builder.application.detectors.doc_detector import DocumentationDetector
from ai_context_builder.application.detectors.language_detector import LanguageDetector
from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
from ai_context_builder.application.scanner import ProjectScanner
from ai_context_builder.config.settings import Settings
from ai_context_builder.infrastructure.filesystem import FileSystemReader
from ai_context_builder.infrastructure.git_reader import GitReader
from benchmarks.common import find_corpus_projects, print_summary, save_report, timed


def benchmark_project(project_path: Path) -> dict[str, Any]:
    settings = Settings()
    fs = FileSystemReader(settings.scan)
    git = GitReader()
    lang = LanguageDetector()
    doc = DocumentationDetector()
    scanner = ProjectScanner(settings, fs, git, lang, doc)
    project = scanner.scan(project_path)
    extractor = KnowledgeExtractor()
    return timed("extract", project_path, lambda: extractor.extract(project))


def main() -> int:
    projects = find_corpus_projects()
    rows = []
    for project in projects:
        try:
            rows.append(benchmark_project(project))
        except Exception as exc:
            print(f"Skipping {project.name}: {exc}", file=sys.stderr)
    save_report("benchmark_extraction", rows)
    print_summary(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
