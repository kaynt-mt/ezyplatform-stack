# Use-case integration references — how to build YOUR idea on EzyPlatform

> **Foundation first.** Before these deep dives, read the maintainer's own reuse
> guidance — it is the canonical quick answer and these documents assume it:
> [`../../skills/upstream/ezy-develop/references/plugins.md`](../../skills/upstream/ezy-develop/references/plugins.md)
> maps business-need → plugin → tables-to-reuse and even works through examples that
> overlap these archetypes directly (a spa booking, courses, a job board — showing how
> each composes from `ecommerce`/`ezyarticle`/`ezy_data_mappings` instead of new tables);
> and [`../../skills/upstream/ezy-develop/SKILL.md`](../../skills/upstream/ezy-develop/SKILL.md)
> step 6 is "look at what exists; do not invent tables or classes that already exist".
> **These use-case documents are the deep, evidence-verified analysis layer on top of
> that foundation** — they verify what each plugin mechanically gives you, expose the
> limits and gaps the maintainer does not document, and cost the custom work honestly.
> Use the maintainer's ladder for the first-cut mapping; use these for the real depth.
> See [../../AGENTS.md](../../AGENTS.md) "leverage before research".

**This is not a proposal of what to build.** This is reference material for when you
(or your agent) already have an idea — a booking app, a course platform, a client
portal, whatever — and need to answer: *"How do I build this on EzyPlatform? Which
plugins do I use? What do they give me mechanically? Where are their limits? What
must I build myself, and how hard is that really?"*

Each document is a deep integration analysis for one application archetype:

| Reference | Use when your idea is... |
|---|---|
| [booking-scheduling.md](booking-scheduling.md) | Appointments, class booking, service scheduling (salons, clinics, tutors, studios, consultants — anything time-slot based) |
| [client-portal.md](client-portal.md) | Managing client work end-to-end: proposals, contracts, projects, invoices (agencies, freelancers, service businesses) |
| [course-community.md](course-community.md) | Selling knowledge: courses, memberships, learning communities (creators, educators, coaches) |
| [infrastructure-vietnam.md](infrastructure-vietnam.md) | **Read this regardless** — payment rails (MoMo/ZaloPay/VietQR reconciliation), Zalo ZNS integration, e-invoice compliance for the Vietnamese market |
| [unit-economics.md](unit-economics.md) | The business model layer: monetization model economics, SMB pricing evidence, churn math, GTM channel evidence |

Plus the cross-cutting references:
- [../plugins/integration/](../plugins/integration/) — per-plugin deep dives (what each plugin exposes mechanically)
- [../plugin-integration-playbook.md](../plugin-integration-playbook.md) — core integration primitives (auth, events, notifications, media, batch jobs, transactions)
- [../federation-architecture-review.md](../federation-architecture-review.md) — multi-instance federation when one instance isn't enough

---

## How to use these documents

**Step 1.** Find the archetype closest to your idea. Most operational apps are a
combination of 1-2 archetypes plus domain-specific data (e.g., a yoga studio app =
booking-scheduling + membership payments; a tutoring center = booking + course-community
lite).

**Step 2.** Read the capability map for that archetype. It decomposes the archetype
into its required capabilities and answers for each: **which plugin provides it,
through what mechanism, at what maturity, with what limits.**

**Step 3.** Read the gap analysis. This is the honest part: what does NOT exist,
how hard is it to build (with reasoning, not just "medium"), and what design decisions
you'll face. The gap analysis includes the domain entity model you need — extracted
from how the best global products implement the same domain.

**Step 4.** Read the integration architecture section — concrete composition recipes
with actual plugin APIs, event names, SPI interfaces, and the order operations must
happen in.

**Step 5.** Use the effort estimates for planning — they are broken down per component
with assumptions stated, not single hand-wavy numbers.

---

## The capability vocabulary — what "Ezy provides X" actually means

EzyPlatform is a **plugin-composition platform**: capabilities come from plugins
composed into one runtime sharing one database. When these documents say a capability
"exists", they mean one of four increasingly-weak levels:

| Level | Meaning | Example |
|---|---|---|
| **L1 — Turnkey** | Exists, mature, works out of the box after install + admin config | User registration/login (ezylogin), templated email (ezymail), product catalog + cart + checkout (ecommerce) |

> **⚠ Correction on ezyarticle (verified 2026-12-01):** it is frequently cited as L1-turnkey, but that is true only of the **content engine** (CRUD, taxonomy, versioning, feeds). **Rendering is NOT turnkey** — with only the stock `welcome` theme, no content routes register and every page falls through to the HTTP-200 catch-all shell. You must install+activate an ezyarticle-aware theme (`freestyle`/`ezyblog`/`consulting`) or implement the page-fragment contract in a custom theme before any content renders. Treat ezyarticle as **L1-engine + L2-rendering**: the engine is turnkey, the rendering requires a deliberate theme step. The exact verified steps (including the jar-layout trap that causes 500s and the one-active-theme requirement) are in the [builder runbook in ../plugins/ezyarticle.md](../plugins/ezyarticle.md) — once the theme is correctly installed, rendering works out-of-the-box with no manual seeding.
| **L2 — API-ready** | Exists with documented API/SPI surface; you integrate programmatically | Payment gateway integration (PaymentService SPI), order status events, customer records (ezycrm), workflow automation (ezymarketing) |
| **L3 — Partial** | Exists but missing pieces you'll hit within the first week | Invoicing (template exists, PDF pipeline unclear), subscriptions (tables + CRUD exist, renewal automation unverified), community chat (ezychat exists but no course-specific structures) |
| **L4 — Absent** | Does not exist in any form; you build it as a custom plugin | Booking/scheduling engine, course player + progress tracking, quiz engine, proposals/client portal |

**Every capability in these documents is tagged with its level.** The level determines
your real work more than anything else: L1 is configuration, L2 is integration code,
L3 is completion work, L4 is genuine product development.

---

## The five platform-level truths that shape every use case

These come from the runtime-verified capability inventory. They apply regardless of
what you build:

1. **Silent failure is the platform's biggest operational risk.** Ezymail with an
   empty SMTP host fails silently. Ezymarketing needs ~11 background processors running
   or nothing happens — no error, just absence. Ecommerce relies on background
   processors for indexing, commissions, stock. *Every deployment needs a processor-health
   checklist and monitoring, regardless of use case.*

2. **The payment SPI is the monetization engine, and it's well-designed.**
   `PaymentService` is a documented interface (createPaymentUrl, verify callback params,
   extract order, verify amount, clone for multi-account). Implementing Vietnamese
   gateways (MoMo/ZaloPay/VietQR-aggregators) is a bounded, well-understood task —
   and it's what unlocks the transaction-fee monetization model that Vietnamese SMEs
   actually accept.

3. **Identity is solved and strong; authorization is your job.** EzyLogin gives you
   registration, login, social, SSO (full OIDC provider!), 2FA, CLI-PKCE. But
   `@EzyFeature` is a permission flag, not resource ownership — *your plugin always
   authorizes its own business data* ("does this booking belong to this user?").

4. **Events are in-process, not durable.** Cross-plugin composition uses the event bus,
   but events die with the process and don't cross servers. Money-critical or
   legally-relevant side effects need your own outbox table + checkpointed processor
   (the platform's `AdminDataAppender` pattern is built for exactly this).

5. **The operational complexity scales with plugin count.** The heavy plugins (task,
   meeting, ezymarketing) pull large dependency closures. Depending on `task` pulls
   ~7 plugins. That's fine when you want the whole stack — disproportionate when you
   need one feature. The dependency-cost table in each use-case doc tells you what
   each choice actually costs.

---

## The meta-pattern: how operational SaaS composes from Ezy capabilities

Across all archetypes, the same composition skeleton appears. Understanding it once
makes every use-case doc predictable:

```
YOUR CUSTOM PLUGIN (the domain core)
  ├─ domain entities + state machines      ← ALWAYS custom (it's your product)
  ├─ domain-specific screens               ← ALWAYS custom
  └─ domain algorithms                     ← ALWAYS custom
        │
        ▼ composes with
IDENTITY       — ezylogin + ezyaccount      (L1: who users are, their profiles)
COMMERCE       — ecommerce                  (L1/L2: catalog, cart, orders, payments)
COMMUNICATION  — ezymail + ezymarketing     (L1/L2: templated mail, automation)
CRM            — ezycrm                     (L2: customer records, lifecycle)
CONTENT        — ezyarticle + a theme       (L1 engine / L2 rendering: pages, posts, marketing content — needs an aware theme to render)
OPERATIONS     — ezysupport                 (L2: contact intake, captcha, FAQs)
REALTIME       — ezychat / meeting          (L2/L3: chat, video — maturity varies)
```

**The invariant:** your custom work concentrates in the domain core (entities, state
machines, screens, algorithms). Everything around it — identity, payments, email,
CRM, content — composes from existing plugins. The ratio determines effort: booking
needs a compact domain core (fast); courses need a large one (slow).

**The trap to avoid:** letting domain logic leak into the wrong layer. Don't fork
ezymail to change an email — override the template. Don't fork ecommerce to change
payment behavior — implement the PaymentService SPI. Don't build user management —
use ezylogin. The plugin system is designed for composition; fighting it costs
months, using it costs days.
