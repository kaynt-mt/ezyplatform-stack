# Frontend framework integration on EzyPlatform — hands-on verification

**Status:** `DONE_WITH_CONCERNS`
**Date:** 2026-12-18
**Scope:** disposable sandbox only; no repository, PR, marketplace, or production writes.
**Runtime:** EzyPlatform core image `ezyplatform-stack/core:1.6.3-1.5.8-4cd08df`, web lane on loopback, MySQL 8.0 disposable container.
**Fixture:** disposable `frontlab` web plugin, fixture zip SHA-256 `f0ec8ef13a87d9e8c184cb43c4c52c276d61be3509075e36d118ba18d2bb7bbd`, jar SHA-256 `4d9c58513d2a1e39228da0506ffcc76ca86c0e2bbc9c214b11d208abac6be301`.

Evidence labels: **VERIFIED** means executed in the sandbox or directly observed in artifact bytes; **INFERRED** means a reasoned design conclusion; **UNVERIFIED** means not executed or inaccessible. “Verified negative” marketplace statements cover only the 45 valid free current artifacts that were downloadable and scanned; paid artifacts were inaccessible.

---

## Executive verdict

1. **Vue global-build widgets are viable and low-friction.** VERIFIED: Vue 3.5.13 global production build mounted inside a server-rendered Thymeleaf page and performed real authenticated CRUD against the plugin API. Vue `{{ }}` interpolation and directives survived Thymeleaf unchanged in normal HTML body content.
2. **No active upstream Vue usage was found in accessible marketplace artifacts.** VERIFIED negative with scope limit: `semi-theme 1.0.2` ships a large `semi-ui-vue.js` library and sourcemap, but no shipped template references it, and the bundle is an ESM library importing bare `vue`; that is not evidence of a working upstream Vue integration. The `vue` hit in ezyarticle's Mermaid bundle is an unrelated internal minified function name.
3. **React islands are viable and upstream-proven.** VERIFIED: the fixture React island mounted exactly once through `ReactDOM.createRoot`; upstream `ezychat 0.4.4` actively embeds React/ReactDOM plus a precompiled `list.min.js` in both web and admin templates through `ezy:vsrc`.
4. **Three.js works when self-hosted as plugin static content.** VERIFIED: self-hosted Three r149 rendered a WebGL cube in the fixture. No scanned free marketplace artifact actively ships/uses Three.js.
5. **The decisive constraint is browser-auth, not framework mounting.** VERIFIED: same-origin web cookies and normal ezylogin user access tokens authenticate custom `@Authenticated` plugin APIs. A browser OIDC/SSO access token issued by `/ezylogin/sso/user` **does not** authenticate those APIs. Browser SSO also lacks PKCE in the user-lane controller. Therefore a pure external SPA cannot safely use stock browser SSO as a public-client login plus stock plugin `@Authenticated` resource APIs.
6. **Full SPA on-platform is possible only with explicit routing and smoke-test discipline.** VERIFIED: explicit `/spa` and `/spa/{section}` routes can return the same shell, but `/spa/a/b` did not match the one-segment route and fell into the platform HTTP-200 HTML not-found behavior. Prefer hash routing or explicit depth routes unless a verified multi-segment wildcard mechanism is designed.
7. **Recommendation:** for a new platform-integrated project, use the idiomatic **server-rendered Thymeleaf shell + API-driven islands**. Choose Vue global build for no-build simplicity, or React+TypeScript when the team already needs a build pipeline. Treat full SPA as a separate system boundary requiring external hosting, strict CORS/token custody, and a backend/resource-server design.

---

## 1. Vue 3 global-build widget pattern

### Runtime evidence — VERIFIED

The disposable plugin served `/frontlab` using a normal Thymeleaf view with `layout:decorate="~{ezytheme}"`. It self-hosted:

- `vue.global.prod.js` — Vue 3.5.13, SHA-256 `c459ba7cc8db65c982589fa5d64c7ff478877e8e5b0fd75683207cec6a4e89e8`
- plugin-local `frontlab-vue.js`

Browser evidence shows:

- anonymous page renders, Vue mounts, API returns HTTP 401 state;
- authenticated page renders `authenticated-user-1`;
- item create produced visible item `#3 v1`;
- rename updated it to `v2`;
- delete removed it;
- server logs show `GET 200`, `POST 200`, validation failure `POST 400`, `PUT 200`, `DELETE 204` on the fixture API.

The browser contact sheet attached with this report captures anonymous/authenticated states, raw template source, create/rename/delete, nested SPA shell behavior, and the HTTP-200 HTML 404 trap.

### Thymeleaf/Vue delimiter interaction — VERIFIED for normal HTML body templates

The server-rendered response still contained these exact source constructs:

```html
{{ message }}
{{ authLabel }}
v-for="item in items"
v-on:submit.prevent
```

At the same time Thymeleaf variables such as the server marker rendered correctly. Therefore there is **no delimiter conflict for Vue interpolation in ordinary HTML body content** in the tested path.

Practical limits, INFERRED from Thymeleaf semantics rather than separately exploited:

- Do not place Vue template text inside `th:text`, `th:utext`, `th:attr`, or other Thymeleaf-processed attributes.
- Do not enable `th:inline` on scripts containing Vue or JS syntax unless deliberately escaped; Thymeleaf inline expressions use `[[...]]`/`[(...)]`, not Vue `{{ }}`, but inline processing still adds a second template language and is unnecessary.
- Use `v-bind:` for attributes rather than raw `{{ }}` interpolation in attributes, matching normal Vue rules.

### Upstream Vue evidence — VERIFIED negative in accessible artifacts, with an important dead asset

Forty-five valid current free marketplace zips were recursively scanned, including nested jars/resources/templates/static files.

Results:

| artifact | evidence | interpretation |
|---|---|---|
| `semi-theme 1.0.2` | ships `semi-ui-vue.js` (3.9 MB) and sourcemap (11.2 MB) | Vue-dependent component library asset exists |
| `semi-theme 1.0.2` | no template/static reference to `semi-ui-vue.js`; menu entries commented out; bundle starts with `import ... from "vue"` | **not active runtime evidence**; direct browser use would also need a Vue module resolution/import map or bundling step |
| `ezyarticle 1.5.9` | `vue` substring in Mermaid minified internals | false positive, not Vue framework |
| all other scanned free artifacts | no Vue filename/content evidence | no active use found |

Exact Vue version used by upstream cannot be established because `semi-ui-vue.js` imports Vue externally rather than bundling it, and no active usage was found. Paid themes/apps were not accessible, so this is not a marketplace-wide proof.

### Vue verdict

**VERIFIED viable as a custom integration pattern; not verified as an upstream runtime pattern.** Upstream ships signs of Vue-oriented assets, but accessible artifacts do not prove upstream actually operates a Vue widget.

---

## 2. React island and SPA boundary

### Fixture React island — VERIFIED

The fixture mounted this island in the same server-rendered page:

```javascript
ReactDOM.createRoot(document.getElementById('react-island')).render(e(Island));
```

Runtime browser instrumentation counted exactly one `ReactDOM.createRoot` invocation during a real load and observed `react-authenticated-user-1`. The test deliberately used no JSX and no build step to isolate the platform boundary. A realistic React+TypeScript implementation still needs an external build step.

### Upstream React evidence — VERIFIED

`ezychat 0.4.4` actively uses React in both lanes:

```html
<script ezy:vsrc="/ezychat/js/react.production.min.js"></script>
<script ezy:vsrc="/ezychat/js/react-dom.production.min.js"></script>
<script ezy:vsrc="/ezychat/js/list.min.js"></script>
```

and initializes page-specific islands:

```javascript
ezychat.initSupportSection('chatSection');
ezychat.initChatSection('chatSection');
```

Artifact details:

- `react.production.min.js`: 10,737 bytes, SHA-256 `8d9ed11080ad8f77c16c19899d56a20b959f6012ea876c87adc4461b7dee6908`, version string `18.1.0`
- `react-dom.production.min.js`: 131,676 bytes, SHA-256 `05e96d5d177d834a1cad34c74c79352f0df883f5b2f32aca33443219c3547e58`, version string `18.1.0-next-22edb9f77-20220426`
- `list.min.js`: 765,249 bytes, SHA-256 `184fc450261bb8a9d8eab794ab787e08859458b0b2285bc81a4b4ec058c350cf`
- `list.min.js` is a precompiled UMD-style webpack bundle with React/ReactDOM externals and uses `createRoot` once.
- The plugin ships no package.json/TypeScript source; the build happens outside the artifact.

`graphql 0.3.3` also contains React 18.3.1 inside `swagger-ui-bundle.js`, but that is a vendor documentation UI bundle, not evidence of an application integration pattern.

### Build/deploy pattern — INFERRED from artifact plus fixture runtime

For React+TypeScript:

1. Build outside the platform with Vite/esbuild/webpack/tsc.
2. Type-check at build time; output plain JS.
3. Either bundle React into the island output or configure React/ReactDOM as externals and load pinned global React/ReactDOM first, as ezychat does.
4. Copy final `.js`/`.css` files into the plugin at `resources/static/<plugin>/...
5. Reference them from Thymeleaf with `ezy:vsrc`/`ezy:vhref`.
6. Restart/redeploy the plugin lane after package installation or update.
7. Smoke-test DOM markers and API behavior, never HTTP status alone.

`ezy:vsrc` rewrote fixture asset URLs to `/frontlab/js/<file>?v=<timestamp>`. Static responses observed no `Cache-Control` or ETag headers, so the query string is a cache-busting mechanism but not a complete cache-policy design. Production should still define proxy/browser caching explicitly.

### SPA boundary — VERIFIED constraints

The fixture controller explicitly mapped:

```java
@DoGet("/frontlab/spa")
@DoGet("/frontlab/spa/{section}")
```

Both paths returned byte-identical shell HTML:

- SHA-256 `ef85a79a00ca1fb151559773e35e0d3660c8db7459661b9e356a0cb646856d81`

But `/frontlab/spa/a/b` did **not** match the one-segment route. It returned the themed not-found HTML with HTTP 200. Likewise, `/frontlab/definitely-missing.js` and root bogus paths returned HTTP 200 `text/html` not-found pages rather than a 404 status or JS error.

Consequences:

- Smoke tests must assert exact shell hash/title/DOM marker/content length, not status.
- Deep path-based SPA routing requires explicit controller mappings for every supported depth, a verified multi-segment wildcard mechanism, external hosting, or hash routing.
- Hash routing (`/frontlab/spa#/section/subsection`) is the cheapest robust on-platform pattern because the server only sees `/frontlab/spa`.

### Hosting surface comparison — VERIFIED/INFERRED

| surface | evidence | recommendation |
|---|---|---|
| plugin `resources/static` | VERIFIED working; integrated with `ezy:vsrc`; same origin; deployment/versioning aligned with plugin | **preferred** for islands/widgets |
| theme `lib`/static tree | documented platform surface; not needed by fixture | appropriate for truly theme-wide assets, but couples framework runtime to theme lifecycle |
| media library | VERIFIED technically possible only after weakening MIME settings and restarting | **not recommended** for executable JS |
| external static host/CDN | not runtime-tested | architecturally best for a true standalone SPA, but requires the auth/CORS design below |

Media-library evidence: default accepted MIME values were `image/png,image/jpeg,image/vnd.microsoft.icon`; JS upload returned `400 {"fileType":"invalid"}`. Setting accepted MIME to wildcard `*` did not take effect until restart; after restart upload succeeded and `/api/v1/media/<content-hash>.js` served `text/javascript`. This proves capability, not suitability: it weakens upload policy and stores executable code in user/content infrastructure.

---

## 3. Three.js embedding

**VERIFIED:** self-hosted `three.min.js` revision 149 rendered a wireframe WebGL cube. The page displayed `three-rendered-revision-149`; the canvas visibly rendered in both anonymous and authenticated browser states.

Supply-chain guidance:

- Pin an exact Three version.
- Verify SHA-256 before packaging.
- Store in plugin static resources or theme static resources.
- Serve same-origin through platform static handling.
- Do not use an unpinned CDN.
- Do not use the media library for executable JS except in a controlled, explicitly accepted risk model.

No active Three.js use was found in scanned free marketplace artifacts. Paid artifacts remain UNVERIFIED.

One important platform caveat: the stock server-rendered shell used in the sandbox itself references third-party CDN CSS/JS/fonts for the base theme. Even if a plugin self-hosts Vue/React/Three correctly, a strict supply-chain deployment must audit and replace or proxy those theme-level dependencies too.

---

## 4. Authentication and CORS for client-side JavaScript

### What works — VERIFIED

| credential | custom web-lane `@Authenticated` API result |
|---|---|
| no credential | `401 {"token":"invalid"}` |
| same-origin web login cookie | `200`, authenticated user id 1 |
| normal ezylogin user access token as `Authorization: Bearer` | `200`, authenticated user id 1 |
| browser SSO/OIDC access token as bearer | **not accepted**: whoami `authenticated:false/userId:null`; secure API `401 {"token":"invalid"}` |

The normal user login response also returns the access token in JSON, so a same-origin SPA-ish widget can use either cookies or bearer tokens. Cookies are the simplest same-origin widget path; bearer tokens are useful for non-browser clients but introduce token custody/XSS risk in browser JavaScript.

### OIDC/SSO boundary — VERIFIED

The full user SSO round trip was executed:

1. `/ezylogin/sso/user/oauth2/authorize` returned 302 to the registered redirect URI with `code` and preserved `state`.
2. `/oauth2/token` returned Bearer access token, refresh token, and RSA-signed ID token; access expiry was 300 seconds.
3. `/oauth2/userinfo` returned `sub`, email, display name, and email verification.
4. `/oauth2/introspect` returned `active:true` with scope `openid profile email`.

However that OIDC bearer token did **not** authenticate the fixture's stock plugin API. Therefore:

- ezylogin SSO can authenticate a client to the identity provider endpoints;
- stock web plugin `@Authenticated` uses the platform user-token/cookie lane, not arbitrary SSO bearer tokens;
- an external SPA resource-server design would need a custom validator/filter/plugin API design or a backend/BFF exchanging/mapping identity.

Artifact inspection of the user SSO authorize/token controllers shows no `code_challenge` or `code_verifier` parameter. This matches the existing ezylogin deep-dive conclusion: browser SSO is **not a public-client-safe PKCE flow**. The stronger CLI device flow is separate and is not a drop-in browser SPA flow.

### Cookie and CSRF posture — VERIFIED in this runtime

Login emitted `accessToken` and `accessTokenExpiredAt` cookies without `SameSite` or `Secure`; in this runtime `accessToken` also lacked `HttpOnly`, and the token was returned in the JSON body. Cookie-authenticated `POST`, `PUT`, and `DELETE` mutations succeeded without any CSRF header in the fixture.

Implications:

- XSS is critical: readable/copyable bearer credentials plus token-in-response means injected JS can exfiltrate durable credentials.
- CSRF defense currently depends on browser SameSite defaults and deployment constraints, not an explicit platform CSRF token observed in this fixture.
- Production should terminate TLS, consider explicit cookie policy hardening upstream/reverse-proxy controls, avoid exposing bearer tokens to browser JS when same-origin cookies suffice, and sanitize/escape all rendered user content.

### CORS — VERIFIED, confirms existing platform finding

Preflight to the fixture API with `Origin: https://evil.example` returned:

```text
Access-Control-Allow-Origin: https://evil.example
Access-Control-Allow-Credentials: true
Access-Control-Allow-Methods: GET,HEAD,POST,PUT,DELETE,CONNECT,TRACE,PATCH,OPTIONS
Access-Control-Allow-Headers: content-type,authorization
```

A credentialed cross-origin-shaped request with the cookie manually supplied returned `200` and `authenticated:true`. This confirms the already documented reflect-any-origin CORS misconfiguration. The exploit nuance remains important: modern browsers generally treat cookies without SameSite as Lax and do not attach them to cross-site XHR, so cookie exploitation is partly browser-default dependent. Bearer-token custody is more dangerous because preflight explicitly allows `authorization`.

**Operational requirement:** override CORS at a controlled reverse proxy; never rely on stock reflected CORS in production.

### Auth verdict for architecture choice

- **Same-origin Thymeleaf+island:** use cookies with `fetch(..., {credentials:'same-origin'})`. Viable today.
- **Same-origin plugin API from external SPA hosted under another domain:** possible with bearer tokens but unsafe under stock CORS/token custody unless carefully designed.
- **Pure external SPA + stock plugin APIs:** not recommended. OIDC SSO bearer tokens do not authenticate stock plugin APIs and browser SSO lacks PKCE.
- **Production SPA requiring separation:** use a backend/BFF or implement a deliberate resource-server token validation layer, strict CORS, CSP, XSS controls, and refresh-token custody design.

---

## 5. TypeScript pattern — documented only, per scope

TypeScript is compile-time only; EzyPlatform neither compiles nor type-checks browser assets. Suitable production pattern:

1. Keep frontend source in the plugin/app repository.
2. Run `tsc --noEmit` or framework type checking in CI.
3. Bundle with Vite/esbuild/webpack into plain browser JS.
4. Emit deterministic fingerprinted files or rely on `ezy:vsrc` query busting.
5. Copy generated assets into plugin static resources during the plugin build/package step.
6. Never ship TypeScript source directly to the browser or depend on runtime transpilation.

React+TypeScript is therefore a build-pipeline choice; Vue global-build widgets can remain no-build if desired, although TypeScript can still be used externally for larger Vue applications.

---

## RUNBOOK DRAFT A — Vue global-build widget in a plugin

1. **Choose the boundary:** server-rendered Thymeleaf page owns layout, permissions, initial server variables, SEO/metadata; Vue owns only a scoped interactive `<div>`.
2. **Vendor Vue:** download exact `vue.global.prod.js` version, record SHA-256, copy into `resources/static/<plugin>/js/`.
3. **Template:** use normal Thymeleaf layout inheritance; write Vue templates in HTML body only; avoid `th:inline` and Thymeleaf-processed attributes around Vue syntax.
4. **Reference assets:** `<script ezy:vsrc="/<plugin>/js/vue.global.prod.js"></script>` followed by plugin widget JS.
5. **Mount narrowly:** `Vue.createApp(...).mount('#unique-widget-id')`; never mount on `body` or the whole server page.
6. **APIs:** expose plugin endpoints under `/<plugin>/api/v1`; use `@Authenticatable` when anonymous rendering is allowed and `@Authenticated` for mutation/private endpoints.
7. **Browser calls:** use `fetch(url, {credentials:'same-origin'})`; handle exact 401 JSON rather than treating HTTP 200 as success.
8. **Validation/ownership:** implement server-side validation and object-owner checks; the UI is never authorization.
9. **Smoke test:** assert server marker, raw template transformation as appropriate, widget DOM marker, API response body, and mutation outcome. Do not assert only HTTP 200.
10. **Supply chain:** audit base theme CDN dependencies as well as plugin dependencies.

---

## RUNBOOK DRAFT B — React/TypeScript island in a plugin

1. **Build externally:** maintain React/TypeScript source outside the plugin resource tree; use Vite/esbuild/webpack and `tsc` in CI.
2. **Choose runtime packaging:** either bundle React into the island or copy exact pinned React/ReactDOM UMD files and mark them externals. The upstream ezychat artifact proves the external/global pattern.
3. **Package output:** copy generated `.js`/`.css` into `resources/static/<plugin>/`; include hashes in the artifact/build manifest.
4. **Mount exactly once:** use a unique root element and `createRoot`; do not mount multiple roots over the same node.
5. **Cache busting:** reference with `ezy:vsrc`/`ezy:vhref`; define real cache policy at the proxy because observed static responses lack explicit cache headers.
6. **API auth:** same-origin cookie-first; use bearer only when cross-site/non-browser use justifies token custody risk.
7. **Verification:** browser-drive create/update/delete and count mount/render behavior; capture exact statuses and bodies.
8. **TypeScript:** treat type checking as CI/build evidence, not runtime evidence.

---

## RUNBOOK DRAFT C — full SPA boundary

Preferred ordering:

1. **Avoid full SPA unless necessary.** Use islands inside server-rendered pages for platform-integrated applications.
2. **If only light SPA behavior is needed on-platform:** serve a shell at one explicit route and use hash routing. This avoids unverified multi-segment wildcard behavior and the catch-all trap.
3. **If path routing is required on-platform:** implement and verify explicit mappings for every route depth, or first prove a safe multi-segment wildcard mechanism. Smoke-test exact shell hash/title/content because missing paths still return HTTP 200 HTML.
4. **If a true external SPA is required:** host static assets on an controlled external host/CDN; do not use media library JS hosting.
5. **Auth design before implementation:** stock browser SSO is not public-client PKCE and SSO bearer tokens do not authenticate stock plugin `@Authenticated` APIs. Choose one:
   - BFF/backend session broker that talks to platform APIs server-side;
   - custom resource-server validation layer that deliberately accepts OIDC tokens and enforces audience/scope/expiry;
   - same-origin deployment so normal platform cookies are the intended mechanism.
6. **CORS:** replace reflected CORS at the reverse proxy with exact origins. Never combine reflected origins with credentials in production.
7. **Token custody:** prefer cookies/BFF over browser-local bearer tokens. If bearer tokens are unavoidable, hardened XSS/CSP controls are mandatory.
8. **Smoke tests:** check shell hash/title/DOM markers and API JSON bodies; never trust status 200.

---

## Probe matrix summary

| probe | result |
|---|---|
| anonymous `GET /frontlab` | 200 HTML, server marker present, raw Vue syntax present |
| anonymous secure API | 401 `{"token":"invalid"}` |
| cookie `whoami` | 200 `authenticated:true`, user id 1 |
| normal user bearer create | 200 item id 2 owner id 1 |
| blank item create | 400 `{"name":"invalid"}` |
| browser Vue CRUD | create/rename/delete visually and server-log verified |
| React island | exactly one `createRoot`, authenticated user 1 |
| Three.js | rendered, revision 149 |
| OIDC authorize/token/userinfo/introspect | worked |
| OIDC bearer on plugin API | not accepted; secure API 401 |
| CORS preflight | reflected arbitrary origin, credentials true, broad methods |
| credentialed CORS-shaped request with cookie | server accepted and returned authenticated JSON |
| `/frontlab/spa` and one nested segment | byte-identical shell |
| two nested segments | HTTP-200 themed not-found, not shell |
| bogus `.js` path | HTTP-200 HTML not-found |
| plugin static JS | 200 `text/javascript`, no explicit cache headers observed |
| media JS default policy | 400 `fileType invalid` |
| media JS wildcard after restart | upload/serve worked, unsafe/not recommended |

---

## Cleanup and residue

Completed:

- `frontlab` web plugin deactivated and removed; plugin directory absent.
- `/frontlab` no longer serves the fixture after deactivation; it falls back to the themed HTTP-200 not-found page.
- Fixture user, user token/meta/role rows, OAuth client/code/token rows, and media DB rows deleted.
- Uploaded fixture PNG/JS files deleted from upload directories.
- MIME settings restored to `image/png,image/jpeg,image/vnd.microsoft.icon` for admin and web lanes.
- No repository, PR, marketplace, or production writes occurred.

Residual state:

- The disposable sandbox still exists with ordinary logs/database state and previously installed dependency plugins (`ezyarticle`, `ezymail`, `ezylogin`) needed for the test environment.
- Local scratch credential files and unredacted token captures were deleted after the redacted evidence bundle was produced.

---

## UNVERIFIED / open items

1. Paid marketplace artifacts may contain real Vue/Three integrations; they were inaccessible.
2. No production React+TypeScript compiler pipeline was executed; the platform integration boundary and upstream prebuilt pattern are verified, not a full application build.
3. Multi-segment wildcard server routing was not verified. Use hash routing or explicit mappings until proven.
4. Browser cross-site cookie behavior was not replayed in a full multi-site browser matrix. Server reflection/acceptance is verified; exploitability depends on browser SameSite behavior and token custody.
5. A custom OIDC resource-server/filter was not implemented. Stock `@Authenticated` does not accept SSO bearer tokens.
6. Theme-level third-party CDN dependencies need separate production supply-chain review; fixing only framework assets does not make the whole page self-hosted.

---

## Bottom-line decision guidance

- **Choose Vue global-build islands** when the team wants minimal tooling, fast integration, and small interactive widgets inside platform pages.
- **Choose React+TypeScript islands** when the application complexity justifies a real build pipeline; upstream ezychat proves this general architecture.
- **Choose Three.js as an island** only, self-hosted and scoped; do not make the platform page itself a client-rendered app because of WebGL.
- **Do not choose full SPA as the default EzyPlatform architecture.** The framework mounting is easy; the safe auth/routing/CORS boundary is the expensive part.
