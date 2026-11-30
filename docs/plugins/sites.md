# sites

Server management and site configuration.

- **Marketplace version on core 1.6.1:** `0.0.4`.
- **Verified modules:** `admin-plugin`, `web-plugin`.
- **Installation:** Passed. See the environment and general limitations in the [test report](test-report.md).

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/sites` | `org.youngmonkeys.sites` | Not declared |
| `web-plugin` — `web/plugins/sites` | `org.youngmonkeys.sites` | Not declared |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**admin-plugin** — 17 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /servers` | `AdminSiteServerController` |
| `GET /settings` | `AdminSettingController` |
| `GET /api/v1/nodes/{nodeId}/servers/{serverType}/proxy` | `AdminApiSiteServerProxyController` |
| `GET /api/v1/servers` | `AdminApiSiteServerController` |
| `GET /api/v1/settings` | `AdminApiSettingController` |
| `GET /api/v1/socket-proxy/permissions` | `AdminApiSocketProxyPermissionController` |
| `POST /api/v1/nodes/{nodeId}/servers/{serverType}/proxy` | `AdminApiSiteServerProxyController` |
| `POST /api/v1/nodes/{nodeId}/socket-proxy` | `AdminApiSocketProxyController` |
| `POST /api/v1/servers/add` | `AdminApiSiteServerController` |
| `PUT /api/v1/nodes/{nodeId}/servers/{serverType}/proxy` | `AdminApiSiteServerProxyController` |
| `PUT /api/v1/servers/{id}` | `AdminApiSiteServerController` |
| `PUT /api/v1/settings` | `AdminApiSettingController` |
| `PUT /api/v1/settings/server-heartbeat/start` | `AdminApiSettingController` |
| `PUT /api/v1/settings/server-heartbeat/stop` | `AdminApiSettingController` |
| `PUT /api/v1/socket-proxy/permissions` | `AdminApiSocketProxyPermissionController` |
| `DELETE /api/v1/nodes/{nodeId}/servers/{serverType}/proxy` | `AdminApiSiteServerProxyController` |
| `DELETE /api/v1/servers/{id}` | `AdminApiSiteServerController` |

- **admin-plugin – Menus (final keys and paths in menus.properties):** `sites: /`, `servers: /servers`, `settings: /settings`.

- **admin-plugin – Template:** `sites/servers/list.html`, `sites/settings/index.html`.

- **admin-plugin – Static resources:** `sites/css/style.css`.

## Data and migrations

- **Table in the DDL package (1):** `sites_servers`.
- **Class with JPA Entity/MappedSuperclass (1):** `SiteServer`.
- **SQL admin-plugin (3 files):** `resources/scripts/scripts.sql`, `resources/scripts/alter_servers_node_statuses.sql`, `resources/scripts/alter_servers_public_host.sql`.

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `sites-admin-plugin-0.0.4.jar`, `sites-sdk-0.0.4.jar`; 71 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.sites.admin.appender`, `org.youngmonkeys.sites.admin.config`, `org.youngmonkeys.sites.admin.controller.api` (+26).
- **Other library JARs:** `ezyfox-server-java-client-1.3.2.jar`.
- **Controllers, services, and repositories (sample):** `AdminApiSettingController`, `AdminApiSiteServerController`, `AdminApiSiteServerProxyController`, `AdminApiSocketProxyController`, `AdminApiSocketProxyPermissionController`, `AdminPaginationSiteServerRepository`, `AdminPaginationSiteServerService`, `AdminSettingController`, `AdminSiteServerController`.
- **Potential extension points based on class names:** `AdminServerPropertiesUpdatedEventHandler`.

### web-plugin

- **JARs inspected:** `sites-sdk-0.0.4.jar`, `sites-web-plugin-0.0.4.jar`; 29 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.sites.constant`, `org.youngmonkeys.sites.converter`, `org.youngmonkeys.sites.entity` (+9).
- **Controllers, services, and repositories (sample):** `PaginationSiteServerRepository`, `PaginationSiteServerService`, `SiteServerRepository`, `SiteServerService`, `WebPaginationSiteServerRepository`, `WebPaginationSiteServerService`, `WebSiteServerRepository`, `WebSiteServerService`.

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

Sites 0.0.4 was statically inspected from its 1.6.1 Marketplace ZIP, which now ships a new `web-plugin` lane (29 classes, no HTTP endpoints) alongside the admin lane. The route observations below were recorded in the 1.5.9 sandbox run and carry forward: Admin `/sites/servers` and `/sites/settings` returned 200. No new site or host was created.

## Integration notes

See host configuration and multi-site operations. Keep deployment configuration separate from business authorization policy.

[Back to the plugin index](README.md)
