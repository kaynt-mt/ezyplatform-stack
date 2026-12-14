# Socket-monitor deep dive — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. Independent artifact/runtime lanes could not be created because child sessions failed with `out_of_quota`; this report uses parent artifact and controlled disposable-sandbox runtime evidence only. Cross-checks: [artifact](socket-monitor-parent-artifact-crosscheck-2026-12-11.md) / [matrix](socket-monitor-parent-artifact-matrix-2026-12-11.json), [runtime](socket-monitor-0.0.3-runtime-crosscheck-2026-12-11.md) / [matrix](socket-monitor-0.0.3-runtime-matrix-2026-12-11.json).

## Executive verdict

Socket-monitor 0.0.3 is **not** a broad socket control plane and does **not** mutate socket state. It is a read-only monitoring/introspection plugin inside the `admin` zone. Its dominant risk is sensitive topology/configuration disclosure to any accepted socket operator role, amplified by token-only socket login and by the platform ability to proxy socket commands through Sites.

The 0.0.3 release meaningfully hardens older 0.0.1/0.0.2 behavior by adding a coarse authorization interceptor and the `socket_management` role. However, the interceptor is **role-name based, not feature-granular**: `management`/`devops` annotations do not divide command access. A role accepted at login can execute every implemented command.

## Exact artifact identity

- Marketplace latest: `0.0.3`, Java 8, free, category `devops`.
- Zip sha256 `4f36871d327b552382021fcebbe4ade76589dcededb1d8a4b7e506c4f25488c9`; jar sha256 `69da9ee9ce1b9d7afdb9d668f3a5f8b030afa57222f1de8ab8f2283750a67b3a`; 24 classes.
- Socket-plugin only, zone `admin`, `listen_events=USER_LOGIN`; no HTTP routes, no UI, no migrations, no plugin-owned tables.
- 0.0.1/0.0.2 had the same 12 commands but only 19 classes and lacked the permission/service/repository/interceptor chain. Therefore **upgrading to 0.0.3 is a security-relevant hardening step**.

## Command and authorization model

Exactly 12 artifact-implemented commands: `liveTime`, `concurrentSessions`, `concurrentUsers`, `trafficDetails`, `cpuUsage`, `memoryUsage`, `networkTraffic`, `threadCount`, `activeThreads`, `zoneList`, `serverCommands`, `settings`.

Authorization chain:

1. Socket login uses `adminAccessToken` accepted as shared core `ACCESS_TOKEN` or `SOCKET_TOKEN`.
2. Runtime positive control: a valid token authenticated even with wrong username/password; bad/missing token and default `admin/admin` without token failed.
3. `AdminLoginController` computes `socketMonitorAccessible` when the authenticated admin has `super_admin`, `devops`, or `socket_management`.
4. A plugin-wide interceptor returns `403 forbidden` otherwise.

Runtime boundary controls:

- seller-only fixture admin: login and `PLUGIN_INFO` succeeded, every command returned `403 forbidden`;
- `socket_management` fixture: all tested `devops` and `management` labelled commands succeeded, despite no feature rows existing for the fixture role;
- accepted roles therefore receive the entire command surface. There is **no verified least-privilege split** between monitoring concurrency and exposing settings/topology.

## Sensitive exposure

`zoneList` and `serverCommands` expose a cross-zone inventory of socket apps/plugins and command names. In the sandbox this included chat/E2EE/chatBot/MCP-shaped commands and lucky-wheel `spin`, plus a platform-injected `mcpToolList` entry that socket-monitor itself does not implement.

`settings` exposes ports, all zone names, plugin counts, session/threadpool/rate configuration and the socket administrator username. Runtime output masked administrator password/access token as `*******`, but artifact behavior is simply `settings.toMap()`; masking is not a minimization boundary designed by the plugin.

`activeThreads` exposes detailed JVM thread names/ids/CPU time. These are read-only outputs but are high-quality reconnaissance for realtime topology, installed modules and available attack primitives.

## Correctness defects

Runtime/artifact agreement confirms:

- `networkTraffic` returns `{}` because `NetworkPoint` lacks getters for `inputBytes`/`outputBytes`.
- `trafficDetails` uses the misspelled output key `wesocket`; equivalently, it exposes a typo key `wesocket`.
- `TrafficDetails.getCurrentOutputDataTransferRate()` adds socket output twice rather than socket+websocket output.
- Unknown command `noSuch` produced no response frame before timeout, not a structured error.
- Module command sets can be `null` when a context lacks the `commands` property, so consumers must tolerate null command lists.

These do not create write risk, but they make socket-monitor unreliable as a sole observability source.

## Persistence, migration, backup and rollback

No plugin tables/migrations ship. Startup inserts core role name `socket_management` / `Socket Management` priority `127` if absent. Runtime confirmed the row appeared at first socket startup. Deleting/disabling the plugin does not remove that row or role assignments; there is no rollback script.

Backup implication: socket-monitor has no data of its own, but a platform backup/restore involving socket-monitor authorization must include core admin role tables. Rollback from 0.0.3 to 0.0.1/0.0.2 would remove the interceptor classes and materially weaken authorization; avoid downgrading across this boundary.

## Integration boundaries

- Socket listener transports are raw TCP `3005`, websocket `2208`, UDP `2611`; Sites socket health uses raw TCP `3005`, not websocket `2208`.
- A valid admin token also authenticated into zone `chat` as an ADMIN identity in runtime. Socket-monitor handlers remain in zone `admin`, but admin-token credential use is broader than one zone.
- Sites can proxy socket execution through the shared `sites_socket_connector` devops identity. Because socket-monitor grants all commands to `devops`, a Sites socket-proxy rule can expose the entire read-only monitoring surface through that shared identity even when the original HTTP caller is not a socket operator.
- No command mutates runtime state in the artifact. Risk is disclosure/reconnaissance, not direct shutdown/control.

## Operational guidance

1. Use 0.0.3; do not use 0.0.1/0.0.2 on exposed socket lanes.
2. Assign `socket_management` only to operators who may see full socket topology/settings/thread inventory; there is no narrower built-in command scope.
3. Protect socket tokens as high-value credentials: token alone is the login credential, token type is shared with core admin access, and the same token can authenticate in non-admin zones.
4. Do not expose websocket `2208`/raw TCP `3005` publicly without network authentication or a tightly controlled proxy. In particular, scope Sites socket-proxy rules command-by-command; empty command lists are wildcard grants.
5. Treat `networkTraffic` as broken and verify packet-rate math independently if using `trafficDetails` for capacity decisions.
6. Backup/restore core role tables, and audit/remove leftover `socket_management` assignments when uninstalling the plugin.

## Residual uncertainty / not verified

- UDP command behavior was not probed.
- Raw TCP client commands were not re-probed directly in this round; transport listener presence and Sites TCP health behavior were verified, while command behavior was websocket-probed.
- No load/rate-limit testing was performed because the configured action is session disconnect and the test was intentionally non-disruptive.
- Whether other platform components enforce `@EzyFeature` elsewhere was not generalized; the conclusion here is scoped to socket-monitor runtime behavior.
