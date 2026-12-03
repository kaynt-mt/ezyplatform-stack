# The maintainer's `ezyplatform-vps` skill — analysis and reconciliation with remote-development.md

> **Track B — evidence / mechanism / gap.** Analysis/reconciliation: answers "what does the maintainer's skill actually do, verifiably, and how does it compare?" For the how-to remote-operating runbook, see the Track A docs in the [docs index](README.md#the-two-research-tracks).

This document analyzes the maintainer's (Young Monkeys') official skill
**`ezyplatform-vps`** — marketplace skill-library id **1676**, slug
`lam-website-ezyplatform-truc-tiep-tren-vps` ("Build an EzyPlatform website directly on a VPS") —
and reconciles it with the corpus's own [remote-development.md](remote-development.md) research.

It exists because the two overlap heavily but are **not** the same thing, and the differences are
instructive. Both were produced independently; the corpus's remote-dev model was validated on a real
VPS (homedell, 2026-12-02) before this skill was examined. Where they agree, that is strong
independent corroboration. Where they differ, this document is honest about which is right for which
situation.

> **Evidence status:** the skill zip (56,665 bytes) was downloaded from
> `https://ezyplatform.com/api/v1/skill-library/skills/1676/download` and its scripts read directly
> (`vps.py` 26.8 KB local orchestrator, `ezyvps_remote.py` 93.8 KB VPS-side helper, `browser.js`
> 10.6 KB Playwright driver). Claims below cite what the scripts actually do. The skill is **free**.
> It is **not** currently vendored into this corpus's `skills/upstream/` — see the integration note
> at the end.

---

## 1. What the skill is — and is not

The skill's own framing (from its `description`): build and change an EzyPlatform website that runs
on the user's own VPS **directly on the server**, for a **non-technical "vibe coder"**, with nothing
heavy on their computer — no Docker, no build, no local EzyPlatform. The AI runs on the user's
computer and does everything over SSH.

**Critically, it is scoped to content/theme/plugin operations — NOT custom Java.** The skill says so
plainly: "If a request really needs custom Java code (a new plugin), say so plainly: that is the job
of the ezyplatform-develop skill and needs a build machine. Offer what can be done with content and
existing plugins first." So it deliberately does **not** cover the compile side of the remote-dev
model. This is the single biggest scope difference from remote-development.md, which covers the full
lifecycle **including server-side plugin compilation** (validated on homedell: `ezydev.sh setup` +
`export` compile a real plugin entirely server-side).

The two are therefore **complementary layers**:

| Concern | Maintainer's `ezyplatform-vps` | Corpus's remote-development.md |
|---|---|---|
| Target user | non-technical vibe coder | an AI agent / technical operator |
| Content/pages/posts/fragments | ✅ deep, with a VPS workspace + draft/publish workflow | ✅ covered (pure-REST ezyarticle) |
| Install plugins/themes from market | ✅ (`plugin-install` via the VPS CLI) | ✅ covered |
| Domain + Nginx + SSL setup | ✅ first-class (`domain-setup`, certbot) | ✅ covered conceptually |
| Backups + restore | ✅ first-class, mandatory before changes | partial (noted, no turnkey tooling) |
| Autostart-after-reboot + swap | ✅ (`autostart`, `swap` commands) | not covered |
| **Custom Java plugin compile on VPS** | ❌ explicitly out of scope | ✅ validated end-to-end (server-side) |
| **The general network/security model** | implicit in the tooling | ✅ the explicit focus |
| Browser-driven visible verification | ✅ Playwright + real Chrome (`browser.js`) | not covered |

---

## 2. The architecture — and how it corroborates the remote-dev model

The skill's architecture is a clean, production-grade implementation of exactly the hybrid model
remote-development.md §7 recommends:

```
user's computer (weak)                VPS (does all the work)
----------------------                ------------------------
vps.py  --SSH(key)-->  ~/.ezyvps/ezyvps_remote.py  --HTTP-->  http://127.0.0.1:<admin_port>
(stdlib only)          (uploaded helper)                     (loopback-only admin API)
   + browser.js (Playwright, real Chrome, visible)  -> for show-and-verify
   state in ~/.ezyplatform/vps.json (owner-only)
```

- `vps.py` is the **local** orchestrator: Python 3.8+ stdlib only, opens an SSH connection (key +
  connection sharing), uploads the helper, runs it remotely. No local EzyPlatform, no Docker, no
  build — exactly the pure-remote premise.
- `ezyvps_remote.py` is the **VPS-side** helper. The decisive detail (`admin_base()`, lines 405-412):
  it talks to the admin API at **`http://127.0.0.1:<port>`** — i.e. **loopback**.
- `browser.js` drives the user's real installed Chrome (visible window) through Playwright for
  "show, don't tell" verification — the human-facing equivalent of the corpus's evidence discipline.

This is independent corroboration of the central remote-dev thesis: **the work splits into an SSH
control/transport channel plus the admin REST API doing the actual operations.** The corpus reached
the same conclusion by analysis + validation; the maintainer shipped it as tooling.

---

## 3. The important divergences — honest reconciliation

### 3.1 Admin access without public exposure OR TLS — the loopback-helper model

This is the most significant refinement the skill offers. remote-development.md presents three TLS
answers in §1.5 and treats "terminate TLS at a reverse proxy" as the recommended default, noting the
pure-REST deploy path "requires TLS termination (a hard constraint)" for a remote VPS.

**The skill demonstrates a cleaner posture that the corpus underweighted:** because the helper runs
*on* the VPS and reaches the admin on `127.0.0.1`, the admin lane needs **neither public exposure
nor TLS at all**. SSH itself is the secure, authenticated, encrypted transport. The corpus's "hard
constraint" is real **only for the direct-from-the-agent-machine pure-REST path** (where
`ezy-plugin.py` correctly refuses non-HTTPS remote admin URLs because credentials would traverse the
public internet in the clear). It is **not** a constraint for the SSH-mediated path, where the HTTP
hop is purely loopback.

**Reconciliation:** both are correct; they are different channels.
- **Direct pure-REST from the agent machine** (no SSH in the loop): TLS is genuinely mandatory.
- **SSH-mediated loopback helper** (the skill's model): no TLS needed, admin never public — arguably
  the *more secure* posture, and the one a security-conscious operator should prefer when SSH is
  already in use for builds/provisioning anyway.

The corpus's §1.5 option 3 ("No TLS / SSH-tunnel only") already gestures at this, but the skill proves
it is not merely a "minimal" fallback — it is a fully-capable primary model. remote-development.md
should present it as such. (This doc's existence is the correction; the §1.5 text is left accurate
because its TLS-constraint claim is scoped to the direct path, which it states.)

### 3.2 Authentication: EzyLogin CLI-login vs `/api/v1/login` password

The two use **different auth mechanisms**, and the difference is a deliberate security trade-off,
not a contradiction:

- **The skill uses EzyLogin CLI-login.** `ezyvps_remote.py` line 1241: `POST
  /ezylogin/api/v1/cli/me/token`. The flow: install EzyLogin (via the host-local CLI, which needs no
  token — `cli_install_with_dependencies`); `enable-cli-login` flips the "admins may sign in from the
  command line" setting (writing `ezy_settings` directly, with the old value backed up); then `login`
  opens a browser approval page where the **user** clicks Approve. The resulting token is scoped,
  named (`AI VPS assistant (ezyplatform-vps)`), and revocable. **The admin password is never typed,
  transmitted, or stored by the tooling** — the user only ever interacts with their browser.
- **The corpus validated `/api/v1/login`** (remote-development.md §8.4): `POST /api/v1/login` with
  the admin username/password returns a token programmatically. This needs no EzyLogin install and no
  browser — fully automatable end-to-end.

**Honest comparison:**

| | EzyLogin CLI-login (skill) | `/api/v1/login` password (corpus) |
|---|---|---|
| bootstrap needs | EzyLogin installed + CLI-login enabled + one browser approval | nothing but the admin creds |
| fully scriptable, zero human | ❌ (one browser approval step, by design) | ✅ yes |
| password handling | **never touches the password** — best for untrusted/shared machines | the password is used in a request |
| token quality | scoped, named, revocable, auditable | the login-derived session token |
| best for | non-technical user approving access; least-privilege | full automation / CI / pure-remote bootstrap |

Neither is "the" answer. For a **vibe coder** (the skill's audience), browser-approved scoped tokens
with no password handling are clearly correct. For a **fully-automated agent pipeline** (the corpus's
focus), the password-login path removes the last human step. They can coexist: an operator might
bootstrap with `/api/v1/login` for full automation, then switch to named EzyLogin tokens for ongoing
least-privilege operation (which is exactly what verification-playbook.md already recommends for
repeatable verification). remote-development.md and verification-playbook.md both now document the
`/api/v1/login` path; this document adds the EzyLogin alternative for completeness.

### 3.3 Signed module files — a correctness fact the corpus should record

`ezyvps_remote.py` lines 973-974: writing into an installed plugin/theme folder is refused because
"Module files are signed and must never change (the change is treated as tampering and is lost on
the next update)."

This is a platform correctness fact worth internalizing regardless of which model you use: **never
hand-edit files inside an installed plugin/theme directory** — the platform signs them, treats
modification as tampering, and the edit is lost on the next update. Content changes belong in the
database (pages/posts/fragments/settings/media via the admin API) or in your *own* plugin built and
deployed properly — never in a signed module's folder. This is consistent with the corpus's existing
guidance (build plugins properly; don't hack installed artifacts) but the skill states the mechanism
(signed + tamper-detection) explicitly. It is registered here as a verified-via-vendor-statement fact;
independent bytecode confirmation of the signature-check mechanism is a possible cheap follow-up.

### 3.4 Direct-SQL writes as a deliberate last resort

The skill is comfortable writing `ezy_settings` directly (`enable-cli-login`, `set-setting`) — but
**only** "when no admin API/UI does it and the user agreed", always backing up the previous value
first. It also refuses sensitive columns in read queries (`sql` rejects `password|secret|token|
private_key|access_key` unless explicitly overridden). This corroborates the corpus's own treatment
of direct-SQL as a legitimate-but-careful escape hatch, and adds a concrete safe-guard pattern
(back up the old row first; refuse sensitive columns by default).

### 3.5 Backups as a hard precondition — a discipline the corpus should adopt more visibly

The skill makes backups **mandatory and automatic**: `backup --label <what>` before installing or
upgrading plugins/themes, switching the theme, restoring, changing Nginx/domain, changing settings
files, or running SQL; `content-push`/`write`/`replace` back up the prior version themselves;
restores make a safety backup first; old backups are never auto-deleted. Backups live in
`/var/backups/ezyplatform/` with `db.sql.gz`, `config.tar.gz`, `modules.txt`, `nginx.tar.gz`. It even
offers `backup-download` because "a dead VPS takes its backups with it."

This is more operationally rigorous than the corpus's current remote-operation guidance, which notes
backup/restore as an SSH-only operation but ships no turnkey recipe. The skill's "backup before every
mutation, never auto-delete, offer off-box copy" discipline is worth adopting as a stated principle
in the maintenance/verification playbooks. It also adds two operational topics the corpus's
remote-dev doc does not cover at all: **autostart-after-reboot** (systemd unit or Docker restart
policy — critical: without it the site stays down after a provider reboot) and **swap** for small
VPSes (EzyPlatform admin+web+MySQL need ~2 GB).

---

## 4. New API surface facts harvested from the helper

Reading `ezyvps_remote.py` surfaced concrete admin/REST endpoints the corpus's inventories should
know about (all used against a live admin in the skill's normal operation):

- `POST /ezylogin/api/v1/cli/me/token` — CLI-login token issuance/probe (400/403 = already active).
- `GET /api/v1/settings/current-server-urls` — read the configured web/admin public URLs.
- `GET /api/v1/settings/web-url` — read the web URL.
- `PUT /api/v1/settings/set-web-urls` and `PUT /api/v1/settings/set-admin-url` — set the public
  web/admin URLs (used by `site-url`).
- `GET /ezyarticle/api/v1/posts?...` — paginated with a `pageToken.next` / `nextPageToken`
  continuation shape (line 1342-1353) — confirms the ezyarticle list pagination contract.
- `GET /api/v1/media/{name}/contains` — existence check before media upload (line 1565).
- The media upload is multipart POST (line 1572-1578) — consistent with the corpus's media findings.

These belong in [core-admin-api.md](core-admin-api.md) / the ezyarticle and ezylogin deep-dives as
cross-references (the settings URL endpoints in particular are the programmatic way to set public
site URLs, which the corpus had not previously enumerated).

---

## 5. Verdict — what the corpus should take from this

1. **The remote-dev model is corroborated, not contradicted.** The maintainer independently built the
   same SSH-control + REST-operation split. High confidence in the model.
2. **Elevate the SSH-mediated loopback-helper posture.** It is at least as secure as (arguably more
   secure than) TLS-terminated public admin, and needs no certificate. remote-development.md should
   present it as a first-class primary option alongside the direct-TLS path, not a "minimal" fallback.
3. **Auth is a deliberate choice, not a gap.** EzyLogin browser-approved scoped tokens for
   human-in-the-loop / least-privilege; `/api/v1/login` password for full automation. Document both;
   recommend per use-case.
4. **The compile side is the corpus's unique contribution.** The skill explicitly defers custom Java
   to a build machine; remote-development.md proves the VPS *can be* that build machine (server-side
   compile validated). For full-lifecycle remote development, the corpus's model is the more complete
   one. For content-only vibe-coding, the maintainer's skill is the more polished, safer product.
5. **Adopt the backup discipline and the autostart/swap operational topics** into the corpus's
   maintenance/verification guidance.
6. **Never edit signed module files** — record the tamper-detection mechanism.

## 6. Integration note — should the corpus vendor this skill?

The skill is free and downloadable, and it is the maintainer's canonical tooling for exactly the
content-operation half of remote work. The corpus currently pins skills in `skills/upstream/` and
`scripts/plugin-versions.tsv` / the upstream lock. **`ezyplatform-vps` is not presently vendored.**
Whether to vendor it (and keep it refreshed via `sync-upstream`) is an owner decision: it overlaps
the corpus's `ezy-*` content skills but adds the SSH/backup/domain/browser-verification machinery the
corpus lacks. The scripts are the maintainer's production code and were analyzed read-only here —
they were **not** executed against any host during this analysis. If vendored, the corpus's
remote-development.md should cross-link it as the recommended content-operation layer, with the
corpus's own compile-side guidance covering what it omits.

---

*Analysis basis: skill zip id 1676 downloaded 2026-12-02; scripts read directly. Corpus remote-dev
claims validated independently on homedell (Debian 13) the same day. No claim in the skill's marketing
description was taken at face value without locating the implementing code.*
