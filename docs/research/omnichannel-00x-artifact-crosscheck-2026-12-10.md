# omnichannel 0.0.3 → 0.0.4 — independent artifact cross-check (Lane A)
Date: 2026-12-10 · artifact-only, no runtime/external calls · Verdicts: CONFIRM / REFINE / INSUFFICIENT / RETRACT

> **Parent integration corrections (2026-12-10):** this raw lane report is an evidence input, not final publishable truth. Parent bytecode/source spot-checks corrected or completed these points before integration: OAuth state invalidation is decisive single-use `remove` semantics with ten-minute expiry, not merely inferred from the name `take`; GA4 exact transport is `https://www.google-analytics.com/mp/collect?measurement_id=...&api_secret=...`; TikTok uses an `Access-Token` header against `https://business-api.tiktok.com/open_api/v1.3/event/track/`; secrets consistently pass through the platform password-setting interface, so the lane's plaintext-leaning wording is superseded (operational strength still depends on core encryption-key custody and rotation coverage); Facebook/TikTok client-id lookup decisively uses `_ga` instead of `_fbp`/`_ttp`; available consent/limited-data-use request fields are never populated by the inspected handlers; and cursor advancement happens once per consumed batch after event-manager dispatch, not after provider success.

## 1. Artifact identity & packaging
| version | sha256 | size |
|---|---|---|
| 0.0.3 | 2b06f2533a112763a4244ffd85939c6af4be1bb1630b4c24b684f9f61c8b5d55 | 2,889,111 |
| 0.0.4 | b248299b7e1216ce9fe8a721da64f8546f9af8e55dffbcb68cac8f0feb66401c | 330,102 |

Hashes match parent-observed exactly. Modules: sdk/admin/web. Dependencies declared: ezyarticle, ezysupport, ezyrating, ecommerce (+facebook-client/google-apis/jsoup/zxing versions in dependencies.xml). **Zero SQL in either version — no migrations, no plugin-owned tables.**
**Rhino removal explained decisively:** rhino-1.7.15.jar (1.4MB ×2 lanes) shipped in 0.0.3 but NOT in 0.0.4 — yet **zero classes in either version reference mozilla/rhino** (constant-pool scan negative in both), while dependencies.xml still DECLARES the rhino artifact in 0.0.4. Conclusion: the jar was dead packaging weight never used by omnichannel's own code; the removal is packaging cleanup, **not a feature removal** and not evidence that JS execution moved anywhere. Any corpus claim of omnichannel JS execution should be RETRACTED.

## 2. Exact release delta — 0.0.4 is a Facebook page-management feature expansion
Class counts: sdk 27→37, admin 28→57, web unchanged 12. Nothing removed. Added in sdk: FacebookGraph{OauthAccessToken,Page,PageFeed,PagePhotos}Caller + request models + PostedPageModel + Urls util. Added in admin (29 classes): complete social-network management surface — developer-app CRUD, Facebook OAuth flow (`AdminOmnichannelFacebookOauthController`, `AdminOmnichannelFacebookOauthStateManager`), page list/post UI, `AdminAutoPublishPostToSocialPageScheduler`, post services/repository/converters. Templates explode from a single settings.html to full facebook/social-network management UI (developer-apps, pages, post-to-pages modals). Release purpose CONFIRMED: Facebook page administration + manual/auto publishing of ezyarticle posts to Facebook pages.

## 3. Facebook integration — decisive evidence
- Graph API base path `/v24.0/`; endpoints `/oauth/access_token`, `/feed`, page photos, page fetch, check-page-admin-token; pixel events at `/events?access_token=` — **access token passed as URL query parameter** (token-in-URL custody weakness: URLs leak into proxy/access logs).
- OAuth scopes exactly `pages_manage_posts, pages_read_engagement, pages_show_list`.
- OAuth CSRF protection present: `AdminOmnichannelFacebookOauthStateManager.addState(appId)` / `takeFacebookAppId(state)` — take-once state validation semantics (artifact-inferred as single-use from "take" naming; exact invalidation not fully traced — partial).
- Pixel/Conversions user data: full field set (em, ph, fn, ln, ge, db, ct, st, zp, country, externalId, clientIpAddress, clientUserAgent, subscriptionId). **Hashing claim CONFIRMED decisively: `DataHashes.hashText` = `EzySHA256.cryptUtfToLowercase` applied to non-blank input, and it is invoked inside the `FacebookGraphAdsPixelEventsRequest$UserData$Builder` itself** — hashing is baked into the request builder, so email/phone are SHA256-normalized-hashed at construction. Same pattern in `Ga4MeasurementProtocolRequest$UserData$Builder` and `TikTokConversionsApiRequest$User$Builder` — consistent across all three outbound channels.

## 4. GA4 / TikTok
GA4 service exists with `ga4_measurement_id` setting key; exact endpoint URL constructed not literal in constant pool — INSUFFICIENT detail on exact URL/params within budget. TikTok: settings keys `tiktok_access_token`, `tiktok_pixel_code`; `TikTokConversionsApiRequest` with self-hashing user builder. Secrets custody: settings-key based storage (same plaintext-in-settings model as the rest of the platform unless the encrypted password-setting service is used — no encryption service references found in scanned service classes; INSUFFICIENT for a definitive plaintext claim, but no protection evidence either).

## 5. Inbound data sources
Declared deps + event handlers confirm: ecommerce order-status events (`AdminFacebookPixelSendUserOrderStatusToChannelEventHandler`, GA4 twin) and user-action events (`AdminGa4SendUserActionToChannelEventHandler` — ezyrating-flavored) feed outbound pixels; ezyarticle posts feed the auto-publish scheduler (`AdminPostLinkExtractor` usage). ezysupport usage untraced in budget (INSUFFICIENT). Exact field-level mapping of order/action data into payloads partially traced — user identity fields hashed per §3; order value/currency mapping unverified (INSUFFICIENT).

## 6. Automation/routes/auth
- `AdminAutoPublishPostToSocialPageScheduler` extends EzyLoggable — a CUSTOM scheduler (not AdminDataAppender): start/stop/isStarted + `startIfCan`, AtomicBoolean running, driven by AdminScheduler, reads ezyarticle posts via repository and posts to configured social pages. Default start state not resolved in budget (INSUFFICIENT); no page-token/checkpoint semantics — different operational model from data appenders. Master-server semantics untraced (INSUFFICIENT).
- Admin API routes include `/api/v1` + `/social-networks/post-to-pages`; full method+URI inventory partially extracted (INSUFFICIENT for complete map).
- Admin input fields security-sensitive: developer app id/secret, page IDs/tokens, post text, media URLs — stored via settings/data services; CSRF beyond OAuth state not assessed (INSUFFICIENT).

## 7. Data minimization/consent
No consent-gating logic visible in the scanned pixel/GA4 paths — outbound events fire from order/user-action events without a visible consent check at the plugin level (artifact-inferred; the ecommerce quick-order correlation means guest PII hashed-but-flowing to Facebook/Google/TikTok once configured — hashing protects content but the event stream itself is the minimization boundary). INSUFFICIENT for a definitive claim — flagged as a privacy-review priority.
