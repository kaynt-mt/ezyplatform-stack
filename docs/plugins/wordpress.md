# wordpress

WordPress migration tooling — connect to an existing WordPress database and migrate its content into EzyPlatform, with start/stop/restart control over the migration process.

- **Marketplace version on core 1.6.1:** verified 2026-11-30 on sandbox (installed + activated).
- **Method:** dev-first; complete endpoint extraction.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| WordPress DB connection management | ✅ routes | `POST /connect-database` + `PUT /disconnect-database` + `DELETE /clear-database-information` — full lifecycle of the source-DB link |
| **Migration execution control** | ✅ routes | `POST /start-data-migration` + `PUT /stop-data-migration` + `PUT /restart-data-migration` — migrations are long-running background processes with operator control, including restart (resume-shaped) |
| Settings | ✅ routes | `PUT /settings` — migration behavior configuration |

## Complete endpoint inventory — 7 admin API routes

All under `/wordpress/api/v1/`:

| Method+Path | Purpose |
|---|---|
| `POST /connect-database` | configure + test the WordPress source database connection |
| `PUT /disconnect-database` | sever the source connection |
| `DELETE /clear-database-information` | wipe stored connection details |
| `POST /start-data-migration` | begin migration |
| `PUT /stop-data-migration` | halt migration |
| `PUT /restart-data-migration` | restart (resume-shaped) migration |
| `PUT /settings` | migration settings |

The migration control plane is admin-only, but the plugin is **not** admin-only overall: `wordpress-web-plugin-0.1.4` ships `WebWpMediaController` for serving migrated media in place. Artifact review found multiple time-grained `/public/media/...` shapes plus a `/wp-content/uploads/...` mirror family; the full-install core-1.6.3 sandbox exposed 10 wordpress web routes. Path-traversal hardening across those file-serving shapes still requires explicit probes.

## Entity model

No own tables — migration state in settings; migrated content lands in **ezyarticle** posts/pages (the import target, by composition logic — unverified in detail since no source DB was connected on sandbox ❓).

## Integration surfaces + composable behaviors

- One-shot tooling rather than a permanent integration: connect → migrate → disconnect → clear. The operational shape implies the intended use is a **one-time content migration** when moving a site from WordPress to EzyPlatform.
- ~~Target content presumably becomes ezyarticle posts~~ — **resolved 2026-12-01, VERIFIED (OQ-46):** the exact mapping is now known (artifact scan of `wordpress-admin-plugin-0.1.4.jar`, migration logic admin-lane only). See the mapping table below.
- Restart-shaped control means migrations are resumable — important for large WordPress sites.

### Entity mapping (verified 2026-12-01, OQ-46)

11 migrators map WordPress → EzyPlatform (source entities from `jwordpress-1.0.5.jar`, a JPA model of the WP schema):

| WP source | EzyPlatform target |
|---|---|
| `wp_users` (admin-capable) | `ezy_admins` + admin meta (`wpUserId` kept in meta) |
| `wp_users` (regular) | `ezy_users` + user meta; feeds user keywords |
| `wp_posts` | `ezyarticle_posts` + PostMeta (`wpPostId`/`wpAuthorId`); `postType` page/post distinguished; slug → Link |
| `wp_comments` | `ezyarticle_comments` (author linkage resolved by email) |
| `wp_terms` + `wp_term_taxonomy` | ezyarticle terms — `nav_menu`→Menu+MenuItem, `category`→TermType.CATEGORY, `post_tag`→TermType.TAG |
| `wp_term_relationships` | ezyarticle PostTerm (post↔term join) |

Plus author-backfill migrators (re-write `authorAdminId`/`authorUserId` from meta), a comment-count recomputation migrator, and a dirty-content cleaner (rewrites post HTML in place). Migration is resumable (state in setting `wordpress_migration_state`).

**⚠ Post-term mapping defect (🫙 artifact-only, confirmed 2026-12-10 against `wordpress-admin-plugin-0.1.4.jar`).** `WpPostTermMigrator.doMigrate(WpTermRelationship)` reads `getTermTaxonomyId()` and passes it to `WpTermRepository.findById(...)` — so `wp_term_relationships.term_taxonomy_id` is used as if it were the `wp_terms.term_id` primary key. On sites where those ids diverge (common after deleting/re-creating terms or using several taxonomies), posts can be linked to the wrong term or to no term. The subsequent ezyarticle lookup uses `AdminTermRepository.findByField("slug", wpTerm.getSlug())`, matching slug only and not `term_type`, so a category and tag sharing a slug can be cross-linked. Runtime confirmation is still open; for non-trivial migrations, prefer a migration path that preserves the taxonomy-id mapping explicitly.

**⚠ MEDIA IS NOT COPIED.** Attachments/images are **not** migrated into the EzyPlatform media library. Instead they are served **in place** from the WordPress upload folder via `/public/media/{year}/{month}/...` routes that preserve the `wp-content/uploads` URL layout — i.e. the migration leaves media dependent on the old WP files being reachable. **Plan media hosting/file transfer separately** when migrating a real site; the content migration does not bring media into the platform.

## Known gaps

- ~~Media migration (images/files) handling~~ — **resolved 2026-12-01:** media is NOT migrated; served in-place pass-through from the WP upload folder (see above).
- Whether migration is idempotent / how duplicates are handled on restart — unverified ❓.
- Supported WordPress versions — unextracted ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 7 admin API routes, 0 web-lane.
2. Zero own tables.

[Back to the plugin index](README.md)
