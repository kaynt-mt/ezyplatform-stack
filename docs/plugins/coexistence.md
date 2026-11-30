# Multi-plugin coexistence for internal apps

This checklist is for plugins that must **share one EzyPlatform host** with other plugins and with the active theme — the "internal enterprise app" case, where content, CRM, support, work management, chat, and similar modules run side by side over a single user directory. It complements the per-plugin profiles in this directory and the build lifecycle in [`skills/ezy-build-plugin/SKILL.md`](../../skills/ezy-build-plugin/SKILL.md); it does not repeat them.

The rules below are written so a plugin is a **good neighbor**: it neither breaks nor is broken by sibling plugins and the host theme. Each rule names the failure mode it prevents. Evidence statements are grounded in the stack's existing docs; treat them as conventions to verify on your runtime, not as guarantees.

## 1. Route and prefix discipline

- Mount every web page under the plugin's own prefix (for example `/my-plugin/...`) and every API under its own versioned prefix (for example `/api/v1/my-plugin/...`). Do not claim root-level or generic paths (`/api`, `/search`, `/items`) that another plugin or the core may need. Admin routes are auto-prefixed with the plugin name; verify the real mounted prefix after activation rather than trusting the annotation alone (see `docs/research/ezyplatform-deep-research.md`).
- Keep interceptors, filters, and auth logic scoped to the same prefix. A global interceptor that matches `/` can unintentionally authenticate, redirect, or rewrite sibling-plugin and host-theme requests.
- **Failure mode prevented:** route shadowing and double-registration, where two plugins answer the same path and the winner depends on load order.

## 2. CSS namespace isolation

- Scope all plugin styles under a unique class or attribute root (for example `.my-plugin-root` or `[data-my-plugin]`) and prefix class names and CSS custom properties (`.mp-*`, `--mp-*`). Do not style bare element selectors (`div`, `button`, `input`) or global classes (`.btn`, `.card`) that leak into the host theme and every other plugin.
- Do not load a second copy of Bootstrap, jQuery, or another shared framework. The active theme already loads its assets; a second copy redefines global styles and `$`/plugin behavior for the whole page. Prefer vanilla JS or reuse what the theme provides. (See the host-facts discussion in `docs/plugins/test-report.md`: only one theme is active per Web runtime, but many plugins render inside it.)
- **Failure mode prevented:** visual corruption of the host theme and unrelated plugins, and double-framework JavaScript conflicts.

## 3. JavaScript namespace isolation

- Put the plugin's client state behind a single namespaced global (for example `window.MyPlugin`) inside IIFE/module scopes. Avoid top-level globals and avoid mutating host-owned objects.
- **Failure mode prevented:** identifier collisions when two plugins define the same global helper or reinitialize shared widgets.

## 4. Service worker and PWA scoping

- If the plugin registers a service worker, **scope it to the plugin's route prefix** (for example `scope: '/my-plugin/'`). Never register a worker at scope `/`: a root-scope worker intercepts navigations for the host theme and every sibling plugin, can serve stale shells for pages it does not own, and is hard to evict once installed.
- Cache only the plugin's own static assets. Do not precache or cache-first host HTML or other plugins' routes.
- **Failure mode prevented:** a plugin hijacking host-wide navigation and breaking unrelated pages after deploys.

## 5. Appearance and theme coordination

- The core layout can expose a `data-theme` attribute on `<html>` (fed by the `ezyDataTheme` view variable). Key the plugin's color tokens off `html[data-theme="light|dark"]` rather than inventing a parallel mechanism, so the plugin follows the same light/dark signal as the host.
- A host-level control that sets that signal is a **host/theme responsibility**; a plugin should not patch the host theme or assume one exists. Ship token definitions for both light and dark keyed on the shared attribute, so the plugin renders correctly whether the host drives the attribute or the plugin falls back to a default. Track host-level appearance support separately (see issue #34).
- **Failure mode prevented:** the plugin rendering dark while the host renders light (or vice versa), or two components fighting over the same attribute.

## 6. Shared identity, auth, and user directory

- Reuse core identity (`ezy_users`) and the platform's Web authentication (`@Authenticated`, `@UserId`) rather than maintaining a parallel user table. Keep **resource authorization separate**: authentication establishes who the user is, the plugin authorizes access to its own business data. Do not let Admin cookies authenticate Web-member routes (see `skills/ezy-build-plugin/SKILL.md`).
- Resolve display names and emails through the core user service rather than duplicating them.
- **Failure mode prevented:** divergent user directories, sign-in state that differs between plugins, and admin/web identity confusion.

## 7. Packaging and dependency hygiene

- Declare **only direct dependencies** in `module.properties`; the platform resolves the transitive closure. Do not re-declare transitive dependencies unless the plugin uses them directly (see `docs/plugins/test-report.md` "Dependency order notes").
- Use a unique database table prefix for the plugin and append-only, once-per-filename migrations. Never edit a released migration file.
- Keep the hard dependency footprint as small as possible. Each additional declared dependency forces that plugin (and its closure) to be installed before yours, which directly reduces how deployable the plugin is as a composable internal-app citizen.
- **Failure mode prevented:** activation failures (`projectMissingDependencies`), migration re-runs, and heavy dependency closures that make a plugin costly to adopt.

## 8. Cross-plugin composition without circular dependencies

Sibling plugins often need to reference or react to one another (a CRM record linking to a work item, a support ticket creating a task). The goal is integration **without** compile-time or circular runtime dependencies.

Preferred order of integration mechanisms:

1. **Versioned REST API + scoped tokens (default contract).** Expose and consume a documented, versioned REST API authenticated by scoped, revocable tokens. This is zero compile-time coupling, independently deployable, and the easiest surface to keep stable. **This should be the default way two plugins integrate.**
2. **Signed webhook / outbox events (reactive composition).** For "when X happens, react" integration, emit durable, signed domain events that siblings subscribe to. This keeps the producer decoupled from its consumers. Note the core's internal event managers (`AdminEventHandlerManager`/`WebEventHandlerManager`) are in-process dispatch, **not** a durable queue — persist an outbox in your own tables if you need delivery guarantees (see `docs/research/ezyplatform-deep-research.md`).
3. **Optional in-process Java SPI (use sparingly).** A shared `-sdk` package or bean-detection SPI allows in-process coupling, but binds both plugins to the same Java classes and compatible runtime versions. Prefer it only when REST/webhooks are genuinely insufficient, and keep it behind optional detection so neither plugin hard-requires the other.
4. **Typed cross-entity links (use sparingly).** Storing typed references to another plugin's entities couples your schema to its entity model and release lifecycle. `ezy_links` covers *public* links, not typed cross-plugin entity references. Introduce typed links only when a concrete integration needs them.

Whichever mechanism you choose, **avoid hard circular dependencies**: no plugin should require another plugin that in turn requires it. Compose through versioned APIs and events rather than compile-time cycles.

- **Failure mode prevented:** version-lockstep upgrades across otherwise independent plugins, activation deadlocks from circular `dependencies=`, and schema migrations forced by a sibling's release.

## 9. Native link-time vs Docker runtime plugin sets

These are **two different environments with different plugin sets**:

- The **native `EZYPLATFORM_HOME`** is a *link-time/compile* environment. `ezy.bat link <plugin>` resolves `system`-scoped Maven dependencies against jars under this home's plugin folders. It may carry few or no marketplace plugins.
- The **Docker runtime** is where plugins are actually *installed and activated*. It carries the real dependency closure.

A plugin can compile cleanly against the native home yet still fail to activate in Docker if its declared dependencies are not installed there. Before installing your artifact, install the direct Marketplace dependencies it declares (plus their closure) in the Docker runtime — see `skills/ezy-build-plugin/SKILL.md` §5 and `scripts/install-plugins.py`. Do not assume that because a dependency resolved at link time it is present at runtime.

- **Failure mode prevented:** "it compiled but won't activate" confusion, and time lost debugging missing runtime dependencies that were never installed in Docker.

## Related reading

- [Plugin lifecycle verification recipe](pilot-verification.md) — prove install, upgrade, auth, media, transactions, and migrations on the real runtime.
- [EzyPlatform research for plugin development](../research/ezyplatform-deep-research.md) — extension points and their limits.
- [Reuse vs reinvent: core service boundaries](../research/core-service-reuse-boundaries.md) — when to reuse a core service versus own your pipeline.
- [Free Marketplace packages index](README.md) — per-plugin verified profiles and dependency-order notes.

[Back to the plugin index](README.md)
