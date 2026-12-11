# Wordpress 0.1.4 parent artifact cross-check — 2026-12-11

Status: **DONE_WITH_CONCERNS (parent-only)**.

Evidence class: **exact artifact**. Independent child cross-check was requested but could not start because child-session creation returned `out_of_quota`; therefore this file is a parent cross-check, not independent verification.

## Artifact inventory

The marketplace artifact `wordpress-0.1.4.zip` is 145,455 bytes, SHA-256 `2cd8b1abefb2877e02129f7a75530a46fc1feff53d9c7ad39cceabf874417c8f`, with 30 zip entries. It contains one admin module and one web module, both Java 8 plugins for package `org.youngmonkeys.wordpress`, both depending on `ezyarticle`.

| component | SHA-256 | size | decompiled Java files |
|---|---:|---:|---:|
| `wordpress-admin-plugin-0.1.4.jar` | `8c918da38dcac1ab26941cbfbf23055de28ca86f7246ffab0e4e164d1755fecc` | 71,873 | 34 |
| `wordpress-web-plugin-0.1.4.jar` | `eaf5208e92a94497a556c8c4822922595ab3283bc439d556f80f1fb8706a50a5` | 5,620 | 2 |
| `wordpress-sdk-0.1.4.jar` | `abb641d1aa3cb6aee82a5d31733e2627e93c0ab0fe587cdc2655e84c554eac72` | 3,996 | 2 |
| `jwordpress-1.0.5.jar` | `b446d5d82ca3950cfb3266f4f9484b5c2ab05596b898ad236288bba697cd8716` | 36,272 | 31 |

The sdk and jwordpress jars are byte-identical in the admin and web lanes. The plugin ships no SQL migration scripts of its own; state is held in settings.

Marketplace metadata says price 0, latest version 0.1.4, Java 1.8, module types `web-plugin` and `admin-plugin`, module ids 3190/3189, category Utilities, tags `migration, wordpress`. Its description claims database connection/sync tools, media API, and **API login**. The 0.1.4 artifact contains no login controller or login route. `PasswordHasher` exists in `jwordpress`, but no class in the admin/web/sdk plugin jars references it, so the marketplace “API login” wording is unsupported by this artifact.

## Release delta 0.1.0 → 0.1.4

All five release zips were downloaded and compared byte-for-byte by entry CRC/size and then by class CRC inside jars.

| transition | exact class/resource delta | consequence |
|---|---|---|
| 0.1.0 → 0.1.1 | only `WpAdminMigrator.class` and `WpPostTermMigrator.class` changed in the admin jar; web/sdk class bytes unchanged | admin status is stored through `String.valueOf(...)`; post-term display order uses a `long`; no security/mapping hardening |
| 0.1.1 → 0.1.2 | plugin class bytes unchanged; `jwordpress-1.0.4.jar` replaced by `jwordpress-1.0.5.jar`, but all 31 class entries have identical CRC/size | effectively packaging/dependency metadata only; no behavior fix evidenced in class bytes |
| 0.1.2 → 0.1.3 | `MigrationController` passes full migrator objects instead of names; manager exposes unmodifiable migrator list; migration template grows from 11,716 to 13,836 bytes | richer migration UI/status display; no security/mapping hardening |
| 0.1.3 → 0.1.4 | only `WpPostTermMigrator.class` changed among plugin classes; it now reuses an existing `PostTerm` row before saving; zip paths changed from leading-slash entries to relative entries; `wordpress/info.properties` added | duplicate post-term insert pressure reduced, but the `term_taxonomy_id`/`term_id` confusion remains |

Important negative release result: 0.1.4 is **not** a security or correctness hardening release for credential custody, content sanitization, migration failure reporting, source role handling, comment filtering, media-root validation, or post-term mapping. The web/sdk/jwordpress class bytes are unchanged from 0.1.3 to 0.1.4.

## Route and authorization inventory

Admin migration API controller is authenticated and feature-gated by `devops`:

- `POST /wordpress/api/v1/connect-database`
- `PUT /wordpress/api/v1/disconnect-database`
- `DELETE /wordpress/api/v1/clear-database-information`
- `POST /wordpress/api/v1/start-data-migration`
- `PUT /wordpress/api/v1/stop-data-migration`
- `PUT /wordpress/api/v1/restart-data-migration`

Settings API is authenticated and feature-gated by `settings_management`: `PUT /wordpress/api/v1/settings`.

Admin views are feature-gated separately: `/` by `wordpress`, `/migration` by `devops`, `/settings` by `settings_management`. The admin media controller is authenticated but has **no feature gate**. The web media controller is public and unauthenticated. Runtime logs confirmed 14 public mappings: seven `/public/media/...` shapes and seven `/wp-content/uploads/...` shapes from bare filename through year/month/day/hour/minute/second segments.

## Credential custody and connection lifecycle

`POST connect-database` builds a Java `Properties` object with `driverClassName`, `jdbcUrl`, `username`, and `password`, creates a database context, then stores that object in setting `wordpress_datasource_properties`. The write happens only inside `if (!wpDatabaseContext.isConnected())`. Consequently a second connect while connected is a no-op rather than a credential update or revalidation.

The migration template renders the stored JDBC URL, username, and password back into the authenticated page. The password line uses the stored password if present. Therefore any admin who can render the migration page can recover the source database password from page source. This is artifact-level evidence; the runtime cross-check confirms it.

`clear-database-information` removes settings but does not close or replace the in-memory connected context; `disconnect-database` is the only explicit lifecycle operation that closes the context. Correct operation therefore requires disconnecting before rotating or correcting credentials.

## Migration engine semantics

The manager lazy-loads migration state from `wordpress_migration_state`, uses a single-thread executor, and starts only when status is `PENDING`. `restart` deletes state, resets memory, emits a restart event, and calls start. There is no transaction across tables and no rollback/backup implementation in the plugin.

The decisive failure semantics are in the generic migrator: for each row it catches `Exception`, logs it, and continues. After a batch, it still updates `lastMigratedId` to the last row in the batch. Event handlers persist status per migrator. Thus row-level failure can coexist with a final `MIGRATED` state. This is not inference from logs alone; it is direct control flow in the artifact.

The source database is read-only in the plugin implementation. No delete/update/write to WordPress source tables was found.

## Entity mapping corrections

The artifact contradicts the official migration skill in several important ways:

1. **Users and admins.** `wp_users` is imported to `ezy_users`; selecting `wp_users_to_ezy_admins` inserts essentially the same non-federated users into `ezy_admins` without reading `wp_usermeta` capabilities/roles. The official migration skill explicitly warns to choose roles and “never make everyone an admin.” Artifact behavior does not implement that warning.
2. **Passwords.** Password hashes are copied into both the target password field and `wpUserPassword` meta. `PasswordHasher` is unused. There is no conversion or reset flow in the plugin.
3. **Posts.** Only source rows with `post_status='publish'` are selected, but no WordPress content transform is performed: no block rendering, wpautop, shortcode handling, internal-link rewrite, or media copy/rewrite. Raw content is saved.
4. **Comments.** Source comments are not filtered by approval/trash/spam status and are imported as `ACCEPTED`.
5. **Terms.** The plugin maps terms/taxonomies into categories/tags/menus, but post-term migration queries `wp_terms` by `term_taxonomy_id` rather than joining through `wp_term_taxonomy.term_id`. It then resolves the target term by slug only, without term type. The official migration skill already documents this exact defect as wrong whenever `term_taxonomy_id != term_id`.
6. **Options.** Only `blogname` and `blogdescription` are imported into site title/description. This is not a general settings migration.
7. **Media.** Media rows are not migrated into the EzyPlatform media library. Files are served in place from the configured upload folder.

## Content sanitization and active HTML

`WpDirtyPostMigrator` does only one transformation: if content contains the exact literal `<script id='globalsway'>`, it truncates content from that point. There is no HTML sanitizer. Other script tags, event attributes, iframes, forms, and active content survive unchanged. This matches the official skill warning that a real migration needs its own content transform; the plugin does not provide it.

## Media serving and filesystem boundary

Both admin and web media controllers resolve paths with:

`Paths.get(uploadFolderSupplier.get().toString(), paths)`

They reject any segment containing `..`, but do not constrain the configured upload root itself. The settings service falls back to `<platform-upload>/wordpress` when the setting is blank, yet accepts any absolute or relative path when set. Therefore the traversal segment control is positive but incomplete: a privileged settings writer can expose arbitrary readable local files publicly by pointing the root at another directory. This is artifact-level evidence; runtime confirms the exposure with a controlled `/tmp` canary.

## Stock UI defect

The stock migration template sends the start action with exact method string `POSt`, not `POST`. The runtime returned HTTP 501 for `POSt` and 204 for `POST`. This means the stock browser migration start path is broken in the tested runtime even though direct API use can start migration.

## Integration boundaries

The plugin depends on `ezyarticle` for posts/terms/comments/menus/links and core services for users/admins/settings/media. It does not create its own database tables. It registers media-file-path and migration lifecycle event handlers. The exact effect of `WpGetMediaFilePathEventHandler` on unrelated normal media resolution remains unresolved because core dispatch ordering/selection was not conclusively established in this pass; do not assume it is harmless.

## Artifact verdict

Wordpress 0.1.4 is a small migration control plane plus public media compatibility server, not a complete or production-safe WordPress migration. Its artifact shows useful low-level building blocks, but the decisive semantics conflict with the official migration skill: no role-aware admin selection, no comment filtering, no content transform, no media copy, no rollback, no failure surfacing, weak credential custody, and incorrect post-term lookup. Treat it as reference implementation material only, not as a turnkey migration tool.
