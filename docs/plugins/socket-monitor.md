# socket-monitor

Socket-lane monitoring — an `admin`-zone socket plugin exposing module/settings/statistics request handlers over the realtime channel, with its own admin-role/permission model inside the socket lane.

- **Marketplace version on core 1.6.1:** `0.0.3` (socket-plugin lane only) · **Verified:** 2026-11-30 — install confirmed on sandbox (`socket-monitor is already installed` during the group install run); runtime activation unverifiable in dev compose (no socket service). Artifact scan carried forward.
- **Method:** artifact-first (the only method available — the socket lane does not run in the dev compose setup).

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

- Everything behavioral — socket lane never started in dev compose: handshake shape, message protocol, permission semantics, statistics content all unverified ❓.
- How the socket service itself is deployed in production (separate process? embedded?) — deployment topology question shared with all socket-lane plugins ❓.
- Relationship between socket-lane admin roles and HTTP admin roles — two parallel permission systems or linked? ❓ security-relevant.

## Evidence log — 2026-11-30

1. Install state confirmed on sandbox (already-installed during group install).
2. Artifact scan (carried forward from 1.5.9; identical 0.0.3 artifact confirmed by marketplace HEAD): 24 top-level classes, controllers/services as listed, zone `admin`.
3. Zero HTTP routes in runtime extraction — consistent with socket-only design.

[Back to the plugin index](README.md)
