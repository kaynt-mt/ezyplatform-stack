# omnichannel

External channel management: social network connections, developer apps, cross-posting, and marketing-pixel/GA4 event forwarding.

- **Marketplace version on core 1.6.1:** `0.0.4` (admin+web lanes) · **Verified:** 2026-11-30 on sandbox (deps ezyarticle, ezysupport, ezyrating, ecommerce — all active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md) — runtime route inventory; no external channel was connected (needs real OAuth credentials). Earlier artifact scan (94/49 top-level classes per lane) folded in where marked.
- **Maturity note:** `0.0.4` with a four-plugin dependency chain — pilot required before production reliance.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Settings, per-channel + scheduler control** | ✅ routes | 9 admin API routes — including `PUT /settings/ga4` `/tiktok` `/facebook-ads` `/auto-publish-to-social-page-posts` + **controllable schedulers**: `PUT /settings/auto-publish-post-to-social-page-scheduler/start|stop` and `PUT /settings/send-user-action-to-channels-appender/start|stop|restart` — the event-forwarding appender is a named, controllable background process (check data-appenders for default state — same pattern as ezypayment/ezymarketing) |
| **Developer apps** | ✅ routes | 4 admin API routes — OAuth-app-style registration of external platform applications (`POST/DELETE /developer-apps`, `/{id}/pages`) — the plugin manages the developer-app credentials through which it acts on social platforms |
| **Social networks + cross-posting** | ✅ routes | 3 admin API routes including `POST /social-networks/post-to-pages`, `POST /social-networks/{id}/post-to-pages`, `POST /developer-apps/{appId}/post-to-pages` — **publishing content to external social pages from the admin** |
| Facebook OAuth flow | ✅ routes | `GET /facebook/oauth/callback` + `/facebook/oauth/connect/{id}` admin routes — the OAuth handshake machinery for connecting Facebook pages is implemented end-to-end (execute with real credentials: untested) |
| Event forwarding to ad platforms | 🫙 artifact | `AdminFacebookPixelSendUserActionToChannelEventHandler`, `AdminGa4SendUserActionToChannelEventHandler`, `...SendUserOrderStatusToChannelEventHandler` (+ TikTok service in web lane) — **platform events (user actions, order-status changes) forward to Facebook Pixel, GA4, TikTok** — the ad-attribution pipeline; handlers exist in bytecode, no event flowed in verification |
| Auto-publish scheduler | 🫙 artifact | `AdminAutoPublishPostToSocialPageScheduler` + the `auto-publish-to-social-page-posts` settings route — automatic cross-posting of new content exists; scheduling semantics ❓ unverified |
| **Zero own tables** | ✅ measured | no `omnichannel_*` tables in information_schema — all state (apps, credentials, connections) in `ezy_settings` |
| Scale | measured | 16 admin API routes |

## Entity model

No own tables — connections, developer-app credentials, and per-platform settings persist in `ezy_settings`. Implication: OAuth tokens live in the settings store (encryption-at-rest posture ❓ unknown — security-relevant for token custody, same question class as ezymail provider credentials).

## Integration surfaces

- **Admin APIs:** 16 routes under `/omnichannel/api/v1/` — settings per platform, developer-app CRUD, post-to-pages publishing.
- **Admin UI:** social-networks screens with Facebook-specific developer-app/page modals; OAuth connect/callback pages.
- **Event consumption:** handlers subscribe to platform-internal user-action and order-status events (artifact) — the inbound side of attribution forwarding.
- **Settings keys:** per-platform configuration (`ga4`, `tiktok`, `facebook-ads`, `auto-publish-to-social-page-posts`) persisted in `ezy_settings` — inspectable and scriptable through the core settings APIs like other plugins' configuration.

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Consumes ecommerce + ezyrating events** | declared dependencies plus the order-status/user-action event handlers: purchase and behavior events become Pixel/GA4/TikTok conversion signals — omnichannel is the egress half of the ezyrating analytics loop (ezyrating observes on-site, omnichannel reports off-site) |
| **Consumes ezyarticle content** | auto-publish-to-social pushes article posts to social pages — content distribution without manual copying |
| **Complements ezyoa** | ezyoa is conversational messaging channels (Zalo/Messenger/Telegram bots); omnichannel is broadcast publishing + ad-platform attribution — overlapping in "external platforms" but distinct machinery; both can coexist |
| **Pairs with ezymarketing** | campaigns measure cost internally (ezymarketing marketing-costs); omnichannel supplies the ad-platform conversion feedback those cost reports need — the integration is event-level, not API-level |

## Known gaps + open questions

- **No external platform was connected** — every row above is route-existence plus artifact evidence; the OAuth handshake, posting, and event forwarding are untested end-to-end. Requires real Facebook/TikTok/GA4 developer credentials — a sandbox-verification-blocked capability.
- Which social networks beyond Facebook/TikTok are implemented — the social-networks registry is pluggable by name; the full catalog ❓ unverified. (Zalo is notably absent here — it is ezyoa's territory, confirming the division of labor.)
- Token custody: encryption, refresh handling, expiry recovery — all unverified.
- Auto-publish trigger semantics (on publish? on schedule? which post types?) — unverified.
- GA4/TikTok settings exist as routes, but whether TikTok posting exists or only TikTok-pixel forwarding — unverified; the artifact scan shows TikTok service classes but no TikTok posting routes in the admin inventory.
- Whether posting supports media attachments or text-only — unverified, decisive for real social publishing.
- Rate-limit / failure handling when a platform API rejects a forwarded event or post (retry? dead-letter? silent drop?) — unverified; same durability question class as the platform's outbound webhooks.

## Evidence log — 2026-11-30

1. Installed omnichannel 0.0.4 on the sandbox compose project with its four dependencies, activated, restarted; admin+web 200.
2. Route inventory: **16 admin API routes** from live admin-server.log — families: settings 9, developer-apps 4, social-networks 3.
3. Tables: **0 `omnichannel_*` tables** in information_schema — settings-backed design confirmed.
4. Carried forward from artifact-scan run: admin `/omnichannel/social-networks` → 200; Pixel/GA4 event-handler classes, Facebook OAuth controllers, auto-publish scheduler class.

[Back to the plugin index](README.md)
