# ezygame

Game platform core — game catalogs with binary distribution (bundles/releases), SQL-defined metrics with leaderboards, achievement systems, rooms, bot account provisioning — **and underneath, the largest data footprint of any plugin in the ecosystem: a full MMORPG character/guild/item/quest model (Silkroad-shaped) that the HTTP API does not yet expose**.

- **Marketplace version on core 1.6.1:** `0.1.1` · **Verified:** 2026-11-30 on sandbox core 1.6.1 (admin+web+socket lanes installed).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from `information_schema` on the sandbox MySQL; live endpoint probes with admin token.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Games CRUD + suggest | ✅ | `GET /ezygame/api/v1/games` → 200 pagination envelope live; schema `ezygame_games` carries `game_name` UNIQUE, `creator_type/creator_id` polymorphic ownership, `game_type` |
| **Game bundles — binary distribution** | ✅ | `game-bundles` CRUD + `GET .../{id}/download` + `PUT .../{id}/status`; web lane exposes **`GET /api/v1/game-bundles/manifest` + `/latest` + `/{id}/download`** (probed: 400 `{"game":"required"}` — public endpoints validating input). Schema: `platform`, `format_version`, `version_name`, `file_name/file_size/checksum` — **a versioned game-client distribution system with integrity checksums** |
| **Game releases — multi-platform update channels** | ✅ | same CRUD+download+status shape; schema adds `architecture`, `version_code`, `min/max_format_version`, **`force_update`**, `store_url`, `release_notes` — forced-update semantics for game clients, mobile-shaped |
| **SQL-defined metrics** | ✅ | metrics CRUD; schema `ezygame_metrics` carries **`select_expression` + `update_expression` mediumtext with `*_content_type` (sql/javascript)** — metrics are admin-authored queries/expressions, not hardcoded counters. `metric_pattern` for formatting. `unit`, `icon_image_id` (→ media library) |
| **Leaderboards** | ✅ routes | web lane `GET /api/v1/metrics/{id}/leaderboard` (probed 401 — requires user auth); backed by `ezygame_player_metrics` (`metric_value decimal(10,2)` per player+game) |
| Event metrics — game-event-driven metric updates | ✅ | event-metrics CRUD; schema joins `game_event_name` + `metric_id` + `game_id` with **`change_expression` (javascript content-type)** — when game event X fires, run JS expression to compute metric delta. `GameEventUpdateMetricEventHandler` in SDK (artifact) is the runtime wiring |
| Achievements + threshold conditions | ✅ | achievements CRUD (`name` UNIQUE, icon); achievement-conditions CRUD joining `achievement_id`+`metric_id`+`game_id` with **`threshold decimal(10,2)`** — achievements unlock when a metric crosses threshold |
| Player achievements with claim flow | ✅ | `GET /player-achievements` (admin monitor); schema `ezygame_player_achievements` carries **`claimed` tinyint** — achievements are granted then claimed (reward-claim UX pattern) |
| Rooms — multiplayer session registry | ✅ | `GET /rooms` + `PUT /rooms/{id}/end` (admin); web `GET /api/v1/ezygame/rooms` (401-probed — user-facing room listing). Schema: **`instance_id` (→ game-master-server instance!)**, `owner_type/owner_id` polymorphic, `room_password`, `max_players/player_count`, `started_at/ended_at` lifecycle |
| **Bot account provisioning** | ✅ | `POST /bots/create`; admin UI confirms: *"Bots are user accounts with the role `ezygame_bot`. **The game master assigns them to game server instances**, where server code plays them. Their display names look like normal player names."* — 1–100 bots per request; links to `/users/roles/ezygame_bot` (core role system) |
| Settings | ✅ | `PUT /settings`; admin page fields verified: `maxGameBundleFileSize=1GB`, `maxGameReleaseFileSize=2GB` — distribution file-size caps |
| Admin UI — full CRUD pages | ✅ | 22 GET page routes live: list/add/edit pages for games, metrics, event-metrics, achievements, achievement-conditions, player-achievements, rooms, game-bundles, game-releases, bots, settings |
| **MMORPG domain model** (characters, guilds, items, quests, mails, market, fortress wars, academies, arenas, attendances) | 🫙 schema-only | 51 tables exist in DB (below) but **zero HTTP routes expose them** — no CRUD for characters/guilds/items anywhere in the runtime inventory. The socket lane (not running in sandbox) is the intended consumer: game servers read/write this model directly via the SDK repos |
| Socket plugin — broker-driven room/bot lifecycle | 🫙 artifact-only | `SocketBrokerMessageController` (`@EzyEventHandler BROKER_MESSAGE`), `SocketGameBotPolicyMessageHandler`, `SocketGameBotStart/StopMessageHandler`, `SocketEzyGameRoomCleanupService`, `SocketGameBotStatusReporter` in artifact; socket server not running in sandbox → unverifiable at runtime |
| Zone `game` socket integration | 🫙 artifact-only | `module.properties` zone.name=game; `game` zone exists in socket settings (max-users 1M, 1 session/user — **strict single-session game login**) |

### What ezygame does NOT do

| Gap | Status |
|---|---|
| HTTP APIs for the MMORPG model (characters/guilds/items/quests/market) | ❌ — socket-lane only, by design: game servers use the SDK directly |
| Leaderboard calculation/aggregation schedule | ❓ — `select_expression` exists but no scheduler evidence; OQ candidate |
| Anti-cheat / server-authoritative validation | ❌ — nothing in schema or routes |
| Matchmaking | ❌ — rooms are manual/lobby-shaped, no matchmaking queues |
| The marketplace-advertised `socket-app` module | ❌ — artifact ships only web/admin/socket-plugin lanes; the `socket-app` lane in the marketplace listing does not materialize (carried from artifact analysis) |

---

## Complete endpoint inventory

**58 admin-lane routes** (runtime-extracted, deduped) + **7 web-lane routes**. Mount prefix: `/ezygame/api/v1/` — admin lane. **Web lane anomaly:** most web routes mount at root `/api/v1/` WITHOUT the `/ezygame` infix (only `/api/v1/ezygame/rooms` carries it) — a namespace-collision risk with other plugins.

### Admin API routes (36)

| Method+Path | Purpose |
|---|---|
| `POST /achievement-conditions/add` · `GET /achievement-conditions` · `PUT/DELETE /achievement-conditions/{id}` | achievement condition CRUD |
| `POST /achievements/add` · `GET /achievements` · `PUT/DELETE /achievements/{id}` | achievement CRUD |
| `POST /bots/create` | provision 1–100 bot user accounts (role `ezygame_bot`) |
| `POST /event-metrics/add` · `GET /event-metrics` · `PUT/DELETE /event-metrics/{id}` | event→metric binding CRUD |
| `POST /game-bundles/add` · `GET /game-bundles` · `DELETE /game-bundles/{id}` · `GET /game-bundles/{id}/download` · `PUT /game-bundles/{id}/status` | bundle CRUD + distribution + publish state |
| `POST /game-releases/add` · `GET /game-releases` · `DELETE /game-releases/{id}` · `GET /game-releases/{id}/download` · `PUT /game-releases/{id}/status` | release CRUD + distribution + publish state |
| `POST /games/add` · `GET /games` · `PUT/DELETE /games/{id}` · `GET /games/suggest` | game catalog CRUD + autocomplete |
| `POST /metrics/add` · `GET /metrics` · `PUT/DELETE /metrics/{id}` | metric CRUD (probed POST → 400 field-validation alive) |
| `GET /player-achievements` | player achievement monitoring (no write — granted by the system) |
| `GET /rooms` · `PUT /rooms/{id}/end` | room monitoring + force-end |
| `PUT /settings` | settings update |

### Admin UI pages (22 GET)

`/achievement-conditions[/add|/{id}/edit]` · `/achievements[/add|/{id}/edit]` · `/bots` · `/event-metrics[/add|/{id}/edit]` · `/game-bundles` · `/game-releases` · `/games[/add|/{id}|/{id}/edit]` · `/metrics[/add|/{id}/edit]` · `/player-achievements` · `/rooms` · `/settings` — 23 menu keys in menus.properties incl. `top.ezygame` (`fas fa-gamepad`)

### Web lane (7)

| Method+Path | Purpose |
|---|---|
| `GET /api/v1/game-bundles/manifest` | client bootstrap manifest (probed 400 `{"game":"required"}` — public, param-validating) |
| `GET /api/v1/game-bundles/latest` | latest bundle per game+platform |
| `GET /api/v1/game-bundles/{id}/download` | binary download |
| `GET /api/v1/game-releases/latest` · `GET /api/v1/game-releases/{gameName}/download` | release channel |
| `GET /api/v1/metrics/{id}/leaderboard` | leaderboard (probed 401 — user auth required) |
| `GET /api/v1/ezygame/rooms` | room browser (probed 401 — user auth required) |

---

## Entity model — 51 tables, 557 columns, with relationships

Extracted from sandbox `information_schema` (2026-11-30). All 51 tables physically exist. The model has **two distinct layers**:

### Layer 1 — platform/game management (exposed via HTTP)

- **`ezygame_games`** (9 cols) — `game_name` UNIQUE key, `creator_type/creator_id` polymorphic ownership (default `ezy_users`), `game_type` indexed, `status` default ACTIVATED.
- **`ezygame_metrics`** (13) — `name` UNIQUE; **`select_expression`/`update_expression` mediumtext with content-type columns (sql default)** — admin-authored computation. Note: the live column is `select_expression` (the CREATE script already uses the post-ALTER name — see the migration ordering issue below).
- **`ezygame_event_metrics`** (9) — `(game_event_name, metric_id→metrics, game_id→games)` + `change_expression` javascript — event-driven metric mutation rules.
- **`ezygame_player_metrics`** (9) — `(player_type/player_id, metric_id, game_id)` + `metric_value decimal(10,2)` — the leaderboard source table. `player_type` default `ezy_users` — polymorphic player identity keyed to platform users.
- **`ezygame_achievements`** (7) + **`ezygame_achievement_conditions`** (8) — conditions join achievement+metric+game with `threshold decimal(10,2)`.
- **`ezygame_player_achievements`** (9) — per-player grant with `claimed` flag.
- **`ezygame_rooms`** (15) — **`instance_id` indexed (logical FK → game-master-server instances)**, polymorphic owner, `room_password`, `max_players/player_count` live occupancy, `started_at/ended_at`.
- **`ezygame_game_bundles`** (12) — per-game-per-platform versioned artifacts: `format_version`, `checksum`, `file_size`.
- **`ezygame_game_releases`** (17) — release channels: `platform`+`architecture`, `version_code` monotonic, `min/max_format_version` compat window, **`force_update`**, `store_url` fallback.

### Layer 2 — MMORPG world model (socket-lane only, no HTTP exposure)

Silkroad-Online-shaped — job/trade-town economy, PK, fortress wars, academies. Every table carries `server_id` (multi-server worlds) and the platform-standard `status/created_at/updated_at`.

- **`ezygame_characters`** (71 cols!) — the player avatar: appearance (`model_id/chest/legs/shoes/weapon/scale`), progression (`level/exp/gold`, `strength/intellect/stat_points/skill_points`), position (`region_id` + xyz), **job/trade system** (`job_type/job_level/job_grade/invest_*`/`target_trade_town` — trading-run economy), **PK system** (`pk_points/pk_level/daily_pk/pk_decay_boost_until`), pets/rides (`active_pet_slot/ride_ref_id/ride_mounted`), academy honor, `honor_points`, arena prizes, inventory sizing, `rename_pending`, `delete_at` soft-delete.
- **`ezygame_game_accounts`** (13) — per-server account state: `premium_points` (cash currency!), `storage_gold/storage_size` (bank), `play_seconds`, cash-item sequencing. Plus `ezygame_game_account_cash_items` (10) + `ezygame_game_account_cash_logs` (10) — **cash-shop inventory + audit trail**; `ezygame_game_account_shared_storages` (7) — account-wide bank.
- **Guild system (8 tables)** — `ezygame_guilds` (18: `gp` guild points, notice, `war_compensation`, `storage_level`, `mercenary_mask`), `ezygame_guild_members` (16: `member_class`, `permission` bitmask, `fortress_role`, war stats), `ezygame_guild_wars` (14: guild-vs-guild with `points_a/points_b`, gold stakes, truce), `ezygame_guild_alliances` + `_members`, `ezygame_guild_gp_uses`, `ezygame_guild_logs`, `ezygame_guild_left_members` — full guild lifecycle audit.
- **`ezygame_fortresses`** (10) + **`ezygame_fortress_applications`** (7) — guild-owned territory with `owner_guild_id`, siege applications (`application_kind`) — **fortress-war endgame**.
- **`ezygame_academies`** (11) + **`ezygame_academy_members`** (10) — mentor/apprentice system (`join_level` recorded, character carries `academy_rating/graduates`).
- **Items (4 tables)** — `ezygame_items` (15: polymorphic `container_type/container_id` — INVENTORY default; `plus` upgrade level, `durability`, `socket_1/2/3` gem slots, `variance`), `ezygame_item_magic_options` (7), `ezygame_item_companions` (18: pet/mount entities with hunger/skills/expiry!), `ezygame_market_listings` (13: player-market with `price/deposit/commission`, `listing_state`, expiry — consignment-shaped).
- **Quests** — `ezygame_character_quests` (6) + `ezygame_character_quest_objectives` (7: per-objective `progress`) + `ezygame_character_completed_quests` (6).
- **Character social/utility** — `character_friends` + `_friend_groups` (custom groups), `character_blocks` (blocklist), `character_mails` (14: mail with `gold` attachment, expiry), `character_hotkeys` + `character_macros` + `character_macro_skills` (client UI config server-persisted), `character_locations` (waypoint/bookmark system), `character_skills/masteries/titles/recipes`, `character_arena_records` (W/D/L per arena type+rule), `character_attendances` (`month_key`+`day_flags` bitmask — daily-login calendar) + `_claims`, `character_achievement_states/progresses` (character-level achievements, parallel to player-level).

**Relationship style:** platform standard — no FK constraints, logical references by id. `player_type/player_id` polymorphism defaults to `ezy_users` throughout: a game player IS a platform user. `server_id` shards the world model (multi-server MMORPG topology), while `instance_id` on rooms ties sessions to game-master-server orchestration.

---

## Integration surfaces

- **Admin APIs:** complete inventory above — automation-complete for catalog management, metric/achievement authoring, room monitoring, bot provisioning.
- **Web APIs:** game-client-facing distribution (manifest/latest/download — the update-check flow) + leaderboard/rooms behind user auth.
- **Settings keys (verified):** `maxGameBundleFileSize` (1GB), `maxGameReleaseFileSize` (2GB).
- **Socket lane:** zone `game`; broker message handlers consume game-master-server directives (`SocketGameBotStart/Stop/PolicyMessageHandler`) — **the master server drives bot scaling into game servers through the broker**; `SocketEzyGameRoomCleanupService` reaps dead rooms; `SocketGameBotStatusReporter` reports back.
- **Events:** `GameEventUpdateMetricEventHandler` (SDK) — socket game events fire metric updates through the `change_expression` rules.

## Composable behaviors

- **Depends on** core user/role system (bots are `ezygame_bot`-role user accounts; players are `ezy_users`), media library (`icon_image_id` on metrics/achievements).
- **game-master-server ↔ ezygame:** master orchestrates server *instances*; ezygame rooms carry `instance_id` — a room lives ON an instance. Master's `target_bot_count` scaling consumes ezygame-provisioned bot accounts. Neither plugin declares a hard dependency on the other in module.properties — the coupling is data-level (`instance_id`) and broker-message-level, both soft.
- **Provides** the game catalog + player progression backbone for any game built on the platform; the web distribution endpoints make EzyPlatform a self-hosted alternative to Steam-style update channels for small games.
- **Marketplace-positioning note:** the MMORPG model is Silkroad-shaped because the ecosystem's flagship game (youngmonkeys' heritage) is an Silkroad-like MMORPG engine — this schema is production-proven design carried into the plugin, but only the management layer is currently wired to HTTP.

## Known gaps + open questions

- **⚠ Migration ordering defect (verified live):** on plugin activation (11:22:53 sandbox log), `AdminEzyGameMetricConfig` bean init ran `AdminEzyGameMetricService.saveMetricsFromProperties` — seeding preconfigured metrics into `ezygame_metrics` — BEFORE migrations had created the table → `Table 'ezyplatform.ezygame_metrics' doesn't exist` → **`skip configuration class ...AdminEzyGameMetricConfig` ERROR**: the seed never happened for that boot. 6 seconds later (11:22:59) migrations executed; `alter_tables_1.sql`'s `CHANGE COLUMN select_sql select_expression` then failed harmlessly (`Unknown column 'select_sql'` — the CREATE script already uses the new name, so net schema is correct). **Consequence: the first boot after install misses any property-seeded metrics; CRUD itself is unaffected (separate beans — all endpoints probed 200 in the same boot), but anything depending on seeded metric rows needs a restart.** Same immaturity class as task→ezyrating.
- **Web-lane route namespace anomaly:** 6 of 7 web routes mount at root `/api/v1/` without plugin infix (`/api/v1/game-bundles/...` vs `/api/v1/ezygame/rooms`) — inconsistent, collision-prone; whether intentional is an OQ candidate.
- **MMORPG model unreachable via HTTP** — by design (socket SDK), but means no admin tooling exists for world data (no character inspection, no guild management UI) despite admin lane shipping 350 pagination classes for these entities in the artifact. The pagination/repo layer is ready; controllers are not. OQ candidate: is admin world-management tooling on the roadmap?
- Leaderboard computation mechanics: `select_expression` execution schedule/trigger unverified — OQ candidate.
- Socket lane entirely unverified at runtime (socket server not running in sandbox): room lifecycle, bot assignment, broker message flow all artifact-only.
- `creator_type` polymorphism: which entity types besides `ezy_users` can own games — unverified.

## Evidence log — 2026-11-30

1. Route extraction: 58 admin + 7 web routes from live route registrations (listed in full above).
2. Schema extraction: 51 tables / 557 columns from sandbox `information_schema` — all physically present; `ezygame_metrics` row-count 0 but queryable.
3. Live probes (same boot as the config skip — proving CRUD is unaffected by it): 9/9 admin API list endpoints → 200 pagination envelopes; `POST /metrics/add` → 400 validation (write path alive); web `manifest/latest` → 400 param validation (public); `leaderboard`/`rooms` → 401 user-auth-gated.
4. Migration defect evidence: sandbox log 11:22:53 `Table 'ezyplatform.ezygame_metrics' doesn't exist` inside `AdminEzyGameMetricService.saveMetricsFromProperties` (Hibernate merge) + `skip configuration class org.youngmonkeys.ezygame.admin.config.AdminEzyGameMetricConfig` ERROR; 11:22:59 `Unknown column 'select_sql' in 'ezygame_metrics'` during `alter_tables_1.sql` — full timeline reconstructed above.
5. Bots page UI copy verified verbatim: bot role `ezygame_bot`, game-master assignment, 1–100 per request.
6. Settings page fields verified: `maxGameBundleFileSize=1GB`, `maxGameReleaseFileSize=2GB`.
7. Socket lanes artifact-inspected from installed plugin dirs in container: `zone.name=game`, `PluginEntryLoader` present; socket server process absent in sandbox (`ps` shows only AdminStartup + WebStartup).

[Back to the plugin index](README.md)
