# Markdown 0.2.6 runtime cross-check — 2026-12-11

**Status: DONE_WITH_CONCERNS (parent-only).** Independent runtime lane creation failed with `out_of_quota`; this report records parent-controlled positive/negative controls in the disposable ezyblog sandbox. No production system or real credentials were used.

## Positive controls

Manual install/activation succeeded; after restart admin/web health returned 200/200. Both public aliases were live:

- `POST /api/v1/markdown/convert-to-html`
- `POST /markdown/api/v1/convert-to-html`

Across 12 compared probe cases the aliases returned identical status and HTML. Basic heading/bold/emphasis conversion worked. Empty/missing markdown returned empty HTML; numeric JSON input was coerced into text. Web static editor assets were public; unauthenticated admin static assets redirected while authenticated admin requests returned 200.

The web length boundary was exact in the probe: 30,000 chars returned 200 and 30,001 returned `400 {"markdown":"overLength"}`. Anonymous admin conversion returned 401; super-admin conversion returned 200.

## Negative controls and decisive findings

### Admin lane lacks the web length validator

A super-admin conversion request with 30,001 chars returned 200. This matches the artifact: web uses `WebMarkdownValidator`, while admin calls the converter directly. This is not proof of exploitability by low-privilege admins; it is proof that the admin lane has a different resource boundary.

### Sanitizer battery

Runtime output confirms the converter is unsafe for untrusted input:

- raw `<script>` and raw `<img onerror>` were entity-escaped in these probes
- raw `<a href="javascript:...">` survived verbatim
- raw `<a onclick="...">` survived verbatim
- raw `<iframe>` survived verbatim
- markdown link/image destinations retained `javascript:`-scheme-shaped prefixes
- full `<!doctype html>` and `<html>` inputs were returned unchanged, including script-tag text

Thus the correct claim is not merely “small blacklist”; it is “not a sanitizer, with a complete raw-document bypass.”

### Variables disappear on the public HTTP path

`hello ${name} and {{name}}` rendered as `hello  and ` because the HTTP controller passes an empty value map. This is a functional correctness boundary. The event contract supports a caller-provided `valueMap`, but direct event invocation with values was not proven.

### Ezyarticle rendering integration executes active markdown links

A temporary published `MARKDOWN` post fixture rendered through the active ezyarticle-aware theme. Its markdown source converted into `h2.markdown-heading` inside `post-content`, proving the decorator integration is live rather than theoretical. The generated link had exact href `javascript:window.__MD_POST_XSS=1`; a real browser click set `window.__MD_POST_XSS=1`. This is markdown-specific runtime confirmation that unsafe conversion reaches public active rendering.

## Cleanup verification

After probes:

- original admin/web plugin activation files were restored
- `admin/plugins/markdown` and `web/plugins/markdown` were removed and the container restarted
- temporary markdown fixture post was removed
- temporary `markdown_accept_content_types` setting was removed because it did not exist before the probe
- the attempted low-privilege fixture admin/token/role rows were removed
- final counts for fixture admin/settings/post were all zero
- admin/web health was 200/200

## Not runtime-proven

- A low-privilege admin positive control for the coarse `@Authenticated` API. The manually inserted fixture token did not authenticate, so this remains artifact-only rather than runtime-confirmed.
- Direct `convert_markdown_to_html` event invocation with non-empty `valueMap`.
- Computational complexity of adversarial nested markdown under the web cap or uncapped admin lane.
- Exhaustive CommonMark/GFM conformance.
