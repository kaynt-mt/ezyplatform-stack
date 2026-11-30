# Open questions registry

**Purpose:** the single place where unresolved questions about the platform
accumulate. When an agent cannot verify something from the repo's research, it
goes here — never a guess in its place. When the maintainer answers, the answer
moves into the relevant deep-dive doc and the row is marked resolved.

**How to use:**

- **Before asking the maintainer anything**, scan this file — the question may
  already be recorded (or answered).
- **When you hit something unverifiable**, add a row: concrete question, why it
  matters, what you tried, what evidence would settle it.
- **Status values:** `OPEN` (unresolved), `ANSWERED-IN-DOCS` (official docs or
  artifacts settle it — cite where), `VERIFIED-DEV` (proven on a dev/sandbox
  instance — cite evidence), `ASK-MAINTAINER` (cannot be settled from inside;
  needs the platform team).

## Registry

| # | Question | Why it matters | Status | Evidence / notes |
|---|----------|----------------|--------|------------------|
| 1 | How is ezypayment's bank-transferred confirmation meant to be triggered — manual ops, provider webhook, or reconciliation integration? | Decides whether VN bank-transfer reconciliation is configuration or a build project | **ANSWERED-IN-DOCS** | Official docs (mirrored at `docs/plugins/official/ezypayment/03-sepay-integration.md`): SePay pushes balance-change webhooks to `https://<domain>/payment/verify/SEPAY`; orders auto-flip to `Paid` matched by transfer memo format `PAYUser{userId}Order{orderId}`. Auto-reconciliation is built-in configuration, not a build. Open residual: does Pay2S/PayFS have an equivalent webhook path, and what does `PUT .../bank-transferred` do that the webhook doesn't — see #2 |
| 2 | What is the role of `PUT /api/v1/{pay2s,payfs,sepay}/orders/{orderId}/bank-transferred` given that provider webhooks already auto-confirm? | The manual-confirm endpoint may be a fallback path for ops, or the primary path for gateways without webhook support | **VERIFIED-DEV** | [plugins/ezypayment.md](plugins/ezypayment.md): buyer-side declaration endpoint — user-authenticated (401 anonymous), owner-validated (404 for others' orders), SHA256-checksum-verified; moves order `WAITING_FOR_PAYMENT` → `WAITING_FOR_CONFIRM` (merchant review), NOT auto-confirm. It is the **fallback path** for when automatic detection misses a transfer |
| 3 | Does payment subscription renewal automation exist end-to-end? | Membership/subscription product viability without custom dunning | **ANSWERED-IN-DOCS** (partially) | Official docs (`07-giai-thich-co-che-hoat-dong-cua-subscription-trong-ezypayment.md`): renewal machinery EXISTS — background appenders watch order status, auto-activate/renew on PAID, reminder job scans upcoming expiry (default 7d before, 3 retries, 3d apart), expiry job marks EXPIRED. **But**: `autoRenew` and trial period are stored yet unused by runtime logic; actual notification delivery is delegated to integration layer via internal events; subscription never charges money itself. Residual: verify the reminder-to-notification chain end-to-end on dev — see #4 |
| 4 | When subscription reminder events fire, what delivers them to the user (email/notification/payment link) in practice? | The docs say notification is "integration layer outside" — whether ezymarketing/ezyoa/ezychat already consume these events decides how much glue a membership product needs | OPEN | Artifact scan showed ezyoa has payment-confirmation-notification event handlers; ezypayment verification confirmed `ezypayment_send_subscription_payment_request_notification` admin event fires from the renewal appender. Official ezyoa docs (mirrored) may cover the wiring; otherwise dev-verify |
| 5 | Which platforms does ezyoa target — is Zalo OA actually supported? | Whether ZNS/OA messaging is configuration vs greenfield build | **ANSWERED-IN-DOCS** + **VERIFIED-DEV** | Official ezyoa docs include the Zalo OA connection guide; dev verification ([plugins/ezyoa.md](plugins/ezyoa.md)) confirms `ZALO`+`ZALO_SANDBOX` handling-service options, real Open API v3/v4 endpoints in bytecode, ZNS template sender hitting `business.openapi.zalo.me/message/template` — **ZNS specifically is supported** (dedicated `ZaloDefaultTemplatedNotificationSender`); template approval remains external in Zalo OA admin |
| 6 | Is `/api/v1/system-event` bearer-authenticated by default, or open within the whitelist? | Security posture of the inbound event bridge — decides whether additional auth must be layered | **VERIFIED-DEV** | [plugins/graphql.md](plugins/graphql.md): endpoint is actually `/graphql/api/v1/system-event` on the **admin lane only** (web lane 404). Anonymous → `401 {"token":"invalid"}`; valid admin token + non-whitelisted event → `403`. Auth AND whitelist both enforced — secure by default |
| 7 | How granular is the admin role editor — can it restrict to specific API endpoints, or only to feature groups? | Whether least-privilege machine accounts are actually achievable | OPEN | ezylogin docs (mirrored) cover token management + 2FA but role granularity needs dev verification in role editor UI |
| 8 | Can web fetchers be invoked by anonymous users when `graphql.authenticated` is false — what stops abuse? | Security model of public script fetchers | OPEN | Official graphql docs mirrored — check `docs/plugins/official/graphql/` first, then dev-verify |
| 9 | What is the user access token TTL and is there a refresh flow for web users? | Session design for any customer-facing app | **VERIFIED-DEV** (partial) | [plugins/ezylogin.md](plugins/ezylogin.md): renewal `PUT /ezylogin/api/v1/access-token/renew` + revocation `DELETE /access-tokens` routes verified; observed TTL ~7 days on sandbox (created 2026-11-30 10:02, expired_at 2026-12-07 10:02). Scope model still undocumented |
| 10 | Does MCP connectivity work against a local dev instance, and what admin rights does it need? | Agent-operated platform workflows | **VERIFIED-DEV** | [plugins/graphql.md](plugins/graphql.md): admin bearer token sufficient — `GET /graphql/api/v1/mcp/tools` → 200 with **78 tools** enumerated. Exact per-tool feature-permission granularity unverified |
| 11 | Does ezymarketing expose a direct enroll-participant API (workflow/campaign) or only event-driven entry? | Programmatic lifecycle automation feasibility | **VERIFIED-DEV** | [plugins/ezymarketing.md](plugins/ezymarketing.md): direct enrollment EXISTS — `POST /ezymarketing/api/v1/campaign-participant-segments/add`, `POST /participant-segments/add`, `POST /workflow-runs/add` (direct execution trigger) all route-verified on sandbox |
| 12 | `graphql.enable` / `graphql.authenticated` exact behavior | Config surface for the script engine | **VERIFIED-DEV** | [plugins/graphql.md](plugins/graphql.md): `graphql.enable=true` both lanes, `graphql.authenticated=true` admin-lane in shipped properties; consistent with observed 401 enforcement on admin endpoints |
| 13 | How is `graphql.packages_to_scan` configured — does ecommerce storefront exposure need manual setup? | Headless-storefront/mobile-app feasibility | **VERIFIED-DEV** | [plugins/graphql.md](plugins/graphql.md): automatic — default scan covers ezyarticle+ecommerce web controllers; full storefront API surface verified mounted after graphql install with zero configuration; override key documented for custom packages |
| 14 | Marketplace serves ecommerce 1.6.0 + graphql 0.3.2 but the stack pins 1.5.9/0.3.1 — should pins move? | Every fresh install hits the pin-mismatch refusal | ASK-MAINTAINER | No incompatibility observed running ezypayment 0.2.5/graphql on ecommerce 1.6.0 (2026-11-30). Changelog for 1.5.9→1.6.0 unknown — maintainer knows whether pinning older is intentional |

## Resolved-and-moved archive

(Questions fully absorbed into deep-dive docs get summarized here with a
pointer, keeping the active registry short.)

- *2026-11-30: SePay reconciliation model, subscription renewal machinery,
  Zalo OA support — all three moved from OPEN to ANSWERED-IN-DOCS on the day
  the official marketplace docs were first mirrored (348 pages, 31 plugins).
  This validated the mirror-first ordering: three pivotal "verify on dev"
  items were settled by documentation before any dev work.*
