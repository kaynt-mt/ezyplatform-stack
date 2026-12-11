# markdown

Markdown → HTML conversion service + editor assets. Tiny single-purpose plugin.

- **Marketplace version on core 1.6.1:** verified 2026-11-30 on sandbox (installed + activated).
- **Method:** dev-first; complete endpoint extraction.

> **Additional 1.6.3 artifact fact:** settings key `markdown_accept_content_types` controls accepted conversion input types. Re-run the prior XSS probe battery on core 1.6.3 before treating the old security results as current.

---

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Markdown→HTML conversion API | ✅ routes | `POST /markdown/api/v1/convert-to-html` (admin lane) + `POST /api/v1/markdown/convert-to-html` (web lane) — server-side markdown rendering as a service |
| Editor static assets | ✅ routes | `GET /markdown/css/editor.css` `/markdown/css/style.css` `/markdown/js/editor.js` — ships a browser editor (JS+CSS) usable in admin/web authoring UIs |

## Complete endpoint inventory

| Lane | Method+Path | Purpose |
|---|---|---|
| admin | `POST /markdown/api/v1/convert-to-html` | render markdown to sanitized HTML |
| web | `POST /api/v1/markdown/convert-to-html` | same, user-facing |
| web | `GET/HEAD /markdown/css/editor.css` `/markdown/css/style.css` `/markdown/js/editor.js` | editor static resources |

Total: 1 API route per lane + 3 static assets. That is the entire plugin.

## Entity model

No tables, no state — pure function plugin.

## Integration surfaces + composable behaviors

- Any plugin composing rich-text content (ezyarticle posts, ezycrm event descriptions, task issue bodies) can render markdown server-side through this API rather than shipping its own renderer — consistent HTML sanitization in one place.
- The editor assets mean admin UIs can embed a markdown editor without bundling one.

## Sanitization policy — verified 2026-11-30 (OQ-41 resolved): blacklist-only, treat as XSS risk

Probed live on the sandbox with an XSS battery through `POST /markdown/api/v1/convert-to-html`
(contract: body `{"markdown": "..."}` → `{"html": "..."}`). The renderer is **not a safe
sanitizer for untrusted input**. It HTML-escapes only a small blacklist of raw tags and lets
dangerous vectors through:

| Input | Output | Verdict |
|---|---|---|
| `<script>alert(1)</script>` | `&lt;script&gt;...` (escaped) | blocked |
| `<img src=x onerror=alert(1)>` | `&lt;img ...&gt;` (escaped) | blocked |
| `<svg onload=alert(1)>` | `&lt;svg ...&gt;` (escaped) | blocked |
| `<a href="javascript:alert(1)">x</a>` | **passes through verbatim** | ⚠ javascript: URL executable |
| `[x](javascript:alert(1))` (md link) | **`<a href="javascript:alert(1...`** | ⚠ javascript: URL executable |
| `<a href="#" onclick="alert(1)">x</a>` | **passes through verbatim** | ⚠ event handler executable |
| `<p onmouseover="alert(1)">x</p>` | **passes through verbatim** | ⚠ event handler executable |
| `<iframe src=evil></iframe>` | **passes through verbatim** | ⚠ arbitrary embed |
| `<div style="color:red">x</div>` | passes through verbatim | styling allowed |
| `<b>hi</b>`, `**bold**`, `*it*`, `~~s~~`, tables, fenced code | rendered correctly | benign features work |

**Implication:** the escaping is a small **blacklist** (`script`/`img`/`svg` raw tags),
not an allowlist. `javascript:` URLs, event-handler attributes, and `<iframe>` all survive.
Any plugin that renders **untrusted** user-supplied markdown through this service is exposed
to stored XSS. If the input is author-trusted only (admin-authored content), the risk is low;
if end users can supply markdown, sanitize again downstream or do not use this renderer for
their input. GFM features (tables, strikethrough, fenced code) work.

## Known gaps

- Rate limiting/abuse protection on the web lane — unverified ❓. Given the renderer is not a
  sanitizer, an open unauthenticated web-lane endpoint is also an abuse surface.

## Evidence log — 2026-11-30

1. Complete route extraction: 1 API route per lane + 3 static asset routes.
2. Zero tables.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

`markdown 0.2.6` is still a stateless converter with no tables. The artifact confirms web/admin controllers plus event-handler conversion contracts that other plugins can reuse instead of calling HTTP endpoints. The runtime-verified blacklist-only sanitization caveat remains the controlling security fact: treat rendered output as XSS-unsafe unless the consumer sanitizes again. Endpoint authentication/rate limiting and exact markdown extension support remain open. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#5-markdown).


[Back to the plugin index](README.md)
