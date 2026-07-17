"""KnowledgeExtractor — derives structured knowledge from project documents (V2).

All extraction is algorithmic (no LLM calls). Uses section parsing, definition
patterns, and ADR format detection.
"""

from __future__ import annotations

import logging
import re
from datetime import UTC, datetime

from ...domain.entities import (
    ConfidenceLevel,
    DecisionRecord,
    DocumentCategory,
    DomainConcept,
    EposTag,
    Evidence,
    KnowledgeContext,
    KnowledgeDocument,
    Project,
)
from ...domain.references import Pointer

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Section extraction helpers
# ---------------------------------------------------------------------------

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$", re.MULTILINE)
_DEFINITION_PATTERNS = [
    # **Term**: definition
    re.compile(r"\*\*([^*]+)\*\*\s*[:\–—]\s*(.{10,300})", re.MULTILINE),
    # - Term: definition
    re.compile(r"^[-*]\s+\*?([^:*\n]{2,40})\*?\s*:\s*(.{10,300})", re.MULTILINE),
    # Term — definition  (em-dash)
    re.compile(r"^[-*]?\s*([A-Z][A-Za-z ]{2,40})\s+[–—]\s+(.{10,300})", re.MULTILINE),
]
_ADR_STATUS_RE = re.compile(
    r"(?:status|Status)\s*[:\-]\s*(accepted|proposed|rejected|deprecated|superseded|decided)",
    re.IGNORECASE,
)
_RISK_PATTERNS = [
    re.compile(r"^[-*]\s+(.{10,200})$", re.MULTILINE),
    re.compile(r"\d+\.\s+(.{10,200})", re.MULTILINE),
]
_PRIORITY_PATTERNS = [
    re.compile(r"^[-*#\d.]+\s*\*?\*?([^\n]{5,150})\*?\*?$", re.MULTILINE),
]

# Heading names that indicate mission/vision content
_MISSION_HEADINGS = {"mission", "purpose", "why", "why we exist", "our mission"}
_VISION_HEADINGS = {"vision", "our vision", "where we're going", "north star"}
_BUSINESS_HEADINGS = {
    "business",
    "business overview",
    "business model",
    "about the business",
    "company overview",
    "what we do",
    "about us",
}
_ARCH_HEADINGS = {
    "architecture",
    "system architecture",
    "technical architecture",
    "design",
    "system design",
    "overview",
    "technical overview",
    "how it works",
}
_STATUS_HEADINGS = {
    "status",
    "current status",
    "current state",
    "where we are",
    "progress",
    "where we stand",
}
_PRIORITY_HEADINGS = {
    "priorities",
    "next priorities",
    "next steps",
    "upcoming",
    "roadmap",
    "what's next",
    "whats next",
    "q1",
    "q2",
    "q3",
    "q4",
    "this quarter",
    "now",
    "next",
    "later",
}
_RISK_HEADINGS = {
    "risks",
    "known risks",
    "concerns",
    "limitations",
    "challenges",
    "risk register",
    "open risks",
}
_UNKNOWN_HEADINGS = {
    "unknowns",
    "open questions",
    "questions",
    "unanswered",
    "todo",
    "tbd",
    "what we don't know",
    "assumptions",
}


# Paths/segments that are never authoritative for product identity
_IDENTITY_PATH_DENYLIST = frozenset(
    {
        "demo",
        "sample",
        "template",
        "generated",
        "knowledge/packs",
        "raw-ai-output",
        "archive/raw",
        "fixtures",
    }
)


def _is_authoritative_for_identity(source: str) -> bool:
    """Return True if *source* is not a demo/sample/template/generated path."""
    lower = source.lower()
    for marker in _IDENTITY_PATH_DENYLIST:
        if marker in lower:
            return False
    return True


class KnowledgeExtractor:
    """Populate Project.knowledge_context from documentation.knowledge_docs."""

    def extract(self, project: Project) -> None:
        kc = project.knowledge_context
        docs = project.documentation.knowledge_docs

        if not docs:
            kc.confidence = ConfidenceLevel.SPECULATIVE
            kc.epos_tag.proposed_at = datetime.now(UTC).isoformat()
            return

        # Process documents in importance order (already sorted by detector)
        for kdoc in docs:
            if not kdoc.content:
                continue
            try:
                self._process_doc(kdoc, kc)
            except Exception as exc:
                logger.debug("Knowledge extraction error for %s: %s", kdoc.path, exc)

        # Fallback: extract from README if other sources didn't populate mission/vision
        self._fallback_from_readme(project, kc)

        # EXE-024: supplement mission/vision from manifest files
        self._extract_from_manifests(project, kc)

        kc.confidence = self._overall_confidence(kc)

        # EXE-025: canonicalize domain concepts (dedup + flag ambiguous)
        self._canonicalize_concepts(kc)

        # EXE-021: stamp EPOS proposal tag on the completed context
        kc.epos_tag = EposTag(proposed_at=datetime.now(UTC).isoformat())

        # EXE-022: build Pointer records from unique evidence sources
        self._emit_pointers(kc)

    def _emit_pointers(self, kc: KnowledgeContext) -> None:
        """Create one Pointer per unique source path referenced in evidences (EXE-022)."""
        seen: dict[str, str] = {}  # source_path → pointer_id
        date_prefix = datetime.now(UTC).strftime("%Y-%m-%d")
        seq: int = 0
        for ev in kc.evidences:
            if not ev.source_path:
                continue
            if ev.source_path not in seen:
                seq += 1
                ptr_id = f"PTR-{date_prefix}-{seq:03d}"
                seen[ev.source_path] = ptr_id
                kc.pointers.append(Pointer(id=ptr_id, path=ev.source_path))
            ev.pointer_id = seen[ev.source_path]

    def _register_pointer(self, source_path: str, kc: KnowledgeContext) -> str | None:
        """Return an existing PTR id for *source_path*, or None if path is empty."""
        if not source_path:
            return None
        for ptr in kc.pointers:
            if ptr.path == source_path:
                return ptr.id
        return None

    # ------------------------------------------------------------------
    # Per-document processing
    # ------------------------------------------------------------------

    def _process_doc(self, kdoc: KnowledgeDocument, kc: KnowledgeContext) -> None:
        cat = kdoc.category
        content = kdoc.content or ""
        source = str(kdoc.relative_path)

        if cat == DocumentCategory.VISION:
            self._extract_vision_mission(content, source, kc)
        elif cat == DocumentCategory.ARCHITECTURE:
            self._extract_architecture(content, source, kc)
        elif cat == DocumentCategory.ROADMAP:
            self._extract_roadmap(content, source, kc)
        elif cat == DocumentCategory.DECISION:
            self._extract_decisions(content, source, kc)
        elif cat == DocumentCategory.GLOSSARY:
            self._extract_glossary(content, source, kc)
        elif cat == DocumentCategory.BUSINESS:
            self._extract_business(content, source, kc)
        elif cat == DocumentCategory.SPECIFICATION:
            self._extract_specification(content, source, kc)
        elif cat == DocumentCategory.INTERVIEW:
            self._extract_interview(content, source, kc)
        elif cat == DocumentCategory.RISK:
            self._extract_risks(content, source, kc)
        elif cat == DocumentCategory.GOVERNANCE:
            self._extract_governance(content, source, kc)
        elif cat == DocumentCategory.CHANGELOG:
            self._extract_changelog_status(content, source, kc)
        elif cat == DocumentCategory.README:
            self._extract_from_readme(content, source, kc)
        else:
            # Generic: extract from any section headings we recognise
            self._extract_generic(content, source, kc)

    # ------------------------------------------------------------------
    # Category-specific extractors
    # ------------------------------------------------------------------

    def _extract_vision_mission(self, content: str, source: str, kc: KnowledgeContext) -> None:
        if not _is_authoritative_for_identity(source):
            return
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if not kc.mission and h in _MISSION_HEADINGS:
                kc.mission = _clean_text(text, 500)
                kc.evidences.append(Evidence(kc.mission, source, ConfidenceLevel.HIGH, "mission"))
                if source not in kc.mission_sources:  # EXE-024
                    kc.mission_sources.append(source)
            if not kc.vision and h in _VISION_HEADINGS:
                kc.vision = _clean_text(text, 500)
                kc.evidences.append(Evidence(kc.vision, source, ConfidenceLevel.HIGH, "vision"))
                if source not in kc.vision_sources:  # EXE-024
                    kc.vision_sources.append(source)
        # If no explicit sections, use the first substantive paragraph
        if not kc.mission and not kc.vision:
            first = _first_paragraph(content)
            if first:
                kc.mission = first[:500]
                kc.evidences.append(Evidence(kc.mission, source, ConfidenceLevel.MEDIUM, "mission"))
                if source not in kc.mission_sources:  # EXE-024
                    kc.mission_sources.append(source)

    def _extract_architecture(self, content: str, source: str, kc: KnowledgeContext) -> None:
        if kc.architecture_overview:
            return
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if h in _ARCH_HEADINGS or "architecture" in h or "design" in h:
                kc.architecture_overview = _clean_text(text, 800)
                kc.evidences.append(
                    Evidence(
                        kc.architecture_overview[:100],
                        source,
                        ConfidenceLevel.HIGH,
                        "architecture",
                    )
                )
                return
        # Fallback: first paragraph
        first = _first_paragraph(content)
        if first:
            kc.architecture_overview = first[:800]
            kc.evidences.append(
                Evidence(
                    kc.architecture_overview[:100],
                    source,
                    ConfidenceLevel.MEDIUM,
                    "architecture",
                )
            )

    def _extract_roadmap(self, content: str, source: str, kc: KnowledgeContext) -> None:
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if h in _STATUS_HEADINGS and not kc.current_status:
                kc.current_status = _clean_text(text, 500)
                kc.evidences.append(
                    Evidence(kc.current_status[:100], source, ConfidenceLevel.MEDIUM, "status")
                )
            if h in _PRIORITY_HEADINGS:
                bullets = _extract_bullets(text, max_items=10)
                new_items = [b for b in bullets if b not in kc.next_priorities]
                kc.next_priorities.extend(new_items[:5])
                for item in new_items[:5]:
                    kc.evidences.append(Evidence(item, source, ConfidenceLevel.MEDIUM, "priority"))
            if h in _UNKNOWN_HEADINGS:
                bullets = _extract_bullets(text, max_items=8)
                new_items = [b for b in bullets if b not in kc.open_questions]
                kc.open_questions.extend(new_items[:5])

    def _extract_decisions(self, content: str, source: str, kc: KnowledgeContext) -> None:
        # Many decision logs contain multiple ADR / DEC sections in one file.
        entries = _split_decision_entries(content)
        if len(entries) > 1:
            for entry in entries:
                if _is_decision_placeholder(entry):
                    continue
                adr = _parse_adr(entry, source)
                if adr and not any(d.title == adr.title for d in kc.decisions):
                    kc.decisions.append(adr)
                    kc.evidences.append(Evidence(adr.title, source, adr.confidence, "decision"))
            return

        # Single ADR or fallback: try structured ADR first
        adr = _parse_adr(content, source)
        if adr:
            if not any(d.title == adr.title for d in kc.decisions):
                kc.decisions.append(adr)
                kc.evidences.append(Evidence(adr.title, source, adr.confidence, "decision"))
            return

        # Fallback: extract bullet decisions from a decision log
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if "decision" in h or "decided" in h or "resolution" in h:
                bullets = _extract_bullets(text, max_items=15)
                for bullet in bullets[:10]:
                    if len(bullet) > 15 and not _is_decision_placeholder(bullet):
                        rec = DecisionRecord(
                            title=_first_sentence(bullet),
                            decision=bullet,
                            source=source,
                            confidence=ConfidenceLevel.LOW,
                        )
                        if not any(d.title == rec.title for d in kc.decisions):
                            kc.decisions.append(rec)

    def _extract_glossary(self, content: str, source: str, kc: KnowledgeContext) -> None:
        for pattern in _DEFINITION_PATTERNS:
            for m in pattern.finditer(content):
                term = m.group(1).strip().strip("*")
                definition = m.group(2).strip()
                if len(term) < 2 or len(term) > 60:
                    continue
                if not any(c.name.lower() == term.lower() for c in kc.domain_concepts):
                    kc.domain_concepts.append(
                        DomainConcept(
                            name=term,
                            kind="term",
                            description=definition[:200],
                            confidence=ConfidenceLevel.HIGH,
                            source=source,
                        )
                    )

    def _extract_business(self, content: str, source: str, kc: KnowledgeContext) -> None:
        allow_identity = _is_authoritative_for_identity(source)
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if (
                allow_identity
                and not kc.business_overview
                and (h in _BUSINESS_HEADINGS or "business" in h or "company" in h)
            ):
                kc.business_overview = _clean_text(text, 600)
                kc.evidences.append(
                    Evidence(
                        kc.business_overview[:100],
                        source,
                        ConfidenceLevel.HIGH,
                        "business",
                    )
                )
            if allow_identity and not kc.vision and h in _VISION_HEADINGS:
                kc.vision = _clean_text(text, 400)
            if allow_identity and not kc.mission and h in _MISSION_HEADINGS:
                kc.mission = _clean_text(text, 400)

        if allow_identity and not kc.business_overview:
            first = _first_paragraph(content)
            if first:
                kc.business_overview = first[:600]
                kc.evidences.append(
                    Evidence(
                        kc.business_overview[:100],
                        source,
                        ConfidenceLevel.MEDIUM,
                        "business",
                    )
                )

    def _extract_specification(self, content: str, source: str, kc: KnowledgeContext) -> None:
        # Extract domain concepts (entities mentioned in spec)
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if any(kw in h for kw in ("entity", "entities", "model", "object", "domain")):
                bullets = _extract_bullets(text, max_items=20)
                for bullet in bullets[:15]:
                    name = _first_word_or_phrase(bullet)
                    if name and len(name) >= 2:
                        if not any(c.name.lower() == name.lower() for c in kc.domain_concepts):
                            kc.domain_concepts.append(
                                DomainConcept(
                                    name=name,
                                    kind="entity",
                                    description=bullet[:150],
                                    confidence=ConfidenceLevel.MEDIUM,
                                    source=source,
                                )
                            )

    def _extract_interview(self, content: str, source: str, kc: KnowledgeContext) -> None:
        allow_identity = _is_authoritative_for_identity(source)
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if (
                allow_identity
                and not kc.vision
                and any(kw in h for kw in ("vision", "goal", "dream", "aspiration"))
            ):
                kc.vision = _clean_text(text, 400)
            if (
                allow_identity
                and not kc.mission
                and any(kw in h for kw in ("mission", "purpose", "why"))
            ):
                kc.mission = _clean_text(text, 400)
            if any(kw in h for kw in ("priority", "priorities", "focus", "next")):
                bullets = _extract_bullets(text, max_items=8)
                new_items = [b for b in bullets if b not in kc.next_priorities]
                kc.next_priorities.extend(new_items[:3])
            if any(kw in h for kw in ("constraint", "limitation", "challenge", "risk")):
                bullets = _extract_bullets(text, max_items=8)
                new_items = [b for b in bullets if b not in kc.known_risks]
                kc.known_risks.extend(new_items[:5])
            if (
                allow_identity
                and not kc.business_overview
                and any(kw in h for kw in ("business", "company", "product", "what we do"))
            ):
                kc.business_overview = _clean_text(text, 500)
                kc.evidences.append(
                    Evidence(kc.business_overview[:100], source, ConfidenceLevel.MEDIUM, "business")
                )

    def _extract_risks(self, content: str, source: str, kc: KnowledgeContext) -> None:
        sections = _parse_sections(content)
        # Try structured sections first
        for heading, text in sections.items():
            if any(kw in heading.lower() for kw in ("risk", "concern", "challenge")):
                bullets = _extract_bullets(text, max_items=15)
                new_items = [b for b in bullets if b not in kc.known_risks]
                kc.known_risks.extend(new_items[:10])
                break
        # Fallback: all bullets at top level
        if not kc.known_risks:
            bullets = _extract_bullets(content, max_items=15)
            kc.known_risks.extend(bullets[:10])

    def _extract_governance(self, content: str, source: str, kc: KnowledgeContext) -> None:
        allow_identity = _is_authoritative_for_identity(source)
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if allow_identity and any(kw in h for kw in ("vision", "mission", "purpose")):
                if not kc.vision:
                    kc.vision = _clean_text(text, 400)
                if not kc.mission:
                    kc.mission = _clean_text(text, 400)

        # Governance docs often define roles/concepts
        for pattern in _DEFINITION_PATTERNS:
            for m in pattern.finditer(content):
                term = m.group(1).strip().strip("*")
                definition = m.group(2).strip()
                if len(term) < 2 or len(term) > 60:
                    continue
                if not any(c.name.lower() == term.lower() for c in kc.domain_concepts):
                    kc.domain_concepts.append(
                        DomainConcept(
                            name=term,
                            kind="role",
                            description=definition[:200],
                            confidence=ConfidenceLevel.MEDIUM,
                            source=source,
                        )
                    )

    def _extract_changelog_status(self, content: str, source: str, kc: KnowledgeContext) -> None:
        if kc.current_status:
            return
        # Grab the most recent version section header as the current status
        lines = content.splitlines()
        for line in lines:
            stripped = line.strip()
            if re.match(r"^#{1,3}\s+\[?v?\d+\.\d+", stripped, re.IGNORECASE):
                kc.current_status = f"Latest release: {stripped.lstrip('#').strip()}"
                kc.evidences.append(
                    Evidence(kc.current_status, source, ConfidenceLevel.MEDIUM, "status")
                )
                return

    def _extract_from_readme(self, content: str, source: str, kc: KnowledgeContext) -> None:
        # Mission/vision/business identity is only trusted from the root README.
        is_root_readme = source.lower() == "readme.md" or (
            "/" not in source and source.lower().startswith("readme")
        )
        is_authoritative = is_root_readme and _is_authoritative_for_identity(source)
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if is_authoritative:
                if not kc.mission and h in _MISSION_HEADINGS:
                    kc.mission = _clean_text(text, 400)
                if not kc.vision and h in _VISION_HEADINGS:
                    kc.vision = _clean_text(text, 400)
                if not kc.business_overview and h in _BUSINESS_HEADINGS:
                    kc.business_overview = _clean_text(text, 500)
                if not kc.architecture_overview and (h in _ARCH_HEADINGS or "architecture" in h):
                    kc.architecture_overview = _clean_text(text, 600)
            if h in _RISK_HEADINGS:
                bullets = _extract_bullets(text, max_items=8)
                new_items = [b for b in bullets if b not in kc.known_risks]
                kc.known_risks.extend(new_items[:5])
            if h in _UNKNOWN_HEADINGS:
                bullets = _extract_bullets(text, max_items=8)
                new_items = [b for b in bullets if b not in kc.open_questions]
                kc.open_questions.extend(new_items[:5])

        if is_authoritative and not kc.business_overview:
            first = _first_paragraph(content)
            if first:
                kc.business_overview = _first_sentence(first)[:500]
                kc.evidences.append(
                    Evidence(kc.business_overview, source, ConfidenceLevel.MEDIUM, "business")
                )

        # Glossary-style definitions in README
        for pattern in _DEFINITION_PATTERNS[:2]:  # only bold/dash patterns
            for m in pattern.finditer(content):
                term = m.group(1).strip().strip("*")
                definition = m.group(2).strip()
                if 2 <= len(term) <= 50 and len(definition) > 10:
                    if not any(c.name.lower() == term.lower() for c in kc.domain_concepts):
                        kc.domain_concepts.append(
                            DomainConcept(
                                name=term,
                                kind="concept",
                                description=definition[:200],
                                confidence=ConfidenceLevel.LOW,
                                source=source,
                            )
                        )

    def _extract_generic(self, content: str, source: str, kc: KnowledgeContext) -> None:
        """Generic handler for OTHER category — mine for roadmap/risk patterns only.

        Mission and vision must come from authoritative root documents (VISION, root
        README, or root manifest), never from arbitrary generic files.
        """
        sections = _parse_sections(content)
        for heading, text in sections.items():
            h = heading.lower()
            if h in _PRIORITY_HEADINGS:
                bullets = _extract_bullets(text, max_items=8)
                new_items = [b for b in bullets if b not in kc.next_priorities]
                kc.next_priorities.extend(new_items[:3])
            if h in _RISK_HEADINGS:
                bullets = _extract_bullets(text, max_items=8)
                new_items = [b for b in bullets if b not in kc.known_risks]
                kc.known_risks.extend(new_items[:5])

    def _fallback_from_readme(self, project: Project, kc: KnowledgeContext) -> None:
        """If the root README content is available and key fields still empty, mine it."""
        readme_content = project.documentation.readme_content
        readme_path = project.documentation.readme_path
        if not readme_content or not readme_path:
            return
        source = str(readme_path.name)
        if not _is_authoritative_for_identity(source):
            return
        first = _first_paragraph(readme_content)
        if first:
            if not kc.mission:
                kc.mission = _first_sentence(first)[:500]
                kc.evidences.append(Evidence(kc.mission, source, ConfidenceLevel.MEDIUM, "mission"))
                if source not in kc.mission_sources:
                    kc.mission_sources.append(source)
            if not kc.business_overview:
                kc.business_overview = first[:500]
                kc.evidences.append(
                    Evidence(
                        kc.business_overview[:100],
                        source,
                        ConfidenceLevel.LOW,
                        "business",
                    )
                )

    def _extract_from_manifests(self, project: Project, kc: KnowledgeContext) -> None:
        """Extract description from root manifest files as LOW-confidence mission (EXE-024)."""
        if kc.mission:
            return
        for file_info in project.all_files:
            name = file_info.path.name.lower()
            content = file_info.content
            if not content:
                continue
            # Only root-level manifests are authoritative for product identity.
            if len(file_info.relative_path.parts) != 1:
                continue
            source = str(file_info.relative_path)
            if not _is_authoritative_for_identity(source):
                continue
            description: str | None = None

            if name == "pyproject.toml":
                description = _extract_pyproject_description(content)
            elif name == "package.json":
                description = _extract_package_json_description(content)
            elif name == "composer.json":
                description = _extract_package_json_description(content)

            if description and len(description) > 15:
                kc.mission = description[:400]
                kc.evidences.append(Evidence(kc.mission, source, ConfidenceLevel.LOW, "mission"))
                if source not in kc.mission_sources:
                    kc.mission_sources.append(source)
                break  # use first manifest found

    def _canonicalize_concepts(self, kc: KnowledgeContext) -> None:
        """Deduplicate domain concepts and flag ambiguous ones as LOW confidence (EXE-025)."""
        seen: dict[str, int] = {}  # normalized name → index in kc.domain_concepts
        canonical: list[DomainConcept] = []

        for concept in kc.domain_concepts:
            key = concept.name.lower().strip()
            if key in seen:
                # Merge: keep highest confidence, add alias
                existing = canonical[seen[key]]
                _CONF_RANK = {
                    ConfidenceLevel.HIGH: 0,
                    ConfidenceLevel.MEDIUM: 1,
                    ConfidenceLevel.LOW: 2,
                    ConfidenceLevel.SPECULATIVE: 3,
                }
                if _CONF_RANK.get(concept.confidence, 4) < _CONF_RANK.get(existing.confidence, 4):
                    existing.confidence = concept.confidence
                if concept.name not in existing.aliases and concept.name != existing.name:
                    existing.aliases.append(concept.name)
                # Merge description if existing is shorter
                if len(concept.description) > len(existing.description):
                    existing.description = concept.description
            else:
                # Flag ambiguous (very short description or single-word generic names)
                if len(concept.description) < 15 and concept.confidence not in (
                    ConfidenceLevel.HIGH,
                    ConfidenceLevel.MEDIUM,
                ):
                    concept.confidence = ConfidenceLevel.LOW
                seen[key] = len(canonical)
                canonical.append(concept)

        kc.domain_concepts = canonical

    # ------------------------------------------------------------------

    def _overall_confidence(self, kc: KnowledgeContext) -> ConfidenceLevel:
        filled = sum(
            bool(x)
            for x in (
                kc.mission,
                kc.vision,
                kc.business_overview,
                kc.architecture_overview,
            )
        )
        if filled >= 3:
            return ConfidenceLevel.HIGH
        if filled >= 1 or kc.decisions or kc.domain_concepts:
            return ConfidenceLevel.MEDIUM
        return ConfidenceLevel.LOW


# ---------------------------------------------------------------------------
# Text analysis utilities (module-level for testability)
# ---------------------------------------------------------------------------


def _parse_sections(content: str) -> dict[str, str]:
    """Split content into {heading: body_text} pairs."""
    sections: dict[str, str] = {}
    current_heading = ""
    current_lines: list[str] = []

    for line in content.splitlines():
        m = _HEADING_RE.match(line)
        if m:
            if current_heading:
                sections[current_heading] = "\n".join(current_lines).strip()
            current_heading = m.group(2).strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_heading:
        sections[current_heading] = "\n".join(current_lines).strip()

    return sections


def _extract_bullets(text: str, max_items: int = 10) -> list[str]:
    """Return non-empty bullet list items from markdown text."""
    bullets: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(("- ", "* ", "• ")):
            item = stripped[2:].strip()
            if item and len(item) > 5:
                bullets.append(item)
        elif re.match(r"^\d+\.\s+", stripped):
            item = re.sub(r"^\d+\.\s+", "", stripped).strip()
            if item and len(item) > 5:
                bullets.append(item)
        if len(bullets) >= max_items:
            break
    return bullets


def _clean_text(text: str, max_chars: int) -> str:
    """Collapse whitespace and truncate at a word boundary."""
    cleaned = " ".join(text.split())
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[:max_chars].rsplit(" ", 1)[0] + " …"


def _first_paragraph(content: str) -> str:
    """Return the first non-heading paragraph of substantial length."""
    for para in content.split("\n\n"):
        clean = para.strip().lstrip("#").strip()
        if len(clean) > 30 and not clean.startswith("```"):
            return " ".join(clean.split())[:500]
    return ""


def _first_sentence(text: str) -> str:
    for sep in (".", "!", "?"):
        idx = text.find(sep)
        if idx > 10:
            return text[: idx + 1].strip()
    return text[:80].strip()


def _first_word_or_phrase(text: str) -> str:
    """Return the first bold phrase or first word from a bullet."""
    m = re.match(r"\*\*([^*]+)\*\*", text)
    if m:
        return m.group(1).strip()
    # First word before colon or dash
    m2 = re.match(r"([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)?)\s*[:\–—]", text)
    if m2:
        return m2.group(1).strip()
    return text.split()[0] if text.split() else ""


_MADR_STATUS_RE = re.compile(r"^\*\s+[Ss]tatus:\s*(.+)$", re.MULTILINE)
_MADR_DATE_RE = re.compile(r"^\*\s+[Dd]ate:\s*(\S+)", re.MULTILINE)
_LIGHTWEIGHT_DATE_RE = re.compile(r"^[Dd]ate:\s*(\S+)", re.MULTILINE)
_LIGHTWEIGHT_NUM_RE = re.compile(r"^#\s+(\d+)[.\s]+(.+)$")


def _detect_adr_format(content: str) -> str:
    """Detect ADR format: 'madr' | 'lightweight' | 'nygard' (EXE-023)."""
    if _MADR_STATUS_RE.search(content) or "## Decision Outcome" in content:
        return "madr"
    first_h1 = next(
        (line.strip() for line in content.splitlines() if line.strip().startswith("# ")),
        "",
    )
    if _LIGHTWEIGHT_NUM_RE.match(first_h1):
        return "lightweight"
    return "nygard"


def _is_decision_placeholder(content: str) -> bool:
    """Return True if the content is an ADR/decision template or placeholder."""
    if not content:
        return True
    lower = content.lower()
    indicators = [
        "[decision title]",
        "[background",
        "[the decision we made",
        "[alternative name]",
        "[description of the alternative]",
        "[yyyy-mm-dd]",
        "[name/role]",
        "[positive consequence",
        "[negative consequence",
        "[neutral consequence",
        "[step 1]",
        "[step 2]",
        "[changes]",
        "[status]",
        "[date]",
        "adr-xxxx",
        "dec-xxxx",
        "use this template",
        "template for all architecture decision records",
    ]
    for ind in indicators:
        if ind in lower:
            return True
    if content.count("[") >= 8 and content.count("]") >= 8:
        return True
    return False


def _extract_adr_heading_title(raw: str) -> str:
    """Remove ID prefixes and return the human title from an ADR heading."""
    m = re.match(r"^(?:adr|dec)(?:-\d+)?\s*[:\-]\s*", raw, re.IGNORECASE)
    if m:
        raw = raw[m.end() :]
    m = re.match(r"^\d+[\.\s]+", raw)
    if m:
        raw = raw[m.end() :]
    return raw.strip()


def _has_decision_signal(text: str) -> bool:
    """Return True if text contains a likely decision statement."""
    lower = text.lower()
    return (
        "**decision**" in lower
        or "**why**" in lower
        or "**consequence**" in lower
        or "## decision" in lower
    )


def _split_decision_entries(content: str) -> list[str]:
    """Split a decision log into individual ADR chunks.

    Handles headings like '## ADR-001: Title' or '### DEC-001: Title'.
    """
    chunks: list[str] = []
    current: list[str] = []
    entry_started = False
    for line in content.splitlines():
        m = re.match(
            r"^(#{2,6})\s+((?:adr|dec)(?:-\d+)?\s*[:\-]\s*.+|(?:\d+\.\s+.+))$",
            line,
            re.IGNORECASE,
        )
        if m:
            if current:
                if entry_started or _has_decision_signal("\n".join(current)):
                    chunks.append("\n".join(current))
                current = []
            entry_started = True
            title = _extract_adr_heading_title(m.group(2))
            current.append(f"# {title}")
        else:
            current.append(line)
    if current and (entry_started or _has_decision_signal("\n".join(current))):
        chunks.append("\n".join(current))
    return chunks


def _value_of_field_line(line: str, label: str) -> str | None:
    """If a markdown line is '**Label**: value' or 'Label: value', return value."""
    pattern = rf"^\s*(?:\*\*)?{re.escape(label)}(?:\*\*)?\s*:\s*(.*)$"
    m = re.match(pattern, line, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    return None


def _extract_bold_field(content: str, labels: list[str]) -> str:
    """Extract the value of a bold label like '**Decision**: ...' from markdown content."""
    if not content or not labels:
        return ""
    lower_labels = {label.lower() for label in labels}
    lines = content.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        lower = stripped.lower()
        matched_label: str | None = None
        for label in lower_labels:
            if lower.startswith(f"**{label}**:"):
                matched_label = label
                break
        if matched_label is None and ":" in stripped:
            for label in lower_labels:
                prefix = f"{label}:"
                if lower.startswith(prefix):
                    matched_label = label
                    break
        if matched_label:
            value = _value_of_field_line(line, matched_label)
            value_lines: list[str] = [value] if value else []
            i += 1
            while i < len(lines):
                next_line = lines[i]
                ns = next_line.strip()
                if not ns:
                    i += 1
                    continue
                if ns in ("---", "***", "___"):
                    i += 1
                    continue
                if re.match(r"^\s*(?:\*\*)?[\w\s]+(?:\*\*)?\s*:", next_line) or _HEADING_RE.match(
                    next_line
                ):
                    break
                if ns.startswith(("- ", "* ", "• ")):
                    value_lines.append(ns[2:].strip())
                elif re.match(r"^\d+\.\s+", ns):
                    value_lines.append(re.sub(r"^\d+\.\s+", "", ns))
                else:
                    value_lines.append(ns)
                i += 1
            text = " ".join(vl.strip() for vl in value_lines if vl)
            return _clean_text(text, 500)
        i += 1
    return ""


def _parse_adr(content: str, source: str) -> DecisionRecord | None:
    """Parse an ADR file — supports MADR, Nygard, lightweight and bold-line formats."""
    if _is_decision_placeholder(content):
        return None

    sections = _parse_sections(content)
    if not sections:
        return None

    adr_format = _detect_adr_format(content)
    line_count = content.count("\n") + 1
    source_span = f"1-{line_count}"

    # Title from first H1 (including headings rewritten by _split_decision_entries)
    title = ""
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            raw = stripped[2:].strip()
            title = _extract_adr_heading_title(raw)
            break

    def _get(*names: str) -> str:
        for name in names:
            for key, val in sections.items():
                if key.lower().strip() == name.lower():
                    return _clean_text(val, 500)
        return ""

    # MADR-specific: "Decision Outcome" / "Chosen option"
    if adr_format == "madr":
        decision_raw = _get("decision outcome", "decision")
        if not decision_raw:
            decision_raw = _get("resolution")
        chosen_m = re.search(r"[Cc]hosen option:\s*[\"']?([^\"'\n,]+)", decision_raw)
        decision = chosen_m.group(1).strip() if chosen_m else decision_raw
        reason = _get("context and problem statement", "context", "motivation", "background")
        tradeoffs = _get("pros and cons", "consequences", "implications")
        alts_raw = _get("considered options", "options", "alternatives")
        sm = _MADR_STATUS_RE.search(content)
        status_raw = sm.group(1).strip() if sm else ""
        dm = _MADR_DATE_RE.search(content)
        date = dm.group(1) if dm else None
    else:
        decision = _get("decision", "resolution")
        reason = _get("context", "motivation", "problem statement", "background")
        tradeoffs = _get("consequences", "implications", "tradeoffs", "trade-offs")
        status_raw = _get("status")
        alts_raw = _get("alternatives", "options considered", "alternatives considered", "options")
        dm2 = _LIGHTWEIGHT_DATE_RE.search(content)
        date = dm2.group(1) if dm2 else None

    # Fallback: many ADR logs use bold lines (**Decision**: ...) instead of headings.
    if not decision:
        decision = _extract_bold_field(content, ["Decision", "Resolution"])
    if not reason:
        reason = _extract_bold_field(content, ["Why", "Context", "Rationale", "Background"])
    if not tradeoffs:
        tradeoffs = _extract_bold_field(
            content,
            ["Consequence", "Consequences", "Tradeoffs", "Trade-offs", "Implications"],
        )
    if not alts_raw:
        alts_raw = _extract_bold_field(
            content,
            ["Alternatives considered", "Alternatives", "Options", "Options considered"],
        )
    if not status_raw:
        status_raw = _extract_bold_field(content, ["Status"])
    if not date:
        date_raw = _extract_bold_field(content, ["Date"])
        if date_raw:
            dm = re.search(r"\d{4}-\d{2}-\d{2}", date_raw)
            if dm:
                date = dm.group(0)

    alternatives = [b for b in _extract_bullets(alts_raw, max_items=10) if len(b) > 5]
    if not alternatives and alts_raw:
        # Some docs list alternatives in prose separated by em/en dashes or commas.
        parts = re.split(r"\s*[—–-]\s*|\s*,\s*", alts_raw)
        alternatives = [p.strip() for p in parts if len(p.strip()) > 5 and p.strip() != alts_raw]

    # Determine status
    status = "decided"
    if status_raw:
        sl = status_raw.lower()
        for s in ("proposed", "rejected", "deprecated", "superseded", "accepted"):
            if s in sl:
                status = "accepted" if s == "accepted" else s
                break

    if not title and not decision:
        return None
    if _is_decision_placeholder(decision) or _is_decision_placeholder(title):
        return None

    # Calibrate confidence based on completeness of required ADR fields.
    filled = sum(bool(x) for x in [decision, reason, tradeoffs or alternatives])
    has_status_or_date = bool(status_raw) or bool(date)
    if filled >= 3 and has_status_or_date:
        confidence = ConfidenceLevel.HIGH
    elif decision and (reason or tradeoffs or alternatives):
        confidence = ConfidenceLevel.MEDIUM
    elif decision:
        confidence = ConfidenceLevel.LOW
    else:
        return None

    return DecisionRecord(
        title=title or _first_sentence(decision),
        decision=decision,
        reason=reason,
        tradeoffs=tradeoffs,
        alternatives=alternatives,
        status=status,
        confidence=confidence,
        source=source,
        date=date,
        source_span=source_span,
        adr_format=adr_format,
    )


# ---------------------------------------------------------------------------
# Manifest description helpers (EXE-024)
# ---------------------------------------------------------------------------


def _extract_pyproject_description(content: str) -> str | None:
    """Extract the [project] description from pyproject.toml content."""
    m = re.search(r'description\s*=\s*["\']([^"\']{10,400})["\']', content)
    return m.group(1).strip() if m else None


def _extract_package_json_description(content: str) -> str | None:
    """Extract the 'description' key from package.json / composer.json content."""
    import json as _json

    try:
        data = _json.loads(content)
        desc = data.get("description", "")
        return str(desc).strip() if desc else None
    except Exception:
        m = re.search(r'"description"\s*:\s*"([^"]{10,400})"', content)
        return m.group(1).strip() if m else None


def summarize_content(content: str, max_chars: int = 3000) -> str:
    """Intelligently summarize a document by preserving headings + first paragraphs.

    Used by generators to produce compact representations of large docs without
    copying them verbatim.
    """
    if len(content) <= max_chars:
        return content

    lines = content.splitlines()
    heading_indices = [i for i, line in enumerate(lines) if _HEADING_RE.match(line)]

    if not heading_indices:
        # No headings: truncate at paragraph boundary
        result: list[str] = []
        budget = max_chars - 50
        for para in content.split("\n\n"):
            if len("\n\n".join(result)) + len(para) > budget:
                result.append("_[… content continues]_")
                break
            result.append(para)
        return "\n\n".join(result)

    parts: list[str] = []
    budget = max_chars

    for idx, line_no in enumerate(heading_indices):
        heading_line = lines[line_no]
        parts.append(heading_line)
        budget -= len(heading_line) + 1
        if budget <= 0:
            break

        next_line_no = heading_indices[idx + 1] if idx + 1 < len(heading_indices) else len(lines)
        section_lines = lines[line_no + 1 : next_line_no]

        # Take first paragraph of this section
        para_lines: list[str] = []
        for sl in section_lines:
            if sl.strip() == "" and para_lines:
                break
            para_lines.append(sl)

        para_text = "\n".join(para_lines).strip()
        if para_text:
            truncated = para_text[: min(400, budget)]
            if len(para_text) > 400:
                truncated = truncated.rsplit(" ", 1)[0] + " …"
            parts.append(truncated)
            budget -= len(truncated) + 1

        if budget <= 100:
            parts.append("\n_[Document continues — see original file]_")
            break

    return "\n".join(parts)
