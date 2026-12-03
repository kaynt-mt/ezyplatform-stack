# ezyplatform-publish-skill (skill)

A **marketplace AI skill** — a runbook plus a Python CLI (`ezyskill.py`) that publishes the user's own
AI skill (a folder with `SKILL.md`) to the ezyplatform.com skill library, free or for sale: EzyLogin
CLI-login → register the account as a seller (with consent) → scan the skill for secrets/personal
data → pack a clean zip → pick category/price → upload for review → later update / cancel / trash.

- **Skill library:** id `1649`, slug `dang-skill-ai-len-cho-ezyplatform`, author Young Monkeys, free
  (`forSale:false`), published/updated 2025-11-29 (epoch ms 1795167950000). SHA-256 pinned:
  `2ccb02e6577aca52ccbcbe9b911d41f7904c7a7ff8365fd4962ebfc6634a4bb3`.
- **Vendored copy:** `skills/upstream/ezyplatform-publish-skill/` — `SKILL.md` (12,667 bytes),
  `references/api.md`, `scripts/ezyskill.py` (33,471 bytes / 843 lines). **Byte-safety verified
  2026-12-04:** all 3 files UTF-8, no BOM, LF-only.
- **Verified:** 2026-12-04 — read every file; probed the marketplace auth gates and the public
  read endpoints the script depends on.
- **Verification status: VERIFIED-ARTIFACT + partial VERIFIED-DEV (public surface + auth gates + scan
  engine).** Like `market-submit`, the target is the production marketplace, so the write surface is
  auth-gated and out of probe scope. Uniquely here, the **scan/pack engine is pure client-side logic**
  and IS fully verifiable by reading — that part is VERIFIED-ARTIFACT with high confidence.

---

## Endpoint verification — auth gates live-probed, public reads confirmed

The script uses the *user* CLI-login flow (`/ezylogin/api/v1/cli/token`, same as market-submit — the
user publishes as themselves). Its API surface:

| Purpose | Endpoint | Verification |
|---|---|---|
| token exchange | `POST /ezylogin/api/v1/cli/token` | ✅ **live-probed** — empty `{}` → 400 `{"redirectUri","code","codeVerifier":"required"}` (enabled branch; marketplace CLI login is on) |
| token validation / list | `GET /api/v1/account/ai-skill-library?limit=1` | ✅ **auth-gate live-probed** — unauthenticated → **401 `{"token":"invalid"}`**, exactly what `token_state()` keys on for `expired` |
| seller registration | `POST /api/v1/account/seller-registration` | ✅ **auth-gate live-probed** — unauthenticated → **401 `{"token":"invalid"}`**; the documented success/error vocabulary (`204` / `seller:registered` / `sellerRegistration:disabled` / `seller:removed`) is consistent with platform conventions |
| add/update/trash skill | `POST …/ai-skill-library/add`, `POST …/add-package`, `PUT`/`DELETE …/{id}`, `POST …/{id}/package`, `DELETE …/{id}/revision` | 🫙 artifact + auth-gated — writes on the real marketplace, not probed |
| categories | `GET /api/v1/skill-library/categories` | ✅ **live-probed** — 200, returns `{"items":[{"id","name","originalName","slug","description"}…], "pageToken", "continuation", "count", "total"}`. The `originalName` field is real (e.g. `name:"Phát triển", originalName:"Development"`) — confirming the script's category-matching surface |
| default currency | `GET /api/v1/currencies/default` | ✅ **live-probed** — 200 `{"id":7,"isoCode":"USD","symbol":"$",…,"decimalLength":0}`. Prices are USD. This is the concrete answer to "what currency is `--price` in" — verified, not assumed |
| published skills | `GET /api/v1/skill-library/skills` | ✅ live-probed throughout this corpus |
| account projects | `GET /api/v1/account/projects` | ✅ auth-gate live-probed (401, shared with market-submit) |

**The two most decision-relevant facts are now verified live:** the default currency is **USD** (id
7), and the category list is real and carries both a localized `name` and an English `originalName`.
The SKILL.md tells the agent to reuse a category "with its exact spelling" — the live data shows why
that matters: `name` may be Vietnamese while `originalName` is the English form.

---

## The scan/pack engine — VERIFIED-ARTIFACT, the skill's real substance

This is where the skill's value actually lives, and it is fully verifiable by reading because it is
pure client-side logic. The engine is genuinely production-grade:

### What `scan` catches (all confirmed present in the regex/inventory tables)

- **Sensitive files** by name: `.env*`, `*.pem/key/p12/pfx/jks/keystore`, `id_rsa/dsa/ecdsa/ed25519`,
  `environment.json`, `setup.properties`, `*.sqlite/db`, `credentials`, `*.log`, `.npmrc/.pypirc/
  .netrc/.htpasswd`, `*.jws/kdbx/ovpn` — a comprehensive credential-file inventory.
- **Secret content** by regex: PEM private-key blocks, AWS `AKIA…`, GitHub `gh[pousr]_…`, `sk-…`,
  Slack `xox…`, Google `AIza…`, JWTs (`eyJ…eyJ…`), **BCrypt hashes** (`$2[abxy]$…` — correctly
  recognizes the platform's own hash format as a secret), `Bearer …` tokens, credentials-in-URL
  (`://user:pass@`).
- **Personal data:** real emails (with a `SAFE_EMAIL_RE` whitelist for `example.com`/`noreply@`/
  placeholder-style addresses — avoids false positives on documentation samples), home-folder paths
  (`/Users/<x>`, `/home/<x>`, `C:\Users\<x>` — correctly excluding `<`/`%`/placeholder forms).
- **Password assignments** (`ASSIGNMENT_RE`): `password|passwd|pwd|secret|token|api_key|access_key|
  private_key` `=`/`:` a value ≥ 6 chars — but filtered through `PLACEHOLDER_RE` so `<password>`,
  `your_…`, `changeme`, `xxx`, `example` don't false-positive.
- **Structure:** missing frontmatter, `SKILL.md` over 30,000 chars, over 100 files, symlinks.

The false-positive management (`SAFE_EMAIL_RE`, `PLACEHOLDER_RE`) is the mark of a scan written by
someone who actually ran it against real skills — a naive scanner drowns in noise. And the SKILL.md
correctly instructs: fix the files, `pack --force` only for genuine false positives, never just force
past findings. **This is the correct security posture for a publish pipeline.**

### `pack` enforces the marketplace's package limits client-side

Zip ≤ 2 MB, extracted ≤ 5 MB, ≤ 100 files, paths ≤ 255 chars, no `..`/`\`/`:`/leading-`/` in paths,
skips `.git`/`node_modules`/`target`/`__pycache__`/`.DS_Store`/`*.pyc`/`*.class`. The zip-slip-style
path validation mirrors the server-side rules documented in `references/api.md`
(`skillPackageInvalidPath`, `skillPackageDuplicatedPath`, etc.). The client pre-check means the user
fails fast locally instead of after an upload round-trip.

### The "every save replaces all fields" trap is correctly handled

`references/api.md` documents that a `PUT` replaces *all* fields — a missing `price` removes the
price, a missing `description` clears it. `build_data(args, current)` reads the existing skill first
and merges, so `update --price` does not accidentally wipe the title/description. This is a real,
non-obvious API semantics trap the skill correctly defends against — the kind of thing a builder
hand-rolling the API would lose data to.

## What the skill does NOT cover / gaps

| Gap | Status |
|---|---|
| Every write endpoint end-to-end | ❓ auth-gated writes on the production marketplace — out of probe scope, same as market-submit. Shares OQ-market-1 (test account/sandbox). |
| The review outcome | ❌ by design out of scope — marketplace staff review; the skill correctly documents `REQUEST_APPROVAL` → `PUBLISHED`/`REJECTED` as a wait. |
| Scan catching what a machine cannot | ⚠ honestly acknowledged — the SKILL.md says "Also look yourself for what a machine cannot catch: test accounts, internal hostnames, IPs, customer names, private URLs." The scan is necessary-not-sufficient, and the skill says so. Correct honesty. |
| `forEntityType`/`forEntityId` linking to a project | 🫙 artifact — the project-linking feature; the `project:noReleasedVersion`/`notFound` error hints are mapped in `ERROR_HINTS` but not live-probed. |

## Reuse vs own

A pure client of the marketplace account API, plus the one genuinely novel client-side engine in the
whole skill set: the secrets/personal-data scanner. **That scanner is reusable beyond this skill** —
any "publish user content to a public place" pipeline should copy its regex inventory and its
false-positive management. The composition insight: the scan is the part the marketplace cannot do
for you (it runs before upload), and it is the part most likely to prevent a credential leak. The
rest is correct orchestration over the documented account API.

## Evidence log — 2026-12-04

1. Read all 3 vendored files; confirmed UTF-8/no-BOM/LF-only.
2. Live-probed auth gates: `GET account/ai-skill-library` no-auth → 401 `token:invalid`;
   `POST account/seller-registration` no-auth → 401 `token:invalid`; `POST cli/token {}` → 400
   required-fields (enabled branch).
3. Live-probed public reads: `GET currencies/default` → USD id 7; `GET skill-library/categories` →
   real list with `name`/`originalName` pairs.
4. Verified by reading: the full scan regex inventory (incl. the BCrypt-hash recognition and the
   false-positive whitelists), the pack limit enforcement, and the update-merge defense against the
   replace-all-fields semantics.

No marketplace state mutated.

[Back to the skill catalog](README.md) · [Plugin catalog](../plugins/README.md) · [Skill catalog](../../skills/README.md)
