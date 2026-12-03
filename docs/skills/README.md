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

| Skill | Library id | Published | Deep-dive |
|---|---|---|---|
| `ezyplatform-mail-server-check` | `1680` | 2026-12-02 | [ezyplatform-mail-server-check.md](ezyplatform-mail-server-check.md) — Mail Server diagnostic runbook + `mail_check.py`; all 12 admin-API endpoints confirmed live-registered on the sandbox. Covers its dependency `ezyplatform-ezylogin-cli-login` (id `1679`, the PKCE loopback CLI-auth foundation) in the same document. **VERIFIED-DEV (API surface + CLI-login status logic)** |

## Detection note

The skill library is a public unauthenticated JSON API: `GET
https://ezyplatform.com/api/v1/skill-library/skills?limit=100` (send a `User-Agent`). Diff the `id`s /
skill names against the `skill_library` pins in `upstream.lock.json` to detect what is NEW — the same
diff technique as the plugin marketplace (see [verification-playbook.md](../verification-playbook.md)
§1b). On 2026-12-03 the library held 11 skills; ids `1679`/`1680` were the two not yet vendored.

[Back to the docs index](../README.md) · [Plugin catalog](../plugins/README.md) · [Skill catalog](../../skills/README.md)
