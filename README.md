# EzyPlatform Core Stack

A shared foundation for developing multiple EzyPlatform apps, not a landing page app. The stack includes EzyPlatform **1.6.3**, EzyArticle **1.5.8** already active, Java 11 in the container, and MySQL 8.0. The runtime builds from CPPAI's Dockerfile; the ezy CLI, CPPAI agent plugin repository, and Young Monkeys public skill packages are pinned in `upstream.lock.json`.

**Cloning or forking this stack for yourself?** Start with the [Getting started guide](docs/getting-started.md) — it covers what to change for your own accounts and the shortest correct path for both local development and Dokploy deployment. **Setting EzyPlatform up for the first time and not sure which install path is yours** (docker vs native, local vs VPS, end user vs developer)? Read the **[setup paths router](docs/setup-paths.md)** — it routes every persona to the correct path end to end. For everything else, the **[documentation index](docs/README.md)** is the map to all guides, the plugin knowledge base, troubleshooting, backup/restore, and development workflows.

New team? [Create your own core repository from this template and set up Devin Bots](docs/template-setup.md). Neither Devin nor AgentKit is required to run the core.

## Start on a development machine or cloud VM

Requires Git, Bash, curl, Python 3.11+, and Docker Engine or Docker Desktop with Docker Compose v2.17+. The Docker runtime does not require Java or MySQL on the host. The EzyPlatform image runs on `linux/amd64`; ARM hosts need amd64 emulation. The first run needs internet access to fetch source, releases, and base images.

**Operating systems — macOS and Linux** run the shell entry points directly:

```bash
./scripts/up.sh
```

**Windows** runs the shell entry points through a real POSIX bash (Git-Bash preferred, or WSL). Use the Windows wrappers instead of the `.sh` files — they locate a usable bash and forward shell-script arguments unchanged:

```powershell
.\scripts\up.ps1        # PowerShell
scripts\up.bat          # or cmd.exe
```

Install [Git for Windows](https://git-scm.com/download/win) (which provides Git-Bash) for the smoothest path; the wrappers fall back to WSL when Git-Bash is absent. Do not invoke the `.sh` files through the bare `bash` that ships with Windows — that is the WSL shim, which enters the wrong environment. Every `.sh` entry point has a matching `.ps1` and `.bat` wrapper (`up`, `parity`, `sync-agent-skills`, `rollback-1.6.1`); the pinned Python ezy CLI also has `ezy.ps1`/`ezy.bat` wrappers that prefer running it with Windows Python, falling back to the POSIX launcher only when Windows Python is unavailable. See [Cross-platform support](docs/cross-platform.md) for details.

On a fresh clone, start the runtime with `up.sh` first, then run the full sync in the [CLI and skills section](#cli-plugins-and-skills-for-agents). For the canonical multi-OS local↔VPS workflow shared by people and coding agents, read [Synchronized development](docs/synchronized-development.md). Startup already syncs the pinned Docker source and CLI. Full sync populates `.agents/skills/`, which is absent in a fresh clone. If both commands are started in the same checkout concurrently, their sync operations wait for the same file lock.

| Service | Default address |
|---|---|
| Admin | <http://127.0.0.1:9090/login> |
| First super admin setup | <http://127.0.0.1:9090/setup-admin> |
| Web | <http://127.0.0.1:8080/> |
| MySQL | `mysql:3306` on the Compose network; not published on the host |

**There is no default Admin account or password.** Open `/setup-admin`, create a super admin, then sign in at `/login`. Startup generates random database passwords in `.env`; do not commit, share, or replace it while using the same MySQL volume.

On first startup, Web `/` can temporarily return HTTP 404 while Admin is available. Wait for `up.sh` to finish its readiness checks and, if needed, restart EzyPlatform once. After recovery, a fresh core without a custom theme can show a default welcome page; that page does not verify that a plugin has loaded.

**Upgrading existing volumes:** Compose never replaces the core or modules already stored in an existing runtime volume. Back up first, keep the same Compose project and `.env`, then install the stack-pinned core from Admin → EzyPlatform as described below. [EzyPlatform 1.6.2](https://ezyplatform.com/api/v1/platforms/1.6.2/release-notes) changes Media access/upload behavior and [1.6.3](https://ezyplatform.com/api/v1/platforms/1.6.3/release-notes) exposes submitted upload filenames and hyphenates custom media folders; verify plugins that handle Media after upgrading. The Thymeleaf 3.1.7 incompatibility introduced at 1.6.1 still applies: `semi-theme` 1.0.2/1.0.1 remains blocked because its `modules/list.html` contains incompatible `onclick` expressions.

### Docker Hub rate limits

External runtime images are digest-pinned. `up.sh` uses a local image when present, otherwise probes Docker Hub before building. If Docker Hub cannot serve a pinned image (for example HTTP 429 on a shared egress IP), that run uses the same digest from Google Cloud's `mirror.gcr.io` cache; if Hub rate limiting appears after the initial probe, Compose is retried once with the same mirror. The digest is unchanged, so the image content is the same. Set `MYSQL_IMAGE`, `PYTHON_BASE_IMAGE`, or `ECLIPSE_TEMURIN_BASE_IMAGE` before `up.sh` (including through `COMPOSE_ENV_FILES`) to use an approved internal mirror instead; non-empty user-supplied values are never rewritten.

On a VM, ports bind to loopback only. Open a tunnel from your machine (replace `user@vm` with the VM's SSH address), then visit the URLs above:

```bash
ssh -N -L 9090:127.0.0.1:9090 -L 8080:127.0.0.1:8080 user@vm
```

Set `EZY_ADMIN_PORT` or `EZY_WEB_PORT` in `.env` if a host port is taken, or override them for one run:

```bash
EZY_ADMIN_PORT=19090 EZY_WEB_PORT=18080 ./scripts/up.sh
```

Use the URLs printed by `up.sh`. For an actual deployment, configure HTTPS and Admin access controls at a separate reverse proxy; do not expose the Admin port directly to the internet.

```bash
docker compose ps
docker compose logs -f ezyplatform mysql
docker compose stop   # retain data
./scripts/up.sh       # start again
```

### Upgrade an existing volume

Compose stores the database and runtime in separate volumes. Rebuilding the image does not replace the core or modules in an existing runtime volume. When the two core versions differ, `./scripts/up.sh` prints the mismatch and leaves Admin running so you can upgrade explicitly.

1. Back up both volumes before installing the upgrade. Keep the same Compose project and `.env`. Do not use `docker compose down -v`; it deletes both volumes.
2. Sign in as a super admin and open [EzyPlatform in Admin](http://127.0.0.1:9090/ezyplatform) (use the port printed by `up.sh`). Choose **Download version 1.6.3**, then **Install version 1.6.3**. Only proceed if Admin offers the version pinned by the stack: this page downloads the latest release, which may change.
3. Wait for the installation and restart to finish, then run `./scripts/up.sh` again. Check your installed plugins and settings before using the upgraded stack. The upstream installer replaces some core configuration files; reapply any local edits to those files against the new defaults from your backup.

Run the stack tooling tests from the repository root:

```bash
python3 -m unittest discover -s tests -v

# Windows PowerShell / cmd.exe
python -m unittest discover -s tests -v
```

## CLI, plugins, and skills for agents

The [catalog of 36 Ezy skills](skills/README.md) explains when to use each skill. All 36 upstream copies are tracked in [`skills/upstream/`](skills/upstream/) for reading on GitHub; the agent copies are synced to `.agents/skills/`.

```bash
./scripts/sync-agent-skills.sh
./scripts/ezy --version
```

On Windows use the wrappers instead (`.\scripts\sync-agent-skills.ps1`, `.\scripts\ezy.ps1 --version`; `.bat` equivalents exist for cmd.exe). The shell wrapper forwards into Git-Bash; the ezy wrapper prefers the pinned Python CLI natively so Windows paths remain valid, with a POSIX fallback when Windows Python is unavailable.

The CLIs run from pinned source or binaries in `.upstream/`, not from a global install. Sync fetches the [CPPAI Agents Plugins](https://github.com/cppai-vn/agents-plugins) repository and installs the pinned skills from that repository and the [EzyPlatform Skill Library](https://ezyplatform.com/ezyai/skill-library?lang=vi) into `.agents/skills/`.

- **EzyPlatform only:** Without `AGENTKIT_API_KEY`, the command above rebuilds the agent skill directory without AgentKit. It does not need an AgentKit account, key, or CLI.
- **Optional AgentKit:** Set your own licensed `AGENTKIT_API_KEY` in the environment before running the same command (or run `python3 scripts/sync-upstream.py --require-agentkit` directly). Sync exports the licensed `engineer` and/or `marketing` kit to the local `.upstream/agentkit/` cache and loads its `ak-*` skills into `.agents/skills/`. See the [optional setup and license boundaries](docs/template-setup.md#4-optional-add-agentkit).
- `./scripts/ezy` makes `--mode local`/`--mode both` projects self-contained. Unless `EZY_LOCAL_IMAGE` is explicitly set, the generated project receives a small `ezyplatform-image/` build context copied from the pinned `.upstream/ezyplatform-docker` source, a Compose `build:` recipe with the same core/EzyArticle versions and digest-pinned bases as this stack, and a local-only `ezyplatform-local/core:...` tag. It therefore builds the image on the machine where the project runs instead of pulling the unpublished `ezyplatform-stack/core` tag or falling back to upstream's stale `cppai/ezyplatform-app:1.6.1` Hub image. Set `EZY_LOCAL_IMAGE` only when you intentionally want a prebuilt image instead. The launcher also applies a temporary-copy compatibility patch for the SDK 0.2.8 scaffold bug without editing `.upstream/`: the SDK writes `pom.xml` before creating the project directory, so the launcher creates that empty directory before invoking the SDK.
- `.upstream/` and `.agents/skills/` are generated from the lock; do not edit them by hand. Choose **one** way to load skills per agent: the synced `.agents/skills/` directory or the marketplace described by the upstream README, not both. Application runtime plugins are separate from coding agent plugins: the stack includes EzyArticle; install or activate other modules as needed, not all marketplace modules by default.
- When an agent runs on another VM, configure the Admin URL via an authorized private connection rather than using another machine's loopback address.

See the [runtime plugin catalog](docs/plugins/README.md) and [sandbox installation procedure](docs/plugins/test-report.md) for Marketplace modules, and the [AgentKit workflow](docs/agentkit-workflow.md) for using the installed kits.

### Browser signup/login QA fixture

EzyLogin provides the JSON authentication APIs and page-fragment building blocks, but it does not create browser routes for `GET /login` or `GET /register`; the active theme must render them. For a disposable local QA fixture, run:

```bash
python3 scripts/install-plugins.py --only ezylogin --theme freestyle --browser-auth
```

This installs the pinned EzyLogin dependency closure, activates Freestyle, seeds `/login` and `/register` EzyArticle pages that submit to `/ezylogin/api/v1/login` and `/ezylogin/api/v1/register`, disables email activation in the **local** sandbox database, restarts the runtime, and verifies the rendered pages and login settings. Register a unique user on Web `/register`, then sign in on `/login`; both forms report `Access token status: ACTIVATED` on success. Do not use this fixture as a production or product-theme authentication UI.

When a protected Web page sends you to `/login`, the fixture returns you to the original path and query after an activated sign-in. Opening `/login` directly or supplying an unsafe return URL leaves you on the sign-in page. Re-run the command above to update an existing fixture.

### Update upstream pins

1. Verify the desired revisions of the [CLI](https://github.com/cppai-vn/ezyplatform-cli), [Docker](https://github.com/cppai-vn/ezyplatform-docker), and [Agents Plugins](https://github.com/cppai-vn/agents-plugins) (for example, `git ls-remote https://github.com/cppai-vn/agents-plugins.git HEAD`), then update `git` in the lock.
2. Public skill catalog: <https://ezyplatform.com/api/v1/skill-library/skills?limit=100>. For each updated package, download it from `https://ezyplatform.com/api/v1/skill-library/skills/<id>/package`, inspect the contents and name in `SKILL.md`, then record the ZIP's SHA-256 in `skill_library`. Sync rejects changed packages without a matching checksum. After changing Ezy pins, run `python3 scripts/sync-upstream.py --refresh-ezy-skills`, review the diff, and commit `skills/upstream/` with the lock. This command does not touch AgentKit or `.agents/skills/`.
3. To upgrade AgentKit, list versions using `./scripts/ak kit list-kits --json` (on a clean machine using `AGENTKIT_API_KEY`, run `./scripts/ak login --no-interactive --json` first) and update `agentkit.cli_version` / `agentkit.kits` / `agentkit.archives` in `upstream.lock.json` (the archive pins are immutable per-version URLs with SHA-256 and byte size from the official release page — copy them from the current `install.sh` pin block and verify each download once). Do not run `ak self-update` on the pinned launcher.
4. When changing Docker or an EzyPlatform/EzyArticle version, update the build arguments and image tag in `compose.yaml`. Check whether the upstream Dockerfile changed its base images; update the matching `additional_contexts` keys and digest-pinned defaults when it does (`docker buildx imagetools inspect <image>` prints the current digest). Test with new volumes before planning an upgrade of volumes containing data.
5. Run `./scripts/sync-agent-skills.sh` to apply the EzyPlatform pins and verify `./scripts/ezy`, Admin, and Web. For AgentKit changes, also verify `./scripts/ak` and the updated kit with `AGENTKIT_API_KEY` present.

## Create an application on the core

Use the [Admin and Web UI/UX guidelines](docs/ui-ux-guidelines.md) when designing or reviewing an app interface.

Keep application source in a separate repo; this stack provides the runtime and toolkit. To create a content project and reuse a running Admin, use CLI `live` mode, which means **connect to an existing Admin**, not necessarily production:

```bash
STACK="$PWD"  # Run from the stack checkout.
"$STACK/scripts/ezy" new ../my-app --mode live --admin-url http://127.0.0.1:9090
cd ../my-app
# Reveal the Access Token at /admins/me and enter it in environment.json privately.
"$STACK/scripts/ezy" check
```

For an independent content sandbox, run `./scripts/ezy new ../my-local-app --mode local` from the stack checkout. The generated Compose project is portable: it carries `ezyplatform-image/` and builds the pinned core+EzyArticle image locally on first `docker compose up -d`, so it can be moved to another machine without requiring this checkout's local Docker image cache or a public `ezyplatform-stack/core` repository. Use its printed URLs, create the first Admin, and enter its token before running `check` from the generated project. Existing projects generated before this repair can be converted in place with `python3 scripts/repair-ezy-local-project.py /path/to/project` (use `--check` first to preview); the script changes only the Compose build recipe and the `EZY_IMAGE` line, preserves the rest of `.env`, and refuses to replace a custom image unless `--force-image` is passed. If the project previously booted, its `ezyplatform-data` volume can still contain older application files because Docker does not repopulate named volumes when the image changes; follow the volume-upgrade procedure in [docs/backup-restore.md](docs/backup-restore.md) rather than deleting data casually. To test against the stack's shared runtime instead, use `--mode live` against the local core started by `./scripts/up.sh`.

For a Java plugin, use the stack's scaffold helper in the [plugin build skill](skills/ezy-build-plugin/SKILL.md), not `ezy new`. The skill covers native builds, packaging, and testing on Docker dev. Do not commit `environment.json`, tokens, or passwords.

## Multi-instance deployment on Dokploy

For deploying multiple isolated EzyPlatform instances across one or more Dokploy servers using a private Golden Image (`deploy/golden/`) and a Dokploy Custom Template (`deploy/dokploy-template/`), see the [Dokploy deployment runbook](docs/dokploy-deployment.md).

Resources: [EzyPlatform Guide](https://youngmonkeys.org/projects/ezyplatform?tab=guide) · [FAQ](https://ezyplatform.com/faq) · [Blog index and background for agents](docs/research/ezyplatform-blogs/README.md).

## License and security

This repository's own code and documentation are under the [MIT License](LICENSE) — but bundled third-party materials (CPPAI, Young Monkeys/EzyPlatform, AgentKit) keep their own terms; read the note in the LICENSE file before redistributing. For reporting vulnerabilities and the secrets/security checklist, see [SECURITY.md](SECURITY.md). To create the keys and tokens needed for deployment, follow [docs/credentials-setup.md](docs/credentials-setup.md).
