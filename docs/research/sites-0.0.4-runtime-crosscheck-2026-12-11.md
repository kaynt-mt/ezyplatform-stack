# Sites 0.0.4 runtime cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. No independent runtime lane exists because child-session creation failed with `out_of_quota`. All probes ran in the disposable sandbox with loopback fixtures only; no real external node/provider, credential, destructive host operation or unbounded loop was used. Machine-readable matrix: [sites-0.0.4-runtime-matrix-2026-12-11.json](sites-0.0.4-runtime-matrix-2026-12-11.json).

## Runtime-confirmed positive controls

1. Anonymous registry access returns `401 {"token":"invalid"}`.
2. Local HTTP proxying reaches protected admin JSON and propagates the caller bearer credential.
3. Heartbeat start updates `lastHeartbeatAt` immediately and again after about 15 seconds; heartbeat stop freezes it.
4. A non-current fixture row artificially aged beyond 45 seconds displays `HEARTBEAT_LOST` while the stored value remains `RUNNING`; aging is response-time derivation.
5. Duplicate node registration is rejected (`nodeId:duplicated`), and deleting the current server is rejected (`server:currentServer`).
6. Socket proxy is default-deny (`403 socketProxy:forbidden`). Validation rejects app+plugin together, timeout outside 1..120 seconds, and scalar `data`.
7. With the socket process actually running and the admin target state refreshed, socket-monitor positive proxying works locally:
   - `zoneList` returned a complete zone/app/plugin command inventory;
   - `settings` returned detailed socket topology/session/port/plugin configuration with password and access-token values masked;
   - `liveTime` returned uptime.
8. The prior true two-node 2026-12-07 evidence remains valid context: distinct shared-database self-registration and byte-identical cross-node protected HTTP proxying were already proven. That remote positive was not rerun in this round.

## Runtime-confirmed risk boundaries

1. **Arbitrary registered URL receives the caller token.** A fixture node URL pointing at a controlled loopback listener was accepted. Proxying to it delivered `Authorization: Bearer <redacted>`, `marketAccessToken` and an `x-*` custom header. Official “cannot go outside registered nodes” therefore means only “outside registered URL strings”; those strings are unvalidated and operator-controlled.
2. **Malformed URL fails only when used.** `url:"not-a-url"` was accepted with HTTP 200, then proxying produced 500 `java.net.MalformedURLException`.
3. **Bounded proxy chaining works.** A two-hop nested remote-ADMIN proxy path returned inner protected server JSON. This empirically confirms the artifact gap: the remote ADMIN/NODE branch does not set the anti-loop marker. An unbounded cyclic path was intentionally not executed because it could exhaust threads/connections; treat cyclic proxy amplification as a high-confidence artifact+bounded-runtime risk.
4. **Path validation is real but narrow.** Literal `/../x` and protocol-relative `//evil.example/x` returned 400; query strings inside `path` work. Encoded-traversal-shaped text returned 404 rather than traversal in this runtime.
5. **Sparse permission PUT clears rules.** `PUT {}` returned 204 and emptied the rules. Nonexistent role names are accepted but ineffective.
6. **Sparse settings PUT resets defaults.** After custom settings were saved, `PUT {}` returned 204 and restored default values. This is destructive replacement semantics even though the stock UI/web lane do not consume the broad object.
7. **Sparse server update clears `publicHost`.** Runtime showed `fixture-public.example` becoming `null` when omitted on the next update. A changed `nodeId` in update input was ignored.
8. **Socket target state is process-cached.** Manually writing `.runtime/socket/info.txt` did not make sites socket proxying pass after the target manager had already cached disabled state; proxying still returned `{"socket":"disabled"}` until admin restart. Operators should use the core REST enable/start flow or restart admin after manual runtime-file edits.

## Socket-proxy sensitivity and attribution

The positive `zoneList` response is sensitive reconnaissance for an operator surface: it enumerates zones, apps, plugins and commands, including chat/E2EE/chatBot/MCP-related command names and lucky-wheel `spin`. The `settings` response exposes detailed topology/limits/ports/thread pools and the default socket admin username, though password/access-token values were masked as `*******` by socket-monitor.

Artifact evidence proves every socket request executes through a shared internal `sites_socket_connector` admin with the `devops` role and persistent socket token. Sites logs the calling admin id locally, but the socket lane sees the connector identity, not the original admin. Permissions must therefore be treated as a high-privilege delegation boundary, not merely a monitoring convenience.

## Cleanup evidence

Fixture server rows were deleted; permission rules, broad settings rows and heartbeat flag rows were removed; the loopback listener and temporary files were removed; socket was stopped and `.runtime/socket/info.txt` removed; the auto-created `sites_socket_connector` admin, role assignment and socket token were deleted; local `socket_status` was restored to its pre-probe null state. Post-cleanup counts were zero for fixture servers, sites settings rows and connector admins. Admin returned the normal 302 login redirect and web returned 200.
