# ezymail 0.3.3/0.3.4 artifact cross-check — 2026-12-10

**Status:** `DONE_WITH_CONCERNS` for artifact scope. This lane did not probe a deployed server, execute database migrations, open browser pages, or contact real mail providers. Runtime-only claims are explicitly marked pending.

**Scope/method:** independently downloaded official marketplace artifacts for platformVersion `1.6.3`; compared complete zip/file/class contents; inventoried SQL/resources/routes; inspected decisive Java 8 bytecode with direct `javap -c -p -v`; ran one clearly scoped local positive control using exact jars shipped in the official platform artifact. No real provider was contacted and no real secret/hash/key value is printed.

Classification meanings used here and in the JSON matrix:

- **CONFIRMED_ARTIFACT_FACT** — directly established from shipped bytecode/resources/SQL/metadata.
- **POSITIVE_CONTROL** — locally executed exact-artifact classes in a controlled harness; not deployed-runtime proof.
- **ARTIFACT_CONFIRMED_HYPOTHESIS** — strong artifact chain, but deployed runtime exploit/behavior remains unproven.
- **INSUFFICIENT_EVIDENCE** — artifact inspection does not establish the claim.
- **REFUTED_CORPUS_EXPECTATION** — prior expected claim contradicted or retracted by evidence.

## 1. Highest-signal conclusions

1. **0.3.4 contains no ezymail Java behavior change.** There are zero added/removed/changed `.class` entries across admin, web, and either duplicated sdk jar. The release is version/dependency metadata (`ezyarticle` 1.5.5→1.5.8) plus one admin delivery-service HTML template change.
2. **The most important rendering correction is not merely static-method execution.** The templated-mail path injects a core `UserModel` for the first recipient as parameter `user`; core conversion includes `password` and `activationKey` by default. Exact-jar positive control rendered `${user.password}` and `${user.activationKey}` sentinel values. No code execution is needed for that property exposure if a template references those properties.
3. **Inline Thymeleaf is a second server-side evaluation boundary.** Exact-jar positive control rendered `${@org.youngmonkeys.ezyplatform.util.JavascriptExecutors@execute('1+1',#{})}` as `2` through HTML-mode `th:text`. Artifact bytecode confirms the inline-template chain. This is still not deployed end-to-end proof.
4. **Direct `contentType=JAVASCRIPT` remains a separate strong artifact boundary.** contentType validation is absent; synchronous conversion reaches Rhino `JavascriptService` with `beanContext`, `getBean`, `properties`, and registered JS beans in scope. Exceptions are swallowed at the decorator layer and original content returned.
5. **Templated multi-recipient mail is grouped by default.** `TemplatedMailModel`/event schema has no `sendToEachPerson`; conversion never sets it, so builder default `false` remains. This is opposite to direct compose, whose request constructor defaults `sendToEachPerson=true`.
6. **`toEmails` as a list is valid.** Event schema declares `List<String>` and the handler casts to `List`; scalar strings are not coerced. Older “bare email fails” wording should be a type-contract correction, not a claim that multi-recipient lists are unsupported.
7. **Queueing is volatile and single-attempt.** Capacity-3000 `LinkedBlockingQueue`; accepted entries are not persisted until dequeued; JVM loss in that window loses sends; no retry/backoff/durable recovery exists.
8. **Public click tracking is an open redirect/analytics-forgery boundary.** Any validator-accepted URL redirects regardless of whether it was in the mail; with a known contentId anyone can forge click rows. Dangerous schemes are likely rejected, but arbitrary external HTTP(S) remains.
9. **Fresh-install migration divergence is not proven.** Base scripts already contain final schema duplicated by ALTER fragments; migration history can converge because ALTER fragment errors are swallowed. The correct claim is silent partial-migration/hidden-upgrade-failure risk.
10. **Shared List-Unsubscribe header corruption is refuted.** `Builder.headers(Map)` copies via `putAll`; do not carry that defect forward.

## 2. Artifact identity and 0.3.3→0.3.4 diff

| Artifact | sha256 | Size |
|---|---:|---:|
| ezymail 0.3.3, platformVersion 1.6.3 | `97870348d9613eadf531c098ee8f48e1f777503b82614b4d74c2c1d97cf4fa94` | 1,968,205 |
| ezymail 0.3.4, platformVersion 1.6.3 | `af8ddaa038da9bafce8941f8bf4f1f5fc1c4727c27b1ea35af3520a86f290e8d` | 1,968,330 |

Both hashes/sizes independently match the parent observation. Each normalized artifact has 67 paths; 58 are byte-identical, 9 changed, and none is unique to one version. Changed files are versioned jars, module/info metadata, admin `dependencies.xml`, and `delivery-service/list.html`.

Decisive class diff:

- admin jar: no `.class` added/removed/changed.
- web jar: no `.class` added/removed/changed.
- sdk jar duplicated byte-identically in admin/web lanes: no `.class` added/removed/changed.
- sdk jar itself sha256 `4fbc97a6a812e192e7a6394b1a3ad09399affb2be378c77c9e6e5af5cdd72663` in both lanes of 0.3.4.

Non-metadata content changes:

- `ezyarticle` dependency `1.5.5`→`1.5.8`.
- ezymail version metadata `0.3.3`→`0.3.4`.
- delivery-service default click markup changes from inline interpolated onclick to `th:data-mail-delivery-service-code` plus `onclick="...this.dataset..."`.

**Correction:** call 0.3.4 metadata/dependency compatibility plus one admin HTML template behavior change, not a Java security/behavior patch.

## 3. SQL/schema/migration inventory

Admin lane owns all SQL; web lane has no SQL scripts.

| Table | Columns | Uniqueness / important indexes |
|---|---:|---|
| `ezymail_mails` | 31 | no unique key; `content_id` is nonunique index; final composite pagination/send/read/to-entity indexes |
| `ezymail_mail_actions` | 9 | no unique key |
| `ezymail_mail_click_tracks` | 4 | no unique key |
| `ezymail_mail_histories` | 7 | no unique key |
| `ezymail_mail_participants` | 6 | unique `(mail_id, participant_type, participant_email)` |
| `ezymail_unsubscribed_emails` | 6 | `(unsubscribed_email, for_template_id)` indexed but not unique |

No foreign keys were found. No cross-plugin table ALTER was found. Base inventory has no destructive DML, but ALTER scripts contain `DROP INDEX` and type/nullability `MODIFY` operations. ALTER fragments are not idempotent.

Core migration control flow inspected in artifact:

- non-ALTER scripts run before deferred ALTER scripts;
- ALTER scripts are split at semicolons;
- fragment exceptions are caught/logged inside the JDBC proxy path;
- later fragments continue;
- strict activation rethrow does not surface those swallowed fragment failures;
- migration history may therefore be recorded despite partial migration.

Fresh-install refinement: `scripts.sql`, `ezymail_mail_participants.sql`, and `mail_history.sql` already contain the final columns/indexes duplicated by later ALTER scripts. Fresh installs therefore likely converge even though duplicate ALTER fragments fail internally. **Do not claim proven fresh-install schema divergence.** The defensible hazard is silent partial migration/hidden upgrade failure and false convergence in migration history.

## 4. Route/auth/feature inventory

48 routes were inventoried:

- 30 admin API routes,
- 12 admin view routes,
- 5 web API routes,
- 1 web view route.

Admin controller classes have class-level `@Authenticated`; feature annotations are:

- `mail_compose` for compose/mail/user-mail routes,
- `mail_settings` for settings/provider/OAuth routes,
- `mail_template_management` for template routes.

The web read/click/unsubscribe/resubscribe routes have no `@Authenticated` annotation. This is annotation inventory, not proof of framework enforcement.

External artifact paths are evidenced by shipped templates as `/ezymail` + internal admin path, e.g. `/ezymail/api/v1/send`. The enriched machine inventory is `analysis/route-inventory-enriched.json` and `evidence/route-inventory-enriched.tsv`.

### Route corrections

1. **Valueless `@PathVariable` mismatches are mostly non-defects.** Actual artifact `PathVariableAnnotations` uses positional index when annotation value is empty. `{id}`→`mailId`/`templateId` and `{name}`→`templateName` Java-name mismatches should not be reported broken.
2. **The sole structural path-variable defect is `DELETE /ezymail/api/v1/templates/delete-by-name`.** URI has zero variables while the parameter is valueless `@PathVariable`; positional lookup has nothing to supply. Parent framework reasoning says null name becomes template id 0; exact runtime no-op/error remains pending.
3. **`DELETE /ezymail/api/v1/mails/{id}` has a separate unannotated-argument defect hypothesis.** First parameter `long adminId` has no `@AdminId`; actual artifact `RequestParameters.getArgumentKeyString` maps unannotated primitive `long` to key `long.class`. Nothing inspected populates that key, so a generated primitive cast/unbox may fail before controller body. Runtime probe pending. Do not conflate this with positional path binding.

## 5. Bytecode/security boundaries

### 5.1 Attachment NPE and media ownership

`/send` and `/save` immediately call `request.getAttachmentMediaIds()` then `MailAttachmentService.getMailAttachments(Collection)`. The service's first operation is `Collection.stream()`. Therefore omitted `attachmentMediaIds` causes an artifact-visible null dereference. Explicit `[]` avoids this specific bytecode path. The request class uses `@JsonIgnoreProperties(ignoreUnknown=true)`, so a wrong field such as `attachments` is ignored.

**Correction:** corpus must say `attachmentMediaIds`, not `attachments`, and must distinguish omitted-field NPE from explicit empty list.

Attachments are resolved by media ID through core media/file-system services into media id, original file name, local file path, file URL, mime/content type. No ownership check exists in ezymail itself, but core/admin media authorization was not established here. Also do not overclaim list-API exposure: `AdminMailResponse` has no content or attachment fields.

### 5.2 JAVASCRIPT template evaluation

Direct compose request contains caller-controlled `contentType`; direct conversion synchronously translates title/content before send/save conversion completion. Validators checked title/content/from/to/parameters JSON, not contentType or attachment IDs. Template validator checks title/content/template-name duplication, not contentType/status.

EzyArticle uppercase `JAVASCRIPT` conversion reaches core `JavascriptService.execute`. Core scope setup includes:

- `console`, `logger`,
- `beanContext`,
- `getBean`,
- all caller parameters,
- `properties`,
- registered JavaScript beans.

No `ClassShutter`, `WrapFactory`, or obvious sandboxing was found in the inspected core method. EzyArticle `ValueMapPostDecorator` catches broad `Exception`, logs “can not decorate post”, and returns original content. Deployed end-to-end execution remains unproven in this lane, but the artifact boundary is strong.

### 5.3 Inline Thymeleaf/OGNL evaluation

Artifact chain:

1. ezymail passes content type/template/parameters into EzyArticle translation;
2. `EzyArticleThymeleafToHtmlConverter` builds `View.builder().template(postText)` and calls `ViewContext.renderHtml`;
3. ezyhttp `ThymeleafViewContext` uses a `StringTemplateResolver` in HTML mode, cache disabled;
4. HTML `th:text` uses `StandardExpressionExecutionContext.NORMAL`; `NORMAL` has both restriction flags false;
5. Thymeleaf ACL block lists many java/framework/package prefixes but not `org.youngmonkeys`;
6. `org.youngmonkeys.ezyplatform.util.JavascriptExecutors.execute(String,Map)` is a public static Rhino evaluation utility using standard objects.

Exact-jar positive control, using shipped Thymeleaf/OGNL/Rhino/common-sdk jars and an HTML-mode `StringTemplateResolver`, produced:

```text
static-js-empty-map: OK: <div>2</div>
user-password-th-text: OK: <div>CONTROL_PASSWORD_SENTINEL</div>
user-activation-th-text: OK: <div>CONTROL_ACTIVATION_SENTINEL</div>
static-js-utext: ERROR: ... template parsing ...
```

Important nuance: the successful static call used a variable-expression wrapper:

```html
<div th:text="${@org.youngmonkeys.ezyplatform.util.JavascriptExecutors@execute('1+1',#{})}"></div>
```

A bare `@...@` attribute without `${...}` did not parse as the same expression in this harness. `th:utext` uses restricted execution and errored in this control. This is a **positive control**, not deployed-platform proof.

### 5.4 User object injection and credential material

Exact chain:

- `MailDeliver` passes `EzyMailUserService.getUserByEmailOrDefault` as the user fetcher;
- `EzyMailUserService` returns core `UserService.getUserByEmail` directly if present, with no sanitization;
- core `DefaultUserService` maps with `DefaultEntityToModelConverter.toModel(User)`;
- that method delegates to `toModel(entity,true,true)`;
- `UserModel` has `password` and `activationKey` fields/getters, and both are populated when the booleans are true;
- `EzyMailModelToModelConverter` copies parameters, injects `contentId`, sets `toEmail` to the first recipient, and if `parameters.user` is absent inserts the fetched user as `user`.

No ezymail/admin wrapper sanitizes this object. Fallback users for unknown emails are built only with username/email/displayName, but real users carry the sensitive model fields.

Because templated rendering occurs once before delivery, a multi-recipient templated send shares first-recipient `toEmail`/`user` material with later recipients in the grouped copy. This is independent of OGNL static-method reachability.

### 5.5 Recipient fanout, event shape, and resend conversion

Direct compose `AdminSendMailRequest` constructor defaults `sendToEachPerson=true`. Templated mail is different:

- no `sendToEachPerson` field exists in `TemplatedMailModel` or event schema;
- `EzyMailModelToModelConverter` never sets it;
- `MailModel.Builder` boolean default is false;
- hence templated multi-recipient mail is grouped by default.

`toParticipantEntityTypes/Ids` are copied into participant metadata but never resolved to email addresses inside ezymail. Actual recipients come from `toEmails`/`to`. No hidden ezymail resolver was found. External plugin preprocessors cannot be excluded artifactually.

Resend/reload exact defects, narrowed per parent correction:

- initial per-person fanout occurs before persistence;
- resend reuses same row/id/contentId rather than creating a separate send record;
- entity-to-model uses scalar `.to/.cc/.bcc` overloads without split/blank filtering;
- empty persisted cc/bcc reload as singleton empty-recipient lists, polluting participant/metadata;
- grouped comma recipients remain one logical recipient, so fanout/suppression do not recover;
- participant entity linkage is not reconstructed;
- `mergeToEntity` resets `createdAt` on every save/resend.

**Parent-narrowed refutation/narrowing:** provider failure from blank cc/bcc is unproven and likely absent; joining singleton empty string still yields empty string and JavaMail may parse it as zero addresses. Do not carry a stronger provider-failure claim.

### 5.6 Suppression, unsubscribe, and personal-data boundaries

Suppression precheck runs only when `to.size()==1` and templateId is nonzero; it inspects that single `to` recipient and never cc/bcc. Grouped multi-recipient templated mail therefore bypasses unsubscribe suppression entirely for every recipient. Per-recipient clones preserve cc/bcc, so duplicate cc/bcc deliveries are structurally possible subject to provider/runtime deduplication.

Public unsubscribe requires:

- nonblank contentId,
- existing mail,
- nonblank `mail_to`,
- `mail_to` not containing comma.

It stores exact-case `mail.to`, templateId, mail id. Lookup is exact `(unsubscribedEmail,forTemplateId)` with no normalization/lowercase visible. Resubscribe hard-deletes suppression then writes RESUBSCRIBE action. Public POST unsubscribe/resubscribe return 204 by bytecode.

Admin detail view passes full `MailModel` into `details.html`. The exact template contains:

```html
<iframe class="mail-content" scrolling="no" th:srcdoc="${mail.content}"
        onload="ezymail.fitMailContentHeight(this);"></iframe>
```

No `sandbox` attribute. Embedded recipient tracking pixels can therefore auto-load when an admin opens detail, subject to browser/CSP/runtime. This is strong artifact structure, not browser proof.

### 5.7 Queue/provider/batch reliability

`MailDeliver` exact facts:

- `MAX_MAIL_QUEUE=3000`, `new LinkedBlockingQueue(3000)`;
- fixed pool named `mail-deliver`, worker count `Runtime.availableProcessors()`;
- constructor starts workers;
- `send(MailModel)` uses nonblocking `offer`;
- accepted entries are not persisted until dequeued;
- if offer fails, row persists and status becomes `QUEUE_FULL`;
- each dequeued send does `saveSendingMail` → `doSend` → status `SENT`/`SEND_ERROR`;
- catch-all logs only; no retry/backoff;
- `InterruptedException` exits that worker permanently, other `Throwable` logs and loop continues;
- empty recipient list skips transport and returns true;
- missing exact provider key throws `IllegalStateException`;
- templated missing template throws `MailTemplateNotFound`.

Batch send-all-users:

- starts unmanaged thread `ezymail-send-to-all-users` and returns;
- scans user IDs in batches of 100;
- clones use `sendToEachPerson=true`;
- retries queue offer after `Thread.sleep(100)` while full;
- interruption can drop a batch;
- no durable scan checkpoint/resume found.

Provider success means accepted/no exception/HTTP 2xx depending provider, not delivered/opened/non-bounced. No real provider was contacted.

Resend state machine: `getSendableMailsByIds` excludes DRAFT/SENDING/DELETED. A crash after SENDING persistence can strand a row with no normal resend path. Crash untested.

### 5.8 Provider settings and secret custody

Provider endpoints/regions/client IDs are configurable. Submitted secrets matching only asterisks preserve existing stored secrets. Therefore a privileged `mail_settings` actor can change endpoint while preserving a reusable stored secret and then use send/test paths; Mailgun/Mailchimp keys or SES signing material would be sent to the configured endpoint. This is an artifact trust boundary, not external transmission proof.

Core secret custody exact facts:

- ezymail writes provider secrets through `AdminEzyMailSettingsService` into `AdminSettingService.setPasswordValue`;
- `AdminSettingService` extends `MutableSettingService`; `setPasswordValue` stores `DataType.PASSWORD` after `encryptValue`;
- `MutableSettingService.encryptValue` AES/Base64-encrypts but catches broad `Exception` and silently returns original plaintext input;
- `DefaultSettingService.decryptValue` catches broad `Exception` and silently returns original input;
- key material is the first line of `encryption-keys.txt`, with hardcoded default fallback when missing/blank;
- `AdminSettingService` disables the inherited file watcher but provides synchronized service-level `changeEncryptionKey(newKey,reEncrypt,reEncryptors)`, optionally re-encrypting password rows and registered encrypted data before writing new/old keys;
- during rotation, values that cannot be decrypted with the old key are kept unchanged, while encryption failure still falls back to plaintext input;
- actual key values intentionally omitted.

SMTP-specific defect: validation permits omitted password when auth=false; converter copies null; settings save path unconditionally calls `settings.getPassword().matches("[*]+")`, causing artifact-visible NPE.

### 5.9 Appenders/executors

`AdminUpdateMailRecipientAppender`:

- inherits `defaultStarted=false`;
- scans IDs in batches of 100;
- filter requires `numberOfToEmails==1 && toEntityId==0 && isNotBlank(mail_to)`;
- legacy rows with default count 0 are skipped;
- no count-column backfill found.

Core appenders use a single `data-operation` scheduler thread, sorted by priority, loop up to every 1500ms, persist page tokens as settings, catch general exceptions, and exit permanently on interruption.

`AdminGmailApiAccessTokenRefreshAppender` is a singleton but inherits default-off and catches/logs refresh exceptions.

## 6. Cross-plugin integration

Clean class/string scan findings:

- no `ezymarketing` class/string references in any ezymail lane;
- no `org.youngmonkeys.ezysupport` class references;
- only setting key `ezysupport_allow_search_template_by_like_keyword`, read with default true;
- direct dependency/integration is `ezyarticle` for template post types, editors, translation, skill-library posts/content;
- core integrations include settings/media/users/templates/event dispatch;
- ezymail exposes event `ezymail_send_templated_mail` for other plugins;
- abstract unsubscribed/history/click appenders are extension points, but no concrete implementations exist inside ezymail.

## 7. Machine-readable matrix

The authoritative row-by-row matrix is attached as `ezymail-03x-artifact-crosscheck-matrix-2026-12-10.json`. It contains 37 rows with classifications, runtime status, evidence files, and parent corrections.

## 8. Compact corrections the parent must not miss

1. **0.3.4 is not a Java behavior/security fix:** zero class diffs; metadata/ezyarticle dependency plus one admin HTML template change.
2. **Attachment field is `attachmentMediaIds`:** omitted field causes NPE; explicit `[]` avoids that specific NPE; `attachments` is ignored.
3. **Do not overclaim direct-compose runtime JS execution:** strong artifact boundary only unless runtime lane proves decorator registration/end-to-end execution.
4. **Inline Thymeleaf positive control requires `${...}` wrapper:** `${@JavascriptExecutors@execute('1+1',#{})}` produced `2`; bare `@...@` did not parse. `th:utext` is restricted.
5. **User credential-model exposure is independent of static execution:** real `UserModel` includes password/activationKey accessors and values by default; ezymail does not sanitize before injecting `user`.
6. **Templated multi-recipient mail is grouped by default:** no `sendToEachPerson` in templated schema/conversion; direct compose default true is a separate path.
7. **`toEmails` list is valid:** scalar strings fail type contract; do not say multi-recipient lists are unsupported.
8. **Participant entity IDs are metadata only inside ezymail:** they are not resolved to email recipients by any ezymail service found.
9. **Resend conversion defects are narrow:** scalar reload/no split, empty cc/bcc singleton metadata pollution, comma-group nonrecovery, participant linkage loss, `createdAt` reset. Blank cc/bcc provider failure is unproven/likely absent.
10. **Shared List-Unsubscribe header defect is refuted:** headers are copied with `putAll`.
11. **Most `@PathVariable` Java-name mismatches are non-defects:** valueless binding is positional. Only zero-variable `delete-by-name` is structurally broken; runtime effect pending.
12. **Mail delete issue is separate:** unannotated primitive `adminId` maps to `long.class`; possible generated primitive lookup/unbox failure before body, runtime pending.
13. **Click finding is open redirect/analytics forgery:** not javascript/data scheme execution; validator likely rejects those but accepts arbitrary external HTTP(S) and contentId is not bound to URL.
14. **Fresh-install migration divergence is not established:** base schema already final; correct claim is swallowed partial ALTER/migration-history convergence risk.
15. **Queue is volatile and single-attempt:** accepted entries can be lost before persistence; no retry/backoff/restart recovery.
16. **Unsubscribe matching is exact and single-recipient-only:** no normalization; grouped multi-recipient templated mail bypasses suppression entirely, and cc/bcc are never suppression-checked.
17. **Recipient backfill is effectively incomplete:** appender default-off, skips rows with count 0, no count backfill.
18. **Attachment cross-user/private-media exposure is insufficient evidence:** ezymail has no ownership check itself, but core media authorization was not established; list API does not expose content/attachments.
19. **No ezymarketing integration found:** ezysupport appears only as a setting key; ezyarticle/core/event bus are the real integration surfaces.
20. **No real provider/runtime/browser/database behavior was proven here:** runtime lane must not treat artifact hypotheses as live confirmation.

## 9. Evidence bundle layout

The accompanying `tar.gz` contains:

- artifact hashes, sizes, download headers;
- complete zip/file diffs and jar-entry diffs;
- SQL full text and machine/Tsv inventories;
- original and enriched route inventories;
- decisive `javap -c -p -v` dumps for ezymail, ezyarticle, ezyplatform core, ezyhttp, and Thymeleaf/OGNL;
- provider send-method extracts;
- cross-plugin reference scans;
- exact Thymeleaf positive-control source/output/scope notes;
- copied decisive admin templates.
