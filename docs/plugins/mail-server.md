# mail-server

A full email server inside EzyPlatform — receive mail via SMTP, send, store mailboxes, and read
via webmail in the admin or via IMAP in standard mail apps, **without** deploying Postfix/Dovecot or
an external email service. This is the newest and most architecturally substantial plugin in the
ecosystem, and currently the **best reference implementation for how to build a serious EzyPlatform
plugin** (it is written by `tvd12`, the platform's creator, so it is canonical by definition).

- **Marketplace:** https://ezyplatform.com/market/items/mail-server · package `org.youngmonkeys.mail.server`
- **Version verified:** deep verification on `0.0.1` (free, Java 1.8, released 2026-11-30); targeted `0.0.2` release delta verified on 2026-12-15. Download count was 1 at the original probe time — brand new.
- **Artifact:** freely downloadable without auth from
  `https://ezyplatform.com/api/v1/released-projects/mail-server/latest/download?platformVersion=1.6.1`
  (zip `mail-server-0.0.1.zip`, 2,739,511 bytes).
- **Method:** artifact analysis of the downloaded zip (constant-pool evidence) **plus live
  install/run verification on the sandbox** — see Evidence log. **Status: VERIFIED-DEV** — the plugin
  installs, migrates, loads in all three lanes, and completes a real end-to-end inbound mail
  transaction on the sandbox.

> **Distinction:** `mail-server` is NOT `ezymail`. `ezymail` is a mail **client/sender** (SMTP send,
> templated mail, Gmail/SES/Mailchimp integrations). `mail-server` is a mail **server** (inbound SMTP,
> IMAP, mailbox storage, webmail). They are fully independent products — no shared tables, no shared
> services; `mail-server` does not integrate with `ezymail` at all (its declared `ezymail`/`ezyarticle`
> dependency entries are copy-paste residue with zero actual references).

---

## What it is

| Aspect | Reality |
|---|---|
| Inbound | Real SMTP servers: port 25 (smtp), 587 (submission, STARTTLS), 465 (smtps, inactive by default) |
| Read/access | Real IMAP: 143, 993 (imaps, inactive by default) with IDLE, MOVE, UIDPLUS, SPECIAL-USE, LITERAL+ |
| Storage | Mailboxes + messages as `.eml` files under `data/mail-server` + metadata/flags in 13 DB tables |
| Web access | Webmail inside the admin (conversations, compose, reply, forward, attachments, spam, trash) |
| Multi-domain | Many domains per server, each with own DKIM keypair, catch-all, quotas, outbound service |
| Aliases/lists | Aliases with SRS forwarding + send-as; mailing lists with post policy, list headers, List-Unsubscribe |
| Outbound | Direct-MX delivery OR SMTP relay (SES/Mailgun/SendGrid/…), per-domain rules, fallback, retry queue + bounces |
| Anti-spam | Inbound SPF + DKIM + DMARC verification/enforcement, DKIM signing outbound, rate limits, brute-force protection |

---

## Reference-implementation value — why this plugin matters for learning

This is the single best reference for correct plugin anatomy. Conventions it exemplifies (copy these):

1. **Four-module Maven anatomy:** `mail-server-sdk` (everything lane-agnostic — entities, repo interfaces,
   service interfaces, domain logic) + three thin lane jars (`-admin-plugin`, `-web-plugin`,
   `-socket-plugin`). The sdk jar is **byte-identical across all three lanes' `lib/` folders**. The
   `dependencies.xml` manifest declares all system-scoped paths per lane — this is the marketplace
   packaging contract.
2. **Layered admin architecture:** controller → controller-service → decorator → service → repo, with
   separate request/response models and three converters (entity↔model↔response). Pagination follows the
   platform triplet (`Filter` + `PaginationParameter` + converter + `PaginationSortOrder`) per entity.
3. **Migration placement:** schema DDL at `admin/plugins/<name>/resources/scripts/scripts.sql` with
   idempotent `CREATE TABLE IF NOT EXISTS`.
4. **Settings as typed constants** in the SDK (`MailServerConstants`) with defaults, read through a
   lane-specific `*SettingService`.
5. **Content-template bootstrapping:** `@EzyConfigurationAfter` bean config registering letter/notification
   templates idempotently (`addTemplateIfAbsentFromPropertiesFile`) — the correct way to integrate with
   platform notifications.
6. **Socket plugin bootstrapping:** `module.properties` declares `entry_loader`, `zone.name`,
   `listen_events`, `zone.setting_file`, `protocol.setting_file`; `PluginEntryLoader extends
   EzyAbstractPluginEntryLoader`; custom protocols wired via `EzyProtocolServerCreator` + XML rather than code.
7. **Optimistic DB concurrency** for shared counters (UID allocation, quota bytes, queue claiming) — no
   `SELECT … FOR UPDATE` anywhere.
8. **Secret hygiene:** transport configs re-encrypted; DKIM private key excluded from entity `toString`;
   app passwords hashed.
9. **Soft-delete/status enums everywhere** + `creator_type`/`creator_id` polymorphic audit columns.
10. **Web lane minimalism:** only what must be public-facing (the unsubscribe page) lives in web-plugin;
    everything else is admin-side.

**What it teaches beyond conventions:** how to use the rarely-documented **ezyfox-server pluggable
protocol SPI** (`EzyProtocolServerCreator` + `*-protocol-settings.xml`) to run non-EZY-binary TCP
protocols inside the socket server — mail-server is effectively the only public example of this
mechanism. Also how to use `SocketScheduler` for background workers inside a socket plugin, and how to
bridge socket-side events into the admin notification/letter system.

**Caveats / not-to-copy-blindly:**
- **Service duplication per lane:** `AdminMailServerXxxService`/`SocketMailServerXxxService`/
  `WebMailServerXxxService` re-implement the same SDK interfaces in each lane (lane classloader isolation
  forces this — each lane loads its own copy of the SDK jar). Correct for the platform, but business logic
  is thin in the lane copies — most logic lives in SDK classes.
- Version `0.0.1`, brand new — expect rough edges; not yet battle-tested.

---

## Structural map

### Lanes & jars

| lane | jar | size | classes | role |
|---|---|---|---|---|
| sdk (shared) | `mail-server-sdk-0.0.1.jar` | 445 KB | 291 | entities, enums, repos, service interfaces, auth/dkim/dns/smtp-client/mime/webmail logic — byte-identical in all 3 lanes |
| admin | `mail-server-admin-plugin-0.0.1.jar` | 196 KB | 148 | 10 API + 10 view controllers, decorators, converters, validators, template config |
| socket | `mail-server-socket-plugin-0.0.1.jar` | 194 KB | 96 | SMTP/IMAP protocol servers, outbound worker, user-login controller, notification/letter bridge |
| web | `mail-server-web-plugin-0.0.1.jar` | 20 KB | 22 | mailing-list unsubscribe/resubscribe only |

Compile-scope deps in admin lane: `javax.mail-1.6.2`, `activation-1.1`, `jsoup-1.18.3` (HTML sanitization).

### Database schema — 13 tables

`admin/plugins/mail-server/resources/scripts/scripts.sql`, all InnoDB utf8mb4, soft-delete/status +
`created_at`/`updated_at` convention:

`mail_server_domains` (unique name, DKIM keypair `dkim_private_key`/`dkim_public_key` mediumtext,
catch_all_address, transport_id, quotas, verified_at) · `mail_server_addresses` (unique address,
polymorphic target_type/target_id) · `mail_server_mailboxes` (unique address, polymorphic owner,
quota_bytes/used_bytes) · `mail_server_messages` (RFC822 metadata + storage_path + sha256, direction
INBOUND/OUTBOUND) · `mail_server_mailbox_messages` (unique mailbox+folder+uid, flags
seen/flagged/answered/deleted/draft, thread_id, indexes shaped for IMAP) ·
`mail_server_mailbox_folder_states` (uid_validity, uid_next, modseq — IMAP sync state) ·
`mail_server_transports` (transport_type, config mediumtext, fallback_transport_id, max_per_minute) ·
`mail_server_outbound_queue` (retry state machine: status, attempts, next_attempt_at,
last_response_code) · `mail_server_aliases` + `_destinations` · `mail_server_mailing_lists`
(post_policy, reply_to_policy, subject_prefix) + `_members` (unsubscribe_token unique, role) ·
`mail_server_app_passwords` (password_hash, last_used_at/ip) · `mail_server_transport_rules`
(recipient_domain_pattern unique, priority).

Notable optimistic-concurrency SQL (constant-pool evidence): UID allocation compare-and-set, atomic
quota `usedBytes ±` with floor-repair, queue claiming CAS, stuck-item recovery (SENDING→PENDING).

### Settings keys (13, in `MailServerConstants`)

`mail_server_hostname`, `mail_server_storage_path` (default `data/mail-server`),
`mail_server_max_message_size_in_mb`, `mail_server_max_recipients`, `mail_server_require_tls_for_auth`,
`mail_server_max_delivery_hours`, `mail_server_default_transport_id`, `mail_server_enforce_dmarc_policy`,
`mail_server_srs_secret`, `mail_server_smtp_account_password_enabled`,
`mail_server_max_connections_per_minute_per_ip`, `mail_server_max_auth_failures_per_ip`,
`mail_server_max_sent_recipients_per_hour`. Transport types: `DIRECT`, `SMTP_RELAY`.

### Routes

Admin view: `/mail-server` index, `/webmail`, `/app-passwords`, `/domains(/{id})`, `/mailboxes(/{id})`,
`/aliases(/{id})`, `/mailing-lists(/{id})`, `/transports`, `/outbound-queue`, `/settings`.
Admin API (under `/api/v1`): `/domains` (+`/{id}/dns-check`), `/mailboxes`, `/aliases`,
`/mailing-lists/{id}/members…`, `/transports`, `/transport-rules`, `/outbound-queue`, `/app-passwords`,
`/settings`, plus webmail API `/webmail/mailboxes/{mailboxId}/messages…` (incl. compose with
multipart/form-data attachments, conversation/raw/attachments/flags/move/send).
Web plugin: `/mail-server/lists/unsubscribe` (view) + `/api/v1/mail-server/lists/unsubscribe` +
`/lists/resubscribe`.

---

## Protocol implementation depth (constant-pool evidence)

This is **not** a wrapper around Postfix/Dovecot — it is a from-scratch implementation in pure Java on
the ezyfox-server protocol framework:

- `SmtpServerCreator`/`ImapServerCreator` implement `com.tvd12.ezyfoxserver.protocol.EzyProtocolServerCreator`,
  wired in `mail-server-protocol-settings.xml` with five `<protocol>` blocks: **smtp:25** (active),
  **submission:587** (active, mode=submission), **smtps:465** (inactive, ssl), **imap:143** (active),
  **imaps:993** (inactive, ssl) — each with maxSessions/maxSessionsPerIp/commandTimeoutSeconds.
- Raw `java.net.ServerSocket`/`Socket` per-session threads (not netty); TLS via `EzySslContextProxy` with hot reload.
- `SmtpSession` implements a full RFC 5321 state machine: verbs EHLO/HELO/STARTTLS/MAIL/RCPT/DATA/RSET/NOOP/
  QUIT/VRFY/HELP/AUTH/EXPN/BDAT/TURN; enhanced status codes; security replies — `550 5.7.1 Relaying denied`
  (never open relay), `553 5.7.1 Sender not owned`, `538 5.7.11 Encryption required`, `452 4.2.2 Mailbox full`;
  AUTH PLAIN+LOGIN over TLS; brute-force protection; pipelining-safe DATA-phase-to-file reader.
- IMAP capability `IMAP4rev1 LITERAL+ ID IDLE NAMESPACE UIDPLUS MOVE SPECIAL-USE UNSELECT CHILDREN`; LITERAL+
  non-sync literals; big literals spilled to disk; IDLE with 15s check + BYE timeout.
- Outbound worker (`SocketMailServerOutboundWorker`): polls the queue, groups recipients by domain,
  token-bucket rate limiting, exponential backoff, expiry after `max_delivery_hours` with bounce generation,
  DKIM-signs mailing-list copies, transport fallback after N attempts. Delivery uses `SmtpClient` with
  opportunistic TLS or configured relays.
- Storage: `.eml` files under `data/mail-server`, sha256 in DB, streamed on read — retry never holds content in memory.

## Security & anti-spam (constant-pool evidence)

- **SPF**: full RFC 7208 verifier (`SpfVerifier` — mechanisms all/include/exists/ptr/ip4/ip6/mx/a, qualifiers,
  redirect, macro expansion).
- **DKIM**: verifier (rsa-sha256, simple+relaxed canonicalization, DNS public-key fetch) + signer outbound;
  per-domain keypairs generated and stored.
- **DMARC**: verifier (`_dmarc.` lookup, v=DMARC1, adkim/aspf alignment, pct, NONE/QUARANTINE/REJECT) with
  organizational-domain logic.
- **SRS**: proper SRS1 rewrite so forwarded mail survives SPF (secret in `mail_server_srs_secret`).
- Webmail HTML sanitized via jsoup Cleaner/Safelist; external images blocked; iframe isolation.
- Rate limits at three levels: per-IP connections, auth failures, sender recipients/hour.
- App passwords: separate revocable credentials, `last_used_ip` audit.

## Live verification — VERIFIED-DEV 2026-12-01

The plugin **actually runs** on the sandbox. End-to-end inbound mail flow proven live:

**Install/migration/routes:**
- Installed via the official marketplace endpoint `POST /api/v1/projects/mail-server/0.0.1/install` → 204
  (the platform downloads + deploys all 3 lanes itself), then `POST /api/v1/projects/mail-server/activate`.
  **⚠ Small core bug:** activate with a truly empty body throws a 500 NPE on first activation
  (`DoProjectActionRequest.getModuleTypeEnums()` null) — retry with `{}` body returns 204 (activation is idempotent).
- **Migrations auto-run at activation time** (before any restart) — all **14** `mail_server_*` tables present
  immediately. This confirms migrations are activation-driven, not restart-driven.
- Admin routes live after restart: route inventory grew 3812 → **3890** (88 mail-server routes). Real JSON
  responses verified — `/mail-server/api/v1/domains` (pagination envelope), `/transport-types` (real schema),
  `/outbound-queue/status-counts`, plus working `POST` endpoints (`/domains/add` auto-generates a DKIM RSA
  keypair, `/mailboxes/add`, `/app-passwords`).

**Protocol servers (socket lane):**
- **Ports 25 (smtp), 587 (submission), 143 (imap) all bound inside the container** (465/993 correctly inactive
  per XML config). Socket lane zones `[game, chat, mail-server, admin, user]` started with plugin loaded.
- **Inbound SMTP proven end-to-end:** EHLO capabilities (PIPELINING/SIZE/8BITMIME/ENHANCEDSTATUSCODES);
  `RCPT TO` correctly returns `550 5.7.1 Relaying denied` for external domains and `550 5.1.1 User unknown`
  for unknown local recipients — **live DB-validated recipients**; after creating the mailbox the same RCPT
  returns `250 2.1.5 Recipient OK`; `DATA` accepted and **queued** (`.eml` written under
  `data/mail-server/<domain>/<yyyy>/<mm>/`).
- **Delivery pipeline verified in DB:** `mail_server_messages` row (INBOUND/ACTIVE, sha256, storage path) +
  `mail_server_mailbox_messages` row (INBOX) + the `.eml` file on disk includes **server-generated
  `Authentication-Results` (spf/dkim/dmarc evaluation) and `Received` headers**. Readable back through the
  webmail API (`/mail-server/api/v1/webmail/mailboxes/{id}/messages`).
- **Security posture correct live:** both submission (587) AUTH and IMAP LOGIN **refuse plaintext auth without
  TLS** — `538 5.7.11 Encryption required` on 587, `NO [PRIVACYREQUIRED] Use STARTTLS first` on IMAP. Never an
  open relay.

**Sandbox-environmental blockers (NOT plugin defects):**
- **STARTTLS/TLS disabled** — the sandbox has no keystore (`socket/settings/ssl-config.properties` points at a
  nonexistent `ssl/ssl-keystore.txt`), so no authenticated SMTP/IMAP session could complete end-to-end. Should
  unblock with a keystore; not proven.
- **Outbound delivery** unverifiable — no transports configured, no public IP/DNS/MX reachability in sandbox.
- **DNS-dependent features** (SPF/DKIM/DMARC verification return `none` — no DNS in sandbox; dns-check API exists
  but would fail against real records).

**Socket-lane operability pitfalls (platform-level, not plugin):** the container `entrypoint.sh` starts only
admin+web lanes — **socket is never started by default** (manual `bash cli.sh "start socket"`). Worse, a stale
PID file `socket/.runtime/ezyfox_server_instance.pid` from a prior boot **silently blocks socket restarts**, and
`start-service.sh` discards JVM output (redirects to /dev/null) so failures are invisible. Fix: remove stale PID
file + capture output. Also, ports 25/587/143 are NOT published by the default compose — a trivial compose edit
(adding `127.0.0.1:10025:25` etc.) fixes it.

## Resolved questions

- ~~App-password hashing algorithm~~ — **bcrypt (cost 10), NOT SHA-256.** Live evidence: created app password
  `xpyp dfrm asfp sjut`, `mail_server_app_passwords.password_hash` = `$2a$10$...` (60 chars). The SHA-256 seen
  in the artifact scan is for message-content hashing (`mail_server_messages.hash`), not passwords.
- **Socket auth mechanism:** app passwords are **primary**; platform account password is a **configurable
  fallback** (setting `mail_server_smtp_account_password_enabled`). Alias expansion supported (ACTIVE aliases
  resolve to destination mailboxes). Owner must be an ACTIVATED admin/user.
- ~~ezymail independence~~ — **confirmed at runtime:** zero ezymail references in the mail-server bytecode.

## TLS / authenticated end-to-end — VERIFIED-DEV 2026-12-01

Authenticated mail over TLS **fully works** once a keystore is provided. Proven live: an authenticated
SMTP submission over STARTTLS (587) was accepted, queued, and delivered, and the message was read back
over authenticated IMAP STARTTLS (143) — a complete round-trip.

**Setup procedure (verified on sandbox):**

1. Generate a keystore. For a self-signed/dev cert you can use `keytool` directly (no openssl needed):
   ```
   keytool -genkeypair -alias certificate -keyalg RSA -keysize 2048 -validity 3650 \
     -keystore ssl-keystore.txt -storepass 123456 -keypass 123456 \
     -dname "CN=mail.yourdomain.com, OU=dev, O=org, C=VN" -storetype JKS
   ```
   For a real (Let's Encrypt / commercial) cert follow the official `openssl pkcs12 -export` +
   `keytool -importkeystore` procedure (ezyfox websocket-SSL guide) — the output is the same JKS keystore.
2. Place the keystore as **`socket/settings/ssl/ssl-keystore.txt`** (it IS a JKS/PKCS12 binary despite the
   `.txt` name), and write the password into **`socket/settings/ssl/ssl-keystore-password.txt`** and
   **`socket/settings/ssl/ssl-certificate-password.txt`** (plain password, no trailing newline/space).
3. Restart the socket lane correctly (see troubleshooting — must start from `/app/ezyplatform` via
   `bash cli.sh "start socket"`, after removing the stale PID file). On boot you will see
   `EzySslHandshakeSigner ssl handshake signer: sign socket handshakes with SHA256withRSA … certificate: CN=…`
   and each server logs `starttls: true` (it is `false`/absent without a keystore).

**Verified TLS behavior:**
- `openssl s_client -starttls smtp -connect …:587` completes the TLS handshake with the configured cert.
- AUTH is only advertised **after** STARTTLS (`250-AUTH PLAIN LOGIN` appears post-upgrade, never before) —
  correct security.
- Authenticated send: `235 2.7.0 Authentication successful` → `250 Sender/Recipient OK` → `354` →
  `250 2.0.0 OK: queued as <id>`; the server **validates message structure** (`550 5.6.0 Message must have
  exactly one From address` when the `From:` header is missing — RFC-compliant).
- Authenticated IMAP: `a1 OK [CAPABILITY …] Logged in`, `SELECT INBOX` → `* N EXISTS`, correct
  UIDVALIDITY/UIDNEXT. INBOX count went 1 → 2 after the authenticated send.
- Self-signed certs produce `verify error:num=18` in clients — expected; use a real cert in production.

**Socket auth recap:** the app password (created via `POST /mail-server/api/v1/app-passwords` with body
`{"name":"<label>"}` — note it is bound to the *current admin's* mailbox, so no `mailboxId` field) is the
username+password pair for both SMTP and IMAP logins. Username is the mailbox address.

## Remaining open questions

- **SMTP smuggling/STARTTLS-injection resistance** is claimed in marketing copy; strict-parsing evidence
  exists but was not bytecode-verified.
- **No published user docs yet** — the marketplace Docs tab has no standalone articles; only the in-page
  description + release notes. Operators currently rely on the in-admin DNS guide for setup.
- Outbound delivery to external domains (MX lookup, relay fallback, bounce generation) — needs real
  DNS/public IP; unverified.

## Evidence log — 2026-12-01

1. Marketplace page + installation guide fetched live (version 0.0.1, package, lanes, features, ports).
2. Downloaded `mail-server-0.0.1.zip` (2,739,511 bytes) from the official release endpoint — no auth required.
3. Full constant-pool analysis of all 4 jars (819 KB string dump, per-class inventory) — structural claims
   constant-pool-evidenced.
4. **Live install/run on sandbox:** installed via `/api/v1/projects/mail-server/0.0.1/install` + `/activate`;
   14 migrations auto-ran at activation; route inventory 3812→3890 (88 mail-server routes); ports 25/587/143
   bound; full inbound SMTP transaction verified (recipient DB-validation, relay-denied, DATA queued, `.eml`
   with Authentication-Results/Received headers, readable via webmail API); plaintext auth refused on both 587
   and IMAP; app-password confirmed bcrypt. Raw evidence in `D:\ezyplatform-sandbox\mailserver-artifact\` and
   probe scripts in `D:\ezyplatform-sandbox\`.
---

## Lane-B artifact refresh — 2026-12-10 (artifact-only)

`mail-server 0.0.1` is much deeper than a simple mailbox UI: artifact evidence shows a pure-Java SMTP + IMAP implementation in a custom socket zone, outbound direct-MX and relay transport providers, queue retry/test tooling, 14 mail tables, webmail APIs, aliases/mailing lists/app passwords, and a transport-credential `ReEncryptor`. Operationally this turns the deployment into a public-internet mail server: open relay, spam abuse, PTR/SPF/DKIM reputation, outbound port-25 blocking, and IMAP edge-case correctness are production liabilities. Runtime evidence remains limited to the sandbox install/TLS/authenticated probes already documented; do not expose it publicly without a dedicated mail-server security rehearsal. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#12-mail-server).


## Release delta 0.0.2 — dashboard + IP access controls (2026-12-15)

**Status: VERIFIED-DEV for install/dashboard/settings/IP behavior; TLS and real mail delivery remain unverified.** Artifact `mail-server-0.0.2.zip` is 2,765,863 bytes, 91 entries, SHA-256 `35fe8f0cef22b02fd37bbdc45272a1c488637ae9c1fd52a175e0363adf993de4`. There is no SQL migration delta from 0.0.1.

Runtime evidence from a disposable Docker sandbox:

- Install/activation of `mail-server 0.0.2` returned 204; all three lanes reported `version=0.0.2`; exactly 14 `mail_server_*` tables existed after activation.
- `GET /mail-server/dashboard` returned 200. Route inventory contained 79 mail-server routes, including the dashboard and settings PUT.
- Invalid input `smtpAllowedIps=999.999.999.999` was rejected with HTTP 400 `{"smtpAllowedIps":"invalid"}`.
- Socket startup bound SMTP 25, submission 587 and IMAP 143. STARTTLS/implicit TLS remained disabled because no socket keystore existed.
- `smtpBlockedIps=127.0.0.1` caused both port 25 and 587 to return initial banner `554 5.7.1 Access denied` before normal greeting/EHLO.
- A submission allowlist that excluded loopback blocked 587 but did **not** block receiving port 25, matching the UI copy. Restoring empty allow/block lists returned both ports to `220 ... ESMTP ready`.

Artifact evidence adds `AdminMailServerDashboardController`, `MailServerIpAccessService`, `MailServerIpRanges`, and `SocketMailServerIpAccessService`. Validator bounds include connection/auth/recipient throttles and IP lists up to 1,000 entries. These results improve confidence in 0.0.2, but they do not approve public exposure: production use still requires explicit decisions for published ports, DNS/PTR reputation, keystore/TLS/renewal, mailbox fixtures, outbound delivery, and rollback. Full delta: [../research/marketplace-release-delta-2026-12-15.md](../research/marketplace-release-delta-2026-12-15.md).

[Back to the plugin index](README.md)
