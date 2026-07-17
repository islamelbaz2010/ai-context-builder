"""SOURCE_INDEX.md generator — navigation and calibrated ignorance."""

from __future__ import annotations

import re
from pathlib import Path

from ...config.settings import ScanConfig
from ...domain.entities import KnowledgeDocument, Project
from .package_utils import budget_for, is_prohibited_dir, is_prohibited_file, token_count


class SourceIndexGenerator:
    """Emit SOURCE_INDEX.md per AI_PACKAGE_EXECUTION_SPEC.md # FILE 2."""

    def __init__(self, scan_config: ScanConfig) -> None:
        self._config = scan_config

    def generate(self, project: Project) -> str:
        budget = budget_for("SOURCE_INDEX.md", project.file_count)
        body = self._build_body(project, budget)
        text = f"# Source Index — {project.name}\n\n{body}"
        tokens = token_count(text)
        if tokens > budget:
            # Hard ceiling: truncate on whole lines to avoid breaking markdown.
            max_chars = budget * 4
            body = text[:max_chars].rsplit("\n", 1)[0]
            text = f"{body}\n\n_…content truncated at token budget {budget}_"
        header = f"<!-- tokens: {token_count(text)} / budget {budget} -->"
        return f"{header}\n\n{text}"

    def _build_body(self, project: Project, budget: int) -> str:
        tree_lines = self._annotated_tree(project)
        pointer_lines = self._retrieval_pointers(project)
        # Reserve budget for the tree, pointers, title, and token header.
        title_text = f"# Source Index — {project.name}\n\n"
        header_text = f"<!-- tokens: {token_count('')} / budget {budget} -->\n\n"
        overhead_text = title_text + header_text + "\n".join(tree_lines + [""] + pointer_lines)
        overhead_tokens = token_count(overhead_text)
        # Leave a small safety margin for markdown/join overhead.
        doc_budget = max(200, budget - overhead_tokens - 30)

        lines: list[str] = []
        lines.extend(tree_lines)
        lines.append("")
        lines.extend(self._document_index(project, doc_budget))
        lines.append("")
        lines.extend(pointer_lines)
        return "\n".join(lines)

    def _annotated_tree(self, project: Project) -> list[str]:
        lines = ["## Annotated Tree", ""]
        root = project.root_path
        lines.append(f"`{root.name}/` — project root")
        self._walk_tree(root, root, "  ", lines, depth=0)
        return lines

    def _walk_tree(
        self,
        path: Path,
        root: Path,
        prefix: str,
        lines: list[str],
        depth: int,
    ) -> None:
        if depth >= 3:
            return
        try:
            entries = sorted(path.iterdir(), key=lambda e: e.name.lower())
        except (PermissionError, OSError):
            return

        dirs = [
            e
            for e in entries
            if e.is_dir()
            and not is_prohibited_dir(e.name, self._config)
            and not is_prohibited_file(e.relative_to(root))
        ]

        for entry in dirs:
            rel = entry.relative_to(root)
            annotation = self._directory_annotation(entry, root)
            lines.append(f"{prefix}└── `{rel}/` — {annotation}")
            self._walk_tree(entry, root, prefix + "    ", lines, depth + 1)

    def _directory_annotation(self, path: Path, root: Path) -> str:
        # Prefer first sentence of a local README for docs directories
        readme_candidates = sorted(path.glob("README*"), key=lambda p: p.name.lower())
        if readme_candidates:
            try:
                text = readme_candidates[0].read_text(encoding="utf-8", errors="ignore")
                first = text.strip().split(".")[0]
                if first:
                    return first.strip().replace("\n", " ")[:120]
            except OSError:
                pass

        name = path.name.lower()
        if "src" in name or name in ("src", "source", "lib", "app", "server", "api"):
            return "source code and implementation"
        if name in ("tests", "test", "spec", "specs"):
            return "test suite"
        if name in ("docs", "doc", "documentation"):
            return "documentation and guides"
        if name in ("scripts", "bin"):
            return "scripts and executables"
        if name in (".github", ".gitlab"):
            return "CI/CD and repository automation"
        if name in ("public", "assets", "static"):
            return "static assets"
        if "config" in name or name in ("config", "configs", "settings"):
            return "configuration"
        return "project directory"

    def _document_index(self, project: Project, budget: int) -> list[str]:
        lines = ["## Document Index", ""]
        docs = project.documentation.knowledge_docs
        if not docs:
            lines.append("_No knowledge documents detected._")
            return lines

        # Deduplicate by canonical/historical
        canonical_paths: dict[str, KnowledgeDocument] = {}
        historical: list[KnowledgeDocument] = []
        excluded: list[KnowledgeDocument] = []
        # Sort by importance descending so authoritative/root docs are preferred.
        for doc in sorted(docs, key=lambda d: (-(d.importance_score or 0), str(d.relative_path))):
            if not doc.content or len(doc.content.strip()) < 50:
                excluded.append(doc)
                continue
            # Simple family key: category + stem similarity
            family = doc.category.value
            # Exact same stem within a category -> historical draft
            stem = doc.path.stem.lower().rsplit("-v", 1)[0].replace("_", "-")
            key = f"{family}:{stem}"
            if key in canonical_paths:
                historical.append(doc)
            else:
                canonical_paths[key] = doc

        lines.append("| Path | Category | Date | Summary | Authority |")
        lines.append("| --- | --- | --- | --- | --- |")

        used = token_count("\n".join(lines))
        kept = 0
        for doc in sorted(
            canonical_paths.values(),
            key=lambda d: (-(d.importance_score or 0), str(d.relative_path)),
        ):
            cat = doc.category.value
            date = self._doc_date(doc)
            summary = (doc.summary or doc.title or f"{cat} document").replace("|", "\\|")[:80]
            flag = self._authority_flag(doc)
            row = f"| `{doc.relative_path}` | {cat} | {date} | {summary} | {flag} |"
            row_tokens = token_count(row)
            if used + row_tokens > budget:
                omitted = len(canonical_paths) - kept
                if omitted > 0:
                    lines.append(
                        f"| _{omitted} additional document(s) omitted to stay within token budget_ "
                        "| | | | |"
                    )
                break
            lines.append(row)
            used += row_tokens
            kept += 1

        if historical:
            stems = {d.path.stem.lower().rsplit("-v", 1)[0].replace("_", "-") for d in historical}
            lines.append(
                f"| _{len(historical)} earlier/historical draft(s) at "
                f"`{'`, `'.join(sorted(stems))}_` | | | | historical |"
            )

        if excluded:
            lines.append(
                f"| _{len(excluded)} template shell / empty document(s) excluded_ | | | | excluded |"
            )

        return lines

    def _doc_date(self, doc: KnowledgeDocument) -> str:
        # Try to extract an ISO date from the first few lines
        if doc.content:
            for line in doc.content.splitlines()[:20]:
                m = re.search(r"(\d{4}-\d{2}-\d{2})", line)
                if m:
                    return m.group(1)
        return "—"

    def _authority_flag(self, doc: KnowledgeDocument) -> str:
        # Look for declared status / version / ratification
        if not doc.content:
            return "canonical (by recency; no declared status)"
        content_lower = doc.content.lower()
        if "status: ratified" in content_lower or "ratified" in content_lower:
            return "canonical"
        if "supersedes" in content_lower or "deprecated" in content_lower:
            return "superseded"
        if "draft" in content_lower or "wip" in content_lower or "proposal" in content_lower:
            return "historical"
        return "canonical (by recency; no declared status)"

    def _retrieval_pointers(self, project: Project) -> list[str]:
        lines = ["## Retrieval Pointers", ""]
        pointers: list[str] = []

        def find(category: str, phrase: str) -> None:
            matches = [
                d for d in project.documentation.knowledge_docs if d.category.value == category
            ]
            if matches:
                best = sorted(matches, key=lambda d: d.importance_score or 0, reverse=True)[0]
                pointers.append(f"- {phrase}: `{best.relative_path}`")

        find("readme", "For orientation")
        find("architecture", "For architecture / system design")
        find("roadmap", "For roadmap / priorities")
        find("decision", "For decisions / ADRs")
        find("api", "For API surface")
        find("glossary", "For terminology")

        has_readme_doc = any(
            d.category.value == "readme" for d in project.documentation.knowledge_docs
        )
        if project.documentation.readme_path and not has_readme_doc:
            pointers.append(f"- For orientation: `{project.documentation.readme_path.name}`")

        if not pointers:
            lines.append("_No retrieval pointers available — repository documentation is sparse._")
        else:
            lines.extend(pointers)
        return lines
