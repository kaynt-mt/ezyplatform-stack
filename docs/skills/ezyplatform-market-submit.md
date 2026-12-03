# ezyplatform-market-submit (skill)

A **marketplace AI skill** — a runbook plus a Python CLI (`ezymarket.py`) that submits a built
EzyPlatform plugin/theme zip to the ezyplatform.com marketplace through its account API: EzyLogin
CLI-login (browser approval) → create the marketplace project (name/package/category/tags/price/
description/icon/banner) → upload a version bundle with release notes → follow the review → publish
(release) → optionally upload source and gallery screenshots.

- **Skill library:** id `1650`, slug `dua-plugin-va-theme-len-cho-ezyplatform`, author Young Monkeys,
  free (`forSale:false`), published/updated 2025-11-29 (epoch ms 1795169162000). SHA-256 pinned:
  `26d8867161cf419bf030734a8ebdabe14b0da23ca83e1f0e6f20af55ed7c9895`.
- **Vendored copy:** `skills/upstream/ezyplatform-market-submit/` — `SKILL.md` (12,331 bytes),
  `scripts/ezymarket.py` (20,933 bytes / 509 lines). **Byte-safety verified 2026-12-04:** both files
  UTF-8, no BOM, LF-only.
- **Verified:** 2026-12-04 — read every file; probed the public marketplace endpoints and the
  auth-gate behavior on the live marketplace.
- **Verification status: VERIFIED-ARTIFACT + partial VERIFIED-DEV (public surface + auth gates).**
  This skill is unusual in the set: **its target is the marketplace itself, not a self-hosted
  EzyPlatform**, so almost everything meaningful is behind a login the probe cannot perform (creating
  a project is a write on the real marketplace — far outside a read-only probe). What IS verified:
  the login flow's existence, the auth-gate behavior of the account API, the public project-info
  endpoint, and the internal coherence of the packaging/validation logic. That ceiling is structural
  and honest.

---

## The defining architectural fact — it uses the *user* CLI-login flow, not the admin one

Unlike the admin-side skills (`admin-customize`, `landing-page`, `vps`), `ezymarket.py` exchanges the
code at **`POST /ezylogin/api/v1/cli/token`** — the *web/user* exchange path — not
`/ezylogin/api/v1/cli/me/token` (the admin path). This is correct and deliberate: the marketplace is
acting as the *user-facing* EzyPlatform site, and the user is publishing as themselves, not as an
admin of it. The token it gets carries **the same rights as the user's ezyplatform.com account** —
which is why the SKILL.md's permission explanation (section 1) is so emphatic about what Approve
grants.

**✅ VERIFIED-DEV 2026-12-04 — the marketplace's CLI-login flow is live and correctly gated:**

- `POST https://ezyplatform.com/ezylogin/api/v1/cli/token` with empty `{}` → **HTTP 400
  `{"redirectUri":"required","code":"required","codeVerifier":"required"}`**. This is the *enabled*
  branch signature — the marketplace has CLI login **on** (unlike the sandbox), and the validation
  vocabulary matches exactly what the PKCE exchange expects. This is a stronger confirmation than the
  admin-side skills could get on the sandbox: here the 400-enabled branch is live-proven, not merely
  structurally implied.
- `GET https://ezyplatform.com/ezylogin/cli/authorize` (no params) → **302 → `/login`**. Correct SSO
  gate: you must be signed in to approve.
- `GET /api/v1/account/projects?limit=1` unauthenticated → **401 `{"token":"invalid"}`** — the
  account API is correctly auth-gated, and 401 is exactly what `token_works()` / the `Api.call`
  re-login logic keys on.
- `GET /account/projects/create` unauthenticated → **302** (redirect to login) — the HTML page the
  `categories` command scrapes is behind the same auth gate.
- `GET /api/v1/released-projects/ezyarticle` → **200** public (the no-auth verification endpoint the
  `status` command uses to confirm publication).

---

## Endpoint verification — the account-API surface (artifact + auth-gate confirmed)

The write endpoints cannot be exercised without a real account and a real project (they mutate the
live marketplace — absolutely out of probe scope). They are verified as **internally coherent and
correctly gated**: the auth model is confirmed live (401/302 above), and the paths are consistent
with the documented REST conventions. The full inventory the script uses:

| Purpose | Endpoint | Verification |
|---|---|---|
| token exchange | `POST /ezylogin/api/v1/cli/token` | ✅ **live-probed** — 400-enabled branch confirmed |
| my projects | `GET /api/v1/account/projects` | ✅ auth-gate live-probed (401); read path |
| project simple/editable | `GET /api/v1/account/projects/{urlName}/simple`, `…/{urlName}` | 🫙 artifact + auth-gated |
| create/update/delete project | `POST /api/v1/account/projects/create`, `PUT`/`DELETE /api/v1/account/projects/{id}` | 🫙 artifact + auth-gated — write on real marketplace, not probed |
| upload media | `POST /api/v1/media/add` | 🫙 artifact + auth-gated |
| upload version | `POST /api/v1/account/projects/{id}/versions/newest/create-or-update` | 🫙 artifact + auth-gated |
| cancel/delete-newest/release | `POST …/versions/newest/cancel`, `DELETE …/versions/newest`, `POST …/versions/newest/release` | 🫙 artifact + auth-gated |
| upload source | `PUT /api/v1/account/projects/{id}/versions/{version}/source-code` | 🫙 artifact + auth-gated |
| gallery | `PUT`/`DELETE /api/v1/account/projects/{id}/medias/{mediaId}` | 🫙 artifact + auth-gated |
| public verify | `GET /api/v1/released-projects/{urlName}` | ✅ **live-probed** — 200, no auth |

**Honesty note:** this is the weakest verification in the skill set *by necessity* — the target is a
production marketplace the probe must not write to. The artifact coherence + live auth-gate + live
login-flow evidence is the ceiling. What would settle it fully is a documented test account / a
marketplace sandbox, which does not exist. Registered as an open question.

---

## Internal coherence — what the script gets right (verified by reading)

### The HTML-scraping is a deliberate, acknowledged workaround — and it is fragile

Two commands scrape HTML rather than calling a JSON API:

- `cmd_categories` scrapes `GET /account/projects/create` for `<select id="categoryId">` `<option>`s.
  There is **no public JSON categories endpoint for project categories** (contrast: the *skill*
  library has `/api/v1/skill-library/categories`, but the *plugin* marketplace does not expose its
  category list as JSON). The scrape is the only way. ⚠ **Fragile:** it breaks if the page markup
  changes. Confirmed the page is real and auth-gated (302 unauthenticated), but the `<select>` id is
  not verifiable without a logged-in session. Honest gap.
- `cmd_status` scrapes the project page for modal `data-bs-target` markers
  (`#cancel-version-modal` → REVIEWING, `#release-version-modal` → RELEASABLE,
  `showReleaseProjectModal(...)` → SETTING_UP/REJECTED/RELEASED) because there is no JSON "newest
  version state" endpoint. ⚠ **Fragile in the same way** — a UI redesign breaks the state detection.
  This is real, verified-by-reading fragility the SKILL.md does not call out; it is the single most
  brittle part of the skill.

### The validation logic is correct and matches the server's documented vocabulary

`check_body()` enforces locally: `projectName` 2-60 letters/digits/spaces, `packageName` 12-120 of
`a-z0-9_.`, `shortDescription` 9-40, `description` 100-6000 no `<script>`, tags 2-32, `categoryId`
required, YouTube id not a URL. The SKILL.md documents server errors as `{"field":
"required|tooShort|overLength|invalid|duplicated"}` — consistent with the platform-wide validation
vocabulary the corpus sees everywhere. The local-first-then-server ordering is correct client design.

### Packaging discipline is genuine

`cmd_upload_version` enforces: the zip filename must be exactly `<urlName>-<version>.zip`, the version
must match `\d+\.\d+\.\d+`, the file must start with `PK` (a real zip), and a `SETTING_UP` project
(missing icon/banner) is refused before upload. `image_size()` actually parses PNG/JPEG headers to
enforce the icon 1:1 / banner 1640:720 ratios client-side. This is real validation, not theater.

### Security model is correct

Token in `~/.ezyplatform/credentials.json` mode 600, keyed by base URL, shared with other EzyPlatform
CLI tools (the same file `mail-server-check`'s `ezylogin.py` uses — a consistent credential contract
across the skill family). `explain()` maps server error fields to plain hints. The `401 → re-login`
retry in `Api.call` is correct.

### Team-permission documentation is real operational knowledge

The SKILL.md's `403 {"permission":"denied"}` explanation (owner must add the member at
`/account/members` with a project-management role) and the owner-only restriction on gallery/media
(`iconImageId`/`bannerImageId` must be media uploaded by the same account) are non-obvious,
correctly-documented marketplace authorization facts a builder would otherwise trip over.

## What the skill does NOT cover / gaps

| Gap | Status |
|---|---|
| Every write endpoint end-to-end | ❓ auth-gated writes on the production marketplace — structurally out of probe scope. Registered as an open question: is there a test account / sandbox marketplace to verify against? |
| `categories` HTML scrape durability | ⚠ fragile-by-design — no JSON alternative exists; breaks on a UI redesign. Verified the page is real + auth-gated; the `<select id="categoryId">` markup is not verifiable without login. |
| `status` newest-version detection | ⚠ fragile-by-design — scrapes modal markers; breaks on a UI redesign. |
| The review step itself | ❌ by design out of scope — done by ezyplatform.com staff, not the author or the tool. The skill correctly documents it as a wait. |
| Whether `release` actually publishes | ❓ depends on the reviewer's signature (`bundleSignature:missing` otherwise) — documented, not probed. |

## Reuse vs own

The skill is a **pure client of the marketplace's account API** — nothing platform-side. Its novel
surface is the client-side PKCE login (shared contract with the skill family), the local validation,
the packaging checks, and the two HTML scrapes. A builder publishing a plugin should use this skill
rather than driving the website by hand — it encodes the exact validation vocabulary and the
review-state machine. The fragility of the two scrapes is the one place a future maintainer should
watch: if ezyplatform.com ever exposes project categories or newest-version-state as JSON, those two
commands should migrate off HTML scraping.

## Evidence log — 2026-12-04

1. Read both vendored files; confirmed UTF-8/no-BOM/LF-only.
2. Live-probed the marketplace auth/login surface: `POST cli/token {}` → 400 with the exact required
   fields (the enabled branch); `GET cli/authorize` → 302 → `/login`; `GET account/projects` no-auth
   → 401 `token:invalid`; `GET account/projects/create` no-auth → 302; `GET released-projects/ezyarticle` → 200 public.
3. Confirmed by reading: the `cli/token` (user) vs `cli/me/token` (admin) exchange-path distinction,
   the local validation matching the documented server vocabulary, the `PK` zip check, the
   PNG/JPEG dimension parsing, and the two HTML-scrape fragility points.
4. Confirmed the credential-file contract is the same `~/.ezyplatform/credentials.json` the
   mail-server-check `ezylogin.py` uses.

No marketplace state mutated — all probes were read-only or empty-payload validation elicitations.

## Open questions registered

- **OQ-market-1:** Is there a test/sandbox marketplace (or test account) against which the write
  endpoints (`create`, `upload-version`, `release`) can be verified end-to-end? Cheapest path: ask the
  maintainer; absent that, the surface stays artifact-verified only.
- **OQ-market-2:** Does ezyplatform.com expose project categories or newest-version state as JSON
  anywhere the skill missed, which would let `categories`/`status` stop scraping HTML?

[Back to the skill catalog](README.md) · [Plugin catalog](../plugins/README.md) · [Skill catalog](../../skills/README.md)
