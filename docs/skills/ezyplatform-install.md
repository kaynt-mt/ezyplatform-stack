# ezyplatform-install (skill)

A **marketplace AI skill** (not a plugin) — the foundational bootstrap runbook plus two installer
scripts (`install.sh` for macOS/Linux, `install.ps1` for Windows) that provision a complete
EzyPlatform on the user's own computer from scratch: a private Azul Zulu JDK 8, a private MySQL 8.x,
the latest EzyPlatform runtime, and the first admin account, with nothing installed system-wide and
no `sudo` in the normal case. This is the **root of the entire skill dependency tree** — nearly
every other `ezyplatform-*` skill (`ezyplatform-develop`, `ezyplatform-vps`, `ezyplatform-vibe-game`,
`ezyplatform-landing-page`, `ezyplatform-admin-customize`) either installs EzyPlatform through it or
assumes an install made by it. It is the second deep-dive in the corpus of a *skill*.

- **Skill library:** id `1627`, slug `cai-dat-ezyplatform`, package name `ezyplatform-install`,
  author Young Monkeys, free (`forSale:false`), published/updated 2026-12-02.
  `https://ezyplatform.com/api/v1/skill-library/skills/1627/package` (zip, 26,993 bytes,
  SHA-256 `6296b95761dcf9e7ab9926a30ada4a6401aaca7808fac9c54ba3cfb2d52f6b80`).
- **Vendored:** this skill is one of the 40 pinned in `upstream.lock.json` (line 15). The live
  `/package` zip's SHA-256 **exactly matches the pin** (verified 2026-12-03), so the copy under
  `skills/upstream/ezyplatform-install/` is byte-for-byte the live skill. No separate download was
  needed for analysis.
- **Depends on:** nothing platform-side — it *creates* the platform. Consumed by `ezyplatform-vps`
  (`vps.py install-platform` invokes `install.sh` over SSH), `ezyplatform-develop` / `ezy-develop`
  (install a *native* copy for compilation), and `ezyplatform-reset-admin-password` (its documented
  recovery path when the generated admin password is lost).
- **Verified:** 2026-12-03. Method: read every shipped file byte-for-byte (`SKILL.md` 15,751 bytes /
  188 LF; `install.sh` 35,186 bytes / 953 LF; `install.ps1` 36,324 bytes / 848 LF — all clean UTF-8,
  **no BOM, LF-only, zero CRLF**); live-probed the external download endpoints the scripts depend on
  (`platforms/latest/download`, the Azul metadata API, the MySQL scrape/download chain) from this
  Windows host; and cross-read the corpus's **real-VPS validation** in
  [`../remote-development.md`](../remote-development.md) §8, which exercised this exact installer's
  native path end-to-end on a real Debian 13 server (homedell, 2026-12-02).
- **Verification status: VERIFIED-VPS (native install decision logic, end-to-end) + VERIFIED-DEV
  (external download endpoints).** The end-to-end native provisioning flow — port picking, JDK
  install, MySQL init, runtime layout, first-boot table creation, `setup_admin` POST, the `RESULT_*`
  contract, loopback-only binding, the `ezyplatform-ctl.sh` verbs — was genuinely executed on a real
  VPS and is documented with evidence. The Docker flavor and the Windows-native (`install.ps1`)
  flavor are artifact-read plus endpoint-probed, not end-to-end-executed here.

> **Scope honesty:** this skill is about provisioning a **fresh** install, so there is nothing to
> "install and activate" on the sandbox — verification here means (a) the scripts are internally
> coherent, (b) every external URL/platform endpoint they call exists and behaves as they assume,
> and (c) the documented decision logic matches observed behavior. The native flow is corroborated
> by the corpus's own real-VPS run. I did **not** re-install or mutate the sandbox; the probes below
> are read-only external-endpoint checks and file reads.

---

## What the skill ships and how the two scripts relate

| | `install.sh` (macOS/Linux/WSL) | `install.ps1` (Windows) |
|---|---|---|
| **Lines / bytes** | 953 / 35,186 | 848 / 36,324 |
| **Commands** | `check` `install` `start` `stop` `status` `uninstall` | identical |
| **State files** | `<dir>/.ezy/state.env` + `secrets.env` (shell `key=value`, mode 600/700) | `<dir>/.ezy/state.json` + `secrets.json` (JSON, ACL-restricted via `Protect-File`) |
| **Default dir** | `$HOME/ezyplatform` | `C:\ezyplatform` |
| **MySQL version source** | scrapes `dev.mysql.com/downloads/mysql/8.4.html?os=<id>` then regexes the version | scrapes `...?os=3` then regexes `mysql-8.4.\d+-winx64.zip` |
| **JDK source** | Azul metadata API, `archive_type=tar.gz`, os = `macos`/`linux`/`linux_musl` | Azul metadata API, `archive_type=zip`, os = `windows` |
| **Charset/collation** | `utf8mb4` / `utf8mb4_unicode_520_ci` | identical |
| **JDBC URL written** | `jdbc:mariadb://127.0.0.1:<port>/ezyplatform?allowPublicKeyRetrieval=true&useSSL=false` | identical (with `\:` escaping of the colons in `setup.properties`) |

The two scripts are deliberate functional mirrors: same command verbs, same exit codes (`0` ok /
`1` error / `3` need), same `RESULT_*` output contract, same `NEED <code>` requirement protocol,
same secret-handling rules (passwords only through `EZY_ADMIN_PASSWORD`/`EZY_DB_PASSWORD` env vars,
never written to a file). The differences are OS-appropriate, not behavioral: `.env`/JSON state
formats, `tar.gz`/`zip` JDK archives, TCP-socket loopback MySQL on Windows vs a Unix-socket +
`--socket` on POSIX, process-detection via `Win32_Process` command-line match on Windows vs PID
files on POSIX.

### Byte-safety of the distributed package

All three shipped files are clean UTF-8, **no BOM, LF-only line endings** (verified byte-level
2026-12-03): zero CRLF anywhere, including `install.ps1`. This matters because `install.ps1` is
meant to be copied to `<dir>\ezyplatform-ctl.ps1` and re-executed, and `install.sh` is the exact
artifact `ezyplatform-vps` `scp`s to a Linux VPS — where the corpus independently documents the
**CRLF-corruption trap** (a Windows-transferred bash script breaks with `set: pipefail: invalid
option name`; `remote-development.md` §8.3). As *distributed* the files are correct; the risk is
only in how a Windows agent re-transfers `install.sh` to a Linux host (it must strip `\r` or use
git/tarball — exactly as `remote-development.md` §7/§8.3 instructs).

---

## The provisioning decision logic — VERIFIED-VPS end-to-end (native)

The corpus's highest-value evidence for this skill already exists: [`../remote-development.md`](../remote-development.md)
§8.2 executed the **native** `install.sh` path non-interactively over SSH on a real Debian 13
(trixie, glibc 2.41) VPS, with `EZY_ADMIN_PASSWORD` set. Every load-bearing behavior the SKILL.md
documents was observed live:

| Script behavior | Live observation on homedell 2026-12-02 | Status |
|---|---|---|
| `check` detects OS/CPU/glibc/package-manager/docker | printed `os=Linux arch=x64 glibc=2.41 package_manager=apt-get distro=Debian 13 (trixie) docker=running` | ✅ VERIFIED-VPS |
| `install` runs to completion non-interactively, prints `RESULT_*` | `RESULT_MODE=native`, `RESULT_ADMIN_URL=http://localhost:9090`, `RESULT_WEB_URL=http://localhost:8080`, `RESULT_ADMIN_ACCOUNT=created`, `RESULT_CONTROL=bash ".../ezyplatform-ctl.sh" start\|stop\|status` | ✅ VERIFIED-VPS |
| first-boot table creation takes minutes | "took a few minutes as documented" | ✅ VERIFIED-VPS |
| loopback-only binding (`server.host=127.0.0.1`) | admin listens on `[::ffff:127.0.0.1]:9090` — secure-by-default is real, not just documented | ✅ VERIFIED-VPS |
| `ezyplatform-ctl.sh status` verbs | `mode=native`, `mysql/admin/web running` — exactly as documented | ✅ VERIFIED-VPS |
| install layout | `ezyplatform jdk logs mysql mysql-data ezyplatform-ctl.sh` at the root; private JDK 8 at `jdk/bin/java` — identical to the Windows dev-site | ✅ VERIFIED-VPS |
| `NEED linux_packages` per distro | **OQ-71 settled for Debian 13**: the only missing package was `libaio1t64` (`sudo apt-get install -y libaio1t64`, one 14.9 kB package was the entire root-requiring step) | ✅ VERIFIED-VPS (Debian 13 only) |

This is decisive: the installer's **internal coherence and documented decision logic are confirmed
correct on a real machine**, not merely self-consistent on reading. The `setup_admin()` POST-redirect
contract, the idempotent re-run design, and the port-picking logic are all implicated by a successful
end-to-end run that produced a working admin.

**The two runtime behaviors the corpus re-confirmed on that fresh install** (relevant because the
skill *produces* this posture): admin `/` → 302 login redirect, anonymous `GET
/api/v1/admins/me/roles` → 401, and the catch-all trap (a missing route returns **200 `text/html`**,
not 404/JSON — "never trust a bare 200"). These are properties of the installed platform, not the
installer, but they are the operating reality a fresh install lands in.

---

## External endpoint verification — the download chain (VERIFIED-DEV on Windows)

The scripts are only as good as the URLs they fetch. I live-probed each from this Windows host
(2026-12-03). Results are mixed — one endpoint is healthy, one is degraded in a way the scripts
partially absorb, and one assumption is silently broken.

### ✅ `https://ezyplatform.com/api/v1/platforms/latest/download` — healthy

Both scripts download the runtime from `https://ezyplatform.com/api/v1/platforms/$VERSION/download`
(`latest` by default). **Verified:** a ranged GET returns **HTTP 206 `application/zip`** — a real,
ranged zip artifact, exactly what `install.sh`'s `download()` (curl `-fL`) and `install.ps1`'s
`Invoke-Download` expect. This is the single most important URL in the skill and it is live and
correct.

### ✅ Azul Zulu JDK 8 metadata API — healthy

`install.ps1` queries `https://api.azul.com/metadata/v1/zulu/packages/?java_version=8&os=windows&
arch=x64&archive_type=zip&...&page_size=1` and reads `download_url` + `package_uuid`, then fetches
the SHA-256 from a second per-package call. **Verified:** the API returns a valid package —
`zulu8.98.0.201-ca-jdk8.0.514-win_x64.zip`, `java_version 8.0.514`, both `download_url` and
`package_uuid` present. The two-step (list → per-package sha256) flow the script implements matches
the API's real shape. The checksum-verify-then-install logic is sound against the live API.

### ⚠ `dev.mysql.com` version-discovery scrape — **broken; the script silently falls back every time**

This is the deep-dive's genuine **new finding**, not documented anywhere in the corpus or the skill.
Both scripts try to discover the current MySQL version by scraping the download page and regexing a
filename, falling back to a hardcoded `MYSQL_FALLBACK_VERSION="8.4.13"` when the scrape yields
nothing. **The scrape never succeeds, so the fallback is always used.** Evidence:

1. **The static HTML does not embed the version the regex wants.** `curl
   https://dev.mysql.com/downloads/mysql/8.4.html?os=3` (Windows) returns **200** with a 31,766-byte
   page that *is* the real download page (contains "MySQL Community") — but the version strings it
   embeds are **four-part**: `mysql-8.4.13.1-winx64.zip`. The `install.ps1` regex is
   `mysql-8\.4\.\d+-winx64\.zip` (three-part `8.4.\d+`). I confirmed in isolation:
   `[regex]::Match("mysql-8.4.13.1-winx64.zip", "mysql-8\.4\.\d+-winx64\.zip")` → **no match**. The
   regex can never match a `8.4.x.y` four-part version, so even when the page *does* embed a version,
   the scrape produces nothing.
2. **The Linux page embeds nothing at all.** `...?os=2` (Linux, 37,816 bytes) contains **zero**
   `mysql-8.4.x-linux` strings — the version list is rendered dynamically (JavaScript), absent from
   the static HTML. `install.sh`'s `latest_mysql_file` grep therefore always returns empty.
3. **A User-Agent makes it worse, not better.** `dev.mysql.com` returns **403** to `curl`/`Invoke-
   WebRequest` carrying a browser UA, but **200** to a bare curl. This is backwards from the usual
   bot-mitigation posture and means there is *no* UA a user agent can set that both passes the edge
   and yields the version. (Note: `install.ps1`'s scrape uses `Invoke-WebRequest` with no explicit
   UA → PowerShell's default, which got 403 on this host; `install.sh`'s bare `curl -fsSL` got 200
   but with the un-parseable content above.)

**Why this is not (today) a user-facing failure:** the hardcoded fallback `mysql-8.4.13` is, as of
2026-12-03, the **latest** 8.4 release — `8.4.14`/`8.4.15`/`8.5.0`/`8.6.0` all return **404** on the
CDN. And the fallback download chain itself is sound: `dev.mysql.com/get/Downloads/MySQL-8.4/
mysql-8.4.13-winx64.zip` 302-redirects to `cdn.mysql.com//Downloads/...`, and the archive CDN
(`cdn.mysql.com/archives/mysql-8.4/mysql-8.4.13-winx64.zip`) serves a genuine zip (**206
`application/zip`, first bytes `50 4B 03 04` = PK zip magic**). The Linux artifacts
(`mysql-8.4.13-linux-glibc2.28-x86_64-minimal.tar.xz`, `-aarch64.tar.xz`) likewise return 206 on the
archive CDN. So the install *works* — but entirely because the pin happens to be current, not because
discovery works. **The version-discovery code is dead in practice.** Risk: the day Oracle publishes
`8.4.14` and retires or moves `8.4.13` off the archive CDN's fast path, the install does not
auto-track latest — it is pinned to whatever `MYSQL_FALLBACK_VERSION` was when the skill shipped,
and silently so. This is registered as an open question below.

> **Honesty note on scope:** this finding is about the *discovery* mechanism. The corpus's homedell
> VPS install (§8.2) succeeded precisely because the fallback chain is sound — it would have used
> `mysql-8.4.13-linux-glibc2.28-x86_64-minimal.tar.xz` from the CDN, which is verified-present above.
> So the broken scrape does not contradict the VERIFIED-VPS outcome; it explains *which* version that
> install actually fetched and why.

---

## The platform/endpoint assumptions embedded in the scripts — cross-checked

Beyond external downloads, the scripts assume specific things about the platform they install. These
are corroborated by the corpus rather than independently re-probed (the sandbox must not be
re-installed):

- **`POST /setup-admin` form contract** — `setup_admin()` POSTs `username`/`email`/`password` to
  `/setup-admin?lang=<lang>` and treats the form no longer returning 200 as proof of creation. The
  corpus independently documents `/setup-admin` as the unauthenticated first-admin form that
  **closes (redirects) once the first admin exists** (`security-hardening.md`, `verification-
  playbook.md` §0, `core-admin-api.md`). The installer's detection logic (200 → fill form; not-200 →
  admin already exists) matches the documented platform behavior. ✅ consistent.
- **`cli.sh start <target>` / PID files** — POSIX process control rides the distribution CLI
  (`bash cli.sh "start admin"`) and `.runtime/<target>_server_instance.pid` files; Windows uses
  `cli.bat "console <target>"` + `Win32_Process` command-line matching on `ezyplatform.admin.
  AdminStartup` / `ezyplatform.web.WebStartup`. The corpus confirms `cli.sh`/`cli.bat` are the real
  distribution CLI (`research/ezyplatform-blogs/van-hanh.md` runs `bash cli.sh "console admin"` then
  `"start admin"`). ✅ consistent.
- **`settings/setup.properties` + the bundled MariaDB driver** — the scripts write
  `datasource.jdbc_url`/`driver_class_name=org.mariadb.jdbc.Driver`/`username`/`password` +
  `tables.create_manually=false`. This matches the manual-install path the corpus documents
  (`van-hanh.md`: "edit the datasource in `settings/setup.properties`"). ✅ consistent.
- **Loopback-only default with `--public` opt-out** — confirmed real on the VPS (admin bound to
  `[::ffff:127.0.0.1]`). The `--public` flag flipping `server.host` to `0.0.0.0` is the documented
  escape hatch. ✅ VERIFIED-VPS.

---

## The Docker flavor — artifact-only (not executed here)

The `--docker` path writes a self-contained `docker-compose.yml` + `.env` with two services —
`mysql:8.4` (not exposed to the host) and `youngmonkeys/ezyplatform-only` — publishing admin/web on
the bind host only, data in the named volumes `mysql-data`/`ezyplatform-data`, `restart:
unless-stopped`. This is corroborated artifact-for-artifact by `remote-development.md` §1.2 (which
read the same `write_docker_files()`), and `remote-development.md` notes the image is the *upstream*
`youngmonkeys/ezyplatform-only` (amd64+arm64), distinct from the stack's own `ezyplatform-stack/core`
image built from `.upstream/ezyplatform-docker`. I did **not** execute the Docker flavor end-to-end
(the sandbox is itself a Docker stack and must not be mutated), so the Docker path is 🫙
artifact-read with corroborating corpus analysis, not live-verified by me. The one live-probed
supporting fact — that the runtime download and JDK/MySQL endpoints it indirectly relies on are
reachable — is verified above.

A notable internal-coherence point: `write_docker_files()` sets `EZY_SOCKET_START: "false"` and
`depends_on.mysql.condition: service_healthy` with a real `mysqladmin ping` healthcheck, and
`fix_docker_web()` handles the race where the web lane starts before the database is ready (web
returns 404 → restart the ezyplatform container once). This is genuine operational knowledge of a
real first-boot race encoded into the script — the kind of detail that only exists because the
author hit it.

---

## Reuse vs own — the composable-behavior analysis

The corpus's highest-value question is what this skill reuses vs rebuilds.

- **It builds nothing platform-side** — it *is* the bootstrap that creates the platform. Its entire
  footprint is client/host-side: download, verify checksums, unzip, write config, spawn processes.
- **It reuses the platform's own first-admin form** rather than inventing a provisioning API —
  `setup_admin()` drives the same `/setup-admin` a human would use in a browser. This is the correct
  composition: no parallel admin-creation path, no privileged backdoor. Combined with the corpus's
  programmatic-token finding (`POST /api/v1/login` yields a token — `remote-development.md` §8.4),
  the whole arc install → first-admin → token → operate is **fully scriptable with zero manual UI
  steps**, which is exactly what the pure-remote model needs.
- **It is itself the reuse contract for the rest of the skill tree.** The `<dir>/.ezy/` state +
  `ezyplatform-ctl.sh|.ps1` control script + private `jdk/` layout is the *interface* every other
  skill codes against: `ezyplatform-develop`'s `ezydev` reads `--dir` of "an install made by
  ezyplatform-install"; `ezyplatform-landing-page`/`ezyplatform-admin-customize` know to find JDK 8
  in `<install dir>/jdk`; `ezyplatform-reset-admin-password` documents "EzyPlatform home is
  `<dir>/ezyplatform`, Java is `<dir>/jdk`". The skill's real product is not the install — it is the
  **standardized install layout** the ecosystem depends on.
- **Self-copying control script** — the installer copies *itself* to `<dir>/ezyplatform-ctl.sh` and
  detects (via its own filename) when it is being run as the control script vs the installer, defaulting
  `--dir` to its own parent. A small, correct piece of self-referential design.

---

## What the skill does NOT do / gaps / open questions

| Gap / question | Status |
|---|---|
| MySQL **version-discovery scrape is broken** (regex can't match 4-part `8.4.x.y` on Windows; Linux page embeds no version in static HTML) — script always uses hardcoded `MYSQL_FALLBACK_VERSION=8.4.13` | ✅ **VERIFIED-DEV finding** (this deep-dive) — but the *consequence* is open: see OQ below |
| Will the install track a post-`8.4.13` MySQL, or is it silently pinned? | ❓ OPEN — depends on whether Oracle keeps `8.4.13` on the archive CDN and whether the skill is re-pinned. Cheapest verification: re-probe the CDN when a new 8.4.x ships. The scrape being dead means there is no auto-tracking regardless. |
| Docker flavor end-to-end (`--docker` compose stack comes up healthy) | 🫙 artifact-only — corroborated by `remote-development.md` §1.2 reading of the same code, not executed by me (sandbox must not be mutated) |
| Windows-native `install.ps1` end-to-end (a real Windows install) | 🫙 artifact-only + endpoint-probed — the JDK/MySQL download endpoints it hits are verified reachable from Windows, but I did not run a full Windows install |
| macOS paths (`macos13/14/15`, Intel vs Apple Silicon version selection, `xattr -dr com.apple.quarantine`) | 🫙 artifact-only — no macOS host available; the version-selection branching reads correctly but is unexercised |
| Multi-distro `linux_packages` variance | ❓ partially open — VERIFIED-VPS for Debian 13 (only `libaio1t64` missing); Fedora/RHEL/older-Ubuntu package names still per-distro unverified (carried over from `remote-development.md` §8.5) |
| Does `install` correctly handle an external `--db-url` database end-to-end? | ❓ unknown — the branch reads coherently but neither the VPS run nor this deep-dive exercised it |
| The `--public` bind (`0.0.0.0`) exposure posture | 🫙 artifact — the flag flips `server.host`; secure-by-default (loopback) is VERIFIED-VPS, but the public path was not and should not be live-tested without a firewall review |

---

## Relationship to the rest of the corpus

- [`../remote-development.md`](../remote-development.md) is the authoritative companion — it *uses*
  this skill for VPS provisioning and contains the end-to-end VPS validation this deep-dive cites.
  The two documents are complementary: that one validates the install *in service of remote
  development*; this one verifies the skill *as a marketplace artifact* and adds the endpoint-level
  Windows/MySQL-scrape findings.
- The skill's `/setup-admin` assumption connects to the security posture in
  [`../security-hardening.md`](../security-hardening.md) (`/setup-admin` is a sensitive unauthenticated
  window until the first admin exists — the installer's job is to close it fast, which it does).
- The CRLF-corruption trap documented in `remote-development.md` §8.3 is directly relevant to anyone
  transferring `install.sh` from Windows to Linux — the file as distributed is LF-clean, so any CRLF
  is introduced by the transfer, not the artifact.

---

## Evidence log — 2026-12-03

1. Read all three vendored files byte-for-byte; confirmed UTF-8/no-BOM/LF-only/zero-CRLF on each
   (`SKILL.md` 15,751 B/188 LF; `install.sh` 35,186 B/953 LF; `install.ps1` 36,324 B/848 LF).
2. Confirmed the vendored copy is the live skill: `GET /api/v1/skill-library/skills/1627/package`
   and `/download` both return **byte-identical** zips (SHA-256
   `6296b95761dcf9e7ab9926a30ada4a6401aaca7808fac9c54ba3cfb2d52f6b80`), and that hash **exactly
   matches the `upstream.lock.json` pin** — so `/package` ≡ `/download` ≡ the vendored copy.
3. Confirmed the skill-library JSON schema trap firsthand on id 1627: the item has **no top-level
   `name`** key (use `title`/`slug`), `productCode` is `null`, pricing is `forSale:false` +
   `originalPrice` — different shape from the plugin marketplace. (Also confirmed a single-skill GET
   `/skills/1627` returns the HTML not-found page, not JSON — the list endpoint is the correct one.)
4. Live-probed `https://ezyplatform.com/api/v1/platforms/latest/download` → **206
   `application/zip`** (ranged) — the runtime download is healthy.
5. Live-probed the Azul Zulu JDK 8 metadata API (windows/x64/zip) → valid package
   `zulu8.98.0.201-ca-jdk8.0.514-win_x64.zip`, `download_url` + `package_uuid` present.
6. **Live-probed the MySQL scrape chain and found it broken:** `dev.mysql.com/...?os=3` static HTML
   embeds only the 4-part `mysql-8.4.13.1-winx64.zip` (regex `mysql-8\.4\.\d+-winx64\.zip` cannot
   match — confirmed in isolation); `...?os=2` embeds zero linux version strings; the page 403s a
   browser UA but 200s bare curl. Fallback chain verified sound instead:
   `dev.mysql.com/get/Downloads/MySQL-8.4/mysql-8.4.13-winx64.zip` 302→cdn, `cdn.mysql.com/archives/
   mysql-8.4/mysql-8.4.13-winx64.zip` → 206 `application/zip` with PK zip magic `50 4B 03 04`; the
   linux minimal tarballs return 206; `8.4.14`+ all 404 (so `8.4.13` is currently latest).
7. Cross-read `remote-development.md` §8.2/§8.4/§8.5 — the native install path validated end-to-end
   on a real Debian 13 VPS (homedell 2026-12-02), including loopback binding, `RESULT_*` contract,
   `ezyplatform-ctl.sh` verbs, layout, and OQ-71 (only `libaio1t64` missing on Debian 13).

No sandbox mutation performed; all probes read-only or external-endpoint-only. No credentials used
or printed.

[Back to the skill index](README.md) · [Skill catalog](../../skills/README.md) · [Plugin catalog](../plugins/README.md)
