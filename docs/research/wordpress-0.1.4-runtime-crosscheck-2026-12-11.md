# Wordpress 0.1.4 runtime cross-check — 2026-12-11

Status: **DONE_WITH_CONCERNS (parent-only)**.

Evidence class: **controlled disposable-sandbox runtime**. Independent child cross-check was requested but could not start because child-session creation returned `out_of_quota`; this is parent runtime evidence, not independent verification.

All probes used a disposable full-install sandbox and a synthetic MySQL source database named `wp_source`. The fixture rows were fake/non-secret. No production system, real WordPress site, real credential, real personal data, or write to the WordPress source database was used. Password/hash-shaped values and database secrets were not republished; SQL checks used boolean comparisons or non-secret columns.

## Installation and cleanup controls

The extracted 0.1.4 admin/web plugin payload was copied into the sandbox plugin directories and activated in both plugin lists. Admin and web restarted healthy. Web startup logs showed 14 distinct public media mappings rather than the older thin profile's 10-route claim: seven `/public/media/...` mappings and seven `/wp-content/uploads/...` mappings.

After probes, the plugin directories were removed, original plugin lists restored, `wp_source` dropped, imported fixture rows/settings/media canaries deleted, and admin/web restarted. Post-cleanup checks found zero wordpress settings rows, zero imported fixture users, zero imported fixture posts, and no wordpress plugin directories.

## Connection positive and negative controls

| control | observed result | verdict |
|---|---|---|
| connect using `org.mariadb.jdbc.Driver` and `jdbc:mariadb://mysql:3306/wp_source` | HTTP 204 | correct driver connects |
| connect using the stock/default `com.mysql.cj.jdbc.Driver` in this runtime | HTTP 400 `connection_failed_please_check_your_connection_information` | stock default is incompatible with the runtime classpath, which has MariaDB driver |
| authenticated migration page after successful connect | page source contained the JDBC URL and the stored datasource password value | credential disclosure confirmed |
| stored settings object after connect | SQL boolean comparison confirmed exact JDBC URL and password containment without printing either value | plaintext object custody confirmed |
| second connect with bogus database/password while already connected | HTTP 204; stored setting still pointed at `wp_source`, not the bogus database | connect is a no-op while connected; no revalidation/update |

This runtime confirms the artifact lifecycle: correcting credentials requires explicit disconnect/clear/reconnect, not simply posting connect again.

## Stock UI start-method defect

A browser-equivalent request using the stock template's exact method string `POSt` returned HTTP 501. The corrected method `POST` returned HTTP 204 for the same start-data-migration endpoint. The stock migration UI start action is therefore broken in this runtime, while direct API use can start migration.

## Migration correctness controls

The fixture intentionally contained duplicate target keys and a taxonomy mismatch:

- two source users with the same email and different hash-like password strings;
- two published source posts with the same slug;
- one category whose `term_id` was 50 while its `term_taxonomy_id` was 99;
- one approved comment;
- post content containing a normal `<script>` tag.

After migration:

| observation | result |
|---|---|
| target users imported | 1 of 2; duplicate-email row absent |
| target posts imported | 1 of 2; duplicate-slug row absent |
| comment imported | yes |
| category imported | yes |
| post-term links for imported post slug | 0 |
| active script in imported post content | preserved |
| `wpUserPassword` meta | present for imported user |
| final migration state | every selected migrator `MIGRATED` |
| failed row reporting | failures only in logs; API/state still completed |

Logs contained row-level exceptions for the duplicate user/post, followed by migration completion. This proves the artifact inference: row failures can be swallowed while batch progress and final status advance.

The post-term negative control is decisive. Because the relationship used `term_taxonomy_id=99` but the term row used `term_id=50`, the plugin's lookup found no `wp_terms` row for id 99 and created no post-term link. This confirms the artifact mapping defect in runtime.

## Restart/idempotency positive control

After the initial import, a restart limited to `wp_posts` returned HTTP 204 and did not duplicate the already imported post. State became `MIGRATED` for `wp_posts`. This confirms a positive idempotency control for the tested shape: `wpPostId` meta lookup skips already imported posts.

This is not a general rollback guarantee. It does not repair missing term links, remove partial rows, restore deleted rows, or re-run already marked-finished rows unless state is reset.

## Media public-serving controls

| control | observed result | verdict |
|---|---|---|
| `/wp-content/uploads/2024/01/hello.txt` under default upload root | HTTP 200 expected body | WordPress-compatible prefix works |
| `/public/media/2024/01/hello.txt` under default upload root | HTTP 200 expected body | compatibility alias works |
| literal `/public/media/2024/01/../hello.txt` with path normalization disabled | HTTP 400 | segment traversal blocked |
| encoded `%2e%2e` traversal variant | HTTP 400 | encoded traversal blocked in this runtime |
| set upload root to `/tmp`, then request controlled public canary | HTTP 200 expected canary body | arbitrary configured-root exposure confirmed |
| restore blank/default setting and re-request canary | HTTP 404 | exposure followed configured root |

The public web endpoints required no authentication. The positive `..` control does not mitigate the root configuration boundary: any readable host directory can become public if a settings writer configures it.

## Cleanup verification

Runtime cleanup verified:

- `wordpress_datasource_properties`, `wordpress_migration_state`, and `wordpress_upload_folder_path` absent;
- fixture `wp_source` dropped;
- fixture user/post/term/comment/meta/link rows removed;
- controlled media canaries removed;
- original plugin activation lists restored;
- wordpress plugin directories absent;
- admin/web healthy after restart.

## Runtime verdict

Runtime evidence confirms that wordpress 0.1.4 can import some WordPress-shaped data and serve media compatibility URLs, but it is not a safe turnkey migration. The decisive runtime failures are silent partial migration, broken stock start UI, post-term mapping loss, active HTML preservation, plaintext/page-source credential exposure, no-op reconnect while connected, and public exposure of arbitrary configured filesystem roots. Positive controls are narrow: correct-driver connectivity, basic media serving, traversal-segment rejection, and post idempotency in the tested restart shape.
