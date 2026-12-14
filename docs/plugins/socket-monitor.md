# socket-monitor

Socket-lane monitoring — an `admin`-zone socket plugin exposing module/settings/statistics request handlers over the realtime channel, with its own admin-role/permission model inside the socket lane.

- **Marketplace version on core 1.6.1:** `0.0.3` (socket-plugin lane only) · **Verified:** 2026-11-30 — install confirmed on sandbox (`socket-monitor is already installed` during the group install run); runtime activation unverifiable in dev compose (no socket service). Artifact scan carried forward.
- **Method:** artifact-first in the original pass. Round-2 correction: the socket lane can run inside the same container, but it is not auto-started by compose; it requires invoking `socket/start-service.sh` from `/app/ezyplatform` with explicitly expanded plugin/app lib classpaths (use `bash` explicitly in environments where `/bin/sh` is not Bash). Judge success by zone/plugin/app startup logs, not merely listener binding. See [../verification/ezyplatform-1.6.3-runtime-runbook.md](../verification/ezyplatform-1.6.3-runtime-runbook.md) §10.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Socket-lane presence | 🫙 artifact | `EntryLoader` in zone **`admin`** — the plugin attaches to the administrative socket zone, not the public chat zone |
| Monitoring request handlers | 🫙 artifact | `ModuleRequestController`, `SettingsRequestController`, `StatisticsRequestController` — remote inspection of socket modules, settings, statistics over the socket protocol itself |
| Socket-native admin auth | 🫙 artifact | `AdminLoginController` + `SocketMonitorAdminPermissionService` + `SocketMonitorAdminRoleRepository/Service` — **the socket lane carries its own admin-role model**, meaning socket operations authenticate independently of HTTP admin sessions |
| Request interception | 🫙 artifact | `SocketMonitorAdminRequestInterceptor` — permission enforcement on inbound socket requests |
| HTTP/UI surface | ❌ absent | zero HTTP annotations, zero templates, zero static assets — this is a pure socket-protocol plugin; operators interact through socket clients, not browsers |

## Entity model

No tables — no CREATE TABLE in package; role/permission data presumably lives in socket-lane storage or core tables ❓ unverified.

## Integration surfaces + composable behaviors

- The socket lane is the platform's realtime infrastructure (chat, games, presence). socket-monitor is its **operations window** — the tooling answering "is the realtime layer healthy, what modules are loaded, what do statistics say" without HTTP access to the socket process.
- Relevant operators: anything running ezychat realtime, ezygame/game-master-server, lucky-wheel socket-apps — the realtime-heavy deployments.
- The admin-zone choice means access is operator-only by design (contrast with the `chat` zone where ezychat/ezyai/ezyrag handlers live).

## Known gaps

- ~~Everything behavioral~~ — **partially resolved 2026-12-01.** The socket lane CAN run in the
  compose setup — the earlier note "the socket lane does not run in the dev compose setup" is
  **wrong**. It is enable-able at runtime via the REST control plane (see below), and a full
  handshake/login/app-access exchange was execution-verified live. What remains unverified: the
  socket-monitor plugin's own statistics/permission semantics in detail.
- How the socket service itself is deployed in production — see the execution-validated topology
  notes below.
- Relationship between socket-lane admin roles and HTTP admin roles — still unverified, but note
  the socket zone-settings XML ships a **default administrator credential `admin/admin` with
  access-token `admin`** (see security note below) — implying a separate socket-lane admin model.

## Execution-validated socket-lane facts (verified live 2026-12-01)

- **The socket lane exists but is stopped by default; enable it via REST:**
  `POST /api/v1/enable?target=socket` then `POST /api/v1/start?target=socket` (both → 204,
  idempotent). A `SocketStartup` JVM process then runs inside the container.
- **Listeners (inside the container):** TCP socket `3005` (MsgPack codec), websocket `2208`
  (Jackson codec, context `/ws` + `/management`), UDP `2611`. Websocket SSL port `2812` is NOT
  listening — although `ezy-settings.xml` sets `ssl-active=true`, `config.properties` overrides
  with `websocket.ssl.enable=false`, so WSS is effectively OFF unless you install a keystore and
  enable it.
- **Ports are NOT host-published** in the compose setup — the socket is only reachable inside the
  container/compose network. This is by design (troubleshooting.md). Production exposure is via
  reverse proxy — see [official/ezysupport/21](official/ezysupport/21-mo-ta-tinh-nang-cai-dat-socket-voi-ezysupport.md)
  which documents proxying `/ws/` → port 2208 with `Upgrade`/`Connection` header passthrough.
- **Wire protocol:** JSON text frames `[cmdId, dataArray]`. Command ids include HANDSHAKE=11,
  PING=12, PONG=13, LOGIN=20, LOGIN_ERROR=21, APP_ACCESS=30, PLUGIN_INFO=40. Client connects →
  sends HANDSHAKE → server returns session key+id → client sends LOGIN
  `[zoneName, username, password, {adminAccessToken|accessToken}]` → server returns
  `socketUserType`/`socketUserUuid`. Reverse-engineered from `ezyclient-1.0.5.js` — no corpus doc
  covers this.
- **Auth is token-only — the username/password fields are NOT validated when a valid token is
  present** (red-team verified 2026-12-01: a real `adminAccessToken` with a WRONG username, a WRONG
  password, or an EMPTY password all yield `LOGIN_OK` as the same socket user; correct password with
  empty token yields LOGIN_ERROR). The socket login credential is the token alone, and the returned
  `socketUserUuid` binds to the token owner's real identity. Consequence: socket security reduces
  entirely to token secrecy — combined with cleartext token-at-rest (security-hardening.md §1b),
  protect tokens accordingly. Invalid token → LOGIN_ERROR `[21,[4,"invalid token"]]` + session close.
  Guest login is disabled on the admin zone.
- **`/management/health-check` shares port 2208** and answers `200 OK` with no auth
  (`management-enable=true`). Small surface (other management paths 404) and unreachable from the
  host — but it is unauthenticated within the network, so protect it if you ever expose the lane.
- **`websocket_url` setting defaults to `ws://localhost:2208/ws`** — non-TLS localhost; must be
  set to the real public `wss://` origin for production browsers.

### ⚠ Security note — default socket admin credential

The `<administrators>` block of `socket/settings/ezy-settings.xml` ships a **default administrator
credential `admin` / `admin` with access-token `admin`** (note: it is in `ezy-settings.xml`, NOT
`admin-zone-settings.xml` as sometimes misstated). On any real deployment this must be changed
before the lane is exposed — otherwise anyone who can reach the socket can authenticate as a socket
admin. Treat this as a production-hardening item on par with the first-admin urgency for the HTTP
panel.

### WSS keystore path correction

For production WSS, the keystore goes under **`socket/settings/ssl/`** (e.g.
`socket/settings/ssl/ssl-keystore.txt` — the path is relative to the socket settings dir), NOT
`socket/ssl/`. Enable with `websocket.ssl.enable=true` in `socket/settings/config.properties` and
restart the socket lane. See official/ezysupport/21 for the full Let's Encrypt keystore procedure.

## Evidence log — 2026-11-30

1. Install state confirmed on sandbox (already-installed during group install).
2. Artifact scan (carried forward from 1.5.9; identical 0.0.3 artifact confirmed by marketplace HEAD): 24 top-level classes, controllers/services as listed, zone `admin`.
3. Zero HTTP routes in runtime extraction — consistent with socket-only design.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

The 0.0.3 artifact for core 1.6.3 is unchanged enough that prior corpus analysis carries forward. It remains a socket-only management surface inside the socket lane; artifact evidence adds no new runtime proof for statistics, permission persistence, or `listen_events=USER_LOGIN` wiring. The socket lane's token-only/default-credential exposure documented elsewhere remains the dominant risk. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#6-socket-monitor).


[Back to the plugin index](README.md)
