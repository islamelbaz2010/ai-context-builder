"""Core domain entities — no external library dependencies."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .references import Pointer


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------


class Language(str, Enum):
    PYTHON = "Python"
    JAVASCRIPT = "JavaScript"
    TYPESCRIPT = "TypeScript"
    JAVA = "Java"
    GO = "Go"
    RUST = "Rust"
    RUBY = "Ruby"
    PHP = "PHP"
    C = "C"
    CPP = "C++"
    CSHARP = "C#"
    SWIFT = "Swift"
    KOTLIN = "Kotlin"
    DART = "Dart"
    HTML = "HTML"
    CSS = "CSS"
    SHELL = "Shell"
    SCALA = "Scala"
    ELIXIR = "Elixir"
    HASKELL = "Haskell"
    R = "R"
    UNKNOWN = "Unknown"


class Framework(str, Enum):
    # JavaScript / TypeScript
    REACT = "React"
    NEXT_JS = "Next.js"
    VUE = "Vue"
    NUXT = "Nuxt"
    ANGULAR = "Angular"
    SVELTE = "Svelte"
    SVELTEKIT = "SvelteKit"
    EXPRESS = "Express"
    NEST_JS = "NestJS"
    FASTIFY = "Fastify"
    HONO = "Hono"
    ASTRO = "Astro"
    REMIX = "Remix"
    VITE = "Vite"
    # Python
    DJANGO = "Django"
    FLASK = "Flask"
    FASTAPI = "FastAPI"
    STARLETTE = "Starlette"
    TORNADO = "Tornado"
    # Java / Kotlin
    SPRING = "Spring"
    QUARKUS = "Quarkus"
    MICRONAUT = "Micronaut"
    # Ruby
    RAILS = "Rails"
    SINATRA = "Sinatra"
    # PHP
    LARAVEL = "Laravel"
    SYMFONY = "Symfony"
    # Go
    GIN = "Gin"
    ECHO = "Echo"
    FIBER = "Fiber"
    CHI = "Chi"
    # Rust
    ACTIX = "Actix"
    AXUM = "Axum"
    WARP = "Warp"
    # Mobile
    REACT_NATIVE = "React Native"
    FLUTTER = "Flutter"
    EXPO = "Expo"


class PackageManager(str, Enum):
    NPM = "npm"
    YARN = "Yarn"
    PNPM = "pnpm"
    BUN = "Bun"
    PIP = "pip"
    POETRY = "Poetry"
    PIPENV = "Pipenv"
    CONDA = "Conda"
    UV = "uv"
    CARGO = "Cargo"
    GO_MOD = "Go Modules"
    MAVEN = "Maven"
    GRADLE = "Gradle"
    COMPOSER = "Composer"
    BUNDLER = "Bundler"
    PUB = "pub"
    NUGET = "NuGet"
    SWIFT_PM = "Swift Package Manager"


class ConfidenceLevel(str, Enum):
    """How certain we are about a generated statement or extracted fact."""

    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    SPECULATIVE = "Speculative"

    @classmethod
    def _missing_(cls, value: object) -> ConfidenceLevel | None:
        if value == "Unknown":
            return cls.SPECULATIVE
        return None


class RepoType(str, Enum):
    """AI Package repo-type profile per 08_FINAL_AI_PACKAGE_SPECIFICATION §9."""

    PRODUCT_SERVICE = "product_service"
    LIBRARY = "library"
    DOC_CORPUS = "doc_corpus"
    DATA_CONTENT = "data_content"
    UNKNOWN = "unknown"


class DocumentCategory(str, Enum):
    """Knowledge document category — drives importance scoring and extraction."""

    README = "readme"
    ARCHITECTURE = "architecture"
    VISION = "vision"
    ROADMAP = "roadmap"
    DECISION = "decision"
    GLOSSARY = "glossary"
    GOVERNANCE = "governance"
    CHARTER = "charter"
    PLAYBOOK = "playbook"
    STANDARDS = "standards"
    SPECIFICATION = "specification"
    BUSINESS = "business"
    INTERVIEW = "interview"
    CHANGELOG = "changelog"
    API = "api"
    PROMPT_LIBRARY = "prompt_library"
    RISK = "risk"
    OTHER = "other"


# ---------------------------------------------------------------------------
# Value objects
# ---------------------------------------------------------------------------


@dataclass
class GitInfo:
    is_git_repo: bool
    current_branch: str | None = None
    remote_url: str | None = None
    last_commit_hash: str | None = None
    last_commit_message: str | None = None
    last_commit_date: datetime | None = None
    total_commits: int = 0
    contributors: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    is_dirty: bool = False


@dataclass
class FileInfo:
    path: Path
    relative_path: Path
    size_bytes: int
    extension: str
    is_binary: bool
    content: str | None = None
    line_count: int = 0
    # EXE-020: chunked reading for files that exceed max_size_kb
    chunks: list[str] = field(default_factory=list)
    chunk_pointers: list[Pointer] = field(default_factory=list)

    @property
    def size_kb(self) -> float:
        return self.size_bytes / 1024

    @property
    def name(self) -> str:
        return self.path.name


@dataclass
class TechStack:
    languages: list[Language] = field(default_factory=list)
    primary_language: Language | None = None
    frameworks: list[Framework] = field(default_factory=list)
    package_managers: list[PackageManager] = field(default_factory=list)
    runtimes: list[str] = field(default_factory=list)
    databases: list[str] = field(default_factory=list)
    cloud_providers: list[str] = field(default_factory=list)
    testing_frameworks: list[str] = field(default_factory=list)
    ci_cd: list[str] = field(default_factory=list)
    containerization: list[str] = field(default_factory=list)
    language_file_counts: dict[str, int] = field(default_factory=dict)


@dataclass
class Dependency:
    name: str
    version: str
    is_dev: bool = False


@dataclass
class DependencySet:
    source_file: str
    package_manager: PackageManager | None = None
    production: list[Dependency] = field(default_factory=list)
    development: list[Dependency] = field(default_factory=list)

    @property
    def all_deps(self) -> list[Dependency]:
        return self.production + self.development

    @property
    def total_count(self) -> int:
        return len(self.production) + len(self.development)


# ---------------------------------------------------------------------------
# V2 Knowledge entities
# ---------------------------------------------------------------------------


@dataclass
class KnowledgeDocument:
    """A document that contains company/project knowledge (V2)."""

    path: Path
    relative_path: Path
    category: DocumentCategory
    title: str
    content: str | None = None
    summary: str = ""
    importance_score: float = 0.0
    confidence: ConfidenceLevel = ConfidenceLevel.SPECULATIVE
    size_bytes: int = 0
    word_count: int = 0


@dataclass
class Evidence:
    """Tracks the source of a generated statement (V2)."""

    statement: str
    source_path: str
    confidence: ConfidenceLevel = ConfidenceLevel.SPECULATIVE
    category: str = ""
    line_range: str | None = None  # e.g. "12-18"
    commit: str | None = None  # git commit hash
    pointer_id: str | None = None  # EXE-022: PTR-* record linked to this evidence


@dataclass
class DomainConcept:
    """A business or technical concept extracted from documents (V2)."""

    name: str
    kind: str  # entity | product | service | concept | term | role
    description: str = ""
    confidence: ConfidenceLevel = ConfidenceLevel.SPECULATIVE
    source: str = ""
    # EXE-025: canonicalization
    canonical_id: str | None = None  # KB-* id if canonicalized against knowledge base
    aliases: list[str] = field(default_factory=list)


@dataclass
class DecisionRecord:
    """An architectural or business decision extracted from ADRs / decision logs (V2)."""

    title: str
    decision: str
    reason: str = ""
    tradeoffs: str = ""
    alternatives: list[str] = field(default_factory=list)
    status: str = "decided"  # decided | proposed | rejected | deprecated | superseded
    confidence: ConfidenceLevel = ConfidenceLevel.SPECULATIVE
    source: str = ""
    date: str | None = None
    # EXE-023: source span within the document (line range e.g. "1-42")
    source_span: str | None = None
    # EXE-023: ADR format detected (nygard | madr | lightweight | generic)
    adr_format: str = "generic"


@dataclass
class EposTag:
    """EPOS governance metadata stamped on every extracted knowledge context (EXE-021).

    AI agents (including eunoia-context-engine) are always ``participant`` —
    they propose records but never ratify them.  Status is always PROPOSED.
    """

    proposed_by: str = "eunoia-context-engine"
    proposed_by_role: str = "participant"
    proposed_authority_tier: str = "operational"
    status: str = "PROPOSED"
    proposed_at: str | None = None  # ISO-8601 UTC datetime, set during extraction


@dataclass
class KnowledgeContext:
    """Synthesized knowledge extracted from project documents (V2)."""

    mission: str = ""
    vision: str = ""
    business_overview: str = ""
    architecture_overview: str = ""
    current_status: str = ""
    next_priorities: list[str] = field(default_factory=list)
    known_risks: list[str] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)
    decisions: list[DecisionRecord] = field(default_factory=list)
    domain_concepts: list[DomainConcept] = field(default_factory=list)
    evidences: list[Evidence] = field(default_factory=list)
    confidence: ConfidenceLevel = ConfidenceLevel.SPECULATIVE
    # EXE-021: EPOS proposal metadata
    epos_tag: EposTag = field(default_factory=EposTag)
    # EXE-022: Pointer records derived from evidence sources
    pointers: list[Pointer] = field(default_factory=list)
    # EXE-024: source tracking per key field
    mission_sources: list[str] = field(default_factory=list)
    vision_sources: list[str] = field(default_factory=list)


@dataclass
class Documentation:
    readme_path: Path | None = None
    readme_content: str | None = None
    changelog_path: Path | None = None
    changelog_content: str | None = None
    architecture_docs: list[Path] = field(default_factory=list)
    api_docs: list[Path] = field(default_factory=list)
    contributing_path: Path | None = None
    license_path: Path | None = None
    other_docs: list[Path] = field(default_factory=list)
    # V2: Knowledge documents with parsed content and importance scores
    knowledge_docs: list[KnowledgeDocument] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Aggregate root
# ---------------------------------------------------------------------------


@dataclass
class Project:
    name: str
    root_path: Path
    git_info: GitInfo = field(default_factory=lambda: GitInfo(is_git_repo=False))
    tech_stack: TechStack = field(default_factory=TechStack)
    dependency_sets: list[DependencySet] = field(default_factory=list)
    documentation: Documentation = field(default_factory=Documentation)
    important_files: list[FileInfo] = field(default_factory=list)
    all_files: list[FileInfo] = field(default_factory=list)
    file_count: int = 0
    total_size_bytes: int = 0
    scanned_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    scan_duration_seconds: float = 0.0
    errors: list[str] = field(default_factory=list)
    # V2: Synthesized knowledge context
    knowledge_context: KnowledgeContext = field(default_factory=KnowledgeContext)
    # EXE-019: derived EPOS registry identity
    registry_id: str | None = None
    # AI Package profile (08_FINAL_AI_PACKAGE_SPECIFICATION §9)
    repo_type: RepoType = field(default=RepoType.UNKNOWN)
    repo_type_evidence: str = ""

    @property
    def total_size_kb(self) -> float:
        return self.total_size_bytes / 1024

    @property
    def total_dependencies(self) -> int:
        return sum(ds.total_count for ds in self.dependency_sets)


# ---------------------------------------------------------------------------
# State & output tracking
# ---------------------------------------------------------------------------


@dataclass
class ScanState:
    """Persisted state enabling resume of interrupted scans."""

    scan_root: str
    started_at: str  # ISO format
    completed_projects: list[str] = field(default_factory=list)
    failed_projects: list[str] = field(default_factory=list)
    total_discovered: int = 0
    schema_version: str = ""


@dataclass
class GeneratedOutput:
    project_name: str
    output_dir: Path
    files_generated: list[str] = field(default_factory=list)
    zip_path: Path | None = None
    success: bool = True
    errors: list[str] = field(default_factory=list)
