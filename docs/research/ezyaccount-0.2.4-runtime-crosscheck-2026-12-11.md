# Ezyaccount 0.2.4 runtime cross-check — 2026-12-11

Status: **DONE_WITH_CONCERNS**. Evidence comes from exact artifact-hash-matched sandbox runtime probes with temporary fixture users/data. **No independent lane evidence exists** because quota blocked independent sessions. Nothing here is a production attack test; fixtures were local, benign and cleaned.

Matrix: [ezyaccount-0.2.4-runtime-matrix-2026-12-11.json](ezyaccount-0.2.4-runtime-matrix-2026-12-11.json)

## Runtime identity and fixture boundary

- Deployed sandbox web/admin/SDK jar hashes exactly match marketplace 0.2.4 artifact hashes documented in the artifact report.
- Runtime table census before fixture mutation: exactly `ezyaccount_account_member_entities`, `ezyaccount_account_member_entity_roles`, `ezyaccount_account_member_entity_activity_histories`.
- Fixture users `acctfixa`/`acctfixb` were created solely for probes and removed afterward. No real PII, secret, external service or destructive production action was used.
- File upload was disabled in the sandbox (`fileUpload: disabled`), so multipart media upload/replace validation is explicitly untested.

## Positive controls that passed

1. **Authentication is consistently required.** Direct `/ezyaccount/api/v1` routes and inherited `/api/v1` account/letter/notification/media routes returned JSON 401 without a user token. Incorrect multipart upload probes returned JSON 415 before auth-specific processing, which confirms route registration but not upload validation.
2. **Core account-update controls work.** Required email/displayName validation fired, duplicate phone was rejected, and `javascript:` in core website URL was rejected.
3. **Password lifecycle is directionally correct.** Wrong old password was rejected while the existing access token remained valid; correct password change invalidated the existing access token.
4. **Avatar/cover ownership checks are real.** Other-user, admin-owned and nonexistent media ids were rejected as not found when used as avatar/cover. Valid owned media was accepted.
5. **Media ownership is owner-scoped in tested controls.** Media list/details/delete/public mutation controls did not expose or mutate another user's media. The upload/replace path itself was environment-blocked by disabled file upload.
6. **Letter/notification recipient boundaries mostly hold.** Cross-user single-item read returned 404. Bulk cross-user ids silently no-oped while owned ids in the same bulk operation still processed. That is safe for confidentiality but weak for client-visible correctness because callers receive success despite partial/no-op input.
7. **Member list/activity reads are owner-scoped when rows exist.** A second fixture user did not see the first user's binding/activity rows.
8. **Member deletion is owner-constrained.** Foreign/nonexistent deletion did not delete another user's row; exact artifact behavior is silent no-op rather than an error.
9. **Settings feature gate works.** With `allowAddingAccountMembers=false`, add-member returned 403 `{accountMember:notAllowed}` before role/member processing.

## Runtime-confirmed defects and integration hazards

### A. Stock account HTML shell is absent

`/account`, `/account/edit`, `/account/inbox`, `/account/members` and `/account/inbox/{id}` returned the generic not-found page. Copying shipped templates into the controller-requested `templates/account/` path did not activate them, confirming the primary artifact cause: `AccountController` lacks `@Controller`. The template-path mismatch remains a second activation barrier if the controller is later activated.

Operational consequence: the often-described account-area UI is not actually available in stock 0.2.4. The JSON APIs are live independently.

### B. Admin settings PUT is sparse-destructive and under-validated

A sparse `{}` `PUT /ezyaccount/api/v1/settings` returned 204 but wrote explicit false boolean rows plus empty arrays. This clears implicit defaults: displayed fields no longer fall back to date-of-birth/website/joined-at and shirt sizes no longer fall back to the built-in list. Bogus field names in additional/required arrays were accepted without vocabulary validation.

Operational consequence: never sparse-PUT this endpoint. Always send the full intended object and validate arrays externally.

### C. Sparse profile update destroys part of the profile while returning success

A sparse `{}` profile update returned success but wrote zero-valued `dateOfBird` and address numeric meta rows because primitive numeric defaults are non-null, and wrote an empty description text row because description is converted with `emptyIfNull`. Nullable string fields were omitted by core meta saving. This is silent data loss/reset semantics, not a merge-only patch.

The CRM integration can mask the loss: after user meta was blanked, `GET /ezyaccount/api/v1/account` still returned the older active-HTML description because ezycrm's customer-details result takes precedence. This is a data-divergence bug, not proof that erasure failed everywhere.

### D. Profile validation accepts malformed business contact data and active HTML

Runtime accepted `companyEmail=not-an-email`, `invoiceRecipientEmail=also-not-email` and `companyPhoneNumber=notaphone`. It also accepted description HTML containing an `onclick` attribute. Artifact confirms validation checks script tags/HTML parse shape and lengths, not business email/phone formats or event attributes.

Correction to avoid overclaiming: stock `profile.html` renders description using escaping (`th:text`). The active HTML is stored raw and can affect consumers/admin/CRM rendering, but it is **not** a stock profile-page XSS sink in 0.2.4.

### E. Type confusion produces a server 500

A nonboolean `updateUser` value caused HTTP 500 from Java `ClassCastException`. The endpoint uses unchecked casts on `updateUser`/`updateCustomer` rather than type validation.

### F. The misspelled `dateOfBird` key is real runtime storage

A valid update wrote the public `dateOfBirth` value into user meta key `dateOfBird`; the response reads the same typo key as a fallback. Any integration expecting `dateOfBirth` in user meta will miss the data.

### G. Stock member addition is nonfunctional without integrator registration

Even with `allowAddingAccountMembers=true` and a real core role name, add-member returned role validation failure because the runtime in-memory member-role registry is empty. This confirms the artifact inference that no installed free plugin populates the registry.

Do not overstate this as “membership is impossible.” It is stock-nonfunctional but integrator-activatable. If activated by custom code, the artifact-confirmed global-role grant/no-revocation traps become relevant and must be rehearsed.

### H. Member deletion leaves hidden orphan audit rows

A fixture activity row existed under a member binding. Deleting the binding returned 204 and removed the binding/role rows, but the activity-history row remained in SQL. The activity API then returned no rows because its query path depends on the now-deleted binding. This is hidden retention/orphaned audit data: invisible through the API but still present in backups/database access.

### I. Activity parameters are API-redacted but database-plaintext

The activity response exposes method/URI/member/entity/time but not `parameters`. The database row contains serialized plaintext parameters. No retention/redaction worker exists. Since writing activity rows is integrator-invoked rather than automatic, the exact privacy impact depends on what integrators log; the helper itself provides no protection.

### J. ezycrm turns profile update into CRM customer/history creation

With ezycrm installed, an ordinary self-service profile update emitted `ezyaccount_update_user`; ezycrm consumed it and created/updated a customer row plus customer-history rows. This is a new runtime-confirmed population path beyond the quick-checkout/ecommerce paths already documented in the ezycrm deep dive.

The CRM history table shape includes copied user credential material (`password` hash and activation-key columns) as previously documented for ezycrm. Therefore ezyaccount self-service profile editing expands how often credential-bearing CRM history snapshots are created. The profile API itself did not expose those fields.

### K. Birthdate contract mismatch leaves CRM birthdate null

The same profile update wrote user meta `dateOfBird`, but CRM `date_of_birth` remained null. Artifact explains exactly: ezyaccount emits `dateOfBirth`; ezycrm expects `dateOfBirthValue`. This is a concrete cross-plugin contract mismatch affecting downstream CRM/ERP-style customer data.

### L. Conditional arbitrary self-metadata read, including reset-token canary

Before ezycrm had a customer row, arbitrary metadata keys returned empty maps. After the profile update created the CRM customer row, these probes succeeded:

- `metadataKeys=acctSecretFixture,login_failures` returned exact canary/meta values;
- `metadataTextKeys=acctTextFixture` returned the exact text canary;
- `metadataKeys=forgotPasswordToken` returned `CANARY_RESET_TOKEN` seeded as a benign fixture.

This is self-scoped, not cross-user read. It still matters because a bearer-token holder/XSS payload can convert ordinary account access into access to internal meta such as a plaintext forgot-password-token value when one currently exists, potentially enabling password reset without knowing the old password. The probe used a seeded benign canary, not a token generated by a real reset flow; exact production impact depends on which meta keys exist at that moment.

### M. Phone-number verification gate is ineffective as an API control

With `requirePhoneNumberToViewProfile=true`, authenticated `GET /ezyaccount/api/v1/account` still returned phone/company/description/tax fields. The cookie-based check is part of the dormant HTML controller and is self-asserted even there. It must not be treated as proof-of-phone or an authorization control.

## Artifact-decisive but not runtime-reproduced

These were intentionally not converted into runtime claims:

- integrator-registered member roles causing all registry roles to be granted globally and not revoked on removal;
- custom/integrator activity writers logging sensitive request parameters;
- entity fetcher-supplied dangerous URL schemes in member activity rendering;
- notification deepLink `javascript:` execution in a browser, because the stock account/notification UI is dormant;
- raw letter HTML execution through `th:utext`, because the stock inbox-letter controller is dormant;
- multipart media validation, because sandbox file upload is disabled;
- transaction/partial-write behavior for every downstream event failure mode.

## Cleanup verification

Post-probe cleanup removed:

- fixture users 17/18 and dependent access tokens, sessions, meta and user-role rows;
- fixture member entities, member roles and activity histories;
- fixture media rows and avatar references;
- fixture letters/notifications and receiver rows;
- fixture ezycrm customer rows and customer-history rows;
- all `ezyaccount_%` settings rows written during probes;
- copied `templates/account/*` resources inside the disposable container.

Post-cleanup counts for fixture-owned rows/settings were zero. Pre-existing sandbox users/data were not deleted.
