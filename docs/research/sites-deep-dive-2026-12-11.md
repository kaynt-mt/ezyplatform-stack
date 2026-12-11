# Sites 0.0.4 deep dive — 2026-12-11

Verdict: **DONE_WITH_CONCERNS — real multi-node control plane, but not safe as an unconstrained fleet lateral-movement boundary**. Sites genuinely provides shared-database node self-registration, per-lane heartbeat state, cross-node HTTP proxying and local socket proxying. It is not a central health poller, not a validated egress-controlled proxy, not a complete loop-safe proxy, and not an end-to-end least-privilege socket delegation layer. The decisive hazards are arbitrary registered URL credential egress, chainable ADMIN/NODE proxying, wildcard/high-privilege socket command delegation through a shared devops service account, destructive replacement-style settings/update behavior, and an obsolete/destructive migration model.

Independent-lane status: **No independent lane evidence exists**. Both child lanes were blocked by `out_of_quota`; this report is parent artifact + parent runtime evidence, with the earlier true two-node runtime rehearsal carried forward where explicitly marked.

Primary evidence files:

- [sites-parent-artifact-crosscheck-2026-12-11.md](sites-parent-artifact-crosscheck-2026-12-11.md) + [JSON matrix](sites-parent-artifact-matrix-2026-12-11.json)
- [sites-0.0.4-runtime-crosscheck-2026-12-11.md](sites-0.0.4-runtime-crosscheck-2026-12-11.md) + [JSON matrix](sites-0.0.4-runtime-matrix-2026-12-11.json)
- Official maintainer marketplace text was read first. This report verifies/corrects it rather than re-narrating documented behavior as new findings.

## 1. Exact artifact identity and release delta

`Sites 0.0.4` is free, category DevOps, modules `admin-plugin,web-plugin`, Java 8. Zip sha256 `0d30e9de99ba7066803bbb8ece78d0313c8d3759d6d47f665ac7146229c739d0`, 299,752 bytes, 37 entries, 18 extracted files. It bundles `ezyfox-server-java-client-1.3.2` because the admin lane itself becomes a raw-TCP EzyFox socket client.

Release archaeology changes the operating interpretation:

- 0.0.1/0.0.2 were admin-only and already had the same 15 API route shape with one `status` column.
- 0.0.3 split admin/web/socket status and added the destructive node-status migration.
- 0.0.4 adds `public_host`, an empty web-plugin shell and client 1.3.2. It does not add routes.

The web module is not a user-facing lane. It has 7 service/repository/converter classes, zero controllers/templates/static assets, and does not consume `sites_settings`.

## 2. What official docs already settled — and where they overclaim

The official description correctly frames Sites as a shared-database microservice-node registry with 15-second self-heartbeats, a 45-second heartbeat-loss threshold, cross-node admin/web proxying and role-based socket proxy rules.

Runtime/artifact evidence corrects four important overclaims:

1. “Requests cannot go outside registered nodes” is misleading. They cannot use an unregistered `nodeId`, but a registered node's `url` is unvalidated and can be malformed or point at an arbitrary listener. Runtime proved the caller bearer token reaches such a URL.
2. “Requests cannot loop between servers” is false for remote ADMIN/NODE chaining. Runtime proved a bounded two-hop nested proxy chain. Only remote WEB forwarding sets the anti-loop marker.
3. “Heartbeat-loss after 45 seconds” is display-time derivation for non-current rows, not a central persisted transition. Current server admin status is always displayed RUNNING.
4. “Add web/socket nodes” is obsolete. In 0.0.4 only `NODE` can be registered; migration deletes legacy `WEB`/`SOCKET` rows and rewrites `ADMIN` rows to `NODE`.

## 3. Route/topology/auth boundary

Exactly 15 admin API routes exist: server CRUD (4), HTTP proxy verbs (4), socket proxy (1), socket permissions (2), settings/heartbeat (4). Admin views are the module index, `/sites/servers` and `/sites/settings`. Web routes: none.

Feature boundaries are uneven:

- server CRUD + HTTP proxy: `devops`;
- settings + socket permission rules: `settings_management`;
- server list view: `server_monitoring`, but its backing API requires `devops`;
- socket proxy endpoint: only `@Authenticated`, with permission checkers/rules as the real authorization boundary.

This means socket proxying is intentionally delegable, but the delegation boundary is only as strong as the custom rules and built-in socket-monitor bypass. A `settings_management` operator can write rules, including wildcard command rules, without needing the `devops` feature.

## 4. Registry and heartbeat truth model

Sites is a **shared-database self-registration** system. Every admin node upserts its own row at startup using `server.id`, host/name/ip, admin port and platform version. If heartbeat is enabled, each node updates only its own row every 15 seconds. There is no central active health poller. `HEARTBEAT_LOST` is **read-time derived** for non-current rows rather than centrally persisted.

Runtime confirmed exact behavior:

- heartbeat start advanced `lastHeartbeatAt` immediately and again after about 15 seconds;
- heartbeat stop froze it;
- a SQL-aged non-current `RUNNING` row displayed `HEARTBEAT_LOST`;
- the database value remained `RUNNING`, proving read-time derivation.

Response semantics are subtle:

- non-current admin/web/socket statuses age to `HEARTBEAT_LOST` only if the stored lane status is `RUNNING` and the shared `lastHeartbeatAt` is older than 45 seconds;
- current server admin is always rendered `RUNNING` regardless of heartbeat state;
- current server web/socket are live local TCP connect probes, not just database state;
- remote lanes are last self-reported state, never independently probed;
- clean shutdown marking is a best-effort JVM shutdown hook and can be lost on kill/crash/power failure.

Operational consequence: treat the list as a heartbeat registry, not live health truth. If two cloned nodes share `server.id`, they overwrite/update the same logical row; cloned images must regenerate `settings/server.properties` identity before joining the shared database.

## 5. Registry validation and destructive update semantics

Runtime and artifact agree that registry validation is mostly requiredness/length only:

- malformed `url:"not-a-url"` was accepted and only failed later with `MalformedURLException`;
- host/publicHost are not IP/DNS validated;
- duplicate nodeId is rejected;
- current-node deletion is blocked;
- update-time `nodeId` is immutable in practice;
- omitted `publicHost` is cleared, runtime-confirmed (`fixture-public.example` → `null`).

The CRUD API is therefore replacement-oriented for mutable fields. API callers must send complete desired state, not assume PATCH semantics. No persistent audit trail was found in sites itself.

## 6. HTTP proxy security boundary

Positive functionality is real. Prior true two-node evidence proved protected cross-node admin proxying byte-identical to direct access, and current runtime re-proved local protected proxying. Query strings inside `path` survive. Literal traversal and protocol-relative paths are rejected.

The security boundary is nevertheless weaker than official text:

1. **Credential egress:** runtime proved `Authorization: Bearer <redacted>` reaches a controlled arbitrary loopback listener registered as a node URL. `marketAccessToken` and most `x-*` custom headers are also forwarded.
2. **No egress allowlist beyond registry values:** the registered base URL is not constrained to private hosts, node host/publicHost, localhost, HTTPS or a matching node identity.
3. **Proxy chaining:** runtime proved a bounded nested remote-ADMIN proxy chain. Artifact shows remote WEB forwarding sets `X-Sites-Proxy-Forwarded`, but remote ADMIN/NODE does not. A cyclic nested path could create blocking recursive proxy traffic/resource exhaustion; the unbounded loop was intentionally not executed.
4. **Response incompleteness:** redirects are not followed but `Location` is not forwarded; most standard response headers do not survive. This makes the proxy suitable mainly for JSON API operations, not transparent generic web browsing.
5. **Path-variable semantics:** `serverType` accepts only ADMIN/NODE at the API edge, but node lookup always uses the NODE row. `target=WEB` is the actual web-lane selector.

Compensating controls: only trusted DevOps operators should register/edit nodes; validate URLs outside the plugin; pin registry entries to expected private admin URLs; monitor changes; do not expose Sites APIs through untrusted MCP/automation; avoid nested proxy paths; prefer direct node access for high-risk operations.

## 7. Socket proxy — positive but high privilege

Positive local socket proxying is now runtime-confirmed. After starting the socket lane and refreshing admin target state, socket-monitor commands returned real data:

- `zoneList` enumerated every zone/app/plugin command inventory;
- `settings` returned detailed socket topology/limits/ports/thread pools and masked admin credentials;
- `liveTime` returned uptime.

This is powerful operations functionality, but it is also sensitive reconnaissance and high-privilege delegation:

- the HTTP endpoint has no feature gate beyond authentication plus sites permission logic;
- custom rules default-deny, but empty `commands` means all commands for the target;
- roles/targets are not validated for existence;
- built-in socket-monitor access ignores command granularity for `super_admin`, `devops` and `socket_management`;
- execution uses shared internal `sites_socket_connector` admin with the `devops` role and persistent socket token;
- the socket lane sees that service account, not the original caller;
- per-target locking serializes one outstanding request and response matching is target+command, not end-to-end caller correlation;
- connector uses raw TCP 3005, not websocket 2208.

Rule design therefore matters more than the UI suggests. Never grant empty command wildcards to broad roles. Prefer explicit command allowlists, dedicated tightly-scoped roles, and separate approval for `settings_management` because that feature can rewrite the delegation boundary itself.

## 8. Socket target/startup operational trap

Sites checks the core target manager before connecting. In this runtime, manually writing `.runtime/socket/info.txt` after the admin had already cached target state did not make proxying pass; it still returned `{"socket":"disabled"}` until admin restart. Use the core REST enable/start flow or restart admin after manual runtime-file edits.

The health checker also checks raw TCP socket port 3005. Websocket 2208 can be up while raw TCP is down or vice versa; `socketStatus` is not a generic “realtime users can connect” guarantee.

## 9. Dead settings object and UI mismatch

`GET/PUT /sites/api/v1/settings` exposes a large game/shop/landing/blog/appearance object with real validation. However:

- stock `/sites/settings` UI only exposes heartbeat and socket proxy permissions;
- stock web plugin never reads `sites_settings`;
- no template or controller consumes these values in 0.0.4.

Treat the object as legacy/dead stock configuration unless a custom integrator deliberately reads the setting row. Runtime nevertheless proves sparse `PUT {}` returns 204 and resets customized values to defaults because Jackson reconstructs default objects and the controller saves full replacement. This is dangerous if an integrator does use the row.

## 10. Migration, backup and rollback

Final schema is one table, `sites_servers`, 14 columns, no foreign keys. Migration history in the live sandbox was 399 `scripts.sql`, 400 `alter_servers_node_statuses.sql`, 401 `alter_servers_public_host.sql`.

Upgrade hazards:

- `alter_servers_node_statuses.sql` deletes all old `WEB`/`SOCKET` rows and rewrites `ADMIN` rows to `NODE`;
- no down/rollback scripts ship;
- `sites_settings`, socket proxy permission rules and heartbeat flag live in core `ezy_settings`, not `sites_servers`;
- connector identity lives in core admin/token tables when socket proxy has been used;
- `settings/server.properties` node identity lives on each node's filesystem and must be backed up or deliberately regenerated.

Before upgrade or restore, snapshot both the shared database and each node's identity/runtime settings. After restore, check duplicate `server.id` values, stale node rows, connector admin/token rows, heartbeat settings and socket permission rules. Do not assume deleting the plugin removes the service account or tokens.

## 11. Positive controls worth keeping

- Strong baseline authentication on admin APIs.
- Default-deny socket proxy rules.
- Duplicate-node and current-node deletion controls.
- Exact timeout/target/data validation for socket proxy.
- Literal traversal/protocol-relative path rejection.
- UI escaping in server list and permission error rendering; only `http(s)` registry URLs become clickable links.
- Local web/socket live port probes for current-node display.
- Socket-monitor itself masks password/accessToken values in the settings response.
- True shared-database multi-node registration and protected cross-node HTTP proxying were previously runtime-proven.

## 12. Corrections to the old thin profile

1. “No central aging” was imprecise. There is no central poller/persisted transition, but non-current `RUNNING` rows do display `HEARTBEAT_LOST` after 45 seconds.
2. Positive socket proxying is no longer unverified locally: socket-monitor `zoneList/settings/liveTime` succeeded. Remote positive socket proxying remains untested this round.
3. The socket connector/health port is raw TCP 3005, not websocket 2208.
4. `socket-monitor/logs-monitor/data-backup` in `dependencies.xml` are development/system references, not enforced runtime dependencies; no persistent logs-monitor audit integration exists.
5. The web module is new in 0.0.4 but remains an empty shell with zero web routes.
6. The broad settings object is dead stock configuration and sparse-resettable; it is not the visible sites settings UI.
7. The official no-loop claim is false for ADMIN/NODE chaining.

## 13. What remains open

Registered in [../open-questions.md](../open-questions.md) as 359–362: exact cyclic-proxy resource-exhaustion/remediation contract, remote positive socket proxy matrix, non-monitor socket command authorization/side-effect matrix, and upgrade/rollback reconciliation rehearsal.

## 14. Bottom line

Sites is useful for trusted operators managing a small shared-database fleet from one admin surface. It is not yet a hardened zero-trust control plane. Use it only behind strong admin authentication, tightly controlled `devops`/`settings_management` grants, externally validated node URLs, explicit narrow socket command rules, network segmentation, and rehearsed migration/rollback. Treat every proxy call as forwarding the caller's credential to whatever URL is registered, and treat socket proxy rules as delegation into a shared devops service identity.
