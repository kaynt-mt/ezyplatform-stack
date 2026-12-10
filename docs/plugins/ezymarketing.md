# ezymarketing

Marketing automation — campaigns, static/dynamic participant segments, drip/follow-up workflow engines, mail-step handlers, on-site advertisements, cost/charge accounting, conversion attribution, URL shortener, and competitor/industry reference data.

- **Marketplace version analyzed:** `0.3.8` on core `1.6.3` · artifact sha256 `512fd843695959b2c70d487b7f1d9fdee1c3c3f7c79467c199ba5ef786da3a64`.
- **Evidence status:** artifact + bounded isolated-runtime cross-check, 2026-12-10. Detailed evidence: [../research/ezymarketing-deep-dive-2026-12-10.md](../research/ezymarketing-deep-dive-2026-12-10.md).

> **Production posture:** unsafe for production-like marketing automation use without strict role separation and compensating controls. In particular, dynamic participant segments are a verified arbitrary JPQL read channel, workflow scripts reach server-side JavaScript infrastructure, short URLs accept unsafe schemes/statuses, and attribution/mail automation depends on fragile cross-plugin background workers.

## What it is

Ezymarketing is not just a newsletter tool. It combines:

- campaign and participant-segment management;
- cron/batch campaign workflow runs;
- trigger-driven follow-up workflows for registration, item actions, abandoned carts and purchases;
- mail steps through ezymail, including new-post digests and product-rating solicitations;
- ads by position/popup with click/impression costs and contract charges;
- conversion ingestion and multi-touch attribution;
- short URLs with source attribution;
- marketing-cost and ROI reporting.

Exact route inventory in the deep dive: **85 unique admin API method+URI routes**, **35 admin view routes**, and **9 web routes** including the `/s/{uri}` short-url alias. The older “89 API routes” corpus count is superseded.

## Critical security boundaries

| Boundary | Current verdict |
|---|---|
| Dynamic participant segments | **Critical.** `fetchParticipantsScript` is not JavaScript; it is SQL/JPQL-like query text passed verbatim to JPA `createQuery(...).getResultList()`. Runtime confirmed arbitrary field-read capability with benign length-only probes against `User.password`/`User.activationKey`. Mutation statements are rejected, so this is a read/exfiltration channel, not a write channel. The read endpoint also lacks the common page-size cap on `limit`. Restrict `campaigns_management` as database-read-equivalent until upstream constrains it; the workflow executor also executes stored scripts, so revoking access alone does not neutralize existing segments |
| Workflow JavaScript | **Critical/high.** `java_script_worflow_handler` (misspelled upstream) executes step scripts through core `AdminJavascriptService.execute(String,Map)`. Existing core evidence verifies unsandboxed Rhino with Java/bean access. Ezymarketing runtime confirmed scripts are saved without parse validation; end-to-end execution remains untested in this plugin |
| Shorted URLs | **High.** Creation validates only presence of `actualUrl`/`status`, not URL scheme or status vocabulary. Runtime stored `javascript:alert(1)` and `/shorted/{uri}` returned it verbatim as a `302 Location`; a bogus-status row also redirected. External redirects are intrinsic to a shortener, but unsafe schemes are defects; runtime proved only that an unrecognized status still redirects, not a valid INACTIVATED row |
| Delayed redirect mode | **Conditional SSRF risk.** Non-immediate mode server-side fetches the stored target through ezyarticle `Jsoup.connect` metadata extraction (3s timeout, follows redirects) and renders extracted metadata. Default mode is immediate; runtime verification remains open |
| Admin stored XSS | **Artifact-confirmed surface.** 0.3.8 fixed delete-modal escaping, but campaign/workflow list JavaScript still interpolates raw names/display names into HTML strings inserted with `.html(...)`. Browser exploit execution was not runtime-tested |

## Validation and runtime facts

Positive controls are real but narrow:

- admin APIs are authenticated; anonymous admin probes return 401;
- conversion ingestion derives `userId` server-side, validates activated `ON_SITE` conversion types, embeds user id in event keys, and has `UNIQUE KEY key_event_key`;
- exact replay of a conversion returns the same id without duplicate rows;
- invalid conversion types are rejected.

Major validation defects:

- campaign `type`/`status` accept and persist bogus values despite exact enums;
- workflow `type` accepts bogus values;
- negative campaign start/end times return success but silently become `NULL`;
- empty campaign/step bodies and invalid step enum values become bare 500 persistence errors rather than clean 400s;
- bogus/unrecognized short-url statuses persist and still redirect; whether genuinely INACTIVATED rows are blocked is untested;
- anonymous conversion submission does not create rows but errors as bare 500 rather than clean 401; exact failure layer unresolved.

## Conversion and attribution trust model

The public conversion endpoint does **not** let the caller choose `userId` — that part is sound. The remaining problem is tracking-code trust: `AdminMarketingConversionEventAppender` resolves a client-supplied `trackingCode` directly to an advertisement before falling back to user/IP session attribution. Nothing proves the submitter owned or legitimately received that tracking code. Any authenticated user can therefore distort conversion statistics for arbitrary known/guessed ad tracking codes.

Do not generalize those public-endpoint controls to the internal `ezymarketing_add_conversion_event` system-event contract: that trusted path accepts supplied user id, amount, currency, timestamp and exact event key and is intended only for trusted server/plugin callers. Whether external system-event bridges can reach it depends on whitelist configuration and remains open.

ERP integration is real but operational, not statutory accounting proof: ezymarketing registers an `ADVERTISING` contract type, validates charge sources, submits deterministic-key click/impression charges to ezyerp, mirrors BUY charge-added events into daily marketing costs, and suspends/resumes ads on contract status changes. ERP-side batch insertion dedupes existing charge keys, but marketing daily-cost mirroring does not independently dedupe by charge key, so reconcile ERP charges and marketing cost reports before relying on either.

The internal `create_shorted_url` system event is similarly trust-sensitive: it creates ACTIVATED short URLs from supplied actual URLs and returns public `/s/{uri}` links. Treat both system events as trusted-server-only contracts until bridge exposure is verified.

Two artifact-only advertising hazards matter before production use: direct click URLs fetch ads by id without checking lifecycle status, so deactivated ads may still redirect/track; and sell-contract currency mismatch is treated as handled without either an ERP charge or fallback daily cost, causing silent cost loss.

Order attribution additionally depends on ezyrating journey progress. `AdminMarketingAdvertisementOrderAppender` consumes ecommerce order histories only up to `ezyrating_journey_orders_appender_page_token`; if ezyrating is absent/off/behind, marketing attribution stalls. Multi-touch paid-order attribution uses first/last/linear/assist metrics and divides linear amount with scale 4 `HALF_UP`; non-default-currency amounts are zeroed rather than converted.

## Workflow operations

Two custom executors exist, separate from normal data appenders:

- `marketing-workflow-executor`;
- `marketing-follow-up-workflow-executor`.

Both are off unless explicitly enabled through settings. Runtime confirmed start/stop generally respond, but `marketing-workflow-executor/restart` once produced no response within 8 seconds. Treat restart as an operational hazard and probe only in a sandbox with timeouts/thread dumps.

Campaign workflow execution has additional artifact-only ordering hazards: immediate no-delay steps invoke handlers before the last-run-step guard, so duplicate side effects are possible under pagination/retry/repeated scans; and handler exceptions are not isolated per participant, so one failure can abort the rest of a run batch. Runtime execution was not verified.

Follow-up enrollment scans trigger events in batches. Per-event enrollment exceptions are caught, but the trigger cursor still advances to the last scanned event, so transient failures can permanently skip enrollment. There is no dead-letter/retry state.

Trigger vocabulary is exact: post actions, product actions, registration, abandoned cart and purchase. `PURCHASED` includes both `UNPAID` and `PAID` order-history rows, so do not interpret the trigger name as paid-only.

Unsubscribe handling is conditional: when `exitOnUnsubscribe=true`, the executor checks ezymail suppression before each due step and exits the participant instead of sending. This is not proof of global suppression for workflows configured with the flag false or for other ezymail send paths.

## Automation default state

No ezymarketing data appender overrides `defaultStarted`; custom executor settings are absent/false on fresh install. This is a safe privacy/egress default, but it means a configured campaign can be completely inert until operators enable:

- index appenders;
- mail sent/read/click/unsubscribe incrementers;
- advertisement session/order/conversion/cost appenders;
- both workflow executors.

## Schema and migration boundary

19 plugin-owned tables / 286 columns, 15 unique keys, zero foreign keys. Runtime fresh-install inventory matched those 19 tables.

Migration risk is broader than most plugins:

- `alter-tables-2.sql` drops legacy per-IP ad tables and columns; raw historical rows are irrecoverable once executed;
- `alter-tables-100.sql` mutates indexes on ezyrating tables, ecommerce order tables and core `ezy_data_meta`;
- no rollback/down scripts exist;
- migration files are unchanged 0.3.7→0.3.8, so these hazards are not new in the latest patch, but they matter for older upgrades;
- the filename-keyed migration mechanism means edited old files may not rerun on existing installs.

`module.properties` declares `ecommerce,ezyarticle,ezymail,ezysupport`, yet artifact bytecode, compile metadata and SQL hard-require ezyrating. Whether a minimal marketplace install auto-installs ezyrating or fails is unresolved.

## Release delta 0.3.7 → 0.3.8

- zero `.class` differences in sdk/admin/web jars;
- zero SQL differences;
- four detail templates hardened delete-confirmation interpolation using `data-*` + `encodeURIComponent`;
- compile dependency metadata versions bumped.

This is a partial template-XSS hardening release, not a behavior or migration release. The list-rendering injection surface remains.

## Workflow handler catalog

Verified built-ins:

| Handler | Purpose |
|---|---|
| `send_email_to_one_user` | render/send a configured mail template to one participant |
| `send_new_post_email_to_one_user` | digest new ezyarticle posts with per-participant last-notified tracking |
| `send_product_rating_email_to_one_user` | send product-review solicitation linked to ezyrating |
| `java_script_worflow_handler` *(sic)* | arbitrary server-side JavaScript escape hatch through core script service |

The parameters-template endpoint returns `{}` for unknown handler names rather than a useful error.

## Corrected operating recipe notes

- There is no direct follow-up enrollment endpoint; enrollment is trigger/event-driven.
- `enrollFromTime` is epoch milliseconds. Pre-existing users are excluded unless it is backdated; new registrations can enroll within seconds once the executor is running.
- “workflow step succeeded” is not proof of mail delivery. Inspect ezymail delivery status/provider state separately.
- ezymail's sandbox delivery service is a blackhole; `SENT` there does not mean inbox delivery.

## What remains unverified

- end-to-end workflow JavaScript execution through a real enrolled participant;
- unsubscribe enforcement in a full mail/send rehearsal;
- ad serving, click aggregation, contract charging and impression charging end to end;
- delayed-mode server-side metadata-fetch behavior and browser impact of unsafe redirect schemes;
- minimal-install behavior when ezyrating is absent;
- migration behavior on a real old-version upgraded database;
- consent, retention, suppression and legal/compliance posture.

[Back to the plugin index](README.md)
