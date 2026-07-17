# 04 — Priority Fix Order

## Ranking principle

Issues are ordered by **engineering impact on a downstream consumer's ability to understand the repository**. A fix is higher priority if it:

1. Prevents a consumer from believing something false (P0, P1).
2. Restores missing core context (decisions, architecture, dependencies).
3. Reduces contract violations that break integration (token budgets).
4. Removes duplication and noise (P2).
5. Polishes edge cases (P3).

Python quality, architecture elegance, testing, formatting, performance, CI, lint, and packaging are out of scope per task instruction.

---

## Recommended fix order

| # | Issue | Severity | Primary root cause | Engineering impact | Area to fix |
|---|-------|----------|-------------------|---------------------|-------------|
| 1 | **P0-1** StayOS `DECISIONS.md` emits template ADR as real decision | **P0** | D — Decision Extraction | A consumer could plan around a fake architectural decision; this is a direct trust-destroying failure. | Decision extraction: filter and validate decision records before synthesis. |
| 2 | **P1-3** eunoia-ai-os-platform `DECISIONS.md` is empty despite a full ADR log | **P1** | D — Decision Extraction | The platform’s entire decision history is hidden. | Decision extraction: support single-file ADR logs with multiple `## ADR-###` sections. |
| 3 | **P1-6** `DECISIONS.md` marks records 🟢 High when required fields are missing | **P1** | D — Decision Extraction | Confidence badges become meaningless; consumers trust incomplete records. | Decision extraction / synthesis: calibrate confidence to field completeness. |
| 4 | **P1-2** eunoia-ai-os-platform `PROJECT_BRIEF.md` describes the OS as analytics/KPIs | **P1** | A — Knowledge Extraction | The package answers “what is this?” with the wrong product; all downstream reasoning is misdirected. | Knowledge extraction: prefer root identity documents and disambiguate demo-pack content. |
| 5 | **P1-5** Both repos misclassified as `data_content` | **P1** | C — Repository Scanner | Wrong profile may trigger wrong output paths and mislead consumers about project type. | Repository scanner: make product/service classification authoritative when code + manifests exist. |
| 6 | **P1-4** `SOURCE_INDEX.md` exceeds token budget in both packages | **P1** | G — Generator Logic | The Execution Contract is violated; the package cannot be consumed under stated budget guarantees. | Generator logic: enforce per-file token ceilings before writing. |
| 7 | **P2-9** `SYSTEM_MAP.md` `Critical Flows` are hard-coded | **P2** | G — Generator Logic | The system map does not describe the actual system; it is generic filler. | Generator logic: derive flows from documented features and route code, or emit a gap. |
| 8 | **P2-12** `pyproject.toml` extras corrupt dependency names | **P2** | B — Evidence Collection | Ground truth dependencies are wrong; consumers cannot map to real packages. | Evidence collection: parse PEP 621 dependency names and extras correctly. |
| 9 | **P2-13** Tech-stack database/cloud-provider errors | **P2** | B — Evidence Collection | Data layer and deployment target are misrepresented. | Evidence collection: map stack keywords to canonical names using manifest evidence. |
| 10 | **P2-8** `Known Gaps` falsely claims no roadmap | **P2** | E — Package Synthesis | The package contradicts its own document index, eroding authority. | Package synthesis: derive gaps from the actual document index. |
| 11 | **P2-11** `How it works` copies header/cross-reference text | **P2** | E — Package Synthesis | Architecture section is unreadable and includes source-document navigation. | Package synthesis: clean architecture excerpts before inclusion. |
| 12 | **P2-10** `SYSTEM_MAP.md` `Data Model` lists file paths | **P2** | E — Package Synthesis | Consumers cannot see actual entities/tables. | Package synthesis: extract data-model entities from schemas or admit the gap. |
| 13 | **P2-7** `PROJECT_BRIEF.md` `Purpose` and `What it does` duplicated | **P2** | E — Package Synthesis | Wastes budget and violates single-home rule. | Package synthesis: separate identity one-liner from expanded narrative. |
| 14 | **P2-14** `SOURCE_INDEX.md` tree depth / noisy annotations | **P2** | G — Generator Logic | Index becomes too long and harder to navigate. | Generator logic: cap tree depth and limit annotations to short role labels. |
| 15 | **P2-15** Duplicate retrieval pointer | **P2** | G — Generator Logic | Minor duplication. | Generator logic: deduplicate pointer list. |
| 16 | **P3-17** Template files appear in `SOURCE_INDEX.md` | **P3** | C — Repository Scanner | Noise and possible template leak. | Repository scanner: exclude `*_template.md` / `templates/` from knowledge corpus. |
| 17 | **P3-16** Testing frameworks omitted | **P3** | B — Evidence Collection | Minor gap in ground truth. | Evidence collection: detect test config files across monorepo packages. |

---

## Engineering impact tiers

| Tier | Issues | Consequence if not fixed |
|------|--------|--------------------------|
| **Trust-destroying** | P0-1, P1-2, P1-6, P1-5 | Consumer believes false facts or discards the package. |
| **Context-breaking** | P1-3, P1-4, P2-9, P2-10, P2-8 | Core understanding (decisions, system, budget, gaps) is missing or wrong. |
| **Ground-truth corruption** | P2-12, P2-13, P3-16 | Verifiable facts (dependencies, stack, tests) are incorrect or missing. |
| **Quality / noise** | P2-7, P2-11, P2-14, P2-15, P3-17 | Package is harder to read, longer than budget, or contains filler. |

---

## Concentration of risk

- **Decision Extraction (D)** is responsible for the only P0 and two P1 issues; it must be the first area hardened.
- **Generator Logic (G)** is responsible for the only budget-contract violation and the generic system flows; it should be second.
- **Evidence Collection (B)** and **Repository Scanner (C)** together corrupt the identity and ground truth; they should follow.
- **Package Synthesis (E)** amplifies all upstream errors; it should be last in this sequence because cleaning the extraction first avoids synthesizing garbage.

## Stopping criteria for production use

Before the AI Package Generator can replace the legacy `AI_READY` generator:

1. No P0 issues remain.
2. All P1 decision and mission issues are resolved.
3. Token budgets are enforced.
4. `repo_type` classification matches executable-code reality.
5. P2 issues that affect factual claims (dependencies, tech stack, data model) are resolved.
