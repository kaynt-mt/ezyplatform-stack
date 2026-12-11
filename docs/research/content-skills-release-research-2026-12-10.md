# Content and skill-library release research: ezyarticle 1.5.9 and skills 1699, 1700, 1705

> **Track B: evidence, mechanism, gap.** Research cycle of 2026-12-10 against `kaynt-mt/ezyplatform-stack` at `main` (`1cbab50`).
> Scope: ezyarticle 1.5.8 → 1.5.9, the Skill Library items that are newer than the `skill_library` pins in `upstream.lock.json`, and catalog drift of the free non-plugin deliverables.
> **Evidence class: artifact-only (🫙) throughout.** No sandbox runtime was started in this cycle, so nothing below is marked ✅ dev-verified. The later commerce cockpit rehearsal smoke-checked only EzyArticle PAGE/POST rendering; it did not invoke `fetch_post_by_id` or validate the migration workflow. The [runtime checklist](#5-runtime-verification-checklist) lists what still needs a live run.

---

## 0. Executive summary

| Item | What changed | Risk on core 1.6.3 | Recommendation |
|---|---|---|---|
| **ezyarticle 1.5.9** (released 2026-12-08 15:13 UTC) | **One behavioral change.** The `fetch_post_by_id` event result now includes `summary`, and its event schema documents the new field. Nothing else changed: no class was added or removed, the admin, web and socket plugin jars have byte-identical classes, and templates, static resources, messages, the 43 migration SQL files and `menus.properties` are byte-identical. | **Very low.** It is an additive map key, needs no migration, uses no new core API and makes no theme-contract change. | Bump the pin after one sandbox upgrade smoke test (§5.1). Rollback to 1.5.8 is schema-safe. |
| **Skill 1699** `to-chuc-cong-viec-ai-tiet-kiem-token` (frontmatter `token-saving-workflow`) | New. A plan → scaffold → one-task-per-fresh-session → self-test workflow. It has a Python runner that shells out to `claude -p` and a multi-channel notifier. | No EzyPlatform runtime coupling. Risks are agent cost and safety: headless `acceptEdits`, a cost cap that is only checked after each task, and an `agent` notify channel that spawns paid sessions. | **Vendor it, as a pinned dependency of 1700.** Document it as Claude Code-specific. Devin and AgentKit should map it to Devin Boards / `ak-plan` rather than run `run_tasks.py` as-is. |
| **Skill 1700** `chuyen-website-wordpress-sang-ezyplatform` (frontmatter `ezyplatform-wordpress-migration`) | New. An end-to-end WordPress → EzyPlatform migration runbook: inventory SQL, field mapping, an own migration tool (SQL or API mode), a Freestyle-fragment or own-theme UI rebuild, and a Playwright site comparison. | **Directly coupled to ezyarticle and theme.** Every ezyarticle identifier it names exists in the 1.5.9 bytecode. Two real gaps: (a) its `urls` checker passes the platform's HTTP-200 catch-all page as OK; (b) `fetch_skills.py` downloads helper skills **unpinned, by slug**, which bypasses the lock. | **Vendor it** and write a deep-dive. Add stack overrides for (a) and (b). |
| **Skill 1705** `dung-video-capcut-theo-mau` (frontmatter `bo-skill-video-capcut`) | New. A bundle of 6 CapCut and YouTube video sub-skills (Marketing category). Not EzyPlatform-related. | Not runtime-related. Packaging hazards: a nested package `.gitattributes` overrides the repo's `skills/upstream/** -text` (verified), CRLF and BOM installers, an unpinned `pip install`, a ~500 MB model download, and writes to `~/.claude/skills`. | **Do not vendor by default.** Register it as catalog-only/excluded and say why. If the "all free skills" invariant must hold, vendor it only with a `.gitattributes` neutralization (§4.3). |
| Non-plugin deliverables | `ezyplatform-app` 0.0.1 → **0.0.2** (2026-12-06). `ezyplatform-backup` is still 0.0.5 (already documented). `ezyplatform-scanner` is still 0.0.1. | n/a | Update the catalog row only (§3). |

Side finding: the official `wordpress` plugin 0.1.4 has a term-mapping defect. Skill 1700 asserts it, and bytecode confirms it (🫙, §2.4).

---

## 1. ezyarticle 1.5.8 → 1.5.9: evidence-backed diff

### 1.1 Artifacts

| | 1.5.8 | 1.5.9 |
|---|---|---|
| Download | `GET https://ezyplatform.com/api/v1/released-projects/ezyarticle/1.5.8/download?platformVersion=1.6.3` | same with `1.5.9` |
| Bytes | 8,535,787 | 8,536,450 |
| SHA-256 | `996b14caf2a3b651887094e467d0b53897ec2be0415c3f80883b188bcc45660b` (**matches** the existing pin in `deploy/golden/base-modules.tsv`) | `cdb3a04cea1b8c261ea4d850b41217359d86779bc9a954f12b6f507f22a56a3a` |
| `info.properties` build stamp | `Fri Nov 27 08:12:42 ICT 2026` | `Tue Dec 08 20:44:58 ICT 2026` |
| `java.version` | 1.8 | 1.8 |

The bundle is byte-identical whether it is requested with `platformVersion=1.6.1` or `platformVersion=1.6.3` (same SHA-256). The marketplace therefore does not build a separate artifact per core version.

Official release notes, from `GET https://ezyplatform.com/api/v1/projects/ezyarticle/versions`, 1.5.9 entry: *"The 'get post by id' event now also returns the post's summary, so other plugins and integrations (e.g. AI tools and workflows) can read a post's summary together with its title and content."* The bytecode diff below confirms the note **and confirms that nothing else changed**.

### 1.2 File-level diff (all 539 files, versions normalized out of paths)

- Files added or removed: **0**.
- Files with changed content: **11**. All are version-bearing except the jar contents covered in §1.3.
  - `info.properties` (build stamp), the three `module.properties` (`version=`), and `admin/.../dependencies.xml` (`<ezyarticle.version>`).
  - The 6 ezyarticle jars (sdk ×3 lanes, admin, web, socket). `jsoup-1.18.3.jar` is unchanged.
- **Unchanged (byte-identical):** every file under `resources/templates/**`, `resources/static/**` (TinyMCE, EditorJS, KaTeX, qrcode), `resources/messages/**`, `resources/scripts/*.sql` (**43 migration files, none added or edited**), and `menus.properties`.

### 1.3 Jar entry-level diff

| Jar | Entries 1.5.8 → 1.5.9 | Added | Removed | Changed |
|---|---|---|---|---|
| `ezyarticle-sdk` (identical on all 3 lanes; SHA prefix `ad8f8b6362acde78`) | 446 → 446 | 0 | 0 | `sdk/event/GetPostByIdEventHandler.class`, `sdk/event/GetPostByIdEventSchemaFetcher.class` (+ Maven `pom.properties`/`pom.xml`, version only) |
| `ezyarticle-admin-plugin` | 375 → 375 | 0 | 0 | Maven metadata only |
| `ezyarticle-web-plugin` | 296 → 296 | 0 | 0 | Maven metadata only |
| `ezyarticle-socket-plugin` | 5 → 5 | 0 | 0 | Maven metadata only |

The build is reproducible at class level: only the two touched classes changed bytes.

### 1.4 Bytecode-visible behavior (javap)

`GetPostByIdEventHandler.doHandleEventData(Map)` is event name `fetch_post_by_id`, input `postId` parsed with `Numbers.toLongOrZeroFromObject`, and it calls `PostService.getPostById(long)`:

| | Result map keys (in order) |
|---|---|
| 1.5.8 | `id, title, content, contentType, type, status` |
| 1.5.9 | `id, title, `**`summary`**`, content, contentType, type, status` |

`GetPostByIdEventSchemaFetcher` (1.5.9) adds the result field `summary`, which has description "The post summary." and no example value. The rest of the schema (argument `postId`; "The post data, or null if the post is not found.") is unchanged.

Outbound reference diff of the two classes: the only new reference is `PostModel.getSummary()`, which is internal to the SDK and already existed in 1.5.8 (`PostModel` is byte-identical). **The change uses no new core (`org.youngmonkeys.ezyplatform.*`) API.** The core references are still only `AbstractEventHandler`, `EventSchema*`, `CommonDataSchema$Builder` and `Numbers`. The stack already runs those on core 1.6.3 with 1.5.8 (`compose.yaml` image `core:1.6.3-1.5.8-…`).

Where the change surfaces (🫙, from bytecode):

- **Admin and web lanes:** `AdminGetPostByIdEventHandler` and `WebGetPostByIdEventHandler` (`@EzySingleton`) are constructor-only subclasses of the SDK handler. They inherit the new `summary` key without changing themselves. The same applies to `AdminGetPostByIdEventSchemaFetcher` and `WebGetPostByIdEventSchemaFetcher`.
- **Socket lane:** the SDK classes ship in the socket lib, but the socket plugin jar has no subclass. How the handler is registered on socket is not determined from artifacts (❓, §6).
- **Consumers:** no `fetch_post_by_id` string reference exists in ezyai 0.2.0, ezyrag 0.0.7, ezychat 0.4.1, graphql 0.3.3 or ezymarketing 0.3.8. graphql's `GraphQLEventSchemaGenerator` iterates `EventHandlerManager.getEventSchemaFetcherMap()` generically, so graphql's event-schema routes (`GET /graphql/api/v1/schemas/{admin,web}/event[/by-name]`) should now list `summary` (inference). ezyai's socket MCP provider only aggregates `*_mcp_tool_event` / `*_mcp_tool_schema_event` names, so `fetch_post_by_id` is **not** an EzyAI MCP tool by itself.

### 1.5 Compatibility, coupling and migration safety

| Concern | Finding | Class |
|---|---|---|
| Core 1.6.3 compatibility | The change uses no new core API. It shares the same Java 1.8 target and the same core reference set as 1.5.8, which is the configuration the stack already runs on 1.6.3. | 🫙 artifact |
| Migrations | None added or edited. 1.5.8 → 1.5.9 → 1.5.8 is schema-neutral. | 🫙 artifact |
| Theme coupling (`WebRegisterPageUriPatternHandlersConfig` / `PageFragmentManager`) | The web plugin classes are byte-identical, so the theme-aware coupling and catch-all behavior in `docs/plugins/ezyarticle.md` carry forward unchanged. Freestyle 0.3.0 and ezyblog 0.1.1 are unchanged in the catalog. | 🫙 artifact |
| Route and settings census (168 admin / 28 web) | The controllers are byte-identical, so the census should be unchanged (needs §5.1 to confirm). | 🫙 inference |
| `posts/save-simply` | It did not change in 1.5.9 (admin plugin byte-identical). The corpus has an **internal contradiction**: `docs/plugins/ezyarticle.md` says "⚠ 500s even on valid payloads as of 1.5.8", while `docs/skills/ezyplatform-landing-page.md` behaviorally verified the save-simply write path on 2026-12-04. Skill 1700 relies on save-simply for pages and fragments. Reconcile this (§6). | doc drift |
| Agent / token cost | `fetch_post_by_id` responses grow by one string (the summary). Agents and workflows can read the summary instead of the full `content`, which is a **token saving** when the summary is enough. | 🫙 inference |

---

## 2. Skill-library drift: ids 1699, 1700, 1705

### 2.1 Catalog delta (verified)

`GET https://ezyplatform.com/api/v1/skill-library/skills?limit=100` → `count: 14, total: 14`. The lock pins 11 ids (max `1680`). Exactly three ids are new, and there are no gaps between them:

| id | slug | title | frontmatter `name` | category | `forSale` | publishedAt / updatedAt (UTC) | package (files / scripts / bytes) | ZIP SHA-256 (`/package`) |
|---|---|---|---|---|---|---|---|---|
| 1699 | `to-chuc-cong-viec-ai-tiet-kiem-token` | Tổ chức công việc AI tiết kiệm token | `token-saving-workflow` | Phát triển | false | 2026-12-07 10:02 | 5 / 2 / 38,770 | `f65687dbd6ab7def3d049561b61055fb410e2a2a86e35de701930b312c814dc6` |
| 1700 | `chuyen-website-wordpress-sang-ezyplatform` | Chuyển website WordPress sang EzyPlatform | `ezyplatform-wordpress-migration` | Phát triển | false | 2026-12-08 00:18 / 01:42 | 10 / 2 / 95,311 | `d04b564e4d0fde232be265fffa9e1e26cdfa28528d608421ff6a5cbd241fc053` |
| 1705 | `dung-video-capcut-theo-mau` | Dựng Video CapCut Theo Mẫu | `bo-skill-video-capcut` | Marketing | false | 2026-12-09 04:45 | 41 / 22 / 201,410 | `a2b9490d2263eb6015aa438f0822da8fcdc76184f3eedaaff8ebfd0441790d19` |

Endpoint facts verified in this cycle:

- `/skills/{slug}/download` works **by slug** as well as by id. The 1699 slug ZIP is byte-identical to `/skills/1699/package`.
- The pinned `1679` ZIP still matches its lock SHA, so the existing pins have not drifted.
- All three ZIPs pass `sync-upstream.py`'s `extract_skill()` safety checks: SHA, size ≤ 16 MiB, no absolute, `..`, backslash or symlink entries, and a root `SKILL.md`. Tree digests: 1699 `8b76f463…`, 1700 `5305e3ee…`, 1705 `1ce69b53…`.

### 2.2 Skill 1699: `token-saving-workflow`

**Workflow:**

1. An interactive plan doc `docs/plans/plan-<feature>.md` from `references/plan-template.md`. It has decisions, data, settings, build steps, test phases `T0..Tn` as specs, and a checkbox **task queue**. Each line has the form `- [ ] <ID> | scaffold|code|test|fix | <desc>, ref: …`, with states `[ ] [~] [x] [!]`.
2. Scaffold with generators, without building.
3. `scripts/run_tasks.py` picks the next matching `[ ]` task, marks it `[~]`, and runs **`claude -p "<prompt>" --output-format json --permission-mode acceptEdits`** (a fresh context per task; the plan is the only memory). It then re-reads the plan: a task still in `[~]` becomes `[!]` with a runner note. The runner stops on `[!]` unless `--skip-failed` is set.
4. Per-task records (cost, turns, seconds, `session_id`) go to `~/.claude/task-runs/<plan>.jsonl`.
5. Test tasks may build and run, with up to `--max-fix` (3) fix attempts per case. Scaffold and code tasks must not build or test.

**Dependencies:** Python 3 stdlib only, plus the `claude` CLI (Claude Code). Optional channels include `osascript` (macOS desktop), ntfy, Telegram, Slack/Discord/Google Chat webhooks, a `file` JSONL mailbox, `command` (`shell=True`), and `agent` (spawns another `claude -p … --permission-mode acceptEdits` detached).

**Risks (from code):**

- **Platform lock-in.** It hard-codes Claude Code (`claude -p`, `~/.claude/...`, `AskUserQuestion`, `Monitor`/`SendMessage`). It does not run as-is in Devin or with the AgentKit `portable` target.
- **Cost cap overshoot.** `--max-cost` is compared only *after* a task finishes, so a run can exceed the cap by one task's cost. `--timeout` defaults to 3600 s per task.
- **Unattended edits.** `acceptEdits` and headless mode mean edits are applied without review. The skill tells users to pre-allow Bash tools. AGENTS.md's "one writer per branch" rule is consistent with its own "never run two runners on one plan" warning.
- **`agent` notify channel.** Every configured event can launch another paid, edit-capable session. The skill recommends binding it only to `run_finished` / `task_blocked`.
- **Secrets.** These are handled reasonably: `*_env` indirection, and `--show` masks `token/url/chat_id`.

**Token-cost implications.** This is the main value: one task per fresh context, narrow `grep -n` reads, and generators instead of hand-written code. The idea maps directly to this repo's AgentKit/Devin model (Boards tickets = queue lines; `ak-plan --hard` = phase 1). The concrete runner does not map.

**Vendor?** **Yes, pinned.** 1700 names it as a required helper. Without a pin, `fetch_skills.py` pulls it unpinned (§2.3). Mark it "reference / Claude Code only" in `skills/README.md`.

### 2.3 Skill 1700: `ezyplatform-wordpress-migration`

**Workflow (8 steps):**

1. Fetch the helper skills.
2. Interview and write a plan with the 1699 queue.
3. Connect and install. This uses EzyLogin CLI login (skill 1679), or `cli.sh "install …"` for a local or Docker install. Plugins: ezylogin, ezyarticle, freestyle; optionally ezyseo, ezysupport, ezymail, ecommerce.
4. A WordPress inventory SQL, then **4b**: match market plugins to the WordPress plugin features, test them on a *test* site, and write a fit report.
5. An own idempotent and resumable `wp2ezy` tool. It runs the stages `media → terms → users → posts → comments → menus → settings → redirects`, writes `wp*Id` meta for idempotency, and supports `--dry-run`, `--limit`, `--since`. It has a **sql** mode (direct DB writes, only with consent and after a `mysqldump` backup) and an **api** mode.
6. Rebuild the look: way A (Freestyle page fragments via `save-simply`, `uri_pattern`s, Nginx maps) or way B (own theme via `ezyplatform-develop`).
7. Run `compare_sites.mjs` (Playwright screenshots, text similarity, broken images, URL check) until the sites match.
8. Cut over: delta run, sitemap, DNS.

**Dependencies:**

- Helper skills: 1699, 1679 (already pinned), and optionally 1627 and 1628 (pinned).
- Python 3 + `pymysql` for the tool the agent writes.
- Node + `playwright-core` (unpinned `npm i`), optionally `pixelmatch` and `pngjs`, plus a local Chrome/Edge.
- On the target: ezylogin, ezyarticle, freestyle, and the optional plugins.

**Cross-check of ezyarticle identifiers the skill relies on, against the 1.5.9 jars (🫙):**

| Skill claim | Present in 1.5.9 artifact |
|---|---|
| Index appenders `ezyarticle_post_title_index`, `ezyarticle_post_author_index`, `ezyarticle_terms_index` (restart after SQL-mode import) | ✅ strings present |
| Setting `ezyarticle_must_authenticate_to_comment`; web comment error `mustAuthenticate` | ✅ present |
| Setting `ezyarticle_allow_user_comment_statuses` | ✅ present |
| `PostStatus.PRIVATELY_PUBLISHED`; term types `SERIES`, `POST_GROUP` | ✅ present |
| `CommentStatus` `ACCEPTED` / `PENDING` (WordPress `comment_approved` 1/0) | ✅ enum = `DRAFT, ACCEPTED, REJECTED, PENDING, TRASH` |
| Admin endpoints: `posts/add`, `posts/save-simply`, `post-by-slug`, `posts/{id}/web-uri`, `posts/uri-patterns[/{id}]`, `posts/slug-histories`, `terms/add`, `terms/{id}/languages/{language}`, `menus[/add,/{id},/{id}/data]`, `pages/fragments`, `pages/{page}/fragments/{fragment}` | ✅ all in the corpus's live 1.5.8 route inventory, and the controllers are unchanged in 1.5.9 |
| Pages at `/<slug>`, posts at `/posts/<slug>` | ✅ matches the corpus web route inventory (needs an ezyarticle-aware theme, as the skill installs freestyle) |
| URI patterns need a web restart | ✅ consistent with the official 1.5.7 release note |
| `posts/add` minimal contract and `status` default DRAFT | consistent with corpus finding #7 in `docs/plugins/ezyarticle.md` |

**Findings and gaps:**

1. **Catch-all false pass in `compare_sites.mjs urls` (bug, verified from code).** OK is defined as `status === 200 && pathOf(target) === expected`, or a 3xx whose `Location` path equals the expected path. The tool checks neither title nor size. EzyPlatform's web lane returns **HTTP 200 for any unmatched path** (maintainer gotcha #14, corpus catch-all section). So every *kept* URL (old path equal to new path) that does not render still counts as OK, and redirects are not followed to their final page. The `compare` mode does check title, H1 and text similarity, but it only covers the sampled pairs. **Override:** in this stack, treat `urls` OK as "status + `<title>` ≠ the theme's not-found title + byte size above the catch-all baseline", or run every URL-map entry through `compare`.
2. **Unpinned helper downloads (supply-chain drift).** `scripts/fetch_skills.py` downloads `https://ezyplatform.com/api/v1/skill-library/skills/{slug}/download` with no checksum and installs into `~/.claude/skills` (or `--dest`). Inside this stack the lock and SHA discipline is bypassed. The skill itself says "If a skill with the same name is already available to you, use that one". **Override:** vendor 1699 and keep 1679, 1627 and 1628 pinned, then use the `.agents/skills/` copies and never run `fetch_skills.py`.
3. **Direct-SQL mode bypasses the application layer.** This is mitigated by the skill's own rules: consent, a backup first, one transaction per batch, re-indexing the appenders, `ezy_links` rows, and a web restart. This corpus has no verification yet that SQL-inserted posts are visible to the personalization feeds or the `ezyarticle_tagged_system_data_index` appender (❓).
4. **Password migration claim.** The skill says EzyPlatform verifies with jBCrypt `checkpw` and that `$2y$` hashes work after a prefix swap to `$2a$`. This is consistent with the corpus's reset-admin-password deep-dive, which settled the bcrypt hash format and the `$2y$` question. `$P$` (phpass) and WordPress 6.8+ `$wp$2y$` are not compatible, so users must reset their passwords.
5. **Comments through the API lose authorship and dates.** Only the web `POST /api/v1/posts/{postId}/comments/add` exists. This matches the corpus (the web comment route is gated by settings, and there is no admin create-comment route in the inventory).
6. **Freestyle, way A, is the theme-coupling path.** It depends on the same fragment contract documented in `docs/plugins/ezyarticle.md`. ezyarticle 1.5.9 does not change it.

**Token-cost profile.**

- `SKILL.md` is about 19 KB. It is loaded on trigger, which costs a few thousand tokens.
- The references total about 52 KB and are loaded per step.
- The skill imposes 1699's one-task-per-session model. It forbids dumping SQL, logs or HTML into context, and it only opens failing screenshots, shrunk, and never twice.
- Compared with other ezy skills, this is a long-running and expensive workflow by design (dozens of sessions). The 1699 cost-cap caveat applies.

**Vendor?** **Yes.** It is the first official skill that targets ezyarticle as a *migration destination*, and it complements the official `wordpress` plugin (§2.4). Write `docs/skills/ezyplatform-wordpress-migration.md` with the two overrides above.

### 2.4 Side finding: official `wordpress` plugin 0.1.4 term mapping (🫙 bytecode)

Mapping note in skill 1700: *"the official plugin uses `term_taxonomy_id` as a term id, which is wrong whenever they differ."* Checked against `wordpress-admin-plugin-0.1.4.jar` (from `released-projects/wordpress/0.1.4/download?platformVersion=1.6.3`):

- `WpPostTermMigrator.doMigrate(WpTermRelationship)` reads `getTermTaxonomyId()` (logged as `"wpTermId"`) and passes it to `WpTermRepository.findById(...)`. **Confirmed:** `wp_term_relationships.term_taxonomy_id` is used as a `wp_terms.term_id` primary key. On sites where these ids diverge (common after deleting or re-creating terms, or with several taxonomies), posts are linked to the wrong terms or to no terms.
- It then finds the ezyarticle term by `AdminTermRepository.findByField("slug", wpTerm.getSlug())`, matching on **slug only, regardless of `term_type`**. A category and a tag that share a slug can be cross-linked.

Add both to `docs/plugins/wordpress.md` as 🫙. They are a concrete reason to prefer skill 1700's own tool over the plugin for non-trivial sites.

### 2.5 Skill 1705: `bo-skill-video-capcut`

**Workflow.** A root `SKILL.md` index routes to 6 sub-skills under `skills/`:

1. `capcut-dung-video-mau`: the orchestrator.
2. `video-nhan-dang-giong-doc`: faster-whisper transcription and retake detection.
3. `video-len-lich-anh`: a schedule of which image shows at which time in the narration.
4. `video-dung-draft-capcut`: builds a CapCut `com.lveditor.draft`. It refuses to run while CapCut is running, and refuses to overwrite without `--overwrite`.
5. `video-lam-anh-infographic`: renders 16:9 infographics with headless Chrome.
6. `video-xuat-ban-youtube`: chapters and thumbnail.

**Dependencies.** Python 3.10+ with `faster-whisper`, `av`, `numpy`, `pillow`, installed **unpinned** into `~/.claude/video-capcut-venv`. The whisper `small` model (~500 MB). The Be Vietnam Pro fonts are downloaded from `github.com/google/fonts/raw/main/...` (an unpinned branch). It also needs Chrome/Edge, optionally ffmpeg, and CapCut desktop (Windows/macOS; Linux lacks the draft step). `common.py`, `words.py`, `example_project.json` and `roles_young_monkeys.json` are duplicated byte-identically across the sub-skills.

**EzyPlatform relevance.** None. It makes no EzyPlatform API calls and has no ezyarticle coupling. It is a Young Monkeys content-marketing tool.

**Packaging hazards if vendored (verified):**

- The ZIP ships its own **`.gitattributes`** (`* text=auto`, `*.ps1/*.bat eol=crlf`, `*.sh eol=lf`) and a **`.gitignore`**. In a scratch git repo with this stack's root rule `skills/upstream/** -text`, the nested file wins. `git ls-files --eol` shows `i/lf w/crlf attr/text eol=crlf` for `cai-dat.ps1` / `cai-dat.bat`. The committed blobs would therefore be **normalized, not "kept as distributed"**, and the vendored tree would differ from the ZIP in the index.
- `cai-dat.ps1` is UTF-8 **with BOM** and CRLF, and `cai-dat.bat` is CRLF. These are the only CRLF/BOM files across the three packages (1699 and 1700 are clean LF/no-BOM).
- The nested `skills/*/SKILL.md` would not be discovered as top-level skills under `.agents/skills/`. Agents only see the index and must follow its instructions.
- The installers write `~/.claude/skills/*` and rename existing skills with the same name to `.bak-<stamp>`.

**Vendor?** **No, by default.** It is off-topic for an EzyPlatform corpus, and the pin would be a 41-file maintenance cost. If the maintainer wants to keep the "all free Skill Library skills are tracked" invariant, see §4.3.

---

## 3. Free non-plugin deliverables: catalog drift only

From `GET https://ezyplatform.com/api/v1/market/items?limit=100` (65 items) and `GET /api/v1/projects/<name>/versions`:

| Deliverable | Corpus says | Marketplace now | Note |
|---|---|---|---|
| `ezyplatform-app` | `0.0.1` (`docs/plugins/README.md`) | **`0.0.2`**, 2026-12-06 14:20 UTC | Release notes: macOS EzyChat with E2EE (device approval, recovery key, security codes), polls, reminders, channel webhooks and panels; deleting infected files found by backup security scans; recent access history. Windows: stays online in EzyChat via the site socket. Not deep-dived. |
| `ezyplatform-backup` | `0.0.5` (`docs/plugins/data-backup.md`, `docs/backup-restore.md`) | `0.0.5`, 2026-12-04 01:49 UTC | No drift. |
| `ezyplatform-scanner` | `0.0.1` (`docs/backup-restore.md`) | `0.0.1` | No drift. |

Out of scope but visible in the same catalog pull, for the coordinator: `ezyerp 0.0.4`, `accounting 0.3.9`, `ecommerce 1.6.2`, `elearning 0.8.7` (all 2026-12-09), and `ezypayment 0.2.6` (2026-12-07).

---

## 4. Recommended doc, pin and sync updates (not applied; this is a research-only cycle)

### 4.1 ezyarticle pin, after §5.1 passes

| File | Change |
|---|---|
| `scripts/plugin-versions.tsv` | `ezyarticle 1.5.8` → `1.5.9` |
| `compose.yaml` | `EZYARTICLE_VERSION: "1.5.9"`; image tag `core:1.6.3-1.5.9-<docker-sha>` |
| `deploy/golden/base-modules.tsv` | `ezyarticle 1.5.9 … cdb3a04cea1b8c261ea4d850b41217359d86779bc9a954f12b6f507f22a56a3a` |
| `deploy/golden/Dockerfile`, `.github/workflows/build-golden-image.yml` | `BASE_CORE_IMAGE` / `CORE_IMAGE` / `EZYARTICLE_VERSION` |
| `tests/test_install_plugins.py`, `tests/test_parity.py` | Fixture versions, where they assert the current pin |
| `docs/plugins/ezyarticle.md` | Version line → 1.5.9. Add a "1.5.9 delta" note: the `fetch_post_by_id` result gains `summary`, with no other change and no migration. Fix the `save-simply` "500s" row (see §6 OQ-A). |

### 4.2 Skill pins: `upstream.lock.json` → `skill_library`

```json
"1700": ["ezyplatform-wordpress-migration", "d04b564e4d0fde232be265fffa9e1e26cdfa28528d608421ff6a5cbd241fc053"],
"1699": ["token-saving-workflow", "f65687dbd6ab7def3d049561b61055fb410e2a2a86e35de701930b312c814dc6"],
```

Then run `python3 scripts/sync-upstream.py --refresh-ezy-skills`. The ZIPs already pass `extract_skill()`. Before committing, check that `token-saving-workflow` does not collide with any AgentKit 3.3.2 skill name. `sync_skills()` raises on a collision, and this cycle could not enumerate AgentKit kits.

### 4.3 Skill 1705 decision for the maintainer

- **Option A (recommended): exclude it.** Leave it out of the lock, and in `skills/README.md` change "11/11 free skills" to "13/14 free skills; `1705` (CapCut video, Marketing, not EzyPlatform) deliberately excluded".
- **Option B: vendor it.** Pin `"1705": ["bo-skill-video-capcut", "a2b9490d2263eb6015aa438f0822da8fcdc76184f3eedaaff8ebfd0441790d19"]` **and** neutralize the nested `.gitattributes`. One way is for `stage_library_skills()` to rename the package's `.gitattributes` / `.gitignore` to `*.upstream`. That needs code and a test, so it is a separate change.

### 4.4 Docs

- `docs/skills/README.md`: catalog → 14 skills. Add rows for 1699, 1700 and 1705 with their status. Update the detection note ("on 2026-12-10 the library held 14; ids 1699/1700/1705 were new").
- New `docs/skills/ezyplatform-wordpress-migration.md` (covering 1699 within it, the way 1679 is covered in the mail-server-check doc), with:
  - the §2.3 identifier cross-check;
  - the catch-all override for `compare_sites.mjs urls`;
  - "do not run `fetch_skills.py`; use pinned copies";
  - SQL-mode caveats.
- `skills/README.md`: add 1699 and 1700 to the routing table. Mark 1699 as Claude Code-specific, and say that for Devin/AgentKit it is the plan → Boards/`ak-plan` pattern.
- `docs/plugins/wordpress.md`: add the §2.4 term-mapping findings (🫙).
- `docs/plugins/README.md`: `ezyplatform-app` → `0.0.2`, with a one-line description of what changed.
- `docs/open-questions.md`: register OQ-A … OQ-E from §6.

---

## 5. Runtime verification checklist (sandbox only, per `docs/verification-playbook.md`)

### 5.1 ezyarticle 1.5.9 upgrade on core 1.6.3

1. Baseline on 1.5.8: run `/management/apis` on both lanes (expect 168 admin ezyarticle routes and 28 web routes with freestyle active). Then record `SELECT COUNT(*)` of the migration-history rows for ezyarticle and a list of `ezyarticle_*` tables (expect 14).
2. Upgrade with the playbook's installer path (`install-plugins.py --only ezyarticle` with a sandbox TSV at 1.5.9, or `cli.sh "install ezyarticle"` + `activate` + restart). Check that the marketplace signature passes.
3. Confirm the same route counts, **zero new migration rows**, the same tables, and no new WARN/ERROR in the admin, web and socket logs. Freestyle `/`, `/posts`, `/posts/{slug}` and `/pages/{slug}` render (not the catch-all; check `<title>` and size).
4. **The one behavior to prove:** with graphql 0.3.3 installed, `GET /graphql/api/v1/schemas/admin/event/by-name` (find the parameter name in the graphql deep-dive or bytecode) for `fetch_post_by_id` lists `summary`. Then invoke the event (a graphql JavaScript fetcher calling `handleEvent("fetch_post_by_id", {postId})`, or a socket client) on a post with a non-empty summary, and confirm that the result has `summary`.
5. Rollback to 1.5.8 and confirm that the system starts cleanly (no schema to undo).

### 5.2 Skill 1700 behaviors, on a disposable sandbox + sample WordPress dump

6. API mode, `--limit 10`. Check that `posts/add` with `metadata:{wpPostId}` persists the meta, and that the web `comments/add` returns `403 {"postComment":"mustAuthenticate"}` while `ezyarticle_must_authenticate_to_comment` is on.
7. SQL mode, after a backup. Check that the three index appenders (start/restart) make `/?s=<word>` find imported posts. Check whether personalized feeds and `ezyarticle_tagged_system_data_index` pick the posts up (OQ-C).
8. Reproduce the `compare_sites.mjs urls` false pass: put one kept-path URL with no backing page in `url-map.json`, and observe `ok:true` on the catch-all 200.
9. The official `wordpress` plugin 0.1.4 with a dump where `term_taxonomy_id ≠ term_id`: observe the wrong or missing post-term links (confirms §2.4 at runtime).

### 5.3 Skill 1699 (no EzyPlatform runtime)

10. Run `run_tasks.py` with `--claude` pointed at a stub script that returns `{"total_cost_usd":…}`. Confirm the state transitions `[ ]→[~]→[x]/[!]`, the stop on `[!]`, and the `--max-cost` overshoot by one task.

---

## 6. Open questions to register

| id | Question | Cheapest path |
|---|---|---|
| OQ-A | Does `POST /ezyarticle/api/v1/posts/save-simply` work on 1.5.8/1.5.9? `docs/plugins/ezyarticle.md` says it 500s; `docs/skills/ezyplatform-landing-page.md` verified it works. | A single sandbox call with the landing-page `build_body()` shape. Then correct whichever doc is wrong. |
| OQ-B | Socket lane: is the SDK `GetPostByIdEventHandler` registered on socket (no socket subclass exists), and is the `fetch_post_by_id` result reachable from socket consumers? | Socket-lane `EventHandlerManager` listing / log, or a socket client call. |
| OQ-C | After skill 1700's SQL-mode import, which ezyarticle appenders besides the three index ones must run (personalized feed refill, tagged-system-data index), and do `ezy_links` rows suffice for menus and sitemaps? | §5.2 step 7. |
| OQ-D | Does `token-saving-workflow` collide with an AgentKit 3.3.2 skill name in `sync_skills()`? | `sync-upstream.py` with AgentKit available. |
| OQ-E | Should the stack's "track every free Skill Library skill" policy have an explicit relevance exclusion (1705)? | Maintainer decision (§4.3). |

---

## 7. Reproduction (public endpoints only; send a `User-Agent`)

```bash
UA="Mozilla/5.0 research"
curl -A "$UA" "https://ezyplatform.com/api/v1/skill-library/skills?limit=100"
for id in 1699 1700 1705; do curl -A "$UA" -o skill-$id.zip "https://ezyplatform.com/api/v1/skill-library/skills/$id/package"; done
for v in 1.5.8 1.5.9; do curl -LA "$UA" -o ezyarticle-$v.zip "https://ezyplatform.com/api/v1/released-projects/ezyarticle/$v/download?platformVersion=1.6.3"; done
curl -A "$UA" "https://ezyplatform.com/api/v1/projects/ezyarticle/versions"        # official release notes
curl -A "$UA" "https://ezyplatform.com/api/v1/market/items?limit=100"              # catalog drift (limit>100 → {"pageSize":"invalid"})
# per-entry SHA-256 diff of both bundles and of each jar's entries, then:
javap -c -p -cp <extracted-sdk> org.youngmonkeys.ezyarticle.sdk.event.GetPostByIdEventHandler
```

Gotcha found in this cycle: `market/items?limit=200` returns `{"pageSize":"invalid"}`. Keep `limit≤100`; the catalog is 65 items, so one page is enough today.
