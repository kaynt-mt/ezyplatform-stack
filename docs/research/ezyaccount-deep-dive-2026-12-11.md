# Ezyaccount deep dive — 2026-12-11

Status: DONE_WITH_CONCERNS. Evidence is exact artifact inspection plus disposable-sandbox runtime probes. **No independent lane evidence exists**: child sessions were quota-blocked, so decisive claims were parent-checked against exact bytecode/templates/SQL, marketplace/runtime jar hashes, HTTP responses, database rows and cleanup state.

Cross-check artifacts: [parent artifact report](ezyaccount-parent-artifact-crosscheck-2026-12-11.md) / [artifact matrix](ezyaccount-parent-artifact-matrix-2026-12-11.json) and [runtime report](ezyaccount-0.2.4-runtime-crosscheck-2026-12-11.md) / [runtime matrix](ezyaccount-0.2.4-runtime-matrix-2026-12-11.json).

## Exact artifact and inventory

- 0.2.4 zip sha256 `19e0513defaa0f0cabb07cd38d8cac2619b619902cccc1c0ba8bb3de4fc217e9`, size 2,750,232.
- Runtime/deployed jars match artifact exactly: admin `947f13a72b9078fb51b439d14c9b06aa73dde7b2b713c8f9ca4d8f4eabd0f035` / 21 classes; web `4d8a57fea70e0454deca7cb91bccd707a0e76ae5f5bb17ca7b81bdf69478de68` / 56; SDK `bf09b98f864c367b59b76755dcc3016d989cb5311a14079ca50cbc0c0e380aea` / 47.
- Exactly **34 user-authenticated web API method+URI routes** plus **1 admin settings API**; exactly **3 plugin-owned tables**.
- Release-chain correction: 0.2.1 introduced the member schema/UI; 0.2.2, 0.2.3 and 0.2.4 did not change normalized Java class bytes. 0.2.4 is Arabic/css/notification-template resource maintenance, not a security hardening release.
- Both modules declare only `ezyarticle`. Real integration with ecommerce/ezycrm/ezylogin is soft event/template wiring, not bytecode-level dependency.

## Operational verdict

Ezyaccount 0.2.4 is **not** the working organization-account/membership product the schema suggests. In stock it is primarily a JSON self-service/profile composition plugin that activates core account, media, inbox and notification APIs. Its HTML account shell is not mounted, its member-add flow is nonfunctional without custom role registration, and its broad polymorphic membership/activity model is an SPI rather than enforced ACL infrastructure.

The most sensitive boundary appears only when ezycrm is installed: profile reads can expose arbitrary self user-meta keys, including a benign plaintext forgot-password-token canary, and profile writes create/update CRM customer rows plus credential-bearing CRM history snapshots. Treat ezyaccount as an identity/PII integration bridge, not as a small harmless account UI.

## Decisive findings — runtime-confirmed chains

1. **The stock HTML account shell is absent.** `/account`, `/account/edit`, `/account/inbox`, `/account/members` and letter detail pages return generic not-found. Artifact root cause is exact: `AccountController` has `@Authenticated` and `@DoGet` methods but no `@Controller`. A second latent mismatch is that it asks for `account/*` templates while the artifact ships `templates/ezyaccount/*`.
2. **The JSON account API is live independently of that shell.** `GET /ezyaccount/api/v1/account` returns core user fields, avatar/cover details, profile meta and optional CRM/customer fields to the authenticated caller.
3. **The plugin activates a much larger core surface than its six prefixed routes.** Exact runtime/artifact inventory is 34 web API routes: six `/ezyaccount/api/v1` member/profile routes plus unprefixed core account/media/letter/notification endpoints exposed through annotated subclasses. Admin adds one settings PUT.
4. **Admin settings PUT is sparse-destructive.** `PUT {}` returned 204 but wrote explicit false booleans and empty arrays, clearing implicit displayed-field and shirt-size defaults. Bogus profile-field vocabulary was accepted. Always send complete settings.
5. **Sparse profile update is destructive.** `PUT /ezyaccount/api/v1/account/update` with `{}` returned success but reset primitive numeric meta values (`dateOfBird`, address ids) to zero and blanked the description meta row. Nullable string fields were omitted. This is not a merge-only patch and not full replacement either: primitive/defaulted fields are destructively written while nullable string fields are omitted.
6. **The birthdate storage key is literally misspelled.** The API field `dateOfBirth` persists under user-meta key `dateOfBird`; fallback reads use the same typo. Operators querying `dateOfBirth` meta will miss it.
7. **Business contact validation is weak.** Runtime accepted `companyEmail=not-an-email`, `invoiceRecipientEmail=also-not-email` and `companyPhoneNumber=notaphone`. The validator checks lengths/required fields and some HTML shape, not email/phone formats.
8. **Type confusion is a server error.** Nonboolean `updateUser` caused HTTP 500 `ClassCastException` because the controller casts request values without type validation.
9. **Active HTML is stored, but stock profile escaping changes the XSS verdict.** Description containing an `onclick` attribute was stored raw. Stock `profile.html` uses escaping (`th:text`), so this is not a stock profile XSS sink. It remains active HTML/PII copied into consumers such as CRM and dangerous if any consumer renders it raw.
10. **Core account/password/avatar/media positive controls are real.** Required user fields, duplicate phone and `javascript:` website rejection work; wrong old password does not revoke the token while correct password change does; avatar/cover ownership and tested media owner boundaries return correct failures/successes.
11. **Multipart media validation remains untested.** The sandbox returns `fileUpload: disabled`; do not infer upload hardening from the owner-check positives.
12. **Letters/notifications are recipient-scoped but bulk semantics are misleading.** Cross-user single-item reads return 404. Bulk cross-user ids silently no-op while owned ids still process, so a success response does not prove every requested id was valid.
13. **Stock member-add is nonfunctional even when enabled.** With `allowAddingAccountMembers=true`, even real core role names fail validation because the in-memory member-role registry is empty. The registry must be populated programmatically by an integrator.
14. **The schema is broad, but the stock member API is narrow.** It hard-codes caller user as account, member type `ezy_users`, blank entity type, entity id 0 and role type `ezy_users`. It is not organization CRUD and not arbitrary entity ACL management.
15. **Membership is not automatic authorization.** `WebAccountMemberPermissionControllerService` is an SPI evaluator with no internal ezyaccount controller use. Adding a member does not protect resources unless custom code invokes the evaluator.
16. **Member deletion creates hidden orphaned audit retention.** Deleting a binding returned 204 and removed binding/role rows, but the activity row remained in SQL and disappeared from the API. There is no FK cascade or retention cleanup.
17. **Activity audit is opt-in and database-sensitive.** No internal plugin writes activity rows in 0.2.4. If integrators call the helper, full request parameters are serialized plaintext into `mediumtext`; the API omits parameters but the database retains them.
18. **ezycrm turns ordinary profile updates into CRM writes/history.** Runtime proves a self-service profile update creates/updates an ezycrm customer row and customer-history rows. Because CRM history snapshots copy password-hash/activation-key-shaped user credential fields as documented in the ezycrm deep dive, ezyaccount expands creation of those sensitive snapshots.
19. **The ezyaccount↔ezycrm birthdate contract is misaligned.** Ezyaccount emits `dateOfBirth`; ezycrm expects `dateOfBirthValue`. Runtime CRM `date_of_birth` stayed null after a valid profile update.
20. **CRM precedence can hide sparse erasure.** After sparse user-meta erasure, the API still displayed the older active-HTML description from ezycrm because customer-details data takes precedence over meta. This is cross-store divergence, not a cache.
21. **Conditional arbitrary self-meta read is runtime-confirmed.** Once an ezycrm customer row existed, `metadataKeys`/`metadataTextKeys` were forwarded verbatim and returned arbitrary self meta. A benign `forgotPasswordToken=CANARY_RESET_TOKEN` fixture was returned exactly. This is not cross-user exposure, but it lets a bearer-token holder/XSS payload retrieve internal security meta such as a reset token if one currently exists.
22. **Phone verification is not proof and not an API control.** The artifact flow is self-asserted cookie comparison with no OTP/signature/server proof, no Secure/SameSite attributes in the cookie constructor, and it belongs to the dormant HTML controller. Runtime proves `requirePhoneNumberToViewProfile=true` does not block or redact the live JSON account API.
23. **Two-factor UI is orphaned but wired to real ezylogin endpoints.** `two-factor.html` calls `/ezylogin/api/v1/users/me/2fa` endpoints that exist in ezylogin 0.4.9, but no stock template/reference or page-fragment registration includes it.
24. **Bundled libraries are broader than bytecode use.** ZXing/jcommander/imageio jars ship in both lanes, but direct class-byte scans find no references to ZXing, javax.mail, jcommander, ecommerce, ezycrm or ezylogin. `dependencies.xml` is stale compile metadata, not runtime truth.

## Corrected corpus claims

- Corrected: ezyaccount is not “7 API routes” and is not just a small organization-account layer. It activates 34 authenticated web API routes through subclassing plus one admin settings API.
- Corrected: `/api/v1/account/*`, media, letter and notification endpoints are not merely unrelated core lanes in this deployment; ezyaccount explicitly activates them through controller subclasses.
- Corrected: ezyaccount does **not** depend on ecommerce in module metadata. Both modules declare `ezyarticle`; ecommerce/ezycrm integration is optional event wiring.
- Corrected: there is no working stock account-area HTML shell. Meeting/ecommerce/login pages under `/account/*` may exist through their own controllers/themes, but ezyaccount's own pages are not mounted.
- Corrected: the polymorphic schema does not imply working organization membership or ACL enforcement. The stock API uses only user-account/blank-entity bindings and no controller consumes the permission SPI.
- Corrected: member roles are not database-defined. They are free-form in-memory registrations; stock runtime has none.
- Corrected: activity history is not automatic HTTP auditing. Writes require explicit service/SPI use, but those writes can retain raw request parameters.
- Corrected: active HTML in description is not stock rendered XSS because stock profile escapes it. The accurate risk is stored active content propagated to CRM/consumers plus latent raw rendering in inbox/templates.
- Corrected: `requirePhoneNumberToViewProfile` is not meaningful phone verification or API authorization.

## Endpoint inventory

### Ezyaccount-owned `/ezyaccount/api/v1` — 6 authenticated routes

`GET /account` · `PUT /account/update` · `GET /account/members` · `POST /account/members/add` · `DELETE /account/members/{id}` · `GET /account/member-activity-histories`

### Unprefixed `/api/v1` activated by ezyaccount subclasses — 28 routes

- account: `PUT /account/update-avatar`, `PUT /account/update-cover-image`, `PUT /account/update-password`, `PUT /account/update`
- media: 14 inherited media detail/mutation/list routes plus ezyaccount-added `GET /media/settings`
- letters: count/list/single-read/bulk-read/delete — 5
- notifications: count/list/single-read/read-all — 4

The exact expansion is enumerated in [the artifact report](ezyaccount-parent-artifact-crosscheck-2026-12-11.md#route-inventory--activation-by-subclassing-not-just-six-plugin-routes).

### Admin API — 1 route

`PUT /ezyaccount/api/v1/settings` under feature `setting_management`. Admin HTML settings view exists separately; there is no machine-readable admin settings GET.

## Entity model and migration boundary

Exactly three tables:

1. `ezyaccount_account_member_entities` — six-column polymorphic unique binding `(account_type, account_id, member_type, member_id, entity_type, entity_id)`.
2. `ezyaccount_account_member_entity_roles` — role assignment per binding, unique `(account_member_entity_id, role_type, role_id)`.
3. `ezyaccount_account_member_entity_activity_histories` — denormalized entity plus feature/method/URI/uri-type and plaintext `parameters mediumtext`.

Schema was introduced in 0.2.1 and is byte-identical through 0.2.4. No ALTER/down migration exists because there was no later schema change. No foreign keys exist. Deleting a binding removes role rows but not histories. Backup must include these tables plus user meta, CRM customer/history rows, core media/letter/notification tables and relevant settings; ezyaccount cannot be understood by backing up only `ezyaccount_*`.

## Integration boundaries

- **core identity/session:** all APIs depend on authenticated user identity and inherit ezylogin/core token weaknesses. Password update invalidates the current token correctly.
- **core media:** ezyaccount exposes self-service media management; owner checks are positive in tested controls, but upload validation is environment-untested.
- **core letters/notifications:** ezyaccount activates self-service inbox/notification APIs. Stock HTML rendering is dormant; any custom rendering must treat letter content/deep links as active content.
- **ecommerce geography:** optional event-driven country/province/district/ward and full-address composition. Without handlers, address falls back to the address-number string.
- **ezycrm:** the highest-impact integration. It supplies customer details and consumes update events, creating CRM rows/history and exposing arbitrary requested user-meta keys for the caller.
- **ezylogin:** two-factor template targets real ezylogin endpoints but is orphaned. If ezylogin has stored plaintext forgot-password meta, it becomes reachable through this conditional arbitrary-meta read.
- **custom integrators:** must explicitly register member roles, write activity rows and enforce permission checks. Until then, membership is storage-only/nonfunctional.

## Deployment guidance

1. Do not enable `allowAddingAccountMembers` until the exact integrator role-registration, grant and revocation path is rehearsed. Stock cannot use it safely or usefully.
2. Treat profile update as a cross-plugin CRM write, not a harmless meta update. Back up/restore user meta and CRM customer/history together.
3. Never sparse-PUT either admin settings or profile update. Always send full intended objects and verify database rows afterward.
4. Do not expose arbitrary `metadataKeys` to untrusted client code in production. Treat them as internal-sensitive self-meta reads; upstream should allowlist keys.
5. If forgot-password tokens may exist, assume an access-token holder can retrieve them through this integration chain. Prefer upstream token hashing/expiry plus metadata allowlisting.
6. Render letter content, notification deep links, entity URLs and customer descriptions defensively. Stock profile escaping is not a universal active-content guarantee.
7. Treat phone verification as cosmetic. Require real OTP/proof-of-possession before using phone state for authorization or sensitive display gates.
8. Define retention for member activity and CRM history. Deleted member bindings leave hidden history rows; CRM history can replicate credential material.
9. If activating the dormant controller/templates in a custom plugin, rehearse template paths, inbox `th:utext`, phone-cookie attributes and notification/entity URL schemes before exposing the UI.

## Residual open questions

Registered in [../open-questions.md](../open-questions.md): upstream intent/remediation for the dormant account UI, member-role registration ownership, metadata allowlist/reset-token contract, CRM key alignment, activity retention/redaction, dormant-template browser active-content execution, and multipart media validation in an upload-enabled instance.

## Cleanup verification

Fixture users 17/18 and all dependent tokens/meta/roles/sessions, member rows/activity, CRM rows/history, media, letters/notifications, ezyaccount settings and copied template files were removed. Post-cleanup fixture-owned counts were zero. The sandbox file-upload setting and pre-existing data were not modified beyond the documented fixture lifecycle.
