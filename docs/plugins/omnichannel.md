# omnichannel

External channel management: Facebook developer-app/page administration, article cross-posting, and marketing-pixel/GA4/TikTok conversion-event forwarding.

- **Marketplace version:** `0.0.4` (admin+web lanes, Java 1.8, free) · **Deep dive:** [../research/omnichannel-deep-dive-2026-12-10.md](../research/omnichannel-deep-dive-2026-12-10.md)
- **Evidence class:** artifact + bounded isolated runtime on core 1.6.3. No real Facebook/GA4/TikTok provider call, OAuth completion or external post was attempted.
- **Operational verdict:** useful integration surface, but **unsafe for production-like marketing-data export or unattended social publishing without compensating controls** because click attribution is miskeyed, event delivery is lossy, consent/limited-data-use is not enforced, and the appender control plane has a reproducible no-response hazard.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Settings + scheduler control | ✅ runtime routes | 9 settings/control admin API routes: Facebook ads, GA4, TikTok, auto-publish settings, auto-publish start/stop, send-user-action appender start/stop/restart |
| Facebook developer-app/page operations | ✅ routes, external behavior untested | list/delete developer apps, list pages, fetch page id; creation/editing of app/page records is composed through generic ezysupport social-network machinery |
| Facebook OAuth connect/callback | 🫙 artifact | scopes exactly `pages_show_list,pages_manage_posts,pages_read_engagement`; in-memory single-use state with 10-minute expiry; short-lived token exchanged for long-lived token |
| Manual posting to Facebook pages | 🫙 artifact | feed vs photo posting, per-page partial errors; no real posting tested |
| Auto-publish ezyarticle posts | 🫙 artifact + control runtime | custom cron scheduler; default daily 17:00 for POST/BLOG/NEWS; cursor advances even when posting fails, so failures are skipped rather than retried |
| Behavioral/order event forwarding | 🫙 artifact, outbound runtime blocked by no-egress rule | VIEW/ADD_TO_CART and PAID order histories map to Facebook Pixel, GA4 and TikTok events |
| Zero plugin-owned tables | ✅ artifact+runtime | zero SQL scripts and zero `omnichannel_*` tables; state lives in core settings, ezysupport social-network rows/metadata, domain metadata and ecommerce/ezyrating source data |
| Web/customer API surface | ✅ runtime/artifact positive | no omnichannel web controller and no customer-facing route surface observed |
| Scale | measured | exactly 16 unique admin API method+URI routes |

## Critical boundaries

1. **Attribution defect:** direct bytecode proves Facebook/TikTok read `_ga` rather than `_fbp`/`_ttp`; Facebook then writes the result to `fbp`, TikTok to `ttp`. Correct click cookies are not consumed. GA4 is the only service using `_ga` correctly.
2. **Privacy is narrower than “raw email/phone export” but still broad:** email/phone are SHA256-hashed inside all three request builders, yet Facebook/TikTok export raw IP/user-agent, TikTok exports raw user UUID as `externalId`, and all channels export behavioral/order/product context. GA4 sends user-agent as transport header and hashes `user{id}`.
3. **No plugin-level consent enforcement:** request models contain Facebook data-processing/opt-out, GA4 non-personalized-ads and TikTok limited-data-use fields, but handlers never populate them. Only global channel booleans and domain credential presence gate export.
4. **Lossy cursor pipeline:** batches up to 100 rows are dispatched, then cursors persist. Provider exceptions are caught per row, so failures do not block cursor advancement and no retry/dead-letter exists. First enablement starts at current max ids and skips historical backlog.
5. **Control-plane hazard:** runtime observed restart produce no response within 8 seconds twice. Artifact shows a blocking stop-future design plus a race/never-started-worker hazard. Treat restart/stop as operationally dangerous until upstream fixes it.
6. **Credential transport:** Facebook Pixel and GA4 put credentials in URL query strings; TikTok uses an `Access-Token` header. Treat Facebook/GA4 request URLs as secret-bearing in proxies/logs.
7. **Secret custody is mixed-positive:** secrets pass through password-setting interfaces and are not echoed in observed runtime responses, but protection depends on platform encryption-key custody; no omnichannel re-encryptor is visible.

## Validation/runtime facts

- Runtime positive controls: unauthenticated settings write → fast 401; all outbound forwarding flags default false; send-appender start/repeated-start/stop and auto-publish start/stop returned 204 in the lane sequence.
- Empty-body settings writes returned 204 for TikTok/Facebook/auto-publish. This is exact-payload evidence, not proof that every malformed value is accepted.
- GA4 empty body returned 400 while a wrong-key probe returned 204 but stored length-0 values; because exact keys are `ga4MeasurementId`/`ga4ApiSecret`, the probe does not prove junk-value acceptance. Artifact still proves no dedicated GA4/TikTok semantic validator.
- Facebook settings validation can call live Graph `/me/accounts?access_token=...` for a nonblank token. Do not submit fake nonblank tokens in a sandbox with live egress.
- Sparse settings PUTs are replacement-style writes: omitted booleans become false and non-masked blank secrets can clear stored secrets.

## Integration boundaries

| Relationship | Detail |
|---|---|
| Consumes ezyrating | user-item action histories and cookie metadata feed behavioral exports |
| Consumes ecommerce | PAID order histories, order request metadata, products/prices/categories/currencies feed purchase exports |
| Consumes ezyarticle | published posts/featured media feed manual and automatic Facebook page posting |
| Depends on ezysupport | social-network rows, developer-app/page records, domain-setting metadata and password-reentry secret reveal machinery |
| Complements ezymarketing | ezymarketing manages campaigns internally; omnichannel is external ad-platform/social egress |
| Distinct from ezyoa | ezyoa is conversational messaging/bots; omnichannel is page publishing + ad conversion APIs |

## Operational guidance

Do not enable exports or auto-posting until you have: explicit consent/data-minimization controls, strong platform encryption keys, proxy log redaction for query-string credentials, a manual replay/recovery procedure, and a decision about the broken click-attribution cookie keys. See the [maintenance playbook section](../maintenance-playbook.md#85-omnichannel-004-operational-emergency-checks-2026-12-10) before production-like use.

## Evidence log — 2026-12-10

1. Compared marketplace artifacts 0.0.3→0.0.4; hashes and class/package deltas are recorded in the deep dive. Rhino removal is dead packaging cleanup, not feature removal.
2. Independent artifact lane and supplemental bytecode round cross-checked packaging, hashing, token transport, cursor semantics and validation.
3. Parent direct `javap` verified the decisive cookie bug, first-start cursor behavior, batch cursor advancement, stop-future hazard and auto-publish finally cursor advancement.
4. Runtime lane verified zero tables, auth positive control, privacy-safe defaults, PASSWORD-type custody/no echo, scheduler control responses and restart no-response; no external provider was contacted.
5. Main report: [../research/omnichannel-deep-dive-2026-12-10.md](../research/omnichannel-deep-dive-2026-12-10.md); lane inputs: [artifact](../research/omnichannel-00x-artifact-crosscheck-2026-12-10.md), [supplement](../research/omnichannel-00x-supplemental-delta-2026-12-10.md), [runtime](../research/omnichannel-0.0.4-runtime-crosscheck-2026-12-10.md).

[Back to the plugin index](README.md)
