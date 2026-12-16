# Skill deep-dive: `ezyplatform-learn` (`1734`)

> **Track B — evidence / mechanism / gap.** Runtime trial of the learning skill published in the Skill Library on 2026-12-15/16. **TRIAL-DEPLOYMENT evidence on a disposable sandbox with an isolated HOME.** This skill is **deliberately not vendored into the default team skill set** — it is opt-in per the risk profile below. This document is the adoption boundary and the safe-use runbook.

## Status

**CATALOG-ONLY / OPT-IN — VERIFIED-DEV-TRIAL 2026-12-16.** The trial exercised init/setup/login/headless capture/modules/pages/shoot/scenario/db-snapshot/db-diff/docs/build-docs successfully in a disposable environment. The skill works as advertised, but its default behavior (global token storage in the user's real HOME, unpinned recursive skill installation, mutable npm dependencies, arbitrary scenario JavaScript, world-readable artifacts) makes it unsuitable as a default vendored team skill.

## Package facts

- Skill Library id: `1734`
- Skill name: `ezyplatform-learn`
- SHA-256: `0ddda24ff2911cb07717fd56f319f859bbaf3b8789fd29eefc2eedabde069f92`
- ZIP: 34,110 bytes; files: `SKILL.md`, `assets/docs-template.html`, `references/chapters.md`, `references/scenarios.md`, `scripts/capture.js`, `scripts/ezylearn.py`

## What the skill does

A guided "learn a live EzyPlatform site" harness: it captures an admin token through headless browser login, enumerates modules/pages, screenshots every admin page while recording XHR/fetch traffic, runs scripted scenarios (including arbitrary `eval` JavaScript in the authenticated page), snapshots/diffs the database, downloads marketplace docs, and generates a static HTML documentation site. It is genuinely useful for onboarding and reverse-documenting a site — and every one of those capabilities is dual-use.

## Trial evidence highlights

| Probe | Result | Classification |
|---|---|---|
| `init` workspace | `learn.json`, `.secrets/` mode `0700`, correct layout | VERIFIED |
| `setup-browser` (`npm install playwright-core@1`) | mutable semver — resolved to `1.66.0` at trial time; no pin | VERIFIED supply-chain gap |
| headless `login` with env-supplied password | admin token written to `~/.ezyplatform/credentials.json` mode `0600` — **global to HOME, not the workspace**; no expiry metadata | VERIFIED |
| `pages` / `shoot` | 59 admin pages enumerated and screenshotted, all HTTP 200, XHR/fetch calls recorded per page | VERIFIED |
| smoke scenario (`goto`, text expectation, `eval: document.title`) | executed; `eval` result recorded; arbitrary authenticated JS confirmed by design | VERIFIED |
| `db-snapshot` / `db-diff` | 47 tables captured; a display-name write correctly diffed `ezy_admins 1 -> 1 updated` (required manual compose-layout adaptation) | VERIFIED with caveat |
| `build-docs` / `docs` | static site generated; 15 market docs downloaded (Vietnamese content despite `--lang en` — market fallback behavior) | VERIFIED |
| `fetch-skills install ...` | downloads 4 helper skills into `~/.claude/skills` with **no id/version/hash pinning** — content matched known pins at trial time by coincidence, not by guarantee | VERIFIED supply-chain gap |
| secret-like values in captured JSON | masked for key names matching `pass|token|secret|otp|api_key|credential`; no bearer tokens observed in JSON output | VERIFIED positive, partial |
| artifact permissions | screenshots/runs mostly `0644` in a `0755` tree; content can include sensitive admin business data | VERIFIED |
| browser token injection | `adminAccessToken` injected as **non-HttpOnly** cookie — accessible to page JavaScript in the automated browser | VERIFIED |
| `safe_extract` | rejects absolute paths, `..`, escaping paths, symlinks | VERIFIED positive |
| `install` flow for additional marketplace plugins; native/non-Docker DB mode; visible interactive browser mode | not exercised | UNVERIFIED |

## Why it is not vendored by default

1. Token custody escapes the workspace: `~/.ezyplatform/credentials.json` in the *user's real HOME* if run without isolation.
2. `fetch-skills` recursively installs unpinned marketplace skills into agent skill directories — a supply-chain amplification path.
3. Scenario `eval` is arbitrary authenticated JavaScript execution; scenarios must be treated as untrusted code.
4. `playwright-core@1` is a mutable dependency.
5. Output artifacts are world-readable by default and can contain sensitive business data.

None of these make the skill bad — it is a powerful learning tool. They make it **opt-in, isolated-environment-only**.

## RUNBOOK — learning skill safe profile

Recommended posture: **opt-in pin, isolated disposable environment only.**

Approved pin when explicitly wanted:

```json
{
  "1734": ["ezyplatform-learn", "0ddda24ff2911cb07717fd56f319f859bbaf3b8789fd29eefc2eedabde069f92"]
}
```

**Allowed:**

- Local/disposable sandbox learning, screenshots, read-only scenarios, DB snapshots/diff, docs generation.
- Headless browser operation when a human is not available.
- `docs` downloads from the public market.

**Required safe profile:**

1. Pin exact package hash above.
2. Always run with isolated `HOME` and an explicit `--ws` workspace. Do not use a developer's real HOME because the token is written to `~/.ezyplatform/credentials.json`.
3. Prefer disposable sandbox admin credentials. Never use production customer data for screenshots or scenarios unless the artifacts are handled as confidential.
4. Treat `shots/`, `runs/`, `data/`, `site/`, and `market-docs/` as potentially sensitive even though tokens were not observed in JSON output.
5. After capture, either delete artifacts or restrict workspace permissions (`chmod -R go-rwx`) before sharing internally; never publish raw artifacts without review.
6. Do not run untrusted scenarios. Scenario `eval` is arbitrary authenticated JavaScript execution.
7. Do not use `fetch-skills` as an integrity mechanism. For team-managed installs, download exact skill archives by ID, verify expected SHA-256 out-of-band, and then install. If `fetch-skills` is used in a disposable investigation, record the archive hashes immediately.
8. Pin Node dependencies for repeatable use — `playwright-core@1` is mutable; prefer a lockfile or exact npm version.
9. Set `CHROME_PATH` explicitly when the system Chrome is launched through a shim.
10. For DB features, initialize with a supported install directory/layout; do not assume `db-snapshot` works against a bare repo compose checkout without adaptation.

**Forbidden without explicit approval:**

- Production captures that include customer data.
- Sharing screenshots or generated docs externally before redaction/review.
- Running marketplace-generated or user-supplied scenarios without code review.
- Recursive/unpinned skill installation into a shared agent HOME.

## Remaining unverified items

- `install` flow for additional marketplace plugins through the skill.
- Native/non-Docker database mode.
- Exact language-fallback semantics of marketplace doc download.
