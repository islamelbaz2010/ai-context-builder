"""Language detector — counts files per language weighted by significance."""

from __future__ import annotations

import json
import logging
from collections import Counter
from pathlib import Path
from typing import Optional

from ...domain.entities import FileInfo, Language, TechStack
from ...domain.interfaces import ILanguageDetector

logger = logging.getLogger(__name__)

# Maps file extension → Language
EXTENSION_MAP: dict[str, Language] = {
    # Python
    ".py": Language.PYTHON,
    ".pyi": Language.PYTHON,
    ".pyx": Language.PYTHON,
    # JavaScript
    ".js": Language.JAVASCRIPT,
    ".mjs": Language.JAVASCRIPT,
    ".cjs": Language.JAVASCRIPT,
    ".jsx": Language.JAVASCRIPT,
    # TypeScript
    ".ts": Language.TYPESCRIPT,
    ".tsx": Language.TYPESCRIPT,
    # Java
    ".java": Language.JAVA,
    # Go
    ".go": Language.GO,
    # Rust
    ".rs": Language.RUST,
    # Ruby
    ".rb": Language.RUBY,
    # PHP
    ".php": Language.PHP,
    # C
    ".c": Language.C,
    ".h": Language.C,
    # C++
    ".cpp": Language.CPP,
    ".cc": Language.CPP,
    ".cxx": Language.CPP,
    ".hpp": Language.CPP,
    ".hh": Language.CPP,
    # C#
    ".cs": Language.CSHARP,
    # Swift
    ".swift": Language.SWIFT,
    # Kotlin
    ".kt": Language.KOTLIN,
    ".kts": Language.KOTLIN,
    # Dart
    ".dart": Language.DART,
    # HTML
    ".html": Language.HTML,
    ".htm": Language.HTML,
    ".xhtml": Language.HTML,
    # CSS
    ".css": Language.CSS,
    ".scss": Language.CSS,
    ".sass": Language.CSS,
    ".less": Language.CSS,
    # Shell
    ".sh": Language.SHELL,
    ".bash": Language.SHELL,
    ".zsh": Language.SHELL,
    ".fish": Language.SHELL,
    # Scala
    ".scala": Language.SCALA,
    # Elixir
    ".ex": Language.ELIXIR,
    ".exs": Language.ELIXIR,
    # Haskell
    ".hs": Language.HASKELL,
    # R
    ".r": Language.R,
    ".R": Language.R,
}

# Files whose presence definitively identifies a language/platform
MANIFEST_LANGUAGE_HINTS: dict[str, Language] = {
    "requirements.txt": Language.PYTHON,
    "setup.py": Language.PYTHON,
    "pyproject.toml": Language.PYTHON,
    "Pipfile": Language.PYTHON,
    "go.mod": Language.GO,
    "Cargo.toml": Language.RUST,
    "pom.xml": Language.JAVA,
    "build.gradle": Language.JAVA,
    "build.gradle.kts": Language.KOTLIN,
    "Gemfile": Language.RUBY,
    "composer.json": Language.PHP,
    "pubspec.yaml": Language.DART,
    "Package.swift": Language.SWIFT,
    "mix.exs": Language.ELIXIR,
    "stack.yaml": Language.HASKELL,
}

# Languages that bias CSS toward "secondary" even if CSS files > source files
_MARKUP_LANGUAGES = {Language.HTML, Language.CSS}


class LanguageDetector(ILanguageDetector):
    def detect(self, files: list[FileInfo], project_path: Path) -> TechStack:
        counts: Counter[Language] = Counter()
        file_names = {f.path.name for f in files}

        for file in files:
            if file.is_binary:
                continue
            lang = EXTENSION_MAP.get(file.extension.lower())
            if lang:
                counts[lang] += 1

        # Boost via manifest hints
        for fname, lang in MANIFEST_LANGUAGE_HINTS.items():
            if fname in file_names:
                counts[lang] += 5

        # TypeScript subsumes JavaScript when both present
        if Language.TYPESCRIPT in counts and Language.JAVASCRIPT in counts:
            counts[Language.TYPESCRIPT] += counts[Language.JAVASCRIPT]
            del counts[Language.JAVASCRIPT]

        if not counts:
            tech = TechStack()
            tech.languages = [Language.UNKNOWN]
            tech.primary_language = Language.UNKNOWN
            return tech

        # Rank non-markup languages first for primary selection
        ordered = counts.most_common()
        primary: Optional[Language] = None
        for lang, _ in ordered:
            if lang not in _MARKUP_LANGUAGES:
                primary = lang
                break
        if primary is None:
            primary = ordered[0][0]

        # Keep languages with at least 1 file or a manifest hint
        languages = [lang for lang, cnt in ordered if cnt > 0]

        tech = TechStack()
        tech.languages = languages
        tech.primary_language = primary
        tech.language_file_counts = {lang.value: cnt for lang, cnt in ordered}
        return tech
