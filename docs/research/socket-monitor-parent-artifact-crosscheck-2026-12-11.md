# Socket-monitor parent artifact cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. No independent artifact lane exists because child-session creation failed with `out_of_quota`. Machine-readable matrix: [socket-monitor-parent-artifact-matrix-2026-12-11.json](socket-monitor-parent-artifact-matrix-2026-12-11.json).

## Exact artifact

`Socket Monitor 0.0.3` is a free DevOps socket-plugin-only package for Java 8/core 1.6.3. Zip sha256 `4f36871d327b552382021fcebbe4ade76589dcededb1d8a4b7e506c4f25488c9`, 27,560 bytes, 9 entries. It contains exactly one jar, `socket-monitor-0.0.3.jar` sha256 `69da9ee9ce1b9d7afdb9d668f3a5f8b030afa57222f1de8ab8f2283750a67b3a`, 31,962 bytes, 24 classes. `module.properties` binds it to zone `admin`, entry loader `com.ezyplatform.socket.monitor.plugin.EntryLoader`, and `listen_events=USER_LOGIN`.

Release archaeology:

- 0.0.1 zip sha256 `7bc12a29e113bc909d3e65508e2ae96b47d21a6952abd0bf63eabb8589cd8457`; jar `30addfdf75b2e3da280e062eb655b2482881ad04b5a9751ca6b39f971fb000d6`; 19 classes.
- 0.0.2 zip sha256 `2fd4de01dbd4ddfcc3f22db996670e1be1d42e9b50142beca7afe2b9453f0b61`; jar `ece36e32fd29457b72241ba13c58a119e0a281a760ad6836aaefcdd8a843bae3`; 19 classes.
- 0.0.1/0.0.2 already had the same 12 command names and feature labels, plus the admin-login override. They did **not** have the 0.0.3 permission service/repository/role bootstrap/interceptor chain.
- 0.0.3 adds exactly the authorization layer: `SocketMonitorPostConfig`, `SocketMonitorAdminRoleService`, `SocketMonitorAdminRoleRepository`, `SocketMonitorAdminPermissionService`, and `SocketMonitorAdminRequestInterceptor`.

## Command census

Exactly 12 artifact-implemented commands, all read-only monitoring/introspection:

- module/topology: `zoneList`, `serverCommands`;
- configuration: `settings`;
- runtime statistics: `liveTime`, `concurrentSessions`, `concurrentUsers`, `trafficDetails`, `cpuUsage`, `memoryUsage`, `networkTraffic`, `threadCount`, `activeThreads`.

Feature labels are `management` only for `concurrentSessions`/`concurrentUsers`; the other 10 are labelled `devops`. Runtime `zoneList` additionally displays `mcpToolList` under socket-monitor, but no such artifact controller exists; treat that as platform/MCP inventory injection, not socket-monitor implementation.

## Authentication and authorization chain

1. Core socket login accepts `adminAccessToken` as either `ACCESS_TOKEN` or `SOCKET_TOKEN`; username/password are not the credential in this custom login path.
2. The plugin’s `AdminLoginController` listens to `USER_LOGIN` at priority `2147483646`, before the core login controller at `2147483647`, and forces user-shaped logins in the admin zone through the admin-token branch.
3. After admin authentication it computes `socketMonitorAccessible` by checking whether the admin id has any of `super_admin`, `devops`, `socket_management` in core admin-role tables.
4. `SocketMonitorAdminRequestInterceptor` rejects every plugin request unless that user property is true.
5. Startup post-config inserts role name `socket_management` / `Socket Management` priority `127` if missing.

Important correction: `@EzyFeature("devops")` and `@EzyFeature("management")` annotations exist, but they are not the effective per-command boundary in the inspected socket implementation. The coarse role gate is decisive; runtime confirms `socket_management` can execute both devops-labelled and management-labelled commands even when no feature rows are assigned to that role.

## Sensitive-output and correctness boundaries

- `zoneList`/`serverCommands` enumerate command inventories for every zone/app/plugin in the socket server, not just the admin zone.
- `settings` returns the socket server settings map: ports, zones/plugins, session/rate/threadpool configuration and administrator username. Password/access-token values are masked by serialization/runtime settings behavior, but the artifact simply returns `settings.toMap()`; do not treat it as a deliberately minimized/redacted API.
- `activeThreads` exposes complete thread names/ids/CPU time.
- `NetworkPoint` has no getters for `inputBytes`/`outputBytes`; runtime confirms `networkTraffic` serializes as `{}`.
- `TrafficDetails` uses typo key `wesocket` and computes `getCurrentOutputDataTransferRate()` as `socket + socket` instead of `socket + websocket`.
- Unknown commands have no artifact-defined structured error mapping.

## Schema/migration/backup boundary

No plugin-owned tables and no migration scripts ship. The only persistent write is into shared core `ezy_admin_role_names` at socket startup. There is no plugin-removal cleanup hook: the role-name row and any admin role assignments remain unless manually reconciled. Backup/rollback must therefore include core role tables even though the artifact itself has no schema.

## Dependency boundary

`dependencies.xml` is build/system-path metadata for ezyfox monitor/server support and core socket/common jars. It does not declare runtime plugin dependencies on other marketplace plugins. Socket-monitor depends on the core socket lane and shared core admin/access-token/role tables.
