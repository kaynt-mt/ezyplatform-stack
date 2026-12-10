# Ezyseo 0.1.0→0.1.2 parent artifact cross-check — 2026-12-10

Status: PARENT-ONLY. The independent artifact lane was created but suspended for `out_of_quota`; every fact below is direct parent zip/tree/javap/template inspection, not independent verification.

## Release identity and package facts

- Marketplace project `ezyseo`, package `org.youngmonkeys.seo`, free (`0.0`), latest `0.1.2`, modules `admin-plugin` + `web-plugin`, updatedAt `1792458280000` (2026-10-20 UTC).
- Zip hashes/sizes:
  - 0.1.0 `cb3e82e01ac6c5ea21ec06722fc244202e510a4dd78b1ce82cf7eec73b086ad8`, 116,900 bytes.
  - 0.1.1 `7a0dac98cfc926a57569655632f8a953f6a877ec077239382155aa5e69ff0cc7`, 116,667 bytes.
  - 0.1.2 `ddcb8a2975efd366e42d08b5bdac13ebc39fa9568fb1c66c2e983f389be325a9`, 117,612 bytes.
- Package inventory: 20 files in 0.1.0/0.1.1, 21 in 0.1.2 because `info.properties` was added. No SQL/migration files in any inspected package.
- `module.properties` for both admin and web declares `dependencies=ezyarticle`.
- Dependency metadata:
  - 0.1.0 pins `ecommerce.version=1.3.1` and `ezyarticle.version=1.2.6`.
  - 0.1.1 removes ecommerce and pins `ezyarticle.version=1.3.7`.
  - 0.1.2 pins `ezyarticle.version=1.4.9`.

## Class/bytecode delta

- 0.1.0 → 0.1.1: 51 class entries compared; exactly one class hash changed, `AdminLinkDecorator`.
- Exact 0.1.0 → 0.1.1 bytecode delta: the decorator switches its entity-fetcher dependency from `AdminEcommerceEntityFetcherManager` to core `AdminEntityFetcherManager`, matching removal of the ecommerce dependency. No semantic sitemap/script change was observed.
- 0.1.1 → 0.1.2: class hash diff is empty. Release changes are non-bytecode: `info.properties`, English/Vietnamese messages, the admin sitemap list template, and dependency metadata.
- Therefore 0.1.2 is not a security or reliability bytecode release; its meaningful behavior was already present in 0.1.1.

## Exact 0.1.2 route inventory

All three admin API controllers are `@Authenticated`, `@EzyFeature("seo_management")`, `@Controller("/api/v1")`:

- `GET /links`, `POST /links/add`, `PUT /links/{linkId}`, `DELETE /links/{linkId}` — 4 routes.
- `PUT /settings` — 1 route.
- `PUT /sitemaps`, `GET /sitemaps`, `GET /sitemaps/{linkType}/links` — 3 routes.

Admin total: **8 API routes**.

Web controllers have no visible authentication annotation:

- `GET /robots.txt` returns the configured robots content as `text/plain`.
- `GET /api/v1/sitemaps` serves `sitemap-index.xml`.
- `GET /api/v1/sitemaps/{linkType}` serves the generated `sitemap-<linkType>.xml` file when it exists.

## Settings and defaults

- Default sitemap link limit: `3000` per link type.
- Default excluded sitemap link type set: `FRAGMENT` (the setting name says `exclusive`, but the code calls `getLinkTypesExclude`, so it is an exclusion list).
- Default robots content: `User-agent: *\nDisallow:`.
- Default converter script: empty string.
- `AdminEzySeoSettingService` only creates `ezyseo_exclusive_sitemap_link_types` and `ezyseo_link_uri_converter_script` if missing; the other settings are read with defaults and created by setters.
- `PUT /settings` is a whole-object replacement for four fields. Omitted values become Java defaults (`0`, `null`, empty collection) and are persisted; there is no merge semantics.

## Server-side JavaScript execution boundary

`AdminEzySeoLinkConverter.convertLinksUri` retrieves `ezyseo_link_uri_converter_script`, runs `links.parallelStream()`, and executes for every link:

```java
javascriptService.execute(script, mapBuilder().put("link", link).toMap())
```

The bytecode-visible result logic is:

```java
if (result == null || result instanceof Undefined) {
    return link.getLinkUri();
}
return result.toString();
```

Consequences:

- `seo_management` is server-side JavaScript-execution-equivalent, not just SEO configuration.
- Exceptions in real link conversion are not caught by this converter; one bad link/script interaction can fail the whole sitemap operation.
- `parallelStream()` executes once per link and can amplify expensive `getBean(...)`/database lookups.
- Duplicate ids merge with the new value; no distinct duplicate behavior was observed.
- `AdminEzySeoSettingValidator` separately executes the configured script once during settings validation on exactly one dummy `LinkModel` (`POST`, `/posts/test`, `ecommerce_posts`, source id `1`). It catches `Exception`, logs `invalid linkUriConverterScript`, and rejects the save. This proves syntax/basic runtime handling only; it is not a semantic safety boundary for real links.
- The official maintainer docs explicitly document JavaScript and `getBean('adminPostService')`, so execution power is intentional product behavior. The corpus's earlier broad-lane statement that the setting had no visible plugin consumer is corrected: this plugin is a direct consumer.

## Sitemap generation and file-writing mechanics

- `AdminScheduledSitemapConfig` schedules sitemap regeneration with a fixed 3-second initial delay and fixed 3600-second period. No ezyseo setting or guard disables it in the inspected bytecode.
- Manual `PUT /sitemaps` performs the same list build and file write.
- The file writer first writes `sitemap-index.xml`, then writes each sitemap in a `parallel()` stream.
- File paths are built as `Paths.get(uploadFolder, "sitemaps", fileName)` with no normalize/check step. Per-type file names are `String.format("sitemap-%s.xml", linkType)`.
- `writeSitemapFile` calls `EzyFileUtil.createFileIfNotExists`, then `Files.write(path, bytes)` with no explicit atomic-move option, catches `IOException`, logs `Cannot write sitemap file {}`, and returns. HTTP/manual callers can receive 204 while an individual file failed.
- Core `EzyFileUtil.createFileIfNotExists` calls `parentFile.mkdirs()` when the lexical parent does not exist, then `createNewFile()`. That parent-creation behavior lets a nested `linkType` such as `x/y` create `upload/sitemaps/sitemap-x/`, after which a traversal type such as `x/../../seo-escape` can resolve outside `upload/sitemaps`.
- There is no delete/cleanup pass for sitemap files that no longer have a link type. Per-type files can become stale public artifacts after their links disappear.
- `getSitemapFileByLinkType` on the web lane tries exact, upper-case, then lower-case forms. It joins caller-controlled `linkType` through the same `sitemap-%s.xml` filename mechanism without normalization. Runtime proves URL-encoded `/` and `..` in `{linkType}` reach this path and can read `.xml` files outside `upload/sitemaps` when the lexical intermediate directory exists.

## Input validation and output encoding

`AdminEzySeoLinkValidator` exact limits:

- `linkUri`: required after standardization, max `500`; standardized URI prepends `/` when missing.
- `saveLinkType`: required, max `25`.
- `linkImageId`: negative invalid; positive id must exist in core media service.
- `linkDescription`: max `12000` when nonblank.
- standardized `linkUri` is globally duplicate-checked on add/update.

No URI syntax/scheme validation, no linkType character allowlist, and no XML escaping are visible in these plugin classes.

All XML serializers concatenate strings with `StringBuilder`; `linkUri`, image URL and linkType-derived sitemap URL are not XML-escaped before insertion into `<loc>` elements.

## Storage model

- Ezyseo owns zero tables and zero SQL migrations.
- Runtime state is shared core `ezy_links`, shared `ezy_settings`, and files under the upload `sitemaps` directory.
- Author/user link appenders are thin subclasses of core/ezyarticle appenders; they add USER/author link sources rather than defining an independent data store.

## Runtime-confirmed path boundary

- Parent runtime proved self-contained traversal: `saveLinkType=x/y` first creates `upload/sitemaps/sitemap-x/`; a later `saveLinkType=x/../../seo-escape` then writes `upload/seo-escape.xml` outside the sitemap directory. Write content is generated sitemap XML and the validated `saveLinkType` field is limited to 25 characters, but the primitive is confirmed.
- Parent runtime also proved public encoded traversal reads while `upload/sitemaps/sitemap-x` exists: `GET /api/v1/sitemaps/x%2F..%2F..%2Fseo-escape` returns the escaped file, and `x%2F..%2F..%2F..%2Ftest-canary` reads an app-root `.xml` canary. Removing the directory makes the same probes 404; recreating it empty restores XML reads. The route always appends `.xml`, so current proof is a conditional unauthenticated `.xml` file-disclosure primitive under the application tree, not arbitrary extension/file read.
- Whether core Rhino exposes safe/dangerous beans, filesystem, network or process capability is a core runtime boundary question; ezyseo only proves that it calls core `AdminJavascriptService`.
