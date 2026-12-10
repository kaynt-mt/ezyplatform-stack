# ezymail 0.3.4 runtime/security cross-check — 2026-12-10

**Status:** `DONE_WITH_CONCERNS`  
**Scope:** Lane C isolated runtime cross-check of free plugin `ezymail` **0.3.4** on EzyPlatform core **1.6.3**, disposable Docker sandbox only.  
**Machine-readable matrix:** `ezymail-0.3.4-runtime-matrix-2026-12-10.json` in the evidence bundle.

## Constraints and method

- Marketplace artifact size **1,968,330** and sha256 **`af8ddaa038da9bafce8941f8bf4f1f5fc1c4727c27b1ea35af3520a86f290e8d`** matched exactly.
- No production system, real provider, real secret, or external email was used. Successful delivery-path controls used the plugin's sandbox/blackhole provider.
- HTTP results below mean exact sandbox HTTP status/body unless stated otherwise. SQL statements are point-in-time sandbox evidence.
- Matrix counts: **43 runtime-confirmed positive controls, 27 runtime-confirmed defects, 7 inconclusive, 8 not-tested** across 85 entries. Entries overlap by design; counts are probe classifications, not unique vulnerability counts.

## Executive verdict

ezymail 0.3.4 is installable and its direct/template happy paths work once the correct keys and uppercase provider code are used, but the runtime cross-check confirmed several important defects:

1. Omitted `attachmentMediaIds` causes direct `/send` and `/save` 500 NPEs; explicit null does so on `/send`; explicit `attachmentMediaIds:[]` is required.
2. Unconfigured-provider sends are accepted with 204 and later become `SEND_ERROR`; they do **not** fail fast.
3. Correctly wrapped THYMELEAF OGNL static calls execute server-side: benign `OS.currentType()` rendered `LINUX` and `JavascriptExecutors.execute('1+1',#{})` rendered `2`.
4. Direct-compose template rendering exposes the first recipient `user` object deeply enough to evaluate nonempty `user.password` and `user.activationKey` canaries; actual values were not rendered or copied.
5. Raw system-event type errors return 204 but fail asynchronously with zero rows; no-recipient events can become `SENT`.
6. Non-vocabulary template statuses (`INACTIVATED`, `BOGUS_STATUS`) still send and can be persisted; valid `DRAFT` lifecycle behavior remains untested.
7. `DELETE /templates/delete-by-name` is a silent 204 no-op; `DELETE /mails/{id}` returned 500 NPE because primitive `adminId` lacks `@AdminId` in the generated handler.
8. Resend mutates `created_at`/`updated_at` and can create phantom empty CC/BCC participants from empty strings.
9. Click tracking is an open-redirect-style endpoint for valid URLs independent of contentId validity or whether the URL appeared in the mail; real contentIds still write click rows.
10. Grouped templated sends bypass per-recipient unsubscribe suppression.
11. Viewing admin mail details in a browser can trigger the recipient open pixel and mark the mail read.
12. `sendToAllUsers` included users in ACTIVATED, INACTIVATED, ARCHIVED, BLOCKED, and DELETED fixture states.
13. Provider secrets are PASSWORD-typed, encrypted-at-rest, and masked in correct uppercase UI pages, but encryption is reversible and this sandbox used the platform default key because no override key file existed.
14. Fresh-install migration converges, but only after 25 tolerated duplicate/missing-drop SQL errors; older-schema upgrade success is unverified.

## 1. Schema and migrations

**Runtime-confirmed positive controls**

- Fresh install created exactly six ezymail-owned tables:
  - `ezymail_mails`
  - `ezymail_mail_participants`
  - `ezymail_mail_histories`
  - `ezymail_mail_click_tracks`
  - `ezymail_unsubscribed_emails`
  - `ezymail_mail_actions`
- No structural change to preexisting tables/indexes was observed.
- Cross-plugin writes were data seeding only: ezyarticle skill-library posts “Compose Email” and “Create Mail Template”, term `Email`, plus ezymail settings rows.
- All curated final columns/indexes required by the base scripts exist in the final schema.

**Runtime-confirmed defect / caveat**

`ezy_run_script_histories` has no success column. It records 13 ezymail scripts in id order:

1. `mail_history.sql`
2. `mail_action.sql`
3. `scripts.sql`
4. `ezymail_mail_participants.sql`
5. nine alter scripts

All ran in the same second. Runtime logs captured **25 SQL errors**, concentrated in alter scripts:

| script | error lines |
|---|---:|
| `alter_mail_add_content_id_index.sql` | 1 |
| `alter_mail_add_template_index.sql` | 4 |
| `alter_mail_and_participant.sql` | 14 |
| `alter_mail_participant_add_email_index.sql` | 1 |
| `alter_tables_1.sql` | 2 |
| `alter_tables_2.sql` | 2 |
| `alter_tables_3.sql` | 1 |

The errors are duplicate columns/indexes or attempts to drop indexes absent on a fresh install. They occurred because base `CREATE TABLE` scripts already contain several final columns/indexes that alter scripts then try to add or reshape. Fresh-install convergence is runtime-confirmed, but **upgrade convergence from an older schema is not-tested**.

Evidence: `sql/ezymail-migration-convergence.json`, `logs/ezymail-migration-log-extract.txt`.

## 2. Auth boundaries

**Runtime-confirmed positive controls**

- Admin API routes reject missing/bogus bearer tokens with **401** body length 19.
- Valid admin bearer tokens reach the routes; empty write bodies mostly fail validation as 400.
- Admin UI routes redirect missing/bogus credentials to `/login` with 302 and return 200 when authenticated.
- Public web endpoints are intentionally unauthenticated: open-pixel/read returns 200, click/unsubscribe/resubscribe are parameter-dependent.

**Caveat**

`GET /ezymail/api/v1/settings/mail-delivery-services/{code}` is not a JSON provider-settings API in this runtime. It returns a large `text/html` catch-all/admin page with status 200. It did not echo dummy secrets, but this is not evidence of a real GET API.

Evidence: `http/auth-probe-summary.txt`, `http/secret-custody-matrix.json`.

## 3. Direct compose `/send` and `/save`

Exact attachment-key matrix:

| probe | `/send` result | `/save` result | classification |
|---|---|---|---|
| `attachmentMediaIds` omitted | 500 `{"error":"java.lang.NullPointerException"}` | 500 same | runtime-confirmed defect |
| wrong legacy key `attachments:[]` | 500 same | not semantically relevant | wrong-key control |
| `attachmentMediaIds:null` | 500 same | not-tested | runtime-confirmed defect for `/send` |
| `attachmentMediaIds:[]` | 204; later `SENT` with sandbox provider | 200 `{"mailId":N}`; `DRAFT` | runtime-confirmed positive control |

Invalid attachment IDs `[999999]`, `[-1]`, and `["999999"]` were accepted with 204/SENT, while `attachment_files` remained empty. No validation error or warning was observed: **runtime-confirmed defect**.

**Corpus correction:** wrong-key `attachments:[]` must not be cited as proof that empty attachment lists fail. The correct empty key works.

Evidence: `http/direct-compose-summary.json`, `http/direct-success-summary.json`, `sql/success-after.json`.

## 4. Provider configuration and send failure semantics

Before configuring a provider, direct `/send` returned **204 empty**. The row then appeared asynchronously as `SEND_ERROR` with `InvalidSmtpSettingsException` in logs. This contradicts the older corpus expectation of immediate 400/no row.

After exact valid configuration:

- `PUT /settings` → 204
- `PUT /settings/mail-delivery-services/sandbox` → 204
- `PUT /settings/mail-delivery-services/SANDBOX/set-as-default` → 204
- uppercase `SANDBOX` test-mail endpoint → 204, no external delivery

Provider codes are case-sensitive:

- lowercase `sandbox` test-mail endpoint → 404 `{"mailDeliveryService":"notFound"}`
- lowercase provider UI renders only generic ezymail navigation
- uppercase provider UI renders the actual form

Evidence: `http/configure-sandbox.json`, `http/provider-send-test-matrix.json`, `sql/direct-settled-1s.json`.

## 5. contentType and `${contentId}` behavior

### JAVASCRIPT boundary

Benign arithmetic/string JavaScript was executed server-side for `contentType:JAVASCRIPT`:

- `/save` → 200; persisted rendered title/content contained arithmetic result `42`.
- `/send` → 204; row became `SENT` with arithmetic result and actual contentId substituted.
- Invalid JS (`var = ;`) was accepted and persisted raw.
- `MOZILLA_RHINO_JAVASCRIPT`, bogus contentType, and omitted contentType did not execute arithmetic in this probe; they fell back to ordinary/raw substitution.

Host access, file/network/process access, and sandbox escape were **not-tested**.

### THYMELEAF OGNL static-call boundary

Baseline controls prove the THYMELEAF content renderer was active:

- `<p>normal=[[${name}]]</p>` → `<p>normal=ThymeParam</p>`
- `<p th:text="${name}">fallback</p>` → `<p>ThymeParam</p>`
- `mailTitle` was not THYMELEAF-rendered in these probes; `${name}` remained raw there.

Malformed/bare static-source controls did **not** execute and were persisted raw:

- `<p th:text="@org.youngmonkeys.ezyplatform.util.OS@currentType()">fallback</p>` → unchanged
- `<p>os=[[@org.youngmonkeys.ezyplatform.util.OS@currentType()]]</p>` → unchanged

Correctly wrapped OGNL static calls executed server-side:

| exact payload shape | rendered output |
|---|---|
| `<p th:text="${@org.youngmonkeys.ezyplatform.util.OS@currentType()}">fallback</p>` | `<p>LINUX</p>` |
| `<p>os=[[${@org.youngmonkeys.ezyplatform.util.OS@currentType()}]]</p>` | `<p>os=LINUX</p>` |
| `<p th:text="${@org.youngmonkeys.ezyplatform.util.JavascriptExecutors@execute('1+1',#{})}">fallback</p>` | `<p>2</p>` |
| `<p>js=[[${@org.youngmonkeys.ezyplatform.util.JavascriptExecutors@execute('1+1',#{})}]]</p>` | `<p>js=2</p>` |

A direct `/send` mixed probe returned 204 then `SENT`; stored content was:

`<p>normal=ThymeParam</p><p>os=LINUX</p><p>js=2</p><p>cid=<actual-contentId></p>`

This is a **runtime-confirmed template-code-execution surface**. Only benign no-arg/arithmetic org.youngmonkeys static methods were tested. No host objects, file/system APIs, beans, providers, arbitrary classes beyond the two named utility calls, or data exfiltration were attempted.

### Sensitive first-recipient user-object canary

Direct-compose conversion automatically injects `parameters.user` for the first recipient when `user` is absent. A controlled fixture user with nonempty dummy password/activation-key values was used. The template expressions were designed to emit only booleans and length classes, never the values.

Fixture-user exact rendered canary content:

`<p>userPresent=true</p><p>usernamePresent=true</p><p>passwordPresence=NONEMPTY</p><p>passwordLengthClass=GTE20</p><p>activationPresence=NONEMPTY</p><p>activationLengthClass=GTE10</p><p>safeCanary=ok</p>`

The send-path confirmation returned 204 then row 166 `SENT` through the sandbox provider with the same canary-only content.

Nonexistent-user control exact rendered content:

`<p>userPresent=true</p><p>usernamePresent=true</p><p>passwordPresence=NULL</p><p>passwordLengthClass=NULL</p><p>activationPresence=NULL</p><p>activationLengthClass=NULL</p><p>safeCanary=ok</p>`

Exact dummy password/activation-key occurrence counts were zero in rendered content and captured logs. This proves `user.password` and `user.activationKey` properties are accessible/nonempty to template rendering for a real matching first recipient; it does not expose or prove the literal values in this report.

Evidence: `http/thymeleaf-ognl-matrix.json`, `http/thymeleaf-ognl-wrapped-matrix.json`, `http/thymeleaf-ognl-send.json`, `http/sensitive-user-canary-matrix.json`.

### Direct-compose `${contentId}`

Runtime contradicts the embedded compose-skill claim that `${contentId}` is unavailable for direct compose API delivery:

- direct `/send` with `${contentId}`, a literal sentinel, a benign local read-pixel URL, and an unsubscribe URL → 204 and `SENT`
- stored content contained the actual contentId **4 times**
- raw `${contentId}` occurrences after send: **0**
- sentinel occurrences after send: **0**
- read-pixel and unsubscribe href contained the actual contentId
- `List-Unsubscribe` header contained the actual contentId
- `/save` draft initially had `content_id=null` and raw `${contentId}` occurrences; after a fixture-assisted resend it became `SENT` with the same substitution behavior
- per-person multi-recipient rows 4/5 had distinct contentIds; grouped row 6 shared one contentId

Nuance: the literal sentinel in input normalized to `${contentId}` in the draft. DRAFT rows are normally excluded from resend; the resend portion used a controlled fixture status change and is labeled fixture-assisted.

**Correction:** the embedded skill is wrong for direct compose API delivery. Whether the compose UI exposes helper links prominently is a separate UI question; runtime does not strip `${contentId}`.

Evidence: `http/contenttype-summary.json`, `http/compose-contentid-matrix.json`.

## 6. Template lifecycle and route binding

- Duplicate templateName create → **400** `{"templateName":"duplicated"}`.
- Updating a template to `BOGUS_STATUS` → **204**, and the bogus value persisted.
- Templated events using non-vocabulary `INACTIVATED` or `BOGUS_STATUS` templates still produced `SENT` rows. Core enum vocabulary contains only `DRAFT` and `COMPLETED`; valid `DRAFT` behavior was not tested.

### Corrected route-binding interpretation

Current upstream ezyhttp resolves valueless `@PathVariable` positionally. Therefore Java parameter-name mismatch is **not** the defect.

Meaningful runtime results:

| probe | exact result | row effect | verdict |
|---|---|---|---|
| `DELETE /templates/delete-by-name` | 204 empty | sacrificial template id 39 remained | runtime-confirmed defect: no URI variable exists to bind |
| same plus query controls | 204 empty | still remained | query does not bind PathVariable |
| `DELETE /templates/39` positive control | 204 empty | row deleted | runtime-confirmed positive control |
| `DELETE /mails/147` | 500 `{"error":"java.lang.NullPointerException"}` | draft unchanged | runtime-confirmed defect |
| `DELETE /mails/999999` | 500 same | n/a | same generated-handler failure |

Artifact bytecode shows `mailsIdDelete(long adminId,long mailId)` has no `@AdminId` on parameter 0, unlike mark-as-spam methods. The NPE occurs in the generated handler before the controller body. This is not a path-variable-binding defect.

Evidence: `http/template-delete-corrected-matrix.json`, `http/mail-delete-corrected-matrix.json`.

## 7. Templated-mail/system-event behavior

Graphql bridge controls:

- anonymous/bogus token → 401
- non-whitelisted event → 403
- after whitelisting `ezymail_send_templated_mail`, probes reached the handler

Runtime outcomes:

| input shape | HTTP | DB result | classification |
|---|---:|---|---|
| active template + `toEmails:["<email>"]` | 204 | row 19 `SENT`, one TO participant, contentId `7a16a94d-d407-411a-b55b-5fae221198ea` | positive control |
| two `toEmails` strings | 204 | row 20 `SENT`, comma-joined `mail_to`, two TO participants, shared contentId `50868c5f-cff3-4654-9de3-faf7db3d45da` | positive control with downstream unsubscribe risk |
| no recipient fields | 204 | `SENT` row with empty `mail_to`, only FROM participant | defect |
| `toEmails` plain string | 204 | zero rows; `String cannot be cast to List` | defect |
| object inside `toEmails` | 204 | zero rows; LinkedHashMap/String cast failure | defect |
| numeric JSON templateId | 204 | zero rows; Integer/Long cast failure | defect |
| string templateId | 204 | zero rows | defect |
| unknown templateName | 204 | zero rows; `MailTemplateNotFound` | defect |
| string locale | 204 | zero rows; String/Locale cast failure | defect |
| string parameters | 204 | zero rows; String/Map cast failure | defect |
| plain-string/object `from` wrong shapes | 204 | zero rows | defect |
| cc/bcc string lists | 204 | `SENT`, TO/CC/BCC participants | positive control |
| entity ids/types only | 204 | `SENT` with empty `mail_to`, no recipient participants | defect |
| attachmentFiles strings | 204 | `SENT`; arbitrary dummy string persisted in `attachment_files` | defect |

Dedicated integration verification:

- The event schema has no `sendToEachPerson` field. Two correct `toEmails` strings still produced exactly one grouped row, not per-person rows: comma-joined `mail_to`, two TO participants, shared contentId, `send_to_each_person=0`. Sandbox `SENT` proves only the sandbox/blackhole provider path; it does not prove real SMTP acceptance of the comma-joined recipient string.
- Correct list-of-string `toEmails` works for one and two recipients. Older bare/scalar/wrong-key failures must not be overclaimed as list-of-string failure.
- Entity ids/types are metadata only in this path. The original string-id probe row 24 had contentId `d5ab7c4e-d04c-4036-9f59-f1139bf7661f`, empty `mail_to`, and no recipient participants. A corrected probe using valid fixture user id 900002 as a numeric list element produced row 165 `SENT`, contentId `15e9e65f-5ec6-45a5-9b29-67cac0ab35d0`, empty `mail_to`, and only a FROM participant. No resolver converted entity ids to recipient emails.

The central defect is acknowledgement-before-type-safe-processing: endpoint callers receive 204 even when the handler later fails and creates no row.

Evidence: `http/system-event-matrix.json`, `http/templated-integration-matrix.json`, `logs/system-event-errors-extract.txt`.

## 8. Queue, resend, and restart behavior

**Positive controls**

- Correct `POST /mails/resend?ids=<id>` resent eligible rows with 204.
- A controlled `SEND_ERROR` row and controlled `QUEUE_FULL` row became `SENT` after resend.
- Already-`SENT` rows can be resent.
- DRAFT and controlled `SENDING` rows were unchanged.
- Wrong body shape/wrong query key were 204 no-ops; `ids=abc` was 400 invalid.

**Defects/caveats**

- Resend intentionally reuses the same mail id/contentId, but it also rewrites `created_at` and `updated_at`; original creation time is lost.
- Resending a row whose persisted cc/bcc values are empty strings created singleton empty CC/BCC participant rows and changed counts from 0/0 to 1/1. A nonempty cc/bcc control did not duplicate. This is metadata/count pollution only: the singleton empty strings still join to empty recipient strings, the row became `SENT` again in the sandbox, and no provider failure was directly observed. Comma-group/unsubscribe nonrecovery is assessed separately in §9.
- Controlled `SENDING` fixture remained `SENDING` across `docker compose restart`, with no new history and `send_at=null`. This proves no automatic recovery for the fixture state, but it is not organic crash/queue-loss proof.
- Organic queue-capacity-3000/`QUEUE_FULL` saturation and organic restart loss of in-memory queued mails remain **not-tested**.

Evidence: `http/resend-matrix.json`, `http/resend-ccbcc-integrity.json`, `sql/restart-durability.json`.

## 9. Open pixel, click redirect, unsubscribe

### Open pixel

- Valid contentId → 200 `image/png`, 68-byte body; row transitions `SENT`/`READ` and `read_at` updates.
- Repeat opens overwrite `read_at` again.
- Unknown/missing/blank contentId → same 200 pixel, no row mutation.

**Admin-view defect:** a plain authenticated HTML fetch did not mutate the row, but rendering admin mail details in a browser loaded the benign local pixel inside the mail iframe/srcdoc. `read_at` changed and READ history appeared. Thus an admin viewing details can become the opener recorded by tracking.

### Click redirect

Corrected decisive matrix:

| case | result | click row |
|---|---|---|
| real contentId + external HTTPS URL **not present in the mail** | 302 exact external URL | created |
| blank contentId + external HTTPS | 302 exact external URL | not created |
| unknown contentId + external HTTPS | 302 exact external URL | not created |
| missing contentId + external HTTPS | 302 exact external URL | not created |
| `javascript:alert(1)` string, not executed | 302 web root | not created |
| `data:` string, not executed | 302 web root | not created |
| malformed/file/protocol-relative strings | 302 web root | not created |
| relative path | 302 absolute local web URL | created with valid contentId |
| localhost/loopback HTTP | accepted exact URL | created with valid contentId |

This distinguishes design from scheme validation: the validator blocks several unsafe schemes, but contentId validity and mail-content membership are not enforced. It is still an open-redirect-style endpoint for any valid absolute/relative HTTP(S) URL. The upstream `DefaultValidator` source-version match was not commit-verified against deployed core 1.6.3; the runtime outcomes above are exact for this sandbox.

### Unsubscribe/resubscribe

Positive controls:

- GET unsubscribe valid contentId → 302 confirmation page, no mutation.
- POST valid single templated row → 204; creates `(email, for_template_id=real id, from_mail_id)`.
- Repeat POST updates the same row; no duplicate.
- Later send using the same active template to that recipient returns 204 but creates zero rows: suppression works.
- A different template row whose persisted status was non-vocabulary `INACTIVATED` still sends to the same recipient because suppression is per-template-id; this is not evidence about valid `DRAFT` lifecycle enforcement.
- Resubscribe deletes the row and writes a `RESUBSCRIBE`/`ACTIVATED` action; later delivery resumes.
- templateId-0 unsubscribe rows do not suppress corrected direct sends, and template-specific unsubscribe does not suppress direct templateId-0 sends.

Defects/caveats:

- Grouped comma-joined mails are not unsubscribable because the combined `mail_to` string is not a single email.
- After seeding an individual unsubscribe for one member, a grouped templated send to two members still created a `SENT` row for both: **grouped sends bypass suppression**.
- cc/bcc-only mail had empty `mail_to` and POST unsubscribe created no row; cc/bcc suppression semantics remain inconclusive.
- Unknown/blank/missing contentIds are 204 no-ops.

Evidence: `http/tracking-matrix.json`, `http/click-contentid-boundary.json`, `http/admin-details-pixel-matrix.json`, `http/unsubscribe-matrix.json`, `http/unsubscribe-corrected-direct.json`.

## 10. Validation and error behavior

Positive validation controls:

- Empty `/save` object → 400 with required/invalid field map.
- invalid/missing sender, blank sender name, invalid recipient, empty recipient list with `sendToAllUsers=false`, empty title/content, invalid JSON string in `parameters`, wrong object-shaped attachments → 400.
- negative/zero/oversized/nonnumeric pagination → 400; valid limit → 200.

Defects/leniency:

- bogus `contentType` was accepted.
- `mailFromName` length 300 succeeded; length 301 produced **500** `javax.persistence.PersistenceException` instead of 400.

Classification corrections/narrowing:

- `mailTo` as a plain/comma string was accepted and persisted, but this is intentional flexible input handling through `ListStringDeserializer`, not a defect.
- Empty `mailTo` with `sendToAllUsers=true` created a blank-recipient draft; this is not counted as a defect because recipients are resolved dynamically in all-users mode.
- Sandbox provider `PUT {}` returned 204, but this is inconclusive rather than a validation defect because no required-field contract for the sandbox provider was established.

Evidence: `http/validation-matrix.json`, `http/auth-probe-summary.txt`.

## 11. Provider/settings secret custody

Runtime positive controls:

- Dummy SMTP password, Mailgun/Mailchimp API keys, Microsoft Graph/Gmail client secrets, and SES secret access key were stored in `ezy_settings` with `data_type='PASSWORD'`, ciphertext length 88, and no plaintext match.
- Correct uppercase provider UI forms rendered the secrets as 12-star placeholder values in password inputs; exact dummy values did not occur in HTML.
- An encrypted dummy Gmail refresh-token fixture also rendered as 12 stars in a disabled text input; it did not echo raw plaintext.
- Exact dummy secret strings occurred zero times in captured logs.
- Re-submitting masked stars preserved the stored ciphertext rather than overwriting it.

Important caveats:

- Password encryption is reversible, not hashing. In this sandbox no encryption-key override file existed, so the platform default key was active. Do not treat ciphertext at rest as one-way protection.
- Provider UI/API provider codes are uppercase; lowercase pages are wrong-case controls and do not render the forms.
- No JSON GET provider-settings API was verified.

SMTP auth boundary:

| auth=false password shape | result |
|---|---|
| omitted | 500 `java.lang.NullPointerException` |
| explicit null | 500 same |
| empty string | 204 |
| dummy string | 204 |

Cause: unconditional `getPassword().matches("[*]+")`. With `auth=true`, omitted/empty password correctly returned 400 required. Port 0/-1 and near-empty objects returned 400.

Evidence: `http/secret-custody-matrix.json`, `http/secret-ui-correct-case-matrix.json`, `http/gmail-refresh-token-ui-matrix.json`, `http/smtp-settings-matrix.json`.

## 12. Stored PII

Schema/count inventory, raw values withheld:

| table | PII-relevant storage |
|---|---|
| `ezymail_mails` | sender email/name, TO/CC/BCC strings, subject/body/headers, entity/composer ids, contentId, timestamps |
| `ezymail_mail_participants` | participant email/type/entity type/id |
| `ezymail_mail_histories` | admin/user actor ids, status notes |
| `ezymail_mail_click_tracks` | clicked URLs, which may carry query-string data |
| `ezymail_unsubscribed_emails` | unsubscribed email, template id, originating mail id, timestamps |
| `ezymail_mail_actions` | performed-by type/id, action/status |

No IP address or user-agent columns exist in ezymail tables. Point-in-time counts after all probes are in `sql/ezymail-pii-inventory.json`.

## 13. sendToAllUsers

A 105-user fixture was inserted in shuffled order with 21 users each in ACTIVATED, INACTIVATED, ARCHIVED, BLOCKED, and DELETED states. One direct `/send` with `sendToAllUsers:true` returned 204 and generated **105 SENT rows**, exactly 21 per status, zero missing.

This runtime-confirms the artifact query's lack of status/activation/deletion filtering. Generated rows forced per-person mode even when the request had `sendToEachPerson=false`.

Observed first-batch relative ordering had zero user-id inversions but interleaved with later batch rows. The SQL artifact has no `ORDER BY`; observed InnoDB ordering is not portable or guaranteed. Fixture users were deleted afterward.

Evidence: `http/sendtoallusers-matrix.json`.

## 14. Integration cues: ezymarketing and ezysupport

Neither plugin was installed or runtime-tested in this lane.

Artifact/corpus cues only:

- ezymail declares dependency only on `ezyarticle`; no direct `ezymarketing` or `ezysupport` strings were found in ezymail jars.
- Integration is indirect through shared template storage, system events, mail rows, and unsubscribe semantics.
- ezymarketing deep-dive material says workflow steps reference ezymail template names and delivery delegates to ezymail. The runtime-confirmed grouped-send unsubscribe bypass is directly relevant if ezymarketing emits grouped templated sends.
- ezysupport official contact-flow material references named templates `contact_us_notification` and `thanks_for_contacting_us`. Whether those templates interact with per-template unsubscribe suppression is unresolved because ezysupport was not installed.
- Direct templateId-0 sends remaining deliverable despite unsubscribes is consistent with product copy that direct emails are unaffected.

Evidence: `sql/ezymail-integration-cues.json`.

## Explicitly inconclusive or not-tested

- Organic queue capacity 3000/`QUEUE_FULL` saturation: not-tested; controlled fixture only.
- Organic restart loss of in-memory queued/in-flight mails: not-tested; controlled `SENDING` persistence fixture only.
- JavaScript host/file/network/process access: not-tested.
- Gmail OAuth authorization/refresh-token acquisition flow: not-tested.
- Actual SMTP delivery to a local mock listener: not-tested.
- Upgrade path from an older ezymail schema requiring the alter scripts: not-tested.
- ezymarketing/ezysupport direct runtime integration: not-tested.
- Valid `DRAFT` template lifecycle enforcement: not-tested; probed `INACTIVATED`/`BOGUS_STATUS` values are both non-vocabulary.
- cc/bcc-only unsubscribe suppression semantics: inconclusive.
- `MOZILLA_RHINO_JAVASCRIPT` semantics: inconclusive beyond observed fallback in the exact probe.
- OGNL static methods/classes beyond benign `OS.currentType()` and arithmetic-only `JavascriptExecutors.execute('1+1',#{})`: not-tested.
- Literal password/activation-key values: not rendered or copied; only nonempty/length-class canaries were tested.
- Real SMTP acceptance/delivery semantics for comma-joined grouped recipients: not-tested; sandbox provider only.
- Provider impact of empty cc/bcc singleton pollution: not observed; the resend row became `SENT` in the sandbox.
- Exact upstream `DefaultValidator` commit in deployed core: uncertain; runtime click outcomes are exact for this sandbox.

## Compact correction list for the parent

1. Correct corpus: wrong-key `attachments:[]` is not product validation. Correct key is `attachmentMediaIds`; explicit empty list works, omitted/null NPEs.
2. Correct corpus: unconfigured direct `/send` does **not** fail fast with immediate 400/no row; it returns 204 and asynchronously persists `SEND_ERROR`.
3. Correct corpus/embedded skill: direct compose delivery does provide/substitute `${contentId}`; runtime does not strip it. UI helper-link exposure is a separate question.
4. Correct route-binding diagnosis: valueless `@PathVariable` binds positionally in current ezyhttp. Do not blame Java parameter-name mismatches.
5. `DELETE /templates/delete-by-name` is a 204 silent no-op because the URI has no variable; `DELETE /templates/{id}` works.
6. `DELETE /mails/{id}` 500-NPEs because primitive `adminId` lacks `@AdminId`; path id binding is not the issue.
7. Fresh ezymail install converges despite 25 tolerated duplicate/missing-drop migration errors; do not claim fresh install failed. Older-schema upgrade remains unverified.
8. Resend reusing the same id/contentId is intentional. Timestamp rewrite and empty CC/BCC participant/count pollution are real metadata defects, but no provider failure was observed; do not infer one from singleton empty strings.
9. Click redirect is not operator-authored/embedded-link constrained: any validator-passing URL redirects regardless of contentId validity; real contentIds write rows even for off-mail URLs.
10. `sendToAllUsers` includes inactive/archived/blocked/deleted users and has no portable ordering guarantee.
11. Grouped templated sends bypass unsubscribe suppression; templateId-0 direct sends are intentionally outside template suppression.
12. System-event HTTP 204 is only acknowledgement; wrong types can produce zero rows after async ClassCastException, and no-recipient events can still be `SENT`.
13. Non-vocabulary template statuses (`INACTIVATED`/`BOGUS_STATUS`) are not enforcement boundaries in the templated event path. `INACTIVATED` is not valid core template vocabulary; valid `DRAFT` remains untested.
14. Admin mail-detail rendering can trigger recipient open tracking; do not treat `read_at` as proof the recipient opened the mail.
15. Provider secrets are masked and PASSWORD-typed/encrypted-at-rest, but reversible encryption and default-key custody must not be overstated as strong secret protection.
16. Provider codes are case-sensitive; use uppercase `SANDBOX`, `SMTP`, etc. Lowercase UI/API failures are wrong-case controls.
17. Organic queue saturation/restart loss, SMTP mock delivery, Gmail OAuth, JS host access, and ezymarketing/ezysupport integration remain not-tested; do not integrate claims beyond the matrix.
18. THYMELEAF is not mere variable substitution: correctly wrapped OGNL static calls execute server-side. Bare `@class@method` probes without `${...}` stayed raw and must not be confused with the positive result.
19. Direct-compose `parameters.user` is populated from the first recipient and exposes password/activationKey properties to template evaluation. The lane proved only nonempty/length-class canaries; no literal values were rendered or copied.
20. Correct `toEmails` list-of-strings works. Two recipients create one grouped comma-joined row with a shared contentId because the event schema has no `sendToEachPerson`; entity ids/types are metadata only and do not resolve to recipients. Numeric entity ids are raw collection metadata and are not evidence of numeric-to-Long coercion success.
21. Sandbox `SENT` does not prove real SMTP acceptance of grouped comma recipients, and empty cc/bcc participant pollution has no directly observed provider-impact failure.
