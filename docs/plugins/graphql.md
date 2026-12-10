# graphql

The platform's low-code engine: script fetchers, event handlers, outbound webhooks, inbound event bridge, controlled SQL/JPQL, and the MCP server.

- **Version verified:** `0.3.2` (admin+web+socket) on core 1.6.1 — note the stack manifest pins 0.3.1; marketplace serves 0.3.2 (same drift pattern as ecommerce, folded into OQ-012). · **Verified:** 2026-11-30 on sandbox (deps ezyarticle+ecommerce active).
- **Method:** dev-first with live probes. This deep-dive corrects several integration-surfaces details with runtime evidence.

> **Core 1.6.3 correction (live-verified 2026-12-04):** web fetcher execution is functional on a clean full-install runtime. Use the exact annotated snake_case fetcher names from the SDL, not assumed camelCase names. `userUnreadNotificationCount` returns 404 because it is the wrong name; `get_user_unread_notification_count` resolves, enforces authentication, and returns data with a valid user token. Published `WEB_GRAPHQL_FETCHER_SCRIPT` posts are executable; draft posts are not. Security caution: a sandbox Rhino probe confirmed published fetcher JavaScript can access Java classes and beans (`java.lang.System`, `java.lang.Runtime`, `getBean(...)`), so fetcher publication is privileged code execution. See [../verification/ezyplatform-1.6.3-runtime-runbook.md](../verification/ezyplatform-1.6.3-runtime-runbook.md) §§3-4.

---

> **Round-2 MCP probe (core 1.6.3 sandbox, 2026-12-04):** admin `/graphql/mcp` returns 401 without/with an invalid token and completes JSON-RPC `initialize` with 200 for an authenticated admin session. Web `/graphql/mcp` returned 404 in the default sandbox state, consistent with the artifact-level `isEnableWebMcpServer` kill switch. No equivalent admin-lane enable validator was found in bytecode; treat admin MCP as always-on when graphql is active until proven otherwise and network-restrict it.

---

## Feature inventory — runtime-verified

### MCP server ✅

| Fact | Evidence |
|---|---|
| **78 admin MCP tools** | `GET /graphql/api/v1/mcp/tools` with admin bearer → 200, 78 tools enumerated: `admin_graphql_data_fetching`, `create_admin_graphql_fetcher_draft`, `create_graphql_fetcher_draft`, `get_admin_class_schema`, `get_admin_entity_class_schema`, `get_admin_event_schema[_by_name]`, `get_admin_ezy_function_schema`, `get_admin_graphql_fetcher[_by_name/_schema]`, `get_admin_singleton_schema`, `get_admin_swagger`, `get_admin_template_parameters_schema`, `get_admin_view_schema`, `get_content_template` + more (first 20 sampled) |
| Separate web MCP tool list | `GET /graphql/api/v1/mcp/web/tools` route registered |
| JSON-RPC endpoint | `POST /graphql/mcp` registered on web lane (GET+POST); admin lane exposes tools via REST-shaped endpoints |

### Data fetching — verified 2026-11-30 ✅

| Fact | Evidence |
|---|---|
| `POST /graphql/api/v1/fetch-data` contract | probe verified: body `{"queryType":"JPQL","queryString":"SELECT u.id, u.username FROM User u","limit":3}` → `{"success":true,"rowCount":2,"rows":[[2,"chat-bot"],[1,"testuser"]]}` — **rows as arrays in SELECT order, no column metadata** |
| SQL mode caveat | SQL `SELECT id, username FROM ezy_users` fails with SQLGrammarException — Hibernate-processed (entity-mapped names, not raw table names); the practical query mode is **JPQL against entity names**. Error responses are structured `{"success":false,"error":{"summary","hint","causes"}}` |
| `/graphql/api/v1/sql-scripts` | ✅ 200 — concatenated DDL of active modules (verified: starts with `CREATE TABLE IF NOT EXISTS ezy_data_i18n`). The unprefixed `/api/v1/sql-scripts` from integration-surfaces does **not** exist (HTML error page) — **mount correction applies** |

### Inbound event bridge (OQ-006 — answered) ✅

| Fact | Evidence |
|---|---|
| Actual endpoint: **`POST /graphql/api/v1/system-event` on the ADMIN lane** | route registered in admin-server.log; **does not exist on web lane** (404 both anonymous and token) |
| **Authentication IS enforced** | anonymous POST → `401 {"token":"invalid"}` — contrary to the documented caveat fearing it might be open |
| **Whitelist IS enforced** | with valid admin token, non-whitelisted event → `403` with `eventName` error key — the `allowing_handling_system_event_names` setting gates execution |
| Federation implication | instance-to-instance event exchange requires the receiving instance's admin token + whitelisted event names — secure-by-default, configuration-only |

### Fetchers and event handlers ✅

| Fact | Evidence |
|---|---|
| Authoring API contract | `POST /graphql/api/v1/graphql-fetcher/save` empty body → `200 {"saved":false,"warnings":["content is empty."],"errors":["queryName is required.","summary is required."]}` — validates queryName+summary+content; separate `/admin-graphql-fetcher/save` and `/event-handler/save` endpoints |
| Web lane `/graphql` POST | registered; unknown fetcher → `404 {"dataFetcher":"notFound"}` — fetcher-not-found rather than endpoint-missing, confirming the dispatcher is live |
| Schema introspection | lane-specific: web lane serves `GET /graphql/schema` + `/api/v1/graphql/schema.graphql` (unprefixed — graphql's web lane does not use the `/graphql/` plugin infix for these); admin lane serves `/graphql/api/v1/graphql/admin/schema.graphql` + `/graphql/api/v1/graphql/admin/fetcher/schema.graphql`; management variants `/management/api/v1/graphql/...` registered for the management app |
| Swagger UI shipped | `/graphql` GET serves swagger-ui assets on the web lane |

### Configuration (properties files extracted from container)

```properties
# web/plugins/graphql/resources/graphql.properties
graphql.enable=true
# admin/plugins/graphql/resources/graphql.properties
graphql.enable=true
graphql.authenticated=true
```

The previously undocumented keys are now concrete: `graphql.enable` gates the lane; `graphql.authenticated=true` on admin means admin GraphQL requires auth (consistent with the 401 evidence).

### Entity model — verified 2026-11-30

**One own table only.** information_schema on the sandbox shows graphql persists a single plugin-prefixed table:

**`graphql_webhooks`** — `id` PK · `event_name` · `webhook_type` · `endpoint_url` · `bearer_token` · `description` · `status` · `created_at`/`updated_at`. The outbound-webhook registry: when a platform event fires, matching rows drive fire-and-forget HTTP posts to `endpoint_url` with the bearer token. This is the only table — meaning **fetchers, event handlers, system-endpoints, and MCP tool definitions are NOT stored in graphql-prefixed tables**. They are platform-generic artifacts: the fetcher/handler content authored through `/graphql-fetcher/save` + `/event-handler/save` persists through the platform's script/content store (the `ezy_data*` / script-content machinery the sql-scripts endpoint exposes), and system-endpoints are registrations, not rows. Consequence for backup/migration: **the only graphql-specific data to preserve is `graphql_webhooks`** — everything else rides the platform's generic stores.

### REST exposure of plugin controllers (OQ-013 — answered) ✅

**The `packages_to_scan` mechanism works out of the box with zero configuration.** Evidence chain:

1. `WebGraphQLControllerConfig` bytecode contains the **default value** for `graphql.packages_to_scan`: `org.youngmonkeys.ezyarticle.web.controller.view, org.youngmonkeys.ezyarticle.web.controller.api, org.youngmonkeys.ecommerce.web.controller.view, org.youngmonkeys.ecommerce.web.controller.api` — ezyarticle + ecommerce web controllers are scanned by default; the key can be overridden in `web/plugins/graphql/resources/graphql.properties` (comma-separated packages) with a companion `graphql.packages_to_scan_changed` flag.
2. Runtime log proof on the sandbox: `WebGraphQLControllerConfig packages to scan: [...] controller classes: class ...WebProductCheckoutController filtered controller classes: ...` — scanning executes at startup.
3. **End-to-end confirmation: after installing graphql, the complete ecommerce storefront API surface mounted on the web lane** — verified from web-server.log route registrations: `POST /api/v1/checkout`, `POST /api/v1/checkout/shopping-cart-products/add`, `GET /api/v1/shopping-cart`, `POST /api/v1/orders/create`, `POST /api/v1/orders/create-payment-url`, `POST /api/v1/orders/create-waiting-to-confirm`, order status/delivery/QR endpoints, product catalog endpoints (`/api/v1/products`, categories, collections, size-color-price), shop/branch endpoints, plus page routes `/account/orders`, `/checkout/shopping-cart`, `/orders/{id}`.

**Consequence:** the headless-storefront capability is real and configuration-free — but it requires the graphql plugin to be installed. The ecommerce finding corrects to: storefront APIs are off **without** graphql, on **with** it (default scan covers them). Custom plugins can join the scan list by adding their controller packages to the `packages_to_scan` override.

## Complete endpoint inventory

**Counting convention:** runtime-extracted route registrations, deduplicated by exact method+path. HEAD twins of GET static assets excluded. Totals: **45 admin API routes** under `/graphql/api/v1/` · **11 management API routes** under `/management/api/v1/` (registered on the **web lane**) · **4 functional web-lane endpoints** + `/graphql` GET swagger UI (static assets excluded). The admin and web lanes mount different prefix shapes — admin APIs are plugin-prefixed (`/graphql/api/v1/…`), web APIs sit at root (`/graphql`, `/api/v1/graphql/…`) — do not confuse the two.

### Admin lane — `/graphql/api/v1/` (45)

**Authoring — fetchers + event handlers (3)**

| Method+Path | Purpose |
|---|---|
| `POST /graphql-fetcher/save` | create/update a web-lane script fetcher (validates queryName+summary+content — verified) |
| `POST /admin-graphql-fetcher/save` | same, for admin-lane fetchers |
| `POST /event-handler/save` | create/update a script event handler |

**System endpoints — outbound webhook CRUD (5)**

| Method+Path | Purpose |
|---|---|
| `GET /system-endpoints` | list registered system endpoints |
| `POST /system-endpoints/add` | register an endpoint |
| `GET /system-endpoints/{id}` · `PUT /system-endpoints/{id}` · `DELETE /system-endpoints/{id}` | per-endpoint read/update/delete |

**System event — inbound bridge (1)**

| Method+Path | Purpose |
|---|---|
| `POST /system-event` | receive an instance-to-instance platform event — **auth-enforced (401 anonymous) + whitelist-enforced (403 non-whitelisted)**, admin lane only |

**Data access (3)**

| Method+Path | Purpose |
|---|---|
| `POST /fetch-data` | run a JPQL query against entity names; rows returned as arrays in SELECT order (verified) |
| `GET /sql-scripts` | concatenated DDL of active modules (verified 200) |
| `PUT /settings` | graphql plugin settings |

**MCP server (2)**

| Method+Path | Purpose |
|---|---|
| `GET /mcp/tools` | enumerate the 78 admin MCP tools (verified) |
| `GET /mcp/web/tools` | enumerate the web-lane MCP tool list |

**Schema introspection — admin schemas (9)**

| Method+Path | Purpose |
|---|---|
| `GET /schemas/admin/classes` | all admin-side script-visible classes |
| `GET /schemas/admin/entity-class` | entity class schema |
| `GET /schemas/admin/event` · `GET /schemas/admin/event/by-name` | event schema lookup — collection + by-name are 2 distinct routes (2) |
| `GET /schemas/admin/ezy-function` | platform function schema |
| `GET /schemas/admin/singletons` | Java singleton services scripts can call |
| `GET /schemas/admin/template-parameters` | template parameter schema |
| `GET /schemas/admin/view` · `GET /schemas/admin/view/by-uri` | view schema lookup (2) |

**Schema introspection — web schemas (7)**

| Method+Path | Purpose |
|---|---|
| `GET /schemas/web/classes` | web-side classes |
| `GET /schemas/web/event` · `GET /schemas/web/event/by-name` | web event schemas (2) |
| `GET /schemas/web/ezy-function` | web function schema |
| `GET /schemas/web/singletons` | web singletons |
| `GET /schemas/web/view` · `GET /schemas/web/view/by-uri` | web view schemas (2) |

(admin 9 vs web 7: web lacks the `entity-class` and `template-parameters` variants)

**GraphQL schema documents (4)**

| Method+Path | Purpose |
|---|---|
| `GET /graphql/admin/schema.graphql` | full admin GraphQL schema |
| `GET /graphql/admin/fetcher/schema.graphql` | admin fetcher-authored schema |
| `GET /graphql/web/schema.graphql` | full web GraphQL schema |
| `GET /graphql/web/fetcher/schema.graphql` | web fetcher-authored schema |

**REST API documentation (2)**

| Method+Path | Purpose |
|---|---|
| `GET /rest/admin/swagger.yaml` | generated swagger for admin REST |
| `GET /rest/web/swagger.yaml` | generated swagger for web REST |

**Enum/metadata descriptions — i18n enum documentation (9)**

| Method+Path | Purpose |
|---|---|
| `GET /content-type-descriptions` | content-type enum labels |
| `GET /page-type-descriptions` | page-type enum labels |
| `GET /post-status-descriptions` · `GET /post-type-descriptions` | post enums (2) |
| `GET /product-status-descriptions` · `GET /product-type-descriptions` | product enums (2) |
| `GET /product-category-status-descriptions` · `GET /product-category-type-descriptions` | product-category enums (2) |
| `GET /template-type-descriptions` | template-type enum labels |

### Management lane — `/management/api/v1/` (11, registered on the web container)

| Method+Path | Purpose |
|---|---|
| `GET /management/api/v1/graphql/schema.graphql` | management GraphQL schema |
| `GET /management/api/v1/graphql/fetcher/schema.graphql` | management fetcher schema |
| `GET /management/api/v1/mcp/tools` | management MCP tool list |
| `GET /management/api/v1/rest/swagger.yaml` | management REST swagger |
| `GET /management/api/v1/schemas/classes` · `…/event` · `…/event/by-name` · `…/ezy-function` · `…/singletons` · `…/view` · `…/view/by-uri` | management schema introspection (7) |

Plus the non-API management endpoint `GET /management/graphql/schema` (operational namespace sibling of `/management/health-check` etc.).

### Web lane — root-mounted (4 functional + swagger UI)

| Method+Path | Purpose |
|---|---|
| `POST /graphql` | web fetcher dispatch — unknown fetcher → `404 {"dataFetcher":"notFound"}` (verified live) |
| `GET /graphql` + `/graphql/css/swagger-ui.css` + `/graphql/js/swagger-ui-bundle.js` | swagger UI assets for the schema browser |
| `GET+POST /graphql/mcp` | JSON-RPC MCP endpoint |
| `GET /graphql/schema` | web schema introspection (JSON-shaped) |
| `GET /api/v1/graphql/schema.graphql` | web schema document |

**Reconciliation:** 45 admin = 3 authoring + 5 system-endpoints + 1 system-event + 3 data access (incl. `PUT /settings`) + 2 MCP + 9 admin schemas + 7 web schemas + 4 graphql schema docs + 2 REST swagger + 9 enum descriptions = **45** ✓ — matches the runtime extraction exactly.

## Runtime corrections to integration-surfaces.md

1. `/api/v1/system-event` → actually `/graphql/api/v1/system-event`, **admin lane only, auth-enforced** (OQ-006 resolved positively).
2. `/api/v1/sql-scripts` → actually `/graphql/api/v1/sql-scripts`.
3. SQL data fetching is really JPQL-against-entities in practice.
4. `POST /graphql/mcp` exists on web but the enumerable tools surface is the admin REST endpoints.

## Integration surfaces

- **Admin:** `/graphql/api/v1/` — fetcher/handler authoring, fetch-data, sql-scripts, MCP tools, schema introspection, metadata description endpoints (post-types, product statuses etc. — i18n enum documentation).
- **Web:** `POST /graphql` (fetcher dispatch), `/graphql/mcp`, schema endpoints, swagger UI.
- **Events:** the event-handler authoring API exists; runtime event execution chain (script handlers + Java singletons, first-non-null) per original documentation — not re-executed this pass.

## MCP server + script execution internals — bytecode-verified (2026-12-03)

Deep `javap -p -c` of `graphql-web/admin-plugin-0.3.2` + sdk + `ezyhttp-server-graphql-1.6.7`. This is the most
capable **and** most dangerous plugin — read this before exposing the MCP endpoint. Full citations in
`<sandbox>/core-dive/w-mail-mcp/REPORT.md`.

### The central design — everything-is-an-event extensibility

MCP is a thin adapter over the event bus. `POST .../mcp` validates `jsonrpc=="2.0"`, extracts method/params,
**injects `requestArguments`/`userId`/`userRoles`/`accessToken` into params**, then dispatches purely by event:
`eventHandlerManager.handleEvent(method + "_mcp_method_event", paramsMap)`. MCP methods are **event handlers
discovered by naming suffix**, not hardcoded — `tools/list` scans all singletons for the `_mcp_tool_schema_event`
suffix (lazy, correct double-checked-locking + volatile). A tool is a **pair**: `<name>_mcp_tool_schema_event`
(schema) + `<name>_mcp_tool_event` (impl). Counted: **78 admin tool impls vs 5 web** — matches the live enumeration.
`tools/call` looks up `_mcp_tool_event` handlers and directly invokes them. Protocol version `2025-11-25`
(tools/resources/prompts/completion/logging). This is radically extensible — you can add MCP tools without touching
core — but you inherit the bus's total lack of isolation.

### Security posture — read before exposing (settles OQ-72) ⚠️

1. **No per-tool authorization.** `GraphQLMcpToolsCallMethodEventHandler.handleEventData` performs **zero** authz —
   it never inspects the injected `userId`/`userRoles`/`accessToken`, no ACL, no read/write split, no rate limiting.
   The only gate is all-or-nothing transport auth. **Once authenticated, every one of the ~80 admin tools is callable.**
   → treat the admin MCP endpoint as a root shell; network-restrict it (see security-hardening §7f).
2. **Fetcher-authoring = remote code deployment.** `save_fetcher`/`save_admin_fetcher` persist JavaScript as a
   `WEB_GRAPHQL_FETCHER_SCRIPT` post that executes through unsandboxed Rhino on every request — a remote authenticated
   code-deployment channel chaining into the Rhino RCE (security-hardening §7d/§7e cascade).
3. **Scripts execute with zero resource governance** — `JavascriptService.execute` uses `initStandardObjects()` (unsafe),
   injects `beanContext`/`getBean`/`properties` (incl. datasource creds) into scope, **no ClassShutter, no timeout, no
   memory/instruction cap, no watchdog**. `evaluateString` runs unbounded on the calling thread — an infinite loop or
   memory exhaustion consumes request threads permanently; on the synchronous bus this can stall unrelated work.
4. **Nothing is cached** — `JavascriptGraphQLDataFetcher.getData` **re-reads the post content from the DB on every
   request** and re-compiles the script fresh (`Context.evaluateString` per call). Expect a per-request DB+compile tax;
   keep fetchers small and few. Unpublishing the post is a kill switch (404).
5. **Validation never compiles scripts** — `validateFetcher` validates only the schema summary, never test-runs the JS.
   Broken fetchers deploy "successfully" and fail only per-request at runtime. Never trust "it validated."
6. **Silent-failure inheritance** — `AbstractEventHandler` swallows tool exceptions to null/logs; throwing MCP methods
   surface misleadingly as `-32601 method not found`. Never trust "no exception" as health evidence.

### The self-authoring agent loop — genuinely AI-native ✅ (with the above caveats)

The admin plugin ships a complete agent-operable loop: `createFetcherDraft` generates slug/group/summary-schema/JS
skeleton/schemaPreview/exampleQuery → `validateFetcher` checks schema → `saveFetcher` persists as a post → live GraphQL
query. `getFetcherRuntimeCatalog`/`getFetcherSummarySchema` embed extensive **agent-facing guidance strings compiled
into the bytecode** (builder patterns, `PostModel$PostModelBuilder` `$`-separator, `Class.forName`, web→`webXxx` beans
visibility-filtered vs admin→`adminXxx` full-access). An LLM agent can introspect schemas → draft → validate → save →
live-query entirely over MCP. **This is a deliberate AI-native, agent-operable design** — the platform is built to be
operated by agents. The power is real; so is the blast radius, because none of it is sandboxed or per-tool-authorized.

## The `/graphql` execution 404 — what it actually means (bytecode + timestamp-verified 2026-12-04)

Every non-trivial query against the web (and admin) `/graphql` execution endpoint returns an
empty-body `404`. **This is NOT an unmounted controller and NOT a missing `graphql.enable`** — it is a
GraphQL-layer "fetcher not found". Verified by matching timestamps: a `/graphql` POST at `03:00:11.996`
produces a post-handle 404 AND a `ConsultingGlobalExceptionHandler
HttpNotFoundException(code:404, data:{dataFetcher=notFound})` at the **same millisecond**, while the boot
log shows `/graphql - POST`/`GET` registered in `RequestHandlerManager`. `GraphQLController.fetch`
(bytecode) does `parseQuery → getQueryDefinitions → definition.getName() →
dataFetcherManager.getDataFetcher(name)` and throws `dataFetcher not found` when the manager returns null.

**So the controller is up and executing — the `GraphQLDataFetcherManager` is simply empty for every
queried name.** Two compounding causes:

1. **Post-based fetchers are structurally invisible to the schema and fragile at runtime.** They are
   resolved lazily per-request (`getDataFetcher` loops `provider.provide(name)` on a map-miss) and never
   populate the `dataFetchers` map that `getSortedQueryNameByGroupName()` reads — so introspection and
   `{"data":{}}` can never list them regardless. Worse, `PostGraphQLDataFetcherProvider.provide()` builds a
   fetcher for ANY name without validating the post exists (validation deferred to `getData()`), so a typo
   and a real fetcher are indistinguishable until execution.
2. **Even the built-in singleton fetcher query (`userUnreadNotificationCount`) 404s**, which means
   `getDataFetcher` returns null for it too — i.e. the built-in `@EzySingleton` fetcher beans
   (`org.youngmonkeys.graphql.web.fetcher.*`) are not in the manager either. Since they ARE in a subpackage
   of the plugin's declared `package=org.youngmonkeys.graphql` and their only dependency
   (`WebNotificationService`) is a core web bean that exists, the likely cause is a **bean-scan coverage
   gap**: the web lane's bean scan does not instantiate these fetcher singletons, so
   `GraphQLConfiguration.config()`'s `getSingletonsOf(GraphQLDataFetcher)` returns an empty list and the
   manager is built with zero fetchers.

**Red herrings ruled out:** `graphql.enable`/`graphql.authenticated` are `@EzyProperty` with no default
element and `graphql.properties` sets `enable=true` on both lanes; adding `graphql.enable=true` to
`web/settings/config.properties` + restart did NOT change the 404 — enable is not the operative variable.
The controller mounts regardless of it.

**Practical consequence:** treat web-lane GraphQL fetcher execution as **non-functional on a stock
runtime** — queries parse but no fetcher resolves. The MCP server (`/graphql/mcp`) is unaffected because it
is a separate scanned controller with its own tool-event resolution path, which is why MCP stays healthy
(80 tools) while execution 404s. The precise bean-scan reason the fetcher singletons are absent is the open
residual in OQ-100.

## Known gaps + open questions

- Writing/publishing a fetcher end-to-end (draft → publish → invoke) not yet exercised — the authoring API validation shape is verified; publication semantics per original docs. **Execution is additionally blocked by the empty-fetcher-manager issue documented above.**
- Outbound webhooks (`graphql_webhooks` table) — table present per migration; relay behavior not re-tested (integration-surfaces analysis stands: fire-and-forget). Confirmed 2026-12-03 bytecode: `AdminEzySystemEventHandler` POSTs the raw event map with Bearer token, catch-all → log; failed deliveries lost, no retry.
- ~~Rhino script execution sandboxing~~ — **RESOLVED 2026-12-03:** there is **no sandbox whatsoever** — no ClassShutter, full `initStandardObjects`, `beanContext`/`getBean`/`properties` injected, no timeout/memory/instruction cap. See internals section above + security-hardening §7d.
- `[UNVERIFIED]` whether any outer HTTP/Jetty request timeout indirectly bounds script execution — none exists inside the plugin bytecode; needs a live probe.

## Evidence log — 2026-11-30

1. Installed graphql 0.3.2 (marketplace latest), activated, restart, admin 200.
2. `GET /graphql/api/v1/mcp/tools` → 78 tools enumerated.
3. `POST /graphql/api/v1/fetch-data` JPQL → success with rows `[[2,"chat-bot"],[1,"testuser"]]`; SQL variant → structured SQLGrammar error.
4. `GET /graphql/api/v1/sql-scripts` → 200 concatenated DDL; `/api/v1/sql-scripts` → HTML error.
5. system-event probes: web lane 404 both auth states; admin lane anonymous → 401 `{"token":"invalid"}`; admin token + non-whitelisted event → 403 eventName error.
6. `POST /graphql/api/v1/graphql-fetcher/save {}` → validation errors listing required fields.
7. `POST /graphql` web → `404 {"dataFetcher":"notFound"}`.
8. graphql.properties extracted from both lanes (contents above).
9. Complete route extraction 2026-11-30: 45 admin API routes (deduped method+path) under `/graphql/api/v1/`; web lane registrations root-mounted (`/graphql`, `/graphql/mcp`, `/graphql/schema`, `/api/v1/graphql/schema.graphql` + swagger assets); 11 management API routes under `/management/api/v1/` registered on the web container — all enumerated in the inventory section above.
---

## Lane-B artifact refresh — 2026-12-10 (bytecode diff)

`graphql 0.3.3` is bytecode-proven to be a near-repackaging of 0.3.2: zero class additions/removals and exactly one meaningful class change, `AdminGraphQLWebhookReEncryptor`. Prior 0.3.1/0.3.2 runtime findings therefore carry forward to 0.3.3. The important operational delta is key rotation: webhook bearer tokens are encrypted at rest and must participate in the platform re-encryption pass; rotating keys without running it can make outbound webhook credentials unreadable. Webhook dispatch end-to-end remains unverified. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#8-graphql).


[Back to the plugin index](README.md)
