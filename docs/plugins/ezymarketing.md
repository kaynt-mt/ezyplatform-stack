# ezymarketing

Marketing automation — campaigns with participant segments, **a state-machine drip-workflow engine with triggers/delays/exit-policies**, follow-up workflows, on-site advertisements with cost tracking, **conversion attribution with cost-per-acquisition economics**, URL shortener, competitor/industry data center.

- **Marketplace version on core 1.6.1:** `0.3.8` · **Verified:** 2026-11-30 on sandbox (deps ecommerce, ezymail).
- **Method:** dev-first; complete endpoint extraction; entity model from sandbox `information_schema`.

> **Headline:** ezymarketing is not a newsletter tool — it is a full marketing-automation suite. The workflow engine has anchor-time-relative delays, overdue policies, enrollment triggers on arbitrary items/actions, and exit-on-purchase/unsubscribe semantics. The ads subsystem tracks costs per platform with rate histories and conversion attribution with configurable attribution windows — this is budgeted performance marketing, not just email blasts.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Direct enrollment (OQ-011 corrected)** | ⚠️ | `POST /campaign-participant-segments/add`, `/participant-segments/add` exist for the campaign/segment path. **Correction (verified 2026-11-30):** there is **no direct-enrollment endpoint for follow-up workflows** — enrollment there is trigger/event-driven only. A `workflow-runs/add` enrollment shortcut previously cited here is a fabrication: that route does not exist (probing returns the HTML error page). For follow-up drips, participants enroll when the trigger fires — see the execution-validated section below |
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
| Workflow handler catalog | ✅ **catalogued 2026-11-30** | 4 built-in handlers verified live — see "Workflow handler catalog" section below |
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
- **Workflow handler registry** — pluggable step handlers, catalogued below; custom plugins can register new step types through the `WorkflowHandlerParametersTemplateFetcher` mechanism — confirmed extension point.
- **Script-defined segments** — `fetch_participants_script` + `/participants-from-script`: dynamic audience definitions; composition power + security question.

## Composable behaviors

- **Depends on** ezymail (delivery) + ecommerce (conversion sources, participant identities).
- **ezycrm complement**: ezycrm owns customer master + RFM portraits; ezymarketing consumes segments of those customers for campaigns. The portrait `segment` column and marketing `participant_segments` are different granularity — CRM segmentation is analytical, marketing segmentation is operational.
- **ezyoa composition**: marketing mails go through ezymail; **no built-in ZNS step type exists** (catalog below) — ZNS composition requires the `java_script_worflow_handler` calling ezyoa's API or a custom plugin registering a dedicated handler.
- The follow-up-workflow engine + ezypayment subscription appenders = the renewal-reminder chain architecture (OQ-004's missing link candidates).

## Workflow handler catalog — verified 2026-11-30

`GET /ezymarketing/api/v1/workflow-handlers/{name}/parameters-template` returns each handler's parameter schema live. **4 built-in handlers** (bytecode + endpoint-verified):

| Handler name | Parameters template | What it does (bytecode-verified) |
|---|---|---|
| `send_email_to_one_user` | `{"mailTemplateName":""}` | Resolves user from participant, renders campaign mail template, sends via `AdminMailDeliver` — the generic email step |
| `send_new_post_email_to_one_user` | `{"mailTemplateName":"","parentPostSlug":"","postTypes":"","postPublishedAtGte":""}` | **New-content digest**: finds posts newer than `postPublishedAtGte` under `parentPostSlug`/`postTypes`, tracks `segment_last_notified_post_id` in data-meta so each participant gets only unnotified posts — a stateful newsletter step |
| `send_product_rating_email_to_one_user` | `{"productCode":"","mailTemplateName":"user_product_rating"}` | **ezyrating composition**: builds `/ezyrating/user-ratings/products/{product}?fromUserUuid=...` rating link with user attribution, sends review-request mail — post-purchase review solicitation |
| `java_script_worflow_handler` *(sic — misspelled upstream)* | `{}` | **Escape hatch**: executes arbitrary JavaScript through `AdminJavascriptService` — the custom-logic step for anything the built-ins don't cover (and the sandboxing question, OQ-19, applies here directly) |

**Structural facts:** every handler receives `campaignParticipantSegmentId`, `participantType`, `participant`, `locale` + custom `parameters`; handlers validate `mailTemplateName is empty` / `participant is invalid` and write workflow-run state. **Endpoint returns `{}` for unknown names instead of 404** — discovery-by-probing is impossible, this catalog is the authoritative list absent upstream docs.

**What's absent:** no wait/condition/branch step types as separate handlers (delays are the state machine's anchor-relative mechanism, not handler steps); **no ZNS/OA-message handler** — a ZNS step requires either the javascript handler calling ezyoa's API or a custom plugin registering a handler (the registry IS pluggable via `WorkflowHandlerParametersTemplateFetcher`, so custom step types are a supported extension point).

## Execution-validated follow-up drip recipe (verified live 2026-11-30)

A blind executor built a real 2-step drip campaign end-to-end. The state machine genuinely ran:
trigger-driven enrollment → step 1 executed → participants waited exactly `delay_value` → step 2
executed → `COMPLETED`. This is the corrected recipe, including the traps the docs previously got
wrong or omitted. **Each correction was hit as a real failure.**

### Executor vs appender — they are NOT the same control plane

The two workflow executors (`marketing-workflow-executor`, `marketing-follow-up-workflow-executor`)
are **NOT data-appenders** — they do not appear in `GET /api/v1/settings/data-appenders` at all.
They are a separate control plane, started via:
```
PUT /ezymarketing/api/v1/settings/marketing-follow-up-workflow-executor/start   → 204
```
Persisted as `ezy_settings.ezymarketing_marketing_follow_up_workflow_executor=true`. **Both
executors are OFF by default on a fresh install** — nothing in the corpus or UI warns you that a
follow-up workflow silently does nothing until you start the executor. For a FOLLOW_UP drip, the
`marketing-follow-up-workflow-executor` is the processor that does trigger-scanning, enrollment,
step execution, and statistics-writing.

### The corrected drip sequence

```
1. Create the mail template (ezymail):
   POST /ezymail/api/v1/templates/add-or-update
   {"templateName":"drip_welcome","titleTemplate":"...","contentTemplate":"... ${toEmail} ...",
    "contentType":"HTML","status":"COMPLETED"} → 200 {"templateId":N}
   (retrieve via GET /ezymail/api/v1/template-by-name/drip_welcome — NOT /templates/template-by-name,
    which returns the HTML error page trap)
2. Create the follow-up workflow WITH trigger + steps in one body:
   POST /ezymarketing/api/v1/follow-up-workflows/add
   {..., "trigger":{"triggerType":"USER_REGISTER","enrollFromTime":<epoch-millis>,
     "enrollPolicy":"ONCE_PER_USER","exitOnUnsubscribe":true,"maxDurationValue":30,"maxDurationUnit":"DAYS"},
    "steps":[{"handlerName":"send_email_to_one_user","delayValue":0,"delayUnit":"MINUTES",
     "delayAnchorType":"PARTICIPANT_ANCHOR_TIME","parameters":{"mailTemplateName":"drip_welcome"}}, ...]}
   → 200 {"addedId":N}
3. START the follow-up executor (step above) — nothing runs until you do.
4. Participants enroll when the trigger fires; steps execute on the configured delays.
```

### Corrections + traps (each verified by a real failure)

- **`enrollFromTime` is the make-or-break detail.** It is epoch-**milliseconds**. If omitted or `0`
  it defaults to **now**, which means the trigger only enrolls users who register *after* that
  moment — pre-existing users are silently never enrolled. To enroll existing users you must set it
  into the past. Enrollment requires `anchorTime >= enrollFromTime`.
- **A follow-up USER_REGISTER drip only enrolls users who register after `enrollFromTime`.** It is
  not a tool for enrolling your existing user base — the scan picks up registrations by
  `id > last_scanned_id` using `created_at` as anchor.
- **But enrollment of NEW registrations is effectively real-time once the executor is genuinely
  running.** Verified 2026-12-01 by adversarial reproduction (3 independent trials, zero
  manipulation): a freshly registered user is enrolled as a workflow participant within **1-2
  seconds** of creation (`AdminEzyMarketingFollowUpWorkflowExecutor` is a tight polling scan loop
  keyed on `lastScannedId`). This corrects the earlier belief that enrollment always required
  backdating/DB manipulation — manipulation is only needed to enroll *pre-existing* users, not new
  registrations. Note the executor is a **separate control plane** from the data-appenders (start it
  via its own endpoint, not the appenders list).
- **Validation constraints:** `delayAnchorType` accepts ONLY `PARTICIPANT_ANCHOR_TIME` /
  `PREVIOUS_STEP`; `delayUnit` accepts ONLY `MINUTES`/`HOURS`/`DAYS`/`WEEKS`; `overduePolicy` must be
  `RUN` or `SKIP_IF_LATE`.
- **"send mail successfully" ≠ delivered.** The step log reports success because the send is async —
  actual delivery can still fail (`SEND_ERROR`) on a separate thread. Always check
  `ezymail_mails.status` for the real outcome.
- **Mail-template variable syntax is flat-only:** `${toEmail}` renders; nested `${user.email}`
  renders empty.

### The mail case-sensitivity defect (cost the most time — undocumented anywhere)

`PUT /ezymail/api/v1/settings/mail-delivery-services/{code}/set-as-default` writes the `{code}`
path segment **verbatim** into `ezy_settings.ezymail_default_delivery_service`. But
`SandboxMailDeliveryService.getCode()` returns uppercase **`SANDBOX`** and the delivery manager
keys its lookup map by `getCode()` **case-sensitively**. So `set-as-default/sandbox` (lowercase)
stores `sandbox`, and at send time delivery fails with
`java.lang.IllegalStateException: mail delivery service with name: sandbox not found` — even though
the service IS configured. **Fix: set the default using the uppercase path `SANDBOX`.** Symptom in
DB: `ezymail_mails.status=SEND_ERROR` while the workflow step log says "send mail successfully".

### `SANDBOX` is a blackhole — SENT does not mean delivered

The `SANDBOX` delivery service is a dev/null provider: mails are logged `SENT` but **discarded, never
delivered to any inbox**. This is correct for a disposable test instance. For real delivery you must
configure a real provider (Gmail/SMTP) in ezymail. Treat `status=SENT` as "handed to the configured
delivery service without error", and know what that service is before drawing conclusions.

## Known gaps

- ~~Workflow handler catalog~~ — **resolved 2026-11-30**, catalogued above.
- Segment fetch script language/sandboxing ❓.
- Conversion event auth (who may post conversions — the endpoint's trust model) ❓.
- Executor default state (running or stopped after install?) — check data-appenders — cheap probe, unverified ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 89 API routes + 51 UI/asset lines (inventory above).
2. Schema extraction: 19 tables / 286 columns — workflow state machine, cost economics, attribution windows confirmed in column detail.
3. Dual executor control routes verified present.
4. `add-from-mail-template`, script-based segments, cron-expression workflow runs verified in schema/routes.

[Back to the plugin index](README.md)
