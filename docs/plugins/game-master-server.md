# game-master-server

Distributed game-server fleet orchestration — the control plane for a network of game server instances: registration, heartbeats, player/bot counts, **target-bot-count-driven bot scaling**, broker connection management — with the platform nodes auto-registering themselves as game servers.

- **Marketplace version on core 1.6.1:** `0.0.8` · **Verified:** 2026-11-30 on sandbox core 1.6.1 (admin+web+socket lanes installed; admin lane declares dependency on `sites`).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from live `information_schema`; live endpoint probes with admin token.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Game server registry — platform nodes auto-register | ✅ | `GET /game-master-server/api/v1/game-servers` → 200 live data: sandbox node auto-registered with `nodeId` UUID, `nodeName` (container hostname), `host` (docker IP), `url` (`http://172.20.0.3:9090` — the admin lane!), `version 1.6.1`, `status ACTIVE`, `adminStatus RUNNING`, `lastHeartbeatAt` — **every EzyPlatform node reports itself as a potential game server host** |
| Game server CRUD + bot policy | ✅ | `POST /game-servers/add`, GET/PUT/DELETE `/{id}`, **`PUT /game-servers/{id}/bot-policy`** — per-server bot configuration. Live record carries `botEnabled`, `maxBotsPerRoom`, `botFillDelaySeconds`, `botDifficulty` fields |
| **Game server instances — the fleet** | ✅ | instances CRUD + `GET /{id}/metadata`; schema carries `instance_uuid` UNIQUE, `tcpPort/udpPort/websocketURL`, `max_players`, `instance_type` (default GAME), **`engine_type`** — heterogeneous game engines supported |
| **Heartbeat liveness tracking** | ✅ | `PUT /game-server-instances/{id}/heartbeat`; schema `last_heartbeat`; settings page field verified: **`instanceHeartbeatLostAfterSeconds=45`** — instances missing heartbeats past 45s are presumed lost |
| Live player/bot census | ✅ | `PUT .../{id}/player-count` + **`PUT .../{id}/target-bot-count`** — the bot-scaling control: master tells the instance how many bots it should run; instance reports `player_count`/`bot_count` back (schema columns) |
| Instance status lifecycle | ✅ | `PUT .../{id}/status`; schema `status` default OFFLINE — instances register offline then activate |
| **Broker connection management** | ✅ | `POST /settings/broker-connection-settings` + `GET /settings/broker-connection-suggestions` → probed live: `{"lanAddresses":["172.20.0.3"],"domainAddress":null,"tcpPort":3005}` — **the master suggests how game servers should reach the socket broker** (LAN autodiscovery + TCP 3005 default). Settings page fields: `brokerSocketAddress`, `brokerSocketPort`, `brokerLanAddresses`, `subscriberAdminUsername` |
| Socket instance introspection | ✅ | `GET/PUT /socket-instance` → probed: `{"instanceUuid":null,"websocketUrl":"ws://localhost:2208/ws"}` — the master's own connection identity toward the socket server; `instanceUuid` null in sandbox because socket lane isn't running |
| Web-lane token validation | ✅ | `GET /api/v1/game-master-server/validate-token` → probed 401 `{"token":"invalid"}` both anonymous and bad-token — **game servers authenticate against the platform through the web lane** (the `AuthenticationController` + `AuthenticationInterceptor` from artifact analysis) |
| Web-lane server/instance discovery | ✅ routes | `GET /api/v1/game-master-server/game-servers` + `/{id}/instances` + `/game-server-instances` — all probed 401: authenticated game servers query the fleet topology (e.g. for server browsers or inter-instance routing) |
| Admin UI | ✅ | pages `/game-servers`, `/game-servers/{id}` (detail page verified live: full node info rendered), `/instances`, `/settings`; templates include `target-bot-count-modal.html` + `bot/policy.html` — bot scaling is a first-class admin operation |
| Socket plugin — fleet coordination | 🫙 artifact-only | `zone.name=game-master-server` with **`zone.setting_file=game-master-server-zone-settings.xml` — the plugin ships its own zone** (max-users 10000, streaming enabled, no guest login, 15 sessions/user); `listen_events=USER_LOGIN,USER_ADDED,USER_REMOVED`; `SocketGameMasterBrokerController`, `SocketGameMasterServerUserLoginController`, `SocketGameMasterSubscriberAdded/RemovedController`, `SocketGameMasterInstanceHeartbeatConfig`, `SocketGameMasterBotService` — socket server not running in sandbox → runtime-unverified |
| Web event handler for instance info | 🫙 artifact-only | `WebEzyGameFetchInstanceInfoMapEventHandler` in artifact — **the web lane answers ezygame's instance-info lookups** (the ezygame↔master data coupling) |

### What game-master-server does NOT do

| Gap | Status |
|---|---|
| Actually provisioning/launching game server processes | ❌ — no spawn/deploy endpoints; instances self-register, master only tracks them. It is a registry+control plane, not a container orchestrator |
| Load-based automatic scaling decisions | ❓ — `target-bot-count` is set externally (admin UI or automation); no evidence of an autoscaler loop. OQ candidate |
| Game server binary distribution | ❌ — that's ezygame's bundles/releases; master assumes servers already run |
| Regional/sharded fleet grouping | ❌ — no region/zone grouping on servers or instances in the schema |

---

## Complete endpoint inventory

**29 admin-lane routes** (runtime-extracted, deduped; incl. 2 static-resource HEAD/GET pairs) + **4 web-lane routes**. Mount prefix: `/game-master-server/api/v1/` — admin lane; web lane at `/api/v1/game-master-server/`.

### Admin API — game server instances (11)

| Method+Path | Purpose |
|---|---|
| `POST /game-server-instances/add` · `POST /game-server-instances` | instance registration (two shapes — form and body) |
| `GET /game-server-instances` · `GET /game-server-instances/{id}` | fleet listing/detail (probed 200, empty fleet in sandbox) |
| `PUT /game-server-instances/{id}` · `DELETE /game-server-instances/{id}` | update/remove |
| `PUT /game-server-instances/{id}/heartbeat` | liveness ping (instance→master direction) |
| `GET /game-server-instances/{id}/metadata` | instance metadata (engine-specific KV) |
| `PUT /game-server-instances/{id}/player-count` | census report |
| `PUT /game-server-instances/{id}/status` | lifecycle transition |
| `PUT /game-server-instances/{id}/target-bot-count` | **bot scaling directive** |

### Admin API — game servers (6)

| Method+Path | Purpose |
|---|---|
| `POST /game-servers/add` | server registration |
| `GET /game-servers` · `GET /game-servers/{id}` | registry (probed 200 with live auto-registered node) |
| `PUT /game-servers/{id}` · `DELETE /game-servers/{id}` | update/remove |
| `PUT /game-servers/{id}/bot-policy` | per-server bot policy (enabled, max-per-room, fill-delay, difficulty) |

### Admin API — settings + socket instance (5)

| Method+Path | Purpose |
|---|---|
| `POST /settings` | general settings save |
| `POST /settings/broker-connection-settings` | broker address/port configuration |
| `GET /settings/broker-connection-suggestions` | probed live: LAN autodiscovery + tcpPort 3005 |
| `GET /socket-instance` · `PUT /socket-instance` | master's own socket-broker identity; probed `websocketUrl ws://localhost:2208/ws` |

### Admin UI pages + static (5+2)

`GET /game-master-server/` (index) · `/game-servers` · `/game-servers/{id}` (detail — verified rendering live node data) · `/instances` · `/settings` (verified fields) · `/js/main.js` (GET+HEAD)

### Web lane (4)

| Method+Path | Purpose |
|---|---|
| `GET /api/v1/game-master-server/validate-token` | game-server authentication check (probed 401 anonymous) |
| `GET /api/v1/game-master-server/game-servers` | fleet discovery for authenticated servers (401-probed) |
| `GET /api/v1/game-master-server/game-servers/{id}/instances` | per-server instance listing (401-probed) |
| `GET /api/v1/game-master-server/game-server-instances` | instance listing (401-probed) |

---

## Entity model — 2 tables, with relationships

Extracted live from sandbox `information_schema` (2026-11-30). Deliberately thin — the master is a control plane, not a data system:

- **`game_master_server_server_info`** (8 cols) — the game-server registry: `game_id` indexed (**logical FK → ezygame_games — the ezygame coupling**), `display_name`, `status`, plus embedded bot policy: `bot_enabled`, `max_bots_per_room`, `bot_fill_delay_seconds`, `bot_difficulty`. PK `id` non-auto-increment (assigned externally).
- **`game_master_server_instances`** (16 cols) — the fleet: `server_id` indexed (→ server_info), `instance_uuid` UNIQUE (the instance's self-identity, matches `socket-instance` API), network endpoints `tcpPort/udpPort/websocketURL` (note: camelCase columns — nonstandard for the platform), capacity `max_players`, census `player_count`/`bot_count` + **`target_bot_count`** (the scaling control), typing `instance_type` (default GAME) + `engine_type` (engine heterogeneity — Unity/Unreal/custom), `last_heartbeat` liveness, `status` default OFFLINE.

**Relationships:** `instances.server_id → server_info.id` (many instances per game server — horizontal scaling of one game); `server_info.game_id → ezygame.games.id` logical (which game this fleet runs); `ezygame.rooms.instance_id → instances.id` logical (rooms live on instances — the reverse-direction coupling from ezygame's side).

**Observed live data shape caveat:** the runtime `game-servers` API response carries fields NOT in `server_info` schema — `nodeId/nodeName/host/publicHost/url/version/adminStatus/lastHeartbeatAt`. **The admin "game servers" concept is a joined/projected view over platform node registration (the `sites` plugin dependency!) + server_info bot policy.** This is why the admin lane declares dependency on `sites` — platform nodes surface through the sites machinery.

---

## Integration surfaces

- **Admin APIs:** complete inventory above — automation-complete for fleet monitoring, bot scaling directives, broker config.
- **Web APIs:** the game-server-facing lane: validate-token + fleet discovery, all token-gated. Game servers authenticate once (presumably admin-issued credentials), then poll topology.
- **Settings keys (verified from UI):** `instanceHeartbeatLostAfterSeconds` (45), `brokerSocketAddress`, `brokerSocketPort`, `brokerLanAddresses`, `subscriberAdminUsername`.
- **Socket lane:** own zone `game-master-server` (ships zone settings XML: 10000 max users, streaming on, no guests) — master subscribes to broker events: `USER_LOGIN,USER_ADDED,USER_REMOVED` — it tracks player presence platform-wide to make scaling/placement decisions.
- **Broker as the nervous system:** game servers connect to the socket broker using the master's connection suggestions; master pushes bot directives (`SocketGameBotPolicyMessageHandler` etc. on ezygame's side consume them).

## Composable behaviors

- **Depends on** `sites` (admin lane, declared) — platform node registration/heartbeat machinery is reused for the server registry; the game-server list IS the platform node list enriched with bot policy.
- **Couples to ezygame softly:** `game_id` logical reference, `rooms.instance_id` back-reference, bot accounts provisioned by ezygame (`ezygame_bot` role users) get assigned by master into instances — **the pair forms the platform's game-hosting architecture: ezygame = player-facing game data + distribution, master = ops-facing fleet control**.
- **The distributed-game-server pattern:** game servers are external processes (any engine — `engine_type` column) that (1) authenticate via web lane, (2) register instances + heartbeat, (3) receive bot-scaling + room directives through the socket broker, (4) read/write game state through ezygame's SDK (same DB). EzyPlatform is the control plane + persistence plane; game logic runs in the external engines.
- **Comparison value:** this is a lightweight, embedded alternative to Agones/OpenMatch-shaped fleet management — registry+health+bot-scaling without Kubernetes dependency.

## Known gaps + open questions

- **No instance in sandbox fleet** (`game-server-instances` empty) — end-to-end instance registration flow unverified at runtime; whether registration is self-service (instance calls in) or admin-driven is only artifact-implied (both POST shapes exist). OQ candidate.
- **Autoscaler absence:** `target_bot_count` must be set by admin/automation — no evidence of rules (e.g. "fill rooms to X% with bots"). The bot-policy fields suggest fill-behavior configuration but the decision loop location is unverified — possibly in the socket lane's `SocketGameMasterBotService` (artifact). OQ candidate.
- **`socket-instance` API semantics:** `instanceUuid` null + mutable websocketUrl via PUT — whether this is the master's registration-as-instance toward the broker or a config override is unclear. OQ candidate.
- **Heartbeat direction:** `PUT .../heartbeat` is an admin-lane endpoint, yet heartbeats logically flow instance→master continuously — whether game instances authenticate as admin users (the `subscriberAdminUsername` setting hints yes: instances use a dedicated admin account) is artifact-implied, not runtime-verified.
- Socket lane entirely unverified (no socket server in sandbox): zone activation, broker subscription, login tracking all artifact-only.
- `sites` dependency means uninstalling sites would break the server registry — coupling risk undocumented in marketplace listing.

## Evidence log — 2026-11-30

1. Route extraction: 29 admin + 4 web routes from live route registrations (listed in full above).
2. Schema extraction: 2 tables / 24 columns from live sandbox `information_schema` (both tables exist, instances empty).
3. Live probes: `GET /game-servers` → 200 with auto-registered sandbox node (nodeId/host/url/adminStatus RUNNING, version 1.6.1); `GET /socket-instance` → `{"instanceUuid":null,"websocketUrl":"ws://localhost:2208/ws"}`; `GET /settings/broker-connection-suggestions` → `{"lanAddresses":["172.20.0.3"],"domainAddress":null,"tcpPort":3005}`; web lane all 401 anonymous including `validate-token` (`{"token":"invalid"}`).
4. Settings page fields verified: `instanceHeartbeatLostAfterSeconds=45`, broker socket address/port inputs, subscriber admin username.
5. Server detail page verified rendering: ID/Name/Status/Node Name/Node ID/Host/Public Host/URL/Version/Admin Status/Last Heartbeat — confirming the sites-node-joined view.
6. Zone settings artifact verified in container: `game-master-server-zone-settings.xml` (10000 max users, streaming enabled); `module.properties` listen_events `USER_LOGIN,USER_ADDED,USER_REMOVED`.
7. Socket server process absent in sandbox (ps shows only AdminStartup+WebStartup) — all socket-lane behavior marked artifact-only accordingly.

[Back to the plugin index](README.md)
