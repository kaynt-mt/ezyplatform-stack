# game-master-server

Game master and instance management.

- **Marketplace version on core 1.6.1:** `0.0.8`.
- **Verified modules:** `admin-plugin`, `web-plugin`, `socket-plugin`.
- **Installation:** Passed. See the environment and general limitations in the [test report](test-report.md).

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/game-master-server` | `org.youngmonkeys.game.master.server` | [sites](sites.md) |
| `web-plugin` — `web/plugins/game-master-server` | `org.youngmonkeys.game.master.server` | Not declared |
| `socket-plugin` — `socket/plugins/game-master-server` | `org.youngmonkeys.game.master.server.socket.plugin` | Not declared |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**admin-plugin** — 26 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /game-servers` | `AdminGameServersController` |
| `GET /game-servers/{id}` | `AdminGameServersController` |
| `GET /instances` | `AdminGameServerInstancesController` |
| `GET /settings` | `AdminSettingsController` |
| `GET /api/v1/game-server-instances` | `AdminApiGameServerInstanceController` |
| `GET /api/v1/game-server-instances/{id}` | `AdminApiGameServerInstanceController` |
| `GET /api/v1/game-server-instances/{id}/metadata` | `AdminApiGameServerInstanceController` |
| `POST /api/v1/game-server-instances` | `AdminApiGameServerInstanceController` |
| `POST /api/v1/game-server-instances/add` | `AdminApiGameServerInstanceController` |
| `POST /api/v1/game-servers/add` | `AdminApiGameServerController` |
| `POST /api/v1/settings` | `AdminApiSettingController` |
| `POST /api/v1/settings/broker-connection-settings` | `AdminApiSettingController` |
| `PUT /api/v1/game-server-instances/{id}` | `AdminApiGameServerInstanceController` |
| `PUT /api/v1/game-server-instances/{id}/heartbeat` | `AdminApiGameServerInstanceController` |
| `PUT /api/v1/game-server-instances/{id}/player-count` | `AdminApiGameServerInstanceController` |
| `PUT /api/v1/game-server-instances/{id}/status` | `AdminApiGameServerInstanceController` |
| `PUT /api/v1/game-server-instances/{id}/target-bot-count` | `AdminApiGameServerInstanceController` |
| `PUT /api/v1/game-servers/{id}` | `AdminApiGameServerController` |

**web-plugin** — 4 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /api/v1/game-master-server/game-server-instances` | `WebGameServerInstanceController` |
| `GET /api/v1/game-master-server/game-servers` | `WebGameServerController` |
| `GET /api/v1/game-master-server/game-servers/{id}/instances` | `WebGameServerController` |
| `GET /api/v1/game-master-server/validate-token` | `AuthenticationController` |

- **admin-plugin – Menus (final keys and paths in menus.properties):** `game_master_server: /game-master-server`, `game_servers: /game-master-server/game-servers`, `game_servers_details: ~/game-master-server/game-servers/{id}`, `instances: /game-master-server/instances`, `settings: /game-master-server/settings`.

- **admin-plugin – Template:** `game-master-server/fragments/save-game-server-instance-modal.html`, `game-master-server/fragments/save-game-server-modal.html`, `game-master-server/fragments/target-bot-count-modal.html`, `game-master-server/game-servers/bot/policy.html`, `game-master-server/game-servers/details.html`, `game-master-server/game-servers/instance/list.html`, `game-master-server/game-servers/list.html` (+2).

- **admin-plugin – Static resources:** `game-master-server/js/main.js`.

## Data and migrations

- **Table in the DDL package (2):** `game_master_server_instances`, `game_master_server_server_info`.
- **Class with JPA Entity/MappedSuperclass (2):** `GameMasterServerInstance`, `GameMasterServerServerInfo`.
- **SQL admin-plugin (6 files):** `resources/scripts/scripts.sql`, `resources/scripts/server_info.sql`, `resources/scripts/alter_instances.sql`, `resources/scripts/alter_instances_status.sql`, `resources/scripts/alter_tables_1.sql`, `resources/scripts/alter_tables_2.sql`.

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `game-master-server-admin-plugin-0.0.8.jar`, `game-master-server-sdk-0.0.8.jar`; 83 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.game.master.server.admin.config`, `org.youngmonkeys.game.master.server.admin.constant`, `org.youngmonkeys.game.master.server.admin.controller.api` (+20).
- **Other library JARs:** `ezyfox-server-java-client-1.3.2.jar`.
- **Controllers, services, and repositories (sample):** `AdminApiGameServerController`, `AdminApiGameServerInstanceController`, `AdminApiSettingController`, `AdminApiSocketInstanceController`, `AdminBrokerConnectionSuggestionService`, `AdminGameMasterServerBotService`, `AdminGameMasterServerBotValidator`, `AdminGameMasterServerInfoRepository`, `AdminGameMasterServerInfoService`.

### web-plugin

- **JARs inspected:** `game-master-server-sdk-0.0.8.jar`, `game-master-server-web-plugin-0.0.8.jar`; 53 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.game.master.server.constant`, `org.youngmonkeys.game.master.server.converter`, `org.youngmonkeys.game.master.server.entity` (+16).
- **Controllers, services, and repositories (sample):** `AuthenticationController`, `GameMasterServerInfoRepository`, `GameMasterServerInfoService`, `GameMasterServerInstanceRepository`, `GameMasterServerInstanceService`, `PaginationGameMasterServerInstanceRepository`, `PaginationGameMasterServerInstanceService`, `WebGameMasterServerInfoRepository`, `WebGameMasterServerInfoService`.
- **Potential extension points based on class names:** `AuthenticationInterceptor`, `WebEzyGameFetchInstanceInfoMapEventHandler`.

### socket-plugin

- **JARs inspected:** `game-master-server-sdk-0.0.8.jar`, `game-master-server-socket-plugin-0.0.8.jar`; 50 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.game.master.server.constant`, `org.youngmonkeys.game.master.server.converter`, `org.youngmonkeys.game.master.server.entity` (+13).
- **Controllers, services, and repositories (sample):** `GameMasterServerInfoRepository`, `GameMasterServerInfoService`, `GameMasterServerInstanceRepository`, `GameMasterServerInstanceService`, `PaginationGameMasterServerInstanceRepository`, `PaginationGameMasterServerInstanceService`, `SocketGameMasterBotService`, `SocketGameMasterBrokerController`, `SocketGameMasterInstanceStatusService`.
- **Configuration and permission classes (sample):** `SocketGameMasterBotConfig`, `SocketGameMasterInstanceHeartbeatConfig`.
- **Potential extension points based on class names:** `PluginEntryLoader`.
- **Zone / entry loader:** `game-master-server` / `org.youngmonkeys.game.master.server.socket.plugin.PluginEntryLoader`.
- **Controller, handler, event, and request classes (sample):** `SocketGameMasterBrokerController`, `SocketGameMasterServerUserLoginController`, `SocketGameMasterSubscriberAddedController`, `SocketGameMasterSubscriberRemovedController`.

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

Game Master Server 0.0.8 was statically inspected from its 1.6.1 Marketplace ZIP. The route observations below were recorded in the 1.5.9 sandbox run (against 0.0.7) and carry forward: Admin `/game-master-server/game-master-server` returned 200; the Web instances API returned 401 without a login. No game instance was started. Note that 0.0.8 reorganizes the module around game servers and game server instances and now declares a `sites` dependency in the admin lane, so the exact 1.5.9 paths may differ.

See module-loading and TCP port evidence in the [Socket checks](test-report.md#installable-packages-and-http-tests). Socket communication was not verified with a client.

## Integration notes

Use this as an example of orchestrating an external service. A 401 for an anonymous caller does not prove instance provisioning or Socket login works.

[Back to the plugin index](README.md)
