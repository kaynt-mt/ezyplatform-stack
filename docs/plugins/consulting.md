# consulting

Consulting-business site package — services showcase, document library, consultation registration, branches/employees/team-members presentation, plus a dedicated theme. **Deep-dive correction:** it is a thin composition layer over shared content/commerce/mail plugins, not a standalone consulting workflow system.

- **Marketplace version:** `0.1.7` · **Deep-dived:** 2026-12-10 · evidence: [consulting deep dive](../research/consulting-deep-dive-2026-12-10.md)
- **Method:** parent-only artifact bytecode/template inspection plus isolated disposable-runtime probes. Independent lanes failed with `out_of_quota`; do not treat this as independently cross-checked.
- **Production-like exposure verdict:** **unsafe to expose as-is for sensitive consulting intake**. Anonymous registrations bypass spam/captcha protections, active HTML is stored and shown to operators, and phone-number consultation history is an unauthenticated identifier oracle.

> **Shape:** consulting owns **zero tables, zero SQL migrations and zero admin API routes**. It composes ezyarticle posts, ezysupport service metadata/contact flow, ezymail storage, ecommerce products/shops, platform users/admins, ezycrm data and optional ezyoa task links.

---

## Corrected architecture facts

| Concern | Correct answer | Evidence |
|---|---|---|
| Services catalog | **ezyarticle posts of type `SERVICE`** | published service fixture appeared in `/api/v1/services`, `/services`, `/services/{slug}` and home |
| Documents | **ecommerce products linked to category `document`** | list API returned product only after linkage |
| Consultation persistence | **ezymail rows of type `REGISTER_CONSULTATION` + shared metadata** | runtime SQL row with `supportServiceId` and `supportUserPhoneNumber` |
| Own tables | none | artifact has no SQL; runtime has no `consulting_*` tables |
| Own admin APIs | none | 7 admin pages only |
| `${emailOrPhone}` | intentional JavaScript template literal | not unresolved Thymeleaf |
| CRM/order/task creation | none in default registration chain | `taskListUrl` is optional external integration output |

## Feature inventory

| Feature | Status | Evidence |
|---|---|---|
| Public service catalog/detail | ✅ runtime | published `SERVICE` post became visible end-to-end |
| Consultation registration | ⚠️ runtime-working but unsafe | anonymous valid POST -> 204 and ezymail persistence |
| Consultation history | ⚠️ runtime-working but unsafe | phone cookie returned victim history without authentication; email lane broken/fragile |
| Document library | ⚠️ runtime | list is `document`-category scoped; detail is **not** category-scoped |
| News/FAQ/public content | ✅ runtime | inherited ezyarticle/ezysupport routes live (`/news`, `/api/v1/news`, `/faqs`, `/api/v1/faqs`) |
| Admin presentation screens | ✅ runtime | `/consulting/` and six redirect/inherited pages; all tested unauthenticated requests redirected to `/login` |
| Dedicated theme | ✅ artifact/runtime | services/documents/FAQs/history/contact/home templates active |
| Own data lifecycle | ❌ none | install/uninstall does not own or clean the underlying rows |

## Route/auth inventory

### Admin lane — 7 consulting-branded pages, zero admin APIs

- `/consulting/` — module index
- `/consulting/branches` — redirects into ecommerce shop admin; bytecode can create a default activated shop during this GET when none exists
- `/consulting/customers` — redirects to core `/users`
- `/consulting/employees` — redirects to `/admins`
- `/consulting/team-members` — redirects to `/users/roles/team-member`
- `/consulting/pages/fragments` — inherited ezyarticle page fragments
- `/consulting/help` — inherited ezysupport help

### Consulting-specific web surface

Public views: `/`, `/services`, `/services/{slug}`, `/documents`, `/documents/{code}`, `/customers/{identifier}/consultations/history`, `/history`, plus inherited `/news`, `/news/{slug}` and FAQ/content pages.

Public APIs:

- `POST /api/v1/services/{id}/consultation/register` — anonymous accepted in runtime
- `GET /api/v1/consultations/history` — reads client-controlled `contactEmail`/`contactPhoneNumber` cookies
- `GET /api/v1/documents`
- inherited live APIs include `/api/v1/services`, `/api/v1/news`, `/api/v1/faqs` and wider ezyarticle/ezysupport/ecommerce families

## Highest-risk findings

### 1. Registration bypasses contact-us spam/captcha machinery

Consulting calls `WebContactUsService.addContactUsMessage` directly rather than the ezysupport controller service that runs the `ezysupport_check_contact_us_spam` event. Runtime consequences:

```text
three identical submissions -> 204, 204, 204 -> three rows
blank email                 -> 204 despite HTML required marker
iframe/script description   -> 400 invalid
```

There is no captcha field in the consulting form and no dedupe/rate limiting in the handler.

### 2. Registration active HTML is stored and reaches operator UI

A benign probe containing `onclick` and `onerror` markup returned 204 and was stored verbatim in `ezymail_mails.mail_content`. The ezymail admin detail page renders mail HTML in an unsandboxed iframe `srcdoc` after normal attribute decoding. Treat this as a concrete stored-XSS chain into operator browsers even though this parent-only pass did not record final browser execution.

### 3. Phone-number consultation history is an identifier oracle

`GET /api/v1/consultations/history` reads raw cookies. Runtime:

```text
Cookie contactPhoneNumber=0999000111 -> 200 with the victim registration
no cookie / unknown phone            -> 200 empty
```

No password, OTP, signed token, or proof of phone control exists. The response exposes service titles/slugs, mail ids, timestamps and potentially `taskListUrl`. The email lane is broken/fragile in cookie transport, not protected.

### 4. Public service/catalog JSON feeds raw `.html()` sinks

A published `SERVICE` title containing a benign active-HTML marker was returned verbatim by `/api/v1/services`. The consulting AJAX renderer concatenates service title/summary and other catalog fields directly into `.html()`/`.append()`. Content-authoring permissions therefore become stored public XSS risk in this theme.

### 5. Document detail is broader than the document category

Runtime created a published ecommerce product **not linked** to `document`; it was correctly absent from `/api/v1/documents` but still rendered at `/documents/{code}`. Only the list is category-scoped. Product publication status still gates visibility through inherited ecommerce logic.

## Bootstrap and lifecycle side effects

Activation mutates shared plugin data even though consulting owns no migrations:

- creates ecommerce product category `document` when absent;
- creates default ezysupport contact methods `zalo` and `phone`;
- can create a default activated ecommerce shop from the authenticated branch-menu GET when none exists;
- writes registrations into ezymail/shared metadata and content/products into ezyarticle/ecommerce.

Rollback therefore cannot be expressed as “drop consulting tables”. Back up and rehearse rollback across shared tables before removing or downgrading dependencies.

## Security/operations guidance

Immediate hardening before real intake use:

1. Disable or restrict public consultation history until identity proof uses OTP/signed expiring links/account sessions.
2. Sanitize registration enterprise/description before persistence or sandbox mail-content rendering.
3. Add explicit captcha/rate-limit/spam checks to the consulting registration endpoint; do not rely on ezysupport contact-us protections.
4. Restrict service/post/content/product editing roles; treat them as public-XSS-capable in this theme.
5. Decide and enforce whether `/documents/{code}` is a document-only route or a generic product alias.
6. Configure correct admin/web base URLs before relying on operator mail links; fixture output embedded a stale `localhost:9090` link.
7. Do not interpret ezymail status `SENT` as delivered-to-supporter; it is local workflow state.

## Known gaps / open questions

Consulting-specific questions are registered as OQ-283–OQ-287: history identity design, RBAC exploitability matrix, outbound mail behavior, document-category intent and task/CRM integration expectations. The older OQ-36 storage question is now answered: registrations persist in ezymail/shared metadata.

## Evidence log — 2026-12-10

1. Artifact hash/diff comparison proved zero class-bytecode changes from 0.1.6 to 0.1.7; only the language-menu hardening diff is behaviorally relevant.
2. Runtime schema census found no consulting tables; artifact contains no SQL.
3. Runtime service fixture proved `SERVICE` posts power the public catalog.
4. Runtime SQL proved registrations persist as ezymail `REGISTER_CONSULTATION` rows with phone/service metadata.
5. Runtime registration/history/product probes established the validation, replay, privacy and document-boundary findings above.
6. Full detail and exact evidence tables: [consulting deep dive](../research/consulting-deep-dive-2026-12-10.md), [parent artifact cross-check](../research/consulting-parent-artifact-crosscheck-2026-12-10.md), [runtime cross-check](../research/consulting-0.1.7-runtime-crosscheck-2026-12-10.md).

[Back to the plugin index](README.md)
