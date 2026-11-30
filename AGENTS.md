# Working with EzyPlatform Core

## Read this first — routing by scenario

Pick your scenario; it tells you which docs to read **before** doing anything else. The knowledge base is evidence-disciplined: verified claims carry evidence, unverified behavior lives in [docs/open-questions.md](docs/open-questions.md) — never guess what the platform does.

| Your scenario | Read in this order |
|---|---|
| **New project** — someone wants to build X on EzyPlatform | 1. [docs/use-cases/README.md](docs/use-cases/README.md) for the archetype analysis · 2. [docs/feature-matrix.md](docs/feature-matrix.md) *(when it exists — see open-questions if absent)* for "does the platform already do X" · 3. [docs/integration-surfaces.md](docs/integration-surfaces.md) for the reuse ladder before designing any custom integration |
| **Consulting / advisory** — answering "can EzyPlatform do X" | 1. [docs/feature-matrix.md](docs/feature-matrix.md) *(machine-readable capability lookup)* · 2. [docs/integration-surfaces.md](docs/integration-surfaces.md) §3 per-plugin API inventory · 3. per-plugin deep-dives in [docs/plugins/](docs/plugins/README.md) — **check the verification status markers**: ✅ dev-verified vs 🫙 artifact-only vs ❓ unknown |
| **Maintaining / operating an existing project** | 1. [docs/verification-playbook.md](docs/verification-playbook.md) for how to verify behavior safely · 2. [docs/maintenance-playbook.md](docs/maintenance-playbook.md) *(when it exists)* for upgrade/migration/rollback procedures · 3. [docs/troubleshooting.md](docs/troubleshooting.md) and [docs/plugins/pilot-verification.md](docs/plugins/pilot-verification.md) |
| **Keep building** — continuing development on an existing codebase | 1. [docs/plugins/integration/](docs/plugins/) per-plugin SPI deep-dives for the plugins involved · 2. [docs/research/core-service-reuse-boundaries.md](docs/research/core-service-reuse-boundaries.md) for reuse-vs-own decisions · 3. [skills/ezy-build-plugin/SKILL.md](skills/ezy-build-plugin/SKILL.md) for the build loop |
| **Question you cannot answer from the docs** | 1. Check [docs/open-questions.md](docs/open-questions.md) — the question may already be registered with its verification status · 2. If registered and open: follow its cheapest verification path on the sandbox · 3. If absent: verify on the sandbox per [docs/verification-playbook.md](docs/verification-playbook.md), or register it as a new open question — **never guess** |

**The sandbox rule:** behavior verification happens only on the sandbox compose project at `D:\ezyplatform-sandbox` (admin `127.0.0.1:19090`, web `127.0.0.1:18080`), never on this checkout's LOCAL compose project. Full procedure: [docs/verification-playbook.md](docs/verification-playbook.md).

---

- On a fresh clone, run `./scripts/up.sh` to start Admin/Web/MySQL and sync the pinned Docker source and CLI. Then run `./scripts/sync-agent-skills.sh` for the agent skills; it uses licensed AgentKit when `AGENTKIT_API_KEY` is available and otherwise keeps the Ezy-only skill set. Sync operations in the same checkout are serialized if run concurrently. On Windows use the matching wrappers instead of the `.sh` files (`.\scripts\up.ps1` or `scripts\up.bat`, and likewise for `sync-agent-skills`, `parity`, `rollback-1.6.1`); they forward into the `.sh` scripts through Git-Bash or WSL. See [docs/cross-platform.md](docs/cross-platform.md).
- Start with `.agents/skills/ezy-guide/SKILL.md` for EzyPlatform tasks. If AgentKit is installed, use `.agents/skills/ak-agentkit/SKILL.md` (or `ak-help`) to route `ak-*` work. Use `ezy-new` and `ezy-sync` for content projects; use `ezy-develop` and `ezyplatform-develop` for themes and plugins. Official skills use the `ezyplatform-` prefix; workflows can change, so read `SKILL.md` before running its scripts.
- Read the [EzyPlatform background and blog index](docs/research/ezyplatform-blogs/README.md), then open the relevant topic notes and original articles before proposing operations, deployments, or features. Verify the steps against the skills, the Guide, and the current stack version.
- Consult the [full Ezy skill catalog](skills/README.md) and read the tracked copies in [`skills/upstream/`](skills/upstream/) to choose the right skill. For a new Java plugin, follow the [stack's plugin build skill](skills/ezy-build-plugin/SKILL.md) to build natively and verify the artifact on Docker dev.
- Keep new apps in separate repositories. Use `ezy new --mode live --admin-url URL` to connect to an existing core, or `--mode local` for an isolated sandbox. Use least privilege, do not commit `.env` or `environment.json`, and do not write to production without permission.
- Do not hand-edit generated files under `.upstream/`, `.agents/skills/`, or `skills/upstream/`. Update pins as described in the README and verify Admin/Web in dev. Run `python3 scripts/sync-upstream.py --refresh-ezy-skills` to update the tracked Ezy snapshot.

## AgentKit workflow (for Bots and Devin sessions)

Follow the [model routing rule](docs/model-routing.md) for every Bot and Devin session.

See the [team workflow](docs/agentkit-workflow.md) for details. The rules apply to all sessions. Without the relevant `ak-*` skill, use the EzyPlatform skills and native Devin tools to do the same planning, debugging, testing, and review.

- **UI design approval gate:** Before building any UI (app, plugin, Admin theme) in any project built from this stack, deliver a full detailed design and get the project owner's approval. The design covers every screen and its mockups, every UI element with its states, and every flow, plus the list of features to turn on or off. Research notes or a chosen direction are not an approved design. See [the UI/UX guidelines](docs/ui-ux-guidelines.md#design-approval-gate).
- **Proportionality gate and iron rule:** Before any multi-step task, agree on four items: *Outcome, Constraints, Non-goals, Acceptance criteria*. Do not fix a bug before proving its root cause (`ak-debug` before `ak-fix`; stop and report after three unsuccessful fix attempts). Do not declare work done without real execution evidence on the final revision; do not weaken tests.
- **LOCAL / DEV only by default:** Production, deleting a database or volumes (`docker compose down -v`), editing real `.env` files or secrets, or publishing publicly requires separate approval from the owner of this checkout's project. Only one writer per branch/repository at a time; redact all tokens and secrets in logs, reports, and chat.
- **Choose the actual skill sequence (AgentKit 3.2.0):**
  - Quick task (`trivial`, `low` risk): `ak-scout` (if needed) → `ak-cook --fast --skip-journal` → `ak-test` → `ak-code-review --pending`.
  - Large or multi-phase task (`epic`): `ak-brainstorm` → `ak-plan --hard` (`validate`/`red-team` for high risk) → split into tickets with non-overlapping files through Chief of Staff and Devin Boards → use the EzyPlatform domain skill and `ak-cook` in each phase → `ak-test` → `ak-security` (when touching auth, APIs, DB, or input) → `ak-code-review`.
  - Bug or CI fix: `ak-scout` → `ak-debug` → `ak-fix` (red-to-green reproduction test) → `ak-test` → `ak-security` (for security bugs) → `ak-code-review --pending`.
  - PR review: `ak-review-pr <PR>` (read-only by default; do not use `--fix`, `--reply`, or `--merge` unless assigned) or `ak-code-review --pending`; add `ak-security` when touching auth, payments, input, or secrets. Classify findings as `Blocker / Should fix / Suggestion` and include `file:line`.
- **Differences in Devin's `portable` distribution:** Use `ak-security` (not the old `ak-security-scan` name). Coordinate multiple sessions through **Chief of Staff and Devin Boards** (not Claude Code's `ak-team`/`ak-orchestrate`; use `ak-worktree` only for separate branches in one VM). There is no `kongming` subagent (`--advice`); use `ak-brainstorm`, `ak-predict`, or `ak-plan red-team` to challenge a plan.
- **Final report:** Always include `Status` (`DONE` | `DONE_WITH_CONCERNS` | `BLOCKED`), PR/artifact links, real execution evidence, and anything unverified or outstanding.
