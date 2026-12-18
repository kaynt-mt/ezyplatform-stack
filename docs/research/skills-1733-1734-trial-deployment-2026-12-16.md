# Lane A trial-deployment report — skills 1733/1734, ezysmashers, AgentKit

Date: 2026-12-16
Status: **DONE_WITH_CONCERNS** — the disposable-sandbox trials succeeded, but the operator/login path has a confirmed bearer-token redirect leak and several workflows require compensating controls.

Labels: **VERIFIED** = executed or directly inspected in this trial; **INFERRED** = reasoned from verified code/output; **UNVERIFIED** = not executed or not publicly accessible.

## Executive verdicts

| Item | Verdict | Pin / runbook decision |
|---|---|---|
| Skill 1733 `ezyplatform-operator` | **Conditional operational pin only**. Core discovery and supervised API writes work, but bearer tokens are forwarded across redirects and write safety is documentation-only. | Pin exact package `00302514838a1db0f9fb278cb3fee9a7e74faea5ad3843cd05b86baf94b49941` together with EzyLogin CLI `95d8a02434e9641df8754301035ae8f503fa9b692130dae6a0a57b6e4414da3d`; use only under the safe profile below. |
| Skill 1734 `ezyplatform-learn` | **Useful learning tool, not a default team-wide skill**. Browser capture, screenshots, scenario eval, DB snapshots and docs generation all work in a disposable sandbox. | Opt-in pin `0ddda24ff2911cb07717fd56f319f859bbaf3b8789fd29eefc2eedabde069f92`; run only in isolated HOME/workspaces and treat output artifacts as sensitive. |
| ezysmashers 0.2.7 | **Cannot trial without license**. Public metadata/docs are accessible; source and artifact download are not. | Runbook note: `paid plugin, chưa thể trial deploy không license`. |
| AgentKit installer | **No further drift during this trial**. | Current installer remains SHA-256 `cb4fdb1e0c830c20e97da2e31d8910582d4252bb7540ed4bd648ae9e0581291e`, 35,249 bytes, Last-Modified `Tue, 15 Dec 2026 17:26:36 GMT`. Keep stable artifact pinning policy. |

## Trial environment

**VERIFIED**

- Disposable EzyPlatform sandbox: core `1.6.3`, Java 11; admin `http://localhost:19090`, web `http://localhost:18080`.
- Installed modules used in the trial: `ezylogin 0.4.9`, `ezymail 0.3.4`, `ezyarticle 1.5.8`, `welcome 0.0.2`, `socket-monitor 0.0.3`.
- The sandbox used a disposable super-admin and disposable database. No production system was touched.
- Browser automation used Chrome for Testing `156.0.8078.47` with `playwright-core 1.66.0`.
- The 1733 trial tree was byte-compared against the package whose SHA-256 is exactly `00302514838a1db0f9fb278cb3fee9a7e74faea5ad3843cd05b86baf94b49941`.
- The 1734 trial tree was byte-compared against the package whose SHA-256 is exactly `0ddda24ff2911cb07717fd56f319f859bbaf3b8789fd29eefc2eedabde069f92`.

## 1. Skill 1733 — `ezyplatform-operator` runtime trial

### Package and dependency facts

**VERIFIED**

- Package zip: 15,752 bytes, SHA-256 `00302514838a1db0f9fb278cb3fee9a7e74faea5ad3843cd05b86baf94b49941`.
- Inventory: `SKILL.md`, `scripts/ezyops.py`, `references/core-api.md`, `references/reading-code.md`, `references/ssh.md`.
- The operator package downloaded through the slug `van-hanh-ezyplatform-bang-ai` currently has exactly the same package hash and content.
- EzyLogin CLI package zip: 11,535 bytes, SHA-256 `95d8a02434e9641df8754301035ae8f503fa9b692130dae6a0a57b6e4414da3d`; its `ezylogin.py` content matched the trial copy exactly.

### Enabling and performing real EzyLogin CLI login

**VERIFIED**

1. The sandbox EzyLogin regular-settings page initially had `allowAdminCliLogin` unchecked.
2. Browser automation checked `#allowAdminCliLogin` and clicked `#saveLoginRegularSettingsButton`; the settings API returned HTTP `204`.
3. `ezylogin.py status --base-url http://localhost:19090` then reported:
   - admin CLI login `POST /ezylogin/api/v1/cli/me/token`: `enabled`
   - web CLI login `POST /ezylogin/api/v1/cli/token`: `not-installed` on the admin port
4. A real `ezylogin.py login --base-url http://localhost:19090 --admin --force --no-browser` flow was executed:
   - the CLI generated a local `127.0.0.1` callback URL and an OAuth/PKCE approval URL;
   - the browser approval page rendered `Approve CLI Login`;
   - clicking the single submit button labelled `Approve` redirected to the local callback;
   - the CLI completed token exchange successfully;
   - token file mode was `0600`;
   - saved token length was 128 characters and `accessTokenExpiredAt` was recorded.
5. `ezylogin.py whoami --base-url http://localhost:19090 --admin` succeeded with the CLI-approved token.

Deviation: the upstream `enable_cli_browser.js` helper itself was not executed end-to-end because it expects a human to sign in in a visible browser profile. An equivalent Playwright harness performed the same real settings-page click using the disposable admin session. **UNVERIFIED**: the helper's interactive manual-login path exactly as shipped.

### `--admin` behavior and FORCE_ADMIN/SITE_MODE mismatch

**VERIFIED**

- On an admin host named `localhost` (no `admin.` or `-admin.` marker), `ezylogin.py login --base-url http://localhost:19090 --force --no-browser` **without** `--admin` failed before browser approval:

  ```text
  ERROR: EzyLogin is not installed (or not active) on http://localhost:19090: /ezylogin/api/v1/cli/token returns 404.
  ```

  This happens because the CLI treats the host as a web site and probes the web token-exchange path.

- The same flow **with** `--admin` used `/ezylogin/api/v1/cli/me/token` and succeeded.
- `ezyops.py discover --base-url http://localhost:19090` without `--admin` correctly refused to run.
- `ezyops.py discover --base-url http://localhost:19090 --admin` succeeded.
- In `ezyops.py`, `ez.FORCE_ADMIN = True` is dead code: the imported `ezylogin.py` actually uses `SITE_MODE`. In the tested `discover` path this did **not** break operation because `discover` calls explicit admin API paths and does not invoke the ezylogin login flow itself.

**INFERRED**

- The mismatch is still a latent integration bug: any future operator path relying on `is_admin()` inside the imported module will not honor `ezyops --admin`.
- The immediate operator-facing failure today is mostly a documentation/UX trap: the skill text tells users to run `$EZ login --base-url <admin>` but does not consistently tell them to add `--admin` for non-`admin.` hosts.

### Read-only operator flows

**VERIFIED**

- `discover` succeeded with the CLI-approved token and reported:
  - admin id 1, role `super_admin`;
  - super-admin and special-admin true;
  - 25 allowed features;
  - platform `1.6.3`, latest `1.6.3`, Java 11;
  - active modules listed above.
- `features --grep settings`, `--grep media`, and `--grep admin` produced feature-to-method/URI maps from the saved discovery. Examples verified:
  - `PUT /ezylogin/api/v1/settings/regular`
  - `GET /api/v1/settings`
  - `PUT /api/v1/admins/me`
  - `POST /api/v1/media/add`
- `market-search ezylogin` returned `ezylogin 0.4.9`.
- `skill-search ezylogin` returned the EzyLogin CLI skill `#1679`.
- `local-setup --skip-platform --projects ezylogin@0.4.9 --no-sources` downloaded and extracted the `ezylogin 0.4.9` bundle without starting it.
  - bundle zip SHA-256 observed: `2d4f94798232a8f3ddb087cd48202e840e73f07fdaed6de8eb24503b8ba9a642`
- `decompile` downloaded CFR `0.152` and decompiled 3 own jars into 405 files.
  - downloaded CFR jar SHA-256 observed: `f686e8f3ded377d7bc87d216a90e9e9512df4156e75b06c655a16648ae8765b2`
- `index` generated `api-index.md` with 101 APIs, 38 pages, and 6 tables.

Positive security facts verified in code/runtime:

- `safe_extract` in `ezyops.py` rejects zip entries escaping the extraction root before `extractall`.
- CFR is invoked as an argument list (`java -jar ...`) rather than shell string interpolation.

Negative / caution facts:

- CFR is downloaded from Maven without an embedded SHA-256 or signature check in the skill. The observed hash is evidence of this run only, not a pin enforced by the skill.
- The generated index had at least one prefix duplication: `/ezylogin/ezylogin/api/v1/cli/me/token`. Treat `api-index.md` as a code-reading aid, not as the authoritative runtime route inventory; prefer `features` output for actual calls.

### Real write operations with backup/journal

**VERIFIED**

A backup of `GET /api/v1/admins/me` was saved before writing and a manual journal was maintained.

First write attempt:

```text
PUT /api/v1/admins/me
{"displayName":"Trial Operator"}
HTTP 400
{"email":"required"}
```

The object was re-read and remained unchanged. This validates the documented "400 validation map" behavior.

Successful writes:

1. `PUT /api/v1/admins/me` with `email` plus `displayName: "Trial Operator"` returned HTTP `204`; a follow-up GET showed the new display name.
2. The same endpoint with the original `displayName: null` returned HTTP `204`; a follow-up GET showed `displayName` restored.
3. A final complete-body restore also returned HTTP `204`.

Important platform behavior observed:

- After the first partial update, `jobTitle` changed from JSON `null` to empty string `""`, and even explicitly sending `jobTitle: null` did not restore `null` in the tested API.
- This is not caused by the operator skill, but it is operationally important: backup and restore must use the full object shape, and even then exact null/empty-string restoration may not be guaranteed.

**VERIFIED**

- `ezylogin.py` and `ezyops.py` do not enforce approval, create backups, or append journals themselves. Those steps are instructions in `SKILL.md`; the trial backup/journal entries existed only because they were manually created around the writes.

### Runtime redirect bearer-token leakage reproduction

**VERIFIED — important**

A controlled two-server harness reproduced the leak using the unmodified `ezylogin.py`:

1. A redirector origin returned HTTP `302` for `/api/v1/admins/me`.
2. The redirect target was a different origin (different TCP port) running a capture server.
3. `ezylogin.py call GET /api/v1/admins/me --base-url <redirector> --admin` followed the redirect automatically.
4. The capture server received an `Authorization` header.
5. The header was byte-for-byte the original `Bearer <token>` value. The token value itself is intentionally not reproduced here.
6. The CLI exited 0 and printed the capture server's HTTP 200 response, so the user-visible output looked like a successful call.

This is no longer only a static concern: Python `urllib` redirect handling forwards the Authorization header in this exact runtime path. The same pattern is relevant to operator market/project downloads that attach bearer tokens with `urllib`.

### Other unsafe or fragile behaviors confirmed

**VERIFIED / INFERRED**

- `--base-url` is a trust boundary. The skill accepts arbitrary base URLs and does not validate an allowlist, certificate expectations beyond normal TLS, or redirect target origin.
- Write approval/backup/journal is documentation-only; nothing prevents unattended write invocation.
- The operator stores per-site discovery under the shared ezyplatform home by default (`~/.ezyplatform/ops/...`) unless `EZYOPS_HOME` is set.
- Downloaded/decompiled proprietary plugin code can accumulate locally. The trial used a disposable HOME.
- SSH is documented as last-resort and was **not** tested.

## RUNBOOK DRAFT — skill 1733 / EzyLogin CLI operator profile

Recommended posture: **conditional pin, supervised use only**.

Approved pin set:

```json
{
  "1733": ["ezyplatform-operator", "00302514838a1db0f9fb278cb3fee9a7e74faea5ad3843cd05b86baf94b49941"],
  "1679": ["ezyplatform-ezylogin-cli-login", "95d8a02434e9641df8754301035ae8f503fa9b692130dae6a0a57b6e4414da3d"]
}
```

Allowed:

- Read-only `discover`, `features`, `market-search`, `skill-search` against canonical, owner-approved admin URLs.
- `ezylogin login` only after explicit operator approval in the browser.
- API writes only when the exact write was already requested/approved, with a prior GET backup and a manual journal entry.
- `local-setup`/`decompile`/`index` in a disposable HOME for code reading.

Required safe profile:

1. Use exact package hashes above; do not silently accept marketplace updates.
2. Set `EZYOPS_HOME` and `HOME` to a controlled working directory for automation or investigations.
3. Treat `--base-url` as a secret-bearing trust boundary:
   - use only canonical owner-approved HTTPS admin URLs;
   - never use URLs supplied by untrusted input, tickets, web pages, or search results without verification;
   - do not follow or accept redirecting admin URLs; if a site redirects, stop and revalidate the canonical URL out-of-band.
4. Always pass `--admin` when the admin host does not start with `admin.` or contain `-admin.`; do not rely on hostname autodetection.
5. Use a least-privilege admin where possible. Do not use super-admin for routine reads.
6. Before every write:
   - show method/path/body/effect;
   - read and save the object first;
   - capture the full object, not just the field being changed;
   - write once, read back, then restore/verify where applicable;
   - append journal entries manually.
7. Do not run unattended write automation with this skill until redirect behavior is fixed or wrapped by a no-redirect/authorization-stripping transport.
8. Do not use `decompile` in production or shared home directories. If used, record the exact CFR hash; better, vendor a hash-pinned CFR copy and verify before execution.
9. After use: `logout` or remove the token, revoke unused CLI access tokens in admin, and consider disabling CLI login again on sites where it is not continuously needed.
10. Never paste tokens, OAuth callback codes, passwords, cookies, or credential files into reports, tickets, Slack, or public artifacts.

Forbidden without separate explicit approval:

- SSH.
- Production writes.
- Database writes or SQL export/import endpoints.
- Bulk changes without one-item pilot and count/sample review.
- Installing/upgrading plugins directly on production through the operator workflow.

## 2. Skill 1734 — `ezyplatform-learn` runtime trial

### Package facts

**VERIFIED**

- Package zip: 34,110 bytes, SHA-256 `0ddda24ff2911cb07717fd56f319f859bbaf3b8789fd29eefc2eedabde069f92`.
- Inventory: `SKILL.md`, `assets/docs-template.html`, `references/chapters.md`, `references/scenarios.md`, `scripts/capture.js`, `scripts/ezylearn.py`.
- Trial copy matched that package byte-for-byte after extraction.

### init/setup/login/browser capture

**VERIFIED**

- `init` created a workspace with `learn.json`, `.gitignore`, workspace directories, and `.secrets/` mode `0700`.
- `setup-browser` ran `npm install playwright-core@1`; the mutable semver resolved to `playwright-core 1.66.0` with npm lockfile integrity `sha512-VjAtmvoI0E5oNYeas7l4sVNybr2Q0fW67YLQGdXQgYvG4YV2DivtSDRaKnVuJuRYhqE6lBs/Mbq7B0FELupSjA==`.
- On this VM, Chrome was not initially detected because the visible browser launcher is a shim; setting `CHROME_PATH` to the real Chrome for Testing binary made setup pass. This is an environment integration requirement, not a platform failure.
- `login --username admin --headless` with the disposable password supplied only through environment succeeded.
- The captured admin token was written to `~/.ezyplatform/credentials.json`, mode `0600`, keyed by admin URL. Initial fields were `accessToken` and `source: ezyplatform-learn`; no expiry timestamp was stored by this skill.
- Token storage is therefore global to the selected HOME, not isolated inside the learning workspace.

### Learning/capture flows

**VERIFIED**

- `modules` returned platform/module/features inventory using the captured token.
- `pages` enumerated 59 admin pages and 1 web page.
- `shoot` captured 59 admin page screenshots, all HTTP 200, and recorded XHR/fetch calls per page.
- `build-docs` generated `site/index.html` with 59 pages.
- `status` correctly summarized the workspace and session.
- `docs ezylogin --lang en` downloaded 15 market docs into `market-docs/ezylogin` (the content returned by the market was Vietnamese despite the requested lang; treat exact language fallback as market behavior).
- A read-only smoke scenario ran in headless Chrome:
  - `goto /` succeeded;
  - text expectation succeeded;
  - `eval: document.title` executed and the result was recorded as `Admin | Easy Going Platform`;
  - run completed with 3 steps, 0 failures, 7 captured API calls.
- DB snapshot support was verified after adapting the disposable compose sandbox to the layout expected by the learning skill (`installDir`, `.ezy/state.env`, and a `docker-compose.yml` alias):
  - `db-snapshot baseline` captured 47 tables;
  - after a display-name write, `db-diff before-display` correctly reported `ezy_admins 1 -> 1 updated`.

**UNVERIFIED / not needed in this phase**

- Full `install` of additional marketplace plugins through 1734 was not run because the sandbox plugin set had already been installed by the repo's tested installer.
- Native/non-Docker database mode was not tested.
- Visible interactive browser mode was not required; headless operation was verified.

### fetch-skills supply-chain behavior

**VERIFIED**

`fetch-skills install ezylogin operator develop` downloaded four helper skills directly into `~/.claude/skills` in the disposable HOME:

| helper | downloaded archive SHA-256 at trial time |
|---|---|
| `cai-dat-ezyplatform` | `6296b95761dcf9e7ab9926a30ada4a6401aaca7808fac9c54ba3cfb2d52f6b80` |
| `dang-nhap-ezyplatform-bang-ezylogin-cli` | `95d8a02434e9641df8754301035ae8f503fa9b692130dae6a0a57b6e4414da3d` |
| `van-hanh-ezyplatform-bang-ai` | `00302514838a1db0f9fb278cb3fee9a7e74faea5ad3843cd05b86baf94b49941` |
| `phat-trien-theme-va-plugin-ezyplatform` | `9f4de0eabba5f51e54e34286ed3c1e74df7f6c11f1ae6dc04db248f89def932a` |

At trial time, the fetched operator and ezylogin trees were byte-identical to the separately pinned trial trees.

Important limitation: `fetch-skills` itself does not pin IDs, versions, hashes, or signatures; it downloads whatever the slug currently serves. The fact that the content matched the known pins in this run is not a durable integrity guarantee.

Positive security fact: the `safe_extract` implementation in 1734 rejects absolute paths, `..` path parts, escaping paths, and symlink entries.

### Artifact/token exposure observations

**VERIFIED**

- `credentials.json` is mode `0600` — good.
- Workspace `.secrets/` is mode `0700` — good.
- Most generated learning artifacts, including screenshots and scenario `result.json`, are mode `0644` in a `0755` tree.
- Captured `shots.json`/`modules.json` in this trial did not contain bearer token values; recorded API entries are method/url/target/status and request bodies are masked for key names matching secret-like patterns.
- Screenshots can still contain sensitive admin business data even when no token string is present.
- Browser automation injects `adminAccessToken` as a non-HttpOnly cookie. This makes the token accessible to page JavaScript inside the automated browser context.
- Scenario `eval` executes arbitrary JavaScript in the authenticated admin page and stores the result. This is powerful by design and unsafe for untrusted scenario files.
- Scenario `goto`/`admin`/`web` can navigate to absolute URLs according to the scenario/input path resolution logic; untrusted scenarios should not be run.

## RUNBOOK DRAFT — skill 1734 learning profile

Recommended posture: **opt-in learning skill; isolated disposable environment only**.

Approved pin:

```json
{
  "1734": ["ezyplatform-learn", "0ddda24ff2911cb07717fd56f319f859bbaf3b8789fd29eefc2eedabde069f92"]
}
```

Allowed:

- Local/disposable sandbox learning, screenshots, read-only scenarios, DB snapshots/diff, docs generation.
- Headless browser operation when a human is not available.
- `docs` downloads from the public market.

Required safe profile:

1. Pin exact package hash above.
2. Always run with isolated `HOME` and an explicit `--ws` workspace. Do not use a developer's real HOME because the token is written to `~/.ezyplatform/credentials.json`.
3. Prefer disposable sandbox admin credentials. Never use production customer data for screenshots or scenarios unless the artifacts are handled as confidential.
4. Treat `shots/`, `runs/`, `data/`, `site/`, and `market-docs/` as potentially sensitive even though tokens were not observed in JSON output.
5. After capture, either delete artifacts or restrict workspace permissions (`chmod -R go-rwx`) before sharing internally; never publish raw artifacts without review.
6. Do not run untrusted scenarios. Scenario `eval` is arbitrary authenticated JavaScript execution.
7. Do not use `fetch-skills` as an integrity mechanism. For team-managed installs, download exact skill archives by ID, verify expected SHA-256 out-of-band, and then install. If `fetch-skills` is used in a disposable investigation, record the archive hashes immediately.
8. Pin Node dependencies for repeatable use. `playwright-core@1` is mutable; this trial resolved to `1.66.0`, but future runs may resolve differently. Prefer committing/using a lockfile or an exact npm version in the environment.
9. Set `CHROME_PATH` explicitly when the system Chrome is launched through a shim.
10. For DB features, initialize with a supported install directory/layout. The compose-sandbox adapter used in this trial was manual; do not assume db-snapshot works against a bare repo compose checkout without that setup.

Forbidden without explicit approval:

- Production captures that include customer data.
- Sharing screenshots or generated docs externally before redaction/review.
- Running marketplace-generated or user-supplied scenarios without code review.
- Recursive/unpinned skill installation into a shared agent HOME.

## 3. ezysmashers 0.2.7 public probe

**VERIFIED**

- Public search and metadata endpoints return project metadata for `ezysmashers` / EzySmashers.
- Latest public version endpoint returns `0.2.7`.
- Public docs listing is accessible and contains 10 documentation entries.
- Unauthenticated source download endpoint `GET /api/v1/projects/ezysmashers/versions/0.2.7/source-code` returns HTTP 401 with `{"token":"invalid"}`.
- Public artifact download endpoint `GET /api/v1/released-projects/ezysmashers/0.2.7/download?platformVersion=1.6.3&javaVersion=11` returns HTTP 403 with `{"download":"paidProject"}`.

Conclusion: no legitimate public artifact path was found. A license/purchase and an authorized market account are required. No bypass was attempted.

Runbook note required by coordinator:

> paid plugin, chưa thể trial deploy không license

## 4. AgentKit installer drift recheck

**VERIFIED**

- Re-downloaded `https://agentkit.best/install.sh` during this trial.
- SHA-256 remains `cb4fdb1e0c830c20e97da2e31d8910582d4252bb7540ed4bd648ae9e0581291e`.
- Size remains 35,249 bytes.
- Last-Modified remains `Tue, 15 Dec 2026 17:26:36 GMT`.
- Bytes are identical to the earlier current-installer copy captured in this phase; no new byte diff was needed.

Recommendation unchanged: do not chase mutable installer hashes blindly. Pin exact stable artifact/version pairs after diff evidence; tolerate beta-channel churn only as beta, never as proof of stable mutation.

## 5. Cleanup / constraints compliance

- No repository file was edited.
- No PR was opened.
- No production write was performed.
- Writes were confined to the disposable sandbox and were restored where possible.
- OAuth callback codes, tokens, passwords, cookies, and credential contents are not included in this report.
- Cleanup completed: sandbox containers, network, and volumes were removed with `docker compose down -v`; the disposable sandbox copy, credential files, disposable password file, redirect-test HOME, and raw OAuth callback output were deleted.

## 6. Remaining unverified items

- Exact interactive behavior of `enable_cli_browser.js` when a human manually signs in in its visible browser profile.
- 1734 `install` flow for additional marketplace plugins.
- 1734 native/non-Docker DB mode.
- SSH flow of 1733 (intentionally not exercised).
- Any licensed ezysmashers artifact contents.
