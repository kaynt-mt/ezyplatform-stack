# Frontend guidance — what to use when building UI on EzyPlatform

> **Track A — how-to / decision routing.** Answers *"when I build frontend for
> EzyPlatform, what should I use and why?"* This is a **decision document**: it
> routes between three sources of knowledge — (1) what the platform itself
> already supports best, (2) the corpus's verified evidence, and (3) Google's
> Modern Web Guidance (MWG) for the browser-native techniques the platform does
> not cover. For the evidence behind every claim, follow the citations; unknowns
> are marked **[NEEDS VERIFICATION]** and registered in
> [open-questions.md](open-questions.md).

This document exists because frontend work on EzyPlatform sits at the
intersection of three bodies of knowledge that no single source covers:

- **The platform's own strengths** — things EzyPlatform already does well that
  you should *reuse, not rebuild* (CMS publishing, theme inheritance, admin
  shell, identity/OIDC, captcha, media pipeline).
- **The corpus's verified truth** — what the platform *actually* does, including
  traps that no amount of good frontend technique will save you from.
- **Modern Web Guidance (MWG)** — Google Chrome team's 214-guide browser-native
  corpus, installed locally at `.agents/skills/modern-web-guidance/guides/`,
  covering the HTML/CSS/JS craft the platform docs never teach.

The short version: **use the platform for what it covers, use MWG for the
browser-native craft it doesn't, and never let either one override the corpus's
verified traps.**

---

## 1. The three lanes — pick yours first

EzyPlatform frontend is not one surface. The right knowledge source depends on
which lane you are in:

| Lane | What you're building | Governing constraints | Start with |
|---|---|---|---|
| **Content pages & fragments** | Raw HTML documents authored through the CMS (landing pages, posts, page fragments) | No build step; output is verbatim browser HTML; multi-language by design; no CSP | §2 + §4 |
| **Themes & plugin web UIs** | Thymeleaf templates + static resources inside the theme rendering pipeline | Layout inheritance (`layout:decorate="~{ezytheme}"`); `ezy:` dialect attributes; theme coupling requirements | §3 + §4 |
| **Plugin admin UIs** | Screens inside the fixed admin shell | **Guaranteed** AdminLTE 3 + Bootstrap 4 + jQuery 3.x + DataTables + Font Awesome 5; `layout:decorate="~{ezyadmin}"`; `ezyadmin` JS helper on every page | §5 |

A fourth lane — **realtime/socket browser clients** — exists but is thin on
verified client-side evidence (the wire protocol is proven; the browser JS SDK
`ezyclient-1.0.3.min.js` is shipped but its API surface is unextracted
**[NEEDS VERIFICATION]**). Treat socket frontend work as needing its own
verification pass before committing to a design.

---

## 2. Content pages & fragments — the strongest, most-proven surface

This is what the platform supports *best* overall. The sync → edit → preview →
approve → publish → verify workflow is mature upstream tooling, and entire pages
are creatable with only an admin token — no Java, no deploy.

### 2.1 Use the platform for

- **Programmatic publishing** — `POST /ezyarticle/api/v1/posts/add` with
  `{"title","content","contentType":"HTML","status":"PUBLISHED"}` (dev-verified;
  note `status` defaults to DRAFT). Do not build your own publishing mechanism.
- **Fragment composition** — discover slots first via
  `GET /ezyarticle/api/v1/pages/fragments` (20 page names → 37 slots) before
  writing markup. The composition model is explicit and enumerable.
- **Media library + cache busting** — upload-then-reference is mandatory
  (`/api/v1/media/<name>` 404s until uploaded); use `?v=<mtime>` cache busting.
  Do not data-URL embed images — the measured cost is real (~385 KB on a
  production homepage, duplicated per language).
- **Contact/form intake** — `POST /api/v1/contact-us` is turnkey form intake
  into an admin inbox. Reuse it before building a custom form backend. **But
  see the traps below** — delivery depends on EzyMail actually being configured.
- **Captcha** — proof-of-work captcha (self-hosted, no third party) plus
  reCAPTCHA machinery ship as drop-in frontend assets protecting every public
  form. Do not hand-roll spam protection.

### 2.2 Use MWG for the craft the platform doesn't teach

The platform gives you a publishing pipeline and a runtime; it says nothing
about how to write a *good* HTML document. That is MWG's entire job. The
highest-value guides for content pages, in order:

| MWG guide | Why for content pages | Cost |
|---|---|---|
| `forms` | Validation-timing matrix, selection-control decision matrix, autofill attributes — directly upgrades every contact/lead form | ~30 KB read |
| `optimize-image-priority` | `fetchpriority`/`loading` rules for hero images — pure HTML attributes, zero JS | small |
| `improve-next-page-load-performance` | Speculation Rules API — near-instant perceived navigation on a multi-page server-rendered site, one `<script type="speculationrules">` block, explicitly *designed for MPAs* (MWG warns it is not for SPAs) | small |
| `css-layout` | Flex/grid/subgrid/container-query decision trees with correct fallback patterns | medium |
| `accessibility` | 51 KB of WCAG-cited implementation depth — far deeper than the corpus's checklist-level doc. Read it once, not per-task | large |
| `dark-mode` + `dark-mode-toggle` | The mechanics behind the token pattern the corpus already mandates (color-scheme, `light-dark()`, fallback layering, the required inline FOUC-prevention script) | medium |
| `cross-document-transitions` | `@view-transition { navigation: auto }` — three lines of CSS for app-like page transitions on a multi-page site, zero JS | small |
| `ime-safe-enter-submit` | `isComposing`/`keyCode 229` checks — **essential for Vietnamese Telex/VNI input** anywhere Enter submits (search boxes, chat inputs, contact forms) | small |
| `accordion` | `<details>`+`name` exclusive groups for FAQ sections — zero-JS, plus the correct warning against headings-in-summary | small |
| autofill guides (`autofill-sign-in-form`, `autofill-address-form`, `autofill-payment-form`) | Exact `autocomplete` attribute recipes — and they explicitly warn against Latin-only validation and splitting single name fields, which matters for Vietnamese names/addresses | small each |

### 2.3 The override layer — where MWG would lead you wrong here

These are the places MWG guidance is *technically correct for a standards-compliant
browser* but wrong or counterproductive on this platform. **The corpus wins every time:**

1. **Scroll-driven animations — do not use `animation-timeline: view()` here.**
   MWG promotes it across 12 guides with correct `@supports` gating, but the
   corpus documents this platform's pages leaving elements half-transparent
   mid-scroll (platform-gotchas #11). **Use the IntersectionObserver pattern
   instead** — which MWG itself provides as the "fallback" in
   `scroll-entry-exit-effects`. Treat that fallback as the *primary*
   implementation on EzyPlatform.
2. **Do not add per-page CSP.** MWG's security guides push nonce-based CSP, but
   this platform serves no CSP and content pages are authored with heavy inline
   `<script>`/`<style>` — a `<meta http-equiv="Content-Security-Policy">` in one
   template is security theater that can still break the page it is on. CSP is
   a platform-level decision (reverse proxy or Java filter), never a per-page
   one. Ignore MWG forms advice framed as "to satisfy strict CSP" — the threat
   model does not exist here.
3. **Never copy bare-import polyfill snippets.** MWG writes
   `import('dompurify')` / `import('@oddbird/popover-polyfill')` as its primary
   pattern — these throw in a browser without a bundler/import map. Always take
   the CDN branch MWG also provides, and prefer **self-hosting the polyfill in
   the media library or plugin static resources** over unpinned `@latest` CDN
   URLs (a supply-chain exposure on a no-CSP platform).
4. **Do not "sanitize" client-side as your XSS defense.** MWG's
   `sanitize-untrusted-html` solves the browser layer. This platform's actual
   exposure is server-side raw HTML injection (`th:utext` vs `th:text`, and
   markdown rendering that passes `javascript:` URLs and event handlers
   verbatim). Client-side sanitization while the server injects raw HTML is
   security theater. Fix the server layer; treat client sanitization as
   defense-in-depth only.

### 2.4 The traps no frontend technique will save you from

Verified platform behaviors to design around in this lane (full citations in the
inventory sections of the deep-dive docs):

- **HTTP-200 catch-all** — a removed or unrenderable page returns the themed
  not-found page with status 200. Verify by `<title>`/content/byte-size, never
  by status code. (gotcha 14, mechanism root-caused in `docs/plugins/ezyarticle.md`)
- **`contentType` must be `THYMELEAF`** for `ezy:replace`/`th:*`/`ezyfunctions`/
  `#messages` to render; `HTML` outputs them verbatim. (gotcha 9)
- **Language switching is cookie-only server-side — SETTLED (OQ-88, bytecode-proven).**
  `WebCookieInterceptor.preHandle` reads ONLY the `lang` cookie (`getCookieValue`), never
  the query param — there is no `getParameter` call in the method. `?lang=`/`?language=`
  params have **no server-side effect**; they are cosmetic propagation. The param→cookie
  bridge is **built-in core JS**, not theme code: every page loads `/js/ezyweb.js` whose
  `ezyweb.onLanguageSelected(code)` calls `setCookie("lang", code)` (the call that actually
  switches the language) then redirects preserving `?lang=` in the URL for visibility.
  Upstream docs saying "`?lang=` selects the language" describe a false-cause correlation.
  **A language switcher MUST set the cookie** — easiest by reusing `ezyweb.onLanguageSelected`.
- **Fragment i18n write/read traps** — PUT without `"language"` overwrites the
  default language; GET on fragments ignores `?i18n_lang`. Data-loss-level traps
  for automated publishing. (gotchas 2, 4)
- **Silent mail failure** — forms "work" but notify nobody if EzyMail SMTP is
  unconfigured (the install default). Run `ezy-mail status` before promising any
  form notification. (gotcha 16)

---

## 3. Themes & plugin web UIs — powerful, once the coupling requirements are met

### 3.1 Use the platform for

- **Layout inheritance** — `layout:decorate="~{ezytheme}"` filling `content`/
  `scripts` slots is the stable, documented contract. Do not reinvent page
  shells.
- **Cache-busting dialect** — `ezy:vhref`/`ezy:vsrc` for theme static,
  `ezy:mhref`/`ezy:msrc` for media library. Versioned asset URLs are a solved
  problem; never hand-roll query strings.
- **Light/dark token pattern** — tokens on `:root`, dark overrides under
  `:root[data-theme="dark"]` + `prefers-color-scheme`, inline pre-paint script.
  This is the upstream-proven pattern on live sites. MWG's `dark-mode` guide
  then adds the mechanical depth (WebKit scrollbar-flicker bug, `light-dark()`,
  `@supports` fallback layering) — use both.
- **Function event handlers** — a plugin can register its own
  `...EzyFunctionEventHandler` and augment any freestyle-based theme *without
  forking the theme*. This is the cleanest plugin↔theme integration surface.
  Exact function-name strings are unextracted **[NEEDS VERIFICATION]**.
- **Base view controllers** — subclass the non-`@Controller` base controllers
  (`PostController`/`PageController`/`HomeController`/`WebCheckoutController`/
  etc.) with an empty `@Controller` body instead of rewriting; hooks
  (`decorate*View`, `get*Template`) customize. Massive reuse surface — never
  subclass an already-`@Controller` class (double registration).
- **Server-rendered shell + API-driven widgets** — the idiomatic architecture:
  page-level variables in the view, interactive widget data loaded by JS from
  the plugin's own `@Api` endpoints. Validation errors map field-keyed codes to
  i18n'd client messages through `processUpdateApiErrors`.

### 3.2 The non-negotiable operational requirements

These are verified and will silently defeat good frontend work if missed:

- **Exactly one correctly-installed ezyarticle-aware active theme** — ezyarticle
  does not render standalone; without a theme whose `PageFragmentConfig` bean
  registers fragment names, all content controllers fail to load. This is the
  platform's biggest onboarding trap.
- **Jar layout** — theme jars directly under `web/themes/<theme>/lib/`. Nested
  `lib/lib/` boots *without error* and fails far away, masked by the 200
  catch-all. First thing to check when rendering breaks.
- **Thymeleaf 3.1.7 compatibility** — blocks `onclick` string expressions; older
  themes/plugins can hard-break on core 1.6.1. Version-check before installing.

### 3.3 Use MWG for

Everything in §2.2, plus `dialog` (native `<dialog>` replaces hand-rolled
modals), `tabs`, `responsive-design` + `respect-os-text-scale` (mobile-first for
Vietnam's mobile-heavy traffic; `dvh` units, `clamp()` typography), and
`visually-stable-font-fallbacks`/`visually-stable-mixed-fonts` (Latin+diacritics
font pairing for Vietnamese text). The JS examples are modern ES2020+ — safe in
any current browser without a build step; `<script type="module">` is natively
supported, contrary to a common misconception.

---

## 4. WebMCP — the strategic gem, and what is actually true about it

WebMCP is a browser-native API letting a web page expose client-side
functionality as structured "tools" to AI agents. MWG covers it in 3 guides.
Two facts make it unusually relevant here, and one fact tempers it.

**Why it fits EzyPlatform unusually well:**

1. **The Declarative API is perfect progressive enhancement for server-rendered
   pages.** Annotating a standard `<form>` with `toolname`/`tooldescription`/
   `toolautosubmit` turns it into an agent-callable tool. Browsers without
   WebMCP **ignore the attributes entirely** — the form keeps working as a
   normal form. Zero risk, zero cost, zero build step. This is exactly the
   shape of enhancement a no-build, server-rendered, multi-page platform can
   adopt today. The Imperative API (`document.modelContext.registerTool()`)
   likewise does not require an SPA — it is simply client-side JS.
2. **The platform's agentic foundation already exists on the server side.**
   EzyLogin is a full dual OAuth2/OIDC provider with a hardened CLI device flow
   (Authorization Code + PKCE S256 + loopback, RFC 7636/8252) explicitly
   documented as aimed at AI agents; the graphql plugin ships an MCP server
   (78 admin tools, JSON-RPC at `/graphql/mcp`); ezyai has per-skill tool
   whitelisting as a security boundary. The platform's direction is
   server-side-MCP + PKCE-CLI-auth. WebMCP would be the *browser-native*
   complement — the missing client-side half of the same agentic story.

**The tempering fact:**

3. **WebMCP is early-preview, Chromium-only, flag-gated.** It requires Chromium
   146.0.7672.0+ with `#enable-webmcp-testing` enabled, supports only Tools (no
   Resources/Prompts), runs entirely client-side (no HTTP/SSE/stdio), and is a
   draft community-group spec, not a standards-track recommendation. **No
   literal WebMCP evidence exists anywhere in the corpus or the platform.** It
   is a forward-looking alignment opportunity, not a production capability.
   Because the Declarative API degrades invisibly, annotating forms now is a
   zero-cost bet on the direction; building anything that *depends* on WebMCP
   today is not justified.

**Practical guidance:** when authoring forms in any lane, adding `toolname`/
`tooldescription` is cheap future-proofing. Do not yet write
`registerTool()`-based imperative tooling for production sites. Do verify the
server-side agentic foundation if your use case is agent-driven: the CLI-login
PKCE round-trip is route-verified but **not yet round-trip-verified** (OQ-80/81/82
— the single most important open item for agentic-web work on this platform).

---

## 5. Plugin admin UIs — the lowest-friction surface, but stay in the shell

The admin lane is the one place the platform *guarantees* a complete UI kit:
AdminLTE 3 + Bootstrap 4 + jQuery 3.x + DataTables + moment/daterangepicker +
Font Awesome 5 + Bootstrap Icons. A new admin screen is a Thymeleaf template +
a `menus.properties` line — no shell work.

**The rules that matter here:**

- **Reuse the bundled kit; do not add another Bootstrap/icon/modal runtime.**
- **Use the `ezyadmin` JS helper** (`escapeHtml`, `isRtl()`, `messages`,
  `shortToast`, `formatTimeStamp`) — do not hand-roll escaping/toasts/messages.
- **Use the built-in client-side i18n bridge** — `js.`-prefixed keys inject into
  `ezyweb.messages`/`ezyadmin.messages` automatically.
- **Match the surrounding dialect when patching existing screens** (ES5-ish
  IIFE inside jQuery document-ready), but MWG-style modern JS is fine — and
  arguably better — for *new* plugin UIs. Both coexist without breaking; the
  concern is consistency, not correctness.
- **Pick one modal paradigm per page.** MWG's native `<dialog>` is superior to
  Bootstrap 4's jQuery modals for new UIs, but the two on one page can produce
  competing focus/scroll behavior if both open. jQuery is mentioned zero times
  in the entire MWG corpus — MWG neither conflicts with nor acknowledges it;
  the mixing discipline is yours to enforce.
- **Remember the platform security reality** — UI visibility is never
  authorization (`@EzyFeature` is a permission flag, not resource ownership),
  and admin customization injection is a supported, reversible surface
  (`admin-additional-codes`) that never touches login/2FA/setup pages.

MWG still helps here — `dialog`, `forms` validation UX, `responsive-table`,
`accessibility` — but the fixed shell means fewer decisions are yours. The
`ime-safe-enter-submit` guide is again directly relevant: admin search boxes
and data-entry forms serve Vietnamese users composing diacritics through IME.
(The corpus itself carries this bug class — `legacy-scan` flagged an Enter
handler missing `isComposing` in `examples/stack-reference` `settings.js`.)

---

## 6. Quick decision table

When starting a frontend task, ask these in order:

1. **Does the platform already do this?** (publishing, forms intake, captcha,
   media, identity, admin shell, cache busting, i18n bridge) → reuse it. Do not
   rebuild. This document's per-lane "Use the platform for" lists are the
   inventory.
2. **Is it browser-native craft the platform doesn't teach?** (layout, forms
   UX, images, dark mode mechanics, dialogs, a11y implementation, page
   transitions, IME safety) → use MWG. Retrieve guides as local file reads from
   `.agents/skills/modern-web-guidance/guides/` rather than the network
   round-trip when the corpus is already installed.
3. **Does MWG conflict with a verified platform trap?** (scroll animations, CSP,
   bare imports, client-side sanitization) → the corpus wins; apply the §2.3
   override layer.
4. **Is it unverified or conflicting in the corpus?** → check
   [open-questions.md](open-questions.md) before designing around it; if absent,
   verify on the sandbox per [verification-playbook.md](verification-playbook.md)
   or register it. Never guess.

---

## 7. Verification gaps this document surfaces

These are the frontend-relevant unknowns the corpus itself flags. They are
registered in [open-questions.md](open-questions.md); the most consequential:

- ~~OQ-80/81/82~~ — **SETTLED 2026-12-18 (runtime):** full CLI PKCE round-trip
  verified end-to-end on both lanes; see §8 and open-questions.md.
- ~~OQ-65/OQ-88 conflict~~ — **SETTLED 2026-12-04 (bytecode):** language resolution is
  cookie-only server-side; `?lang=` is cosmetic; the bridge is core `/js/ezyweb.js`.
  See §override layer above + [open-questions.md](open-questions.md) OQ-88.
- **OQ-73/76** — media-type ceiling (JPEG/PNG only) configurability; whether
  document/asset hosting beyond raster images is ever possible.
- ~~Socket JS client API~~ — **SETTLED 2026-12-18 (runtime):** es6-client 1.2.1
  extracted and round-trip-verified live; see §8 evidence links.
- **freestyle template surface** — exact `ezyfunctions.call` name strings and
  `AdditionalPostSettingsModel` fields unextracted.

---

---

## 8. Runtime-verified framework integration (2026-12-18)

The three framework questions this document previously left to judgment are now
runtime-verified on a disposable sandbox with a real fixture plugin — full
evidence: [frontend-integration-deep-verification-2026-12-18.md](research/frontend-integration-deep-verification-2026-12-18.md).

- **Vue widget: VERIFIED viable.** Vue 3.5.13 global build runs inside a
  Thymeleaf shell with authenticated CRUD browser-verified. `{{ }}`, `v-for`,
  `v-model`, `v-on` survive Thymeleaf in the HTML body — no delimiter conflict
  in this pattern. Upstream active usage was NOT verified: `semi-theme 1.0.2`
  ships a Vue bundle but nothing references it (dead asset, and it is a bare
  ESM import that needs a bundler anyway).
- **React island: VERIFIED viable and upstream-proven.** `ezychat 0.4.4` itself
  embeds React/ReactDOM + precompiled bundles via `ezy:vsrc` — but note the
  upstream ReactDOM is `18.1.0-next` (a pre-release build), not stable 18/19.
  A fixture `createRoot` island mounts correctly in a server-rendered shell.
- **Three.js: VERIFIED as a self-hosted plugin-static island** (r149 renders
  live). Do not host executable JS through the media library — it requires
  loosening the MIME wildcard plus a restart; keep JS in plugin/theme static.
- **Full external SPA: not ready against stock plugin APIs.** Same-origin
  cookies and normal ezylogin user bearer tokens authenticate custom
  `@Authenticated` plugin APIs, but **OIDC/SSO tokens from `/ezylogin/sso/user`
  are NOT accepted by stock plugin authentication** (authorize/token/userinfo/
  introspect all work; plugin APIs still 401). The browser SSO controller has
  no PKCE. A pure external SPA needs a BFF/resource-server design or upstream
  changes — do not bet on it as the default architecture.
- **SPA routing vs the 200 catch-all:** explicit `/spa` and `/spa/{section}`
  serve the shell byte-identical, but deeper paths fall into the themed
  not-found HTML 200. Use hash routing or explicit-depth routes; smoke tests
  must assert content/title, never status.

**Standing recommendation (unchanged, now evidence-backed):** server-rendered
Thymeleaf shell + API-driven islands is the default architecture. Vue global
build for no-build widgets; React + TypeScript when a build pipeline is
justified; Three.js only as a scoped island. Reverse-proxy CORS strictness is
mandatory for any browser client — the platform reflects arbitrary origins
with `credentials: true` (verified, see
[app-integration-deep-verification-2026-12-18.md](research/app-integration-deep-verification-2026-12-18.md)).

---

## Appendix — MWG installation state on this machine

MWG v1.0.3 is installed locally (214 guides, 17 categories, ~2 MB) at
`.agents/skills/modern-web-guidance/` with a junction at `.claude/skills/`. The
install artifacts (`.claude/skills/`, `skills-lock.json`) are machine-local and
gitignored — every machine running this repo needs its own
`npx -y modern-web-guidance@latest install` if it wants the local corpus. The
CLI works through `npx modern-web-guidance <search|retrieve|list|legacy-scan>`.
Note the install-time security scanners flagged the package (1 Socket critical
gptAnomaly alert, 2 Snyk medium) — review the supply-chain posture at
`https://skills.sh/GoogleChrome/modern-web-guidance/modern-web-guidance/security/socket`
before treating the npx network path as trusted. Reading the installed local
`guides/` files directly avoids both the network dependency and the version
drift between the pinned `--skill-version` and `@latest` fetches.
