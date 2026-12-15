# Skill deep-dive: `ezyplatform-mail-server-setup` (`1730`)

> **Track B — evidence / mechanism / gap.** Package-level review of the Mail Server setup skill published in the Skill Library on 2026-12-15. This is **PINNED-ARTIFACT + bounded dry-run evidence**, not approval to mutate a live mail domain, certificate, socket service, mailbox, or ezymail configuration without owner approval.

## Status

**PINNED-ARTIFACT / BOUNDED-DRY-RUN 2026-12-15.** The package is vendored because it is EzyPlatform-specific, completes the setup half of the existing Mail Server check workflow, and matches the shape of the public `mail-server` 0.0.2 artifact. Live certbot issuance, DNS mutation, socket restart, mailbox creation, SMTP/IMAP delivery, and ezymail reconfiguration remain unverified here.

## Package facts

- Skill Library id: `1730`
- Skill name: `ezyplatform-mail-server-setup`
- SHA-256: `a0928250b05b63753364cba61bb12f5d797b73497a7f3008bba7f722b634e13c`
- ZIP: 11,886 compressed bytes; 3 files; 29,273 uncompressed bytes
- Files: `SKILL.md`, `scripts/ezymail_smtp.py`, `scripts/socket_tls.sh`
- Published/updated in the public API at `2026-12-15T02:09:34Z`; free/unlocked at review time

## What the skill does

The workflow instructs the agent to inspect a live server, choose a mail domain without breaking Microsoft 365/Google Workspace mail already using the root domain, install/activate `mail-server` in admin/web/socket lanes, issue or expand a Let's Encrypt certificate, write the socket TLS keystore, enable SMTPS/IMAPS, configure hostname/domain/DKIM/mailboxes/app-passwords through admin APIs, point ezymail SMTP at the new server, then hand off to `ezyplatform-mail-server-check` for end-to-end proof.

This is reuse rather than duplication: it depends on `ezyplatform-ezylogin-cli-login` and `ezyplatform-mail-server-check` instead of reimplementing CLI login or diagnostics.

## Direct checks performed

| Probe | Result | Classification |
|---|---|---|
| `/package` and `/download` endpoints | byte-identical ZIPs; SHA-256 above | VERIFIED |
| exact `extract_skill()` safety logic used by `scripts/sync-upstream.py` | PASS: root `SKILL.md`, 3 files, no unsafe paths/symlinks, under size limit | VERIFIED |
| `bash -n scripts/socket_tls.sh` | PASS | VERIFIED |
| `socket_tls.sh --help` | prints the documented command surface | VERIFIED |
| `socket_tls.sh --dry-run` in a bounded fake-home Linux user namespace | completed without file changes after printing planned certificate/keystore/hook/protocol/restart actions | VERIFIED bounded dry-run only |
| `python3 -m py_compile scripts/ezymail_smtp.py` | PASS | VERIFIED |
| `ezymail_smtp.py --help` / `setup --help` with pinned sibling `ezylogin.py` | command surface exits successfully | VERIFIED |
| real certbot issuance, DNS, firewall, socket restart, mailbox creation, SMTP/IMAP round trip, ezymail write | deliberately not run | UNVERIFIED |

## Cross-check against Mail Server 0.0.2

The skill's API shape matches exact constants/classes in the current `mail-server` 0.0.2 artifact:

- settings update fields include `hostname`, `storagePath`, `maxMessageSizeInMb`, `maxRecipients`, `requireTlsForAuth`, `enforceDmarcPolicy`, `smtpAccountPasswordEnabled`, `maxDeliveryHours`, connection/auth/rate limits, and SMTP allow/block lists;
- domain creation uses `name`, `dkimSelector`, `transportId`, `status`; `PENDING_VERIFY`, `ACTIVE`, and `INACTIVE` exist;
- mailbox creation uses `domainId`, `localPart`, `ownerType`, `ownerId`, `displayName`, `status`; `ACTIVE`, `INACTIVE`, and `SUSPENDED` exist;
- app-password creation accepts `name` and returns the one-time `password`;
- protocol XML contains inactive-by-default `smtps` port 465 and `imaps` port 993 entries.

Two behavior claims remain below runtime proof: inbound handling for `PENDING_VERIFY` domains is inferred because artifact logic appears to reject only `INACTIVE` domains, and hot reload of `ssl-keystore.txt` is inferred from existing artifact/repo evidence rather than re-proven during renewal.

## Security and operational findings

1. **Hostname/cert-lineage validation is missing in `socket_tls.sh` (hardening gap).** `MAIL_HOST`/`CERT_NAME` influence paths, nginx config, certbot arguments, and the deploy-hook filename. Operator input reduces remote-exploit risk, but the script runs as root and should validate strict DNS/lineage tokens before use.
2. **Let's Encrypt backup permissions are too permissive by default.** `/root/backup/letsencrypt-<stamp>.tgz` can contain private keys, yet the script does not force `umask 077`, `chmod 700 /root/backup`, or `chmod 600` on the tarball.
3. **Existing nginx virtual hosts can be overwritten when the mail host is already configured.** `nginx -T | grep -q` runs under `set -o pipefail`; an early `grep` match can close the pipe, make `nginx -T` fail with SIGPIPE, and make the pipeline test behave as if no match existed. The script can then replace `/etc/nginx/sites-available/$MAIL_HOST` with its `return 404` block.
4. **ezymail default-service detection is locale-fragile and fails open.** `ezymail_smtp.py` scrapes rendered HTML for English strings such as `Name Default Actions`, `Yes`, and `Set As`; localized admin templates may make detection return unknown. Because only an exact `SMTP` result triggers the replacement guard, unknown detection can overwrite live SMTP settings without `--replace-default`.
5. **Staging SMTP can still change the live sender.** Even without `--set-default`, supplying `--sender` writes the site-wide default sender while the previous provider may still be live and able to reject that address.
6. **`--set-default` runs even when sender/test steps fail.** The script prints HTTP errors for sender update and test mail but does not stop before switching SMTP to the default service. The documented test target is also a local mailbox, so success is not proof of outside delivery.
7. **App-password cleanup is manual after partial failure.** The password is not printed and is passed through a temporary JSON file, but a failure after creation can leave an orphaned credential; operators must delete it in Admin > Mail Server > App passwords.
8. **`socket_tls.sh` queries `https://api.ipify.org` even in dry-run mode.** This is read-only but discloses network presence/IP information to a third-party service; use `--server-ip` or explicit approval if that becomes available.
9. **Certbot uses `--register-unsafely-without-email`.** No expiry-notification email is registered unless another monitor exists.
10. **`--expand` on a brand-new lineage and hot-renewal behavior are not runtime-proven here.**
11. Positive properties: no `shell=True`/`os.system` use was found in the Python helper, subprocess invocation is list-based, and the skill repeatedly requires confirmation before writes.

## Adoption boundary

Pinning this package is supply-chain provenance, not operational endorsement. Before real use, the operator must separately approve live DNS/certificate/firewall/socket/mailbox/ezymail mutations and must not change MX/SPF for a domain already hosted elsewhere without an explicit migration decision. Treat the hardening gaps above as upstream feedback candidates; do not silently rewrite the vendored upstream package in this repository.

## Relationship to the Skill Library inventory

At review time the public inventory contained 17 skills. All 15 previously pinned ids matched their existing SHA-256 pins exactly; the only other unpinned id was `1705` (`bo-skill-video-capcut`), which remains deliberately catalog-only because it is non-EzyPlatform CapCut/YouTube tooling with nested `.gitattributes`, unpinned dependency/model/font downloads, and installers writing to user-level agent skill directories.
