# Backup and restore runbook

> **Track A — how-to / using / operating.** Operational procedure: answers "how do I do X?" For verified mechanism/gap truth, see the Track B docs in the [docs index](README.md#the-two-research-tracks).

Concrete commands for backing up and restoring an EzyPlatform instance. This
covers the Docker/Dokploy deployment (the production case). Read it **before**
you need it — test a restore once on a throwaway instance so you trust it.

## What you must back up

An instance has **two** pieces of state, in two separate Docker volumes. You
need **both** — one without the other is not a usable backup:

| Volume | Contains | Lose it and you lose |
|---|---|---|
| `mysql-data` | the MySQL database (all content, users, settings, posts) | everything logical |
| `ezyplatform-data` (`/app/ezyplatform`) | the encryption key file(s) under `settings/`, uploaded media/files, installed module binaries | encrypted data becomes unreadable; uploaded files gone |

> **The encryption key file is critical — but check its actual name.** EzyPlatform
> encrypts some stored data with a key file under `settings/`. **Correction (verified
> 2026-11-30 on a core-1.6.1 sandbox):** this instance's volume contained
> `settings/platform-key.txt` (64 bytes) and **no `encryption-keys.txt` at all** — the
> file name depends on version/config, so do not assume it is `encryption-keys.txt`.
> List `settings/` in the volume and back up whatever key file(s) are actually present
> (`platform-key.txt`, `encryption-keys.txt`, or both). If you restore the database but
> not the key, encrypted fields cannot be decrypted. Always back up the
> `ezyplatform-data` volume, not just the database.

The database passwords live in the instance's env (Dokploy generated them) —
you need them for a manual dump. They are **not** in the volumes.

---

## Backup strategy (recommended layering)

Use both layers:

1. **Dokploy built-in MySQL backups** — scheduled dumps to S3/R2. Easiest;
   configure per instance in Dokploy. Covers the database only.
2. **Volume archive backups** — periodic `tar` of `ezyplatform-data` (and a
   matching DB dump at the same moment). Covers media + encryption keys.

A database dump alone is not a complete backup. Always pair it with the volume.

---

## Manual backup (on the server)

Run these on the Dokploy host (SSH) for the instance's Compose project. Find the
project name first — Dokploy names it `compose-index-<random>` or similar:

```bash
docker ps --format '{{.Names}}'          # find the instance's containers
docker volume ls                          # find its volumes, e.g. <project>_mysql-data
```

Set these for your instance (adjust names to what you found):

```bash
PROJECT="<your-compose-project>"          # e.g. compose-index-bluetooth-system-bkdsnz
DBUSER="ezyplatform"
DBNAME="ezyplatform"
DBPASS="<the MYSQL_PASSWORD for this instance>"   # from Dokploy env, keep secret
OUT="/root/backups/$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT"
```

### 1. Database dump

```bash
# run mysqldump inside the mysql container, write to host
docker exec "${PROJECT}-mysql-1" \
  mysqldump -u"${DBUSER}" -p"${DBPASS}" --single-transaction --routines --triggers "${DBNAME}" \
  > "${OUT}/db.sql"

# verify it is a valid, complete dump — not just non-trivial
ls -la "${OUT}/db.sql"
head -5 "${OUT}/db.sql"
grep -c "CREATE TABLE" "${OUT}/db.sql"      # expect ~399 on a full schema; 0 means corrupted
tail -3 "${OUT}/db.sql"                      # expect a "-- Dump completed on ..." line
```

> **CRITICAL Windows/PowerShell trap (verified 2026-12-01): never produce the dump with
> PowerShell `>` redirection.** PowerShell 5.1 re-encodes the byte stream to **UTF-16LE** — the
> resulting file has a `\xff\xfe` BOM, every byte interleaved with `\x00` (size doubled), reads as
> space-separated characters, and is **unrestorable** (`mysql` fails with
> `ERROR: ASCII '\0' appeared in the statement`; `grep -c "CREATE TABLE"` returns 0). The dump itself
> is clean ASCII inside the container — the corruption happens on the Windows host during
> redirection, not in mysqldump or the platform. To avoid it:
> write the dump **inside the container** (`docker exec ... sh -c 'mysqldump ... > /tmp/db.sql'` then
> `docker cp` it out), or pipe without shell redirection, or transcode afterward
> (strip BOM + UTF-16LE→UTF-8 + CRLF→LF). **Always validate with the `grep -c "CREATE TABLE"` check
> above before trusting a dump** — a backup you cannot restore is not a backup. Note the non-root
> `ezyplatform` user also emits a cosmetic `PROCESS privilege` warning during mysqldump; the dump is
> still complete, but it is undocumented-looking and alarming.

If `docker exec` can't find the container name, list it exactly with `docker ps`.
Some setups name the root user differently — if `${DBUSER}` fails, use `root`
with `MYSQL_ROOT_PASSWORD`.

### 2. Volume archive (media + encryption keys)

```bash
# tar the ezyplatform-data volume into a host file using a throwaway container
docker run --rm \
  -v "${PROJECT}_ezyplatform-data":/data:ro \
  -v "${OUT}":/backup \
  alpine tar czf /backup/ezyplatform-data.tar.gz -C /data .

ls -la "${OUT}/ezyplatform-data.tar.gz"
```

Optionally back up the raw MySQL volume too (a faster but less portable copy —
the `.sql` dump above is the portable one):

```bash
docker run --rm \
  -v "${PROJECT}_mysql-data":/data:ro \
  -v "${OUT}":/backup \
  alpine tar czf /backup/mysql-data.tar.gz -C /data .
```

### 3. Copy off-server

```bash
# from your own machine
scp -r user@server:"${OUT}" ./backups/
# or upload to S3/R2
```

Keep at least one copy off the server. Encrypt the archive if it contains
sensitive media — it holds the encryption keys, so treat it as sensitive.

---

## Restore

> **Danger:** restoring overwrites current data. Do it on a staging copy first
> if you can. Never restore onto a live site without a fresh backup of the
> current state.

Assumes a fresh instance with empty volumes (or you have deliberately wiped the
old ones — see the volume warning at the end).

### 1. Restore the database

```bash
# copy db.sql to the server, then pipe it into mysql
docker exec -i "${PROJECT}-mysql-1" \
  mysql -u"${DBUSER}" -p"${DBPASS}" "${DBNAME}" < db.sql
```

### 2. Restore the volume

```bash
# stop the app first so it doesn't write during restore
docker stop "${PROJECT}-ezyplatform-1"

docker run --rm \
  -v "${PROJECT}_ezyplatform-data":/data \
  -v "${OUT}":/backup \
  alpine sh -c "rm -rf /data/* && tar xzf /backup/ezyplatform-data.tar.gz -C /data"

docker start "${PROJECT}-ezyplatform-1"
```

### 3. Verify

```bash
# admin answers and you can log in
curl -s -o /dev/null -w '%{http_code}\n' "https://<admin-domain>/login"
# web answers
curl -s -o /dev/null -w '%{http_code}\n' "https://<web-domain>/"
```

Log in to the admin, check pages render, check media loads, check settings that
were encrypted are readable.

---

## The volume-upgrade trap (read before any restore/upgrade)

`ezyplatform-data:/app/ezyplatform` is a **named Docker volume**. Docker copies
the golden image's content into it **only on the very first start when the
volume is empty**. Consequences:

- Redeploying with a newer image does **not** update files in an existing
  volume — the old binaries stay.
- `down -v` / deleting volumes **destroys** the database and app files. Never
  do it on a live site.
- To truly reset an instance to the new image you must remove the volume (losing
  data) — so always back up first, and prefer the in-app upgrade workflow over
  wiping.

See [docs/dokploy-deployment.md](dokploy-deployment.md#5-backups--safe-upgrades-critical-volume-rule)
for the upgrade procedure.

## The data-backup plugin — read before relying on it (verified 2026-12-01)

The `data-backup` plugin provides scheduled/realtime database backup, but adversarial end-to-end
testing surfaced serious traps the official docs do not mention:

- **Auto-backup is broken out-of-the-box.** The app container ships with **no MySQL/MariaDB CLI**
  (`mysqldump`/`mysql` not found), so the snapshot job fails on a loop — `database-tools.log` shows
  `create database snapshot failed: can not connect to database server by mysql or mariadb client`
  repeating roughly every 10 minutes indefinitely (observed: ~95 failures vs only manual successes).
  Installing `mysql-client` inside the container fixes it, **but the fix is ephemeral** — it vanishes
  when the container is recreated, so it is not a production fix. Treat plugin auto-backup as
  non-functional until the image ships the client.
- **CRITICAL — plugin snapshots embed `CREATE DATABASE` + `USE ezyplatform`.** Unlike the manual
  mysqldump above (which has neither), the plugin's `dump.sql.gz` redirects any restore into the
  production-named database **regardless of the target schema you pipe it into**. Verified: piping
  it into a scratch schema produced 0 tables there and wrote into `ezyplatform` instead. Consequences:
  you **cannot** restore a plugin snapshot into an isolated/side schema for safe testing, and
  restoring one on a live server silently drops/creates/inserts against the live database. Prefer
  the manual dump procedure for anything you need to control.
- **Realtime replication is not self-contained.** It requires REPLICATION privileges the app DB user
  lacks (`RELOAD`, `REPLICATION CLIENT`, `REPLICATION SLAVE`) **plus a separate external backup-server
  product** not part of the plugin, and it is disabled out-of-box. End-to-end realtime replication is
  unverified — do not assume it works.

**Bottom line:** for dependable DR use the manual mysqldump + volume-archive procedure above (with
the Windows-redirection caveat), and treat the data-backup plugin as unproven until the image ships
a MySQL client and you have validated a restore of its artifacts.

## Automating backups

For a fleet, script the above per instance and run it on a schedule (cron on
the host, or a Dokploy scheduled task), shipping archives to S3/R2 with a
retention policy. Test restore quarterly. A backup you have never restored is
not a backup.
