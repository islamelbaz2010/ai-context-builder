"""Wave 3 tests: EXE-019, EXE-020, EXE-023, EXE-024, EXE-025."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

from ai_context_builder.domain.entities import (
    ConfidenceLevel,
    DecisionRecord,
    Documentation,
    DomainConcept,
    FileInfo,
    KnowledgeContext,
    KnowledgeDocument,
    Project,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_kdoc(tmp_path: Path, filename: str, content: str, category: Any) -> KnowledgeDocument:
    p = tmp_path / filename
    p.write_text(content, encoding="utf-8")
    return KnowledgeDocument(
        path=p,
        relative_path=Path(filename),
        category=category,
        title=filename,
        content=content,
    )


def _make_project_with_docs(tmp_path: Path, *kdocs: KnowledgeDocument) -> Project:
    doc = Documentation(knowledge_docs=list(kdocs))
    return Project(name="TestProject", root_path=tmp_path, documentation=doc)


# ---------------------------------------------------------------------------
# EXE-019: Registry auto-discovery and repository identity
# ---------------------------------------------------------------------------


class TestRegistryIdentity:
    def test_derive_repo_short_name_from_https_url(self) -> None:
        from ai_context_builder.application.scanner import _derive_repo_short_name

        name = _derive_repo_short_name("https://github.com/owner/my-repo.git", "fallback")
        assert name == "MY-REPO"

    def test_derive_repo_short_name_from_ssh_url(self) -> None:
        from ai_context_builder.application.scanner import _derive_repo_short_name

        name = _derive_repo_short_name("git@github.com:owner/another-repo.git", "fallback")
        assert name == "ANOTHER-REPO"

    def test_derive_repo_short_name_no_url_uses_project_name(self) -> None:
        from ai_context_builder.application.scanner import _derive_repo_short_name

        name = _derive_repo_short_name(None, "my-project")
        assert name == "MY-PROJECT"

    def test_project_registry_id_set_after_scan(self, tmp_path: Path) -> None:
        from ai_context_builder.application.detectors.doc_detector import DocumentationDetector
        from ai_context_builder.application.detectors.language_detector import LanguageDetector
        from ai_context_builder.application.scanner import ProjectScanner
        from ai_context_builder.config.settings import Settings
        from ai_context_builder.infrastructure.filesystem import FileSystemReader
        from ai_context_builder.infrastructure.git_reader import GitReader

        settings = Settings()
        scanner = ProjectScanner(
            settings=settings,
            fs_reader=FileSystemReader(settings.scan),
            git_reader=GitReader(),
            language_detector=LanguageDetector(),
            doc_detector=DocumentationDetector(),
        )
        project = scanner.scan(tmp_path)
        assert project.registry_id is not None
        assert "REG-REPO-" in project.registry_id

    def test_project_registry_id_with_registry_svc(self, tmp_path: Path) -> None:
        from ai_context_builder.application.detectors.doc_detector import DocumentationDetector
        from ai_context_builder.application.detectors.language_detector import LanguageDetector
        from ai_context_builder.application.scanner import ProjectScanner
        from ai_context_builder.application.services.registry_service import RegistryService
        from ai_context_builder.config.settings import Settings
        from ai_context_builder.domain.identity import IdentityAllocator
        from ai_context_builder.infrastructure.core_store import CoreRecordStore
        from ai_context_builder.infrastructure.filesystem import FileSystemReader
        from ai_context_builder.infrastructure.git_reader import GitReader

        store = CoreRecordStore(tmp_path)
        allocator = IdentityAllocator(today=date(2026, 7, 16))
        registry_svc = RegistryService(store, allocator)
        settings = Settings()

        scanner = ProjectScanner(
            settings=settings,
            fs_reader=FileSystemReader(settings.scan),
            git_reader=GitReader(),
            language_detector=LanguageDetector(),
            doc_detector=DocumentationDetector(),
            registry_svc=registry_svc,
        )
        project = scanner.scan(tmp_path)
        # registry_id should be a proper REG ID allocated by the service
        assert project.registry_id is not None
        assert project.registry_id.startswith("REG-")

    def test_project_entity_has_registry_id_field(self) -> None:
        project = Project(name="test", root_path=Path("/tmp"))
        assert project.registry_id is None

    def test_derive_short_name_special_chars_replaced(self) -> None:
        from ai_context_builder.application.scanner import _derive_repo_short_name

        name = _derive_repo_short_name(None, "my project 2.0")
        assert " " not in name
        assert "." not in name


# ---------------------------------------------------------------------------
# EXE-020: Chunked file reading and pointer generation
# ---------------------------------------------------------------------------


class TestChunkedFileReading:
    def test_small_file_has_no_chunks(self, tmp_path: Path) -> None:
        from ai_context_builder.config.settings import ScanConfig
        from ai_context_builder.infrastructure.filesystem import FileSystemReader

        p = tmp_path / "small.py"
        p.write_text("x = 1\n" * 10, encoding="utf-8")
        reader = FileSystemReader(ScanConfig())
        info = reader.read_file_info(p, tmp_path, max_size_kb=500)
        assert info is not None
        assert info.content is not None
        assert info.chunks == []

    def test_large_file_produces_chunks(self, tmp_path: Path) -> None:
        from ai_context_builder.config.settings import ScanConfig
        from ai_context_builder.infrastructure.filesystem import FileSystemReader

        p = tmp_path / "big.py"
        # 800 lines × 6 bytes = 4800 bytes; needs max_size_kb=4 so 4KB < 4800 < 16KB (4x)
        p.write_text("x = 1\n" * 800, encoding="utf-8")
        reader = FileSystemReader(ScanConfig())
        info = reader.read_file_info(p, tmp_path, max_size_kb=4)
        assert info is not None
        assert len(info.chunks) > 0

    def test_large_file_chunk_pointers_have_ptr_ids(self, tmp_path: Path) -> None:
        from ai_context_builder.config.settings import ScanConfig
        from ai_context_builder.infrastructure.filesystem import FileSystemReader

        p = tmp_path / "big.txt"
        p.write_text("line\n" * 800, encoding="utf-8")
        reader = FileSystemReader(ScanConfig())
        info = reader.read_file_info(p, tmp_path, max_size_kb=1)
        assert info is not None
        for ptr in info.chunk_pointers:
            assert ptr.id.startswith("PTR-")

    def test_large_file_chunk_pointers_have_line_ranges(self, tmp_path: Path) -> None:
        from ai_context_builder.config.settings import ScanConfig
        from ai_context_builder.infrastructure.filesystem import FileSystemReader

        p = tmp_path / "docs.md"
        p.write_text("line\n" * 800, encoding="utf-8")
        reader = FileSystemReader(ScanConfig())
        info = reader.read_file_info(p, tmp_path, max_size_kb=1)
        assert info is not None
        for ptr in info.chunk_pointers:
            assert ptr.line_range is not None
            start, end = ptr.line_range.split("-")
            assert int(start) <= int(end)

    def test_chunk_count_matches_pointer_count(self, tmp_path: Path) -> None:
        from ai_context_builder.config.settings import ScanConfig
        from ai_context_builder.infrastructure.filesystem import FileSystemReader

        p = tmp_path / "big.md"
        p.write_text("# Line\n" * 600, encoding="utf-8")
        reader = FileSystemReader(ScanConfig())
        info = reader.read_file_info(p, tmp_path, max_size_kb=1)
        assert info is not None
        assert len(info.chunks) == len(info.chunk_pointers)

    def test_fileinfo_has_chunk_fields(self) -> None:
        fi = FileInfo(
            path=Path("/tmp/x.py"),
            relative_path=Path("x.py"),
            size_bytes=0,
            extension=".py",
            is_binary=False,
        )
        assert fi.chunks == []
        assert fi.chunk_pointers == []

    def test_very_large_file_is_skipped(self, tmp_path: Path) -> None:
        from ai_context_builder.config.settings import ScanConfig
        from ai_context_builder.infrastructure.filesystem import FileSystemReader

        p = tmp_path / "huge.txt"
        # 5x max — should be skipped entirely
        p.write_text("x\n" * 50_000, encoding="utf-8")
        reader = FileSystemReader(ScanConfig())
        info = reader.read_file_info(p, tmp_path, max_size_kb=1)
        assert info is not None
        # content=None, no chunks because 5x > 4x multiplier
        assert info.content is None
        assert info.chunks == []


# ---------------------------------------------------------------------------
# EXE-023: Hybrid ADR extractor (MADR / Nygard / Lightweight)
# ---------------------------------------------------------------------------


_NYGARD_ADR = """
# ADR-001: Use PostgreSQL

## Status
Accepted

## Context
We need a relational database.

## Decision
We will use PostgreSQL 15.

## Consequences
Pros: ACID, JSON support. Cons: operational overhead.
""".strip()

_MADR_ADR = """
# Use PostgreSQL

* Status: accepted
* Deciders: team leads
* Date: 2026-07-10

## Context and Problem Statement
We need a relational database that supports ACID and JSON.

## Considered Options
- SQLite: simple but not production-grade
- PostgreSQL: full-featured ACID database

## Decision Outcome
* Chosen option: "PostgreSQL", because it meets all requirements.
""".strip()

_LIGHTWEIGHT_ADR = """
# 3. Use Redis for caching

Date: 2026-07-01

## Status
Accepted

## Context
We need a fast cache layer.

## Decision
We will use Redis.

## Consequences
Improved latency.
""".strip()


class TestHybridAdrExtractor:
    def test_detect_nygard_format(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _detect_adr_format

        assert _detect_adr_format(_NYGARD_ADR) == "nygard"

    def test_detect_madr_format(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _detect_adr_format

        assert _detect_adr_format(_MADR_ADR) == "madr"

    def test_detect_lightweight_format(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _detect_adr_format

        assert _detect_adr_format(_LIGHTWEIGHT_ADR) == "lightweight"

    def test_nygard_adr_parsed(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _parse_adr

        rec = _parse_adr(_NYGARD_ADR, "adr/001.md")
        assert rec is not None
        assert "PostgreSQL" in rec.title
        assert rec.status == "accepted"
        assert rec.adr_format == "nygard"

    def test_madr_adr_parsed(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _parse_adr

        rec = _parse_adr(_MADR_ADR, "adr/use-pg.md")
        assert rec is not None
        assert "PostgreSQL" in rec.title or "PostgreSQL" in rec.decision
        assert rec.status == "accepted"
        assert rec.adr_format == "madr"

    def test_madr_date_extracted(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _parse_adr

        rec = _parse_adr(_MADR_ADR, "adr/use-pg.md")
        assert rec is not None
        assert rec.date == "2026-07-10"

    def test_lightweight_adr_title_strips_number(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _parse_adr

        rec = _parse_adr(_LIGHTWEIGHT_ADR, "adr/0003-redis.md")
        assert rec is not None
        assert rec.title == "Use Redis for caching"

    def test_lightweight_adr_date_extracted(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _parse_adr

        rec = _parse_adr(_LIGHTWEIGHT_ADR, "adr/0003-redis.md")
        assert rec is not None
        assert rec.date == "2026-07-01"

    def test_source_span_set(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _parse_adr

        rec = _parse_adr(_NYGARD_ADR, "adr/001.md")
        assert rec is not None
        assert rec.source_span is not None
        start, end = rec.source_span.split("-")
        assert int(start) == 1
        assert int(end) > 1

    def test_decision_record_has_adr_format_field(self) -> None:
        dr = DecisionRecord(title="T", decision="D")
        assert dr.adr_format == "generic"

    def test_decision_record_has_source_span_field(self) -> None:
        dr = DecisionRecord(title="T", decision="D")
        assert dr.source_span is None

    def test_madr_alternatives_parsed(self) -> None:
        from ai_context_builder.application.knowledge.extractor import _parse_adr

        rec = _parse_adr(_MADR_ADR, "adr.md")
        assert rec is not None
        assert len(rec.alternatives) > 0


# ---------------------------------------------------------------------------
# EXE-024: Multi-source mission and vision extraction
# ---------------------------------------------------------------------------


class TestMultiSourceMissionVision:
    def test_mission_sources_populated(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
        from ai_context_builder.domain.entities import DocumentCategory

        kdoc = _make_kdoc(
            tmp_path,
            "vision.md",
            "# Mission\n\nWe build great software.\n",
            DocumentCategory.VISION,
        )
        project = _make_project_with_docs(tmp_path, kdoc)
        KnowledgeExtractor().extract(project)
        assert len(project.knowledge_context.mission_sources) > 0
        assert "vision.md" in project.knowledge_context.mission_sources

    def test_vision_sources_populated(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
        from ai_context_builder.domain.entities import DocumentCategory

        kdoc = _make_kdoc(
            tmp_path,
            "vision.md",
            "# Vision\n\nWe aim to lead the market.\n",
            DocumentCategory.VISION,
        )
        project = _make_project_with_docs(tmp_path, kdoc)
        KnowledgeExtractor().extract(project)
        assert "vision.md" in project.knowledge_context.vision_sources

    def test_pyproject_description_becomes_mission(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
        from ai_context_builder.domain.entities import Documentation

        pyproject = tmp_path / "pyproject.toml"
        pyproject.write_text(
            '[project]\nname = "my-app"\ndescription = "A great tool for building things"\n',
            encoding="utf-8",
        )
        fi = FileInfo(
            path=pyproject,
            relative_path=Path("pyproject.toml"),
            size_bytes=pyproject.stat().st_size,
            extension=".toml",
            is_binary=False,
            content=pyproject.read_text(),
        )
        project = Project(
            name="test",
            root_path=tmp_path,
            documentation=Documentation(knowledge_docs=[]),
            all_files=[fi],
        )
        extractor = KnowledgeExtractor()
        # Call directly: extract() returns early when knowledge_docs=[]; test the method itself
        extractor._extract_from_manifests(project, project.knowledge_context)
        assert project.knowledge_context.mission is not None
        assert "great tool" in project.knowledge_context.mission

    def test_package_json_description_becomes_mission(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor
        from ai_context_builder.domain.entities import Documentation

        pkg = tmp_path / "package.json"
        pkg.write_text(
            json.dumps({"name": "my-app", "description": "An excellent platform for teams"}),
            encoding="utf-8",
        )
        fi = FileInfo(
            path=pkg,
            relative_path=Path("package.json"),
            size_bytes=pkg.stat().st_size,
            extension=".json",
            is_binary=False,
            content=pkg.read_text(),
        )
        project = Project(
            name="test",
            root_path=tmp_path,
            documentation=Documentation(knowledge_docs=[]),
            all_files=[fi],
        )
        extractor = KnowledgeExtractor()
        extractor._extract_from_manifests(project, project.knowledge_context)
        assert project.knowledge_context.mission is not None
        assert "excellent platform" in project.knowledge_context.mission

    def test_knowledge_context_has_source_tracking_fields(self) -> None:
        kc = KnowledgeContext()
        assert hasattr(kc, "mission_sources")
        assert hasattr(kc, "vision_sources")
        assert kc.mission_sources == []
        assert kc.vision_sources == []

    def test_knowledge_gaps_section_present_when_missing(self, tmp_path: Path) -> None:
        from ai_context_builder.application.generators.knowledge_summary_generator import (
            KnowledgeSummaryGenerator,
        )
        from ai_context_builder.domain.entities import Documentation

        project = Project(
            name="Empty",
            root_path=tmp_path,
            documentation=Documentation(knowledge_docs=[]),
        )
        output = KnowledgeSummaryGenerator().generate(project)
        assert "Knowledge Gaps" in output

    def test_knowledge_gaps_section_absent_when_complete(self, tmp_path: Path) -> None:
        from ai_context_builder.application.generators.knowledge_summary_generator import (
            KnowledgeSummaryGenerator,
        )
        from ai_context_builder.domain.entities import Documentation

        kc = KnowledgeContext(
            mission="We build software.",
            vision="We lead the market.",
            business_overview="A tech company.",
            architecture_overview="Microservices.",
            next_priorities=["Ship v2"],
            decisions=[DecisionRecord(title="Use Postgres", decision="Use Postgres.")],
        )
        project = Project(
            name="Full",
            root_path=tmp_path,
            documentation=Documentation(knowledge_docs=[]),
            knowledge_context=kc,
        )
        output = KnowledgeSummaryGenerator().generate(project)
        assert "Knowledge Gaps" not in output

    def test_pyproject_description_extractor_helper(self) -> None:
        from ai_context_builder.application.knowledge.extractor import (
            _extract_pyproject_description,
        )

        toml_content = '[project]\nname = "x"\ndescription = "A tool for things"\n'
        result = _extract_pyproject_description(toml_content)
        assert result == "A tool for things"

    def test_package_json_description_extractor_helper(self) -> None:
        from ai_context_builder.application.knowledge.extractor import (
            _extract_package_json_description,
        )

        content = json.dumps({"description": "An excellent platform"})
        result = _extract_package_json_description(content)
        assert result == "An excellent platform"


# ---------------------------------------------------------------------------
# EXE-025: Typed entity extraction and canonicalization
# ---------------------------------------------------------------------------


class TestEntityCanonicalization:
    def test_domain_concept_has_canonical_id_field(self) -> None:
        c = DomainConcept(name="Trust Domain", kind="concept")
        assert c.canonical_id is None

    def test_domain_concept_has_aliases_field(self) -> None:
        c = DomainConcept(name="Trust Domain", kind="concept")
        assert c.aliases == []

    def test_duplicate_concepts_are_merged(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        kc = KnowledgeContext(
            domain_concepts=[
                DomainConcept(
                    name="Trust Domain",
                    kind="concept",
                    description="Controls data visibility",
                    confidence=ConfidenceLevel.HIGH,
                ),
                DomainConcept(
                    name="trust domain",
                    kind="concept",
                    description="A domain controlling visibility",
                    confidence=ConfidenceLevel.MEDIUM,
                ),
            ]
        )
        extractor = KnowledgeExtractor()
        extractor._canonicalize_concepts(kc)
        # Should be merged to one
        assert len(kc.domain_concepts) == 1

    def test_merged_concept_keeps_highest_confidence(self, tmp_path: Path) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        kc = KnowledgeContext(
            domain_concepts=[
                DomainConcept(
                    name="Record Store",
                    kind="entity",
                    description="Stores records",
                    confidence=ConfidenceLevel.MEDIUM,
                ),
                DomainConcept(
                    name="record store",
                    kind="entity",
                    description="Record persistence",
                    confidence=ConfidenceLevel.HIGH,
                ),
            ]
        )
        extractor = KnowledgeExtractor()
        extractor._canonicalize_concepts(kc)
        assert kc.domain_concepts[0].confidence == ConfidenceLevel.HIGH

    def test_merged_concept_adds_alias(self) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        kc = KnowledgeContext(
            domain_concepts=[
                DomainConcept(
                    name="Record Store",
                    kind="entity",
                    description="Stores records",
                    confidence=ConfidenceLevel.HIGH,
                ),
                DomainConcept(
                    name="record store",
                    kind="entity",
                    description="Persistence layer",
                    confidence=ConfidenceLevel.MEDIUM,
                ),
            ]
        )
        extractor = KnowledgeExtractor()
        extractor._canonicalize_concepts(kc)
        merged = kc.domain_concepts[0]
        assert "record store" in merged.aliases or "Record Store" in merged.aliases

    def test_ambiguous_concept_gets_low_confidence(self) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        kc = KnowledgeContext(
            domain_concepts=[
                DomainConcept(
                    name="X",
                    kind="concept",
                    description="short",  # < 15 chars
                    confidence=ConfidenceLevel.SPECULATIVE,
                ),
            ]
        )
        extractor = KnowledgeExtractor()
        extractor._canonicalize_concepts(kc)
        assert kc.domain_concepts[0].confidence == ConfidenceLevel.LOW

    def test_high_confidence_concept_not_downgraded(self) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        kc = KnowledgeContext(
            domain_concepts=[
                DomainConcept(
                    name="Registry",
                    kind="entity",
                    description="short",
                    confidence=ConfidenceLevel.HIGH,
                ),
            ]
        )
        extractor = KnowledgeExtractor()
        extractor._canonicalize_concepts(kc)
        assert kc.domain_concepts[0].confidence == ConfidenceLevel.HIGH

    def test_domain_model_generator_shows_aliases(self, tmp_path: Path) -> None:
        from ai_context_builder.application.generators.domain_model_generator import (
            DomainModelGenerator,
        )
        from ai_context_builder.domain.entities import Documentation

        kc = KnowledgeContext(
            domain_concepts=[
                DomainConcept(
                    name="Trust Domain",
                    kind="concept",
                    description="Controls data visibility across boundaries",
                    confidence=ConfidenceLevel.HIGH,
                    aliases=["trust-domain", "TDomain"],
                ),
            ]
        )
        project = Project(
            name="Test",
            root_path=tmp_path,
            documentation=Documentation(),
            knowledge_context=kc,
        )
        output = DomainModelGenerator().generate(project)
        assert "trust-domain" in output or "TDomain" in output

    def test_domain_model_generator_shows_canonical_column(self, tmp_path: Path) -> None:
        from ai_context_builder.application.generators.domain_model_generator import (
            DomainModelGenerator,
        )
        from ai_context_builder.domain.entities import Documentation

        kc = KnowledgeContext(
            domain_concepts=[
                DomainConcept(
                    name="Trust Domain",
                    kind="concept",
                    description="Controls data visibility across boundaries",
                    confidence=ConfidenceLevel.HIGH,
                    canonical_id="KB-2026-07-16-001",
                ),
            ]
        )
        project = Project(
            name="Test",
            root_path=tmp_path,
            documentation=Documentation(),
            knowledge_context=kc,
        )
        output = DomainModelGenerator().generate(project)
        assert "KB-2026-07-16-001" in output

    def test_canonicalize_preserves_longer_description(self) -> None:
        from ai_context_builder.application.knowledge.extractor import KnowledgeExtractor

        kc = KnowledgeContext(
            domain_concepts=[
                DomainConcept(
                    name="Widget",
                    kind="entity",
                    description="A short desc",
                    confidence=ConfidenceLevel.MEDIUM,
                ),
                DomainConcept(
                    name="widget",
                    kind="entity",
                    description="A much longer and more detailed description of the widget entity",
                    confidence=ConfidenceLevel.LOW,
                ),
            ]
        )
        KnowledgeExtractor()._canonicalize_concepts(kc)
        assert "longer" in kc.domain_concepts[0].description
