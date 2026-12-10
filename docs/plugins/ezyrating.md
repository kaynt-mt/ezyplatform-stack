# ezyrating

User reviews/ratings plus a first-party behavioral analytics, customer-journey and revenue-attribution pipeline — despite the name, closer to an embedded analytics platform than a rating plugin.

- **Marketplace version on core 1.6.3:** `0.4.6` (admin+web lanes) · **Deep dive:** [../research/ezyrating-deep-dive-2026-12-10.md](../research/ezyrating-deep-dive-2026-12-10.md)
- **Trust posture:** **unsafe for production-like public analytics/review use without compensating controls**. Defaults are fail-closed for ratings and all automation appenders are default-off, but enabling the feature exposes serious integrity, privacy and stored-XSS boundaries.
- **Method correction:** the 2026-12-10 pass is parent-only artifact+runtime evidence because independent lanes were quota-blocked. Do not treat it as independently cross-checked.

## Deep-dive verdict

| Area | Verified verdict |
|---|---|
| Release 0.4.6 | Narrow template/dependency release: zero class-bytecode diff from 0.4.5; `stars.html` moves `inputType` into a data attribute. Not a security hardening release |
| Surface | **48 admin method+URI routes**, **10 web method+URI routes**, **23 tables / 258 columns**; older “35 admin routes” count was incomplete |
| Ratings | Runtime accepted nonexistent item id `99999999`, bogus `ratingType=BOGUS`, and `point=999`; those values can pollute aggregates. No purchase/ownership verification exists |
| Feedback | Runtime-confirmed stored DOM XSS: benign `img/onerror` feedback became a published ezyarticle HTML `RATING_FEEDBACK` post and executed when public rendering inserted it through `.html()` |
| Anonymous identity | With anonymous rating enabled, unauthenticated victim email/phone claims attached ratings to the existing victim user. This is officially documented identity resolution, but its security impact is now proven. Unknown UUID causes 500 NPE |
| Action ingestion | Anonymous-capable and weakly validated. Cooldown exists but immediate variants differing only `itemName` bypass it; malformed `itemUri` is stored verbatim |
| Settings | Sparse `PUT /settings` is destructive and nontransactional: runtime one-field PUT returned 500 yet reset other booleans/numbers before null array fields threw |
| Excel import | Browser-side SheetJS fan-out, not server import. Sequential per-row POSTs, no transaction/idempotency/rollback, active-HTML preview sink in admin |
| Aggregation | Powerful but nontransactional batch pipeline; partial writes can replay/double-count after failures. All 22 appenders are default-off |
| Attribution | Real ecommerce journey attribution exists, but order processing depends on the journey-action watermark; non-default currency orders record zero paid amount rather than converting |
| Privacy | Durable IP/UA/referrer/click/search/scroll/focus/cookie/click-id/journey data with no general raw-data pruning path observed |

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| User ratings/reviews | ✅ runtime-verified, high-risk | create/list aggregates work, but validation does not enforce item existence, purchase entitlement, rating vocabulary or upper point bounds |
| Review feedback | ✅ runtime-verified dangerous | feedback becomes published ezyarticle `RATING_FEEDBACK` HTML and is rendered through raw `.html()` insertion |
| User behavior actions | ✅ runtime-verified | anonymous-capable ingestion endpoint records typed actions with user/IP/UA/referrer/domain/source/metadata |
| Customer journeys | ✅ runtime/artifact verified | visitor sessions/steps, touchpoints, funnel paths, entry/assist/last and revenue attribution tables |
| Statistics subsystem | ✅ runtime positive control | daily/hourly/realtime rollups populate after appenders are manually started |
| Commerce attribution | ✅ verified with limits | ecommerce orders can become `ORDER`/`PAID` journey outcomes; currency mismatch produces zero revenue and upstream watermark lag affects freshness |
| Excel import | ✅ artifact-verified hazardous semantics | client-side parser + sequential API fan-out; no server-side transaction |
| Automation appenders | ✅ verified default-off | all 22 ezyrating appenders initially `started=false`; selected appenders worked after manual start and were stopped again after analysis |

## Entity model — 23 tables / 258 columns

**Ratings:** `user_item_ratings` stores polymorphic item/type/point/feedback post id/original feedback URL/issue date; `user_item_rating_histories` stores old/new point and feedback-post history ids; `item_ratings` stores item-level total/count/average per rating type.

**Actions:** `user_item_actions` and `user_item_action_histories` (`previous_id` chaining plus source/trigger provenance) form the raw behavior stream; `item_actions` is the item-level aggregate.

**Visitors/sessions:** `visitors`, `active_visitors`, `visitor_sessions`, `visitor_session_steps`, `daily_funnel_visitors`, `realtime_snapshots`. Sessions carry polymorphic visitor identity, optional `user_id`, source/landing node, `stage_path`, `reached_nodes`, outcome and device/geo fields. Steps carry index/node/item/duration/max scroll percent.

**Analytics/attribution:** daily/item statistics, daily visitors, hourly visits/searches/touchpoints, journey paths/links/touchpoints/touchpoint nodes, monthly touchpoints. `daily_journey_touchpoints` decomposes entry/assist/last counts; `daily_journey_touchpoint_nodes` carries first-touch, linear and last-touch revenue side by side. Search analytics distinguishes known-result and empty-result keywords.

This is genuinely differentiated infrastructure: first-party behavior joins directly to content, customer and order tables. The same property makes privacy/integrity failures high impact.

## Pipeline evidence carried forward and corrected

Earlier live verification already established the positive path:

1. `POST /ezyrating/api/v1/user-item-actions/add` returned `{"addedId":1}` and raw rows landed in `user_item_action_histories`.
2. After action/statistics appenders started, repeated actions accumulated item/action counts and daily statistics split active visitors by IP vs USER visitor type.
3. Auto-created sessions linked the authenticated user from the first tracked event, with `landing_node=HOME` and open outcome.
4. Realtime APIs returned active-user/active-IP windows and minute-bucketed history.
5. With only realtime/session appenders running, ingestion did not produce full aggregates; the rollup chain must be started as a coherent set.
6. Product rating mutation was positive: existing buyer `buyer442146` created rating id `1` on `ecommerce_products/1` (`STAR`, 5.00); the item-rating appender produced aggregate total/count/average `5.00/1/5.00` and daily rating statistics.
7. Commerce attribution was positive: order `#6` produced journey stage path `DIRECT>POST>CART>ORDER>PAID`, outcome `PAID`, last-touch revenue `399.0000` and linear revenue `79.8000`.

Correction/nuance: plain anonymous `GET /` did not create counters in that cockpit, but this does **not** mean the plugin is intrinsically passive. Capture requires instrumentation — a theme must embed `embed.js` or call the ingestion API, and commerce/mail/order appenders must be started for automatic platform-event pipelines. `embed.js` itself is active first-party instrumentation when present.

## Integration surfaces

- **Admin APIs:** `/ezyrating/api/v1/...` — settings, ratings, actions/histories, statistics, customer journeys, shopping seasons.
- **Web APIs:** `/ezyrating/api/v1/user-item-actions/add` plus `/api/v1/user-item-ratings...`.
- **Fragments/scripts:** `stars.html`, `main.js`, `embed.js`.
- **System events:** `ezyrating_add_user_item_action` trusted-server ingestion; optional `create_anonymous_users` and `set_user_access_token_cookies` contracts.
- **Dependencies:** ezyarticle rendering/posts, ecommerce catalog/orders/carts, ezymail engagement appenders.

## Critical operating rules

1. **Do not enable anonymous ratings casually.** If enabled, email/phone/UUID claims attach ratings to existing users without proof of control.
2. **Treat all feedback as active HTML.** Public rendering is runtime-confirmed XSS-capable; sanitize/patch before production exposure.
3. **Treat analytics input as untrusted.** Add edge rate limits/fraud filtering; plugin cooldown is not a security boundary.
4. **Never sparse-PUT settings.** Preserve the full form and verify afterward.
5. **Restrict rating admin/import permissions.** Excel import can carry active HTML and partial rows.
6. **Start appenders deliberately as a set and monitor cursors/watermark lag.** Automation is default-off.
7. **Define retention/erasure before real collection.** Raw behavior/session/journey tables have no general pruning path observed.
8. **Do not treat attribution revenue as financial truth.** Currency mismatches and malformed amounts become zero.

## Evidence log — 2026-12-10

1. Exact artifact comparison of 0.4.4/0.4.5/0.4.6 and direct javap inspection of controllers, validators, services, converters, appenders, repositories and settings.
2. Isolated sandbox install/activation with ezymail/ecommerce/ezyarticle; fresh migration converged to 23 tables despite noisy duplicate/missing-index logs.
3. Runtime probes confirmed action ingestion/cooldown bypass/capture filtering, rating validation gaps, victim attribution, unknown-UUID NPE, stored feedback XSS, appender defaults/aggregation, destructive sparse settings semantics and reflected-origin cross-origin ingestion under sandbox CORS.
4. Seven manually started appenders were stopped again (`204` each) and corresponding `*_appender_started` settings verified false.
5. Independent lanes were not available (`out_of_quota`); parent-only limitation is explicit.

[Back to the plugin index](README.md)
