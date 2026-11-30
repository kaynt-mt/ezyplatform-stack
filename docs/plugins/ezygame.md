# ezygame

Metrics, events, achievements, game accounts, guilds, and a Socket module.

- **Marketplace version on core 1.6.1:** `0.1.1`.
- **Verified modules:** `admin-plugin`, `web-plugin`, `socket-plugin`.
- **Installation:** Passed. See the environment and general limitations in the [test report](test-report.md).

> **Marketplace metadata note:** the marketplace listing for `0.1.1` advertises a `socket-app` module type, but the shipped ZIP contains no `socket/apps/` lane — only `web/`, `admin/`, and `socket/` with `type=socket-plugin` in its `module.properties`. The verified module list above reflects the artifact, not the marketplace label. Pinning `socket-app` would fail installation because that lane never materializes.

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/ezygame` | `org.youngmonkeys.ezygame` | Not declared |
| `web-plugin` — `web/plugins/ezygame` | `org.youngmonkeys.ezygame` | Not declared |
| `socket-plugin` — `socket/plugins/ezygame` | `org.youngmonkeys.ezygame.socket.plugin` | Not declared |

## HTTP, UI, and resources

The plugin does **not** use Spring MVC. It uses the **ezyhttp** framework: `@com.tvd12.ezyhttp.server.core.annotation.Controller` at the class level (base path in `value`) with `@DoGet`/`@DoPost`/`@DoPut`/`@DoDelete` at the method level, plus `@Api`, `@Authenticated`, `@Async`, and `@EzyFeature("game_management")`. The paths below were extracted exactly from the class-file constant pool; mount prefixes and access permissions may differ by lane. The URLs that were actually called are listed in the testing section.

**admin-plugin** — 22 controllers (11 API + 11 view), 58 endpoints. Representative sample of API endpoints (base `/api/v1`):

| Annotation HTTP | Class |
|---|---|
| `GET /api/v1/metrics` | `AdminApiEzyGameMetricController` |
| `POST /api/v1/metrics/add` | `AdminApiEzyGameMetricController` |
| `PUT /api/v1/metrics/{id}` | `AdminApiEzyGameMetricController` |
| `GET /api/v1/achievements` | `AdminApiEzyGameAchievementController` |
| `DELETE /api/v1/achievements/{id}` | `AdminApiEzyGameAchievementController` |
| `GET /api/v1/event-metrics` | `AdminApiEzyGameEventMetricController` |
| `GET /api/v1/player-achievements` | `AdminApiEzyGamePlayerAchievementController` |
| `GET /api/v1/achievement-conditions` | `AdminApiEzyGameAchievementConditionController` |
| `POST /api/v1/bots/create` | `AdminApiEzyGameBotController` |
| `GET /api/v1/game-bundles` | `AdminApiEzyGameBundleController` |
| `DELETE /api/v1/game-bundles/{id}` | `AdminApiEzyGameBundleController` |
| `GET /api/v1/games` | `AdminApiEzyGameGameController` |
| `GET /api/v1/games/suggest` | `AdminApiEzyGameGameController` |
| `GET /api/v1/game-releases` | `AdminApiEzyGameReleaseController` |
| `GET /api/v1/rooms` | `AdminApiEzyGameRoomController` |
| `PUT /api/v1/rooms/{id}/end` | `AdminApiEzyGameRoomController` |
| `PUT /api/v1/settings` | `AdminApiEzyGameSettingController` |

The 11 view controllers (`Admin*` non-Api classes, 31 endpoints, all GET pages) have no class-level base path and serve CRUD pages such as `/games`, `/games/add`, `/games/{id}/edit`, `/metrics`, `/settings`.

**web-plugin** — 4 controllers, 7 endpoints, all `@Api` under base `/api/v1/ezygame`:

| Annotation HTTP | Class |
|---|---|
| `GET /api/v1/ezygame/game-bundles/manifest` | `WebApiEzyGameBundleController` |
| `GET /api/v1/ezygame/game-bundles/latest` | `WebApiEzyGameBundleController` |
| `GET /api/v1/ezygame/game-bundles/{id}/download` | `WebApiEzyGameBundleController` |
| `GET /api/v1/ezygame/metrics/{id}/leaderboard` | `WebApiEzyGameMetricController` |
| `GET /api/v1/ezygame/game-releases/latest` | `WebApiEzyGameReleaseController` |
| `GET /api/v1/ezygame/game-releases/{gameName}/download` | `WebApiEzyGameReleaseController` |
| `GET /api/v1/ezygame/rooms` | `WebApiEzyGameRoomController` |

**socket-plugin** — no HTTP controllers. `SocketBrokerMessageController` is an ezyfox event handler (`@EzyEventHandler(event = "BROKER_MESSAGE")`), not an HTTP endpoint.

- **admin-plugin – Menus (23 keys in menus.properties):** `top.ezygame` (`/`; `fas fa-gamepad`), `.games`, `.games_add`, `.games_details`, `.games_edit`, `.game_bundles`, `.game_releases`, `.rooms`, `.bots`, `.metrics`, `.metrics_add`, `.metrics_edit`, `.event_metrics`, `.event_metrics_add`, `.event_metrics_edit`, `.achievements`, `.achievements_add`, `.achievements_edit`, `.achievement_conditions`, `.achievement_conditions_add`, `.achievement_conditions_edit`, `.player_achievements`, `.settings`.

- **admin-plugin – Templates (32 files under resources/templates/ezygame/):** CRUD page sets per feature (list/add/edit/scripts). Sample: `achievement-condition/list.html`, `achievement/add.html`, `bot/index.html`, `event-metric/edit.html`, `game-bundle/list.html`, `game/details.html`, `metric/scripts.html`, `player-achievement/list.html`, `room/list.html`, `setting/index.html` (+22).

## Data and migrations

- **Tables in the DDL packaging (51, unchanged from 0.1.0):** `ezygame_academies`, `ezygame_academy_members`, `ezygame_achievement_conditions`, `ezygame_achievements`, `ezygame_character_achievement_progresses`, `ezygame_character_achievement_states`, `ezygame_character_arena_records`, `ezygame_character_attendance_claims`, `ezygame_character_attendances`, `ezygame_character_blocks`, `ezygame_character_completed_quests`, `ezygame_character_friend_groups`, `ezygame_character_friends`, `ezygame_character_hotkeys`, `ezygame_character_locations`, `ezygame_character_macro_skills`, `ezygame_character_macros`, `ezygame_character_mails`, `ezygame_character_masteries`, `ezygame_character_quest_objectives`, `ezygame_character_quests`, `ezygame_character_recipes`, `ezygame_character_skills`, `ezygame_character_titles`, `ezygame_characters`, `ezygame_event_metrics`, `ezygame_fortress_applications`, `ezygame_fortresses`, `ezygame_game_account_cash_items`, `ezygame_game_account_cash_logs`, `ezygame_game_account_shared_storages`, `ezygame_game_accounts`, `ezygame_game_bundles`, `ezygame_game_releases`, `ezygame_games`, `ezygame_guild_alliance_members`, `ezygame_guild_alliances`, `ezygame_guild_gp_uses`, `ezygame_guild_left_members`, `ezygame_guild_logs`, `ezygame_guild_members`, `ezygame_guild_wars`, `ezygame_guilds`, `ezygame_item_companions`, `ezygame_item_magic_options`, `ezygame_items`, `ezygame_market_listings`, `ezygame_metrics`, `ezygame_player_achievements`, `ezygame_player_metrics`, `ezygame_rooms`.
- **SQL admin-plugin (48 files):** 46 files create one table each; `scripts.sql` creates the 6 metric/achievement tables; `alter_tables_1.sql` creates none — it is an ALTER-only migration with 22 ALTER statements across 8 tables (renaming `select_sql` to `select_expression`, adding `*_content_type` columns, etc.). Since 0.1.0 also had 51 tables, the schema evolves in place through ALTERs rather than new tables.

## JARs, configuration, and extension points

The SDK jar (`ezygame-sdk-0.1.1.jar`) is byte-identical across all three lanes (same SHA-256, 792,982 bytes). Counts below are top-level classes after deduplicating by package and class name within the lane, excluding inner classes. All three lanes grew versus 0.1.0.

### admin-plugin

- **JARs inspected:** `ezygame-admin-plugin-0.1.1.jar`, `ezygame-sdk-0.1.1.jar`; 975 top-level classes after deduplicating by package and class name within the lane (0.1.0: 953; +22).
- **Notable packages:** `org.youngmonkeys.ezygame.pagination` (350), `org.youngmonkeys.ezygame.repo` (104), `org.youngmonkeys.ezygame.admin.repo` (102), `org.youngmonkeys.ezygame.model` (62), `org.youngmonkeys.ezygame.service` (62), `org.youngmonkeys.ezygame.admin.service` (61) (+25 smaller).
- **Counts:** 206 Repository, 132 Service, 22 Controller.
- **Controllers, services, and repositories (sample):** `AdminApiEzyGameGameController`, `AdminApiEzyGameMetricController`, `AdminEzyGameGameController`, `AdminEzyGameAchievementConditionControllerService`, `AdminEzyGameAchievementControllerService`, `AdminEzyGameBundleControllerService`, `AdminEzyGameAcademyRepository`, `AdminEzyGameAccountCashItemRepository`, `AdminEzyGameAcademyMemberRepository`.
- **Configuration and permission classes (sample):** `AdminEzyGameBotConfig`, `AdminEzyGameMetricConfig`.
- **Potential extension points based on class names:** `BrokerMessageDataHandler`, `GameEventUpdateMetricEventHandler`.

### web-plugin

- **JARs inspected:** `ezygame-sdk-0.1.1.jar`, `ezygame-web-plugin-0.1.1.jar`; 863 top-level classes after deduplicating by package and class name within the lane (0.1.0: 851; +12).
- **Notable packages:** `org.youngmonkeys.ezygame.pagination` (350), `org.youngmonkeys.ezygame.repo` (104), `org.youngmonkeys.ezygame.model` (62), `org.youngmonkeys.ezygame.service` (62), `org.youngmonkeys.ezygame.web.repo` (54), `org.youngmonkeys.ezygame.web.service` (53) (+21 smaller).
- **Counts:** 158 Repository, 120 Service, 4 Controller.
- **Controllers, services, and repositories (sample):** `WebApiEzyGameBundleController`, `WebApiEzyGameMetricController`, `WebApiEzyGameRoomController`, `EzyGameAchievementConditionService`, `EzyGameAchievementService`, `EzyGameBundleService`, `EzyGameAcademyRepository`, `EzyGameAccountCashItemRepository`, `EzyGameAcademyMemberRepository`.
- **Potential extension points based on class names:** `BrokerMessageDataHandler`, `GameEventUpdateMetricEventHandler` (both live in the shared SDK).

### socket-plugin

- **JARs inspected:** `ezygame-sdk-0.1.1.jar`, `ezygame-socket-plugin-0.1.1.jar`; 711 top-level classes after deduplicating by package and class name within the lane (0.1.0: 698; +13).
- **Notable packages:** `org.youngmonkeys.ezygame.pagination` (350), `org.youngmonkeys.ezygame.repo` (104), `org.youngmonkeys.ezygame.model` (62), `org.youngmonkeys.ezygame.service` (62), `org.youngmonkeys.ezygame.socket.plugin.service` (12) (+21 smaller).
- **Counts:** 112 Repository, 73 Service, 1 Controller (the broker-message event handler).
- **Controllers, services, and repositories (sample):** `SocketBrokerMessageController`, `SocketEzyGameAchievementService`, `SocketEzyGameBundleService`, `SocketEzyGameRoomService`, `SocketEzyGameRoomCleanupService`, `SocketGameBotStatusReporter`, `EzyGameAcademyRepository`, `EzyGameAccountCashItemRepository`, `EzyGameAcademyMemberRepository`.
- **Configuration and permission classes (sample):** `SocketEzyGameMessageClientConfig`, `SocketEzyGameRoomConfig`, `SocketGameBotConfig`.
- **Potential extension points based on class names:** `PluginEntryLoader`.
- **Entry loader:** `org.youngmonkeys.ezygame.socket.plugin.PluginEntryLoader` (confirmed present in the jar; matches `entry_loader` in `socket/plugins/ezygame/module.properties`, with `zone.name=game`).
- **Controller, handler, event, and request classes (sample):** `BrokerMessageDataHandler`, `GameEventUpdateMetricEventHandler`, `SocketGameBotPolicyMessageHandler`, `SocketGameBotStartMessageHandler`, `SocketGameBotStopMessageHandler`.

No class named `*Listener` exists in any lane, and no permission classes were found anywhere (permissions are not modeled as classes). Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

The `0.1.1` ZIP matches `scripts/plugin-versions.tsv` and was statically inspected on core 1.6.1 artifacts. Version `0.1.1` grows every lane (admin +22, web +12, socket +13 top-level classes) while keeping the schema at the same 51 tables — the schema evolution ships as an ALTER-only migration (`alter_tables_1.sql`) rather than new tables. The marketplace listing also newly advertises a `socket-app` module type that the artifact does not contain. The following observations are carried forward from the 1.5.9 sandbox run (version 0.0.8) and were not re-run on 1.6.1: Admin `/ezygame/metrics` returned 200.

See module-loading and TCP port evidence in the [Socket checks](test-report.md#installable-packages-and-http-tests). Socket communication was not verified with a client.

## Integration notes

Keep derived metrics separate from the primary operation. Check the actual module types in the shipped artifact, not just the Marketplace labels — for `0.1.1` the listing claims a `socket-app` lane that the ZIP does not ship.

[Back to the plugin index](README.md)
