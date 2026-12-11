# Pure remote development on a VPS — the agent-operates-EzyPlatform-from-nowhere model

> **Track A — how-to / using / operating** *(mixed — primary A)*. Primarily a runbook for the remote operating model. It is evidence-disciplined and registers unverifiable guesses as Track B open questions — see the Track B docs in the [docs index](README.md#the-two-research-tracks).

This is the runbook for the operating model where **the AI agent's local machine has nothing
EzyPlatform on it** — no plugin source it must compile locally, no JDK, no Maven, no running
platform. The agent reasons and edits locally, pushes *source* to a remote VPS over the network,
and the VPS does **all** compiling, building, running, and hosting. The VPS is the combined
build-host + runtime-host; the local machine is purely where the agent's reasoning/editing happens.

This document covers all three scopes for **both** deployment flavors (Docker-based VPS and
native/non-Docker VPS), with the evidence discipline the rest of the corpus uses: verified facts
carry evidence, unverifiable guesses are registered in [open-questions.md](open-questions.md).
Where a claim cannot be verified without a real VPS it is marked **[UNVERIFIED-VPS]** and
registered as an open question — it is never presented as fact.

> **Read this first: the one-sentence mental model.** The agent needs exactly **two** network
> channels to the VPS: **SSH** for provisioning/builds/restarts/logs, and **HTTPS (admin REST +
> MCP)** for everything content/settings/runtime — and a surprisingly large fraction of the work
> (including deploying a built plugin zip) needs *only* HTTPS. The ideal posture minimizes SSH.

> **Related: the maintainer ships a skill for the content-operation half of this.** Young Monkeys'
> free `ezyplatform-vps` skill (skill-library id 1676) is production tooling for building/changing a
> site directly on a VPS over SSH — but it is scoped to content/theme/plugin operations for a
> non-technical user and **explicitly defers custom Java to a build machine**, whereas this document
> covers the full lifecycle *including* server-side compilation. See
> [remote-development-maintainer-skill.md](remote-development-maintainer-skill.md) for the full
> comparison — including its cleaner SSH-mediated loopback-admin posture (§1.5) and its
> browser-approved auth model vs. the `/api/v1/login` automation path.

---

## 0. Evidence status of this document

**Updated 2026-12-02: the remote part is now verified against a real VPS.** The network/SSH
orchestration and the full pure-remote loop were validated end-to-end on **homedell** — a real
Debian 13 (trixie) server reached over Tailscale SSH — using an isolated install at
`~/ezyplatform-remote` (carefully separated from the server's production dokploy/goclaw workloads,
which were never touched). See **§8 Real-VPS validation log** for the execution evidence. The
`[UNVERIFIED-VPS]` markers that remain in the body below are only for the small number of items
that genuinely could not be exercised even on a real VPS (multi-distro package variance,
provider-specific firewall tooling); everything else is now backed by real remote execution.

The original (pre-VPS) evidence-status note: the *mechanism* (install scripts, REST endpoints, CLI
behavior, the build contract) was execution-verified against local dev environments (the native
dev-site at `C:\ezyplatform-dev-site` and the Docker sandbox at `D:\ezyplatform-sandbox`) and is
environment-independent. The real-VPS run confirmed that mechanism behaves identically on a remote
host — and surfaced a small number of genuine remote-only findings (CRLF corruption, transport
asymmetry, the programmatic-token path) that local testing could never have revealed.

**Verified anchors used throughout (all re-confirmed during this research 2026-12-01):**

- The native install layout is identical on Windows and Linux — confirmed live: the dev-site
  `C:\ezyplatform-dev-site` contains `jdk/`, `mysql/`, `mysql-data/`, `ezyplatform/`, `dev/`,
  `logs/`, `.ezy/`, and `ezyplatform-ctl.ps1`, exactly mirroring the Linux layout the installer
  documents (`~/ezyplatform` with `ezyplatform-ctl.sh`). The runtime home contains `cli.sh`
  (confirmed present even on Windows) — `cli.sh` is the cross-platform runtime control surface.
- `/api/v1/admins/me/roles` returns `401` anonymous on the dev-site — auth enforcement is real.
- The HTML catch-all trap is real and was re-confirmed live: on the dev-site (which does **not**
  have the graphql plugin installed), `GET /graphql/api/v1/mcp/tools` returns **HTTP 200 with
  `Content-Type: text/html`** (a 133 KB SPA shell), not JSON — the route does not exist, and the
  platform's catch-all masks that with a 200. **Never read a bare 200 as success.**

---

## 1. The network model — what the agent actually needs

Two channels, two very different exposure profiles:

| Channel | What it is | Needed for | Exposure |
|---|---|---|---|
| **SSH** (`scp`/`rsync`/remote shell) | shell on the VPS | provisioning, installing the toolchain, compiling plugins, restarts, reading logs, firewall/nginx setup | full shell = full host; key management burden |
| **HTTPS admin REST + MCP** | the platform's own APIs, bearer-token authenticated | content, settings, appenders, plugin lifecycle, **deploying a built zip**, MCP-driven operations | a single authenticated API surface; can be further restricted at the edge |

The central recommendation (developed in §7) is a **hybrid that minimizes SSH**: use SSH for the
one-time provisioning and for builds/restarts/logs, use HTTPS API/MCP for everything day-to-day.
Several high-value operations — including *deploying the built plugin zip* — are pure-HTTPS once
the zip exists, so SSH is not on the critical path for the code→deploy loop's final step.

---

## Scope 1 — VPS provisioning (initial setup)

Both flavors are driven by the **same upstream installer** the corpus already documents, which is
a single POSIX bash script that detects the OS and does everything inside one self-contained folder.
This is the single most important provisioning fact: **the install is already non-interactive-capable
and self-contained**, which is exactly what remote-over-SSH needs.

### 1.1 The installer primitive (both flavors share it)

The upstream `ezyplatform-install` skill ships `scripts/install.sh` (macOS/Linux) and
`scripts/install.ps1` (Windows). For a Linux VPS you use `install.sh`. Verified behaviors
(read directly from the pinned script in `skills/upstream/ezyplatform-install/scripts/install.sh`):

- **Everything inside one folder** — default `~/ezyplatform` on Linux, override with `--dir`.
  Nothing is installed system-wide and **no `sudo`/root is needed in the normal case** (the only
  exception is missing system libraries, see `linux_packages` below). This is ideal for a VPS:
  the whole install is one directory you can wipe.
- **Self-contained components:** a private Azul Zulu JDK 8 (checksum-verified), a private MySQL
  (version depends on OS/CPU — MySQL 8.4 on Linux), the latest EzyPlatform runtime downloaded from
  `https://ezyplatform.com/api/v1/platforms/latest/download` (or `--version x.y.z`), random DB
  passwords, a random `encryption-keys.txt`. State and secrets live in `<dir>/.ezy/`.
- **Commands:** `check`, `install`, `start`, `stop`, `status`, `uninstall` — same verbs on both OSes.
- **Idempotent:** re-running `install` skips finished steps and retries failed ones; secrets and
  ports are reused. This makes it safe to drive from a script that may be re-run.
- **The control script:** the installer copies itself to `<dir>/ezyplatform-ctl.sh` — the
  start/stop/status entry point used for the lifetime of the install (this is the exact Linux
  equivalent of the `ezyplatform-ctl.ps1` the corpus documents for Windows).
- **First admin creation is built in:** `setup_admin()` POSTs the setup form to
  `/setup-admin?lang=<lang>` with `username`/`email`/`password` once admin answers, then verifies
  the form no longer returns 200 (i.e. the admin now exists). The password comes only through the
  `EZY_ADMIN_PASSWORD` env var, or the script generates one and prints it once in
  `RESULT_GENERATED_ADMIN_PASSWORD`.

### 1.2 Docker flavor — install Docker + the compose stack remotely

The installer supports a Docker mode with `--docker`. Verified from `write_docker_files()` +
`start_docker()`:

- It writes a self-contained `docker-compose.yml` + `.env` in `<dir>` with two containers:
  `mysql:8.4` (**not exposed to the host**) and `youngmonkeys/ezyplatform-only` (the published
  amd64+arm64 image — note: this is the *upstream* image, distinct from the stack's own
  `ezyplatform-stack/core` image built from `.upstream/ezyplatform-docker`).
- Data lives in the Compose project's named volumes `mysql-data` and `ezyplatform-data`.
- Admin/web ports are published on the bind host only (see §1.4).
- Containers restart automatically with Docker (`restart: unless-stopped`).

**Exact remote steps (Docker flavor):**

```
# 1. install Docker on the VPS (the corpus's docker_setup.py uses the official get.docker.com
#    script for Linux — this is the one step that needs root):
ssh root@<vps> 'curl -fsSL https://get.docker.com | sh && systemctl enable --now docker'
#    (then either run subsequent steps as root, or add a user to the docker group:
#     usermod -aG docker <user>  — requires re-login)

# 2. fetch the installer and run it in Docker mode, non-interactively:
ssh <user>@<vps> 'bash install.sh install --docker \
  --admin-email "<email>" --admin-user "<username>" --lang en'
#    EZY_ADMIN_PASSWORD passed as an env var, or let it generate one
```

**Can this be driven non-interactively over SSH? Yes — with caveats.** The `install` command itself
takes all inputs as flags/env and prints `RESULT_*` lines; it does not prompt. **However:**
- The corpus's higher-level `ezy new`/`docker_setup.ensure` wrapper *does* prompt (`ask_yes`)
  unless `--yes` is passed — but that wrapper is for the *local* machine's Docker, not the VPS.
  On the VPS you drive `install.sh` directly, which has no interactive prompts in `install` mode.
- The only blocking conditions are the `NEED` exits (exit code 3): `linux_packages` (missing
  `libaio`/`libnuma`/`ncurses`/`xz`/`curl` — needs `sudo apt-get install -y ...`),
  `docker_not_running`, `docker_not_installed`, `vc_runtime` (Windows-only). On a fresh Linux VPS
  you must pre-install those system packages with sudo **before** the install — a genuine
  root-requiring step. **[UNVERIFIED-VPS]** the exact package set varies by distro; the installer
  prints the precise `NEED linux_packages` line naming them at runtime.

### 1.3 Native flavor — MySQL + JDK 8 + EzyPlatform directly on the VPS

This is the flavor the corpus's build contract actually requires for plugin compilation (see
Scope 2). The native install is the **default** mode of the same `install.sh` (omit `--docker`).
From `install_command()`:

```
install_jdk            -> private Azul Zulu JDK 8 in <dir>/jdk
install_mysql_binaries -> private MySQL in <dir>/mysql + mysql-data/
setup_mysql            -> database ezyplatform, user ezyplatform, random passwords,
                          listens only on 127.0.0.1 on first free port 3306..3399
install_ezyplatform    -> runtime in <dir>/ezyplatform, writes settings/setup.properties
                          using the bundled MariaDB driver, allowPublicKeyRetrieval=true&useSSL=false
start_native           -> starts mysql, admin, waits (first boot creates tables, up to ~7 min), web
setup_admin            -> creates the first admin through /setup-admin
```

**The Linux/native equivalent of `ezyplatform-ctl.ps1` is `ezyplatform-ctl.sh`** — confirmed it is
a byte-copy of `install.sh` placed at `<dir>/ezyplatform-ctl.sh` (mode 700). It is invoked as
`bash <dir>/ezyplatform-ctl.sh start|stop|status`. This is *the* answer to "what is the Linux
equivalent of the Windows control script" — same script, same verbs.

**Exact remote steps (native flavor):**

```
# 1. pre-install system libraries (the ONE root-requiring step), Ubuntu 24.04+ example:
ssh root@<vps> 'apt-get update && apt-get install -y libaio1t64 libnuma1 libncurses6 xz-utils curl'
#    (libaio1 on older Ubuntu/Debian; dnf install libaio numactl-libs ncurses-libs xz on Fedora/RHEL)

# 2. run the native install as a non-root user, non-interactively:
ssh <user>@<vps> 'EZY_ADMIN_PASSWORD="<password>" bash install.sh install \
  --admin-email "<email>" --admin-user "<username>" --lang en'
```

**What is Linux-generalizable from `docs/reference-plugin-build.md` §6 (the Windows runbook):**
The Windows runbook's *structure* — install runtime+toolchain → `dev setup` → `dev check` → build
on native, test on Docker — is fully generalizable; only the driver shell differs. On Linux there
is **no Git-Bash/PowerShell friction at all**: the upstream `ezydev.sh` is the native implementation
(Windows routes through `ezydev.ps1`). Every Windows-specific workaround documented in
`reference-plugin-build.md` §2 (the `%1 is not a valid Win32 application` error, the
trailing-backslash `-Out` corruption, the `dev run --` passthrough ambiguity) is **Windows-only**
and simply does not exist on Linux — a Linux VPS is the *clean* path. This is a strong argument
for the native Linux flavor for the build host.

### 1.4 Ports, firewall, and what the lanes bind

**Default binding is loopback-only — verified.** Both flavors bind to `127.0.0.1` by default
(`BIND_HOST="127.0.0.1"` in the installer; the compose stack publishes `127.0.0.1:9090`/`8080`).
The installer's `--public` flag sets `BIND_HOST="0.0.0.0"` to listen on all interfaces.

**Port assignments:**
- Admin: `server.port` in `<home>/admin/settings/config.properties`, default **9090** (first free
  in 9090..9190).
- Web: `server.port` in `<home>/web/settings/config.properties`, default **8080** (first free in
  8080..8180).
- Socket (optional): ports `3005`, `2208`, `2812/udp` — **do not expose** unless required
  (SECURITY.md / dokploy-deployment.md).
- MySQL: bound to `127.0.0.1` only, never exposed.

**The critical production posture (execution-verified in security-hardening.md):** on a real VPS
you must **not** expose the admin lane to the open internet. The verified reasons are severe:
no brute-force lockout by default, CORS reflects any origin with credentials, and — most
critically — the ezysupport host-control surface is an authenticated **command-injection-to-root**
(§security-hardening 7a) reachable by any host-control-granted credential. The recommended posture
is to terminate TLS at a reverse proxy and protect the admin domain behind Cloudflare Access / IP
allowlist / VPN / BasicAuth.

**Firewall:** for the HTTPS-terminated model, only ports **80/443** (the reverse proxy) need to be
public; admin/web lanes stay on `127.0.0.1` behind the proxy. SSH (port 22 or a custom port) should
be key-only and ideally restricted to the agent's egress IPs. **[UNVERIFIED-VPS]** the exact
firewall tooling (ufw/security-group) is VPS-provider-specific.

### 1.5 TLS/HTTPS termination — nginx, ezysupport-managed, or reverse proxy

There are **three** distinct answers, and they are not interchangeable:

1. **ezysupport-managed nginx + certbot (the platform-native answer, bare-metal-first).**
   EzySupport can install/manage nginx and certbot **from within the admin UI** — write per-domain
   nginx config, test, reload, and issue Let's Encrypt certificates, with `${domain}`/`${serverPort}`
   templating (verified in the mirrored official docs `ezysupport/14` and `/15`). **But this assumes
   the platform controls the *host* nginx** — open-questions.md #25 confirms `/nginx/check` literally
   executes shell on the host (`nginx: command not found` inside a compose container), i.e. this is a
   **bare-metal/native design, not a Docker one**. ⚠ **Security-critical caveat:** security-hardening.md
   §7 proves this same host-control surface is a command-injection-to-root. So while ezysupport-managed
   TLS is the *documented native path*, the corpus's own security verdict is **never grant host-control
   operationally** — meaning you should set up nginx/certbot yourself over SSH, not through this surface.

2. **External reverse proxy you control (the recommended answer).** Terminate TLS at nginx/Traefik/
   Caddy/*Cloudflare* that you configure over SSH (or that a platform like Dokploy/Cloudflare manages),
   proxying to the loopback admin/web lanes. This is the model dokploy-deployment.md uses (Traefik +
   Let's Encrypt, dual domains `site-a.example.com`→8080 and `site-a-admin.example.com`→9090) and it is
   the only model consistent with the security-hardening guidance (you can override the bad CORS/headers
   at the proxy). **Cloudflare lesson (hard-won, from dokploy-deployment.md):** Cloudflare Universal SSL
   covers only single-level subdomains — use `site-a.example.com` / `site-a-admin.example.com`, never
   `admin.site-a.example.com`.

3. **No TLS / SSH-mediated loopback (a first-class primary posture, not just a minimal one).** If the
   agent reaches the admin API through SSH — whether a manual SSH tunnel, or a helper that runs *on*
   the VPS and talks to `127.0.0.1` — the lanes can stay on loopback with no public TLS at all, **and
   the admin never needs to be exposed to the internet at all**. This is arguably the *most* secure
   posture: SSH is already the authenticated, encrypted transport, so the HTTP hop being plain
   loopback is fine, and there is no certificate to provision or attack surface to expose. The
   maintainer's `ezyplatform-vps` skill uses exactly this model in production (its VPS-side helper
   hits `http://127.0.0.1:<admin_port>` for everything) — proof it is fully capable, not a fallback.
   **The TLS "hard constraint" in §2.4 applies only to the *direct-from-the-agent-machine* pure-REST
   path** (credentials crossing the public internet); it does **not** apply to this SSH-mediated path.
   Choose this when SSH is already in use for builds/provisioning (it usually is); choose the
   reverse-proxy-TLS model when you need the admin API reachable without SSH (e.g. non-technical
   users, or agents without SSH keys). See
   [remote-development-maintainer-skill.md](remote-development-maintainer-skill.md) §3.1.

---

## Scope 2 — remote build + deploy of a plugin

This is the core loop: the agent writes plugin source (locally, in memory/files), gets it onto the
VPS, compiles it there, deploys/activates it. The decisive facts, all verified:

### 2.1 The build contract — compilation MUST happen on a native install, never in Docker

**Verified and non-negotiable:** you cannot build a Java plugin inside the Docker runtime. The
`require_home()` function in `ezydev.sh` explicitly refuses a Docker install for development:

```
need native_install "EzyPlatform at $INSTALL_DIR runs in Docker; development needs a native
install: run ezyplatform-install with --dir <another folder> (without --docker)..."
```

So **the build host must be a native install**. This has a direct consequence for the deployment
flavor decision:

- **Native flavor VPS:** one install is simultaneously the build host AND the runtime host. Simplest.
- **Docker flavor VPS:** you need *two* things on the VPS — the Docker runtime (the test/serve
  target) AND a separate native install purely for compilation. The corpus already documents this
  exact split (build on native, test on Docker, separate ports/databases).

**What the build needs on the VPS** (all present after `ezy dev setup`, verified in `dev check` output):
JDK 8, Maven, the development SDK (`ezyplatform-sdk`), and the dev libraries matching the target
runtime. `ezydev.sh`'s `setup_command()` downloads and wires all of them into `<dir>/dev/`. **Yes,
the VPS needs JDK+Maven — but the installer/dev-setup provisions them privately**, nothing system-wide.

**The build reuses the platform's own classpath.** Verified: the dev libraries are the platform's own
artifacts (`dev_libs=ok parent=0.0.2` in `dev check`), the SDK builds against the installed runtime,
`dev link` adds `system`-scoped dependencies to *installed* plugin jars, and `find-class`/`decompile`
introspect the installed jars directly. So yes — compilation on the VPS reuses the platform's own
classpath by design.

### 2.2 What `dev export` / `dev build` actually do — and that they can run on the VPS

Verified by reading `export_command()` in `ezydev.sh`:

```
bash export.sh        # mvn clean install for reactor/sdk/admin/web (-Pexport,!test),
                      # then ezy.sh package + ezy.sh export — writes into the NATIVE runtime
activate_project()    # for each exported module: sh cli.sh "activate <type> <name>"
restart_command()     # stop_target web/admin; start via ezyplatform-ctl.sh or cli.sh
```

**Every step is a server-side shell operation.** `activate`/`start`/`stop` all go through
`sh cli.sh` *inside the runtime home* (`cli()` does `cd "$EZ_HOME" && sh cli.sh "..."`). There is
no local-machine dependency anywhere in the build+deploy path — the toolchain is bash + JDK + Maven
+ the SDK, all of which live on the VPS. **So yes, `ezy dev`/`dev build`/`dev export` can run
entirely on the VPS.** The `ezy dev` CLI is itself just a bash script (`ezydev.sh`) — it is
OS-independent and runs wherever bash + the dev toolchain exist.

**Important nuance on what `dev export` does to the runtime:** it activates modules and restarts
the runtime *by default* (use `--no-restart` / the package-only path to avoid it). On Linux it can
hot-swap jars; the "stopping admin and web so Windows can replace their files" log line is
Windows-specific (Windows locks loaded jars) and does not apply on Linux. So the Linux VPS build
loop is *less* disruptive than the Windows one the corpus documents.

### 2.3 Getting source onto the VPS — scp/rsync/git push/sftp

The repository now provides `scripts/vps-sync.py` for the recommended git-archive-over-SSH transport. It is intentionally narrow: committed source only, server-side build through self-bootstrapping `ezydev.sh`, and identical invocation on Linux/macOS/Windows. Honest evaluation of the generic options:

| Method | Verdict for an agent |
|---|---|
| **git push** (VPS as a git remote, or via a forge) | **Best for reproducibility + audit.** The agent commits locally, pushes, the VPS pulls/clones. Gives versioning, rollback, and a clean source-of-truth. Requires either a bare repo on the VPS or fetch-from-forge. |
| **rsync over SSH** | **Best for fast iterative loops.** One command syncs the working tree; incremental. Ideal during active development before committing. Needs rsync on both ends (standard on Linux). |
| **scp** | simplest but no incremental sync, clumsy for trees; fine for a single artifact |
| **sftp** | interactive-oriented; least agent-friendly |

**Recommendation: git for the source of truth, scp/git-push for the iterate loop on a Windows
agent.** Both ride the SSH channel. **Validated 2026-12-02 on homedell (see §8.3)** with two genuine
Windows-agent findings that change the naive advice:

- **rsync is NOT available in Windows git-bash** (it is on the VPS, rsync 3.5.0). So "rsync for the
  iterate loop" only works if the agent runs rsync through WSL — otherwise use `scp` (verified
  round-trip Windows→Linux) or `git push`. The build trigger itself is transport-independent.
- **CRLF corruption**: scp-ing a text/script file Windows→Linux preserves `\r` bytes that break bash
  execution (`set: pipefail: invalid option name`). Either strip them server-side (`tr -d '\r'`), or
  prefer `git push` (git normalizes line endings) for anything that will execute. Binary artifacts
  (zips, jars) are unaffected.

The build trigger after sync is a single non-interactive command: `ssh vps 'bash ~/ezydev.sh export
--dir <native-install>'` — note it is `ezydev.sh` (self-contained), **not** `<stack>/scripts/ezy`;
the VPS needs no stack checkout. Wiring that one command into a git post-receive hook turns the whole
loop into a git operation (OQ-69 mechanism proven sound). Use `scripts/vps-sync.py build` for the turnkey form of this recipe.

### 2.4 Deploy + activate the built artifact — the pure-REST path (no SSH for the final step)

**This is the most important finding for minimizing SSH.** Once the zip is built on the VPS, the
deploy+activate can be **pure REST over HTTPS** — no SSH at all. Verified in `scripts/ezy-plugin.py`:

```
POST /api/v1/projects/upload            multipart field "file" = the zip   -> returns projectName
GET  /api/v1/projects/check-dependencies
GET  /api/v1/projects/{name}/module-types
POST /api/v1/projects/{name}/activate   {"moduleTypes":[...],"restart":true}
```

The corpus's `upload_and_apply_zip()` implements exactly this: upload the zip, read the module
types, activate all of them with `restart:true`. **Confirmed live-capable facts:**
- There **is** an upload endpoint — `POST /api/v1/projects/upload` exists and accepts a multipart
  zip (verified in `ezy-plugin.py`; also used by `install-plugins.py` for marketplace installs).
- The activate endpoint takes `restart:true`, so application + restart are one REST call.
- The plugin lifecycle endpoints exist and return 204 (verified in instance-lifecycle.md):
  `POST /api/v1/projects/{name}/activate`, `/deactivate`, `DELETE /api/v1/projects/{name}`.

**Authentication nuance (verified):** `ezy-plugin.py` uses the **login-form cookie session**
(`POST /login` with username/password) rather than a bearer token, because the upload endpoint is
a UI-form-oriented endpoint. The security note in that file is directly relevant to the remote
model: it **refuses non-HTTPS remote admin URLs** — "Remote Admin URLs must use HTTPS; plain HTTP
is allowed only on loopback". So the pure-REST deploy path *requires* TLS termination (§1.5) for a
remote VPS. This is a hard constraint, not a recommendation.

**The catch-all trap applies to deploy verification too:** after deploy, never trust a 200 — poll
the installed module version, route registrations (`/management/apis`), migration schema, and a
plugin smoke route, checking content-type is `application/json`. Application is asynchronous.

**Windows-vs-Linux differences (already covered):** every documented build friction is Windows-only.
A Linux VPS avoids: the bash-as-Win32-app error, the trailing-backslash path corruption, the
`dev run --` passthrough bug, and the jar-locking forced-stop. Linux is the clean build host.

---

## Scope 3 — remote operation of content/config/runtime

Everything an agent does day-to-day *without* building plugins. The decisive fact: **almost all of
it is pure HTTPS with a bearer token — no SSH needed at all.**

### 3.1 The admin REST surface (verified, bearer-authenticated)

All calls use `Authorization: Bearer <admin_access_token>` against the admin URL. Verified surface
(from `references/api-endpoints.md` + environment-sync.md + settings_sync.py):

- **Content (ezyarticle):** create/read/update pages/posts/fragments — `POST /ezyarticle/api/v1/posts/add`,
  `PUT /posts/{id}`, `GET /post-by-slug/{slug}`, `POST /posts/save-simply`, menus, terms. The bulk-create
  walker `scripts/content_create.py` already does local→server creation over HTTP.
- **Settings:** `GET /api/v1/settings?limit=100000` (the `limit` not `size` trap is verified),
  `POST /api/v1/settings/add`, `PUT /api/v1/settings/{id}`, `DELETE`. Plugin-specific writes go to
  `PUT /{plugin}/api/v1/settings` (note the camelCase-input vs snake_case-storage casing trap).
  `scripts/settings_sync.py` already does export/import over HTTP.
- **Media:** `POST /api/v1/media/add` (multipart), visibility toggle, download.
- **Appenders/runtime automation:** `GET /api/v1/settings/data-appenders`, `PUT .../data-appenders/{name}/start`.
- **i18n, mail templates, contact:** the `/ezysupport/`, `/ezymail/` endpoints.
- **Plugin lifecycle:** the `/api/v1/projects/...` endpoints from §2.4.

**The corpus's content/config tooling already fits the pure-remote model perfectly** — verified:
`content_create.py`, `settings_sync.py`, and the `ezy-publish`/`ezy-sync`/`ezy-media`/`ezy-i18n`
skills all run on the agent's local machine but need **only HTTP access to the VPS admin URL + a
token**. They were designed local↔server and require nothing EzyPlatform on the local machine. This
is the strongest evidence that the pure-remote model is already the corpus's operating assumption
for content/config: the local machine is just an HTTP client.

### 3.2 The MCP endpoint — the single most powerful remote-operation channel

**Verified (open-questions.md #10, plugins/graphql.md):** with an admin bearer token,
`GET /graphql/api/v1/mcp/tools` returns **78 admin MCP tools**; there is a separate web MCP tool
list at `/graphql/api/v1/mcp/web/tools` and JSON-RPC endpoint `GET/POST /graphql/mcp` on the admin lane (plus a default-off web-lane MCP endpoint).
The 78 tools enumerated include `admin_graphql_data_fetching`, `create_admin_graphql_fetcher_draft`,
`create_graphql_fetcher_draft`, `get_admin_class_schema`, `get_admin_entity_class_schema`,
`get_admin_event_schema[_by_name]`, `get_admin_ezy_function_schema`, `get_admin_graphql_fetcher[*]`,
`get_admin_singleton_schema`, `get_admin_swagger`, `get_admin_template_parameters_schema`,
`get_admin_view_schema`, `get_content_template`, and more (first 20 sampled).

**What the 78 tools cover** (from plugins/graphql.md): data fetching (JPQL and native SQL selects —
`POST /graphql/api/v1/fetch-data` verified returning rows), fetcher + event-handler authoring, schema
introspection (classes/entities/events/functions/singletons/views/template-parameters), enum/metadata
descriptions, GraphQL schema documents, generated REST swagger. **In effect the MCP surface is a
programmatic, schema-aware operation layer over the whole platform** — an agent can introspect what
the platform exposes and drive data fetching/authoring through it.

**Can an agent drive most operations through MCP over HTTPS with just a bearer token, no SSH?
Largely yes — for the operations MCP covers.** The verified evidence: admin bearer token is
sufficient (OQ-10 VERIFIED-DEV), and the MCP tools enumerate/introspect/author across admin and web.
**Caveats, honestly:**
- MCP coverage is not total — raw settings CRUD, media upload, plugin zip upload, and some
  form-oriented endpoints are still plain REST, not MCP tools. MCP complements REST; it does not
  replace it.
- **Per-tool authorization is inconsistent and unsafe as a least-privilege model (corrected 2026-12-11).** Central dispatch has no authz; some tools enforce roles, but mismapped save/authoring checks let an `ai_tools`-only principal publish a public Rhino fetcher. Network-restrict/proxy-filter MCP and do not issue broad ai_tools tokens to lower-trust agents.
- **Security caveat (critical):** the graphql script engine is unsandboxed Rhino (security-hardening
  §7d) — script-authoring through these tools is code-execution-equivalent. And the graphql plugin
  must be installed for any of this to exist (it is not in the base runtime; the dev-site probe
  confirmed its absence returns the catch-all HTML, not the tools).
- The management lane (`/management/api/v1/mcp/tools`, registered on the web container) is a third
  tool list.

### 3.3 What still needs SSH in day-to-day operation

Honestly, very little of *content/config/runtime* needs SSH:
- **Reading logs** — `<dir>/ezyplatform/logs/{admin,web}-server.log` is a filesystem read; there is
  no verified REST log tail. (The logs-monitor plugin exists but is a separate install.)
- **Restarting the platform** — `cli.sh`/`ezyplatform-ctl.sh` is shell. ⚠ *However*: the plugin
  activate endpoint takes `restart:true` (§2.4), so plugin-driven restarts are REST. A bare
  platform restart for other reasons is shell-only unless ezysupport host-control is granted —
  which the security guidance says never to do.
- **Database-level operations** (backup/restore, direct SQL, scrubbing) — shell/`docker compose exec`.

---

## 7. Access-method recommendation — the hybrid split

The owner asked for the best access method. Honest evaluation:

### What MUST use SSH (no REST/MCP equivalent exists)

| Operation | Why SSH is required |
|---|---|
| **Initial provisioning** (install Docker/native, system packages) | nothing exists yet to expose an API; the one root-requiring step |
| **Compiling plugins** (`dev export`/`dev build`) | the toolchain is shell (bash+JDK+Maven+SDK); no REST trigger exists |
| **Reading server logs** | `<home>/logs/*-server.log` is filesystem-only; no verified REST tail |
| **Platform restart** (non-plugin-driven) | `cli.sh`/`ezyplatform-ctl.sh` is shell-only |
| **Database backup/restore, direct SQL, clone-scrub** | `mysqldump`/`docker compose exec` is shell |
| **nginx/certbot/firewall setup** | host config; and the platform's own host-control surface is a proven command-injection risk, so do NOT use it as a substitute |

### What can AND SHOULD use HTTPS API/MCP (minimize SSH)

| Operation | Endpoint/channel |
|---|---|
| **Deploy + activate a built zip** | `POST /api/v1/projects/upload` + `POST /api/v1/projects/{name}/activate {restart:true}` — pure REST |
| All content CRUD | ezyarticle REST (the sync/publish/media/i18n tooling) |
| All settings/config writes | `PUT /{plugin}/api/v1/settings`, generic settings CRUD |
| Appender/runtime automation start/stop | `PUT /api/v1/settings/data-appenders/{name}/start` |
| Schema introspection + data fetching + script authoring | MCP (78 tools) over HTTPS with a bearer token |
| Plugin lifecycle (activate/deactivate/delete) | `POST/DELETE /api/v1/projects/{name}` |

### The recommended posture

**Minimize SSH to provisioning + builds + logs, and drive everything else over authenticated HTTPS.**
Concretely:

1. **SSH: key-only, restricted-source, used for the build loop and ops that have no API.** The agent
   holds a keypair; the VPS `authorized_keys` is locked down. Ideally restrict to the agent's egress
   IPs at the firewall/security-group.
2. **HTTPS: terminate TLS at a reverse proxy you control** (required anyway — the deploy path refuses
   non-HTTPS remote URLs). Put the **admin lane behind an additional layer** (Cloudflare Access / IP
   allowlist / BasicAuth) because its security posture is weak (no lockout, bad CORS, host-control
   injection). Issue the agent a **scoped, named token** (ezylogin token management) rather than the
   raw superadmin token.
3. **The ideal end-state** reduces SSH to: initial provision, the compile step, log reads, and
   database ops — everything else is bearer-token HTTPS. Some operators will further reduce even the
   compile step's interactive SSH by wiring a git post-receive hook or a CI runner on the VPS that
   builds on push — turning the build into a git operation rather than an interactive shell session.

**Why not eliminate SSH entirely?** Because compilation is fundamentally a shell toolchain with no
REST trigger, provisioning precedes any API, and log/db access is filesystem-level. These are
irreducible without building a control plane the platform does not ship. **Why not use SSH for
everything?** Because key management + full-shell exposure is a larger blast radius than a scoped
API token, and the API/MCP surface is genuinely sufficient for the majority of operations.

---

## Honest blockers — what genuinely can't work pure-remote

1. **Compilation has no REST trigger.** There is no "build this source" endpoint. Building requires
   shelling into the VPS (or a CI/git-hook you set up yourself, which is still SSH/egress-driven at
   the infrastructure level). This is the single irreducible SSH dependency in the code loop.
2. ~~The first admin token cannot be created programmatically.~~ **CORRECTED 2026-12-02 — this
   blocker is largely dissolved.** The verification-playbook claim "there is no API to create the
   first token" is incomplete: while there is no token-*creation* CRUD endpoint, **`POST /api/v1/login`
   with the admin username/password returns a working access token programmatically** (verified live on
   homedell: response `{"accessToken":"<redacted>","renewalCount":0,"status":"ACTIVATED","expiredAt":...}`,
   a 128-char token that then authenticated `GET /api/v1/admins/me` → 200 and `GET /management/apis` →
   200). Since the installer sets the admin password non-interactively via `EZY_ADMIN_PASSWORD`, the
   **entire bootstrap is programmatic end-to-end**: install (sets creds) → `/api/v1/login` (token) →
   full REST/MCP operation, with no manual UI step. The accurate residual statement: the *login-derived*
   token is the bootstrap token; creating *additional named/scoped* tokens still benefits from the
   ezylogin token-management surface. This is a significant softening of the pure-remote barrier.
3. **Docker flavor cannot compile.** The build host must be native (verified `require_home` refusal).
   A Docker-only VPS still needs a separate native install for the build host role.
4. **ezysupport-managed TLS/host-control is off-limits** despite being the documented native path,
   because it is a proven command-injection-to-root (security-hardening §7). TLS/proxy must be set up
   over SSH, not through the platform.
5. **No remote-sync tooling exists in the corpus** — getting source to the VPS is unbuilt (git/rsync
   are generic, but there is no stack-specific wiring or verified recipe).

## 8. Real-VPS validation log (homedell, 2026-12-02)

Every claim below was executed on **homedell**, a real Debian GNU/Linux 13 (trixie) server (glibc
2.41, 6 CPU, 15 GB RAM, kernel 6.12) reached over Tailscale SSH with key-only auth. The validation
used an isolated native install at `~/ezyplatform-remote` plus read-only inspection of an existing
dokploy-deployed Docker instance. **The server's production workloads (dokploy swarm, goclaw) were
never modified, restarted, or touched** — all write operations were confined to the isolated test
install. This section is the evidence backing the "now verified" status in §0.

### 8.1 Docker flavor — validated read-only on a dokploy-deployed instance

Inspected the owner's existing dokploy compose deployment (image
`ghcr.io/kaynt-mt/ezyplatform-golden:1.6.1-base.1`, a custom golden image — **not** the upstream
`youngmonkeys/ezyplatform-only`; the ezyplatform home is `/app/ezyplatform` on a mounted volume, not
`/opt/ezyplatform`):

- **Layout identical to native**: `.runtime/ admin/ cli.sh socket/ web/ upload/ settings/ logs/`
  all present — confirms "install layout is identical across flavors".
- **`cli.sh` present** but mode `-rw-r--r--` (not executable) — must be run as `sh cli.sh` (matches
  the documented usage).
- **Docker cannot compile — confirmed**: no `dev/` directory, no `mvn` inside the container. The dev
  toolchain is genuinely absent from the Docker runtime.
- **Java divergence found**: the Docker image runs **OpenJDK 11** (`11.0.33`), while the native
  install provisions a private **Zulu JDK 8** (`1.8.0_514`). A real behavioral divergence worth
  knowing when a plugin targets a specific bytecode level.
- **Socket modules-classpath requirement visible live**: the running socket process classpath is
  `lib/*:external/lib/*:...:socket/plugins/ezyarticle/lib/*:socket/plugins/socket-monitor/lib/*` —
  each socket plugin's `lib/*` is individually on the classpath, confirming the troubleshooting
  finding that socket startup requires per-plugin classpath entries.
- **Theme classpath confirmed**: the web process classpath includes `web/themes/freestyle/lib/*` —
  theme jars load onto the web lane classpath exactly as the ezyarticle coupling documentation states.
- In-container lanes bind `server.host=0.0.0.0` ports 9090/8080 (container-internal; exposure is
  handled by the reverse proxy/traefik, which is the correct production posture).
- Plugins present: ezyarticle, ezymail, ezyseo, ezysupport, freestyle + socket-monitor.

### 8.2 Native provisioning — validated end-to-end, non-interactive, over SSH

The full native install ran non-interactively over SSH with `EZY_ADMIN_PASSWORD` set:

- **OQ-71 settled for Debian 13**: the only missing system package was **`libaio1t64`**
  (`0.3.113-8+b1`); `libnuma1`/`libncurses6`/`xz-utils`/`curl` were already present on the base image.
  `sudo apt-get install -y libaio1t64` (one package, 14.9 kB) was the entire root-requiring step.
  Safest practice remains passing the full documented set and letting apt skip the present ones.
- Installer `check` output: `os=Linux arch=x64 glibc=2.41 package_manager=apt-get distro=Debian 13
  (trixie) docker=running` — the installer correctly detects the package manager and docker presence.
- `install` completed: `RESULT_MODE=native`, `RESULT_ADMIN_URL=http://localhost:9090`,
  `RESULT_WEB_URL=http://localhost:8080`, `RESULT_ADMIN_ACCOUNT=created`,
  `RESULT_CONTROL=bash ".../ezyplatform-ctl.sh" start|stop|status`. First-boot table creation took a
  few minutes as documented.
- **Loopback-only binding confirmed on a real VPS**: admin listens on `[::ffff:127.0.0.1]:9090` —
  the secure-by-default posture is real, not just documented.
- `ezyplatform-ctl.sh status` works exactly as documented: `mode=native`, `mysql/admin/web running`.
- **Runtime behaviors re-confirmed on a fresh remote host**: admin `/` → 302 (login redirect), web
  `/` → 200 HTML (welcome theme), anonymous `GET /api/v1/admins/me/roles` → **401** (auth enforcement
  real), and the **catch-all trap is real** — `GET /graphql/api/v1/mcp/tools` (graphql not installed)
  → **200 `text/html`**, not JSON, not 404. Never trust a bare 200.
- Layout identical to the Windows dev-site: `ezyplatform jdk logs mysql mysql-data
  ezyplatform-ctl.sh` at the install root; private JDK 8 at `jdk/bin/java`.

### 8.3 The build loop — validated end-to-end, entirely server-side (OQ-68 / OQ-69 core)

This is the decisive result for the pure-remote model:

- **`ezydev.sh` is self-contained AND self-bootstrapping.** It is a single bash script (shipped in the
  skills at `.agents/skills/ezy-develop/scripts/ezydev.sh`) that even knows how to download itself
  (`INSTALL_SKILL_URL` points at the marketplace skill library, skill id 1627). You copy this ONE
  script to the VPS — no stack checkout, no local toolchain needed.
- **`ezydev.sh setup --dir <dir>`** provisioned the entire compile toolchain server-side in ~75 s:
  Maven 3.9.16 → `dev/maven`, EzyPlatform SDK 0.2.8 → `dev/ezyplatform-sdk`, and the
  devtools/parent/sdk artifacts built into `~/.m2/repository`. Post-setup `check` showed
  `dev_libs=ok parent=0.0.2` — identical to a healthy local dev install.
- **`ezydev.sh create` + `ezydev.sh export` compiled, deployed, and activated a real plugin entirely
  server-side in ~24 s** (`export_exit=0`, `activated remotetest (admin-plugin)` + `(web-plugin)`).
  The built artifact `target/project/remotetest-1.0.0.zip` was produced — the exact input to the
  pure-REST deploy path.
- **After `ezydev.sh restart`, the server-compiled plugin was live**: `.runtime/admin/plugins.txt` =
  `[{"name":"remotetest","active":true}]`. The plugin compiled on the VPS genuinely runs.
- **Consequence (OQ-68/OQ-69 settled):** the build trigger is a single non-interactive command
  `ssh vps 'bash ezydev.sh export --dir <dir>'`. No interactive shell, no local dependency. Because
  it is already non-interactive and exit-code-signalling, wiring it to a git post-receive hook or CI
  runner is a standard configuration exercise with no platform-level blocker — interactive SSH is
  **not** required for the build itself.

**Two genuine remote-only findings (could not have been found locally):**

- **CRLF corruption**: `scp`-ing a bash script from Windows to Linux carries `\r` bytes that break
  bash (`set: pipefail: invalid option name` — the transferred `ezydev.sh` had 565 CR bytes). You must
  strip them (`tr -d '\r'`) after transfer, or transfer a tarball / use git (which normalizes line
  endings). This is a real, recurring gotcha for a Windows-based agent.
- **Transport asymmetry**: `rsync` 3.5.0 is present on the VPS but **absent in Windows git-bash**. A
  Windows agent cannot use rsync-over-ssh out of the box — the practical source-sync transports are
  `scp` (verified round-trip) or `git push` (git 2.47.3 on the VPS, 2.55 locally), or rsync via WSL.
  The recommendation is refined accordingly in §2.3.

### 8.4 Remote operation — validated: programmatic token + pure-REST deploy

- **Programmatic admin token (softens the biggest blocker).** `POST /api/v1/login` with the
  installer-set admin credentials returns a working token: response shape `{"accessToken":...,
  "renewalCount":0,"status":"ACTIVATED","expiredAt":...}` (128-char token). That token authenticated
  `GET /api/v1/admins/me` → 200 and `GET /management/apis` → 200 `application/json`. **The entire
  bootstrap is therefore programmatic** — install (sets creds) → login (token) → operate — with no
  manual UI step. Endpoint-existence probes: `/api/v1/login` is real (401 on empty creds, JSON);
  `/api/v1/admins/login`, `/api/v1/admins/access-token`, `/api/v1/tokens/login` → 404 (do not exist);
  `/management/apis` is correctly auth-protected (401 anonymous).
- **Pure-REST deploy path validated end-to-end** with the programmatically-acquired token: 9 project
  lifecycle routes confirmed live (`upload`, `activate`, `deactivate`, `module-types`, `install`,
  `check-dependencies`, `version-status`, `{projectName}`, `sql`). `POST /api/v1/projects/upload`
  with the multipart zip → **200 `application/json`**; `GET .../module-types` →
  `["web-plugin","admin-plugin"]`; `check-dependencies` → 204.
- **REST-triggered restart is real, not a no-op** (advances OQ-70): `POST
  /api/v1/projects/remotetest/activate` with `{"moduleTypes":[...],"restart":true}` → **204 in 0.02 s**,
  and the lanes genuinely restarted — admin `/` back to 302 in ~2 s, web `/` 200, plugin still
  `active:true`. `GET /api/v1/projects/version-status` → `[{"projectName":"remotetest","version":"1.0.0",
  "status":"INSTALLED"}, ...]` — lifecycle queryable over REST.
- **Net result: once a zip is built, deploy + activate + restart is pure authenticated REST — zero
  SSH.** Combined with programmatic token acquisition, the minimize-SSH recommendation is fully
  validated on a real VPS.

### 8.5 What remains genuinely unverified even after the real-VPS run

Honest residuals (these are the only `[UNVERIFIED-VPS]` items that survive):

- **Multi-distro package variance** — only Debian 13 was available; Fedora/RHEL/older-Ubuntu package
  names for `linux_packages` are still per-distro unverified.
- **Provider firewall/security-group tooling** — VPS-provider-specific, out of scope of a single host.
- **MCP-driven operations on the remote instance** — the graphql plugin was not installed on the test
  instance, so the 78-tool MCP surface was not re-exercised there (it remains verified from the local
  dev-site per OQ-10). Installing graphql remotely is itself a pure-REST operation, so this is a
  low-risk residual.
- **Bare `/api/v1/restart` cold-vs-in-process semantics** — route exists; whether it is a true cold
  restart or the lossy in-process rescan (OQ-62) was not probed (the activate `restart:true` path
  already satisfies the practical need, so this is low-value).

---

## Registered open questions — status after real-VPS validation

The open questions this research registered have been **largely settled by the homedell real-VPS run
(§8)**. Current status (see [open-questions.md](open-questions.md) for the full evidence trail):

- **OQ-68 remote source-sync + build wiring — VERIFIED-VPS.** The build trigger is a single
  non-interactive `ssh vps 'bash ezydev.sh export --dir <dir>'`; source transport is scp/git-push for
  a Windows agent (rsync absent in git-bash). Watch for CRLF corruption when scp-ing scripts.
- **OQ-69 git-hook/CI replacing interactive SSH — VERIFIED-VPS (mechanism).** The build is already
  non-interactive, so hook/CI wiring is a config exercise with no platform blocker.
- **OQ-70 bare restart over REST — VERIFIED-VPS (practical).** activate `restart:true` performs a real
  lane restart over pure REST; a separate server-lifecycle route family also exists.
- **OQ-71 `NEED linux_packages` per distro — VERIFIED-VPS for Debian 13** (only `libaio1t64` missing);
  other distros remain open.
- **OQ-72 MCP per-tool permission granularity — CORRECTED-RUNTIME elsewhere.** It was not exercised on the VPS because graphql was absent, but 0.3.3 sandbox evidence now proves inconsistent per-tool authz and an ai_tools-only public-script-publication chain; see [research/graphql-deep-dive-2026-12-11.md](research/graphql-deep-dive-2026-12-11.md).

---

## Appendix — the concrete commands that make pure-remote work

**Validated end-to-end on a real Debian 13 VPS 2026-12-02 (§8).** The crucial correction vs. earlier
drafts: `ezydev.sh` is self-contained and self-bootstrapping, so **the VPS needs no stack checkout** —
you copy one bash script. And the admin token is acquired programmatically, not manually.

```
# --- 0. GET ezydev.sh ONTO THE VPS (it is the whole build CLI; self-bootstrapping) ---
#     copy the single script (from .agents/skills/ezy-develop/scripts/ezydev.sh), then strip CRLF:
scp .agents/skills/ezy-develop/scripts/ezydev.sh user@vps:~/ezydev.sh
ssh user@vps "tr -d '\r' < ~/ezydev.sh > ~/e.sh && mv ~/e.sh ~/ezydev.sh && chmod +x ~/ezydev.sh"
#     ⚠ the tr -d '\r' is MANDATORY when scp-ing from Windows — CRLF breaks bash (§8.3)

# --- 1. PROVISION (native flavor, the build-capable one), non-interactive over SSH ---
ssh root@vps 'apt-get update && apt-get install -y libaio1t64 libnuma1 libncurses6 xz-utils curl'
#     (Debian 13 verified: only libaio1t64 was actually missing; pass the full set, apt skips the rest)
scp skills/upstream/ezyplatform-install/scripts/install.sh user@vps:~/install.sh
ssh user@vps "tr -d '\r' < ~/install.sh > ~/i.sh && mv ~/i.sh ~/install.sh"
ssh user@vps 'EZY_ADMIN_PASSWORD="<pw>" bash ~/install.sh install --dir ~/ezyplatform-remote \
  --admin-email "<email>" --admin-user admin --lang en'
#     -> RESULT_ADMIN_URL=http://localhost:9090, RESULT_ADMIN_ACCOUNT=created (loopback-only bind)

# --- 2. PROVISION THE COMPILE TOOLCHAIN server-side (Maven+JDK8+SDK+dev-libs) ---
ssh user@vps 'bash ~/ezydev.sh setup --dir ~/ezyplatform-remote --no-profile'
#     -> dev_libs=ok parent=0.0.2 in ~75s, entirely server-side

# --- 3. BUILD LOOP: sync source, compile+deploy+activate server-side (one SSH command) ---
#     transport: scp or git-push (rsync absent in Windows git-bash — use WSL rsync if you want rsync)
scp -r ./my-plugin/ user@vps:~/builds/my-plugin/        # or: git push to a bare repo on the VPS
ssh user@vps 'cd ~/builds/my-plugin && bash ~/ezydev.sh export --dir ~/ezyplatform-remote'
#     -> compiles with Maven, exports into the runtime, activates, exit 0. No local toolchain.
#     (optionally wire that one command into a git post-receive hook on the VPS — OQ-69 mechanism proven)

# --- 4. ACQUIRE AN ADMIN TOKEN programmatically (NOT a manual UI step) ---
TOKEN=$(ssh user@vps "curl -s -X POST -H 'Content-Type: application/json' \
  -d '{\"username\":\"admin\",\"password\":\"<pw>\"}' http://127.0.0.1:9090/api/v1/login" \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["accessToken"])')

# --- 5. DEPLOY a built zip to ANY runtime, pure REST, no SSH (the minimize-SSH core) ---
#     upload + read module-types + activate with restart:true — all bearer-authenticated REST:
curl -X POST -H "Authorization: Bearer $TOKEN" -F "file=@my-plugin-1.0.0.zip" \
  https://vps-admin.example.com/api/v1/projects/upload
curl -H "Authorization: Bearer $TOKEN" https://vps-admin.example.com/api/v1/projects/my-plugin/module-types
curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"moduleTypes":["web-plugin","admin-plugin"],"restart":true}' \
  https://vps-admin.example.com/api/v1/projects/my-plugin/activate     # -> 204, lanes really restart
#     (or use scripts/ezy-plugin.py upload-apply — note it REFUSES non-HTTPS remote admin URLs)

# --- 6. OPERATE content/settings/runtime, pure HTTPS + bearer token ---
python3 scripts/content_create.py <proj> https://vps-admin.example.com "$TOKEN" --yes --put-content
python3 scripts/settings_sync.py import https://vps-admin.example.com "$TOKEN" prod-settings.json --yes
curl -H "Authorization: Bearer $TOKEN" https://vps-admin.example.com/graphql/api/v1/mcp/tools   # if graphql installed
```

**SSH vs REST summary (validated):** SSH is needed only for provisioning, the compile step, log reads,
and DB ops. Everything content/settings/plugin-lifecycle — including deploying a built zip and
triggering a real restart — is pure authenticated REST. Token bootstrap is programmatic, so a fully
scripted end-to-end remote pipeline is achievable with no manual steps.
