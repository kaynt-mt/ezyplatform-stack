# lucky-wheel

Prize-wheel gamification demo — **the ecosystem's reference implementation of all five module types in one package** (admin-plugin, web-plugin, theme, socket-plugin, socket-app); one of only two free plugins shipping a `socket-app` (the other is ezychat). Functionally a skeleton: the wheel logic, prizes, and gameplay live entirely in the socket lane + a Phaser.js theme, with effectively no admin surface.

- **Marketplace version on core 1.6.1:** `0.0.1` — first-and-only release, unchanged since the 1.5.9 era. · **Verified:** 2026-11-30 on sandbox core 1.6.1 (all five lanes installed).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); route extraction from runtime registrations; live page/API probes; artifact inspection inside the container (socket lanes cannot run in the sandbox — no socket server process).

> **Packaging note:** `javassist-3.20.0-GA.jar` (2015) ships in both admin and web lib directories. On core 1.6.3 the theme activates and `/` redirects to `/index.html` rather than rendering a normal content home.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Admin settings page exists but is an **empty shell** | ✅ | `GET /lucky-wheel/settings` → 200, 134KB page — but form analysis shows **zero wheel-specific inputs**: no prize/slice/spin/probability fields at all, only the standard admin chrome (media library modals, notifications). The page renders pure scaffolding |
| Admin index/dashboard navigation | ✅ | `/lucky-wheel` → 200: a bare two-link index (`Settings`, `Dashboard`); `/lucky-wheel/dashboard` → 200 equally content-free. Menu keys `lucky_wheel`, `settings`, `dashboard` |
| Web API probe endpoint | ✅ | `GET /api/v1/lucky-wheel` → 200 live: **`{"name":"lucky-wheel"}`** — a name-echo health/probe endpoint, nothing more |
| **Socket-app — the actual game** | ✅ dev-verified (2026-12-01) | `socket/apps/lucky-wheel/`: `type=socket-app`, `zone.name=lucky-wheel`, `AppEntryLoader`, classes `RequestController` + `WheelService`. **Live boot confirmed:** `zone: lucky-wheel added app: lucky-wheel`, `start apps: [lucky-wheel]`. Spin flow verified end-to-end with a real websocket client (see below). Only ezychat and lucky-wheel ship socket-apps in the entire free catalog |
| **Socket-plugin — zone infrastructure** | ✅ dev-verified (2026-12-01) | `zone.setting_file=lucky-wheel-zone-settings.xml` — ships and registers its own zone (max-users 10000, streaming enabled, **guest login allowed with `Guest#` prefix**, 15 sessions/user). **Live boot confirmed:** `zone: lucky-wheel added plugin: lucky-wheel`, `start plugins: [lucky-wheel]`, `UserLoginController` registered on USER_LOGIN. Guest login verified working (anonymous `Guest` user accepted) |
| **Prize wheel configuration — wheel.json** | ✅ dev-verified (2026-12-01) | `socket/plugins/lucky-wheel/resources/wheel.json`: 8 fragments — **KEY** (×1000), **STAR** (50/100/150/200/500), **EMPTY** — per-fragment `quantity` (stock) + `ratio` (spin-weight). **Stock-depletion prize management CONFIRMED live:** only `quantity>0` fragments ever win (see spin verification). Loaded once into memory at `postInit` via `EzyAnywayInputStreamLoader("wheel.json")` — in-memory only, reset on every socket-lane restart, never persisted |
| Theme — Phaser.js game client | ✅ mechanism verified-artifact (2026-12-01) | theme ships `index.html` + `js/phaser.min.js` + `js/game.js` + `js/socket.js` + `js/ezyclient-1.0.3.min.js` — a Phaser HTML5 client connecting via ezyclient websocket. **Takeover mechanism bytecode-confirmed:** `HomeController` is `@Controller` (no path prefix) + `@DoGet("/")` → `Redirect.to("/index.html")` — a hardcoded root redirect. Static assets referenced by absolute root paths `/js/...` `/images/...`. NOT activated on the working dev-site (artifact-only for the takeover itself) |
| Five-module-type packaging | ✅ | all five lanes physically deployed in sandbox container: `admin/plugins/lucky-wheel`, `web/plugins/lucky-wheel`, `web/themes/lucky-wheel`, `socket/plugins/lucky-wheel`, `socket/apps/lucky-wheel` — verified in container filesystem |

### What lucky-wheel does NOT do

| Gap | Status |
|---|---|
| Persistence | ❌ **zero database tables** — verified live: no `lucky%`/`%wheel%` tables in `information_schema`. Prize stock, spin history, user winnings are either in-memory (socket zone), file-based (`wheel.json`), or unimplemented. **Spin results survive neither restarts nor audit** |
| Admin configuration of prizes/probabilities | ❌ — wheel.json is a static resource inside the socket-plugin; the admin settings page exposes nothing. Changing prizes means editing files inside the deployment |
| Spin history / winner management / prize fulfillment | ❌ — no tables, no routes, no UI |
| Integration with user wallets/points | ❌ — KEY/STAR prize types imply a reward economy, but nothing connects them to platform users or any points system (ezygame metrics would be the natural target — no evidence of wiring) |
| HTTP API beyond the probe | ❌ — single GET echo endpoint |

---

## Complete endpoint inventory

**1 admin-lane route** + **1 web-lane route** — the thinnest HTTP surface in the entire catalog. This is correct-by-design for a socket-game: gameplay never touches HTTP.

### Admin lane (1)

| Method+Path | Purpose |
|---|---|
| `GET /lucky-wheel/settings` | settings page shell (200-verified, no functional fields) |

The `/lucky-wheel` index and `/lucky-wheel/dashboard` paths render (200-probed) but **do not appear in the runtime route extraction** — exactly how they resolve (view-controller fallback, menu mechanism) is undetermined; the artifact shows only a single `SettingsController` class in the admin lane.

### Web lane (1)

| Method+Path | Purpose |
|---|---|
| `GET /api/v1/lucky-wheel` | probe/echo — returns `{"name":"lucky-wheel"}` (200-verified) |

### Theme lane (artifact)

`GET /` → serves `index.html` when the theme is active (HomeController) — inactive in sandbox.

### Socket lanes (artifact, runtime-unverified)

- **socket-plugin** zone `lucky-wheel`: `UserLoginController` on USER_LOGIN — presumably initializes the player's wheel state on connect.
- **socket-app**: `RequestController` receives client requests (spin!), `WheelService` executes wheel logic against `wheel.json` — prize selection by ratio weights, stock decrement, result broadcast.

---

## Entity model — zero tables

Verified live: `SELECT table_name ... LIKE 'lucky%' OR LIKE '%wheel%'` → empty. Also no `CREATE TABLE` in any packaged SQL (artifact scan concurs).

**The entire state model is `wheel.json`:**

```json
{ "id": "wheel", "fragments": [
  {"index": 0, "prizeType": "KEY",   "quantity": 1000, "ratio": 10},
  {"index": 1, "prizeType": "STAR",  "prizeValue": 50,  "quantity": 1000, "ratio": 10},
  {"index": 2, "prizeType": "STAR",  "prizeValue": 500, "quantity": 1000, "ratio": 10},
  {"index": 3, "prizeType": "EMPTY", "quantity": 0,    "ratio": 20},
  {"index": 4, "prizeType": "STAR",  "prizeValue": 200, "quantity": 0,    "ratio": 10},
  {"index": 5, "prizeType": "STAR",  "prizeValue": 100, "quantity": 0,    "ratio": 10},
  {"index": 6, "prizeType": "STAR",  "prizeValue": 150, "quantity": 0,    "ratio": 10},
  {"index": 7, "prizeType": "EMPTY", "ratio": 20}
]}
```

Eight wheel slices; `ratio` is the spin-weight (EMPTY slices total 40 of 100 weight); `quantity` is prize stock — KEY and two STAR prizes stocked at 1000, the rest zero (demo configuration). Whether the running socket-app mutates these quantities or treats them as static display is artifact-indeterminate.

---

## Integration surfaces

- **HTTP:** none functionally — the probe endpoint only.
- **Socket:** the entire integration surface. Zone `lucky-wheel` with guest access means **anonymous marketing-campaign usage** (the guest-login pattern: visitors spin without accounts — lead-generation shaped).
- **Theme:** the Phaser client (`game.js` + `ezyclient`) shows how browser games connect: websocket → zone login (guest) → socket-app requests.

## Composable behaviors

- **Depends on** nothing declared — standalone demo.
- **Reference architecture value** (why this plugin matters despite being a shell): it demonstrates the platform's answer to "where does interactive real-time gameplay live" — the **socket-app pattern**: game logic in a socket application inside its own zone, thick client in a theme, zero HTTP. Any promotional game (spin-to-win, scratch cards, mini-games) copies this structure.
- **Relationship to ezygame:** lucky-wheel is what a game looks like *without* ezygame — no persistence, no metrics, no achievements. The natural composition: wheel spins recorded as ezygame events → metrics → achievements; prizes granted through a real wallet. None of that wiring exists in 0.0.1 — the two plugins are currently independent universes.
- **Zone-per-game topology:** combined with game-master-server shipping its own zone too, the pattern is clear — each game/real-time subsystem isolates itself in its own socket zone with its own user-management rules (guests allowed here, not allowed in the game-master zone).

## Socket runtime — VERIFIED-DEV 2026-12-01 (resolves OQ-50 part 1)

Verified live on the dev-site (native, core 1.6.1) with a correct socket-lane start (modules classpath over every `socket/plugins/*/lib/*` + `socket/apps/*/lib/*`). Boot evidence: `start zones: [game, chat, game-master-server, admin, lucky-wheel, user, iot]`, `zone: lucky-wheel added plugin: lucky-wheel` AND `zone: lucky-wheel added app: lucky-wheel`, `start plugins: [lucky-wheel]`, `start apps: [lucky-wheel]`.

**A real websocket client connected and played the game** (Python `websocket-client` against `ws://127.0.0.1:2208/ws`). The wire protocol is JSON `[commandId, data]` (JacksonCodec per `ezy-settings.xml`); command ids HANDSHAKE=11, LOGIN=20, APP_ACCESS=30, APP_REQUEST=31. Verified flow:

1. **Handshake** `[11,[clientId,"","JAVASCRIPT","1.0.0",false,""]]` → server returns its encryption key + session id.
2. **Guest login WORKS** — `[20,["lucky-wheel","Guest","123456",[]]]` → `[20,[7,"lucky-wheel",1,"Guest",{"socketUserType":"ANONYMOUS"}]]`. The zone's `allow-guest-login:true` is honored: an anonymous `Guest` user is created (userId 1) with no account. This confirms the anonymous marketing-campaign usage pattern (visitors spin without accounts).
3. **App access** `[30,["lucky-wheel"]]` → `[30,[2,"lucky-wheel",[]]]` (appId 2).
4. **Spin flow WORKS** — `[31,[2,["spin",{}]]]` → `[31,[2,["spin",{"result":N}]]]` where N is the winning fragment index.
5. **Quantity/stock logic verified behaviorally** — 60 spins produced distribution `{0:7, 1:13, 2:6, 3:15, 7:19}`: ONLY the in-stock slices (0=KEY q1000, 1=STAR50 q1000, 2=STAR500 q1000) ever win; the zero-quantity STAR slices (4/5/6) NEVER win; EMPTY slices (3/7) absorb all losses and the out-of-stock fallback. Bytecode corroborates `WheelService.spin()`: picks a fragment by ratio-weighted random ranges (`ratio/100*1000000` cumulative), returns immediately for EMPTY, decrements `setQuantity(q-1)` only when `quantity>0`, and falls back to `randomEmptyIndex()` (a random EMPTY slice) when the picked fragment is out of stock. So `quantity:0` means **out-of-stock (never selectable as a win)**, NOT display-only. Quantities are in-memory only — they reset to the `wheel.json` values on every socket-lane restart and are never written back.

## Theme coexistence — VERIFIED-ARTIFACT 2026-12-01 (resolves OQ-50 part 2)

**All-or-nothing homepage replacement confirmed; there is NO path-mounting or coexistence nuance.** `HomeController` is a plain `@Controller` (no path prefix) with `@DoGet("/")` returning `Redirect.to("/index.html")` — a hardcoded root redirect to the static Phaser game. The game assets are referenced by absolute root paths `/js/ezyclient-1.0.3.min.js`, `/js/phaser.min.js`, `/js/game.js`, `/js/socket.js`, `/images/wheel.png`, `/images/pin.png` — served from the theme's `static/` resources (`web.properties resources.locations=static`), so they occupy the **shared root static namespace** `/js/` `/images/` (collision-prone with any other theme/plugin using the same paths). No configurable base path exists anywhere in the theme.

**Coexistence answer:** the demo CANNOT share a hostname root with a real site. To run it alongside a real site you must either (a) run it as the sole active theme on a separate instance/domain/subdomain, or (b) front it with a reverse proxy that routes a specific hostname (or a path prefix the proxy rewrites) to a lucky-wheel-only instance. Path-mounting within one instance is unsupported. Empirical corroboration of theme-collision fragility: the dev-site had `freestyle`+`welcome` both `active:true`, and `/` rendered non-deterministically across restarts (welcome once, freestyle after correcting to sole-active) — multiple active themes colliding at `/` resolve by scan order, not by any mounting logic. **Not activated on the working dev-site** — the takeover itself is artifact-verified only, by design.

## Remaining known gaps

- **Everything except rendering + the socket game is unimplemented:** no prizes admin, no persistence, no spin audit, no reward fulfillment. Treat lucky-wheel as a **developer reference implementation**, not a usable marketing feature. Any production spin-wheel requires building the persistence + admin layer (or wiring ezygame metrics). Prize stock survival across restarts is impossible (in-memory).
- 0.0.1 unchanged across two core versions — no maintenance signal; treat as frozen demo code.

## Evidence log — 2026-11-30

1. Route extraction: exactly 1 admin + 1 web route in live runtime registrations — confirmed against the "0 routes" hypothesis from raw route counts: routes DO exist, just nearly zero. `GET /` theme route absent because theme inactive.
2. Live probes: `/lucky-wheel/settings` → 200 (134KB, form analysis: zero wheel-specific inputs — only media-modal chrome); `/lucky-wheel` + `/lucky-wheel/dashboard` → 200 content-free shells; `GET /api/v1/lucky-wheel` → `{"name":"lucky-wheel"}` 200.
3. Database verification: zero `lucky%`/`%wheel%` tables in live `information_schema`.
4. Container filesystem verification: all five lanes deployed (`admin/plugins`, `web/plugins`, `web/themes`, `socket/plugins`, `socket/apps` — lucky-wheel present in each; socket/apps contains ONLY ezychat + lucky-wheel platform-wide).
5. `wheel.json` verified in container at `socket/plugins/lucky-wheel/resources/wheel.json` (full content quoted above); `lucky-wheel-zone-settings.xml` verified (guest login enabled, `Guest#` prefix, streaming, 10000 max users).
6. Web process classpath inspection: themes `welcome`+`freestyle` only — lucky-wheel theme inactive.
7. Socket processes absent in sandbox (`ps` shows only AdminStartup + WebStartup) — socket lanes marked artifact-only accordingly.

## Evidence log — 2026-12-01 (dev-site live verification)

1. Socket lane boot with correct modules classpath: `start zones` includes `lucky-wheel`; `zone: lucky-wheel added plugin: lucky-wheel` + `zone: lucky-wheel added app: lucky-wheel`; `start apps: [lucky-wheel]` (socket-server.log).
2. Real websocket client (Python websocket-client, `ws://127.0.0.1:2208/ws`): handshake → guest login (`[20,[7,"lucky-wheel",1,"Guest",{socketUserType:ANONYMOUS}]]`) → app access (appId 2) → 6+60 spins all returning `{"result":N}`.
3. 60-spin distribution `{0:7, 1:13, 2:6, 3:15, 7:19}` — only in-stock slices 0/1/2 win; zero-quantity 4/5/6 never win; EMPTY 3/7 absorb losses. Client test scripts at dev-site `logs/ezyfox_client_test.py` + `logs/spin_dist.py`.
4. Artifact scan: `WheelService.spin()`/`postInit`/`loadWheelFromJsonFile` bytecode — in-memory wheel, ratio-weighted random, quantity decrement `setQuantity(q-1)` when `quantity>0`, `randomEmptyIndex()` fallback. `wheel.json` reload per boot.
5. Theme artifact scan: `HomeController` `@Controller`+`@DoGet("/")` → `Redirect.to("/index.html")`; `web.properties resources.locations=static`; index.html references absolute `/js/...` `/images/...`.
6. Web lane restart on dev-site: `/api/v1/lucky-wheel` → `{"name":"lucky-wheel"}` (web probe live); `/` renders freestyle `Trang chủ` after welcome deactivated (freestyle sole-active) — lucky-wheel theme NOT activated.

[Back to the plugin index](README.md)
