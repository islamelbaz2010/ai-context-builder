"""Tests for V2 knowledge generators."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from ai_context_builder.application.generators.company_index_generator import CompanyIndexGenerator
from ai_context_builder.application.generators.cross_project_map_generator import (
    CrossProjectMapGenerator,
)
from ai_context_builder.application.generators.decision_history_generator import (
    DecisionHistoryGenerator,
)
from ai_context_builder.application.generators.domain_model_generator import DomainModelGenerator
from ai_context_builder.application.generators.evidence_index_generator import (
    EvidenceIndexGenerator,
)
from ai_context_builder.application.generators.knowledge_summary_generator import (
    KnowledgeSummaryGenerator,
)
from ai_context_builder.application.generators.manifest_generator import ManifestGenerator
from ai_context_builder.application.generators.top_knowledge_sources_generator import (
    TopKnowledgeSourcesGenerator,
)
from ai_context_builder.domain.entities import (
    ConfidenceLevel,
    DecisionRecord,
    Dependency,
    DependencySet,
    Documentation,
    DocumentCategory,
    DomainConcept,
    Evidence,
    Framework,
    GitInfo,
    KnowledgeContext,
    KnowledgeDocument,
    Language,
    PackageManager,
    Project,
    RepoType,
    TechStack,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _make_project(tmp_path: Path, name: str = "test-project") -> Project:
    proj = Project(name=name, root_path=tmp_path)
    proj.tech_stack = TechStack(
        primary_language=Language.PYTHON,
        languages=[Language.PYTHON],
        frameworks=[Framework.FASTAPI],
        package_managers=[PackageManager.PIP],
        testing_frameworks=["pytest"],
        ci_cd=["GitHub Actions"],
    )
    proj.git_info = GitInfo(
        is_git_repo=True,
        current_branch="main",
        total_commits=100,
        last_commit_hash="abc1234",
        last_commit_message="feat: add knowledge extraction",
    )
    proj.dependency_sets = [
        DependencySet(
            source_file="requirements.txt",
            package_manager=PackageManager.PIP,
            production=[Dependency("fastapi", ">=0.100"), Dependency("uvicorn", ">=0.22")],
        )
    ]
    proj.file_count = 50
    proj.total_size_bytes = 204800
    return proj


def _make_rich_knowledge_context() -> KnowledgeContext:
    return KnowledgeContext(
        mission="Empower developers to build better software faster.",
        vision="AI-native development for every team.",
        business_overview="We sell developer tools to enterprise engineering teams.",
        architecture_overview="Clean architecture with four layers: domain, infra, app, CLI.",
        current_status="v2.0 released. Working on v3.",
        next_priorities=["Ship knowledge extraction", "Launch marketplace", "Series A"],
        known_risks=["Technical debt in legacy modules", "Competitive pressure from Big Tech"],
        open_questions=["Which cloud region to expand to?", "How to handle multi-tenancy?"],
        decisions=[
            DecisionRecord(
                title="Use PostgreSQL",
                decision="PostgreSQL is our primary database.",
                reason="ACID compliance and JSON support.",
                tradeoffs="Higher operational complexity than SQLite.",
                alternatives=["MySQL", "MongoDB"],
                status="decided",
                confidence=ConfidenceLevel.HIGH,
                source="adr/001-postgres.md",
            ),
            DecisionRecord(
                title="Adopt GraphQL",
                decision="Switch all APIs to GraphQL.",
                status="proposed",
                confidence=ConfidenceLevel.MEDIUM,
                source="adr/002-graphql.md",
            ),
        ],
        domain_concepts=[
            DomainConcept(
                name="Knowledge Document",
                kind="entity",
                description="A structured document containing company knowledge.",
                confidence=ConfidenceLevel.HIGH,
                source="glossary.md",
            ),
            DomainConcept(
                name="API",
                kind="term",
                description="Application Programming Interface",
                confidence=ConfidenceLevel.HIGH,
                source="glossary.md",
            ),
        ],
        evidences=[
            Evidence(
                "Empower developers to build better software.",
                "vision.md",
                ConfidenceLevel.HIGH,
                "mission",
            ),
            Evidence("v2.0 released", "CHANGELOG.md", ConfidenceLevel.MEDIUM, "status"),
        ],
        confidence=ConfidenceLevel.HIGH,
    )


# ---------------------------------------------------------------------------
# TopKnowledgeSourcesGenerator
# ---------------------------------------------------------------------------


class TestTopKnowledgeSourcesGenerator:
    def setup_method(self) -> None:
        self.gen = TopKnowledgeSourcesGenerator()

    def test_generates_non_empty(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        assert len(output) > 50
        assert "Knowledge Sources" in output

    def test_shows_no_docs_message_when_empty(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        assert "No knowledge documents" in output

    def test_shows_ranked_table(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.documentation.knowledge_docs = [
            KnowledgeDocument(
                path=tmp_path / "vision.md",
                relative_path=Path("vision.md"),
                category=DocumentCategory.VISION,
                title="Vision",
                summary="Big vision statement.",
                importance_score=95.0,
                confidence=ConfidenceLevel.HIGH,
                word_count=200,
            ),
            KnowledgeDocument(
                path=tmp_path / "glossary.md",
                relative_path=Path("glossary.md"),
                category=DocumentCategory.GLOSSARY,
                title="Glossary",
                summary="Terms and definitions.",
                importance_score=60.0,
                confidence=ConfidenceLevel.MEDIUM,
                word_count=100,
            ),
        ]
        output = self.gen.generate(proj)
        assert "Ranked Knowledge Index" in output
        assert "vision.md" in output
        assert "glossary.md" in output
        assert "95" in output

    def test_coverage_analysis_shows_gaps(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.documentation.knowledge_docs = [
            KnowledgeDocument(
                path=tmp_path / "vision.md",
                relative_path=Path("vision.md"),
                category=DocumentCategory.VISION,
                title="Vision",
                importance_score=95.0,
                confidence=ConfidenceLevel.HIGH,
                word_count=200,
            ),
        ]
        output = self.gen.generate(proj)
        assert "Coverage Analysis" in output
        assert "Missing" in output

    def test_includes_doc_details_section(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.documentation.knowledge_docs = [
            KnowledgeDocument(
                path=tmp_path / "architecture.md",
                relative_path=Path("architecture.md"),
                category=DocumentCategory.ARCHITECTURE,
                title="Architecture",
                summary="Layered design.",
                importance_score=90.0,
                confidence=ConfidenceLevel.HIGH,
                word_count=500,
                size_bytes=2048,
            ),
        ]
        output = self.gen.generate(proj)
        assert "Document Details" in output
        assert "Architecture" in output


# ---------------------------------------------------------------------------
# KnowledgeSummaryGenerator
# ---------------------------------------------------------------------------


class TestKnowledgeSummaryGenerator:
    def setup_method(self) -> None:
        self.gen = KnowledgeSummaryGenerator()

    def test_generates_all_sections(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Mission & Vision" in output
        assert "Business Context" in output
        assert "Architecture" in output
        assert "Current Status" in output
        assert "Key Decisions" in output
        assert "Known Risks" in output
        assert "Open Questions" in output
        assert "Next Priorities" in output

    def test_shows_mission(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Empower developers" in output

    def test_shows_confidence_badges(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "High" in output

    def test_shows_unknown_when_no_mission(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        assert "Not documented" in output

    def test_shows_priorities(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Ship knowledge extraction" in output

    def test_shows_risks(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Technical debt" in output

    def test_shows_decisions(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "PostgreSQL" in output
        assert "DECIDED" in output

    def test_shows_open_decisions_badge(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "PROPOSED" in output

    def test_falls_back_to_git_for_status(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        # No current_status in knowledge_context, but git info exists
        output = self.gen.generate(proj)
        assert "feat: add knowledge extraction" in output

    def test_references_knowledge_files(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.documentation.knowledge_docs = [
            KnowledgeDocument(
                path=tmp_path / "vision.md",
                relative_path=Path("vision.md"),
                category=DocumentCategory.VISION,
                title="Vision",
                importance_score=95.0,
                confidence=ConfidenceLevel.HIGH,
                word_count=200,
            )
        ]
        output = self.gen.generate(proj)
        assert "TOP_KNOWLEDGE_SOURCES.md" in output


# ---------------------------------------------------------------------------
# DecisionHistoryGenerator
# ---------------------------------------------------------------------------


class TestDecisionHistoryGenerator:
    def setup_method(self) -> None:
        self.gen = DecisionHistoryGenerator()

    def test_generates_non_empty(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        assert "Decision History" in output

    def test_no_decisions_message(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        assert "No decision records" in output

    def test_shows_all_decisions(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "PostgreSQL" in output
        assert "GraphQL" in output

    def test_shows_decided_section(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Decided" in output or "decided" in output.lower()

    def test_shows_proposed_section(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Proposed" in output or "proposed" in output.lower()

    def test_shows_decision_details(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "ACID compliance" in output  # reason
        assert "MySQL" in output  # alternative

    def test_quick_reference_table(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Quick Reference" in output

    def test_shows_tradeoffs(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "operational complexity" in output.lower()


# ---------------------------------------------------------------------------
# DomainModelGenerator
# ---------------------------------------------------------------------------


class TestDomainModelGenerator:
    def setup_method(self) -> None:
        self.gen = DomainModelGenerator()

    def test_no_concepts_shows_message(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        assert "No domain concepts" in output

    def test_shows_glossary_terms(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "API" in output
        assert "Glossary Terms" in output

    def test_shows_entities(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Knowledge Document" in output
        assert "Entities" in output

    def test_shows_concept_count(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Total concepts:" in output
        assert "2" in output

    def test_confidence_badges_present(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "High" in output

    def test_shows_architecture_context(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        kc = _make_rich_knowledge_context()
        proj.knowledge_context = kc
        output = self.gen.generate(proj)
        assert "Architecture Context" in output
        assert "Clean architecture" in output


# ---------------------------------------------------------------------------
# EvidenceIndexGenerator
# ---------------------------------------------------------------------------


class TestEvidenceIndexGenerator:
    def setup_method(self) -> None:
        self.gen = EvidenceIndexGenerator()

    def test_no_evidence_message(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        assert "No evidence collected" in output

    def test_shows_evidence_entries(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Evidence Index" in output
        assert "vision.md" in output

    def test_shows_confidence_summary(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "High" in output

    def test_shows_total_entry_count(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Total evidence entries:" in output
        assert "2" in output

    def test_groups_by_category(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Mission" in output
        assert "Status" in output

    def test_shows_source_files_section(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate(proj)
        assert "Source Files" in output
        assert "CHANGELOG.md" in output


# ---------------------------------------------------------------------------
# CrossProjectMapGenerator
# ---------------------------------------------------------------------------


class TestCrossProjectMapGenerator:
    def setup_method(self) -> None:
        self.gen = CrossProjectMapGenerator()
        self.now = datetime.now(tz=UTC)

    def test_empty_projects(self) -> None:
        output = self.gen.generate([], "/root", self.now)
        assert "No projects found" in output

    def test_generates_technology_matrix(self, tmp_path: Path) -> None:
        proj_a = _make_project(tmp_path / "a", "project-a")
        proj_b = _make_project(tmp_path / "b", "project-b")
        proj_b.tech_stack.primary_language = Language.TYPESCRIPT
        proj_b.tech_stack.languages = [Language.TYPESCRIPT]
        output = self.gen.generate([proj_a, proj_b], "/root", self.now)
        assert "Technology Matrix" in output

    def test_detects_shared_technologies(self, tmp_path: Path) -> None:
        proj_a = _make_project(tmp_path / "a", "project-a")
        proj_b = _make_project(tmp_path / "b", "project-b")
        # Both use Python
        proj_b.tech_stack.primary_language = Language.PYTHON
        proj_b.tech_stack.languages = [Language.PYTHON]
        output = self.gen.generate([proj_a, proj_b], "/root", self.now)
        assert "Shared Technologies" in output
        assert "Python" in output

    def test_detects_shared_dependencies(self, tmp_path: Path) -> None:
        proj_a = _make_project(tmp_path / "a", "project-a")
        proj_b = _make_project(tmp_path / "b", "project-b")
        proj_b.dependency_sets = [
            DependencySet(
                source_file="requirements.txt",
                package_manager=PackageManager.PIP,
                production=[Dependency("fastapi", ">=0.100"), Dependency("requests", ">=2.0")],
            )
        ]
        output = self.gen.generate([proj_a, proj_b], "/root", self.now)
        assert "Shared Dependencies" in output
        assert "fastapi" in output

    def test_knowledge_coverage_matrix(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path, "project-a")
        output = self.gen.generate([proj], "/root", self.now)
        assert "Knowledge Coverage" in output

    def test_architecture_patterns_detected(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path, "project-a")
        output = self.gen.generate([proj], "/root", self.now)
        assert "Architecture Patterns" in output

    def test_detects_undocumented_projects(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path, "bare-project")
        proj.documentation = Documentation()  # no docs
        output = self.gen.generate([proj], "/root", self.now)
        assert "Potential Inconsistencies" in output

    def test_shared_terminology_section(self, tmp_path: Path) -> None:
        proj_a = _make_project(tmp_path / "a", "project-a")
        proj_b = _make_project(tmp_path / "b", "project-b")
        kc = _make_rich_knowledge_context()
        proj_a.knowledge_context = kc
        proj_b.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate([proj_a, proj_b], "/root", self.now)
        assert "Shared Terminology" in output


# ---------------------------------------------------------------------------
# V2 Company Index
# ---------------------------------------------------------------------------


class TestCompanyIndexGeneratorV2:
    def setup_method(self) -> None:
        self.gen = CompanyIndexGenerator()
        self.now = datetime.now(tz=UTC)

    def test_portfolio_overview_section(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate([proj], "/root", self.now)
        assert "Portfolio Overview" in output

    def test_business_areas_section(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate([proj], "/root", self.now)
        assert "Business Areas" in output

    def test_knowledge_coverage_matrix(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate([proj], "/root", self.now)
        assert "Knowledge Coverage" in output

    def test_maturity_scores(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate([proj], "/root", self.now)
        assert "Repository Maturity" in output
        assert "/10" in output

    def test_missing_knowledge_section(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate([proj], "/root", self.now)
        assert "Missing Knowledge" in output

    def test_confidence_badge_in_project_section(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.knowledge_context = _make_rich_knowledge_context()
        output = self.gen.generate([proj], "/root", self.now)
        assert "Knowledge confidence" in output

    def test_quick_reference_still_present(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate([proj], "/root", self.now)
        assert "Quick Reference" in output

    def test_v1_fields_still_present(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate([proj], "/root", self.now)
        # V1: language, files, dependencies still shown
        assert "Python" in output
        assert "Files:" in output


# ---------------------------------------------------------------------------
# Manifest V2 fields
# ---------------------------------------------------------------------------


class TestManifestGeneratorV2:
    def setup_method(self) -> None:
        self.gen = ManifestGenerator()

    def test_includes_package_spec_and_schema_version(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        data = json.loads(output)
        assert data["package_spec"] == "1.0"
        assert data["schema_version"] == "1.0"

    def test_includes_repo_type_and_evidence(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        proj.repo_type = RepoType.PRODUCT_SERVICE
        proj.repo_type_evidence = "Source files present"
        output = self.gen.generate(proj)
        data = json.loads(output)
        assert data["repo_type"] == "product_service"
        assert data["repo_type_evidence"] == "Source files present"

    def test_includes_input_checksum(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        data = json.loads(output)
        assert isinstance(data["input_checksum"], str)
        assert len(data["input_checksum"]) == 32

    def test_dependencies_are_full_pin_list(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        output = self.gen.generate(proj)
        data = json.loads(output)
        assert len(data["dependencies"]) == 1
        dep = data["dependencies"][0]
        assert dep["source_file"] == "requirements.txt"
        assert any(d["name"] == "fastapi" for d in dep["production"])

    def test_per_file_tokens_recorded(self, tmp_path: Path) -> None:
        proj = _make_project(tmp_path)
        package = {
            "PROJECT_BRIEF.md": "brief content",
            "SOURCE_INDEX.md": "source content",
        }
        output = self.gen.generate(proj, package)
        data = json.loads(output)
        tokens = {entry["path"]: entry["tokens"] for entry in data["per_file_tokens"]}
        assert "PROJECT_BRIEF.md" in tokens
        assert "SOURCE_INDEX.md" in tokens
        assert tokens["PROJECT_BRIEF.md"] > 0
