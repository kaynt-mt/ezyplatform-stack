# Markdown parent artifact cross-check — 2026-12-11

**Status: DONE_WITH_CONCERNS (parent-only).** Independent artifact/runtime lanes could not be created: `out_of_quota`. This is the parent spot-check against exact marketplace zips `0.2.0`–`0.2.6` and CFR output for `0.2.6`.

## Exact artifact identity

`markdown-0.2.6.zip` is 159,564 bytes, 20 files, sha256 `75ff0d95d67ad8a7b29216435d59a6e6a3de4c580c2e466d18434121e0b6b442`. It contains an admin plugin and a web plugin for package `org.youngmonkeys.markdown`.

| artifact | sha256 | classes |
|---|---|---:|
| `markdown-admin-plugin-0.2.6.jar` | `090f19a8c8d3c9254a77468623fd933ef3e39f6ca87101ff464171c20aa13213` | 10 |
| `markdown-sdk-0.2.6.jar` | `ef23e6f6406ae8aafef5b5becc5f89d6cfe0b8ed28fe950db3f2046600996b65` | 38 |
| `markdown-web-plugin-0.2.6.jar` | `740f3262a80ab6c7490eedaf57bcc0a986cb47ff2837213ea35f149f499c7706` | 11 |

## Release archaeology

Verified downloadable versions are `0.2.0` through `0.2.6`; `0.1.0` returned 404 for the same marketplace URL shape.

- `0.2.0 → 0.2.1`: adds conversion event schema fetchers and changes API controller classes.
- `0.2.1 → 0.2.2`: table/converter/schema changes.
- `0.2.2 → 0.2.3`: converter and admin editor config changes.
- `0.2.3 → 0.2.4`: adds blockquote support plus converter/table/tag changes.
- `0.2.4 → 0.2.5`: list/table/converter changes and adds `info.properties`.
- `0.2.5 → 0.2.6`: **zero class-byte changes in all three jars**; adds admin `syntax.css` and updates admin messages/index template plus metadata.

Therefore `0.2.6` is an editor/packaging refresh, not a sanitizer, authentication, rate-limit, or validation hardening release.

## Routes and authorization

Web exposes two public aliases:

- `POST /api/v1/markdown/convert-to-html`
- `POST /markdown/api/v1/convert-to-html`

Admin exposes `POST /markdown/api/v1/convert-to-html` through plugin prefixing. The admin API controller is `@Authenticated` but has no `@EzyFeature`; the feature-gated `GET /markdown/` view must not be used as evidence that the API is feature-granular.

The web controller goes through `WebMarkdownControllerService`, which validates nonblank markdown length at 30,000 chars. The admin controller calls the converter directly and has no equivalent validator.

Static assets differ by lane: web ships `editor.css`, `style.css`, `editor.js`; admin ships `editor.css`, `syntax.css`, `editor.js` behind admin authentication.

## Converter security model

The converter is a custom parser, not a sanitizing library. Decisive artifact facts:

- input whose first non-whitespace text begins `<!doctype` or `<html` is returned unchanged
- raw HTML tag structures can pass through; tag/attribute parsing is not an allowlist sanitizer
- markdown links/images build `href`/`src` without scheme validation
- `${name}` and `{{name}}` substitute through `Strings.fromTemplateAndParameters`; HTTP passes an empty map, but the event contract accepts caller-supplied `valueMap`
- there is no authentication, rate-limit, or computational-complexity control in plugin code beyond the web length check

The old “blacklist-only” description is directionally right but incomplete: the raw-document short-circuit and markdown-generated active URL schemes are separate decisive paths.

## Ezyarticle integration

`AdminMarkdownEditorConfig` registers a Markdown editor into post/page/comment editor managers, maps `MARKDOWN` content type to the editor, and creates default setting `markdown_accept_content_types=MARKDOWN` if absent. Admin/web `MarkdownPostDecorator` instances convert accepted content types through the same converter. This means markdown is not just an endpoint utility: it becomes part of ezyarticle rendering.

There is also a shared `convert_markdown_to_html` event handler/schema fetcher with `markdown` plus optional `valueMap`. Direct external invocation with non-empty `valueMap` remains runtime-unproven.

Packaging is fragile: `module.properties` has no dependencies entry even though the jars hard-import ezyarticle classes. `dependencies.xml` references ezyarticle `1.5.6` system jars and contains extraneous ecommerce/ezyaccount/ezycrm/ezylogin/ezymail metadata. Treat markdown as ezyarticle-coupled despite the missing declaration.

## Schema/migration

No plugin-owned tables or SQL migrations exist. The only persistent state is the core setting `markdown_accept_content_types`, created on admin startup if absent. Rollback is therefore file/activation cleanup plus optional deletion/restoration of that setting; there is no plugin-owned rollback script.
