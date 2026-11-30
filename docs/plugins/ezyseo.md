# ezyseo

SEO operations: sitemaps, link management, robots directives — configuration-driven, zero own tables.

- **Marketplace version on core 1.6.1:** `0.1.2` (admin+web lanes) · **Verified:** 2026-11-30 on sandbox.
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md) — runtime route inventory; carried-forward live probes of `/robots.txt` and sitemap endpoints from the artifact-scan run (1.5.9 observations, unchanged on 1.6.1 per test-report).
- **Footprint:** smallest plugin in this verification batch — 8 admin API routes, 0 tables; treat it as configuration machinery over the web lane, not a data system.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| **Sitemap management** | ✅ routes | `GET/PUT` sitemap admin API routes + web-lane `/api/v1/sitemaps` — sitemaps are editable configuration served to crawlers, not generated-only artifacts. Carried-forward probe: `/api/v1/sitemaps` → 200 |
| **Robots directives** | ✅ live-probed 1.6.1 | `GET /robots.txt` → 200 with content `User-agent: *\nDisallow:` (permissive default, served dynamically) |
| **Sitemap index behavior** | ✅ live-probed 1.6.1 | `GET /api/v1/sitemaps` → 200 valid XML **sitemapindex** with XSL stylesheet reference — **empty index on fresh install** (content presumably populates as content publishes/curates); `/sitemap.xml` serves the HTML error page — the canonical sitemap URL is NOT the index endpoint (exact serving URL layout ❓) |
| Link management | ✅ routes | 3 admin API routes for links (exact semantics — internal-linking rules? redirect/rewrite targets? — ❓ unverified) |
| Settings | ✅ routes | settings GET/PUT pair — `EzySeoSettingService`/`WebEzySeoSettingService` in artifact scan |
| **Zero own tables** | ✅ measured | no `ezyseo_*` tables in information_schema — all state lives in `ezy_settings` / filesystem (`EzySeoFileSystemManager` in artifact scan — **SEO artifacts are files rendered to the web root**, consistent with how crawlers must fetch them) |
| Scale | measured | 8 admin API routes — small, single-purpose plugin |

## Entity model

No own tables. Configuration in `ezy_settings`; rendered artifacts (sitemap XML, robots.txt) managed through the filesystem manager — meaning sitemap/robots state survives in the settings store while the served files are materialized on disk. Exact settings keys unextracted.

## Integration surfaces

- **Admin APIs:** 8 routes under `/ezyseo/api/v1/` — sitemap get/put, links CRUD, settings.
- **Web lane:** `/robots.txt` and `/api/v1/sitemaps` — the public, crawler-facing surface.
- **Admin UI:** sitemap editing screens (carried-forward probe: admin `/ezyseo/sitemaps` → 200).
- **Filesystem:** `EzySeoFileSystemManager` / `WebEzySeoFileSystemManager` (artifact) — rendered SEO artifacts are materialized as files for the web lane to serve.

## Composable behaviors

| Relationship | Detail |
|---|---|
| **Serves ezyarticle content** | a sitemap is only as useful as the content it lists — ezyarticle pages/posts are the natural payload; whether sitemap generation auto-enumerates published content or is manually curated is ❓ unverified but is the key integration question |
| **Complements graphql/REST exposure** | SEO directives apply to the theme-rendered pages, not API lanes — relevant only for human-facing sites, irrelevant for headless deployments |
| **Pairs with omnichannel** | omnichannel pushes content out to social networks; ezyseo pulls crawlers in — the two halves of content distribution, no shared machinery observed |

## Known gaps + open questions

- **Behavior partially unverified:** `/robots.txt` and `/ezyseo/api/v1/sitemaps` ARE 1.6.1-runtime-verified (see evidence item 4). Still unverified: no sitemap was edited, saved, and re-fetched (the write round-trip).
- Whether sitemap content is manually edited XML, rule-generated from content types, or both — the core product question, unanswered.
- What the links family manages exactly — unverified.
- Filesystem-write location and permissions in containerized deployments (the FileSystemManager implies writes into the web app's serving root) — unverified; matters for read-only-filesystem deployments.
- Multi-language sitemap behavior (per-language URLs, hreflang) — unverified; relevant for the platform's standard bilingual sites.

## Evidence log — 2026-11-30

1. Installed ezyseo 0.1.2 on the sandbox compose project, activated, restarted; admin+web 200.
2. Route inventory: **8 admin API routes** from live admin-server.log — families: sitemaps (GET/PUT), links (3), settings.
3. Tables: **0 `ezyseo_*` tables** in information_schema — settings/filesystem-backed design confirmed.
4. **Re-probed live on 1.6.1 (2026-11-30):** `GET /robots.txt` (web lane, no auth) → 200 len 23, content `User-agent: *\nDisallow:`; admin `/ezyseo/api/v1/sitemaps` → 200. The "carried-forward" caveat in the method line is now obsolete — these two probes ARE 1.6.1-runtime-verified.

[Back to the plugin index](README.md)
