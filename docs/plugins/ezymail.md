# ezymail

Outbound mail composition, templating, queueing, delivery-provider abstraction, mail logging, open/click tracking and per-template suppression/unsubscribe.

- **Marketplace version analyzed:** `0.3.4` on core `1.6.3` · artifact sha256 `af8ddaa038da9bafce8941f8bf4f1f5fc1c4727c27b1ea35af3520a86f290e8d`.
- **Evidence status:** artifact + bounded isolated-runtime cross-check, 2026-12-10. Detailed evidence: [../research/ezymail-deep-dive-2026-12-10.md](../research/ezymail-deep-dive-2026-12-10.md).

> **Production posture:** unsafe for production-like mail use without strict role separation and compensating controls. `mail_compose` and `mail_template_management` are server-side code-execution-equivalent because both `JAVASCRIPT` and correctly written THYMELEAF expressions execute server-side; template parameters can expose the first recipient's password/activation-key properties; suppression and delivery accounting are mode-dependent; and the queue is not durable.

## What it is

Ezymail is the platform's central outbound-mail layer, not merely SMTP settings. It provides:

- seven delivery-service families including the blackhole `SANDBOX`: SMTP, Gmail API, Mailgun, Mailchimp/Mandrill, Microsoft Graph, AWS Simple Email Service and Sandbox;
- direct compose `/send` and `/save`, mass-send-to-all-users, resend, spam marking and per-user mail history;
- core content-template-backed mail templates plus ezyarticle content-type decorators;
- provider settings, default sender/default service, provider test-send and Gmail OAuth flow;
- full rendered-mail persistence, participant rows, status histories, actions, open-pixel and click tracking;
- exact `(email,templateId)` unsubscribe/resubscribe suppression;
- attachments resolved from core media ids.

Exact annotation inventory: **30 admin API routes + 12 admin view routes + 5 web API routes + 1 web view route**. Admin API authorization is grouped into only three broad features: `mail_compose`, `mail_template_management` and `mail_settings`. Runtime positive control: missing/bogus admin bearer tokens are rejected with 401.

## Critical security boundaries

| Boundary | Current verdict |
|---|---|
| `JAVASCRIPT` content | **Critical.** Runtime confirms benign arithmetic/string scripts execute server-side in direct compose `/save` and `/send`; invalid JavaScript persists raw. This is core Rhino execution, not browser JavaScript. Core exposes beans/properties by design. Broader host/file/network access was intentionally not tested |
| `THYMELEAF` content | **Critical.** Runtime confirms correctly wrapped OGNL static calls execute: `OS.currentType()` -> `LINUX` and arithmetic-only `JavascriptExecutors.execute('1+1',#{})` -> `2`. This is an indirect route back into Rhino even when authors never select `JAVASCRIPT`. Bare malformed probes stayed raw; broader classes remain untested |
| Sensitive template user object | **Critical.** Canary-only runtime proof shows fixture-user `user.password` and `user.activationKey` properties are nonempty/length-accessible. Literal values were never rendered. Unknown recipients receive a default minimal user object, so NULL controls do not mean real users are safe. Render-once semantics can expose the first recipient's data in shared mail or the broad mail log |
| Render-once fanout | **High.** Direct and templated conversion render once using the first recipient before fanout. Bulk recipients do not receive per-recipient rendering. Ezymarketing avoids this by invoking one templated send per user |
| Provider secret/endpoint trust | **Critical/high artifact boundary.** Masked-password UI and PASSWORD storage are real, but endpoints/hosts are mutable and masked placeholders preserve existing secrets. A privileged actor can preserve a secret while redirecting provider traffic; test-send then transmits credential material. Safe local capture was not demonstrated, so exploit detail remains artifact-inferred |
| Media attachments | **High/unresolved authorization boundary.** Ezymail resolves arbitrary media ids with no ownership check in ezymail itself; whether core/admin media authorization prevents cross-user/private-media access is unresolved. Invalid ids are silently dropped. Files are mutable paths rather than immutable snapshots, so resend can send changed bytes or fail after deletion |
| Admin stored HTML execution | **High.** The admin detail page renders stored mail HTML in an unsandboxed iframe/srcdoc. Browser runtime loaded a benign local pixel and changed the recipient row to `READ`; merely auditing a mail can contaminate analytics |

Treat all three mail admin features as high privilege. There is no read-only mail-audit role, no separate mass-send approval and no separate permission for attaching existing media.

## Corrected direct-compose contract

Required business fields are still `mailFrom`, `mailFromName`, `mailTo`, `mailTitle` and `mailContent`, but the older “direct compose is entirely broken/fail-fast” conclusion is superseded.

Runtime matrix:

| Input | Outcome |
|---|---|
| omitted `attachmentMediaIds` | 500 NPE on `/send` and `/save` |
| `attachmentMediaIds:null` | 500 on `/send` |
| `attachmentMediaIds:[]` | 204 then `SENT` on `/send`; 200 mailId DRAFT on `/save` |
| wrong legacy key `attachments:[]` | ignored; useful only as a wrong-key control |
| invalid ids such as `[999999]` | accepted; silently filtered into empty `attachment_files` |
| no configured provider | `/send` returns 204, then row asynchronously becomes `SEND_ERROR` |

Always send explicit `attachmentMediaIds`, normally `[]` when there are no attachments. The admin browser UI already does this.

Direct `/send` does **not** resolve a template by id/name server-side. It renders the submitted inline title/content. `templateId` is attribution/suppression metadata only. The system-event path is the server-side template-resolution path.

Scalar/comma-separated `mailTo` acceptance is intentional flexible input deserialization (`ListStringDeserializer`), not by itself a validation defect. `mailFromName` length 301 produced a 500 persistence failure rather than a clean 400.

`${contentId}` does work in API direct-compose delivery: runtime `/send` substituted actual per-row UUIDs into content, read/unsubscribe links and `List-Unsubscribe`. `/save` drafts initially keep raw placeholders/null contentId; resend substitutes the new id. UI helper-link exposure is separate.

## System-event templated-mail contract

`ezymail_send_templated_mail` is a trusted internal typed-object contract, not a safe general raw-JSON API. Runtime confirms:

- correct `toEmails` as a list of strings works;
- plain string/object/numeric recipient fields return 204 but asynchronously fail with zero rows;
- numeric/string `templateId` fails asynchronously because the handler expects `Long`;
- `from` expects typed `MailAddressModel`, not string/object JSON;
- `locale` expects typed `Locale`, not a raw string;
- object `parameters` and `metadata` are the safer subset;
- `templateName` is preferable to numeric `templateId` through the bridge;
- recipient entity ids/types are metadata-only. Even valid user entity ids produced `SENT` rows with empty `mail_to` and no TO participant rows — they do not resolve recipients;
- `attachmentFiles` raw strings can be accepted/persisted because of Java type erasure, but that is corrupt metadata, not proof providers can use them.

Use `toEmails` for actual recipients. Do not infer external reachability of this event without whitelist/runtime evidence.

## Queue and delivery semantics

`MailDeliver` is a single-node in-memory `LinkedBlockingQueue` capped at 3000 with `availableProcessors` workers. There is no retry/backoff/bounce layer, spill-to-disk, idempotency key or startup recovery scan.

Important semantics:

- `SENT` means at least one recipient shard was handed to the configured provider without exception. It is not inbox delivery proof;
- per-person partial failure can still collapse into mail-level `SENT`;
- empty-recipient templated sends can persist as `SENT`;
- restart/crash loses queued in-memory items (artifact consequence; organic loss not reproduced);
- controlled `SENDING` rows stayed `SENDING` across restart and manual resend excludes them;
- controlled `SEND_ERROR`/`QUEUE_FULL` rows can be manually resent; already-`SENT` rows can also be resent, causing duplicates;
- resend rewrites `created_at`/`updated_at`, reuses the same mail id/contentId and does not reconstruct original recipient fanout/participant linkage;
- persisted empty cc/bcc reload as singleton empty entries, causing participant/count pollution; no provider failure was directly observed;
- cc/bcc are copied into every per-recipient clone, so they can receive duplicate deliveries;
- provider timeouts are absent in the plugin layer, so a hung provider can consume fixed worker threads.

For transactional mail, use a real durable external provider and monitor `SEND_ERROR`, `SENDING` and `QUEUE_FULL` as queue-health signals. Do not interpret `SENT` as delivery.

## Suppression, unsubscribe and tracking

Suppression rows are exact `(unsubscribed_email,for_template_id)`. No plugin code observed sets `expired_at`, so practical suppression is permanent until resubscribe physically deletes the row. Repeat unsubscribe updates the same row rather than adding a clean audit event; resubscribe writes a `RESUBSCRIBE` action.

Runtime confirms:

- exact-template single-recipient suppression works;
- grouped templated sends bypass suppression;
- grouped comma recipients cannot unsubscribe because unsubscribe requires a single-recipient stored mail;
- template-specific suppression does not transfer to direct templateId `0` mail;
- templateId-0 unsubscribe rows did not suppress the tested grouped/default direct-send path;
- cc/bcc recipients are never suppression-filtered.

Templated multi-recipient sends have no per-person mode. Runtime two-recipient events produce one grouped row, comma-joined `mail_to`, shared contentId and recipient exposure. Copying/changing `templateId` also bypasses exact-template suppression. Do not treat ezymail suppression as a global marketing consent system.

Tracking endpoints are public bearer-capability URLs:

- open tracking returns the same 68-byte PNG for valid, blank, unknown and missing contentIds; only valid ids mutate rows;
- repeated opens rewrite `read_at` and append history; there is no bot/scanner filtering;
- click tracking redirects valid external HTTPS even with blank/unknown/missing contentId, but writes rows only for real contentIds;
- real contentIds accept off-mail URLs, enabling analytics forgery;
- dangerous schemes tested (`javascript:`, `data:`, malformed, file, protocol-relative) redirected to web root; relative and localhost/loopback HTTP forms were accepted;
- click destination URLs are stored verbatim, including any bearer tokens/query secrets. Do not click-track one-time or sensitive tokenized links.

ContentIds are unexpired bearer capabilities for unsubscribe/resubscribe and analytics correlation. Treat tracked links as subscription-state-mutating capability leakage.

## Mass-send audience boundary

`sendToAllUsers` has no status/consent filtering and no portable ordering guarantee. In a controlled 105-user fixture it generated exactly 105 `SENT` rows — 21 each for ACTIVATED, INACTIVATED, ARCHIVED, BLOCKED and DELETED users — and forced per-person rows even when the request had `sendToEachPerson=false`.

This is powerful but dangerous. Audience selection is not proof of eligibility, consent or deliverability.

## Provider and secret custody

Positive controls:

- dummy provider secrets persisted as PASSWORD settings with no exact plaintext occurrence in inspected evidence;
- normal provider UI masks secret fields as twelve stars and masked-placeholder submission preserves existing ciphertext;
- Gmail OAuth state is a UUID compared exactly, cookie is HttpOnly/path-scoped/five-minute and Secure only on secure requests;
- provider service codes are exact/case-sensitive; uppercase `SANDBOX` works while lowercase `sandbox` does not.

Caveats:

- PASSWORD encryption is reversible and deployment/default-key dependent, not one-way protection. A service-level key-rotation mechanism exists, but encryption/decryption failure silently falls back to original input and undecryptable rows remain unchanged during rotation;
- decrypted provider settings are cached in memory;
- Gmail OAuth callback renders the raw refresh token once after successful exchange;
- `set-as-default` writes the path code verbatim without normalizing/validating it;
- SMTP `auth=false` with omitted/null password produces a 500 NPE;
- provider endpoint changes are credential-bearing operations. Rotate credentials if endpoint control is delegated or compromised;
- Mailgun manually serializes multipart filename/mime/header values without visible escaping/vocabulary validation; exploitability remains artifact-only.

## Route defects and lifecycle validation

Runtime confirms:

- `DELETE /templates/delete-by-name` returns 204 but is a silent no-op because the URI has no path variable to bind;
- `DELETE /templates/{id}` works;
- `DELETE /mails/{id}` returns 500 NPE because generated code lacks a populated `@AdminId` input;
- non-vocabulary template statuses (`INACTIVATED`, `BOGUS_STATUS`) still send. `INACTIVATED` is not a valid upstream enum value — only `DRAFT`/`COMPLETED` exist — and valid `DRAFT` behavior remains untested;
- duplicate template-name creation returns a clean 400;
- invalid `contentType`/unknown values fall back to flat substitution rather than validation. Treat that as ambiguity, not proof of safety.

## Schema and migration boundary

Six plugin-owned tables / 63 columns:

- `ezymail_mails` 31;
- `ezymail_mail_participants` 6;
- `ezymail_mail_histories` 7;
- `ezymail_mail_actions` 9;
- `ezymail_mail_click_tracks` 4;
- `ezymail_unsubscribed_emails` 6.

No foreign keys and no ezymail-owned cross-plugin ALTERs. Runtime fresh install created exactly those six tables, did not structurally alter preexisting tables/indexes, and converged despite 25 tolerated duplicate/missing-drop migration errors. `ezy_run_script_histories` has no success column, so noisy retry history does not prove per-file success.

Older-schema upgrade remains untested. Dirty-data hazards include participant unique-key failures on duplicates, missing recipient-count backfill, NOT NULL alteration failures, no unique `(email,templateId)` suppression key, non-unique contentId and full-content soft-delete retention.

Recipient backfill is default-off/incomplete: legacy rows whose count defaulted to 0 are skipped, so per-user mail history may be empty until operators deliberately enable and verify `ezymail_update_mail_recipient`.

## Release delta 0.3.3 → 0.3.4

No classes were added/removed in sdk/admin/web; class contents are unchanged apart from Maven metadata. The meaningful change is one delivery-service settings template replacing inline JavaScript interpolation with a `data-*` attribute plus dependency metadata alignment (`ezyarticle 1.5.5 -> 1.5.8`). Treat 0.3.4 as template hardening plus metadata alignment, not a behavior/reliability release.

## Corrected operating recipe notes

1. Always include `attachmentMediaIds`, normally `[]`.
2. Prefer templated mail through trusted typed integrations for real templates; direct compose does not server-load templates.
3. Never let untrusted or ordinary support users compose/edit `JAVASCRIPT` or `THYMELEAF` content.
4. Never put `user.password`, `user.activationKey` or sensitive first-recipient fields in shared templates.
5. Use one recipient per send when privacy, suppression or accurate tracking matters.
6. Do not use grouped templated mail for marketing email.
7. Do not click-track sensitive token-bearing URLs.
8. Audit core/admin media authorization before allowing attachments; ezymail itself has no ownership check.
9. Treat resend as duplicate-capable and timestamp-mutating, not a safe retry transaction.
10. Rotate provider credentials if endpoint configuration control is ever delegated or compromised.

## What remains unverified

- organic queue-capacity saturation and restart loss;
- valid `DRAFT` template send behavior;
- broader JAVASCRIPT/OGNL host/file/network reachability — intentionally not tested;
- Gmail OAuth browser flow and actual SMTP mock delivery;
- older-schema upgrade behavior;
- ezymarketing/ezysupport runtime integration;
- cc/bcc-only and per-person templateId-0 suppression edge semantics;
- real provider acceptance of grouped comma recipients and empty cc/bcc singleton pollution;
- exact deployed core `DefaultValidator` commit;
- safe local proof of endpoint credential capture;
- core/admin media authorization for attachment ids;
- PASSWORD key rotation invocation/coverage and plaintext/undecryptable-row behavior.

[Back to the plugin index](README.md)
