# sites

Multi-node/multi-server fleet management — a registry of EzyPlatform server nodes with heartbeat monitoring, lane-level health status, and **HTTP + socket proxying** across nodes.

- **Marketplace version on core 1.6.1:** verified 2026-11-30 on sandbox (installed + activated).
- **Method:** dev-first; complete endpoint extraction + schema analysis.

> **Web-module clarification:** `sites-web-plugin-0.0.4` exists but contains zero controllers; it is an empty web shell. Consequently “no web functionality” is functionally correct, but operators may still see a web module installed.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Server/node registry | ✅ routes+schema | `GET /servers` + `POST /servers/add` + `PUT/DELETE /servers/{id}`; table `sites_servers` with `node_id`, `node_name`, `host`/`public_host`, `server_type` (default `NODE`), `url`, `version` |
| **Per-lane health tracking** | ✅ schema | separate `admin_status`/`web_status`/`socket_status` columns + `last_heartbeat_at` — the registry tracks each lane of each node independently (a node can be admin-up but socket-down) |
| **Heartbeat monitoring loop** | ✅ routes | `PUT /settings/server-heartbeat/start` + `.../stop` — a controllable background heartbeat scheduler |
| **Cross-node HTTP proxying** | ✅ routes | `GET/POST/PUT/DELETE /nodes/{nodeId}/servers/{serverType}/proxy` — **the admin can proxy arbitrary HTTP calls to another node** — cross-node operations from one admin surface |
| **Socket proxying** | ✅ routes | `POST /nodes/{nodeId}/socket-proxy` + `GET/PUT /socket-proxy/permissions` — socket traffic can route across nodes, with a permission model controlling what's allowed |
| Settings | ✅ routes | `GET/PUT /settings` |

## Complete endpoint inventory — 15 admin API routes

All under `/sites/api/v1/`:

| Cluster | Method+Path | Purpose |
|---|---|---|
| Servers | `GET /servers` · `POST /servers/add` · `PUT/DELETE /servers/{id}` | fleet registry CRUD |
| HTTP proxy | `GET/POST/PUT/DELETE /nodes/{nodeId}/servers/{serverType}/proxy` | forward any HTTP verb to a node+lane |
| Socket proxy | `POST /nodes/{nodeId}/socket-proxy` | forward socket messages |
| Proxy security | `GET/PUT /socket-proxy/permissions` | what socket-proxying may do — **security boundary config** |
| Heartbeat | `PUT /settings/server-heartbeat/start` `/stop` | monitoring loop control |
| Settings | `GET/PUT /settings` | plugin configuration |

Admin-only; no web lane.

## Entity model — 1 table (14 cols)

**`sites_servers`**: `id` PK · `node_id` (indexed) + `node_name` (indexed) — node identity · `host`/`public_host` — internal vs external addressing · `server_type` (indexed, default `NODE`) — node role taxonomy · `url` · `version` — running core version per node · **`admin_status`/`web_status`/`socket_status`** — per-lane health · `last_heartbeat_at` · timestamps.

Relationships: standalone registry — no FK-style links to other plugins; nodes are external platform instances.

## Integration surfaces + composable behaviors

- The proxy endpoints make this the **control plane for multi-instance deployments**: central admin can reach any node's admin/web/socket lanes through one authenticated surface.
- **Security-critical:** cross-node proxying with configurable permissions — the permission settings are the boundary preventing lateral movement if one node is compromised. Treat `/socket-proxy/permissions` as sensitive as [ezysupport](ezysupport.md)'s nginx control.
- Composes with [data-backup](data-backup.md)'s client-fleet backup model: sites manages the fleet live, data-backup protects it.

## Known gaps

- Server-type taxonomy beyond `NODE` — unextracted ❓.
- Heartbeat mechanism detail (does the central node ping, or do nodes self-report?) — `last_heartbeat_at` exists but direction unverified ❓.
- Proxy auth propagation — how credentials flow when proxying (does the target node trust the proxying node? token forwarding?) — security-critical, unverified ❓ OQ-40.
- Socket-proxy permission granularity — unextracted ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 15 admin API routes, 0 web-lane.
2. Schema extraction: `sites_servers` 14 columns (full column list above) from sandbox information_schema.
3. Zero fatal startup errors.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

`sites 0.0.4` still serves core 1.6.3 and confirms the fleet-control architecture, including a bundled ezyfox Java socket client for cross-node socket proxying. Upgrade risk is now concrete: `alter_servers_node_statuses.sql` renames status/index columns and **silently deletes all `WEB`/`SOCKET` rows from `sites_servers`**; no rollback/down-migration ships. Snapshot before upgrade and expect to re-register affected node lanes. Socket-proxy permission depth, credential forwarding, and real multi-node positive proxying remain unverified. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#2-sites).


[Back to the plugin index](README.md)

## Local-node proxy/heartbeat verification — 2026-12-07

The plugin is now verified beyond registry CRUD on the operations-hub sandbox:

- Local-node HTTP proxying works: proxying `/api/v1/settings/data-appenders` through `/sites/api/v1/nodes/{nodeId}/servers/NODE/proxy` returned exact protected admin JSON. Explicit `target=ADMIN` produced identical bytes. Since the target endpoint requires authentication, this also proves Authorization propagation in the local-node path.
- Cross-lane web proxying works: `target=WEB&path=/api/v1/sitemaps` returned the exact XML sitemap document from the web lane.
- Validation rejects traversal-shaped paths with `400 {"path":"invalid"}` and invalid server types with `400 {"serverType":"invalid"}`.
- Heartbeat control is live: stop/start returned `204`; after start, `lastHeartbeatAt` advanced and lane status correctly showed admin/web `RUNNING` with socket `STOPPED` at that moment.

This was initially **local-node mechanics only**. A later true multi-node rehearsal below closes the remote HTTP-proxy part but exposes important heartbeat/socket limits.

## True shared-database multi-node rehearsal — 2026-12-07

A second sandbox node was created by cloning the platform volume, assigning a distinct `settings/server.properties` `server.id`, and connecting it to the **same MySQL database**. This matches the bytecode architecture: `AdminSiteServerHeartbeatAppender` writes only the local node's status into the shared `sites_servers` table, while `AdminSiteServerNodeManager` reads `server.id` and derives host/name/url locally. Sites is therefore a shared-database cluster control plane, not a central active health poller for independent databases.

Verified live:

- The second node self-registered as a distinct row (`node2-multinode-test`, unique UUID, Docker-network host `172.18.0.4`) alongside the original node; both rows' `lastHeartbeatAt` advanced independently.
- Cross-node HTTP proxying works across the network boundary: node 1 proxied node 2's protected `/api/v1/settings/data-appenders` response and returned byte-identical JSON to a direct node 2 call (same size and SHA-256). Because that endpoint requires authentication, this also proves cross-node Authorization forwarding. `target=WEB` proxying returned the node 2 sitemap XML.
- Socket proxy is default-deny: with empty rules, a valid request returned `403 {"socketProxy":"forbidden"}`. Timeout validation uses seconds (`1..120`), not milliseconds.
- After adding an explicit `super_admin` rule for `zone=chat/app=ezychat/command=ping`, the request reached the remote admin and the remote log recorded the proxy attempt, but the socket request still returned `500 {"socket":"unavailable"}`. Positive socket proxying therefore remains unverified; do not claim it works merely because the route and permission model exist.

Important negative/failover boundary:

- After stopping node 2, the registry still showed its admin/web lanes as `RUNNING`; only `lastHeartbeatAt` stopped advancing. A subsequent proxy call returned `500 java.net.SocketTimeoutException`. This proves the central node does **not** actively poll or age out stale nodes; registry status is last self-reported state, not live health.
- Node 2's `socketStatus` remained `STOPPED` even while its TCP socket port accepted connections, so lane status is not yet trustworthy evidence of actual socket availability.

Net: true multi-node shared-database registration and HTTP proxying are real. Socket proxying and failover/health semantics remain operational concerns requiring further root-cause or upstream hardening.
