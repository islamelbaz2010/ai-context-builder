# Domain Model — eunoia-video-production

_Business and technical concepts extracted from project documentation (V2)._

**Total concepts:** 9  
**Categories:** concept

---

## Concepts

| Concept | Description | Confidence | Source |
| --- | --- | --- | --- |
| **Analytics** | Revenue charts and campaign performance | 🔴 Low | `README.md` |
| **Campaign Detail** | 6 tabs: Overview, Timeline, Creative, Execution, Assets, Analytics | 🔴 Low | `README.md` |
| **Campaigns** | View the newly created campaign | 🔴 Low | `README.md` |
| **Creative Studio** | AI-generated storyboard, prompts, voice and music plans | 🔴 Low | `README.md` |
| **Dashboard** | Overview of campaigns, assets, and execution jobs | 🔴 Low | `README.md` |
| **Execution** | DAG job graph and execution log | 🔴 Low | `README.md` |
| **Media Pipeline** | Generated assets | 🔴 Low | `README.md` |
| **Publishing** | Scheduled queue and publishing history | 🔴 Low | `README.md` |
| **Settings / System Health** | Architecture overview and adapter status | 🔴 Low | `README.md` |

## Architecture Context

_🟡 Medium confidence — inferred from architecture docs._

The AI routing system provides intelligent provider selection for AI requests across multiple providers (OpenAI, Claude, Gemini). The router supports multiple routing strategies based on cost, quality, latency, or manual selection, with automatic retry logic and observability.
