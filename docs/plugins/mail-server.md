# mail-server

A full email server inside EzyPlatform — receive mail via SMTP, send, store mailboxes, and read
via webmail in the admin or via IMAP in standard mail apps, **without** deploying Postfix/Dovecot or
an external email service. This is the newest and most architecturally substantial plugin in the
ecosystem, and currently the **best reference implementation for how to build a serious EzyPlatform
plugin** (it is written by `tvd12`, the platform's creator, so it is canonical by definition).

- **Marketplace:** https://ezyplatform.com/market/items/mail-server · package `org.youngmonkeys.mail.server`
- **Version verified:** `0.0.1` (free, Java 1.8, released 2026-11-30). Download count was 1 at probe time — brand new.
- **Artifact:** freely downloadable without auth from
  `https://ezyplatform.com/api/v1/released-projects/mail-server/latest/download?platformVersion=1.6.1`
  (zip `mail-server-0.0.1.zip`, 2,739,511 bytes).
- **Method:** artifact analysis of the downloaded zip (constant-pool evidence) — see Evidence log.
  **Live install/run verification is in progress** and will be folded in; until then treat runtime
  behavior as artifact-derived, not live-verified.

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

## Known gaps + open questions

- **Live install/run verification in progress** — do the 13 migrations auto-run on activation, do the
  protocol servers bind on a sandbox, does mail actually flow? Will be folded in when verified. Until then
  runtime behavior is artifact-derived.
- **App-password hashing algorithm** — constant pool shows `SHA-256`+`hashPassword` but not whether it is
  salted/iterated (no bcrypt/PBKDF2 in pool — a potential weakness worth verifying).
- **Ports**: production needs 25/587/465/143/993 open + MX + TLS cert + PTR. In the dockerized sandbox these
  are not exposed by default — the standard compose doesn't publish them (compose changes required).
- **SMTP smuggling/STARTTLS-injection resistance** is claimed in marketing copy; strict-parsing evidence
  exists but was not bytecode-verified.
- **No published user docs yet** — the marketplace Docs tab has no standalone articles; only the in-page
  description + release notes. Operators currently rely on the in-admin DNS guide for setup.

## Evidence log — 2026-12-01

1. Marketplace page + installation guide fetched live (version 0.0.1, package, lanes, features, ports).
2. Downloaded `mail-server-0.0.1.zip` (2,739,511 bytes) from the official release endpoint — no auth required.
3. Full constant-pool analysis of all 4 jars (819 KB string dump, per-class inventory) — all structural
   claims above are constant-pool-evidenced. See `D:\ezyplatform-sandbox\mailserver-artifact\` for the raw evidence.

[Back to the plugin index](README.md)
