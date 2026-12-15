# AgentKit installer drift recheck — 2026-12-15

## Status

**VERIFIED-ARTIFACT/RUNTIME-SMOKE** for the installer pin and the sync failure mode. This is a supply-chain pin refresh and sync-robustness note, not an AgentKit feature review and not an upgrade of the pinned CLI/kit versions.

## Facts verified

- `https://agentkit.best/install.sh` currently redirects to `https://releases.agentkit.best/install.sh`.
- Current installer length: **35,249 bytes**; SHA-256 **`7aed9c8b5bb40dbbd968164bb30f7c3929d5247a026df0364739620996fa4142`**.
- Server `Last-Modified`: **Tue, 15 Dec 2026 01:33:53 GMT**.
- The installer now pins stable **`3.4.0`** and beta **`3.5.0-beta.5`** in its direct channel pins. The stack lock still pins CLI and kits at **`3.3.2`** pending a separate feature/compatibility review.
- Running the current installer with `AK_VERSION=3.3.2` and a temporary `AK_INSTALL_DIR` completed the authenticated-pin path and produced `ak 3.3.2`; the explicit-version path uses the pinned bootstrap verifier rather than the direct stable archive pin.
- Before this refresh, `python3 scripts/sync-upstream.py` stopped with `AgentKit installer SHA-256 mismatch` when AgentKit syncing was requested. In Devin snapshot builds this surfaced as the repo blueprint maintenance failure because the licensed-key path uses `--require-agentkit`.

## Sync behavior correction

`sync-agent-skills.sh` already bypasses AgentKit entirely when `AGENTKIT_API_KEY` is absent. Direct `sync-upstream.py` keeps the saved-login path: it must still ensure the pinned CLI before it can tell whether an interactive AgentKit login is available. The behavior correction is narrower: in default/non-required mode, installer network or verification failures skip AgentKit with a notice instead of aborting the otherwise usable Ezy-only sync; `--require-agentkit` still fails closed.

Cached kit exports are not treated as a complete AgentKit installation unless the matching pinned CLI is also usable. That preserves the `scripts/ak` launcher contract and avoids hiding CLI recovery when a key or saved login is available.

## Verification performed on 2026-12-15

- `AK_VERSION=3.3.2 AK_INSTALL_DIR=<temporary> sh install.sh` → `ak 3.3.2`.
- `env -u AGENTKIT_API_KEY ./scripts/sync-agent-skills.sh` → exit 0, `35 skills in .agents/skills`.
- `env -u AGENTKIT_API_KEY python3 scripts/sync-upstream.py` → exit 0, notice `AgentKit not authenticated: set AGENTKIT_API_KEY or run './scripts/ak login'; skipping AgentKit skills.`, then `35 skills in .agents/skills`.
- `AGENTKIT_API_KEY=<licensed-key> ./scripts/sync-agent-skills.sh` → exit 0; installer completed the authenticated `3.3.2` pin path, exported `agentkit/engineer: 3.3.2` and `agentkit/marketing: 3.3.2`, and produced `183 skills in .agents/skills`.
- `python3 -m unittest discover -s tests -v` → **209 tests, OK**.

## Boundaries and follow-up

- The stable-channel move to AgentKit `3.4.0` is **not adopted** here. Treat it as a separate release review: compare CLI/kit changes, verify the exported portable skills, then update `agentkit.cli_version` and both kit pins deliberately.
- The installer URL is mutable. The exact SHA-256 pin is intentional supply-chain protection, but every upstream installer rotation can make a required AgentKit sync fail until the pin is reviewed. Do not bypass the hash check; either review and refresh the pin or implement a separately verified immutable-release bootstrap design.
- No marketplace write, production write, credential value, or private session/environment detail is part of this note.
