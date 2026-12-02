# Booking & scheduling on EzyPlatform — integration analysis

**Read this if your idea involves time-slot-based appointments or class booking** —
salons, spas, clinics, tutors, consultants, studios, fitness classes, equipment
rental by the hour, anything where customers reserve scarce time.

This is reference material, not a proposal. It answers: *what does a booking
system actually require, what does EzyPlatform give you toward it, what must you
build yourself, and how hard is that really?* The domain depth comes from a
586-line distilled analysis of how Calendly, Acuity, Fresha, Booksy, SimplyBook.me,
and Mindbody actually implement this domain (see
`docs/research/booking-domain-deep-design.md` — read it before designing your
data model; this doc cites it as **BDD** throughout).

> **REUSE-FIRST REVISION (2026-11-30):** after [../integration-surfaces.md](../integration-surfaces.md)
> established what exists at the artifact level, three estimates in this document
> re-baseline:
>
> 1. **Payment integration (§4, §8)**: ezypayment already ships SePay/Pay2S/PayFS
>    checkout + confirmation endpoints — the VietQR deposit collection machinery
>    may be configuration + reconciliation-verification rather than greenfield SPI
>    implementation. The [VERIFY] spike on PaymentService-outside-checkout remains,
>    but now the first question is whether the existing ezypayment flow can serve
>    booking deposits directly.
> 2. **ZNS/Zalo channel (§6, §8)**: ezyoa already ships OA messaging machinery
>    (send-message/notification APIs, templates, webhook ingress,
>    payment-confirmation handlers). Verify-before-building must check ezyoa
>    before budgeting the 6-8 weeks.
> 3. **Thin glue logic**: read APIs over booking data, simple client-facing
>    status endpoints, ops inspection — the GraphQL plugin's script fetchers +
>    MCP data-fetching cover these without Java. The domain core (availability
>    engine, concurrency, state machine) remains Java — that part of the estimate
>    is unchanged and is still the bulk.
>
> What does NOT re-baseline: the entire domain core (L4), the concurrency design,
> the screens. Booking's cost is concentrated exactly where reuse cannot reach.

---

## 1. What you are actually building — honest scope assessment

A booking engine is a **compact but extremely unforgiving domain core**. The
feature list looks small — services, staff, slots, bookings, reminders — but the
correctness requirements are brutal:

- **Double-booking is a database-level invariant**, not an application check.
  Two customers racing for the same 2 PM slot must be resolved by constraint
  enforcement, not by reading-then-writing. (BDD §2.3: the accepted solutions are
  PostgreSQL exclusion constraints on time ranges, atomic unique-keyed slot tables,
  or pessimistic row locks — EzyPlatform runs on MySQL, which changes which of
  these are available to you; see §5 below.)
- **Timezones corrupt everything they touch** if you model time wrong. Bookings
  must be stored as UTC instants; recurring schedules as wall-clock + IANA
  timezone + recurrence rule. Never "every 86400 seconds." DST spring-forward
  deletes wall-clock times; fall-back duplicates them. Vietnam has no DST (UTC+7
  year-round) — but if your customers ever serve foreigners booking from abroad,
  client-side timezone projection is unavoidable (BDD §2.4).
- **Reminders are a durable-schedule problem**, not a timer problem. Queue-native
  delays don't survive restarts and can't be cancelled when a booking is. Every
  serious implementation converges on: reminder rows in the database + periodic
  scanner + idempotent senders (BDD §6).
- **No-shows and cancellations are where the money is.** A booking system without
  deposit/no-show-fee mechanics is a calendar widget. The revenue protection
  machinery (payment policies, late-cancel windows, penalty charges, waitlist
  backfill) is what merchants actually pay for — and it's deeply stateful.

The good news: this domain has been built hundreds of times, its correct shape is
thoroughly documented in BDD, and the entity model is small (~15 core tables).
The bad news: **none of it exists in EzyPlatform today.** This is an L4 domain —
you build the core yourself. What Ezy provides is everything *around* it.

---

## 2. Capability map — what exists vs what you build

Legend — **L1** turnkey (config only) / **L2** API-ready (integration code) /
**L3** partial (completion work) / **L4** absent (you build it). See
`docs/use-cases/README.md` for the vocabulary.

### 2.1 The domain core — all L4, all yours

| Capability | Level | What it really involves | Evidence base |
|---|---|---|---|
| Service/catalog model | L4 | Services with duration, padding-before/after (cleanup time), price variants per staff/location, capacity, add-ons, per-service booking rules | BDD §1.1 — the union of Acuity+Fresha fields |
| Staff & availability model | L4 | Weekly recurring schedules + date overrides + time-off + blocked time; N-weekly alternating patterns (Fresha models 1/2/3/4-week rotations); business opening hours as separate layer | BDD §1.2, §1.4 |
| Resource model (rooms/equipment) | L4 | Typed entities with capacity, mutual-exclusion links, per-resource availability, deterministic auto-assignment — Fresha's model is the superset; Acuity's simpler quantity-pool model is a degenerate case | BDD §1.3 |
| Availability computation | L4 | The 6-step slot pipeline: raw windows → subtract unavailable → generate candidates on increment grid → filter (notice, advance, resources, caps) → cosmetic filters → timezone projection | BDD §2.1 — exact algorithm |
| Booking state machine | L4 | Fresha's is the richest documented: Booked → Confirmed → custom in-progress states → Completed, with early/late Cancelled and reversible No-show as terminal-negative branches; every transition audit-logged with actor + reason + fee | BDD §1.5 |
| Concurrency control | L4 | See §5 of this doc — the MySQL-specific design you must make | BDD §2.3 |
| Intake forms | L4 | Per-service custom questions (text/dropdown/checkbox/file/address), answers versioned per booking, editable post-booking within cutoff windows | BDD §1.6 |
| Recurring/series booking | L4 | Three distinct mechanisms: recurring appointments (lazy 12-month materialization), class series enrollment (all-or-nothing), credit packages (count/minutes/dollar pools with expiry) | BDD §1.9, §3.7 |
| Waitlist | L4 | THREE incompatible models in the wild — notify-all race (Acuity), sequential cascade with timeouts (Fresha), auto-promote with payment validation (Mindbody). Implement as configurable policy | BDD §1.10 — exact behaviors |
| Deposit/no-show protection | L4 | PaymentPolicy entity: deposit vs card-capture modes, refundable-until windows, late-cancel fee schedules, auto-cancel-unpaid timers, per-client-group scoping | BDD §1.8, §1.11, §7 |
| Class booking variant | L4 | If you serve fitness/education: inverted time structure (pre-offered sessions, not computed slots), capacity/occupancy counters, check-in rosters, early/late-cancel economics driving waitlist conversion | BDD §9 |

**Do not underestimate the edge cases.** BDD §3 catalogs 60 of them, each one
documented from real product behavior. A sample of the ones that will bite you in
month one if unhandled: editing a service's duration after bookings exist (Acuity
retroactively resizes existing appointments — Fresha's prompt-based model is
safer); blocked time NEVER removes existing bookings (universal invariant);
padding doesn't sync to external calendars, creating asymmetric conflict windows;
reminder send-or-skip logic for bookings created inside the lead time (Acuity's
one-third rule); monthly recurrence on the 31st in short months.

### 2.2 What EzyPlatform composes around your core

| Capability | Level | Plugin + mechanism | Limits you will hit |
|---|---|---|---|
| Customer accounts, login, social login | **L1** | ezylogin — registration, login, Google/Facebook, 2FA, profile. Customers book under real accounts or you allow guest booking with account-claim later | Authorization is your job: `@EzyFeature` is a permission flag, not ownership. "Is this MY booking?" is always your query |
| Staff/admin accounts & roles | **L1/L2** | ezylogin + EzyPlatform admin — staff can be admin users with per-plugin permissions | Staff-scheduling-specific permissions (view-only own calendar, override capacity, edit others' bookings) are YOUR domain roles — implement inside your plugin; do not try to express them in platform permissions. See BDD §8.3 for the separation matrix |
| Templated transactional email | **L1** | ezymail — confirmation, reminder, cancellation, receipt templates; template override is the designed mechanism | **Empty SMTP host = silent SEND_ERROR** — verify delivery before launch and monitor forever. SMS/ZNS is separate (see infrastructure-vietnam.md) |
| Reminder scheduling/dispatch | **L3** | ezymarketing's automation machinery CAN model time-based drips (CONTINUATION runs), but the booking-coupled lifecycle (create rows at booking time, rebuild on reschedule, delete on cancel, expire stale) is cleaner as your own durable-rows-plus-scanner using the platform's AdminDataAppender checkpointed-processor pattern | ~11 ezymarketing processors must run or silence; your own scanner is one processor you fully control. BDD §6 gives the exact architecture — use it rather than bending the marketing engine into a reminder system |
| Payments — the SPI | **L2** | ecommerce `PaymentService` SPI: `createPaymentUrl`, callback verification, order extraction, amount verification, clone-for-multi-account. Implementing Vietnamese gateways (PayOS/SePay — see infrastructure-vietnam.md) is a documented, bounded task | The SPI is designed for order-checkout; deposits/card-capture-style flows need adaptation: the deposit IS an order for a fraction of the service price, but no-show penalties post-hoc have no order analog — you model them as new micro-orders. Card-on-file capture barely exists in Vietnam; the VN-adapted version is full/partial prepayment via VietQR (see §6 below) |
| Order/checkout scaffolding | **L2/L3** | ecommerce cart, checkout links, order statuses | You may bypass the cart entirely — a booking IS the purchasable unit. Decision in §4 below |
| Customer records/CRM | **L2** | ezycrm customer records, lifecycle | Booking-system clients need domain fields ezycrm doesn't have: no-show count, cancellation count, total spend, staff alerts (allergies), do-not-book flags (BDD §1.7). Keep these in YOUR plugin's client-profile extension table keyed by user id; use ezycrm for marketing segmentation if at all |
| Contact intake / spam protection | **L2** | ezysupport captcha + contact API — useful for the "request a booking" inquiry pattern before you build self-serve booking | — |
| Marketing automation | **L2** | ezymarketing — win-back campaigns, birthday messages, rebooking reminders ("X weeks since last visit") are genuinely its home turf | This is where ezymarketing shines UNLIKE transactional reminders: retention campaigns are loosely-coupled to booking state and tolerate the processor model |
| Content/landing pages | **L1** | ezyarticle — your marketing site, service descriptions, SEO | — |
| Video appointments | **L3** | meeting plugin exists but is v0.0.1 with zero docs — do NOT depend on it programmatically. For teleconsultation: generate meeting links via an external provider API (Google Meet/Zoom/Jitsi) per booking, like every vertical product does (BDD §4.1 integrations panel) | — |

### 2.3 The composition skeleton for booking

```
YOUR BOOKING PLUGIN (the L4 domain core — what you build)
  ├─ entities: service, staff, resource, availability rules,
  │   booking (+state machine), waitlist, payment policy,
  │   intake forms, series/packages, notification schedule rows
  ├─ availability computation engine (BDD §2 algorithm)
  ├─ slot-concurrency enforcement (§5 below)
  ├─ scanner processors: reminders, waitlist cascade,
  │   auto-cancel-unpaid, series materialization
  ├─ screens: client booking flow (public), staff calendar
  │   operations, admin configuration
  └─ decision: use ecommerce checkout OR direct payment order creation
        │
        ▼ composes with
ezylogin (L1)     — customer + staff identity
ezymail (L1)      — all transactional templates
ezymarketing (L2) — retention/win-back campaigns ONLY
ezycrm (L2)       — optional marketing segmentation
ezyarticle (L1)   — marketing site
PaymentService SPI impl (L2) — VietQR/deposit collection
```

---

## 3. The entity model you need — condensed from BDD

Full detail in BDD §1; this is the minimum correct set. Roughly 15 tables:

```
service            — name, duration_minutes, padding_before/after_minutes,
                     capacity, price, price_type, color, category, active,
                     online_booking_enabled, booking-rule overrides
service_variant    — (service, staff?, location?) → (price, duration) overrides
                     [Fresha's advanced pricing matrix]
staff              — user_id link, bio/photo, service_assignments[],
                     location_assignments[], connected calendars
resource / resource_type / service_resource_requirement
                   — Fresha's typed entity model with capacity,
                     linked-resource mutual exclusion, availability schedules
availability_schedule — owner (staff|resource|location), timezone, weekly_rules,
                     recurrence (weekly|N-weekly + anchor date)
date_override / blocked_time / time_off / closed_period
                   — the four subtraction layers
booking            — service snapshot (name, duration, price AT BOOKING TIME — BDD
                     §3.2: never reference live service config), staff, resource
                     assignments, client, start/end instants UTC, client timezone,
                     status + full audit history, series_id?, package_redemption?
booking_status_audit — {from, to, actor_type, actor_id, reason, fee} per transition
intake_form / intake_answer — versioned per booking
payment_policy     — mode, deposit spec, windows, auto-cancel rule, scoping
penalty_charge / deposit_payment — status lifecycle incl. declined→draft flows
waitlist_entry + per-service waitlist_policy
package / booking_code — credit pools with expiry
scheduled_notification — the durable reminder rows (BDD §6)
```

**Three design decisions BDD forces on you:**

1. **Snapshot everything onto the booking at creation time** — service name,
   duration, price, policy. Live config must be free to evolve; historical
   bookings must never retroactively change (the Acuity retroactive-resize behavior
   is documented as a trap, not a feature).
2. **Store instants in UTC, schedules as wallclock+TZ+rule.** Vietnam being
   single-timezone no-DST makes your life easier than the global products — but
   get the model right anyway; retrofitting it is a migration nightmare.
3. **The cancellation distinction early/late and the no-show window** (markable
   only after start, same-day cutoff, reversible) are first-class state machine
   features because money flows through them. Implementing them as afterthought
   flags will corrupt your fee accounting.

---

## 4. The big integration decision: ecommerce coupling vs standalone payments

Your bookings need money collection (deposits, prepayment, packages). Two paths:

**Path A — model bookings as ecommerce orders.** A booking creates an order with
one line item (the service). Pros: reuse checkout links, order statuses, payment
SPI callback machinery as-designed, commission/reporting infrastructure. Cons:
the cart/checkout flow is shaped for retail (quantities, shipping, delivery SPI);
you'll fight fitting square appointments into round orders; order statuses don't
express booking states — you maintain parallel state machines and keep them
consistent.

**Path B — your plugin owns payment intents, uses only the PaymentService SPI.**
Your booking plugin creates payment orders directly through the SPI-implementing
gateway plugin (PayOS/SePay adapter), receives verified callbacks, and records
deposit payments against bookings. Pros: single state machine, exact-fit modeling
(deposits, penalties, package purchases as distinct payment types). Cons: you
reimplement thin slices of order management; you must verify exactly how the SPI
is invoked outside the ecommerce plugin's own checkout flow **[VERIFY — this is
a spike item; the SPI is documented but its usage outside ecommerce's checkout is
not]**.

**Recommendation: Path B for booking-first products**, because the booking state
machine is the heart of your product and coupling it to retail order semantics is
a permanent tax. The ecommerce plugin becomes relevant only if you later sell
retail products (salons selling shampoo) — and then as a separate concern.

**Vietnam-specific reality (deep detail in infrastructure-vietnam.md):**
card-capture-on-file — the mechanism Fresha/Booksy no-show protection is built
on — barely exists in Vietnam. MoMo/ZaloPay have tokenization in closed merchant
relationships; there is no Stripe. The VN-adapted protection model is:
**full or partial prepayment via VietQR** (near-zero cost, universal) with
refundable-until windows, and penalty enforcement through deposit forfeiture
rather than post-hoc charging. This is weaker than card capture (no deposit =
no enforcement) but it's what the rails support, and consumer behavior in Vietnam
already accepts transfer-first booking for high-demand slots. Design your
PaymentPolicy with `mode: none | deposit_prepay | full_prepay` — drop the
card-capture mode unless you specifically integrate MoMo tokenization.

---

## 5. Concurrency on MySQL — the design you must make

EzyPlatform runs on MySQL. BDD §2.3's gold standard (PostgreSQL exclusion
constraints on time ranges) is unavailable — MySQL has no exclusion constraints.
Your realistic options, in order:

1. **Slot-granule table with unique keys.** Choose a granule (e.g. 15 minutes,
   matching your finest start-time increment). At booking-confirm time, inside one
   transaction, insert one row per granule covered by `start - padding_before` to
   `end + padding_after` keyed `(staff_id, granule_start)` with a unique constraint
   — plus equivalent rows per required resource keyed `(resource_id, granule_start)`.
   First inserter wins; the loser's transaction fails on constraint violation and
   the user gets "this time is no longer available." Cost: rows multiply (a 2h
   booking at 15-min granules = 8 rows per staff + 8 per resource), but they're
   tiny and index-only lookups are fast. **This is the recommended default** —
   simple, correct, and auditable.
2. **Pessimistic locking on the staff row**: `SELECT ... FOR UPDATE` the staff
   member (and each required resource) in a fixed order to avoid deadlock, then
   re-check overlap inside the transaction. Correct, serializes bookings per staff
   — fine at SME scale (a staff member gets a handful of bookings per hour at
   most), deadlock-order discipline required.
3. **Overlap-check with unique constraint as backstop**: application-level
   interval-overlap check inside the transaction protected by option 2's lock.
   Never do check-then-act without either the lock or the constraint — that is
   THE documented double-booking failure.

**You also need the hold-then-confirm pattern for payment flows** (BDD §2.3 item
6): when the customer is paying a deposit, the slot is `reserved` with a TTL of
90-120 seconds-to-minutes during payment, treated as unavailable, swept by an
expiry processor. Never hold a database transaction open across the user's
payment interaction. And booking creation needs idempotency keys — double-clicked
submits and network retries must not double-book.

---

## 6. The notification architecture — concrete recipe

From BDD §5: a serious booking product has ~30 distinct notification triggers.
For Vietnam, the channel reality (infrastructure-vietnam.md): email for receipts
and detailed confirmations (free, but low open rates among micro-SME customers),
ZNS for high-value transactional messages (200-300đ/message, templates need 2-7
day approval and are immutable after), OA customer-service window for chat-like
interaction, SMS as the universal-but-expensive fallback (650-900đ).

**The minimum viable trigger set** (the rest are retention marketing):

| Trigger | Recipient | VN channel recommendation | Notes |
|---|---|---|---|
| Booking created | Customer | Email + ZNS if deposit-paid | Confirmation contains manage links |
| Booking created | Staff | Push/in-app + email | Staff need immediacy |
| Reminder T-24h | Customer | ZNS primary, SMS fallback | THE no-show reduction lever — 18-25% no-show rates in VN spa sector make this your ROI proof |
| Reminder T-1h | Customer | ZNS/SMS | Acuity rule: skip if booked <1h before; proportional ⅓-lead-time logic (BDD §3.8) |
| Rescheduled | Counterparty | Email + ZNS | Both directions |
| Cancelled | Counterparty | Email + ZNS if fee/refund involved | |
| Auto-cancel unpaid deposit | Customer | ZNS + email | Deadline pressure is conversion-positive |
| Waitlist slot opened | Customer | SMS/ZNS with book-now link | Time-critical; first-come or cascade per policy |
| Payment receipt | Customer | Email | |

**Implementation recipe:**

1. `scheduled_notification` durable rows created at booking time, rebuilt on
   reschedule, deleted on cancel (BDD §6 — follow it exactly).
2. Scanner processor using the platform's standard pattern: checkpointed
   `AdminDataAppender`-style background processor, `SELECT ... FOR UPDATE SKIP
   LOCKED` batch claim, idempotent senders keyed `(booking_id, trigger, due_at)`.
3. `expires_after` staleness policy — a 24h reminder sent 20h late is worse than
   none.
4. Channel dispatch: email through ezymail templates (L1), ZNS/SMS through your
   own gateway integration (infrastructure-vietnam.md §Zalo — 6-8 dev-weeks of
   its own). **Template approval lead time means: submit your ZNS templates in
   week one of development, not week five.**
5. Retention/win-back/birthday campaigns: ezymarketing workflows (L2) — this is
   its proper use, loosely coupled to booking state.

**The ezymail silent-failure trap applies to everything** (documented as the maintainer's
gotcha #16 — empty SMTP host after install, every mail lands `SEND_ERROR` with no visible
alert): a booking system whose confirmation emails silently don't send is indistinguishable
from a broken booking system. Delivery monitoring is launch-blocking.

---

## 7. Screens you must build — scope inventory

BDD §4 enumerates the complete inventory. Count honestly:

**Client-facing (public web, mobile-first — VN customers book on phones):**
service selection, calendar/slot picker with timezone handling, intake form
rendering, payment step (VietQR display + confirmation polling), confirmation
page, self-service manage (reschedule/cancel/forms) via signed email links,
waitlist join flow, plus the unpleasant states (slot-taken-during-checkout,
payment-failure, no-availability empty state with waitlist CTA). **~8-10 screens.**

**Staff operations (the daily driver):** calendar view (day/week, per-staff
columns, drag interactions), appointment detail panel with status actions,
walk-in booking creation with override capability, checkout screen, waitlist
panel, roster/check-in for classes. **~6-8 screens** — and the calendar view is
the single hardest UI in the system (a week grid rendering overlapping
appointments, padding, blocks, external-synced events, color-coded statuses).

**Admin configuration:** services catalog, service editor with variant matrix,
schedule editors (weekly + overrides + N-weekly), staff management, resources,
intake form builder, payment policy editor, notification template center,
packages, booking-page settings, reports. **~10-14 screens.**

**Total: 25-32 non-trivial screens.** This is the real cost of the L4 core —
the domain logic is compact, but the surface area is not. The EzyPlatform admin
framework gives you CRUD scaffolding and admin screens come cheap-ish; the staff
calendar and client booking flow are bespoke frontend work regardless of platform.

---

## 8. Effort estimate — broken down with reasoning

Assumptions: 1-2 Java developers already fluent in EzyPlatform plugin development
(entities, web/admin lanes, processors). Not included: mobile apps, marketplace
development, multi-location enterprise features. These are estimate ranges with
reasoning, not commitments — calibrate against your team's actual velocity on one
vertical slice first.

| Component | Estimate | Reasoning |
|---|---|---|
| Entity model + repositories + migrations | 2-3 wks | 15 tables but well-specified in BDD; the spec-reading is done |
| Availability computation engine | 2-3 wks | BDD §2 algorithm is exact; the difficulty is correctness testing across the interaction matrix (padding × blocks × overrides × caps) — budget heavy unit-test time |
| Concurrency + booking state machine + audit | 2-3 wks | Slot-granule enforcement, state machine, hold-TTL sweeper, idempotency |
| Client booking flow screens | 3-5 wks | Mobile-first UX, payment step integration, all edge states; this is product-grade frontend |
| Staff calendar operations | 3-5 wks | The week-grid calendar alone is 1-2 weeks of frontend; drag interactions and override flows add more |
| Admin configuration screens | 3-4 wks | Broad but shallow; schedule editor and form builder are the deep ones |
| Payment integration (VietQR via SPI, deposit lifecycle, penalties) | 2-4 wks | Depends on the [VERIFY] SPI-outside-checkout spike; see infrastructure-vietnam.md for gateway specifics |
| Notification pipeline (scanner + email) | 1-2 wks | Architecture is given in BDD §6 |
| ZNS/SMS channel integration | 6-8 wks | Includes OA setup mechanics, template approval cycles, per-merchant OA architecture — see infrastructure-vietnam.md; can overlap with other work due to external approval waits |
| Waitlist + packages + series | 2-3 wks | Three policy models each — implement FIFO cascade first, others as configuration |
| Reminder/reporting/metrics | 1-2 wks | Utilization, no-show rate, rebooking — the KPIs that sell the product |
| **Total** | **~24-40 dev-weeks** | **≈ 6-9 months for one strong full-stack dev, 4-5 for a pair** |

**What this estimate assumes away:** multi-language, marketplace/network effects,
video integration, accounting integration, e-invoice (infrastructure doc), and
the entire business side (unit-economics.md). It also assumes BDD-level spec
clarity — without BDD, add a month of rediscovery.

---

## 9. Vietnam market context — what the whitespace looks like

Verified competitive facts (Vietnamese-language source research, November 2026):

- **No Vietnamese player offers the complete loop**: self-serve booking page +
  automated reminders + deposit collection + staff calendar. Incumbents are
  POS-first (KiotViet 270-490k VND/mo/branch, Sapo 170k+), not booking-first.
  Vertical players (Myspa 99-399k with 12-month lock, SalonHero 289k, iSpa Pro
  99k) are salon-management tools with booking bolted on.
- **Documented pain**: 18-25% no-show rates in the spa/salon sector; one salon
  documented 22% ≈ 280M VND/month revenue loss. Deposit handling today is
  manual bank QR in Zalo messages + the owner eyeballing their banking app.
- **DIY evidence**: an industry of "Bank Hub + n8n + ZNS" tutorials exists —
  merchants are literally duct-taping payment detection to notification sending.
  When customers build your product badly out of spare parts, the demand is proven.
- **Fitness whitespace**: GymMaster claims ~90% share but class booking (capacity,
  waitlist, package deduction) exists only at its 850k tier; micro-studios below
  250k/month price tolerance run on paper even at 150 members.
- **Price psychology**: 99-199k VND/month, no contract lock — detailed in
  unit-economics.md.

What this means for your build scope: **the features that win Vietnam are
specifically the ones global products treat as premium**: deposit collection via
VietQR (they use cards), ZNS reminders (they use SMS/WhatsApp), and Zalo-native
customer communication. Your differentiation is infrastructure-shaped, which is
why infrastructure-vietnam.md is mandatory reading.

---

## 10. Verify-before-building list

1. **[VERIFY] PaymentService SPI outside ecommerce checkout** — can your plugin
   create payment orders directly through the gateway implementation, or must you
   go through ecommerce orders? Determines §4's Path B viability. Spike in week 1.
2. **[VERIFY] MySQL version-specific behavior of `FOR UPDATE SKIP LOCKED`** —
   required for the notification scanner; MySQL 8.0+ supports it, confirm the
   deployment version.
3. **[VERIFY] ezymail delivery under real SMTP** — send actual mail through the
   pipeline; confirm failure visibility (the silent-SEND_ERROR trap).
4. **[VERIFY] AdminDataAppender/processor checkpoint semantics** — read the
   platform's batch-job documentation before designing the scanner; processors
   have a specific checkpoint contract.
5. **[VERIFY] ezylogin guest/anonymous flows** — can customers book without
   accounts and claim them later? VN customers resist forced registration;
   the conversion math may demand guest booking.
6. **[VERIFY] Zalo OA approval timelines and template approval in practice** —
   documented as days but varies; start the process before you need it.

---

## 11. What NOT to build — booking-specific traps

1. **Do not build your own video conferencing** — use external provider links
   per booking. The meeting plugin is 0.0.1; building real video is a
   multi-quarter distraction.
2. **Do not build POS/inventory** in v1 even for salons — it doubles scope and
   the incumbents' POS-first shape is exactly the heavyweight you're competing
   against.
3. **Do not implement card-capture no-show enforcement** expecting Vietnamese
   rails to support it — deposit-prepay is the VN-adapted model (§4).
4. **Do not use ezymarketing for transactional booking reminders** — its
   processor model and workflow abstraction are wrong for cancel/rebuild-coupled
   reminder lifecycles; use it for retention campaigns where it belongs.
5. **Do not materialize recurring series infinitely** — lazy 12-month rolling
   materialization (Fresha pattern, BDD §3.7) or your database becomes a time
   bomb of unused future rows.
6. **Do not skip the audit trail on status transitions** — every fee dispute,
   every no-show argument, every "I didn't cancel" support case requires it.
   It is cheap at write time and impossible to reconstruct retroactively.
7. **Do not build multi-language/multi-timezone business support until you have
   cross-border customers** — but DO store time correctly from day one (UTC
   instants, wallclock+TZ schedules), because retrofitting is the nightmare.
