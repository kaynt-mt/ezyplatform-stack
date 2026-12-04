# Setup paths — which EzyPlatform install path is yours?

> **Track A — how-to / using / operating.** Operational routing: answers "how do I get EzyPlatform running, and how do I operate it, for MY situation?" For verified mechanism/gap truth behind each claim, see the Track B docs linked per row (the citations are the evidence).

This is the **single routing document** for every way a person — or their AI agent/bot — can get EzyPlatform running and operate it, anywhere from "I have never touched it" to "I run production instances." It exists because there is not one setup path: there are **five distinct ones spanning two different universes** (the upstream "install the latest runtime" universe and this repository's pinned-core universe), and most setup confusion comes from not knowing which universe you belong to.

**How to use this page:** find your persona in the table of contents, jump to it, and follow the exact commands. Every path names the owning skill/script (do not rebuild it — use what exists), its verified status, and the traps that will otherwise bite you. AI agents: this page is written to be machine-followable; each path is self-contained with explicit prerequisites, exact commands, and verification steps.

---

## The five paths at a glance

| # | Path | Tooling owner | Docker or native | Java / MySQL | Verified status |
|---|---|---|---|---|---|
| **A** | Native install on your own computer | upstream skill `ezyplatform-install` (`install.sh` / `install.ps1`) | **Native** | JDK 8 + MySQL **8.4.13**, both private | ✅ end-to-end on Debian 13 VPS + Windows native dev-site |
| **B** | Docker install on your own computer | same skill, `--docker` flag | **Docker** | Java 11 + `mysql:8.4` in container | 🫙 artifact-only (never executed by the corpus) |
| **C** | This repo's pinned core runtime | `./scripts/up.sh` + `compose.yaml` | **Docker** | Java 11 + `mysql:8.0`, digest-pinned, EzyPlatform **1.6.1** + EzyArticle **1.5.8** | ✅ the stack's own daily lane |
| **D** | Independent project sandbox | `scripts/ezy new --mode local` | **Docker** | reuses C's image | ✅ CLI-tested |
| **E** | Remote VPS (Ubuntu/Debian) | upstream skill `ezyplatform-vps` over SSH, or the verified recipe in [remote-development.md](remote-development.md) | **both** (native default, `--docker` opt-in) | native: JDK 8 + MySQL 8.4 | ✅ end-to-end on a real Debian 13 VPS (2026-12-02) |

Plus one companion that installs nothing: `ezy new --mode live` scaffolds a **content project** that talks to an already-running admin — it is how you work on content, not how you install the platform.

**Read this before picking anything — the three facts that decide everything:**

1. **Do you need to compile Java plugins/themes?** You cannot compile inside any Docker runtime — the container is a Java 11 **JRE with no `javac`**, and the maintainer's build tool `ezydev.sh` refuses Docker installs outright (`docs/remote-development.md` §2.1). Compiling **requires a native install** (path A locally, or path E native on a VPS as build host). If you only run sites/content/marketplace plugins, Docker is fine.
2. **Which universe are you in?** Upstream skills (A/B/E) install the **latest** EzyPlatform for end users. This repo (C/D) pins a tested core (1.6.1 + EzyArticle 1.5.8) for development teams. Both are legitimate; do not mix their expectations.
3. **Java/MySQL versions are not a single answer.** Build = always **JDK 8**. Runtime = Java 8 native or Java 11 Docker, both supported. MySQL = 8.4 on fresh native installs, 8.0 in this repo's Docker — both verified working. Java 17 appears only in one upstream blog note; **no verified path uses it.**

---

## Persona index — jump to your situation

| I am... | Go to |
|---|---|
| A total beginner who just wants a working EzyPlatform on my own computer | [P1](#p1--beginner--first-ever-ezyplatform-on-my-own-computer) |
| A vibe coder / non-technical user who wants a website built and run for me by an AI agent | [P2](#p2--vibe-coder--ai-agent-builds-and-runs-my-site) |
| A content creator / marketer working on an already-running site | [P3](#p3--content-creator-on-an-already-running-site) |
| A developer building a Java plugin or theme | [P4](#p4--java-plugin--theme-developer) |
| A developer who wants a disposable isolated sandbox project | [P5](#p5--disposable-isolated-sandbox-project) |
| A team lead / DevOps engineer running production instances | [P6](#p6--production--multi-instance-operator) |
| Someone with a VPS who wants everything remote (weak local machine) | [P7](#p7--everything-remote-on-my-vps) |
| An AI agent / bot setting things up autonomously on behalf of a user | [P8](#p8--i-am-an-ai-agent--bot-driving-setup-for-a-user) |
| On Windows specifically — what works, what does not | [P9](#p9--the-windows-story-end-to-end) |

---

## P1 — Beginner — first-ever EzyPlatform on my own computer

**Your path: A (native) by default; B (docker) only if you already have Docker installed and running.** Owner: upstream skill `ezyplatform-install`.

The upstream installer is the official, complete, non-interactive-capable path. Everything goes inside one folder (`~/ezyplatform` mac/Linux, `C:\ezyplatform` Windows) — nothing system-wide, no admin rights needed except one Linux package step.

**Prerequisites:**

| OS | What you need |
|---|---|
| Windows | Windows 10 1803+; VC++ Redistributable — if missing, the installer exits `NEED vc_runtime` and you run `winget install --id Microsoft.VCRedist.2015+.x64`. Install path must not contain spaces or accented characters (hence `C:\ezyplatform`). **Windows ARM64 is not supported** (x64-only downloads). |
| macOS | macOS 13+ (13 gets MySQL 8.0.35, 14 gets 8.4.3, 15+ gets 8.4.x). macOS ≤ 12 unsupported natively → use `--docker` or bring your own MySQL. |
| Linux | glibc ≥ 2.28, x86_64/aarch64. One sudo step: `apt-get install -y libaio1t64 libnuma1 libncurses6 xz-utils curl` (Debian 13 verified — only `libaio1t64` was actually missing). musl/Alpine unsupported. |

**Steps** (the agent or you runs the skill's script):

```bash
# macOS/Linux/WSL
bash install.sh install --admin-email you@example.com --admin-user admin --lang en
# Windows PowerShell
.\install.ps1 install -AdminEmail you@example.com -AdminUser admin -Lang en
```

The installer then: downloads a private Azul Zulu JDK 8 and private MySQL 8.4 into `<dir>/jdk` + `<dir>/mysql` (checksum-verified), downloads the latest EzyPlatform, writes random DB passwords and encryption keys, binds admin `9090` / web `8080` to `127.0.0.1` only, starts everything, waits through the multi-minute first-boot table creation, **creates your first admin programmatically** via `POST /setup-admin`, and prints `RESULT_ADMIN_URL` / `RESULT_WEB_URL` / credentials once.

**Verify:** `<dir>/ezyplatform-ctl.sh status` (Windows: `ezyplatform-ctl.ps1`) shows `mysql/admin/web running`; open the printed admin URL.

**Traps:** first boot takes minutes (up to ~7 min native) — do not interrupt it. Native installs **do not auto-start on reboot** (set up manually if wanted). If the script exits `NEED <code>`, that is a requirement, not an error — read the code.

---

## P2 — Vibe coder — AI agent builds and runs my site

**Your path: E (VPS) if you have/want a production VPS; otherwise A on your own computer.** Owner: upstream skill `ezyplatform-vps` (remote) or `ezyplatform-install` (local).

You are the audience the upstream skills were designed for. The correct division of labor: the AI agent drives, you answer a small number of business questions (what the site is for, audience, language), and you personally type only the things that must never pass through a chat — SMTP credentials, payment keys, your admin password.

- If you have a VPS, the `ezyplatform-vps` skill does everything over SSH from your computer: connect with a dedicated key, inspect the VPS, install the platform (native by default), install the standard plugin set (Freestyle theme, EzyArticle, EzyLogin, EzyMail, EzySupport, E-Commerce, GraphQL), build content with you, set up domain+SSL, and back up. Nothing heavy runs on your own computer — but you do need the built-in OpenSSH client (Windows: Settings > Optional Features) and Node.js+Chrome for the visual-check step.
- If you have no VPS, the same agent experience happens locally through `ezyplatform-install` on your own machine.

**Traps:** EzyMail sends **nothing** until you personally enter SMTP credentials — activation emails silently never arrive otherwise (and the default `web_url` is `http://localhost:8080`, so even delivered links are dead until you set the real public URL). A fresh install with only the stock `welcome` theme renders **no content routes at all** — you must install+activate a content-aware theme (Freestyle).

---

## P3 — Content creator on an already-running site

**Your path: `ezy new --mode live` — scaffold only, nothing installed.** Owner: upstream `ezy-new` skill via the pinned CLI.

You do not install EzyPlatform at all. You connect a local content project to the running admin:

```bash
# from this stack's checkout — use the pinned CLI, not a global install
./scripts/ezy new ../my-site-content --mode live --admin-url http://127.0.0.1:9090   # Windows: .\scripts\ezy.ps1
cd ../my-site-content
# reveal the Access Token at <admin>/admins/me, paste into environment.json
./scripts/ezy check
```

This writes `environment.json` (gitignored, chmod 600), `AGENTS.md`, a `pages/` skeleton, and validates the token against the live admin with `ezy check`. From here the `ezy-*` content skills take over: `ezy-sync` (server→local), `ezy-author` (write pages), `ezy-publish` (local→server, dry-run first), `ezy-verify`, `ezy-media`, `ezy-i18n`, `ezy-mail`.

**Traps:** every server write is dry-run unless `--yes`. Token lives only in `environment.json` — never commit it. On Windows use `.\scripts\ezy.ps1` (the `.bat` also works).

---

## P4 — Java plugin / theme developer

**Your path: native install is MANDATORY — A locally or E-native on a VPS as the build host. There is no Docker alternative for compiling.** Owner: upstream `ezyplatform-develop`/`ezy-develop` skill (`ezydev.sh`/`ezydev.ps1`) + this repo's [reference-plugin-build.md](reference-plugin-build.md) and [skills/ezy-build-plugin/SKILL.md](../skills/ezy-build-plugin/SKILL.md).

The build-vs-runtime wall is absolute: `ezydev.sh` exits "development needs a native install" against any Docker home, because compilation needs files on disk and a JDK (the Docker runtime is a JRE). Setup sequence:

1. Install a native EzyPlatform (path A). If you already have a Docker one, `ezydev check` reports `install_mode=docker` and you install a **second, native** instance — it picks free ports so both coexist.
2. `ezydev setup` once per machine (5–15 min): private JDK 8, Maven 3.9, the EzyPlatform SDK, and dev libraries not on Maven Central, all inside `<install>/dev` — nothing system-wide.
3. The build loop: `ezydev create` / `link` / `export` (compile + deploy + activate + restart).

For a VPS build host, the entire chain is verified end-to-end non-interactively in [remote-development.md](remote-development.md) §8 (~75s setup, ~24s export, then pure-REST deploy via `POST /api/v1/projects/upload` + `activate {restart:true}`).

**Traps:** JDK 8 is a hard requirement for compiling (`java_is_8` greps `"1\.8"`) even though the runtime may be Java 11 — Java 8 bytecode runs fine forward. Windows has extra frictions (jar-locking forces stops, CRLF corruption when scp-ing scripts to Linux — `tr -d '\r'`, rsync absent in Git-Bash); a Linux VPS is the clean build host. The repo's `scripts/ezy` applies a runtime patch for the SDK 0.2.8 scaffold bug automatically.

---

## P5 — Disposable isolated sandbox project

**Your path: D — `ezy new --mode local` (Docker).** Owner: pinned CLI via `scripts/ezy`.

```bash
./scripts/up.sh                                        # once, so the pinned core image exists locally
./scripts/ezy new ../my-sandbox --mode local           # Windows: .\scripts\ezy.ps1
```

This creates a fully independent Docker Compose project — unique project name, auto-picked free ports, random DB passwords — using the stack-pinned local core image, not the upstream Hub image. No Java/Maven/MySQL on the host. Then create the first admin at its printed `/setup-admin` URL, reveal the token, paste into `environment.json`, `ezy check`.

**Traps:** if Docker is missing the CLI offers to install it (OrbStack mac / get.docker.com linux / Docker Desktop Windows via winget). A first-boot web-404 race is normal and auto-handled with one restart. This is a *project* sandbox — for behavior verification of the platform itself, this corpus uses a dedicated sandbox compose project ([verification-playbook.md](verification-playbook.md)), never the local dev checkout.

---

## P6 — Production / multi-instance operator

**Your path: Dokploy golden-image deployment.** Owner: this repo's [dokploy-deployment.md](dokploy-deployment.md) runbook + [getting-started.md](getting-started.md) Path B.

Production is deliberately **not** any of the install paths above. You deploy isolated instances from a private golden Docker image + Dokploy template (memory-tuned MySQL 8.0, isolated volumes). Read the runbook — it is the source of truth. Condensed: build golden image → push to your GHCR → connect registry+template in Dokploy → `deploy-instance.py` → **immediately** create admin at `/setup-admin`.

**Traps (each one is a documented production incident):** single-level admin subdomains only (`site-x-admin.example.com`, not `admin.site-x.example.com` — Cloudflare Universal SSL does not cover multi-level). `/setup-admin` is unauthenticated until the first admin exists — an internet-facing sensitive window. **Changing the image tag does NOT upgrade existing instances** — Docker volumes keep old binaries; use the in-app upgrade workflow. ezysupport's nginx/certbot host-control executes shell on the host and is **not docker-aware** (open questions 25/44) — do TLS at the reverse proxy, never through the plugin, in Docker deployments.

---

## P7 — Everything remote on my VPS

For the combined local↔VPS source/content workflow, read [synchronized-development.md](synchronized-development.md) first.


**Your path: E — native on the VPS (which makes the VPS both runtime host AND build host in one).** Owner: upstream `ezyplatform-vps` skill, or the verified manual recipe.

A native VPS is the only single machine that is simultaneously a production-capable runtime and a compile-capable build host — a Docker VPS needs a separate native install somewhere for compilation. The verified non-interactive recipe (Debian 13, `docs/remote-development.md` §8):

```bash
apt-get install -y libaio1t64 libnuma1 libncurses6 xz-utils curl   # only libaio1t64 missing on Debian 13
EZY_ADMIN_PASSWORD='<pw>' bash install.sh install --dir <dir> --admin-email .. --admin-user .. --lang en
bash ezydev.sh setup --dir <dir> --no-profile     # Maven+SDK+dev-libs, ~75s
bash ezydev.sh export --dir <dir>                 # compile+deploy+activate, ~24s
# then operate entirely over REST — POST /api/v1/login gives a programmatic token
```

**Traps:** needs ~2 GB RAM + swap for admin+web+MySQL. Native binds loopback-only by default (good — put a reverse proxy in front). The `ezyplatform-vps` helper is apt-only in practice (Debian/Ubuntu); other distros unverified (open question 71). CRLF corruption when copying scripts Windows→Linux is real — pipe through `tr -d '\r'`.

---

## P8 — I am an AI agent / bot driving setup for a user

**Your path: read this page as a decision procedure, then drive the owning skill — never reimplement it.**

Decision procedure:

```
1. Does the user need to compile Java plugins/themes?
   YES → native mandatory → path A (their machine) or E-native (their VPS).
   NO  → 2.
2. Does the user have/want a VPS production site?
   YES → path E (ezyplatform-vps).
   NO  → 3.
3. Do they have Docker installed and running?
   YES → prefer docker (auto-restart, cleaner): path B (end user) or C/D (this repo's pinned dev workflow).
   NO  → path A native (the installer never mentions Docker when docker=no).
4. Content-only work on an existing site → ezy new --mode live (nothing installed).
```

Rules of engagement: use the upstream skills' own `NEED`/`RESULT` protocols — exit 3 + `NEED <code>` is a requirement to satisfy then re-run (idempotent), not a failure. Pass the admin password only via `EZY_ADMIN_PASSWORD` env, never in a file or chat. The bootstrap is fully programmatic: install → `POST /api/v1/login` → token → full REST operation with zero manual UI steps (verified). Verify with real HTTP checks, but **never trust a bare 200** — unmatched routes return 200+HTML on the web lane; check for expected content.

Per-OS invocation cheatsheet: macOS/Linux run `.sh` directly; Windows uses the `.ps1`/`.bat` wrappers (this repo's `up`/`parity`/`sync-agent-skills`/`rollback`/`ezy`) through Git-Bash — never the bare WSL-shim `bash`.

---

## P9 — The Windows story end-to-end

| What | Works natively on Windows? |
|---|---|
| Native EzyPlatform install (JDK 8 + MySQL 8.4 + runtime) | ✅ yes — `install.ps1` is first-class, verified on `C:\ezyplatform-dev-site` |
| The pinned `ezy` CLI itself | ✅ yes — pure Python; this repo's launcher now has `ezy.ps1`/`ezy.bat` wrappers |
| This repo's orchestration scripts (`up`, `parity`, `sync`, `rollback`) | ✅ yes — but only through the `.ps1`/`.bat` wrappers into **Git-Bash** (never the WSL shim `bash` on PATH, which enters the wrong minimal `docker-desktop` distro) |
| Docker Desktop + Compose | ✅ yes |
| Compiling plugins | ✅ yes but with frictions (jar-locking, CRLF, no rsync) — a Linux VPS is cleaner |
| Windows ARM64 | ❌ no — installer is x64-only |
| Windows Service autostart / headless Server Core | ❌ no — only `schtasks` on logon (requires a logged-in user) |

---

## Traps that apply to EVERY path (read once, whichever path you took)

1. **The #1 operational trap:** a fresh install starts only ~41 of 176 appenders — nearly all business automation (marketing, rating, CRM, delivery, payment renewals) is **OFF by default**. Start what you need via `PUT /api/v1/settings/data-appenders/{name}/start` ([maintenance-playbook.md](maintenance-playbook.md), open question 26).
2. **Mail is broken until configured:** ezymail defaults to an empty SMTP host — everything goes to `SEND_ERROR` silently, which compounds with the default `web_url=http://localhost:8080` to make user registration/activation silently impossible. Configure real SMTP AND the real public `web_url` before any user-facing flow.
3. **`/setup-admin` is unauthenticated until the first admin exists** — create it immediately; on internet-facing deployments this is a sensitive window ([security-hardening.md](security-hardening.md)).
4. **First-boot web `/` 404 is normal** while Java+migrations run (minutes).
5. **No content routes without a theme:** the stock `welcome` theme renders nothing — install+activate a content-aware theme.
6. **Never trust a bare HTTP 200** — the web lane returns 200+HTML for unmatched paths. Verify expected content, not status.
7. **The volume rule:** redeploying a Docker image does not upgrade an existing instance's files — volumes persist old binaries; use the in-app upgrade workflow.
8. **Migrations run once by filename** — never edit a released migration; rollback of code does not un-apply SQL.

---

## Where each answer lives (the evidence layer underneath this page)

This page is a router. The verified truth behind each claim lives in: [remote-development.md](remote-development.md) (VPS provisioning/build/operate, VERIFIED-VPS), [verification-playbook.md](verification-playbook.md) (how behavior gets verified on the sandbox), [open-questions.md](open-questions.md) (what is still unknown — 33+ numbered gaps), [troubleshooting.md](troubleshooting.md) (failure modes), [maintenance-playbook.md](maintenance-playbook.md) (upgrade/migration/rollback), [security-hardening.md](security-hardening.md) (pre-exposure checklist), and the upstream skills in [skills/upstream/](../skills/upstream/). If this page and a Track B doc disagree, the Track B doc wins — and please open a PR fixing this page.
