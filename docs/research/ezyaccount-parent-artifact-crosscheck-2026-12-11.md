# Ezyaccount parent artifact cross-check — 2026-12-11

Status: **PARENT-ONLY DONE_WITH_CONCERNS**. Independent artifact/runtime lanes could not be created because the child-session quota was exhausted. This report is therefore not independent cross-check evidence; every decisive statement below was checked directly against the marketplace zips, class bytes, decompiled bytecode, templates, SQL and the deployed sandbox jars.

Matrix: [ezyaccount-parent-artifact-matrix-2026-12-11.json](ezyaccount-parent-artifact-matrix-2026-12-11.json)

## Exact artifact identity

- Marketplace artifact: `https://ezyplatform.com/api/v1/released-projects/ezyaccount/0.2.4/download?platformVersion=1.3` (the marketplace download endpoint still uses this platform query shape even when the sandbox core is newer).
- 0.2.4 zip: sha256 `19e0513defaa0f0cabb07cd38d8cac2619b619902cccc1c0ba8bb3de4fc217e9`, size 2,750,232 bytes.
- Runtime/deployed hashes match the artifact exactly:
  - admin plugin `947f13a72b9078fb51b439d14c9b06aa73dde7b2b713c8f9ca4d8f4eabd0f035` — 21 classes, 23,304 bytes;
  - web plugin `4d8a57fea70e0454deca7cb91bccd707a0e76ae5f5bb17ca7b81bdf69478de68` — 56 classes, 87,851 bytes;
  - SDK `bf09b98f864c367b59b76755dcc3016d989cb5311a14079ca50cbc0c0e380aea` — 47 classes, 59,995 bytes.
- Modules: admin-plugin and web-plugin only; no socket module. Both declare package `org.youngmonkeys.ezyaccount`, version `0.2.4`, Java target `1.8`, dependency `ezyarticle`.
- Runtime schema census: exactly three `ezyaccount_*` tables.

## Release-chain diff — what actually changed

| Transition | Exact delta |
|---|---|
| 0.2.0 → 0.2.1 | introduced `scripts.sql`, account-member UI/template/message resources and member/member-role bytecode surface; multiple profile/inbox templates changed |
| 0.2.1 → 0.2.2 | tiny `media-modal.html` resource change plus rebuild/version metadata; Java class bytes unchanged |
| 0.2.2 → 0.2.3 | added `info.properties` and `two-factor.html`; Java class bytes unchanged |
| 0.2.3 → 0.2.4 | zip path normalization, Arabic message resources, css/notification-template changes; Java class bytes unchanged |

Important correction: although every versioned jar hash changes, normalized `.class` entry CRCs are identical across 0.2.1→0.2.4 for all three module jars. The member-framework defects below were not fixed in 0.2.4.

## Route inventory — activation by subclassing, not just six plugin routes

The stock ezyaccount web plugin activates **34 user-authenticated web API routes**:

### Six ezyaccount-prefixed routes — `/ezyaccount/api/v1`

| Method+path | Purpose |
|---|---|
| `GET /account` | caller profile composed from core user + optional customer-details event + user meta |
| `PUT /account/update` | combined core-user/profile/customer update |
| `GET /account/members` | caller-owned activated member bindings |
| `POST /account/members/add` | add member binding if enabled and role registry populated |
| `DELETE /account/members/{id}` | delete caller-owned binding; silently no-ops when absent/foreign |
| `GET /account/member-activity-histories` | caller-owned member activity audit feed |

### Twenty-eight unprefixed `/api/v1` routes exposed through annotated subclasses

| Family | Routes |
|---|---|
| core account via `WebApiCommonAccountController` | `PUT /account/update-avatar` · `PUT /account/update-cover-image` · `PUT /account/update-password` · `PUT /account/update` |
| media via `WebApiEzyAccountMediaController` | `POST /media/add` · `POST /media/{id}/replace` · `POST /media/{name}/replace-by-name` · `POST /media/{id}/reduce-file-size` · `POST /media/{name}/reduce-file-size-by-name` · `PUT /media/{name}` · `DELETE /media/{name}` · `PUT /media/{name}/restore` · `GET /media/{name}/public` · `PUT /media/{name}/public` · `PUT /media/{name}/unpublic` · `GET /media/{name}/details` · `GET /media/{id}/replace-history` · `GET /media/list` · `GET /media/settings` |
| letters via `WebApiEzyAccountLetterController` | `GET /account/letters/count` · `GET /account/letters` · `POST /account/letters/{id}/read` · `POST /account/letters/read` · `DELETE /account/letters` |
| notifications via `WebApiEzyAccountNotificationController` | `GET /account/notifications/count` · `GET /account/notifications` · `POST /account/notifications/{id}/read` · `POST /account/notifications/read` |

The pattern is exact: subclasses add class-level `@Api`, `@Authenticated` and `@Controller`, causing inherited core `@Do*` methods to become live. The core media details controller contributes 14 inherited routes; ezyaccount itself adds `/media/settings`.

Admin lane API surface is only `PUT /settings` (externally mounted as `/ezyaccount/api/v1/settings` by plugin routing). There is no admin JSON GET settings API; the admin HTML settings page is a separate view route.

## Schema and migration inventory

`scripts.sql` appears first in 0.2.1 and is byte-identical through 0.2.4. It creates exactly:

1. `ezyaccount_account_member_entities` — polymorphic `account_type/account_id`, polymorphic `member_type/member_id`, polymorphic `entity_type/entity_id`, status/timestamps; unique key over all six polymorphic columns.
2. `ezyaccount_account_member_entity_roles` — `account_member_entity_id`, `role_type`, `role_id`, status/timestamps; unique key over `(account_member_entity_id, role_type, role_id)`.
3. `ezyaccount_account_member_entity_activity_histories` — member-entity id, denormalized entity type/id, feature/method/uri/uri_type, `parameters mediumtext`, created_at; many pagination indexes.

There are no foreign keys and no down migration. No ALTER migration exists after 0.2.1 because the schema did not change through 0.2.4. Runtime indexes match the create DDL. Deleting a member binding deletes role rows but **not** activity-history rows; the API then hides those orphaned rows because its pagination path joins/filters through member bindings, while the raw rows remain in the database.

## Decisive artifact facts

### 1. Stock HTML account pages are not registered

`AccountController` contains `@Authenticated` plus `@DoGet` methods for `/account`, `/account/edit`, `/account/inbox`, `/account/members` and `/account/inbox/{letterId}`, but the class has **no `@Controller` annotation**. Artifact alone predicts non-registration; runtime confirms generic not-found pages.

There is a second latent mismatch if an integrator activates/subclasses the controller: it asks for templates `account/profile`, `account/profile-edit`, `account/inbox`, `account/account-members` and `account/inbox-letter`, while the artifact ships `templates/ezyaccount/profile.html`, `profile-edit.html`, `inbox.html`, `account-members.html` and `inbox-letter.html`. Copying the resources into `templates/account/` during analysis did not help because the primary failure is controller registration.

### 2. The stock member API is much narrower than the schema

The schema is double-polymorphic, but the stock API hard-codes:

- `account_type=ezy_users`, `account_id=<caller user id>`;
- `member_type=ezy_users`;
- `entity_type=''`, `entity_id=0`;
- `role_type=ezy_users`.

Thus the endpoint is a personal user-member binding mechanism, not organization-account CRUD and not arbitrary entity management. The generic polymorphic model is an in-process framework/SPI for other plugins or custom code.

### 3. The role registry is in-memory and empty unless integrators populate it

`AccountMemberEntityRoleManager` is a concurrent in-memory map populated only by programmatic registration calls. No plugin artifact in the inspected free stack registers ezyaccount member role names. Runtime confirms even real user-role names are rejected as invalid. Consequently stock member addition is nonfunctional even when `allowAddingAccountMembers=true`.

If an integrator does populate the registry, artifact reveals two further defects:

- `addUserAccountMember` grants **all registered role names for `ezy_users`** globally through `userRoleService.saveUserRolesByUserIdAndRoleNames`, not merely the roles selected in the request;
- `removeUserAccountMember` deletes only the member binding/role rows and does not revoke those global user roles.

Neither latent path is runtime-reproducible without custom integrator code, so it must not be presented as a stock exploit. It is a serious integration trap.

### 4. Membership is not authorization

`WebAccountMemberPermissionControllerService` implements a method+URI evaluator: self access for `accountType=ezy_users/accountId=memberUserId`, otherwise activated member bindings plus role-feature mappings. Grep across ezyaccount controllers finds no internal use. The service is an SPI integrators may call; merely adding a member does not protect any resource or endpoint.

### 5. Activity logging is powerful but privacy-dangerous and opt-in

`WebAccountMemberEntityActivityHistoryControllerService` serializes `arguments.getParameters()` wholesale into `parameters mediumtext` through JSON conversion, without allowlist/redaction/retention logic. It also uses the raw request URI. No internal ezyaccount callers exist in 0.2.4, so this is an integrator-invoked audit primitive, not automatic HTTP auditing. The read API omits the parameters field, but the database retains plaintext parameters.

### 6. Profile storage uses the misspelled key `dateOfBird`

`META_KEY_DATE_OF_BIRTH` is exactly `dateOfBird`. The public JSON field remains `dateOfBirth`; persistence and fallback reads use `dateOfBird`. Any operator/integration querying the intuitive `dateOfBirth` meta key will miss the stored value.

### 7. Sparse profile update is destructive by construction

`WebUpdateCustomerModel` uses primitive `long` for date/address numeric fields. On a sparse `{}` update those fields become non-null zero values and are written because core `saveUserMetaUniqueKeys` only filters Java nulls. Description is explicitly converted with `emptyIfNull` before being saved as text. Therefore a sparse update resets the date-of-birth/address numeric meta values to zero and blanks the description meta row, while nullable string fields are omitted.

The combined `/account/update` endpoint is also nontransactional across core-user update, user-meta writes and the `ezyaccount_update_user` event. Artifact shows no transaction boundary; failures after early writes can leave partial state.

### 8. ezyaccount is soft-integrated with ecommerce/ezycrm, despite declaring only ezyarticle

No ezyaccount class bytes reference ecommerce, ezycrm or ezylogin classes. Integration is event/template based:

- geography data comes through `fetch_activated_countries`, `fetch_activated_provinces_by_country_id`, `fetch_activated_districts_by_province_id`, `fetch_activated_wards_by_district_id`, `fetch_address_text`;
- customer composition asks for `fetch_customer_details`;
- profile updates emit `ezyaccount_validate_user_update` and `ezyaccount_update_user`.

ezycrm implements `fetch_customer_details` and consumes `ezyaccount_update_user`. Once ezycrm is present, a self-service profile update can create/update a CRM customer row and customer-history row. Ezyaccount therefore changes CRM population behavior even though it neither declares nor bytecode-references ezycrm.

The event key contract is misaligned for birthdate: ezyaccount emits `dateOfBirth`, while ezycrm's consumer expects `dateOfBirthValue`. Artifact therefore predicts CRM `date_of_birth` is not populated by this path. Runtime confirmed null in the fixture.

### 9. CRM customer-details precedence can mask user-meta erasure

The response decorator prefers non-null fields from `fetch_customer_details` over user meta. Sparse update erasure in user meta can therefore be hidden when ezycrm still has the older field. This is not cache staleness; it is two data stores with different sparse-write semantics and a precedence rule.

### 10. Arbitrary metadata keys are forwarded without an allowlist

`GET /account` accepts `metadataKeys` and `metadataTextKeys` and forwards them verbatim into `fetch_customer_details`. ezycrm's handler uses those keys directly in latest-meta lookups. If no handler/customer exists, the keys are inert. If ezycrm is present and a customer row exists, they become a self-scoped arbitrary user-meta read surface.

### 11. Validation is length/HTML-shape oriented, not business-format validation

The profile validator checks required fields, maximum lengths, future/negative birthdate, invalid shirt size and malformed HTML/script tags. It does not enforce email syntax for `companyEmail`/`invoiceRecipientEmail` and does not enforce phone syntax for `companyPhoneNumber`. It also does not enforce ecommerce's `ecommerce_web_user_address_required` server-side; that setting is passed to the dormant HTML form but the API validator does not require address fields.

`Htmls.containsScriptTag` plus `validateHtmlContent` does not remove ordinary event attributes. Runtime accepted an `onclick` attribute in description. Stock profile rendering uses `th:text`, so this is stored active HTML/PII data rather than a stock profile XSS sink.

### 12. HTML/template active-content boundaries

- `profile.html` renders description with `th:text` — escaped.
- `inbox-letter.html` renders `letter.content` with `th:utext` — raw HTML if the dormant page is activated or the template is reused.
- `inbox.html` list rendering escapes sender/title/plain extracted content.
- `notification.html` escapes title/icon in HTML, but passes raw `deepLink` into `window.location` after marking read. A malicious `javascript:` deep link is a latent sink if a producer can store it and the fragment/page is used.
- `account-members.html` HTML-escapes `entity.url` but does not validate the URL scheme before placing it in `href`. Exploitability depends on an entity fetcher supplying attacker-controlled dangerous URLs.
- Fragment overrides intentionally use raw `ezy:utext`; admin-authored page fragments are trusted active content.

### 13. Phone verification is self-asserted and dormant in stock

The default verify-phone script writes user input into cookie `newAccountVerifyPhoneNumber` and reloads. The decorator compares request/cookie values, sets `accountVerifyPhoneNumber` for one week, `HttpOnly`, path `/`, but without Secure/SameSite attributes in the artifact code. No OTP, signature, server-side proof or phone ownership check exists. Moreover the gate is part of the dormant `AccountController` HTML path; it does not protect the already-live JSON profile API.

### 14. Two-factor UI is present but orphaned

`two-factor.html` was added in 0.2.3 and calls real ezylogin `/ezylogin/api/v1/users/me/2fa` endpoints. Artifact search finds no stock reference include, and `PageFragmentConfig` does not register a `two_factor` fragment. It is usable only if a theme/integrator deliberately includes it.

### 15. Dead/stale dependency metadata

The artifact bundles ZXing `core/javase`, `jai-imageio-core` and `jcommander`, but direct constant-pool scans find no references to ZXing, javax.mail, jcommander, ecommerce, ezycrm or ezylogin in ezyaccount class bytes. `dependencies.xml` is a compile template with stale versions (`ecommerce 1.5.6`, `ezyarticle 1.5.5`, `ezycrm 0.6.2`, `ezylogin 0.4.5`, `ezymail 0.3.3`) and system-path references. Treat it as build metadata, not a reliable runtime dependency declaration.

## Artifact verdict

Ezyaccount 0.2.4 is simultaneously:

1. a real JSON self-service composition layer that activates significant core account/letter/notification/media APIs;
2. a dormant HTML account-area shell that is not mounted in stock;
3. a narrow personal member-binding endpoint;
4. a broader but unenforced polymorphic membership/activity SPI.

The most dangerous misreading is to treat the schema as proof of organization accounts, working ACLs or automatic audit coverage. None of those is true in stock. The second dangerous misreading is to treat the API as isolated user meta: with ezycrm installed it becomes a CRM write/read bridge, including sensitive metadata exposure and CRM history side effects.
