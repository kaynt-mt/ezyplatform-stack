# Ezysupport 0.6.4 deep dive — artifact, runtime, host-control and integration boundaries

Date: 2026-12-10  
Scope: free `ezysupport` 0.6.3 → 0.6.4 artifacts, sandbox runtime on EzyPlatform 1.6.x, migrations, security, privacy and integration contracts.  
Evidence discipline: artifact/bytecode claims remain artifact-only unless a runtime row says otherwise. **No independent lane evidence exists**: both independent child lanes failed `out_of_quota`, so all decisive claims below are parent artifact inspection plus parent isolated-runtime evidence. Runtime probes used benign arithmetic/canary fixtures only in the disposable sandbox; fixtures were removed afterward.

## Verdict

Ezysupport is not merely a support/content plugin. It is a **host-control-plane, site-identity, template/i18n and public-contact orchestration plugin** with exactly three own tables but broad control over host nginx/certbot/systemd/timezone, core settings, templates, ezyarticle content and ezymail messages.

0.6.4 is a very narrow security-maintenance release for password metadata plus one admin-list encoding fix. It does **not** close the host-control-plane hazards. Most importantly, the password-metadata UI fix is incomplete: ciphertext is still returned to and shown in the admin metadata UI, and saving the edit form unchanged re-encrypts that ciphertext. Runtime evidence shows ciphertext length doubling, which means the original secret becomes unrecoverable through normal decryption semantics.

Production posture: **unsafe to expose broadly**. Ezysupport can be operated safely only with a small trusted admin set, explicit host-isolation assumptions, complete-settings writes, protected/metered contact intake, and compensating validation/patching around domain names, nginx paths, certbot input and contact content.

## Exact release delta

Artifacts:

- `ezysupport-0.6.3.zip`: sha256 `c7d40e5b0193ae627271b3b692a2744868fc5466b2f1ea672908193f13638c14`, size 861,752 bytes.
- `ezysupport-0.6.4.zip`: sha256 `7027e47dcd2dfa9a8b064dae1c2e89b14d58fa7cc89c101219284b75e43ba22d`, size 863,949 bytes.

Class/resource comparison:

- Web plugin and web SDK: **zero behavioral class diffs** apart from Maven metadata.
- Admin SDK: `org/youngmonkeys/ezysupport/service/DomainSettingMetaService.class` modified.
- Admin plugin: `AdminDomainSettingMetaReEncryptor` and `AdminEzySupportDataMetaRepository` added.
- Admin resources: exactly one template diff, `templates/ezysupport/domain-settings/meta-list.html`.
- SQL scripts: no 0.6.3→0.6.4 SQL diff.

The 0.6.4 service bytecode now:

1. treats `PASSWORD` metadata specially;
2. leaves the existing encrypted value unchanged when the submitted value consists only of `*` characters;
3. clears the value when blank;
4. encrypts any other nonblank value before saving;
5. decrypts values in service getters.

`AdminDomainSettingMetaReEncryptor` scans `ezysupport_domain_settings` DataMeta rows in pages of 100 and re-encrypts nonblank `PASSWORD` values. This is a real key-rotation migration mechanism, but it is batch-oriented and does not solve plaintext fallback or ciphertext-confusion semantics by itself.

The template diff correctly HTML-escapes metadata keys/values in the list and fixes incorrect closing `</button>` tags. It still prints `metaTextValue` directly in the API/UI data model after escaping; escaping prevents markup execution but does not hide ciphertext.

## Route and permission inventory

Corrected bytecode route count:

- **93 admin API method+URI routes** across API controllers.
- **42 admin view routes**.
- **11 web API routes**.
- **12 web view routes**.
- Total: 158 method+URI annotations. The older “93 admin API routes” claim remains correct when scoped exactly to API controllers; it must not be read as total controller annotations.

Important feature/role mapping:

| Feature | Surface | Boundary consequence |
|---|---|---|
| `devops` | nginx, certbot, load balancing, crontab/auto-restart | host shell/file/process control plane |
| `domain_management` | domain settings and metadata | indirect host-file deletion and secret metadata control |
| `support_settings` | settings, web APIs, indexed data, captcha, timezone, SSL and admin-code settings | settings plus host/system mutation and admin-active-content control |
| `template_management` | shared content templates | active-content/mail/rendering control |
| `message_management` | admin/web runtime i18n | persistent UI-content mutation |
| `social_network_management` | social network rows and credentials | public-link and credential configuration |
| `contact_us_management` | contact-us inbox | PII/mail-content access |
| `contact_method_management` | contact methods | public contact links |
| `faq_management`, `recruitment_management`, `post_management` | support content | content management boundaries |

Runtime positive control: after temporarily removing all role rows from the sandbox admin, both `/ezysupport/api/v1/nginx/check` and `/ezysupport/api/v1/social-networks` returned `403 {"permission":"denied"}`; restoring `super_admin` restored access. This proves feature enforcement exists, but `super_admin` bypasses the individual feature distinction. There is no granular host-control-only role: host-control routes are carried by the immutable `devops` special-admin feature/role family.

## High-risk runtime findings

### 1. Certbot command injection remains runtime-confirmed in 0.6.4

`runCertbotInstall` bytecode concatenates the route domain directly into a shell command:

```text
bash -lc "certbot --nginx -d" + domain + " -m" + email + " --agree-tos --no-eff-email --redirect --non-interactive 2>&1"
```

Runtime probe:

```text
POST /ezysupport/api/v1/certbot/x%3Becho%20%24((1337*3))%3B%23/ssl
→ 400
{"setSSL":"error","message":"4011\n"}
```

`4011` is `1337*3`; shell evaluation reached the command. The probe used arithmetic only and no destructive payload. The route is `devops`-scoped, so this is not an unauthenticated exploit, but it converts a domain parameter into shell syntax even before certbot domain validation. A `devops` operator already holds host-control power by design; the defect matters because the input boundary is unvalidated, error output leaks command execution details, and automation may treat `domain` as data rather than shell code.

### 2. Nginx domain paths are filesystem paths, not safe filenames

`AdminNginxService` constructs paths as:

```java
Paths.get(getNginxDirectoryPath(), "sites-enabled", domain)
```

for read, write and delete. There is no normalization or rejection of `..`.

Runtime canary proof with `ezysupport_nginx_directory_path=/tmp/ezynginx-test`:

```text
GET /ezysupport/api/v1/nginx/%2E%2E%2Fcanary/configuration
→ 200
EZYSUPPORT-CANARY
```

Thus encoded traversal reads files below the configured nginx root. Artifact bytecode shows write and delete use the same primitive. The write path also executes `nginx -t` and restores previous contents when validation fails, but this does not transform the API into a safe file API: the privileged actor can choose paths outside `sites-enabled` lexically.

### 3. `domain_management` can delete host files through domain deletion

`AdminDomainSettingValidator` checks only blank fields and duplicates; it does not validate domain syntax. On delete, `AdminDomainSettingEventHandler` handles `ezysupport_domain_setting_deleted` by calling `deleteNginxConfigByDomain(domainName)`.

Runtime chain:

1. created domain setting with `domainName="../delete-canary"` — accepted;
2. created harmless canary `/tmp/ezynginx-test/delete-canary`;
3. `DELETE /ezysupport/api/v1/domain-settings/2` → `204`;
4. the canary file was deleted.

This is a critical confused-deputy boundary: `domain_management` is separate from `devops`, yet a domain-management actor can indirectly delete files below the configured nginx directory by controlling the stored `domainName`. It is not just self-contained host-control machinery; it crosses a permission boundary.

### 4. Password metadata encryption works, but the 0.6.4 UI workflow corrupts secrets

Runtime matrix on a benign fixture:

| Submitted value | HTTP | Stored result |
|---|---:|---|
| `CorrectHorse123` | 204 | encrypted ciphertext stored |
| `********` | 204 | ciphertext unchanged |
| empty string | 204 | ciphertext cleared |
| `SecondSecret456` | 204 | new ciphertext stored |

Those parts of the 0.6.4 release behave as intended. However, the admin metadata list API returns encrypted `metaTextValue`; the list displays it escaped, and `edit-metadata.html` prepopulates the edit textarea with `metadata.metaTextValue || metadata.metaValue` — ciphertext first. Saving that unchanged causes the ciphertext itself to be treated as a new plaintext secret and encrypted again.

Runtime proof: resubmitting the visible ciphertext produced a new ciphertext whose length grew from 44 to 88 characters. The exact ciphertext is intentionally not reproduced here. This confirms double encryption. Normal decryption would return the prior ciphertext string, not the original secret. Therefore the release reduces direct plaintext exposure but leaves a ciphertext-confusing UI path that can destroy operational access to the original password.

### 5. Sparse settings PUT is destructive/nontransactional

`ApiSettingsController.settingsPut` fans out ten independent `Reactive` operations. Boolean primitives default false and nullable sets/strings remain null when omitted. Runtime one-field probe (`PUT {"enableContactUs":true}` to `/ezysupport/api/v1/settings`):

```text
PUT /ezysupport/api/v1/settings
{"enableContactUs":true}
→ 500 {"error":"org.youngmonkeys.ezyplatform.rx.RxException"}
```

Despite the 500, rows were written for `enableContactUs`, `enableContactUsResponseMail=false`, `searchTemplateByLikeOperation=false`, and an empty recruitment editor value before failure. This is a replacement-style full-form contract, not PATCH. Sparse automation can silently disable contact response mail and reset operational settings. Full backups and complete form bodies are mandatory.

### 6. Public contact-us accepts active HTML and stores spoofable mail-shaped PII

`POST /api/v1/contact-us` is public when `enableContactUs` is true. Validator limits lengths and rejects literal `<script>`/iframe plus malformed tag balance, but it does not remove event-handler HTML. Runtime anonymous probe:

```json
{"contactUsMessage":"<img src=\"x\" onerror=\"window.ezysupportProbe=1\"> benign"}
```

returned `204`. The row was stored in `ezymail_mails` with:

- `mail_from=probe@example.invalid` (sender-controlled),
- `mail_from_name=Probe User`,
- exact active HTML in `mail_content`,
- `status=SENT`,
- `mail_type=CONTACT_US`.

No supporter notification was sent in this fixture because no supporter emails were configured. The `SENT` state means “stored as a contact message”, not evidence of successful delivery.

Spam protection is an optional `ezysupport_check_contact_us_spam` system event; exceptions are caught and treated as not spam. Captcha is also opt-in: the interceptor checks configured protected APIs, but blank or missing captcha service configuration returns without verification. Therefore the default/unconfigured posture is anonymous unthrottled intake except for validation and any external edge controls. When supporter mail is configured, the same input can drive outbound notification mail through ezymail.

### 7. Social/contact URL validation is intentionally minimal

`AdminSocialNetworkValidator` validates only required fields and duplicate names. It does not validate URL schemes, enum vocabularies, platform types or statuses. Runtime probe persisted:

```text
profile_url=javascript:window.ezysupportSocial=1
share_url=javascript:window.ezysupportShare=1
status=ACTIVE
```

Whether these links execute publicly depends on theme/page rendering; the sandbox ezyblog pages did not render the fixture, so public execution is **not runtime-proven**. The safe conclusion is narrower: privileged social/contact configuration can persist scheme-dangerous links verbatim, and any theme that renders them as anchors inherits the risk.

### 8. Host/system mutation is broader than nginx/certbot

Artifact bytecode confirms additional control-plane effects:

- nginx install/check/reload execute host shell commands;
- auto-restart installs systemd units and generated shell watchdog scripts with `User=root`, then runs systemctl actions;
- timezone settings use `timedatectl` shell commands under `support_settings`; timezone values are checked against the platform timezone list and quotes are escaped, so this is host mutation but not an obvious injection primitive;
- socket SSL settings read/write certificate locations and trigger reload behavior;
- admin additional head/foot settings intentionally inject operator-controlled code into the admin UI.

These are not accidental features. The operational mistake would be treating `support_settings`, `domain_management`, template editing or message editing as low-risk content roles. They are trusted-infrastructure roles.

## Runtime/artifact correction: app-secret fetch

`POST /social-networks/{id}/app-secret/fetch` does **not** fetch a secret from a social platform. It validates the caller’s password with `AdminAuthenticationValidator` and returns the already stored app secret. This is still sensitive credential disclosure, but it is local reauthorization-gated retrieval, not outbound OAuth/platform integration evidence.

## Migration evidence

Ezysupport owns exactly three tables in the fresh sandbox:

```text
ezysupport_contact_methods     11 columns
ezysupport_domain_settings     17 columns
ezysupport_social_networks     20 columns
total                          48 columns
```

No cross-plugin DDL was found in 0.6.4 scripts. The migration chain nevertheless converges noisily: repeated duplicate-column/index and missing-index errors appear in fresh-boot logs, especially in `alter-tables-1.sql` and overlapping social-network alter scripts. The errors observed are repetitive/noisy rather than destructive table drops, but they complicate upgrade-log triage and can hide real failures.

No destructive data-dropping migration was observed for ezysupport itself.

## Integration boundaries

- `ezysupport_check_contact_us_spam` is an optional inbound spam-classification hook. Missing/erroring handlers fail open.
- `ezysupport_domain_setting_deleted` is an internal trusted-server event that causes host nginx config deletion. It must never be exposed to untrusted system-event callers.
- Index appenders exist for contact methods, content templates and domain settings. Page-token settings appeared in the sandbox when indexing ran; they are default-off style operational state and must be monitored like other appenders.
- Ezysupport depends on ezyarticle and ezymail; contact submissions are ezymail rows, while FAQs/recruitment/help content use ezyarticle-backed content and templates.
- Runtime i18n message editing mutates core setting objects rather than owning plugin tables.
- Shared template management can affect mail/rendering behavior outside ezysupport; template changes are cross-plugin active-content changes.

## Privacy and data-protection boundaries

- Contact-us stores sender name/email/phone/message and arbitrary accepted metadata into ezymail/DataMeta. There is no observed retention or erasure workflow.
- Password metadata is encrypted at rest, but ciphertext is exposed to authorized metadata viewers and can be corrupted by the edit form. Key rotation exists only as a batch re-encryptor; plaintext fallback and partial rotation failure semantics remain unresolved.
- Social app secrets are retrievable after password reauthorization. This is intentional credential access, so audit/logging and role scoping are essential.
- Public contact intake can be abused for spam, mailbox flooding and stored active content unless captcha/spam/rate-limit controls are configured and verified.
- nginx/certbot error responses may include host command output and paths.

## What remains unresolved

1. Exact outside-root reach of nginx traversal beyond files under the configured nginx directory and application-visible filesystem permissions; no destructive test was run.
2. Whether nginx write traversal can create persistent controlled content before failed validation/rollback in all filesystem states.
3. Whether encrypted metadata plaintext fallback rows from pre-0.6.4 versions remain decryptable or are mishandled during rotation.
4. Whether all themes escape/sanitize social/contact URLs; no public execution was proven in the sandbox theme.
5. Exact captcha protected-API normalization semantics and proof-of-work/replay resistance.
6. Whether contact-us can be abused to send attacker-controlled outbound content once supporter emails are configured; artifact chain exists, but no real outbound provider was used.
7. Exact lifecycle/atomicity of index appender page-token updates under failure.
8. Container-awareness: the plugin does not appear to detect or warn when host-control routes run inside Docker, but no exhaustive negative proof was performed.

## Immediate operational recommendations

1. Treat ezysupport as host-control-plane infrastructure. Network-restrict admin access and minimize `devops`, `domain_management`, `support_settings`, template and message roles.
2. Until patched, block or proxy-deny certbot/nginx host-control routes in deployments that do not intentionally manage the host through EzyPlatform.
3. Validate and canonicalize domain names before allowing domain create/update/delete; reject `/`, `\`, `..`, whitespace and shell metacharacters.
4. Do not edit PASSWORD metadata through the current admin UI unless the ciphertext/double-encryption defect is fixed; rotate any secret potentially resubmitted through the edit modal.
5. Never sparse-PUT settings. Snapshot `ezy_settings`, submit complete forms and verify afterward.
6. Configure and runtime-verify captcha plus spam handling before enabling public contact-us; add edge rate limits and PII retention/erasure procedures.
7. Treat contact message content as active HTML in downstream admin/mail renderers. Sanitize before display or patch upstream.
8. Validate social/contact URLs as `http/https/mailto/tel` as appropriate before persistence and again at rendering.
9. Monitor migration logs for real failures because routine duplicate-index noise is expected.
10. Preserve database and config snapshots before upgrades, especially before password metadata re-encryption.
