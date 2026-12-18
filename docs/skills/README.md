# Marketplace skill deep-dives

> **Track B — evidence / mechanism / gap.** This directory holds evidence-verified deep-dives of
> individual **marketplace AI skills** (the Young Monkeys [EzyPlatform Skill
> Library](https://ezyplatform.com/ezyai/skill-library)) — distinct from the runtime *plugin* deep-dives
> in [`docs/plugins/`](../plugins/README.md). A skill is a runbook plus scripts an agent executes, not
> software the platform runs, so "verification" here means: the scripts are internally coherent, every
> platform endpoint they call exists and behaves as they assume, and their documented decision logic
> matches observed behavior. The same evidence discipline (✅/🫙/❌/❓, never trust a bare 200, register
> what you cannot verify) applies.

## How skills differ from plugins for verification

- Plugins are installed/activated on the sandbox and deep-dived under `docs/plugins/<name>.md`.
- Skills are **not installed** — they are downloaded as zips and their scripts read. Verification
  cross-checks every API endpoint a script calls against the live `/management/apis` route enumeration
  on the sandbox, and live-probes any decision logic the script depends on.

### Downloading a skill zip — the canonical endpoint (and the alias trap)

There are **two equivalent endpoint aliases**, both returning the identical zip (verified byte-identical
200 / `application/zip` / same length on 2026-12-03):

```
GET https://ezyplatform.com/api/v1/skill-library/skills/{id}/package    # used by scripts/sync-upstream.py — prefer this
GET https://ezyplatform.com/api/v1/skill-library/skills/{id}/download   # used by ezydev.sh — same result
```

They are aliases, not different resources — pick `/package` (the form `sync-upstream.py` uses, and the
one SHA-256-pinned in `upstream.lock.json`). Do not be confused when you see `/download` in
`ezydev.sh` or older docs; it is the same zip. Send a `User-Agent` either way.

### The skill-library JSON shape differs from the plugin marketplace — do not assume consistency

`GET /api/v1/skill-library/skills` returns a **different schema** from the plugin marketplace
(`/api/v1/market/items`). A researcher who assumes they match will mis-parse it. Verified key
differences (2026-12-03):

| | skill-library item | plugin market item |
|---|---|---|
| identity | **no top-level `name`** — use `title` (display), `slug`, `productCode` | has `name` + `displayName` |
| pricing | `forSale` (bool) + `originalPrice` + `price` + many `formatted*` variants | `price`/`formattedPrice` — **no `forSale`** |
| skill-specific | `skillPackage`, `outline`, `totalLineCount`, `content` (frontmatter) | — |
| plugin-specific | — | `latestVersion`, `includeModuleTypes`, `componentsString` |

So: to read a skill's name, use `title`/`slug` (there is no `name`); to tell free vs paid, read
`forSale`/`originalPrice`, not the plugin-style `price` alone.
- The vendored, runnable copies of skills live in [`skills/upstream/`](../../skills/upstream/) and are
  catalogued in [`skills/README.md`](../../skills/README.md). This directory is the *analysis* layer,
  not the runnable layer.

## Catalog

The skill library holds 19 skills (2026-12-16). Seventeen are vendored in `skills/upstream/`; the CapCut video bundle (`1705`) is deliberately catalog-only because it is not EzyPlatform tooling, and the learning harness (`1734`) is deliberately catalog-only as opt-in isolated-environment tooling (see its deep-dive). Skills through `1680` already have an evidence-layer deep-dive or are covered within one; `1699`/`1700` are covered together in the WordPress-migration deep-dive.

| Skill | Library id | Deep-dive | Verification status |
|---|---|---|---|
| `ezyplatform-reset-admin-password` | `1626` | [ezyplatform-reset-admin-password.md](ezyplatform-reset-admin-password.md) — reset admin password in DB; the bcrypt hash format + the `$2y$` question settled | **VERIFIED-DEV** (schema + hash format + class) — **notable: the skill's claim that the official images ship `javac` is FALSE on the real JRE-11 image** |
| `ezyplatform-install` | `1627` | [ezyplatform-install.md](ezyplatform-install.md) — provision a native install (JDK8 + MySQL 8.4 + admin/web + first admin) | **VERIFIED-VPS** (native decision logic, end-to-end) + VERIFIED-DEV (download endpoints) — **notable: the MySQL version-discovery scrape is dead code (OQ-87)** |
| `ezyplatform-develop` | `1628` | [ezyplatform-develop.md](ezyplatform-develop.md) — build themes+plugins end-to-end | **VERIFIED-DEV** (informational command surface + endpoints + decision logic) |
| `ezyplatform-admin-customize` | `1636` | [ezyplatform-admin-customize.md](ezyplatform-admin-customize.md) — customize the admin UI for non-technical users | **VERIFIED-DEV** (API surface + login flow + version gates) |
| `ezyplatform-publish-skill` | `1649` | [ezyplatform-publish-skill.md](ezyplatform-publish-skill.md) — publish a skill to the library | **VERIFIED-ARTIFACT** + partial VERIFIED-DEV (public surface + auth gates) — write path unverifiable without a test marketplace (OQ-85) |
| `ezyplatform-market-submit` | `1650` | [ezyplatform-market-submit.md](ezyplatform-market-submit.md) — submit a plugin/theme to the marketplace | **VERIFIED-ARTIFACT** + partial VERIFIED-DEV — **notable: two commands scrape HTML (fragile), undisclosed upstream** |
| `ezyplatform-landing-page` | `1652` | [ezyplatform-landing-page.md](ezyplatform-landing-page.md) — build landing pages for non-technical users | **VERIFIED-DEV** (API surface + error vocabularies + save-simply write path incl. i18n) — **notable: concrete never-trust-a-204 trap on bulk `DELETE /posts`** |
| `ezyplatform-vibe-game` | `1669` | [ezyplatform-vibe-game.md](ezyplatform-vibe-game.md) — build realtime games on the socket lane | **VERIFIED-ARTIFACT** + partial VERIFIED-DEV (dependencies + socket constants + server chain surface) |
| `ezyplatform-vps` | `1676` | [ezyplatform-vps.md](ezyplatform-vps.md) — operate a site on a VPS (thin — see the existing analysis) | covered by reference; the heavy analysis lives in [../remote-development-maintainer-skill.md](../remote-development-maintainer-skill.md) |
| `ezyplatform-ezylogin-cli-login` | `1679` | covered within [ezyplatform-mail-server-check.md](ezyplatform-mail-server-check.md) | PKCE loopback CLI-auth foundation; VERIFIED-DEV (status logic) — OQ-80/81/82 |
| `ezyplatform-mail-server-check` | `1680` | [ezyplatform-mail-server-check.md](ezyplatform-mail-server-check.md) — Mail Server diagnostic runbook + `mail_check.py` | **VERIFIED-DEV** (API surface + CLI-login status logic); all 12 admin-API endpoints confirmed live-registered |
| `token-saving-workflow` | `1699` | covered within [ezyplatform-wordpress-migration.md](ezyplatform-wordpress-migration.md) | **VERIFIED-ARTIFACT** — Claude Code-specific runner; use the pattern, not the runner, in Devin/AgentKit |
| `ezyplatform-wordpress-migration` | `1700` | [ezyplatform-wordpress-migration.md](ezyplatform-wordpress-migration.md) — WordPress → EzyPlatform end-to-end migration workflow | **VERIFIED-ARTIFACT** — identifier cross-check passed; catch-all URL-check and unpinned helper-download overrides required |
| `bo-skill-video-capcut` | `1705` | covered within [ezyplatform-wordpress-migration.md](ezyplatform-wordpress-migration.md#why-skill-1705-is-not-vendored) | catalog-only, deliberately not vendored — non-EzyPlatform CapCut/YouTube tooling with packaging hazards; package updated again on 2026-12-10 |
| `ezyplatform-marketplace-docs` | `1720` | [../research/upstream-release-recheck-2026-12-13.md](../research/upstream-release-recheck-2026-12-13.md) | **PINNED-ARTIFACT** — package/static review only; marketplace-write workflow not runtime-reviewed |
| `ezyplatform-consulting-demo` | `1721` | [../research/upstream-release-recheck-2026-12-13.md](../research/upstream-release-recheck-2026-12-13.md) | **PINNED-ARTIFACT** — package/static review only; powerful demo-site automation not runtime-reviewed |
| `ezyplatform-mail-server-setup` | `1730` | [ezyplatform-mail-server-setup.md](ezyplatform-mail-server-setup.md) — live-site Mail Server setup workflow | **PINNED-ARTIFACT + bounded dry-run** — package/static/API-shape evidence only; live certbot/DNS/socket/mail flow not runtime-reviewed; notable hostname-validation and backup-permission hardening gaps |
| `ezyplatform-operator` | `1733` | [ezyplatform-operator.md](ezyplatform-operator.md) — live-site operator harness on the EzyLogin CLI token | **VERIFIED-DEV-TRIAL** (real login/discover/features/write-restore on disposable sandbox) — **notable: bearer token forwarded across cross-origin redirects; write safety is documentation-only; conditional supervised-use pin** |
| `ezyplatform-learn` | `1734` | [ezyplatform-learn.md](ezyplatform-learn.md) — guided site-learning capture/scenario/db-diff harness | catalog-only, deliberately not vendored — opt-in isolated-environment tooling; VERIFIED-DEV-TRIAL but unpinned recursive skill installs, global token storage, and arbitrary scenario `eval` |

## Detection note

The skill library is a public unauthenticated JSON API: `GET
https://ezyplatform.com/api/v1/skill-library/skills?limit=100` (send a `User-Agent`). Diff the `id`s /
skill names against the `skill_library` pins in `upstream.lock.json` to detect what is NEW — the same
diff technique as the plugin marketplace (see [verification-playbook.md](../verification-playbook.md)
§1b). On 2026-12-03 the library held 11 skills; ids `1679`/`1680` were the two not yet vendored. On 2026-12-10 it held 14; ids `1699`/`1700` were vendored, while `1705` is recorded but excluded. On 2026-12-13 it held 16; ids `1720`/`1721` were vendored after static package review, while `1705` remains excluded. On 2026-12-15 it held 17; id `1730` was vendored after package/static/bounded dry-run review, while `1705` remains excluded. On 2026-12-16 it held 19; id `1733` was vendored after a full disposable-sandbox runtime trial with a conditional supervised-use profile, id `1734` is documented but deliberately catalog-only as opt-in isolated-environment tooling, while `1705` remains excluded.

[Back to the docs index](../README.md) · [Plugin catalog](../plugins/README.md) · [Skill catalog](../../skills/README.md)
