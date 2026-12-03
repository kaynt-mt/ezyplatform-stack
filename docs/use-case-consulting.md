# Use-case consulting — what to build on EzyPlatform

> **Track B — evidence / mechanism / gap.** Market-landscape/capability evidence and analysis (superseded framing — see the warning below). For how-to/operating guidance, see the Track A docs in the [docs index](README.md#the-two-research-tracks).

> **SUPERSEDED — read the use-cases series instead.** This document was written
> with a "what should we build" framing that was too shallow and pointed the wrong
> direction. It is superseded by the consulting reference series in
> [use-cases/](use-cases/README.md), which starts from YOUR idea and answers how
> to build it on EzyPlatform — capability maturity per component, integration
> mechanisms, honest effort estimates, Vietnam market evidence. This file is kept
> for the market-landscape evidence it contains (competitive scans, pricing data,
> the monetization research in its middle sections), which the use-cases series
> references. Its effort estimates and rankings should NOT be used — they were
> written before the deep domain analysis and are optimistic by a factor of 2-4.
> The superseding series: [use-cases/README.md](use-cases/README.md).
>
> **⚠ FURTHER STALENESS WARNING (2026-11-30 verification pass).** Beyond the
> effort-estimate caveat above, this document contains **factually wrong or
> superseded technical claims** that the verified corpus now contradicts. Do NOT
> cite these specific items; use [feature-matrix.md](feature-matrix.md) and the
> plugin deep-dives instead:
> - **`ezymedia` does not exist.** Referenced in the capability table (~line 232),
>   the course use-case (~line 401), and infrastructure (~line 621). Media is a
>   **core platform service** (`MediaControllerService`, `ezy_media` tables), not
>   a marketplace plugin — see [plugin-integration-playbook.md](plugin-integration-playbook.md) §5/§7.
> - **"ezymarketing's 11 processors"** (~line 657) — the verified census counts **18**
>   ezymarketing appenders, ALL off by default (maintenance-playbook §1b).
> - **VN-payment / Zalo / subscription framings** (~lines 661-664) are pre-verification:
>   ezypayment already ships SePay/Pay2S/PayFS bank-transfer checkout as config-level
>   integrations; ezyoa's ZNS machinery exists (config + external template approval);
>   ezypayment subscription renewal machinery is verified (payment-request-based,
>   appenders off by default). The "highest-ROI dev task" framing for greenfield
>   gateway implementation is superseded — see [integration-surfaces.md](integration-surfaces.md).
> The market-landscape evidence (competitive scans, pricing) in the middle sections
> remains valid; only the platform-capability claims are stale.

Strategic consulting on which operational SaaS use-cases are most feasible and
valuable to build on the EzyPlatform ecosystem, based on: (1) the SaaS landscape
research, (2) product teardowns of successful operational apps, and (3) EzyPlatform's
actual capability inventory.

This document answers: **"Given what Ezy already provides, what operational apps
can we build fastest, and how should the user flows work?"**

---

## Executive summary

EzyPlatform already covers **~70% of the infrastructure** needed for the most
promising operational SaaS categories. The four strongest opportunities, ranked
by feasibility × market value:

| Rank | Use case | Why it fits Ezy | What's missing | Effort to MVP |
|------|----------|-----------------|----------------|---------------|
| 1 | **Booking/scheduling for local services** (salons, spas, clinics, tutors — the Fresha pattern) | CRM + ecommerce + notifications + payment SPI already exist | Core scheduling engine, availability management | **4-6 weeks** |
| 2 | **Client portal / service business management** (HoneyBook/Dubsado pattern) | CRM + ecommerce + invoicing + notifications + task mgmt already exist | Booking/scheduling, client portal, proposals | **6-8 weeks** |
| 3 | **Course + community platform** (Skool/Teachable pattern) | Content + ecommerce + members + marketing automation already exist; ezypayment has subscription tables | Course delivery (drip, progress, certificates), community spaces | **8-10 weeks** |
| 4 | **Fitness/wellness studio OS** (variant of #1 — same scheduling core) | Same as #1 + membership/subscription support in ezypayment | Same as #1 + membership management | **5-7 weeks** |
| 5 | **Vertical marketplace** (Phase 2 evolution of #1) | All of the above + meeting + chat | Marketplace aggregation, discovery, reviews | **12-16 weeks** |

**Important discovery from capability inventory**: `ezypayment` already has
`payment_plans` + `payment_subscriptions` tables with CRUD and a web API
`POST /api/v1/ezypayment/subscriptions/create-from-product`. The surface for
subscription/recurring billing exists — needs verification whether automatic
renewal charging is automated, but the data model is in place. This significantly
reduces the effort for membership/subscription-based use cases (fitness studios,
course platforms).

**Key insight from landscape research**: the winning playbook in every category is
**vertical SaaS + embedded payments + local communication rails**. Monetize the
transaction, not just the subscription. Vietnam/SEA amplifies this because Western
incumbents are priced out (Kajabi $143-499/mo vs Vietnamese SME willingness-to-pay
of **VND 100-500K/mo ≈ $4-20**) and don't integrate Zalo/MoMo/VietQR.

### The monetization evidence (from landscape research)

The two most successful companies in the booking space prove the payments-first thesis:
- **Fresha**: free core software → monetize card processing (~2.29%) → 130K+ businesses,
  $1B+ valuation. The software is the acquisition channel; payments are the business.
- **Toast** (restaurant POS): earns **$5B+ from financial services vs $936M from
  subscriptions** — the canonical proof that embedded payments dominate SaaS revenue.
- **Booksy**: $29.99/mo subscription + 30% commission on new marketplace clients —
  generates the most user complaints precisely because of the commission model.

**Implication for EzyPlatform**: the payment SPI (PaymentService) is not just a
technical integration — it's the **revenue engine**. Implementing VN payment gateways
(MoMo, ZaloPay, VietQR) is the highest-ROI development task because it enables the
transaction-fee monetization model that Vietnamese SMEs accept more readily than
subscriptions.

### Vietnam market anchors

- Vietnam SaaS market: ~$780M in 2026 → $1.75B by 2032 at **14.4% CAGR**
- Vietnam e-learning: **$3.9B in 2025 → $12.6B by 2032 at 18.3% CAGR** — one of the
  fastest-growing segments
- Vietnam cloud ERP/SaaS sub-segment cited at **30% CAGR**
- **KiotViet** proves willingness to pay at scale: ~$76M ARR from 150K customers
  (VND 200K/mo pricing) — but covers POS/inventory, NOT services/booking/creator economy
- **Zalo**: 81M+ monthly users, 2.2B messages/day — the dominant communication rail.
  ZNS (notification service) is the transactional messaging channel businesses pay for
- **VietQR/Napas 247**: dominant bank transfer rails, near-zero cost, instant —
  any product must support QR-generated transfer with auto-reconciliation

---

## Landscape evidence — why these four

### Market data (from landscape research)

| Category | Market size | Growth | Competition in SEA/VN | Fit with Ezy |
|----------|-------------|--------|-----------------------|--------------|
| Booking/scheduling | $540M-1.6B | 10-19% CAGR | **Very low** — KiotViet/Sapo do POS, not real booking | ★★★★★ |
| Client portal/agency | $2-4B (est.) | 20%+ | **None** — no Vietnamese equivalent of HoneyBook | ★★★★★ |
| Course/community | $10.2B | 28% CAGR | **Low** — some LMS but no Skool-like community+course | ★★★★ |
| Fitness/wellness | $1.7-6.8B | 9-18% CAGR | **Low** — GymMaster.vn narrow, no modern studio OS | ★★★★ |
| Field service | $5.5B | 16% CAGR | **Low** — but requires mobile-first, wrong first move | ★★ |

### Key lessons from product teardowns

From analyzing Calendly, Acuity, Circle, Mighty Networks, Kajabi, Teachable, HoneyBook,
and Jobber:

**Universal pattern across ALL successful operational SaaS:**
```
DISCOVER → BOOK/ENGAGE → PAY → DELIVER → FOLLOW-UP → RETAIN
```

**The five most important features regardless of vertical:**
1. Online booking/scheduling with availability management
2. Automated notifications/reminders (email + SMS + in-app)
3. Payment collection at point of booking/engagement
4. CRM with customer history and segmentation
5. Marketing automation for retention and rebooking

**What users complain about in existing solutions (the gaps to exploit):**
- **Commission on existing clients** (Booksy 30% "Boost" fee — the #1 complaint in the entire booking landscape)
- Per-seat pricing traps (Calendly Teams → Enterprise cost cliff)
- SMS credit costs — Zalo ZNS is a cheaper alternative in Vietnam
- No Vietnamese language or payment methods in ANY Western tool
- Clunky, non-localized consumer experiences

**Circle.so evidence** ($68M ARR, 83% YoY growth):
- Started with online course creators as initial PMF
- White-label + built-in monetization was the key differentiator
- Subscription pricing $49-$399/mo — Vietnamese SMEs can't afford this
- Course delivery integrated with community = higher engagement than standalone LMS

**Kajabi vs Teachable evidence:**
- Kajabi wins on all-in-one marketing (funnels, automations, landing pages)
- Teachable wins on content flexibility but loses on marketing
- Both charge $39-$499/mo — Vietnamese educator sweet spot is $5-15/mo
- Course completion rates: self-paced 5-15% vs cohort/community-augmented 60-90%+

**Jobber evidence** (field service management):
- Core workflow: Request → Quote → Job → Invoice → Payment
- This is literally CRM + invoicing + scheduling — the Ezy shape
- Mobile-first is essential for field workers (but NOT for desk-based service businesses)

### The winning pattern from successful products

Every successful operational SaaS shares the same universal workflow:

```
DISCOVER → BOOK/ENGAGE → PAY → DELIVER → FOLLOW-UP → RETAIN
```

And the same five essential feature pillars:

1. **Identity + access** — who is the user, what can they do ← EzyLogin/EzyAccount ✅
2. **Catalog + commerce** — what's being sold, how to pay ← Ecommerce ✅
3. **Communication** — notifications, reminders, updates ← EzyMail + EzyChat ✅
4. **Operations** — scheduling, task management, tracking ← Task + custom ⚠️
5. **Marketing/retention** — campaigns, vouchers, automation ← EzyMarketing ✅

Pillars 1, 2, 3, 5 exist in Ezy. Pillar 4 (operations) is where custom development
concentrates.

---

## Use case 1: Service business management platform
### (The HoneyBook/Dubsado pattern — highest feasibility × value)

**What it is:** All-in-one platform for freelancers, agencies, consultants, and
service businesses to manage clients from inquiry to payment. Think: interior
designers, wedding planners, marketing agencies, photographers, consultants.

**Why it wins in Vietnam:** No Vietnamese equivalent exists. Freelancers and small
agencies currently manage clients through Zalo messages + Google Sheets + bank
transfer screenshots. Vietnam has ~5 million+ freelancers/small service businesses.

### The complete user flow

```
FLOW A: Client inquiry → Project delivery → Payment → Follow-up

1. DISCOVER
   Client finds the business (website, referral, Zalo)
   → fills out contact/inquiry form
   [EzySupport: POST /api/v1/contact-us with metadata]

2. QUALIFY + PROPOSE
   Business owner sees inquiry in CRM dashboard
   → reviews, qualifies lead
   → creates proposal/quote (service items, pricing)
   [ezycrm: customer record + lead stage tracking]
   [ecommerce: create draft order with service items]

3. PROPOSAL ACCEPTED → CONTRACT
   Client receives proposal link via email/Zalo
   → reviews, approves online
   → contract generated (template + e-signature placeholder)
   [ezymail: templated proposal notification]
   [custom: proposal acceptance page]

4. PROJECT EXECUTION
   Project auto-created from accepted proposal
   → tasks assigned to team members
   → client portal shows progress
   → file sharing, milestone tracking
   [task plugin: project + issues]
   [custom: client-facing project view]

5. INVOICING + PAYMENT
   Milestone completed → invoice generated
   → client receives payment link
   → pays via bank transfer/momo/ZaloPay
   → payment confirmed automatically
   [ecommerce: order → payment service SPI → callback]
   [ezymail: invoice notification + payment confirmation]

6. FOLLOW-UP + RETENTION
   Post-project feedback survey
   → client added to marketing automation
   → periodic follow-up emails
   → referral incentive voucher
   [ezymarketing: workflow automation]
   [ecommerce: voucher creation]
```

### What Ezy provides vs what needs building

| Feature | Provider | Status | Notes |
|---------|----------|--------|-------|
| Client CRM | ezycrm | ✅ Exists | Customer profiles, tags, stages, portraits |
| Contact/inquiry intake | ezysupport | ✅ Exists | Contact API + metadata allow-listing |
| Product/service catalog | ecommerce | ✅ Exists | Products with types, pricing, metadata |
| Proposal/quote creation | ecommerce | ⚠️ Partial | Draft orders exist but no client-facing proposal view |
| Online payment | ecommerce | ✅ Exists | PaymentService SPI — implement momo/ZaloPay/VietQR |
| Invoice generation | ecommerce | ⚠️ Partial | Invoice script exists, needs customization |
| Project management | task | ✅ Exists | Projects, issues, sprints, KPI |
| Client portal | ezyaccount | ⚠️ Partial | Account pages exist but no project-specific client view |
| Email automation | ezymarketing | ✅ Exists | Workflows, campaigns, templates |
| Notifications | ezymail | ✅ Exists | Templated mail pipeline |
| **Booking/scheduling** | — | ❌ Missing | **No scheduling engine — must build** |
| **Contract/e-sign** | — | ❌ Missing | No document signing — build simple version |
| **File sharing** | ezymedia | ⚠️ Partial | Media library exists but no client-facing file sharing |
| **Client portal dashboard** | — | ❌ Missing | Must build the aggregator view |

### The gap analysis — what to build as custom plugins

**Plugin: `ezyservice` (custom)**
- Proposal/quote builder UI (uses ecommerce draft orders underneath)
- Client-facing proposal acceptance page
- Client portal dashboard aggregating: project status + invoices + files + messages
- Intake form builder (uses ezysupport contact API underneath)
- Contract template engine (simple version — no legal e-sig initially)
- File sharing per project (uses media service underneath)

**Plugin: `ezybooking` (custom)**
- Service catalog with duration + pricing per service
- Staff/resource availability calendar
- Booking creation → confirmation → reminder flow
- Client self-service booking page
- Cancellation/rescheduling rules

### MVP scope (6-8 weeks)

**Phase 1 (weeks 1-3): Core flow**
- Service catalog in ecommerce (products as services)
- Inquiry intake via ezysupport
- Basic client CRM in ezycrm
- Proposal creation + acceptance flow
- Payment link generation (bank transfer first, momo later)

**Phase 2 (weeks 4-6): Client portal**
- Client portal page in ezyaccount extension
- Project status view (data from task plugin)
- Invoice listing + payment status
- File upload/download per project
- Basic email notifications

**Phase 3 (weeks 7-8): Polish**
- Booking/scheduling MVP (simple calendar, one service type)
- ezymarketing automation for follow-up
- Admin dashboard improvements
- Vietnamese localization

---

## Use case 2: Booking/scheduling platform
### (The Calendly/SimplyBook.me pattern — simplest to build)

**What it is:** Online appointment booking for service businesses — salons, spas,
clinics, tutors, consultants, photographers. Clients book available time slots;
the platform handles scheduling, reminders, payments, and cancellations.

**Why it wins in Vietnam:** Vietnamese salons/spas/clinics currently take bookings
via Zalo/phone/Facebook Messenger with paper or spreadsheet calendars. KiotViet
has a basic salon POS but not a real booking platform. No Vietnamese SimplyBook
equivalent exists.

### The complete user flow

```
FLOW B: Service setup → Client booking → Reminder → Service delivery → Follow-up

BUSINESS SIDE:

1. SETUP
   Owner creates services (name, duration, price, category)
   → adds staff members with their services + availability
   → sets business hours, breaks, holidays
   → configures booking rules (advance notice, cancellation policy)
   [custom: ezybooking admin screens]
   [ecommerce: services as products underneath]

2. BOOKING PAGE
   Platform generates public booking page per business
   → shows services, prices, available slots
   → client selects service → staff → date/time
   [custom: booking page (public, no login required)]
   [ezysupport: captcha protection on booking API]

CLIENT SIDE:

3. BOOKING
   Client fills: name, phone, email, notes
   → optionally pays deposit/full amount
   → receives confirmation (email + SMS/Zalo)
   [custom: booking API → creates order in ecommerce]
   [ezymail: confirmation email template]
   [ecommerce: payment if deposit required]

4. REMINDERS
   24h before: reminder email/notification
   1h before: second reminder
   [ezymarketing: workflow automation for reminders]
   [ezymail: reminder templates]

5. SERVICE DELIVERY
   Business sees today's bookings in dashboard
   → marks client as arrived/completed/no-show
   → if no-show: automated follow-up or penalty
   [custom: business dashboard]
   [ezycrm: customer record updated with visit history]

6. FOLLOW-UP
   Post-service: review request email
   → loyalty voucher for next visit
   → added to marketing automation for retention
   [ezymarketing: post-visit workflow]
   [ecommerce: voucher creation]
```

### What makes this simpler than Use Case 1

The booking engine is a well-bounded problem:
- Core entities: Service, Staff, AvailabilitySlot, Booking, BookingRule
- Core logic: availability calculation, conflict detection, slot generation
- Integration points: ecommerce (payment), ezymail (reminders), ezycrm (customer)

**No project management, no file sharing, no complex client portal** — just
scheduling + communication + payment. This makes it the fastest MVP.

### MVP scope (4-6 weeks)

**Week 1-2: Core engine**
- Service/staff/availability data model
- Slot generation + conflict detection algorithm
- Booking creation/cancellation API
- Public booking page (simple, mobile-first)

**Week 3-4: Integration + communication**
- Ecommerce integration for payment (deposit support)
- EzyMail templates for confirmation/reminder/cancellation
- Business dashboard (today's bookings, upcoming)
- Customer record creation in CRM

**Week 5-6: Polish**
- Rescheduling flow
- No-show handling
- Vietnamese/Zalo notification integration
- Basic reporting (bookings per day/week, revenue, no-show rate)

---

## Use case 3: Course/community platform
### (The Teachable/Skool pattern — highest revenue potential)

**What it is:** Platform for educators, trainers, coaches, and creators to sell
online courses with community engagement. Students enroll, access content, track
progress, earn certificates, and interact in a community space.

**Why it wins in Vietnam:** Vietnam has a massive education/training market.
Online learning boomed post-COVID. Existing Vietnamese LMS options are enterprise
focused or very basic. No Vietnamese equivalent of Skool (community-first) exists.
Kajabi at $179/mo is unaffordable for most Vietnamese educators.

### The complete user flow

```
FLOW C: Course creation → Student enrollment → Learning → Community → Completion

CREATOR SIDE:

1. SETUP
   Creator creates course: title, description, price, thumbnail
   → organizes content into modules → lectures/lessons
   → uploads video/audio/documents per lesson
   → sets drip schedule (optional), quizzes, certificates
   [custom: ezycourse course builder]
   [ecommerce: course as product for pricing/checkout]
   [ezymedia: video/file storage]

2. MARKETING + SALES
   Course listed on creator's landing page
   → marketing automation for promotion
   → voucher campaigns for launch
   → affiliate program for promoters
   [ezyarticle: landing pages]
   [ezymarketing: email campaigns, conversion tracking]
   [ecommerce: vouchers, affiliate/referral tracking]

STUDENT SIDE:

3. ENROLLMENT
   Student discovers course → clicks enroll
   → checkout (payment: bank transfer, momo, card)
   → auto-enrolled + welcome email
   → added to course community
   [ecommerce: checkout flow with payment SPI]
   [ezymail: welcome/onboarding email sequence]
   [custom: enrollment → course access grant]

4. LEARNING
   Student accesses course player
   → watches video, reads materials per lesson
   → progress auto-tracked per lesson
   → takes quiz at end of module
   → certificate issued at completion
   [custom: course player UI + progress tracking]
   [custom: quiz engine + certificate generation]

5. COMMUNITY ENGAGEMENT
   Student participates in course community
   → posts questions, shares results
   → joins live sessions (if scheduled)
   → earns points/gamification rewards
   [ezychat: community discussions]
   [meeting: live sessions/webinars]
   [custom: gamification layer]

6. COMPLETION + RETENTION
   Course completed → certificate issued
   → review request → referral incentive
   → cross-sell to next course
   → ongoing community access
   [ezymail: completion + cross-sell emails]
   [ezymarketing: retention workflow]
```

### What Ezy provides vs what needs building

| Feature | Provider | Status | Notes |
|---------|----------|--------|-------|
| Content pages | ezyarticle | ✅ Exists | Landing pages, blog posts |
| Product/checkout | ecommerce | ✅ Exists | Courses as products |
| Payment | ecommerce SPI | ✅ Exists | Need VN payment gateway implementation |
| Email automation | ezymarketing | ✅ Exists | Welcome, drip, completion, cross-sell |
| Community chat | ezychat | ⚠️ Partial | Chat exists but needs course-specific rooms |
| Live sessions | meeting | ⚠️ Partial | 0.0.1 — link sharing works, programmatic creation unclear |
| Member profiles | ezyaccount | ✅ Exists | User profiles, avatars |
| **Course player** | — | ❌ Missing | Video player + progress tracking — must build |
| **Drip content** | — | ❌ Missing | Time/lesson-based content unlocking — must build |
| **Quiz engine** | — | ❌ Missing | Question types, scoring, pass/fail — must build |
| **Certificates** | — | ❌ Missing | Template + generation — must build (simple) |
| **Progress tracking** | — | ❌ Missing | Per-lesson completion tracking — must build |
| **Gamification** | — | ❌ Missing | Points, leaderboards, badges — must build |

### MVP scope (8-10 weeks)

The course platform is the most complex because the content delivery layer
(player, progress, drip, quizzes) is entirely custom. However, the revenue
potential is highest (courses at $50-500 per enrollment vs $20-50/mo for SaaS).

---

## Use case 4: Vertical marketplace
### (Connecting service providers with clients)

**What it is:** A marketplace layer on top of Use Cases 1+2 — aggregating service
providers (salons, clinics, tutors, consultants) into a discoverable platform
where clients can find, compare, book, and pay.

**This is a Phase 2 expansion** — not a standalone starting point. You need
the underlying service management tools working first.

### Key architectural insight

The marketplace doesn't need new plugins — it's a **composition layer** on top
of the existing stack:

```
Marketplace frontend (custom theme)
  ├── Discovery: search/filter service providers
  │   └── ezyarticle content + custom search
  ├── Comparison: pricing, reviews, availability
  │   └── ecommerce product data + custom review aggregation
  ├── Booking: same flow as Use Case 2
  │   └── ezybooking engine
  ├── Payment: same as Use Case 1/2
  │   └── ecommerce payment SPI
  └── Communication: same as Use Case 1/2
      └── ezymail + ezymarketing
```

---

## The universal flows — what every use case shares

Regardless of vertical, these flows appear in EVERY operational SaaS. Ezy already
covers most of them:

### Universal flow 1: User registration → First productive use

```
Visitor → Sign up (EzyLogin: email/social) → Verify email (EzyMail)
  → Complete profile (EzyAccount) → First action (create service/course/project)
  → First success moment (first booking/enrollment/payment)
```

Ezy covers steps 1-3 fully. Steps 4-5 depend on the custom plugin.

### Universal flow 2: Payment collection

```
Order created → Payment link generated → Client pays
  → Payment callback → Order status updated → Confirmation email
  → Receipt/invoice generated
```

Ezy covers this **completely** through ecommerce + payment SPI + ezymail.
The only custom work is implementing VN payment gateway plugins (momo/ZaloPay/VietQR).

### Universal flow 3: Notification + reminder

```
Event occurs (booking created, deadline approaching, payment confirmed)
  → ezymail templated email sent
  → ezymarketing workflow triggered
  → In-app notification pushed
```

Ezy covers this fully. The templated-mail pipeline + workflow automation handle
all notification needs.

### Universal flow 4: Customer lifecycle management

```
New customer (ezycrm auto-created)
  → Tags applied based on behavior
  → Marketing automation enrollment
  → Lifecycle stage progression (lead → customer → repeat → advocate)
  → Churn risk detection
```

Ezy covers this through ezycrm + ezymarketing. Customer portraits, lifecycle
stages, VIP marking, automated workflows.

---

## Vietnam/SEA specifics that affect design

### Payment methods (critical)

| Method | Market share | Integration path |
|--------|-------------|------------------|
| Bank transfer (QR) | Highest for SME | VietQR — display QR code, manual/auto verify |
| MoMo | ~60% e-wallet share | MoMo API → implement as PaymentService SPI |
| ZaloPay | ~30% e-wallet share | ZaloPay API → implement as PaymentService SPI |
| VNPay | Card + bank | VNPay gateway → implement as PaymentService SPI |
| COD | Still significant | Built into ecommerce order types |

### Communication channels

| Channel | Importance | Integration path |
|---------|-----------|------------------|
| **Zalo OA** | Critical — 81M+ users | Zalo OA API for notifications, customer service |
| Email | Important for formal docs | EzyMail ✅ already exists |
| SMS | For OTP + urgent reminders | SMS gateway → implement as mail delivery service |
| Facebook Messenger | Secondary | Manual or API integration |
| In-app notification | Growing | EzyChat/socket ✅ exists |

### Pricing sensitivity

Vietnamese SME willingness to pay for SaaS is roughly **$5-30/month** —
an order of magnitude below Western pricing. This means:

1. **Transaction-fee models work better** than subscription-only (the Fresha model)
2. **Free tier + paid premium** for basic operations (the freemium model)
3. **Bundle pricing** (all-in-one is attractive when alternatives cost 5-10x more)

---

## Recommended build order — evidence-based sequencing

The sequencing is driven by three evidence-based principles:
1. **Software first, marketplace second** — the Booksy/Fresha lesson: aggregate
   supply through cheap SaaS, then layer discovery on top
2. **Monetize the transaction, not just the subscription** — the Toast/Fresha lesson:
   payment margin exceeds subscription revenue at scale
3. **Reuse before build** — every phase should maximize use of existing plugins

```
Phase 1: Booking engine (ezybooking) — 4-6 weeks
  WHY FIRST: Highest platform fit, biggest whitespace, simplest custom code.
  The core scheduling engine is a well-bounded problem (availability rules,
  slot generation, conflict detection — pure domain logic, no platform limitation).
  
  BUILD: tables for services/staff/availability-rules/bookings + reminder pipeline
  REUSE: ecommerce (products as services, checkout links), ezymail (confirmations/
  reminders), ezycrm (customer records), ezysupport (captcha on booking API),
  ezymarketing (reminder workflows)
  MONETIZE: payment margin on deposits + booking fees
  
  VALIDATES: the ecommerce + communication integration end-to-end

Phase 2: Client portal + proposals — 4-6 weeks
  WHY SECOND: Uses literally EVERY existing plugin (highest platform fit of any
  category). Serves Vietnam's large freelancer/agency economy. No local competitor.
  
  BUILD: proposal builder + client portal dashboard + file sharing per project
  REUSE: everything from Phase 1 + task plugin (project tracking) + ezymedia
  (file storage) + ezyaccount (client-facing pages)
  
  NOW YOU HAVE: a HoneyBook alternative for Vietnam

Phase 3: Course + community platform — 6-8 weeks
  WHY THIRD: Largest long-term market (VN e-learning CAGR 18-19%), but most
  complex custom code. Community-integrated courses reach 60-90% completion
  vs 5-15% self-paced — the engagement layer is the product.
  
  BUILD: course player + progress tracking + drip logic + quiz engine + certificates
  REUSE: ezyarticle (lesson content + gating), ecommerce (course as product),
  ezypayment (subscription tables — verify renewal automation), ezymarketing
  (drip campaigns — CONTINUATION runs can literally implement time-based drip),
  ezychat (community discussions), meeting (live sessions), ezyrating (reviews)
  
  NOTE: ezymarketing workflow engine is a hidden gem — trigger/step/participant
  automation system reusable for drip sequences beyond marketing

Phase 4: Marketplace aggregation — 4-6 weeks
  WHY LAST: Needs supply density from Phases 1-3. Marketplace is a cold-start
  business — but with SaaS-first sequencing, supply is already on the platform.
  
  BUILD: discovery/search, comparison, review aggregation, cross-provider booking
  REUSE: everything above
```

Each phase is independently valuable — you can monetize after Phase 1.

---

## Critical cross-cutting requirements (from capability inventory)

These are platform-level facts that affect ANY use case built on Ezy:

1. **Silent-failure culture**: the biggest operational risk is *absence of action
   with no error* — ezymail empty SMTP host, ezymarketing's 11 processors,
   ecommerce background processors. Any deployment needs a processor-health
   checklist and monitoring.

2. **VN payment gateway implementation is the highest-ROI dev task**: implementing
   MoMo/ZaloPay/VietQR as PaymentService SPI plugins enables the transaction-fee
   monetization model that Vietnamese SMEs accept. Without this, you're limited
   to bank transfer + PayPal.

3. **Zalo ZNS integration is the #1 differentiator**: no Western competitor
   integrates Zalo. Adding Zalo ZNS as a notification channel alongside email
   makes every use case dramatically more valuable for Vietnamese businesses.

4. **ezypayment subscription surface exists but unverified**: `payment_plans` +
   `payment_subscriptions` tables + CRUD exist. Must verify whether renewal
   charging is automated before committing to subscription-based use cases.

5. **task + meeting are 0.0.1**: do not build a business on them programmatically.
   Use them as human tools in admin; for programmatic integration, build your own
   equivalents or wait for 0.0.2+.

---

## What NOT to build

Based on the landscape research and Ezy's constraints:

1. **Don't build generic horizontal tools** (another CRM, another PM tool) —
   the market is saturated and Ezy's strength is in composable vertical solutions.
2. **Don't build POS/inventory management** — KiotViet/Sapo dominate this in Vietnam
   with deep market penetration. Partner or integrate instead.
3. **Don't build a generic website builder** — EzyArticle already handles content.
   Focus on the operational layer, not the presentation layer.
4. **Don't try to compete with Zalo as a messaging platform** — integrate with it.
   Zalo is the communication rail in Vietnam, not a competitor.
5. **Don't build enterprise features first** — Vietnamese SMEs need simple,
   affordable tools. Enterprise complexity kills adoption.

---

*This document will be updated with detailed findings from the ongoing product
teardown and capability inventory research. The use cases and flows above are
based on landscape evidence and successful product patterns — they should be
validated with real Vietnamese business owners before committing to a build.*
