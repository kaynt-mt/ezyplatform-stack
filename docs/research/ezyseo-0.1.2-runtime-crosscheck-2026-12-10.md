# Ezyseo 0.1.2 parent runtime cross-check — 2026-12-10

Status: DONE_WITH_CONCERNS — PARENT-ONLY. A runtime lane could not be created because session creation failed `out_of_quota`; all decisive runtime observations below were performed by the parent in an isolated disposable compose sandbox and are not independent verification.

Runtime environment: core 1.6.3, ezyarticle 1.5.8 installed by dependency resolution, ezyseo 0.1.2 active, admin `127.0.0.1:19090`, web `127.0.0.1:18080`. No real domain, crawler, DNS, external submission, secret, or production data was used. Generated fixture rows/files were removed after evidence capture.

## Positive controls

- `GET /robots.txt` anonymous → `200`, `text/plain`, exact default body `User-agent: *\nDisallow:`.
- `GET /api/v1/sitemaps` anonymous → `200`, `application/xml`, valid `sitemapindex` shape with `/xsl/sitemap.xsl` reference.
- `GET /api/v1/sitemaps/POST` anonymous → `200`, `application/xml`, valid `urlset` shape.
- `GET /sitemap.xml` anonymous → `200`, `text/html`, catch-all page; it is not a sitemap endpoint.
- Anonymous `GET /ezyseo/api/v1/sitemaps` → `401`.
- Information schema has zero `seo`/`sitemap` plugin tables; package trees contain zero SQL files.

## Decisive runtime findings

1. **URI converter executes for real links.** Saving `link.getLinkUri() + "?seo=" + (40+3)` returned `204`; regenerating produced public `<loc>http://localhost:8080/...?seo=43</loc>`. This confirms server-side script output reaches crawler-facing sitemap files.
2. **Validation only proves the dummy fixture.** A script that throws whenever `link.getLinkUri() != "/posts/test"` saved with `204`; it passed the dummy input. Manual sitemap generation then returned `500 {"error":"org.mozilla.javascript.JavaScriptException"}`.
3. **Sitemap XML does not escape link URI.** A saved URI `</loc><loc>https://injected.invalid/</loc>` was standardized to `/</loc><loc>...` and generated malformed nested `<loc>` markup verbatim. This is persistent output corruption/injection controlled by a `seo_management` actor.
4. **Settings PUT is replacement-style.** A body containing only `linkUriConverterScript` returned `204`, but persisted `ezyseo_limit_sitemap_link=0`, emptied `ezyseo_robot_txt_content`, and emptied `ezyseo_exclusive_sitemap_link_types`; robots became a zero-byte response and generated `POST`/`PAGE` files contained zero `<url>` rows.
5. **Path traversal is self-contained and confirmed for write.** The first probe (`saveLinkType=x/../../seo-escape`) was accepted but failed `No such file or directory` because lexical parent resolution requires `upload/sitemaps/sitemap-x` to exist. A follow-up probe saved `saveLinkType=x/y`; generation itself created `upload/sitemaps/sitemap-x/y.xml` and therefore the needed directory. Re-saving `x/../../seo-escape` then wrote `upload/seo-escape.xml` outside the sitemap directory with generated XML content. Write content is fixed sitemap XML and the validated type is max 25 chars, but this is a confirmed privileged filesystem-write primitive, not merely a silent-failure hazard.
6. **Public encoded traversal read is confirmed when the lexical intermediate directory exists.** After the escaped file existed and `upload/sitemaps/sitemap-x/` existed, unauthenticated `GET /api/v1/sitemaps/x%2F..%2F..%2Fseo-escape` returned it as `application/xml`. A benign app-root `test-canary.xml` was then read through `GET /api/v1/sitemaps/x%2F..%2F..%2F..%2Ftest-canary` with status 200 and exact canary body. Existing `web/settings/logback.xml`, `admin/plugins/ezyseo/dependencies.xml`, and `socket/settings/ezy-settings.xml` were also returned as `application/xml`. Negative control: after the directory was removed, the same encoded requests returned 404; recreating only the empty `sitemap-x` directory restored 200 for logback/dependencies/settings XML. This is therefore not a fresh-install zero-auth file-read exploit by itself; it is a public disclosure primitive once a privileged nested-linkType write has left the directory behind. The endpoint always appends `.xml`, so the proven boundary is `.xml` file disclosure under the application tree; whether paths outside the app root can be reached was not confirmed.
7. **Stale per-type files remain public.** After all `SEOTEST` links were deleted and sitemaps regenerated, the index omitted `SEOTEST`, but `GET /api/v1/sitemaps/SEOTEST` still served the previously generated XML file until the fixture file was manually removed. Extinct link types are not cleaned by the writer.
8. **Generated sitemap URLs expose deployment base URI.** The sandbox emitted `http://localhost:8080` in public `<loc>` values; production correctness depends on site/base-url configuration.
9. **Index can reference missing files.** Before self-seeding the traversal directory, the traversal linkType appeared in the sitemap index with `updatedAt=0` even though no per-type file could be written, yielding a crawler-facing broken/inconsistent index.

## Correction applied after evidence capture

The traversal/directory-seed/XML-injection fixture links were deleted, generated escape/nested files and the app-root canary were removed, settings were restored to explicit defaults, and sitemaps regenerated. The stale `SEOTEST` fixture file was manually removed from the disposable sandbox. These cleanup actions do not change the runtime findings above.

## Not tested

- Whether traversal can reach files outside the application root. Bounded probes did not confirm it: a five-`..` `/tmp` canary request was rejected as HTTP 400 and a four-`..` parent-of-app canary returned 404; proof here is bounded to the application tree.
- Core Rhino reachability ceiling (`getBean`, filesystem, network, process, secrets).
- Crash/power-loss partial-write recovery.
- Large-link performance of `parallelStream()` script execution.
- Google Search Console UI behavior in a real browser.
