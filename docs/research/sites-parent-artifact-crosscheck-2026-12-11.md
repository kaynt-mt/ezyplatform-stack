# Sites parent artifact cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. No independent artifact lane exists because child-session creation failed with `out_of_quota`. This is the parent's direct artifact evidence, not independent confirmation. Machine-readable matrix: [sites-parent-artifact-matrix-2026-12-11.json](sites-parent-artifact-matrix-2026-12-11.json).

## Exact artifact

`Sites 0.0.4` is a free DevOps module for Java 8/core 1.6.3. Zip sha256 `0d30e9de99ba7066803bbb8ece78d0313c8d3759d6d47f665ac7146229c739d0`, 299,752 bytes, 37 entries, 18 extracted files. It contains an admin plugin (68 classes), identical SDK jars in admin/web (25 classes), a web plugin shell (7 classes), and `ezyfox-server-java-client-1.3.2` (142 classes). Exact hashes are in the JSON matrix.

Release archaeology:

- 0.0.1/0.0.2 were admin-only and already had the same 15 API route shape with a single `status` column.
- 0.0.3 split lane statuses and added the destructive `alter_servers_node_statuses.sql` migration.
- 0.0.4 adds `public_host`, the first web-plugin shell, and client 1.3.2. No route expansion.

## Route census

Exactly **15 admin API routes**: 4 server CRUD, 4 generic HTTP proxy verbs, 1 socket proxy, 2 socket permission, 4 settings/heartbeat. Admin views are the module index plus `/sites/servers` and `/sites/settings`. Web has **zero controllers, templates, static resources or routes**; its 7 classes are only converters/repositories/services for `sites_servers`.

## Dependency correction

`dependencies.xml` mentions `data-backup 0.0.9`, `logs-monitor 0.0.5` and `socket-monitor 0.0.3`, but these are development/system references, not enforced runtime plugin dependencies. Sites starts without data-backup/logs-monitor. No persistent audit-log integration was found; socket proxy attempts are ordinary logger lines (`admin: ... proxies socket request ...`) and do not include request payloads. `socket-monitor` is hardcoded only as a built-in permission target.

## Decisive artifact findings

1. Sites is a **shared-database self-registration control plane**, not a central independent poller. Startup upserts the local node; the heartbeat thread updates only the local row every 15 seconds when enabled.
2. `HEARTBEAT_LOST` is **read-time derived**, not persisted. Non-current rows stored as `RUNNING` display `HEARTBEAT_LOST` when `now-lastHeartbeatAt>45000`. The current node is always displayed admin `RUNNING`; current web/socket use live local port probes.
3. Heartbeat shutdown marking is best-effort only through a JVM shutdown hook; kill/crash/network loss leaves `RUNNING` until read-time aging.
4. `serverType` is effectively vestigial in 0.0.4: only `NODE` may be registered, migration deletes old `WEB`/`SOCKET` rows and rewrites `ADMIN` rows to `NODE`, while proxy lookup always uses the `NODE` row regardless of the path variable.
5. Registry validation is length/requiredness only. `url` may be malformed or point to an arbitrary host; `host`/`publicHost` have no IP/DNS format validation.
6. HTTP proxy validation blocks literal traversal, leading `//`, backslashes, whitespace/control and `://` inside the forwarded path, but does not validate the registered base URL. It forwards the caller bearer token plus selected headers and most `x-*` headers.
7. Loop protection is incomplete. Remote WEB forwarding sets `X-Sites-Proxy-Forwarded`; remote ADMIN/NODE proxying does not. A nested proxy path can therefore re-enter proxying on the next hop.
8. HTTP response proxying is incomplete for generic web use: redirects are not followed, but `Location` is not forwarded; only content type, `Cache-Control`, `Content-Disposition` and custom `x-*` headers survive.
9. Socket proxy endpoint is only `@Authenticated`; there is no `@EzyFeature`. Permission checkers/rules are the entire authorization boundary.
10. The socket-monitor built-in checker allows **every socket-monitor command** for `super_admin`, `devops` or `socket_management`; command granularity is ignored for that built-in target.
11. Custom rules match exact zone+app/plugin and exact command unless `commands` is empty/null, in which case they are wildcard command grants. Roles and targets are not validated for existence.
12. Socket execution uses a shared internal service account `sites_socket_connector` with the `devops` role and a persistent `SOCKET_TOKEN`. The original caller is not the socket user; end-to-end attribution and least privilege stop at the sites permission layer.
13. The connector uses raw TCP `127.0.0.1:<tcp-port>` (3005 in stock settings), not websocket 2208. It serializes one outstanding request per target and correlates only by target+command.
14. The broad `sites_settings` object is dead stock configuration. The stock settings UI exposes only heartbeat and socket proxy permissions; the stock web module never reads it. `PUT /settings` is still a full replacement after Java defaults are reconstructed, so sparse PUTs can wipe custom values if an integrator uses that setting row.
15. Server update is replacement-like for mutable fields: `publicHost` is always written and therefore omitted `publicHost` clears it. `nodeId` is immutable in practice because update merge ignores it.
16. Admin list rendering escapes server fields and only links `http(s)` URLs; inspected templates do not show an obvious stored-XSS sink.
17. Migration has no rollback/down script. `alter_servers_node_statuses.sql` deletes legacy `WEB`/`SOCKET` rows and rewrites `ADMIN` rows to `NODE`; snapshot before upgrade.

## Official-documentation contradictions

Official maintainer text is useful but overstates important boundaries:

- “cannot go outside registered nodes” is false for a manually registered arbitrary/malformed URL; the registry itself is the egress allowance and has no URL validation.
- “cannot loop between servers” is false for remote ADMIN/NODE chaining; only the WEB-forwarding branch carries the anti-loop marker.
- “stops heartbeat for over 45 seconds then changes to Heartbeat Lost” is only display-time derivation for non-current rows, not a persisted central transition.
- “add web and socket nodes” is obsolete in 0.0.4 because only `NODE` rows are accepted and old `WEB`/`SOCKET` rows are deleted by migration.
- “socket default port 2208” is not the sites connector/health port; sites uses raw TCP 3005 for Java client proxying and socket health, while 2208 is the websocket lane.
