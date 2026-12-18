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

## 2. The GraphQL plugin — the platform's low-code engine (free, 0.3.3)

The graphql plugin is not a standards-complete GraphQL server. It is a **low-code runtime** combining script fetchers, event handlers, outbound webhooks, an inbound event bridge, controlled database reads, dynamic REST exposure, and MCP tooling. Deep-dive evidence: [research/graphql-deep-dive-2026-12-11.md](research/graphql-deep-dive-2026-12-11.md).

**Security posture first:** in 0.3.3, treat admin MCP and script publication as privileged code/database capability. Runtime proves an `ai_tools`-only admin can use MCP to publish a public server-side JavaScript fetcher even when denied direct REST authoring. Do not use `ai_tools` as a least-privilege machine-account boundary until upstream fixes the mismapped per-tool checks.

### 2a. Script fetchers — admin-authored API logic without Java

- Script logic is Mozilla Rhino JavaScript stored as ezyarticle posts: slug = field name, summary = custom schema JSON, content = script. Post types are `WEB_GRAPHQL_FETCHER_SCRIPT` and `ADMIN_GRAPHQL_FETCHER_SCRIPT`.
- Served through `POST /graphql` on the web runtime and authenticated `/graphql` on the admin runtime. The parser is a custom subset: use `{ my_fetcher(id: $id) { * } }` and pass `variables` separately; typed variable declarations are unsupported.
- Script environment includes `queryArguments`, `query`, `requestArguments`, nullable `userId`/`userRoles`, `getBean(name)`, `beanContext`, `properties`, `logger`, and `console`. Java maps require `.get('name')`, not dot access.
- **Custom web fetchers are public by default.** Runtime proves anonymous execution with null user context. Built-in fetchers can opt into authentication individually; custom scripts must explicitly enforce `userId`/`userRoles`.
- Hot lifecycle: draft posts return 404; publishing makes the same field executable immediately without restart.
- Runtime proves Rhino can reach Java classes with a benign property probe; artifact shows no sandbox/timeout/memory/instruction governance in the core execution path. Review published scripts as production code.
- The maintainer-authored `get_graphql_fetcher_runtime_catalog` MCP tool is canonical usage guidance: bean naming, schema format, examples, data-meta rules, and Rhino warnings. Use it instead of inventing conventions.
- Reuse boundary: script fetchers fit thin read APIs, frontend glue, form handlers, and simple orchestration over existing services. Do not use them for correctness-critical state machines, concurrency-sensitive writes, heavy domain logic, or code that needs real tests/transactions; build a Java plugin for those.

### 2b. Event handler scripts — logic triggered inside the platform, no Java

- Event handlers are `EVENT_HANDLER_SCRIPT` posts with `event_name` metadata. They are not HTTP endpoints by themselves.
- Published handlers execute hot once their event is whitelisted/invoked. Runtime proof: `eventData.value` returned null; `eventData.get("value")` returned the correct value.
- Resolution uses first non-null result; return null/undefined to defer to the next handler.
- Ezy Functions (`ezy_function_*`) are callable from trusted server-side templates. Naming a script alone does not execute it.

### 2c. System endpoints — outbound webhooks

System endpoints are outbound webhook targets, not configurable inbound APIs.

- Storage: one plugin-owned table `graphql_webhooks` with event name/type/URL/bearer token/description/status/timestamps.
- Token custody: nonblank bearer tokens are encrypted through core settings encryption and omitted from API responses. Runtime row inspection confirmed ciphertext-shaped storage. 0.3.3 wires re-encryption into the core key-rotation interface.
- Dispatch is artifact-confirmed fire-and-forget: internal `ezy_system_event` payloads are POSTed with `Authorization: Bearer <decrypted-token>` to activated endpoints; errors are caught/logged; no retry queue, delivery ledger, response-status validation or dead-letter state exists. Runtime delivery semantics remain open.
- Ecommerce emits order-notification events whose payload event-name constant contains the upstream typo `ezy_sytem_event_user_order_notification`; use exact strings.
- Endpoint validation requires a token and length-checks the URL but does not constrain scheme/host. Treat configuration as privileged egress/SSRF-capable control.

### 2d. Inbound event bridge — `/graphql/api/v1/system-event`

- External systems POST `{"eventName": ..., "data": {...}}` to the **admin lane**. The bridge looks up Java handlers then published script handlers and returns the first non-null result.
- Runtime confirms anonymous 401 and valid-admin/non-whitelisted 403. Whitelisting a custom event allowed immediate script execution.
- Reserved internal `ezy_system_event` cannot be invoked through this endpoint.
- Federation pair: outbound system endpoints on one instance + inbound whitelisted bridge on another can exchange events configurationally, but transport uses the receiving instance's admin token and lacks durable delivery guarantees.

### 2e. Data fetching — controlled read-only JPQL and native SQL

- `POST /graphql/api/v1/fetch-data` and MCP `admin_graphql_data_fetching` support JPQL and native SQL. Runtime confirms both select modes return rows.
- Correction: raw native SQL is not broken; use `queryType=SQL` for tables and `queryType=JPQL` for entities.
- Validation requires a single normalized leading `select`, rejects comments/semicolons/multiple statements, many DDL/DML/transaction/locking/dangerous patterns, negative skip, invalid limits, and overlong queries. Artifact caps length 8192, limit 1000, timeout hint 30s.
- Validation failures return HTTP 200 with structured `success:false`. This is still broad cross-plugin database read power; scope the `graphql` feature accordingly.
- `GET /graphql/api/v1/sql-scripts` exposes concatenated module migration SQL for schema discovery.

### 2f. MCP server — the platform as an AI-agent toolset

- Admin MCP JSON-RPC: `GET/POST /graphql/mcp`, authenticated admin lane, feature `ai_tools`; 78 tools on 0.3.3. Tool metadata is also exposed through `GET /graphql/api/v1/mcp/tools` and `/mcp/web/tools`.
- Central dispatch has no authz. Individual tools inconsistently perform their own checks. Correct enforcement exists for data fetching and `search_posts`, but save/authoring/page-fragment checks use unregistered URIs and are bypassable through MCP.
- Runtime proof: `ai_tools`-only fixture could publish public fetcher scripts and mutate/create page fragments while being denied direct REST access. `get_graphql_fetcher_by_name` also returned full script source.
- Web MCP is default-off. When enabled it is intentionally anonymous-accessible and exposes five commerce/skill utilities (`ping`, `get_skill`, `search_skills`, `create_product_checkout_link`, `fetch_product_price`).
- Management introspection (`/management/api/v1/...`) exposes schemas/swagger/singleton/event/view metadata. Runtime confirms invalid/anonymous tokens get 401 and valid admin bearer/custom management header get 200.

### 2g. Dynamic REST/docs and scanner coupling

- `graphql.packages_to_scan` dynamically exposes ezyarticle/ecommerce web controllers as web REST APIs. Runtime positive control: `/api/v1/products` returned JSON. Default packages: `org.youngmonkeys.ezyarticle.web.controller.view`, `org.youngmonkeys.ezyarticle.web.controller.api`, `org.youngmonkeys.ecommerce.web.controller.view`, `org.youngmonkeys.ecommerce.web.controller.api`.
- Sparse settings writes are destructive: `PUT {}` returns 204 but writes false toggles/empty whitelist and a config file containing only `graphql.packages_to_scan_changed=true`; after restart scanned controllers can disappear while post-backed fetchers still execute.
- Docs are default-off. Explicit true settings enable `/api/v1/graphql/schema.graphql`, `/api/v1/rest/swagger.yaml`, `/graphql/schema` without restart. Public swagger UI path is `/rest/swagger`; `/graphql` GET is GraphQL execution, not swagger UI.
- Disabled/missing views may render themed Not-found HTML with HTTP 200; inspect content type/body rather than trusting status.

### GraphQL plugin honest limits

- GraphQL schema = registered fetchers only; no automatic entity exposure, no standard introspection proof, no mutation/subscription implementation in the inspected artifact.
- Exact snake_case fetcher names matter. `get_user_unread_notification_count` works; camelCase names 404.
- Script/event content is stored in generic ezyarticle post/meta/term machinery and persists independently of `graphql_webhooks`; backup/review it as code.
- Socket plugin `allowRequest=false`; it contributes shared commerce/MCP handlers but no external socket request surface. Socket-host runtime behavior is unproven.
- **Realtime socket VERIFIED end-to-end 2026-12-18** (browser es6-client 1.2.1 live round-trip; react-native client is a native bridge — TCP lane real on mobile). Critical startup trap: stock socket `config.properties` lacks datasource config — the lane half-boots (ws binds, login "succeeds", apps never load). Copy `datasource.*` from `settings/setup.properties` into the socket config. Full evidence: [socket-roundtrip-verification-2026-12-18](research/socket-roundtrip-verification-2026-12-18.md).
- **CORS verified misconfigured 2026-12-18**: both lanes reflect arbitrary Origin (and `null`) with `credentials: true` and the `authorization` header — browser clients MUST be fronted by a reverse proxy that overrides CORS. Cookies are plaintext bearer without SameSite/Secure. See [app-integration-deep-verification-2026-12-18](research/app-integration-deep-verification-2026-12-18.md).
- Compile metadata lags the current release wave (ecommerce 1.6.0/ezylogin 0.4.8/ezysupport 0.6.3 pins); tested paths worked on newer runtime artifacts but this is not a broad compatibility guarantee.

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
| **task** `0.0.3` | 133 authenticated admin API routes: projects, boards/backlogs, issues, sprints, versions/releases, campaigns, KPI; no web controllers | 0.0.3 introduces real project object permissions, but MEMBER is broad and KPI/output/migration boundaries remain unsafe without controls; see the [deep-dive](plugins/task.md) |
| **meeting** 0.0.1 | Meetings, invitations/guest access, notes/transcripts/chat, physical rooms, virtual backgrounds, provider management, embedded LiveKit/Jitsi host setup | **⚠️ HIGH-RISK / NOT A COMPLETE CONFIDENTIAL-MEETING BOUNDARY — see the [deep-dive](research/meeting-deep-dive-2026-12-10.md).** Useful orchestration APIs exist, but moderation is split across meeting rows, ezychat membership and provider bearer tokens. Runtime proves banned participants can still post to the meeting-created private ezychat channel, kick is immediately rejoinable, provider failure leaves JOINED residue, and guest registration creates anonymous users before passcode validation. Provider setup is privileged host/supply-chain administration. No real media session has been verified |
| **ezychat** 0.4.2 | Channels/messages/support profiles, realtime socket commands, webhook ingress, protected media, notification devices/services, presence, polls/reminders, MLS-shaped E2EE orchestration | **⚠️ HIGH-RISK PRIVACY/REALTIME SUBSTRATE — see the [deep-dive](research/ezychat-deep-dive-2026-12-10.md).** Strict token/membership controls and protected-media enforcement are real, but server-side E2EE is opaque orchestration rather than verified cryptography. Runtime proves cross-channel device metadata enumeration, global device-token rekeying, replayable token-only webhooks, destructive settings replacement, and fragile socket startup. Do not use as a confidential-chat boundary without client crypto verification and upstream authorization fixes |
| **ezylogin** 0.4.9 | Registration/login/reset, anonymous/open registration, access/socket tokens, 2FA, sessions, CLI device authorization, inbound OAuth/SSO, user/admin OIDC-shaped provider lanes | **⚠️ HIGH-RISK IDENTITY TRUST BOUNDARY — see the [deep-dive](research/ezylogin-deep-dive-2026-12-10.md).** Positive controls include strong CLI PKCE design, working user TOTP partitioning, encrypted TOTP secrets, reset cleanup, and OIDC revocation. Runtime also proves exact anonymous account enumeration, absent default lockout, persistent/replayable plaintext browser auth codes, plaintext access/refresh tokens, missing PKCE, non-rotating refresh tokens, broken PAR, pre-2FA token persistence, cookie weaknesses and session/token divergence. Downstream plugins inherit these properties |
| **ezydefence** 0.1.6 | Admin policy APIs, web/admin interceptors, exact blacklist/URI whitelist/admin-IP controls, rate blocking, Rhino region scripts, request telemetry, monitored-service probes | **⚠️ COARSE SECURITY CONTROL / TRUST-BOUNDARY — see the [deep-dive](research/ezydefence-deep-dive-2026-12-11.md).** Useful exact-IP emergency controls are runtime-proven, but not a comprehensive WAF: no CIDR semantics, fixed-window local non-atomic rate limiting, XFF trusted-proxy bypass from Jetty pre-rewriting, fail-open region semantics, stored-XSS telemetry chain, plaintext defence-token custody, SSRF-capable monitored services and high-risk migrations. Use edge/network controls and verify exact deployment behavior |
| **ezyaccount** 0.2.4 | Self account/profile update, member bindings/activity SPI, plus activation of core account/media/letter/notification APIs | **⚠️ IDENTITY/PII INTEGRATION BRIDGE — see the [deep-dive](research/ezyaccount-deep-dive-2026-12-11.md).** Useful authenticated self-service APIs are real, but stock HTML account pages are absent, member-add is nonfunctional without integrator role registration, membership is not automatic authorization, sparse settings/profile writes are destructive, and ezycrm integration can expose arbitrary self user meta (including reset-token-shaped keys) while creating CRM customer/history rows. Do not treat it as organization accounts or ACLs out-of-the-box |
| **ezyai** 0.2.0 | AI provider profiles/chatbot services, cross-plugin MCP/tool invocation, keyword/index knowledge retrieval, and marketplace skill-library package/catalog/commerce lifecycle | **⚠️ HIGH-RISK AI/TOOL/SUPPLY-CHAIN GATEWAY — see the [deep-dive](research/ezyai-deep-dive-2026-12-11.md).** Fake-provider chat, seller/package/purchase controls and socket auth positives are real, but execution-time tool allowlisting is absent, detail knowledge lookup bypasses configured post types, endpoint mutation can redirect a preserved masked credential, stock admin chat is broken, scripts are accepted unsigned, paid `/files` previews are public, rich descriptions can publish active HTML, and state spans settings/ezychat/ezyarticle/ecommerce/filesystem. Use only behind strict roles, egress allowlists, execution-time tool scopes, sanitization and atomic backup/rollback rehearsals |
| **ezyrag** 0.0.7 | RAG ingestion/search, OpenAI embeddings, Qdrant/EzyVector adapters, chunk/metadata storage, socket-side EzyAI knowledge bridge | **⚠️ HIGH-RISK RETRIEVAL/PROVIDER-EGRESS BOUNDARY — see the [deep-dive](research/ezyrag-deep-dive-2026-12-11.md).** Controlled-provider pipeline positives are real, but runtime proves draft/private content egress, global-service/backend-label mismatch, broken default overwrite, inactive status non-enforcement, stale cross-collection embeddings, nontransactional collection/chunk lifecycle, credential redirection and provider-key log leakage. Exact end-to-end EzyAI chat invocation remains open; do not treat it as tenant-safe memory |
| **ezyvector** 0.0.5 | Embedded vector collection create/read/upsert/search/delete over web HTTP; filesystem vector/HNSW storage; ezyrag `EZYVECTOR` HTTP backend | **⚠️ HIGH-RISK VECTOR STORAGE/AUTH BOUNDARY — see the [deep-dive](research/ezyvector-deep-dive-2026-12-11.md).** Real cosine exact/HNSW search works, but fresh install without a key is unauthenticated, query-string keys are logged, one global key covers all collections, XFF/proxy hygiene and sparse settings can weaken/remove IP allowlists, wrong-dimensional rows persist after 400, point id zero differs between exact/indexed search, rollups/status are dead, and deletion does not erase vector bytes. Use only behind a controlled edge, header auth, strong key, single writer and rehearsed DB+filesystem backup |
| **sites** 0.0.4 | Shared-database fleet registry, heartbeat-derived lane status, cross-node HTTP proxying, socket command proxying | **⚠️ HIGH-RISK FLEET/LATERAL-MOVEMENT CONTROL PLANE — see the [deep-dive](research/sites-deep-dive-2026-12-11.md).** Multi-node registration and HTTP/socket proxy positives are real, but arbitrary registered URLs receive caller bearer tokens, bounded ADMIN/NODE proxy chaining works, heartbeat is read-time/self-reported rather than central live health, sparse writes are destructive, and socket execution uses a shared devops service account. Use only with strict DevOps/settings role control, externally validated URLs, narrow command rules and rehearsed migration/rollback |
| **wordpress** 0.1.4 | WordPress JDBC connection, import start/stop/restart controls, settings, and public `/wp-content/uploads`/`/public/media` compatibility serving | **⚠️ NOT A TURNKEY MIGRATION — see the [deep-dive](research/wordpress-deep-dive-2026-12-11.md).** Narrow fixture import and media serving work, but migration can finish `MIGRATED` while rows are missing, post-term lookup uses the wrong id, raw active HTML survives, media is served in place rather than copied, role-aware admin selection/comment filtering/password reset/content transformation are absent, JDBC credentials are exposed to migration-page readers, and the media root can expose arbitrary readable files. Use only as reference evidence inside the official custom-migration workflow |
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

- **Freestyle is a behavioral rendering boundary, not a passive reference template.** It re-exposes inherited ezyarticle controllers, adds public content APIs, writes shared settings/post-meta state, intentionally renders active HTML, and runtime confirms draft/internal metadata disclosure by id, stored comment DOM XSS and executable `javascript:` menu links. Reuse its two-jar architecture cautiously; do not copy its unencoded client-side concatenation or status-unfiltered id lookup. See [plugins/freestyle.md](plugins/freestyle.md) and [research/freestyle-deep-dive-2026-12-11.md](research/freestyle-deep-dive-2026-12-11.md).

- **Markdown conversion is shared active-content infrastructure, not a safe formatting utility.** It exposes identical unauthenticated public aliases, integrates into ezyarticle post/page/comment editing/rendering, accepts caller-controlled event value maps, and runtime confirms active URL/HTML pass-through plus browser execution. Reuse it only behind trusted-author or downstream-sanitizer boundaries. See [plugins/markdown.md](plugins/markdown.md) and [research/markdown-deep-dive-2026-12-11.md](research/markdown-deep-dive-2026-12-11.md).
- **PostgreSQL is a core migration-control and sensitive observability boundary, not a self-contained database migration solution.** Its converter is invoked inside core startup migration execution; alter fragment failures can be swallowed yet marked run; conversion has semantic-loss/unsupported MySQL edges and does not cover runtime plugin SQL or existing data. Its dashboard is read-only/static-SQL but exposes JDBC metadata and active query prefixes to feature admins. Rehearse full boot, schema comparison, data conversion and PostgreSQL-native backup/rollback before composing a database cutover on it. See [plugins/postgresql.md](plugins/postgresql.md) and [research/postgresql-deep-dive-2026-12-11.md](research/postgresql-deep-dive-2026-12-11.md).
- **EzyBlockchain is a public infrastructure-disclosure and non-canonical indexing boundary, not payment truth or strong wallet identity.** Anonymous chain APIs expose complete RPC URL sets; authorized chain registration creates server-side egress without `eth_chainId` validation; scanner state is local/non-resuming and lacks reorg/lease semantics; wallet proof is real personal_sign but nonceless and runtime-replayable across accounts; NFT transfer direction and selective-indexing completeness are artifact-defective. Do not compose payment settlement, token gating, withdrawals or multi-node indexing directly on it without external verification. See [plugins/ezyblockchain.md](plugins/ezyblockchain.md) and [research/ezyblockchain-deep-dive-2026-12-11.md](research/ezyblockchain-deep-dive-2026-12-11.md).
- **Wordpress is a migration-control and public filesystem boundary, not reusable migration truth.** Runtime 0.1.4 evidence proves partial rows can be missing while state says `MIGRATED`, source JDBC credentials are stored/rendered, reconnect while connected is a no-op, active HTML survives, taxonomy links can vanish, and a configured media root can expose arbitrary readable files publicly. Integrations should consume only its documented meta-key/shape conventions and implement migration correctness externally. See [plugins/wordpress.md](plugins/wordpress.md) and [research/wordpress-deep-dive-2026-12-11.md](research/wordpress-deep-dive-2026-12-11.md).
- **Ezyarticle system events are trusted-server contracts with fragile exact keys.** `fetch_post_by_id` returns raw content/summary/status without visibility filtering; `ezyarticle_save_post` requires the misspelled `byAminId`, while ecommerce sends `byAdminId`; ecommerce existence checks call `fetch_post_by_id` but read `existed`, which only `check_post_exists_by_id` returns. Null event results collapse multiple failure modes together. Whitelist these events only for trusted callers and test exact payload keys end-to-end.
- **Do not rely on event-handler exceptions for integration correctness.** Core `AbstractEventHandler` catches exceptions and returns null, so missing handlers, bad payload types, validation failures and internal errors can look identical to callers. Build reconciliation reads after writes.
- **Feature permissions are broader than their names imply.** `post_management` can reach active HTML/server-side content and association mutations; `page_management` reaches template resources; menu management can persist scheme-valid dangerous links; `mail_compose`/`mail_template_management` are server-code-execution-equivalent through the ezyarticle rendering pipeline. System-account tokens should be scoped accordingly.
- **Ezyblog is an output-encoding boundary for shared EzyArticle data.** Runtime 0.1.1 evidence confirms active post/page HTML, comment/recent-post/recent-comment DOM XSS in enabled-comment or malicious persisted-data configurations, and active `javascript:` menu custom links after real clicks. Any integration that imports titles, comments, menus or custom links into EzyArticle must sanitize before storage or assume ezyblog will render active HTML. See [research/ezyblog-deep-dive-2026-12-10.md](research/ezyblog-deep-dive-2026-12-10.md).
- **Ezyseo turns shared link/settings data into crawler-facing public files.** Runtime 0.1.2 evidence confirms server-side converter execution, unescaped sitemap XML, replacement-style settings writes, self-contained privileged filesystem-write traversal, conditional unauthenticated encoded `.xml` file disclosure after privileged nested-type directory seeding, silent non-atomic file failures, and stale extinct-type files. Any integration that creates shared `ezy_links` rows or edits SEO settings must validate XML/path safety and inspect generated output/files. See [research/ezyseo-deep-dive-2026-12-10.md](research/ezyseo-deep-dive-2026-12-10.md).
- **Ezyrating is a trusted analytics sink for untrusted behavioral input.** Runtime 0.4.6 evidence confirms anonymous-capable ingestion, mutable-tuple cooldown bypass, arbitrary/nonexistent rating targets, unauthenticated victim email/phone attribution in anonymous mode, and stored feedback XSS through ezyarticle/public rendering. Its trusted `ezyrating_add_user_item_action` system event bypasses web validation/cooldown and must be whitelisted only for trusted server plugins. Do not feed ezyrating events into omnichannel/marketing automation or financial reporting without fraud filtering, watermark monitoring and reconciliation. See [research/ezyrating-deep-dive-2026-12-10.md](research/ezyrating-deep-dive-2026-12-10.md).
- **Ezysupport is a host-control-plane integration boundary.** Runtime 0.6.4 evidence confirms certbot shell interpolation, encoded nginx path traversal, and a `domain_management` confused-deputy chain that deletes host files on domain deletion. `ezysupport_domain_setting_deleted` must be treated as a trusted-server-only event; contact spam hooks fail open; public contact input lands in ezymail as sender-controlled active HTML/PII. Do not automate domain/nginx/certbot/contact flows without validation, least-privilege network controls and reconciliation. See [research/ezysupport-deep-dive-2026-12-10.md](research/ezysupport-deep-dive-2026-12-10.md).
- **Consulting is an intake/privacy boundary over shared mail/content/commerce stores, not a standalone workflow.** Runtime 0.1.7 evidence confirms anonymous registration bypasses the ezysupport spam wrapper and dedupe-free creates ezymail rows; registration active HTML reaches ezymail admin iframe rendering; client-controlled phone cookies expose victim consultation history; and document detail is a generic displayable-product alias rather than category-enforced. Do not synchronize consulting registrations into CRM/OA automation or customer-facing status pages until identity proof, sanitization, outbound-rate limits and category semantics are fixed. See [research/consulting-deep-dive-2026-12-10.md](research/consulting-deep-dive-2026-12-10.md).
- **Lucky Wheel is an anonymous realtime trust boundary, not a reward integration.** Runtime 0.0.1 evidence confirms arbitrary valid usernames/passwords become anonymous socket users, invalid names normalize to generated guests, every accepted `spin` consumes one shared global stock pool, and the win counter is double-decremented without audit or fulfillment. Do not wire it into ecommerce/ezygame/wallet flows or real promotions without replacing identity, stock accounting, TLS/proxy exposure, rate limits and prize persistence. See [research/lucky-wheel-deep-dive-2026-12-10.md](research/lucky-wheel-deep-dive-2026-12-10.md).
- **Task is an internal work/KPI authority boundary with versioned project permissions.** Runtime 0.0.1 evidence proved project membership did not constrain issue operations, but 0.0.3 introduces and enforces project object permissions. The residual boundary is narrower rather than gone: MEMBER can manage sprints/versions, lead transfer is additive until old membership is revoked, KPI plans can still be owned by nonexistent subjects, duplicate progress entries sum repeatedly, issue-KPI contribution values are manually mutable, and task-generated issues link directly into ezymarketing campaigns. Do not use it for segregation-of-duties, compensation/performance accounting, or automated campaign execution without external approval, reconciliation and sanitization controls. See [research/task-0.0.3-deep-dive-2026-12-13.md](research/task-0.0.3-deep-dive-2026-12-13.md).

- **Meeting is a privacy-sensitive media/chat orchestration boundary, not a complete confidential-room access system.** Runtime 0.0.1 evidence proves banned participants retain direct ezychat access, kick is non-durable, failed provider joins leave JOINED residue, guest registration creates anonymous users before passcode admission, room policies are not inherited, and sparse settings PUT resets feature booleans. Integrations must enforce moderation/revocation across ezychat and the actual media provider, not just meeting participant rows. See [research/meeting-deep-dive-2026-12-10.md](research/meeting-deep-dive-2026-12-10.md).
- **Ezylogin is the identity trust boundary for all downstream user-facing plugins.** Runtime 0.4.9 evidence proves exact anonymous account enumeration, default-off password lockout, activation-bypassing registration modes when enabled, plaintext/replayable browser OIDC credentials, missing PKCE, broken PAR, pre-2FA token persistence, cookie weaknesses and token/session lifecycle divergence. Ezychat, meeting, ecommerce, support and custom integrations must add external anti-abuse, token revocation and privacy controls rather than assuming identity hardening. See [research/ezylogin-deep-dive-2026-12-10.md](research/ezylogin-deep-dive-2026-12-10.md).
- **Ezychat is a realtime/privacy substrate, not a proven confidential-chat boundary.** Runtime 0.4.2 evidence proves strict socket token authentication and channel membership controls, but also cross-channel E2EE device metadata enumeration, device-token reassignment, replayable public webhook ingress, claim-before-send unread-notification loss, anonymous account-existence prechecks through the stock login dependency, and destructive settings replacement. Meeting/ezyoa/custom integrations must enforce revocation, identity proof, anti-abuse and notification reconciliation externally. See [research/ezychat-deep-dive-2026-12-10.md](research/ezychat-deep-dive-2026-12-10.md).
- **EzyOA is an external customer-communication trust and privacy boundary, not a reliable OA inbox as-is.** Runtime 0.4.4 evidence proves blank Telegram webhook secrets allow forged inbound writes, follow-up OA text can crash before persistence through the `SocketUserType.ezyoa_oa_users` enum mismatch, settings notification conditions execute server-side JavaScript, cloned-service metadata reaches an unescaped DOM sink, and ZNS notification sending can egress user phone numbers without built-in consent/suppression. Treat payment/order-to-OA event composition as useful but operationally unsafe until webhook secrets, upstream enum repair, consent/audit controls, retries, and template governance are externalized. See [research/ezyoa-deep-dive-2026-12-10.md](research/ezyoa-deep-dive-2026-12-10.md).
- **Ezyarticle socket packaging is not evidence of a socket API.** The 1.5.9 socket jar is effectively empty and `allowRequest=false`; internal event handlers may still exist. Verify realtime exposure separately rather than assuming either presence or absence from the module list.
- **Logs-monitor is a sensitive observability/egress/retention boundary, not a passive viewer.** Runtime 0.0.5 evidence proves a seller-only admin can read live logs, view the unmasked webhook URL, configure an arbitrary outbound webhook, trigger WARN test delivery, and configure destructive log retention. The socket module contributes no request API (`commands:null`); do not expose admin credentials or integrate webhook automation without edge egress controls, high-trust account scoping and retention change control. See [research/logs-monitor-deep-dive-2026-12-11.md](research/logs-monitor-deep-dive-2026-12-11.md).
- **Socket-monitor is a sensitive realtime observability boundary, not a low-risk stats widget.** Runtime 0.0.3 evidence proves token-only socket login, seller-only denial, and full command access for any accepted role (`super_admin`/`devops`/`socket_management`) regardless of `devops`/`management` feature labels. `zoneList`/`serverCommands` expose cross-zone command inventory, `settings` exposes ports/session/threadpool/rate configuration, and `activeThreads` exposes JVM thread metadata. Sites socket proxying can expose the same surface through shared `sites_socket_connector` devops identity; scope socket proxy rules narrowly and protect tokens/network paths. See [research/socket-monitor-deep-dive-2026-12-11.md](research/socket-monitor-deep-dive-2026-12-11.md).
- **Ezydefence is a coarse application-lane emergency brake, not a trustworthy traffic/privacy boundary by itself.** Runtime 0.1.6 evidence proves exact web blacklist/URI ACL/rate/admin-IP controls, but also non-CIDR literal matching, fixed-window local non-atomic enforcement, XFF trusted-proxy bypass, fail-open regions, private/local bypasses, telemetry stored-XSS input chains, plaintext defence-token custody, monitored-service SSRF/ignored conditions/restart hangs, and high-write no-retention traffic aggregates. Integrations that depend on client identity, geo restrictions or abuse throttling must implement/prove those controls at a correctly configured edge rather than assuming ezydefence supplies them. See [research/ezydefence-deep-dive-2026-12-11.md](research/ezydefence-deep-dive-2026-12-11.md).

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
