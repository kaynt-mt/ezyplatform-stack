---
name: ezy-research
description: Navigate the ezyplatform-stack knowledge corpus and run its research workflow — verify what EzyPlatform actually does (with evidence), deep-dive a plugin or feature, register open questions, and build on what already exists instead of rebuilding it. Use when an agent must understand this repository, answer "what does the platform/plugin really do", verify a behavior safely, deep-dive a new or existing plugin, or extend the corpus without duplicating the official skills.
---

# Research and verify EzyPlatform on top of the official tooling

This skill orients an agent working **in the `ezyplatform-stack` repository**. It is a thin layer:
it points at the official tooling as the foundation and adds only the parts that tooling does not
have — the corpus's evidence-verification discipline, gap analysis, deep-dive method, and
open-questions registry. **Read [`../../AGENTS.md`](../../AGENTS.md) first** — its "leverage before
research" rule is the binding principle this skill operationalizes.

## 0. The one rule that governs everything here

**Never rebuild or re-explain what the official tooling already covers.** Before you research,
probe, decompile, or write anything:

1. Check the official `ezy-*` / `ezyplatform-*` skills in [`../upstream/`](../upstream/) (mirrored
   to `.agents/skills/`). The canonical entry point is
   [`../upstream/ezy-guide/SKILL.md`](../upstream/ezy-guide/SKILL.md).
2. Check the maintainer's verified references:
   [`../upstream/ezy-guide/references/platform-gotchas.md`](../upstream/ezy-guide/references/platform-gotchas.md)
   (verified live behavior — many traps a naive researcher would "discover" are already documented
   there) and
   [`../upstream/ezy-guide/references/api-endpoints.md`](../upstream/ezy-guide/references/api-endpoints.md)
   (the canonical endpoint inventory).
3. Only then use this corpus for what the official tooling does **not** cover — and when you find
   yourself "discovering" a behavior, check whether it is already documented before calling it a
   finding. A rediscovery of a documented behavior is not a result; it is wasted effort.

The corpus and the official skills are **complementary layers**: the skill is the foundation (how to
use the platform), the corpus is the evidence/gap layer on top (what it actually does, verified,
plus what the skills omit).

## 1. Orienting in this repository

What lives where, and what each layer is for:

| Layer | What it is | When to use |
|---|---|---|
| `skills/upstream/`, `.agents/skills/` | the official `ezy-*`/`ezyplatform-*` skills (vendored, pinned in `upstream.lock.json`) | **first**, for any task they cover |
| `.upstream/` | pinned git sources: `ezyplatform-cli` (the `ezy` CLI), `agents-plugins` (CPPAI skills), `ezyplatform-docker` | regenerate nothing here by hand |
| `docs/use-cases/` | archetype analysis (what a kind of site needs) | starting a new project / advising |
| `docs/feature-matrix.md` | machine-readable "does the platform already do X" | capability lookup before designing |
| `docs/integration-surfaces.md` | the reuse ladder + per-plugin API surface | before designing any integration |
| `docs/plugins/` | per-plugin deep-dives with verification-status markers | understanding a specific plugin |
| `docs/research/core-service-reuse-boundaries.md` | when to reuse vs own a core service | designing plugin data/services |
| `docs/verification-playbook.md` | how to verify behavior safely on the sandbox | before trusting any behavior claim |
| `docs/open-questions.md` | the never-guess registry | when you cannot answer from the docs |
| `docs/remote-development.md` + `remote-development-maintainer-skill.md` | operating/building on a VPS | remote/VPS work |

Routing by scenario is in [`../../AGENTS.md`](../../AGENTS.md); this skill covers the **research
workstream** specifically.

## 2. The evidence discipline (the corpus's core contribution)

The corpus is evidence-disciplined. Every claim carries a status; nothing is guessed:

- ✅ **dev-verified / live-probed** — observed on a running instance, with the request/response or
  DB row as evidence.
- 🫙 **artifact-only** — read from jars/bytecode/config, not exercised live.
- ❌ **absent** — proven not to exist (with the probe that proves it).
- ❓ **unknown** — not yet verified; lives in `docs/open-questions.md`.

Rules:

- **Never trust a bare HTTP 200.** The platform's catch-all returns 200 with an HTML shell for
  missing routes. Check `Content-Type` (a real API answer is `application/json`), the body, and the
  byte size. (This is independently documented as maintainer gotcha #14 — verify behavior, not
  status codes.)
- **Enumerate before concluding absence.** `/management/apis` lists every registered route; a route
  you cannot find by guessing may still exist. Absence claims need an enumeration or a probe, not a
  guess.
- **Capture evidence for every behavior claim:** the exact request (redact tokens/passwords), the
  HTTP status, the decision-relevant part of the response, and for state changes the before/after
  rows or a follow-up GET. Bulky evidence goes to `docs/plugins/evidence/<plugin>-<topic>.txt`.
- **Write corpus files byte-safely.** Never use PowerShell `Set-Content` (it corrupts UTF-8). Use the
  editor tools or a byte-safe writer, then re-read and confirm no BOM / replacement characters.

## 3. The open-questions mechanism (the never-guess registry)

When you cannot answer something from the docs:

1. **Check [`../../docs/open-questions.md`](../../docs/open-questions.md) first** — the question may
   already be registered with a status and a cheapest-verification path.
2. If registered and **OPEN**, follow its cheapest verification path on the sandbox/dev runtime.
3. If **absent**, either verify it (per §4) or register it as a new open question — never guess.
   Register in place (next number), byte-safely, with the question, why it matters, and the cheapest
   way to settle it.
4. When you settle one, update its row to the evidence and the verdict (`VERIFIED-DEV` /
   `VERIFIED-ARTIFACT` / `VERIFIED-VPS` / `ASK-MAINTAINER` / `ANSWERED`), with the date and the
   probe. Honesty about what remains unverified is the point of the registry.

## 4. How to deep-dive a plugin or feature (the research workstream)

This is the concrete loop the corpus is built from — e.g. "open a new plugin" (a new marketplace
plugin appears, or you need to understand one deeply). The gold standard to imitate is
[`../../docs/plugins/ezyarticle.md`](../../docs/plugins/ezyarticle.md) or
[`../../docs/plugins/file-manager.md`](../../docs/plugins/file-manager.md).

**Step 0 — leverage first.** Read the maintainer's marketplace docs and any ezy-* skill that touches
the domain (`ezydev market docs <name>`, the plugin's page on ezyplatform.com). Read the existing
corpus deep-dive if there is one. Note what is already known so you only add what is missing.
**To detect what is NEW:** the marketplace is a public unauthenticated JSON API —
`GET https://ezyplatform.com/api/v1/market/items?limit=100` (skills at `/api/v1/skill-library/skills`) —
diff it against the covered set (40 pinned in `plugin-versions.tsv` + post-manifest plugins in
`docs/plugins/README.md`). No native toolchain needed. (Full recipe:
[`../../docs/verification-playbook.md`](../../docs/verification-playbook.md) §1b.)

**Step 1 — install + enumerate.** Install on the sandbox/dev runtime, then enumerate live routes via
`/management/apis` on both admin and web lanes. Never conclude a capability is absent without this.
**If the plugin is NOT yet pinned in the manifest** (a post-manifest release), `--only` fails with
"dependencies outside the tested set" — follow the post-manifest install procedure in
[`../../docs/verification-playbook.md`](../../docs/verification-playbook.md) §1 (pin it in the sandbox
TSV and align dependency pins with installed reality, not the stale curated pins).

**Step 2 — entity model.** Inspect the database for the plugin's tables (columns, indexes,
relationships). Distinguish declared DDL from tables that actually migrated. **Do not look for an
`ezy_data_appenders` table — there is none.** Appender/processor start-stop state lives in
`GET /api/v1/settings/data-appenders` and persists in `ezy_settings` (verification-playbook §1b).

**Step 3 — live-probe the key behaviors.** Exercise the real flows with the discipline in §2 —
create/read/update, the security-relevant paths (permission gates, sharing, tokens), the failure
modes. Record exact request/response evidence. When a write probe returns `400 <field> invalid`, use
the **request-schema discovery loop** (probe → decompile the validator/enum for the exact vocabulary →
retry) — verification-playbook §1b. On Windows, shell into the container byte-safely via a Python stdin
helper, never a PowerShell pipe (§1b — the stdin corruption trap).

**Step 4 — bytecode only as a supplement.** When behavior is ambiguous (an endpoint exists but
nothing triggers it, a flow's intent is unclear), decompile the jar (`ezydev find-class` /
`ezydev decompile`, which reuse the platform classpath). Artifact evidence is a supplement to live
evidence, never a substitute — class presence does not prove a route is wired or enabled.

**Step 5 — write the deep-dive** with the standard sections: feature inventory (status-marked), what
it does **not** do, complete endpoint inventory grouped by resource, entity model with relationships,
integration surfaces, composable behaviors, security model, known gaps + open questions, evidence log.
Mark every claim ✅/🫙/❌/❓ honestly. Register anything you could not verify as an open question.

**Step 6 — compose, don't duplicate.** The highest-value deep-dive output is how the plugin *reuses*
platform services vs owns its own pipeline (see
[`../../docs/research/core-service-reuse-boundaries.md`](../../docs/research/core-service-reuse-boundaries.md))
— that is what lets a future builder reuse rather than rebuild.

## 5. Verifying a behavior safely

- Verify on the sandbox / dev runtime, never on the LOCAL compose project, and never on a production
  instance. (Full procedure: [`../../docs/verification-playbook.md`](../../docs/verification-playbook.md).)
- Prefer read-only probes first; mutate only disposable/test state.
- Before trusting a write, confirm it with a follow-up read of the actual state (DB row, runtime
  file, or re-GET), not just the write's 2xx.
- Get an admin token programmatically (`POST /api/v1/login` with admin creds — verified) or reuse a
  stored one; never print or commit it. On a remote host, prefer the SSH-mediated loopback posture
  (see `remote-development-maintainer-skill.md`).

## 6. Extending the corpus without duplicating

Before adding a doc or a section, ask: **is this already in an official skill or reference?**

- If yes → do not duplicate it. At most, add a cross-reference plus *only the delta* the official
  source lacks (a verification on a newer version, a gap, a correction with evidence).
- If no → the contribution is welcome: evidence the official tooling does not have, a gap it does
  not document, a deep-dive of something it does not cover (paid plugins, version-specific behavior,
  real-VPS findings).
- Update the index that a reader would use to find your addition (the plugins catalog README, the
  feature matrix, the use-cases, `open-questions.md`) so the corpus stays navigable.
- When a corpus claim and an official source disagree, investigate before editing — the corpus has
  been wrong before (e.g. it once documented rediscoveries as findings). Correct the corpus, cite
  the official source, and keep the evidence.

## 7. Done means

A research task is done when: the claim carries a verification status backed by captured evidence;
open questions are registered for what you could not settle; the relevant index is updated; and you
can state plainly what you verified, what is artifact-only, and what remains unknown. If you rebuilt
something the official tooling already does, you are not done — you have gone the wrong way.
