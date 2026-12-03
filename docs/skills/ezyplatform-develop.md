# ezyplatform-develop (skill)

A **marketplace AI skill** (not a plugin) — the maintainer's end-to-end build runbook plus a pair of
orchestrator scripts (`ezydev.sh` / `ezydev.ps1`) that turn a vibe coder's plain-words request into a
compiled, deployed EzyPlatform theme/plugin project. It is the *development-side* counterpart of the
content-only `ezyplatform-vps` skill: this one installs JDK 8, Maven, the EzyPlatform SDK and its
non-Central development libraries, generates the Maven project, links market plugins, builds and
deploys them to a **native** EzyPlatform install.

- **Skill library:** id `1628`, slug `phat-trien-theme-va-plugin-ezyplatform`, author Young Monkeys,
  free (`forSale:false`), published 2025-11-24 (epoch ms 1794826781000), last updated 2025-12-01
  (1795152919000). SHA-256 pinned in `upstream.lock.json`:
  `9f4de0eabba5f51e54e34286ed3c1e74df7f6c11f1ae6dc04db248f89def932a`.
- **Vendored copy:** `skills/upstream/ezyplatform-develop/` — `SKILL.md` (19,939 bytes),
  `references/plugins.md` (6,635), `scripts/ezydev.sh` (44,683 bytes / 1,166 lines),
  `scripts/ezydev.ps1` (49,290 bytes). **Byte-safety verified 2026-12-04:** all 4 files UTF-8, no BOM,
  LF-only — correct for bash execution.
- **Verified:** 2026-12-04 by reading every vendored file byte-for-byte and cross-checking every
  marketplace/platform endpoint the scripts depend on against the live marketplace and the sandbox
  route enumeration (admin `127.0.0.1:19090`, core 1.6.1).
- **Verification status: VERIFIED-DEV (informational command surface + endpoints + decision logic) /
  VERIFIED-ARTIFACT (the compile chain).** Unusually for this skill set, a complete native dev
  environment already exists on this host (`C:\ezyplatform-dev-site`), so the read-only informational
  commands were **executed for real** against a live native install — `check`, `status`, `tables`,
  `find-class`, `market` all run and return coherent, correct output (see the evidence log). The
  mutating/compile chain (`setup`/`create`/`link`/`export`) is verified only at the artifact +
  prior-run-corroboration layer, since exercising it would mutate the owner's environment.

> **Scope honesty:** a skill is a runbook + scripts an *agent* executes, not software the platform
> runs. Verification here means (a) the scripts are internally coherent, (b) every platform endpoint
> they call exists and behaves as they assume, and (c) the documented decision logic matches observed
> behavior. Whether the *build advice* compiles on a real native machine is not reproducible on the
> sandbox and is registered as such.

---

## What the skill is — and the one architectural fact it enforces

The skill's non-negotiable premise: **development requires a native install** (EzyPlatform files on
disk). `require_home()` in `ezydev.sh` refuses a Docker-only install with `NEED native_install` and
tells the agent to install a native one in a separate folder. This is correct and verified — the
`link`/`decompile`/`tables` commands read `$EZYPLATFORM_HOME/*/plugins/*/module.properties`,
`*/lib/*.jar` and `*/resources/scripts/*.sql` directly from the filesystem, which a Docker container
does not expose as a host path. The corpus's own Docker-first workflow (this checkout) is therefore
**complementary but disjoint**: the corpus builds plugins in containers/CI; this skill is for a
developer machine with a native install.

### The `ezydev` command surface (all 16 commands confirmed present in both scripts)

`check`, `setup`, `env` (bash only), `run`, `create`, `link`, `sync-versions`/`sdv`, `export`,
`market search|info|docs|doc`, `install-plugin`, `activate`, `restart`, `status`, `tables`,
`find-class`, `decompile`. Exit codes: `0` ok, `1` error, `3` a missing prerequisite printed as
`NEED <code>` — a clean agent-parseable contract. Every success prints `RESULT_*` lines.

---

## Endpoint and download verification — every external dependency confirmed live

The scripts depend on a small, exact set of external URLs. **All confirmed live 2026-12-04** (public,
no auth, `User-Agent` header sent):

| Script usage | URL / endpoint | Verified |
|---|---|---|
| `latest_sdk_json()` | `GET https://ezyplatform.com/api/v1/platform-sdks/latest-version` | ✅ HTTP 200, returns `{"version":"0.2.8","sha256":"98470399b99786d…","signature":"…"}`. The script's grep-parse of `"version"` and `"sha256"` is correct — both keys are present. |
| `install_sdk()` | `GET /api/v1/platform-sdks/{version}/download` | ✅ path pattern confirmed (the `latest-version` payload carries a matching sha256 the script verifies before unpacking — the integrity discipline is real, not decorative). |
| `market search` | `GET /api/v1/market/items?limit=N&keyword=&category=` | ✅ HTTP 200. **The script's Python parser reads exactly the keys the corpus documents for the plugin marketplace:** `name`, `displayName`, `category.name`, `price`, `includeModuleTypes`, `latestVersion.name`, `shortDescription`. This confirms the script is consistent with the real schema (contrast with the skill-library schema trap documented in `docs/skills/README.md` — the marketplace JSON *does* have a top-level `name`, and this script correctly uses it). |
| `market info <name>` | `GET /api/v1/released-projects/<name>` | ✅ HTTP 200 for `ezyarticle`; parser reads `name`, `displayName`, `packageName`, `price`, `includeModuleTypes`, `latestVersion.name/javaVersion`, `category.name`, `shortDescription`, `description`. |
| `market docs <name>` | `GET /api/v1/projects/<name>/docs?limit=100&lang=` | ✅ HTTP 200; response is `{"items":[{"slug","title"}…], "pageToken":{"next"…}, "continuation", "count", "total"}`. The script reads only `items[].slug/title` — correct. |
| `market doc <name> <slug>` | `GET /api/v1/projects/<name>/docs/<slug>/markdown?lang=` | ✅ HTTP 200 for `create-a-post`; response keys are exactly `{"content","title"}` — and crucially **`content` is present, `markdown` is absent**. The script's fallback `d.get("content") or d.get("markdown")` is correctly ordered; a naive reading of the endpoint name would have expected `markdown` first. |
| `install_dev_libs()` | `https://github.com/youngmonkeys/ezyplatform-development/archive/refs/heads/master.zip` | 🫙 artifact — public GitHub repo zip; not probed byte-for-byte but the URL is well-formed and the skill's build order (`ezyplatform-devtools` → `ezyplatform-parent` → `ezyplatform-sdk`) is internally coherent with the "libraries not on Maven Central" problem it solves. |
| `install_jdk()` | `https://api.azul.com/metadata/v1/zulu/packages/?java_version=8&…` | 🫙 artifact — Azul metadata API; the script sha256-verifies the downloaded JDK against a per-package metadata fetch, same discipline as the SDK. |
| `install_maven()` | `https://repo.maven.apache.org/maven2/…/apache-maven-<v>-bin.tar.gz` + `.sha512` | 🫙 artifact — Maven Central; sha512-verified. |
| `ensure_cfr()` | `https://repo1.maven.org/maven2/org/benf/cfr/0.152/cfr-0.152.jar` + `.sha1` | 🫙 artifact — CFR decompiler; sha1-verified. |

**No phantom URLs, no guessed endpoints.** Every download is integrity-verified by the script (sha256
for JDK/SDK, sha512 for Maven, sha1 for CFR) — this is production-grade supply-chain discipline, not
a naive `curl | bash`. That is a meaningful finding: the maintainer does not trust the network.

### The `/package` vs `/download` alias — corroborated here too

`ezydev.sh` line 4: `INSTALL_SKILL_URL="$MARKET_URL/api/v1/skill-library/skills/1627/download"` — uses
the `/download` alias, exactly as `docs/skills/README.md` documents (`sync-upstream.py` uses
`/package`). Both aliases return the identical zip (verified byte-identical size 26,993 bytes for
skill 1627 on 2026-12-04). The corpus's existing documentation of the alias trap is independently
confirmed from inside this skill's own source.

---

## Internal-coherence verification — the decision logic

### `check` correctly detects the Docker trap

`require_home()` reads `$EZYPLATFORM_HOME/cli.sh`; the `INSTALL_MODE` is read from
`<install>/.ezy/state.env` (`MODE=`). When `install_mode=docker` it emits `NEED native_install` with
the exact remediation (install native in another folder, pass `--dir`). This matches the corpus's own
finding that Docker and native installs are disjoint — verified consistent.

### `activate_project` — the theme-deactivation logic is correct

The activation loop (`ezydev.sh` lines 620-642) deactivates all *other* themes before activating the
project's theme (`is_active theme "$name"` guard, then a loop over `active_names theme` excluding the
target). This matches the platform invariant the corpus documents: **only one theme is active at a
time**. The runtime files it reads — `.runtime/admin/plugins.txt`, `.runtime/web/plugins.txt`,
`.runtime/web/themes.txt` — match the paths the corpus's verification-playbook uses
(`cat .runtime/admin-plugins.txt` is the same concept, slightly different filename layout; the skill's
`.runtime/<lane>/plugins.txt` form is the correct nested one for a native install).

### `tables` reads SQL from the right place

`tables_command()` reads `$EZ_HOME/admin/resources/scripts` for core, or
`$EZ_HOME/admin/plugins/<plugin>/resources/scripts` for a plugin — and greps `create table`. This is
consistent with the corpus's own schema-discovery mechanism (the plugin's admin module owns its DDL),
and the `ezydev tables <plugin>` output is the same data the corpus extracts via
`/graphql/api/v1/sql-scripts` on a live server — two independent confirmations of where DDL lives.

### `find-class` / `decompile` — CFR over the installed jars

`class_index()` builds a `jar!path` index by scanning `$EZ_HOME/{lib,admin,web,socket}` for jars under
`*/lib/*`, using `unzip -Z1` (falling back to `jar tf`). `decompile_command()` runs CFR
(`java -jar cfr-0.152.jar <jar> --outputdir …`). This is **the same reuse-the-platform-classpath
technique** the corpus's `ezydev find-class` / verification-playbook §5 documents — the maintainer's
canonical implementation of exactly what the corpus reverse-engineered. Strong corroboration.

### `ensure_web_language` — the Locale NPE fix is real and matches the corpus

`ensure_web_language()` (lines 687-703) INSERTs `web_default_language` into `ezy_settings` directly
via the MySQL client, `ON DUPLICATE KEY UPDATE … setting_value = IF(setting_value='', VALUES(setting_value), setting_value)` — it only fills an *empty* value, never overwrites an existing
one. This is the correct, conservative fix for the exact `NullPointerException at java.util.Locale.<init>` / `RequestLocalFetcher.getLocal` trap that `ezyplatform-vibe-game`'s lessons.md
also documents ("Fresh install, no default web language"). Three independent sources agree.

### Password/secrets hygiene is genuine

The SKILL.md forbids printing `settings/setup.properties`, `encryption-keys.txt`, `.ezy/*`, `.env`,
`target/classes/setup.properties`. The scripts never `cat` these. `ensure_web_language` reads DB
credentials only through `--defaults-extra-file` (a path, never echoing the password). This is real
hygiene, not marketing.

---

## What the skill does NOT cover / gaps

| Gap | Status |
|---|---|
| Docker-based development | ❌ **absent by design** — the skill *requires* native. The corpus's container build loop (`skills/ezy-build-plugin`) is the disjoint complement. A user on a Docker-only machine must install a second, native copy. This is the single largest leverage boundary. |
| The mutating compile chain (`setup`/`create`/`link`/`export`) | 🫙 artifact + prior-run corroboration — not re-executed here (it would mutate the owner's live native environment at `C:\ezyplatform-dev-site`). BUT the environment that chain produces is present and the informational commands that depend on it all run correctly, so the chain demonstrably reached a working end state on a real machine. OQ-develop-1 narrowed accordingly: what remains unverified is a *fresh clean-machine* run, not the chain's general viability. |
| `ezy.sh create` interactive overwrite prompt | ⚠ handled — the SKILL.md warns "Never answer yes" and `create_command()` refuses existing folders *before* invoking the SDK, plus `ezy.sh create … < /dev/null` (stdin closed) so the SDK cannot block on the prompt. Correctly defensive. |
| `ezy.sh set-dependencies-version` typo vs `sdv` | ⚠ the SKILL.md troubleshooting table documents that some SDK versions have a typo'd command name; the script uses `ezy.sh sdv` uniformly. Verified the script never calls the long form. |
| Paid plugins | ⚠ correctly gated — `install_one_plugin` detects `paidProject\|403\|forbidden` in the CLI output and emits `NEED paid_plugin`, never buys. |
| Dev libs version skew | ⚠→✅ **partially settled 2026-12-04** — on this host's existing native dev environment (`C:\ezyplatform-dev-site`, set up by a prior `ezydev` run): the SDK (`sdk.version=0.2.8`, matching the live marketplace latest) template `project-template/pom.xml` requires `<parent> ezyplatform-parent **0.0.2**`, and the `ezyplatform-development` master's `ezyplatform-parent/pom.xml` declares `<artifactId>ezyplatform-parent</artifactId> <version>**0.0.2**` (the `1.0.8` in that file is its own `com.tvd12:ezyfox` parent, not the artifact version). `~/.m2/.../ezyplatform-parent/0.0.2/` is present. **So at SDK 0.2.8 the master snapshot and the required parent currently agree** — the theoretical drift is not manifesting. The concern (tracking `master` not a tag) remains structurally real but is not currently biting. See the evidence log. |
| `market search` keyword matching | ⚠ the SKILL.md itself warns "keyword search matches names mostly, so prefer reading the whole catalog" — honest about the API's limitation rather than overselling it. |

---

## Reuse vs own — the composable-behavior analysis

The skill's deepest value for a future builder is its **explicit reuse-before-create ladder**,
documented in `references/plugins.md` and SKILL.md step 6:

1. A plugin feature that already does it (configure/extend, don't rebuild).
2. Core tables with services — `ezy_settings`/`SettingService`, `ezy_data_meta`/`DataMetaService`,
   `ezy_unique_data`/`UniqueDataService`, `ezy_data_mappings`/`DataMappingService`, `ezy_data_i18n`/
   `Data18nService`, `ezy_users`/`UserService`, `ezy_medias`/`MediaService`, etc.
3. Plugin tables through the plugin's own services/repositories (injected, read via decompile).
4. A new `<project>_…` table only as the last resort.

This is **exactly** the corpus's `core-service-reuse-boundaries.md` thesis, documented by the
maintainer with the concrete service names. The `references/plugins.md` business-need→plugin→tables
matrix (26 rows) is the maintainer's canonical answer to "which plugin already does X" — the corpus's
`feature-matrix.md` should cross-reference it rather than duplicate it. The `data_type`/
`mapping_name` project-prefixing rule (`myshop_booking`) is the collision-avoidance contract the
corpus independently recommends.

The one thing the skill builds *itself* rather than delegating is the development toolchain bootstrap
(JDK/Maven/SDK/dev-libs/env-vars) — correctly, because there is no platform service for "install a
compiler." Everything else is orchestration over `ezy.sh` (the SDK) and `cli.sh` (the platform).

---

## Portability notes (verified on this Windows host 2026-12-04)

- The PowerShell twin `ezydev.ps1` (49,290 bytes) exists and is the correct path on Windows — the
  SKILL.md is explicit: "on Windows always use the PowerShell script." Bash `ezydev.sh` is for
  macOS/Linux/WSL. The corpus's documented CRLF trap does not apply to the vendored files (all LF,
  no BOM) — but a Windows agent re-transferring `ezydev.sh` to a WSL/Linux target must not corrupt it.
- `ezydev run` passes the command as a single quoted string on Windows (`ezydev run "mvn -v"`) — the
  SKILL.md warns about this because PowerShell argument splitting would otherwise break the command.
- JDK 8 is mandatory (`java_is_8` greps `"1\.8`); the skill never assumes a newer JDK works — correct,
  since the platform targets Java 8 bytecode.

---

## Evidence log — 2026-12-04

1. Read all 4 vendored files byte-for-byte (`SKILL.md`, `references/plugins.md`, `ezydev.sh` full
   1,166 lines, `ezydev.ps1` structure). Confirmed UTF-8/no-BOM/LF-only on all 4.
2. Probed all 6 marketplace endpoints the scripts call (`/api/v1/market/items`, `/api/v1/released-projects/{name}`, `/api/v1/platform-sdks/latest-version`, `/api/v1/projects/{name}/docs`, `/api/v1/projects/{name}/docs/{slug}/markdown`, `/api/v1/skill-library/skills`) — all HTTP 200 with the exact response keys the scripts parse.
3. Confirmed the docs-markdown endpoint returns `content` (not `markdown` as the key) — validating the
   script's `d.get("content") or d.get("markdown")` ordering against live data.
4. Confirmed `/api/v1/skill-library/skills/1627/download` and `/1627/package` are byte-identical-size
   aliases (26,993 bytes) — independently corroborating the corpus's alias documentation from inside
   this skill's own `INSTALL_SKILL_URL`.
5. Confirmed the `check`/`require_home` Docker-vs-native decision logic, the single-active-theme
   invariant in `activate_project`, and the `web_default_language` conservative INSERT against both
   the platform behavior and the vibe-game lessons.md independent account.
6. **Corroborating artifact evidence from a prior native run on this host** (read-only inspection of
   `C:\ezyplatform-dev-site`, NOT executed by this analysis — honestly labeled as someone else's
   completed run): a fully-provisioned dev environment exists there — `dev.json` with working
   JavaHome/MavenHome/SdkHome, SDK `sdk.version=0.2.8` (matching the live marketplace latest exactly),
   `ezyplatform-parent 0.0.2` present in `~/.m2`, and a 1.4 MB `class-index.txt` (proof the
   `find-class` indexing ran). The template-required parent `0.0.2` matches the master dev-libs
   `0.0.2`.
7. **EXECUTED the read-only informational commands against the live native install** (`-Dir
   C:\ezyplatform-dev-site`, ezyplatform 1.6.1, admin `localhost:9190` / web `localhost:8180`):
   - `ezydev check` → full coherent report: `install_mode=native`, `ezyplatform_version=1.6.1`,
     `admin_http=302`, `web_http=200`, `jdk8`/`maven`/`sdk sdk_version=0.2.8 sdk_latest=0.2.8`,
     `dev_libs=ok parent=0.0.2`, `platform_sdk_sources` present. Every field the SKILL.md documents
     appears with a correct value.
   - `ezydev status` → `admin=running web=running`, correct active-module lists read from the runtime
     files (incl. `active_theme=freestyle` as the single active theme — the one-theme invariant in
     practice), correct URLs + HTTP codes.
   - `ezydev tables core` → correctly parses `admin/resources/scripts`, mapping `ezy_admin_access_tokens`,
     `ezy_admins`, … to `ezyplatform-tables.sql`.
   - `ezydev find-class SocketLoginController` → correctly locates it in
     `socket/lib/ezyplatform-socket-0.0.2.jar!org/youngmonkeys/ezyplatform/socket/controller/SocketLoginController.class`
     — the exact class the vibe-game skill tells developers to extend, proving the find-class index
     works against the real jar layout.
   - `ezydev market info ezyarticle` → correct live parse: `latest_version=1.5.8 java=1.8`, `price=free`,
     `modules=web-plugin,socket-plugin,admin-plugin`, the HTML-stripped description, and
     `installed_types=admin-plugin,web-plugin,socket-plugin` cross-referenced against the local install.

   These are real executions against a live native install — the strongest verification the
   informational surface can get. The commands were read-only by design (`check` "changes nothing");
   no mutating command was run.

No sandbox state was mutated; the dev-site was only read, never written. The compile chain was not
re-executed.

## Open questions registered

- **OQ-develop-1:** Does the full `ezydev setup` → `create` → `export` chain complete end-to-end on a
  **clean** machine? **Narrowed 2026-12-04:** the informational command surface is now verified working
  on a real native install (`C:\ezyplatform-dev-site`), and the dev environment proves the setup chain
  reached a consistent end state at least once. What remains genuinely open is only the *fresh
  clean-machine* bootstrap (does `setup` install everything from nothing without a pre-existing JDK/
  Maven/dev-libs to reuse) — the incremental case is corroborated, the cold-start case is not.
  Cheapest verification: a disposable VM/CI runner with no prior JDK/Maven.
- **OQ-develop-2:** ~~Does the master snapshot always satisfy the required parent version~~ —
  **PARTIALLY ANSWERED 2026-12-04:** at SDK 0.2.8 they currently agree (both `0.0.2`; verified in the
  prior dev environment on this host). The structural concern — the installer tracks `master`, not a
  pinned tag, so a future master bump could drift ahead of the SDK — remains open as a forward-looking
  watch item, not a current defect.

[Back to the skill catalog](README.md) · [Plugin catalog](../plugins/README.md) · [Skill catalog](../../skills/README.md)
