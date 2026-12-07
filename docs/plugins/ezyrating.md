# ezyrating

User reviews/ratings plus a full customer-journey analytics layer — despite the name, closer to an embedded behavior-analytics platform than a rating plugin.

- **Marketplace version on core 1.6.1:** `0.4.6` (admin+web lanes) · **Verified:** 2026-11-30 on sandbox (deps ezyarticle, ecommerce, ezymail).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md) — runtime route inventory plus table verification; no behavior events were generated or analyzed. Earlier artifact scan (401 top-level admin-lane classes — the largest admin-lane class count among group-4 plugins) folded in where marked.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Customer journeys** | ✅ routes | **15 admin API routes — the largest family.** Journey analytics: the table inventory (`daily_journey_paths`, `daily_journey_links`, `daily_journey_touchpoint_nodes`, `daily_journey_touchpoints`, `monthly_journey_touchpoints`) shows a **touchpoint-graph model of visitor behavior with daily and monthly aggregation** — journey mapping infrastructure rarely seen outside dedicated analytics products |
| **Statistics subsystem** | ✅ routes | 10 admin API routes + admin dashboard screen — pre-aggregated analytics: `daily_statistics`, `daily_item_statistics`, `daily_visitors`, `daily_hourly_visits/searches/touchpoints`, `active_visitors`, `realtime_snapshots` — **hourly/daily rollup tables plus realtime capture** |
| User-item ratings | ✅ routes | 3+2 admin API routes + web-lane user-facing surface (`/ezyrating/user-ratings`, per-product `user-ratings/products/{productCode}`, `stars.html` fragment for embedding) — classic star-rating CRUD with histories; **Excel import** route (`import-user-item-ratings-from-excel`) for bulk-loading external ratings |
| User-item actions | ✅ routes | web-lane `POST /ezyrating/api/v1/user-item-actions/add` — the behavior-event ingestion point; `user_item_actions` + `user_item_action_histories` tables record typed user actions against items |
| Visitor/session tracking | ✅ measured | `visitors`, `visitor_sessions`, `visitor_session_steps`, `daily_funnel_visitors` tables — **session-step granularity plus funnel-shaped aggregation**, i.e. conversion-funnel analytics |
| Analyzer/appender machinery | ✅ verified default-off | notable packages `admin.analyzer`, `admin.appender` — background aggregation appenders roll raw events into the daily/hourly tables. **All 22 ezyrating appenders OFF by default** (census 2026-11-30, OQ-26, maintenance-playbook §1b) — 13 were started manually in the pipeline-verification pass below, which is exactly how the pipeline was proven |
| Scale | measured | **35 admin API routes, 23 tables — the heaviest data footprint of any verified plugin after ecommerce** — reflecting genuine analytics infrastructure, not CRUD sprawl |

## Entity model — 23 tables / 258 columns (verified 2026-11-30)

**Ratings cluster:**
- `user_item_ratings` (13) — individual ratings: polymorphic item (`item_type/item_id`) + `rating_type` + `point` + **`feedback_post_id`** (a rating can carry a CMS-backed review post — ratings and reviews unified) + `original_feedback_url` (external-source import provenance) + `issue_date`.
- `user_item_rating_histories` — audit with `old_point/new_point` + `feedback_post_history_id`.
- `item_ratings` (9) — item-level aggregates: `total_point/total_rating_count/average_point` per `rating_type`.

**Actions cluster:**
- `user_item_actions` (11) + `user_item_action_histories` (20 — with **`previous_id` chaining** — action histories form linked sequences, plus `from_source_name`, `trigger_name/trigger_action`) — typed behavior events with full provenance.
- `item_actions` (9) — item-level aggregates (`total_action_count/time`).

**Visitors/sessions cluster:**
- `visitor_sessions` (**26 cols**) — the session record: polymorphic visitor (`visitor_type/visitor_value`), `user_id` linkage when authenticated, **`source_node/source_detail` + `landing_node` + `stage_path` + `reached_nodes` + `outcome`** — **sessions carry their entire journey structure** — plus device/geo fields.
- `visitor_session_steps` (14) — step-level detail: `step_index`, `node`, polymorphic item, **`duration` + `max_scroll_percent`** — engagement depth measured per step, not just pageviews.
- `visitors` / `active_visitors` — identity + realtime-presence tables.
- `realtime_snapshots` (4) — `snapshot_time`, `active_users`, `active_ips` — realtime ops visibility.

**Aggregated analytics cluster — the attribution engine:**
- **`daily_journey_touchpoints` (22 cols)** — per-touchpoint-per-day: `session_count, entry_count, assist_count, last_count` — **entry/assist/last is the classic attribution decomposition** (which touchpoints start journeys, which assist, which close).
- **`daily_journey_touchpoint_nodes` (11)** — node-level: **`first_touch_revenue, linear_revenue, last_touch_revenue`** — **three attribution models computed side by side**: first-touch, linear, last-touch revenue attribution. This is genuine multi-touch attribution infrastructure, the feature GA4 charges a learning curve for.
- `daily_journey_paths` (11) — full-path analysis: `path` + `outcome` + `session_count` + `converted_count` + **`revenue`** per path.
- `daily_journey_links` (10) — transition graph edges (`from_node`→`to_node`, session/converted counts).
- `daily_hourly_touchpoints` (14) — hourly granularity with `view_count/total_duration/total_scroll_percent`.
- `daily_hourly_visits` (11) / `daily_hourly_searches` (9 — **`known_result_count` vs `empty_result_count` per keyword** — search-quality analytics: which keywords fail!) / `daily_visitors` / `daily_funnel_visitors` / `daily_statistics` / `daily_item_statistics` — the rollup pipeline.
- `monthly_journey_touchpoints` (22) — long-window aggregation.

**What this means:** ezyrating is a self-hosted, first-party alternative to Google Analytics' attribution modeling — with the advantage that journey data joins directly to customer/order data in the same database. For a Vietnamese merchant ecosystem where GA expertise is scarce, this is one of the platform's strongest differentiators.

## Integration surfaces

- **Admin APIs:** 35 routes under `/ezyrating/api/v1/` — journey exploration, statistics, rating moderation, Excel import, settings.
- **Admin UI:** dashboard + customer-journeys screens with dedicated funnel/overview/customer CSS — a real analytics console inside the admin.
- **Web APIs:** rating submission/listing per product, user-item-action ingestion — the client-side capture endpoints.
- **Web fragments:** `stars.html` + `embed.js` — drop-in rating widgets themes can include.

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Analytics complement to ezycrm/ezymarketing** | ezycrm tracks pipeline state (lead/lifecycle stages) per customer; ezyrating tracks behavior (journeys, touchpoints, funnels) per visitor — the two join at the customer/visitor identity, giving marketing automation (ezymarketing segments) a behavior-data source far richer than campaign events alone. Exact join mechanism ❓ unverified |
| **Consumes ecommerce items** | declared dependency + per-product rating routes — product ratings and product-level statistics attach to catalog items |
| **Feeds omnichannel attribution** | user-action events captured here are (per omnichannel's artifact handlers) the events forwarded to Facebook Pixel/GA4/TikTok — ezyrating observes on-site behavior, omnichannel reports it to ad platforms; one behavioral data loop across two plugins |
| **Ratings enrich ezyarticle/ecommerce display** | the stars fragment + embed.js are the rendering half — any themed item page can show and collect ratings |

## Known gaps + open questions

- ~~No events were generated~~ **RESOLVED 2026-11-30 (second pass): pipeline verified end-to-end — see "Pipeline verification" section below.**
- ~~Aggregation appender inventory and default state~~ — **resolved 2026-11-30 (OQ-26): all 22 ezyrating appenders verified OFF by default** in the census (maintenance-playbook §1b); they must be started manually (`PUT /api/v1/settings/data-appenders/{name}/start`) for the pipeline to run, as the pipeline-verification pass below demonstrates.
- What a "touchpoint" is exactly (URL? event type? channel?) and how journey nodes/links construct — the core semantics of the analytics model, unverified.
- Visitor identity resolution (anonymous vs authenticated merge) — unverified.
- Realtime snapshot mechanics (in-memory? table-flush interval?) — unverified.
- Whether ingestion endpoints accept forged/duplicate events (idempotency, bot filtering) — unverified; analytics integrity depends on it.
- Retention/pruning of high-volume raw tables (`visitor_session_steps` especially) — unverified; capacity-planning-relevant. On a busy storefront these tables will dominate database growth — sizing must come from a pilot, not guesswork.

## Pipeline verification — end-to-end, 2026-11-30 (second pass)

After starting the default-off appenders, the full ingestion→aggregation pipeline was exercised live:

**Procedure:** started 13 appenders (`realtime_snapshots`, `visitor_sessions`, `journey_orders`, `item_actions`, `action_statistics`, `item_views`, `journey_actions` + others) — all `PUT .../start` → 204, zero startup errors. Then posted behavior events through the web-lane ingestion endpoint as an authenticated user.

**Verified chain, each step independently confirmed in the database:**

1. **Ingestion:** `POST /ezyrating/api/v1/user-item-actions/add` (web lane, user-auth) → `200 {"addedId":1}` — events land first in `user_item_action_histories` (the raw fact table, with `previous_id` chaining).
2. **Aggregate actions:** within seconds of starting `ezyrating_item_actions`, the `user_item_actions` table populated (`total_action_count` incrementing per repeat posts — dedup/accumulation semantics confirmed: second identical post incremented the same row to count 2).
3. **Session materialization:** `ezyrating_visitor_sessions` row appeared: `visitor_type=USER, visitor_value=1, user_id=1, landing_node=HOME, outcome='', status=OPEN` — **a session materializes from the first tracked action, pre-linked to the authenticated user, with the journey already anchored at a named node**.
4. **Item-level rollups:** `ezyrating_item_actions` populated: `POST/VIEW/total_action_count=2`.
5. **Daily statistics:** `ezyrating_daily_statistics` populated with the full metric vocabulary: `ezyrating_statistic_action_count`, `action_time`, `daily_active_visitor` (split by IP vs USER visitor types!), `unique_visitor` — the dedup-by-visitor-type logic visible in output.
6. **Realtime API:** `GET /ezyrating/api/v1/statistics/realtime-visitors` → `{"activeUsers":0,"activeIps":0,"windowSeconds":300}` + `/history` returns minute-bucketed series — **the API is live and correct, but see the capture-semantics caveat**: plain anonymous pageviews do NOT register (visiting `/` as an anonymous browser never moved counters), only explicitly-ingested actions count.

**Critical architectural findings:**

| Finding | Evidence |
|---|---|
| **Capture is explicit-event-based, not passive pageview tracking** | anonymous `GET /` twice → all counters stay 0; explicit `POST user-item-actions/add` → session+counters materialize within seconds. **ezyrating is not a drop-in GA replacement: capture requires instrumentation** — either the ingestion API from client JS, or appender-mediated consumption of platform events (the `journey_orders`/`journey_mail_reads` appenders imply commerce/mail events feed journeys automatically when started — this pass verified only the manual-ingestion path) |
| **Appender-chain dependency is real** | with only `realtime_snapshots`+`visitor_sessions` started, ingestion produced history rows but zero aggregates/sessions; aggregates appeared only after starting `item_actions`/`action_statistics` — **the rollup chain must be started as a set** or the pipeline silently half-works |
| **Auto-created sessions are user-linked from first event** | session row carries `user_id` from the start when the first action is authenticated — the anonymous→authenticated merge question may be moot for authenticated-first journeys; anonymous-first merge behavior still unverified |
| **Realtime snapshots append on a fixed cadence** | `realtime_snapshots` rows accrue minute-ishly regardless of traffic (snapshot-time series) — the realtime API reads these, not live state |

**Remaining gaps (updated):**

- Which platform events auto-feed journeys (`journey_orders` semantics — does an ecommerce order automatically become a journey conversion?) — started but not yet exercised with a real order; highest-value next experiment.
- Anonymous-first visitor merge into authenticated identity — unverified.
- Bot filtering/idempotency of ingestion — unverified (duplicate posts incremented counts — no dedup protection observed).
- Retention/pruning of `visitor_session_steps` etc. — unverified.

## Evidence log — 2026-11-30

1. Installed ezyrating 0.4.6 on the sandbox compose project with dependencies, activated, restarted; admin+web 200, migrations applied.
2. Route inventory: **35 admin API routes** from live admin-server.log — families: customer-journeys 15, statistics 10, user-item-ratings 3+2, user-item-actions + histories, settings.
3. Tables: **23 `ezyrating_*` tables** in information_schema, matching artifact DDL exactly.
4. Carried forward from artifact-scan run: admin `/ezyrating/dashboard` and web `/ezyrating/user-ratings` → 200; analyzer/appender packages, Excel-import template, stars/embed static resources.
5. **Second pass (pipeline verification):** 13 appenders started via API (204s); ingestion probe `{"addedId":1}`; database verification of the full chain as detailed in the pipeline-verification section; realtime API verified live.

[Back to the plugin index](README.md)

## Deep mutation and attribution verification — 2026-12-07

Live sandbox verification on the operations-hub composition resolved two remaining behavior questions:

- **Product rating mutation:** after preserving the settings form and enabling user/anonymous rating through `PUT /ezyrating/api/v1/settings` → `204`, web `POST /api/v1/user-item-ratings/add` for existing buyer `buyer442146` created rating id `1` on `ecommerce_products/1` (`STAR`, `5.00`, feedback `Deep rating probe`). Public list `GET /api/v1/user-item-ratings` returned the same feedback/product/user. Starting `ezyrating_item_ratings` populated aggregate `ecommerce_products/1/STAR` as total `5.00`, count `1`, average `5.00`; `ezyrating_rating_statistics` produced `ezyrating_statistic_rating=1` for the day.
- **Commerce journey attribution:** after starting the journey/order appenders, automatic commerce instrumentation materialized sessions for buyer user id `3` with stage path `DIRECT>POST>CART>ORDER>PAID` and outcome `PAID`. `ezyrating_daily_journey_touchpoints` contains `/operations`, `/services`, checkout and order detail nodes; order `#6` shows last-touch revenue `399.0000` and linear revenue `79.8000`. Thus ecommerce browsing/checkout events are already instrumented into first-party attribution; it is not only manual event ingestion.
- **Verified defect:** an arbitrary anonymous UUID probe returned `500 NullPointerException`. Bytecode shows `getUserIdByUuid()` can return null and is unboxed before anonymous-user fallback, so anonymous rating by arbitrary UUID is not robust. Existing username/email/phone identities work.
