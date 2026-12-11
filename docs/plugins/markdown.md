# markdown — public conversion service + ezyarticle active-rendering integration

Markdown is a small but security-sensitive plugin: public/admin Markdown→HTML conversion APIs, editor static assets, ezyarticle editor/decorator integration, and a `convert_markdown_to_html` event contract. It is **not a sanitizer for untrusted input**.

> **Foundation first (the leverage rule).** Use the maintainer's [`ezy-author`](../../skills/upstream/ezy-author/SKILL.md) and [`ezy-verify`](../../skills/upstream/ezy-verify/SKILL.md) workflows for content authoring and rendering checks. This document adds the verified mechanism and risk layer those workflows do not document.

- **Marketplace version:** `0.2.6` · **deep-dived:** 2026-12-11
- **Evidence:** exact artifact decomposition across `0.2.0`–`0.2.6` + disposable sandbox runtime + browser click control
- **Independent cross-check:** unavailable; child sessions were blocked by `out_of_quota`
- **Deep-dive:** [markdown deep-dive](../research/markdown-deep-dive-2026-12-11.md)

## 1. Artifact and release delta

`markdown-0.2.6.zip` sha256 is `75ff0d95d67ad8a7b29216435d59a6e6a3de4c580c2e466d18434121e0b6b442` (159,564 bytes, 20 files). It contains an admin plugin (10 classes), shared sdk (38 classes), and web plugin (11 classes). No tables or migrations exist.

Verified versions are `0.2.0`–`0.2.6`. The decisive release fact is that `0.2.5 → 0.2.6` has **zero class-byte changes**; it adds admin syntax styling/messages/template metadata only. Therefore `0.2.6` is not a sanitizer, authorization, validation, or abuse-control hardening release.

## 2. Endpoint and authorization boundary

Public web exposes two equivalent unauthenticated aliases:

- `POST /api/v1/markdown/convert-to-html`
- `POST /markdown/api/v1/convert-to-html`

Admin exposes:

- `POST /markdown/api/v1/convert-to-html`

The admin API is `@Authenticated` but has no `@EzyFeature`; only the index view `GET /markdown/` is feature-gated by `markdown`. Anonymous admin conversion returned 401 and super-admin conversion returned 200. A low-privilege positive control remains unresolved, so do not claim more than the artifact proves.

Web conversion rejects nonblank input over 30,000 chars (`400 markdown overLength`). Admin conversion has no equivalent validator; a 30,001-char super-admin probe returned 200.

## 3. Conversion security — not a sanitizer

Runtime confirms:

- raw `<script>` and `<img onerror>` probes were entity-escaped in the tested forms
- raw `<a href="javascript:...">` survived verbatim
- raw `<a onclick="...">` survived verbatim
- raw `<iframe>` survived verbatim
- markdown link/image destinations retained `javascript:`-scheme-shaped prefixes
- input beginning `<!doctype` or `<html` was returned unchanged, including script-tag text

The correct model is therefore stronger than “blacklist-only escaping”: the custom parser is not a sanitizer and has a complete raw-document bypass. Treat all output as active HTML unless a downstream allowlist sanitizer is applied.

## 4. Ezyarticle integration is live

Markdown registers itself into post/page/comment editor managers, maps `MARKDOWN` content type, creates default setting `markdown_accept_content_types=MARKDOWN`, and decorates accepted content during rendering.

A temporary published MARKDOWN post rendered through the active ezyarticle-aware theme: markdown became `h2.markdown-heading` inside `post-content`; the generated link had exact href `javascript:window.__MD_POST_XSS=1`; clicking it in a real browser set `window.__MD_POST_XSS=1`. This is markdown-specific runtime confirmation that unsafe conversion reaches public rendering.

Hidden coupling: `module.properties` does not declare ezyarticle even though the plugin hard-imports ezyarticle editor/decorator classes. Treat markdown as ezyarticle-coupled in deployment and rollback planning.

## 5. Variables and event contract

`${name}` and `{{name}}` are variable templates. Public HTTP conversion passes an empty value map, so they vanish instead of remaining literal. The shared `convert_markdown_to_html` event contract accepts `markdown` plus optional `valueMap`; direct event invocation with non-empty values was not runtime-proven. Treat event-supplied values as raw substitutions unless independently encoded.

## 6. Static assets and editor behavior

Web public static assets include `editor.css`, `style.css`, and `editor.js`. Admin static assets include `editor.css`, `syntax.css`, and `editor.js`; unauthenticated admin asset requests redirect, while authenticated requests return 200. The stock editor puts converted HTML into a textarea-like field rather than directly rendering it there; the decisive active rendering path is ezyarticle content display, not the editor preview itself.

## 7. Persistence, migration, rollback

No plugin-owned tables or SQL migrations exist. Persistent state is only core setting `markdown_accept_content_types`.

Rollback is manual: deactivate/remove modules, restart runtimes, restore/remove the setting according to pre-install state, and inventory existing MARKDOWN posts/pages/comments because rendering/editor behavior will change. Markdown does not own or clean derived HTML content.

## 8. Operational guidance

- Never use this converter as a sanitizer for untrusted markdown.
- Prefer disabling or proxy-restricting public conversion endpoints unless required.
- Enforce URL-scheme policy (`http`, `https`, `/`) before rendering markdown-generated links/images.
- Add independent rate limiting/abuse controls; length validation is not enough.
- Treat admin conversion as broad authenticated-admin capability until upstream adds feature-level authorization and equivalent validation.
- Audit existing MARKDOWN content before uninstalling or changing `markdown_accept_content_types`.

## Evidence log

- **2026-12-11:** exact `0.2.0`–`0.2.6` artifact comparison; runtime alias/length/auth probes; XSS battery including full-document bypass; browser-confirmed javascript markdown-link execution in an ezyarticle post; cleanup verified. Full details in the [deep-dive](../research/markdown-deep-dive-2026-12-11.md).

[Back to the plugin index](README.md)
