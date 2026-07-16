"""Tests for V2 knowledge extraction — doc_detector, KnowledgeExtractor, utilities."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from ai_context_builder.application.detectors.doc_detector import DocumentationDetector
from ai_context_builder.application.knowledge.extractor import (
    KnowledgeExtractor,
    _extract_bullets,
    _first_paragraph,
    _parse_adr,
    _parse_sections,
    summarize_content,
)
from ai_context_builder.domain.entities import (
    ConfidenceLevel,
    DocumentCategory,
    FileInfo,
    Framework,
    KnowledgeDocument,
    Language,
    PackageManager,
    Project,
    TechStack,
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_file(
    tmp_path: Path,
    name: str,
    content: str = "",
    is_binary: bool = False,
) -> FileInfo:
    p = tmp_path / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    return FileInfo(
        path=p,
        relative_path=Path(name),
        size_bytes=len(content.encode()),
        extension=p.suffix.lower(),
        is_binary=is_binary,
        content=content if not is_binary else None,
        line_count=content.count("\n") + 1,
    )


def make_project(tmp_path: Path, name: str = "test") -> Project:
    return Project(name=name, root_path=tmp_path)


# ---------------------------------------------------------------------------
# DocumentationDetector — knowledge doc classification
# ---------------------------------------------------------------------------


class TestDocumentationDetectorV2:
    def setup_method(self) -> None:
        self.detector = DocumentationDetector()

    def test_detects_vision_md(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "vision.md", "# Our Vision\n\nWe will change the world.\n")
        doc = self.detector.detect([f], tmp_path)
        assert len(doc.knowledge_docs) >= 1
        cats = [kd.category for kd in doc.knowledge_docs]
        assert DocumentCategory.VISION in cats

    def test_detects_roadmap_md(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "roadmap.md", "# Roadmap\n\n## Q1\n- Launch MVP\n")
        doc = self.detector.detect([f], tmp_path)
        cats = [kd.category for kd in doc.knowledge_docs]
        assert DocumentCategory.ROADMAP in cats

    def test_detects_glossary(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "glossary.md",
            "# Glossary\n\n**API**: Application Programming Interface\n",
        )
        doc = self.detector.detect([f], tmp_path)
        cats = [kd.category for kd in doc.knowledge_docs]
        assert DocumentCategory.GLOSSARY in cats

    def test_detects_adr_in_subdirectory(self, tmp_path: Path) -> None:
        adr_dir = tmp_path / "adr"
        adr_dir.mkdir()
        adr_file = adr_dir / "001-use-postgres.md"
        adr_file.write_text(
            "# Use PostgreSQL\n\n## Status\nAccepted\n\n## Decision\nUse PostgreSQL as primary DB.\n"
        )
        f = FileInfo(
            path=adr_file,
            relative_path=Path("adr/001-use-postgres.md"),
            size_bytes=adr_file.stat().st_size,
            extension=".md",
            is_binary=False,
            content=adr_file.read_text(),
            line_count=6,
        )
        doc = self.detector.detect([f], tmp_path)
        cats = [kd.category for kd in doc.knowledge_docs]
        assert DocumentCategory.DECISION in cats

    def test_docs_sorted_by_importance_desc(self, tmp_path: Path) -> None:
        files = [
            make_file(tmp_path, "vision.md", "# Vision\n\nBig vision here for the company.\n" * 5),
            make_file(tmp_path, "glossary.md", "# Glossary\n\n**term**: definition here.\n" * 3),
        ]
        doc = self.detector.detect(files, tmp_path)
        assert len(doc.knowledge_docs) >= 2
        scores = [kd.importance_score for kd in doc.knowledge_docs]
        assert scores == sorted(scores, reverse=True)

    def test_extracts_title_from_heading(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "architecture.md", "# System Architecture\n\nDetails here.\n")
        doc = self.detector.detect([f], tmp_path)
        arch_docs = [kd for kd in doc.knowledge_docs if kd.category == DocumentCategory.ARCHITECTURE]
        assert len(arch_docs) >= 1
        assert "System Architecture" in arch_docs[0].title

    def test_extracts_summary(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "roadmap.md",
            "# Roadmap\n\nOur roadmap for 2025 includes three major phases.\n\n## Phase 1\n- Item A\n",
        )
        doc = self.detector.detect([f], tmp_path)
        rdmap_docs = [kd for kd in doc.knowledge_docs if kd.category == DocumentCategory.ROADMAP]
        assert len(rdmap_docs) >= 1
        assert rdmap_docs[0].summary  # should have a non-empty summary

    def test_computes_word_count(self, tmp_path: Path) -> None:
        content = "# Vision\n\n" + "word " * 100
        f = make_file(tmp_path, "vision.md", content)
        doc = self.detector.detect([f], tmp_path)
        vision_docs = [kd for kd in doc.knowledge_docs if kd.category == DocumentCategory.VISION]
        assert vision_docs[0].word_count >= 100

    def test_ignores_binary_files(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "vision.md", "", is_binary=True)
        doc = self.detector.detect([f], tmp_path)
        assert len(doc.knowledge_docs) == 0

    def test_confidence_high_for_substantial_vision_doc(self, tmp_path: Path) -> None:
        content = "# Vision\n\n" + "This is our long vision statement. " * 20
        f = make_file(tmp_path, "vision.md", content)
        doc = self.detector.detect([f], tmp_path)
        vision_docs = [kd for kd in doc.knowledge_docs if kd.category == DocumentCategory.VISION]
        assert vision_docs[0].confidence == ConfidenceLevel.HIGH

    def test_detects_readme_as_knowledge_doc(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "README.md", "# My Project\n\nA great project.\n")
        doc = self.detector.detect([f], tmp_path)
        readme_docs = [kd for kd in doc.knowledge_docs if kd.category == DocumentCategory.README]
        assert len(readme_docs) >= 1

    def test_does_not_duplicate_paths(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "architecture.md", "# Architecture\n\nSystem design.\n")
        doc = self.detector.detect([f, f], tmp_path)  # same file twice
        paths = [kd.path for kd in doc.knowledge_docs]
        assert len(paths) == len(set(paths))

    def test_detects_interview_doc(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "founder-interview.md",
            "# Founder Interview\n\n## Vision\nWe want to make AI accessible.\n",
        )
        doc = self.detector.detect([f], tmp_path)
        cats = [kd.category for kd in doc.knowledge_docs]
        assert DocumentCategory.INTERVIEW in cats

    def test_detects_risk_register(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "risk-register.md",
            "# Risks\n\n- Technical debt\n- Funding risk\n",
        )
        doc = self.detector.detect([f], tmp_path)
        cats = [kd.category for kd in doc.knowledge_docs]
        assert DocumentCategory.RISK in cats

    def test_detects_spec_doc(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "prd.md",
            "# Product Requirements\n\n## Overview\nThis is the PRD.\n",
        )
        doc = self.detector.detect([f], tmp_path)
        cats = [kd.category for kd in doc.knowledge_docs]
        assert DocumentCategory.SPECIFICATION in cats

    def test_v1_behaviour_unchanged_readme_path(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "README.md", "# Project\n\nHello world.\n")
        doc = self.detector.detect([f], tmp_path)
        # V1 field still populated
        assert doc.readme_path is not None
        assert doc.readme_content is not None

    def test_v1_behaviour_unchanged_changelog(self, tmp_path: Path) -> None:
        f = make_file(tmp_path, "CHANGELOG.md", "# Changelog\n\n## 1.0.0\n")
        doc = self.detector.detect([f], tmp_path)
        assert doc.changelog_path is not None


# ---------------------------------------------------------------------------
# KnowledgeExtractor
# ---------------------------------------------------------------------------


class TestKnowledgeExtractor:
    def setup_method(self) -> None:
        self.extractor = KnowledgeExtractor()
        self.detector = DocumentationDetector()

    def _scan(self, tmp_path: Path, files: list[FileInfo]) -> Project:
        proj = make_project(tmp_path)
        proj.documentation = self.detector.detect(files, tmp_path)
        self.extractor.extract(proj)
        return proj

    def test_extracts_mission_from_vision_md(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "vision.md",
            "# Vision\n\n## Mission\nWe empower developers.\n\n## Vision\nAI for everyone.\n",
        )
        proj = self._scan(tmp_path, [f])
        assert "empower" in proj.knowledge_context.mission.lower()

    def test_extracts_vision_from_vision_md(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "vision.md",
            "# Vision\n\n## Vision\nAI accessible to all humans.\n",
        )
        proj = self._scan(tmp_path, [f])
        assert proj.knowledge_context.vision

    def test_extracts_architecture_overview(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "architecture.md",
            "# Architecture\n\n## Architecture\nClean layered design with four layers.\n",
        )
        proj = self._scan(tmp_path, [f])
        assert proj.knowledge_context.architecture_overview
        assert "layered" in proj.knowledge_context.architecture_overview.lower()

    def test_extracts_next_priorities_from_roadmap(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "roadmap.md",
            "# Roadmap\n\n## Next Priorities\n- Ship v2\n- Launch marketing\n- Raise Series A\n",
        )
        proj = self._scan(tmp_path, [f])
        assert len(proj.knowledge_context.next_priorities) >= 1
        all_text = " ".join(proj.knowledge_context.next_priorities)
        assert "Ship v2" in all_text or "ship" in all_text.lower()

    def test_extracts_decisions_from_adr(self, tmp_path: Path) -> None:
        adr_dir = tmp_path / "adr"
        adr_dir.mkdir()
        adr_file = adr_dir / "001-postgres.md"
        content = (
            "# Use PostgreSQL\n\n"
            "## Status\nAccepted\n\n"
            "## Context\nWe need a relational DB.\n\n"
            "## Decision\nUse PostgreSQL as primary database.\n\n"
            "## Consequences\nTeam must learn SQL.\n"
        )
        adr_file.write_text(content)
        f = FileInfo(
            path=adr_file,
            relative_path=Path("adr/001-postgres.md"),
            size_bytes=len(content),
            extension=".md",
            is_binary=False,
            content=content,
            line_count=content.count("\n") + 1,
        )
        proj = self._scan(tmp_path, [f])
        assert len(proj.knowledge_context.decisions) >= 1
        dec = proj.knowledge_context.decisions[0]
        assert "PostgreSQL" in dec.title or "postgres" in dec.decision.lower()

    def test_extracts_glossary_terms(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "glossary.md",
            "# Glossary\n\n**API**: Application Programming Interface\n\n**SDK**: Software Development Kit\n",
        )
        proj = self._scan(tmp_path, [f])
        assert len(proj.knowledge_context.domain_concepts) >= 1
        names = [c.name.lower() for c in proj.knowledge_context.domain_concepts]
        assert "api" in names or "sdk" in names

    def test_extracts_risks(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "risks.md",
            "# Risks\n\n- Technical debt accumulation\n- Vendor lock-in\n- Security vulnerabilities\n",
        )
        proj = self._scan(tmp_path, [f])
        assert len(proj.knowledge_context.known_risks) >= 1

    def test_extracts_business_from_business_md(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "business.md",
            "# Business\n\n## Business Overview\nWe sell SaaS to SMBs.\n",
        )
        proj = self._scan(tmp_path, [f])
        assert proj.knowledge_context.business_overview

    def test_fallback_from_readme(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "README.md",
            "# My App\n\nThis is a productivity tool for remote teams.\n",
        )
        proj = self._scan(tmp_path, [f])
        # Should have populated business_overview from README
        kc = proj.knowledge_context
        assert kc.business_overview or kc.mission

    def test_overall_confidence_high_when_many_sources(self, tmp_path: Path) -> None:
        files = [
            make_file(tmp_path, "vision.md", "# Vision\n\n## Mission\nEmpower developers.\n" * 5),
            make_file(tmp_path, "architecture.md", "# Architecture\n\nLayered system.\n" * 5),
            make_file(tmp_path, "roadmap.md", "# Roadmap\n\n## Next\n- Ship v2\n" * 3),
        ]
        proj = self._scan(tmp_path, files)
        assert proj.knowledge_context.confidence in (ConfidenceLevel.HIGH, ConfidenceLevel.MEDIUM)

    def test_evidence_collected(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "vision.md",
            "# Vision\n\n## Mission\nEmpower the world.\n\n## Vision\nAI for all.\n",
        )
        proj = self._scan(tmp_path, [f])
        assert len(proj.knowledge_context.evidences) >= 1

    def test_extracts_from_founder_interview(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "interview.md",
            "# Founder Interview\n\n## Vision\nWe want to change healthcare.\n\n"
            "## Priorities\n- Launch beta\n- Get 100 users\n",
        )
        proj = self._scan(tmp_path, [f])
        kc = proj.knowledge_context
        assert kc.vision or kc.next_priorities

    def test_extracts_open_questions(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "roadmap.md",
            "# Roadmap\n\n## Unknowns\n- How to scale beyond 1M users?\n- Which cloud provider?\n",
        )
        proj = self._scan(tmp_path, [f])
        assert len(proj.knowledge_context.open_questions) >= 1

    def test_no_docs_gives_unknown_confidence(self, tmp_path: Path) -> None:
        proj = make_project(tmp_path)
        self.extractor.extract(proj)
        assert proj.knowledge_context.confidence == ConfidenceLevel.SPECULATIVE

    def test_adr_status_proposed(self, tmp_path: Path) -> None:
        adr_dir = tmp_path / "adr"
        adr_dir.mkdir()
        adr_file = adr_dir / "002-graphql.md"
        content = (
            "# Adopt GraphQL\n\n## Status\nProposed\n\n## Decision\nSwitch API to GraphQL.\n"
        )
        adr_file.write_text(content)
        f = FileInfo(
            path=adr_file,
            relative_path=Path("adr/002-graphql.md"),
            size_bytes=len(content),
            extension=".md",
            is_binary=False,
            content=content,
            line_count=content.count("\n") + 1,
        )
        proj = self._scan(tmp_path, [f])
        assert any(d.status == "proposed" for d in proj.knowledge_context.decisions)

    def test_decisions_no_duplicates(self, tmp_path: Path) -> None:
        f = make_file(
            tmp_path,
            "decisions.md",
            "# Decisions\n\n## Decision\n- Use microservices\n- Use PostgreSQL\n",
        )
        proj = self._scan(tmp_path, [f])
        titles = [d.title for d in proj.knowledge_context.decisions]
        assert len(titles) == len(set(titles))


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------


class TestParseSection:
    def test_single_section(self) -> None:
        content = "# Heading\n\nBody text here."
        sections = _parse_sections(content)
        assert "Heading" in sections
        assert "Body text here." in sections["Heading"]

    def test_multiple_sections(self) -> None:
        content = "# H1\n\nContent1\n\n## H2\n\nContent2"
        sections = _parse_sections(content)
        assert "H1" in sections
        assert "H2" in sections

    def test_empty_content(self) -> None:
        assert _parse_sections("") == {}


class TestExtractBullets:
    def test_dash_bullets(self) -> None:
        text = "- item one\n- item two\n- item three"
        bullets = _extract_bullets(text)
        assert len(bullets) == 3
        assert "item one" in bullets

    def test_numbered_list(self) -> None:
        text = "1. First item here\n2. Second item here\n3. Third item here"
        bullets = _extract_bullets(text)
        assert len(bullets) == 3

    def test_max_items(self) -> None:
        text = "\n".join(f"- item {i}" for i in range(20))
        bullets = _extract_bullets(text, max_items=5)
        assert len(bullets) == 5


class TestFirstParagraph:
    def test_skips_headings(self) -> None:
        content = "# Heading\n\nReal paragraph here with enough text."
        result = _first_paragraph(content)
        assert "Real paragraph" in result
        assert "#" not in result

    def test_returns_empty_for_empty_content(self) -> None:
        assert _first_paragraph("") == ""


class TestParseAdr:
    def test_full_adr(self) -> None:
        content = (
            "# Use Redis for Caching\n\n"
            "## Status\nAccepted\n\n"
            "## Context\nWe need fast caching.\n\n"
            "## Decision\nUse Redis as the caching layer.\n\n"
            "## Consequences\nTeam needs Redis knowledge.\n\n"
            "## Alternatives\n- Memcached\n- In-memory dict\n"
        )
        result = _parse_adr(content, "adr/001-redis.md")
        assert result is not None
        assert "Redis" in result.title
        assert result.decision
        assert result.reason
        assert result.status == "accepted"
        assert len(result.alternatives) >= 1

    def test_minimal_adr(self) -> None:
        content = "# Decision Title\n\n## Decision\nWe decided to do X.\n"
        result = _parse_adr(content, "adr/001.md")
        assert result is not None
        assert result.title == "Decision Title"

    def test_returns_none_for_empty(self) -> None:
        result = _parse_adr("", "empty.md")
        assert result is None

    def test_detects_rejected_status(self) -> None:
        content = "# Rejected Decision\n\n## Status\nRejected\n\n## Decision\nWe tried X.\n"
        result = _parse_adr(content, "adr/rejected.md")
        assert result is not None
        assert result.status == "rejected"


class TestSummarizeContent:
    def test_short_content_unchanged(self) -> None:
        content = "# Title\n\nShort content."
        assert summarize_content(content, max_chars=1000) == content

    def test_long_content_truncated(self) -> None:
        content = "# Title\n\n" + "word " * 2000
        result = summarize_content(content, max_chars=500)
        assert len(result) < len(content)
        assert "Title" in result

    def test_headings_preserved(self) -> None:
        sections = "\n\n".join(
            f"## Section {i}\n\nContent for section {i}." for i in range(10)
        )
        result = summarize_content(sections, max_chars=500)
        assert "Section" in result
