"""SYSTEM_MAP.md generator — code-level truth."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

from ...config.settings import ScanConfig
from ...domain.entities import FileInfo, Project, RepoType
from .package_utils import budget_for, is_prohibited_dir, token_count


class SystemMapGenerator:
    """Emit SYSTEM_MAP.md per AI_PACKAGE_EXECUTION_SPEC.md # FILE 3.

    For doc-corpus repositories this file is prohibited and must not be generated.
    """

    def __init__(self, scan_config: ScanConfig) -> None:
        self._config = scan_config

    def generate(self, project: Project) -> str:
        if project.repo_type == RepoType.DOC_CORPUS:
            return ""

        body = self._build_body(project)
        text = f"# System Map — {project.name}\n\n{body}"
        header = f"<!-- tokens: {token_count(text)} / budget {budget_for('SYSTEM_MAP.md', project.file_count)} -->"
        return f"{header}\n\n{text}"

    def _build_body(self, project: Project) -> str:
        lines: list[str] = []
        lines.extend(self._module_map(project))
        lines.append("")
        lines.extend(self._data_model(project))
        lines.append("")
        lines.extend(self._interface_surface(project))
        lines.append("")
        lines.extend(self._critical_flows(project))
        lines.append("")
        lines.extend(self._invariants(project))
        lines.append("")
        lines.extend(self._excerpts(project))
        return "\n".join(lines)

    def _module_map(self, project: Project) -> list[str]:
        lines = ["## Module Map", ""]
        top_dirs = self._top_source_dirs(project)
        if not top_dirs:
            lines.append("_No top-level source directories detected._")
            return lines
        for name, files in top_dirs.items():
            desc = self._describe_dir(name, files)
            lines.append(f"- `{name}/` — {desc}")
        return lines

    def _top_source_dirs(self, project: Project) -> dict[str, list[FileInfo]]:
        dirs: dict[str, list[FileInfo]] = defaultdict(list)
        for info in project.all_files:
            rel = info.relative_path
            if rel.parts and not is_prohibited_dir(rel.parts[0], self._config):
                first = rel.parts[0]
                if Path(first).is_dir() or (project.root_path / first).is_dir():
                    dirs[first].append(info)
        # Exclude very common non-source top-levels
        skip = {"node_modules", ".git", "__pycache__", "dist", "build", "out"}
        return {k: v for k, v in sorted(dirs.items()) if k not in skip}

    def _describe_dir(self, name: str, files: list[FileInfo]) -> str:
        exts = {f.extension.lower().lstrip(".") for f in files}
        if name in ("src", "source"):
            return "main source code"
        if name in ("tests", "test"):
            return "test suite"
        if name in ("app", "server", "api"):
            return "application / API layer"
        if name in ("lib", "utils", "core", "shared"):
            return "shared library / core utilities"
        if name in ("models", "db", "schemas"):
            return "data models and schema definitions"
        if name in ("routes", "controllers", "handlers"):
            return "route / controller layer"
        if name in ("public", "static", "assets"):
            return "static assets"
        if exts:
            return f"{name} module ({', '.join(sorted(exts)[:3])} files)"
        return f"{name} module"

    def _data_model(self, project: Project) -> list[str]:
        lines = ["## Data Model", ""]
        # Try to discover schema/entity files by name heuristic
        schema_files = [
            f
            for f in project.all_files
            if "schema" in f.path.name.lower()
            or "model" in f.path.name.lower()
            or "migration" in f.path.name.lower()
        ]
        if not schema_files:
            lines.append(
                "_No schema / model files detected. Deep model extraction is not yet implemented; "
                "examine source files directly for entity definitions._"
            )
            return lines

        lines.append("Entities and structures derived from schema/model files:")
        for f in schema_files[:8]:
            lines.append(f"- `{f.relative_path}` — candidate schema/model file")
        return lines

    def _interface_surface(self, project: Project) -> list[str]:
        lines = ["## Interface Surface", ""]
        routes = [
            f
            for f in project.all_files
            if "route" in f.path.name.lower() or f.path.name in ("main.py", "app.py")
        ]
        if not routes:
            lines.append("_No explicit route / CLI / RPC declarations extracted yet._")
            return lines

        lines.append("| Surface | Purpose | Auth |")
        lines.append("| --- | --- | --- |")
        for f in routes[:10]:
            lines.append(f"| `{f.relative_path}` | entry / routing file | — |")
        return lines

    def _critical_flows(self, project: Project) -> list[str]:
        lines = ["## Critical Flows", ""]
        flows = self._extract_flows(project)
        if not flows:
            if project.repo_type == RepoType.LIBRARY:
                lines.append(
                    "1. **Library usage** — consumer imports the package and calls exported "
                    "functions; no executable entry points were discoverable from source."
                )
            else:
                lines.append(
                    "_No concrete routing or entry-point evidence found. Critical flows cannot "
                    "be generated without inspectable routes, handlers, or entry files._"
                )
            return lines

        for i, flow in enumerate(flows[:6], 1):
            lines.append(f"{i}. **{flow['label']}** — {flow['description']}")
        return lines

    def _extract_flows(self, project: Project) -> list[dict[str, str]]:
        """Extract evidence-backed critical flows from routing/entry files."""
        flows: list[dict[str, str]] = []
        seen: set[tuple[str, str]] = set()

        def is_route_file(f: FileInfo) -> bool:
            name = f.path.name.lower()
            rel = str(f.relative_path).lower()
            if name in ("main.py", "app.py", "index.js", "index.ts", "server.js", "server.ts"):
                return True
            if any(
                p in rel
                for p in (
                    "/routes/",
                    "/routers/",
                    "/api/",
                    "/app/api/",
                    "/pages/api/",
                    "/controllers/",
                    "/handlers/",
                )
            ):
                return True
            return "route.ts" in name or "route.js" in name or "page.tsx" in name

        candidates = [f for f in project.all_files if f.content and is_route_file(f)]
        # Prefer files that actually contain route-like syntax
        route_files = []
        for f in candidates:
            content = f.content or ""
            if re.search(r"@\w+\.(get|post|put|delete|patch)\(", content, re.IGNORECASE):
                route_files.append(f)
            elif re.search(
                r"\b(?:app|router)\.(get|post|put|delete|patch)\(", content, re.IGNORECASE
            ):
                route_files.append(f)
            elif re.search(r"\bpath\(", content, re.IGNORECASE):
                route_files.append(f)
            elif re.search(
                r"export\s+(?:async\s+)?function\s+(GET|POST|PUT|DELETE|PATCH)\b",
                content,
                re.IGNORECASE,
            ):
                route_files.append(f)
        # If no strong signal, fall back to candidates at root/src level
        if not route_files and candidates:
            route_files = candidates[:10]

        for f in route_files[:30]:
            content = f.content or ""
            rel_path = str(f.relative_path)
            rel_lower = rel_path.lower()

            # Next.js App Router: infer route from app/**/route.ts path
            if "route.ts" in f.path.name.lower() or "route.js" in f.path.name.lower():
                parts = list(f.relative_path.parts)
                if "app" in parts:
                    idx = parts.index("app")
                    path_parts = parts[idx + 1 : -1]
                else:
                    path_parts = parts[:-1]
                path = "/" + "/".join(path_parts) if path_parts else "/"
                method_match = re.search(
                    r"export\s+(?:async\s+)?function\s+(GET|POST|PUT|DELETE|PATCH)\b",
                    content,
                    re.IGNORECASE,
                )
                method = method_match.group(1).upper() if method_match else "GET/POST"
                key = (method, path)
                if key not in seen:
                    seen.add(key)
                    flows.append(
                        {
                            "label": f"{method} {path}",
                            "description": f"App Router route handler in `{rel_path}`",
                        }
                    )
                continue

            # Next.js Pages Router API routes
            if "/pages/api" in rel_lower:
                suffix = rel_path.split("pages")[-1]
                suffix = re.sub(r"\.(tsx?|jsx?)$", "", suffix)
                suffix = suffix.replace("/index", "")
                path = suffix or "/"
                key = ("API", path)
                if key not in seen:
                    seen.add(key)
                    flows.append(
                        {
                            "label": f"API route {path}",
                            "description": f"Pages Router API handler in `{rel_path}`",
                        }
                    )
                continue

            # FastAPI / Flask decorators: @app.get("/path") or @router.post("/path")
            for match in re.finditer(
                r"@(\w+)\s*\.\s*(get|post|put|delete|patch)\s*\(\s*['\"]([^'\"]+)['\"]",
                content,
                re.IGNORECASE,
            ):
                method = match.group(2).upper()
                path = match.group(3)
                key = (method, path)
                if key not in seen:
                    seen.add(key)
                    flows.append(
                        {
                            "label": f"{method} {path}",
                            "description": f"HTTP endpoint in `{rel_path}`",
                        }
                    )

            # Express / Node.js: app.get("/path", ...) or router.post("/path", ...)
            for match in re.finditer(
                r"\b(?:app|router)\s*\.\s*(get|post|put|delete|patch)\s*\(\s*['\"]([^'\"]+)['\"]",
                content,
                re.IGNORECASE,
            ):
                method = match.group(1).upper()
                path = match.group(2)
                key = (method, path)
                if key not in seen:
                    seen.add(key)
                    flows.append(
                        {
                            "label": f"{method} {path}",
                            "description": f"Express route in `{rel_path}`",
                        }
                    )

            # Django path("path", view)
            for match in re.finditer(r"\bpath\s*\(\s*['\"]([^'\"]+)['\"]", content, re.IGNORECASE):
                path = match.group(1)
                key = ("path", path)
                if key not in seen:
                    seen.add(key)
                    flows.append(
                        {
                            "label": f"Django path {path}",
                            "description": f"URL pattern in `{rel_path}`",
                        }
                    )

        return flows

    def _invariants(self, project: Project) -> list[str]:
        lines = ["## Invariants & Sharp Edges", ""]
        warnings = []
        for f in project.all_files:
            if f.content:
                if "server-only" in f.content or "Server-only" in f.content:
                    warnings.append(
                        (
                            f"Server-only boundary enforced in `{f.relative_path}`",
                            str(f.relative_path),
                        )
                    )
                if "assert" in f.content and f.extension in (".py",):
                    warnings.append(
                        (f"Runtime assertions present in `{f.relative_path}`", str(f.relative_path))
                    )
        if not warnings:
            lines.append("_No explicit invariants discovered from a quick scan._")
        else:
            for msg, src in warnings[:5]:
                lines.append(f"- {msg} — source: {src}")
        return lines

    def _excerpts(self, project: Project) -> list[str]:
        lines = ["## Excerpts", ""]
        entry_files = [
            f
            for f in project.all_files
            if f.path.name in ("main.py", "app.py", "main.go", "index.js", "index.ts")
        ]
        if not entry_files:
            entry_files = [
                f for f in project.all_files if f.extension in (".py", ".go", ".js", ".ts", ".tsx")
            ][:1]
        for f in entry_files[:2]:
            content = f.content or ""
            snippet = "\n".join(content.splitlines()[:20])
            if snippet:
                lang = f.extension.lstrip(".")
                lines.append(f"### `{f.relative_path}`")
                lines.append(f"```{lang}")
                lines.append(snippet)
                lines.append("```")
                lines.append("")
        return lines
