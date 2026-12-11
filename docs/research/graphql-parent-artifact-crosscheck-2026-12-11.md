# Graphql parent artifact cross-check — 2026-12-11

Status: PARENT-ONLY / DONE_WITH_CONCERNS. No independent lane evidence exists because child-session creation remained unavailable with `out_of_quota`. This is a raw artifact cross-check, not publishable truth by itself; decisive claims were integrated only after comparison with the runtime matrix.

Machine-readable matrix: [graphql-parent-artifact-matrix-2026-12-11.json](graphql-parent-artifact-matrix-2026-12-11.json).

## Artifact inventory

- 0.3.3 zip sha256 `a23a869c5398974a9a3f931aebdf9bb4c1bc7902243a7641842a02cea3a88c86`; 0.3.2 zip sha256 `acf8bf625deda6f9c748bdd01742e1c19e11b10db2122a2d5962c433d68b5be5`.
- Modules: admin plugin 277 classes, web plugin 68, socket plugin 13, SDK 93 classes; identical SDK and `ezyhttp-server-graphql-1.6.7.jar` copies ship in each lane.
- Declared dependencies: admin/web `ezyarticle,ecommerce`; socket `ecommerce`; socket zone `chat`.
- Compile metadata pins ecommerce `1.6.0`, ezyarticle `1.5.8`, ezylogin `0.4.8`, ezymail `0.3.4`, ezysupport `0.6.3`, `javax.mail 1.6.2`, `jsoup 1.18.3`, `zxing 3.5.3`. Runtime verification happened on ecommerce 1.6.2/ezyarticle 1.5.8/ezylogin 0.4.9/ezysupport 0.6.4, so tested paths are compatible but metadata lags the current release wave.

## Exact 0.3.2 → 0.3.3 delta

Normalized class-bytecode comparison found exactly one changed class and no added/removed classes:

`org/youngmonkeys/graphql/admin/encryption/AdminGraphQLWebhookReEncryptor.class`

The change is security-maintenance significant: 0.3.3 implements core `AdminEncryptedDataReEncryptor` and consumes `AdminEncryptedValueReEncryptor`; 0.3.2 exposed only a raw `Function<String,String>` method and was not wired to that core interface. Both versions batch-walk `graphql_webhooks` in pages of 100 and rewrite nonblank bearer tokens. Therefore 0.3.3 is the version that actually participates in the core encryption-key rotation contract. Packaging/dependency metadata otherwise changed only in version strings.

## Schema and migration boundary

Exactly one plugin-owned table ships in `resources/scripts/tables.sql`:

`graphql_webhooks` — `id`, `event_name`, `webhook_type`, `endpoint_url`, `bearer_token`, `description`, `status`, `created_at`, `updated_at`; three secondary indexes; no foreign keys.

Correction to the older corpus wording: fetchers/event handlers are **not** stored in `ezy_data*` or a graphql-prefixed script table. They are generic ezyarticle content rows:

- post types `EVENT_HANDLER_SCRIPT`, `ADMIN_GRAPHQL_FETCHER_SCRIPT`, `WEB_GRAPHQL_FETCHER_SCRIPT`;
- term types `ADMIN_GRAPHQL_FETCHER_GROUP`, `WEB_GRAPHQL_FETCHER_GROUP`;
- event name metadata key `event_name`;
- group linkage through `ezyarticle_post_terms`.

Backup/restore therefore needs `ezyarticle_posts`, post meta, post-term links, terms and their generated index rows in addition to `graphql_webhooks`. No down migration ships. 0.3.2→0.3.3 has no schema migration.

## Route inventory corrections

Runtime registration/annotation reconciliation on 0.3.3:

- 45 unique admin API method+URI routes under `/graphql/api/v1/`.
- Admin dynamic GraphQL dispatch: `GET/POST /graphql` (authenticated lane).
- Admin MCP endpoint: `GET/POST /graphql/mcp`.
- 11 management API routes on the web lane under `/management/api/v1`, plus `GET /management/graphql/schema`.
- Public web dynamic/docs surface: `GET/POST /graphql`, `GET+POST /graphql/mcp`, `GET /graphql/schema`, `GET /rest/swagger`, `GET /api/v1/graphql/schema.graphql`, `GET /api/v1/rest/swagger.yaml` (the docs/API routes are feature-flagged).
- Correction: public swagger UI is `/rest/swagger`, not `/graphql/swagger`; `GET /graphql` is GraphQL execution and returns a JSON-shaped empty result for an empty request, not the swagger UI.

Exact 45-route admin API inventory, grouped:

- Authoring (3): `POST /graphql/api/v1/graphql-fetcher/save`, `/admin-graphql-fetcher/save`, `/event-handler/save`.
- System endpoints/events (6): `GET /system-endpoints`, `POST /system-endpoints/add`, `GET|PUT|DELETE /system-endpoints/{id}`, `POST /system-event`.
- Data/settings (3): `POST /fetch-data`, `GET /sql-scripts`, `PUT /settings`.
- MCP metadata (2): `GET /mcp/tools`, `/mcp/web/tools`.
- Admin schemas (9): `/schemas/admin/classes`, `/entity-class`, `/event`, `/event/by-name`, `/ezy-function`, `/singletons`, `/template-parameters`, `/view`, `/view/by-uri`.
- Web schemas (7): `/schemas/web/classes`, `/event`, `/event/by-name`, `/ezy-function`, `/singletons`, `/view`, `/view/by-uri`.
- GraphQL schema documents (4): `/graphql/admin/schema.graphql`, `/graphql/admin/fetcher/schema.graphql`, `/graphql/web/schema.graphql`, `/graphql/web/fetcher/schema.graphql`.
- REST swagger (2): `/rest/admin/swagger.yaml`, `/rest/web/swagger.yaml`.
- Enum/i18n metadata descriptions (9): content/page/post status+type/product status+type/product-category status+type/template type description endpoints.

Non-API admin routes include the dynamic `/graphql` dispatcher, JSON-RPC `/graphql/mcp`, view pages `/graphql/`, `/graphql/api-types`, `/graphql/rest/swagger/{target}`, `/graphql/schema/{target}`, `/graphql/settings`, `/graphql/system-endpoints`, and swagger static assets.

## Security-relevant artifact facts

1. **MCP is dynamic event dispatch.** `GraphQLMcpToolsCallMethodEventHandler` lazy-indexes singleton event handlers ending `_mcp_tool_event` and invokes the matching handler. It has no central role/scope check. `tools/list` separately indexes `_mcp_tool_schema_event` singletons; both indexes are cached after first use, so Java MCP tool extensions are restart/plugin-load-bound rather than hot content. The controller advertises protocol version `2025-11-25`.
2. **The older absolute claim “every tool is callable once authenticated” is too broad.** Some tools do enforce `AdminRolesProxy` themselves: for example `admin_graphql_data_fetching` checks exact `/graphql/api/v1/fetch-data` POST; template/mail/term/search handlers check their registered feature URIs. Central dispatch is still not an authorization layer.
3. **Many high-impact checks use unregistered route strings, making them effectively ungated.** `AdminRolesProxy.isAccessible` returns true when `FeatureURIManager` has no feature for the URI. The save/authoring checks use `/graphql/graphql-fetcher/save`, `/graphql/admin-graphql-fetcher/save` and `/graphql/event-handler/save`, but the actual registered feature URIs contain `/api/v1`. `get_admin_view_url` likewise checks `/ezyarticle/post-by-slug/{slug}` instead of `/ezyarticle/api/v1/post-by-slug/{slug}`. Core `FeatureURIManager` keys exact full request URIs plus only the trailing-slash variant; it does not normalize away `/api/v1`, so the missing-prefix mismatch is decisive rather than cosmetic.
3a. **The page-fragment failure has a second, subtler cause.** The MCP checks use bare `/ezyarticle/pages/fragments`. Artifact inspection shows `EzyArticlePageFragmentController` is only a `@Controller` subclass of `PageFragmentController`; it does not repeat the superclass's `@EzyFeature` annotation, and `EzyFeature` is not `@Inherited`. Runtime's `/management/features` confirms the bare view path is absent even though `/ezyarticle/api/v1/pages/fragments` is registered. Thus the check falls through allow-all even before considering the API-path mismatch.
4. **Read-shaped tools can expose or mutate content.** Fetcher lookup returns full script source. Page-fragment lookup uses `getOrCreateFragmentPostId`, so a missing fragment can create content rather than merely read it. Runtime cleanup additionally observed that direct SQL deletion removes the stored fragment post but not the in-memory page/fragment registration until restart; this does not prove the normal application delete path has the same residue, but it makes manual DB cleanup/restart ordering important.
5. **Script execution is trusted-code execution by design.** Web/admin script fetchers and event handlers call the core Rhino `JavascriptService`. The core service uses `initStandardObjects`, exposes `beanContext`, `getBean`, application `properties`, `logger`, and injects request/user context; there is no ClassShutter, timeout, memory cap or instruction cap in the inspected execution path.
6. **Custom web script posts are not automatically authenticated.** `WebJavascriptGraphQLDataFetcher` has no `@Authenticated`; it merely injects nullable `userId`/`userRoles`. Built-in fetchers can opt into authentication individually, as `WebUserUnreadNotificationCountFetcher` does.
7. **Validation does not compile or parse script content.** `validateFetcher` validates queryName and the summary schema, warns when content is blank, and generates a schema preview; it never invokes Rhino or syntax-checks JavaScript. Broken scripts can pass validation/publication and fail only at request time.
7a. **Published content is re-read per execution.** `JavascriptGraphQLDataFetcher.getData` fetches published post content on every invocation and passes it to `javascriptService.execute`; content edits therefore take effect without a restart. Unpublishing is a hot kill switch, while lifecycle/cache behavior around slug deletion/recreation still needs care.
7b. **Fetcher save metadata is inconsistent.** If `contentType` is omitted, fetcher posts default to `THYMELEAF`; execution still treats the post body as Rhino JavaScript. Event handlers default to Mozilla Rhino. Operators must not infer the execution engine from the displayed post content type.
8. **Fetcher/query execution is a subset, not standards GraphQL.** There is no artifact evidence of spec-compliant introspection, mutations, subscriptions or full variable-declaration support. The authoring catalog itself instructs clients not to use `query($var: Type)` declarations and to pass values through the custom variables map.
9. **Data fetching is hardened compared with older corpus assumptions but remains intentionally broad.** The repository normalizes quotes/whitespace, rejects comments/semicolons/multiple statements, requires a leading `select`, forbids DDL/DML/transaction/locking keywords and several dangerous database functions/schemas, caps query length at 8192, requires `0 <= limit <= 1000` and nonnegative skip, and sets a 30-second query-timeout hint. Native SQL is truly native (`createNativeQuery`) and JPQL uses entity names. It is still cross-plugin database read power for any role that can use it.
10. **Settings writes are destructive when sparse.** Primitive booleans deserialize false when absent, null event names become an empty set, and `emptyIfNull(configFileContent)` writes an empty config. `writeConfigFile` then appends `graphql.packages_to_scan_changed=true`; on the next scan, blank `packages_to_scan` plus changed=true makes `WebGraphQLControllerConfig` return without registering scanned controllers. The artifact default scan list is exactly `org.youngmonkeys.ezyarticle.web.controller.view,org.youngmonkeys.ezyarticle.web.controller.api,org.youngmonkeys.ecommerce.web.controller.view,org.youngmonkeys.ecommerce.web.controller.api` and is used only when no changed config overrides it.
11. **Web MCP is optional and public by design when enabled.** The web controller is `@Authenticatable`, not strictly authenticated. It injects user id zero/null-shaped context for anonymous callers. The default setting is off.
12. **Management introspection is powerful.** Management endpoints expose REST swagger, class/event/ezy-function/singleton/view schemas, GraphQL schemas and MCP tool metadata. They implement `ManagementController`; runtime must confirm token enforcement rather than assuming the route is public.
13. **System-event ingress is explicitly restricted.** The controller requires feature `system_event`; the validator rejects anonymous/non-whitelisted execution and always rejects the reserved internal `ezy_system_event` name. Custom whitelisted event names dispatch to the admin event bus.
14. **Outbound webhooks are fire-and-forget.** `AdminEzySystemEventHandler` pages activated rows for internal `ezy_system_event`, posts the event body with `Authorization: Bearer <decrypted-token>`, catches `Throwable`, and continues. There is no retry queue, delivery ledger, response-status validation, dead-letter state or circuit breaker in the artifact. Blank tokens are skipped even though endpoint creation requires a token.
15. **Webhook endpoint validation is minimal.** It requires a nonblank token, length-checks link to 2048 and validates status vocabulary, but does not validate URL scheme/host or prevent loopback/private-network targets. This is privileged-admin SSRF-capable configuration, not an anonymous exploit by itself.
16. **Webhook token custody is better than plaintext but rotation-sensitive.** Save/update encrypts nonblank tokens through core setting encryption; reads/decryption happen only inside the dispatch/service path. API responses omit token. 0.3.3 wires re-encryption into core key rotation.
17. **Socket lane is not a socket request surface.** `allowRequest()` returns false; it scans `org.youngmonkeys.graphql` and `org.youngmonkeys.ecommerce` and contributes shared MCP commerce handlers in the socket context. The compose service does not start socket, so runtime behavior remains separately unproven.

Additional packaged defaults: admin `graphql.properties` contains `graphql.enable=true` and `graphql.authenticated=true`; web contains `graphql.enable=true`. These are lane gates/authentication defaults, not the separate docs/web-MCP feature flags stored in settings rows.

## Boundary classifications

- Runtime-confirmed: see [graphql-0.3.3-runtime-crosscheck-2026-12-11.md](graphql-0.3.3-runtime-crosscheck-2026-12-11.md).
- Artifact-confirmed but not runtime-proven here: webhook dispatch/retry/response semantics, core key-rotation execution, socket-host behavior, distributed/event-bus races, exact reachability ceiling of dangerous Java operations.
- Corrected stale claims: native SQL does work within the validator; page-fragment tools are not read-only; admin MCP is not uniformly unprotected per tool; `/graphql` GET is not swagger UI; fetcher/event scripts are ezyarticle posts rather than `ezy_data` script rows.
