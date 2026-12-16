# Choosing an EzyPlatform skill

This repository tracks all **37 upstream Ezy skills** in [`skills/upstream/`](upstream/) as pinned in [`upstream.lock.json`](../upstream.lock.json): **17/19** free skills in the Young Monkeys [EzyPlatform Skill Library](https://ezyplatform.com/ezyai/skill-library?lang=vi) (ZIP and SHA-256; the CapCut video bundle `1705` is deliberately excluded as non-EzyPlatform marketing tooling, and the learning harness `1734` is deliberately excluded as opt-in isolated-environment tooling — see [`docs/skills/ezyplatform-learn.md`](../docs/skills/ezyplatform-learn.md)) and **20/20** skills from [CPPAI Agents Plugins](https://github.com/cppai-vn/agents-plugins/tree/3ec632b24e3ae2883f5698b2830b1a6e01cb1147/ezyplatform/skills) (pinned commit, plugin 0.7.0). `ezy-shared` contains shared Python code but no `SKILL.md`, so it is not counted as a skill.

> **Upstream drift verified 2026-12-04:** CPPAI `agents-plugins` 0.7.0 added eight portable `ezy-*` adaptations of the official Young Monkeys skills: `ezy-install`, `ezy-reset-admin-password`, `ezy-login`, `ezy-mail-server-check`, `ezy-vps`, `ezy-landing-page`, `ezy-vibe-game`, and `ezy-publish-skill`. Most helper scripts are byte-identical to their `ezyplatform-*` counterparts; the meaningful adaptation is portable `${CLAUDE_SKILL_DIR}`/sibling-skill wiring. `ezy-new check` also now validates every configured environment, skips unconfigured non-default placeholders, honors `EZY_ENV`, and reports inactive EzyArticle responses without failing the whole check.

## Sync and locate skills

If `.agents/skills/` is missing in a **workspace that uses only Ezy**, run the following from the core repository:

```bash
python3 scripts/sync-upstream.py --skip-agentkit
find .agents/skills -mindepth 2 -maxdepth 2 -name SKILL.md | sort
```

The current lock produces `37 skills in .agents/skills` without AgentKit. With both licensed AgentKit kits at 3.4.0, full sync is expected to produce `185 skills in .agents/skills` (37 Ezy + 148 deduplicated AgentKit skills); the 3.4.0 AgentKit half was verified at 183 before adding skills 1730/1733. If the workspace uses AgentKit, follow the [stack README](../README.md#cli-plugins-and-skills-for-agents) rather than running `--skip-agentkit`: sync rebuilds the skill directory, and that option leaves out the `ak-*` skills. The tables below link to the copies tracked in Git. When using a coding agent, read the corresponding copy under `.agents/skills/` and its references rather than loading both copies.

To update the snapshots tracked in Git, run `python3 scripts/sync-upstream.py --refresh-ezy-skills` from the core repository. This regenerates only `skills/upstream/` from the pinned sources. It does not install AgentKit or replace `.agents/skills/`. CPPAI files are read directly from Git, independent of checkout line endings. Review the diff before committing; do not hand-edit the snapshots.

The CPPAI source uses the [MIT license (© 2026 CPPAI Co.,LTD)](upstream/LICENSE-CPPAI); retain the notice when redistributing it. The Young Monkeys packages are kept as distributed in their ZIPs. No separate license file was found in those ZIPs, so do not apply the CPPAI MIT license to them.

## Choose between duplicated `ezy-*` and `ezyplatform-*` skills

CPPAI 0.7.0 intentionally duplicates eight Young Monkeys workflows under shorter names. Use this routing rule:

1. **Default to the CPPAI `ezy-*` copy** when the task is part of the integrated CPPAI workflow (`ezy-guide` → `ezy-new`/`ezy-sync`/`ezy-develop`), because those copies are wired as siblings and use portable `${CLAUDE_SKILL_DIR}` paths.
2. **Use the Young Monkeys `ezyplatform-*` copy** when you need the canonical upstream package exactly as published in the Skill Library, when comparing upstream behavior, or when a document explicitly names that skill.
3. Do not load both copies for the same task. They teach the same operational workflow; picking both duplicates instructions without adding evidence.

The duplicated pairs are:

| CPPAI portable skill | Young Monkeys canonical skill | Use it to |
|---|---|---|
| [`ezy-install`](upstream/ezy-install/SKILL.md) | [`ezyplatform-install`](upstream/ezyplatform-install/SKILL.md) | Install/start/stop/check/remove local EzyPlatform, native or Docker |
| [`ezy-reset-admin-password`](upstream/ezy-reset-admin-password/SKILL.md) | [`ezyplatform-reset-admin-password`](upstream/ezyplatform-reset-admin-password/SKILL.md) | Reset a forgotten admin password directly in the database after owner approval |
| [`ezy-login`](upstream/ezy-login/SKILL.md) | [`ezyplatform-ezylogin-cli-login`](upstream/ezyplatform-ezylogin-cli-login/SKILL.md) | Sign in through EzyLogin CLI browser approval without copying a password into chat |
| [`ezy-mail-server-check`](upstream/ezy-mail-server-check/SKILL.md) | [`ezyplatform-mail-server-check`](upstream/ezyplatform-mail-server-check/SKILL.md) | Verify Mail Server DNS, ports, queue, DKIM, outbound and inbound mail |
| [`ezy-vps`](upstream/ezy-vps/SKILL.md) | [`ezyplatform-vps`](upstream/ezyplatform-vps/SKILL.md) | Operate/build an EzyPlatform site directly on an Ubuntu VPS over SSH |
| [`ezy-landing-page`](upstream/ezy-landing-page/SKILL.md) | [`ezyplatform-landing-page`](upstream/ezyplatform-landing-page/SKILL.md) | Build a standalone landing page from a guided interview |
| [`ezy-vibe-game`](upstream/ezy-vibe-game/SKILL.md) | [`ezyplatform-vibe-game`](upstream/ezyplatform-vibe-game/SKILL.md) | Build a game on EzyPlatform plus the Vibe Game client engine |
| [`ezy-publish-skill`](upstream/ezy-publish-skill/SKILL.md) | [`ezyplatform-publish-skill`](upstream/ezyplatform-publish-skill/SKILL.md) | Package and publish an AI skill to the Skill Library |

## Reference: the base CPPAI skills

| Skill | Use it to | Do not use it to | Related skills |
| --- | --- | --- | --- |
| [`ezy-guide`](upstream/ezy-guide/SKILL.md) | Classify a request, find the project, check roles, and pick a workflow. | Make changes or release anything; this skill only guides the choice. | `ezy-new`, `ezy-sync`, `ezy-develop` |
| [`ezy-new`](upstream/ezy-new/SKILL.md) | Create an EzyArticle content directory or configure connections when `environment.json` is missing or tokens are invalid. | Create a Maven project or Java plugin. | `ezy-sync`, `ezy-develop` |
| [`ezy-sync`](upstream/ezy-sync/SKILL.md) | Compare or pull pages and fragments from the server before editing. This is read-only on the server. | Push changes to the server or build Java code. | `ezy-author`, `ezy-publish` |
| [`ezy-author`](upstream/ezy-author/SKILL.md) | Edit HTML, Thymeleaf, CSS, and JavaScript, or author pages, fragments, and translations in EzyArticle. | Write a Java theme with new controllers or APIs, or manage plugin message bundles. | `ezy-sync`, `ezy-media`, `ezy-verify` |
| [`ezy-media`](upstream/ezy-media/SKILL.md) | Find, upload, or replace media, or manage its public or private visibility. | Package static assets in a JAR or make private files public to bypass permission checks. | `ezy-author`, `ezy-verify` |
| [`ezy-i18n`](upstream/ezy-i18n/SKILL.md) | Compare and sync EzySupport interface keys by language for Admin or Web. | Translate page content or edit `messages*.properties` in plugin source. | `ezy-author`, `ezy-verify`, `ezy-develop` |
| [`ezy-mail`](upstream/ezy-mail/SKILL.md) | Check mail delivery health, review the Contact Us flow, or manage EzyMail templates. | Publish content, install a new SMTP system, or send real email without approval. | `ezy-media`, `ezy-verify` |
| [`ezy-verify`](upstream/ezy-verify/SKILL.md) | Preview pages or fragments locally and verify site content after changes. | Replace Java tests, API authorization tests, or migration checks. | `ezy-author`, `ezy-publish` |
| [`ezy-publish`](upstream/ezy-publish/SKILL.md) | Plan, back up, and push EzyArticle content, or move it to Trash or restore it. | Submit a plugin or theme ZIP, or publish an AI skill. | `ezy-sync`, `ezy-verify`, `ezy-market-submit` |
| [`ezy-develop`](upstream/ezy-develop/SKILL.md) | Use `ezy dev` to prepare the native SDK and scaffold, build, or export a plugin, theme, or Socket module. Use it for Admin pages and Java APIs. | Only edit content pages or adjust shared Admin CSS. | `ezyplatform-develop`, `ezy-install`, [plugin creation skill](ezy-build-plugin/SKILL.md) |
| [`ezy-admin-customize`](upstream/ezy-admin-customize/SKILL.md) | Customize a running Admin through EzySupport, such as its logo, CSS, layout, or buttons. | Add menus, controllers, views, or business permissions to a new plugin. | `ezyplatform-admin-customize`, `ezy-develop` |
| [`ezy-market-submit`](upstream/ezy-market-submit/SKILL.md) | Use `ezy market` to submit packaged plugins or themes, track review, and release approved versions. | Install an internal ZIP, publish EzyArticle content, or publish an AI skill. | `ezy-develop`, `ezyplatform-market-submit` |

## Reference: the Young Monkeys-only skills

| Skill | Use it to | Do not use it to | Related skills |
| --- | --- | --- | --- |
| [`ezyplatform-develop`](upstream/ezyplatform-develop/SKILL.md) | Follow the Young Monkeys workflow to set up the JDK, Maven, and SDK and develop and export a theme or plugin from source. | Follow the equivalent `ezy-develop` workflow or edit content only. | `ezy-develop`, `ezyplatform-install`, `ezyplatform-market-submit` |
| [`ezyplatform-admin-customize`](upstream/ezyplatform-admin-customize/SKILL.md) | Follow the Young Monkeys workflow to change Admin appearance or behavior through EzySupport without creating a Java module. | Add a business screen, route, or plugin-specific permission. | `ezy-admin-customize`, `ezyplatform-develop` |
| [`ezyplatform-market-submit`](upstream/ezyplatform-market-submit/SKILL.md) | Follow the Young Monkeys workflow to submit plugin or theme ZIPs and manage Marketplace releases. | Deploy to a sandbox or publish an AI skill. | `ezy-market-submit`, `ezyplatform-develop` |
| [`token-saving-workflow`](upstream/token-saving-workflow/SKILL.md) | Study the official one-task-per-fresh-session task-queue pattern. In Devin/AgentKit, map the pattern to Devin Boards or `ak-plan` rather than running the Claude Code runner. | Run `scripts/run_tasks.py` as-is in Devin; it hard-codes Claude Code and headless `acceptEdits`. | `ezyplatform-wordpress-migration` |
| [`ezyplatform-wordpress-migration`](upstream/ezyplatform-wordpress-migration/SKILL.md) | Plan a WordPress → EzyPlatform migration with inventory, mapping, idempotent import, UI rebuild, comparison, and cutover. | Trust its URL checker or unpinned helper downloads blindly; use the stack overrides in [`docs/skills/ezyplatform-wordpress-migration.md`](../docs/skills/ezyplatform-wordpress-migration.md). | `token-saving-workflow`, `ezyplatform-ezylogin-cli-login`, `ezyplatform-install`, `ezyplatform-develop` |
| [`ezyplatform-marketplace-docs`](upstream/ezyplatform-marketplace-docs/SKILL.md) | Pull, write, preview, and publish marketplace documentation/description metadata for a plugin or theme the user owns. | Publish marketplace edits without explicit owner approval; the workflow is pinned but not runtime-reviewed. | `ezyplatform-market-submit`, `ezyplatform-ezylogin-cli-login` |
| [`ezyplatform-consulting-demo`](upstream/ezyplatform-consulting-demo/SKILL.md) | Turn consulting/client requirements into controlled EzyPlatform demos with requirement ledger, plugin mapping, backups, rollback notes, and reports. | Point it at client production or treat page-app simulations as real backend behavior; use demo sites only and verify writes. | `ezyplatform-vps`, `ezyplatform-develop`, `token-saving-workflow` |
| [`ezyplatform-mail-server-setup`](upstream/ezyplatform-mail-server-setup/SKILL.md) | Set up the Mail Server plugin end to end on a live site: domain choice, certificate/socket TLS, ports, hostname, DKIM/mailboxes, ezymail SMTP, and DNS handoff. | Run it without owner approval, on a domain already hosted elsewhere, or as proof that live certificate/DNS/mail flow works; it is pinned artifact evidence only. | `ezyplatform-ezylogin-cli-login`, `ezyplatform-mail-server-check` |
| [`ezyplatform-operator`](upstream/ezyplatform-operator/SKILL.md) | Operate a live site through the EzyLogin CLI token: discover, feature mapping, market search, local setup/decompile, and supervised API writes — under the safe profile in [`docs/skills/ezyplatform-operator.md`](../docs/skills/ezyplatform-operator.md). | Run unattended write automation, follow redirecting base URLs, or skip `--admin` on non-`admin.` hosts; the trial-verified redirect bearer-token leak and documentation-only write safety govern every use. | `ezyplatform-ezylogin-cli-login` |

## Choose a workflow

1. **Creating a Java plugin, Java theme, or Socket module?** Start with the [stack plugin build skill](ezy-build-plugin/SKILL.md), which documents the `scripts/ezy-plugin.py` scaffold helper. If you need a native runtime, read `ezy-install` or `ezyplatform-install`; then choose either `ezy-develop` (stack CLI) or `ezyplatform-develop` (Young Monkeys scripts) for development. Use only the modules you need. `ezy new` creates content projects, not Java modules.
2. **Adding an Admin page, Web API, or migration to an existing plugin?** Follow the Java development skill without scaffolding again. For an Admin page, add a menu, controller, view, and permissions. For an API, enforce authentication and resource scoping on the server. For a migration, add new SQL to the Admin module and test fresh installs and upgrades with data. See the [Admin, database, and API guides](../docs/research/ezyplatform-guide-inventory.md) and the [runtime plugin test notes](../docs/plugins/test-report.md#dependency-order-notes). Enabling several plugins at once caused missing tables when Admin and Web started in parallel; HTTP 200 does not prove the migrations ran. For changes limited to the shared Admin logo or CSS, use a `*-admin-customize` skill.
3. **Editing an existing site's interface or content?** If no content project exists, start with `ezy-new`. Then use `ezy-sync` → `ezy-author` → `ezy-media`, `ezy-i18n`, or `ezy-mail` as needed → preview with `ezy-verify` → obtain user approval → `ezy-publish` → verify again on the site with `ezy-verify`. For a standalone landing page, start with `ezy-landing-page` or `ezyplatform-landing-page` and keep the page in draft until publication.
4. **Deploying or releasing?** To test an internal plugin, build and package it in the native environment, install your ZIP in Docker dev, then check activation, Admin and Web, logs, permissions, and migrations using the [plugin creation skill](ezy-build-plugin/SKILL.md). For public distribution, use `ezy-market-submit` or `ezyplatform-market-submit` for a plugin or theme, `ezy-publish-skill` or `ezyplatform-publish-skill` for an AI skill, and `ezy-publish` for site content. Obtain separate approval before writes and keep credentials out of Git.
5. **Researching or verifying what the platform really does, or deep-diving a plugin?** Use the corpus-authored [`ezy-research`](ezy-research/SKILL.md) skill. It orients you in this repository, enforces the evidence discipline (verification statuses, the catch-all trap, never trusting a bare 200), the open-questions never-guess registry, and the concrete deep-dive loop for understanding a new or existing plugin — all on top of the official skills, not in place of them. Use it whenever you are answering "what does X actually do", verifying a behavior on the sandbox, deep-diving a plugin, or extending this corpus.
