# Consulting 0.1.7 deep dive — artifact + runtime evidence

**Date:** 2026-12-10
**Artifacts:** `consulting-0.1.6.zip` sha256 `99f017795c4062981466135322b86178df6316a89be490e74fd982053ad2b8a5`; `consulting-0.1.7.zip` sha256 `d7a1d83720405572b6621e378334c9eec64f466a1986df28cb6ff7ca84c61e82`
**Runtime:** disposable sandbox, consulting `0.1.7` active as admin-plugin + web-plugin + theme on core 1.6.x, with the dependency closure installed by the marketplace installer
**Status:** `DONE_WITH_CONCERNS`
**Cross-check status:** parent-only. Both independent lane creations failed with `out_of_quota`; **no independent lane evidence exists**. Decisive claims below are direct artifact bytecode/template inspection plus isolated-runtime probes performed by the parent.

## Verdict

Consulting is not a standalone consulting workflow system. It is a thin theme/composition layer over ezyarticle, ezysupport, ezymail, ecommerce, ezycrm, ezyaccount, ezylogin and ezyoa. The package owns **zero tables, zero SQL migrations and zero admin API routes**. Its only novel business flow — consultation registration — is an anonymous public form that writes an ezymail row of type `REGISTER_CONSULTATION` through ezysupport's low-level contact service.

The most important corrections to the older corpus are:

1. **Services are ezyarticle posts of type `SERVICE`, not ecommerce products.** A published `SERVICE` post created through the normal ezyarticle admin API immediately appeared in `GET /api/v1/services`, `/services`, `/services/{slug}` and the consulting home page.
2. **Documents are ecommerce products linked to the auto-created `document` category.** They are not CMS posts.
3. **Registration persistence is now resolved.** Registrations are stored in `ezymail_mails` with type `REGISTER_CONSULTATION`, plus phone/service metadata in shared `ezy_data_meta`; they are not CRM records, ecommerce orders, tasks, or a consulting-owned table.
4. The previous `${emailOrPhone}` “unresolved template marker” observation was wrong. It is an intentional JavaScript template literal in `modal-history.html`, not an unrendered Thymeleaf marker.
5. The “structurally unpopulated/no creation mechanism” conclusion was wrong. Official maintainer docs and runtime both show that operators create services as published posts of type `SERVICE`.

The most important risk findings are:

- **Anonymous consultation registration bypasses both the ezysupport contact validator/controller-service path and its spam-check hook.** Consulting calls `WebContactUsService` directly. There is no captcha field in the theme form, no replay/deduplication control, and blank email is server-side optional.
- **Registration active HTML is stored verbatim.** Runtime stored both an `onclick` enterprise-name node and an `onerror` image node. The ezymail admin detail page embeds mail HTML in an unsandboxed iframe `srcdoc`; after normal HTML-attribute decoding, that active markup is live iframe content.
- **Consultation history is unauthenticated and identifier-oracle-like.** Anyone who knows or guesses a victim phone number can send it as a client-controlled cookie to `GET /api/v1/consultations/history` and receive the victim's consultation service titles, slugs, mail ids and timestamps. No password, OTP, or account proof exists. The email lane is functionally broken by cookie transport/encoding, so phone is the working lane.
- **Public service APIs return raw service titles and the theme concatenates them into `.html()` without escaping.** Runtime returned a service title containing a benign `<img ... onerror=...>` payload verbatim in JSON. The service/FAQ/document/history AJAX renderers are stored-DOM-XSS sinks when privileged or downstream content is malicious.
- **`GET /documents/{code}` does not enforce the `document` category.** Runtime rendered a published product that was never linked to `document` under the consulting document URL. The list endpoint is category-scoped; the detail endpoint is not.
- **Admin convenience screens are thin redirects.** `customers` redirects to core `/users`, `employees` to `/admins`, `team-members` to `/users/roles/team-member`, and `branches` redirects into ecommerce shop administration. Bytecode also shows that the authenticated `GET /consulting/branches` handler creates a default activated shop when none exists — a state-changing GET.

## 1. Release delta and supply-chain evidence

### 1.1 Exact 0.1.6 → 0.1.7 diff

The release is a narrow hardening/metadata release:

- **Zero normalized class-bytecode differences** in all seven jar pairs:
  - admin plugin: 10 classes identical
  - admin SDK: 2 classes identical
  - web plugin: 23 classes identical
  - web SDK: 2 classes identical
  - theme jar: 11 classes identical
  - theme-bundled web plugin: 23 classes identical
  - theme-bundled SDK: 2 classes identical
- No SQL files exist in either artifact.
- The only behavioral source diff is the language menu in `fragments/nav-action.html`:

```diff
- <a ... th:attr="onclick=|ezyweb.onLanguageSelected('${webLanguage.code}')|">
+ <a ... th:data-web-language-code="${webLanguage.code}" onclick="ezyweb.onLanguageSelected(this.dataset.webLanguageCode)">
```

This is the same XSS-hardening pattern as the other December template releases. There is no validation, storage, privacy, or registration-logic fix in 0.1.7.

### 1.2 Dependency skew

`module.properties` runtime dependencies:

- admin plugin: `ezyarticle,ezysupport,ezylogin,ezyoa`
- web plugin: `ezyarticle,ezysupport,ezylogin,ezyoa,ecommerce,ezycrm`
- theme: `ezyarticle,ezysupport,ezylogin,ezyaccount,ezyoa`

The bundled compile-time dependency metadata is older than the runtime closure installed during verification:

| dependency | bundled metadata | runtime installed |
|---|---:|---:|
| ecommerce | 1.5.9 | 1.6.2 |
| ezyarticle | 1.5.8 | 1.5.8 during installer resolution; latest corpus baseline is 1.5.9 |
| ezychat | 0.3.9 | 0.4.2 |
| ezylogin | 0.4.8 | 0.4.9 |
| ezyoa | 0.4.3 | 0.4.4 |
| ezysupport | 0.6.3 | 0.6.4 |

Treat consulting compatibility as inheritance from this whole dependency closure, not as a small plugin compatibility matrix.

## 2. Data ownership, migrations and bootstrap side effects

Runtime schema census found **no `consulting*` table** and the artifact contains **zero `.sql` files**. Consulting therefore has no rollback/migration boundary of its own. Its operational data is distributed across shared stores:

- services: `ezyarticle_posts` rows with post type `SERVICE`
- registration mail rows: `ezymail_mails`
- registration phone/service metadata: shared `ezy_data_meta` rows for `ezymail_mails`
- documents: `ecommerce_products` and product/category/price/media tables
- branches/company data: ecommerce shop/branch tables
- customers/team members: platform users/admins/roles plus ezycrm data where present
- page composition: ezyarticle page fragments/posts

Activation is not side-effect-free even though it has no tables:

```text
ecommerce_product_categories: id=1 name=document display_name=Document status=ACTIVATED
ezysupport_contact_methods:
  id=1 zalo  Zalo  https://youngmonkeys.org  ACTIVATED
  id=2 phone Phone tel:0123456789           ACTIVATED
```

`AdminDocumentProductConfig` creates the shared ecommerce `document` category when absent. `AdminConsultingPostConfig` creates the two default Zalo/Phone contact methods. These are cross-plugin data mutations in shared plugin tables, not namespaced consulting fixtures.

## 3. Route/auth inventory

### 3.1 Admin lane

The consulting-branded admin lane is page-only:

- `/consulting/` — module index inherited from `AdminModuleIndexController`
- `/consulting/branches` — redirect into ecommerce shop admin
- `/consulting/customers` — redirect to `/users`
- `/consulting/employees` — redirect to `/admins`
- `/consulting/team-members` — redirect to `/users/roles/team-member`
- `/consulting/pages/fragments` — inherited ezyarticle page-fragment UI
- `/consulting/help` — inherited ezysupport help UI

Runtime unauthenticated controls:

```text
GET /consulting/                 -> 302 /login
GET /consulting/pages/fragments  -> 302 /login
GET /consulting/help             -> 302 /login
GET /consulting/branches         -> 302 /login
GET /consulting/customers        -> 302 /login
```

Artifact annotations also put feature gates on the controllers (`consulting`, `branch_management`, `customer_management`, `employee_management`, `team_members_management`, `page_management`, `help`). **There are zero consulting admin API routes.**

`AdminBranchController` is not a harmless redirect: if no default shop exists, its GET handler calls `addShopIfNotExists(name="default", status=ACTIVATED)` before redirecting. In the verification fixture a shop already existed, so this creation path is bytecode-confirmed but not runtime-replayed.

### 3.2 Web lane — consulting-specific surface

Consulting-branded direct routes:

| route | auth | evidence |
|---|---|---|
| `GET /` | public | runtime 200 |
| `GET /services` | public | runtime 200 |
| `GET /services/{slug}` | public only for published `SERVICE` posts | runtime 200 after fixture |
| `GET /documents` | public | runtime 200 |
| `GET /documents/{code}` | public for displayable ecommerce products, **not category-scoped** | runtime 200 |
| `GET /customers/{identifier}/consultations/history` | public | runtime 200 |
| `GET /history` | public | runtime 200, but thin/unclear template surface |
| `POST /api/v1/services/{id}/consultation/register` | public | runtime anonymous 204 |
| `GET /api/v1/consultations/history` | public; reads client cookies | runtime 200 |
| `GET /api/v1/documents` | public | runtime 200 |

Consulting also activates inherited ezyarticle/ezysupport/ecommerce route families by subclassing their controllers. Runtime confirmed at minimum:

```text
GET /news           -> 200 HTML
GET /api/v1/news    -> 200 JSON pagination
GET /faqs           -> 200 HTML
GET /api/v1/faqs    -> 200 JSON pagination
GET /api/v1/services -> 200 JSON pagination
```

Do not interpret every ezyarticle class in the dependency jars as consulting-owned. Consulting's own jar has only 44 classes total; much of the visible site is inherited/composed behavior.

## 4. Services are content posts — runtime correction

A normal ezyarticle admin-API call created:

```json
{
  "postType": "SERVICE",
  "title": "CONSULTING-SVC-20261210",
  "content": "<p>benign consulting service fixture</p>",
  "contentType": "HTML",
  "status": "PUBLISHED"
}
```

The created post id `18` then appeared publicly:

```json
GET /api/v1/services -> {
  "title":"CONSULTING-SVC-20261210",
  "summary":"benign consulting service fixture",
  "contentType":"ARTICLE",
  "slug":"consulting-svc-20261210"
}
```

`/services`, `/services/consulting-svc-20261210` and `/` all returned 200 and contained the marker. Bytecode confirms why: service lookup calls `validatePublishedPostSlugWithTypeAndLanguage(..., SERVICE, language)` and the catalog/list APIs are ezysupport service-information helpers backed by published posts.

Service detail has two presentation modes controlled by post meta key `serviceInformationContentFormat`: default `article` and `step-by-step`; the latter splits content lines into raw-rendered steps.

## 5. Consultation registration — exact runtime chain

### 5.1 Positive/negative validation controls

Anonymous form-encoded probes against service id `18`:

```text
service id 999999 -> 400 {"registerServiceId":"notFound"}
service id 0      -> 400 {"registerServiceId":"required"}
service id 18     -> 204
```

Other runtime controls:

```text
name length 121              -> 400 {"registerYourName":"overLength"}
description with <iframe>    -> 400 {"registerDescription":"invalid"}
description with <script>    -> 400 {"registerDescription":"invalid"}
blank email                  -> 204 accepted
three identical submissions  -> 204, 204, 204; three rows persisted
```

The HTML input marks email `required`, but server-side bytecode only validates email format when nonblank. Blank email is accepted.

### 5.2 Exact persistence row

For the first valid fixture registration, SQL showed:

```text
ezymail_mails:
id=2
mail_type=REGISTER_CONSULTATION
status=SENT
mail_from=consulting-victim@example.com
mail_from_name=Consulting Probe User
mail_title=Register consultation of CONSULTING-SVC-20261210
mail_content=<div><div>Register enterprise name: ProbeCo</div><div>Service: <a href="http://localhost:9090/ezyarticle/posts/18/edit">CONSULTING-SVC-20261210</a></div><div>Description: benign consultation probe</div></div>

ezy_data_meta for data_type=ezymail_mails,data_id=2:
supportServiceId=18
supportUserPhoneNumber=0999000111
```

The `SENT` status means “accepted into the contact/mail workflow”, not proven delivery to a supporter. In this fixture `mail_to` was empty because no supporter emails were configured. The embedded admin link used the configured admin URL value `http://localhost:9090`, not the actual sandbox admin port — stale/misconfigured admin-url settings therefore break operator workflow links.

### 5.3 Spam/captcha bypass is structural

Ezysupport's public `POST /api/v1/contact-us` path validates contact input and then calls `WebContactUsControllerService`, whose wrapper fires `ezysupport_check_contact_us_spam` and fail-open ignores the message when a consumer marks it spam.

Consulting does **not** use that wrapper. `WebApiConsultationController` injects and calls `WebContactUsService.addContactUsMessage` directly. Consequences:

- the consulting registration route does not inherit contact-us validation logic;
- the spam-check system event is never fired for consulting registrations;
- the theme form has no captcha field;
- there is no dedupe/rate-limit behavior in the handler;
- repeated identical registrations create repeated rows.

This is not just “captcha fail-open when unconfigured”. Even a perfect captcha/spam implementation on ezysupport's own contact endpoint would not automatically protect consulting's separate registration endpoint.

### 5.4 No CRM/order/task creation in the default chain

Bytecode shows `userId` only becomes the ezymail composer/by-user id when authenticated; anonymous registrations use `0`. The chain does not create an ezycrm customer, ecommerce order or task. The optional `taskListUrl` in history comes from the shared `fetch_customer_information` system-event contract, and in the anonymous fixture it was `null`. ezyoa can consume that field when a customer/task-list integration supplies it, but consulting itself neither creates nor guarantees it.

## 6. Consultation-history privacy and cookie defects

### 6.1 API uses cookies, not query parameters

`GET /api/v1/consultations/history` binds `contactEmail` and `contactPhoneNumber` with `@RequestCookie`, not `@RequestParam`. Query-string probes with correct values therefore returned empty results. But the cookies are client-controlled and unauthenticated.

Runtime matrix:

```text
no cookie                                  -> 200 empty
Cookie: contactPhoneNumber=0999000111      -> 200 one item:
  {"id":2,"serviceTitle":"CONSULTING-SVC-20261210",
   "serviceSlug":"consulting-svc-20261210",
   "taskListUrl":null,"createdAt":1796937781000}
Cookie: contactPhoneNumber=0000000000      -> 200 empty
```

No login, OTP, signed token, or proof of control is involved. Anyone who knows a victim phone number can set the cookie themselves and enumerate that victim's consultation registrations. The response does not include the full message body, email, enterprise name, or description, but it does expose consultation activity, service interest, mail ids and timestamps. Where a customer integration supplies `taskListUrl`, that link can also leak.

### 6.2 The page route is also public and sets plaintext identifier cookies

`GET /customers/{identifier}/consultations/history` is public. For a phone-shaped identifier it returned 200, rendered the consultation history server-side, and set:

```text
Set-Cookie: contactPhoneNumber=0999000111; Path=/; Max-Age=604800
```

Notably absent in the observed local HTTP response were `HttpOnly`, `SameSite`, and `Secure`. `HttpOnly` absence is intentional because JavaScript reads the cookie to prefill the lookup modal, but it still leaves a seven-day plaintext identifier in browser storage.

### 6.3 Email lane is broken, not safe

Email-shaped identifiers did not produce the equivalent working flow in runtime:

- direct `/customers/consulting-victim@example.com/consultations/history` returned a generic/non-matching page with no useful history and no email cookie;
- raw `Cookie: contactEmail=consulting-victim@example.com` produced `400 {"request":"invalid"}`;
- percent-encoded `%40` variants produced 200 but no rows because the literal encoded value did not match the stored email.

The correct conclusion is **email consultation history is functionally broken or at least transport-fragile**, not that it is protected. Phone remains a working unauthenticated oracle.

### 6.4 `${emailOrPhone}` correction

The root/services pages contain:

```js
window.location = `/customers/${emailOrPhone}/consultations/history`;
```

This is an intentional JavaScript template literal, not an unresolved server-side template marker. The older corpus's raw-marker concern is retracted.

## 7. Active HTML and stored-XSS surfaces

### 7.1 Registration message HTML is raw-concatenated and stored

Runtime probe:

```json
registerEnterpriseName=<b onclick="window.enterpriseProbe=1">ProbeEnt</b>
registerDescription=<img src="x" onerror="window.consultingProbe=1"> benign
```

Server response: `204`. SQL row `id=3` contained those strings verbatim inside `mail_content`. `<script>` and `<iframe>` descriptions are rejected, but event-handler HTML and enterprise-name HTML are not.

The ezymail admin detail page at `/ezymail/mails/3` embedded the mail content as:

```html
<iframe class="mail-content" scrolling="no" srcdoc="&lt;... onerror=&quot;window.consultingProbe=1&quot; ...&gt;">
```

There is no `sandbox` attribute. HTML entity decoding is normal attribute parsing, so the iframe receives active markup as its document. This is a concrete stored-active-content chain into an operator browser. It should be treated as stored XSS even though the exploit payload used only a benign window marker and no browser execution recording was performed in this parent-only pass.

### 7.2 Service/catalog JSON feeds feed raw client-side `.html()` sinks

Runtime created a published `SERVICE` post whose title contained:

```text
CONSULTING-XSS-20261210 <img src="x" onerror="window.consultingServiceProbe=1">
```

`GET /api/v1/services` returned that title verbatim in JSON. The consulting service list AJAX renderer builds:

```js
<h3 class="our_service_title">${service.title}</h3>
<div class="our_service_des">${service.summary}</div>
```

and inserts it with `.html()` or `.append()`. Consultation history similarly concatenates `history.serviceTitle`/`serviceSlug` into `.html()`. FAQ and document list renderers use the same pattern for question/title/code/media values. Therefore content-control roles that can create service posts or influence catalog/product/FAQ fields can produce stored DOM XSS for public visitors. Initial server-rendered service cards use `th:text` for titles, so the primary decisive sink is the AJAX “search/view more” path plus raw `th:utext` rendering of rich content.

### 7.3 Intentional trusted-active-content boundary

The theme intentionally renders many CMS-controlled bodies with `th:utext`: service content/steps, post/page content, document descriptions, page fragments, customer review content, footers/copyright, why-choose-us/team/services titles and home animation HTML. This is consistent with the broader ezyarticle active-content trust model. Consulting widens the blast radius because it composes so many content stores into one public theme; do not treat fragment/content edit permissions as low risk.

## 8. Document-library boundary

Runtime fixture setup activated VND, created a default shop, created product `CONSULTING-DOC-20261210`, linked it to the auto-created `document` category, then observed:

```json
GET /api/v1/documents -> one item:
  code=CONSULTING-DOC-20261210
  price=1000.000000
  formattedPriceIncludeIsoCode="1,000 VND"
```

`/documents` rendered it. `GET /documents/CONSULTING-DOC-20261210` rendered details.

However, detail lookup bytecode calls only `getProductDetailsByCode`; it does not pass or validate `documentService.getDocumentProductCategoryId()`. Runtime proof:

1. Create `CONSULTING-NONDOC-20261210` as a published product with **no document-category link**.
2. `GET /documents/CONSULTING-NONDOC-20261210` returned 200 and rendered its product name.
3. `GET /api/v1/documents` still correctly excluded it because list filtering is category-scoped.

So the public document-detail route is an alias for displayable ecommerce products, not strictly a document-category detail route. Product status still matters in principle through inherited ecommerce displayable-status logic, but the full status matrix was not runtime-rehearsed. What is runtime-confirmed is the error shape: invalid/invisible document URLs render the themed not-found page as HTTP 200 with `<title>Not found</title>` rather than a clean 404, which is poor SEO/error semantics but not a consulting-specific storage flaw.

Keyword behavior is token-sensitive: exact/full hyphenated product-code terms matched, while broad substrings such as `CONSULTING`/`doc` did not match the fixture in this runtime. Treat search as token search, not substring search.

## 9. Theme/output review and client-side trust boundaries

Confirmed high-risk template patterns:

- service AJAX title/summary/icon class concatenation into `.html()`/`.append()`;
- history service title/slug and customer task URL concatenation;
- FAQ question concatenation;
- document code/title/banner media URL concatenation;
- many intentional `th:utext` CMS rendering sinks;
- contact-method `contactUrl` emitted through `th:href` with no consulting-side scheme filter;
- branch `mapLocation` emitted directly as an anchor URL when present, otherwise concatenated into a Google Maps URL.

Some fields are only writable by privileged admins, but the registration-mail chain is attacker-controlled and the service/content chains are shared with lower-content roles depending on deployment RBAC. The 0.1.7 language-menu hardening is real but very narrow; it does not address these broader sinks.

## 10. Compatibility, migration and upgrade guidance

Because there are no consulting migrations:

1. Backup/rollback must cover shared plugin tables, not `consulting_*` tables.
2. Activation mutates shared ecommerce/ezysupport rows: `document` category plus default Zalo/Phone contact methods.
3. Removing consulting does not remove those rows and does not remove registration mails, posts, products, customers, shops, or page fragments.
4. A rollback of ecommerce/ezysupport/ezyarticle can break consulting even if consulting's own files are unchanged.
5. Version skew matters: consulting 0.1.7 was compiled against older dependency metadata while the current marketplace closure installs newer dependency versions.
6. Treat `GET /consulting/branches` as a state-changing convenience route on a fresh install; do not let crawlers or health checks hit authenticated admin routes with a privileged session.

## 11. Operational hardening recommendations

Immediate:

1. **Restrict or disable public consultation history** until it uses proof of control (OTP/signed token/account session). At minimum never rely on client-set raw phone/email cookies.
2. **Sanitize consultation registration enterprise/description content before storing**, or render mail details in a sandboxed iframe with scripts/forms disabled.
3. **Rate-limit registration server-side** and add captcha/spam checks explicitly to the consulting endpoint; do not assume ezysupport contact-us protections apply.
4. **Restrict service/post/content roles** because service titles and rich content can become stored public XSS in consulting templates.
5. **Fix document detail authorization/category semantics** if `/documents` is intended to expose only document products.
6. **Set correct `adminUrl`/webUrl settings** before using the workflow; otherwise operator mail links point at stale hosts such as `localhost:9090`.
7. **Do not interpret `SENT` as delivery.** It only means the mail row was accepted locally.

Longer-term:

- Replace trust-the-identifier history lookup with signed, expiring links or account-bound history.
- Add server-side output encoding helpers for AJAX templates rather than concatenating raw JSON fields.
- Make bootstrap mutations explicit/idempotent and documented in install/rollback runbooks.
- Remove state mutation from GET convenience routes.

## 12. Evidence matrix

| Claim | Evidence class | Result |
|---|---|---|
| 0.1.7 has zero class behavioral diff | artifact byte-for-byte class hash comparison | confirmed |
| language menu hardening is the only behavioral template diff | artifact diff | confirmed |
| zero own tables/SQL | artifact + runtime schema census | confirmed |
| services are published ezyarticle `SERVICE` posts | artifact + runtime fixture | confirmed |
| registration persists to ezymail + shared metadata | artifact + runtime SQL | confirmed |
| spam/captcha wrapper bypass | artifact call-chain + runtime anonymous/replay acceptance | confirmed |
| active registration HTML stored verbatim | runtime SQL + admin HTML inspection | confirmed |
| phone-based arbitrary history lookup | runtime cookie matrix | confirmed |
| email history working lane | runtime probes | broken/fragile, unresolved design intent |
| service title raw JSON + client `.html()` sink | runtime JSON + template artifact | confirmed sink chain; browser execution not independently recorded |
| non-document product visible at document detail URL | runtime reversible fixture | confirmed |
| list endpoint category-scoped | runtime positive/negative fixture | confirmed |
| admin routes require login | runtime negative controls | confirmed |
| zero independent lane evidence | lane creation failures | explicit limitation |

## 13. Fixture cleanup

Disposable fixture posts, products, registration mails and their direct metadata/history rows were removed after evidence capture. Bootstrap rows that the plugin itself created or activated (`document` category, default contact methods, shop/currency state) were left as runtime installation state; they are documented side effects rather than test-only residue.

## 14. Remaining open questions

Registered in `docs/open-questions.md` as consulting entries 283–287:

- intended security/design model for consultation-history identity proof;
- exact RBAC matrix for who can create/modify service posts, document products, contact methods and page fragments;
- outbound supporter/response-mail behavior once SMTP and supporter settings are configured;
- whether non-category product exposure at `/documents/{code}` is intentional aliasing or a defect;
- which plugin/task integration is expected to produce `taskListUrl` and whether consultation should create CRM/task work items by default.
