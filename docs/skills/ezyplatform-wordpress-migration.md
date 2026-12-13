# ezyplatform-wordpress-migration (+ token-saving-workflow)

> **Track B — evidence / mechanism / gap.** Evidence-layer analysis of Skill Library id `1700`
> (`ezyplatform-wordpress-migration`, slug `chuyen-website-wordpress-sang-ezyplatform`) and its required
> helper id `1699` (`token-saving-workflow`, slug `to-chuc-cong-viec-ai-tiet-kiem-token`).
> **Verification status: artifact/code review only (🫙).** No migration was run against a sandbox in this
> cycle, so the workflow is not ✅ dev-verified.

## Package facts

| Skill | Id | Package SHA-256 | Package contents | Status in this stack |
|---|---:|---|---|---|
| `token-saving-workflow` | `1699` | `f65687dbd6ab7def3d049561b61055fb410e2a2a86e35de701930b312c814dc6` | 5 files, 2 scripts | pinned in `upstream.lock.json` and vendored |
| `ezyplatform-wordpress-migration` | `1700` | `d04b564e4d0fde232be265fffa9e1e26cdfa28528d608421ff6a5cbd241fc053` | 10 files, 2 scripts | pinned in `upstream.lock.json` and vendored |
| `bo-skill-video-capcut` | `1705` | `a2b9490d2263eb6015aa438f0822da8fcdc76184f3eedaaff8ebfd0441790d19` | 41 files, 22 scripts | **catalog-only, deliberately not vendored** — see below |

Recheck note 2026-12-13: skill `1705` changed after the original review. The current package is 47 files/28 scripts with SHA-256 `8a25445115c16650e1a54fcb6efa6664b491704cd21739716ee13cd30ea4f455`; the old bytes are unavailable in this checkout, so no byte-level old/new diff is claimed. The exclusion rationale remains unchanged. Skills `1720` and `1721` are separate new EzyPlatform skills now pinned/vendored; see [../research/upstream-release-recheck-2026-12-13.md](../research/upstream-release-recheck-2026-12-13.md).

Endpoint facts checked 2026-12-10: `/api/v1/skill-library/skills/{id}/package` is the pinned download form;
`/skills/{slug}/download` also works and returned a byte-identical zip for 1699. The existing 1679 pin still
matched its lock hash, so this was additive drift rather than a silent replacement.

## What skill 1700 does

`ezyplatform-wordpress-migration` is an end-to-end migration runbook for moving a WordPress site to
EzyPlatform for a non-technical owner:

1. fetch helper skills;
2. interview the owner and write a migration plan using the 1699 task queue;
3. connect to the target with EzyLogin CLI (skill 1679) or install needed plugins locally;
4. inventory WordPress content and map advanced WordPress plugin features to EzyPlatform marketplace plugins;
5. write an own idempotent/resumable `wp2ezy` migration tool with `media → terms → users → posts → comments → menus → settings → redirects` stages, `--dry-run`, `--limit`, and `--since`;
6. rebuild the UI either with Freestyle/page fragments or a custom theme;
7. compare the old and new sites with Playwright screenshots/text/URL checks;
8. run a final delta migration and cut over DNS.

It depends on ezylogin, ezyarticle, and Freestyle; optional plugins include ezyseo, ezysupport, ezymail, and
ecommerce. Python + `pymysql` are expected for the generated migration tool. The comparison script expects
Node, Playwright, and a local browser.

## What skill 1699 does

`token-saving-workflow` is the task-queue runner the migration uses to avoid loading a whole migration into
one agent context: write a plan, scaffold without building, then run one checkbox task per fresh Claude Code
session. State lives in the plan (`[ ]`, `[~]`, `[x]`, `[!]`); per-task cost/session records go to JSONL.

Important constraint: it is **Claude Code-specific**. `run_tasks.py` shells out to `claude -p` with
`--permission-mode acceptEdits` and uses `~/.claude` conventions. For this repository's Devin/AgentKit lane,
reuse the *pattern* (small tasks, persistent plan, independent verification) through Devin Boards or
`ak-plan`; do not run the runner as-is.

Risk notes from code review:

- `--max-cost` is evaluated only after a task finishes, so a run can overshoot the cap by one task.
- headless `acceptEdits` applies edits without review; the one-writer-per-branch rule still applies.
- the optional `agent` notification channel can spawn another paid edit-capable agent and should not be
  enabled casually.
- the optional `command` notification channel executes its configured shell command; treat that command as
  executable code, keep the config outside the repo, and never enable a command copied from untrusted text.
- JSON webhook notifications can include the full task payload even when `detail` is `short`; do not point
  that channel at a third-party webhook unless full task descriptions/results are acceptable there.
- nonzero desktop/custom notification commands are still treated as delivered, so `notify.py --test` can
  report success for a failed command.
- bare filenames such as `--log run.jsonl` or a file-notification path without a directory can fail because
  the scripts blindly create `os.path.dirname(path)`.
- `--skip-failed` only skips tasks already marked blocked; a task that newly becomes blocked still stops the run.
- `compare_sites.mjs` names screenshots by viewport category (`desktop`/`tablet`/`mobile`), so two sizes in
  one category overwrite each other.
- its URL checker compares only the redirect path, not the destination host; a redirect back to the old site
  can pass if the path matches.

These are upstream-package defects. The vendored files intentionally remain byte-identical to the pinned
upstream artifacts; fix them upstream or in a separately designed downstream runner rather than hand-editing
`skills/upstream/`.

## Cross-check against EzyArticle 1.5.9

The identifiers the migration relies on exist in the 1.5.9 artifact or in the corpus's live 1.5.8 route
inventory (controllers unchanged in 1.5.9): index appenders, comment settings/errors, post/comment statuses,
admin post/page/fragment/term/menu/URI-pattern endpoints, and the Freestyle theme-coupling path. This is a
static compatibility check, not proof that an imported site renders.

EzyArticle 1.5.9 itself is a narrow additive release: `fetch_post_by_id` now returns `summary`; migrations,
templates, resources, routes, and other classes are unchanged. It neither breaks nor specially enables the
migration workflow.

## Overrides required before using the skill in this stack

1. **Do not treat `compare_sites.mjs urls` as proof a URL migrated.** The checker accepts status 200 plus a
   matching path. EzyPlatform's catch-all returns HTTP 200 for unmatched routes, so a missing kept-path page
   can be counted as OK. In this stack, require a non-error title/body and byte-size evidence, or run the
   URL through the full screenshot/text comparison.
2. **Do not run `scripts/fetch_skills.py`.** It downloads helper skills by slug without checksums. Use the
   pinned vendored copies under `skills/upstream/` / `.agents/skills/` instead.
3. **Treat direct-SQL mode as a last resort.** It bypasses application services. The skill's own safeguards
   (explicit consent, backup, transactions, indexer restart, `ezy_links`, web restart) are necessary but not
   yet sufficient evidence that every downstream index/feed picks up imported rows.
4. **Do not promise password migration.** `$2y$` hashes can work after prefix normalization, but phpass `$P$`
   and WordPress 6.8+ `$wp$2y$` are not compatible; users may need password resets.
5. **Comments need a design decision.** Only the web comment-add endpoint is available in the inventoried
   surface; authorship/date fidelity through API mode is limited.

## Related WordPress plugin defect

The official `wordpress` plugin is separate from this skill. Bytecode review of `wordpress-admin-plugin-0.1.4`
confirms a post-term mapping defect: `term_taxonomy_id` is used as if it were `term_id`, and the ezyarticle
term lookup matches slug only. See [../plugins/wordpress.md](../plugins/wordpress.md). For sites with nontrivial
taxonomy data, this is a concrete reason to prefer the explicit migration-tool approach in skill 1700 — still
unverified end-to-end — over blindly trusting the plugin.

## Why skill 1705 is not vendored

`bo-skill-video-capcut` is a six-part CapCut/YouTube video-production package in the Marketing category. It
makes no EzyPlatform API calls and has no ezyarticle coupling. It also ships nested `.gitattributes` /
`.gitignore` files, CRLF/BOM installers, unpinned Python dependencies, a large transcription-model download,
and installers that write under `~/.claude/skills`. The corpus therefore records it as catalog drift but
excludes it from the pinned Ezy skill set by default. If the maintainer later chooses complete free-skill
coverage, package normalization must be designed first; do not vendor it unchanged.

## Runtime verification still required

- Upgrade ezyarticle 1.5.8 → 1.5.9 in the sandbox, confirm unchanged route/table/migration counts, and invoke
  `fetch_post_by_id` on a post with distinct summary/content.
- Run a disposable WordPress-dump migration with `--limit` in API mode; verify post meta/idempotency, comments,
  menus, media behavior, search indexing, and rendering under Freestyle.
- Reproduce the URL-check false pass on a missing kept-path URL before relying on the comparison gate.
- Test SQL-mode indexing/feed visibility only after a sandbox backup.

## Open questions

Registered in [../open-questions.md](../open-questions.md): `save-simply` contradiction, socket reachability of
`fetch_post_by_id`, SQL-import downstream indexing, and the policy decision for excluding skill 1705.

[Back to the skill deep-dives](README.md) · [Runnable skill catalog](../../skills/README.md)
