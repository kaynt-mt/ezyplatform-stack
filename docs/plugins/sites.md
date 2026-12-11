# sites

Multi-node fleet control plane — shared-database node registration, heartbeat-derived lane status, cross-node HTTP proxying, and socket command proxying.

- **Marketplace version on core 1.6.3:** `0.0.4` (admin-plugin + web-plugin shell) · **Verified:** 2026-12-11 artifact + disposable-sandbox runtime.
- **Method:** parent-only deep evidence pass; independent lanes were blocked by `out_of_quota`. Full evidence: [sites deep-dive](../research/sites-deep-dive-2026-12-11.md), [artifact cross-check](../research/sites-parent-artifact-crosscheck-2026-12-11.md), [runtime cross-check](../research/sites-0.0.4-runtime-crosscheck-2026-12-11.md).

> **Operational verdict:** real and useful for trusted small fleets, but **not** a zero-trust or fully egress/loop-safe control plane. Treat proxying as credential-forwarding to whatever URL is registered, and socket permissions as high-privilege delegation through a shared devops service account.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Server/node registry | ✅ runtime | `GET/POST/PUT/DELETE /sites/api/v1/servers*`; one `sites_servers` table; duplicate node IDs rejected; current node deletion blocked |
| Shared-database self-registration | ✅ runtime+artifact | each admin node upserts its own `NODE` row at startup using `settings/server.properties` `server.id`; not a central discovery service |
| Heartbeat monitoring | ✅ runtime | optional per-node loop updates only the local row every 15 seconds; stop/start confirmed |
| Heartbeat-loss display | ✅ runtime corrected | non-current rows stored as `RUNNING` display `HEARTBEAT_LOST` after `now-lastHeartbeatAt>45s`; this is read-time derivation, not a persisted central transition |
| Per-lane status | ⚠️ partial | admin/web/socket columns exist; current web/socket use local TCP connect probes; remote lanes are only last self-reported heartbeat state |
| Cross-node HTTP proxying | ✅ runtime | protected admin JSON proxying works locally and was previously proven byte-identical across a true second shared-database node |
| Socket proxying | ✅ runtime local | socket-monitor `zoneList`, `settings`, `liveTime` returned real data after socket startup; remote positive socket proxying remains untested |
| Web user interface | ❌ absent | web plugin shell has services/repositories only, zero controllers/routes/templates/static assets |
| Stock broad site settings | ⚠️ dead/legacy-looking | `GET/PUT /settings` exposes game/shop/landing/blog settings, but neither stock admin UI nor stock web consumes them |

## Complete endpoint inventory — 15 admin API routes

All under `/sites/api/v1/`:

| Cluster | Method+Path | Feature boundary |
|---|---|---|
| Servers | `GET /servers` · `POST /servers/add` · `PUT/DELETE /servers/{id}` | `devops` |
| HTTP proxy | `GET/POST/PUT/DELETE /nodes/{nodeId}/servers/{serverType}/proxy` | `devops` |
| Socket proxy | `POST /nodes/{nodeId}/socket-proxy` | `@Authenticated` only + sites permission checkers/rules |
| Proxy security | `GET/PUT /socket-proxy/permissions` | `settings_management` |
| Heartbeat | `PUT /settings/server-heartbeat/start` `/stop` | `settings_management` |
| Settings | `GET/PUT /settings` | `settings_management` |

Admin views: module index (`sites` feature), `/sites/servers` (`server_monitoring`, though backing API is `devops`), `/sites/settings` (`settings_management`). No web routes.

## Entity model — 1 table (14 cols)

**`sites_servers`**: `id` PK · `node_id`+`server_type` unique · `node_name` · `host`/`public_host` · `server_type` default `NODE` · `url` · `version` · `admin_status`/`web_status`/`socket_status` · `last_heartbeat_at` · timestamps. No foreign keys.

Migration caution: 0.0.3's `alter_servers_node_statuses.sql` **deletes legacy `WEB`/`SOCKET` rows** and rewrites `ADMIN` rows to `NODE`; 0.0.4 adds `public_host`. No rollback/down script ships.

## Critical boundaries operators must understand

1. **Registered URLs are unvalidated egress destinations.** Runtime proved `url:"not-a-url"` is accepted and fails only when proxied. A controlled loopback listener registered as a node received the caller's bearer token, `marketAccessToken`, and `x-*` custom header. Never let untrusted operators register/edit node URLs.
2. **Loop protection is incomplete.** Literal traversal and protocol-relative paths are rejected, but remote ADMIN/NODE proxying does not set the anti-loop marker. A bounded two-hop nested proxy chain returned protected JSON in the sandbox. Unbounded cyclic proxying was intentionally not executed; treat it as a resource-exhaustion risk.
3. **Heartbeat is health evidence, not live truth.** Nodes self-report into the shared database. There is no central active poller. Clean shutdown status is best-effort; crash/kill leaves `RUNNING` until read-time heartbeat-loss aging.
4. **Socket proxy is powerful delegation.** Custom rules default-deny, but empty `commands` means all commands for that target. Built-in socket-monitor access allows every monitor command for `super_admin`, `devops` or `socket_management`.
5. **Socket execution is not end-to-end caller identity.** Sites creates/uses internal admin `sites_socket_connector` with the `devops` role and a persistent socket token. The target socket lane sees this shared service identity, not the original admin.
6. **Sensitive socket reconnaissance is exposed to authorized operators.** Runtime `zoneList` returned the full zone/app/plugin command inventory; `settings` returned detailed socket topology/limits/ports/thread pools with password/token values masked.
7. **Sparse writes are destructive.** `PUT /settings {}` resets customized broad settings to defaults; `PUT /socket-proxy/permissions {}` clears rules; omitting `publicHost` in a server update clears it. Send complete desired state.
8. **Raw TCP vs websocket:** sites socket connector/health uses raw TCP port 3005 in stock settings, not websocket 2208. Socket target state is cached in the admin process; prefer the core REST enable/start flow or restart admin after manual runtime-file edits.

## Integration surfaces + composable behaviors

- Sites is the control plane for a **shared-database multi-node** deployment, complementary to [data-backup](data-backup.md): Sites operates the fleet live; data-backup protects database/files.
- It can reach admin/web lanes across nodes, but response proxying is incomplete for generic web browsing (redirect `Location` and most standard headers are not forwarded). Prefer it for JSON API operations.
- Socket proxy can operate socket-monitor and potentially other socket apps/plugins. Treat it with the same caution as [graphql](graphql.md) MCP/script delegation and [socket-monitor](socket-monitor.md) itself: command-level authorization is the real boundary.
- `dependencies.xml` mentions `data-backup`, `logs-monitor` and `socket-monitor`, but these are compile/system development references, not enforced runtime dependencies. No persistent logs-monitor audit integration was found.

## Operational guidance

1. Install Sites on every admin node that shares the same database; ensure every node has a unique `server.id` before joining. Cloned images must regenerate node identity.
2. Lock node CRUD/proxy features to a very small DevOps group. Review `settings_management` separately because it can rewrite socket delegation rules.
3. externally validate registry URLs before saving: expected scheme/host/port, private network, no userinfo/fragments, exact node ownership.
4. Keep custom socket rules narrow: exact zone+target+explicit command list+small role set. Avoid empty `commands` wildcards.
5. Back up `sites_servers`, `sites_*` rows in `ezy_settings`, each node's `settings/server.properties`, and any `sites_socket_connector` admin/token state if socket proxy was used.
6. Snapshot before upgrade because old `WEB`/`SOCKET` rows are destructive-migrated away and no down migration exists.

## Evidence log — 2026-12-11

- Runtime confirmed auth, local HTTP proxying, 15-second heartbeat control, read-time heartbeat-loss display, malformed URL acceptance, credential forwarding to arbitrary registered URL, bounded nested proxy chaining, default-deny socket proxy, positive socket-monitor proxying, sparse destructive writes, immutable nodeId, duplicate/current-node protections.
- Cleanup completed: fixture server, permission/settings rows, loopback listener, socket runtime state, and auto-created connector admin/token were removed; admin/web remained healthy.
- Independent cross-check lanes were not created because of `out_of_quota`; use the linked evidence matrices for exact confidence separation.

[Back to the plugin index](README.md)
