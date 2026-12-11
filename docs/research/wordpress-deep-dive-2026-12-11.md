# Wordpress deep-dive — 0.1.4 — 2026-12-11

## Verdict

`wordpress` 0.1.4 is **not a turnkey WordPress migration**. It is a small admin migration control plane plus a public in-place media compatibility server. It can connect to a WordPress-shaped database and copy some published posts/users/terms/comments into EzyArticle/core tables, but controlled runtime evidence proves silent partial migration, content preservation of active HTML, post-term mapping loss, plaintext/page-source credential exposure, broken stock start UI, and public exposure through an arbitrary configured media root.

Use it only as reference implementation material. For a real migration, follow the official `ezyplatform-wordpress-migration` skill: inventory first, write a custom idempotent/resumable migration tool, dry-run, back up, transform content, copy media deliberately, compare browser output, and never write to the WordPress source.

Evidence class split:

- **Exact artifact:** module/route inventory, release deltas, control flow, entity mapping, credential custody, file-path construction, template method typo.
- **Runtime-confirmed:** correct/incorrect driver connect, credential rendering/storage booleans, no-op reconnect, stock `POSt` failure, migration row-loss with final `MIGRATED`, post-term link loss, active HTML preservation, restart idempotency for tested posts, public media serving/traversal/root exposure, cleanup.
- **Unresolved:** low-privilege admin authorization matrix, real-world large migrations, custom taxonomy/menu fidelity, rollback, normal-media event side effects, production network egress/SSRF policy.

Independent cross-check was requested but unavailable because child-session creation returned `out_of_quota`. This deep-dive does not claim independent verification.

## Exact artifact identity

Artifact `wordpress-0.1.4.zip`: SHA-256 `2cd8b1abefb2877e02129f7a75530a46fc1feff53d9c7ad39cceabf874417c8f`, 145,455 bytes, 30 entries. Admin and web modules are both package `org.youngmonkeys.wordpress`, version 0.1.4, dependency `ezyarticle`, Java 8. There are no plugin-owned SQL migration scripts.

Release archaeology:

| release transition | verified delta |
|---|---|
| 0.1.0 → 0.1.1 | admin status/display-order type fixes only |
| 0.1.1 → 0.1.2 | plugin class bytes unchanged; jwordpress jar version label changes but all 31 class entries have identical CRC/size |
| 0.1.2 → 0.1.3 | migration UI/manager pass richer migrator objects; no hardening |
| 0.1.3 → 0.1.4 | `WpPostTermMigrator` reuses existing `PostTerm` rows; package paths fixed and `info.properties` added; taxonomy lookup defect remains |

0.1.4 is therefore not a security hardening release. The web/sdk/jwordpress class bytes did not change from 0.1.3.

## What the plugin actually is

The admin lane exposes authenticated migration controls, settings, and a media download endpoint. The web lane exposes public media URLs. There is no socket app, no MCP surface, no plugin-owned table, no background scheduler beyond the single migration executor, and no automated backup/rollback.

The state model is settings-based:

- `wordpress_datasource_properties` — JDBC driver/url/username/password object;
- `wordpress_migration_state` — tables selected, per-migrator status, last migrated ids;
- `wordpress_upload_folder_path` — media root override.

Because state is only settings and target rows, there is no authoritative migration manifest, no per-row error table, no source snapshot, and no transaction boundary across tables.

## Route and authorization boundary

Migration API routes are authenticated and `devops`-gated. Settings mutation is authenticated and `settings_management`-gated. Admin media download is authenticated but not feature-gated. Public web media serving is unauthenticated.

The public runtime route inventory is larger than the old thin profile said: 14 mappings, split across `/public/media/...` and `/wp-content/uploads/...`, each supporting bare filenames through year/month/day/hour/minute/second paths.

The low-privilege matrix is still unresolved. Do not assume coarse feature names equal least privilege; test exact roles before deployment.

## Credential custody: runtime-confirmed sensitive

The artifact stores JDBC username/password in a settings object. Runtime boolean SQL checks confirmed exact URL/password containment without printing the values. The authenticated migration page rendered both the JDBC URL and stored password into page source.

Worse, reconnect while connected is not a revalidation. Runtime: a second connect using bogus database/password returned HTTP 204, while the stored setting still pointed at the original `wp_source`. Operators must explicitly disconnect/clear before correcting credentials. Even then, clear-settings alone is not a complete lifecycle control because artifact logic only closes the context in disconnect.

This design is dangerous for least-privilege source credentials: a read-only migration user can still be exposed to any operator who can open the migration page.

## Stock UI is broken; API can still run

The stock migration template uses exact mixed-case `POSt` for start. Runtime returned HTTP 501 for that method; corrected `POST` returned 204. A user clicking the stock UI may fail to start migration even though direct API calls work. This is a small bug with large operational consequences because it can push operators toward ad-hoc API/manual use.

## Migration execution semantics

The migrator manager uses one background thread. `restart` deletes state and starts again. There is no multi-table transaction and no rollback.

The decisive control flow is row-level `catch (Exception)` + continue, followed by batch `lastMigratedId` advancement. Runtime proved the consequence: duplicate fixture rows failed, but final state said every selected migrator was `MIGRATED`.

Runtime fixture outcomes:

| fixture | outcome |
|---|---|
| two users with same email | one imported; duplicate absent; users migrator still `MIGRATED` |
| two posts with same slug | one imported; duplicate absent; posts migrator still `MIGRATED` |
| approved comment on imported post | imported |
| category with `term_id != term_taxonomy_id` | category imported, but no post-term link |
| active `<script>` in content | preserved |

Thus the UI/state cannot be trusted as a completeness signal. A migration can “finish” while users/posts/relationships are missing. Operators need independent row counts, spot checks, browser comparison, and explicit error reconciliation.

## Entity mapping: corrections to earlier assumptions

### Users/admins

The plugin imports users into `ezy_users`. If `wp_users_to_ezy_admins` is selected, artifact control flow inserts essentially every non-federated WordPress user into `ezy_admins` without reading WordPress capabilities/roles from `wp_usermeta`. This contradicts the official migration skill's instruction to choose roles carefully and never make everyone an admin.

Even when password hashes are incompatible, creating admin rows is sensitive: password-reset or operator intervention may activate unintended privileged access. A real migration must filter roles explicitly and should normally import only selected staff as admins.

### Passwords

The plugin copies `user_pass` into target password fields and into `wpUserPassword` meta. It does not convert hashes or implement reset flow. `PasswordHasher` exists in `jwordpress` but is unused. WordPress phpass and modern pre-hashed bcrypt forms are not generally compatible with EzyPlatform login. Treat password migration as a reset-password workflow, not direct credential portability.

### Posts/content

Only published posts are selected. Raw `post_content` is saved. There is no implementation of the official skill's required transform chain: block rendering, wpautop, shortcode expansion/replacement, internal-link rewrite, media copy/rewrite, or user-approved sanitization. The only special cleaning is truncation at exact `<script id='globalsway'>`.

Runtime confirmed another normal `<script>` survived unchanged. Depending on theme rendering, this can become stored active-content execution downstream. Migration content must therefore be treated as untrusted input even if it came from the site owner.

### Terms/post terms

The post-term migrator uses `term_taxonomy_id` as if it were `wp_terms.term_id`, then resolves the target term by slug only; the failure mode is decisive whenever term_taxonomy_id != term_id. Runtime with `term_taxonomy_id=99` and `term_id=50` produced zero post-term links. This confirms the official skill's warning that the official plugin mapping is wrong whenever those ids differ.

Slug-only target lookup is additionally fragile when categories/tags/custom taxonomies share slugs. A correct migration must join through `wp_term_taxonomy` and key target lookup by both slug and term type or a stored migration map.

### Comments

The artifact does not filter approval/spam/trash status before copying comments and marks them accepted. A real migration must explicitly decide which source statuses are in scope and reconcile comment counts afterward.

### Menus/options/media

Menu migration exists but was not runtime-verified in this pass; hierarchy/order/custom-link fidelity remains unresolved. Options migration is only title/description. Media is not copied into the media library; files are served in place.

## Media boundary: compatibility server, not media migration

Runtime positive controls show both `/wp-content/uploads/...` and `/public/media/...` serve the same file. This can preserve old media URLs, but it means the old WordPress upload tree remains part of the runtime trust/deployment boundary.

Path segments containing `..` are rejected; literal and encoded traversal probes returned 400. However, the configured root itself is unconstrained. Runtime proved that setting the root to `/tmp` made a controlled canary publicly readable, and restoring the setting returned it to 404. Therefore the plugin has a **privileged-settings-to-public-file-disclosure boundary** and runtime proves arbitrary configured-root exposure. Any deployment must restrict who can mutate wordpress settings, validate the root outside the plugin, run the service with least filesystem privilege, and preferably copy media into a controlled media library instead of serving arbitrary source directories.

## Official skill alignment

The official migration skill does **not** endorse blindly running this plugin. It requires inventory, custom idempotent/resumable stages, dry-run, backup, media migration, content transform, redirects, browser comparison, and password reset handling. Its mapping reference explicitly warns that the official plugin uses `term_taxonomy_id` as a term id incorrectly.

This deep-dive confirms that warning and adds runtime evidence. The plugin can inform table/meta-key choices (`wpPostId`, `wpUserId`, `wpCommentId`, etc.), but the migration procedure must be independently engineered.

## Operational guidance if this plugin is evaluated in a test environment

1. Use a disposable copy of WordPress, never production; source DB user must be read-only and least-privilege.
2. Do not select `wp_users_to_ezy_admins` unless every selected source user is intentionally staff. Prefer custom role-aware migration.
3. Do not treat `MIGRATED` as success. Reconcile row counts and failed ids manually.
4. Expect to reset passwords; do not rely on copied hashes.
5. Transform content outside the plugin; treat raw content as active HTML.
6. Do not expose the original upload tree directly unless intentionally frozen, read-only, and minimally scoped.
7. Rotate any JDBC credentials used in tests after disconnecting and clearing plugin settings.
8. Verify redirects, menus, media, comments, authors, and browser rendering independently before considering migration complete.

## Sandbox cleanup status

The disposable sandbox was cleaned after probes: plugin directories removed, activation lists restored, fixture source database dropped, imported fixture rows/settings/media canaries deleted, and admin/web restarted healthy. No production state was touched.
