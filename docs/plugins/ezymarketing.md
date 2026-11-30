# ezymarketing

Marketing automation — campaigns with participant segments, **a state-machine drip-workflow engine with triggers/delays/exit-policies**, follow-up workflows, on-site advertisements with cost tracking, **conversion attribution with cost-per-acquisition economics**, URL shortener, competitor/industry data center.

- **Marketplace version on core 1.6.1:** `0.3.8` · **Verified:** 2026-11-30 on sandbox (deps ecommerce, ezymail).
- **Method:** dev-first; complete endpoint extraction; entity model from sandbox `information_schema`.

> **Headline:** ezymarketing is not a newsletter tool — it is a full marketing-automation suite. The workflow engine has anchor-time-relative delays, overdue policies, enrollment triggers on arbitrary items/actions, and exit-on-purchase/unsubscribe semantics. The ads subsystem tracks costs per platform with rate histories and conversion attribution with configurable attribution windows — this is budgeted performance marketing, not just email blasts.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Direct enrollment (OQ-011 answered)** | ✅ | `POST /campaign-participant-segments/add`, `/participant-segments/add`, `/workflow-runs/add` — automation-complete enrollment without UI |
| Campaigns full CRUD | ✅ | add (incl. `add-from-mail-template` — template-bootstrapped campaigns), search/suggest, funnel counters on-row (`total_participants, sent/read/open/click/bounce_count`) |
| **Participant segments with script-based fetching** | ✅ schema | `participant_segments.fetch_participants_script` + `run_count` + `GET .../participants-from-script` — **segments can be defined by executable fetch scripts** (dynamic audiences, not just static lists); polymorphic participants (`participant_type/participant_id`) |
| **Workflow engine — state machine** | ✅ schema | `workflow_participants` carries full execution state: `last_run_step_id/order`, `next_step_id`, `next_run_time`, anchor (`anchor_item_type/id`, `anchor_action_type`, `anchor_time`) — per-participant position in the drip sequence |
| Workflow steps — rich scheduling | ✅ schema | `workflow_steps` (25 cols): `step_order`, `delay_value/unit`, **delay relative to another step or to an anchor time** (`delay_relative_to_step_id`, `delay_anchor_time/type`), **overdue policy** + `max_late_value/unit` — what happens when a step fires late |
| Workflow triggers | ✅ schema | `workflow_triggers` (20 cols): `trigger_type`, polymorphic item (`item_type/item_id`) + `action_type` — **enroll when X happens to Y**; `enroll_policy`, `exit_on_unsubscribe`, `exit_on_purchase`, `max_duration` — complete lifecycle semantics |
| Workflow runs — cron-scheduled batch execution | ✅ schema+routes | `workflow_runs` carries `cron_expression`, `max_run_count`, `run_count`, `parameters` — campaigns can run on cron schedules; run participants tracked per-step (`workflow_run_participant_segment_participants.last_run_step_index`) |
| Step execution logs | ✅ schema | `workflow_participant_step_logs` — per-participant per-step `result/message/scheduled_time/run_time` — full execution audit |
| Workflow statistics | ✅ schema+routes | `workflow_statistics` key-value metrics + `GET/PUT .../statistics` + `/statistics/recalculate` |
| **Dual executors** | ✅ routes | separate start/stop/restart control for `marketing-workflow-executor` AND `marketing-follow-up-workflow-executor` — campaign workflows and follow-up workflows run in independent engines |
| **Advertisements with positions + popup** | ✅ routes | `GET /advertisements/positions/{position}` + `/advertisements/popup` — on-site ad serving by placement, popup support; ads carry `tracking_code`, `request_count/click_count` |
| **Cost economics** | ✅ schema+routes | `cost_rates` (time-bounded unit prices per source) + `daily_costs` + `cost-rate-histories` + overview endpoints per campaign/advertisement + total-costs — **full marketing-spend accounting** |
| **Conversion attribution** | ✅ schema | `conversion_events` (14 cols): `conversion_type`, `tracking_code`, `advertisement_id`, `session_id`, `amount/currency` + `conversion_types` with **`attribution_window_days`** — configurable attribution windows, amount-bearing conversions; `POST /conversion-events/add` ingestion API |
| Daily statistics rollup | ✅ schema | `daily_statistics` polymorphic (`source_type/source_id`, `metric`, per campaign/channel/currency) |
| URL shortener | ✅ routes+schema | `shorted_urls` with source attribution (`from_source_type/id`) — campaign link tracking |
| Data center | ✅ routes | `GET /data-center/competitors` `/industries` — reference data for competitive analysis |
| Scale | measured | 89 API routes, 140 total route lines, 19 tables / 286 columns |

### What ezymarketing does NOT do / gaps

| Gap | Status |
|---|---|
| Mail delivery itself | ❌ — delegates to ezymail (composition) |
| Workflow handler catalog | 🫙 | `GET /workflow-handlers/{handlerName}/parameters-template` implies a pluggable handler registry — the list of built-in handlers (send-mail? send-oa-message? wait? condition?) unextracted ❓ OQ candidate |
| A/B testing | ❌ no evidence in schema/routes |
| Script sandboxing for segment fetch scripts | ❓ security-relevant — what language/sandbox? unextracted |

---

## Complete endpoint inventory — 89 API routes

Grouped (all under `/ezymarketing/api/v1/`):

### Campaigns + enrollment (21)

`GET/POST /campaigns` `[/add]` `[/add-from-mail-template]` `/search` `/suggest` · `GET/PUT/DELETE /campaigns/{id}` · segment linkage: `GET/POST /campaign-participant-segments` `[/add]` `/search` `/suggest` · `GET/PUT/DELETE .../{id}` · segments proper: `GET/POST /participant-segments` `[/add]` `/search` `/suggest` · `GET/PUT/DELETE .../{id}` · `GET .../participants-from-script` · `DELETE .../participants/{participantId}`

### Workflows (26)

`GET/POST /workflows` `[/add]` · `GET/PUT/DELETE /workflows/{id}` · steps: `GET/POST /workflow-steps` `[/add]` `/search` `/suggest` · `GET/PUT/DELETE .../{stepId}` · runs: `GET/POST /workflow-runs` `[/add]` · `GET/PUT/DELETE .../{runId}` · handler metadata: `GET /workflow-handlers/{handlerName}/parameters-template` · follow-up workflows: `POST /follow-up-workflows/add` · `GET/PUT/DELETE .../{id}` + `GET .../participants` `/statistics` · `PUT .../statistics/recalculate` `/status`

### Executor control (7)

`PUT /settings` · `PUT /settings/marketing-workflow-executor/start|stop|restart` · `PUT /settings/marketing-follow-up-workflow-executor/start|stop|restart`

### Advertisements (15)

`GET/POST /advertisements` `[/add]` · `PUT/DELETE .../{id}` + activate/deactivate · `GET /advertisements/popup` `/positions/{position}` `/settings` · costs: `GET/PUT .../costs` `DELETE .../costs/{costId}` `PUT .../cost-rates` · platform stats: `GET/PUT .../platform-statistics` `DELETE .../{statisticId}` · `GET /advertisement-contracts/suggest`

### Marketing economics (8)

`GET /marketing-costs` `[/overview]` `/conversions` `/cost-rate-histories` · `GET .../campaigns/total-costs` `/campaigns/{campaignId}/overview` `/advertisements/{advertisementId}/overview` · `PUT /marketing-costs` · `POST /conversion-events/add`

### Utility (12)

`GET/POST /shorted-urls` `[/add]` · `PUT/DELETE .../{id}` · `GET /data-center/competitors` `/industries` + admin UI pages + static assets (51 non-API route lines total: campaign/workflow/ad management UIs)

---

## Entity model — 19 tables (286 cols)

**Campaign core:** `campaigns` (25 — funnel counters inline) ← `campaign_participant_segments` (24 — per-segment funnel: sent/read/open/click/bounce/subscribe/register counts + priority) → `participant_segments` (15 — with `fetch_participants_script`) → `participant_segment_participants` (12 — polymorphic membership).

**Workflow engine (7 tables):** `workflows` → `workflow_steps` (ordered, anchor-relative delays) + `workflow_triggers` (enrollment semantics) · execution: `workflow_runs` (cron) + `workflow_participants` (state machine position) + `workflow_run_participant_segment_participants` + `workflow_participant_step_logs` (audit) + `workflow_statistics`.

**Ads + economics (6 tables):** `advertisements` (16 — `campaign_id`, `contract_id`, channel, position, counters) · `cost_rates` (time-bounded pricing per source) · `daily_costs` · `daily_statistics` · `conversion_events` + `conversion_types` (with attribution windows) — the ROI chain: cost tables × conversion tables = acquisition economics per campaign/channel.

**Utility:** `shorted_urls` (11 — polymorphic source attribution).

**Relationships:** campaigns←→segments many-to-many through campaign_participant_segments (which carries the per-link funnel stats); workflow participants are polymorphic (`participant_type/id` — users, customers, or entities); conversion events link backward to advertisements via `tracking_code`/`advertisement_id`. Platform-standard logical references.

## Integration surfaces

- **Executor control APIs** — both engines externally controllable (start/stop/restart): automation can quiesce marketing before maintenance.
- **Conversion ingestion API** — `POST /conversion-events/add`: any system (ecommerce checkout, external POS) can report conversions into the attribution model.
- **Workflow handler registry** — pluggable step handlers with parameter templates; custom plugins can presumably register new step types (the composition point for ezyoa-ZNS steps etc.) ❓ mechanism unextracted.
- **Script-defined segments** — `fetch_participants_script` + `/participants-from-script`: dynamic audience definitions; composition power + security question.

## Composable behaviors

- **Depends on** ezymail (delivery) + ecommerce (conversion sources, participant identities).
- **ezycrm complement**: ezycrm owns customer master + RFM portraits; ezymarketing consumes segments of those customers for campaigns. The portrait `segment` column and marketing `participant_segments` are different granularity — CRM segmentation is analytical, marketing segmentation is operational.
- **ezyoa composition**: marketing mails go through ezymail; a ZNS step type via the workflow-handler registry is the obvious composition (unverified — the handler catalog is the key missing piece).
- The follow-up-workflow engine + ezypayment subscription appenders = the renewal-reminder chain architecture (OQ-4's missing link candidates).

## Known gaps

- **Workflow handler catalog** — what step types exist out of the box (the make-or-break composition question) ❓ OQ candidate.
- Segment fetch script language/sandboxing ❓.
- Conversion event auth (who may post conversions — the endpoint's trust model) ❓.
- Executor default state (running or stopped after install?) — check data-appenders — cheap probe, unverified ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 89 API routes + 51 UI/asset lines (inventory above).
2. Schema extraction: 19 tables / 286 columns — workflow state machine, cost economics, attribution windows confirmed in column detail.
3. Dual executor control routes verified present.
4. `add-from-mail-template`, script-based segments, cron-expression workflow runs verified in schema/routes.

[Back to the plugin index](README.md)
