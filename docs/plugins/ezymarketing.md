# ezymarketing

Marketing automation: campaigns, follow-up workflows, participant segments, advertisements, cost tracking, shortened links.

- **Marketplace version on core 1.6.1:** `0.3.8` · **Verified:** 2026-11-30 on sandbox (deps ecommerce, ezyarticle, ezymail, ezysupport — all active).
- **Method:** dev-first; runtime routes + API probes.

> **Headline answer (OQ-010): direct enrollment into marketing automation EXISTS as an API.** `POST /ezymarketing/api/v1/campaign-participant-segments/add` and `POST /ezymarketing/api/v1/participant-segments/add` plus `POST /ezymarketing/api/v1/workflow-runs/add` are registered admin routes. External systems can enroll participants and trigger workflow runs directly — no event-only indirection required. Additionally `GET /participant-segments/{id}/participants-from-script` suggests script-defined dynamic segments.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Campaigns full CRUD + search/suggest | ✅ routes + list probe 200 | `POST/GET/PUT/DELETE /campaigns`; `POST /campaigns/add-from-mail-template` — campaigns bootstrap from ezymail templates |
| **Follow-up workflows** (drip automation) | ✅ | full CRUD at `/follow-up-workflows` + `/{id}/participants`, `/{id}/statistics` + `/statistics/recalculate`, `PUT /{id}/status` |
| **Workflow engine with steps+handlers** | ✅ | `/workflows` + `/workflow-steps` CRUD; `GET /workflow-handlers/{handlerName}/parameters-template` — handler-parameterized steps (probe of `send_email` handler → `200 {}` meaning the handler exists but needs no static params or uses dynamic ones) |
| **Workflow runs (execution instances)** | ✅ | `POST /workflow-runs/add` — **direct execution trigger**; `GET/PUT/DELETE /workflow-runs/{runId}` |
| **Participant segments** | ✅ | `/participant-segments` CRUD + `/{segmentId}/participants/{participantId}` add/remove; `/participants-from-script` — script-driven dynamic segments |
| **Campaign-participant linking** | ✅ | `/campaign-participant-segments` CRUD — campaigns target segments |
| **Executor control APIs** | ✅ | `PUT /settings/marketing-workflow-executor/{start,stop,restart}` and `/marketing-follow-up-workflow-executor/{start,stop,restart}` — automation processors are controllable at runtime (same appender pattern as ezypayment — likely off by default, verify before relying) |
| Marketing cost tracking | ✅ | `/marketing-costs/campaigns/{campaignId}/overview`, `/campaigns/total-costs` |
| Advertisements + shortened links | 🫙 | documented in original artifact scan; not re-probed this pass |
| Scale | measured | 85 admin API routes, 125 total admin routes, 19 tables |

## Entity model

19 `ezymarketing_*` tables verified present (exact per-table extraction deferred — use the verification-playbook information_schema procedure when composing against these). Key clusters from migration names: campaigns, workflows, workflow-steps, workflow-runs, participant-segments, participants, advertisements, marketing-costs, shortened-links.

## Integration surfaces

- **Admin APIs:** 85 routes under `/ezymarketing/api/v1/` — full automation control: define campaigns/workflows/segments, enroll participants, trigger runs, control executors, read statistics.
- **Settings keys:** executor state keys (`marketing-workflow-executor`, `marketing-follow-up-workflow-executor`) — same persistence pattern as ezypayment appenders.
- **Composable:** consumes ezymail templates (campaign bootstrap), ezysupport contact data, ecommerce customers; the natural target of payment/order events for post-purchase automation.

## Known gaps + open questions

- Executor default state (on/off) not yet probed — same check as ezypayment appenders needed before relying on automation firing (quick check: `GET /api/v1/settings/data-appenders` for `marketing*` entries).
- Exact workflow-handler catalog (which handler names exist beyond `send_email`) — the parameters-template endpoint implies a registry; enumeration method unknown.
- Segment-script language/sandbox — `participants-from-script` implies server-side scripting of segments (likely the same Rhino mechanism as graphql fetchers — unverified).

## Evidence log — 2026-11-30

1. Route inventory: 85 admin API routes extracted from live admin-server.log (families: campaigns, follow-up-workflows, workflows, workflow-steps, workflow-runs, participant-segments, campaign-participant-segments, marketing-costs, executor control).
2. Probes with admin bearer: `GET /participant-segments` → 200 pagination envelope; `GET /workflow-handlers/send_email/parameters-template` → `200 {}` (handler exists).
3. Tables: 19 `ezymarketing_*` in information_schema.

[Back to the plugin index](README.md)
