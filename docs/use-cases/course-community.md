# Course & community platform on EzyPlatform — integration analysis

**Read this if your idea sells knowledge** — online courses, cohort programs,
paid communities, memberships, coaching at scale. Target shapes: creators,
educators, coaches, training businesses. Reference products distilled here:
Kajabi, Circle, Skool, Ruzuku (for learning-science evidence), with Teachable/
Thinkific as secondary references.

This is reference material, not a proposal. It answers: *what does a
course+community platform actually require, what does EzyPlatform give you, what
must you build, and how hard really?*

> **REUSE-FIRST REVISION (2026-11-30):** per [../integration-surfaces.md](../integration-surfaces.md):
> (1) ezypayment has payment-plans + subscriptions APIs AND Vietnamese gateway
> checkouts already — the subscription verification items move to
> infrastructure-vietnam.md §8.0's same-day checks; (2) first-week activation
> messaging re-baselines against ezyoa if it covers Zalo OA (verify there) —
> the AutoDM-equivalent channel may already exist; (3) content structure note:
> ezyarticle already provides post hierarchy, and the GraphQL plugin's script
> fetchers can prototype thin read APIs quickly — useful for validating the
> course-player UX before committing to the full Java core. The video pipeline,
> progress tracking, community feed, gamification remain genuinely custom — the
> bulk of this archetype's cost, unchanged.

---

## 1. What you are actually building — honest scope assessment

The course+community archetype is the **largest domain core** of all the
archetypes in this series. Where booking is compact-but-unforgiving and
clientflow is broad-but-shallow, courses are broad AND deep:

- **Content hierarchy is a recursive structure with behavior.** Modules contain
  lessons contain quizzes; drip schedules attach per node; progress tracks per
  leaf; completion aggregates upward. Circle and Kajabi both effectively implement
  the recursive container-node model — because flat alternatives collapse under
  real course shapes.
- **Video is infrastructure, not a feature.** HLS adaptive-bitrate encoding is
  the industry standard. Circle transcodes uploads to HLS ladders; Kajabi caps at
  4GB/1080p via Wistia. **The structural fact: watch-enforcement ("student must
  watch 90% before proceeding") is only possible with a first-party player** —
  embedded YouTube/Vimeo players don't report reliable per-interval watch data.
  If enforcement matters to your customers (it does to anyone selling certified
  or compliance training), you need real video hosting.
- **Completion is the product's truth and the industry's scandal.** The Ruzuku
  study (27,000 courses, 1.3M enrollments) is the best public evidence base:
  self-paced completion 41.9%, cohort 53.4%; lesson discussion features +13.6
  percentage points; assessments +16.7 points; **first-week-active students
  complete at 78.2% vs 17.2% for everyone else — a 4.55× multiplier**. Everything
  in the product either feeds first-week activation or is decoration.
- **Community is not a forum bolt-on.** Skool's disruption was making gamified
  community the retention engine with courses attached — and its exact mechanics
  are documented and copyable (§4). Circle shows the space-based flexible model.
  Either way, community is a first-class entity graph, not comments under lessons.

The Vietnam context sharpens everything (§7): creators currently sell through
Zalo DMs, deliver Google Drive/unlisted-YouTube links with zero access control,
and piracy is rampant. The entire value proposition is access control + community +
completion mechanics that the manual flow cannot provide.

---

## 2. Capability map — what exists vs what you build

Legend — **L1** turnkey / **L2** API-ready / **L3** partial / **L4** absent.

### 2.1 The domain core — all L4, all yours

| Capability | Level | What it really involves |
|---|---|---|
| Curriculum structure | L4 | Recursive container nodes: module/lesson/quiz with parent_id; lesson = featured media + body blocks + attachments (multi-block won over single-typed in reference products); ordering, publishing state per node |
| Video pipeline | L4 | Upload → transcode to HLS ladder → signed-URL playback; storage economics matter at scale (zero-egress-fee storage like Cloudflare R2 is the standard cost answer); auto-captions are table stakes since Skool shipped them on every plan |
| Watch-progress tracking | L4 | `lesson_progress` upserts keyed (user, lesson); **cumulative unique watched-interval tracking** — not max-playhead, because students skip; ~1M rows/course scale is fine with proper indexing; counter caches per enrollment |
| Drip scheduling | L4 | Three documented models: relative days-after-enrollment (preserving time-of-day), fixed datetime, prerequisite-completion. `unlock_at` per (user, node); manual full-access overrides per student; **progress survives unenrollment but not account deactivation** — documented semantics worth copying exactly |
| Quizzes/assessments | L4 | Question banks, per-question types, scoring, pass thresholds, retake rules. +16.7 completion points in the Ruzuku evidence — this is not optional garnish |
| Certificates | L4 | Serial-numbered with public verification URLs; template system (Liquid/HTML-style); issued on completion events |
| Community spaces | L4 | Circle's space model: feed/chat/events/courses as composable containers with per-space access rules. Posts, comments, likes, moderation. This is a full miniature social product |
| Gamification | L4 | Skool's exact documented system — see §4; points, levels, level-locked content, leaderboards |
| Membership/paywall | L4+L3 | Access control entangling purchases/subscriptions with content/spaces. **ezypayment has `payment_plans` + `payment_subscriptions` tables with CRUD and web API — but renewal automation is unverified [VERIFY]**; if renewal processing doesn't exist, you build the dunning+renewal engine |
| Cohort machinery | L4 if used | Cohort entities, enrollment windows, per-cohort progress pacing, cohort-scoped community spaces. 53.4% vs 41.9% completion is the evidence case |
| Live sessions | L3 | Reference products all integrate live video (Circle events, Kajabi). EzyPlatform's meeting plugin is v0.0.1 zero-docs — do NOT depend on it; integrate external providers or treat live as out-of-scope v1 |

### 2.2 What EzyPlatform composes around your core

| Capability | Level | Plugin + mechanism | Limits |
|---|---|---|---|
| Student identity, login | **L1** | ezylogin — registration, social login, profiles | Authorization (who owns which enrollment) always your own queries |
| Payment collection | **L2** | PaymentService SPI — VN reality: VietQR one-time + manual-transfer installments (infrastructure-vietnam.md) | **The subscription gap is severe in VN**: Skool/Kajabi/Circle monetization is recurring-card-billing-native; VN has no Stripe, no broad card-on-file rails. Your membership model must design around manual renewal payments + reminder-driven retention, or ewallet tokenization where negotiable. This is THE structural monetization difference — think annual-upfront pricing more than monthly subscriptions |
| Checkout/cart | **L2/L3** | ecommerce — courses as products is a natural fit for one-time purchases; coupons, order management reusable | Access-grant entanglement: purchase → enrollment automation is your code listening to order events |
| Templated email | **L1** | ezymail — receipts, welcome sequences, certificates | Silent-failure trap as always |
| Onboarding/nurture automation | **L2** | ezymarketing — drip sequences, the first-week activation campaigns | **First-week activation is the highest-leverage automation in the entire product** (the 4.55× evidence). Skool's killer feature is an AutoDM within 1-5 minutes of joining; your equivalent: immediate welcome sequence + checklist + early shallow win (see §4). ezymarketing workflows fit this well — loosely coupled, time-based |
| CRM | **L2** | ezycrm — student segmentation for marketing | Learning analytics (progress, drop-off) live in YOUR tables, not CRM |
| Community chat realtime | **L3** | ezychat exists — channels, webhooks since v0.3.5, E2EE since v0.3.6 | **But: no course-specific structures** — no space-per-cohort provisioning, no level integration, no feed-style long-form posting. ezychat is chat; community platforms are feed+spaces+gamification. Realistic: build your feed/spaces yourself; optionally embed ezychat for realtime chat-style spaces. Events are in-process only, never cross-server |
| Content/marketing pages | **L1** | ezyarticle — the entire marketing site, landing pages per course | — |
| Support/contact | **L2** | ezysupport — student support intake, FAQs | — |
| Certificates/mail merge documents | **L3** | ezymail templating for email delivery; PDF certificate generation unclear **[VERIFY]** — likely you render PDFs yourself | — |

---

## 3. The learning-core data model — condensed

```
course            — metadata, pricing linkage, publishing state
node              — recursive: id, parent_id, type (module|lesson|quiz|assignment),
                    ordering, body blocks json, featured media, attachments,
                    drip rules, published state
enrollment        — (user, course), source purchase, enrolled_at, status,
                    full-access override flag
lesson_progress   — (user, lesson) upserted: watched_intervals json
                    (cumulative unique segments, not playhead), completed flags,
                    last_position
enrollment_stats  — counter caches: completed lessons, percent, last activity —
                    never compute aggregates on the fly for dashboards
unlock_schedule   — (user, node) → unlock_at materialized at enrollment time
                    per drip rule; manual overrides preserved distinctly
quiz / question / attempt — scoring, thresholds, retakes
certificate       — serial, verification slug, issued-on completion events
cohort            — enrollment windows, pacing calendar, linked spaces
space             — community container: type (feed|chat|event|course-linked),
                    access rules, ordering
post / comment / like — the community graph
member_level      — points, computed level, per-community scoping
```

**Two design rules distilled from reference-product behavior:**

1. **Progress data is precious and append-mostly.** Watched-interval union
   arithmetic must be idempotent under client retries (players send overlapping
   heartbeats); progress survives unenrollment (re-enrollment restores) but not
   account deletion. Get the upsert semantics exactly right — students experience
   progress loss as product betrayal.
2. **Drip materializes at enrollment.** Compute `unlock_at` rows when the student
   enrolls, preserving time-of-day for relative rules; manual overrides are
   separate rows that win over computed ones. Do not evaluate drip rules at
   read-time — the access check must be a simple timestamp comparison.

---

## 4. Gamification and activation — the documented mechanics worth copying exactly

**Skool's system (documented in full):**

- **1 like received = 1 point.** Nothing else awards points. Users cannot farm
  points — only contributions others value count. Elegant anti-gaming by
  construction.
- **9 levels with geometric thresholds: 5 → 20 → 65 → 155 → 515 → 2,015 → 8,015
  → 33,015 points.** Level 2 at just 5 likes is the shallow hook — almost everyone
  can reach it in week one; level 9 is years of contribution.
- **Level-locked courses**: content unlocks at member level — the mechanism
  converting community participation into content-consumption sequencing.
- **Per-group scoping**: levels are per community, not global — your reputation
  in one group doesn't leak elsewhere.
- **Daily activity heatmap** on profiles — visible consistency signaling.

**Circle's alternative**: customizable level names/thresholds, workflow-awarded
points (automation can grant points for behaviors beyond likes), top-10
leaderboards over 7d/30d/all-time windows.

**First-week activation design (the retention engine, evidence-backed):**

1. **Immediate contact**: Skool AutoDM within 1-5 minutes of joining is its
   documented killer feature. VN adaptation: instant Zalo OA message or email +
   in-app welcome with one clear first action.
2. **Checklist onboarding**: visible 3-5 step checklist (complete profile, introduce
   yourself, watch first lesson) with progress UI — Circle and Skool both use
   sidebar checklists.
3. **Shallow early win**: level-2-at-5-likes is deliberately reachable in week one.
4. **Day-3 intervention**: automation targeting members with no lesson started by
   day 3 — this is exactly the ezymarketing-shaped workflow (time-based, loosely
   coupled, template-driven).
5. **The category-wide measurement gap**: no reference product exposes per-lesson
   drop-off curves — where exactly students stop watching. Instrumenting this from
   day one is a differentiation opportunity that costs only a metrics pipeline
   you need anyway.

**Dunning reality check for VN**: Stripe's documented smart-retry behavior (8
attempts over 14 days) powers the reference products' subscription recovery —
and none of it exists in Vietnam. Manual-renewal membership means your "dunning"
is actually a renewal-reminder sequence: pre-expiry ZNS/email sequence starting
14 days out, expiry-day message, grace-period access decision (industry standard:
3-7 days grace), win-back sequence post-expiry. Budget this as core monetization
machinery, not edge-case handling — when renewals are manual, the reminder
sequence IS your revenue retention.

---

## 5. Vietnam market context — the structural gap

Verified competitive facts (November 2026 research):

- **Marketplace economics are extractive**: Unica/Edumall take 50-60% of
  marketplace sales and drive price erosion (courses commoditized to 99-199k VND
  price points). Creators hate them but lack alternatives.
- **Hifunnel (490k-1.96M VND/month) is essentially alone** as the "Vietnamese
  Kajabi" — funnel-builder plus course hosting. Hoola is a distant second.
  **No platform in the market has a Skool/Circle-like community layer at all.**
- **The manual creator flow is the real competitor**: Zalo DM sales → bank QR
  transfer → manual bank-app checking → Google Drive or unlisted YouTube link
  delivery. Zero access control, zero completion tracking, zero community — and
  piracy is rampant (pirate bundle sites resell course collections).
- **Implications for scope priorities**:
  1. Access control IS the product — expiring signed URLs for video, per-user
     entitlements, no plaintext shareable links. Every creator has been burned.
  2. Community+course in one product is unoccupied whitespace — the Hifunnel
     alternative doesn't include it.
  3. The sub-490k entry tier is open — Hifunnel's floor prices out small creators.
  4. Payment per-sale economics matter: creators compare platform cost against
     marketplace commission (50-60%!) — even 10% transaction fees look generous
     by comparison, though unit-economics.md explains the commission tolerance
     nuances.
  5. Piracy resistance is a feature you can sell: signed expiring video URLs,
     per-user watermarking (advanced), no download exposure. But be honest —
     screen recording is undefeatable; what you're selling is friction plus
     access revocation.

---

## 6. Effort estimate — with reasoning

Assumptions: 1-2 Java developers fluent in EzyPlatform. Not included: native
mobile apps, marketplace development, live-video infrastructure.

| Component | Estimate | Reasoning |
|---|---|---|
| Curriculum + progress core (entities, hierarchy, drip materialization, progress upserts) | 4-6 wks | The cleanest part — well-understood model, heavy test burden on progress arithmetic |
| Video pipeline (upload, transcode integration, HLS playback, signed URLs) | 3-5 wks | Use external transcoding (ffmpeg pipeline or mux-style service); the player integration + watch-interval telemetry is the fiddly part |
| Quizzes + certificates | 2-3 wks | Standard mechanics; PDF generation for certificates needs verification |
| Community spaces + feed + likes | 4-6 wks | A miniature social product — posts, comments, moderation, notifications. Do not underestimate; this is where "course platform" becomes "platform" |
| Gamification | 1-2 wks | Mechanics are simple (documented exactly above); the leaderboard performance and level computations need care at scale |
| Membership/paywall + purchase→enrollment automation | 2-4 wks | Depends on ezypayment renewal verification [VERIFY]; manual-renewal machinery + grace-period logic |
| Student-facing screens (course player, community UI) | 4-6 wks | The course player is product-grade frontend; community is another full UI surface |
| Admin/creator screens (course builder, member management, analytics) | 3-5 wks | Course builder with drag-ordering recursive nodes is the deep one |
| Onboarding automation + activation campaigns | 1-2 wks | ezymarketing integration + the in-product checklist/DM machinery |
| Payment integration (VietQR, renewal sequences) | 2-4 wks | Shared spike with other archetypes; see infrastructure-vietnam.md |
| **Total** | **~26-41 dev-weeks** | **≈ 6.5-10 months for one strong dev; 4.5-6 for a pair — the largest archetype core** |

**Scope-cut guidance** (the honest version): courses-without-community is
Hifunnel's game and you'll fight their incumbency; community-without-courses is
a hard monetization story in VN. The whitespace is specifically the combination.
If forced to cut: ship course+paywall+community-feed first, defer quizzes,
certificates, cohorts, gamification to v2 — but keep first-week-activation
automation in v1, because retention evidence says it's the whole game.

---

## 7. Verify-before-building list

1. **[VERIFY] ezypayment subscription renewal automation** — tables/CRUD/API exist;
   does anything actually charge renewals? Almost certainly you build renewal
   machinery regardless (VN manual-renewal reality), but the answer shapes how much.
2. **[VERIFY] Media pipeline access control** — can the platform's media library
   serve signed, expiring, per-user-authorized URLs? If not, budget building the
   video-serving layer yourself (standard practice: object storage + CDN signed
   URLs, e.g. R2+Cloudflare).
3. **[VERIFY] Video transcoding path** — nothing exists in-platform. External
   service or self-run ffmpeg workers; cost model at scale (this is a real
   infrastructure cost line — budget it into unit economics).
4. **[VERIFY] ezychat embeddability** — if considering it for chat-style spaces:
   can channels be provisioned programmatically per cohort/space, and can its UI
   embed inside your community screens? Webhooks exist (v0.3.5+) but embedding
   depth is undocumented.
5. **[VERIFY] ezymarketing enrollment triggers** — programmatic workflow enrollment
   on purchase/join events.

---

## 8. What NOT to build — course-specific traps

1. **Do not build live-video instruction in v1** — meeting plugin is 0.0.1; real
   live video is its own infrastructure. Zoom/Meet links in lesson content cover
   the need at this market stage.
2. **Do not build a marketplace** — Unica/Edumall's 50-60% extractive model is
   the cautionary tale, not the template. Your creators bring their own audiences;
   marketplace demand-generation is a different business with cold-start death.
3. **Do not skip access control for launch speed** — it IS the product in a market
   where the alternative is pirated Drive links. Shipping courses without signed
   URLs is shipping nothing.
4. **Do not implement max-playhead progress** — students skip backward and forward;
   only cumulative unique-interval tracking is honest. The data model cost is small;
   retrofitting is painful.
5. **Do not build certificates as images without verification URLs** — the serial
   + public verification is what makes them worth more than a Canva export.
6. **Do not try to use ezychat as your community feed** — it's a chat product;
   feeds are different interaction physics (async, long-form, threaded). Use it at
   most for real-time chat spaces, build the feed yourself.
7. **Do not assume monthly subscriptions work** — VN rails push you to annual
   upfront + manual renewal sequences. Pricing model design must precede payment
   machinery design (unit-economics.md).
8. **Do not defer the activation instrumentation** — per-lesson drop-off and
   first-week-activation cohort metrics cost little at the start and are the data
   your retention decisions run on. Nobody in the category has drop-off curves;
   having them is an enduring analytical edge.
