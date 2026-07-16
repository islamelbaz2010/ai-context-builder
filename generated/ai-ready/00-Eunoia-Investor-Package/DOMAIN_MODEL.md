# Domain Model — 00-Eunoia-Investor-Package

_Business and technical concepts extracted from project documentation (V2)._

**Total concepts:** 34  
**Categories:** concept

---

## Concepts

| Concept | Description | Confidence | Source |
| --- | --- | --- | --- |
| **`biography_short` and `biography_long`** | Require explicit founder approval (F-013 equivalent) | 🔴 Low | `README.md` |
| **`legal_name`** | Verified against government ID or incorporation documents | 🔴 Low | `README.md` |
| **`prior_companies`** | Founder attestation minimum; external sources preferred | 🔴 Low | `README.md` |
| **`professional_history`** | Verified against LinkedIn export, employment records, or founder attestation | 🔴 Low | `README.md` |
| **All fields** | Confidence level must be set before record is used in generation | 🔴 Low | `README.md` |
| **All legal entity claims** | Verified against incorporation documents | 🔴 Low | `README.md` |
| **Beachhead market** | Requires both founder confirmation and Decision Engine entry (resolves C-005) | 🔴 Low | `README.md` |
| **Burn** | Verified against bank statements or accounting records | 🔴 Low | `README.md` |
| **Cap table** | Legal counsel must verify before sharing with investors | 🔴 Low | `README.md` |
| **Consumed by** | All other domains (company references founder as owner; products reference founder as builder; inves … | 🔴 Low | `README.md` |
| **Design partner status** | Verified against written agreement or founder written confirmation | 🔴 Low | `README.md` |
| **Discovery conversations** | Founder attestation (notes, emails, or meeting records) | 🔴 Low | `README.md` |
| **ICP fields** | Founder attestation minimum; customer validation evidence preferred | 🔴 Low | `README.md` |
| **Implementation status** | Verified against product code (Stripe integration status) | 🔴 Low | `README.md` |
| **IP ownership** | Verified against IP assignment agreements or counsel confirmation | 🔴 Low | `README.md` |
| **MAJOR** | Material changes (biography rewrites, pricing changes, market pivots, legal entity changes) | 🔴 Low | `README.md` |
| **Major version** | material changes (career history corrections, biography rewrites) | 🔴 Low | `README.md` |
| **MINOR** | New fields added, non-material clarifications | 🔴 Low | `README.md` |
| **Minor version** | non-material updates (typos, additional details) | 🔴 Low | `README.md` |
| **NDA template** | Verified against counsel-reviewed document | 🔴 Low | `README.md` |
| **NOT acceptable** | estimates without source | 🔴 Low | `README.md` |
| **PATCH** | Typo corrections, minor additions, metadata updates | 🔴 Low | `README.md` |
| **Pricing** | Founder approval required (C-007 resolution locks approved prices) | 🔴 Low | `README.md` |
| **Pricing rationale** | Founder attestation with methodology description | 🔴 Low | `README.md` |
| **Prior investors** | Verified against investment documents | 🔴 Low | `README.md` |
| **Projections** | Founder attestation with documented assumptions — not externally verifiable, but assumptions must be … | 🔴 Low | `README.md` |
| **Remediation** | Verified against commit evidence or new audit | 🔴 Low | `README.md` |
| **Requires** | Nothing (founder is the root of the knowledge graph) | 🔴 Low | `README.md` |
| **Revenue** | Verified against payment processor records (Stripe dashboard, bank statements) | 🔴 Low | `README.md` |
| **Round type, size, instrument** | Founder confirmation + legal counsel review | 🔴 Low | `README.md` |
| **Security gaps** | Verified against code audit evidence (file path, line, description) | 🔴 Low | `README.md` |
| **TAM/SAM/SOM** | Require external source citation (report name, firm, date) | 🔴 Low | `README.md` |
| **Technology stack** | Verified against package.json, requirements.txt, and product documentation | 🔴 Low | `README.md` |
| **Vision, mission, values** | Require explicit founder approval (marked PARTIALLY_VERIFIED until approved) | 🔴 Low | `README.md` |

## Architecture Context

_🟡 Medium confidence — inferred from architecture docs._

**Eunoia Investor Package — Minimum Viable Structural Changes** **Date:** 2026-07-07 **Synthesized from:** `reviews/REPOSITORY_REVIEW.md` (score: 58/100) and `reviews/MANAGEMENT_REVIEW.md` (score: 50/100) ---
