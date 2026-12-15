---
name: ezyplatform-mail-server-setup
description: Set up the EzyPlatform Mail Server plugin on a live EzyPlatform site from scratch - install/activate the plugin (admin, web, socket), pick a mail domain without breaking an existing mail provider (Microsoft 365, Google Workspace), get a trusted TLS certificate for the mail hostname with Let's Encrypt and write it into the socket server keystore with an automatic renewal hook, enable the SSL ports 465/993, open the firewall, set the mail hostname, create the mail domain and the first mailboxes through the admin API (EzyLogin CLI), give the user the exact DNS rows (A, MX, SPF, DKIM, DMARC) and the PTR request for the VPS provider, point the site's ezymail SMTP (sign-up, password reset mails) at the new server with a no-reply mailbox and an app password, then hand over to the Mail Server check skill. Use when the user asks to "cài đặt mail server", "install/set up Mail Server for my EzyPlatform site", "make my site send and receive email", or to enable mail on a new domain.
---

# Set up EzyPlatform Mail Server on a live site

Mail Server turns an EzyPlatform site into a real mail server: the socket server listens on SMTP 25 (receiving), submission 587/465 and IMAP 143/993 (mail apps), the admin has domains, mailboxes, aliases, lists, transports and a webmail.

Related skills (folders next to this one, or in `~/.claude/skills`):
- **EzyPlatform EzyLogin CLI Login** (`ezyplatform-ezylogin-cli-login`): sign in to the admin from the terminal. `$L` below = `python3 -I <that skill>/scripts/ezylogin.py`.
- **EzyPlatform Mail Server Check** (`ezyplatform-mail-server-check`): the final end-to-end check (DNS, PTR, ports, real send/receive). `$M` = `python3 -I <that skill>/scripts/mail_check.py`.
- `scripts/socket_tls.sh` in this skill runs ON the server (root): certificate, keystore, renewal hook, SSL ports, restart.
- `scripts/ezymail_smtp.py` in this skill (local, Python 3 standard library): sends the site's own mails (ezymail plugin) through this Mail Server (section 5.1).

## Rules

- Talk to the user in their language, in plain words.
- Everything here touches a live site. Before each write (server file, certificate, restart, admin API create/update, DNS), say what will change. Read first, back up before editing (`*.bak-<date>`), reuse what exists.
- Never print or paste passwords, tokens, keystore passwords, DB passwords, app passwords. Do not read `settings/setup.properties` or the DB password; use the admin API instead of SQL.
- Never change the MX/SPF of a domain that already receives mail elsewhere without the user's explicit decision (section 2).
- A restart of the socket server briefly disconnects every socket plugin of the site (chat, games). Say so before restarting.

## 1. Inspect (read only)

Ask for the admin URL and how to reach the server (SSH host/alias). Then:

```bash
dig +short MX <domain>; dig +short TXT <domain>; dig +short TXT _dmarc.<domain>
dig +short A admin.<domain>; dig +short A mail.<domain>; dig +short -x <server ip>
ssh <host> 'ls -d /root/*/ ; ss -ltnp | grep -E ":(25|587|465|143|993|80|443) "; ufw status | head; free -m | head -2'
```

On the server find the EzyPlatform folder (it has `cli.sh`, `admin/`, `web/`, `socket/`, `.runtime/`; several sites can share one VPS, match the process: `readlink /proc/<java pid>/cwd`). Check:

| What | Where | Good |
|---|---|---|
| Plugin files | `admin/plugins/mail-server`, `web/plugins/mail-server`, `socket/plugins/mail-server` | present, same version (`module.properties`) |
| Active | `.runtime/{admin,web,socket}/plugins.txt` | `{"name":"mail-server","active":true}` in each |
| Socket enabled | `.runtime/socket/info.txt` | `"enable":true` (if `false`, `cli.sh "start socket"` does nothing) |
| Ports | `ss -ltnp` | java listens on 25, 587, 143 (465/993 after section 4) |
| Outbound 25 | `echo QUIT \| nc -w5 gmail-smtp-in.l.google.com 25` | `220 mx.google.com` (else the provider blocks it: ask them, or use an SMTP relay transport) |
| Inbound ports | from another machine: `nc -vz <ip> 25` ... | open (home networks often block 25: test from another VPS or use the check skill's external port check) |
| TLS | `openssl s_client -starttls smtp -connect <ip>:587 -servername <mail host> -verify_hostname <mail host>` | `Verify return code: 0` |
| Banner | `printf 'EHLO x\r\nQUIT\r\n' \| nc -w3 127.0.0.1 587` on the server | `220 <mail host>` (the `mail_server_hostname` setting) |

## 2. Choose the mail domain

If `MX <domain>` already points to another provider (`*.mail.protection.outlook.com` = Microsoft 365, `*.google.com` = Google Workspace, ...), ask the user with these options:

1. **A subdomain for this server (recommended)**, e.g. `mail.<domain>` (addresses `name@mail.<domain>`): the existing provider keeps working, nothing of the root domain changes.
2. **Move the root domain to this server**: change MX/SPF of `<domain>`; mail stops arriving at the old provider. Only after the user migrated their mailboxes.
3. **Send only**: create `<domain>` in Mail Server for DKIM-signed sending, keep MX at the provider; add this server to the SPF (`include:<provider> ip4:<server ip> ~all`/`-all`) and publish the DKIM key. Receiving stays with the provider.

The mail hostname (`mail.<domain>`) is separate from the mail domain: it is the host in MX, EHLO, the certificate and PTR. A wildcard `*.<domain>` A record already covers it, but an explicit A record is better.

## 3. Install and activate the plugin

If the plugin is missing: Admin > Modules > Market, search "Mail Server", Install, then Activate for admin, web and socket with restart (the admin runs the SQL scripts and creates the `mail_server_*` tables). The site's socket server must be enabled. Through the API (EzyLogin token, `plugin_management` permission): `POST /api/v1/projects/mail-server/{version}/install?marketUrl=...`, then `POST /api/v1/projects/mail-server/activate` with `{"moduleTypes":["admin-plugin","web-plugin","socket-plugin"],"restart":true}`; prefer the Modules page, it handles the market login.

## 4. Certificate, keystore, SSL ports (on the server)

The socket server reads one keystore for every TLS port of the site: `socket/settings/ssl/ssl-keystore.txt` (PKCS12) + `ssl-keystore-password.txt` + `ssl-certificate-password.txt`, path set in `socket/settings/ssl-config.properties`. Mail ports use it for STARTTLS (25/587/143) and SSL (465/993). The platform reloads the keystore when the file changes (no restart needed for a renewed certificate).

Decide the lineage first:
- `ss -ltnp` / `socket/settings/ezy-settings.xml` show other TLS ports of the socket (websocket `ssl-active`, TCP `ssl-port`)? Then the keystore must keep their names: expand the certificate it currently serves (`openssl s_client -connect 127.0.0.1:<that port> | openssl x509 -noout -ext subjectAltName`, compare with `certbot certificates`) with `--cert-name <that lineage>`.
- Otherwise create a lineage for the mail host only (no `--cert-name`).

Copy the script and run it, dry run first:

```bash
scp <this skill>/scripts/socket_tls.sh <host>:/root/socket_tls.sh
ssh <host> 'bash /root/socket_tls.sh --home /root/<site> --mail-host mail.<domain> [--cert-name <lineage>] --enable-ssl-ports --restart --dry-run'
ssh <host> 'bash /root/socket_tls.sh --home /root/<site> --mail-host mail.<domain> [--cert-name <lineage>] --enable-ssl-ports --restart'
```

It backs up `socket/settings/ssl` and `/etc/letsencrypt` (and `/etc/nginx`), adds a port-80 `return 404` nginx server block for the mail host when nginx has none (for the HTTP challenge), runs `certbot certonly --nginx` (or `--standalone` without nginx) with `--expand`, keeps the keystore password in `socket/settings/mail-ssl/keystore-password.txt`, installs the deploy hook `/etc/letsencrypt/renewal-hooks/deploy/ezyplatform-socket-keystore-<lineage>.sh` (rewrites the keystore and reloads nginx on every renewal), sets `active=true` for `smtps`/`imaps` in `socket/plugins/mail-server/mail-server-protocol-settings.xml`, and restarts the socket server with `bash cli.sh "restart socket"` (never call `socket/restart-service.sh` or `admin/restart-service.sh` without arguments: the plugin classpath is passed by the CLI).

Firewall: if `ufw` is active, `ufw allow 25,587,465,143,993/tcp`; also open the provider's cloud firewall if there is one.

Verify from another machine (not a home network for port 25):

```bash
for p in "-starttls smtp 25" "-starttls smtp 587" " 465" "-starttls imap 143" " 993"; do set -- $p; \
  echo | openssl s_client $1 -connect <ip>:$2 -servername mail.<domain> -verify_hostname mail.<domain> 2>&1 | grep "Verify return code"; done
```

If another TLS port of the socket existed, check it still verifies too.

## 5. Admin configuration (EzyLogin CLI)

Sign in (`$L whoami --base-url <admin>`, then `$L login ...` if needed; the user approves in the browser). Admin plugin APIs are prefixed `/mail-server/api/v1`.

1. Settings: read the settings page values first; `PUT /mail-server/api/v1/settings` takes all fields (`hostname`, `storagePath`, `maxMessageSizeInMb`, `maxRecipients`, `requireTlsForAuth`, `enforceDmarcPolicy`, `smtpAccountPasswordEnabled`, `maxDeliveryHours`, `maxConnectionsPerMinutePerIp`, `maxAuthFailuresPerIp`, `maxSentRecipientsPerHour`, `smtpAllowedIps`, `smtpBlockedIps`), so send the current values with only `hostname` = `mail.<domain>` changed. Keep `requireTlsForAuth` true once TLS works.
2. Domain: `GET /mail-server/api/v1/domains` (reuse if present), else `POST /mail-server/api/v1/domains/add` `{"name":"<mail domain>","dkimSelector":"mail","status":"PENDING_VERIFY"}` (`transportId` 0 = default/DIRECT). `PENDING_VERIFY` already sends and receives. `GET /mail-server/api/v1/domains/{id}` returns the DKIM public key and the expected DNS rows.
3. Mailboxes: `POST /mail-server/api/v1/mailboxes/add` `{"domainId":<id>,"localPart":"postmaster","ownerType":"ezy_admins","ownerId":<admin id from GET /api/v1/admins/me>,"displayName":"Postmaster","status":"ACTIVE"}`, plus the mailboxes the user wants. `postmaster@` receives DMARC reports and block-list confirmations. Mail apps log in with an app password created in Admin > Mail Server > App passwords.

### 5.1 Site mails through this server (ezymail)

To send the site's own mails (sign-up, password reset...) through Mail Server, configure the ezymail plugin, but first read `<admin>/ezymail/settings`: the delivery services table shows which service is the **Default** (no "Set As" link). Saving `PUT /ezymail/api/v1/settings/mail-delivery-services/smtp` overwrites the SMTP settings in place, so if SMTP is already the default the site switches immediately and the old values (host, user, password) are lost; tell the user and get their go-ahead first.

`scripts/ezymail_smtp.py` does it in one go (`$E` = `python3 -I <this skill>/scripts/ezymail_smtp.py`; it finds `ezylogin.py` like the check skill, reads the token itself and never prints the app password):

```bash
$E status --base-url <admin>
$E setup --base-url <admin> --host mail.<domain> --username no-reply@<mail domain> \
  --sender no-reply@<mail domain> --sender-name "<site name>" --test-to postmaster@<mail domain> [--set-default] [--replace-default]
```

`setup` stops when SMTP is already the default unless `--replace-default` is given (ask the user first). The steps it runs:

1. Mailbox `no-reply@<mail domain>` owned by the admin (create it first, section 5), then an app password: `POST /mail-server/api/v1/app-passwords` `{"name":"ezymail SMTP"}` returns `password` once. Pass it from that response straight into the SMTP save in one script (never print it); test `SMTP(host, 587).starttls().login(...)` with it first.
2. `PUT /ezymail/api/v1/settings/mail-delivery-services/smtp` `{"mailHost":"mail.<domain>","mailPort":587,"mailUsername":"no-reply@<mail domain>","mailPassword":<app password>,"authenticationEnable":true,"starttlsEnable":true}`.
3. Default sender: `PUT /ezymail/api/v1/settings` `{"defaultSender":"no-reply@<mail domain>","defaultSenderName":"<site name>"}`; the sender must be a mailbox this account may send as, a sender on another domain (e.g. the root domain hosted at Microsoft 365) is refused.
4. Test: `POST /ezymail/api/v1/settings/mail-delivery-services/SMTP/send-test-mail` `{"toEmail":"postmaster@<mail domain>","mailTitle":"...","mailContent":"..."}` (internal, not affected by block lists), then the check skill's `dkim-verify` on that message. Make SMTP the default (`PUT .../{code}/set-as-default`) only after outside delivery works.

App passwords belong to the admin, not to one mailbox: the same password logs in as every mailbox that admin owns. Use a dedicated admin as owner of `no-reply@` to keep them apart.

## 6. DNS and PTR (the user does it)

Give the user a table to paste at their DNS provider (values from the domain details):

| Type | Name | Value |
|---|---|---|
| A | `mail.<domain>` | `<server ip>` (DNS only, not proxied by a CDN) |
| MX | `<mail domain>` | `10 mail.<domain>` |
| TXT | `<mail domain>` | `v=spf1 mx ~all` (the admin DNS check accepts `mx` or `a:<hostname>`, not `ip4:` alone) |
| TXT | `mail._domainkey.<mail domain>` | `v=DKIM1; k=rsa; p=<key from the admin>` (panels may split it into several strings) |
| TXT | `_dmarc.<mail domain>` | `v=DMARC1; p=none; rua=mailto:postmaster@<mail domain>` |

For a subdomain mail domain the MX/SPF/DKIM/DMARC names are under the subdomain (`mail.<domain>` MX `mail.<domain>`), the root domain's records stay untouched.

PTR (reverse DNS) is set by the VPS/IP provider, not in the domain DNS: ask them `<server ip> -> mail.<domain>` (forward and reverse must match). Without it Gmail/Microsoft reject or spam the mail. Also check the IP at `check.spamhaus.org` (a VPS IP in the PBL is rejected by Gmail/Microsoft until removed; use `postmaster@` for the form). Do not trust `dig <reversed ip>.zen.spamhaus.org` through public resolvers (8.8.8.8, 1.1.1.1...): Spamhaus refuses them and the empty answer looks like "not listed"; the receiver's 550 text (`blocked using Spamhaus`) is the real answer. After the removal, Microsoft 365 usually accepts within about an hour (retry every 5 minutes); Gmail can keep answering `550 5.7.1 NotAuthorizedError` for hours or days on a new IP: wait, or add an `SMTP_RELAY` transport with a transport rule `gmail.com`.

After the records propagate, press the DNS check in the domain details (`POST /mail-server/api/v1/domains/{id}/dns-check`): all rows OK moves the domain to `ACTIVE`.

## 7. Check end to end

Run the **Mail Server Check** skill: `$M overview --base-url <admin> --external-port-check`, then its send test to an outside address and the inbound test. Report what is done and what is left (DNS rows, PTR, block list), with the links to the admin pages (`<admin>/mail-server/domains`, `/mail-server/mailboxes`, `/mail-server/webmail`).
