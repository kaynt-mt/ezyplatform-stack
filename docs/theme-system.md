# The EzyPlatform theme system — how themes actually load, activate, and render

> **Track B — evidence / mechanism / gap.** Verified runtime mechanism: answers "how do themes actually load/activate/render, verifiably?" For the how-to-author/build skills, see the Track A docs in the [docs index](README.md#the-two-research-tracks).

This is the corpus's centralized reference for the **runtime mechanics** of EzyPlatform themes — the
layer you need when a theme fails to load, when rendering breaks, or when you integrate a plugin with
the rendering pipeline. It consolidates mechanism knowledge that the verification program established
by evidence and that was previously scattered across [plugins/ezyarticle.md](plugins/ezyarticle.md),
[plugins/freestyle.md](plugins/freestyle.md), and [troubleshooting.md](troubleshooting.md).

> **Foundation first (the leverage rule).** This document deliberately does **not** cover how to
> *author* or *build* a theme — the maintainer already owns that. Read these first:
> - [`ezy-author`](../skills/upstream/ezy-author/SKILL.md) + its
>   [authoring-patterns.md](../skills/upstream/ezy-author/references/authoring-patterns.md) — how to write
>   fragments, light/dark tokens, server-rendered menus, language switching.
> - [`ezy-develop`](../skills/upstream/ezy-develop/SKILL.md) — the build/package/deploy workflow for a
>   theme or plugin.
>
> **What this document adds is the runtime failure-and-wiring layer those skills do not document.** When
> they overlap, the skill is the starting point and this only adds what it lacks.

---

## 1. The anatomy of a theme on disk

A theme lives under `$EZYPLATFORM_HOME/web/themes/<theme>/`:

```
<theme>/
├── module.properties        # theme descriptor
├── lib/
│   ├── <theme>-sdk-<v>.jar      # shared contract jar (constants, models, services)
│   └── <theme>-theme-<v>.jar    # implementation jar (controllers, events, views)
└── resources/
    ├── templates/           # Thymeleaf fragments + page templates
    ├── static/              # css / js / images
    └── messages/            # i18n bundles
```

The **SDK/theme jar split** is the reuse contract: the SDK jar is the stable compile-time surface other
modules depend on; the theme jar is the implementation. See
[plugins/freestyle.md §1](plugins/freestyle.md) for the verified concrete example.

---

## 2. The `lib/` jar-layout trap — the single most important operational fact

**Verified on the dev-site 2026-11-30, and the root cause behind the most confusing rendering failure in
the whole program.**

Jars must sit **directly** under `web/themes/<theme>/lib`. If they end up one level too deep — a nested
`lib/lib/` produced by a mis-extracted zip — then:

1. The web lane **boots without any error**. Nothing in the log says the theme failed.
2. The theme's classes are **silently never loaded** — the beans its controllers, decorators, and
   function handlers depend on are never created.
3. The symptom surfaces **far away and late**: ezyarticle pages fail to render (because the
   theme-coupled beans are missing), and because of the catch-all trap the failure presents as an
   HTTP-200 "not found" page rather than an error — so you can chase ezyarticle for hours when the real
   fault is the theme's jar layout.

**Operational rule:** after installing or updating any theme, confirm the jars are at
`web/themes/<theme>/lib/*.jar` with **no extra nesting** before concluding anything else is wrong. This
is step one of theme troubleshooting.

---

## 3. Theme activation and the aware-theme coupling

Rendering of ezyarticle content requires **exactly one correctly-installed, ezyarticle-aware active
theme**. The coupling mechanism:

- ezyarticle does not render standalone — it depends on the active theme providing the beans/fragments/
  function handlers its templates call.
- If zero aware themes are active, or the one active theme is incorrectly installed (jar-layout trap),
  ezyarticle content fails to render — and the catch-all masks the failure as a 200.
- If the theme *is* correctly installed, ezyarticle rendering works. This was verified end-to-end on the
  dev-site after the jar-layout fix.

The generic catch-all behavior (a missing/unrenderable route returns HTTP 200 HTML rather than a 404) is
the maintainer's documented gotcha **#14** — see
[platform-gotchas.md](../skills/upstream/ezy-guide/references/platform-gotchas.md). The corpus's
contribution is the **root-cause mechanism**: *why* the trap fires for ezyarticle — the theme-coupling
plus the silent jar-layout skip. Full mechanism in
[plugins/ezyarticle.md](plugins/ezyarticle.md).

---

## 4. The scan/boot interaction — cold-boot vs in-process divergence

**Verified, and a trap for anyone verifying theme behavior.** The web lane's class scan at boot is not
complete in the same way the admin lane's is:

- A theme or plugin can be correctly installed and active, yet the **web lane** fails to pick up its
  classes on a cold boot while the **admin lane** sees them fine.
- An in-process restart (triggered through the running server) can behave differently from a cold
  start — classes visible in one mode are absent in the other.

**Operational consequence:** when verifying that a theme renders, a single cold-boot observation is not
conclusive. If rendering fails on first boot after an install, restart the web lane cleanly and
re-observe before concluding the theme is broken. See [troubleshooting.md](troubleshooting.md) for the
appender/scan census and the cold-boot vs in-process evidence.

---

## 5. How themes expose behavior — function event handlers

Themes are not passive HTML. They register **template-callable functions through the platform's event
mechanism** (`...EzyFunctionEventHandler` classes). freestyle ships six verified handlers: navigation
hierarchies, most-viewed-by-author, menu-driven navigation, related-posts. Templates invoke them via
`ezyfunctions.call('<function_name>', ...)`.

This is the **cleanest plugin↔theme integration surface**: a plugin can register its own function event
handler and augment what any freestyle-based theme can render **without modifying the theme**. When you
need a template to call logic that the theme doesn't provide, prefer adding a handler in your plugin
over forking the theme. Full detail in [plugins/freestyle.md §2](plugins/freestyle.md).

---

## 6. Decorator resolution

Theme rendering resolves through the platform's view-decorator chain: page templates compose fragments,
and decorators wrap content into the site's shell. The key operational facts established by the program:

- The decorator/fragment chain is **theme-specific** — it is exactly the coupling that makes ezyarticle
  dependent on an aware theme. A theme that does not implement the fragments ezyarticle expects cannot
  render ezyarticle content, regardless of how correct the content is.
- Because the chain is resolved at render time through beans created at scan time, the jar-layout and
  scan traps in §2/§4 propagate directly into decorator resolution failures — which then surface through
  the catch-all as HTTP-200 pages.

---

## 7. Theme troubleshooting — the ordered checklist

When a theme fails to render or behaves unexpectedly, work this list in order before anything else:

1. **Jar layout** — are the jars directly under `web/themes/<theme>/lib` with no nesting? (§2)
2. **Exactly one aware active theme** — is precisely one ezyarticle-aware theme active, correctly
   installed? (§3)
3. **Cold-boot vs in-process** — restart the web lane cleanly and re-observe; a single cold-boot failure
   is not conclusive. (§4)
4. **Catch-all masking** — never trust a bare HTTP 200; the failure may be a masked error. Confirm with
   the server log and by checking for expected content, not just the status code. (maintainer gotcha #14)
5. Only then investigate templates, fragments, and content.

---

## 8. What remains open

These are registered in [open-questions.md](open-questions.md); do not guess:

- The complete scan-ordering rules — exactly which theme/plugin classes the web lane scans in which
  phase, and why the divergence from the admin lane exists.
- Whether the silent jar-layout skip is fixable upstream (a boot-time warning when a theme's `lib/`
  contains no loadable jars) — a real improvement, not yet raised.
- The full set of template-callable function names exposed by freestyle's handlers (the literal strings
  templates use).

## Evidence log

- **2026-11-30** — dev-site: jar-layout trap reproduced and fixed; ezyarticle rendering restored after
  correction; cold-boot vs in-process divergence observed.
- **2026-12-02** — dev-site artifact scan: freestyle two-jar layout, function event handlers, and
  template/static/messages structure verified; this document consolidated.

[Back to the corpus index](../README.md) · [plugins/freestyle.md](plugins/freestyle.md) · [plugins/ezyarticle.md](plugins/ezyarticle.md)
