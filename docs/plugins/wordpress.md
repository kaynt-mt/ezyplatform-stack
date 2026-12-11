# wordpress

WordPress database import control plane plus public in-place media compatibility serving. **Runtime-corrected 2026-12-11:** this is not a turnkey WordPress migration and does not implement the official migration skill's required custom transform/backup/browser-comparison workflow.

- **Marketplace version analyzed:** `0.1.4` on core 1.6.3 evidence wave.
- **Method:** exact artifact decomposition + release diff 0.1.0→0.1.4 + disposable sandbox fixture controls.
- **Deep-dive:** [wordpress deep-dive](../research/wordpress-deep-dive-2026-12-11.md)
- **Cross-check status:** parent-only; independent child session blocked by `out_of_quota`.

## Corrected verdict

Useful as reference implementation material only. Runtime proves it can import some WordPress-shaped rows and serve media URLs, but it can finish as `MIGRATED` while rows are missing, preserves active HTML, loses post-term links when `term_taxonomy_id != term_id`, exposes source JDBC credentials to admin page readers, and can expose arbitrary readable filesystem roots publicly through settings.

For real migration, use the official `ezyplatform-wordpress-migration` workflow and treat this plugin as evidence for meta keys/table shape, not as the migration tool of record.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Connect to WordPress database | ⚠️ runtime partial | correct `org.mariadb.jdbc.Driver` connect returned 204; stock default `com.mysql.cj.jdbc.Driver` failed in this runtime |
| Migration control API | ⚠️ runtime partial | direct `POST` works; stock template uses `POSt` and returned 501 |
| Resumable migration state | ⚠️ partial | state exists and tested post restart did not duplicate, but row failures still advance final state |
| User/post/comment/term import | ⚠️ runtime partial | fixture imported one user/post/comment/category, while duplicate rows silently failed and post-term link was missing |
| Media URL compatibility | ✅ runtime | `/wp-content/uploads/...` and `/public/media/...` both served fixture file |
| Media migration into library | ❌ absent | media is served in place, not copied/imported |
| Content transform/sanitization | ❌ absent | only exact `<script id='globalsway'>` tail truncation; runtime script survived |
| API login | ❌ absent in 0.1.4 | marketplace claim unsupported; no login controller/route found |
| Backup/rollback | ❌ absent | no plugin rollback or backup implementation |

## Endpoint and route inventory

Admin migration API requires authentication + `devops`:

- `POST /wordpress/api/v1/connect-database`
- `PUT /wordpress/api/v1/disconnect-database`
- `DELETE /wordpress/api/v1/clear-database-information`
- `POST /wordpress/api/v1/start-data-migration`
- `PUT /wordpress/api/v1/stop-data-migration`
- `PUT /wordpress/api/v1/restart-data-migration`

Admin settings mutation requires authentication + `settings_management`: `PUT /wordpress/api/v1/settings`.

Admin media download is authenticated but not feature-gated. The web lane is **not** admin-only: `WebWpMediaController` exposes public/unauthenticated media serving across 14 route shapes: seven `/public/media/...` and seven `/wp-content/uploads/...`, from bare filename through year/month/day/hour/minute/second.

## Entity model and mapping corrections

The plugin owns no SQL tables. It stores state in `wordpress_datasource_properties`, `wordpress_migration_state`, and `wordpress_upload_folder_path`.

Critical mapping corrections:

1. `wp_users_to_ezy_admins` does not inspect WordPress capabilities/roles. If selected, essentially every non-federated imported user can become an `ezy_admins` row. Do not use it blindly.
2. Password hashes are copied into target password fields and `wpUserPassword` meta; `PasswordHasher` is unused and no reset workflow exists.
3. Raw `post_content` is copied without wpautop, block rendering, shortcode handling, link rewriting, or media migration.
4. Comments are imported without approval/spam/trash filtering and become accepted.
5. Post-term lookup uses `term_taxonomy_id` as a `wp_terms.term_id`; runtime produced zero post-term links when those ids differed.
6. Options migration covers only blog name/description, not general WordPress settings.

## Security and privacy boundaries

- Source JDBC credentials are stored in settings and rendered back into the authenticated migration page source.
- Reconnect while already connected is a no-op: bogus credentials can return 204 without revalidating or updating stored settings.
- The upload-folder setting can point at arbitrary readable local paths. Runtime confirmed a controlled `/tmp` canary became public; traversal segments themselves returned 400.
- Migration errors are logged but not surfaced in state/API. Final `MIGRATED` does not mean complete.
- Imported content remains active HTML and must be treated as untrusted downstream.
- Low-privilege admin feature matrix remains unresolved; do not assume least privilege from feature names alone.

## Operational guidance

1. Never run against production directly. Use a copied source database and a read-only least-privilege DB user.
2. Prefer a custom migration tool per the official migration skill; use this artifact only to understand meta keys and target shapes.
3. Do not select `wp_users_to_ezy_admins` unless every selected row is intentionally staff.
4. Reconcile row counts, relationships, media, menus, authors, comments, redirects, and browser rendering independently.
5. Rotate source credentials after testing; disconnect and clear settings before rotating or correcting values.
6. Treat the media server as a temporary compatibility layer, not a media migration or safe public file server.
7. Do not rely on copied password hashes; plan user password reset.

## Release delta 0.1.0 → 0.1.4

- 0.1.0→0.1.1: type fixes in admin status/post-term display order.
- 0.1.1→0.1.2: plugin class bytes unchanged; jwordpress label changes but class entries identical.
- 0.1.2→0.1.3: richer migration UI/migrator metadata.
- 0.1.3→0.1.4: existing post-term rows are reused before save; packaging fixed and `info.properties` added. No credential/content/mapping hardening.

## Evidence log — 2026-12-11

1. Exact artifact hashes and class-level release diffs recorded in [parent artifact matrix](../research/wordpress-parent-artifact-matrix-2026-12-11.json).
2. Correct MariaDB driver connect returned 204; wrong/default driver returned 400.
3. Migration page contained JDBC URL/password; settings object containment verified only by boolean SQL checks.
4. Bogus reconnect while connected returned 204 without updating the stored database.
5. Stock `POSt` returned 501; corrected `POST` returned 204.
6. Duplicate fixture rows failed but final migrator state was `MIGRATED`.
7. Active script survived migration; post-term link count was zero for taxonomy-id mismatch fixture.
8. Media traversal probes returned 400; configured `/tmp` canary returned 200 then 404 after restore.
9. Sandbox cleanup removed plugin/files/settings/fixture rows/database and restarted healthy.
10. Independent cross-check unavailable because child session creation returned `out_of_quota`.

[Back to the plugin index](README.md)
