# Lane B — Socket Realtime Round-Trip Verification (2026-12-18)

**Status: DONE_WITH_CONCERNS**

Headline: **realtime round-trip VERIFIED end-to-end with the real browser SDK** (`ezyfox-es6-client` 1.2.1 in Chrome): handshake → token login → identity binding → app access → message publish → server-persisted push event → heartbeat. Socket auth is strict (wrong token → command 21 `invalid token`). The socket lane is NOT part of the standard compose runtime — it requires a manual startup procedure with real operational traps (documented below with exact fixes).

## 1. Socket server startup — VERIFIED with exact procedure and traps

Stock state: `/app/entrypoint.sh` starts only admin/web. Socket lane must be started manually inside the ezyplatform container. Verified working procedure:

```sh
cd /app/ezyplatform
CP="lib/*:socket/lib/*:socket/settings"
for d in socket/plugins/*/; do CP="$CP:${d}lib/*:${d}resources"; done
for d in socket/apps/*/;  do CP="$CP:${d}lib/*:${d}resources"; done
java -cp "$CP" org.youngmonkeys.ezyplatform.socket.SocketStartup socket/settings/socket.properties
```

**Trap 1 (newly documented, decisive): the stock `socket/settings/config.properties` carries NO datasource config** → HikariCP `jdbcUrl is required` → every repository bean fails → services incomplete → plugins boot partial, login "works" but WITHOUT app loading and WITHOUT responseData (identity binding silently degraded: no socketUserType/uuid, placeholder username echoed). Fix: copy the `datasource.*` lines from `settings/setup.properties` into `socket/settings/config.properties`. After the fix: zone log shows `start apps: [ezychat]`, full identity binding works.
**Trap 2:** running from the wrong cwd fails silently (relative classpath); `start apps: []` is the tell-tale.
**Trap 3:** the server-ready event throws `has no bean with type SettingService` when DB is unconfigured, yet the websocket listener still binds — a half-alive state that looks healthy from outside. Always verify `start apps: [ezychat]` (or your app) in `logs/socket-server.log`.
Ports: websocket `0.0.0.0:2208` (HTTP/Jetty upgrade endpoint `/ws`); TCP socket 3005 + UDP 2611 also active per config; wss ssl-port 2812 exists but ssl disabled by default.

## 2. Wire-protocol round trip — VERIFIED frame-by-frame (browser, real SDK)

```
out [11,["<client-key-uuid>","","JSEMACS6","1.2.1",false,""]]        HANDSHAKE (client type/version, encryption=false)
in  [11,[null,"<64hex-session-token>",<sessionId>,null,false]]       handshake accepted, session token issued
out [20,["chat","useAccessToken","useAccessToken",{accessToken:<128hex>}]]   LOGIN (username/password are placeholders)
in  [20,[2,"chat",<userId>,"USER#3",{socketUserUuid:"<64hex>",socketUserType:"USER"}]]  LOGIN SUCCESS
out [30,["ezychat"]]                                                 APP_ACCESS
in  [30,[2,"ezychat",[]]]                                            app joined
out [31,[2,["message",{channelId:3,message:"laneb socket roundtrip probe",repliedMessageId:0}]]]
in  [31,[2,["message",{senderUuid:"USER#0689...",senderId:3,senderDisplayName:"LaneB AppUser",
        message:"laneb socket roundtrip probe",type:"NORMAL",contentFormat:"TEXT",createdAt:1797604482500,...}]]]
out [12,[]] / in [13]                                                PING/PONG heartbeat cycling
```

Evidence facts established:
- **Identity is token-bound server-side**: regardless of placeholder username/password strings, the server resolves the real user and rewrites the session identity to `USER#<id>` with `socketUserType`/`socketUserUuid` in responseData (once plugins are properly loaded).
- **Publish round-trip**: server accepted the message command, persisted it, and pushed the full stored-message event back with server-attributed sender identity (id, uuid, displayName, timestamps). Message shape: contentFormat TEXT, type NORMAL, thread/reply/media/mention fields.
- Transport: JSON text frames over websocket (not msgpack — that's the TCP lane codec).
- **Auth negative (VERIFIED)**: wrong token → `in [21,[4,"invalid token"]]` (LOGIN_ERROR, no session established). Matches prior deep-dive findings.
- Handshake offers encryption flag but `false` in both directions in this deployment; SSL signing of handshakes is off by default (log: "socket handshakes are not signed").

## 3. SDK API surface — VERIFIED by artifact extraction

**ezyfox-es6-client 1.2.1** (npm, zero dependencies, plain ES modules, no dist bundle — bundler or import rewriting required for browsers):
- Commands (ids): ERROR 10, HANDSHAKE 11, PING 12, PONG 13, DISCONNECT 14, LOGIN 20, LOGIN_ERROR 21, LOGOUT 22, APP_ACCESS 30, APP_REQUEST 31, APP_EXIT 33, APP_ACCESS_ERROR 34, APP_REQUEST_ERROR 35, PLUGIN_INFO 40, PLUGIN_REQUEST 41
- Events: CONNECTION_SUCCESS/CONNECTION_FAILURE/DISCONNECTION/LOST_PING/TRY_CONNECT; statuses incl. RECONNECTING
- Disconnect reasons: IDLE 1, NOT_LOGGED_IN 2, ANOTHER_SESSION_LOGIN 3, ADMIN_BAN 4, ADMIN_KICK 5, MAX_REQUEST_PER_SECOND 6, MAX_REQUEST_SIZE 7, SERVER_ERROR 8, SERVER_NOT_RESPONDING 400, UNAUTHORIZED 401
- Handler model: handshake/login-success/login-error/app-access/app-exit/app-response/plugin-info/plugin-response/pong, per-app data handlers via `setup.setupApp(appName)`
- Reconnect semantics (INFERRED from code, config-verified): `config.reconnect.maxReconnectCount` + `reconnectPeriod`ms; ping schedule increments lost-ping count, `SERVER_NOT_RESPONDING` disconnect after maxLostPingCount; on disconnection the client retries up to maxReconnectCount emitting TRY_CONNECT per attempt. Live reconnect under server kill not exercised (time).
- Usage pattern (official doc verified against behavior): `clients.newClient(config)` with `zoneName`, connect(wsUrl), login in handshake handler, APP_ACCESS after LOGIN, then `app.send(cmd, payload)`.

**ezyfox-server-react-native-client 1.0.3** (npm): identical API surface (same command/handler/event model, commonjs build) BUT it is a **native bridge** — `NativeModules.EzyClientProxy` — the realtime transport runs in native code, meaning real TCP socket lane (not just websocket) and proper background/network semantics on mobile. Native implementation: `com.tvd12:ezyfox-server-android-client` 1.0.5 (Maven Central verified); iOS side not registry-verified this pass (UNVERIFIED).

**Java desktop**: `com.tvd12:ezyfox-server-java-client` 1.2.7 / netty 1.2.3 (Maven Central verified, artifact-level only).

## 4. Auth model on the socket lane — VERIFIED

- Socket access token is a distinct credential: enable `allowUserGetSocketAccessToken` (ezylogin regular settings, full-replacement form) → login response carries `socketAccessToken` + expiry + status (observed 128-char, ACTIVATED).
- Login command binds that token server-side to the user; no user-supplied identity is trusted. Token TTL tracks the platform token lifecycle (~7 days observed family).
- Rate limiting exists server-side: `session-max-request-per-second=120` with DISCONNECT_SESSION action, max-frame 32768 (config-verified, not load-tested).
- Guest login disabled in chat zone config (`allow-guest-login=false`).

## 5. RUNBOOK DRAFT addendum — realtime integration contract

1. Provision: socket lane is a separate process in the core container/host — add the startup procedure of §1 to your deployment; ensure datasource config in `socket/settings/config.properties`; expose/port-forward 2208 (ws) and/or 3005 (tcp native) as needed; verify `start apps: [<your app>]` in logs before declaring ready.
2. Browser client: serve/bundle `ezyfox-es6-client` (needs a bundler — bare ES module specifiers lack extensions); connect `wss://<host>/ws` in production; implement exactly: handshake→login(socket token)→APP_ACCESS→commands; treat CONNECTION_SUCCESS as transport-only, `online` only after APP_ACCESS.
3. Mobile (RN): use `ezyfox-server-react-native-client` — same handler model, native transport; verify iOS bridge availability before committing (UNVERIFIED).
4. Token custody: fetch socket token after HTTP auth; never embed static tokens; re-login on expiry; expect ANOTHER_SESSION_LOGIN kicks under multi-device unless session policy configured (max-session-per-user=30 default in zone config).
5. Message flows: server attributes identity — never trust client-supplied sender fields; membership/authorization enforced server-side (prior deep-dive: nonmember → channelNotFound, no persistence).
6. Reconnect: implement using SDK events; expect TRY_CONNECT attempts up to maxReconnectCount then offline; re-fetch token before reconnecting if near expiry.
7. Verify in staging: wrong-token rejection, cross-user broadcast scoping, idle timeout (user-max-idle-time 15 min in zone config), and behavior at 120 req/s ceiling.

## 6. UNVERIFIED / gaps

- Live reconnect/heartbeat-loss behavior under server kill; multi-connection broadcast fan-out to a second user (single-user echo verified only)
- TCP 3005/UDP 2611 lanes (only websocket 2208 exercised); TLS/wss lane
- iOS native client availability; Unity/C# clients
- Rate-limit/queue-drop behavior under load; idle-timeout disconnect
- ezychat app command surface beyond `message` (typing/chatBot etc. documented but not probed)
- Encryption-enabled handshakes (deployment had encryption false)

## 7. Cleanup / residue

Done: socket lane process killed, fixture user/channel/messages/tokens deleted (0 residue rows), `allowUserGetSocketAccessToken` reverted off, harness page closed. Residue inside disposable sandbox volume: datasource lines appended to `socket/settings/config.properties` (required for the lane to work — arguably a fix, not pollution), socket `.runtime`/logs, browser cookies. No production/repo/marketplace writes.
