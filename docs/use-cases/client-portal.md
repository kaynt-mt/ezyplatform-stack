# Client portal / clientflow on EzyPlatform — integration analysis

**Read this if your idea manages client work end-to-end** — proposals, contracts,
projects, invoices, payments, client communication. Target shapes: agencies,
freelancers, photographers, wedding studios, consultants, contractors, event
service businesses. The reference products this analysis distills: HoneyBook (HB),
Dubsado (DUB), Plutio (PLU), Moxie, Sprout Studio (SD) — cited throughout by
abbreviation. Verticals: this is the "clientflow" category — what HoneyBook
calls the space between inquiry and final payment.

This is reference material, not a proposal. It answers: *what does a clientflow
system actually require, what does EzyPlatform give you toward it, what must you
build yourself, and how hard is that really?*

> **REUSE-FIRST REVISION (2026-11-30):** per [../integration-surfaces.md](../integration-surfaces.md):
> payment collection per installment re-baselines against ezypayment's existing
> SePay/Pay2S machinery (verify first — see infrastructure-vietnam.md §8.0), and
> Zalo/ZNS delivery against ezyoa. Additionally: the **inbound event bridge +
> Rhino script handlers** cover an interesting clientflow-specific pattern —
> external systems (bank-transfer reconciliation, e-invoice providers) pushing
> "payment detected" events into the platform, where script handlers update
> installment state. That glue no longer requires Java in simple cases. The
> smart-file engine, contract invariants, payment-plan arithmetic, and the
> automation branching layer remain genuinely custom — they are this product's
> substance. Reuse note for §5: Vietnamese contract templates as content — the
> entire template library can be authored and versioned as ezyarticle posts/pages
> rather than a custom content system.

---

## 1. What you are actually building — honest scope assessment

A client portal looks deceptively simple — "CRM plus invoices plus a login for
clients" — but the reference products reveal the real shape: **the document IS
the application**. The proposal/contract/invoice pipeline is a stateful document
machine where:

- A **smart file** (HB's term, now the industry standard concept) is not a PDF —
  it is an interactive multi-page application the client walks through: intro →
  service selection with live cart totals → questions whose answers write into
  contract smart fields → scheduler → contract with e-signature → invoice →
  payment. One artifact carries the entire transaction.
- **Everything is relative-date arithmetic.** Payment plan installments are
  "50% on signing, 25% two weeks before the event, remainder on delivery." Invoice
  reminders are "3 days before due." Automation waits are "hold until contract
  signed." Your date engine is the product's beating heart.
- **Documents have legal state.** Dubsado: exactly ONE primary contract per
  project plus unlimited sub-agreements; HTML email embedding is banned for
  contracts (legal validity requires a stable document); **editing a signed
  contract invalidates the signature and forces re-signing**. Payment plan copies
  diverge from templates — once a client signs, their copy is frozen.
- **Abandonment is the norm, not the exception.** Smart files sit half-completed;
  the business watches per-page progress in an activity feed; automation exists
  largely to chase unfinished documents.

The honest scope verdict: **clientflow is a large-surface-area product** — more
screens than booking, less algorithmic depth. There is no availability-computation
engine, no concurrency-critical slot invariant. The depth is in document state
machines, template interpolation, payment plan arithmetic, and automation
branching. Vietnam context makes this the emptiest vertical in the market (§8).

---

## 2. Capability map — what exists vs what you build

Legend — **L1** turnkey / **L2** API-ready / **L3** partial / **L4** absent.

### 2.1 The domain core — nearly all L4

| Capability | Level | What it really involves |
|---|---|---|
| Contact/lead model | L4 | Contact entity with alternative contacts, custom fields, portal-access flag. Lead capture: HB's lead forms ARE inquiry intake — they create projects directly with UTM attribution captured. Your lead form is a public-facing structured intake machine, not a contact-us form |
| Smart file / document engine | L4 | The core invention. Multi-page interactive documents: static content blocks, service-selection blocks with live pricing arithmetic (client picks items, totals update), question blocks whose answers interpolate into downstream contract text, scheduler embeds, contract blocks with signature capture, invoice blocks, payment blocks. Ordered pages with per-page completion state visible to the business |
| Proposal/package model | L4 | HB: static + dynamic service blocks. DUB: package elements. PLU: interactive pricing tables where clients configure quantities/options. All three models = priced-item-groups with selection rules (required/optional, quantity ranges, min/max selection counts) |
| Contract engine | L4 | Smart-field interpolation (client data + answers → template slots), exactly-one-primary-contract rule, sub-agreements, signature capture, the edit-invalidates-signature invariant, versioned copies frozen at signing. No HTML email embedding — contract viewed in stable rendered form |
| Invoice & payment plans | L4 | Installment templates: Fixed date / Relative-to-event date / TBD dates; Divide-equally / Percentage / Fixed-amount splitting. Paid installments lock against template edits. Copies diverge from templates post-issuing. Autopay optional/required per invoice |
| Project/job container | L4 | The container unifying documents, communication, files, status pipeline. Project stages are your pipeline CRM view |
| Client portal itself | L4 | Per-client authenticated space: their documents, invoices, payment methods, files, messages, project status. Portal visibility is a per-field permission matrix — and "preview as client" is table-stakes tooling for the business |
| Forms beyond intake | L4/L3 | Questionnaires, feedback forms, booking-adjacent forms. **Critical gap in the reference products: neither DUB nor HB has conditional logic in forms** — differentiation opportunity, technically modest (client-side show/hide rules + validation graph) |
| Time tracking | L4 | Timer + manual entries, billable flags, invoice generation from unbilled time. Simple mechanics, tedious UI |
| Automation engine | L3-partial | See §4 — ezymarketing covers part of this. HB Automations 2.0 has real conditional branching + waits; DUB flows are linear with Hold-Until AND-composition. The bar you must clear is branching + waits + document-state triggers |

### 2.2 What EzyPlatform composes around your core

| Capability | Level | Plugin + mechanism | Limits |
|---|---|---|---|
| Client/staff identity | **L1** | ezylogin — clients get real accounts for the portal; portal-access flag controls who may log in | Client accounts in clientflow are sparse — most interact through signed email links without ever setting passwords. Design for link-first, account-optional (verify guest flows **[VERIFY]**) |
| Templated email | **L1** | ezymail — every document delivery, reminder, receipt | Empty-SMTP silent failure applies — monitoring mandatory |
| Payment collection | **L2** | PaymentService SPI — VN reality: VietQR prepayment per installment (infrastructure-vietnam.md). HB's economics (2.9%+25¢ card, 1.5% ACH, 2-3 day payouts) do NOT exist in VN; card-on-file autopay barely exists | **Autopay is the single biggest VN adaptation gap**: HB/DUB autopay assumes stored cards. VN reality: each installment is a manual transfer + detection. Your payment-plan engine must treat "client manually pays each installment, system detects and reconciles" as the normal path, and reminders as primary collection machinery rather than backup |
| CRM | **L2** | ezycrm — company-side customer records, segmentation | Project-centric clientflow data (per-project documents/stage) doesn't belong in CRM — keep CRM for marketing view only |
| Marketing automation | **L2** | ezymarketing — the drip engine behind nurture sequences, rebooking campaigns | Transactional document-chasing (sign your contract, pay your invoice) is tightly coupled to document state — build inside your automation layer; use ezymarketing for the loosely-coupled nurture layer. Detail in §4 |
| Contact intake/spam protection | **L2** | ezysupport captcha — your public lead forms need this from day one | ezysupport's contact API is a generic inquiry catchall — your lead forms are structured project-creating machines; use ezysupport only for the captcha primitive |
| Invoicing scaffolding | **L3** | ecommerce has invoice-ish templates and order records; PDF pipeline unclear **[VERIFY]** | Realistically you build your own invoice documents inside the smart-file engine; ecommerce's invoicing is retail-shaped |
| Content/marketing site | **L1** | ezyarticle | — |
| Scheduling embed | **L4** | HB-style smart files embed a scheduler page. If you also build booking-scheduling (that doc), the smart file embeds it. Otherwise integrate external calendars read-only or skip — most VN service businesses schedule in Zalo anyway | — |

---

## 3. The smart-file pipeline — the canonical flow you are reimplementing

HoneyBook's smart file is the industry's convergent design; understand it as the
reference architecture for your document engine:

```
INTRO PAGES        — branding, welcome content, context setting
SERVICE SELECTION  — priced items with selection rules; LIVE CART TOTALS as
                     client picks; this page writes the invoice's line items
QUESTIONS          — answers captured per-document; designated answers write
                     into contract smart fields downstream
SCHEDULER          — optional embedded appointment picking
CONTRACT           — template + smart fields now fully populated; signature
                     capture; ENFORCED sign-before-pay gate if both present
INVOICE            — pre-populated from service selection; payment plan applied
PAYMENT            — always the LAST page; first installment due immediately
SUBMIT             — document marked Completed; business notified
```

Design facts that must survive into your implementation:

1. **Per-page progress visibility.** The business sees which page the client is
   on and where they stopped. This is an event-stream per document view — cheap
   to record (page-enter events), invaluable for the chase game.
2. **Abandonment is a state, not an error.** In Progress documents sit for days;
   automation's primary job is nudging them forward.
3. **The gate is enforced: sign before pay.** Where both contract and payment
   exist, payment unlocks only after signature. This ordering is a legal-protection
   feature — implement it as a document-level state machine constraint, not a
   UI nicety.
4. **Answers flow downstream.** The question block is not decorative — its
   answers interpolate into contract text ("Client's event date: {answer_3}")
   and invoice line items. Your template engine needs a typed slot system with
   provenance tracking (which answer wrote which slot).
5. **Payment plans freeze at signing.** Template edits after issuance do not
   propagate to issued documents. Paid installments lock retroactively even
   against business-side edits.

---

## 4. The automation layer — what the bar is and what ezymarketing covers

Reference-product automation comparison:

| Capability | HoneyBook Automations 2.0 | Dubsado flows | What you need |
|---|---|---|---|
| Triggers | Rich: inquiry, document events (viewed/signed/paid), dates relative to project/milestone, payment events | Similar breadth | Document-state triggers are your bread and butter: sent, viewed, page-progressed, signed, installment-due-soon, installment-overdue |
| Steps | Actions + **real conditional branching** + waits | Actions + Hold-Until (AND-composed) — **no branching** | Branching is the bar. "If signed → send welcome; else → wait 2 days → reminder; if still unsigned after 3 reminders → notify owner" is the canonical workflow |
| Wait semantics | Until event OR timeout | Hold-Until event | Both = wait-until-event-with-timeout primitive |
| Custom field math | SD has a huge action catalog including arithmetic on custom fields | — | Second-phase nicety |

**Composition decision with ezymarketing (L2):** ezymarketing's workflow engine
has CONTINUATION-run mechanics suitable for drip-style waits. But document-chasing
automation is entangled with your document state machine — triggers fire on
document events inside your plugin, waits resolve against document state, branches
evaluate it. Realistic split:

- **Your plugin owns transactional automation**: the trigger evaluation, the wait
  state machine (durable rows + scanner, same architecture as booking reminders —
  see booking-scheduling.md §6), branching conditions over document state.
- **ezymarketing owns nurture/marketing automation**: long-horizon drip sequences
  to leads who never inquired deeply, rebooking campaigns, win-backs. Triggered
  INTO ezymarketing by events you emit; once inside, it runs its own machinery.

**The hard rule (platform truth): events are in-process.** Document events that
must trigger automation need your own durable event rows — the outbox pattern
again. Never rely on synchronous side effects for anything money- or
commitment-related.

**ACH/settlement caveat adapted to VN**: HB documentation warns automation must
trigger on settlement, not initiation, for bank-transfer payments. The VN analog:
VietQR transfer detection webhooks can fire before final settlement depending on
provider; confirm what your payment provider's webhook actually guarantees
(infrastructure-vietnam.md) and trigger payment-confirmation automation only on
verified-settled events.

---

## 5. Vietnam market context — the emptiest vertical

Verified competitive facts (November 2026 research):

- **No Vietnamese HoneyBook equivalent exists at all.** This is the emptiest
  vertical of all those researched. Base.vn (FPT) is internal-operations software
  for 50+ person companies — not clientflow for independents.
- **StudioFlow (299k VND/month)** is a young wedding-studio-specific SaaS — the
  closest thing, verticalized and early. Pandio appears dead.
- **Current practice**: freelancers and studios run client pipelines in Google
  Sheets — template vendors literally sell freelancer-pipeline spreadsheet
  templates, which is the demand-proof signal. Contracts are ad-hoc Word
  documents; even standard contract templates for photographers don't exist in
  Vietnamese.
- **Implication for scope**: the market has NO incumbent expectations to match.
  You do not need HB's full smart-file sophistication to be the best option —
  a solid proposal+contract+invoice+payment-plan pipeline with Zalo-friendly
  delivery already clears the market. Prioritize the document pipeline core over
  automation sophistication in v1.
- **The Zalo adaptation**: VN clients live in Zalo, not email. Smart-file delivery
  via ZNS/OA messages with signed links is the delivery channel that matters —
  email is the archive. Budget for this in channel integration
  (infrastructure-vietnam.md).
- **The contract-template gap is a content opportunity**: Vietnamese
  ready-made contract templates per vertical (photography, design, development,
  events) are onboarding value no competitor provides — but get legal review;
  you are distributing legal documents.

---

## 6. Entity model — condensed

```
contact          — identity, alt contacts, custom fields, portal flag, owner
lead/inquiry     — source (form + UTM), raw answers, status, converted project
project          — contact, stage, dates (event date drives relative arithmetic),
                   pipeline position, owner
smart_file       — project, template ref, status (draft/sent/in-progress/completed),
                   frozen snapshot of rendered content at send time
smart_file_page  — ordered pages, type, completion state
smart_file_event — page-view/progress event stream per client session
service_item     — priced catalog items (your productized services)
package/proposal — item groups with selection rules
contract         — template + smart-field bindings, signature state, frozen copies,
                   primary vs sub-agreement type
signature        — signer, timestamp, IP/audit metadata, document version hash
invoice          — project, line items, payment plan (frozen copy), status
installment      — due-date type (fixed|relative|TBD), amount type (equal|pct|fixed),
                   status, paid-at, payment linkage, lock state
payment          — provider ref, amount, reconciliation state
form/questionnaire — standalone forms with versioning
time_entry       — timer/manual, billable, invoiced linkage
automation_rule  — trigger spec, branch graph, wait states
automation_run   — durable execution state machine rows
scheduled_action — scanner-driven due rows (same pattern as booking notifications)
portal_access    — which contacts see which projects; per-field visibility matrix
```

---

## 7. Effort estimate — with reasoning

Assumptions: 1-2 Java developers fluent in EzyPlatform plugin development.
Not included: native mobile apps, accounting integration, e-invoice (see
infrastructure-vietnam.md for that separately).

| Component | Estimate | Reasoning |
|---|---|---|
| Entity model + repos + migrations | 2-3 wks | ~17 tables, straightforward relational shape |
| Smart-file engine (pages, blocks, rendering, interpolation, client walkthrough) | 5-8 wks | The heart of the product. Template engine with typed smart fields, live pricing arithmetic, per-page progress events, frozen snapshots. Hardest single component |
| Contract engine + signature + legal invariants | 2-3 wks | Small surface but correctness-critical: signature invalidation on edit, frozen copies, audit metadata |
| Invoice + payment plan arithmetic | 2-3 wks | Relative-date engine, installment splitting rules, lock semantics — fiddly arithmetic, high test burden |
| Payment integration (VietQR per installment, detection/reconciliation) | 2-4 wks | Depends on payment SPI spike; see infrastructure-vietnam.md |
| Client portal (authenticated + signed-link access) | 2-3 wks | Documents list, payment pages, per-field visibility, preview-as-client |
| Lead capture forms + UTM + spam protection | 1-2 wks | ezysupport captcha integration; structured intake |
| Automation engine (triggers, branching, waits, scanner) | 3-5 wks | Durable state machine + branch evaluation — significant design care; v1 can ship linear+waits and add branching in v1.5 |
| Business-side screens (pipeline, project detail, document builders) | 4-6 wks | The document BUILDER (block editor) is the deep one — a page-block editing UX |
| Email delivery + templates | 1 wk | ezymail integration, template authoring |
| ZNS/Zalo delivery channel | overlaps with infrastructure work | Shared cost across archetypes — 6-8 wks, see infrastructure-vietnam.md |
| **Total** | **~24-38 dev-weeks** | **≈ 6-9 months for one strong dev; 4-5 for a pair — before Zalo channel work** |

---

## 8. Verify-before-building list

1. **[VERIFY] PaymentService SPI outside ecommerce checkout** — same spike as
   booking archetype; shared infrastructure question.
2. **[VERIFY] ezymail attachment/rendering pipeline** — can templates carry
   document links securely; is there any HTML-email constraint analogous to
   Dubsado's no-contract-in-email rule (you'll implement link-out regardless,
   but confirm).
3. **[VERIFY] ezylogin guest/signed-link patterns** — passwordless client access
   via signed tokens in email/Zalo links is the dominant client interaction mode;
   confirm what exists for token-mediated access, or budget building it.
4. **[VERIFY] media/file pipeline** — contracts and deliverables mean file upload,
   storage, per-client access control on downloads. EzyPlatform media library
   exists (ezy-media skill) — verify programmatic access-control hooks.
5. **[VERIFY] ezymarketing trigger surface** — can your plugin programmatically
   enroll contacts into workflows and pass context? Determines the nurture-layer
   integration cost.

---

## 9. What NOT to build — clientflow-specific traps

1. **Do not build conditional-logic forms in v1** — despite being a
   differentiation gap in reference products, it's a v2 feature; the VN market
   has zero incumbent expectations and the core document pipeline matters more.
2. **Do not model autopay as primary** — VN rails don't support it broadly;
   manual-transfer-per-installment + detection + reminders is the correct primary
   design. Do not let HB's autopay-centric design leak into your assumptions.
3. **Do not build time tracking in v1** unless your target vertical is
   hourly-billing (developers/consultants) — photographers/events/studios bill
   fixed packages.
4. **Do not implement HTML-embedded contracts in email** — ever. Stable linked
   documents only; it's both the legal-correctness pattern and simpler.
5. **Do not let issued documents mutate** — freeze everything at send/sign time.
   Template evolution must never retroactively alter client-facing artifacts;
   this is the invariant that makes the system legally trustworthy.
6. **Do not build internal-team project management** (tasks, kanban, internal
   collaboration) — that's a different product (Base.vn's territory). Clientflow
   is client-facing documents + money. Scope discipline here is the difference
   between shipping and wandering.
7. **Do not skip UTM/source capture on lead forms** — for service businesses,
   knowing which channel produces paying clients is the difference between
   marketing spend and marketing waste. It's nearly free to capture at intake
   and impossible to reconstruct later.
