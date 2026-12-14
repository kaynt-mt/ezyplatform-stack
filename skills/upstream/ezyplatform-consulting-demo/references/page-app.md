# Page apps on EzyArticle

A page app is one EzyArticle page of type `STANDALONE_PAGE`: a complete HTML document with its own CSS and JS, without the site header and footer. It is saved through `POST /ezyarticle/api/v1/posts/save-simply` and is live in seconds, with no build and no restart. It is the fastest way to show a business screen that no plugin has.

## Files (`consulting/<client>/apps/<slug>/`)

| File | Role |
|---|---|
| `index.html` | Shell: top bar, side nav, `#view`, modal, toast. Its markers are replaced by `app-build`/`app-push`: `<!-- @inline app.css -->`, `<!-- @config -->` (`window.EZY_DEMO`), `<!-- @seed -->` (`seed.json`), `<!-- @inline store.js -->` (the shared store from `<skill>/assets/store.js`), `<!-- @inline app.js -->` |
| `app.css` | Design tokens in `:root` (`--primary` = brand color) and components: cards, stats, table, badges, form, modal, details, timeline |
| `app.js` | `MESSAGES` (vi/en, add the client's languages), `NAV`, `ROUTES` (hash routes `#/<route>/<id>`), screens, forms, actions |
| `seed.json` | `{ "<collection>": [ {...}, ... ] }`, the sample data |
| `meta.json` | `slug`, `title`, `summary`, `store` (`local`/`api`), `language`, `roles` (`[{code, name, permissions}]`, `"*"` = all), `api.base`, `requirements` |
| `dist/content.html` | Built page (do not edit) |
| `.backups/` | Server versions saved before each push |

The template is a working purchase-request app (list with search and status filter, create form, details with approve/reject by role, history, dashboard). Rename and adapt it: change the collection, fields and statuses. Do not start from an empty file.

## Store API (`window.EzyDemo`)

```js
EzyDemo.list(col, {filter: {status: 'PENDING'} | fn, sort: '-createdAt', limit, offset})  // Promise<rows>
EzyDemo.get(col, id)              // Promise<row|null>
EzyDemo.save(col, item)           // create (no id) or update; sets id, createdAt, updatedAt
EzyDemo.remove(col, id)
EzyDemo.onChange(fn)              // {collection, action: create|update|remove|sync, item}; '__role' when the role changes
EzyDemo.currentRole() / setRole(code) / can(permission)
EzyDemo.defineApi(col, {always, list, get, save, remove, fromApi, toApi})
EzyDemo.request(method, url, body) // fetch JSON with the site session cookie
EzyDemo.escapeHtml(v), formatDate(ms, withTime), formatNumber(n, currency), uid()
```

- `store: local`: data is kept in `localStorage` under `ezydemo:<slug>:`. The seed is loaded on first open and again whenever `seed.json` changes (`seedVersion`), which **erases what users typed**. Change the seed only between demos, or warn the consultant. Other tabs of the same browser stay in sync. Other browsers and devices do not see the data. Say so.
- `store: api`: every collection calls `api.base + '/' + col` (contract below) unless a hook overrides it.
- `defineApi(col, {always: true, ...})`: this collection uses the API even in local mode. Use it to show **real** data from installed plugins while other collections stay local. Examples:
  - products through GraphQL: `list: (opts, request) => request('POST', '/api/v1/graphql', {query}).then(...)`;
  - a lead form saved by EzySupport: `save: item => request('POST', '/api/v1/contact-us', {...})`.

  First check the endpoint with `api-scan` on the web plugin jars and with `call GET ... --web`.
- The badge at the bottom shows "Bản demo / Demo", where the data lives, the role switcher and "reset sample data". Keep it on in front of clients (`meta.badge: false` only for screenshots the consultant asked for).

## Adding a screen (the usual change)

1. Add the collection to `seed.json` with 3-10 realistic rows (same people and departments as the other screens).
2. Add the strings to `MESSAGES` for every language.
3. Add `{path, label}` to `NAV` and a function to `ROUTES`. Copy `requestList` / `requestDetails` / `openForm` and change the fields.
4. Add the permissions the screen uses to the roles in `meta.json`.
5. `app-push <slug>`, open `<web>/<slug>#/<route>`.

## Quality rules (they are checked in front of the client)

- Escape every value put into HTML with `EzyDemo.escapeHtml` (`String(v)` for numbers that can be 0). Never build HTML from raw input.
- Mobile first: no horizontal scroll at 360-375 px, the nav collapses, tables scroll inside `.table-wrap`.
- Right-to-left safe: use logical CSS properties (`margin-inline-start`, `inset-inline-end`, `text-align: start`) and `unicode-bidi: plaintext` for user values. `app.js` sets `dir="rtl"` for `ar`, `he`, `fa`, `ur` (from `meta.language`). Add a `MESSAGES` block for every language the client uses: missing languages fall back to English.
- Money and dates come from `formatNumber`/`formatDate` with the client's currency and language. Store dates as epoch milliseconds.
- No external scripts or fonts unless needed: the demo must work on a slow meeting-room network. If a library is needed (charts), load one from a CDN with `defer`, and keep a fallback text.
- `<meta name="robots" content="noindex, nofollow">` stays: demo pages must not be indexed.
- Avoid `ezy:`/`th:` attributes in the page (the content type is `HTML`, not Thymeleaf).
- Keep the page under ~300 KB. Images go to the media library (`call` the upload API, or the `ezyplatform-landing-page` tool's `media-upload`), not into base64.

## API contract (for level 3, so the UI does not change)

A level 3 web plugin that replaces a page app's browser storage exposes, for each collection, under one base (e.g. `/api/v1/<client-module>`):

| Method | Path | Body / answer |
|---|---|---|
| GET | `<base>/<col>?limit=&nextPageToken=&<filters>` | `{items: [...], pageToken: {next, prev}, continuation: {hasNext, hasPrevious}}` (EzyPlatform pagination) or a plain array |
| GET | `<base>/<col>/<id>` | the item |
| POST | `<base>/<col>` | the item without `id` → the saved item |
| PUT | `<base>/<col>/<id>` | the changed fields → the saved item |
| DELETE | `<base>/<col>/<id>` | `204` |

- Field names are the same as in `seed.json`.
- Dates are epoch milliseconds.
- Money is returned as a string plus a formatted string.
- Status changes with business rules (approve, reject) can be separate endpoints: point the screen at them with a `defineApi` hook (`save`) instead of changing the screen.
- Permissions come from the signed-in user/admin on the server. The role switcher disappears in `api` mode only when `meta.roles` is emptied, so the real roles apply.

Then `app-push <slug> --store api`.
