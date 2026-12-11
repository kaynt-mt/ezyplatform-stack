# graphql

The platform's low-code engine: script fetchers, event handlers, outbound webhooks, inbound event bridge, controlled SQL/JPQL, dynamic controller scanning, schema/docs introspection, and the MCP server.

- **Version verified:** `0.3.3` on the 2026-12 sandbox runtime (admin+web modules active; socket artifact inspected but socket service not started). 0.3.2 was previously verified on core 1.6.1/1.6.3.
- **Evidence:** [../research/graphql-deep-dive-2026-12-11.md](../research/graphql-deep-dive-2026-12-11.md) plus parent-only artifact/runtime matrices. No independent lane exists because child sessions were quota-blocked.
- **Operational verdict:** highest-power low-code integration engine. Treat the `graphql` feature, script authoring, and admin MCP as privileged database/code capability. **Do not treat `ai_tools` as least-privilege in 0.3.3** until upstream fixes the per-tool authorization mapping.

> **Core correction remains true:** web fetcher execution is functional. Use exact annotated snake_case fetcher names from the SDL, not assumed camelCase names. `get_user_unread_notification_count` is correct; `userUnreadNotificationCount` is not. Published `WEB_GRAPHQL_FETCHER_SCRIPT` posts execute; drafts return `404 {"dataFetcher":"notFound"}`.

## Critical security findings — decisive runtime/artifact evidence 2026-12-11

1. **MCP authoring privilege escalation.** A fixture admin whose only permission was `ai_tools` on `/graphql/mcp` was denied direct `POST /graphql/api/v1/graphql-fetcher/save` with 403, but MCP `save_graphql_fetcher` saved and published a script. Anonymous `POST /graphql` then executed it. A benign Java probe returned `{"os":"Linux"}` anonymously.
2. **Central dispatch has no authorization layer, but some individual tools do check roles.** `admin_graphql_data_fetching` and `search_posts` correctly denied the same ai_tools-only fixture. The corrected model is inconsistent/decentralized per-tool authz, not “every tool unprotected.”
3. **High-impact check URIs are mismapped.** Save/authoring handlers check `/graphql/graphql-fetcher/save`, `/graphql/admin-graphql-fetcher/save`, and `/graphql/event-handler/save`; the live feature registry contains only the `/api/v1` forms. Core `AdminRolesProxy` returns true when no feature exists for the checked URI, so these checks are effectively absent.
4. **Read-shaped MCP tools are not read-only and fragment checks are also ungated.** `get_page_fragment` for a nonexistent fragment created a PUBLISHED `FRAGMENT` post. `get_page_fragments` enumerates the map and `get_graphql_fetcher_by_name` returns full script source. Bare `/ezyarticle/pages/fragments` is absent from the live feature registry even though `/ezyarticle/api/v1/pages/fragments` is present; artifact shows the concrete fragment controller subclass does not inherit `@EzyFeature`.
5. **Custom web script fetchers are public by default.** Anonymous scripts receive `userId null` and no roles; authenticated users receive id/roles. Only fetchers whose code or annotations implement explicit checks are protected. Script bodies run as server-side Rhino code.
6. **Rhino is trusted-code execution.** Runtime proved Java class access with a benign property probe. Artifact confirms `beanContext`, `getBean`, application `properties`, and logger exposure, with no sandbox/timeout/memory/instruction governance in the inspected execution path.
7. **Validation does not compile JavaScript.** `validateFetcher` checks queryName/summary schema and warns only on blank content; it never test-runs or parses the script. Broken scripts can publish successfully and fail per-request.
8. **Sparse settings save can unmount scanned controllers.** `PUT /graphql/api/v1/settings {}` returns 204 but writes false toggles/empty whitelist and a scanner config containing only `graphql.packages_to_scan_changed=true`; after restart `/api/v1/products` no longer returned JSON. Deleting the malformed state and restarting restored it.

## Exact artifact and migration boundary

- 0.3.3 zip sha256 `a23a869c5398974a9a3f931aebdf9bb4c1bc7902243a7641842a02cea3a88c86`; 0.3.2 `acf8bf625deda6f9c748bdd01742e1c19e11b10db2122a2d5962c433d68b5be5`.
- 0.3.2→0.3.3 changes exactly one class: `AdminGraphQLWebhookReEncryptor`. The release wires webhook bearer-token re-encryption into the core key-rotation interface. It is encryption maintenance, not an authz hardening release.
- One plugin-owned table: `graphql_webhooks` / 9 columns / 3 secondary indexes / no foreign keys.
- Fetchers and event handlers are **ezyarticle posts**, not `ezy_data*` rows: post types `EVENT_HANDLER_SCRIPT`, `ADMIN_GRAPHQL_FETCHER_SCRIPT`, `WEB_GRAPHQL_FETCHER_SCRIPT`; term types for fetcher groups. Backups must include the generic ezyarticle content/meta/term/index plane as well as `graphql_webhooks`.
- No down migration ships, and artifact shows no plugin-owned script cleanup. Treat script posts as persistent code artifacts until removal semantics are explicitly verified.
- Fetcher posts default to content type `THYMELEAF` when contentType is omitted, but execution still treats them as Rhino JavaScript. Do not infer execution behavior from the label.

## Fetcher execution contract — verified

| Behavior | Runtime evidence |
|---|---|
| Exact built-in `get_user_unread_notification_count` anonymous | `401 {"authentication":"required"}` |
| Same query with user token | `200 {"data":{"get_user_unread_notification_count":{"count":0}}}` |
| Wrong/camelCase name | `404 {"dataFetcher":"notFound"}` |
| Draft script post | 404 dataFetcher notFound |
| Publish same post | immediate 200 without restart |
| Update published script content | immediate changed output without restart |
| Anonymous custom script context | `userId null`, no roles |
| Authenticated custom script context | numeric user id + roles object |
| `eventData.value` in Rhino event script | null |
| `eventData.get("value")` | actual value |

The maintainer-authored runtime catalog exposed through `get_graphql_fetcher_runtime_catalog` is canonical usage guidance. It correctly warns to use `.get(...)` on Java maps, prefer web beans in web fetchers/admin beans in admin fetchers, use `{ * }` for all fields, and avoid standard `query($var: Type)` declarations because the parser is a custom subset. Artifact confirms script content is re-read and evaluated per execution, so keep fetchers small and treat unpublishing as the hot kill switch.

## Data fetching — corrected

`POST /graphql/api/v1/fetch-data` supports both JPQL entity queries and native SQL selects. Runtime:

- JPQL `SELECT u.id, u.username FROM User u` → rows.
- SQL `SELECT id, username FROM ezy_users` → rows.
- JPQL `UPDATE ...` → structured `success:false`, “must be a select statement”.
- Negative skip → structured validation failure.

Artifact validation rejects blank/overlong queries, comments, semicolons/multiple statements, non-select leading shape, many DDL/DML/locking/transaction keywords and dangerous database functions/schemas; limit must be 0..1000 and a 30s timeout hint is set. Validation failures return HTTP 200 with `success:false`. Despite hardening, this is intentionally broad cross-plugin database read power.

## MCP surface

- Admin MCP JSON-RPC: `GET/POST /graphql/mcp`, feature `ai_tools`, authenticated; protocol version `2025-11-25`.
- Admin MCP metadata endpoints: `GET /graphql/api/v1/mcp/tools` and `GET /graphql/api/v1/mcp/web/tools`.
- Admin tool count: **78** on 0.3.3. Implementation is dynamic event dispatch: `tools/list` indexes `_mcp_tool_schema_event` singletons and `tools/call` indexes `_mcp_tool_event` singletons, then caches them after first use.
- Web MCP: `GET/POST /graphql/mcp`, default-off. Explicit enablement makes it intentionally anonymous-accessible: ping/tools/list and product lookup succeeded without user auth.
- Web MCP tool count: 5 (`create_product_checkout_link`, `fetch_product_price`, `get_skill`, `ping`, `search_skills`). Checkout-link creation builds a checkout URL; it does not itself create an order.
- The probed management introspection route is mounted on the web lane and requires an admin token in this runtime. Both bearer and `adminWebManagementAccessToken` were accepted; anonymous/invalid returned 401.

## Endpoint inventory corrections

Runtime-extracted, deduplicated by method+path:

- **45 admin API routes** under `/graphql/api/v1/`.
- **Admin dynamic dispatch:** `GET/POST /graphql`.
- **Admin MCP:** `GET/POST /graphql/mcp`.
- **11 management API routes** under `/management/api/v1/`, plus `GET /management/graphql/schema`.
- Admin MCP metadata is also exposed through `GET /graphql/api/v1/mcp/tools` and `/mcp/web/tools` inside the 45-route admin API count.

Grouped exact admin API inventory: authoring 3; system endpoints/events 6; data/sql/settings 3; MCP metadata 2; admin schema introspection 9; web schema introspection 7; GraphQL SDL 4; REST swagger 2; enum/i18n metadata 9. The grouped route inventory is preserved in [../research/graphql-parent-artifact-crosscheck-2026-12-11.md](../research/graphql-parent-artifact-crosscheck-2026-12-11.md); the machine-readable matrix carries the exact extracted routes.
- **Web dynamic/docs:** `GET/POST /graphql`, optional `GET+POST /graphql/mcp`, optional `GET /graphql/schema`, optional `GET /rest/swagger`, optional `GET /api/v1/graphql/schema.graphql`, optional `GET /api/v1/rest/swagger.yaml`.

Important corrections:

- Public swagger UI is `/rest/swagger`, **not** `/graphql/swagger`.
- `GET /graphql` returns a JSON GraphQL response shape, not the swagger UI.
- Inbound event bridge is `POST /graphql/api/v1/system-event` on the **admin lane**, authenticated and whitelist-enforced.
- SQL script download is `/graphql/api/v1/sql-scripts`, not unprefixed `/api/v1/sql-scripts`.

## Settings, docs and controller scanning

Defaults when settings rows are absent: docs/web MCP disabled; scanner uses built-in packages for ezyarticle/ecommerce web controllers. Packaged lane properties are `graphql.enable=true` on web/admin plus `graphql.authenticated=true` on admin. The exact default scan list is `org.youngmonkeys.ezyarticle.web.controller.view,org.youngmonkeys.ezyarticle.web.controller.api,org.youngmonkeys.ecommerce.web.controller.view,org.youngmonkeys.ecommerce.web.controller.api`.

With explicit true settings and valid full config:

- `/api/v1/graphql/schema.graphql` → 200 `application/graphql`
- `/api/v1/rest/swagger.yaml` → 200 `application/x-yaml`
- `/graphql/schema` → 200 HTML
- `/rest/swagger` → swagger UI route

When docs are disabled, not-found views may render the theme's Not-found HTML with HTTP 200. Check content type/body, not status alone.

`PUT /graphql/api/v1/settings` is destructive for sparse requests. Operators must submit every boolean, the full whitelist, and complete `configFileContent` including `graphql.packages_to_scan`. After any save, restart-check a known scanned endpoint such as `/api/v1/products`.

## System events and webhooks

- Inbound `POST /graphql/api/v1/system-event`: anonymous 401, valid admin + non-whitelisted event 403, whitelisted event dispatches to admin event handlers.
- Reserved internal `ezy_system_event` cannot be invoked through this public bridge.
- Post-backed event handlers execute immediately when published/whitelisted.
- Outbound system endpoints live in `graphql_webhooks`; bearer tokens are encrypted-shaped at rest and omitted from API responses.
- Artifact-only dispatch boundary: activated rows are POSTed fire-and-forget with bearer token; errors are logged/caught; there is no retry queue, delivery ledger, response-status validation or URL scheme/host restriction. Runtime delivery behavior remains an open question.

## Socket lane

The socket plugin declares zone `chat` and scans graphql/ecommerce packages, but `allowRequest()` returns false. It contributes shared MCP commerce handlers rather than external socket request controllers. The compose service does not start socket, so runtime behavior is not claimed.

## Safe operating posture

1. Network-restrict admin MCP or put it behind a proxy that filters tool names/scopes.
2. Do not give `ai_tools` to lower-trust agents as a least-privilege boundary in 0.3.3.
3. Treat any role with `graphql` as database-read/code-deploy capable.
4. Publish no custom fetcher unless it explicitly validates `userId`/`userRoles` and uses least-privilege web beans.
5. Review `WEB_GRAPHQL_FETCHER_SCRIPT`, `ADMIN_GRAPHQL_FETCHER_SCRIPT`, and `EVENT_HANDLER_SCRIPT` posts as code, not content.
6. Keep web MCP disabled unless anonymous commerce/skill utility access is intended.
7. Never sparse-PUT settings; preserve complete scanner config.
8. Backup webhook rows plus generic ezyarticle script posts before upgrades/key rotation; rehearse encryption-key rotation on a copy.

See [../research/graphql-deep-dive-2026-12-11.md](../research/graphql-deep-dive-2026-12-11.md) for exact evidence, matrices, cleanup, and unresolved questions.
