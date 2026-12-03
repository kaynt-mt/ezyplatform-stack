# Plugin selection guide — reuse-first

> **Track A — how-to / using / operating.** Operational/decision procedure: answers "how do I choose what to reuse?" For the verified per-plugin evidence it rests on, see the Track B docs in the [docs index](README.md#the-two-research-tracks).

When you build a new plugin or feature, the first question is never "how do I
build this?" but **"what already exists that I can reuse or compose?"** This
guide is the detailed reference for that decision: what each reusable plugin
actually provides, what it costs (dependencies), how to integrate with it, and
when to build your own instead.

This is a **selection** guide, not a per-plugin profile. For verified
runtime details read the individual profiles in [plugins/](plugins/README.md);
for the architecture rules of running many plugins together read
`plugins/coexistence.md` and `research/core-service-reuse-boundaries.md`.
**Once you've chosen what to reuse, read
[plugin-integration-playbook.md](plugin-integration-playbook.md)** — it shows
exactly how to integrate (which class to extend, which service to inject, which
annotation, and the gotchas) for each core capability. Then go deeper with the
per-plugin integration guides:

| Deep-dive | Plugins covered |
|---|---|
| [plugins/integration/identity.md](plugins/integration/identity.md) | EzyLogin + EzyAccount — auth, OAuth2/SSO/CLI-PKCE, profile, members |
| [plugins/integration/mail-marketing.md](plugins/integration/mail-marketing.md) | EzyMail + EzyMarketing — templated mail, campaigns, workflows, conversion events |
| [plugins/integration/commerce.md](plugins/integration/commerce.md) | Ecommerce — products, orders, PaymentService/DeliveryService SPI, vouchers, cart APIs |
| [plugins/integration/work-plugins.md](plugins/integration/work-plugins.md) | ezysupport + ezycrm + task + meeting — contact pipeline, captcha, CRM, project mgmt, video meetings |

---

## 1. The reuse-first decision order

Work down this list. Stop at the first level that genuinely fits — do not jump
to building your own because reuse feels boring.

1. **A marketplace plugin already does it.** Install + configure, no code.
   Often the entire answer.
2. **A marketplace plugin does it but needs extending.** Subclass its base
   controllers, wrap its templates, inject its services. Never edit its files.
3. **Core services/tables** (`ezy_settings`, `ezy_data_meta`, `ezy_user_meta`,
   media, notifications) cover the data need. See the reuse-boundaries framework.
4. **Another plugin's tables/services** via its public API or injected services.
5. **A new table/module of your own** — only when nothing above fits.

The cost of level 5 is high and recurring: schema migrations, activation
ordering, upgrade paths, and coexistence with every sibling plugin. Treat it as
the last resort, not the default.

---

## 2. The dependency graph (what costs what)

Every plugin you depend on drags in its transitive closure at runtime. Know the
closure before you declare `dependencies=` — a heavy closure makes your plugin
expensive to adopt and hard to deploy.

**Foundations (no runtime deps):**
- `ezyarticle` — content/pages/posts/taxonomy/publishing. Almost everything builds on it.
- `ecommerce` — catalog/stores/carts/orders/checkout. Independent foundation.

**Layer 1 (depend on a foundation):**
| Plugin | Depends on | 
|---|---|
| `ezymail` | ezyarticle |
| `ezyaccount` | ezyarticle |
| `ezychat` | ezyarticle (+ socket) |
| `ezyseo` | ezyarticle |

**Layer 2:**
| Plugin | Depends on |
|---|---|
| `ezylogin` | ezyarticle, ezymail |
| `ezysupport` | ezyarticle, ezymail |
| `ezycrm` | ecommerce, ezyarticle, ezymail |
| `ezyrating` | ezyarticle, ecommerce, ezymail |
| `ezypayment` | ecommerce |

**Layer 3 (heavy — know what you're pulling in):**
| Plugin | Depends on | Full closure |
|---|---|---|
| `ezymarketing` | ecommerce, ezyarticle, ezymail, ezysupport | + all of those |
| `task` | ecommerce, ezymarketing | + ezymarketing's closure; **add `ezyrating` for a clean boot log** |
| `meeting` | ecommerce, ezychat (admin); ezyaccount, ezychat, ezylogin (web) | + ezylogin's closure |

**Key insight:** installing `task` pulls in nearly the whole business stack
(ecommerce + ezymarketing + ezysupport + ezymail + ezyarticle, plus ezyrating
for clean logs). If you only need a small piece of task-like functionality,
depending on `task` is disproportionate — but if you need project management,
reusing it is far cheaper than rebuilding.

---

## 3. What each reusable plugin actually gives you

These are the plugins most worth reusing, with the integration surface you
actually call. (Maintainer note: the upstream team is actively improving the
**mail server** and **meeting** — expect these to gain capability over time;
design integrations against their stable contracts, not internals.)

### ezylogin — identity, SSO, sessions
- **Gives:** full sign-in infrastructure — local accounts, OAuth2/OIDC providers
  (Google, Facebook, custom), SSO server + client, JWT access/refresh tokens,
  2FA (email code), user sessions, CLI authorization.
- **Integration surface:** JSON APIs under `/ezylogin/api/v1/...`; interceptors
  `EzyLoginAuthenticationInterceptor`; services `JwtService`, `LoginOauth20Service`.
- **Reuse for:** any feature needing member sign-in, social login, SSO, or token
  auth. **Almost always reuse** — do not build your own auth.
- **Gotcha:** it ships no browser routes for `GET /login`/`GET /register` — those
  are theme integration building blocks around the JSON APIs. Your theme renders
  the forms. (The QA fixture `--browser-auth` is for testing only, not product UI.)
- **Note:** depends on ezymail (for activation/reset emails). Keep resource
  authorization separate — authentication establishes *who*, your plugin decides *what*.

### ezymail — templated mail + delivery tracking
- **Gives:** mail templates, drafts, delivery tracking, click/read/unsubscribe
  tracking, Gmail API + SMTP delivery services.
- **Integration surface:** `AdminSendTemplatedMailEventHandler` /
  `SendTemplatedMailEventHandler`, `MailDeliveryServiceManager`.
- **Reuse for:** outbound templated email. **Reuse the transport; own the queue**
  if you need digests, suppression, retry, unsubscribe-token logic.
- **Critical caveat (from reuse-boundaries):** ezymail is often a **transitive**
  presence, not a declared contract. Do not bind to its internals or auto-detect
  it — depend on the platform mail sender behind an opt-in switch, and make
  ezymail-specific features an optional adapter. Test with simulated SMTP.
- **Gotcha 16:** after install the default delivery service is SMTP with an empty
  host — every mail lands as `SEND_ERROR` with no alert. Configure delivery before
  relying on it.

### ezymarketing — campaigns, ads, automation, short links
- **Gives:** advertisements, campaigns, participant segments, **follow-up workflow
  automation** (triggers → steps → participants), conversion event tracking,
  shortened URLs, cost/statistics.
- **Integration surface:** event handlers `AddConversionEventEventHandler`,
  `CreateShortedUrlEventHandler`, `AdminSendEmailToOneUserWorkflowHandler`,
  `AdminJavascriptWorkflowHandler`; web APIs for ads/conversion.
- **Reuse for:** marketing automation, campaign emails, conversion tracking,
  short links. The **workflow engine** is the hidden gem — a trigger/step/participant
  automation system you can reuse for drip sequences.
- **Cost:** heavy closure (ecommerce + ezysupport + ezymail + ezyarticle).
- **Note:** task's KPI system is tied to ezymarketing channels.

### task — Jira-style project management
- **Gives:** projects, drag-drop boards (5 auto columns), backlogs, sprints,
  epics, issues, releases, KPI system, campaign integration.
- **Integration surface:** `/task/api/v1/projects|issues|sprints|kpi-*` APIs;
  repositories/services in the SDK. Admin-side tool — web lane is data-only.
- **Runtime-verified facts:** strict enum validation (`SOFTWARE`/`BUSINESS`,
  uppercase), `rank_order` for drag-drop, `issue_number` auto, board columns
  auto-created. Migrations run once, don't re-run.
- **Reuse for:** internal work management. But note — you're building your own
  task plugin (`ezy-task-plugin`); study this one as a reference for schema and
  patterns, and to decide what to reuse vs reinvent.
- **Cost:** heaviest closure. Add `ezyrating` or every boot logs a
  `TypeNotPresentException` (gracefully skipped, but noisy).

### meeting — online meetings (LiveKit/Jitsi)
- **Gives:** meeting rooms, participants, invitations, notes, transcripts, guest
  registration, virtual backgrounds — over LiveKit or Jitsi.
- **Integration surface:** `/api/v1/meeting/meetings/...` APIs, provider services
  `LiveKitMeetingProviderService`/`JitsiMeetingProviderService`. Admin bundles
  LiveKit/Jitsi install endpoints.
- **Reuse for:** any video/meeting feature. The maintainer is **actively improving**
  this — prefer integrating over building your own WebRTC.
- **Caveat:** real A/V needs a LiveKit or Jitsi server — a 200 on the list screens
  does not prove media connectivity. Verify the provider end-to-end.

### ezycrm / ezysupport / ecommerce — business data
- **ezycrm:** customers, staff assignments, groups, history. Forms/filters/history
  patterns worth copying even without a runtime dependency.
- **ezysupport:** contact forms, FAQs, recruitment, support content. Powers the
  Contact Us flow. **`PUT /ezysupport/api/v1/settings` replaces the whole form**
  (gotcha 15) — read all fields first.
- **ecommerce:** catalog/stores/carts/orders/checkout. A foundation many business
  plugins build on; its `products`/`orders` tables are reusable structure.

### ezyaccount / ezychat — member features
- **ezyaccount:** member account UI + API (profile, settings pages).
- **ezychat:** channels, conversations, realtime chat (socket-plugin + socket-app).
  Needed by meeting's web lane. Add only for realtime needs — keep an authoritative
  read path off the socket.

---

## 4. Selection by what you're building

A fast lookup. For each common need, the reuse-first answer:

| You're building | Reuse first | Then extend | Build own only if |
|---|---|---|---|
| Member sign-in / social login | **ezylogin** | theme the login/register forms | never — auth is core |
| Sending templated email | **ezymail** transport | own queue for digests/retry | you need a full mail server |
| Marketing automation / drip campaigns | **ezymarketing** workflow engine | custom workflow handlers | niche logic it can't express |
| Conversion/analytics tracking | **ezymarketing** conversion events | custom event handlers | — |
| Short links | **ezymarketing** shorted urls | — | — |
| Internal work/project management | **task** (or your own ezy-task-plugin) | KPI/campaign integration | you need a different model |
| Video meetings | **meeting** + LiveKit/Jitsi | provider config | you need a different provider |
| CRM / customer management | **ezycrm** | custom fields/groups | fundamentally different domain |
| Support/contact/FAQ | **ezysupport** | custom templates | — |
| Selling products / orders | **ecommerce** + ezypayment | extend checkout | non-commerce domain |
| Content pages / blog / SEO | **ezyarticle** + ezyseo (+ ezyblog theme) | custom post types | — |
| Realtime chat / live updates | **ezychat** (socket) | socket handlers | non-realtime (use REST) |
| Member reviews / ratings | **ezyrating** | — | — |

---

## 5. The integration rules (so reuse actually works)

Reusing a plugin is only safe if you integrate through the right surface. These
rules come from the coexistence and reuse-boundaries guides:

1. **Depend through `module.properties` `dependencies=` — direct only.** Declare
   only what you use directly; the platform resolves the transitive closure. If
   you use ezylogin, declare `dependencies=ezylogin` — do not also redeclare
   ezymail just because ezylogin needs it.
2. **Install the closure in the runtime before your artifact.** Native link-time
   compile can succeed against an empty home while Docker activation fails —
   install direct marketplace deps (plus closure) in the target runtime first.
3. **Integrate across plugins via versioned REST + scoped tokens by default,**
   not compile-time coupling. Use signed webhook/outbox events for reactive
   composition. Avoid circular `dependencies=`. See coexistence §8.
4. **Treat transitive plugins as unstable contracts.** ezymail (and anything
   pulled in transitively) is not a guaranteed presence — depend on the platform
   abstraction behind an opt-in switch, make plugin-specific features optional
   adapters.
5. **Reuse identity, keep authorization separate.** ezylogin/core tells you who
   the user is; your plugin authorizes access to its own business data. Don't let
   admin cookies authenticate web-member routes.
6. **Never edit installed plugin files.** Extend via subclassing, template
   overrides, event handlers. Editing is lost on upgrade and flagged as tampering.
7. **Reuse core storage even when you own the pipeline.** If you build a custom
   upload or notification flow, still store media in `ezy_media`/core folders and
   mirror into core notifications so the platform stays coherent.

---

## 6. When reuse is wrong

Reuse is the default, not a religion. Build your own when:

- **The contract genuinely doesn't fit.** Core notifications have no idempotency/
  dedup/ACL-filter — if you need those, own the pipeline (and optionally mirror
  into the core inbox). This is *justified specialization*, not a smell.
- **The dependency cost exceeds the value.** Depending on `task` (and its heavy
  closure) to reuse one small table is disproportionate.
- **You need distributed/durable semantics core doesn't provide.** Internal event
  managers are in-process dispatch, not a durable queue; `AdminDataAppender` is a
  batch facility, not distributed cron. Own those when correctness requires it.
- **It's a hard circular dependency.** Compose through APIs/events instead.

In every case, stay a good host citizen: namespace your routes/CSS/JS, scope
service workers to your prefix, reuse core identity, and keep the durable audit
log in your own tables. See `plugins/coexistence.md`.

---

## 7. A note on the upstream roadmap

The maintainer is actively improving the **mail server** and **meeting**. Two
practical consequences:

- **Prefer their stable contracts over internals** — an integration bound to a
  stable API/versioned surface survives their upgrades; one bound to a transitive
  internal or event handler breaks.
- **Re-evaluate reuse before building in those areas** — if you're about to build
  mail or meeting features, check the current marketplace version first; the gap
  you were about to fill may already be closed upstream.

Always verify the current behavior on your pinned runtime (1.6.1) before relying
on any of this — the profiles are point-in-time evidence, not guarantees.
