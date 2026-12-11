# Integration surfaces — what you can use WITHOUT building a plugin

> **Track B — evidence / mechanism / gap.** Verified inventory + gap map: answers "what integration surfaces actually exist and work, verifiably?" For the how-to-integrate playbook, see the Track A docs in the [docs index](README.md#the-two-research-tracks).

**Read this before writing any code.** The most common mistake when building on
EzyPlatform is jumping straight to "build a custom Java plugin" when the answer
might be: install existing plugins, create a system account with an access token,
and wire things together through APIs, webhooks, or admin-authored scripts that
already exist. This document is the inventory of those surfaces — the reuse-first
reference. It exists because the platform's composable surface area is much
larger than its documentation suggests.

**Relationship to the official tooling (read first):** the reuse-first philosophy of this document
is the same one the maintainer builds into its tooling. Before designing any integration, read the
canonical reuse ladder in
[`../skills/upstream/ezy-develop/references/plugins.md`](../skills/upstream/ezy-develop/references/plugins.md)
(business-need → plugin → tables/services to reuse) and the build workflow in
[`../skills/upstream/ezy-develop/SKILL.md`](../skills/upstream/ezy-develop/SKILL.md) — whose step 6 is
literally "look at what exists; do not invent tables or classes that already exist", with the same
ordering (plugin feature → core tables → plugin tables → new table). **This document is the
evidence-verified, cross-cutting detail layer on top of that foundation** — it verifies which of those
surfaces actually work and how, and maps the gaps the maintainer does not document. It does not replace
the maintainer's reuse guidance; it assumes you have read it.

**Relationship to other docs:**
- [core-admin-api.md](core-admin-api.md) — the platform's **own** REST surface (297 core routes: identity, settings, media, project/plugin lifecycle, server control, introspection) independent of any plugin. Most platform-level remote operations run over this. Read it together with this doc.
- [feature-matrix.md](feature-matrix.md) — the per-capability lookup across all deep-dived plugins (24+ as of 2026-11-30). This doc is the cross-cutting pattern layer; the matrix is the per-plugin index.
- [maintenance-playbook.md](maintenance-playbook.md) — operations including the **default-OFF appender census** — critical context: API-triggerable automation often needs its appenders started first.
- [research/core-service-reuse-boundaries.md](research/core-service-reuse-boundaries.md) —
  reuse-vs-own decisions *inside* a Java plugin you do build. This doc covers the
  layer before that: *whether you need the plugin at all*.
- [plugins/integration/](plugins/integration/) — per-plugin SPI deep-dives for
  when you do integrate programmatically.
- [use-cases/](use-cases/README.md) — archetype analyses; each references back
  here for what can be reused.

**Evidence discipline:** claims are grounded in the marketplace artifacts
themselves (jar inspections of graphql 0.3.2, ezylogin 0.4.8, ezypayment 0.2.5,
ezychat 0.3.9, ezyoa 0.4.3 on core 1.6.1), the official marketplace documentation
(24 doc pages of the graphql plugin, read in full), and the stack's runtime test
reports. Unverified items are marked **[VERIFY]** with the cheapest way to verify.

---

## The reuse ladder — check these in order before building

```
1. EXISTING PLUGIN FEATURE     — does a marketplace plugin already do it?
2. CONFIGURATION               — is it an admin setting in an installed plugin?
3. ADMIN-LEVEL API             — can an integration layer call existing REST APIs
                                 with a system-account access token?
4. OUTBOUND WEBHOOKS           — can the platform push events to your system?
5. INBOUND EVENT BRIDGE        — can your system fire handlers inside the platform?
6. LOW-CODE FETCHERS/HANDLERS  — can the logic live in admin-authored scripts
                                 (Rhino JS) instead of compiled Java?
7. CUSTOM JAVA PLUGIN          — only when 1-6 genuinely cannot carry the need
```

Most of this document is the factual inventory for rungs 1-6. The custom plugin
rung is covered everywhere else in this repo — this doc is deliberately about
everything else.

---

## 1. Machine identity — the system account pattern

**The single most important reuse primitive.** Almost every admin API in every
plugin is callable programmatically with an admin access token. You do not need
plugin code to integrate with the platform — you need a token.

### Facts (verified from ezylogin 0.4.9 artifact + official guides; see the 2026-12-10 deep-dive for user-lane token/session and OIDC custody caveats)

- Admin authentication issues access tokens stored server-side (the
  `ezy_admin_access_tokens` mechanism per the official admin-authentication
  guide); the browser session carries token cookies; **API calls authenticate
  with `Authorization: Bearer <token>`** — confirmed working across the entire
  ezy-* CLI tooling (ezy-sync/publish/media/mail all use exactly this).
- The token is visible at `/admins/me` — click to reveal, confirm with password.
- **EzyLogin adds first-class access-token management**: multiple named tokens
  per admin, with **type** and **status** fields per token (the admin profile
  fragments `profile-admin-access-tokens`, `profile-add-admin-access-token`,
  `profile-edit-admin-access-token` are the management UI; API
  `PUT /api/v1/admin-access-tokens/{id}` updates them).
- **Auto-renewal** exists: per-admin toggle `allow-auto-renewal-access-token`
  (API `PUT /api/v1/admins/{username}/allow-auto-renewal-access-token`) plus the
  `AdminRenewAdminAccessTokenAppender` background appender — tokens can be
  renewed rather than recreated per device.
- Admin roles are real RBAC: `@EzyFeature` permissions gate each API. A system
  account can be created as a limited-role admin. **Do not use the superadmin's
  token for automation** — create a dedicated admin (e.g. `svc-integration`),
  grant only the features needed, use its token. **[VERIFY]: exactly how granular
  the role editor gets per-plugin — inspect `/admins/roles` on your runtime.**
- User-side equivalents exist too: web users have access tokens
  (`PUT /ezylogin/api/v1/access-token/renew`, `DELETE /ezylogin/api/v1/access-tokens`),
  and OAuth2 client registrations with `owner_type`/`owner_id` scoping.

### What this unlocks

Every `AdminApi*` controller in every installed plugin becomes an integration
surface. Examples from the verified artifact scan:

| Domain | Example existing admin APIs |
|---|---|
| Content | full ezyarticle posts/fragments CRUD (the entire ezy-sync/publish tooling is built on these) |
| Commerce | products, orders, shops, sellers, exchange rates, vouchers, warehouses — 413 admin endpoints in ecommerce alone |
| CRM | customers, user groups, tags, assigned staff, custom data |
| Chat | channels, messages, pins, reactions — full admin control |
| Marketing | campaigns, workflows, segments, advertisements |
| Payment | payment plans, subscriptions (`POST /api/v1/payment-subscriptions/add`) |
| Mail | templates, send, resend, delivery services |

**The posture shift: before writing a plugin feature, ask "can an operator (or an
external system with a system-account token) already do this through the admin
API?"** If yes, your integration work may be configuration + scripting, not Java.

---

## 2. The GraphQL plugin — the platform's low-code engine (free, 0.3.2)

This is the most under-documented major surface in the ecosystem. The graphql
plugin is not a GraphQL server in the usual sense — it is a **low-code runtime**
with five distinct capabilities. Install: `dependencies=ezyarticle,ecommerce`
(declared); free on the marketplace.

### 2a. Script fetchers — admin-authored API logic without Java

- **What they are**: GraphQL fields whose logic is **Mozilla Rhino JavaScript
  stored as CMS posts** (slug = field name, summary = JSON schema of args/response,
  content = the script). This is why the plugin depends on ezyarticle — posts
  give it storage, draft/publish lifecycle, and versioning-adjacent workflows.
- **Served at** `POST /graphql` on the web runtime (body: `query`, `variables`;
  custom parser — use `{ my_fetcher(id: $id) { * } }` form, no typed variable
  declarations). Web authentication is the normal session/cookie context;
  per-fetcher login-required flags exist as query metadata, and scripts can
  check `userId`/`userRoles` themselves.
- **Script environment**: `queryArguments` (Java Map — `.get('name')`), `query`,
  `requestArguments`, `userId`, `userRoles`, `getBean(name)` — **this is the
  power and the danger: scripts can call any bean in the JVM they can name**,
  including all plugin services. Admin fetchers additionally get `adminId`/`adminRoles`.
  `properties`, `logger` available. No npm/require/async.
- **Hot reload**: scripts re-read from DB per request — no build/deploy/restart
  cycle. Iteration speed is orders of magnitude faster than Java plugin dev.
- **Segregation**: web fetchers (public `/graphql`) vs admin fetchers (separate
  post type, admin context, never exposed publicly). Use web-scoped beans in web
  fetchers, admin-scoped in admin fetchers.
- **Not read-only**: official docs demonstrate CRUD fetchers (a full task app in
  the Chapter 9 example). The read-only restrictions apply only to the separate
  data-fetching MCP tool (2d), not to fetcher scripts.
- **Governance**: authoring requires admin permission; drafts never execute;
  publication is the deployment gate. Treat published fetchers as production code:
  review them, because they are effectively unprivileged inside the JVM.

**When this replaces a custom plugin:** thin read APIs over existing data, glue
endpoints for a frontend, form handlers, simple write operations composed from
existing plugin services, template-time server functions. When it does not:
correctness-critical state machines, concurrency-sensitive writes, heavy domain
logic, anything needing real transactions or tests — see §7.

### 2b. Event handler scripts — logic triggered inside the platform, no Java

- Same post-based authoring for **event handlers**: `eventName` + Rhino script
  with `eventData` (Java Map). Handlers fire when platform/modules fire the event
  internally — they are **not** HTTP endpoints by themselves.
- Resolution: first non-null result wins; return null/undefined to defer.
- Events are enumerable: MCP tools `get_admin_event_schema`/`get_web_event_schema`
  list what exists (module-registered events like ecommerce's order-notification
  events, pre-registration validation hooks, media hooks...).
- **Ezy Functions** special case: handlers named `ezy_function_*` callable from
  Thymeleaf templates server-side (`ezyfunctions.call('short_name')`) — server-
  rendered dynamic data in pages without Java.

### 2c. System endpoints — OUTBOUND webhooks to other systems

**Correcting the most common misreading of this feature**: system endpoints are
not configurable inbound APIs. They are **outbound webhook targets** — URLs of
*other* systems that this instance POSTs events to.

- Data model (0.3.2 artifact, `graphql_webhooks` table): `event_name`,
  `webhook_type`, `endpoint_url`, `bearer_token` (**encrypted at rest** since
  0.3.2), `description`, `status` (ACTIVATED/inactivated — 0.3.2 replaced the
  older visible/hidden semantics; **endpoints created pre-0.3.2 do not migrate —
  re-add after upgrade**, per release notes).
- Flow: business modules fire the internal `ezy_system_event` with payload
  `{"eventName": ..., "data": {...}}` → the relay enumerates active endpoints of
  type `SYSTEM_ENDPOINT` → POSTs the payload to each with
  `Authorization: Bearer <token>` → failures log warnings and the relay continues
  with the others (no retry, no durable queue — fire-and-forget).
- Documented intent: "**Đây là một trong những tính năng cần thiết để EzyPlatform
  hoạt động trong môi trường microservices**" — this is the platform's built-in
  inter-instance/system event-push mechanism. The canonical receiver is another
  EzyPlatform instance's `/graphql/api/v1/system-event` (see 2d) or any compatible endpoint.
- Real example: ecommerce fires order-notification events with
  `eventName = ezy_sytem_event_user_order_notification` — **the typo `sytem` is
  in the actual constant; use exact strings**, the docs warn explicitly.
- Reliability posture: **this is not a durable eventing system** — no outbox, no
  retries, no delivery guarantees. For money-critical flows you still need your
  own durable pattern. For notifications, sync hints, cache invalidation, audit
  mirrors — it is exactly the right weight.

### 2d. Inbound event bridge — `/graphql/api/v1/system-event`

- External systems (or other instances) POST `{"eventName": ..., "data": {...}}`
  → the platform looks up handlers (Java singletons first, then published script
  handlers) → first non-null result becomes the response (204 if none).
- **Whitelist-gated**: only event names in the `allowing_handling_system_event_names`
  admin setting are accepted; everything else gets 403.
- **Authentication — verified 2026-11-30** ([plugins/graphql.md](plugins/graphql.md)):
  the endpoint lives on the **admin lane only** (web lane 404 both anonymous and
  token). Anonymous POST → `401 {"token":"invalid"}`; valid admin token + a
  non-whitelisted event → `403` with the `eventName` error key. **Both auth AND
  the whitelist are enforced** — secure by default. Federation implication:
  instance-to-instance event exchange requires the receiving instance's admin
  token + whitelisted event names — configuration-only.
- **This pair (2c+2d) is the federation-relevant discovery**: two instances can
  exchange events with zero custom code — outbound system endpoints on one side,
  inbound whitelisted event bridge on the other. See the federation doc's reuse
  revision for how much of the custom work this absorbs.

### 2e. Data fetching — controlled read-only SQL/JPQL

- Through the MCP tool `admin_graphql_data_fetching` (admin-authenticated,
  feature-permission-checked): `queryType` SQL|JPQL, `queryString` must be a
  single SELECT — enforced: no multi-statements, no comments, no DDL/DML, no
  lock clauses, no system schemas (`information_schema`, `mysql`, etc.), no
  dangerous functions (`sleep`, `benchmark`, `load_file`...), length-limited,
  execution timeout, `limit` max 1000. Rows return as arrays in SELECT order
  (no column metadata — alias explicitly).
- Companion: `GET /graphql/api/v1/sql-scripts` returns concatenated migration SQL from
  all active modules — the schema-discovery mechanism (agents read real table
  names instead of guessing; `information_schema` is blocked by design).
- The direct (non-MCP) admin HTTP API **`POST /graphql/api/v1/fetch-data`** is
  **probe-verified** — see [plugins/graphql.md](plugins/graphql.md). Body
  `{"queryType":"JPQL","queryString":"SELECT ...","limit":N}` → `{"success":true,"rowCount":N,"rows":[[...]]}`.
  **Important:** queries are JPQL against entity names, not raw SQL against table
  names — raw SQL fails with SQLGrammarException. Rows return as arrays with no
  column metadata (alias explicitly). Correct mount is `/graphql/api/v1/`, not
  `/api/v1/`.

### 2f. MCP server — the platform as an AI-agent toolset

- JSON-RPC 2.0 at `POST /graphql/mcp` (plus `/mcp` alias; a separate web-runtime
  MCP server setting exists in 0.3.2). Auth: admin bearer token; the server
  injects `adminId`/roles/token into tool params — agents never pass adminId.
- **Event-driven adapter**: every MCP capability is an event handler named by
  convention (`<tool>_mcp_tool_event` + schema) — extensible without touching
  the controller. Registry cached in memory; new MCP handlers need a plugin restart.
- Shipped tool families: schema discovery (class/event/view/swagger/ezy-function
  schemas for both admin+web), `get_sql_scripts`, data fetching, **fetcher
  authoring** (create draft → validate → preview schema → save/publish),
  **event-handler authoring**, server info, ecommerce helpers (checkout-link
  prompt, product price), skill library. Guide resources teach agents safe
  authoring workflows.
- **Why this matters for this repo's agents**: an agent connected to an instance's
  MCP server can inspect live schemas, read real data, author fetchers/handlers,
  and iterate — the feedback loop that Java plugin development entirely lacks.
  Treat it as the primary agent-integration channel.

### GraphQL plugin honest limits

- The GraphQL API does NOT auto-expose plugin entities — schema = registered
  fetchers only. REST exposure of existing plugin controllers is a separate
  mechanism: `graphql.packages_to_scan` config lists controller packages
  (defaults cover ezyarticle+ecommerce web controllers), applied at web restart.
  This is the **low-code way to turn on REST APIs for installed plugins** —
  central to the official low-code workflow.
- No hardening/rate-limit documentation for public fetcher invocation
  **[VERIFY before exposing write-fetchers publicly]**.
- `graphql.enable` / `graphql.authenticated` keys exist in `graphql.properties` —
  **verified 2026-11-30** ([plugins/graphql.md](plugins/graphql.md)):
  `graphql.enable=true` on both lanes (gates the lane); `graphql.authenticated=true`
  on the admin lane — admin GraphQL requires auth, consistent with the observed
  401 enforcement.
- Version caveat: the stack's plugin catalog documents 0.3.1; marketplace now
  serves **0.3.2** (2026-11-30) with the webhook-table migration. Pin knowingly.

---

## 3. The per-plugin API inventory — what already exists

From the verified artifact scan (all on core 1.6.1). This is a sample — the full
scan found hundreds of endpoints. The point: **large areas of "custom" integration
are already admin-API-complete**.

| Plugin | Key existing surfaces | Notes for integration |
|---|---|---|
| **ezypayment** 0.2.5 | Checkout pages for **Pay2S, PayFS, SePay, PayPal** (`/checkout/pay2s` etc.); order bank-transfer confirmation endpoints (web lane, user-authenticated) `PUT /api/v1/{pay2s,payfs,sepay}/orders/{orderId}/bank-transferred`; payment plans + subscriptions full CRUD (admin lane `GET/POST/PUT /ezypayment/api/v1/payment-plans[/add]`, `/ezypayment/api/v1/payment-subscriptions`); web lane `POST /api/v1/ezypayment/subscriptions/create-from-product` | **✅ VERIFIED 2026-11-30 — see the [deep-dive](plugins/ezypayment.md).** Bank-transferred = buyer-side declaration to merchant-review state, distinct from the also-existing automatic webhook detection pipeline (`/payment/verify/{code}`). Renewal automation exists (3 appenders) but is **off by default** — start via data-appenders API. **Mount correction: admin APIs are at `/ezypayment/api/v1/...`, not `/api/v1/...` — the web lane has no plugin prefix** (verified: `/api/v1/payment-plans` admin-shaped path → HTML error; `/ezypayment/api/v1/payment-plans` → JSON 200). Vietnamese providers Pay2S/SePay already integrated, incl. automatic detection machinery |
| **ezyoa** 0.4.4 | OA service management; `POST /api/v1/oa-services/{code}/send-message`, `send-notification`, `send-extension-message`, `send-task-list-message`; `fetch-all-followers`; webhook endpoints `GET/POST /api/v1/oa/{code}/webhook`; notification templates with CRUD; event handlers `AdminSendOaMessageEventHandler` + payment-confirmation notification handlers | **⚠️ CORRECTED 2026-12-10 — see the [deep-dive](plugins/ezyoa.md).** Genuine Zalo OA integration, not an abstract layer, but not reliable/privacy-safe as-is because of the follow-up enum crash, webhook-secret dependence, active-template/script boundary and missing suppression/audit controls: `handlingService` options exactly `MESSENGER, TELEGRAM_BOT, ZALO, ZALO_SANDBOX`; real Zalo Open API v3/v4 endpoints in bytecode + ZNS templated-notification senders hitting `business.openapi.zalo.me/message/template`; webhook ingress, template management, and payment-confirmation-notification event handlers built. The "6-8 weeks Zalo integration" in use-case docs is obsolete — the work is OA setup + credentials + template approval, not greenfield development |
| **ezychat** 0.3.9 | Full channel/message CRUD on both admin and web lanes; **outbound webhook ingress `POST /ezychat/api/v1/webhooks/{id}/{token}/messages`** — external systems post messages into channels with a per-webhook token | Cross-system message injection exists today — no custom code needed to pipe external events into chat channels |
| **ezymail** 0.3.4 | Direct compose `/send`/`/save`, template CRUD, templated-mail system event, resend, provider test sends, tracking/unsubscribe | **⚠️ HIGH-RISK — see the [deep-dive](plugins/ezymail.md) before integrating.** Direct compose works only with exact key `attachmentMediaIds` (use `[]` when empty); omitted/null causes a 500 NPE. `/send` renders inline content and does not server-load templates. Templated system events require `toEmails` as a list of strings; recipient entity ids/types are metadata-only and do not resolve recipients. `JAVASCRIPT` and correctly written THYMELEAF content execute server-side, so compose/template permissions are code-execution-equivalent. Mount correction: admin APIs at `/ezymail/api/v1/...`, not `/api/v1/...` |
| **ezymarketing** 0.3.8 | Campaigns, segments, workflows/runs/triggers, follow-up workflows, ads, costs, conversion ingestion, short URLs — broad admin/web automation surface | **⚠️ VERIFY BEFORE INTEGRATING — see the [deep-dive](research/ezymarketing-deep-dive-2026-12-10.md).** Campaign/segment/workflow APIs exist, but follow-up enrollment is trigger/event-driven only and a previously cited “direct follow-up enrollment” interpretation of workflow-run creation is wrong. Dynamic segment fetch scripts are arbitrary JPQL read surfaces, workflow scripts reach core JavaScript, conversion ingestion trusts tracking codes for attribution, and short URLs lack scheme/status validation. Use strict role separation and sandbox rehearsal before composing automation |
| **ezyseo** 0.1.2 | 8 admin APIs (links/settings/sitemap regeneration) + crawler-facing robots and `/api/v1/sitemaps[/linkType]`; zero own tables | **⚠️ VERIFY BEFORE INTEGRATING — see the [deep-dive](plugins/ezyseo.md).** `seo_management` is server-side JavaScript-execution-equivalent through the converter and carries a bounded filesystem-write primitive through the sitemap writer. The public sitemap route is runtime-confirmed conditional encoded `.xml` traversal once the lexical intermediate directory exists. Settings PUT is replacement-style, XML is unescaped, atomicity/cleanup are absent, and stale sitemap files can remain public. Integrate only behind strict role/proxy control and monitor generated files rather than trusting 204 |
| **ezyrating** 0.4.6 | 48 admin APIs + 10 web routes for ratings, behavior ingestion, statistics, journeys, attribution and settings; trusted system-event ingestion; embed/main JS widgets | **⚠️ HIGH-RISK — see the [deep-dive](research/ezyrating-deep-dive-2026-12-10.md).** Rating/action capture is powerful but untrusted input: anonymous victim attribution, nonexistent items, bogus types/outlier points, cooldown bypass and stored feedback XSS are runtime-proven. Settings PUT is destructive/nontransactional for sparse bodies, Excel import is partial browser fan-out, aggregation is nontransactional, and revenue attribution depends on watermark/currency assumptions. Integrate only behind edge rate/CORS controls, strict roles, output sanitization and reconciliation monitoring |
| **ezycrm** | Customers, tags, groups, assigned staff, custom data key-value | Customer records API-complete |
| **task** | Issues, sprints, campaigns, KPI — full CRUD surface | Despite being young (see work-plugins.md), the API surface is broad |
| **meeting** 0.0.1 | Meetings, invitations/guest access, notes/transcripts/chat, physical rooms, virtual backgrounds, provider management, embedded LiveKit/Jitsi host setup | **⚠️ HIGH-RISK / NOT A COMPLETE CONFIDENTIAL-MEETING BOUNDARY — see the [deep-dive](research/meeting-deep-dive-2026-12-10.md).** Useful orchestration APIs exist, but moderation is split across meeting rows, ezychat membership and provider bearer tokens. Runtime proves banned participants can still post to the meeting-created private ezychat channel, kick is immediately rejoinable, provider failure leaves JOINED residue, and guest registration creates anonymous users before passcode validation. Provider setup is privileged host/supply-chain administration. No real media session has been verified |
| **ezychat** 0.4.2 | Channels/messages/support profiles, realtime socket commands, webhook ingress, protected media, notification devices/services, presence, polls/reminders, MLS-shaped E2EE orchestration | **⚠️ HIGH-RISK PRIVACY/REALTIME SUBSTRATE — see the [deep-dive](research/ezychat-deep-dive-2026-12-10.md).** Strict token/membership controls and protected-media enforcement are real, but server-side E2EE is opaque orchestration rather than verified cryptography. Runtime proves cross-channel device metadata enumeration, global device-token rekeying, replayable token-only webhooks, destructive settings replacement, and fragile socket startup. Do not use as a confidential-chat boundary without client crypto verification and upstream authorization fixes |
| **ezylogin** 0.4.9 | Registration/login/reset, anonymous/open registration, access/socket tokens, 2FA, sessions, CLI device authorization, inbound OAuth/SSO, user/admin OIDC-shaped provider lanes | **⚠️ HIGH-RISK IDENTITY TRUST BOUNDARY — see the [deep-dive](research/ezylogin-deep-dive-2026-12-10.md).** Positive controls include strong CLI PKCE design, working user TOTP partitioning, encrypted TOTP secrets, reset cleanup, and OIDC revocation. Runtime also proves exact anonymous account enumeration, absent default lockout, persistent/replayable plaintext browser auth codes, plaintext access/refresh tokens, missing PKCE, non-rotating refresh tokens, broken PAR, pre-2FA token persistence, cookie weaknesses and session/token divergence. Downstream plugins inherit these properties |
| **ecommerce** 1.6.0 | Catalog, orders, checkout, vouchers, warehouses, commissions, affiliates, invoices — full inventory in the [deep-dive](plugins/ecommerce.md) | **⚠️ Storefront APIs require the graphql plugin.** The web-lane storefront surface (`POST /api/v1/checkout`, `POST /api/v1/orders/create`, cart/order endpoints) is **NOT mounted by default** — it only appears after the **graphql plugin** is installed, because graphql's `packages_to_scan` auto-covers ecommerce web controllers (verified end-to-end 2026-11-30, zero config). Without graphql the web lane exposes only product detail + payment pages. See [plugins/ecommerce.md](plugins/ecommerce.md) and [plugins/graphql.md](plugins/graphql.md). So: install graphql → restart web → full headless purchase flow available via API |

---

## 4. Putting it together — integration patterns that avoid custom code

**Pattern A — external system drives the platform.** System account + bearer
token + existing admin APIs. Examples: an external CRM syncing customers into
ezycrm; a script creating ecommerce products; an ops tool reading orders.
Cost: hours. No Java, no deployment, no upgrade surface.

**Pattern B — platform pushes to external system.** GraphQL system endpoints:
module events → POST to your endpoint with bearer auth. Good for: notifications,
cache invalidation, audit mirrors, syncing into a data warehouse.
Cost: configuration. Caveat: fire-and-forget delivery.

**Pattern C — external system triggers platform logic.** Inbound
`/graphql/api/v1/system-event` with whitelisted events → published script handlers or
Java handlers execute. The reverse-direction of B. Together B+C = the instance-to-
instance event channel the federation design needs, available **today, config-only**.

**Pattern D — glue logic inside the platform without Java.** Rhino fetchers at
`/graphql` (thin APIs, composed reads, simple writes) + event-handler scripts
(reactive logic). Covers the "I just need a small endpoint that..." class of
needs at hours-cost instead of weeks. Govern as production code.

**Pattern E — agent-operated platform.** MCP server + admin token: agents inspect
live schema/data, author fetchers/handlers, manage content. The platform becomes
directly operable by AI agents — the loop this repository's own workflows use.

**Pattern F — plugin APIs as backend for separate frontends.** The web lanes of
ecommerce/ezychat/ezycrm etc. are user-authenticated JSON APIs. A mobile app or
SPA can treat the instance as a headless backend today.

**When you DO need the Java plugin:** durable event delivery guarantees,
concurrency-critical writes (booking slots!), complex state machines, heavy
domain invariants, transaction discipline, anything requiring real test coverage,
performance-critical paths. The use-case docs' domain cores remain justified —
what changes is how much of the surrounding machinery no longer needs building.

---

## 5. Plugin integration trust-boundary corrections (2026-12-10)

These corrections matter before choosing an integration pattern:

- **Ezyarticle rendering is shared trusted infrastructure, not passive content storage.** Ezymail template rendering, ecommerce product descriptions, GraphQL script posts and theme page composition all reuse ezyarticle content or system events. Exact `JAVASCRIPT`/`THYMELEAF` content types are server-side execution/rendering boundaries. Runtime 1.5.9 evidence additionally confirms anonymous normal-web `POST /api/v1/convert-content` executes exact `JAVASCRIPT`; do not treat content tooling as a safe public utility. See [plugins/ezyarticle.md](plugins/ezyarticle.md) and [research/ezyarticle-deep-dive-2026-12-10.md](research/ezyarticle-deep-dive-2026-12-10.md).
- **Ezyarticle system events are trusted-server contracts with fragile exact keys.** `fetch_post_by_id` returns raw content/summary/status without visibility filtering; `ezyarticle_save_post` requires the misspelled `byAminId`, while ecommerce sends `byAdminId`; ecommerce existence checks call `fetch_post_by_id` but read `existed`, which only `check_post_exists_by_id` returns. Null event results collapse multiple failure modes together. Whitelist these events only for trusted callers and test exact payload keys end-to-end.
- **Do not rely on event-handler exceptions for integration correctness.** Core `AbstractEventHandler` catches exceptions and returns null, so missing handlers, bad payload types, validation failures and internal errors can look identical to callers. Build reconciliation reads after writes.
- **Feature permissions are broader than their names imply.** `post_management` can reach active HTML/server-side content and association mutations; `page_management` reaches template resources; menu management can persist scheme-valid dangerous links; `mail_compose`/`mail_template_management` are server-code-execution-equivalent through the ezyarticle rendering pipeline. System-account tokens should be scoped accordingly.
- **Ezyblog is an output-encoding boundary for shared EzyArticle data.** Runtime 0.1.1 evidence confirms active post/page HTML, comment/recent-post/recent-comment DOM XSS in enabled-comment or malicious persisted-data configurations, and active `javascript:` menu custom links after real clicks. Any integration that imports titles, comments, menus or custom links into EzyArticle must sanitize before storage or assume ezyblog will render active HTML. See [research/ezyblog-deep-dive-2026-12-10.md](research/ezyblog-deep-dive-2026-12-10.md).
- **Ezyseo turns shared link/settings data into crawler-facing public files.** Runtime 0.1.2 evidence confirms server-side converter execution, unescaped sitemap XML, replacement-style settings writes, self-contained privileged filesystem-write traversal, conditional unauthenticated encoded `.xml` file disclosure after privileged nested-type directory seeding, silent non-atomic file failures, and stale extinct-type files. Any integration that creates shared `ezy_links` rows or edits SEO settings must validate XML/path safety and inspect generated output/files. See [research/ezyseo-deep-dive-2026-12-10.md](research/ezyseo-deep-dive-2026-12-10.md).
- **Ezyrating is a trusted analytics sink for untrusted behavioral input.** Runtime 0.4.6 evidence confirms anonymous-capable ingestion, mutable-tuple cooldown bypass, arbitrary/nonexistent rating targets, unauthenticated victim email/phone attribution in anonymous mode, and stored feedback XSS through ezyarticle/public rendering. Its trusted `ezyrating_add_user_item_action` system event bypasses web validation/cooldown and must be whitelisted only for trusted server plugins. Do not feed ezyrating events into omnichannel/marketing automation or financial reporting without fraud filtering, watermark monitoring and reconciliation. See [research/ezyrating-deep-dive-2026-12-10.md](research/ezyrating-deep-dive-2026-12-10.md).
- **Ezysupport is a host-control-plane integration boundary.** Runtime 0.6.4 evidence confirms certbot shell interpolation, encoded nginx path traversal, and a `domain_management` confused-deputy chain that deletes host files on domain deletion. `ezysupport_domain_setting_deleted` must be treated as a trusted-server-only event; contact spam hooks fail open; public contact input lands in ezymail as sender-controlled active HTML/PII. Do not automate domain/nginx/certbot/contact flows without validation, least-privilege network controls and reconciliation. See [research/ezysupport-deep-dive-2026-12-10.md](research/ezysupport-deep-dive-2026-12-10.md).
- **Consulting is an intake/privacy boundary over shared mail/content/commerce stores, not a standalone workflow.** Runtime 0.1.7 evidence confirms anonymous registration bypasses the ezysupport spam wrapper and dedupe-free creates ezymail rows; registration active HTML reaches ezymail admin iframe rendering; client-controlled phone cookies expose victim consultation history; and document detail is a generic displayable-product alias rather than category-enforced. Do not synchronize consulting registrations into CRM/OA automation or customer-facing status pages until identity proof, sanitization, outbound-rate limits and category semantics are fixed. See [research/consulting-deep-dive-2026-12-10.md](research/consulting-deep-dive-2026-12-10.md).
- **Lucky Wheel is an anonymous realtime trust boundary, not a reward integration.** Runtime 0.0.1 evidence confirms arbitrary valid usernames/passwords become anonymous socket users, invalid names normalize to generated guests, every accepted `spin` consumes one shared global stock pool, and the win counter is double-decremented without audit or fulfillment. Do not wire it into ecommerce/ezygame/wallet flows or real promotions without replacing identity, stock accounting, TLS/proxy exposure, rate limits and prize persistence. See [research/lucky-wheel-deep-dive-2026-12-10.md](research/lucky-wheel-deep-dive-2026-12-10.md).
- **Task is an internal work/KPI authority boundary, not a per-project permission system.** Runtime 0.0.1 evidence proves project membership does not constrain issue operations, KPI plans can be owned by nonexistent subjects, duplicate progress entries sum repeatedly, issue-KPI contribution values are manually mutable, and task-generated issues link directly into ezymarketing campaigns. Do not use it for segregation-of-duties, compensation/performance accounting, or automated campaign execution without external approval, reconciliation and sanitization controls. See [research/task-deep-dive-2026-12-10.md](research/task-deep-dive-2026-12-10.md).

- **Meeting is a privacy-sensitive media/chat orchestration boundary, not a complete confidential-room access system.** Runtime 0.0.1 evidence proves banned participants retain direct ezychat access, kick is non-durable, failed provider joins leave JOINED residue, guest registration creates anonymous users before passcode admission, room policies are not inherited, and sparse settings PUT resets feature booleans. Integrations must enforce moderation/revocation across ezychat and the actual media provider, not just meeting participant rows. See [research/meeting-deep-dive-2026-12-10.md](research/meeting-deep-dive-2026-12-10.md).
- **Ezylogin is the identity trust boundary for all downstream user-facing plugins.** Runtime 0.4.9 evidence proves exact anonymous account enumeration, default-off password lockout, activation-bypassing registration modes when enabled, plaintext/replayable browser OIDC credentials, missing PKCE, broken PAR, pre-2FA token persistence, cookie weaknesses and token/session lifecycle divergence. Ezychat, meeting, ecommerce, support and custom integrations must add external anti-abuse, token revocation and privacy controls rather than assuming identity hardening. See [research/ezylogin-deep-dive-2026-12-10.md](research/ezylogin-deep-dive-2026-12-10.md).
- **Ezychat is a realtime/privacy substrate, not a proven confidential-chat boundary.** Runtime 0.4.2 evidence proves strict socket token authentication and channel membership controls, but also cross-channel E2EE device metadata enumeration, device-token reassignment, replayable public webhook ingress, claim-before-send unread-notification loss, anonymous account-existence prechecks through the stock login dependency, and destructive settings replacement. Meeting/ezyoa/custom integrations must enforce revocation, identity proof, anti-abuse and notification reconciliation externally. See [research/ezychat-deep-dive-2026-12-10.md](research/ezychat-deep-dive-2026-12-10.md).
- **EzyOA is an external customer-communication trust and privacy boundary, not a reliable OA inbox as-is.** Runtime 0.4.4 evidence proves blank Telegram webhook secrets allow forged inbound writes, follow-up OA text can crash before persistence through the `SocketUserType.ezyoa_oa_users` enum mismatch, settings notification conditions execute server-side JavaScript, cloned-service metadata reaches an unescaped DOM sink, and ZNS notification sending can egress user phone numbers without built-in consent/suppression. Treat payment/order-to-OA event composition as useful but operationally unsafe until webhook secrets, upstream enum repair, consent/audit controls, retries, and template governance are externalized. See [research/ezyoa-deep-dive-2026-12-10.md](research/ezyoa-deep-dive-2026-12-10.md).
- **Ezyarticle socket packaging is not evidence of a socket API.** The 1.5.9 socket jar is effectively empty and `allowRequest=false`; internal event handlers may still exist. Verify realtime exposure separately rather than assuming either presence or absence from the module list.

---

## 6. Verify-first list (cheapest verification per item)

1. ~~**[VERIFY] ezypayment bank-transferred flow**~~ **DONE 2026-11-30** —
   answered in [plugins/ezypayment.md](plugins/ezypayment.md): buyer-side
   declaration endpoint (user-auth + owner-validated + checksum) distinct from
   the automatic webhook detection pipeline; renewal automation exists but
   appenders are off by default.
2. ~~**[VERIFY] ezyoa target platform**~~ **DONE 2026-11-30** —
   answered in [plugins/ezyoa.md](plugins/ezyoa.md): `handlingService` options
   verified as exactly `MESSENGER, TELEGRAM_BOT, ZALO, ZALO_SANDBOX` with real
   Zalo Open API endpoints + ZNS senders in bytecode.
3. ~~**[VERIFY] `/api/v1/system-event` auth enforcement**~~ **DONE 2026-11-30** —
   answered in [plugins/graphql.md](plugins/graphql.md): the endpoint is actually
   `/graphql/api/v1/system-event` on the admin lane only. Verified anonymous → 401,
   valid admin token + non-whitelisted event → 403 — auth AND whitelist both enforced.
4. **[VERIFY] admin role granularity**: create a limited-role admin in dev, check
   which feature flags gate the specific APIs you intend to automate.
5. **[VERIFY] fetcher public-invocation security**: publish a test fetcher on dev,
   call it unauthenticated, confirm login-required metadata enforcement.
6. ~~**[VERIFY] MCP connectivity**~~ **DONE 2026-11-30** —
   answered in [plugins/graphql.md](plugins/graphql.md): admin bearer token is
   sufficient — `GET /graphql/api/v1/mcp/tools` → 200 with **78 tools** enumerated.
7. **[VERIFY] user access tokens**: user-side token lifecycle for end-user
   programmatic access (renewal endpoint exists; scope model undocumented).

---

## 7. What this document changes elsewhere in the repo

- **federation-architecture-review.md** — revised: instance-to-instance event
  exchange exists today via system endpoints + system-event bridge (rungs 4+5);
  significant portions of the custom federation plugin shrink or shift.
- **use-cases/infrastructure-vietnam.md** — payments integration estimates
  re-baselined: Pay2S/SePay already integrated in ezypayment; the work shifts to
  reconciliation configuration and verification, not greenfield SPI implementation.
- **use-cases/\*** — Zalo/OA messaging work re-baselined against ezyoa's existing
  machinery; notification delivery may compose rather than build.
- Each doc carries a "Reuse-first revision" section with specifics. The original
  analysis stands where the domain core genuinely requires it — the revision is
  about not rebuilding what exists.
