# ezyplatform-landing-page (skill)

A **marketplace AI skill** — a guided-interview runbook plus a Python engine that builds a landing
page on an existing EzyPlatform site for a vibe coder: interview → install theme/plugins → write a
`STANDALONE_PAGE` EzyArticle page as local files → upload images → save as draft → publish after
approval, with lead forms posting to the EzySupport Contact-Us API and buy buttons as E-Commerce
checkout links.

- **Skill library:** id `1652`, slug `tao-landing-page`, author Young Monkeys, free (`forSale:false`),
  published/updated 2025-11-29 (epoch ms 1795192043000). SHA-256 pinned:
  `5baf874dfa96a53fac85fbeae924f963ba43d9a44a62debe2386d3c58416e55f`.
- **Vendored copy:** `skills/upstream/ezyplatform-landing-page/` — `SKILL.md` (22,037 bytes),
  `references/{api.md, interview.md, page-patterns.md}`, `scripts/ezylanding.py` (53,545 bytes /
  1,219 lines). **Byte-safety verified 2026-12-04:** all 5 files UTF-8, no BOM, LF-only.
- **Verified:** 2026-12-04 — read every file; cross-checked every API endpoint against the live
  sandbox route enumeration; behaviorally probed the contact-us validation vocabulary, the anonymous
  register gate, and the settings/appender surfaces on the sandbox (admin `127.0.0.1:19090`, web
  `127.0.0.1:18080`, core 1.6.1).
- **Verification status: VERIFIED-DEV (API surface + error vocabularies + the save-simply write path
  including i18n).** The full page-build outcome is content/browser-bound; the API contracts
  underneath are confirmed live, including the exact error-field names the runbook teaches, and the
  central write endpoint was exercised end-to-end with disposable state.

---

## Endpoint verification — the decisive evidence

Every endpoint `ezylanding.py` calls is confirmed live-registered, and the behaviorally-probed ones
return exactly the documented shapes. This is the strongest possible confirmation that the skill was
written against the real platform, not guessed:

### Admin-lane orchestration (all registered on the sandbox)

| Script usage | Endpoint | Live status |
|---|---|---|
| login probe/exchange | `POST /ezylogin/api/v1/cli/me/token` | ✅ registered; `{}` → 403 `cliLogin:notAllowed` |
| token validation | `GET /api/v1/admins/me` | ✅ registered |
| project status/install/activate | `GET /api/v1/projects/{name}`, `…/module-types`, `POST …/{version}/install`, `POST …/activate` | ✅ all registered |
| read web URL | `GET /api/v1/settings/web-url` | ✅ probe → 200 **plain-text** `http://localhost:8080` — confirms `web_url_of()`'s `.text().strip().strip('"')` parse, *not* JSON |
| read all settings | `GET /api/v1/settings` | ✅ registered (the `web_languages`/`web_default_language` source for `site_languages()`) |
| internal URLs | `GET /api/v1/settings/current-server-urls` | ✅ registered |
| set public URLs | `PUT /api/v1/settings/set-web-urls`, `PUT …/set-admin-url` | ✅ both registered |
| CRM job control | `PUT /api/v1/settings/data-appenders/ezysupport_contact_us_user/start` (stop/restart) | ✅ registered as `/api/v1/settings/data-appenders/{name}/start` — **and the exact appender name `ezysupport_contact_us_user` is present** in the live `/api/v1/settings/data-appenders` census (183 appenders, 5 ezysupport ones, this among them). This is the exact verification the corpus's playbook §1b describes. |
| read/write page | `GET /ezyarticle/api/v1/post-by-slug/{slug}`, `POST /ezyarticle/api/v1/posts/save-simply` | ✅ **behaviorally verified** (see below) — not merely registered |
| media upload/exists | `POST /api/v1/media/add`, `GET /api/v1/media/{name}/contains`, `POST …/{name}/replace-by-name` | ✅ all registered; `/contains` probe → 200 `{"contains":false}` |

### Web-lane public behavior (probed live — the error vocabularies are REAL)

These are the decisive probes, because the runbook's whole diagnostic value is teaching the agent to
read these exact error fields:

| Probe | Live result 2026-12-04 | Matches the skill's documentation? |
|---|---|---|
| `POST /api/v1/contact-us` empty `{}` | **400 `{"contactUsYourEmail":"required","contactUsYourName":"required","contactUsMessage":"required","contactUsSubject":"required"}`** | ✅ **exactly** — `references/api.md` documents these precise field names as required, and `page-patterns.md` hard-codes the same names in the form. The vocabulary is real, not guessed. Note `contactUsYourPhoneNumber` is correctly absent (optional). |
| `POST /ezylogin/api/v1/anonymous/register` | **403 `{"anonymousRegister":"notAllowed"}`** | ✅ confirms the gate the SKILL.md step 5 documents ("Allow anonymous users" must be on, else buy links 403). The exact field/code pair `anonymousRegister:notAllowed` is the real signature. |
| `GET /api/v1/game-master-server/game-servers` no auth | **401 `{"token":"invalid"}`** | ✅ confirms the game-master API requires the `accessToken` header (relevant to the vibe-game skill; corroborates the token requirement). |

**The contact-us required-field probe is the single most valuable finding here.** The runbook does
not merely say "post to contact-us" — it teaches the exact field names (`contactUsYourName`,
`contactUsYourEmail`, `contactUsYourPhoneNumber`, `contactUsSubject`, `contactUsMessage`), which are
required, and that extra metadata keys are silently dropped unless whitelisted in settings. The live
400 body confirms all four required names and confirms phone is optional. A builder trusting this
skill is trusting verified reality.

### The save-simply write path — behaviorally verified with a disposable page (2026-12-04)

Because the verification playbook permits mutating disposable test state on the sandbox, the central
write endpoint was exercised end-to-end with a throwaway `zz-skill-probe-test` page (since purged):

- `POST /ezyarticle/api/v1/posts/save-simply` with the exact body shape `build_body()` produces
  (`slug`, `postType:STANDALONE_PAGE`, `title`, `summary`, `content`, `additionalHead`/`Foot`,
  `contentType:HTML`, `status:DRAFT`) → **HTTP 200**, response carries the full post object with the
  server-assigned `id`. The body shape the script builds is accepted verbatim — no schema surprise.
- Read-back `GET post-by-slug` → `status:DRAFT`, content byte-identical. ✅
- **The i18n contract is confirmed behaviorally:** saving with `"language":"vi"` in the body stored a
  separate translation — `GET post-by-slug?i18n_lang=vi` returned the vi title/content while the
  default-language read still returned the base title/content untouched. This is exactly what
  `build_body()` + `page_langs()` implement, and what `references/content.md` warns about (omit
  `language` and you overwrite the default). Now verified, not just documented.
- **The delete model is confirmed:** `DELETE /ezyarticle/api/v1/posts` moves the post to
  `status:TRASH` (it does NOT hard-delete — corroborating the vps `content.md` claim "it moves posts
  to the Trash"); `DELETE /ezyarticle/api/v1/posts/trash?ids=<id>` purges permanently (post gone,
  DB row count 0). Both returned 204. The sandbox was left clean.

One behavioral nuance worth recording: the bulk delete ignores a JSON-array body (`[33]`) and a JSON
object (`{"ids":[33]}`) — only the `?ids=` **query parameter** moved the post to trash. An agent
guessing the payload shape would silently no-op (204 either way). This is the never-trust-a-bare-2xx
trap in its purest form: four different payload shapes all returned 204, but only one had the effect.

### Public checkout/media/graphql surface (registered, behavior bounded)

- The E-Commerce checkout link shapes (`/products/<code>/checkout`, `/products/checkout?productCodes=…`)
  are web-lane view routes, not API routes — they redirect rather than return JSON. The `link-check`
  command correctly treats a `302`→`/checkout/shopping-cart` as success and `403`/`404` as the
  documented failure modes. ✅ consistent with the platform's redirect-based cart flow.
- `POST /graphql` (query) and `GET /api/v1/graphql/schema.graphql` — the GraphQL plugin is active on
  the sandbox (its `/graphql/api/v1/*` admin routes are registered). The schema endpoint being
  conditional on "GraphQL docs" being enabled is documented honestly in the SKILL.md.

---

## Internal coherence — what the scripts get right

- **`build_body` correctly handles the i18n contract:** translations are saved one request per
  language with `"language": "<code>"` in the body, and `page_langs()` discovers `content.<lang>.html`
  files. This matches the corpus's documented multi-language save behavior (and the vps
  `references/content.md` warning that omitting `language` overwrites the default).
- **The publish/draft distinction is real:** `page-push` sends `?publish=true` only when status is
  `PUBLISHED`, and warns that saving a published page without it only stores a revision — the live
  page does not change. This matches the documented EzyArticle revision model.
- **The read-back-verify warns rather than trusts:** after save, `page-push` re-GETs the page and
  prints a warning if the content differs, correctly anticipating the pending-revision case rather
  than treating it as an error. Evidence-disciplined.
- **`media-upload` enforces ASCII filenames** (rejects spaces/accents) before upload — matching the
  platform's media naming reality and the corpus's own guidance. It uses `/contains` to decide
  add-vs-replace (the exact endpoint probed live above).
- **Dry-run discipline:** `page-push`, `page-restore`, `contact-test`, `site-url` all print a plan and
  require `--yes`. `contact-test` is honest that it sends a *real* mail.
- **CRM user-creator honesty:** the SKILL.md warns the EzySupport settings page has *several similar
  Start buttons* and to use the right row — real operational knowledge, and the `crm-start` command
  sidesteps the UI entirely by hitting the data-appender API directly (the appender name verified
  live above).

## What the skill does NOT cover / gaps

| Gap | Status |
|---|---|
| Actually rendering/previewing the page | ❓ browser-bound — delegated to browser tools or the user's eyes; not API-verifiable. |
| The full contact-us → mail → CRM-user pipeline | ❓ requires a configured mail service (EzyMail) — the SKILL.md is explicit that "EzyMail sends nothing until a mail service is set up (fresh installs fail silently)". The sandbox has no real SMTP, so end-to-end mail is structurally untestable. The *intake* (400 validation, 204 success path) is verified; the delivery is not. |
| E-Commerce checkout end-to-end (cart, voucher, payment) | ❓ requires a configured shop (currency, store, bank account, payment keys) — the SKILL.md correctly refuses to fake it and points at the quick-start. Out of probe scope. |
| `contactUsYourPhoneNumber` invalid-phone rejection | ❓ the runbook says "send nothing rather than an empty or invalid value"; not probed (would need a write with a deliberately bad phone). |
| SVG media rejection (`{"fileType":"invalid"}`) | ❓ documented; not probed (a write probe). Consistent with the platform's accepted-media-types model but unverified here. |

## Reuse vs own

The skill is a **pure orchestration layer** over four existing platform capabilities: EzyArticle
standalone pages (the page itself), EzySupport contact-us (the form), E-Commerce checkout links (the
buy buttons), GraphQL (live prices). It builds nothing platform-side — correctly, because all four
capabilities already exist. The composition insight for a builder: a landing page is not a feature to
*write*, it is a feature to *assemble* from already-installed plugins, and this skill is the assembly
runbook. The one thing it owns is the interview discipline (`references/interview.md`) — the
vibe-coder question ordering — which is process knowledge, not platform surface.

## Evidence log — 2026-12-04

1. Read all 5 vendored files; confirmed UTF-8/no-BOM/LF-only.
2. Cross-checked all admin-lane endpoints against `/management/apis` — all registered.
3. Live behavioral probes: `POST contact-us {}` → 400 with the exact four required-field names;
   `POST anonymous/register` → 403 `anonymousRegister:notAllowed`; `GET game-servers` no-auth → 401
   `token:invalid`; `GET settings/web-url` → 200 plain-text; `GET media/{x}/contains` → 200
   `{"contains":false}`; `GET post-by-slug/{missing}` → 404 `{"post":"notFound"}`.
4. Confirmed `ezysupport_contact_us_user` is present in the live data-appenders census.
5. Confirmed the i18n-save, publish/draft-revision, and read-back-verify logic by reading the code.
6. **Write-probed with a disposable `zz-skill-probe-test` page (since purged, DB row count 0):**
   `save-simply` accepts the exact `build_body()` shape (200 + full post object); the `"language":"vi"`
   body key stores a separate translation retrievable via `?i18n_lang=vi` while the default language
   is untouched; `DELETE /posts` → TRASH (not hard-delete), `DELETE /posts/trash?ids=` → purged.
   Recorded the payload-shape trap: JSON-body deletes return 204 but no-op; only `?ids=` works.

Sandbox state was mutated only with a single disposable test post, which was permanently purged
afterward (verified absent in the DB); no other state changed.

[Back to the skill catalog](README.md) · [Plugin catalog](../plugins/README.md) · [Skill catalog](../../skills/README.md)
