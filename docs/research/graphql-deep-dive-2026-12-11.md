# Graphql deep dive — 2026-12-11

Status: DONE_WITH_CONCERNS. Evidence is parent artifact inspection plus disposable-sandbox runtime probes. **No independent lane evidence exists**: child-session creation remained unavailable with `out_of_quota`; decisive claims were parent-checked against exact bytecode, responses, database rows and cleanup state. Artifact inference is labeled separately from runtime proof.

Cross-check artifacts: [parent artifact report](graphql-parent-artifact-crosscheck-2026-12-11.md) / [artifact matrix](graphql-parent-artifact-matrix-2026-12-11.json) and [runtime report](graphql-0.3.3-runtime-crosscheck-2026-12-11.md) / [runtime matrix](graphql-0.3.3-runtime-matrix-2026-12-11.json).

## Exact artifact and inventory

- Download: `https://ezyplatform.com/api/v1/released-projects/graphql/0.3.3/download`.
- 0.3.3 zip sha256 `a23a869c5398974a9a3f931aebdf9bb4c1bc7902243a7641842a02cea3a88c86`; 0.3.2 `acf8bf625deda6f9c748bdd01742e1c19e11b10db2122a2d5962c433d68b5be5`.
- Artifact modules are admin/web/socket `0.3.3`; dependencies declared `ezyarticle,ecommerce` for admin/web and `ecommerce` for socket; Java target 1.8.
- Jar/class counts: admin plugin `b6bad462e4c42f1ffe3a5992a3c357f7d297f48246fddf7d4f8deca17b39e819` / 277 classes; web plugin `54bf4d57e0991408d46b67f8a2415fc408a1b75ddcd7fa539f2fbf8b62bb0d9d` / 68; socket plugin `56786091629394a558f0dad6fbc8d40394837e6c1eaf2655427488c8bb018432` / 13; SDK `b59161021c21af8b6bd67d09254ff0c6e0f552816d55227c3981660ca7b7cb20` / 93 and byte-identical across lanes.
- Route inventory: 45 admin API method+URI routes under `/graphql/api/v1/`, plus `GET/POST /graphql` dynamic admin dispatch and `GET/POST /graphql/mcp`; 11 management API routes under `/management/api/v1/` on the web lane plus `/management/graphql/schema`; public web surface includes dynamic `/graphql`, optional `/graphql/mcp`, optional schema/swagger docs.
- Runtime schema: exactly 1 plugin-owned table, `graphql_webhooks` / 9 columns / 3 secondary indexes / no foreign keys. Fetchers and event handlers are ezyarticle generic content rows, not plugin-owned tables.
- Release delta: 0.3.2→0.3.3 has exactly one normalized class-bytecode change, `AdminGraphQLWebhookReEncryptor`. It wires webhook bearer-token re-encryption into the core key-rotation interface. This is a narrow encryption-maintenance release, not a broad authz hardening release.

## Operational verdict

Graphql 0.3.3 is the platform's highest-power low-code integration engine, not a safe general-purpose API plugin. It is useful for controlled server-side integration and agent tooling only when the operator treats script authoring, the `graphql` feature, and especially the MCP surface as privileged code/database capability.

**Do not treat `ai_tools` as a least-privilege machine-account boundary in 0.3.3.** Runtime proves an admin whose only permission is `ai_tools` on `/graphql/mcp` can use MCP to publish a public server-side JavaScript fetcher even though the same principal is denied by the direct REST authoring endpoint. Until upstream fixes the per-tool URI checks or adds central scopes, use network restrictions/proxy filtering and do not issue broad ai_tools tokens to lower-trust agents.

## Decisive findings — runtime-confirmed chains with artifact mechanisms

1. **MCP privilege escalation chain is real.** Fixture permissions were exactly `ai_tools: /graphql/mcp GET+POST`, with `superAdmin:false` and `specialAdmin:false`. Direct `POST /graphql/api/v1/graphql-fetcher/save` returned 403, but MCP `save_graphql_fetcher` saved and then published a fetcher. Anonymous `/graphql` executed it. A benign `java.lang.System.getProperty("os.name")` script returned `Linux` anonymously.
2. **The cause is decentralized inconsistent authorization, not total absence of per-tool checks.** Central MCP dispatch performs no role check. `tools/list`/`tools/call` lazy-cache `_mcp_tool_schema_event`/`_mcp_tool_event` singletons (protocol `2025-11-25`). Some handlers check `AdminRolesProxy`; `admin_graphql_data_fetching` and `search_posts` correctly denied the ai_tools-only fixture. But save/authoring checks use unregistered URI strings missing `/api/v1`; runtime `/management/features` confirms the exact mismatch. Core `AdminRolesProxy` returns true when a URI has no registered feature.
3. **Read-shaped MCP tools can mutate content and inherit a second authz gap.** `get_page_fragment` for a deliberately missing fragment created a new PUBLISHED `FRAGMENT` post containing the fragment name. `get_page_fragments` enumerated the fragment map and `get_graphql_fetcher_by_name` returned full script source to the same ai_tools-only fixture. For fragments, bare `/ezyarticle/pages/fragments` is absent from the live feature registry even though the API variant is present; artifact shows the concrete controller subclass does not inherit the superclass `@EzyFeature`. These are not safe read-only agent tools.
4. **Custom web fetchers are public code by default.** Anonymous execution received `userId null`/no roles; authenticated execution received numeric user id and roles. Only individually annotated built-ins such as `get_user_unread_notification_count` are automatically authenticated. Operators must explicitly check `userId`/`userRoles` inside every non-public script.
5. **Post lifecycle controls execution hot.** The same fixture fetcher returned 404 as DRAFT and executed immediately after a publish update, without restart. Runtime also changed the same published post from the boolean fixture to the Java-property fixture and immediately observed changed output; artifact confirms published content is re-read and evaluated on every execution. Validation does not compile or parse JavaScript before publication. Event scripts likewise executed immediately once published/whitelisted.
6. **Rhino is unsandboxed trusted-code execution.** Runtime proved Java class access with a benign property probe. Artifact adds `beanContext`, `getBean`, application `properties`, logger, and no ClassShutter/timeout/memory/instruction governance in the inspected core execution path. Do not let untrusted or lower-trust actors write/publish script posts.
7. **Script authors must use Java-map access.** Runtime event probe: `eventData.value` produced null while `eventData.get("value")` returned 7. The built-in runtime catalog's `.get` warning is accurate.
8. **Data fetching is hardened but intentionally broad.** JPQL and native SQL selects worked. JPQL update was rejected as non-select; negative skip rejected. Artifact validation rejects comments/semicolons/multi-statements, many DDL/DML/dangerous patterns, overlong queries, negative skip and limit outside 0..1000, with a 30-second timeout hint. It remains cross-plugin read power, not a safe reporting endpoint for broad roles.
9. **Sparse settings save is destructive.** `PUT {}` returned 204 but wrote false booleans/empty whitelist and a config file containing only `graphql.packages_to_scan_changed=true`. After restart, scanned ecommerce `/api/v1/products` no longer returned JSON while post-backed fetchers still executed. Deleting the settings/file and restarting restored the products API. Always submit the complete settings payload including full `graphql.packages_to_scan`; the artifact default is `org.youngmonkeys.ezyarticle.web.controller.view,org.youngmonkeys.ezyarticle.web.controller.api,org.youngmonkeys.ecommerce.web.controller.view,org.youngmonkeys.ecommerce.web.controller.api`.
10. **Docs are default-off and feature-gated.** Explicit true settings enabled `/api/v1/graphql/schema.graphql`, `/api/v1/rest/swagger.yaml`, `/graphql/schema` without restart. Correct swagger UI route is `/rest/swagger`; `/graphql` GET is not swagger UI. When docs are off, view failures can fall through to themed Not-found HTML with HTTP 200, so content type/body must be checked.
11. **Web MCP is default-off and public when enabled.** Explicit enablement allowed anonymous ping/tools/list/product lookup. This is a deliberate public utility endpoint, not a user-authenticated MCP lane. The exposed tools are commerce/skill helpers; create-checkout-link builds a URL and does not itself create an order.
12. **The probed management introspection route is authenticated in this runtime.** Anonymous/invalid management probes returned 401; standard bearer and `adminWebManagementAccessToken` both returned 200. The surface still exposes extensive implementation/schema metadata to any admin token that can use it.
13. **System-event ingress is secure by default but high-power when configured.** Anonymous/non-whitelisted probes were rejected. Whitelisting a disposable event allowed immediate post-backed Rhino execution. The reserved internal `ezy_system_event` cannot be invoked through this endpoint.
14. **Webhook custody is encrypted-shaped and non-readback.** A disposable token row was length-64 ciphertext-shaped and did not equal plaintext; API detail omitted token. Artifact adds fire-and-forget dispatch, no retry/queue/delivery ledger/status validation, no URL scheme/host restriction, and 0.3.3 key-rotation integration.
15. **Graphql scans and exposes plugin controllers by default.** With a valid/default scan config, ecommerce `/api/v1/products` returned JSON through the web lane. The sparse config hazard removed that scanned surface after restart. This scan mechanism is powerful and operational-coupling-heavy.
16. **GraphQL is a subset, not spec-complete.** Exact snake_case fetcher names are required. `query { __schema ... }` is not usable introspection; bare `__schema` returned empty data. The authoring catalog explicitly rejects standard variable type declarations and directs clients to pass variables separately.
17. **Socket lane is mostly inert for external requests.** Artifact `allowRequest=false`; it contributes shared MCP commerce event handlers in socket context. The compose service does not start socket, so no positive socket-runtime claim is made.

## Corrected corpus claims

- Corrected: the older absolute claim that once authenticated every MCP tool is callable is too broad. Central dispatch has no authz, but individual tools can and sometimes do check roles. The practical verdict is worse in a different way: several high-value checks are mismapped and ineffective, so ai_tools-only can still deploy public code.
- Corrected: native SQL is not merely broken/JPQL-shaped; raw native selects work subject to the validator.
- Corrected: scripts are stored as ezyarticle posts/meta/terms, not `ezy_data*` script rows or graphql-owned tables.
- Corrected: `/graphql` GET is GraphQL execution, not swagger UI; swagger UI is `/rest/swagger`.
- Corrected: the web fetcher manager is not empty/nonfunctional. Exact names and publication state matter.
- Corrected: page-fragment MCP reads are not read-only because missing fragments are created.
- Preserved: web fetcher execution is functional, exact `get_user_unread_notification_count` is the correct built-in name, and published fetcher JavaScript is privileged code execution.

## Migration, backup and upgrade boundaries

- Fresh schema creates only `graphql_webhooks`. There is no plugin-owned alter chain in 0.3.3 and no down migration.
- 0.3.2→0.3.3 changes no schema. Its operational importance is key rotation: use 0.3.3 before rotating encryption keys if webhook bearer tokens must remain decryptable. Do not claim rotation success without rehearsal; mixed undecryptable rows are untested.
- Script fetchers/event handlers survive in generic ezyarticle content tables and can survive plugin reinstall/upgrade. Backup must include `ezyarticle_posts`, post meta, post-term relations, terms, generated index rows and `graphql_webhooks`.
- Deactivating/removing graphql does not inherently delete script posts. Those posts may become executable again when the plugin is reinstalled. Treat them as persistent code artifacts.
- Settings/config files are outside the database table boundary. `web/settings/graphql-config.properties` controls controller scanning and must be backed up/restored with care; a malformed sparse file can remove scanned routes after restart.
- Compile metadata lags the current runtime wave (ecommerce 1.6.0/ezylogin 0.4.8/ezysupport 0.6.3 pins versus newer runtime artifacts). Tested paths worked on the newer sandbox, but this is not a compatibility guarantee for every method.

## Residual open questions

These remain unresolved and are registered in [../open-questions.md](../open-questions.md):

- webhook delivery/retry/response semantics against a real receiver;
- encryption-key rotation rehearsal for webhook tokens;
- socket-host runtime behavior;
- exact reachability ceiling of Java/bean/property/file/network/process operations without using dangerous payloads;
- distributed/system-event ordering and bridge blast radius;
- complete MCP tool authorization matrix after upstream fixes.

## Cleanup verification

All fixtures were removed before publication: ai_tools admin/role/grants/tokens, direct fixture user token and orphan tokens, fixture web/admin-relevant posts and post associations, webhook row, settings rows and scanner config file. Post-cleanup probes showed fixture fetcher 404 and `/api/v1/products` JSON restored. Direct SQL deletion left one in-memory fragment registration until service restart; after restart the fixture lookup was empty.
