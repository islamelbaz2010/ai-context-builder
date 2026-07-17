# Eunoia Canon Spec

**Version:** 1.0  
**Date:** 2026-07-16  
**Purpose:** Provide the canonical definitions of Eunoia, EPOS, AI Context Builder, and the foundational concepts of the platform: Knowledge, Intelligence, Context, Memory, Canon, and Source of Truth.

---

## 1. Eunoia

### 1.1 Definition

**Eunoia** is the company's Intelligence Platform. It is the single, coherent operating system for institutional knowledge, decisions, context, memory, and AI governance.

### 1.2 What Eunoia Is

- A **platform**, not a tool.
- A **system of record** for institutional intelligence.
- A **context generation engine** for AI sessions.
- A **governance layer** for AI and human authority.
- A **framework** for building future AI products.
- A **product family** (CLI, Dashboard, Web UI, SaaS, Agents, Marketplace).

### 1.3 What Eunoia Is Not

- It is not an LLM.
- It is not a chatbot.
- It is not a note-taking app.
- It is not a project management tool.
- It is not a replacement for human judgment.

### 1.4 Core Purpose

Eunoia exists to ensure that the company knows what it knows, decides what it decides, and remembers why—so that AI and humans can operate from a shared, authoritative foundation.

---

## 2. EPOS

### 2.1 Definition

**EPOS** (Eunoia Portfolio Operating System) is the governance and intelligence core of the Eunoia Platform. It is the permanent, human-accountable, immutable record of the company's canon, decisions, knowledge, registry, and sessions.

### 2.2 What EPOS Is

- The **Constitution** of the company.
- The **Governance Charter** that implements the Constitution.
- The **Conceptual Architecture** that defines canonical object types, identity, references, and structure.
- The **Decision Log** of ratified decisions.
- The **Knowledge Base** of canonical knowledge.
- The **Registry** of entities, products, people, and agents.
- The **Session Record** of every significant session.
- The **Weekly Review** process.

### 2.3 What EPOS Is Not

- It is not a context generator.
- It is not an AI model.
- It is not a scanning tool.
- It is not a dashboard.
- It is not a code repository.

### 2.4 Relationship to Eunoia

EPOS is the **Core** of Eunoia. It is the source of truth. Every other module, service, and product in Eunoia derives authority, identity, and governance from EPOS.

---

## 3. AI Context Builder

### 3.1 Definition

**AI Context Builder** is the context-generation engine of the Eunoia Platform. It scans software projects, detects technology, classifies documentation, extracts knowledge and decisions, and produces AI-ready context bundles.

### 3.2 What AI Context Builder Is

- A **scanner** of projects and repositories.
- A **detector** of languages, frameworks, package managers, dependencies, and documentation.
- An **extractor** of knowledge, decisions, concepts, and evidence.
- A **generator** of `AI_CONTEXT.md`, `PROJECT_SUMMARY.md`, `FILE_TREE.md`, `IMPORTANT_FILES.md`, `DEPENDENCIES.md`, `TECH_STACK.md`, `MANIFEST.json`, and V2 knowledge outputs.
- A **context bundle producer** for AI sessions.
- A **proposer** of records to EPOS, not a confirmer.

### 3.3 What AI Context Builder Is Not

- It is not the canonical source of truth.
- It is not a governance system.
- It is not an authority.
- It does not make decisions.
- It does not have permanent memory.

### 3.4 Relationship to Eunoia

AI Context Builder becomes the **Eunoia Context Engine**. It is a module of Eunoia. It feeds the Core with proposals and generates context for AI sessions.

---

## 4. Knowledge

### 4.1 Definition

**Knowledge** is the body of validated, canonical information about the company, its products, its decisions, its principles, its domain, and its operations.

### 4.2 Types of Knowledge

| Type | Description | Example |
|------|-------------|---------|
| Constitutional Knowledge | Non-negotiable principles and rules | "AI agents may not ratify decisions." |
| Governance Knowledge | Procedures and authority matrices | "Repository Principals confirm tactical decisions." |
| Domain Knowledge | Business/technical concepts and definitions | "A `Trust Domain` is a visibility boundary." |
| Architectural Knowledge | Structural decisions and patterns | "Every Record has a permanent Identity." |
| Operational Knowledge | How work is done | "Weekly Review is held every Monday." |
| Historical Knowledge | Past decisions and their reasons | "Decision DL-2026-07-15-001 adopted the bounded context model." |

### 4.3 Lifecycle

```text
Proposed → Confirmed → Ratified → Applicable → Superseded → Archived
```

- **Proposed:** Extracted or drafted by AI or human.
- **Confirmed:** Reviewed by the right authority.
- **Ratified:** Appended to the canonical Knowledge Base.
- **Applicable:** Currently in force.
- **Superseded:** Replaced by a new knowledge entry.
- **Archived:** No longer applicable but retained for history.

### 4.4 Source of Knowledge

Knowledge originates from:
- Human-authored documents (Constitution, Charter, architecture, README, ADR, glossary).
- AI-extracted statements (from AICB).
- Decisions (from the Decision Log).
- Sessions (from Session Records).
- Weekly Reviews.

### 4.5 Confidence

Every knowledge entry has a **confidence level**:

| Level | Meaning |
|-------|---------|
| `High` | Ratified by human authority; multiple sources. |
| `Medium` | Proposed or extracted; one or two sources. |
| `Low` | Suspected; weak or indirect evidence. |
| `Unknown` | No evidence. |

Confidence is not a substitute for ratification. A `High` confidence AI-extracted statement is still a proposal until confirmed.

---

## 5. Intelligence

### 5.1 Definition

**Intelligence** is the ability to act, reason, and decide from Knowledge. It is not just the accumulation of facts; it is the *why* behind the facts, the reasoning that connects them, and the memory of how they were used.

### 5.2 What Intelligence Includes

- **Reasoning:** Drawing conclusions from knowledge and context.
- **Memory:** Recalling past sessions, decisions, and outcomes.
- **Synthesis:** Combining multiple sources into a coherent view.
- **Recommendation:** Suggesting actions based on knowledge and goals.
- **Risk Detection:** Identifying conflicts, gaps, or contradictions.
- **Learning:** Updating knowledge based on new evidence (through human confirmation).

### 5.3 Intelligence vs. Knowledge

| Knowledge | Intelligence |
|-----------|--------------|
| "We use Python for the backend." | "We use Python because it is the team's strongest language, and switching would cost 6 months." |
| "Decision DL-2026-07-15-001 chose the bounded context model." | "The bounded context model was chosen because the previous monolith caused coupling; microservices were rejected due to operational overhead." |
| Static facts | Reasoning and application |

### 5.4 Artificial Intelligence in Eunoia

AI is a **participant**, not a **principal**. AI may:
- Extract knowledge.
- Propose decisions.
- Generate context.
- Summarize.
- Recommend.

AI may not:
- Ratify decisions.
- Amend the Constitution or Charter.
- Overwrite canonical records.
- Act outside its trust domain.
- Self-elevate authority.

---

## 6. Context

### 6.1 Definition

**Context** is the task-scoped, relevant subset of Knowledge and Intelligence presented to an AI or human at a specific moment.

### 6.2 Properties of Context

- **Task-scoped:** It is selected for a specific task or session.
- **Bounded:** It has a maximum size and scope.
- **Relevant:** It is chosen based on the session's purpose and trust domain.
- **Ephemeral:** It is consumed for a session and does not change canonical records.
- **Traceable:** It references canonical records by ID.

### 6.3 Context vs. Knowledge

| Knowledge | Context |
|-----------|---------|
| Permanent and canonical | Temporary and task-scoped |
| Ratified by humans | Generated by the Context Engine |
| Stored in the Core | Assembled for a session |
| One home | Multiple views |

### 6.4 Context Bundle

The `Eunoia Context Bundle` is the standard container for context. It contains:

- Session metadata
- Relevant knowledge entries
- Relevant decisions
- Relevant registry entities
- Relevant files and code snippets
- Relevant domain concepts
- Relevant evidence and references
- Governance guardrails for the session

### 6.5 Context Loading

Context loading is the process of assembling the right bundle. It is governed by the EPOS Charter Relevance Criteria and executed by the Context Engine.

---

## 7. Memory

### 7.1 Definition

**Memory** is the persistent, retrievable record of what the platform and its users have done, asked, decided, and learned across sessions.

### 7.2 Types of Memory

| Type | Description | Stored In |
|------|-------------|-----------|
| Session Memory | What happened in a session | Session Record |
| User Memory | User preferences, roles, past actions | Registry + Session Records |
| Agent Memory | Agent actions and outcomes | Session Records + Event Log |
| Organizational Memory | Cumulative knowledge and decisions | Knowledge Base + Decision Log |
| Derived Memory | Insights synthesized by Intelligence Engine | Memory Engine + Knowledge Graph |

### 7.3 Memory vs. Context

| Memory | Context |
|--------|---------|
| Persistent | Ephemeral |
| Cross-session | Per-session |
| Canonical (after ratification) | Generated |
| May be stored in Core or Memory Engine | Delivered as a bundle |

### 7.4 Memory Engine (Future)

The `memory-engine` module stores and retrieves context-derived memory. It does not replace the Core; it augments it with fast, queryable memory for sessions and agents.

---

## 8. Canon

### 8.1 Definition

**Canon** is the authoritative, immutable, human-ratified set of records that define what the company is, what it has decided, what it knows, and what it owns.

### 8.2 What Is Canon

- `EPOS_CONSTITUTION_v1.2.md`
- `EPOS_GOVERNANCE_CHARTER_v1.1.md`
- `EPOS_CONCEPTUAL_ARCHITECTURE_v1.0.md`
- Ratified `Decision Log` entries.
- Ratified `Knowledge Base` entries.
- `Registry` entities.
- Ratified `Session Records`.
- `Weekly Review` records.

### 8.3 Properties of Canon

- **Authoritative:** It overrides all other sources.
- **Immutable:** It is not edited; it is superseded.
- **Human-ratified:** It is confirmed by the right authority.
- **Versioned:** Every canon record has a version and history.
- **Referencable:** Every canon record has a permanent ID.

### 8.4 Canon vs. Proposed

| Canon | Proposed |
|-------|----------|
| Ratified | Awaiting confirmation |
| Immutable | Can be revised before ratification |
| Source of truth | Candidate for truth |
| Stored in Core | Staged in proposal queue |

---

## 9. Source of Truth

### 9.1 Definition

The **Source of Truth** is the single canonical location for each fact, decision, concept, and entity. The platform enforces "One Home" — every piece of information lives in exactly one authoritative place.

### 9.2 Hierarchy

```text
1. EPOS Constitution (highest authority)
2. EPOS Governance Charter
3. EPOS Conceptual Architecture
4. EPOS Governance Companions (Glossary, Decision Matrix, Traceability)
5. Ratified Decision Log entries
6. Ratified Knowledge Base entries
7. Registry entities
8. Session Records
9. Weekly Review records
10. Generated context and proposals (not authoritative)
```

### 9.3 Rules

1. If two sources conflict, the higher authority wins.
2. AI-generated context is never authoritative.
3. Proposed records are not authoritative.
4. Superseded records are retained for history but are no longer applicable.
5. External systems (GitHub, Slack, Notion) are not sources of truth; they are inputs or mirrors.

---

## 10. How the Concepts Interact

```text
EPOS (Canon)
  ├── Constitution, Charter, Conceptual Architecture
  ├── Decision Log (ratified decisions)
  ├── Knowledge Base (ratified knowledge)
  ├── Registry (entities, ownership)
  ├── Session Records (what happened)
  └── Weekly Review (periodic health)

AI Context Builder (Context Engine)
  ├── Scans projects and repositories
  ├── Extracts knowledge, decisions, concepts, evidence
  ├── Proposes records to EPOS
  └── Generates Context Bundles for sessions

Eunoia Intelligence Platform
  ├── Core = EPOS
  ├── Context Engine = AI Context Builder
  ├── Future Memory Engine → stores Memory
  ├── Future Knowledge Graph → models relationships
  ├── Future Intelligence Engine → reasons and recommends
  ├── Future AI Gateway → routes AI model calls
  ├── Future Agents → act within governance
  ├── Future Dashboard → visualizes health
  └── Future SaaS → multi-tenant product
```

---

## 11. Canonical Definitions

| Term | Definition |
|------|------------|
| **Eunoia** | The company's Intelligence Platform. |
| **EPOS** | The governance and intelligence Core of Eunoia. |
| **AI Context Builder** | The context-generation engine of Eunoia. |
| **Knowledge** | Validated, canonical information. |
| **Intelligence** | The ability to reason and act from Knowledge. |
| **Context** | Task-scoped, relevant subset of Knowledge for a session. |
| **Memory** | Persistent, cross-session record of experience and learning. |
| **Canon** | Authoritative, immutable, human-ratified records. |
| **Source of Truth** | Single canonical location for each fact. |
| **Record** | A canonical, identifiable, versioned unit of information. |
| **Identity** | A permanent, unique identifier for a Record. |
| **Reference** | A typed link from one Record to another. |
| **Pointer** | A link to external information (file, URL, commit, line). |
| **Evidence** | A statement with a source and confidence. |
| **Proposal** | A candidate Record awaiting confirmation. |
| **Ratification** | Human confirmation of a proposal at the right authority tier. |
| **Supersession** | Replacing a Record with a new one while preserving history. |
| **Trust Domain** | A visibility, access, and ownership boundary. |
| **Session** | A bounded period of work with a purpose and outcome. |
| **Agent** | An AI participant operating under governance guardrails. |
| **Plugin** | An optional extension with a standard interface. |
| **Context Bundle** | The standard container for AI session context. |

---

## 12. Conclusion

Eunoia, EPOS, and AI Context Builder are three names for one coherent system:

- **EPOS** is the immutable, human-governed canon.
- **AI Context Builder** is the read-only, AI-tuned context engine.
- **Eunoia** is the platform that unifies them and extends into Memory, Graph, Intelligence, Gateway, Agents, Dashboard, and SaaS.

Knowledge is the foundation. Intelligence is the application. Context is the delivery. Memory is the persistence. Canon is the authority. Source of Truth is the rule.

This spec is the permanent reference for all future architecture, code, and product decisions.

---

*End of Eunoia Canon Spec.*
