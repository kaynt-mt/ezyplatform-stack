# Reference plugin build — the complete, verified end-to-end worked example

> **Track A — how-to / using / operating.** A follow-along build tutorial: answers "how do I do X?" Every command is evidence-backed, but its primary purpose is to guide the build, not to establish mechanism truth. For verified mechanism/gap truth, see the Track B docs in the [docs index](README.md#the-two-research-tracks).

> **Foundation first (corrected 2026-12-02).** The canonical workflow for building an EzyPlatform
> plugin is the maintainer's own [`ezy-develop`](../../skills/upstream/ezy-develop/SKILL.md) skill —
> it already documents the native-vs-Docker build wall, `ezydev setup`/`check`/`create`/`link`/`export`,
> `find-class`/`decompile`, base-controller reuse, migration-once-per-filename, and checkstyle, for a
> general audience. **This document does not replace that skill — read it first.** What the maintainer's
> skill does *not* give you is a **verified, follow-along reproduction on the pinned version with the
> actual output and the actual frictions hit**, and in particular the **Windows-specific friction
> catalog** that the upstream workflow (written primarily for POSIX) does not warn about. That verified,
> platform-specific delta is this document's real contribution — treat it as the evidence-backed
> companion to `ezy-develop`, not as the primary tutor.

This is a complete, follow-along, version-current worked example of taking a plugin from an empty
folder to a deployed, behaviorally-verified artifact on the pinned stack version (core **1.6.1**). Every
command below was actually executed and every claim is backed by observed output on **2026-12-01**.

Unlike [plugins/pilot-verification.md](plugins/pilot-verification.md) — which is a *recipe* describing
what to prove, with the probe's source absent and its evidence one version stale — this document is a
*reproduction*: the actual commands, the actual frictions hit, the actual workarounds, and the actual
verification evidence, all on the current version.

**Status: VERIFIED-DEV 2026-12-01 end-to-end on Windows 11 + a native install + Docker.**

---

## 0. What you will build

`stack-reference` — a minimal but real plugin with an **admin-plugin** and a **web-plugin** module. The
SDK scaffold generates working sample slices out of the box:

- web lane: a `@Api` JSON controller (`POST /api/v1/stack-reference/subscriptions` — validated email
  subscription), a game/leaderboard API controller, global error/exception handlers, request/response
  DTOs, and service layer.
- admin lane: settings API + settings/dashboard/index view controllers, a model/service/validator, a view
  decorator, i18n message bundles (en + vi), static assets, and menus.

You do not write any code for the basic reproduction — the scaffold is already a working vertical slice.
That is the point: it proves the *whole toolchain* before you invest in your own logic.

---

## 1. Prerequisite: a native build environment (the hard wall, honestly)

You **cannot** build a Java plugin inside the Docker runtime — Docker is the *test* target, not the build
machine. You need a **native install** containing JDK 8, Maven, the development SDK, and the dev libraries.

**The verified-fastest path on Windows** (this is what this machine already had, and what the runbook in
§6 reproduces from scratch): use the upstream `ezyplatform-install` skill's `install.ps1`, which lays
down a self-contained native install — nothing system-wide:

```
C:\ezyplatform-dev-site\          # the installation root (--dir)
├── jdk\                          # Azul Zulu JDK 8 (here: 1.8.0_514), checksum-verified, private
├── mysql\ + mysql-data\          # private MySQL 8.4 on a free 127.0.0.1 port
├── ezyplatform\                  # the runtime (admin + web), EZYPLATFORM_HOME points here
└── dev\                          # the development toolchain (created by `ezy dev setup`)
    ├── maven\                    # Maven distribution
    ├── ezyplatform-sdk\          # the development SDK (sdk_version 0.2.8), EZYPLATFORM_SDK points here
    ├── ezyplatform-development\  # platform SDK sources / dev libraries
    └── logs\
```

Verify the environment is complete before building — this is the exact `dev check` output of a working
setup:

```
$ ./scripts/ezy dev check --dir /c/ezyplatform-dev-site
ezyplatform_home=C:\ezyplatform-dev-site\ezyplatform
ezyplatform_version=1.6.1
jdk8=C:\ezyplatform-dev-site\jdk
maven=C:\ezyplatform-dev-site\dev\maven
sdk=C:\ezyplatform-dev-site\dev\ezyplatform-sdk sdk_version=0.2.8 sdk_latest=0.2.8
dev_libs=ok parent=0.0.2
platform_sdk_sources=C:\ezyplatform-dev-site\dev\ezyplatform-development\ezyplatform-sdk
```

If any of `jdk8`/`maven`/`sdk`/`dev_libs` reads `missing`, run `./scripts/ezy dev setup --dir
/c/ezyplatform-dev-site` (or your `--dir`) first — it downloads and wires them. See §6 for the from-zero
runbook.

**Two environment facts that matter on Windows:**

- The build tooling is driven through **Git-Bash** (`C:\Program Files\Git\bin\bash.exe`) invoking
  `./scripts/ezy`, which routes to the Windows-native `ezydev.ps1` implementation. You do not need WSL for
  the dev workflow; Git-Bash is enough.
- `./scripts/ezy dev <command> --dir <install-root>` — the `--dir` must point at the **installation root**
  (the folder containing `jdk\`, `ezyplatform\`, `dev\`), *not* the runtime home and *not* the core
  checkout. In Git-Bash, Windows paths use `/c/...` form.

---

## 2. Scaffold the plugin

```bash
cd /d/ezyplatform-stack
./scripts/ezy dev create stack-reference \
  --dir /c/ezyplatform-dev-site \
  -Group com.stackreference \
  -Package com.stackreference.plugin \
  -Modules admin-plugin,web-plugin \
  -Out 'D:\plugin-builds'
```

Observed success output:

```
[ezydev] ezy.bat create stack-reference -g com.stackreference -o "D:\plugin-builds" -p com.stackreference.plugin -i admin-plugin,web-plugin
Completed, project dir: D:\plugin-builds\stack-reference
RESULT_PROJECT_DIR=D:\plugin-builds\stack-reference
RESULT_MODULES=admin-plugin,web-plugin
```

### Windows frictions you WILL hit — and the exact workarounds (all verified)

These are real, reproduced frictions in the upstream tooling on Windows. They are the sort of thing that
silently eats hours; each is listed with the workaround that worked:

1. **Do not use `scripts/ezy-plugin.py create` on Windows.** It invokes the bash `scripts/ezy` directly as
   a subprocess, which fails with `[WinError 193] %1 is not a valid Win32 application` because Windows
   Python cannot execute a bash script. Use `./scripts/ezy dev create` (the PowerShell-native path)
   instead.
2. **Do not pass a trailing-backslash root like `-Out 'D:\'`.** `ezydev.ps1` builds the SDK command as
   `-o "D:\"`, and the backslash escapes the closing quote, corrupting the path into
   `java.nio.file.InvalidPathException: Illegal char <">`. Use a **subfolder with no trailing slash** —
   `-Out 'D:\plugin-builds'` works.
3. **Do not use `dev run … -- <cmd>` for ad-hoc commands on Windows.** The `--` passthrough reaches
   PowerShell as an empty parameter name and fails with "parameter name '' is ambiguous". Use the
   purpose-built subcommands (`dev create`, `dev export`, `dev tables`, …) instead of `dev run` where one
   exists.

### What the scaffold generates

```
stack-reference/
├── pom.xml                         # Maven reactor (versions, profiles)
├── export.bat / export.sh          # the build+package+export workflow
├── stack-reference-sdk/            # shared entities/services/constants (lane-independent)
├── stack-reference-admin-plugin/   # admin controllers/views/menus/sql + assembly.xml + module.properties
└── stack-reference-web-plugin/     # web controllers/APIs + assembly.xml + module.properties
```

`module.properties` for each lane carries the wiring contract (`type`, `version`, `package`,
`project_name`, …). The helper already corrected the generated `assembly.xml` exclusions from your group
to `org.youngmonkeys:ezyplatform-*` (an SDK 0.2.8 quirk) — if you ever scaffold without the helper, apply
that correction yourself or the build embeds platform jars it must not.

---

## 3. Build + export + activate in one step

From the project root:

```bash
cd /d/plugin-builds/stack-reference
/d/ezyplatform-stack/scripts/ezy dev export --dir /c/ezyplatform-dev-site
```

`dev export` performs the steps of `export.bat` — `mvn … clean install` for the reactor, sdk, admin and
web modules (with `-Pexport,!test`), then `ezy.bat package` and `ezy.bat export` — and then **activates
the modules and restarts the runtime**. The first build downloads many Maven dependencies; subsequent
builds are fast.

Observed success output (abridged):

```
[ezydev] building and exporting stack-reference (log: C:\ezyplatform-dev-site\dev\logs\export-stack-reference.log)
[ezydev] stopping admin and web so Windows can replace their files
[ezydev] activated stack-reference (admin-plugin)
[ezydev] activated stack-reference (web-plugin)
RESULT_EXPORTED=stack-reference
[ezy] admin is up (HTTP 302)   web is up (HTTP 200)
RESULT_ADMIN_URL=http://localhost:9190
RESULT_WEB_URL=http://localhost:8180
```

Note the Windows-specific log line "stopping admin and web so Windows can replace their files" — the
exporter stops the runtime because Windows locks loaded jars; on Linux/macOS it can hot-swap. If export
seems to hang, read the real log at `dev\logs\export-<name>.log`, not the quiet console.

Confirm activation:

```
$ ./scripts/ezy dev status --dir /c/ezyplatform-dev-site
active_admin_plugin=stack-reference
active_web_plugin=stack-reference
```

---

## 4. Verify behavior — do not trust activation alone

Activation is registration, not proof. Probe the actual endpoints. This is the evidence gathered for
`stack-reference` on the dev runtime:

**Web JSON API — behavioral proof:**

```
POST http://127.0.0.1:8180/api/v1/stack-reference/subscriptions
  body {"email":"test@example.com","source":"web"}
  -> 204 application/json            # controller instantiated, validation passed, service invoked
```

A `204` here is the whole point: the `@Api` controller was scanned, instantiated with its constructor-
injected service, the route registered, the request validated, and the service ran. (A `GET` on the same
path correctly falls through to the theme catch-all HTML shell because only `POST` is mapped — do not
mistake that 200 for a working endpoint.)

**Admin API — correctly auth-gated:**

```
GET http://127.0.0.1:9190/stack-reference/api/v1/settings
  -> 401 {"token":"invalid"}          # route registered AND protected; authenticate to go further
```

**Catch-all trap reminder:** both lanes return `200` + an HTML shell on any unmatched path. Never read a
`200` alone as success — check the content-type and body. A real JSON endpoint answers `application/json`;
the catch-all answers `text/html`. See [verification-playbook.md](verification-playbook.md).

---

## 5. A note on SQL / persistence in the scaffold

The scaffold's sample slices do **not** ship migration scripts — `ezy dev tables stack-reference` reports
"no SQL scripts in …/resources/scripts". The subscription slice validates and delegates without requiring
a new table. When your own plugin needs tables, add `scripts.sql` under the admin module's
`resources/scripts/` (the exact layout mail-server uses — migrations auto-run at activation) and re-export.
The pilot recipe ([plugins/pilot-verification.md](plugins/pilot-verification.md)) describes the migration
slice to prove.

---

## 6. From-zero native-install runbook (Windows) — the step-0 on-ramp

This is the verified procedure to reproduce the build environment itself on a clean Windows machine. It is
the least-documented step elsewhere and the one new users hit first.

1. **Prereqs on the host:** Windows 10/11 x64, the VC++ runtime (present on most machines; the installer
   checks), [Git for Windows](https://git-scm.com) (provides Git-Bash), Python 3, and Docker Desktop if you
   also want the Docker test runtime. You do **not** need a system JDK or Maven — the install is private.
2. **Install the runtime + toolchain** with the upstream skill's script (nothing system-wide):
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File `
     "<stack>\skills\upstream\ezyplatform-install\scripts\install.ps1" install `
       -Dir "C:\ezyplatform-dev-site" -AdminEmail "you@example.com" -Lang en
   ```
   This downloads a private Azul Zulu JDK 8 (checksum-verified), a private MySQL 8.4, and the EzyPlatform
   runtime, then starts admin+web on free ports. Pick a `--dir` you own; the default is `C:\ezyplatform`.
   Ports 9090/8080/3306 are often already busy (e.g. by the LOCAL compose stack) — the installer picks the
   next free ones automatically, or pin your own.
3. **Install the dev toolchain** (Maven + SDK + dev libraries + env vars):
   ```bash
   ./scripts/ezy dev setup --dir /c/ezyplatform-dev-site
   ```
   If Maven Central rate-limits you (HTTP 429), pre-provision Maven from a mirror and put its `bin` first
   on `PATH` before setup, per [skills/ezy-build-plugin/SKILL.md](../skills/ezy-build-plugin/SKILL.md) —
   the same mirror workaround applies here.
4. **Verify** with `./scripts/ezy dev check --dir /c/ezyplatform-dev-site` — every line in §1 must read
   present/ok before you build.
5. **Build on the native install, test on Docker.** Keep them on separate ports/databases if both run on
   one machine. The Docker sandbox is the disposable verification target; the native install is the build
   machine and a clean runtime you can also verify against.

> **Why both a native runtime and the Docker sandbox?** The native install is where compilation happens
> and is a *clean* runtime; the Docker sandbox is the *disposable, mutated* one. This matters for trusting
> scan behavior — see the cautionary note below.

---

## 7. Cautionary note — the scan defect is environment-specific, so verify on a clean runtime

While building this reference, a control experiment settled an important open question
([open-questions.md](open-questions.md) #62): the web-lane package-scan defect that silently drops some
`@Api` controllers on the long-mutated **Docker sandbox** does **not** occur on a **clean** runtime.
`stack-reference`'s `@Api` controllers — the same construction that fails to scan for ecommerce on the
sandbox — registered and ran perfectly here (`204` behavioral proof above).

**Takeaway for your own verification:** treat the mutated sandbox's web lane as degraded, but trust a
clean runtime. If you ever see your plugin's API routes silently missing on a long-lived instance while
its view/static routes work, suspect the environment before suspecting your code — and re-verify on a
fresh instance.

---

## 8. Where to go next

- Add your own entities/repos/services in `stack-reference-sdk`, controllers in the lane modules — follow
  [plugin-integration-playbook.md](plugin-integration-playbook.md) for the integration primitives
  (interceptors, events, notifications, media, appenders, pagination, transactions, settings, search, cron).
- Add migrations under the admin module's `resources/scripts/scripts.sql` when you need tables.
- For a realtime/socket module, read [socket-plugin-development.md](socket-plugin-development.md) and use
  mail-server as the structural reference.
- For packaging/coexistence with other plugins, read [plugins/coexistence.md](plugins/coexistence.md).
- Release to the marketplace with the `ezy-market-submit` skill when ready.

---

## 9. The single most important implementation pattern: reuse base controllers, don't rewrite them

The scaffold ships an `AGENTS.md` (preserved at [examples/stack-reference/AGENTS.md](../examples/stack-reference/AGENTS.md))
that documents the platform's core implementation idiom. It is the difference between fighting the
framework and using it, and it is easy to miss entirely:

**EzyPlatform and its plugins ship base controllers that are NOT annotated with `@Controller`.** They
already contain routes (`@DoGet`/`@DoPost`), validation, pagination, and view variables. A route only
becomes active when your module declares a subclass annotated `@Controller` (view) or `@Api` +
`@Controller("/api/v1")` (API). So most of the time you do not write controllers from scratch:

```java
// activate every route of ezyarticle's PostController with zero code:
@Controller
public class WebStackReferencePostController extends PostController {}

// activate ezyarticle's post API:
@Api
@Controller("/api/v1")
public class WebStackReferenceApiPostController extends ApiPostController {}
```

Then customize through `protected` hooks (`decorate*View`, `get*Template`, `pre*`) instead of overriding
the route body — e.g. inject a service with `@EzyAutoBind` and override `decoratePostDetailsView` to add
view variables, or override `preCheckout` to add validation before the base action runs. The base classes
use field injection, so inherited services (`postControllerService`, `commonValidator`,
`languageControllerService`) are directly available in any extra routes you add.

**Catalog of reusable base controllers** (full table with routes/templates/hooks in the example AGENTS.md):

- **Core platform** — error pages (`WebErrorController`), global exception/error handlers, account/letter/
  notification/media API controllers, the `WebViewDecorator` that injects `user`/`loggedIn`/languages into
  every view.
- **EzyArticle** — `PostController`, `PageController`, `HomeController`, `BlogController`, `NewsController`,
  `SearchController`, and their `api.Api*` counterparts. This is how you build a content site *without*
  writing content logic.
- **Ecommerce** — `WebCheckoutController`, `WebOrderController`, `WebAffiliateController` and
  `api.WebApi*` controllers with `pre*`/`getValidProductStatuses` hooks. Ecommerce also ships reusable
  fragments so a theme page can be a thin `<th:block th:replace="~{ecommerce/orders/list :: content}"/>`.

**Two critical cautions:**

- **Do NOT subclass controllers already annotated `@Controller` inside a plugin** (e.g. ezyarticle
  `CommentManagementController`, ecommerce `WebProductController`, core `WebApiMediaController`) — the route
  would be registered twice. Only extend the *unannotated base* classes.
- To reuse a plugin's base controllers you must **install that plugin and `ezy dev link` it** — linking
  adds version properties, `system` dependencies, and the package to startup tests. Never copy jars
  manually. After upgrading plugins, run `ezy dev sync-versions` (set-dependencies-version) and rebuild.

This pattern is why the example `AGENTS.md` is worth reading in full before writing any feature code — it
also covers pagination (cursor-based `nextPageToken`/`PaginationModel`), the settings-as-single-JSON-key
idiom, the i18n message-key discipline, and the admin menu/static-file mounting conventions.
