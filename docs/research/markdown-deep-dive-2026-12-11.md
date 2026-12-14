# Markdown 0.2.6 deep-dive — 2026-12-11

**Status: DONE_WITH_CONCERNS.** Evidence class: exact artifact decomposition across `0.2.0`–`0.2.6` + disposable sandbox runtime + real browser click control. Independent artifact/runtime sessions could not be created because `out_of_quota`; this report intentionally does **not** claim independent cross-check.

## Executive verdict

Markdown is not just a tiny safe formatting utility. It is an unauthenticated public conversion service, an authenticated admin conversion service, an ezyarticle editor/decorator integration, and an event-handler contract. Its converter is a custom parser and **not a sanitizer for untrusted input**. The most important correction to older corpus text is that “blacklist-only escaping” understates the issue: complete HTML documents are returned unchanged, active URL schemes survive markdown-generated links/images, and iframe/event-handler HTML survives.

Most decisive findings:

1. **Public unauthenticated conversion exists twice:** `/api/v1/markdown/convert-to-html` and `/markdown/api/v1/convert-to-html` are aliases with identical behavior.
2. **Not a sanitizer:** raw javascript anchors, event-handler anchors, iframe HTML, markdown `javascript:` destinations, and complete `<!doctype`/`html` documents survive or pass unchanged.
3. **Public rendering chain is real:** a temporary MARKDOWN post rendered through ezyarticle, generated `javascript:window.__MD_POST_XSS=1`, and a real browser click executed it.
4. **Web/admin resource boundaries differ:** web rejects over 30,000 chars; admin accepts the same 30,001-char probe because it has no equivalent validator.
5. **Admin API is coarse:** artifact shows `@Authenticated` without `@EzyFeature`; do not infer feature-level authorization from the feature-gated index view. Low-privilege positive control remains unresolved.
6. **Variables vanish in HTTP conversion:** `${name}`/`{{name}}` are substituted from a value map, but public HTTP supplies an empty map, so they disappear rather than remain literal.
7. **0.2.6 is not a security fix:** all class bytes are unchanged from 0.2.5; changes are editor UI/messages/syntax packaging.
8. **Hidden ezyarticle coupling:** module metadata does not declare ezyarticle even though decorators/editor config hard-import ezyarticle classes and integrate into post/page/comment rendering.

Positive controls matter: basic markdown rendering works, exact web length validation works, anonymous admin API use is rejected, raw `<script>`/`<img>` probes were entity-escaped in the tested forms, and cleanup restored the sandbox.

## Artifact and release delta

Exact details are in [markdown-parent-artifact-crosscheck-2026-12-11.md](markdown-parent-artifact-crosscheck-2026-12-11.md) and [markdown-parent-artifact-matrix-2026-12-11.json](markdown-parent-artifact-matrix-2026-12-11.json).

Key facts:

- zip sha256 `75ff0d95d67ad8a7b29216435d59a6e6a3de4c580c2e466d18434121e0b6b442`, 159,564 bytes, 20 files
- modules: admin plugin 10 classes, sdk 38 classes, web plugin 11 classes
- available verified versions: `0.2.0`–`0.2.6`
- `0.2.5 → 0.2.6`: zero class-byte changes; editor/syntax/message/package metadata only
- no tables and no migrations

## Security boundary

### Converter behavior

The custom converter has three distinct active-content paths:

1. raw HTML pass-through structures, including anchors with active schemes/event handlers and iframes
2. markdown-generated links/images without URL-scheme validation
3. raw-document short-circuit: first non-whitespace text beginning `<!doctype` or `<html` returns the whole input unchanged

This makes the plugin unsafe as a sanitizer regardless of whether some obvious `<script>`/`<img>` probes are entity-escaped. Downstream consumers must treat output as active HTML.

### Public conversion surface

The two public web aliases are unauthenticated and identical. Web input length is capped at 30,000 chars, but there is no plugin-level rate limiting, authentication, or computational-complexity control. Do not expose the endpoint as a general public formatting service for untrusted traffic without an upstream/proxy control.

### Admin conversion surface

Admin conversion requires authentication and anonymous requests returned 401. However the artifact uses only `@Authenticated`, not `@EzyFeature`, and the admin controller bypasses the web validator. Treat it as coarse authenticated-admin tooling, not least-privilege markdown management.

### Ezyarticle rendering chain

Markdown registers itself into post/page/comment editors and decorates accepted content types. Runtime confirmed a published MARKDOWN post converts during public rendering. Because ezyarticle-aware themes render post content as active HTML, markdown-generated active links become executable in the browser. This is the integration impact that makes conversion security operationally important.

## Variables and event integration

`${name}` and `{{name}}` are variable templates. HTTP passes an empty map, so they disappear. The `convert_markdown_to_html` event contract accepts `valueMap`; callers using the event must treat values as raw substitutions unless independently encoded. Direct external invocation with non-empty values remains unproven and is tracked as an open question.

## Persistence, migration, backup, rollback

No plugin-owned tables or migration scripts exist. The only persistent state is core setting `markdown_accept_content_types`, defaulting to `MARKDOWN` and created on admin startup if absent.

Rollback:

1. deactivate/remove admin and web plugin modules
2. restart runtimes to unload conversion/editor/decorator classes
3. remove or restore `markdown_accept_content_types` according to the pre-install state
4. audit existing MARKDOWN posts/pages/comments because rendered output depends on whether markdown remains installed
5. treat old rendered/stored HTML separately; markdown does not own or clean derived content

## Operational recommendations

- Never treat markdown output as sanitized. Sanitize again downstream or restrict input to trusted authors.
- Prefer disabling or proxy-restricting the public conversion endpoints unless they are required.
- Enforce URL-scheme policy (`http`, `https`, `/`) for markdown links/images before rendering.
- Do not feed attacker-controlled full HTML documents into the converter expecting escaping.
- Keep the web length cap in mind but do not treat it as sufficient abuse protection; add rate limiting at the proxy.
- Treat admin conversion as broad authenticated-admin capability until upstream adds feature-level authorization and equivalent validation.
- Before uninstalling markdown, inventory MARKDOWN content because public rendering/editor behavior will change.

## Evidence files

- [markdown-parent-artifact-crosscheck-2026-12-11.md](markdown-parent-artifact-crosscheck-2026-12-11.md)
- [markdown-parent-artifact-matrix-2026-12-11.json](markdown-parent-artifact-matrix-2026-12-11.json)
- [markdown-0.2.6-runtime-crosscheck-2026-12-11.md](markdown-0.2.6-runtime-crosscheck-2026-12-11.md)
- [markdown-0.2.6-runtime-matrix-2026-12-11.json](markdown-0.2.6-runtime-matrix-2026-12-11.json)
