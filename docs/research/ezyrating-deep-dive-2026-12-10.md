# Ezyrating 0.4.6 deep dive — artifact, runtime, security/privacy and integration boundary

Date: 2026-12-10  
Status: INTEGRATED-PARENT-EVIDENCE — independent artifact/runtime lanes could not be created because organization quota was exhausted; all decisive claims below are parent artifact inspection plus parent isolated-runtime evidence, explicitly not independent cross-checks  
Scope: free `ezyrating` 0.4.6, compared with 0.4.4/0.4.5, on EzyPlatform core 1.6.3 with runtime-installed ezyarticle/ecommerce/ezymail dependencies. This is engineering evidence review, not legal, privacy-certification, analytics-consent or secure-deployment advice.

## 1. Executive verdict

Ezyrating is not merely a review widget. It is a first-party behavioral analytics, review-attribution, customer-journey and revenue-attribution pipeline embedded in the same database as commerce/content/mail data. That makes it one of the most strategically valuable free plugins — and one of the most dangerous to enable casually.

The highest-confidence findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| Critical when ratings are enabled | User feedback can become stored executable DOM XSS. A benign `img/onerror` feedback canary was accepted, converted to a published ezyarticle HTML `RATING_FEEDBACK` post, returned by the public API, inserted through jQuery `.html()`, and executed in the browser. | runtime-confirmed end-to-end |
| High | Anonymous rating mode lets an unauthenticated caller claim an existing victim's email or phone and attach ratings to that victim user; unknown UUID instead produces a bare 500 NPE. This identity-resolution behavior is officially documented, but the security impact is now runtime-proven. | runtime-confirmed documented-but-dangerous boundary |
| High | Ratings do not verify item existence, purchase/ownership, rating-type vocabulary or upper point bounds. Runtime accepted `ecommerce_products/99999999`, `ratingType=BOGUS`, and `point=999`; bogus/outlier values reached aggregates. | runtime-confirmed |
| High | Public action ingestion is anonymous-capable and accepts arbitrary analytics facts. Cooldown exists but is keyed to the full mutable tuple; immediate requests differing only `itemName` were accepted. `itemUri` is stored verbatim and no item existence validation exists. | runtime-confirmed |
| High | `PUT /ezyrating/api/v1/settings` is replacement-style, nontransactional and unsafe for sparse bodies. A one-field body returned 500 yet still reset booleans/numeric settings before null array fields threw inside parallel reactive operations. | runtime-confirmed operational defect |
| High | Admin/imported feedback is even more trusted than public feedback: admin validation lacks feedback HTML/length/point-upper-bound checks, and the Excel modal previews row values by concatenating them into `.html()` before import. | artifact-confirmed high-privilege hazard |
| Medium/high | “Excel import” is browser-side SheetJS fan-out, not a server import. Rows are posted one at a time, failures do not stop or roll back the batch, and there is no idempotency key. | artifact-confirmed |
| Medium/high | Aggregation is nontransactional. Core advances cursors only after successful batch mutation, but failures can occur after partial aggregate writes; some processed flags are written only after aggregate mutation, so retry can double-count unflagged rows. | artifact-confirmed inferred failure mode, not fault-injected |
| Medium | Journey order attribution depends on the journey-action watermark. If the upstream action appender is stopped/backlogged, order attribution cannot be treated as current. Non-default currency orders record zero paid amount instead of converting. | artifact-confirmed |
| Medium | `embed.js` intentionally tracks page title/path/referrer/query params/search keywords/click text/scroll/focus at intervals. Server-side filtering limits stored parameters/cookies to configured names, but search/click behavior itself can collect sensitive page text. | artifact-confirmed privacy boundary |
| Medium | In the sandbox's enabled CORS configuration, arbitrary Origin reflection with credentials allowed cross-origin browser ingestion. Credentialed cross-site impact remains unresolved and depends on core/proxy/cookie configuration. | runtime-confirmed bounded / unresolved impact |
| Positive | Rating mutations (`save`, `toggle`, `delete`, `rated-point`) are keyed by injected authenticated user id rather than a client-supplied id, so no direct cross-user mutation key was found in bytecode. In the cockpit without normal user-auth infrastructure they failed as bare 500 NPEs; exact auth-layer behavior remains unresolved. | artifact positive + unresolved runtime negative |
| Positive | All 22 ezyrating appenders were initially off. Manual starts advanced tokens and produced expected aggregates. The seven appenders started for analysis were stopped again and verified false. | runtime-confirmed |

**Bottom line:** do not enable public rating/action capture or import external reviews without compensating controls. Treat rating feedback as active HTML, rating ingestion as untrusted analytics input rather than truth, admin rating roles as high-trust content-injection roles, and the aggregation pipeline as operationally powerful but not failure-atomic.

## 2. Release delta and compatibility

Artifact hashes:

| Artifact | SHA-256 | Size |
|---|---|---:|
| `ezyrating-0.4.4.zip` | `baa05a3217c9ca4a4108437ba68df9ca2638e4e40ff02f79a293ee3f6ba391f2` | 1,239,120 |
| `ezyrating-0.4.5.zip` | `b6ba32b51937f910132d23344b27821c95d4e7cb892ebdbf2858d00f2b4b75b1` | 1,255,754 |
| `ezyrating-0.4.6.zip` | `a03b679334ef84b779f0b68dc52d56b21ef76c7297ea3153a3eeec627dab9b9d` | 1,255,565 |

Exact release evidence:

1. **0.4.4→0.4.5:** only one normalized SDK class changed: `UserItemActionHistoryRepository` removed `findFirstIdByUserItemRatingId`. Admin/web implementation bytecode did not change.
2. **0.4.5→0.4.6:** zero normalized class-bytecode differences in admin plugin, web plugin or SDK. The meaningful resource fix is in `stars.html`: inline `'${inputType}'` interpolation moved to `th:data-input-type` + `this.dataset.inputType`.
3. Dependency metadata in 0.4.6 pins ecommerce 1.5.9, ezyarticle 1.5.8 and ezymail 0.3.4. Runtime module dependencies remain `ezyarticle,ecommerce` on web and `ezyarticle,ecommerce,ezymail` on admin.
4. Treat 0.4.6 as template compatibility/dependency alignment, not a security hardening release.

## 3. Exact surface inventory

Corrected inventory: **48 admin method+URI routes** and **10 web method+URI routes**. The older “35 admin routes” count was too low because it came from an incomplete runtime/log extraction.

Admin lanes are `@Authenticated` and feature-gated. Families include:

- 11 customer-journey API routes: funnel, overview, touchpoints/details, visit-times/details, seasonality/details, customer search/highlights, visitor journey;
- 10 statistics API routes: summary, active/realtime visitors/history, growth, conversions, distributions;
- ratings admin CRUD/list: `GET/POST /user-item-ratings[/add]`, `PUT /{id}`, delete single/bulk;
- item action/rating aggregate reads, action history reads, shopping-season settings, plugin settings;
- admin views for dashboard, customer journeys, settings, item actions, user item actions/histories and all ratings.

Web surface:

| Route | Auth posture | Boundary |
|---|---|---|
| `POST /ezyrating/api/v1/user-item-actions/add` | `@Authenticatable` | behavior-event ingestion; runtime anonymous-capable |
| `POST /api/v1/user-item-ratings/add` | `@Authenticatable` | rating creation/upsert boundary; anonymous behavior controlled by settings |
| `GET /api/v1/user-item-ratings` | `@Authenticatable` | public review listing |
| `POST /api/v1/user-item-ratings/save` | `@Authenticated` | authenticated user unique-key save |
| `POST /api/v1/user-item-ratings/toggle` | `@Authenticated` | authenticated visibility/toggle semantics |
| `DELETE /api/v1/user-item-ratings` | `@Authenticated` | delete by injected user id + unique key |
| `GET /api/v1/user-item-ratings/{itemType}/{itemId}/{ratingType}/rated-point` | `@Authenticated` | read own point |
| `GET /ezyrating/user-ratings`, `/user-ratings/products/{productCode}` | public view | review display pages |

## 4. Public action ingestion: useful analytics primitive, weak integrity boundary

`WebUserItemActionValidator` enforces only primitive shape limits: itemType max 120, itemName max 200, actionType max 25 and known non-mail enum, source max 25, itemUri max 300, trigger fields max 120, metadata max 1200 as a JSON-object string. It does not validate item existence, itemType vocabulary, itemUri syntax, previous-id ownership/existence or event truthfulness.

Runtime evidence:

- valid anonymous body → `200 {"addedId":1}`;
- exact repeat within cooldown → `403 {"request":"tooMany"}`;
- after configured view cooldown → `200 {"addedId":2}`;
- two immediate variants differing only `itemName` → `200 {"addedId":25}` and `200 {"addedId":26}`;
- malformed `itemUri` was stored verbatim;
- accepted default capture included `_ttp`, `discountCode`, `fbclid`, `gclid`, `utm_source`; unaccepted probe names were absent.

The cooldown is therefore a accident/throttle control, not an anti-forgery control. It keys on item type/name/id/action/source/user/IP. Varying any mutable component bypasses it immediately. Behind shared NAT, unrelated users also share the IP dimension, but the mutable tuple makes that irrelevant to a determined writer.

### Capture semantics and privacy

The official docs already disclose the capture model: IP, user agent, domain, referrer, stored cookies and accepted parameters. This corpus adds runtime confirmation and boundary analysis:

- defaults accepted parameters include UTM fields, `fbclid`, `gclid`, `ttclid`, `twclid`, `discountCode`;
- default stored cookies are `_fbp`, `_ga`, `_ttp`;
- raw action/session/journey tables have no general pruning path observed;
- active visitors have a seven-day cleanup, but cleanup runs only through appender processing.

`embed.js` is first-party analytics instrumentation, not a passive tag. It captures page title/path/referrer, first-page query parameters, search terms through broad input heuristics, click target tag/id/text, scroll percentage, focus/unfocus and periodic pageview heartbeats. Search heuristics exclude some autocomplete types (`username`, `email`, `tel`, password fields), but operators remain responsible for what page text/input names expose. No consent, DNT or regional gating logic was observed in the plugin artifact.

### Cross-origin embedding

The sandbox runtime reflected `Origin: https://attacker.example` in preflight and POST responses with `Access-Control-Allow-Credentials: true`, and a browser-style cross-origin JSON POST to action ingestion returned `200 {"addedId":23}`. Core corpus already warns that dangerous CORS behavior exists when enabled; ezyrating's embed design depends on such deployment behavior for third-party embedding. The exact credentialed impact is unresolved because it depends on core/proxy CORS and cookie SameSite attributes. Do not treat this as proof of session hijacking; do treat unrestricted cross-origin writes as confirmed in this sandbox configuration.

## 5. Rating ingestion and identity resolution

`POST /api/v1/user-item-ratings/add` is `@Authenticatable`. If an authenticated user id exists, it wins. Otherwise the controller checks anonymous-rating enablement and resolves identity in this exact order:

1. username;
2. email;
3. phone number;
4. UUID.

If none resolves, it invokes optional system event `create_anonymous_users`; if no handler exists, user id remains 0. It then invokes optional `set_user_access_token_cookies` and saves the rating.

Official ezyrating documentation explicitly tells implementers to pass `fromUsername`, `fromUserEmail`, `fromUserPhoneNumber` or `fromUserUuid`. Therefore the identity-claim behavior itself is documented design. The runtime-proven security impact is still severe:

- with anonymous rating enabled, unauthenticated claims using a victim's existing email returned `200 {"addedId":3}` and DB assigned `from_user_id=1`;
- same for the victim phone: `200 {"addedId":4}`, `from_user_id=1`;
- with anonymous rating disabled, both were blocked as `403 {"rateItems":"notAllowed"}`;
- unknown nonblank UUID caused `500 NullPointerException` because null unboxing occurs before fallback.

This means anonymous mode is not merely “anonymous review”; it is unauthenticated identity attribution against existing users for email/phone/UUID identifiers. There is no ownership proof, verification code or purchase check in this path.

Runtime validation gaps:

- nonexistent `ecommerce_products/99999999` accepted (`addedId=6`) and returned by the public list API;
- `ratingType=BOGUS` accepted;
- `point=999` accepted and reached aggregate `STAR total_point=999.00`;
- negative point correctly rejected;
- literal `<script>` feedback correctly rejected.

Authenticated mutation endpoints use the injected authenticated user id in service unique-key operations rather than trusting a request user id. No direct cross-user mutation key was found. However, in the cockpit without normal user-auth infrastructure, `save`, `toggle`, `delete` and `rated-point` returned bare 500 NPEs rather than clean 401/403. Whether this is missing ezylogin/auth-handler integration or a plugin/framework defect remains open.

## 6. Feedback content chain and stored XSS

The decisive chain is fully runtime-confirmed:

1. `feedback` containing a benign image error-handler canary passed validation. Literal `<script>` is rejected, but event-handler HTML is not sanitized.
2. `UserItemRatingService.addUserItemRatingFeedback` creates an ezyarticle post with title `User feedback item rating {id}`, `postType=RATING_FEEDBACK`, status `PUBLISHED`, content equal to feedback. Runtime observed `content_type=HTML`.
3. Public rating API returns the feedback.
4. `user-item-ratings.html` builds raw HTML strings and inserts them through `$('#userItemRatingListBody').html(html)`.
5. Browser evidence: `document.body.dataset.ezyratingXss=1` and the raw `img/onerror` node was present.

This is not a hypothetical template concern. It is a stored DOM XSS chain. Default settings are fail-closed if no setting row exists (`allowUserRateItems=false`, `allowAnonymousUserRateItems=false`), but once user ratings are enabled, an ordinary authenticated user can store active feedback; anonymous mode widens the attacker pool. Admin/imported feedback can also enter the same rendering path.

The admin details template additionally uses `iframe srcdoc` with raw feedback. That is a separate high-trust rendering sink; runtime confirmation was not needed for the public finding and remains artifact-only.

## 7. Admin rating/import surface

Admin rating validation is much weaker than public validation:

- no rateable item-type whitelist;
- no rating-type vocabulary;
- no upper point bound;
- no feedback length cap;
- no script/iframe rejection;
- no balanced HTML validation;
- no item existence validation.

This may be deliberate admin power, but it means `rating_management`-adjacent permissions must be treated as active-content injection permissions.

The Excel feature is not a server-side importer:

1. browser SheetJS parses the first sheet;
2. rows are mapped by localized column titles;
3. row preview HTML is concatenated without output encoding and inserted with `.html()`;
4. each valid row is posted sequentially to `/ezyrating/api/v1/user-item-ratings/add`;
5. on failure the code still processes remaining rows and then closes/refreshes; no rollback, idempotency key or transaction exists.

Consequences:

- malicious spreadsheet content can execute in the admin preview before import (artifact-confirmed sink, not runtime-rehearsed);
- imported HTML feedback defaults to `HTML` and can become public active content;
- partial imports are normal and retries can duplicate rows;
- anonymous display names can trigger creation of anonymous rating users.

## 8. Settings semantics: replacement-style, parallel and nontransactional

`PUT /ezyrating/api/v1/settings` registers roughly nineteen independent setting writes into `Reactive.multiple` and executes them. There is no validation or partial-update merge. Primitive request fields default when omitted; null array fields later throw.

Runtime sparse-body proof:

```text
PUT {"allowUserRateItems":true}
→ 500
but persisted changes included:
ezyrating_allow_automatic_sending_user_view_action true → false
ezyrating_send_user_item_action_interval_in_seconds 30 → 0
ezyrating_user_feedback_length 1200 → 0
```

Runtime logs show `RxException: NullPointerException` from `EzyStrings.join` in `setRateableItemTypesOnWeb` / `setAcceptedUserItemActionParameterNames`. Thus a failed 500 is not a failed mutation: it is a partially applied concurrent mutation. The full settings body was then sent and returned 204, restoring values.

Operational rule: never hand-write sparse settings bodies. Read the current form, preserve every field, and verify DB/UI state after save.

## 9. Aggregation pipeline, watermark and failure semantics

All 22 ezyrating appenders were observed `started=false` initially. Seven were manually started for verification, advanced page tokens and produced expected aggregates; they were stopped afterward and verified false.

Core `AdminDataAppender` order is decisive:

1. load cursor;
2. query up to 100 rows;
3. filter/convert;
4. `addDataRecords`;
5. advance and persist cursor only after success.

There is no transaction around the batch. If an exception occurs inside aggregation after some rows/tables were written, cursor advancement stops and the batch retries. Some ezyrating appenders write `DataMeta` processed flags after aggregate mutation. Those flags prevent already-flagged rows from reprocessing, but rows whose aggregate effects were written before a failure and whose flags were not written can be counted again. This is artifact-inferred; no fault injection rehearsal was performed.

Rating validation gaps propagate directly into analytics: runtime aggregates contained bogus `rating_type=BOGUS` and `STAR total_point=999.00`.

### Ecommerce/order attribution

Prior runtime evidence already confirmed real ecommerce journeys: stage path `DIRECT>POST>CART>ORDER>PAID`, outcome `PAID`, last-touch revenue `399.0000`, linear revenue `79.8000`. New artifact analysis adds important limits:

- `AdminJourneyOrderAppender` processes order histories only up to `journeyWatermark`, which is advanced by `AdminJourneyActionAppender`; order attribution is downstream of action ingestion health;
- paid amount is zero unless order/history currency equals the default currency;
- malformed amount strings log a warning and become zero;
- attribution uses user/order state fallback, so exact touch semantics depend on session history ordering.

### Mail/search/cart appenders

The plugin includes appenders for mail reads/clicks/unsubscribes/resubscribes, carts, orders, order item statistics, term/post view statistics, touchpoint/hourly backfills and realtime snapshots. They are default-off. Treat them as an interconnected pipeline: enabling only one downstream appender can produce silent under-capture or stale attribution.

## 10. Migration evidence

Twenty SQL scripts exist. Runtime fresh install converged to **23 tables / 258 columns**, but logs show repeated duplicate/missing-index errors, including duplicate `referrer`, duplicate `index_action_type`, missing `item_type_id_rating_type`, duplicate `domain_name`, duplicate `index_from_user_id_id` and duplicate `index_item_type_item_id_id`.

Important migration boundaries:

- no `DROP TABLE` or `DROP COLUMN` found;
- obsolete index drops exist in mixed multi-clause ALTERs;
- `alter_add_shopping_cart_index_100.sql` mutates foreign `ecommerce_shopping_carts` by adding `index_created_at_status`;
- fresh-install convergence is noisy but successful;
- same-filename/nontransactional core migration semantics mean older-version upgrades need rehearsal, not assumptions.

## 11. Retention and privacy

Ezyrating stores durable behavioral identity material: user ids, IPs, user agents, domains, referrers, item URIs, trigger metadata, search terms, click text, scroll/focus timing, configured cookies and click IDs, ratings/feedback, journey sessions/steps and attribution outcomes.

Observed retention boundary:

- active visitors older than seven days are deleted once daily, but only when the relevant appender path runs;
- no equivalent pruning/deletion path was observed for raw action histories, rating histories, visitor sessions or visitor steps;
- no consent enforcement or DNT handling was observed;
- deletion of a platform user does not automatically prove erasure of their behavioral rows.

This is not a legal determination. It means deployments need an explicit retention/erasure design before production use.

## 12. Integration boundaries

1. **`ezyrating_add_user_item_action` trusted system event:** accepts a map, unboxes mandatory `fromUserId`, and converts directly into a save model without web validation or cooldown. This is appropriate only for trusted server-side plugins. Because core event handlers catch exceptions, caller success/null behavior must not be treated as durable write evidence.
2. **`create_anonymous_users`:** optional external identity-creation contract. Without it, anonymous ratings can persist as user id 0.
3. **`set_user_access_token_cookies`:** optional login/session continuation contract after anonymous user creation.
4. **ezyarticle:** feedback becomes published `RATING_FEEDBACK` content. This inherits ezyarticle's active-content trust boundary.
5. **ecommerce:** products/orders/carts feed rating and attribution. Cross-plugin coupling includes direct ecommerce SDK types and a migration that alters ecommerce cart indexes.
6. **ezymail:** mail appenders consume mail engagement rows for journey attribution.
7. **omnichannel/ezymarketing:** ezyrating is a first-party behavior source, but its events are untrusted input unless producers are authenticated/controlled. Do not forward ezyrating events to ad platforms or use them for automation without fraud filtering.

## 13. Immediate operational controls

Before enabling ezyrating in production-like use:

1. Keep anonymous ratings off unless there is a deliberate abuse model. If user ratings are enabled at all, treat feedback as XSS-capable and sanitize at render/output or patch upstream.
2. Add a proxy/WAF rate limit and body-size limit for `/ezyrating/api/v1/user-item-actions/add`; plugin cooldown is not enough.
3. Consider rejecting cross-origin posts except explicitly trusted embed origins. Audit core/proxy CORS and cookie SameSite before using `embed.js` cross-site.
4. Restrict rating admin features to high-trust roles. Treat imported spreadsheets as hostile active HTML.
5. Never sparse-PUT settings. Preserve the full form and verify values afterward.
6. Start appenders deliberately as a set; monitor page tokens, errors, watermark lag and aggregate anomalies. Do not assume default-off automation runs.
7. Rehearse backup/restore and migration upgrades from the actual old version. Fresh-install convergence does not prove older-schema correctness.
8. Define retention/erasure jobs for action/session/journey data before collecting real users' behavior.
9. Reconcile poisoned ratings/actions manually: there is no observed trusted reprocessing or correction tool for bogus aggregate pollution.
10. Do not treat analytics output as financial truth; non-default currencies and malformed amounts silently become zero in attribution.

## 14. Evidence files

- Parent artifact evidence: [ezyrating-parent-artifact-crosscheck-2026-12-10.md](ezyrating-parent-artifact-crosscheck-2026-12-10.md), [matrix JSON](ezyrating-parent-artifact-matrix-2026-12-10.json)
- Parent runtime evidence: [ezyrating-0.4.6-runtime-crosscheck-2026-12-10.md](ezyrating-0.4.6-runtime-crosscheck-2026-12-10.md), [matrix JSON](ezyrating-0.4.6-runtime-matrix-2026-12-10.json)
