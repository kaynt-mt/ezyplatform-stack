# Graphql 0.3.3 runtime cross-check — 2026-12-11

Status: PARENT-ONLY / DONE_WITH_CONCERNS. No independent lane evidence exists because child-session creation remained unavailable with `out_of_quota`. Probes used only benign arithmetic/property values and disposable fixtures; no real secret or destructive payload was used. Artifact inference is separated in [graphql-parent-artifact-crosscheck-2026-12-11.md](graphql-parent-artifact-crosscheck-2026-12-11.md). Machine-readable matrix: [graphql-0.3.3-runtime-matrix-2026-12-11.json](graphql-0.3.3-runtime-matrix-2026-12-11.json).

## Positive controls and installation

- Install/activation verified graphql `0.3.3` in admin, web and socket modules. The compose service does not start the socket server.
- Anonymous admin MCP returned `401 {"token":"invalid"}`.
- Default web MCP returned `404 {"method":"notFound"}`.
- The probed management introspection route returned 401 for anonymous/invalid token. A valid admin bearer token and the custom `adminWebManagementAccessToken` header both returned 200, so this management surface is not public in this runtime.

## Fetcher execution and authentication matrix

| Probe | Exact runtime result | Meaning |
|---|---|---|
| anonymous exact built-in `get_user_unread_notification_count` | `401 {"authentication":"required"}` | built-in auth annotation is enforced |
| authenticated exact built-in query | `200 {"data":{"get_user_unread_notification_count":{"count":0}}}` | exact snake_case names work |
| camelCase/wrong names | `404 {"dataFetcher":"notFound"}` | name mismatch, not empty manager |
| fixture fetcher draft | `404 {"dataFetcher":"notFound"}` | drafts are not executable |
| same fixture updated to published | immediate `200`, no restart | post lifecycle controls execution hot |
| anonymous custom script context | `uidType null`, `uid null`, `hasRoles false` | custom scripts are public unless they self-check |
| authenticated custom script context | `uid 1`, `uidType number`, `hasRoles true` | nullable user context is injected |
| benign Java property script | anonymous `{"os":"Linux"}` | Rhino can reach Java classes in runtime |
| `query { __schema ... }` | `404 dataFetcher notFound`; bare `__schema` returned empty data 200 | no standards-compliant introspection proof |

The older corpus correction stands: web fetcher execution is functional. The deeper correction is that custom published fetchers are unauthenticated server-side JavaScript by default.

## MCP least-privilege matrix — decisive

A disposable admin fixture was created with exactly one role grant. Its permissions response was:

```json
{"superAdmin":false,"specialAdmin":false,"features":{"ai_tools":{"/graphql/mcp":["GET","POST"]}}}
```

Runtime contrast:

| Action using that ai_tools-only token | Result |
|---|---|
| direct `POST /graphql/api/v1/graphql-fetcher/save` | `403 {"permission":"denied"}` |
| direct `GET /graphql/api/v1/system-endpoints` | `403 {"permission":"denied"}` |
| MCP `save_graphql_fetcher` draft | **200, saved true** |
| MCP `save_graphql_fetcher` publish=true | **200, status PUBLISHED** |
| anonymous public `/graphql` query of that published fetcher | **200 with script-controlled output** |
| benign Java property in that published fetcher | **anonymous 200 `{"os":"Linux"}`** |
| MCP `admin_graphql_data_fetching` | `403 {"permission":"denied"}` |
| MCP `search_posts` | `403 {"permission":"denied"}` |

This proves two things at once:

1. Per-tool authorization exists in some handlers; the old absolute “all tools are callable” claim is refuted.
2. The authoring boundary is nonetheless broken in practice: the same principal denied by the REST feature gate can use MCP to deploy a public executable script. The mechanism is the unregistered check URI plus `AdminRolesProxy`'s allow-when-no-feature behavior.

A follow-up parent control inspected the live `/management/features` registry and reproduced the contrast in a fresh ai_tools-only fixture: the registry contains `/graphql/api/v1/graphql-fetcher/save` but not `/graphql/graphql-fetcher/save`; it contains `/ezyarticle/api/v1/pages/fragments` but omits bare `/ezyarticle/pages/fragments`. Under that fixture `get_page_fragments` succeeded while `search_posts` still returned 403. This confirms that the MCP matrix is a registry-mismatch/ungated-check problem, not absence of authorization machinery.

## MCP content tooling side effects

`get_page_fragments` with no keyword executed successfully for the ai_tools-only fixture and enumerated the fragment map. `get_page_fragment` for a deliberately nonexistent `gq_fixture_page/gq_fixture_missing` pair returned `isError:false` and **created** a new PUBLISHED `FRAGMENT` post whose content was the fragment name. The row did not exist before the call. Therefore this read-shaped MCP tool is not read-only and can mutate the public content inventory.

`get_graphql_fetcher_by_name` returned the fixture fetcher's full script `content`, summary, schema preview, status and admin URL to the same ai_tools-only fixture.

## Data-fetching matrix

| Probe | Result |
|---|---|
| JPQL `SELECT u.id, u.username FROM User u` limit 2 | success true, rows returned |
| native SQL `SELECT id, username FROM ezy_users` limit 2 | success true, rows returned |
| JPQL `UPDATE User ...` | success false, `jpqlQuery must be a select statement` |
| negative skip | success false, `skip must not be negative` |

Validation failures return HTTP 200 with structured `success:false`, not HTTP 400. The validator is real, but the feature remains broad cross-plugin database read power.

## Settings and scanner hazard rehearsal

A sparse `PUT /graphql/api/v1/settings` with body `{}`:

1. returned HTTP 204;
2. wrote `enable_rest_api_docs=false`, `enable_graphql_docs=false`, `enable_web_mcp_server=false` and an empty whitelist;
3. created `web/settings/graphql-config.properties` containing only `graphql.packages_to_scan_changed=true`;
4. after restart, `/api/v1/products` no longer returned its JSON response and instead fell through to the themed Not-found HTML page; `/graphql` post-backed fetchers still executed;
5. deleting the four settings rows and config file, then restarting, restored `/api/v1/products` JSON.

This runtime-confirms the artifact kill-switch chain. Any sparse settings save can silently unmount scanned ezyarticle/ecommerce controllers on restart while leaving script fetchers alive.

## Documentation and MCP feature flags

Default absent settings mean docs/web MCP are off:

- default web MCP: 404 JSON;
- default schema/swagger docs: not found. View failures may render the theme's Not-found HTML with HTTP 200, so status alone is not enough.

With explicit true settings and a valid full config body, without restart:

- `/api/v1/graphql/schema.graphql` → 200 `application/graphql`;
- `/api/v1/rest/swagger.yaml` → 200 `application/x-yaml`;
- `/graphql/schema` → 200 schema HTML;
- correct swagger UI route is `/rest/swagger`.

When `enable_web_mcp_server=true` was explicitly written, anonymous probes succeeded: ping 200, tools/list 200, and a nonexistent-product price lookup returned a tool-level `isError` response. Enabling web MCP therefore intentionally exposes the commerce/skill utility MCP tools to anonymous callers; it is not an authenticated user API.

## System-event and event-handler rehearsal

| Probe | Result |
|---|---|
| anonymous `POST /graphql/api/v1/system-event` | 401 |
| valid admin + non-whitelisted event | 403 `eventName` |
| valid admin + whitelisted `gq_fixture_event` before/after handler install | post-backed event handler executed immediately |
| Rhino script `eventData.value` | null |
| Rhino script `eventData.get("value")` | 7 |

This confirms the whitelist is enforced and dynamic published event scripts execute without restart. It also confirms the runtime-catalog warning that Java Maps need `.get(...)`; dot access does not reliably work in Rhino.

## Webhook custody probe

A disposable system endpoint was created with fixture token material. Database inspection showed bearer token length 64 and exact plaintext/prefix equality checks false; the API detail response contained only id/link/description/status and omitted token. This confirms encrypted-at-rest and non-readback response behavior. Dispatch/retry behavior was not runtime-proven.

## Cleanup verification

All graphql fixtures were removed before publication:

- fixture web fetcher/event/fragment posts and their post meta/history/index/term rows removed;
- disposable webhook removed;
- disposable ai_tools admin, role, role-feature grants and admin tokens removed;
- direct fixture user token and orphan user tokens for deleted fixture users removed;
- graphql settings rows and `web/settings/graphql-config.properties` removed;
- fixture fetcher then returned `404 {"dataFetcher":"notFound"}`;
- `/api/v1/products` again returned JSON;
- direct SQL deletion removed the fixture fragment post but not the manager's in-memory fragment registration, so `gq_fixture_page` still appeared in the fragment-name map until service restart; after restart the fixture lookup was empty. This is evidence about manual SQL cleanup, not proof that the normal application delete path has the same residue.

## Limits

No independent child lane, no socket-server runtime, no webhook receiver/delivery rehearsal, no encryption-key rotation rehearsal, no distributed deployment, no malicious/exfiltrating JavaScript, no resource-exhaustion test, and no exhaustive MCP write matrix beyond the decisive save/fragment proofs.
