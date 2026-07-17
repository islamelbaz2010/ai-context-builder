"""IMPORTANT_FILES.md generator — key files with their contents."""

from __future__ import annotations

from ...domain.entities import FileInfo, Project

# Files considered important enough to embed full content
IMPORTANT_FILENAMES: frozenset[str] = frozenset(
    {
        # Package manifests
        "package.json",
        "pyproject.toml",
        "requirements.txt",
        "Pipfile",
        "Cargo.toml",
        "go.mod",
        "pom.xml",
        "build.gradle",
        "build.gradle.kts",
        "composer.json",
        "Gemfile",
        "pubspec.yaml",
        "Package.swift",
        # Docker
        "Dockerfile",
        "docker-compose.yml",
        "docker-compose.yaml",
        # CI
        ".travis.yml",
        "Jenkinsfile",
        # Config
        "tsconfig.json",
        ".eslintrc.json",
        ".eslintrc.js",
        "babel.config.js",
        "jest.config.js",
        "vitest.config.ts",
        "next.config.js",
        "next.config.ts",
        "vite.config.ts",
        "svelte.config.js",
        "astro.config.mjs",
        "vercel.json",
        "netlify.toml",
        "fly.toml",
        "Makefile",
        ".env.example",
        ".env.template",
        ".env.sample",
        # Entry points
        "main.py",
        "app.py",
        "server.py",
        "wsgi.py",
        "asgi.py",
        "manage.py",
        "index.js",
        "index.ts",
        "main.go",
        "main.rs",
        "Main.java",
        "app.rb",
        "index.php",
        "Program.cs",
        "main.dart",
    }
)

_MAX_CONTENT_CHARS = 4000  # truncate very long files for readability


class ImportantFilesGenerator:
    def generate(self, project: Project, max_files: int = 30) -> str:
        lines: list[str] = [
            f"# Important Files — {project.name}",
            "",
            f"_Generated: {project.scanned_at.strftime('%Y-%m-%d %H:%M UTC')}_",
            "",
        ]

        prioritised = self._prioritise(project.important_files, max_files)

        if not prioritised:
            lines.append("_No important files detected._")
            return "\n".join(lines)

        for file in prioritised:
            lines += [
                f"## `{file.relative_path}`",
                "",
                f"- **Size:** {file.size_kb:.1f} KB",
                f"- **Lines:** {file.line_count}",
                "",
            ]
            if file.content:
                ext = file.extension.lstrip(".")
                content = file.content
                truncated = False
                if len(content) > _MAX_CONTENT_CHARS:
                    content = content[:_MAX_CONTENT_CHARS]
                    truncated = True
                lines.append(f"```{ext}")
                lines.append(content)
                if truncated:
                    lines.append(f"\n… [truncated — full file is {file.line_count} lines]")
                lines.append("```")
            else:
                lines.append("_Content not available (binary or exceeds size limit)._")
            lines.append("")

        return "\n".join(lines)

    def _prioritise(self, files: list[FileInfo], max_files: int) -> list[FileInfo]:
        """Sort by importance: named important files first, then by size descending."""
        named = [f for f in files if f.path.name in IMPORTANT_FILENAMES]
        others = [f for f in files if f.path.name not in IMPORTANT_FILENAMES]

        # Sort named by their order in the frozen set (via index trick) then alphabetically
        named_sorted = sorted(
            named,
            key=lambda f: (
                (
                    0
                    if f.path.name
                    in {
                        "package.json",
                        "pyproject.toml",
                        "requirements.txt",
                        "Cargo.toml",
                        "go.mod",
                    }
                    else 1
                ),
                f.path.name,
            ),
        )

        combined = named_sorted + sorted(others, key=lambda f: -f.size_bytes)
        return combined[:max_files]
