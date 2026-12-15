# Documentation index — start here

This repository is a complete toolkit and knowledge base for building, deploying,
and operating EzyPlatform sites and plugins. This page is the map. Pick your goal
below; every link is a self-contained guide.

---

## The two research tracks

This corpus has two kinds of documentation. Knowing which you are holding tells you
what question it answers:

- **Track A — how-to / using / operating.** Answers *"how do I DO X?"* — runbooks,
  setup, deployment, and operational procedures. These mostly point to the maintainer's
  official `ezy-*` / `ezyplatform-*` skills as the foundation and add operational specifics.
- **Track B — evidence / mechanism / gap.** Answers *"what does the platform ACTUALLY do,
  verifiably, and where are the gaps?"* — verified behavioral truth, runtime mechanism,
  gap analysis, and deep-dives. This is the corpus's unique value the maintainer does not have.

Two cautions. First, **almost every corpus doc is evidence-disciplined** (it cites
verification) — that alone does not make it Track B. Track B is for docs whose *primary
purpose* is to establish verified truth/mechanism/gaps, not to guide a task. Second, a few
docs are genuinely **mixed**; each carries a banner at the top naming its primary track and
cross-noting the other. The separation is **navigational only — no file moved**, so every
existing link still works.

---

## I just got this repository — where do I start? *(Track A)*

1. **[Setup paths](setup-paths.md)** — the routing document: which of the five
   install/operate paths (docker or native, local or VPS) is yours, per persona,
   written so a beginner or an AI agent can follow it end to end. **Start here if
   you are setting EzyPlatform up.**
2. **[Getting started](getting-started.md)** — what to change for your own accounts,
   and the shortest correct path for local dev vs production.
3. **[Credentials setup](credentials-setup.md)** — exactly where to create each
   key/token (Dokploy API key, GitHub PAT, admin access token), written so you or
   an AI agent can follow it step by step.
4. **[README](../README.md)** — the local dev stack in detail (`up.sh`, pins, upgrades).
5. **[SECURITY.md](../SECURITY.md)** — the secrets rules and the production security checklist.

## What do you want to do?

Pick a track, then a goal. Docs tagged *mixed* carry a banner naming their primary track.

## Track A — how-to / using / operating

### Run and operate sites

| Goal | Guide |
|---|---|
| **Set up EzyPlatform for the first time — which path is mine** (docker/native, local/VPS, per persona) | [setup-paths](setup-paths.md) |
| Run EzyPlatform locally for development | [README](../README.md) + [cross-platform](cross-platform.md) |
| Deploy production instances on Dokploy | [dokploy-deployment](dokploy-deployment.md) |
| **Move work between local / dev / staging / production** (promote, replicate config, clone, drift, seed, go-live) | **[environment-sync](environment-sync.md)** — the promotion/replication lifecycle + `settings_sync.py` |
| Back up / restore an instance | [backup-restore](backup-restore.md) |
| **Upgrade/migrate/recover + the appender census** *(mixed — primary A)* | [maintenance-playbook.md](maintenance-playbook.md) — incl. the critical finding that **all business automation appenders are OFF by default** |
| **Develop/operate entirely on a remote VPS** *(mixed — primary A)* | [synchronized-development.md](synchronized-development.md) — canonical multi-OS local↔VPS workflow; [remote-development.md](remote-development.md) — the agent-operates-from-nowhere model (SSH + HTTPS) |
| Something is broken | [troubleshooting](troubleshooting.md) |
| Set up the keys/credentials | [credentials-setup](credentials-setup.md) |

### Build content and sites

| Goal | Guide |
|---|---|
| **Build frontend / UI — what to use when** (platform-native vs Modern Web Guidance, per lane, incl. WebMCP) | **[frontend-guidance](frontend-guidance.md)** — the decision document routing what the platform already supports best, when MWG's browser-native craft applies, and the override layer where they conflict |
| Develop a project + sync local ↔ production | [project-development](project-development.md) |
| Design/review a UI | [ui-ux-guidelines](ui-ux-guidelines.md) |
| Understand the content/Java project split | [project-development](project-development.md) |

### Build plugins and themes (Java) — the how-to lane

| Goal | Guide |
|---|---|
| **How to integrate/reuse — the hands-on playbook** *(mixed — primary A)* | [plugin-integration-playbook.md](plugin-integration-playbook.md) |
| **What to reuse — plugin selection** | [plugin-selection-guide.md](plugin-selection-guide.md) |
| Build a Java plugin with the stack | [skills/ezy-build-plugin/SKILL.md](../skills/ezy-build-plugin/SKILL.md) |
| **The complete worked example** — empty folder → deployed+verified plugin on 1.6.1, incl. the Windows native-install runbook | [reference-plugin-build.md](reference-plugin-build.md) — **start here if you are new to Java plugin builds** |
| **Build a realtime / socket plugin** (chat, games, IoT, protocol servers) *(mixed — primary A)* | [socket-plugin-development.md](socket-plugin-development.md) — the socket lane runtime model, packaging contract, entry-loader/event-handler patterns, TLS, deployment |

### Work with agents / automation

| Goal | Guide |
|---|---|
| The ezy-* skill workflows | [skills/README.md](../skills/README.md) + [skills/upstream/](../skills/upstream/) |
| AgentKit team workflow (optional) | [agentkit-workflow](agentkit-workflow.md) |
| Set up the stack as a team template | [template-setup](template-setup.md) |
| Model routing rules | [model-routing](model-routing.md) |

## Track B — evidence / mechanism / gap

### Look up capabilities, verify, and find the gaps

| Goal | Guide |
|---|---|
| **Does the platform/plugin already do X?** — the machine-readable capability matrix | [feature-matrix.md](feature-matrix.md) — 160+ rows of verified features across all plugins, with status markers |
| **The core platform's own REST surface** (identity, settings, media, lifecycle, server control) | [core-admin-api.md](core-admin-api.md) — 297 verified core routes, independent of any plugin |
| **Verify any marketplace plugin dev-first** (the verification method) | [verification-playbook.md](verification-playbook.md) — sandbox setup, route extraction, evidence discipline |
| **Open questions registry** (what we don't know yet) | [open-questions.md](open-questions.md) — 33+ numbered questions with status; the honest-gap tracker |

### Platform mechanism, verified reality, and hardening findings

| Goal | Guide |
|---|---|
| **What the core actually is — design ideas, native capabilities, hard limits** (bytecode-verified) | **[core-architecture.md](core-architecture.md)** — the mechanism layer: DI/events/scheduler/migrations/security/settings/routing/socket/data/concurrency, what runs with zero external dependency, modern-tech mapping, and the silent-failure traps incl. the `@Controller`-vs-`@Api` registration accident and the fallback encryption key |
| **What integration surfaces already exist — the reuse ladder** | [integration-surfaces.md](integration-surfaces.md) — read before designing ANY custom integration: system-account bearer auth, webhooks, event bridge, script engine, MCP server, per-plugin API inventories |
| **How themes actually load, activate, and render** (runtime mechanism) | [theme-system.md](theme-system.md) — the failure-and-wiring layer the authoring skills do not document |
| **Harden a production instance** (at-rest credentials, lockout, CORS, headers, host-control RCE) *(mixed — primary B)* | **[security-hardening.md](security-hardening.md)** — execution-verified application-level findings; **read before exposing any instance** |
| **Monitor / observe an instance** (health, metrics, remote logs, silent failures) *(mixed — primary B)* | **[observability.md](observability.md)** — the real `/management/*` surface + the catch-all trap that makes naive probes lie |
| **Understand the data lifecycle** (plugin removal, GDPR erase, retention, orphaned data) | **[instance-lifecycle.md](instance-lifecycle.md)** — incl. the critical one-erase-only GDPR defect |
| **What a real end-user journey actually looks like** (registration → purchase → fulfillment) | [user-journey-reality.md](user-journey-reality.md) — execution-measured demo-vs-reality |
| The maintainer's `ezyplatform-vps` skill — independent corroboration/analysis | [remote-development-maintainer-skill.md](remote-development-maintainer-skill.md) |

### Plugin deep-dives and platform research

| Goal | Guide |
|---|---|
| **Deep-dive: identity (ezylogin + ezyaccount)** | [plugins/integration/identity.md](plugins/integration/identity.md) |
| **Deep-dive: mail + marketing (ezymail + ezymarketing)** | [plugins/integration/mail-marketing.md](plugins/integration/mail-marketing.md) |
| **Deep-dive: ecommerce** | [plugins/integration/commerce.md](plugins/integration/commerce.md) |
| **Deep-dive: support + CRM + task + meeting** | [plugins/integration/work-plugins.md](plugins/integration/work-plugins.md) |
| The plugin catalog (40 free plugins, verified profiles) | [plugins/README.md](plugins/README.md) |
| Prove a plugin works end-to-end | [plugins/pilot-verification.md](plugins/pilot-verification.md) |
| Many plugins on one host (coexistence) | [plugins/coexistence.md](plugins/coexistence.md) *(PR #47)* |
| Reuse vs reinvent core services | [research/core-service-reuse-boundaries.md](research/core-service-reuse-boundaries.md) *(PR #47)* |
| Deep platform research for developers | [research/ezyplatform-deep-research.md](research/ezyplatform-deep-research.md) |
| December 2026 upstream release-wave inventory | [research/upstream-release-inventory-2026-12-10.md](research/upstream-release-inventory-2026-12-10.md) — artifact-diff evidence plus a partial runtime checkpoint; detailed evidence in [commerce-chain](research/commerce-chain-release-research-2026-12-10.md), [content/skills](research/content-skills-release-research-2026-12-10.md), and [runtime cockpit verification](research/runtime-cockpit-release-verification-2026-12-10.md); pins still blocked on unresolved stock/ledger/migration probes |
| December 2026 upstream release recheck | [research/upstream-release-recheck-2026-12-13.md](research/upstream-release-recheck-2026-12-13.md) — exact post-chain drift evidence: ezyerp `0.0.6`, task `0.0.3`, skill `1720`/`1721` pins, skill `1705` hash drift, and AgentKit installer supply-chain pin refresh; no runtime proof or plugin-pin adoption |
| AgentKit 3.4.0 upgrade recheck | [research/agentkit-3.4.0-upgrade-2026-12-15.md](research/agentkit-3.4.0-upgrade-2026-12-15.md) — installer supply-chain evidence, Linux CLI/portable-kit smoke evidence, adopted `3.4.0` pins, workflow deltas, and regression boundaries including the mutable-installer and network-dependent-skill risks |
| December 2026 marketplace/runtime release delta | [research/marketplace-release-delta-2026-12-15.md](research/marketplace-release-delta-2026-12-15.md) — 66-item catalog recheck, exact `task 0.0.4`, `mail-server 0.0.2`, `ezyerp 0.0.9`, `ecommerce 1.6.4`, `ezycrm 0.6.4`, and `ezychat 0.4.3` evidence, with live disposable-sandbox verification for mail-server dashboard/settings/IP controls; machine-readable summary: [research/marketplace-release-delta-2026-12-15.json](research/marketplace-release-delta-2026-12-15.json) |
| Local generated-project image failure | [research/local-image-portability-root-cause-2026-12-14.md](research/local-image-portability-root-cause-2026-12-14.md) — evidence that generated projects failed because `ezyplatform-stack/core` was local-only/unpublished, public `cppai` images were stale, and current Young Monkeys images do not preinstall EzyArticle |
| EzyERP Vietnamese accounting/statutory risk | [research/ezyerp-vn-accounting-deep-dive-2026-12-10.md](research/ezyerp-vn-accounting-deep-dive-2026-12-10.md) — TT99/TT133/TT58, payroll/tax/e-invoice/GL audit-control artifact review plus isolated runtime rehearsal/follow-up fixtures; controlling document matrix: [research/vn-statutory-effectiveness-inventory-2026-12-10.md](research/vn-statutory-effectiveness-inventory-2026-12-10.md); **draft engineering evidence, not legal/accountant sign-off** |
| EzyERP 0.0.5/0.0.6 operational asset/statutory expansion | [research/ezyerp-0.0.6-operational-asset-statutory-deep-dive-2026-12-13.md](research/ezyerp-0.0.6-operational-asset-statutory-deep-dive-2026-12-13.md) — exact release-delta/carry-forward census plus disposable-runtime migration/count/allocation evidence: fresh-schema duplicate `sellable` alter failure, count items marked resolved by unpostable drafts, cross-branch scan dead-end, allocation rejection non-reversal, missing receiver surface, TT99 Form 05 value-substance gap, silent-partial accounting conversion; parent-only cross-checks: [artifact](research/ezyerp-0.0.6-operational-asset-parent-artifact-crosscheck-2026-12-13.md), [runtime](research/ezyerp-0.0.6-operational-asset-runtime-crosscheck-2026-12-13.md) |
| EzyERP 0.0.6 production/statutory gate | [research/ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md](research/ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md) — exact artifact diff, TT99 clause comparison and disposable-runtime production/costing/asset/attendance evidence: positive BOM/order/scrap/cancellation/fixed-asset controls but runtime-critical direct-material omission, stock-balance inconsistency, negative-stock/FIFO-SPECIFIC fallback risks, overhead/abnormal-cost gaps, misleading asset sync, validation defects and ZK_PUSH unauthenticated punch integrity; parent-only cross-checks: [artifact](research/ezyerp-0.0.6-parent-artifact-crosscheck-2026-12-13.md), [runtime](research/ezyerp-0.0.6-runtime-crosscheck-2026-12-13.md) |
| Free-plugin infrastructure lane | [research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md](research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md) — artifact-level deep-dive of 14 infrastructure plugins/themes, with key-rotation, destructive-migration, privacy-retention and egress synthesis |
| Free-plugin commerce/business lane | [research/free-plugin-lane-a-commerce-business-2026-12-10.md](research/free-plugin-lane-a-commerce-business-2026-12-10.md) — artifact-level deep-dive of 14 commerce/business plugins, with host-command, server-side-script, webhook/payment trust-boundary, privacy-export and destructive-migration synthesis |
| Free-plugin content/AI/vertical lane | [research/free-plugin-lane-c-content-ai-vertical-2026-12-10.md](research/free-plugin-lane-c-content-ai-vertical-2026-12-10.md) — artifact-level deep-dive of 14 content/AI/vertical plugins/themes, with SSRF/XSS, AI-data-egress, credential-custody and migration-hazard synthesis |
| Per-plugin deep-dive chain protocol | [research/per-plugin-deep-dive-chain-2026-12-10.md](research/per-plugin-deep-dive-chain-2026-12-10.md) — one-plugin-per-PR stacked-chain rule, evidence standard, lane discipline and ordered backlog for the 42 remaining free plugins/themes |
| Accounting plugin deep dive | [research/accounting-deep-dive-2026-12-10.md](research/accounting-deep-dive-2026-12-10.md) — 0.3.8→0.3.9 artifact diff, destructive invoice-table migration, voucher/balance/ledger/report pipelines, Rhino formula boundary and Vietnamese accounting-evidence boundary; independent cross-checks: [artifact/migration](research/accounting-039-migration-crosscheck-2026-12-10.md), [runtime/security](research/accounting-0.3.9-runtime-crosscheck-2026-12-10.md) |
| Ecommerce plugin deep dive | [research/ecommerce-deep-dive-2026-12-10.md](research/ecommerce-deep-dive-2026-12-10.md) — 1.6.0→1.6.2 artifact diff/runtime evidence for quick-checkout account takeover, quantity undercharge, order-state/payment/inventory boundaries, destructive migration and integration risks; independent cross-checks: [artifact/migration](research/ecommerce-16x-artifact-migration-crosscheck-2026-12-10.md), [runtime/security](research/ecommerce-1.6.2-runtime-crosscheck-2026-12-10.md) |
| EzyPayment plugin deep dive | [research/ezypayment-deep-dive-2026-12-10.md](research/ezypayment-deep-dive-2026-12-10.md) — 0.2.5→0.2.6 artifact diff, provider trust boundaries, checkout integrity, subscription lifecycle/automation, payment-plan deletion and migration-index hazards; independent cross-checks: [artifact/migration](research/ezypayment-02x-artifact-migration-crosscheck-2026-12-10.md), [runtime/security](research/ezypayment-0.2.6-runtime-crosscheck-2026-12-10.md) |
| EzyDelivery plugin deep dive | [research/ezydelivery-deep-dive-2026-12-10.md](research/ezydelivery-deep-dive-2026-12-10.md) — 0.7.8→0.7.9 artifact diff/runtime evidence for declaration partial-write/idempotency, carrier callbacks, allocation/debt/formula integration, shipping-request conversion, appenders, vehicle/package validation and migration boundaries; independent cross-checks: [artifact/migration](research/ezydelivery-07x-artifact-migration-crosscheck-2026-12-10.md), [runtime/security](research/ezydelivery-0.7.9-runtime-crosscheck-2026-12-10.md) |
| EzyCRM plugin deep dive | [research/ezycrm-deep-dive-2026-12-10.md](research/ezycrm-deep-dive-2026-12-10.md) — 0.6.2→0.6.3 compatibility diff/runtime evidence for credential replication in customer history, destructive full-overwrite updates, subscriber intake, appenders, portrait/RFM analytics, events/check-in, metadata authorization and migration/privacy boundaries; independent cross-checks: [artifact/migration](research/ezycrm-06x-artifact-migration-crosscheck-2026-12-10.md), [runtime/security](research/ezycrm-0.6.3-runtime-crosscheck-2026-12-10.md) |
| Omnichannel plugin deep dive | [research/omnichannel-deep-dive-2026-12-10.md](research/omnichannel-deep-dive-2026-12-10.md) — 0.0.3→0.0.4 feature expansion/runtime evidence for Facebook page management/OAuth/posting, Pixel/GA4/TikTok export privacy, cookie-attribution defect, lossy cursors, scheduler/control-plane hazards and settings/secret-custody boundaries; independent cross-checks: [artifact/migration](research/omnichannel-00x-artifact-crosscheck-2026-12-10.md), [supplemental artifact](research/omnichannel-00x-supplemental-delta-2026-12-10.md), [runtime/security](research/omnichannel-0.0.4-runtime-crosscheck-2026-12-10.md) |
| EzyMarketing plugin deep dive | [research/ezymarketing-deep-dive-2026-12-10.md](research/ezymarketing-deep-dive-2026-12-10.md) — 0.3.7→0.3.8 template-hardening diff/runtime evidence for arbitrary JPQL dynamic segments, workflow JavaScript, unsafe short URLs, conversion attribution, workflow executors, destructive/cross-plugin migrations, advertising economics and privacy boundaries; independent cross-checks: [artifact/migration](research/ezymarketing-03x-artifact-crosscheck-2026-12-10.md), [supplemental artifact](research/ezymarketing-03x-supplemental-delta-2026-12-10.md), [runtime/security](research/ezymarketing-0.3.8-runtime-crosscheck-2026-12-10.md) |
| Ezymail plugin deep dive | [research/ezymail-deep-dive-2026-12-10.md](research/ezymail-deep-dive-2026-12-10.md) — 0.3.3→0.3.4 template-hardening diff plus artifact/runtime evidence for server-side JAVASCRIPT/THYMELEAF execution, sensitive first-recipient template objects, queue/durability/resend semantics, suppression/unsubscribe/tracking boundaries, provider secret custody, media attachments and migration hazards; independent cross-checks: [artifact/migration](research/ezymail-03x-artifact-crosscheck-2026-12-10.md), [runtime/security](research/ezymail-0.3.4-runtime-crosscheck-2026-12-10.md), [runtime erratum](research/ezymail-0.3.4-runtime-erratum-2026-12-10.md) |
| Ezyarticle plugin deep dive | [research/ezyarticle-deep-dive-2026-12-10.md](research/ezyarticle-deep-dive-2026-12-10.md) — 1.5.8→1.5.9 narrow `fetch_post_by_id` summary diff plus artifact/runtime evidence for anonymous convert-content server-side execution, comment contentType execution/impersonation, stored HTML trust boundaries, extract-url redirect bypass, cross-admin title search, ownership/validation gaps, migrations, personalization and system-event contract mismatches; independent cross-checks: [artifact/migration](research/ezyarticle-laneA-artifact-crosscheck-2026-12-10.md), [runtime/security](research/ezyarticle-1.5.9-runtime-crosscheck-2026-12-10.md) |
| Ezyblog theme deep dive | [research/ezyblog-deep-dive-2026-12-10.md](research/ezyblog-deep-dive-2026-12-10.md) — 0.1.0→0.1.1 narrow release diff plus parent artifact/runtime evidence for inherited server-side content execution, stored comment/recent/menu DOM XSS, active `javascript:` custom links, error/search semantics, CDN/localStorage privacy and integration-copy corrections; parent-only cross-checks: [artifact](research/ezyblog-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/ezyblog-0.1.1-runtime-crosscheck-2026-12-10.md) |
| Ezyseo plugin deep dive | [research/ezyseo-deep-dive-2026-12-10.md](research/ezyseo-deep-dive-2026-12-10.md) — 0.1.0→0.1.2 dependency/UI diff plus parent artifact/runtime evidence for converter-script server-side execution, dummy-only validation, sitemap XML injection, destructive sparse settings PUTs, self-contained privileged write traversal plus conditional unauthenticated encoded `.xml` read traversal, non-atomic/stale-file hazards, scheduler semantics and crawler-facing boundaries; parent-only cross-checks: [artifact](research/ezyseo-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/ezyseo-0.1.2-runtime-crosscheck-2026-12-10.md) |
| Ezyrating plugin deep dive | [research/ezyrating-deep-dive-2026-12-10.md](research/ezyrating-deep-dive-2026-12-10.md) — 0.4.4→0.4.6 narrow release diff plus parent artifact/runtime evidence for stored feedback XSS, anonymous victim attribution, rating/action validation and cooldown gaps, destructive sparse settings writes, browser-side Excel fan-out, nontransactional aggregation, watermark/currency attribution limits, migration noise and privacy/retention boundaries; parent-only cross-checks: [artifact](research/ezyrating-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/ezyrating-0.4.6-runtime-crosscheck-2026-12-10.md) |
| Ezysupport plugin deep dive | [research/ezysupport-deep-dive-2026-12-10.md](research/ezysupport-deep-dive-2026-12-10.md) — 0.6.3→0.6.4 narrow password-metadata release plus parent artifact/runtime evidence for certbot shell injection, nginx traversal, domain-delete host-file impact, password ciphertext double-encryption, destructive sparse settings writes, public contact active-HTML storage, social URL validation gaps, migration noise, privacy and integration boundaries; parent-only cross-checks: [artifact](research/ezysupport-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/ezysupport-0.6.4-runtime-crosscheck-2026-12-10.md) |
| Consulting plugin deep dive | [research/consulting-deep-dive-2026-12-10.md](research/consulting-deep-dive-2026-12-10.md) — 0.1.6→0.1.7 zero-class-diff release plus parent artifact/runtime evidence correcting service/document/storage ownership and documenting registration spam/captcha bypass, active-HTML operator exposure, phone-cookie history oracle, raw catalog DOM-XSS sinks, document-category alias exposure, bootstrap side effects and migration/integration boundaries; parent-only cross-checks: [artifact](research/consulting-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/consulting-0.1.7-runtime-crosscheck-2026-12-10.md) |
| Lucky Wheel plugin deep dive | [research/lucky-wheel-deep-dive-2026-12-10.md](research/lucky-wheel-deep-dive-2026-12-10.md) — five-lane socket-game demo evidence correcting stock consumption, guest/session semantics, startup classpath, generated admin shells, hardcoded localhost client, packaging contamination, theme takeover, rate-limit and persistence/integration boundaries; parent-only cross-checks: [artifact](research/lucky-wheel-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/lucky-wheel-0.0.1-runtime-crosscheck-2026-12-10.md) |
| Task plugin deep dive | [research/task-deep-dive-2026-12-10.md](research/task-deep-dive-2026-12-10.md) — historical 0.0.1 parent artifact/runtime evidence for 119-route admin-only work management, non-authoritative project membership, KPI aggregation/carry-over corrections, duplicate progress and owner-validation gaps, campaign template/type mismatch, transactionality, migration and content-trust boundaries; parent-only cross-checks: [artifact](research/task-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/task-0.0.1-runtime-crosscheck-2026-12-10.md). Current release: [research/task-0.0.3-deep-dive-2026-12-13.md](research/task-0.0.3-deep-dive-2026-12-13.md) — 0.0.1→0.0.2→0.0.3 exact diff/runtime evidence for real project object permissions, broad MEMBER role, additive lead transfer, migration backfill/index noise, carried-forward KPI/output defects and adoption guardrails; parent-only cross-checks: [artifact](research/task-0.0.3-parent-artifact-crosscheck-2026-12-13.md), [runtime](research/task-0.0.3-runtime-crosscheck-2026-12-13.md) |
| EzyOA plugin deep dive | [research/ezyoa-deep-dive-2026-12-10.md](research/ezyoa-deep-dive-2026-12-10.md) — 0.4.4 parent artifact/runtime evidence for follow-up inbound-message enum crash, Telegram webhook-secret trust, server-side JavaScript, phone-based ZNS privacy egress, cloned-service DOM-XSS sink, exact payment-notification event contract, migration and transactionality boundaries; parent-only cross-checks: [artifact](research/ezyoa-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/ezyoa-0.4.4-runtime-crosscheck-2026-12-10.md) |
| Meeting plugin deep dive | [research/meeting-deep-dive-2026-12-10.md](research/meeting-deep-dive-2026-12-10.md) — 0.0.1 parent artifact/runtime evidence for split moderation across meeting/ezychat/provider token planes, non-durable kick, banned direct-chat posting, provider-failure JOINED residue, anonymous-user creation before passcodes, invitation/passcode positive controls, sparse-settings reset, room-policy non-inheritance/orphans, host-provisioning and media-token boundaries; parent-only cross-checks: [artifact](research/meeting-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/meeting-0.0.1-runtime-crosscheck-2026-12-10.md) |
| Ezychat plugin deep dive | [research/ezychat-deep-dive-2026-12-10.md](research/ezychat-deep-dive-2026-12-10.md) — 0.4.2 parent artifact/runtime evidence for strict socket auth/membership controls, MLS-shaped opaque E2EE orchestration, cross-channel device metadata enumeration, device-token reassignment, replayable webhook ingress, protected-media positive controls, notification claim-before-send loss, destructive settings replacement, support-widget privacy exposure, fragile socket startup and destructive migrations; parent-only cross-checks: [artifact](research/ezychat-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/ezychat-0.4.2-runtime-crosscheck-2026-12-10.md) |
| Ezylogin plugin deep dive | [research/ezylogin-deep-dive-2026-12-10.md](research/ezylogin-deep-dive-2026-12-10.md) — 0.4.9 parent artifact/runtime evidence for exact account enumeration, absent default lockout, strong TOTP/CLI positives, pre-2FA token persistence, plaintext/replayable browser OIDC codes and tokens, broken PAR, missing PKCE, non-rotating refresh tokens, cookie weaknesses, session/token divergence, migration and encryption-key-rotation boundaries; parent-only cross-checks: [artifact](research/ezylogin-parent-artifact-crosscheck-2026-12-10.md), [runtime](research/ezylogin-0.4.9-runtime-crosscheck-2026-12-10.md) |
| Graphql plugin deep dive | [research/graphql-deep-dive-2026-12-11.md](research/graphql-deep-dive-2026-12-11.md) — 0.3.3 parent artifact/runtime evidence for MCP inconsistent per-tool authorization and ai_tools-only public script publication, custom fetcher public-by-default Rhino execution, post-backed hot lifecycle, JPQL/native-SQL validation, sparse-settings scanner destruction, web MCP anonymous enablement, system-event/webhook custody, release key-rotation delta and migration boundaries; parent-only cross-checks: [artifact](research/graphql-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/graphql-0.3.3-runtime-crosscheck-2026-12-11.md) |
| Ezydefence plugin deep dive | [research/ezydefence-deep-dive-2026-12-11.md](research/ezydefence-deep-dive-2026-12-11.md) — 0.1.6 parent artifact/runtime evidence for exact blacklist/whitelist/rate/admin-IP enforcement, reverse-proxy XFF trust bypass, stored telemetry DOM-XSS chain, fail-open Rhino-backed region rules, fixed-window local rate limiting, monitored-service SSRF/condition/restart hazards, request-write privacy/amplification and noisy high-risk migrations; parent-only cross-checks: [artifact](research/ezydefence-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/ezydefence-0.1.6-runtime-crosscheck-2026-12-11.md) |
| Ezyaccount plugin deep dive | [research/ezyaccount-deep-dive-2026-12-11.md](research/ezyaccount-deep-dive-2026-12-11.md) — 0.2.4 parent artifact/runtime evidence correcting route/UI/membership claims and documenting dormant account HTML, sparse destructive writes, empty member-role registry, owner-scoped core positives, integrator-only activity/permission SPIs, ezycrm arbitrary self-meta exposure and credential-bearing CRM history, key-contract mismatch, phone-cookie and active-content boundaries; parent-only cross-checks: [artifact](research/ezyaccount-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/ezyaccount-0.2.4-runtime-crosscheck-2026-12-11.md) |
| Ezyai plugin deep dive | [research/ezyai-deep-dive-2026-12-11.md](research/ezyai-deep-dive-2026-12-11.md) — 0.2.0 parent artifact/runtime evidence correcting the thin route inventory and documenting execution-time tool-allowlist bypass, detail knowledge post-type bypass/numeric-code failure, masked-key endpoint redirection, broken stock admin chat, cross-plugin socket/MCP exposure, rich-description active HTML, package/supply-chain and paid-preview boundaries, sparse/numeric settings hazards, no-owned-table migration risks; parent-only cross-checks: [artifact](research/ezyai-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/ezyai-0.2.0-runtime-crosscheck-2026-12-11.md) |
| Ezyrag plugin deep dive | [research/ezyrag-deep-dive-2026-12-11.md](research/ezyrag-deep-dive-2026-12-11.md) — 0.0.7 parent artifact/runtime evidence correcting the thin route inventory and documenting controlled-provider ingestion/search positives, collection default/backend mismatch, nontransactional lifecycle/orphans, draft/private provider egress, cross-collection stale embeddings, credential redirection/log leakage, sparse settings and migration/backup boundaries; parent-only cross-checks: [artifact](research/ezyrag-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/ezyrag-0.0.7-runtime-crosscheck-2026-12-11.md) |
| Ezyvector plugin deep dive | [research/ezyvector-deep-dive-2026-12-11.md](research/ezyvector-deep-dive-2026-12-11.md) — 0.0.5 parent artifact/runtime evidence correcting the thin route inventory and documenting real cosine/HNSW persistence, fresh-install blank-key bypass, query-key log leakage, XFF/IP-allowlist limits, sparse-settings fail-open, validation and nontransactional partial writes, zero-id exact/index divergence, backfill poisoning, dead rollups/status lifecycle, deletion retention, backup/reconciliation and ezyrag HTTP integration boundaries; parent-only cross-checks: [artifact](research/ezyvector-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/ezyvector-0.0.5-runtime-crosscheck-2026-12-11.md) |
| Sites plugin deep dive | [research/sites-deep-dive-2026-12-11.md](research/sites-deep-dive-2026-12-11.md) — 0.0.4 parent artifact/runtime evidence correcting fleet-control assumptions and documenting shared-database self-registration, read-time heartbeat-loss semantics, arbitrary registered-URL credential egress, bounded ADMIN/NODE proxy chaining, positive local socket-monitor proxying, shared devops connector identity, destructive sparse writes, migration and backup/rollback boundaries; parent-only cross-checks: [artifact](research/sites-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/sites-0.0.4-runtime-crosscheck-2026-12-11.md) |
| Socket Monitor plugin deep dive | [research/socket-monitor-deep-dive-2026-12-11.md](research/socket-monitor-deep-dive-2026-12-11.md) — 0.0.3 parent artifact/runtime evidence correcting socket-monitor authorization and observability assumptions: token-only login, coarse accepted-role gate rather than feature-granular command authorization, seller-only denial/socket_management allowance, cross-zone admin-token login, sensitive topology/settings/thread exposure, broken networkTraffic/typo traffic math, persistent socket_management role bootstrap, migration/backup and Sites socket-proxy boundaries; parent-only cross-checks: [artifact](research/socket-monitor-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/socket-monitor-0.0.3-runtime-crosscheck-2026-12-11.md) |
| Logs Monitor plugin deep dive | [research/logs-monitor-deep-dive-2026-12-11.md](research/logs-monitor-deep-dive-2026-12-11.md) — 0.0.1–0.0.5 release archaeology plus parent artifact/runtime evidence correcting observability assumptions: authenticated-any-admin log disclosure, low-privilege arbitrary webhook egress/test delivery, destructive retention configuration, unmasked webhook URL, exact limit/beforeLineNumber pagination controls, blocked traversal with 500-shaped validation, no socket live-console API, no schema/migrations and backup/rollback boundaries; parent-only cross-checks: [artifact](research/logs-monitor-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/logs-monitor-0.0.5-runtime-crosscheck-2026-12-11.md) |
| Freestyle plugin/theme deep dive | [research/freestyle-deep-dive-2026-12-11.md](research/freestyle-deep-dive-2026-12-11.md) — 0.2.5–0.3.0 release archaeology plus parent artifact/runtime/browser evidence correcting reference-theme assumptions: behavioral inherited-controller theme, public draft/internal metadata disclosure by id, feature-gated admin writes, destructive sparse settings, orphan post/menu metadata, intentional active HTML, browser-confirmed stored comment DOM XSS and executable `javascript:` menu custom links, broken comment-author/menu-fallback behavior, no tables/migrations and manual rollback boundaries; parent-only cross-checks: [artifact](research/freestyle-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/freestyle-0.3.0-runtime-crosscheck-2026-12-11.md) |
| Markdown plugin deep dive | [research/markdown-deep-dive-2026-12-11.md](research/markdown-deep-dive-2026-12-11.md) — 0.2.0–0.2.6 release archaeology plus parent artifact/runtime/browser evidence correcting converter assumptions: identical unauthenticated public aliases, not-a-sanitizer active HTML/URL-scheme/full-document pass-through, browser-confirmed markdown-link execution in ezyarticle rendering, web-only 30000-char validation versus uncapped coarse admin API, empty-map variable disappearance, hidden ezyarticle coupling, no tables/migrations and manual rollback boundaries; parent-only cross-checks: [artifact](research/markdown-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/markdown-0.2.6-runtime-crosscheck-2026-12-11.md) |
| EzyBlockchain plugin deep dive | [research/ezyblockchain-deep-dive-2026-12-11.md](research/ezyblockchain-deep-dive-2026-12-11.md) — 0.0.1–0.0.4 release archaeology plus parent artifact/runtime evidence correcting indexing/wallet assumptions: public RPC URL disclosure, syntactic-only chain/RPC validation, controlled fake-chain scanning, local non-resuming scanner despite DB flag, no reorg/lease semantics, cursor-resetting chain edits, orphaning deletes, weak nonceless personal_sign wallet proof runtime-replayed across users, malformed-signature 500s, generated-schema rollback boundaries and narrow 0.0.4 template hardening; parent-only cross-checks: [artifact](research/ezyblockchain-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/ezyblockchain-0.0.4-runtime-crosscheck-2026-12-11.md) |
| PostgreSQL plugin deep dive | [research/postgresql-deep-dive-2026-12-11.md](research/postgresql-deep-dive-2026-12-11.md) — exact 0.0.1 artifact plus parent runtime/PostgreSQL 16 evidence correcting monitoring assumptions: migration-critical core SQL converter integration, positive first-party non-alter rehearsal, silent alter-history semantics, tinyint/JSON/index/regex/upsert conversion boundaries, sensitive read-only active-query dashboard, no data-copy or automated PostgreSQL backup/rollback; parent-only cross-checks: [artifact](research/postgresql-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/postgresql-0.0.1-runtime-crosscheck-2026-12-11.md) |
| Wordpress plugin deep dive | [research/wordpress-deep-dive-2026-12-11.md](research/wordpress-deep-dive-2026-12-11.md) — exact 0.1.4 artifact, release diff 0.1.0→0.1.4, and disposable-runtime evidence correcting migration assumptions: not a turnkey migration, silent partial migration with final `MIGRATED`, `term_taxonomy_id` lookup defect, raw active HTML preservation, copied hashes/no reset flow, role-blind admin import risk, plaintext/page-source JDBC credential custody, no-op reconnect while connected, stock `POSt` UI failure, 14 public media mappings, traversal blocked but arbitrary configured-root exposure; parent-only cross-checks: [artifact](research/wordpress-parent-artifact-crosscheck-2026-12-11.md), [runtime](research/wordpress-0.1.4-runtime-crosscheck-2026-12-11.md) |

### Strategy and architecture analysis

| Goal | Guide |
|---|---|
| **Build YOUR idea on Ezy — the use-case series** | [use-cases/README.md](use-cases/README.md) — start here: booking, client portal, courses, VN infrastructure, unit economics |
| Booking/scheduling deep-dive | [use-cases/booking-scheduling.md](use-cases/booking-scheduling.md) |
| Client portal/clientflow deep-dive | [use-cases/client-portal.md](use-cases/client-portal.md) |
| Course + community deep-dive | [use-cases/course-community.md](use-cases/course-community.md) |
| Vietnam payments/Zalo/e-invoice infrastructure | [use-cases/infrastructure-vietnam.md](use-cases/infrastructure-vietnam.md) |
| Unit economics + GTM evidence | [use-cases/unit-economics.md](use-cases/unit-economics.md) |
| Market landscape evidence (superseded framing, data still valid) | [use-case-consulting.md](use-case-consulting.md) |
| **Multi-instance federation (peer-to-peer vs hub-and-spoke)** *(mixed — primary B)* | [federation-architecture-review.md](federation-architecture-review.md) |
| Booking domain design reference (586-line product teardown) | [research/booking-domain-deep-design.md](research/booking-domain-deep-design.md) |

---

## The knowledge base (reference)

Track B items establish verified truth/mechanism/gaps; Track A items guide an operational task.

- **[Feature matrix](feature-matrix.md)** *(Track B)* — the capability lookup: what each plugin
  verifiably does, machine-readable.
- **[Environment sync](environment-sync.md)** *(Track A)* — moving content, configuration, and whole
  instances between local/dev/staging/prod: promotion, replication, cloning, drift, seeding,
  and the unified go-live ordering.
- **[Maintenance playbook](maintenance-playbook.md)** *(Track A, mixed)* — upgrades, migrations, recovery,
  and the default-OFF appender census.
- **[Verification playbook](verification-playbook.md)** *(Track B)* — how every plugin was verified.
- **[Core 1.6.3 runtime runbook](verification/ezyplatform-1.6.3-runtime-runbook.md)** *(Track B)* — live full-install evidence for lifecycle semantics, GraphQL/Rhino security, data appenders, plugin route inventory, and theme activation/rendering.
- **[Open questions](open-questions.md)** *(Track B)* — the registry of what's still unknown.
- **[Plugin catalog](plugins/README.md)** *(Track B)* — 40 free marketplace plugins on core 1.6.1,
  each with a verified profile: modules, tables, routes, reuse patterns.
- **[Deep research](research/ezyplatform-deep-research.md)** *(Track B)* — EzyPlatform extension
  points and their limits, for plugin developers.
- **[Young Monkeys projects](research/youngmonkeys/index.md)** *(Track B)* — notes on the underlying
  libraries (ezyfox, ezyhttp, ezyplatform…).
- **[Blog knowledge base](research/ezyplatform-blogs/README.md)** *(Track B)* — indexed background
  articles (large).
- **Skills** *(Track A)* — the actionable how-to lives in `skills/upstream/*/SKILL.md`:
  - `ezy-new` scaffold a content project · `ezy-sync` server→local · `ezy-publish` local→server
  - `ezy-author` write pages · `ezy-verify` preview/check · `ezy-media` / `ezy-i18n` / `ezy-mail`
  - `ezy-develop` Java theme/plugin · `ezyplatform-install` install from scratch · `ezy-admin-customize`
- **Skill deep-dives** *(Track B)* — evidence-verified analysis of individual marketplace *skills*
  (what they do, how they work, whether their API assumptions hold), in [`docs/skills/`](skills/README.md).
  Currently: [`ezyplatform-mail-server-check`](skills/ezyplatform-mail-server-check.md) (+
  `ezyplatform-ezylogin-cli-login`) — the diagnostic/CLI-auth pair new to the skill library 2026-12-02;
  [`ezyplatform-mail-server-setup`](skills/ezyplatform-mail-server-setup.md) — the live-site setup half pinned 2026-12-15 with artifact/bounded-dry-run boundaries.

## Core concepts in one paragraph each

**Two project kinds.** Content projects (pages/fragments/media, synced over HTTPS
via the admin API — works against any reachable instance including Docker prod)
and Java theme/plugin projects (need a native install for the build loop, deploy
to prod as a zip or baked image). See [project-development](project-development.md).

**The golden image + template.** Production instances are deployed from a private
"golden" Docker image plus a Dokploy template, giving isolated, reproducible,
memory-tuned instances. See [dokploy-deployment](dokploy-deployment.md).

**The volume rule.** Docker populates a named volume only on first start — redeploying
never upgrades an existing instance's files, and `down -v` destroys data. This drives
both the backup and the upgrade procedures. See [backup-restore](backup-restore.md).

**The safety model.** No default admin anywhere; `/setup-admin` creates the first one.
Secrets are never committed. Every content write is dry-run-first with backup.
See [SECURITY.md](../SECURITY.md).

## Contributing / improving this knowledge base

Found a gap or an error? The plugin docs and research notes follow an
evidence-honesty convention: claims cite verified runtime evidence, and static
analysis is never presented as functional testing. Match that when editing.
Open a PR; for the multi-plugin architecture topics, coordinate with open work
(e.g. PR #47) first.
