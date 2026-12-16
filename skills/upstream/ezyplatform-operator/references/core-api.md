# Core admin API (EzyPlatform platform)

All under `/api/v1` of the admin site, `Authorization: Bearer <ezylogin token>` (handled by `ezylogin.py call`). Confirm with `ezyops.py features --grep <word>`: the site's own list is the truth for its version.

| Area | Endpoints |
|---|---|
| Me | `GET /admins/me`, `GET /admins/me/roles`, `GET /admins/me/permissions` (`superAdmin`, `features`) |
| Platform | `GET /platform/version` (`currentVersion`, `latestVersion`, `javaVersion`), `GET /targets/status`, `POST /start`, `/stop`, `/restart`, `/enable`, `/disable` (target admin/web/socket: ask first, restarts drop users) |
| Modules | `GET /modules?target=admin|web|socket&active=true|false`, `GET /modules/{moduleType}/{moduleName}`, `GET /projects/version-status`, `GET /projects/check-dependencies`, `POST /projects/{name}/{version}/install?marketUrl=`, `POST /projects/{name}/activate`, `/deactivate`, `DELETE /projects/{name}` |
| Market (proxy) | `GET /market-urls`, `GET /released-projects?marketUrl=&keyword=&moduleType=`, `GET /released-projects/{name}?marketUrl=` |
| Admins | `GET /admins?keyword=`, `POST /admins/add`, `PUT /admins/{username}`, `PUT /admins/{username}/roles`, `PUT /admins/{username}/activate|archive|block`, `POST /admins/{username}/request-reset-password`, `DELETE /admins/{username}` |
| Admin roles | `GET /admin/role-names`, `POST /admin/role-names/add`, `GET /admin/roles`, `GET /admin/roles/{roleName}/members`, `POST /admin/roles/add`, `DELETE /admin/roles/{roleId}/{adminId}`, `GET /admin/features`, `GET /admin/roles/{roleId}/features`, `POST /admin/roles/{roleId}/features/save` |
| Users | `GET /users?keyword=`, `GET /users-by-ids?ids=`, `POST /users/add` (roles are not read here: assign them with the user roles API), `POST /users/add-many`, `PUT /users/{username}`, `PUT /users/{username}/activate` |
| User roles | `GET /user/roles?keyword=`, `GET /user/roles/{roleName}/members`, `POST /user/roles/add` (`roleId`, `userId`), `DELETE /user/roles/{roleId}/{userId}` |
| Settings | `GET /settings?keyword=`, `GET /settings/names/{name}`, `PUT /settings/{name}/update`, `POST /settings/add` (plugins usually have their own `/<plugin>/api/v1/settings`) |
| Media | `POST /media/add` (multipart, `ezylogin.py upload`), served at `<web>/api/v1/media/<name>` |
| Search | `GET /search?keyword=` (admin global search) |
| Activities | admin activity history (`AdminApiAdminActivitiesController`): check who changed what before and after an operation |

Plugin APIs: `/<plugin module name>/api/v1/...` (e.g. `/ezyarticle/api/v1/posts/add` with `SavePostRequest`). Web APIs of the public site have no prefix (`<web>/api/v1/...`) and use a web (user) token, not the admin one.
