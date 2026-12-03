# ezyplatform-vibe-game (skill)

A **marketplace AI skill** — the maintainer's most ambitious runbook: build a complete game (2D/3D,
solo or online multiplayer) for a vibe coder end-to-end, with an EzyPlatform server project (theme,
web/admin/socket plugins, socket app) and a C++20/SDL3 client on the **Vibe Game** engine that builds
for browser/macOS/iOS/Android/Windows/Linux from one codebase. It orchestrates two other skills
(`ezyplatform-install`, `ezyplatform-develop`) rather than duplicating them.

- **Skill library:** id `1669`, slug `xay-dung-tro-choi-bat-ky-voi-ezyplatform-va-vibe-game`, author
  Young Monkeys, free (`forSale:false`), published 2025-11-30 (epoch ms 1796014863000), updated
  2025-11-30 (1796015236000). SHA-256 pinned:
  `03d90570d98a924edff60148d3a217474a12458a23823dcfad7fdf3c7e7aee83`.
- **Vendored copy:** `skills/upstream/ezyplatform-vibe-game/` — `SKILL.md` (10,883 bytes),
  `references/{server.md, client.md, lessons.md}`, `scripts/{vgame.py 34,759 / gen_assets.py 5,847}`.
  **Byte-safety verified 2026-12-04:** all 6 files UTF-8, no BOM, LF-only.
- **Verified:** 2026-12-04 — read every file; verified the external dependencies, the game plugins,
  the socket-port constants, and the zone/module structure against the live marketplace and the
  sandbox.
- **Verification status: VERIFIED-ARTIFACT + partial VERIFIED-DEV (dependencies + constants +
  the server-side chain surface).** This skill is the least end-to-end verifiable of the set — a full
  game build is a multi-hour native toolchain + real gameplay exercise, structurally impossible on a
  Docker sandbox. But its *references* are unusually evidence-rich (they are distilled from a real
  shipped game), and every checkable constant/dependency is confirmed.

---

## The leverage-first architecture — it orchestrates, it does not rebuild

This skill is the clearest expression of the corpus's own "leverage before research" rule. `vgame.py
fetch-skills` **downloads the `ezyplatform-install` and `ezyplatform-develop` skills** and uses them,
rather than reimplementing install/build. Verified live 2026-12-04: both slug-based download URLs it
uses resolve (HTTP 200):

```
https://ezyplatform.com/api/v1/skill-library/skills/cai-dat-ezyplatform/download          → 200
https://ezyplatform.com/api/v1/skill-library/skills/phat-trien-theme-va-plugin-ezyplatform/download → 200
```

Note these use the **slug** form of the download path, not the numeric id — confirming the slug
alias works identically to the numeric form (both 200, same zip as verified in the develop deep-dive).
A small but real API fact: the skill-library download endpoint accepts either `{id}` or `{slug}`.

## Dependency verification — every external artifact exists

| Dependency | Verified |
|---|---|
| `https://github.com/youngmonkeys/vibe-game` (the C++ engine, cloned as the client library) | ✅ HTTP 200 — repo exists and is public |
| `com.tvd12:ezyfox-server-java-client:1.3.2` (the exact version SKILL.md step 4.3 says to add to the socket-app pom — needed by the ezygame broker client) | ✅ HTTP 200 on Maven Central — the `.pom` resolves, so the version is real and the "missing class dependency" trap it fixes is real |
| `https://github.com/youngmonkeys/ezyplatform-development` (transitively, via ezyplatform-develop) | ✅ HTTP 200 |
| game plugins on the market: `game-master-server` 0.0.8 **free** (`web-plugin,socket-plugin,admin-plugin`), `ezygame` 0.1.1 **free** (`web-plugin,socket-app,socket-plugin,admin-plugin`), `ezylogin` 0.4.8 **free**, `data-backup` 0.0.9, `logs-monitor` 0.0.5 | ✅ all live on the marketplace, all free — confirming the SKILL.md's "all free" claim and the exact module-type sets. **`game-master-server` is installed on the sandbox** (its admin routes are in the enumeration), so its surface is partially live-verifiable |

## Socket constants — verified against the live sandbox

`vgame.py` reads `socket/settings/ezy-settings.xml` with defaults `tcp=3005, udp=2611, websocket=2208`.
**Confirmed exactly on the sandbox** (`/app/ezyplatform/socket/settings/ezy-settings.xml`):

```
<socket><port>3005</port><max-request-size>32768</max-request-size>
<udp><port>2611</port>...
<web-socket><port>2208</port>...
```

- The three default ports match the script's fallback constants precisely.
- `max-request-size` is real and present (32768 here — note **the lessons.md says EzySmashers ran
  with 2048** and warns to "read the real value": the default on this sandbox is 32768, so the lesson
  to *check rather than assume* is itself validated — the value varies and the skill correctly tells
  you to read it).
- `zone.name=game-master-server` confirmed in the installed `game-master-server/module.properties`,
  matching `references/server.md`'s account of the broker zone.

## The server-side chain surface — partially live-verified

`vgame.py chain` walks the exact client login chain: anonymous register → login → game server list →
AVAILABLE LOBBY instance. The web-lane pieces are confirmed on the sandbox:

- `POST /ezylogin/api/v1/anonymous/register` → **403 `{"anonymousRegister":"notAllowed"}`** — this is
  *exactly* the failure `guest_token()` is written to diagnose (`NEED register … run vgame.py prepare
  (allows guest login)`). The error signature the script keys on is the real one. ✅
- `GET /api/v1/game-master-server/game-servers` no-auth → **401 `{"token":"invalid"}`** — confirming
  the chain requires the access token. ✅
- `POST /game-master-server/api/v1/game-server-instances/add` (what `prepare` uses to create the
  LOBBY) → registered in the admin enumeration. ✅
- The ezylogin guest settings `prepare` toggles — `ezylogin_allow_anonymous_user`,
  `ezylogin_allow_user_login`, `ezylogin_allow_user_get_socket_access_token` — are written through
  the verified `GET/PUT/POST /api/v1/settings/...` surface. The `settings/names/{name}` read and
  `settings/{name}/update` / `settings/add` writes are all registered routes. ✅

## The references are the real substance — evidence-distilled, not invented

The corpus instruction for this skill was "leverage `references/`, don't rediscover." That instruction
is correct, and the reason is verifiable: **`references/lessons.md` is explicitly distilled from
EzySmashers**, a real online 2D brawler built exactly this way ("Crystal Isles test, 2026-11-30").
The traps it catalogs are not theoretical — they are timestamped field reports:

- the socket target disabled on a fresh install (vgame.py `enable_socket_target` writes
  `.runtime/socket/info.txt` `{"type":"SOCKET","enable":true}` — verified the mechanism matches);
- guest usernames being 41 chars vs the SDK zone's 36-char `user-name-pattern` (the SKILL.md's widen
  to `{3,64}` fix);
- the ezygame broker client skipping its config without `ezyfox-server-java-client` (the exact
  "missing class dependency" the pom addition fixes — and the artifact is confirmed on Central above);
- the stale-PID-file trap, the handler-exception-sends-nothing trap, `user-max-idle-time`, instances
  going `SHUTTING_DOWN` on admin start, SQL-scripts-run-once-per-filename.

Several of these **independently corroborate corpus findings** (the Locale NPE / no-default-web-language
trap appears here AND in ezyplatform-develop's troubleshooting AND matches the corpus's own
verification-playbook). When three independent maintainer sources and the corpus agree, confidence is
high. The lessons file is the single highest-value artifact in the skill — it is the difference
between a game that compiles and one that actually connects.

## Internal coherence — what vgame.py gets right

- **`redact()` is applied to error lines** before printing — tokens/passwords/long-hex are masked in
  `error_lines()`. Real secret hygiene in a tool that reads server logs (which the lessons file warns
  get pasted). Matches the SKILL.md's "never log tokens."
- **`ezydev run` wrapping is mandatory and correct** — socket commands need JDK 8 + `EZYPLATFORM_HOME`,
  and `run_cli` invokes `cli.sh`/`cli.bat` from the home. The `need("jdk8", … run through ezydev run)`
  guard correctly detects the missing environment.
- **The `chain` command fails at the first broken link** with a specific `NEED` code per link
  (`socket_down`/`register`/`login`/`no_game_server`/`no_lobby_instance`) — exactly the "test the
  chain link by link, most client bugs were a missing server link" lesson made executable.
- **`admin_token` prefers `EZYPLATFORM_ADMIN_TOKEN`, falls back to `EZY_ADMIN_PASSWORD` via the
  verified `/api/v1/login` path** — the same programmatic-login the corpus validated on homedell.
  Password only in an env var, never printed. Correct.

## What the skill does NOT cover / gaps

| Gap | Status |
|---|---|
| A full game actually building + being playable | ❓ structurally untestable on the sandbox — requires native toolchains (CMake, emscripten/Xcode/Android SDK per platform), a running socket server, and real gameplay. This is the honest ceiling: the skill is verified at the dependency/constant/server-chain layer, not the gameplay layer. |
| The vibe-game engine's own internals | 🫙 artifact — the repo exists (200), but its `README`/`docs/project-structure.md` content is not re-verified here; the skill correctly defers to them as authoritative. |
| Per-platform toolchains (emsdk, Xcode, Android SDK, mingw) | 🫙 artifact — `references/client.md` documents them with correct "ask before large installs" gates; not exercised. |
| UDP actually usable | ⚠ honestly bounded — lessons.md says "Local UDP is off. Use TCP/WebSocket first; turn udpUsage on only after everything works." Correct conservative guidance, not oversold. |
| `ezyfox-server-java-client` version currency | ⚠ the skill pins `1.3.2` — confirmed it exists, but whether a newer compatible version exists is unchecked. The pin is safe (a known-good version), not necessarily latest. |

## Reuse vs own

The skill is almost pure orchestration: it reuses `ezyplatform-install` + `ezyplatform-develop` for
the platform/build side, the `ezylogin`/`ezygame`/`game-master-server` plugins for the game-server
machinery, and the vibe-game engine for the entire client. What it owns is thin but decisive: the
`vgame.py` chain/socket/build glue, the `gen_assets.py` placeholder-art generator, and — above all —
the **lessons.md field report**. The composition insight: multiplayer game dev on EzyPlatform is not
about writing netcode (the plugins + engine already do it), it is about correctly assembling a chain
whose failure modes are documented in lessons.md. A builder should treat lessons.md as required
reading, not optional — it is the distilled cost of someone else's shipped game.

## Evidence log — 2026-12-04

1. Read all 6 vendored files; confirmed UTF-8/no-BOM/LF-only.
2. Verified external dependencies live: vibe-game repo (200), ezyfox-server-java-client 1.3.2 pom on
   Central (200), ezyplatform-development repo (200), both slug-form skill download URLs (200).
3. Verified marketplace plugins: game-master-server 0.0.8, ezygame 0.1.1, ezylogin 0.4.8, data-backup
   0.0.9, logs-monitor 0.0.5 — all free, correct module types.
4. Verified sandbox socket constants: ports 3005/2611/2208 match vgame.py defaults; max-request-size
   present (32768); game-master-server zone.name confirmed.
5. Live probes: anonymous/register → 403 `anonymousRegister:notAllowed`; game-servers no-auth → 401
   `token:invalid`; game-server-instances/add registered.
6. Confirmed by reading: the redact-on-logs, chain-link NEED codes, ezydev-run wrapping, and the
   lessons.md independent corroboration of corpus findings.

No sandbox state mutated; no game built (structurally out of scope).

[Back to the skill catalog](README.md) · [Plugin catalog](../plugins/README.md) · [Skill catalog](../../skills/README.md)
