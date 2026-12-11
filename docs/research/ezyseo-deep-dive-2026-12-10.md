# Ezyseo 0.1.2 deep dive — artifact, runtime, security/privacy and integration boundary

Date: 2026-12-10
Status: INTEGRATED-PARENT-EVIDENCE — the independent artifact lane was launched but suspended for quota and the runtime lane could not be created for quota; all decisive claims below are parent artifact inspection plus parent isolated-runtime evidence, explicitly not independent cross-checks
Scope: free `ezyseo` 0.1.2, compared with 0.1.0/0.1.1, on EzyPlatform core 1.6.3 and runtime-resolved `ezyarticle` 1.5.8. This is engineering evidence review, not legal, privacy-certification or secure-deployment advice.

## 1. Executive verdict

Ezyseo is a small configuration-and-file-generation plugin, not a data system. It owns zero SQL files and zero plugin tables; state lives in shared `ezy_links`, shared `ezy_settings`, and generated files under the upload `sitemaps` directory. Its public purpose is crawler-facing `robots.txt` and sitemap XML.

The highest-confidence findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| High trust boundary | `ezyseo_link_uri_converter_script` executes through core `AdminJavascriptService` for every sitemap link and can call business beans per official docs | Runtime-confirmed output + javap |
| High | Settings save validates the script on only one dummy link; real-link failures pass save and break generation | Runtime-confirmed |
| High | Sitemap XML serializers concatenate link URI/image/type without XML escaping | Runtime-confirmed malformed nested `<loc>` |
| Medium/high | `PUT /settings` is replacement-style and sparse bodies silently reset limit/robots/exclusion/script fields | Runtime-confirmed |
| Medium | Sitemap files are written non-atomically, write failures return success, stale extinct-type files remain public | Artifact + runtime-confirmed |
| High | Public encoded `{linkType}` traversal reads `.xml` files outside `upload/sitemaps` once the lexical intermediate directory exists; privileged nested/traversal link types self-seed that directory and write outside the sitemap folder | Runtime-confirmed conditional |
| Medium | Scheduled regeneration is always on (3s initial delay, hourly), runs the script per link, and has no visible plugin-level disable | Artifact-confirmed |
| SEO/ops | `/sitemap.xml` is not a route and returns the HTML catch-all; generated URLs depend on base URL and sandbox emitted `localhost:8080` | Runtime-confirmed |
| Positive | Admin API is authenticated/feature-gated; crawler routes are intentionally unauthenticated; zero own tables | Runtime + artifact confirmed |

**Bottom line:** ezyseo should not be treated as a low-risk SEO utility or operated without compensating controls. `seo_management` must be treated as a high-privilege code/filesystem role, public sitemap routes expose conditional encoded `.xml` path traversal once nested directories exist, sitemap content inputs must be treated as untrusted XML output, and deployments must monitor generated files rather than trusting a 204 response.

## 2. Release delta and compatibility

- 0.1.0 → 0.1.1 changed exactly one class: `AdminLinkDecorator` moved from `AdminEcommerceEntityFetcherManager` to core `AdminEntityFetcherManager`, matching removal of the ecommerce dependency. The dependency pin moved from ezyarticle 1.2.6 + ecommerce 1.3.1 to ezyarticle 1.3.7 alone.
- 0.1.1 → 0.1.2 changed zero class bytecode. The release adds `info.properties`, Google Search Console helper copy/messages/template, and bumps the ezyarticle metadata pin to 1.4.9.
- Treat 0.1.2 as a UI/documentation/dependency release, not a hardening release.

## 3. Exact surface inventory

### Admin API

All API controllers are `@Authenticated`, `@EzyFeature("seo_management")`, `@Controller("/api/v1")`:

- links: `GET /links`, `POST /links/add`, `PUT /links/{linkId}`, `DELETE /links/{linkId}`
- settings: `PUT /settings`
- sitemaps: `GET /sitemaps`, `PUT /sitemaps`, `GET /sitemaps/{linkType}/links`

Runtime positive control: anonymous `GET /ezyseo/api/v1/sitemaps` → 401.

### Public web

- `GET /robots.txt` → configured text/plain content.
- `GET /api/v1/sitemaps` → generated `sitemap-index.xml`.
- `GET /api/v1/sitemaps/{linkType}` → generated per-type file if it exists.

No auth annotations were visible, and runtime confirms anonymous access. This is intentional crawler surface, but it also serves stale or malformed generated files exactly as written.

`/sitemap.xml` returned a theme HTML catch-all, not XML.

## 4. Server-side JavaScript boundary

`AdminEzySeoLinkConverter` loads `ezyseo_link_uri_converter_script` and executes it once per link with `{"link": linkModel}` through `AdminJavascriptService.execute`. A null/`Undefined` result falls back to the original `linkUri`; any other result is `.toString()` and becomes the sitemap URI.

Runtime proof: script `link.getLinkUri() + "?seo=" + (40+3)` generated `?seo=43` in public sitemap `<loc>` values.

The official docs intentionally document a `getBean('adminPostService')` lookup. Therefore `seo_management` is not just an SEO role: it can execute server-side code through core Rhino and can potentially query business data. The exact capability ceiling depends on core Rhino/runtime hardening and remains an open question; do not infer sandboxing from the presence of validation.

`AdminEzySeoSettingValidator` executes the candidate script once on a dummy link (`POST`, `/posts/test`, `ecommerce_posts`, source id `1`) and rejects exceptions. Runtime proves this does not validate real-link semantics: a script throwing only for non-dummy URIs saved successfully, then sitemap generation returned a 500 `JavaScriptException`.

## 5. Settings semantics and operational footgun

`PUT /settings` writes all four request fields directly:

- `limitSitemapLink`
- `robotsTxtContent`
- `linkUriConverterScript`
- `exclusiveSitemapLinkTypes`

There is no partial-update merge. Runtime PUT containing only `linkUriConverterScript` returned 204 and reset `limitSitemapLink` to 0, robots content to empty, and exclusive types to empty. The next generation produced sitemap files with zero `<url>` rows.

`exclusiveSitemapLinkTypes` is an exclusion list despite the name: the service substitutes a sentinel empty string when the configured set is empty and calls `getLinkTypesExclude`.

## 6. Link validation and XML output

Exact plugin validation:

- `linkUri`: required, max 500; prepends `/` when missing; globally duplicate-checked.
- `saveLinkType`: required, max 25.
- `linkImageId`: non-negative; positive ids must exist in media.
- `linkDescription`: max 12000.

There is no URI-scheme allowlist, no URI syntax validator, no linkType character allowlist, and no XML escaping. Runtime saved `</loc><loc>https://injected.invalid/</loc>`; the public sitemap emitted malformed nested `<loc>` markup. This is a persistent crawler-output integrity defect, not merely cosmetic: generated XML can become invalid or attacker-influenced if an admin/token with `seo_management` writes a bad link or converter result.

## 7. File generation, traversal boundary and stale files

The writer uses `String.format("sitemap-%s.xml", linkType)` and joins it under `upload/sitemaps` without normalization. Runtime first showed that `saveLinkType=x/../../seo-escape` is accepted but fails when `upload/sitemaps/sitemap-x` does not exist. The decisive follow-up is self-contained: `saveLinkType=x/y` causes generation to create `upload/sitemaps/sitemap-x/y.xml` (core `createFileIfNotExists` creates missing lexical parents), and `x/../../seo-escape` then writes `upload/seo-escape.xml` outside the sitemap folder. This is a confirmed privileged filesystem-write primitive. It is still bounded: content is generated sitemap XML, the validated write-side type is max 25 characters, and practical overwrite reach depends on path length and process permissions.

The public read side is worse because it does not use the write validator, but it has an important precondition: lexical filesystem resolution requires the intermediate directory (for this chain, `upload/sitemaps/sitemap-x`) to exist. Runtime proved unauthenticated encoded slashes/dot segments reach the same filename construction while that directory exists:

- `GET /api/v1/sitemaps/x%2F..%2F..%2Fseo-escape` returned the escaped `upload/seo-escape.xml`.
- `GET /api/v1/sitemaps/x%2F..%2F..%2F..%2Ftest-canary` returned a benign app-root `.xml` canary.
- Existing `web/settings/logback.xml`, `admin/plugins/ezyseo/dependencies.xml`, and `socket/settings/ezy-settings.xml` were also returned anonymously.

Negative control matters: deleting the directory made the same encoded probes return 404; recreating only the empty directory restored 200 reads for logback/dependencies/settings XML. Therefore this is not a fresh-install zero-auth exploit by itself, but a privileged nested-type write can leave the directory behind and convert the route into an anonymous `.xml` disclosure primitive. The endpoint always appends `.xml`; proven impact is `.xml` file disclosure under the application tree, not arbitrary-extension read. Reach outside the app root was probed but not confirmed: a five-`..` `/tmp` canary was rejected as 400 and a four-`..` parent-of-app canary returned 404.

File writes use `Files.write` with no explicit atomic-move option; `IOException` is caught/logged only. There is no cleanup for files whose type disappears. Runtime proved a deleted `SEOTEST` type disappeared from the index but its old `sitemap-SEOTEST.xml` remained publicly fetchable until removed manually.

`AdminScheduledSitemapConfig` regenerates every hour after a 3-second delay. Manual `PUT /sitemaps` writes immediately. Changes to links therefore do not update public sitemaps instantly unless manual regeneration runs; extinct types can persist indefinitely because no delete pass exists.

## 8. Data model and integration boundary

- Zero plugin tables: all link records are shared core `ezy_links` rows; settings are shared `ezy_settings`; generated artifacts are files.
- `ezyarticle` is a declared module dependency. 0.1.0 also carried ecommerce dependency metadata; 0.1.1+ removed it.
- The plugin registers author/user link appenders as thin subclasses; it depends on shared appender/link data rather than owning a complete ingestion contract.
- Other plugins that create `ezy_links` rows can influence sitemap output. Any malformed shared link URI/type can corrupt generated XML even if ezyseo did not write it.
- The script converter can call platform services by official design. This makes ezyseo a configuration-to-public-output bridge and potentially a data-disclosure channel if a privileged actor writes a bad script.

## 9. SEO correctness observations

- Generated sandbox `<loc>` values used `http://localhost:8080`; production needs correct web/base URL configuration before submitting sitemaps.
- `/sitemap.xml` is not canonical; the actual index is `/api/v1/sitemaps`.
- The 0.1.2 admin helper opens Google Search Console and copies `api/v1/sitemaps` (a relative path) to the clipboard; verify real browser behavior before relying on it.
- `GET /robots.txt` is dynamic public config. Sparse settings replacement can empty it unintentionally.

## 10. Operational guidance

1. Treat `seo_management` as server-side-code-execution-equivalent; assign it only to trusted admins and protect admin tokens.
2. Always submit complete settings objects; never call `PUT /settings` with a partial body.
3. Add an external review/approval step for converter scripts. Prefer fixed templates over arbitrary bean access.
4. Validate `linkUri` as a safe relative URI and validate `linkType` against `[A-Za-z0-9_-]+` before saving; upstream currently does not.
5. XML-escape every `<loc>`/image URL and sitemap index URL, or generate XML through a real serializer.
6. Immediately block encoded slashes and dot segments in public `{linkType}` at the proxy/upstream; reject path separators and dot segments in stored linkType; normalize and verify the resolved path remains inside `upload/sitemaps` before writing or serving.
7. Make sitemap generation transactional/atomic per file, propagate write failures, and delete stale files whose types no longer exist.
8. Monitor generated `sitemap-index.xml` and per-type files after every settings/link/upgrade change; do not infer success from 204.
9. Configure the public base URL correctly before submitting sitemaps and redirect `/sitemap.xml` to `/api/v1/sitemaps` if crawlers expect the conventional path.

## 11. Open residual questions

The following are registered in the open-question registry:

- exact public-traversal reach beyond the application root and any real sensitive `.xml` exposure in hardened deployments;
- exact overwrite impact ceiling within the 25-character write-side type limit and process permissions;
- exact core Rhino reachability ceiling from ezyseo scripts;
- crash/concurrency partial-write behavior;
- hreflang/multi-language sitemap support;
- cleanup/retention semantics for obsolete generated files beyond the confirmed stale-file defect.

## 12. Evidence limitations

Both independent lanes were blocked by quota: the artifact lane was suspended before findings and the runtime lane was never created. This report therefore does **not** claim independent cross-check completion. Runtime evidence was collected by the parent against a disposable sandbox only; no real crawler submission, domain, DNS, production data, or dangerous script capability was tested.
