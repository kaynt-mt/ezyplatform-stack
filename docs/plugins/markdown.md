# markdown

Markdown → HTML conversion service + editor assets. Tiny single-purpose plugin.

- **Marketplace version on core 1.6.1:** verified 2026-11-30 on sandbox (installed + activated).
- **Method:** dev-first; complete endpoint extraction.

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

## Known gaps

- Markdown dialect/extensions (GFM? tables? footnotes?) — unextracted ❓.
- Sanitization policy (which HTML tags/attributes survive) — security-relevant, unverified ❓ OQ candidate.
- Rate limiting/abuse protection on the web lane — unverified ❓.

## Evidence log — 2026-11-30

1. Complete route extraction: 1 API route per lane + 3 static asset routes.
2. Zero tables.

[Back to the plugin index](README.md)
