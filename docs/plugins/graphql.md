# graphql

The platform's low-code engine: script fetchers, event handlers, outbound webhooks, inbound event bridge, controlled SQL/JPQL, and the MCP server.

- **Version verified:** `0.3.2` (admin+web+socket) on core 1.6.1 — note the stack manifest pins 0.3.1; marketplace serves 0.3.2 (same drift pattern as ecommerce, folded into OQ-012). · **Verified:** 2026-11-30 on sandbox (deps ezyarticle+ecommerce active).
- **Method:** dev-first with live probes. This deep-dive corrects several integration-surfaces details with runtime evidence.

---

## Feature inventory — runtime-verified

### MCP server ✅

| Fact | Evidence |
|---|---|
| **78 admin MCP tools** | `GET /graphql/api/v1/mcp/tools` with admin bearer → 200, 78 tools enumerated: `admin_graphql_data_fetching`, `create_admin_graphql_fetcher_draft`, `create_graphql_fetcher_draft`, `get_admin_class_schema`, `get_admin_entity_class_schema`, `get_admin_event_schema[_by_name]`, `get_admin_ezy_function_schema`, `get_admin_graphql_fetcher[_by_name/_schema]`, `get_admin_singleton_schema`, `get_admin_swagger`, `get_admin_template_parameters_schema`, `get_admin_view_schema`, `get_content_template` + more (first 20 sampled) |
| Separate web MCP tool list | `GET /graphql/api/v1/mcp/web/tools` route registered |
| JSON-RPC endpoint | `POST /graphql/mcp` registered on web lane (GET+POST); admin lane exposes tools via REST-shaped endpoints |

### Data fetching (OQ-009 — answered) ✅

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
| Schema introspection | `GET /graphql/schema`, `/api/v1/graphql/schema.graphql`, management variants `/management/api/v1/graphql/...` registered |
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

### REST exposure of plugin controllers (OQ-013 — answered) ✅

**The `packages_to_scan` mechanism works out of the box with zero configuration.** Evidence chain:

1. `WebGraphQLControllerConfig` bytecode contains the **default value** for `graphql.packages_to_scan`: `org.youngmonkeys.ezyarticle.web.controller.view, org.youngmonkeys.ezyarticle.web.controller.api, org.youngmonkeys.ecommerce.web.controller.view, org.youngmonkeys.ecommerce.web.controller.api` — ezyarticle + ecommerce web controllers are scanned by default; the key can be overridden in `web/plugins/graphql/resources/graphql.properties` (comma-separated packages) with a companion `graphql.packages_to_scan_changed` flag.
2. Runtime log proof on the sandbox: `WebGraphQLControllerConfig packages to scan: [...] controller classes: class ...WebProductCheckoutController filtered controller classes: ...` — scanning executes at startup.
3. **End-to-end confirmation: after installing graphql, the complete ecommerce storefront API surface mounted on the web lane** — verified from web-server.log route registrations: `POST /api/v1/checkout`, `POST /api/v1/checkout/shopping-cart-products/add`, `GET /api/v1/shopping-cart`, `POST /api/v1/orders/create`, `POST /api/v1/orders/create-payment-url`, `POST /api/v1/orders/create-waiting-to-confirm`, order status/delivery/QR endpoints, product catalog endpoints (`/api/v1/products`, categories, collections, size-color-price), shop/branch endpoints, plus page routes `/account/orders`, `/checkout/shopping-cart`, `/orders/{id}`.

**Consequence:** the headless-storefront capability is real and configuration-free — but it requires the graphql plugin to be installed. The ecommerce finding corrects to: storefront APIs are off **without** graphql, on **with** it (default scan covers them). Custom plugins can join the scan list by adding their controller packages to the `packages_to_scan` override.

## Runtime corrections to integration-surfaces.md

1. `/api/v1/system-event` → actually `/graphql/api/v1/system-event`, **admin lane only, auth-enforced** (OQ-006 resolved positively).
2. `/api/v1/sql-scripts` → actually `/graphql/api/v1/sql-scripts`.
3. SQL data fetching is really JPQL-against-entities in practice.
4. `POST /graphql/mcp` exists on web but the enumerable tools surface is the admin REST endpoints.

## Integration surfaces

- **Admin:** `/graphql/api/v1/` — fetcher/handler authoring, fetch-data, sql-scripts, MCP tools, schema introspection, metadata description endpoints (post-types, product statuses etc. — i18n enum documentation).
- **Web:** `POST /graphql` (fetcher dispatch), `/graphql/mcp`, schema endpoints, swagger UI.
- **Events:** the event-handler authoring API exists; runtime event execution chain (script handlers + Java singletons, first-non-null) per original documentation — not re-executed this pass.

## Known gaps + open questions

- Writing/publishing a fetcher end-to-end (draft → publish → invoke) not yet exercised — the authoring API validation shape is verified; publication semantics per original docs.
- Outbound webhooks (`graphql_webhooks` table) — table present per migration; relay behavior not re-tested (integration-surfaces analysis stands: fire-and-forget).
- Rhino script execution sandboxing — unverified beyond documentation.

## Evidence log — 2026-11-30

1. Installed graphql 0.3.2 (marketplace latest), activated, restart, admin 200.
2. `GET /graphql/api/v1/mcp/tools` → 78 tools enumerated.
3. `POST /graphql/api/v1/fetch-data` JPQL → success with rows `[[2,"chat-bot"],[1,"testuser"]]`; SQL variant → structured SQLGrammar error.
4. `GET /graphql/api/v1/sql-scripts` → 200 concatenated DDL; `/api/v1/sql-scripts` → HTML error.
5. system-event probes: web lane 404 both auth states; admin lane anonymous → 401 `{"token":"invalid"}`; admin token + non-whitelisted event → 403 eventName error.
6. `POST /graphql/api/v1/graphql-fetcher/save {}` → validation errors listing required fields.
7. `POST /graphql` web → `404 {"dataFetcher":"notFound"}`.
8. graphql.properties extracted from both lanes (contents above).

[Back to the plugin index](README.md)
