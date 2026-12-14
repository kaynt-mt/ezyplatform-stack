# Omnichannel 0.0.4 deep dive — artifact, runtime, security/privacy and integration boundary

Date: 2026-12-10  
Status: DONE_WITH_CONCERNS — artifact, migration/configuration and bounded isolated-runtime evidence integrated; external-provider behavior remains intentionally untested  
Scope: free `omnichannel` plugin 0.0.4, compared with 0.0.3, on EzyPlatform core 1.6.3 with ecommerce, ezyarticle, ezyrating and ezysupport. This report does not implement fixes and is not privacy, GDPR, Vietnamese personal-data, marketing-consent, consumer-law or legal certification.

## 1. Executive verdict

Omnichannel 0.0.4 is not merely a settings plugin. It is a Facebook developer-app/page-management and manual/auto article-publishing surface plus an existing behavioral/order export pipeline that forwards ecommerce/ezyrating events to Facebook Pixel, GA4 and TikTok. It owns no SQL tables and no migration scripts; its durable state is spread across core settings, ezysupport social-network rows and metadata, core order/action metadata, and per-domain settings metadata.

The highest-confidence integrated findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| High | Facebook and TikTok attribution lookup uses the wrong cookie key. Direct `javap` proves both `OmnichannelFacebookService` methods and both `OmnichannelTikTokService` methods load the literal `_ga`; neither uses the available `_fbp`/`_ttp` constants. GA4 correctly reads `_ga` and then extracts the trailing GA client-id parts. Facebook writes that returned value into `fbp`; TikTok writes it into `ttp`. Click-level attribution is therefore absent or miskeyed even when the browser had correct platform cookies. | Artifact-confirmed by parent bytecode |
| High | Email/phone are hashed, but the export is not privacy-safe by that fact alone. Facebook/GA4/TikTok builders hash `em`/`ph` with SHA-256 inside the request builders. There is no evidence of input normalization before hashing. Facebook and TikTok still export raw IP address and user agent; TikTok exports raw `externalId=user.uuid`; event source URLs, product/order behavior and timing are exported; GA4 uses a hashed `user{id}` pseudonym and sends the original user agent as the transport header. | Artifact-confirmed |
| High | No plugin-level consent, opt-out or limited-data-use gate is populated. The request models contain fields such as Facebook `data_processing_options`/`opt_out`, GA4 `nonPersonalizedAds`, and TikTok `limited_data_use`, but the inspected admin/web handlers never call those builder methods. The only gates are global boolean settings per channel and per-domain credential overrides. | Artifact-confirmed within plugin boundary |
| High | Event forwarding is lossy by design once enabled. The custom scanner reads batches of up to 100 user-action or order-history rows, dispatches the batch to the event-manager, then advances and persists the cursor. Each provider handler catches per-row outbound exceptions internally. Provider failure therefore does not prevent cursor advancement and produces no retry/dead-letter record visible in the plugin. | Artifact-confirmed by parent bytecode |
| High | First enablement intentionally skips existing backlog. When no positive persisted cursor exists, both scanners initialize the cursor to the current last history id before reading rows `id > cursor`; pre-existing user actions/order histories are not backfilled. Runtime events during downtime are later picked up because scanning is `id > persisted cursor`. | Artifact-confirmed by parent bytecode |
| High | The send-user-action appender control plane has a reproducible no-response hazard. Bytecode shows `stop()` unconditionally creates an `EzyFutureTask` and calls zero-argument blocking `get()`; only the worker loop completes that future. Parent control-flow analysis also shows a race: a worker can observe `stopFuture == null` just before stop assigns the future, then exit without completing it. Runtime observed the restart endpoint produce no response within 8 seconds twice, while the server remained responsive; this is not proof of which mechanism fired and is not integrated as a proven deadlock. | Artifact-confirmed hazard + runtime-observed endpoint no-response |
| High | Auto-publish skips failed posts permanently. The scheduler processes one eligible published ezyarticle post at a cron-controlled time and always writes the post id cursor in normal completion, catch completion and the `finally` path. Facebook page posting errors are logged/returned per page; the cursor still advances, so the failed post is not retried automatically. | Artifact-confirmed by parent bytecode |
| Medium | Settings validation is asymmetric and runtime evidence must be read exactly. Artifact bytecode shows Facebook and auto-publish invoke validators; GA4/TikTok do not. Runtime confirmed empty-body 204 for TikTok/Facebook/auto-publish, but empty-body acceptance is not proof that every malformed value is accepted. A GA4 empty body returned 400 while a wrong-key non-empty body returned 204 and stored length-0 values; because the probe used `measurementId/apiSecret` rather than exact `ga4MeasurementId/ga4ApiSecret`, it does not prove junk-value acceptance. Artifact still proves there is no dedicated GA4/TikTok semantic validator. | Artifact-confirmed + exact-payload runtime evidence |
| Medium | Facebook validation itself can perform a live external Graph call. Saving a nonblank Facebook page-admin token invokes `/me/accounts?access_token=...`; operators should treat this as external egress during configuration, and sandbox tests must not submit fake nonblank tokens unless egress is controlled. | Artifact-confirmed |
| Medium | The global Facebook conversion token is semantically confusing: the pixel caller falls back to `facebook_page_admin_access_token` when no per-domain `facebook_pixel_access_token` exists. A token valid for page administration is not automatically the correct token/permission shape for Conversions API use; misconfiguration will fail only at send time and then be swallowed by the lossy cursor pipeline. | Artifact-confirmed integration boundary |
| Medium | Secret transport is weaker on Facebook/GA4 than TikTok. Facebook pixel posts use `/v24.0/{pixel}/events?access_token=...`; GA4 uses `/mp/collect?measurement_id=...&api_secret=...`; both concatenate credentials into the URL query without visible encoding. TikTok uses an `Access-Token` header. Facebook OAuth and page-feed/photo calls use query parameters too, although those paths use an encoding helper. URL query credentials can leak into proxy/access logs. | Artifact-confirmed |
| Medium | OAuth state is in-memory, single-use and expires after ten minutes. `ConcurrentHashMap.remove` is decisive single-use evidence. Restart or multi-node traffic can break an in-flight callback because state is not shared or persisted. OAuth scopes are exactly `pages_show_list,pages_manage_posts,pages_read_engagement`; the flow exchanges a short-lived token for a long-lived user token. | Artifact-confirmed |
| Medium | Secrets consistently pass through password-setting interfaces, but operational protection depends on platform key custody. Facebook page/admin tokens, per-app user tokens, TikTok access tokens and GA4 API secrets use `setPasswordValue`/`getPasswordValue`; ids are text settings. No omnichannel `ReEncryptor` implementation exists, so key-rotation participation is not visible. Do not claim plaintext or strong encryption solely from this interface. | Artifact-confirmed interface boundary |
| Medium | Event/measurement fidelity is degraded. Facebook user-action/order contents hardcode quantity `1` even though totals may include quantity; GA4 purchase items hardcode quantity `1`; TikTok order contents omit per-line quantity while using aggregate item count. Event ids append current milliseconds and event time is send time, so they are not stable retry dedupe keys and do not preserve original action/order time. | Artifact-confirmed |
| Medium | Fresh-install default is comparatively safe but fragile: runtime confirmed all three channel booleans default false. Both background loops are controlled by persisted flags and default off. Enabling a channel with blank/invalid credentials can silently consume and drop events because failures occur only inside swallowed outbound calls. | Runtime-confirmed default + artifact-confirmed risk |
| Positive | The plugin owns zero tables and zero SQL migration files in both 0.0.3 and 0.0.4. It does create/ensure an ezysupport `facebook` social-network row at startup, so it is not write-free. | Artifact-confirmed |
| Positive | Admin API routes are authenticated/feature-gated; runtime confirmed unauthenticated settings write returns fast 401. Parent route inventory is exactly 16 unique admin API method+URI routes. No omnichannel web API controller annotation is present in the web module, and runtime observed no customer-facing omnichannel route surface. | Artifact-confirmed + runtime positive controls |

## 2. Artifact identity and exact release delta

| Coordinate | omnichannel 0.0.3 | omnichannel 0.0.4 |
|---|---:|---:|
| ZIP SHA-256 | `2b06f2533a112763a4244ffd85939c6af4be1bb1630b4c24b684f9f61c8b5d55` | `b248299b7e1216ce9fe8a721da64f8546f9af8e55dffbcb68cac8f0feb66401c` |
| ZIP size | 2,889,111 bytes | 330,102 bytes |
| Marketplace modules | web-plugin, admin-plugin | same |
| Marketplace latest | — | 0.0.4, Java 1.8, price 0 |
| Plugin package | `org.youngmonkeys.omnichannel` | same |
| Declared dependencies | ezyarticle, ezysupport, ezyrating, ecommerce | same logical dependency set; dependency pins updated |

The delta is a pure feature expansion, not a schema or cleanup migration:

- sdk added Facebook Graph OAuth/page/page-feed/page-photo callers, request models, `PostedPageModel` and the `Urls` helper;
- admin added developer-app/social-network controllers and services, Facebook OAuth state/controller, page-posting services, post extraction/conversion/repository classes, UI templates and the auto-publish scheduler;
- web class set is effectively unchanged and still exposes no omnichannel web controller;
- no classes were removed.

The large size reduction is explained by packaging cleanup. 0.0.3 embedded `rhino-1.7.15.jar` twice (admin and web lanes). 0.0.4 does not embed it, even though `dependencies.xml` still declares Rhino as provided. Constant-pool/class scans found no Rhino use in omnichannel classes in either version, so this is dead packaging weight removal, not evidence that omnichannel JavaScript execution moved or disappeared.

Dependency pin changes in `dependencies.xml` include ecommerce 1.1.5→1.3.4, ezyarticle 0.9.5→1.3.0, ezylogin 0.2.4→0.3.4, ezymail 0.1.6→0.2.4, ezyrating 0.2.1→0.3.1, ezysupport 0.3.3→0.4.6 and omnichannel 0.0.3→0.0.4. Treat 0.0.4 as a feature-expansion release aligned to newer dependencies, not as a database migration release.

## 3. Schema, migration and durable state

There are zero `.sql` files in both inspected zips and zero `omnichannel_*` plugin-owned tables. There is therefore no plugin-owned migration, no `DROP`, no foreign-key and no plugin DDL risk surface.

Durable state instead lives in five places:

1. core settings: channel enable flags, pixel/measurement ids, password-setting secrets, scheduler started flags, post cursor, scanner cursors;
2. ezysupport social-network rows: omnichannel startup config ensures a `facebook` social-network row exists;
3. ezysupport social-network metadata/rows: developer apps and pages are represented through the shared social-network model rather than omnichannel-owned tables;
4. domain setting metadata: per-domain overrides for pixel ids/access tokens are registered as editable metadata;
5. ecommerce/ezyrating metadata and rows: the scanner reads order histories, user-item action histories, cookie metadata, order request IP/user-agent/domain metadata.

This means backup/restore and environment promotion must treat core settings and ezysupport social-network data as omnichannel state even though no table carries the plugin prefix. It also means secrets may be distributed across global settings, per-domain metadata and per-developer-app social-network rows.

## 4. Route, authentication and UI surface

Parent exact inventory: **16 unique admin API method+URI routes** under `/api/v1`:

- settings: Facebook ads, GA4, TikTok, auto-publish settings;
- scheduler control: auto-publish start/stop; send-user-action appender start/stop/restart;
- developer-app/page operations exposed directly by omnichannel: list developer apps, delete developer app, list pages, fetch a Facebook page id;
- posting: post to all pages, post to a social network's pages, post to a developer app's pages.

Creation/editing of developer apps and page records uses generic ezysupport social-network APIs/UI composition rather than dedicated omnichannel create/update routes; do not infer full CRUD solely from the 16-route inventory.

The admin view layer adds social-network listing/details, Facebook developer-app details and settings pages. Admin API controllers are `@Authenticated` and `@EzyFeature`; posting/developer-app APIs use `social_network_management`, while settings/scheduler APIs use `settings_management`. Runtime confirmed a fast 401 for an unauthenticated settings write.

No omnichannel web-lane controller annotation was found. The web jar contains service/client/support classes but no customer-facing omnichannel API. Do not infer a public route surface from the web module's existence.

The Facebook UI intentionally exposes secrets only behind an enter-password flow provided by ezysupport (`app-secret/fetch`) rather than rendering secrets directly in the initial page. That is a positive custody control, but the endpoint belongs to ezysupport/core and was not deeply re-verified in this omnichannel scope.

## 5. Event-export pipeline

### 5.1 Scanning and durability

`AdminSendUserActionToChannelsAppender` is a custom loop, not a normal core `AdminDataAppender` implementation. It starts only when the persisted started flag is true and the node is master. It scans two independent streams in batches up to 100:

- ezyrating `UserItemActionHistory` with cursor key `omnichannel_send_user_action_to_channels_appender_page_token` and event name `omnichannel_send_user_actions_to_channel`;
- ecommerce `OrderHistory` with cursor key `omnichannel_send_order_status_to_channels_appender_page_token` and event name `omnichannel_send_user_orders_to_channel`.

If no positive cursor exists, it initializes at the current maximum id. This is decisive: first enablement does not backfill historical rows. Once running, it reads only rows with id greater than the cursor. After the event-manager call returns, it advances the cursor to the last row id in the batch and persists it immediately.

Each Facebook/GA4/TikTok handler wraps each row in `try/catch` and logs failures. Therefore outbound provider failure, invalid credentials, network failure or a malformed provider response does not propagate back to the scanner. The cursor advances and the event is lost from this pipeline. There is no artifact-visible retry queue, dead-letter table or failure counter.

### 5.2 Channel mapping

Only two user-action types map to outbound events:

| Internal action | Facebook | GA4 | TikTok |
|---|---|---|---|
| `VIEW` | `ViewContent` | `view_item` | `Pageview` |
| `ADD_TO_CART` | `AddToCart` | `add_to_cart` | `AddToCart` |

Order forwarding reacts only to order-history rows whose status is exactly `PAID` and emits purchase events.

### 5.3 Identity and attribution

`OmnichannelClientIdService` first looks for a stored cookie value in action/order metadata (`cookie_{name}` for action history; order-requested cookie metadata for orders). If absent, it falls back to user UUID; action-history fallback for anonymous rows can be the action id.

The decisive defect is which cookie key each channel requests:

- Facebook service requests `_ga` and passes the result as `fbp` with no transformation;
- TikTok service requests `_ga` and passes the result as `ttp` with no transformation;
- GA4 requests `_ga` and correctly splits the GA cookie value on `.` to keep the final two client-id components.

Constants for `_fbp` and `_ttp` exist but are not used at these call sites. Therefore correct platform click cookies are not consumed even if present. There is also no Facebook `fbc` population path in the inspected handlers.

Fallback identity differs by channel:

- Facebook can place the user UUID/action fallback into the `fbp` field, which is not a real Facebook browser click id;
- TikTok explicitly sends raw `externalId=user.uuid` for authenticated users;
- GA4 hashes the string `user{id}` into `userId`, or hashes the action IP when no user exists for user-action events.

### 5.4 Event-time and idempotency fidelity

All inspected handlers use `System.currentTimeMillis()` for event time. They do not use the original user-action or order-history timestamp. Event ids concatenate the internal history id and current milliseconds. That means a retried regeneration would not reproduce the same event id; however, the scanner design normally prevents retries by advancing the cursor even after failure. The net effect is weak dedupe semantics and loss of original behavioral timing.

Quantity fidelity is inconsistent:

- GA4 user-action items use actual quantity from the product-id/quantity fetcher;
- Facebook user-action contents hardcode quantity `1` while total value may multiply unit price by actual quantity;
- Facebook purchase contents hardcode quantity `1`;
- GA4 purchase items hardcode quantity `1`;
- TikTok purchase contents omit per-line quantity, while aggregate `itemCount` uses order total product amount.

### 5.5 Consent/data-minimization boundary

Request models contain privacy-shaped fields, but no inspected handler populates them:

- Facebook `data_processing_options`, country/state and `opt_out` fields;
- GA4 `nonPersonalizedAds`;
- TikTok `limited_data_use`.

There is no cookie-consent check, purpose check, jurisdiction check, user opt-out lookup or per-user suppression list in the plugin's scanned send path. The only controls are global channel booleans and credential/domain presence. Any upstream cookie banner or external consent system integration is outside the visible plugin boundary and remains unresolved.

## 6. Outbound privacy matrix

| Channel | Email/phone | Stable user identifier | IP/user-agent | Context/product data | Transport credential |
|---|---|---|---|---|---|
| Facebook Pixel | hashed inside builder; no evidence of pre-normalization | `fbp` receives wrong `_ga` lookup/fallback UUID/action id; no `fbc` | raw action/order IP and user-agent exported | event source URL, product codes/names/categories/prices/order value/currency | access token in URL query |
| GA4 Measurement Protocol | hashed inside builder into SHA256 email/phone fields; no evidence of pre-normalization | hashed `user{id}`; correct `_ga` client-id extraction | user-agent exported as transport `User-Agent`; IP not put in JSON body by plugin, though provider sees transport IP | items/categories/prices/order value/currency/transaction id | API secret in URL query |
| TikTok Events | hashed inside builder; no evidence of pre-normalization | raw UUID in `externalId`; `ttp` receives wrong `_ga` lookup/fallback | raw IP and user-agent exported | page URL, product/content/order value/currency/item count | access token in header |

Hashing is real and corrects the older broad claim that raw email/phone are exported. It does not solve consent, minimization, IP/user-agent export, stable UUID export, or sensitive behavioral/order disclosure.

## 7. Credential transport and custody

Exact transport endpoints:

- Facebook Graph root: `https://graph.facebook.com`; pixel events: `/v24.0/{pixel_id}/events?access_token=...`; token validation: `/me/accounts?access_token=...`; page feed/photos include `access_token` as query parameter but use the `Urls` encoding helper;
- GA4 root: `https://www.google-analytics.com`; collection: `/mp/collect?measurement_id=...&api_secret=...` (or `/debug/mp/collect` when debug is explicitly requested);
- TikTok root: `https://business-api.tiktok.com`; event track path `/open_api/v1.3/event/track/`; access token in `Access-Token` header.

Secrets are consistently routed through password-setting interfaces:

- global Facebook page-admin access token, which is also the fallback token used for pixel/conversion exports when no per-domain pixel access token exists;
- per-developer-app Facebook user access token;
- TikTok access token;
- GA4 API secret;
- per-domain password metadata for Facebook pixel access token, GA4 API secret and TikTok access token.

Pixel ids and measurement ids are text settings/metadata. This is positive compared with plain text settings, but it is not proof of strong encryption or rotation safety. Core settings encryption depends on operator-managed `encryption-keys.txt`; the corpus has already established that fresh installs can fall back to a public default key if operators do not create/rotate keys. No omnichannel-specific `ReEncryptor` implementation was found, so key-rotation coverage is unresolved.

## 8. Facebook OAuth and page posting

### 8.1 OAuth flow

The connect endpoint builds a Facebook dialog URL at `https://www.facebook.com/dialog/oauth` with exactly these scopes:

```text
pages_show_list,pages_manage_posts,pages_read_engagement
```

State is generated per developer app, stored in an in-memory `ConcurrentHashMap`, expires after 10 minutes and is consumed with `remove`, making it single-use. This is good CSRF semantics within one node but fragile across restarts and multi-node deployments.

The callback exchanges the code for a short-lived access token, then exchanges that token using `fb_exchange_token` for a long-lived user token. Client secret/code/exchange token are sent in OAuth query parameters using URL encoding. Errors are redirected back as `developerAppConnectError` query values rather than rendered as a trusted internal error page. Runtime completion requires real Meta credentials and was out of scope.

### 8.2 Page management/posting

Posting requires a connected user token. The service fetches page access tokens with `fields=id,access_token`, checks page management state, posts to `/photos` when an image URL exists and `postWithImage` is enabled, otherwise posts to `/feed`. Feed posts carry message/published/link; photo posts carry image URL/caption/published. Per-page failures are captured in `PostedPageModel.error` and counted separately; a partial success can therefore occur across multiple pages.

Manual posting routes exist for all pages, one social network, or one developer app. Input models are thin primitives with no visible payload validation beyond service-level existence/state/token checks. Because this surface is admin-authenticated, the central risk is accidental/malicious privileged publication rather than anonymous abuse. Runtime probes must not perform real external posts.

Deleting a developer app removes its stored per-app Facebook user token through `removeFacebookAppUserAccessToken`, a positive credential-cleanup control. Whether child page rows are deleted or orphaned depends on ezysupport `deleteSocialNetworkById` behavior and was not resolved inside omnichannel.

### 8.3 Auto-publish scheduler

`AdminAutoPublishPostToSocialPageScheduler` is a custom master-server-gated scheduler, not a checkpoint data appender. It uses a fixed-rate one-second loop only as a cron trigger. Defaults:

- cron: `0 0 17 * * *` (daily 17:00) when blank;
- post types: `POST`, `BLOG`, `NEWS` when unset;
- published-from date: 1970-01-01 when blank;
- social post status: `PUBLISH` when blank;
- with-image default: true.

The repository selects one `PUBLISHED` ezyarticle post of allowed type with `publishedAt >= date` and `id > cursor`, ordered by id ascending. After attempting all social services for that post, the post-id cursor advances in a `finally` block even if every posting path failed. Operators must manually move the cursor backward or repost manually to recover skipped posts.

Validation asymmetry matters here: status and cron are validated on save, but published-from date is not. `LocalDate.parse` runs inside the scheduler. An invalid date throws, is caught/logged by the outer scheduler loop, and blocks auto-publication until configuration is fixed. The settings endpoint accepts full overwrite semantics; omitted booleans become false and omitted collections become empty because Java primitive/default binding, so sparse clients can unintentionally disable behavior.

## 9. Settings validation and secret masking

Admin settings views render the masked sentinel `************` instead of raw secrets. Update endpoints preserve the existing secret when exactly that sentinel is submitted; otherwise they overwrite the secret. This is positive UI hygiene but creates the usual full-replacement API semantics: submitting a sparse settings payload can clear secrets or turn booleans off.

Validation matrix:

| Settings family | Validator called? | External validation side effect | Not validated |
|---|---|---|---|
| Facebook ads | yes | live `/me/accounts` Graph call for nonblank token | pixel id format/channel suitability |
| Auto-publish | yes | none visible | published-from date, post-type vocabulary against ezyarticle reality |
| GA4 | no | none | measurement id format/API secret validity |
| TikTok | no | none | pixel code format/access-token validity |

## 10. Runtime verification integration

Runtime lane evidence is bounded but useful. The sandbox ran core 1.6.3 with omnichannel 0.0.4, ecommerce 1.6.2, ezyrating 0.4.6, ezysupport 0.6.4 and ezymail 0.3.4. No real Facebook/GA4/TikTok provider call was made or attempted; outbound payload/cursor behavior therefore remains artifact-only. The lane disclosed one fixture action — resetting the sandbox admin bcrypt hash by SQL because the bootstrap password was unavailable — which must not be interpreted as product behavior.

Runtime-confirmed facts:

1. zero `omnichannel_*` tables exist after install;
2. unauthenticated settings write returns fast 401;
3. all three outbound forwarding flags default false;
4. secret settings are stored as PASSWORD-type settings and were not echoed in observed responses; evidence records lengths only;
5. send-appender start, repeated start and stop returned 204 in the lane's sequence; auto-publish scheduler start/stop also returned 204;
6. empty-body writes returned 204 for TikTok, Facebook ads and auto-publish settings;
7. GA4 returned 400 for `{}` but 204 for `{"measurementId":"x","apiSecret":"y"}` while stored GA4 values remained length 0;
8. restart of the send-user-action appender produced no response within 8 seconds twice; the server itself remained responsive and subsequent start returned 204;
9. no customer-facing omnichannel route surface was observed.

Interpretation limits:

- The GA4 probe used the wrong JSON keys. Exact artifact field names are `ga4MeasurementId` and `ga4ApiSecret`; therefore length-0 persistence is consistent with ignored/mismatched keys, not proof of junk-value acceptance. The empty-body 400 mechanism is unresolved because artifact bytecode shows no dedicated GA4 validator call.
- Empty-body 204 on TikTok/Facebook/auto-publish is exact-payload evidence only. It does not prove arbitrary malformed values pass; Facebook does have a validator, but blank tokens bypass its live-token branch.
- Restart no-response is a reproducible endpoint behavior, not proof of a server crash or a specific deadlock. Artifact analysis explains two plausible hazards — a never-started worker and a stop-future race — but runtime did not establish which one fired.
- The lane's note that restart invalidates cached admin tokens is an operational fixture observation, not yet a verified product rule.
- Outbound provider payloads, cursor movement under provider failure, OAuth completion, developer-app/page validation and real posting remain untested because real external-provider calls were forbidden and no mock/intercept layer was built.

These limitations do not weaken the parent bytecode facts. They mean cursor loss, first-enable backlog skipping, cookie misattribution, quantity degradation and auto-publish skip-on-failure are artifact-confirmed but not runtime-observed end-to-end.

## 11. Migration and upgrade boundary

Because there are no plugin SQL scripts, 0.0.3→0.0.4 is operationally simple at the database-schema layer. The true upgrade risks are behavioral/configuration risks:

1. dependency alignment: 0.0.4 expects newer ecommerce/ezyarticle/ezysupport/ezyrating dependency pins;
2. startup writes: the plugin ensures a Facebook social-network row in ezysupport;
3. settings continuity: existing pixel/export settings remain in core settings and can immediately affect behavior once enable flags/appenders are enabled;
4. packaging: Rhino removal should not be treated as feature removal;
5. background-loop state: persisted started flags/cursors control whether scanning or auto-publishing resumes after restart;
6. secret/key custody: operator encryption-key changes may affect readability of password settings because no plugin re-encryptor is visible.

No evidence supports a destructive migration concern inside omnichannel itself.

## 12. Integration boundaries and operational interpretation

- Ezyrating supplies user-action history and cookie metadata. If ezyrating does not capture the correct platform cookies, omnichannel cannot reconstruct attribution later.
- Ecommerce supplies orders, order metadata, products, currencies, prices and categories. Incorrect ecommerce quick-checkout/user metadata flows directly into outbound marketing platforms.
- Ezyarticle supplies posts, slugs, publication timestamps and featured media for distribution.
- Ezysupport owns social-network rows, developer-app records, domain settings metadata and the password-reentry secret reveal endpoint.
- Ezymarketing is complementary rather than a direct dependency: ezymarketing manages campaigns internally; omnichannel is the external conversion/posting egress layer.
- Ezyoa is distinct: conversational messaging/bot channels, not broadcast page publishing or ad-pixel forwarding.

## 13. Operational safety guidance

Do not enable production use without compensating controls:

1. keep channel booleans and both loops off until credentials, consent policy and recovery procedures are explicitly configured;
2. treat Facebook/GA4 URLs as secret-bearing because credentials appear in query strings; audit proxy/access-log retention and redaction;
3. create and protect strong platform `encryption-keys.txt` before storing real tokens, and test key rotation in a copy because no plugin re-encryptor is visible;
4. do not call the send-user-action stop endpoint casually before runtime behavior is understood; use request timeouts/observability if testing it in a sandbox;
5. assume failed provider sends are lost; if conversion delivery matters, add external monitoring/replay procedures rather than relying on the cursor;
6. assume auto-publish failures are skipped; manually verify posting outcomes and cursor position after enabling;
7. implement consent/data-minimization outside the plugin or do not enable exports where consent is required;
8. expect weak click attribution until the `_ga`/`_fbp`/`_ttp` defect is fixed upstream or compensated in custom code.

## 14. Residual open questions

The following remain open because artifact alone cannot settle them or runtime coverage was blocked by the no-external-provider rule:

1. exact runtime mechanism behind GA4 empty-body 400 and exact-key malformed-value behavior;
2. exact cause of restart endpoint no-response in the lane sequence — never-started worker, stop-future race, or another blocking path;
3. whether correct `_fbp`/`_ttp` cookies are captured at all by ezyrating/ecommerce metadata in real browser flows;
4. end-to-end outbound payloads and cursor movement against a controlled mock provider;
5. OAuth completion, page-token exchange, manual page posting and per-page partial failure with real or mocked Meta responses;
6. developer-app/page CRUD validation and child-page cleanup semantics through ezysupport;
7. consent/opt-out integration upstream or downstream of the plugin;
8. key-rotation behavior for omnichannel password settings and ezysupport app secrets;
9. whether the global Facebook page-admin token can/should act as a valid Conversions API token in real Meta permission models;
10. quantity/fidelity acceptance by each provider and whether providers reject or merely misreport the degraded shapes.

## 15. Evidence index

- Independent artifact lane: [omnichannel-00x-artifact-crosscheck-2026-12-10.md](omnichannel-00x-artifact-crosscheck-2026-12-10.md), with parent correction banner.
- Supplemental artifact lane: [omnichannel-00x-supplemental-delta-2026-12-10.md](omnichannel-00x-supplemental-delta-2026-12-10.md), with parent correction banner.
- Matrix: [omnichannel-00x-crosscheck-matrix.json](omnichannel-00x-crosscheck-matrix.json).
- Parent direct-bytecode evidence is summarized inline; decisive facts include `_ga` use in Facebook/TikTok services, batch cursor advancement, first-start cursor initialization, stop-future blocking, auto-publish finally cursor advancement and validation asymmetry.
- Runtime evidence: [omnichannel-0.0.4-runtime-crosscheck-2026-12-10.md](omnichannel-0.0.4-runtime-crosscheck-2026-12-10.md), with parent correction banner; matrix: [omnichannel-0.0.4-runtime-crosscheck-matrix.json](omnichannel-0.0.4-runtime-crosscheck-matrix.json); redacted runtime captures: [runtime-evidence-omnichannel-2026-12-10/](runtime-evidence-omnichannel-2026-12-10/README.md).
