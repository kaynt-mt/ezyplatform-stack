# socket-monitor

Socket-lane monitoring — an `admin`-zone socket plugin exposing read-only module/settings/statistics commands over the realtime channel. Version `0.0.3` adds a coarse role gate, but any accepted role gets the whole monitoring surface.

- **Marketplace version on core 1.6.3:** `0.0.3` · **Verified:** 2026-12-11 parent artifact + disposable-sandbox runtime; no independent lane because `out_of_quota` blocked child-session creation.
- **Deep dive:** [../research/socket-monitor-deep-dive-2026-12-11.md](../research/socket-monitor-deep-dive-2026-12-11.md) · parent cross-checks: [artifact](../research/socket-monitor-parent-artifact-crosscheck-2026-12-11.md), [runtime](../research/socket-monitor-0.0.3-runtime-crosscheck-2026-12-11.md).
- **Exact artifact:** zip sha256 `4f36871d327b552382021fcebbe4ade76589dcededb1d8a4b7e506c4f25488c9`; jar sha256 `69da9ee9ce1b9d7afdb9d668f3a5f8b030afa57222f1de8ab8f2283750a67b3a`; 24 classes, socket-plugin only.

---

## What it is

Exactly 12 artifact-implemented commands, all read-only monitoring/introspection:

`liveTime`, `concurrentSessions`, `concurrentUsers`, `trafficDetails`, `cpuUsage`, `memoryUsage`, `networkTraffic`, `threadCount`, `activeThreads`, `zoneList`, `serverCommands`, `settings`.

There are **no HTTP routes, browser UI, plugin-owned tables or migration scripts**. The plugin binds to socket zone `admin` and listens to `USER_LOGIN`.

## Access model — verified correction

Socket login is token-only in the custom admin path: a valid `adminAccessToken` authenticates even if username/password are wrong. Bad/missing tokens fail. Once logged in, socket-monitor allows the command only if the admin has one of:

- `super_admin`
- `devops`
- `socket_management`

Runtime confirmed a seller-only admin can login and discover the plugin but receives `403 forbidden` on commands. Runtime also confirmed `socket_management` can execute both `management`-labelled and `devops`-labelled commands, even with no feature rows assigned. Therefore the effective boundary is the coarse role gate, not fine-grained `@EzyFeature` labels.

`0.0.1`/`0.0.2` already had the same command inventory but lacked this interceptor/role-bootstrap chain. Upgrade to `0.0.3` before exposing the lane.

## What authorized operators can see

- `zoneList`/`serverCommands`: cross-zone app/plugin command inventory, including chat/E2EE/chatBot/MCP-shaped commands when installed. Runtime also exposed a platform-injected `mcpToolList` entry that socket-monitor itself does not implement.
- `settings`: raw TCP `3005`, websocket `2208`, UDP `2611`, zone/plugin/session/threadpool/rate configuration and socket admin username. Password/access-token values were masked as `*******` in runtime output, but the plugin simply returns the settings map.
- `activeThreads`: detailed JVM thread names/ids/CPU time.

This makes the plugin operationally useful but also a high-quality reconnaissance surface. There is no narrower built-in “read statistics but not topology/settings” role.

## Correctness defects

- `networkTraffic` runtime output is `{}` because the artifact data class lacks getters.
- `trafficDetails` exposes typo key `wesocket`.
- `TrafficDetails.getCurrentOutputDataTransferRate()` adds socket output twice rather than socket+websocket output.
- Unknown command probes produced no response frame before timeout rather than a structured unknown-command error.
- Command lists can serialize as `null` when a module context lacks the `commands` property.

## Socket lane facts (previously execution-validated)

- The socket lane is stopped by default in the compose setup; enable/start it via the REST control plane (`POST /api/v1/enable?target=socket`, then `POST /api/v1/start?target=socket`).
- Listeners inside the container: raw TCP `3005`, websocket `2208`, UDP `2611`; ports are not host-published by the sandbox compose project.
- `/management/health-check` shares port `2208` and answers unauthenticated when management is enabled.
- Websocket frames are JSON `[commandId, dataArray]`; the relevant path is handshake command `11`, login `20`, plugin-info `40`, plugin-request `41`.
- WSS remains a production-hardening task; the sandbox has plaintext websocket settings and no host exposure.
- The socket XML ships default administrator-shaped settings; do not expose the lane before rotating/hardening socket credentials and network access.

## Persistence / backup / removal

The plugin ships no schema. On first socket startup it inserts shared core role-name row `socket_management` / `Socket Management` priority `127` if absent. Role assignments live in shared core admin-role tables. Uninstalling/disabling the plugin does not clean up the row or assignments; backup/restore must include core role tables even though socket-monitor itself has no tables.

## Integration warning — Sites socket proxying

Sites can execute socket commands through the shared internal `sites_socket_connector` admin with the `devops` role. Because `devops` is accepted by socket-monitor and the role gate is coarse, a Sites socket-proxy rule can expose the entire socket-monitor read surface through that shared identity. Scope proxy rules command-by-command; never leave command lists empty as wildcard grants.

## Operational guidance

1. Treat socket-monitor as a sensitive observability/reconnaissance API, not a harmless stats widget.
2. Keep raw TCP `3005`/websocket `2208` private or tightly proxied; use WSS and rotated credentials in production.
3. Assign `socket_management` only to operators trusted with full topology/settings/thread disclosure.
4. Protect socket/admin tokens as high-value credentials: token alone is the login credential, and runtime showed the same admin token can authenticate in zone `chat` even though monitor handlers are zone `admin`.
5. Do not rely on `networkTraffic`; independently validate traffic-rate decisions because of the output/math defects.
6. If removing the plugin, audit leftover `socket_management` role names and assignments.

[Back to the plugin index](README.md)
