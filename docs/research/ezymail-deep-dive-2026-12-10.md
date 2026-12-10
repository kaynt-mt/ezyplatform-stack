# Ezymail 0.3.4 deep dive — artifact, runtime, security/privacy and integration boundary

Date: 2026-12-10  
Status: INTEGRATED — artifact lane and bounded isolated-runtime lane reconciled  
Scope: free `ezymail` plugin 0.3.4, compared with 0.3.3, on EzyPlatform core 1.6.3. This is engineering evidence review, not legal, privacy-certification, deliverability or compliance advice.

## 1. Executive verdict

Ezymail is the platform's central outbound-mail composition, templating, queueing, delivery-provider, tracking and suppression layer. It is not merely an SMTP settings plugin: it composes server-side templates, persists full rendered messages and behavioral tracking, exposes public bearer-link tracking/unsubscribe endpoints, and is directly linked into ezymarketing workflow handlers.

The highest-confidence integrated findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| Critical | `JAVASCRIPT` mail content is server-side core Rhino execution, not browser JavaScript. Runtime `/save` and `/send` benign arithmetic probes executed; invalid JavaScript persisted raw. Core exposes bean/property access by design, so compose/template permission must be treated as code-execution-equivalent. Broader host/file/network access was intentionally not tested. | runtime-confirmed + upstream-source |
| Critical | `THYMELEAF` is also server-side execution, not passive templating. Correctly wrapped OGNL static calls executed in runtime: `OS.currentType()` -> `LINUX` and arithmetic-only `JavascriptExecutors.execute('1+1',#{})` -> `2`. This is an indirect path back into Rhino even if authors never choose `JAVASCRIPT`. Bare malformed probes stayed raw; broader classes remain untested. | runtime-confirmed |
| Critical | Template rendering receives a sensitive user object. Canary-only runtime evidence shows a fixture recipient exposes nonempty password/activation-key properties with length classes; an unknown-recipient control uses ezymail's default minimal user and exposes NULL values. Literal secret values were never emitted. Because rendering happens once from the first recipient, shared content or the broad mail log can expose that first user's credential material if a template reads it. | runtime-confirmed canary + artifact mechanism |
| Critical/high | Provider endpoint mutability plus masked-secret preservation makes `mail_settings` credential-exfiltration-equivalent at trust-boundary level. Existing secrets can be preserved while redirecting endpoints/hosts; synchronous test sends transmit credential material. Safe local capture was not demonstrated, so this remains artifact-inferred. | artifact-confirmed trust boundary |
| High | The queue is in-memory, bounded at 3000, at-most-once and non-transactional. Controlled `SENDING` fixture rows stayed `SENDING` across restart and manual resend excludes `SENDING`; controlled `SEND_ERROR`/`QUEUE_FULL` rows can be resent. Organic queue saturation/restart loss remains untested. | artifact + controlled runtime |
| High | Empty-recipient templated sends can be recorded as `SENT`. Runtime system-event probes using entity metadata without `toEmails` produced `SENT` rows with empty `mail_to` and no TO participants. | runtime-confirmed |
| High | Per-person fanout duplicates cc/bcc delivery; suppression never inspects cc/bcc. Resend of empty persisted cc/bcc creates singleton empty participant pollution, but no provider failure was directly observed. | artifact + controlled runtime |
| High | Templated multi-recipient sends have no per-person mode. Runtime two-recipient templated events produced one grouped row, comma-joined `mail_to`, two TO participants, shared contentId and `send_to_each_person=0`. This exposes recipients to each other, skips suppression and makes unsubscribe impossible. | runtime-confirmed |
| High | Unsubscribe enforcement is fragmented. Runtime confirms exact-template single-recipient suppression works and grouped sends bypass it. Resubscribe physically deletes the row. `expired_at` is never set by plugin code, so practical suppression is permanent until deletion. | runtime-confirmed + artifact |
| High | Direct compose `templateId` is caller-controlled/not validated. Suppression is exact `(email,templateId)`, so copying content under another/omitted/invented id bypasses suppression. TemplateId-0 unsubscribe rows did not suppress the tested grouped/default direct-send path. | artifact + runtime probes |
| High | Resend is not a faithful replay model: persisted comma recipients do not become separate recipients on reload, participant linkage is not reconstructed, timestamps are rewritten, and already-`SENT` rows can be resent, causing duplicates. | artifact + controlled runtime |
| High | Attachments resolve arbitrary media ids with no ownership check in ezymail itself. Runtime confirms invalid media ids are silently dropped; whether core/admin media authorization prevents cross-user/private-media access is unresolved. Attachment file bytes are not immutable snapshots. | runtime + artifact; authorization insufficient |
| High | Stored mail HTML executes in the admin detail iframe/srcdoc. Browser runtime loaded a benign local tracking pixel and changed the recipient row to `READ`; a plain HTML fetch did not. Merely auditing a mail can contaminate recipient analytics. | runtime-confirmed |
| High | `sendToAllUsers` has no status/consent filtering. A 105-user fixture generated exactly 105 `SENT` rows — 21 each ACTIVATED/INACTIVATED/ARCHIVED/BLOCKED/DELETED — and forced per-person rows even when `sendToEachPerson=false`. | runtime-confirmed fixture |
| High | `mail_compose` is overly broad: one permission gates full mail viewing, send, mass send, resend, delete, spam actions and per-user history. There is no read-only audit or mass-send approval split. | artifact-confirmed authorization design |
| Medium/high | Click tracking is a public unauthenticated redirect/analytics-forgery boundary. Runtime confirms valid external HTTPS redirects even with blank/unknown/missing contentId; rows write only for real contentIds, and real contentIds accept off-mail URLs. Dangerous schemes tested redirected to web root; localhost/relative HTTP(S) forms were accepted. Exact deployed upstream validator commit remains uncertain. | runtime-confirmed outcomes |
| Medium/high | Click destination URLs are stored verbatim, duplicating any bearer tokens or sensitive query strings into `ezymail_mail_click_tracks` with no retention/purge mechanism. | artifact-confirmed data-protection hazard |
| Medium | Direct compose omitted/null `attachmentMediaIds` causes 500 NPE; explicit `attachmentMediaIds:[]` succeeds. Wrong legacy `attachments:[]` is only an ignored-key control. Invalid ids are silently filtered. | runtime-confirmed |
| Medium | Secret custody is mixed. Dummy provider secrets persisted as PASSWORD ciphertext-like values with no plaintext occurrence in inspected evidence and UI masks/preserves them. Encryption is reversible and deployment/default-key dependent; Gmail OAuth callback renders the raw refresh token once. | runtime + upstream-source |
| Medium | SMTP `auth=false` with omitted/null password produces a 500 NPE; auth=true enforces required-password validation differently. | runtime-confirmed validation defect |
| Medium | Provider/default settings validation is thin. Service codes are case-sensitive; uppercase `SANDBOX` worked while lowercase `sandbox` did not. `set-as-default` writes path code verbatim. | artifact + runtime control |
| Medium | Template lifecycle enforcement is absent for non-vocabulary statuses. `INACTIVATED` is not a valid upstream enum value (only `DRAFT`/`COMPLETED`); runtime nevertheless confirms `INACTIVATED`/`BOGUS_STATUS` templates still send. Valid `DRAFT` behavior remains untested. | runtime + upstream vocabulary |
| Medium | Public open tracking always returns the same 68-byte PNG, even for blank/unknown/missing contentIds; only valid ids mutate rows. Repeated opens overwrite timestamps/append history and no bot filtering exists. | runtime-confirmed |
| Medium | `DELETE /templates/delete-by-name` is a silent 204 no-op because no URI variable exists; `DELETE /mails/{id}` is a 500 NPE due missing `@AdminId` codegen input. | runtime-confirmed |
| Medium | Migration is noisy and dirty-data-sensitive. Fresh install converges to exactly six plugin-owned tables despite 25 tolerated duplicate/missing-drop alter errors; older-schema upgrades remain untested. Participant uniqueness/backfill/NOT NULL dirty-data hazards remain. | runtime + artifact |
| Medium | Recipient backfill is default-off and incomplete: legacy rows with count 0 are skipped; fresh installs may lack per-user history until the appender is deliberately enabled. | artifact-confirmed operational trap |
| Medium | Mail timestamps are mutable: resend/save resets `createdAt`/`updatedAt`, weakening audit chronology. | artifact + controlled runtime |
| Positive | Real strengths exist: per-recipient UUID contentIds, RFC unsubscribe headers on successful sends, soft-delete audit history, provider abstraction, masked-password UI, parameterized list filters, sandbox provider, unauthenticated admin APIs rejecting bogus/missing bearer tokens, and exact-template suppression for the narrow single-recipient path. | runtime + artifact positive controls |

## 2. Release delta 0.3.3 → 0.3.4

Artifact hashes:

| Version | SHA256 | Size |
|---|---|---:|
| 0.3.3 | `97870348d9613eadf531c098ee8f48e1f777503b82614b4d74c2c1d97cf4fa94` | 1,968,205 |
| 0.3.4 | `af8ddaa038da9bafce8941f8bf4f1f5fc1c4727c27b1ea35af3520a86f290e8d` | 1,968,330 |

Direct comparison found no classes added or removed in sdk/admin-plugin/web-plugin; class contents are unchanged apart from Maven metadata. The meaningful runtime change is one delivery-service settings template replacing inline JavaScript interpolation with a `data-*` attribute and `onclick` reading `this.dataset.mailDeliveryServiceCode`. Dependency metadata aligns ezyarticle `1.5.5 → 1.5.8` and the plugin version itself.

Therefore 0.3.4 is best described as **template hardening plus dependency metadata alignment**, not a behavior, migration or delivery reliability release.

## 3. Official skill baseline and corrections to older corpus claims

The official `ezy-mail` skill already covers the operator-facing baseline: default SMTP is empty after install, mail then lands as `SEND_ERROR`, `ezy-mail status` is the first health check, credentials belong in admin settings, and EzySupport contact-form settings/contact tests are separate workflows. This report does not rediscover those facts; it verifies the plugin boundary beneath them.

Older corpus statements requiring correction:

1. **Wrong attachment key:** the request field is `attachmentMediaIds`, not `attachments`. Unknown fields are ignored by Jackson. Older probes using `attachments:[]` did not test the actual empty-list workaround. The correct runtime matrix is omitted key vs `attachmentMediaIds:[]` vs non-empty ids.
2. **Wrong dependency:** `module.properties` depends on `ezyarticle`, not ezysupport. Ezymail uses core content-template storage plus the ezyarticle translation/decorator pipeline. A lone `ezysupport_allow_search_template_by_like_keyword` setting key is not a module dependency.
3. **Wrong provider count wording:** there are seven delivery-service families including the blackhole `SANDBOX`: SMTP, Gmail API, Mailgun, Mailchimp/Mandrill, Microsoft Graph, AWS Simple Email Service and Sandbox.
4. **Wrong route count:** exact annotation inventory is **30 admin API routes + 12 admin view routes + 5 web API routes + 1 web view route**. The older “37 API + 8 UI/asset” and “30 runtime-verified” framing mixed surfaces and is superseded.
5. **Direct compose does not resolve templates server-side.** `/send` renders the submitted inline title/content. `templateId` is carried for attribution/suppression but does not cause the server to load a template body. The admin UI/embedded skill expects the client to load a template into the compose fields first. The system-event path is the server-side template-resolution path.
6. **Corrected unconfigured-provider timing.** Direct artifact flow returns `204` after enqueueing; runtime confirms the row asynchronously becomes `SEND_ERROR` when no provider is configured. The older fail-fast `400`/no-row claim is refuted for direct `/send`.
7. **Embedded compose-skill `contentId` guidance is wrong for API direct-compose delivery.** Runtime `/send` substituted actual per-row contentIds into `${contentId}`, read/unsubscribe links and the `List-Unsubscribe` header. `/save` drafts initially keep raw placeholders/null contentId; fixture-assisted resend substituted the new id. UI helper-link exposure remains separate.

## 4. Route and authorization surface

Admin API controllers are authenticated and grouped into only three broad features:

| Feature | Exact route count | Power |
|---|---:|---|
| `mail_compose` | 9 mail API + 1 user-mail API | list/view mail history and content, send, save, mass-send, resend, delete, spam actions, per-user history |
| `mail_template_management` | 9 template API | create/update/copy/find/delete templates and attachment ids |
| `mail_settings` | 10 settings API + 1 Gmail OAuth URL API | provider credentials/endpoints, default sender/default service, test sends, OAuth initiation |

Admin views: 12 annotated routes across compose, mail lists/details, settings/OAuth callback and template management. Web surface: `GET/POST` unsubscribe, `POST` resubscribe, open pixel and click redirect, plus the unsubscribe confirmation view.

There is no distinct permission for reading full mail content versus sending mail, no separate mass-send permission, and no separate permission for attaching existing media. Treat all three features as high privilege; do not assign them to ordinary support agents without compensating controls.

## 5. Rendering and scripting boundary

Direct compose conversion and templated conversion both call ezyarticle `translate_templated_content` first. If no decorator handles the content type or the event returns null, the fallback is flat `${var}`/`{{var}}` replacement. This matches the embedded official skills.

The decisive chain for `JAVASCRIPT` is:

```text
ezymail AdminSendMailRequest.contentType or template.contentType
  -> EzyArticleTemplateTranslator.translate_template_content event
  -> JavascriptPostDecorator
  -> EzyArticleJavascriptToHtmlConverter.convert
  -> core JavascriptService.execute(postText, parameters)
```

Upstream `JavascriptService` source confirms why this must be treated as trusted-code execution rather than template rendering: it initializes standard Rhino objects, exposes `beanContext`, `getBean`, `properties`, logger and every parameter, and its own javadoc warns not to pass user-controlled JavaScript because application internals can be accessed. `ValueMapPostDecorator` catches exceptions, logs them and returns the original value. Thus invalid/failing scripts do not produce a clean validation error; they can fall back to sending raw script text. Other unknown content types similarly fall back to flat substitution. `MOZILLA_RHINO_JAVASCRIPT` is listed/described by ezyarticle, but the decorator observed in ezyarticle is keyed to exact `JAVASCRIPT`; do not assume the Rhino-labelled content type follows the same path without separate evidence.

`THYMELEAF` requires the same trust posture. The chain is `EzyArticleThymeleafToHtmlConverter -> ViewContext.renderHtml -> ThymeleafViewContext.contentTemplateEngine` with a `StringTemplateResolver`, so the submitted body is executable server-side template source, not passive HTML. Public Thymeleaf 3.1.7 uses OGNL for standalone standard expressions. Normal HTML `th:text`-style expressions use `StandardExpressionExecutionContext.NORMAL`; its restricted-context checks for constructors/static access do not apply there, while the always-on ACL blocks many JDK/framework packages but does not block `org.youngmonkeys`. Public core exposes static utility methods such as `JavascriptExecutors.execute(String,Map)` that run Rhino scripts. Runtime confirms exact benign reachability: `<p th:text="${@org.youngmonkeys.ezyplatform.util.OS@currentType()}">fallback</p>` persisted as `<p>LINUX</p>`, and `<p th:text="${@org.youngmonkeys.ezyplatform.util.JavascriptExecutors@execute('1+1',#{})}">fallback</p>` persisted as `<p>2</p>`. Direct `/send` mixed content persisted `<p>normal=ThymeParam</p><p>os=LINUX</p><p>js=2</p><p>cid=<actual-contentId></p>`. Bare malformed probes stayed raw. Broader host/file/network/process/bean/provider abuse was intentionally not tested. Restrict template management and direct compose to fully trusted operators even if `JAVASCRIPT` is never used.

Render-once semantics are exact: both direct and templated conversion render once using the first recipient's `toEmail` and user object before fanout. Bulk recipients do not receive individually rendered content. Ezymarketing avoids this by invoking one templated mail per user.

The injected user object is sensitive. Public upstream `UserModel` contains `password` and `activationKey`, and `DefaultEntityToModelConverter.toModel(User)` includes both by default. Ezymail does not sanitize the object before placing it in template parameters. This makes render-once more than a first-recipient personalization bug: shared content can carry the first recipient's credential material to later recipients if a template reads those properties. Independent exact-jar positive control additionally rendered sentinel `user.password` and `user.activationKey` properties through Thymeleaf, proving the properties are template-accessible without any static-method execution. Deployed runtime verification then used boolean/empty-vs-nonempty canaries only and never output real hashes or activation keys. A controlled fixture user rendered password/activation canaries as `NONEMPTY` with length classes; an unknown recipient rendered `NULL` because ezymail creates a default minimal user object. `userPresent=true` in that control is expected, not contradictory. Exact dummy literal occurrence counts in rendered content/logs were zero.
This is documented by the embedded official skill, but the privacy consequence remains severe: if a multi-recipient or all-users mail uses `toEmail`/`user`, every recipient can receive the first recipient's personal data. The platform does not prevent or warn server-side; the skill warning is the only guardrail.

## 6. Queue, durability and send semantics

`MailDeliver` starts worker threads in its constructor. Each queue item is expanded into per-recipient clones only when `sendToEachPerson=true` and the recipient list has more than one entry. Each clone receives a fresh UUID contentId and the content placeholder is rewritten.
The clone builder copies header entries into a new map (`putAll`), so the recipient-specific List-Unsubscribe header is not shared across clones; do not repeat the earlier object-sharing hypothesis.

Important exact behaviors:

- no recipient validation exists in the system-event path;
- empty recipient lists are treated as successful at the transport loop; runtime templated probes produced `SENT` rows with empty `mail_to` and no TO participants;
- `sendToAllUsers` is asynchronous fire-and-return, paging users in batches of 100 and blocking its own thread while the bounded queue is full;
- the all-users query has no status filter or explicit ordering, so batch membership is not a reliable or consent-aware audience;
- the all-users worker catches `Throwable` only at the outer thread boundary after the API has returned; a mid-pagination failure can silently truncate the audience with no mail row or operator-visible error for skipped users;
- no idempotency key or dedupe exists;
- per-person partial failure is collapsed into one mail-level status: any successful shard makes the whole mail `SENT`;
- `SENT` means at least one recipient shard was handed to the configured provider without an exception; it is not proof of inbox delivery;
- `QUEUE_FULL` is persisted when the queue rejects an item;
- crash/restart loses queued in-memory items; accepted entries are not persisted until dequeued, so even accepted sends have a volatile pre-persistence window (artifact consequence; organic restart loss was not directly reproduced);
- rows stuck in `SENDING` are excluded from manual resend; a controlled `SENDING` fixture remained unchanged across restart;
- no automatic scan repairs `SENDING`, `SEND_ERROR` or `QUEUE_FULL` rows.

## 7. Suppression, unsubscribe and tracking

Suppression rows are `(unsubscribed_email, for_template_id)` with optional expiry. Lookup is expiry-aware but exact-case/exact-string, with no normalization visible. The unsubscribe page accepts only mail rows whose stored `mail_to` does not contain a comma. Resubscribe physically deletes the suppression row and writes a resubscribe action, while unsubscribe itself is represented by the suppression row rather than a symmetric action record.

Runtime confirms decisive behavior: exact-template single-recipient suppression works; repeat unsubscribe updates one row; resubscribe physically deletes it; grouped templated sends bypass an individual member's suppression; grouped comma recipients cannot unsubscribe; cc/bcc-only templated sends create `SENT` rows with empty `mail_to`. Corrected direct probes show template-specific suppression does not transfer to direct templateId `0` mail. Earlier malformed direct probes returned 400 for request shape and are not suppression evidence.

The enforcement matrix is not uniform:

| Mode | Enforcement artifact reading |
|---|---|
| single recipient, nonzero templateId | checked before queueing |
| multi recipient, `sendToEachPerson=true` | checked per recipient during fanout regardless of templateId |
| multi recipient, `sendToEachPerson=false` | no recipient-level filtering |
| send-to-all-users | fanout path normally filters per recipient; batches of exactly one are also prefiltered |
| cc/bcc | never checked |
| templateId `0` manual/general mail | inconsistent by single/grouped/fanout mode |
| copied/new template id | prior suppression does not transfer |

Tracking endpoints are public bearer-capability URLs. Runtime open tracking returned the same 68-byte PNG for valid, blank, unknown and missing contentIds; only valid ids mutate rows. Click tracking redirects valid external HTTPS even with blank/unknown/missing contentIds but writes rows only for real contentIds; real contentIds also accept off-mail URLs. Dangerous schemes tested (`javascript:`, `data:`, malformed, file, protocol-relative) redirected to web root; relative and localhost/loopback HTTP forms were accepted. No bot/scanner filtering exists, so email-security prefetching can create false opens/clicks.
ContentIds are unexpired bearer capabilities for unsubscribe/resubscribe as well as analytics correlation; the plugin adds no rotation, expiry, CSRF token or referrer-policy protection. Because click URLs carry contentId through a redirect, downstream sites/proxies may be able to observe them depending on browser/referrer behavior. Treat every tracked link as subscription-state-mutating capability leakage, not just a tracking parameter.

## 8. Provider and secret custody

Exact service-code casing is operationally significant: the delivery registry is keyed by each service's exact `getCode()` value, while the set-default endpoint stores the caller's path segment verbatim.

Runtime custody probes stored dummy provider secrets as PASSWORD settings with ciphertext-like length 88, zero exact plaintext occurrence in inspected evidence, UI masking as twelve stars and masked-placeholder preservation. Encryption remains reversible and deployment/default-key dependent. Core `AdminSettingService` does provide synchronized `changeEncryptionKey(newKey,reEncrypt,reEncryptors)` capable of re-encrypting password rows/registered encrypted data, but encryption/decryption failure silently falls back to original input and rows undecryptable with the old key remain unchanged during rotation. Whether operators invoke rotation correctly and whether all ciphertext is covered remains deployment-specific. Normal provider settings pages mask password-like fields if non-null. Secrets are saved through core `DataType.PASSWORD` settings. The Gmail OAuth state cookie is `HttpOnly`, scoped to the OAuth callback path, five-minute max-age, and `Secure` only when the initiating request is secure; callback compares exact state and clears the cookie. That part is a positive control.

The main weaknesses are operational rather than basic storage:

- decrypted provider settings are cached in memory;
- settings are refreshed through a database last-update watcher/cache rather than read transactionally at send time, so save/test/send ordering can be eventually consistent across admin/web lanes;
- raw Gmail refresh token is rendered once after OAuth success;
- configurable endpoints plus masked-secret preservation make `mail_settings` credential-exfiltration-equivalent at trust-boundary level; safe local capture was not demonstrated, so this remains artifact-inferred;
- provider error strings are returned to the caller on test-send failure;
- no endpoint allowlist or URL validation exists;
- Gmail access-token background refresh can stop attempting after three consecutive refresh failures, although direct sends can still attempt token refresh;
- HTTP/SMTP timeout configuration is absent in the plugin layer.
- Mailgun manually builds multipart bodies and inserts attachment filename/mime type plus `h:` header names/values without visible escaping or vocabulary validation; exploitability depends on who can control those values and is not runtime-proven.

## 9. Attachments and media trust

The correct request key is `attachmentMediaIds`. Runtime matrix: omitted key -> 500 NPE on `/send` and `/save`; explicit null -> 500 on `/send`; explicit `attachmentMediaIds:[]` -> 204/`SENT` on `/send` and 200 DRAFT on `/save`; wrong legacy key `attachments:[]` is ignored and is only a control. Invalid ids were accepted and silently filtered into empty `attachment_files`.

For non-empty ids, ezymail resolves media rows and local file paths without any ownership/visibility check in ezymail itself. Whether core/admin media authorization already constrains cross-user/private-media access is unresolved, so do not treat cross-user attachment exposure as proven. Missing ids are silently filtered. Attachment metadata including local file paths is serialized into `attachment_files` on the mail row. Template attachment ids are stored in core data-meta and are only loaded into the compose UI; the templated send path does not automatically resolve a template's stored attachment ids unless the caller/integration supplies attachment files.

Attachments are not immutable snapshots: only file metadata/path is stored, with no hash, size or byte copy. Resend reads whatever file currently exists at that path, so deletion breaks resend and replacement can silently change the bytes sent. Providers read and base64/mime-encode attachments per recipient, in memory, so large attachments or mass fanout multiply disk, memory and provider payload usage.

## 10. Integration boundaries

### 10.1 System event

`ezymail_send_templated_mail` is a trusted internal typed-object contract. The schema advertises rich fields, but the raw-JSON bridge cannot safely materialize several of them:

- numeric/string `templateId` fails asynchronously because the handler directly casts to `Long`;
- `from` expects a typed `MailAddressModel`, not a string or JSON object;
- `locale` expects a typed `Locale`; raw strings fail asynchronously;
- `attachmentFiles` expects typed `MailAttachmentFileModel` entries, but Java type erasure means raw strings can be accepted and persisted as corrupt metadata before provider use;
- recipient entity ids/types are metadata-only: runtime valid-user entity ids still produced empty-recipient `SENT` rows and no TO participant rows.

Runtime confirms correct `toEmails` list-of-strings works, while plain string/object/numeric recipient fields return 204 then asynchronously fail with zero rows. Strings, string arrays for emails, object `parameters` and object `metadata` are the safer raw-JSON subset. `templateName` is preferable to numeric `templateId` through the bridge. This is a trusted-server integration contract, not a safe public API shape.

### 10.2 Ezymarketing

Ezymarketing does not use the raw system-event bridge for its built-in mail steps; it directly depends on ezymail admin classes and invokes `AdminMailDeliver` with typed `TemplatedMailModel` objects. It sends one recipient per workflow invocation, which avoids the render-once-first-recipient limitation. It passes campaign participant metadata used by ezymarketing appenders. This means ezymail queue/suppression/rendering defects become marketing automation defects directly.

### 10.3 Ezyarticle

Ezymail's rendering behavior is inherited from ezyarticle decorators and core content-template storage. Any weakness in template content types, decorator ordering or core JavaScript execution is inherited by mail. The plugin does not independently sandbox or restrict those boundaries.

## 11. Schema and migration surface

Runtime fresh-install evidence confirms exactly six ezymail-owned tables, no structural changes to preexisting tables/indexes, and data-only cross-plugin seeding. `ezy_run_script_histories` has no success column; 13 scripts ran and logs captured 25 tolerated SQL errors, yet the fresh schema converged. The final artifact schema contains six plugin-owned tables and 63 columns: `ezymail_mails` 31, participants 6, histories 7, actions 9, click tracks 4 and unsubscribed emails 6. There are no foreign keys and no cross-plugin ALTER statements in ezymail's own SQL.

Migration hazards are data-quality rather than mass table destruction:

- fresh-install base scripts already contain the final columns/indexes. Several alter scripts are upgrade-only and fail immediately on fresh installs: `alter_mail_add_content_id_index.sql` first re-adds existing count/read columns; `alter_mail_add_template_index.sql` first drops legacy indexes that fresh installs never had; `alter_mail_and_participant.sql` drops legacy participant indexes that fresh installs never had; later alter scripts re-add existing indexes/columns. Because the platform runner is filename-keyed, non-transactional and can swallow per-file failures on the multi-project boot path, these files may be retried every boot even though the final schema is already correct. Runtime fresh-install history confirms all 13 filenames are recorded despite noisy per-statement errors and the final schema converges; older upgrades remain unverified;

- participant unique-key creation can fail if legacy duplicates exist;
- recipient counts are added as default zero without backfill;
- `mail_from_name` and other `NOT NULL` modifications can fail on dirty legacy rows;
- unsubscribed emails lack a uniqueness constraint despite single-result lookup;
- contentId is indexed but not unique;
- soft deletion retains full content and recipients.

## 12. Runtime evidence reconciliation

Lane A independently cross-checked artifact/migration/security boundaries and Lane C executed ezymail 0.3.4 in an isolated sandbox on core 1.6.3 using dummy sandbox recipients/secrets and the blackhole sandbox provider. Parent spot-checked decisive raw evidence files rather than relying on lane prose. Lane A's exact-jar positive control independently confirms inline Thymeleaf static reachability and sensitive user-property access; its media-authorization conclusion is deliberately insufficient rather than a confirmed cross-user exposure. No real provider, real external email, destructive production action, host/file/network exploitation or literal secret rendering was used.

Runtime-confirmed decisive outcomes:

1. Direct-compose attachments: omitted/null key -> 500 NPE; explicit empty list works; invalid ids silently drop.
2. Provider absence: `/send` is asynchronous `204` then `SEND_ERROR`.
3. `JAVASCRIPT` benign arithmetic executes; invalid JavaScript persists raw.
4. THYMELEAF normal variables render; correctly wrapped benign OGNL static calls execute.
5. Sensitive user properties are template-accessible by canary-only proof; unknown-recipient control uses a default minimal user.
6. Direct compose `${contentId}` substitutes actual UUIDs on delivery/resend.
7. Non-vocabulary template statuses (`INACTIVATED`, `BOGUS_STATUS`) still send; valid `DRAFT` is untested.
8. `DELETE /templates/delete-by-name` is a 204 no-op; `DELETE /mails/{id}` is a 500 NPE.
9. Correct system-event string-list `toEmails` works; entity ids/types are metadata-only and do not resolve recipients.
10. Controlled `SEND_ERROR`/`QUEUE_FULL`/already-`SENT` rows can resend; `DRAFT`/`SENDING` cannot. Resend rewrites timestamps and can pollute empty cc/bcc participant rows.
11. Open/click tracking outcomes match §7.
12. Single-template suppression works; grouped sends bypass it; resubscribe deletes suppression physically.
13. Scalar/comma `mailTo` acceptance is intentional flexible input deserialization, not a defect. Sandbox `PUT {}` is inconclusive because sandbox has no required-field contract.
14. Dummy provider secrets use PASSWORD storage/masking with no exact plaintext occurrence in inspected evidence.
15. `sendToAllUsers` mailed all five user statuses in a controlled 105-user fixture and forced per-person rows.
16. Browser-rendered admin detail view loads stored tracking pixels and can contaminate recipient `READ` analytics.
17. Fresh install converges despite noisy tolerated migration errors; older-schema upgrade remains unverified.
18. Shared List-Unsubscribe header mutation is refuted because builder copies headers with `putAll`.
19. Exact-case suppression has no normalization; case variants remain untested.
20. Service-level encryption-key rotation exists, but silent plaintext fallback/undecryptable-row retention and actual operator invocation remain unresolved.

## 13. Operational guidance

Until upstream fixes land:

1. Treat `mail_compose`, `mail_template_management` and `mail_settings` as highly privileged, code/credential-equivalent capabilities.
2. Prefer a real external durable mail provider and monitor `SEND_ERROR`, `SENDING` and `QUEUE_FULL` as queue-health signals; do not interpret `SENT` as inbox delivery.
3. Treat `JAVASCRIPT` and correctly written `THYMELEAF` content as trusted-code execution surfaces; direct compose permission and template-edit permission therefore require trusted-operator controls. Bogus/unknown content types fall back to flat substitution rather than execution, but do not use that fallback as a security boundary.
4. Always send explicit `attachmentMediaIds` (including `[]`) in direct-compose API calls; audit media authorization before production use.
5. Do not rely on suppression as a global marketing consent system. It is exact-template and mode-dependent.
6. Do not use public click/open analytics as exact human engagement measurement; scanner traffic and repeated opens are not filtered.
7. Start and verify the recipient-backfill appender deliberately if per-user mail history matters.
8. Treat provider endpoint changes as secret-bearing operations and rotate credentials if endpoint control is ever delegated or compromised.
9. Do not manually resend without checking recipient count/contentId semantics, especially for multi-recipient or entity-linked mail.
10. Back up dirty legacy tables before migration and pre-clean duplicate participant/unsubscribe rows.

## 14. Open evidence questions

- organic queue-capacity-3000 saturation/`QUEUE_FULL` behavior and organic restart loss of in-memory queued/in-flight items;
- whether valid `DRAFT` templates send (only non-vocabulary statuses were runtime-proven);
- broader JAVASCRIPT host/file/network/process access and OGNL classes beyond the two benign probes — intentionally not tested for safety;
- Gmail OAuth browser flow and actual SMTP mock delivery;
- upgrade path from an older ezymail schema where alter statements are actually needed;
- ezymarketing/ezysupport direct runtime integration with ezymail 0.3.4;
- cc/bcc-only unsubscribe suppression semantics and per-person templateId-0 suppression semantics;
- `MOZILLA_RHINO_JAVASCRIPT` semantics versus exact `JAVASCRIPT`;
- real SMTP/provider acceptance of comma-joined grouped recipients and provider impact of singleton empty cc/bcc pollution;
- exact upstream `DefaultValidator` commit compiled into deployed core 1.6.3;
- safe local proof of provider endpoint credential capture;
- core/admin media authorization for attachment ids (cross-user/private-media exposure is unproven);
- encryption-key rotation invocation/coverage in real deployments, including plaintext fallback rows and undecryptable rows left unchanged.

## 15. Evidence artifacts

- Artifact/migration/security cross-check: [ezymail-03x-artifact-crosscheck-2026-12-10.md](ezymail-03x-artifact-crosscheck-2026-12-10.md) and [matrix JSON](ezymail-03x-artifact-crosscheck-matrix-2026-12-10.json).
- Isolated runtime/security cross-check: [ezymail-0.3.4-runtime-crosscheck-2026-12-10.md](ezymail-0.3.4-runtime-crosscheck-2026-12-10.md), [matrix JSON](ezymail-0.3.4-runtime-matrix-2026-12-10.json), and [runtime erratum](ezymail-0.3.4-runtime-erratum-2026-12-10.md).
