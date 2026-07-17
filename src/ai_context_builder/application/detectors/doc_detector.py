"""Documentation detector — finds README, CHANGELOG, architecture docs, knowledge docs."""

from __future__ import annotations

import logging
import re
from pathlib import Path

from ...domain.entities import (
    ConfidenceLevel,
    Documentation,
    DocumentCategory,
    FileInfo,
    KnowledgeDocument,
)
from ...domain.interfaces import IDocumentationDetector

logger = logging.getLogger(__name__)

README_NAMES = frozenset(
    {
        "readme.md",
        "readme.rst",
        "readme.txt",
        "readme",
        "readme.adoc",
        "readme.markdown",
    }
)

CHANGELOG_NAMES = frozenset(
    {
        "changelog.md",
        "changelog.rst",
        "changelog.txt",
        "changes.md",
        "changes.txt",
        "history.md",
        "news.md",
        "release-notes.md",
    }
)

ARCHITECTURE_NAMES = frozenset(
    {
        "architecture.md",
        "architecture.rst",
        "architecture.txt",
        "design.md",
        "design.rst",
        "adr",  # Architecture Decision Records directory
        "docs/architecture",
        "docs/design",
        "rfc",
    }
)

API_DOC_PATTERNS = frozenset(
    {
        "openapi.yaml",
        "openapi.yml",
        "openapi.json",
        "swagger.yaml",
        "swagger.yml",
        "swagger.json",
        "api.md",
        "api-reference.md",
        "api-docs.md",
    }
)

CONTRIBUTING_NAMES = frozenset(
    {
        "contributing.md",
        "contributing.rst",
        "contributing.txt",
        "contribution.md",
        "contributors.md",
    }
)

LICENSE_NAMES = frozenset(
    {
        "license",
        "license.md",
        "license.txt",
        "licence",
        "licence.md",
        "copying",
        "copying.md",
    }
)

# ---------------------------------------------------------------------------
# V2: Knowledge document detection tables
# ---------------------------------------------------------------------------

# Exact filename (lowercased) → category
_EXACT_KNOWLEDGE_FILES: dict[str, DocumentCategory] = {
    # Vision / Mission
    "vision.md": DocumentCategory.VISION,
    "vision.rst": DocumentCategory.VISION,
    "mission.md": DocumentCategory.VISION,
    "values.md": DocumentCategory.GOVERNANCE,
    "principles.md": DocumentCategory.GOVERNANCE,
    # Architecture
    "architecture.md": DocumentCategory.ARCHITECTURE,
    "architecture.rst": DocumentCategory.ARCHITECTURE,
    "design.md": DocumentCategory.ARCHITECTURE,
    "design.rst": DocumentCategory.ARCHITECTURE,
    "system-design.md": DocumentCategory.ARCHITECTURE,
    "technical-architecture.md": DocumentCategory.ARCHITECTURE,
    "tech-architecture.md": DocumentCategory.ARCHITECTURE,
    "technical-design.md": DocumentCategory.ARCHITECTURE,
    # Roadmap / Planning
    "roadmap.md": DocumentCategory.ROADMAP,
    "roadmap.rst": DocumentCategory.ROADMAP,
    "plan.md": DocumentCategory.ROADMAP,
    "plans.md": DocumentCategory.ROADMAP,
    "milestones.md": DocumentCategory.ROADMAP,
    "status.md": DocumentCategory.ROADMAP,
    "todo.md": DocumentCategory.ROADMAP,
    "priorities.md": DocumentCategory.ROADMAP,
    "execution-plan.md": DocumentCategory.ROADMAP,
    "execution_plan.md": DocumentCategory.ROADMAP,
    "implementation-plan.md": DocumentCategory.ROADMAP,
    # Decisions
    "decisions.md": DocumentCategory.DECISION,
    "decision-log.md": DocumentCategory.DECISION,
    "decision_log.md": DocumentCategory.DECISION,
    "adr.md": DocumentCategory.DECISION,
    # Glossary / Terminology
    "glossary.md": DocumentCategory.GLOSSARY,
    "glossary.rst": DocumentCategory.GLOSSARY,
    "terminology.md": DocumentCategory.GLOSSARY,
    "terms.md": DocumentCategory.GLOSSARY,
    "dictionary.md": DocumentCategory.GLOSSARY,
    "ontology.md": DocumentCategory.GLOSSARY,
    # Governance
    "governance.md": DocumentCategory.GOVERNANCE,
    "constitution.md": DocumentCategory.GOVERNANCE,
    "code-of-conduct.md": DocumentCategory.GOVERNANCE,
    # Charter
    "charter.md": DocumentCategory.CHARTER,
    # Playbook / Runbook
    "playbook.md": DocumentCategory.PLAYBOOK,
    "runbook.md": DocumentCategory.PLAYBOOK,
    # Standards / Guidelines
    "standards.md": DocumentCategory.STANDARDS,
    "guidelines.md": DocumentCategory.STANDARDS,
    "style-guide.md": DocumentCategory.STANDARDS,
    "coding-standards.md": DocumentCategory.STANDARDS,
    "best-practices.md": DocumentCategory.STANDARDS,
    # Business
    "business.md": DocumentCategory.BUSINESS,
    "strategy.md": DocumentCategory.BUSINESS,
    "go-to-market.md": DocumentCategory.BUSINESS,
    "gtm.md": DocumentCategory.BUSINESS,
    "investor.md": DocumentCategory.BUSINESS,
    "fundraising.md": DocumentCategory.BUSINESS,
    "pitch.md": DocumentCategory.BUSINESS,
    # Specification / PRD
    "spec.md": DocumentCategory.SPECIFICATION,
    "prd.md": DocumentCategory.SPECIFICATION,
    "product-requirements.md": DocumentCategory.SPECIFICATION,
    "requirements.md": DocumentCategory.SPECIFICATION,
    "functional-spec.md": DocumentCategory.SPECIFICATION,
    "product-definition.md": DocumentCategory.SPECIFICATION,
    # Interview
    "interview.md": DocumentCategory.INTERVIEW,
    "founder-interview.md": DocumentCategory.INTERVIEW,
    "interviews.md": DocumentCategory.INTERVIEW,
    # Risk
    "risks.md": DocumentCategory.RISK,
    "risk-register.md": DocumentCategory.RISK,
    "risk_register.md": DocumentCategory.RISK,
    # Prompt library / AI
    "prompts.md": DocumentCategory.PROMPT_LIBRARY,
    "prompt-library.md": DocumentCategory.PROMPT_LIBRARY,
    "prompt_library.md": DocumentCategory.PROMPT_LIBRARY,
    # API (knowledge-type docs, not specs)
    "api.md": DocumentCategory.API,
    "api-reference.md": DocumentCategory.API,
    # Changelog — treat as knowledge doc too
    "changelog.md": DocumentCategory.CHANGELOG,
    "changelog.rst": DocumentCategory.CHANGELOG,
}

# Path fragment (lowercased, partial match) → category
_PATH_FRAGMENT_CATEGORIES: list[tuple[str, DocumentCategory]] = [
    ("/adr/", DocumentCategory.DECISION),
    ("/adrs/", DocumentCategory.DECISION),
    ("/decisions/", DocumentCategory.DECISION),
    ("/architecture/", DocumentCategory.ARCHITECTURE),
    ("/design/", DocumentCategory.ARCHITECTURE),
    ("/specs/", DocumentCategory.SPECIFICATION),
    ("/specifications/", DocumentCategory.SPECIFICATION),
    ("/playbooks/", DocumentCategory.PLAYBOOK),
    ("/runbooks/", DocumentCategory.PLAYBOOK),
    ("/guidelines/", DocumentCategory.STANDARDS),
    ("/standards/", DocumentCategory.STANDARDS),
    ("/interviews/", DocumentCategory.INTERVIEW),
    ("/risks/", DocumentCategory.RISK),
    ("/prompts/", DocumentCategory.PROMPT_LIBRARY),
    ("/roadmap/", DocumentCategory.ROADMAP),
    ("/roadmaps/", DocumentCategory.ROADMAP),
    ("/vision/", DocumentCategory.VISION),
]

# Partial name keywords → category (checked after exact-name miss)
_NAME_KEYWORD_CATEGORIES: list[tuple[str, DocumentCategory]] = [
    ("vision", DocumentCategory.VISION),
    ("mission", DocumentCategory.VISION),
    ("architecture", DocumentCategory.ARCHITECTURE),
    ("design-doc", DocumentCategory.ARCHITECTURE),
    ("design_doc", DocumentCategory.ARCHITECTURE),
    ("roadmap", DocumentCategory.ROADMAP),
    ("decision", DocumentCategory.DECISION),
    ("adr-", DocumentCategory.DECISION),
    ("adr_", DocumentCategory.DECISION),
    ("glossary", DocumentCategory.GLOSSARY),
    ("playbook", DocumentCategory.PLAYBOOK),
    ("runbook", DocumentCategory.PLAYBOOK),
    ("specification", DocumentCategory.SPECIFICATION),
    ("strategy", DocumentCategory.BUSINESS),
    ("interview", DocumentCategory.INTERVIEW),
    ("risk", DocumentCategory.RISK),
    ("charter", DocumentCategory.CHARTER),
    ("constitution", DocumentCategory.GOVERNANCE),
    ("governance", DocumentCategory.GOVERNANCE),
    ("standards", DocumentCategory.STANDARDS),
    ("guidelines", DocumentCategory.STANDARDS),
    ("prd", DocumentCategory.SPECIFICATION),
    ("founder", DocumentCategory.INTERVIEW),
    ("investor", DocumentCategory.BUSINESS),
    ("pitch", DocumentCategory.BUSINESS),
    ("prompts", DocumentCategory.PROMPT_LIBRARY),
    ("milestone", DocumentCategory.ROADMAP),
    ("execution-plan", DocumentCategory.ROADMAP),
    ("execution_plan", DocumentCategory.ROADMAP),
]

# Base importance score by category (0–100)
_CATEGORY_BASE_SCORES: dict[DocumentCategory, float] = {
    DocumentCategory.VISION: 100.0,
    DocumentCategory.ARCHITECTURE: 95.0,
    DocumentCategory.ROADMAP: 90.0,
    DocumentCategory.DECISION: 88.0,
    DocumentCategory.CHARTER: 85.0,
    DocumentCategory.GOVERNANCE: 80.0,
    DocumentCategory.BUSINESS: 78.0,
    DocumentCategory.SPECIFICATION: 72.0,
    DocumentCategory.PLAYBOOK: 65.0,
    DocumentCategory.STANDARDS: 63.0,
    DocumentCategory.GLOSSARY: 60.0,
    DocumentCategory.INTERVIEW: 70.0,
    DocumentCategory.README: 85.0,
    DocumentCategory.RISK: 62.0,
    DocumentCategory.CHANGELOG: 48.0,
    DocumentCategory.API: 50.0,
    DocumentCategory.PROMPT_LIBRARY: 40.0,
    DocumentCategory.OTHER: 25.0,
}

_KNOWLEDGE_EXTENSIONS = frozenset({".md", ".rst", ".adoc", ".txt", ".markdown"})
_MAX_KNOWLEDGE_WORDS = 30_000  # ignore docs larger than this (probably generated)

# Paths/segments that are never authoritative knowledge sources.
# Template shells and demo/sample/fixture content should not appear as knowledge docs.
_NON_AUTHORITATIVE_PATH_RE = re.compile(
    r"(^|/)(template|templates|sample|fixture|fixtures|generated|raw-ai-output|archive/raw)([-_./]|$)",
    re.IGNORECASE,
)

# Demo/example content is valid but should be heavily deprioritized in the index.
_DEMO_PATH_RE = re.compile(r"(^|/)(demo|example|examples|knowledge/packs)([-_./]|$)", re.IGNORECASE)


class DocumentationDetector(IDocumentationDetector):
    def detect(self, files: list[FileInfo], project_path: Path) -> Documentation:
        doc = Documentation()

        for file in files:
            name_lower = file.path.name.lower()
            rel_lower = str(file.relative_path).lower()

            # README
            if doc.readme_path is None and name_lower in README_NAMES:
                doc.readme_path = file.path
                doc.readme_content = file.content

            # CHANGELOG
            if doc.changelog_path is None and name_lower in CHANGELOG_NAMES:
                doc.changelog_path = file.path
                doc.changelog_content = file.content

            # Contributing
            if doc.contributing_path is None and name_lower in CONTRIBUTING_NAMES:
                doc.contributing_path = file.path

            # License
            if doc.license_path is None and name_lower in LICENSE_NAMES:
                doc.license_path = file.path

            # Architecture docs
            if any(pat in rel_lower for pat in ARCHITECTURE_NAMES):
                if file.path not in doc.architecture_docs:
                    doc.architecture_docs.append(file.path)

            # API docs
            if name_lower in API_DOC_PATTERNS:
                if file.path not in doc.api_docs:
                    doc.api_docs.append(file.path)

            # Other docs — files in a /docs directory that aren't already captured
            if ("docs/" in rel_lower or "/doc/" in rel_lower) and file.path.suffix.lower() in {
                ".md",
                ".rst",
                ".adoc",
                ".txt",
            }:
                if (
                    file.path != doc.readme_path
                    and file.path != doc.changelog_path
                    and file.path not in doc.architecture_docs
                    and file.path not in doc.api_docs
                ):
                    doc.other_docs.append(file.path)

            # V2: Knowledge document detection
            kdoc = self._try_classify_knowledge(file, project_path)
            if kdoc is not None:
                # Avoid duplicates by path
                existing_paths = {kd.path for kd in doc.knowledge_docs}
                if kdoc.path not in existing_paths:
                    doc.knowledge_docs.append(kdoc)

        # Sort by importance score descending
        doc.knowledge_docs.sort(key=lambda kd: -kd.importance_score)
        return doc

    # ------------------------------------------------------------------
    # V2: Knowledge classification helpers
    # ------------------------------------------------------------------

    def _try_classify_knowledge(
        self, file: FileInfo, project_path: Path
    ) -> KnowledgeDocument | None:
        """Return a KnowledgeDocument if the file is a knowledge-type doc, else None."""
        # Only text documents
        if file.extension.lower() not in _KNOWLEDGE_EXTENSIONS:
            return None
        if file.is_binary:
            return None
        # Skip very large likely-generated docs
        if file.content:
            word_count = len(file.content.split())
            if word_count > _MAX_KNOWLEDGE_WORDS:
                return None

        name_lower = file.path.name.lower()
        rel_lower = str(file.relative_path).lower()

        # Never index template shells, fixture files, or generated markdown as knowledge docs.
        if _NON_AUTHORITATIVE_PATH_RE.search(rel_lower):
            return None

        category: DocumentCategory | None = None

        # 1. Exact filename match
        if name_lower in _EXACT_KNOWLEDGE_FILES:
            category = _EXACT_KNOWLEDGE_FILES[name_lower]

        # 2. Path fragment match (handle both leading-slash and root-level paths)
        if category is None:
            normalised = "/" + rel_lower  # ensure leading slash for pattern matching
            for fragment, cat in _PATH_FRAGMENT_CATEGORIES:
                if fragment in normalised:
                    category = cat
                    break

        # 3. Name keyword match (only for .md/.rst)
        if category is None and file.extension.lower() in {".md", ".rst"}:
            for keyword, cat in _NAME_KEYWORD_CATEGORIES:
                if keyword in name_lower:
                    category = cat
                    break

        # 4. README as knowledge doc
        if category is None and name_lower in README_NAMES:
            category = DocumentCategory.README

        # 5. Other docs in /docs/ directory
        if category is None and ("docs/" in rel_lower or "/doc/" in rel_lower):
            if file.extension.lower() in _KNOWLEDGE_EXTENSIONS:
                category = DocumentCategory.OTHER

        if category is None:
            return None

        content = file.content
        word_count = len(content.split()) if content else 0
        title = self._extract_title(content, file.path.stem)
        summary = self._extract_summary(content, max_chars=400)
        importance = self._score_importance(category, file, project_path, word_count)
        confidence = self._assess_confidence(category, content, file)

        return KnowledgeDocument(
            path=file.path,
            relative_path=file.relative_path,
            category=category,
            title=title,
            content=content,
            summary=summary,
            importance_score=importance,
            confidence=confidence,
            size_bytes=file.size_bytes,
            word_count=word_count,
        )

    def _extract_title(self, content: str | None, fallback: str) -> str:
        if not content:
            return fallback.replace("-", " ").replace("_", " ").title()
        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith("# "):
                return stripped[2:].strip()
        return fallback.replace("-", " ").replace("_", " ").title()

    def _extract_summary(self, content: str | None, max_chars: int = 400) -> str:
        """Extract the first substantive paragraph of content."""
        if not content:
            return ""
        paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
        for para in paragraphs:
            clean = para.lstrip("#").strip()
            if len(clean) > 30 and not clean.startswith("```"):
                summary = clean.replace("\n", " ")
                if len(summary) > max_chars:
                    summary = summary[:max_chars].rsplit(" ", 1)[0] + " …"
                return summary
        return ""

    def _score_importance(
        self,
        category: DocumentCategory,
        file: FileInfo,
        project_path: Path,
        word_count: int,
    ) -> float:
        base = _CATEGORY_BASE_SCORES.get(category, 25.0)
        score = base

        # Depth bonus: docs at project root are more authoritative
        try:
            depth = len(file.relative_path.parts) - 1  # 0 = root
        except Exception:
            depth = 1
        if depth == 0:
            score += 8.0
        elif depth == 1:
            score += 4.0

        # Content substance bonus
        if 200 <= word_count <= 10_000:
            score += 5.0
        elif word_count > 10_000:
            score += 2.0  # very large docs are often not the most concise knowledge

        # Known high-signal names at root
        _HIGH_SIGNAL_ROOT = {
            "architecture.md",
            "vision.md",
            "roadmap.md",
            "decisions.md",
            "glossary.md",
            "charter.md",
            "strategy.md",
            "prd.md",
            "readme.md",
        }
        if file.path.name.lower() in _HIGH_SIGNAL_ROOT and depth == 0:
            score += 8.0

        # Deprioritize demo, example, and knowledge-pack content so root docs come first.
        rel_lower = str(file.relative_path).lower()
        if _DEMO_PATH_RE.search(rel_lower):
            score = max(0.0, score - 30.0)

        return min(score, 100.0)

    def _assess_confidence(
        self,
        category: DocumentCategory,
        content: str | None,
        file: FileInfo,
    ) -> ConfidenceLevel:
        if not content or len(content.strip()) < 50:
            return ConfidenceLevel.LOW
        word_count = len(content.split())
        if word_count < 20:
            return ConfidenceLevel.LOW
        # High-confidence categories with substantial content
        high_conf_cats = {
            DocumentCategory.VISION,
            DocumentCategory.ARCHITECTURE,
            DocumentCategory.DECISION,
            DocumentCategory.ROADMAP,
            DocumentCategory.SPECIFICATION,
            DocumentCategory.CHARTER,
        }
        if category in high_conf_cats and word_count >= 100:
            return ConfidenceLevel.HIGH
        if word_count >= 50:
            return ConfidenceLevel.MEDIUM
        return ConfidenceLevel.LOW
