# Synchronized development across Linux, macOS, Windows and a VPS

> **Track A — how-to / using / operating.** This is the canonical workflow for people and coding agents working on the same EzyPlatform project from different machines.

## The synchronization contract

1. **Git is the source-code source of truth.** Commit before synchronizing plugin/theme source to a VPS.
2. **The pinned CLI/scripts are the same on every OS.** macOS/Linux run `./scripts/ezy`; Windows runs `.\scripts\ezy.ps1` or `scripts\ezy.bat`. Shell entry points use their matching `.sh`/`.ps1`/`.bat` wrappers.
3. **Content projects can carry local and production environments side by side** through `ezy new --mode both`; select production with `EZY_ENV=production`.
4. **Java compilation happens on a native EzyPlatform install**, normally the Linux VPS. Docker runtimes are runtimes, not compile hosts.
5. **Production writes stay explicit.** Pull/preview first, publish with the pinned CLI, and keep admin tokens in environment/secret storage rather than committed files.

## Content/site work: local ↔ VPS production

Create the project once with both environments:

```bash
# macOS/Linux
./scripts/ezy new ../my-site --mode both --admin-url https://admin.example.com

# Windows PowerShell
.\scripts\ezy.ps1 new ..\my-site --mode both --admin-url https://admin.example.com
```

Daily loop on any OS:

```bash
ezy check                         # validate the default/local environment
ezy sync status                   # inspect server/local drift
ezy pull-all --write              # server -> local, when production is ahead
ezy publish plan                  # local -> server dry run
EZY_ENV=production ezy publish apply --yes   # explicit production publish (macOS/Linux)
```

Windows PowerShell sets the production environment for one invocation differently:

```powershell
$env:EZY_ENV='production'; .\scripts\ezy.ps1 publish apply --yes; Remove-Item Env:EZY_ENV
```

Different agents can therefore work on the same content repository on Linux, macOS or Windows: pull first, edit locally, commit/push the project repository for collaboration, and publish to production only through the explicit production environment.

## Java plugin/theme work: local edit, VPS compile/deploy

Use `scripts/vps-sync.py` for the missing source-transport step. It uses `git archive` over standard OpenSSH, so it behaves consistently on all three OSes, does not require rsync on Windows, and avoids CRLF corruption. It copies **committed HEAD only**.

One-time VPS build-host bootstrap after the native install exists. The examples use `python3`; on Windows use `python` instead:

```bash
python3 scripts/vps-sync.py bootstrap-dev --ssh user@vps \
  --install-dir ~/ezyplatform-remote --setup
python3 scripts/vps-sync.py check --ssh user@vps --install-dir ~/ezyplatform-remote
```

Iterative plugin loop from any OS:

```bash
git add -A && git commit -m "work in progress"
python3 scripts/vps-sync.py build --ssh user@vps \
  --install-dir ~/ezyplatform-remote \
  --source . --dest ~/builds/my-plugin
```

`--dest` must be a dedicated sync-owned checkout directory, not a directory containing server-only settings or manual edits. `build` pushes the committed source and runs `bash ~/ezydev.sh export --dir <install>` on the VPS, compiling, deploying and activating server-side. Use `--no-push` to rebuild the existing remote tree and `--no-restart` when appropriate.

## Direct-on-VPS operation

When the coding agent should operate the VPS site directly rather than synchronize a local project, use the official `ezyplatform-vps` workflow/skill and this repository's [remote development runbook](remote-development.md). Prefer SSH-mediated loopback admin access when possible; expose the admin lane publicly only behind TLS and an access restriction.

## Environment ownership rules

- Local Docker/dev data is disposable unless the owner says otherwise.
- VPS production data is never deleted or reset by synchronization tooling.
- `.env`, `environment.json` tokens, admin passwords and host-specific private values are never committed.
- Public reverse proxy/TLS and DNS remain infrastructure concerns outside this repository; the Dokploy runbook covers template deployment.
