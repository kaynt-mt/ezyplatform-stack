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
  lacks (`RELOAD`, `REPLICATION CLIENT`, `REPLICATION SLAVE`) **plus the external `ezyplatform-backup`
  pull client**, and it is disabled out-of-box. End-to-end realtime replication and point-in-time
  restore are still unverified on this stack — do not assume they work before rehearsal.

## Official realtime backup tooling — verified CLI surface, not yet live-verified here

The external backup server counterpart is now published as the free marketplace tool
`ezyplatform-backup` (not a plugin). It continuously pulls database snapshots, MySQL/MariaDB binlog
or PostgreSQL WAL change logs, and platform files through the `data-backup` plugin's authenticated
admin APIs. The 2026-12-04 Linux amd64 binary is a static Go executable; `ezyplatform-backup
-version` reports `0.0.5` and `--help` confirms these commands:

```bash
./ezyplatform-backup --url https://admin.example.com \
  --access-token-file token.txt --output /secure/backup-dir
./ezyplatform-backup verify --output /secure/backup-dir
./ezyplatform-backup restore-files --output /secure/backup-dir --to /restore/target \
  --at "2026-12-04 01:00:00" --time-source downloaded --dry-run
./ezyplatform-backup purge-files --output /secure/backup-dir --path path/in/ezyplatform --dry-run
```

Operational facts verified from marketplace release notes plus the signed-download binary help:

- `0.0.5` reduces server load: `--wait-seconds` defaults to 60 and `--snapshot-check-seconds` to 120;
  the backup format is unchanged.
- `0.0.4` added `--time-source downloaded` for `restore-files`. Use it when restoring after a suspected
  compromise: it compares the point-in-time against when the backup machine downloaded each change,
  not timestamps a hacked server can forge. The default `changed` preserves old behavior.
- Retention is operator-controlled with `--keep-snapshots`, `--keep-snapshot-days`, and
  `--keep-snapshot-milestones`; deletion decisions are made by the backup machine, not requested by
  the server. `purge-files` can permanently remove selected malware-like file versions, but only after
  stopping the writer for that output.
- `--node-id` can proxy an otherwise unreachable node through the `sites` plugin. Use least-privilege
  credentials and store the token outside Git; prefer `--access-token-file` or
  `EZYPLATFORM_ADMIN_ACCESS_TOKEN` over command-line tokens.
- This is **CLI/artifact evidence only** in this corpus. A live end-to-end pull, binlog/WAL replay,
  database restore, and file point-in-time restore rehearsal remains open; do not replace the manual
  backup layer until that rehearsal passes.

The companion free tool `ezyplatform-scanner` (0.0.1) can scan either a live EzyPlatform home or an
`ezyplatform-backup` store at a point in time. Its help verifies `--home`, `--backup`, `--at`,
`--verify-objects`, `--json`, `--host`, custom trusted-market root keys, and signed market scanner
rules. Exit contract: `0` no change, `1` changed/unverified files, `2` error. Use it after backup and
before restore when compromise is suspected, but treat it as a second opinion rather than proof of
cleanliness.

**Bottom line:** keep the manual mysqldump + volume-archive procedure as the dependable baseline.
Add `ezyplatform-backup` as the realtime/PITR layer only after a sandbox rehearsal proves pull,
verification, scanner output, and restore. Never let the realtime layer be the only copy.

## Automating backups

For a fleet, script the above per instance and run it on a schedule (cron on
the host, or a Dokploy scheduled task), shipping archives to S3/R2 with a
retention policy. Test restore quarterly. A backup you have never restored is
not a backup.
