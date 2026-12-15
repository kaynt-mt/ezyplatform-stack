# AgentKit 3.4.0 upgrade recheck — 2026-12-15

## Status

**VERIFIED-ARTIFACT/RUNTIME-SMOKE** for the supply-chain pin, Linux CLI execution, portable kit export, and the stack's exact sync path. This is **not** a full runtime review of all 148 AgentKit skills.

Adopted in this change: CLI `3.4.0`, engineer kit `3.4.0`, marketing kit `3.4.0`, installer SHA-256 `7aed9c8b5bb40dbbd968164bb30f7c3929d5247a026df0364739620996fa4142`.

## Supply-chain facts verified

- `https://agentkit.best/install.sh` redirects to `https://releases.agentkit.best/install.sh`.
- Current installer length: **35,249 bytes**; SHA-256 **`7aed9c8b5bb40dbbd968164bb30f7c3929d5247a026df0364739620996fa4142`**; server `Last-Modified`: **Tue, 15 Dec 2026 01:33:53 GMT**.
- The installer's direct channel pins are stable **`3.4.0`** and beta **`3.5.0-beta.5`**. Its linux/amd64 stable archive pin is `https://releases.agentkit.best/binaries/3.4.0/ak_3.4.0_linux_amd64.tar.gz`, **21,796,073 bytes**, SHA-256 **`cc9c884a8c6010081d3294e090f1fc5fa7c20dc297b1bdff7660eee11bc06d5f`**.
- The explicit-version path uses pinned bootstrap verifier `2.2.0-beta.8`; linux/amd64 bootstrap archive SHA-256 **`a800fb65dcd6a25331f41326a589c5f9383760f8659707de9d09642fcac71968`**.
- Static installer review found no `eval`, no credential/token access pattern, and no unexpected host outside `agentkit.best`, `releases.agentkit.best`, GitHub release URLs, and documentation links. The installer verifies exact archive SHA-256/byte size, rejects unsafe archive paths, uses a private workdir, and uses the signed verifier chain for explicit/custom versions.
- The previous lock failed because the mutable installer no longer matched the earlier hash `259e3e776c830bb246948015f80fa9ff7b605e5660c1ee7b1899e2cf4d891a0a`; the failure mode was exactly `AgentKit installer SHA-256 mismatch`.

## Linux execution evidence

| Check | Result |
|---|---|
| Current installer default | installed `ak 3.4.0`; `ak --version` printed `ak 3.4.0` |
| Explicit rollback/reference install | `AK_VERSION=3.3.2` installed `ak 3.3.2` through the pinned bootstrap verifier |
| API-key login | succeeded in an isolated home; active kit IDs were exactly `engineer` and `marketing` |
| `ak kit list-kits --json` | both kits report registry version `3.4.0` |
| Portable export shape | still `agentkit-portable/skills`, matching the stack sync contract |

Sync-relevant CLI commands remain present: `ak login --no-interactive --json`, `ak whoami --json`, `ak kit list-kits --json`, and `ak kit init <kit> --target portable --channel stable --version <version> --out <dir> --yes --no-interactive`.

## Portable kit compatibility

Both kits exported successfully at 3.4.0. No skill names were added or removed:

| Measure | 3.3.2 / 3.4.0 engineer | 3.3.2 / 3.4.0 marketing |
|---|---:|---:|
| Skill directories | 105 | 83 |
| Shared with other kit | 40 | 40 |
| Kit-only skills | 65 | 43 |

The two kits still produce **148 unique deduplicated AgentKit skills**. The shared 40 skills are byte-identical across kits, so the stack's conflict detection passes. With the current **35** Ezy skills, the expected total remains **183 skills in `.agents/skills`**.

File-level content did change even though names did not. Engineer diffs touch 24 skills, including `ak-brainstorm`, `ak-code-review`, `ak-orchestrate`, `ak-react-best-practices`, `ak-review-pr`, `ak-scout`, `ak-ship`, `ak-ui-ux-pro-max`, `ak-worktree`, and `ak-xia`. Marketing diffs touch 23 skills, including `ak-analytics`, `ak-competitor`, `ak-marketing-research`, `ak-play`, `ak-seo`, `ak-ui-ux-pro-max`, and shared workflow skills.

## Workflow-relevant 3.4.0 deltas

- `ak-brainstorm` now requires an **Unverified** field when a recommendation depends on an unmeasured claim or circular evaluation.
- `ak-scout` defaults harder to local search; parallel agents require independent domains, user-authorized delegation, and runtime permission.
- `ak-code-review` adds a positional `parallel` Diff+ mode with a shard planner and declares Node.js 20+ compatibility for that planner.
- `ak-review-pr` no longer runs a shell command merely to parse arguments while loading.
- `ak-ship` adds a merge-risk score/mitigation before PR writes and a `--skip-risk` flag.
- `ak-worktree remove` refuses changed, untracked, or ignored files unless `--force`; use `--dry-run` and owner approval before any destructive force cleanup.
- `ak-xia` adds `--observe <url-or-app>` for behavior scenarios before compare/port work.
- `ak-ui-ux-pro-max` moved generated output to `design-system/<project-slug>/...` and changed its data contract; smoke checks passed for Python syntax and a real `search.py --domain style minimalism` query, but not for browser/Node behavior.
- `ak-react-best-practices` is no longer self-contained in the portable export: it ships only `SKILL.md` and fetches rules at runtime from a pinned `vercel-labs/agent-skills` commit. Treat it as unavailable in offline or network-restricted lanes even though sync succeeds.
- `ak-seo` adds an explicit WordPress `publish` path. This does **not** weaken the stack's owner-approval gate for public publishing.
- `ak-play` reads Stripe metrics directly through `STRIPE_SECRET_KEY`; do not store that key in the repository or artifacts.
- New CLI surfaces include `bwak`, `guard`, `subscriptions`, `account`, `contributor`, expanded `ak mcp gateway *`, `ak skills audit`, and skill-security trust commands. They are inventory facts, not adopted workflow requirements.

## Sync behavior correction retained in this change

`sync-agent-skills.sh` already bypasses AgentKit entirely when `AGENTKIT_API_KEY` is absent. Direct `sync-upstream.py` keeps the saved-login path: it must still ensure the pinned CLI before it can tell whether an interactive AgentKit login is available. The behavior correction is narrower than the first draft of this upgrade: in default/non-required mode, installer network or verification failures skip AgentKit with a notice instead of aborting the otherwise usable Ezy-only sync; `--require-agentkit` still fails closed.

Cached kit exports are not treated as a complete AgentKit installation unless the matching pinned CLI is also usable. That preserves the `scripts/ak` launcher contract and avoids hiding CLI recovery when a key or saved login is available.

## Verification performed on the final pin update

- `AK_VERSION=3.4.0 AK_INSTALL_DIR=<temporary> sh install.sh` → `ak 3.4.0`.
- Licensed export smoke: `engineer` and `marketing` portable exports at `3.4.0` completed with the expected `agentkit-portable/skills` contract.
- `./scripts/sync-agent-skills.sh` with a licensed key on this checkout → exit 0; installer completed the authenticated `3.4.0` pin path, exported `agentkit/engineer: 3.4.0` and `agentkit/marketing: 3.4.0`, and produced `183 skills in .agents/skills`.
- `python3 -m unittest discover -s tests -v` → **209 tests, OK** on the final pin/docs revision.

## Regression risks and boundaries

- **Mutable installer:** the exact hash pin is intentional supply-chain protection, but every upstream installer rotation can make a required AgentKit sync fail until reviewed. Do not bypass the hash check.
- **Not runtime-proofed:** all 148 skills, Windows/macOS installer execution, Node-based skill tests, browser behavior, and cryptographic reimplementation of the Ed25519 verifier chain are unverified here.
- **Node requirement:** run Node.js 20+ tests for changed planner/worktree/marketing scripts before relying on those specific workflows.
- **Network-restricted lanes:** do not rely on `ak-react-best-practices` offline; its rules now require live upstream fetches.
- **Approval gates unchanged:** public publishing, destructive worktree cleanup, production writes, credential changes, and real marketplace/payment operations still require explicit owner approval.
- Open question 392 remains only partially answered: current installer behavior is verified, but old-installer byte diffing and upstream authorization provenance are not settled.
