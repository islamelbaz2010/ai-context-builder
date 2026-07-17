# Domain Model — eunoia-ai-os-platform

_Business and technical concepts extracted from project documentation (V2)._

**Total concepts:** 60  
**Categories:** concept

---

## Concepts

| Concept | Aliases | Description | Confidence | Source | Canonical |
| --- | --- | --- | --- | --- | --- |
| **`import "server-only"` must stay on** | — | `dal.ts`, `audit.ts`, `openai.ts`, `ingest.ts`, `env.ts`, `server.ts` | 🔴 Low | `README.md` | — |
| **`priority` — One of** | — | `critical`, `high`, `medium`, `low` | 🔴 Low | `README.md` | — |
| **AI Assistant** | — | "What is the VIP late checkout policy?" | 🔴 Low | `README.md` | — |
| **AI Follow-up** | — | "Does the sea bass contain dairy?" | 🔴 Low | `README.md` | — |
| **Audit logging is always fire-and-forget** | — | `void logAuditEvent({...})` | 🔴 Low | `README.md` | — |
| **Audit Logs** | — | immutable per-org event trail | 🔴 Low | `README.md` | — |
| **Auth** | — | sign up, login, logout, password reset, PKCE callback | 🔴 Low | `README.md` | — |
| **bash** | — | Pre-installed on macOS/Linux | 🔴 Low | `README.md` | — |
| **CRM** | — | create, view, and delete contacts; status tracking | 🔴 Low | `README.md` | — |
| **curl** | — | Pre-installed on most systems | 🔴 Low | `README.md` | — |
| **Dashboard** | — | KPI overview with usage charts and CRM status breakdown | 🔴 Low | `README.md` | — |
| **Department** | — | Analytics (`analytics`) | 🔴 Low | `README.md` | — |
| **Domains** | — | `hospitality`, `accommodation`, `guest-services`, `revenue-management` | 🔴 Low | `README.md` | — |
| **Email** | — | `demo@eunoiaos.com` | 🔴 Low | `README.md` | — |
| **Estimated Launch Time** | — | 20-30 minutes | 🔴 Low | `README.md` | — |
| **Estimated total time** | — | 20-30 minutes | 🔴 Low | `README.md` | — |
| **Forms** | — | all mutations use Server Actions with `useActionState` (React 19) | 🔴 Low | `README.md` | — |
| **Health** | — | https://eunoia-ai-os-platform.vercel.app/api/health | 🔴 Low | `README.md` | — |
| **Industry** | — | Hotels (`hotels`) | 🔴 Low | `README.md` | — |
| **Industry ID** | — | `medical-clinics` | 🔴 Low | `README.md` | — |
| **Key Benefits** | — | - Automated migration verification | 🔴 Low | `README.md` | — |
| **Knowledge Base** | — | add and delete documents; auto-indexed with OpenAI embeddings | 🔴 Low | `README.md` | — |
| **Logging** | — | structured JSON via `src/lib/logger.ts` | 🔴 Low | `README.md` | — |
| **Login** | — | demo@eunoiaos.com / EunoiaDemo2026! | 🔴 Low | `README.md` | — |
| **Manual Work Reduction** | — | ~70% (from ~2 hours to ~30 minutes) | 🔴 Low | `README.md` | — |
| **New CTO / Lead Engineer** | — | complete project in one document (30 sections) \| | 🔴 Low | `README.md` | — |
| **New Developer** | — | productive in 60 minutes (5 pages) \| | 🔴 Low | `README.md` | — |
| **Next Steps** | — | 1. Review `launch_automation_checklist.md` | 🔴 Low | `README.md` | — |
| **Organization** | — | Grand Nile Tower Hotel | 🔴 Low | `README.md` | — |
| **Organizations & RBAC** | — | `owner` / `admin` / `member` / `viewer` with team invites via email | 🔴 Low | `README.md` | — |
| **Pack** | — | Demo Enterprise Pack v1 (`demo-enterprise-v1`) | 🔴 Low | `README.md` | — |
| **Password** | — | `EunoiaDemo2026!` | 🔴 Low | `README.md` | — |
| **Purpose** | — | Reduce manual production launch work to <30 minutes | 🔴 Low | `README.md` | — |
| **RAG Assistant** | — | vector search (HNSW cosine) → GPT-4o-mini → cited answers; rate-limited at 50 queries/user/hour | 🔴 Low | `README.md` | — |
| **Route protection** | — | `proxy.ts` at repo root (Next.js 16 renamed Middleware to Proxy) | 🔴 Low | `README.md` | — |
| **Schema Type** | — | `kpi.schema.json` | 🔴 Low | `README.md` | — |
| **Security** | — | Postgres Row Level Security is the primary access control boundary — all 9 tables have RLS enabled | 🔴 Low | `README.md` | — |
| **Server-only** | — | `dal.ts`, `audit.ts`, `openai.ts`, `ingest.ts`, `env.ts`, `server.ts`, `email.ts` all use `import "s … | 🔴 Low | `README.md` | — |
| **Settings** | — | team member management, role-based access | 🔴 Low | `README.md` | — |
| **Stack** | — | Next.js 16 · React 19 · TypeScript · Supabase (PostgreSQL + pgvector) · OpenAI · Tailwind CSS v4 · R … | 🔴 Low | `README.md` | — |
| **Status** | — | Ready for production launch | 🔴 Low | `README.md` | — |
| **Status + Milestones** | — | what's done, what's next, effort estimates \| | 🔴 Low | `README.md` | — |
| **Step 1** | — | Verify migration status | 🔴 Low | `README.md` | — |
| **Step 2** | — | Apply missing migrations | 🔴 Low | `README.md` | — |
| **Step 3** | — | Verify Vercel environment | 🔴 Low | `README.md` | — |
| **Step 4** | — | Add missing variables (if any) | 🔴 Low | `README.md` | — |
| **Step 5** | — | Follow Stripe checklist | 🔴 Low | `README.md` | — |
| **Step 6** | — | Validate webhook | 🔴 Low | `README.md` | — |
| **Step 7** | — | Run automated tests | 🔴 Low | `README.md` | — |
| **Step 8** | — | Manual tests (browser-based) | 🔴 Low | `README.md` | — |
| **Stripe** | — | https://stripe.com/contact | 🔴 Low | `README.md` | — |
| **stripe CLI** | — | `npm install -g stripe` (optional, for webhook validation) | 🔴 Low | `README.md` | — |
| **Supabase** | — | https://supabase.com/support | 🔴 Low | `README.md` | — |
| **Super Admin** | — | platform-wide organization view | 🔴 Low | `README.md` | — |
| **URL** | — | https://eunoia-ai-os-platform.vercel.app/login | 🔴 Low | `README.md` | — |
| **Usage Tracking** | — | per-event usage with SQL aggregation | 🔴 Low | `README.md` | — |
| **Validation** | — | Zod v4 on all Server Action inputs (use `.issues[0]?.message`, not `.errors`) | 🔴 Low | `README.md` | — |
| **Vercel** | — | https://vercel.com/support | 🔴 Low | `README.md` | — |
| **vercel CLI** | — | `npm i -g vercel` | 🔴 Low | `README.md` | — |
| **Verify webhook URL is exactly `https** | — | //eunoia-ai-os-platform.vercel.app/api/stripe/webhook` | 🔴 Low | `README.md` | — |

## Architecture Context

_🟡 Medium confidence — inferred from architecture docs._

Eunoia AI OS uses a Stripe-based subscription billing system designed for multi-tenant SaaS. This document describes every layer. ---
