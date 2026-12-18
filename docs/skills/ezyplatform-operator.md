# Skill deep-dive: `ezyplatform-operator` (`1733`)

> **Track B — evidence / mechanism / gap.** Runtime trial of the operator skill published in the Skill Library on 2026-12-15/16. This is **TRIAL-DEPLOYMENT evidence on a disposable sandbox** (core 1.6.3, disposable database/admin): real OAuth/PKCE CLI login, real read-only operator flows, and real supervised writes with backup/restore. Pinning this package is supply-chain provenance plus a *supervised-use* operations profile — **not** approval for unattended live-write automation.

## Status

**VERIFIED-DEV-TRIAL 2026-12-16.** The vendored package was byte-compared against the exact marketplace artifact and exercised end-to-end on a disposable sandbox: login, discover, feature mapping, market search, local-setup, decompile, index, and write/restore of `PUT /api/v1/admins/me`. One confirmed security defect (bearer-token redirect leak) and one latent integration bug (`FORCE_ADMIN`/`SITE_MODE` mismatch) are documented below with their compensating controls.

## Package facts

- Skill Library id: `1733`
- Skill name: `ezyplatform-operator` (marketplace slug `van-hanh-ezyplatform-bang-ai`)
- SHA-256: `00302514838a1db0f9fb278cb3fee9a7e74faea5ad3843cd05b86baf94b49941`
- ZIP: 15,752 bytes; files: `SKILL.md`, `scripts/ezyops.py`, `references/core-api.md`, `references/reading-code.md`, `references/ssh.md`
- Companion dependency: EzyLogin CLI skill `1679` (`ezyplatform-ezylogin-cli-login`), SHA-256 `95d8a02434e9641df8754301035ae8f503fa9b692130dae6a0a57b6e4414da3d` — already vendored

## What the skill does

`ezyops.py` is an operator harness on top of the EzyLogin CLI token: `discover` (platform/module/feature inventory), `features --grep` (feature → method/URI mapping), `market-search`/`skill-search`, `local-setup` (download/extract plugin bundles), `decompile` (CFR-based jar decompilation), `index` (API/page/table index generation), and generic authenticated API calls. It is the first official skill that makes an agent a *live operator* of a running site rather than a content editor — which is exactly why its trust boundaries matter.

## Trial evidence highlights

| Probe | Result | Classification |
|---|---|---|
| Real EzyLogin CLI login (OAuth/PKCE, browser Approve, `--admin --force --no-browser`) | token issued, file mode `0600`, 128-char token, `whoami` succeeds | VERIFIED |
| `discover --admin` | admin id/role, 25 features, platform 1.6.3, active modules | VERIFIED |
| `features --grep` | correct method/URI maps (e.g. `PUT /api/v1/admins/me`, `POST /api/v1/media/add`) | VERIFIED |
| `local-setup --skip-platform --projects ezylogin@0.4.9` + `decompile` + `index` | bundle extracted (zip-slip protected), 405 decompiled files, 101 APIs indexed | VERIFIED |
| Supervised write `PUT /api/v1/admins/me` with prior GET backup | validation error map on partial body (`{"email":"required"}`), successful update and restore at HTTP 204 | VERIFIED |
| **Bearer token forwarded across HTTP 302 to a different origin** | capture server received byte-for-byte `Authorization: Bearer <token>`; CLI exit 0 looked like success | VERIFIED — security defect |
| `--admin` required for non-`admin.` hosts | without it, login mis-probes web token path and fails with 404 | VERIFIED |
| `ez.FORCE_ADMIN = True` in `ezyops.py` | dead code — `ezylogin.py` reads `SITE_MODE`; discover unaffected because it uses explicit admin paths | VERIFIED (latent integration bug) |
| Write approval/backup/journal enforcement | **documentation-only** — nothing in the scripts enforces it | VERIFIED |
| CFR download (`org.benf.cfr:0.152` from Maven) | no hash/signature pin in the skill; observed jar SHA-256 `f686e8f3ded377d7bc87d216a90e9e9512df4156e75b06c655a16648ae8765b2` this run only | VERIFIED supply-chain gap |
| `safe_extract` zip-slip protection; CFR invoked as argv list | rejects escaping entries; no shell interpolation | VERIFIED positive |
| SSH workflow | intentionally not exercised | UNVERIFIED |

Additional operational trap verified in the trial: after a partial `PUT /api/v1/admins/me`, `jobTitle` flipped from JSON `null` to `""` and could not be restored to `null` even explicitly. This is platform behavior, not a skill defect — but it means **backup/restore must capture the full object shape, and exact restoration is not guaranteed**. Pilot writes on disposable data first.

## Security findings

1. **Redirect bearer-token leak (critical).** Python `urllib` redirect handling forwards the `Authorization` header across origins. Runtime-reproduced with the unmodified CLI: a 302 from the base-url origin to a capture origin transmitted the raw bearer token, and the user-visible output looked like a successful call. Any redirecting admin URL — or any attacker-controlled base URL — silently exfiltrates the operator token.
2. **`--base-url` is a secret-bearing trust boundary.** No allowlist, no redirect-target validation, no pinning. Never accept URLs from untrusted input.
3. **Write safety is social, not technical.** Approval, backup, and journal are instructions in `SKILL.md`; nothing prevents unattended writes.
4. **`--admin` autodetection is a UX trap.** Hosts without `admin.`/`-admin.` in the name require explicit `--admin`; document it in every procedure.
5. **Unpinned decompile supply chain.** CFR is fetched from Maven without verification; `local-setup`/`decompile` accumulate proprietary plugin code locally.
6. **Generated `api-index.md` has prefix duplications** (e.g. `/ezylogin/ezylogin/api/v1/cli/me/token`) — treat it as a code-reading aid, not a route inventory; use `features` output for real calls.

## RUNBOOK — operator skill safe profile

Recommended posture: **conditional pin, supervised use only.**

Pin set:

```json
{
  "1733": ["ezyplatform-operator", "00302514838a1db0f9fb278cb3fee9a7e74faea5ad3843cd05b86baf94b49941"],
  "1679": ["ezyplatform-ezylogin-cli-login", "95d8a02434e9641df8754301035ae8f503fa9b692130dae6a0a57b6e4414da3d"]
}
```

**Allowed:**

- Read-only `discover`, `features`, `market-search`, `skill-search` against canonical, owner-approved admin URLs.
- `ezylogin login` only after explicit operator approval in the browser.
- API writes only when the exact write was already requested/approved, with a prior GET backup and a manual journal entry.
- `local-setup`/`decompile`/`index` in a disposable HOME for code reading.

**Required safe profile:**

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

**Forbidden without separate explicit approval:**

- SSH.
- Production writes.
- Database writes or SQL export/import endpoints.
- Bulk changes without one-item pilot and count/sample review.
- Installing/upgrading plugins directly on production through the operator workflow.

## Remaining unverified items

- Exact interactive behavior of `enable_cli_browser.js` when a human manually signs in in its visible browser profile (trial used an equivalent Playwright harness).
- SSH flow (intentionally not exercised).
