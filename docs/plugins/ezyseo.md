# ezyseo

SEO operations: sitemaps, link management, robots directives — configuration/filesystem-backed, zero own tables.

- **Marketplace version on core 1.6.3:** `0.1.2` (admin+web lanes) · **Deep-dive:** [../research/ezyseo-deep-dive-2026-12-10.md](../research/ezyseo-deep-dive-2026-12-10.md) · **Parent runtime/artifact cross-checks:** [runtime](../research/ezyseo-0.1.2-runtime-crosscheck-2026-12-10.md), [artifact](../research/ezyseo-parent-artifact-crosscheck-2026-12-10.md)
- **Trust posture:** requires compensating controls before production use. `seo_management` is server-side-code-execution-equivalent through the converter and carries a bounded filesystem-write primitive through the sitemap writer; the public sitemap route is runtime-confirmed conditional encoded `.xml` path traversal once a nested lexical directory exists.
- **Footprint:** 8 authenticated admin API routes + 3 crawler-facing web routes; zero SQL files/tables. State is shared `ezy_links`, shared `ezy_settings`, and files under upload `sitemaps`.

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Sitemap management | ✅ runtime-verified | `GET/PUT /ezyseo/api/v1/sitemaps`; public `GET /api/v1/sitemaps` serves generated `sitemap-index.xml` |
| Per-type sitemaps | ✅ runtime-verified | `GET /api/v1/sitemaps/{linkType}` serves generated file if present; stale files remain public after their type disappears from the index |
| Robots directives | ✅ runtime-verified | `GET /robots.txt` → 200 text/plain; default `User-agent: *\nDisallow:` |
| Link management | ✅ runtime-verified | 4 admin CRUD routes; URI/type/description/image validation only, no XML/path allowlist |
| Settings | ✅ runtime-verified | `PUT /settings`; replacement-style, not merge-style |
| URI converter script | ✅ runtime-confirmed high-risk | server-side `AdminJavascriptService.execute(script,{link:link})` per link; runtime `?seo=43` canary reached public sitemap |
| Zero own tables | ✅ artifact + runtime | no package SQL and zero `seo`/`sitemap` information-schema tables |

## Complete endpoint inventory

### Admin lane — `/ezyseo/api/v1/` (8, all `@Authenticated`, `seo_management`)

| Area | Method+Path |
|---|---|
| Links | `GET /links`, `POST /links/add`, `PUT /links/{linkId}`, `DELETE /links/{linkId}` |
| Settings | `PUT /settings` |
| Sitemaps | `GET /sitemaps`, `PUT /sitemaps`, `GET /sitemaps/{linkType}/links` |

### Web lane — public crawler surface

| Method+Path | Result |
|---|---|
| `GET /robots.txt` | configured text/plain robots content |
| `GET /api/v1/sitemaps` | generated sitemap index |
| `GET /api/v1/sitemaps/{linkType}` | generated per-type sitemap file |

`/sitemap.xml` is **not** the canonical endpoint; runtime returned the HTML catch-all.

## Security and reliability boundaries

1. **Server-side script boundary.** `linkUriConverterScript` is executed by core Rhino for each link. Runtime script output `?seo=43` appeared in public `<loc>`. The official docs intentionally support `getBean(...)` service lookups; treat the feature as privileged code.
2. **Validation is fixture-only.** Saving executes the script once against a dummy `POST /posts/test` link. A script that throws for all real links still saves and then fails sitemap generation with `500 JavaScriptException`.
3. **No XML escaping.** Link URI, image URL and linkType-derived URL are concatenated into XML. Runtime generated malformed nested `<loc>` from a saved URI.
4. **Sparse PUT is destructive.** A settings body containing only the script accepted 204 but reset limit to `0`, robots to empty, and exclusion types to empty; generated sitemap rows disappeared.
5. **Filesystem traversal is runtime-confirmed on both write and read.** `saveLinkType=x/y` generation self-creates `upload/sitemaps/sitemap-x/`; `x/../../seo-escape` then writes `upload/seo-escape.xml` outside the sitemap folder. Unauthenticated encoded `GET /api/v1/sitemaps/x%2F..%2F..%2Fseo-escape` reads it while the intermediate directory exists; deeper traversal then reads app-tree `.xml` files such as logback/dependencies/settings XML. Negative control: deleting the directory makes probes 404, so this is not a fresh-install zero-auth exploit by itself; the privileged nested-type chain can leave that precondition behind. Proof is bounded to `.xml` under the application tree.
6. **Failures are non-atomic and partially silent.** `Files.write` has no atomic option and `IOException` is only logged. A manual PUT can return 204 while a per-type file was not written.
7. **Stale files persist.** The writer has no cleanup pass. After a link type disappeared, the old per-type file remained publicly fetchable even though absent from the index.
8. **Always-on scheduler.** Regeneration runs 3 seconds after config and hourly thereafter; it executes the configured script per link and has no visible plugin-level disable.

## Entity/storage model

- `ezy_links`: shared link rows; ezyseo accepts `saveLinkType` up to 25 chars and `linkUri` up to 500 chars.
- `ezy_settings`: `ezyseo_limit_sitemap_link` (default 3000), `ezyseo_robot_txt_content`, `ezyseo_exclusive_sitemap_link_types` (default excluded set `FRAGMENT`), `ezyseo_link_uri_converter_script`.
- `upload/sitemaps`: `sitemap-index.xml` and `sitemap-<linkType>.xml`.

## Operational notes

- **Urgent compensating control:** block URL-encoded slashes/dot segments in `/api/v1/sitemaps/{linkType}` at the proxy or disable the public per-type route until upstream validates/normalizes it; also audit/remove unexpected nested directories under upload `sitemaps`.
- Configure the public base URL before submitting sitemaps; sandbox generated `http://localhost:8080` loc values.
- Always send complete settings objects and verify `/robots.txt` and both sitemap files afterward.
- Restrict `seo_management`, audit converter scripts as code, XML-escape/validate link data upstream, and monitor logs for `Cannot write sitemap file`.
- 0.1.2 has no class-bytecode delta from 0.1.1; it adds Search Console helper copy/template, `info.properties`, and dependency metadata. 0.1.1 was a compatibility refactor removing ecommerce and switching to core entity fetcher.

[Back to the plugin index](README.md)
