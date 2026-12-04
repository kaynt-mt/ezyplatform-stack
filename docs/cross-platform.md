# Cross-platform support

> **Track A — how-to / using / operating.** Operational procedure: answers "how do I do X?" For verified mechanism/gap truth, see the Track B docs in the [docs index](README.md#the-two-research-tracks).

How the stack's entry points run on macOS, Linux, and Windows, and how the test suite stays truthful on each.

## The entry points

The operational entry points are POSIX bash scripts in `scripts/`:

| Shell script | Purpose |
|---|---|
| `up.sh` | Build or reuse the core image, start MySQL/Admin/Web, wait for readiness |
| `parity.sh` | Compare a cloud checkout against a local checkout (commit, image, plugins, schema, ports) |
| `sync-agent-skills.sh` | Sync the AgentKit/Ezy skill set (licensed AgentKit when `AGENTKIT_API_KEY` is set) |
| `rollback-1.6.1.sh` | Roll back from 1.6.1 to the verified 1.6.0 checkpoint (dry-run by default) |
| `ezy` | Run the pinned ezy CLI (bash launcher on POSIX; native Python wrappers `ezy.ps1`/`ezy.bat` on Windows) |

These scripts orchestrate `docker`, `docker compose`, Python 3 (`python3` or `python`), and `curl`, and they assume a POSIX userland (bash parameter expansion, heredocs, POSIX file locks in the Python helpers). They are the single source of truth for every operating system — they are **not** duplicated per platform.

## macOS and Linux

Run the `.sh` entry points directly. No wrapper is needed or used.

```bash
./scripts/up.sh
./scripts/parity.sh --cloud ../cloud --local ../ezy-stack-local
./scripts/sync-agent-skills.sh
```

A system `bash`, Python 3.11+ (`python3` on macOS/Linux; usually `python` on Windows), and `curl` are expected on `PATH`. macOS ships `bash` 3.2 at `/bin/bash`, which is sufficient for these scripts; a Homebrew bash works too. The stock Xcode Command Line Tools `python3` can be Python 3.9, which is too old for this repository. Install Python 3.11+ (for example `brew install python@3.12`) and put Homebrew's unversioned bin directory first on `PATH`, commonly `$(brew --prefix python@3.12)/libexec/bin`.

## Windows

Windows has no native POSIX bash suitable for these scripts. The `bash` that Windows exposes on `PATH` (`C:\Windows\System32\bash.exe`) is the **WSL shim**: it enters the default WSL distribution rather than a POSIX userland with the repository tooling. For Docker Desktop users the default distribution is the minimal `docker-desktop` image, which cannot drive the compose project at all. Invoking the `.sh` files through that shim fails with errors such as `execvpe(/bin/bash) failed`.

Instead, use the Windows wrappers. Each `.sh` entry point has a PowerShell wrapper (`.ps1`) and a CMD wrapper (`.bat`) with the same base name:

```powershell
.\scripts\up.ps1                  # PowerShell
scripts\up.bat                    # cmd.exe

.\scripts\parity.ps1 --cloud C:\cloud --local C:\ezy-stack-local
.\scripts\sync-agent-skills.ps1
.\scripts\rollback-1.6.1.ps1 --execute --both
.\scripts\ezy.ps1 --version
```

The shell-entrypoint wrappers forward **every argument and environment variable unchanged** into the corresponding `.sh` script, then propagate the exit code. They are thin shims over two shared helpers:

- `scripts/lib/Resolve-Bash.ps1` — locates a usable POSIX bash.
- `scripts/lib/Invoke-PosixEntrypoint.ps1` — converts the script path and executes the script.

`ezy.ps1`/`ezy.bat` are different: the pinned ezy CLI is Python and already contains its Windows-specific branches, so those wrappers prefer invoking `scripts/ezy_runner.py` directly with Windows Python. This keeps Windows project paths native rather than routing them through WSL/MSYS rewrites. If no working Windows Python exists, they fall back to the POSIX launcher through the shared bash resolver and translate explicit project directories for `new`/`check` in WSL or Cygwin; install Windows Python 3.11+ for full native-path compatibility.

### Bash resolution order on Windows

The resolver picks the first working candidate:

1. **Git-Bash** (preferred) — lightweight, predictable, ships with [Git for Windows](https://git-scm.com/download/win), and provides MSYS2 path conversion plus working access to the Windows `docker`, Python interpreter, and `curl` on `PATH`. Verified end-to-end on a Windows 11 host: `sync-agent-skills` runs cleanly through Git-Bash with exit code 0.
2. **A non-WSL bash on `PATH`** — for example a user-pinned MSYS2 or Cygwin bash.
3. **WSL** (fallback) — uses the default WSL distribution. This requires the repository to be reachable through `/mnt/<drive>` and `docker`/Python to be available inside that distribution. Because many Docker Desktop users have `docker-desktop` as the default (minimal) distribution, this path is the least reliable and only a fallback.

The resolver **never** prefers the bare WSL shim ahead of Git-Bash.

### Why Git-Bash rather than rewriting in Python

The bash scripts are small orchestration layers around tools (`docker compose`, Python heredocs, `curl`) that are themselves cross-platform. Keeping one POSIX implementation avoids the drift and double maintenance of a parallel Python or PowerShell port, and it keeps Windows behavior byte-for-byte identical to the macOS/Linux behavior the CI and most developers exercise. The wrappers add only path resolution, not a second implementation.

## Continuous verification

`.github/workflows/cross-platform-ci.yml` runs the portable test suite and pinned CLI smoke test on GitHub-hosted Ubuntu, macOS, and Windows runners. That CI is the authoritative recurring check for OS-specific regressions; a single Linux development environment cannot truthfully emulate macOS or Windows kernel/filesystem behavior.

## The test suite

Run the suite from the repository root:

```bash
python3 -m unittest discover -s tests -v

# Windows PowerShell / cmd.exe
python -m unittest discover -s tests -v
```

The suite is truthful on all three operating systems. Tests that invoke POSIX bash locate a real bash through `tests/posixbash.py` (the same preference order as the runtime wrappers) and **run** when one is available, or **skip with a clear reason** when it is not — instead of failing with a misleading `execvpe` or `Win32 application` error. Tests that need POSIX-only capabilities such as `fcntl` file locks skip on Windows (`os.name == "nt"`) regardless of bash, because that capability does not exist there.

Expected results:

| Environment | Result |
|---|---|
| POSIX container (`python:3.14-alpine` + bash + git) | full suite OK, no skips; represents Linux |
| Windows host with Git-Bash | full suite OK with documented POSIX-only skips; bash-only tests run through Git-Bash |
| Windows host without any POSIX bash | bash-dependent tests skip; pure-Python tests still pass |
| macOS | same as Linux (system bash) |

The 11 Windows skips break down as follows, and each is a truthful skip rather than a hidden failure:

- **6 parity tests** — `parity.sh` drives embedded CPython against Windows checkout paths while its shell-script mocks need MSYS `/c/...` paths. Windows CPython reports `os.path.exists('/c/...') == False`, so the two representations cannot be reconciled in one invocation. These tests run in full in the POSIX container lane.
- **4 AgentKit sync tests** — they execute the `ak` shell-script CLI and the POSIX installer, which is intentionally unsupported on Windows.
- **1 upstream-lock test** — uses POSIX `fcntl` non-blocking file locks, which do not exist on Windows.

By contrast, genuinely portable bash orchestration **does** run on Windows through Git-Bash: the `up.sh` runtime tests, the `entrypoint-golden.sh` tests, and the `ezy` launcher integration tests all execute and pass on a Windows host that has Git-Bash, because those scripts are bash-only and MSYS resolves their `C:\` env-var paths correctly.

## Verifying a new environment

After cloning on a new machine:

1. Windows: confirm Git-Bash exists, or install Git for Windows, and install Python 3.11+ (the launcher is normally `python`, not `python3`). macOS/Linux: confirm `bash`, `python3`, `curl` are on `PATH`.
2. Run the smoke entry point. Windows: `.\scripts\sync-agent-skills.ps1`; macOS/Linux: `./scripts/sync-agent-skills.sh`. A clean run prints the pinned commit lines and the skill count.
3. Run the test suite and confirm it ends in `OK` (with skips only for genuinely absent capabilities).
4. Start the runtime with `up` and confirm Admin and Web become ready.
