# ezysupport

Support content (contact forms, FAQs, recruitment, help posts) — **plus a host-control-plane surface**: nginx reverse-proxy management, certbot SSL issuance, crontab scheduling, multi-domain settings, and runtime i18n message editing. This is the default plugin of every EzyPlatform site **and** the largest infrastructure-management API in the ecosystem.

- **Marketplace version:** `0.6.4` · **Deep-dive verified:** 2026-12-10 on sandbox; original route inventory 2026-11-30 on core 1.6.1 (deps: ezyarticle — active).
- **Method:** dev-first per [../verification-playbook.md](../verification-playbook.md); complete endpoint extraction from runtime route registrations; entity model from `information_schema` on the sandbox MySQL.

> **0.6.4 deep-dive update (2026-12-10):** the release is a narrow password-metadata/template maintenance release, but the UI workflow is still unsafe. `PASSWORD` values are encrypted on normal writes and preserved for masked input, yet the admin metadata API/UI exposes ciphertext and the edit modal prepopulates it; resubmitting the unchanged form double-encrypts it (runtime ciphertext length 44 → 88), making the original secret unrecoverable through normal decryption. See [../research/ezysupport-deep-dive-2026-12-10.md](../research/ezysupport-deep-dive-2026-12-10.md). Exact pre-0.6.4 plaintext-fallback rotation behavior remains unresolved.

---

## ⚠️ Security note — read before installing anywhere

**ezysupport is a host-control-plane plugin.** The nginx/certbot/crontab route families execute shell commands on the host OS: probe `GET /ezysupport/api/v1/nginx/check` on the Docker sandbox returned a body literally reading `bash: line 1: nginx: command not found` — proof that the API spawns real shell execution (nginx is absent inside the container, hence the shell's own error text; on a real host deployment ezysupport manages the system-level nginx). Any admin token with ezysupport feature permissions can potentially:

- read/rewrite/delete the reverse-proxy configuration of any domain (`GET/PUT/DELETE /nginx/{domain}/configuration`),
- install and reload nginx, flip maintenance pages host-wide (`/nginx/install`, `/nginx/reload`, `/nginx/maintenance-page/apply-all`),
- install certbot and issue SSL certificates per domain (`/certbot/install`, `/certbot/{domain}/ssl`),
- install/start/stop systemd/cron-style auto-restart watchdogs for EzyPlatform target services (`/crontab/{target}/...`; target is parsed as a platform `TargetType`, not a free service name).

Treat these routes as live root-equivalent surface. The 0.6.4 deep dive additionally runtime-confirmed encoded nginx path traversal (`GET /nginx/%2E%2E%2Fcanary/configuration` read a controlled canary) and a cross-feature confused-deputy chain: `domain_management` accepts `domainName="../delete-canary"`, then deleting the domain triggers host-file deletion through `ezysupport_domain_setting_deleted`. This means host-file impact is not confined to the direct `devops` nginx APIs. **Execution-verified escalation (2026-12-01, see
[../security-hardening.md §7](../security-hardening.md)):** this is worse than "shell passthrough" — it is **authenticated non-blind command injection to root**:

- `POST /ezysupport/api/v1/certbot/{domain}/ssl` concatenates `{domain}` **unsanitized** into `bash -lc`. Verified live: arithmetic `$((1337*3))` executed and reflected (`4011`), multi-command injection (`; echo X; echo Y`) executed, `whoami` → **`root`**, `id -u` → **0**, output reflected non-blind in the HTTP response. This is execution, not reflection — it is the most severe finding in the program.
- **No granular host-control feature exists.** Scanning the full route inventory for a feature like `nginx_management`/`certbot_management`/`host_control` returns nothing. The only role that carries host-control is **`devops`**, which is an **immutable/undeletable `specialAdmin`** — `DELETE /api/v1/admin/role-names/devops` returns `403 {"deleteUnmodifiableRoles":"forbidden"}` and it bypasses all ~123 feature checks. **Least-privilege host-control is architecturally impossible**: you cannot grant nginx access without granting full root-equivalent access, and you cannot scope or delete the role that carries it.
- **Operational guidance: never grant the devops role operationally.** In the default deployment the superadmin token itself reaches these endpoints, so any superadmin credential is root-equivalent out of the box. Prefer doing host ops (nginx/certbot/crontab) outside the platform entirely.
- **No password reconfirmation** gates these endpoints — empty-body probes still execute shell.
- Compounding: even if you could revoke the grant, **route deactivation does not take effect until a platform restart**, so there is no immediate revocation path.

On Docker-compose deployments where nginx runs as a separate container, these commands either fail harmlessly (as probed — but note the *shell still runs*, so injected commands execute even when the target binary is absent) or — worse — mutate whatever the admin container's shell can reach. The earlier guidance in this note to "verify role granularity before granting ezysupport access" is **outdated**: granularity does not exist; the correct posture is to treat any host-control-capable credential as a root credential.

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| Contact-us inbox | ✅ | `GET /contact-us` list + `PUT {mailId}/read` + `PUT mark-as-spam`/`unmark-as-spam` + `DELETE {mailId}` — admin inbox for contact-form submissions; web lane `POST /api/v1/contact-us` is the public submit endpoint |
| Contact methods directory | ✅ | full CRUD + activate/deactivate; `ezysupport_contact_methods` table (11 cols in 0.6.4) — typed entries (`type` default `PHONE`) with icon, URL, priority ordering |
| FAQs with publish workflow | ✅ | CRUD + `publish`/`unpublish` state transitions — draft/published lifecycle |
| Recruitment module | ✅ | job postings CRUD + publish/unpublish — same lifecycle shape as FAQs |
| Help center (CMS-backed) | ✅ | `GET /help/posts` + `GET /help/posts/{id}` + `PUT /posts/{id}/settings` — help articles are ezyarticle posts (CMS reuse, no own content table) |
| **⚠️ nginx host management** | ✅ | 8 routes — probe-verified shell execution (`bash: line 1: nginx: command not found` response body, see security note); per-domain configuration CRUD, install, reload, maintenance pages |
| **⚠️ certbot SSL issuance** | ✅ | 3 routes: install certbot, check/issue per-domain SSL — host shell execution same as nginx |
| **⚠️ crontab service scheduling** | ✅ | 3 routes: install/start/stop auto-restart-service per `{target}` — platform-target watchdog service control |
| Socket SSL management | ✅ routes | per-provider socket SSL: upload cert, `GET .../certificate`, reload — TLS for the realtime lane |
| **Multi-domain management** | ✅ | domain-settings CRUD + activate/deactivate + metadata/meta-list; `ezysupport_domain_settings` table (17 cols: per-domain site identity — name/title/icon/logo/page image/description/title separator + ipv4/ipv6 + priority) — **one EzyPlatform instance can serve multiple branded domains** |
| **Runtime i18n message editing** | ✅ | three lanes × (GET/PUT messages + search-keys): `/admin/messages`, `/web/messages`, `/management/messages` (+ `language-codes` on management) — admin edits UI strings of all three apps at runtime; **this is the mechanism the ezy-i18n skill syncs against**. **Operational caveats (verified live 2026-12-01):** (a) `PUT /web/messages` takes `{languageCode, messageValueByKey}` and persists into `ezy_settings.web_language_messages_map` — writes DO land, but (b) **the `GET` read path is cached with a long/undefined TTL — a written key stays invisible to `GET` re-reads well beyond 30 seconds** (do not expect "~3-8s"; the ezy-i18n skill's "may cache briefly" badly understates it), while (c) **`search-keys` finds written keys immediately** — so the read surfaces are asymmetric and you can verify a write via search-keys even when GET doesn't show it. (d) **There is no delete endpoint** — overwriting a key with an empty string empties the value but the key itself persists in the bundle. These make automation that writes-then-reads-back falsely conclude failure; verify writes via `search-keys` or the DB, never via immediate `GET` |
| Social networks config | ✅ | CRUD + activate/deactivate + suggest + `POST {id}/app-secret/fetch`; `ezysupport_social_networks` table (20 cols incl. `app_id`, `client_key`, page/group ids, share_url) — social presence and credential configuration, hierarchical (`parent_id`). Correction 2026-12-10: `app-secret/fetch` requires the admin password and returns the locally stored secret; it is not evidence of outbound social-platform integration |
| Templates storage | ✅ | CRUD + `add-or-update` upsert + `templates/{type}/{name}` lookup + `delete-by-type-and-name` — typed named template storage consumed by ezymail (mail templates) and page rendering |
| Search indexed-data management | ✅ | `GET/DELETE /indexed-data` + `DELETE {id}` — inspect and purge the site search index |
| Captcha config | ✅ | `PUT /settings/captcha` + `captcha/default-service` — probe-verified live assets: `proof-of-work-captcha.js`, `recaptcha.js`, `captcha.js` ship with the plugin (multiple captcha providers incl. built-in proof-of-work) |
| Cookie consent | ✅ | `PUT /settings/cookie-consent` + shipped `cookie-consent.js` web asset — GDPR-consent banner machinery |
| Site identity settings | ✅ | `web-colors`, `web-urls`, `os-time-zone`, `admin-additional-codes` (GET+PUT — admin UI injection points used by admin customization) |
| Mockup data seeding | ✅ routes | `POST /settings/install-mockup-data` + `reinstall-mockup-data` — demo content seeding |
| Scale | measured | **93 admin API routes — the second-largest admin API surface in the ecosystem** — but only 3 own tables: most ezysupport state lives in core `ezy_settings`/template stores. **This plugin orchestrates host-level state more than it owns data.** |

### What ezysupport does NOT do

| Gap | Status |
|---|---|
| FAQ/recruitment content storage in own tables | ❌ — no `ezysupport_faqs`/`_recruitment` tables exist; content is post-backed (ezyarticle) like help posts |
| Contact-us submission storage in own table | ❌ — no own table; submissions pipeline through core mail/message stores (hence `{mailId}` path params) |
| Application intake for recruitment (candidate-side) | ❓ — no application routes in inventory; recruitment is posting-management only, or applications flow through contact-us. OQ-43 |
| Whether infra routes are container-aware | ❓ — probe proves shell execution; whether the plugin detects Docker and refuses/warns is unverified |

---

## Complete endpoint inventory

All **93 admin API routes** (runtime-extracted, deduped) + web lane. Admin mount prefix: `/ezysupport/api/v1/`.

### ⚠️ Host-control surface (14) — security-critical, see note above

| Method+Path | Purpose |
|---|---|
| `GET /nginx/check` | probe host nginx presence — **executes shell** (verified: response body `bash: line 1: nginx: command not found`) |
| `POST /nginx/install` | install nginx on host |
| `POST /nginx/reload` | reload host nginx configuration |
| `GET /nginx/{domain}/configuration` | read vhost config for domain |
| `PUT /nginx/{domain}/configuration` | write vhost config for domain |
| `DELETE /nginx/{domain}/configuration` | remove vhost config |
| `POST /nginx/{domain}/maintenance-page` | enable maintenance page per domain |
| `POST /nginx/maintenance-page/apply-all` | maintenance mode host-wide |
| `POST /certbot/install` | install certbot on host |
| `GET /certbot/{domain}/has-ssl` | check certificate presence |
| `POST /certbot/{domain}/ssl` | issue/renew SSL certificate |
| `POST /crontab/{target}/auto-restart-service/start` | start cron watchdog for service |
| `POST /crontab/{target}/auto-restart-service/stop` | stop cron watchdog |
| `PUT /crontab/{target}/install-auto-restart-service` | install cron auto-restart entry |

### Settings (17)

| Method+Path | Purpose |
|---|---|
| `PUT /settings` | bulk settings update |
| `GET/PUT /settings/admin-additional-codes` | admin-UI injected code snippets (customization hook) |
| `PUT /settings/captcha` · `PUT /settings/captcha/default-service` | captcha provider config + default selection |
| `PUT /settings/certbot` | certbot settings (email etc.) |
| `PUT /settings/cookie-consent` | consent banner config |
| `POST /settings/install-mockup-data` · `POST /settings/reinstall-mockup-data` | demo content seeding |
| `PUT /settings/nginx` · `PUT /settings/nginx/maintenance-page` | nginx behavior + maintenance page content |
| `PUT /settings/os-time-zone` | host timezone |
| `POST /settings/socket/ssl/{providerName}` | upload socket TLS cert per provider |
| `GET /settings/socket/ssl/{providerName}/certificate` | inspect installed certificate |
| `POST /settings/socket/ssl/{providerName}/reload` | reload socket TLS |
| `PUT /settings/web-colors` · `PUT /settings/web-urls` | site identity: theme colors + canonical URLs |

### Multi-domain management (9)

| Method+Path | Purpose |
|---|---|
| `GET /domain-settings` · `POST /domain-settings/add` · `PUT/DELETE /domain-settings/{id}` | domain CRUD |
| `PUT /domain-settings/{id}/activate` `/deactivate` | enable/disable domain |
| `PUT /domain-settings/{id}/metadata` · `GET .../meta-list` | per-domain key-value metadata |
| `DELETE /domain-setting-meta/{id}` | remove metadata entry |

### i18n runtime message editing (6 admin-lane + 4 web-lane management)

| Method+Path | Purpose |
|---|---|
| `GET/PUT /admin/messages` · `GET .../search-keys` | edit admin-app UI strings at runtime |
| `GET/PUT /web/messages` · `GET .../search-keys` | edit web-app UI strings |
| `GET /web/apis` | enumerate web API surface (admin introspection) |
| web lane: `GET /ezysupport/api/v1/management/messages` (+ `/language-codes`, `/search-keys`) | management-app messages — lane served through web server |
| web lane: `GET /ezysupport/api/v1/management/apis` | **HTML page** (probe verified) — the management API-browser admin UI, not a JSON API |

### Contact-us inbox + contact methods (12)

| Method+Path | Purpose |
|---|---|
| `GET /contact-us` | inbox list (submissions are mail-shaped — `{mailId}` params) |
| `PUT /contact-us/{mailId}/read` | mark read |
| `PUT /contact-us/mark-as-spam` · `PUT .../unmark-as-spam` | spam workflow |
| `DELETE /contact-us/{mailId}` | delete submission |
| `GET /contact-methods` · `POST .../add` · `PUT/DELETE .../{id}` | contact channel CRUD (phone/email/social rows rendering the contact page) |
| `PUT /contact-methods/{id}/activate` `/deactivate` | visibility toggle |

### FAQs + recruitment + help (15)

| Method+Path | Purpose |
|---|---|
| `GET /faqs` · `POST /faqs/add` · `GET/PUT/DELETE /faqs/{faqId}` | FAQ CRUD |
| `PUT /faqs/{faqId}/publish` `/unpublish` | publish lifecycle |
| `GET /recruitment` · `POST /recruitment/add` · `PUT/DELETE /recruitment/{id}` | job posting CRUD |
| `PUT /recruitment/{id}/publish` `/unpublish` | publish lifecycle |
| `GET /help/posts` · `GET /help/posts/{id}` | help-center articles (ezyarticle-backed) |
| `PUT /posts/{id}/settings` | per-post ezysupport settings |

### Social networks (8)

`GET /social-networks` · `POST .../add` · `PUT/DELETE .../{id}` · `PUT .../{id}/activate` `/deactivate` · `GET /social-networks/suggest` · `POST .../{id}/app-secret/fetch` — social presence config; `app-secret/fetch` revalidates the admin password and returns the locally stored app secret; it does not fetch from the social platform.

### Templates (8)

`GET /templates` · `POST .../add` · `POST .../add-or-update` (upsert) · `GET/PUT/DELETE /templates/{id}` · `GET /templates/{type}/{name}` (typed lookup) · `DELETE /templates/delete-by-type-and-name` — the shared template store consumed by ezymail and page rendering.

### Indexed data + admin lane (3)

`GET /indexed-data` · `DELETE /indexed-data` · `DELETE /indexed-data/{id}` — site search-index inspection/purge.

### Web lane (public + management)

| Method+Path | Purpose |
|---|---|
| `POST /api/v1/contact-us` | **public contact-form submission** — the customer-facing entry point of the whole plugin |
| `GET /contact-us` | contact page (HTML) |
| `GET /ezysupport/api/v1/management/...` | management messages lane (above) |
| static assets | `css/style.css`, `js/captcha.js`, `js/proof-of-work-captcha.js`, `js/recaptcha.js`, `js/cookie-consent.js`, `images/icon-facebook.svg` `icon-x.svg` `icon-linkedin.svg` — shipped frontend machinery for captcha, consent banner, social icons |

---

## Entity model — 3 tables, with relationships

Extracted from sandbox `information_schema` (TSV: table, column, type, null, key, default, extra). The small footprint is the point: **ezysupport's data mostly lives in core stores** (`ezy_settings` for the settings families, template storage for templates, mail/message stores for contact-us submissions, ezyarticle posts for FAQs/recruitment/help). The three own tables are the entities with no core home:

- **`ezysupport_contact_methods`** (11 cols) — contact channels: `id` PK auto_increment · `name` (indexed) · `display_name` · `web_icon` + `web_icon_image_id` (→ core media) · `contact_url` (300) · `type` (indexed, default `PHONE`) · `priority` (indexed — ordering) · `status` · timestamps.
- **`ezysupport_domain_settings`** (17 cols) — multi-domain identities: `id` PK · `domain_name` (UNIQUE) · `domain_type` (indexed) · site identity per domain — `service_name/site_name/site_title/site_icon_url/site_logo_url/page_image_url/page_description` (mediumtext) `/page_title_separator` · network — `ipv4/ipv6` · `priority` · `status` · timestamps. One row = one branded domain the instance serves; nginx config routes reference these domains logically.
- **`ezysupport_social_networks`** (20 cols) — social presence + platform integration: `platform_name` · `name` (indexed) `display_name` · `admin_icon/web_icon` · `profile_url/share_url` · `parent_id` (indexed — hierarchical: platform → page → group shapes) · `page_name/page_id/group_name/group_id` · **`app_id/client_key`** — platform API credentials for integration features (the `app-secret/fetch` endpoint) · `type` (indexed, default `PERSONAL_PAGE`) · `priority` · `status` · timestamps.

**Relationship style:** platform standard — no FK constraints, logical references. `web_icon_image_id` → core media ids. Everything else ezysupport touches (FAQs, recruitment posts, contact submissions, templates, settings) lives in other plugins' or core tables — consistent with its orchestrator-not-owner character.

## Integration surfaces

- **Admin APIs:** 93 routes above — the complete automation surface for multi-domain ops, i18n, support content, **and host infrastructure**. The infra families make ezysupport the single most privilege-sensitive plugin in the ecosystem: an automation token scoped to ezysupport effectively holds host root through the nginx/certbot/crontab lanes.
- **Web APIs:** `POST /api/v1/contact-us` public submission. Captcha is optional configuration, not inherent protection: blank/missing captcha service config fails open, and spam classification is an optional fail-open system event. Runtime 0.6.4 accepted anonymous event-handler HTML and stored it verbatim in an ezymail `CONTACT_US` row marked `SENT`; management-messages lane for the management app.
- **i18n sync target:** the three message lanes are what the [ezy-i18n skill](../../skills/ezy-i18n/SKILL.md) diffs and pushes — runtime-editable without redeploy.
- **Settings keys:** 16 settings endpoints covering captcha, cookie-consent, colors, urls, timezone, nginx, certbot, socket SSL, admin injection codes.
- **Static web assets:** captcha implementations (proof-of-work + reCAPTCHA), cookie-consent banner, social icons — drop-in frontend machinery any theme can use.

## Composable behaviors

- **Depends on** ezyarticle (help posts, FAQ/recruitment content post-backed) — its only declared dependency.
- **ezymail consumes ezysupport templates** — mail templates are typed entries in the shared template store; `templates/{type}/{name}` lookup is the resolution path.
- **Admin customization hooks:** `admin-additional-codes` GET/PUT is the injection point the admin-customize skills use to reshape the admin UI without forking it.
- **web-colors/web-urls shape site identity** for every theme; `domain_settings` rows let one instance serve multiple branded sites (multi-tenant-shaped at the web edge).
- **The captcha machinery can protect configured public APIs platform-wide** — contact-us is the reference consumer, but protection is opt-in by protected-API mapping and fails open when the default service is blank/missing. Do not assume a public form is protected merely because captcha assets exist.
- Cookie-consent + social-networks + contact-methods are the default content of every EzyPlatform site's footer/contact page — **ezysupport is effectively the platform's "site identity and compliance" layer**, which makes the host-control surface riding along inside it all the more surprising.

## Known gaps + open questions

- Recruitment application intake: no candidate-side endpoints found — applications presumably flow through contact-us or are absent. OQ-43.
- Docker-awareness of infra routes: shell execution verified; no evidence the plugin detects containerized deployments and disables/warns. OQ-44 (operationally important — half the deploy-base runs compose).
- Template store backing: `templates` endpoints exist but no `ezysupport_templates` table — storage is core-side; exact core table unverified (likely core template/settings store). Cheap verification via template write + table diff.
- ~~`app-secret/fetch` mechanics~~ — **RESOLVED-ARTIFACT 2026-12-10**: it password-revalidates and returns the locally stored app secret; no outbound platform fetch was found.
- ~~Granularity of admin feature permissions for infra routes vs. content routes (can an admin have FAQ access but NOT nginx access?)~~ — **RESOLVED 2026-12-01**: no granular host-control feature exists (route-inventory scan finds no `*_management`/`host_control` feature for these routes). Host-control is carried only by the immutable `devops` specialAdmin role, which bypasses all feature checks. Least-privilege host-control is architecturally impossible — see [../security-hardening.md §7](../security-hardening.md). This resolves the ezysupport-specific portion of OQ-007.

## 0.6.4 runtime-confirmed trust corrections — 2026-12-10

- The plugin remains a root-equivalent host-control plane. Certbot arithmetic injection is still live in 0.6.4.
- Encoded nginx traversal reads files below the configured nginx root; domain deletion can delete files through unsanitized stored domain names, crossing from `domain_management` into host impact.
- Sparse `PUT /settings` is destructive/nontransactional: one-field runtime probe returned 500 yet wrote multiple replacement/default values.
- Public contact-us accepted anonymous `<img ... onerror=...>` HTML and stored it verbatim in ezymail as a sender-controlled `CONTACT_US` row already marked `SENT`.
- Social network validation persists `javascript:` profile/share URLs verbatim; public execution is conditional on theme rendering and was not proven in the sandbox theme.
- `super_admin` bypasses feature distinctions; an admin with no roles was correctly denied with `403 {"permission":"denied"}` in the positive control.

## Evidence log — 2026-11-30

1. Complete route extraction: **93 admin API routes** from live route registrations (deduplicated, listed in full above) + web-lane routes from web server registrations.
2. Schema extraction: 3 tables, **48 columns total** (verified 2026-11-30 against information_schema — earlier "37" was an arithmetic error), from sandbox `information_schema` — all column details above.
3. **`GET /ezysupport/api/v1/nginx/check` probe → response body literally `bash: line 1: nginx: command not found`** — proof of host shell execution through the API (nginx absent in the compose sandbox container; on real deployments this manages system nginx).
4. `GET /ezysupport/api/v1/management/apis` probe → HTML page — confirmed admin UI page, not JSON API.
5. `GET /ezysupport/api/v1/contacts` → HTML error page (path correction: correct family is `contact-us`/`contact-methods`).
6. Web-lane static assets verified in route registrations: proof-of-work captcha, reCAPTCHA, cookie-consent JS, social SVG icons.

[Back to the plugin index](README.md)
