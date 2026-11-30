# lucky-wheel

Prize-wheel gamification demo — **the ecosystem's reference implementation of all five module types in one package** (admin-plugin, web-plugin, theme, socket-plugin, socket-app); one of only two free plugins shipping a `socket-app` (the other is ezychat). Functionally a skeleton: the wheel logic, prizes, and gameplay live entirely in the socket lane + a Phaser.js theme, with effectively no admin surface.

- **Marketplace version on core 1.6.1:** `0.0.1` — first-and-only release, unchanged since the 1.5.9 era. · **Verified:** 2026-11-30 on sandbox core 1.6.1 (all five lanes installed).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); route extraction from runtime registrations; live page/API probes; artifact inspection inside the container (socket lanes cannot run in the sandbox — no socket server process).

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Admin settings page exists but is an **empty shell** | ✅ | `GET /lucky-wheel/settings` → 200, 134KB page — but form analysis shows **zero wheel-specific inputs**: no prize/slice/spin/probability fields at all, only the standard admin chrome (media library modals, notifications). The page renders pure scaffolding |
| Admin index/dashboard navigation | ✅ | `/lucky-wheel` → 200: a bare two-link index (`Settings`, `Dashboard`); `/lucky-wheel/dashboard` → 200 equally content-free. Menu keys `lucky_wheel`, `settings`, `dashboard` |
| Web API probe endpoint | ✅ | `GET /api/v1/lucky-wheel` → 200 live: **`{"name":"lucky-wheel"}`** — a name-echo health/probe endpoint, nothing more |
| **Socket-app — the actual game** | 🫙 artifact-only | `socket/apps/lucky-wheel/` deployed in container: `type=socket-app`, `zone.name=lucky-wheel`, `AppEntryLoader`, classes `RequestController` + `WheelService` — **the wheel-spin game logic runs as a socket application in its own zone**. Only ezychat and lucky-wheel ship socket-apps in the entire free catalog |
| **Socket-plugin — zone infrastructure** | 🫙 artifact-only | `zone.setting_file=lucky-wheel-zone-settings.xml` — **the plugin ships and registers its own zone** (verified XML in container: max-users 10000, streaming enabled, **guest login allowed with `Guest#` prefix**, 15 sessions/user). `UserLoginController` handles USER_LOGIN events; `listen_events=USER_LOGIN` |
| **Prize wheel configuration — wheel.json** | 🫙 artifact-only | verified in container at `socket/plugins/lucky-wheel/resources/wheel.json`: 8 fragments — prize types **KEY** (×1000 quantity), **STAR** (values 50/100/150/200/500), **EMPTY** — with per-fragment `quantity` (stock!) and `ratio` (spin-weight: EMPTY slices carry 2× weight = 40% combined loss probability). Quantities of 0 on most STAR prizes suggest **stock-depletion prize management** |
| Theme — Phaser.js game client | 🫙 artifact-only | theme lane ships `index.html` + `js/phaser.min.js` + `js/game.js` + `js/ezyclient-1.0.3.min.js` — a Phaser HTML5 game client connecting through the ezyclient websocket library. **Theme installed but NOT active in sandbox** (web process classpath includes only `welcome`+`freestyle` themes) — historically `/` redirected to `/index.html` when active |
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

## Known gaps + open questions

- **Everything except rendering is unimplemented or socket-trapped:** no prizes admin, no persistence, no spin audit, no reward fulfillment. Treat lucky-wheel as a **developer reference implementation**, not a usable marketing feature. Any production spin-wheel requires building the persistence + admin layer (or wiring ezygame metrics).
- **Socket runtime wholly unverified** — the sandbox runs no socket server (only admin+web JVMs), so zone registration, guest login, spin flow, and wheel.json consumption are all artifact-level claims. Whether `wheel.json` quantities actually decrement is unknown even artifact-level — OQ candidate requiring a socket-enabled dev environment.
- **Theme activation semantics:** theme is installed but not active; activating it replaces the site homepage with the wheel game (`GET /` → index.html) — an all-or-nothing proposition with no mounting nuance. How the demo is meant to coexist with a real site (separate domain? path mounting?) is undocumented — OQ candidate.
- **`quantity: 0` semantics** — display-only slices vs. out-of-stock logic: indeterminate from the artifact.
- 0.0.1 unchanged across two core versions — no maintenance signal; treat as frozen demo code.

## Evidence log — 2026-11-30

1. Route extraction: exactly 1 admin + 1 web route in live runtime registrations — confirmed against the "0 routes" hypothesis from raw route counts: routes DO exist, just nearly zero. `GET /` theme route absent because theme inactive.
2. Live probes: `/lucky-wheel/settings` → 200 (134KB, form analysis: zero wheel-specific inputs — only media-modal chrome); `/lucky-wheel` + `/lucky-wheel/dashboard` → 200 content-free shells; `GET /api/v1/lucky-wheel` → `{"name":"lucky-wheel"}` 200.
3. Database verification: zero `lucky%`/`%wheel%` tables in live `information_schema`.
4. Container filesystem verification: all five lanes deployed (`admin/plugins`, `web/plugins`, `web/themes`, `socket/plugins`, `socket/apps` — lucky-wheel present in each; socket/apps contains ONLY ezychat + lucky-wheel platform-wide).
5. `wheel.json` verified in container at `socket/plugins/lucky-wheel/resources/wheel.json` (full content quoted above); `lucky-wheel-zone-settings.xml` verified (guest login enabled, `Guest#` prefix, streaming, 10000 max users).
6. Web process classpath inspection: themes `welcome`+`freestyle` only — lucky-wheel theme inactive.
7. Socket processes absent in sandbox (`ps` shows only AdminStartup + WebStartup) — socket lanes marked artifact-only accordingly.

[Back to the plugin index](README.md)
