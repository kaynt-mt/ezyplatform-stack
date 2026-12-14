# lucky-wheel

Prize-wheel gamification demo — **the ecosystem's reference implementation of all five module types in one package** (admin-plugin, web-plugin, theme, socket-plugin, socket-app). The 2026-12-10 deep dive confirms that it is a developer reference, **not a production-ready promotion engine**: no persistence, no prize fulfillment, no spin audit, no account/wallet integration, no per-user spin budget and no meaningful admin configuration.

- **Marketplace version:** `0.0.1` — first-and-only release.
- **Artifact:** sha256 `de60d9716ce324ef933fa288e529357958f1f8cf270ecb984782705c11817c20`.
- **Deep dive:** [../research/lucky-wheel-deep-dive-2026-12-10.md](../research/lucky-wheel-deep-dive-2026-12-10.md), parent artifact/runtime matrices beside it.
- **Verification:** core 1.6.3 disposable sandbox, all five lanes installed; manual socket-lane start. Parent-only because independent lanes hit `out_of_quota`.

> **Do not use as-is for real prizes.** The stock counter is global, in-memory, reset on restart, and **decremented twice per non-empty win**. The demo also cannot work unchanged outside localhost because the browser client hardcodes `ws://127.0.0.1:2208/ws` and the shared username `Guest`.

---

## Feature inventory

Status: ✅ runtime-verified · 🫙 artifact-only · ❌ absent · ❓ unresolved

| Feature | Status | Evidence |
|---|---|---|
| Five-lane packaging | ✅ | admin/web/theme/socket-plugin/socket-app all installed and activated; socket boot dynamically added zone+plugin+app |
| Admin settings page | ✅ | `GET /lucky-wheel/settings` anonymous → `302 /login`; authenticated → `200` with only `<h3>Reward Table</h3>` and zero controls |
| Admin index/dashboard | ✅ corrected | `/lucky-wheel` and `/lucky-wheel/dashboard` return anonymous/admin `200` generated shells with titles only; they are not implemented dashboard features |
| Web probe endpoint | ✅ | `GET /api/v1/lucky-wheel` → `{"name":"lucky-wheel"}` |
| Theme root takeover | ✅ | active theme: `GET /` → `302 /index.html`; assets served at absolute `/js/` and `/images/` paths |
| Socket zone/app | ✅ | boot logs `zone: lucky-wheel added plugin`, `added app`, `start apps: [lucky-wheel]`; full websocket spin flow works |
| Prize-wheel game logic | ✅ corrected | ratio-weighted in-memory selection, EMPTY fallback, shared stock; **double decrement confirmed** |
| Admin prize/probability editor | ❌ | static `wheel.json` only |
| Persistence/audit/fulfillment | ❌ | zero tables, zero repositories, zero spin history/winner/wallet integration |
| Production deployment configuration | ❌ | hardcoded localhost plaintext websocket endpoint and shared guest identity |

## Exact endpoint inventory

### HTTP

| Lane | Method+Path | Behavior |
|---|---|---|
| admin | `GET /lucky-wheel/settings` | authenticated empty settings page |
| web | `GET /api/v1/lucky-wheel` | echo/probe JSON |
| theme | `GET /` | redirect `/index.html` when active |

`/lucky-wheel` and `/lucky-wheel/dashboard` are generated extension shells, not controller-backed feature pages. There are no state-changing HTTP endpoints.

### Socket

- zone `lucky-wheel`, guest login enabled, `Guest#` generated-name prefix, max 10,000 users, 15 sessions/user;
- socket-plugin registers only a USER_LOGIN logger and disallows direct plugin requests;
- socket-app exposes command `spin` and returns `{result: fragmentIndex}`.

The app id is dynamic. Use the id returned by `APP_ACCESS`; in the 1.6.3 sandbox it was `3`, not the older clean-runtime `2`.

## Corrected socket security semantics

Runtime login matrix:

```text
Guest / correct password -> anonymous success
Guest / wrong password   -> anonymous success
Attacker1 / x            -> anonymous success as Attacker1
ab / x                   -> anonymous success as generated Guest#1
bad!name / x             -> anonymous success as generated Guest#2
blank / x                -> anonymous success as generated Guest#3
unknown zone             -> zone not found
```

Fifteen concurrent sessions for one username succeed; sessions 16–20 fail with `has gotten maximum sessions`. The shipped browser client hardcodes exact username `Guest`, so unmodified visitors all share that identity and can hit the cap globally. This is an availability defect for legitimate use, not a useful anti-abuse control: attackers can choose many distinct valid usernames up to zone capacity.

`spin` accepts `{}`, null, string, array and a 20,000-byte object payload. Payload shape is ignored; every accepted request still spins and can consume stock. Unknown commands/apps produced no response in the probe window.

A 120-request burst triggers inherited platform rate limiting (`max request per second`, then disconnect). Slower spins continue. There is no spin-specific budget, captcha, device limit or account linkage.

## Corrected stock semantics

Default `wheel.json` has 8 slices. KEY and STAR 50/500 have quantity 1000; STAR 200/100/150 have quantity 0; EMPTY slices have quantity 0 and total ratio 40.

Direct bytecode plus controlled runtime prove:

1. `WheelService.spin()` decrements a positive non-empty quantity once inside a lock;
2. `RequestController.spin()` calls `decreaseQuantity(result)` again;
3. therefore each non-empty win consumes two units;
4. stock is one global mutable object shared by every anonymous user;
5. restart reloads the file and resets stock;
6. nothing is written back or audited.

Controlled proof: quantity `2`, forced ratio `100` on index 0 produced one `result:0` then EMPTY results. Two independent users then reproduced the same behavior: user A received index 0, user B immediately received EMPTY. If stock were consumed once, quantity 2 should have produced two index-0 wins.

## Browser client boundary

`socket.js` hardcodes:

```js
return [ZONE_NAME, "Guest", "123456", []];
client.connect("ws://127.0.0.1:2208/ws");
```

Consequences:

- no use of the platform `ezyweb.websocketUrl` setting;
- plaintext `ws://`, no `wss://` behavior;
- impossible unchanged deployment on a real domain because `127.0.0.1` is the visitor's machine;
- HTTPS mixed-content failure;
- default Docker compose does not publish host port 2208.

`game.js` sends a server spin on every click without checking `canSpin`; that flag only gates animation. Overlapping responses overwrite one global `prize` variable, so fast clicks consume extra stock and can corrupt the displayed result mapping.

## Startup/operational trap

The compose service does not manage the socket lane. Manual startup must include plugin/app jars **and the exact resource directory**:

```text
socket/plugins/lucky-wheel/lib/*
socket/apps/lucky-wheel/lib/*
socket/plugins/lucky-wheel/resources
```

`resources/*` is not enough because Java classpath wildcards do not expose non-jar files as classpath resources. Without the exact resource directory, boot still says the app started, but `WheelService` and `RequestController` are skipped because `wheel.json` is null.

Using the demo publicly also means exposing/reproxying the realtime lane. In the sandbox the same websocket port answers `/management/health-check` unauthenticated; review the core socket management plane before exposure.

## Packaging/supply-chain findings

- duplicated `javassist-3.20.0-GA.jar` in admin/web/theme lanes;
- Phaser 2.4.2 (2015) and ezyclient 1.0.3 in the browser client; no exact CVE matrix established;
- module jars do not include third-party license/notice files;
- admin jar contains 439 entries but only one Lucky Wheel class, including core AdminLTE/static scaffolding and a copy of core `scripts/ezyplatform-tables.sql`;
- admin/web/theme jars embed generated skeleton `encryption-keys.txt`, `platform-key.txt`, datasource defaults and server properties. They are not the sandbox deployment keys and were not exposed as files in the standard runtime, but they are packaging contamination and must not be copied into embedded deployments;
- no Lucky Wheel-owned SQL migration exists. The copied core schema did not run as a plugin migration.

## Integration meaning

Lucky Wheel is architecturally important because it shows the socket-app pattern: realtime game logic in a socket application, thick client in a theme, no HTTP gameplay. It is not integrated with ezygame/ecommerce/wallets. KEY and STAR are labels only; no prize is granted. A production spin-wheel requires a new persistence/audit/fulfillment layer, configurable identity/rate limits, TLS/proxy design, admin configuration and reward accounting.

## Evidence anchors

- Parent runtime/artifact details and matrices: [../research/lucky-wheel-deep-dive-2026-12-10.md](../research/lucky-wheel-deep-dive-2026-12-10.md)
- Prior 2026-12-01 evidence remains useful for basic flow, but its “single decrement” interpretation and lib-only classpath guidance are superseded by the 2026-12-10 correction.

[Back to the plugin index](README.md)
