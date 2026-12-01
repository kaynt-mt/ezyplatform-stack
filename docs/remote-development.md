# Pure remote development on a VPS — the agent-operates-EzyPlatform-from-nowhere model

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

---

## 0. Evidence status of this document

Most of the *mechanism* documented here is execution-verified against the corpus's existing dev
environments (the native dev-site at `C:\ezyplatform-dev-site`, ports 9190/8180, and the Docker
sandbox at `D:\ezyplatform-sandbox`, ports 19090/18080) — both are *local* instances. What is
**not** verified is the *remote* part: this research had no real VPS. The verified mechanism
(install scripts, REST endpoints, CLI behavior, the build contract) is environment-independent —
it behaves identically whether the host is local or remote. The genuinely unverified pieces are
the network/SSH orchestration and a small number of production-only behaviors, each flagged inline.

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

3. **No TLS / SSH-tunnel only (the minimal-exposure answer).** If the agent reaches the admin API only
   through an SSH tunnel or a tightly-restricted proxy, the lanes can stay on loopback with no public
   TLS at all. This is the lowest-exposure posture and pairs naturally with the minimize-SSH-exposure
   recommendation (the tunnel *is* the SSH channel).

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

The corpus has **no existing agent-oriented remote-sync tooling** — verified: nothing in `scripts/`
or the skills does scp/rsync/git-push-to-VPS. This is a genuine gap. Honest evaluation of the options:

| Method | Verdict for an agent |
|---|---|
| **git push** (VPS as a git remote, or via a forge) | **Best for reproducibility + audit.** The agent commits locally, pushes, the VPS pulls/clones. Gives versioning, rollback, and a clean source-of-truth. Requires either a bare repo on the VPS or fetch-from-forge. |
| **rsync over SSH** | **Best for fast iterative loops.** One command syncs the working tree; incremental. Ideal during active development before committing. Needs rsync on both ends (standard on Linux). |
| **scp** | simplest but no incremental sync, clumsy for trees; fine for a single artifact |
| **sftp** | interactive-oriented; least agent-friendly |

**Recommendation: git for the source of truth, rsync for the tight iterate loop.** Both ride the
SSH channel. **[UNVERIFIED-VPS]** — there is no corpus tooling for this; the exact wiring (bare-repo
+ post-receive hook that triggers the build vs. rsync-then-build) is a design decision the owner
must make, and is registered as an open question. A natural pattern: `rsync` source → VPS working
dir, then SSH `cd <project> && <stack>/scripts/ezy dev export --dir <native-install>`.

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
list at `/graphql/api/v1/mcp/web/tools` and a JSON-RPC endpoint `POST /graphql/mcp` on the web lane.
The 78 tools enumerated include `admin_graphql_data_fetching`, `create_admin_graphql_fetcher_draft`,
`create_graphql_fetcher_draft`, `get_admin_class_schema`, `get_admin_entity_class_schema`,
`get_admin_event_schema[_by_name]`, `get_admin_ezy_function_schema`, `get_admin_graphql_fetcher[*]`,
`get_admin_singleton_schema`, `get_admin_swagger`, `get_admin_template_parameters_schema`,
`get_admin_view_schema`, `get_content_template`, and more (first 20 sampled).

**What the 78 tools cover** (from plugins/graphql.md): data fetching (JPQL queries against entities —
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
- The exact per-tool feature-permission granularity is unverified (OQ-10 residual).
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
2. **The first admin token cannot be created programmatically.** Verified (verification-playbook §2):
   "There is no API to create the first token — the initial access token is obtained manually through
   the admin UI." So bootstrap requires either a manual UI step or driving the UI programmatically.
   The install script creates the admin *account*, but not an API token.
3. **Docker flavor cannot compile.** The build host must be native (verified `require_home` refusal).
   A Docker-only VPS still needs a separate native install for the build host role.
4. **ezysupport-managed TLS/host-control is off-limits** despite being the documented native path,
   because it is a proven command-injection-to-root (security-hardening §7). TLS/proxy must be set up
   over SSH, not through the platform.
5. **No remote-sync tooling exists in the corpus** — getting source to the VPS is unbuilt (git/rsync
   are generic, but there is no stack-specific wiring or verified recipe).

## Registered open questions

The following were registered in [open-questions.md](open-questions.md) as a result of this research
(they could not be verified without a real VPS or are genuine gaps):

- **Remote source-sync + build-trigger wiring** — no corpus tooling; the git-hook/rsync-then-build
  recipe is unverified and undesigned. *(see registry)*
- **Whether a git post-receive hook or CI runner on the VPS can fully replace interactive SSH for the
  build** — plausible but unverified; needs a real VPS.
- **The exact `NEED linux_packages` set per distro** — runtime-printed, varies by distro.
- **MCP per-tool permission granularity** (carried over from OQ-10 residual).
- **Whether any REST endpoint can trigger a bare platform restart** independent of plugin activation.

---

## Appendix — the concrete commands that make pure-remote work

```
# --- PROVISION (native flavor, the build-capable one), non-interactive over SSH ---
ssh root@vps 'apt-get update && apt-get install -y libaio1t64 libnuma1 libncurses6 xz-utils curl'
ssh user@vps 'EZY_ADMIN_PASSWORD="<pw>" bash install.sh install \
  --admin-email "<email>" --admin-user admin --lang en'
ssh user@vps '<dir>/scripts/ezy dev setup --dir <dir>'   # JDK+Maven+SDK+dev-libs

# --- BUILD LOOP: sync source, compile+export server-side ---
rsync -az --delete ./my-plugin/ user@vps:/home/user/builds/my-plugin/
ssh user@vps 'cd /home/user/builds/my-plugin && <stack>/scripts/ezy dev export --dir <dir>'

# --- DEPLOY built zip to a (possibly different) runtime, pure REST, no SSH ---
python3 scripts/ezy-plugin.py upload-apply target/project/my-plugin-1.0.0.zip \
  --admin-url https://vps-admin.example.com --username admin --password-file <local-secret>

# --- OPERATE content/settings/runtime, pure HTTPS + bearer token ---
python3 scripts/content_create.py <proj> https://vps-admin.example.com <token> --yes --put-content
python3 scripts/settings_sync.py import https://vps-admin.example.com <token> prod-settings.json --yes
curl -H "Authorization: Bearer <token>" https://vps-admin.example.com/graphql/api/v1/mcp/tools
```
