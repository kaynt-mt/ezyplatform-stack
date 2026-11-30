# Booking/Scheduling Engine — Deep Domain Design Reference

> Specification reference distilled from the actual help documentation of Calendly, Acuity/Squarespace Scheduling, SimplyBook.me, Fresha, Booksy, and Mindbody, plus engineering literature on availability algorithms, concurrency control, timezone handling, and reminder pipelines. Every non-obvious claim cites its source product/document. Where products disagree, all variants are documented so the engine can support each model.

**Primary sources:**
- Calendly Help Center — help.calendly.com / calendly.com/help
- Acuity Scheduling Help Center — help.acuityscheduling.com
- Fresha Help Center — fresha.com/help-center
- SimplyBook.me Help Wiki — help.simplybook.me
- Booksy Biz Help Center — support.booksy.com
- Mindbody Support — support.mindbodyonline.com
- Engineering blogs: clixo.sh double-booking guide, Engineering Morsels DST article, dev.to booking-slot DST articles

---

# 1. The Complete Domain Entity Model

## 1.1 Service / Appointment Type / Event Type

The core bookable thing. Three different archetypes exist in the wild and the engine must support all of them:

| Archetype | Used by | Defining trait |
|---|---|---|
| **1:1 appointment type** | Acuity, Fresha, Booksy, SimplyBook.me | Client picks a service, then a time within provider availability |
| **Event type** | Calendly | Host-centric: the event type owns duration/availability/rules; services are not shared across hosts |
| **Group class type** | Acuity, Mindbody, Fresha (group appointments) | Happens at specific offered times, capacity > 1, enrollment-based |

### Fields (union of all products)

**Identity & display**
- `name` — shown on scheduling page and in all notifications (Acuity).
- `description` — condensed with "Show all" expansion on the booking page (Acuity).
- `image` — displayed on scheduler; formatting requirements apply (Acuity, Fresha).
- `color` — internal calendar color-coding only, never shown to clients (Acuity, Fresha).
- `category` — grouping for display; categories list alphabetically (hack: Acuity users prepend spaces to reorder since ordering is alphabetical) (Acuity).
- `private/hidden flag` — hidden from public page but bookable via direct link (Acuity "private", Calendly "secret").
- `active/inactive` — deactivating keeps existing bookings but blocks new ones.

**Duration & time structure**
- `duration_minutes` — 1 to 1440 (24h) in Acuity. **Critical behavior: editing duration later retroactively applies to existing appointments of that type in Acuity** — existing bookings are rescheduled to the new duration. In Fresha, by contrast, a price/duration change prompts the user to optionally apply it to future appointments; if not applied, existing appointments keep original values. **Design decision: snapshot duration/price onto the booking at creation, and choose per-product whether edits propagate. Fresha's prompt-based model is the safer default.**
- `padding_before_minutes` / `padding_after_minutes` — cleanup/prep/travel buffers attached to the service (Acuity: "Block off time before or after appointment"; Calendly: "buffers"; Fresha: "extra time"). Semantics from Acuity:
  - Padding does not overlap with itself: 10 min before + 10 min after = 20 min between two appointments.
  - Padding is ignored before the first appointment in an availability window (no padding before the opening edge of a shift).
  - Clients see only the service duration, never padding.
  - Occupied time = duration + padding; a gap smaller than duration+padding never shows as bookable.
  - Padding does NOT sync to third-party calendars — only base duration does.
  - **Negative padding is possible in Acuity** to deliberately create overlapping appointments; resource consumption still spans the full positive duration.
- `processing_time` / segmented duration (Fresha-style variant): some salon services split into segments (e.g., apply color → processing time where staff is free → finish). Fresha models this with service "extra time"; high-end salon software models three segments (start, processing, finish). Worth supporting as `segments[]` if targeting beauty vertical.
- `capacity` — max attendees. For group classes: `max_number_of_people`; blank/0 converts a class back into a 1:1 appointment type in Acuity.

**Pricing**
- `price` — optional; blank means free booking without payment (Acuity). Price type enum: `fixed`, `from` (minimum price), `free` (Fresha).
- **Price variants matrix**: Fresha's "advanced pricing and duration" allows overriding duration+price **per team member AND per location** — e.g., senior stylist charges more, or the same service differs across locations. This is a `(service, staff?, location?) → (price, duration)` override table.
- `tax_rate_override` — per-service tax rate (Fresha).
- Price change behavior: Acuity price changes apply only to new bookings; total paid is snapshotted on the booking (visible in reports: "The Total column displays the price the client paid... can differ... if the client used a coupon or you changed the price after the client booked").

**Assignment rules**
- `staff_assignments[]` — which team members can perform this service (Fresha: checkbox list; service bookable with ANY selected member). This is the skills matrix.
- `location_assignments[]` — which locations offer it (Fresha). Removing a location/staff member affects only new bookings; existing appointments unchanged.
- `resource_requirements[]` — see §1.3.
- `team_members_required` flag — can be OFF for resource-only services (sauna, tanning bed); then bookable 24/7 unless limited by resource availability schedule or online booking settings (Fresha).

**Booking rules per service**
- `availability_schedule_override` — Acuity "availability and scheduling limits by appointment type" allows grouping appointment types into availability groups, each with own hours and limits, on the same calendar. Fresha "limit online service availability" restricts a service to specific times/days/dates (e.g., promotions).
- `payment_policy_override` — deposit/no-show fee customized per service (Fresha).
- `online_booking_enabled` — per-service toggle (Fresha).
- `intake_form_ids[]` — forms attached per appointment type (Acuity).
- `add_ons[]` — optional extras with own price/duration that extend the appointment (Fresha add-ons, Acuity add-ons). **Note: Acuity start-time-interval calculation uses base durations only, add-ons excluded.**
- `confirmation_message` — custom message shown post-booking ("what to bring") (Acuity).
- `booking_window_override` — min notice / max advance can be per-service.

**Series flag**
- `clients_must_sign_up_for_all_times` — converts group class into a series: client booking once is enrolled in all sessions; price is for the whole series, not per session; once first session passes, no new online signups (manual add only) (Acuity).

## 1.2 Staff / Provider / Team Member / Host

- `name`, `email`, `phone`, `photo`, `bio` (displayed on booking page in Booksy/Fresha marketplace model).
- `service_assignments[]` — skills matrix (which services they perform).
- `location_assignments[]` — multi-location staff; Fresha shows greyed-out blocks for their bookings at other locations and prevents double booking across locations automatically.
- `schedule` — their working hours (see §1.4). Fresha: repeating shifts with weekly/2/3/4-weekly patterns, up to 10 shifts per day, optional end date. Calendly: each user owns named "schedules" reusable across event types.
- `commission_rate` — exists in Fresha/Booksy/Mindbody (payroll vertical). Not core to booking logic but needed for reporting.
- `priority` — Calendly round robin priority stars (per-event-type host priority).
- `permissions/role` — see §8.3.
- `connected_calendar_accounts[]` — each staff member syncs own external calendars (max one connection per calendar service per user in Acuity — one Google + one iCloud allowed, but not two Google).
- `booking_page_order` — display ordering.
- Departure handling: Fresha FAQ documents deleting all shifts from a date forward to stop future bookings for departing staff — existing bookings remain and must be handled separately.

## 1.3 Resource (rooms, chairs, equipment) — the shared-constraint model

Two mature models exist; the engine should implement the more general Fresha one, with Acuity's simpler model as a degenerate case.

### Acuity model (quantity-based, homogeneous)
- Resource = named pool with integer `quantity` (e.g., "Massage rooms" qty 3).
- Assigned to appointment types (not to calendars). When any appointment of that type is booked on any calendar, one unit of the resource is consumed for `duration + padding`.
- If a type requires multiple resources (mic + van), ALL must be available to book.
- Per-type quantity override possible (small tour = 1 boat, large tour = 2 boats) — hidden feature enabled by support.
- Resources are invisible to clients; cannot be individually selected. If clients must pick a specific room, model rooms as separate calendars instead (Acuity guidance).
- Class behavior: each offered class consumes exactly one resource unit at its time even with zero attendees; resources do NOT prevent multiple overlapping classes.
- Resources don't work across calendars in different time zones.
- Trick: solo operator with multiple calendars creates resource qty=1 assigned to all types to prevent self-double-booking.

### Fresha model (entity-based, typed, individual)
- `Resource` = individual entity: name, type, capacity limit (`one appointment at a time` OR specific number ≥ 2), calendar color, optional resource ID, location.
- `ResourceType` = grouping (e.g., "Massage couches" containing couch 1, couch 2) with icon.
- `ServiceResourceRequirement`: per service, per location; either "use ANY resource of this type" (auto-includes future resources added to type) or "choose specific resources" (any one of the selected can fulfill).
- Assignment: at booking time, an available resource is automatically assigned **in the order resources are listed in settings** — deterministic ordering.
- Resources can have own availability: `always available` or `specific days/times`, plus `available from/until` dates (seasonal equipment).
- **Linked resources**: when one is booked the other becomes unavailable (e.g., a combined large room that overlaps two small rooms).
- Resource-only services: no team member required → bookable 24/7 bounded only by resource availability.
- Deleted/moved resources are auto-removed from services; if a type has zero resources left, the requirement is silently ignored and clients can book freely — documented footgun.
- Online clients can NEVER double-book a resource; in-store staff CAN override with a warning.

### Entity fields to implement
```
Resource {
  id, location_id, type_id, name, description,
  capacity: int (1 default),          // simultaneous appointments allowed
  availability_mode: always|schedule,
  availability_schedule_id?,           // weekly rules for the resource itself
  valid_from?, valid_until?,           // seasonal
  linked_resource_ids[],               // mutual-exclusion links
  sort_order,                          // deterministic auto-assignment order
  active
}
ResourceType { id, name, icon, description }
ServiceResourceRequirement {
  service_id, location_id, resource_type_id,
  mode: any_of_type | specific,
  specific_resource_ids[],
  quantity_per_booking: int            // Acuity large-group case
}
ResourceAssignment {                   // runtime, on the booking
  booking_id, resource_id, start, end  // end includes padding
}
```

## 1.4 Availability rules — how each product models "when can clients book"

### Calendly model
- **Schedule** = named, reusable availability entity: weekly recurring hours (list view) OR date-specific hours; tied to exactly ONE timezone; can be assigned to multiple event types ("Active on" dropdown). Custom per-event-type schedules possible (copied between events).
- Weekly hours: per weekday, multiple time blocks per day (split shifts, e.g., lunch break).
- Date-specific hours: override individual dates (or multi-select dates); edit single date or "all [weekday]".
- Calendar view editing for non-weekly (irregular) schedules: remove all weekly hours, paint dates on a calendar.
- Holidays: holiday country list auto-blocks standard holidays; individually editable.
- Connected-calendar conflicts layered on top: busy events on connected Google/Outlook/etc. block time (per-event-type free/busy rules control whether an event type is blocked by other Calendly events or external events).
- Booking window per event type: date range = X days into future (calendar days or weekdays) | within a fixed date range | indefinitely; minimum scheduling notice in hours.
- Meeting limits: max bookings per day/week/month per event type or across event types.

### Acuity model
- **Calendar** = the availability-owning entity (a staff member OR a location OR a room). Each calendar: weekly hours per day with multiple blocks, or different hours per date; timezone per calendar (Premium+).
- Overrides: edit hours for specific dates; repeating-hours feature and every-other-week alternating schedules documented.
- Availability groups: appointment types grouped, each group with own hours+limits on one calendar. Group classes always use Group 1's scheduling limits.
- Limits (global + per-calendar override hierarchy, calendar wins): min hours in advance to book, max days in future, whether clients can reschedule/cancel at all, cutoff hours before start for cancel/reschedule, intake-form edit window, max appointments per day/week, max hours per day, appointments per time slot (for overlapping/double-booking allowance).
- Blocked time: ad-hoc blocks with optional repeat-weekly-until-date; multi-day blocks; per-calendar or per-availability-group. **Blocks NEVER remove existing appointments** — the appointment stays, no new bookings. Blocks don't affect group classes. Blocks don't sync to external calendars.
- "Look busy" setting: randomly hides a configurable percentage of slots to seem in-demand. "Minimize gaps": only shows slots adjacent to existing bookings to avoid orphaned 30-min gaps — both are slot-filtering post-processors.

### Fresha model
- **Shift** entity per team member: repeating pattern every 1/2/3/4 weeks, start/end times with multiple shifts per day (breaks as gap between shifts), optional end date or never-ending, up to 10 shifts/day.
- Business opening hours per location — independent layer from staff shifts; effective availability = intersection.
- Time off: typed (vacation/sick/custom) date ranges per team member.
- Closed periods: business-level closure dates.
- Online booking settings: lead time, max advance, slot increments.
- Cross-location conflict prevention automatic.

### Design synthesis — the rules engine entity set
```
AvailabilitySchedule {
  id, owner_type: staff|calendar|resource|location|business,
  owner_id, timezone,                  // IANA name, one per schedule
  weekly_rules: [{ weekday, blocks: [{start_min, end_min}] }],
  recurrence: weekly | biweekly | 3weekly | 4weekly,  // Fresha alternating
  anchor_date?,                        // for N-weekly phase alignment
}
DateOverride {
  owner_type, owner_id, date,
  type: available|unavailable,
  blocks: [{start_min, end_min}]       // for available: custom hours that day
}
HolidayCalendar { country, dates[] }   // auto-generated, individually removable
BlockedTime {
  owner_type, owner_id, start_ts, end_ts,
  recurrence: none|weekly_until(date),
  note, affects_class_bookings: bool (default false per Acuity),
  source: manual|external_sync|system
}
TimeOff { staff_id, start, end, type_id, reason }
ClosedPeriod { location_id, start, end, name }
BookingWindowRules {                   // per service/event-type with global fallback
  min_notice_minutes,
  max_advance_days | fixed_range(start,end) | indefinite,
  max_per_day, max_per_week, max_per_month,
  cancel_cutoff_hours, reschedule_cutoff_hours,
  start_time_increment_minutes | auto,
  allowed: reschedule, cancel, intake_edit (bool + windows)
}
```

**Precedence (union of product behaviors):** calendar/staff-specific rules override global rules (Acuity explicit); service-level availability restrictions intersect with staff availability; business opening hours ∩ staff shifts ∩ resource availability ∩ rules = raw availability (Fresha).

## 1.5 Booking / Appointment — the status state machine, compared

### Calendly statuses (meeting-centric)
`scheduled → canceled` plus `no-show` as a manual host mark after the fact. Reconfirmation is a workflow state, not a booking status. Round-robin rebooking can reassign host on reschedule. Simple because payments/deposits are thin (full prepayment only via Stripe/PayPal).

### Acuity statuses
Appointments are simply scheduled/canceled/rescheduled; no first-class "confirmed/arrived/completed" chain. No-shows are reportable (reports filter canceled vs no-show) — no-show is a marking, not a lifecycle state. Manual-approval mode adds a `pending → confirmed/declined` gate ("Manually accept or decline appointment requests": clients book requests you confirm or cancel).

### Fresha statuses (richest model — adopt this)
```
Booked  →  Confirmed  →  [custom statuses: Arrived, Started, ...]  →  Completed
   ↘           ↘                                                       
    Cancelled   Cancelled          No-show (terminal, undoable)
```
Exact documented semantics:
- **Booked** — default for any new appointment created by staff, or online booking with no payment policy.
- **Confirmed** — client confirmed, or auto-applied when the client accepts the payment policy (deposit paid or card captured).
- **Completed** — set when checked out through POS; always has a linked sale (but sale may be unpaid/part-paid!). Completion is the revenue-recognition event and drives rebooking stats/marketing.
- **Cancelled** — only allowed while start time is in the future. Cancellation requires a reason (configurable reason list). Late-cancel window determines fee.
- **No-show** — can only be applied after start time passed, and only until end of that same day. Undoable ("Undo no-show"). Triggers fee logic.
- **Custom statuses** — arbitrary name+icon+color, reorderable, internal-only (clients never see them); deleting one in use forces reassignment, cannot reassign to Completed/Cancelled/No-show. The 5 system statuses cannot be edited/reordered/deleted.
- Group appointments: each member appointment has independent status.

### SimplyBook.me statuses
Core: confirmed/cancelled, plus optional `pending` with the Approve Bookings feature (manual review before confirmation; paid bookings auto-approve, only free or pay-later bookings queue). Plus arbitrary custom statuses via the Status custom feature (arrived, completed, paid...) aimed at reception-desk flow.

### Mindbody statuses (class-centric)
Reservation states per client per class: `booked (enrolled)`, `waitlisted`, `late-cancelled`, `early-cancelled`, `no-show`, `checked-in/visits recorded`. Late vs early cancel distinction is first-class because late cancels trigger fees and waitlist behavior differs inside the cancellation window. Also "unpaid reservation" as an orthogonal payment-state dimension.

### Unified state machine to implement
```
PENDING_APPROVAL (optional, per-service config)
  → BOOKED
  → CONFIRMED (client action or payment-policy acceptance)
  → IN_PROGRESS custom states (arrived/started — internal only)
  → COMPLETED (checkout — links a sale; terminal)
Terminal-negative branches, from almost any pre-completion state:
  → CANCELLED (subtype: early|late; actor: client|staff|system; reason required)
  → NO_SHOW (only after start; same-day cutoff optional; reversible)
  → DECLINED (from pending only)
Reschedule = not a status: a temporal mutation that fires its own notification event.
Every transition: timestamped audit row {from, to, actor_type, actor_id, reason, fee_applied}.
```

## 1.6 Intake form / booking questions

Acuity model (richest):
- `Form` entity: name + description (optional, blank makes questions flow seamlessly after default fields), ordered questions.
- Question types: textbox (small/medium/large — hint length only, client can always type more), dropdown list (comma-separated options; escape internal commas with `\,`), single checkbox, checkbox list, yes/no, file upload (one file ≤ 5MB per question; multiple questions for multiple files), address field (can double as appointment location for mobile services!).
- `required` per question; no limit on question count.
- Form-to-appointment-type mapping: forms shown when booking checked types; multiple forms per type.
- Answers stored time-stamped per appointment; if client refills and leaves blanks, previous answers persist labeled "Previously Answered" — forms are versioned per booking, not overwritten.
- Editable post-booking if enabled globally, with cutoff hours; "Edit Forms" button can be embedded in emails.
- Deleting a form/question: past answers retained in appointment details but excluded from exports/reports.
- Internal forms (staff-only) and SOAP notes exist as separate feature.
- Terms/agreements: checkbox-required form = de-facto contract acceptance; a copy can be attached to confirmation emails creating a timestamped record.
- Forms do NOT exist for package/gift/subscription purchases — terms checkbox instead.

Calendly model: invitee questions per event type (name/email default; custom questions, phone for SMS reminders, multi-line, radio/checkbox/dropdown), plus routing forms as separate pre-qualification entities.

## 1.7 Client

- Core: first/last name, email, phone (all required by default in Acuity).
- `timezone` — stored per client per booking; cannot be edited after booking (cancel/rebook instead) (Acuity).
- Client profile aggregates: appointment history, no-show count, cancellation count, total spend, notes.
- `staff_alerts` — flags shown on all of the client's appointments (allergies, "always late") (Fresha).
- Client groups/tags for payment-policy targeting: new clients, clients with previous no-shows — policy rules can apply selectively (Fresha).
- `do_not_book` / blocking: Booksy and Fresha support blocking repeat offenders.
- `saved_cards[]` — tokenized cards in wallet for deposits/fees (Fresha).
- Marketing consent + notification preferences per channel; future reminders follow latest preference (Fresha).
- `booking_codes[]` — package/gift/subscription credits (Acuity).
- GDPR deletion support.

## 1.8 Cancellation/reschedule policy entities

Fresha's payment-policy entity (the most complete in the industry):
```
PaymentPolicy {
  mode: none | deposit_upfront | capture_card,
  deposit: { type: percentage|fixed, value },
  refundable_until_hours_before,        // or non-refundable
  no_show_fee_pct,                      // % of appointment value (whole % only)
  late_cancel: { window_hours, fee: percentage|fixed, value },
  auto_cancel_unpaid: {
    enabled, hours: 1..72,
    counted: after_booking | before_start
  },
  scope_overrides: {
    per_service[],                      // custom deposit/fee per service
    client_groups[],                    // new clients, prior-no-show clients
    min_appointment_value               // apply only above threshold
  }
}
```
Rules documented by Fresha:
- New policies do NOT retroactively apply to existing appointments (manual add per-appointment possible).
- Staff-created bookings default to "no policy" → no auto-cancellation.
- Turning off auto-cancel doesn't affect already-booked appointments; they still cancel as scheduled.
- Terms text is auto-generated from the policy — not free-text — shown standardized during booking.
- Clients get automated cancellation notification when auto-cancelled for non-payment.

Separate from payment policy: **scheduling-limit policies** (cancel/reschedule cutoff windows — Acuity global+per-calendar; Calendly per-event-type; Booksy: reschedule limited but cancel anytime per their help doc).

## 1.9 Series / recurring bookings

Three distinct mechanisms in the wild — all should be supported:

**A) Recurring appointments (client or staff initiated)** — Acuity: client picks frequency (weekly / every 2/3/4 weeks same weekday / monthly same date / monthly same weekday-of-month / daily) + count. Max 24 self-service, max 52 staff-booked. Conflicting occurrences shown red/orange and silently dropped for clients; staff CAN override and book them anyway. Not available for classes template; cannot mix appointment types in one recurring transaction. Fresha: repeat series auto-generates max 12 months ahead; rolling extension as appointments get checked out ("prevents excessive future appointments... helps manage calendar performance" — this is a scaling pattern: materialize lazily, regenerate as the horizon is consumed). Edit/cancel prompts: this one vs entire series. Payment policy applies per-occurrence; client prompted to confirm first appointment. Notifications: single confirmation for next upcoming + reminder before each.

**B) Class series enrollment** — Acuity: flag on class type; client signs up once → enrolled in ALL sessions; price covers whole series; after first session passes, online signup closes (manual add only).

**C) Packages / class packs (credit-based)** — Acuity packages: client prepays for a booking code redeemable as:
- total number of appointments **per type** (3 types × 5 each = 15 total — counterintuitive but documented),
- total minutes pool across types,
- total dollar pool (only mode usable for add-ons),
- unlimited appointments.
Expiry in days from purchase; use-before-expiry but the appointment itself can be later. Editing a package retroactively changes it for every buyer. Deleting destroys unused codes permanently (use "Unavailable" instead). Booking-code allocation for revenue reporting: `(total cost ÷ credits) × credits consumed` per appointment. Subscriptions = auto-renewing variant with recurring charge receipts and renewal reminders.

## 1.10 Waitlist entry — exact behavior per product (three models!)

**Model 1 — Notify-all, first-come-first-served (Acuity):** Client joins with preferences: specific dates or range or "any date next 14 days" (14-day horizon cap), times or "any time", up to 5+ additional date/time preferences per request. When a matching appointment is cancelled/rescheduled, matching waitlistees get an SMS with a booking link — the slot is NOT reserved; first to click and complete gets it. No auto-booking. Waitlist confirmation email always sent; requests organized as Waiting/Expired/Booked; expiry = when requested dates pass or client cancels. Admin can manually book a waitlistee into any slot (even outside availability). SMS opt-in consent explicitly captured. HIPAA mode strips appointment-type and business name from texts. Class waitlists are per-session, not per-series; class waitlist only appears when class is full. Services waitlist uses a separate minimum-hours override that bypasses normal scheduling limits (so a last-minute opening can still be claimed).

**Model 2 — Configurable priority pipeline (Fresha):** `waitlist_type`: manual ("You pick") or automatic notification. `waitlist_priority`: **First in line** (sequential — notify first client; **if they don't book within a set timeframe, the next in line is notified** — a cascading timeout pipeline!), **Highest value** (prioritize high-value appointments), or **Offer to all** (blast everyone, first to book wins). Entries carry service + date/time preferences; editable; removal is silent (no notification). Auto-updates continue even if the feature is later disabled unless switched to manual first (state-machine footgun documented).

**Model 3 — Auto-promote with payment validation (Mindbody — class-specific):** When a spot opens outside the cancellation/lock windows, the FIRST waitlistee is automatically moved onto the roster — no action required — IF they have a valid pricing option; otherwise skipped/manual. Clients are notified after the fact by SMS/email; "Waitlist Notified" checkbox tracks delivery; unpromoted-during-lock-window requires manual staff action. Settings include: waitlist capacity per class (separate from class capacity!), cancellation windows (minutes before start when early-cancel closes), Late Cancellation Window automation choice ("First to Claim" SMS blast vs "Continue Auto-add" in-order), Waitlist Lock Window (no new waitlist joins inside it; capacity override prompts staff), overlapping-waitlist limit per client, and unpaid-restriction enforcement. Online capacity can be less than total capacity — reserve spots for drop-ins.

**Design synthesis:** implement a `WaitlistEntry {client, service/class, date_prefs[], time_prefs[], status: waiting|offered|booked|expired|cancelled, position, joined_at, sms_consent}` plus per-service `waitlist_policy {mode: manual|notify_all|notify_sequential|auto_promote, priority: fifo|value, offer_timeout_minutes, min_hours_before_start, payment_required_to_promote}`.

## 1.11 Deposit / no-show protection entities

- `PaymentPolicy` (see §1.8).
- `DepositPayment {booking, amount, status: held|applied|refunded|forfeited}`.
- `CardCapture {client, token, verified_at}` — card on file with verification (Booksy verifies card before confirming booking); 3D Secure may be required at booking time — the booking isn't confirmed until verification completes (Fresha FAQ).
- `PenaltyCharge {booking, type: late_cancel|no_show, amount, status: charged|declined|waived|draft_unpaid}`.
- Fresha failure-mode handling (documented exactly): if a fee charge declines for insufficient funds → save as unpaid draft sale → you can retry later or collect another way; the no-show marking is blocked until the draft is cancelled! Fee reversal impossible once charged. Marketplace new-client fee waived if no-show marked same day, deferred to next appointment if client rebooks (incentive alignment detail).
- iDEAL and similar non-storable payment methods can't back card-capture — documented method-dependent capability matrix.

---

# 2. The Availability Computation Algorithm — the heart of the system

## 2.1 The canonical slot computation pipeline

Synthesized from documented behavior of all products. Order matters:

```
INPUTS: service S, staff member M (or "any"), resource requirements R[],
        date range [D1..D2], client timezone TZc, now timestamp N

STEP 1 — RAW WINDOWS. For each date D in range:
  windows = intersect(
    business_opening_hours(location, D),
    staff_shifts_or_schedule(M, D),          // weekly rules + N-weekly phase
    date_overrides(M, D),                    // override REPLACES weekly rule
    service_availability_restriction(S, D),  // per-service hours/dates if any
    resource_availability(R, D)              // if resource has own schedule
  )
  (Calendly simpler: schedule windows only + holiday blocks)

STEP 2 — SUBTRACT UNAVAILABLE INTERVALS from windows:
  - time_off(M overlapping)
  - blocked_times(manual + recurring; manual staff blocks)
  - closed_periods(location)
  - existing bookings on M's calendar:
      occupied = booking.start - padding_before(booking.service)
                 … booking.end + padding_after(booking.service)
      // NOTE: padding belongs to the OTHER booking, and
      // padding_before is ignored at the start of a shift window (Acuity rule)
  - external-calendar busy events (synced, "busy" status only;
      Outlook: Busy/Working Elsewhere/Tentative/Away block; "Free" does NOT;
      Google: only Busy) — events >200 days out ignored (Acuity); read-only
      calendars excluded; iCloud travel time NOT included
  - for collective events: repeat per host and INTERSECT all hosts' windows
  - for round robin: compute per host, UNION for display, attribute at booking

STEP 3 — SLOT CANDIDATE GENERATION:
  increment = start_time_increment rule:
    - Calendly: fixed increments 5/10/15/20/30/60 min (per event type)
    - Acuity default: GCD of all service base durations offered on that calendar
      (30-min + 45-min types → 15-min grid; single 45-min type → 45-min grid);
      computed per calendar/availability-group independently
    - Acuity alternative: explicit comma-listed start times in availability
      ("2 PM, 3 PM, 3:30PM") — a hand-curated slot list that can mix with ranges
  candidates = every increment-aligned time t in windows where
               t + duration + padding_after fits within window end
  // Acuity never offers a start time that runs past availability end;
  // the padding must fit too

STEP 4 — CANDIDATE FILTERING, per candidate t:
  reject if t + duration(+padding) overlaps any unavailable interval from step 2
  reject if t < N + min_notice
  reject if date(t) > N + max_advance  (days into future | fixed range | indefinite)
  reject if resource units insufficient:
    for each resource requirement of S:
      free_units(R, t .. t+dur+pad) < required_qty → reject
      // resources consumed across ALL calendars for duration+padding (Acuity)
      // or individual resource assignment with capacity (Fresha)
  reject if overlapping-booking count at t >= per-slot capacity
           (for double-booking-enabled calendars)
  reject if daily/weekly/monthly booking caps already hit
  // Note: start times do NOT re-anchor after a block — the grid is fixed
  // from window edges, not dynamically recomputed (documented Acuity behavior:
  // block 8:30–9:00 with grid 8:30/8:50/9:10 → next slot still 9:10, not 9:00)

STEP 5 — OPTIONAL COSMETIC FILTERS (both documented in Acuity):
  - minimize_gaps: drop candidates that would leave orphan gaps < X min
    adjacent to existing bookings (prefer slots contiguous with existing bookings)
  - look_busy: randomly hide p% of otherwise-available slots

STEP 6 — TIMEZONE PROJECTION: convert candidate instants into client TZ
  for display. Business-side grid computed in business/staff TZ.
```

## 2.2 Start-time increments — evidence

- Calendly: configurable per event type under "Booking page options" (separate from duration); a 30-min increment shows 9:00, 9:30, 10:00 regardless of duration.
- Acuity: auto-GCD default, fixed-minute override, or explicit-time lists; grid computed per calendar; blocked time does not re-anchor the grid (documented explicitly).
- Fresha: "optimize online schedule availability" / minimize idle gaps — slot display optimized to reduce fragment gaps.

## 2.3 Concurrency control — how real systems prevent double booking

No product's help docs expose their internal locking, but the engineering literature is unambiguous about what a correct system must do (clixo.sh double-booking guide, multiple race-condition analyses):

**The failure:** check-then-act race — two requests read the same slot as free before either commits.

**Accepted solutions, in order of industry preference:**
1. **Atomic constraint in the database** — a slot-reservation table with unique key `(resource_owner_id, date, start_time)`; insert fails on conflict → error to loser. O(log n), simple. For variable durations, either insert multiple granule rows or use exclusion constraints.
2. **PostgreSQL exclusion constraint on a tsrange column** — `EXCLUDE USING gist (staff_id WITH =, occupied_range WITH &&)` — the gold standard for interval-overlap prevention; handles variable durations, padding-inclusive ranges, and works under concurrency with no application logic. (Well-documented Postgres capability; the correct modern answer for the core double-booking invariant.)
3. **Pessimistic locking** — `SELECT ... FOR UPDATE` on the staff/resource row inside the transaction; re-check within transaction; simple and correct, serializes bookings per staff member.
4. **Optimistic concurrency** — version column compare-and-swap; retry logic required.
5. **Distributed lock** (Redis Redlock-style) — only for multi-DB distributed setups; known partition failure modes.
6. **Hold-then-confirm two-phase** — for payment flows: `reserved` state with TTL 90–120s, treated as unavailable to others, expired-hold sweeper job. Applied at HOLD creation, not just confirm time. Never hold a DB transaction open across user interaction.

**Anti-patterns documented:** client-side-only checks; application-layer uniqueness checks without DB enforcement; long-held locks spanning user input.

**Product-level evidence of the pattern:** Calendly re-checks availability at confirmation time and shows "this time is no longer available" if taken while the invitee was filling the form (documented community behavior); Mindbody staff overriding capacity get a prompt — i.e., the invariant is enforced server-side with an override path for staff. Fresha: online clients can NEVER double-book a resource; in-store override exists with warning — confirming enforcement is in the booking service layer, with role-based bypass.

**Idempotency:** booking creation needs idempotency keys so client retries (double-click, network retry) don't double-book.

## 2.4 Timezone handling — exact conversion rules and DST edge cases

Rules documented across products:

**Storage & modeling**
- The correct internal model (engineering consensus — Engineering Morsels, dev.to DST articles): **store instants in UTC, store human schedules as wall-clock time + IANA timezone + recurrence rule.** Never model "every day at 9 AM" as "every 86400 seconds."
- Acuity: one timezone per account, or per calendar on Premium. Calendly: one timezone per schedule (and every schedule is tied to exactly one). When traveling, the documented workaround is date-specific hours computed in the schedule's fixed timezone — products do NOT dynamically relocate schedules.
- Changing a calendar's timezone re-interprets existing appointments: 9 AM ET becomes 8 AM CT — **the instant is preserved, the wall clock is re-projected** (Acuity documents this exactly). Implication: bookings must be stored as instants (UTC), never as naive local times.

**Display**
- Three configurable client-timezone modes (Acuity, the complete enumeration): (1) locked to business TZ, client can't change; (2) business TZ default, client can switch; (3) auto-detect client TZ from browser, client can switch. Calendly: auto-detect with manual override + optional timezone lock per event type (recommended for in-person events).
- All notifications to staff in business timezone; all to clients in client timezone (Acuity documents "This ensures everyone shows up at the same time").
- Client timezone is frozen at booking and cannot be edited after — cancel and rebook (Acuity).
- Calendly caveat: calendar invitations are rendered by the invitee's calendar app; if the app can't detect timezone it may show UTC — workaround: use email confirmation instead of calendar invitation for Hotmail/Yahoo/AOL users.
- SimplyBook.me iCal attachments carry no timezone — rendered per device settings.

**DST edge cases (engineering literature + product docs)**
- Nonexistent wall times: when clocks spring forward, e.g., 2:30 AM doesn't exist — slots in that hour must be skipped or shifted; **a product decision, not a library default**. The ambiguity policy should be stored with the schedule (skip vs shift-forward).
- Repeated wall times: fall-back repeats an hour — a booking at "1:30 AM" is ambiguous; rule needed for which occurrence counts.
- Booking windows spanning a DST boundary: a recurring weekly 9 AM appointment must stay at 9 AM wall clock after the transition — i.e., its UTC instant shifts by an hour. This is why recurrence must be stored as wallclock+TZ and re-materialized, never as fixed UTC instants.
- Products handle adjustment automatically (both Acuity and Calendly document this) — and Acuity explicitly warns users NOT to manually compensate.
- Partial-DST mismatches: when only one side of a booking observes DST (Arizona, Hawaii, most of Asia never observe), correct behavior means the wall-clock correspondence changes after transitions — source of most "my meeting moved" false bug reports.
- 23/25-hour days affect anything measuring "days": min-notice hours, cancellation windows, reminder lead times must be computed on instants, not calendar arithmetic.

**Who sees what:** staff always business TZ; client always their chosen/detected TZ; marketplace listings (Fresha/Booksy) always business-local since services are physically anchored — locked TZ is the right default for in-person; auto-detect for remote/telehealth.

## 2.5 Performance — month-view computation at scale

Evidence and engineering best practice:
- **Lazy materialization with rolling horizon**: Fresha's repeat series generate only 12 months ahead and extend as appointments are consumed — documented explicitly as a performance measure ("helps manage your calendar's performance and prevents excessive future appointments being created all at once"). Apply the same pattern to recurring availability: compute windows on demand per visible date range, don't materialize infinitely.
- **On-the-fly computation is the norm** for availability because inputs change constantly (new bookings, sync events, blocks). The computation per (calendar, day) is cheap: a handful of interval intersections. The expensive part is fan-out: month view × N staff × M services.
- **Caching strategy (industry standard):** cache computed per-day-per-staff availability with invalidation keyed on any write touching (staff, date): new booking, cancel, block, time-off, sync update, schedule edit. Cache the *windows*, not just final slots, since slots vary per service duration.
- **External sync freshness**: Google pushes updates near-instantly; Microsoft/iCloud up to 10 minutes (Acuity documents this lag) — availability is only as fresh as the slowest sync. Products accept this; document it.
- **Pre-computed slot tables** are appropriate only for fixed-duration fixed-grid systems (class timetables, Mindbody-style sessions are literally pre-materialized rows). For appointment systems, precompute nothing but cache aggressively; the unique-constraint slot table still exists for concurrency control (§2.3) — it doubles as an existence index.
- Round-robin/collective fan-out: availability must be computed per host then merged — cache per host, merge cheaply at request time.

---

# 3. The Complete Edge-Case Catalog

Grouped by theme; each item documented or derived from documented product behavior.

## 3.1 Time & timezone
1. **DST spring-forward deletes local times** — slots at nonexistent wall times must be skipped or shifted per a stored policy; recurring 2:30 AM Sunday appointments hit this yearly.
2. **DST fall-back duplicates local times** — ambiguity resolution needed (first occurrence convention).
3. **Recurring series crossing DST** — instant shifts, wall clock preserved; never store recurrence as UTC timestamps.
4. **Client wrong-timezone selection** — notifications go out in the wrong zone; Acuity's documented fix is cancel+rebook since TZ is immutable post-booking.
5. **Traveling business owner** — schedules are single-TZ; products tell users to convert hours manually via date-specific hours.
6. **Calendar-app UTC fallback** — invitee calendar apps without TZ detection render events in UTC (Hotmail/Yahoo/AOL); mitigate with email confirmations.
7. **iCal files without timezone** render per device settings (SimplyBook.me documented).
8. **Overnight slots spanning midnight** — duration may cross the date boundary; availability windows must be modeled as intervals, not (date, start, end) triples, or overnight shifts break. Acuity allows durations up to 24h.
9. **"Day"-length measurements across DST** — 24h cancellation windows measured in elapsed hours, not calendar days.

## 3.2 Bookings vs changing configuration
10. **Service duration edited after bookings exist** — Acuity retroactively resizes existing appointments (!); Fresha prompts whether to apply; snapshot-on-booking with explicit propagation choice is required.
11. **Price edited after booking** — reports must show paid price snapshot, not current price (Acuity documents divergence).
12. **Staff member leaves** — delete shifts forward-only; existing future bookings remain and need reassignment/cancellation workflow (Fresha documented FAQ). No product auto-cancels — deliberate choice.
13. **Staff/service/location unassignment** — affects new bookings only; existing appointments unchanged (Fresha explicit).
14. **Appointment type deleted** — no new bookings; existing stay on calendar BUT reminders stop firing and resources are detached from those bookings (Acuity documented — resource freeing on type deletion is a real capacity leak to be aware of).
15. **Payment policy changed** — never retroactive; manual per-appointment opt-in (Fresha).
16. **Resource deleted or type emptied** — requirement silently ignored → unexpected overbooking possible (Fresha footgun, needs an admin warning).
17. **Holiday added to calendar after bookings exist** — no auto-cancel; conflicts must surface for manual resolution.

## 3.3 Blocks, time-off, and conflicts
18. **Block overlapping existing appointment** — appointment survives, only new bookings prevented (Acuity explicit). Staff CAN override blocks when booking manually. Blocks never affect classes. Blocks don't sync to external calendars (sync asymmetry).
19. **Time-off overlapping existing bookings** — same non-destructive behavior; products surface conflict but don't auto-cancel. (No major product auto-cancels on time-off; the cancel-and-notify flow is manual.)
20. **Recurring series conflicts partway** — conflicting occurrences silently dropped for clients (red/orange display), but staff may force-book them (Acuity).
21. **Grid non-re-anchoring** — a block from 8:30–9:00 on a 8:30/8:50/9:10 grid leaves 9:10 as next slot, not 9:00 — grid derives from window edges only.
22. **Padding ignored at window start** — first appointment of a shift doesn't consume pre-padding.
23. **Buffer interaction across different services** — padding belongs to each booking's own service; back-to-back different services each carry their own padding; effective gap = after-padding of first + before-padding of second. Negative padding intentionally overlaps but resource consumption spans full duration.
24. **Padding does not sync externally** — external calendar shows only base duration; a sync-driven conflict check from the other direction can therefore allow a booking inside the padding gap (documented asymmetry — mitigation: treat external events conservatively).
25. **Class offerings ignore blocks** — including synced external blocks; classes can be booked over blocked time (Acuity explicit).

## 3.4 External calendar sync
26. **Free vs busy semantics** — "Free"-marked events never block; Outlook Busy/Tentative/Working-elsewhere/Away do.
27. **Horizon limit** — events >200 days out don't sync (Acuity).
28. **Read-only calendar exclusion** — can't block.
29. **Sync direction authority** — Acuity is authoritative; edits made in the external calendar are overwritten on next sync, never imported as changes.
30. **Sync lag** — Microsoft/iCloud up to 10 min behind; a slot can be externally blocked but still bookable meanwhile → rare true double-booking requiring resolution UX.
31. **Circular sync prevention** — appointments synced OUT to a calendar must not sync back IN as blocks (Acuity explicitly excludes them; dedupe by event identity).
32. **Privacy of synced titles** — option to show only "Busy" to other staff, hiding event titles.
33. **Classes sync as N individual appointments** (one per attendee) once at least one attendee exists — noise consideration.
34. **iCloud travel time ignored** — only event start/end block.

## 3.5 Capacity & groups
35. **Partial capacity remaining** — group booking for k people requires capacity ≥ k at that slot; per-slot occupancy counts heads, not bookings.
36. **Online capacity < total capacity** — Mindbody holds back spots for drop-ins; online clients hit the waitlist while physical spots remain.
37. **Capacity override by staff** — always possible with warning; never for online clients.
38. **Waitlist overlap games** — clients waitlisting multiple same-time classes; Mindbody has a specific setting capping overlapping waitlists per client, plus a setting allowing waitlist-on-top-of-existing-reservation hedging (documented to cause class-hopping attendance chaos).
39. **Series enrollment after start** — impossible online once first session passes; manual staff add only.
40. **Group appointment mixed payment** — deposit covers whole group from the registered client; card-capture applies to main client only, guests treated as walk-ins for fees (Fresha documented).

## 3.6 Payments & penalties
41. **Declined penalty charge** — save as unpaid draft; the no-show marking is blocked by the draft existing; retry/collect-alternative flows (Fresha's exact documented behavior).
42. **Non-storable payment methods** (iDEAL) — deposit yes, penalty charges impossible; capability matrix per method.
43. **3DS verification interrupts booking** — booking unconfirmed until verification completes.
44. **Auto-cancel unpaid deposits racing the appointment** — the countdown can be measured from booking time OR backward from start time; the two modes differ materially for last-minute bookings.
45. **Refund policy automation** — deposit refundable-until window automates refund vs forfeit decision at cancellation time; refunds themselves are manually triggered (Fresha refund flow is a staff action; automation is the eligibility determination).
46. **No-show fee reversal impossible** once charged — irreversible action needs confirmation UX.
47. **Editing package after purchase** — retroactively changes ALL buyers' codes (Acuity) — dangerous by design; prefer versioned terms.

## 3.7 Recurring & series
48. **Infinite series materialization** — cap at 12 months, extend on consumption (Fresha pattern).
49. **Max counts** — 24 client-booked / 52 staff-booked recurring appointments (Acuity).
50. **Series reschedule scope prompt** — this-one vs entire-series choice on every edit/cancel.
51. **Per-occurrence payment policy** — each occurrence independently confirmed.
52. **Monthly same-date recurrence on short months** — the 31st doesn't exist in February; monthly-by-date recurrence needs skip-or-clamp policy (analogous to DST policy).

## 3.8 Reminders & timing
53. **Late booking vs reminder schedule** — Acuity's exact rule: a reminder still sends if at least one-third of its lead time remains at booking time (24h reminder → sends if booked ≥16h ahead); no reminder at all for bookings within 1 hour of start. Implement proportional send-or-skip logic, not all-or-nothing.
54. **Series notifications** — single confirmation for next upcoming appointment + per-occurrence reminders (not one confirmation per occurrence — notification noise control).
55. **Multi-service single appointment** — one reminder per appointment, not per service (Fresha).
56. **Preference changes** — apply to future reminders only.
57. **Deleted appointment types stop reminders** even though the booking survives.

## 3.9 Permissions & administration
58. **Calendar-scoped permissions** — contributors see only assigned calendars; new calendars are NOT auto-granted (Acuity) — a recurring admin complaint/footgun.
59. **Export permission** is separate from view/edit permission (data-protection granularity).
60. **HIPAA mode strips identifiers** from texts (no service or business name) — healthcare compliance shapes notification content.

---

# 4. Every Screen in the System

## 4.1 Business/admin side

**Calendar operations (the daily-driver screens)**
1. **Calendar view** — day / 3-day / week / month; per-staff columns; resource columns selectable; color coding by appointment type and status; blocked-time rendering; external-synced events with owner attribution; drag interactions. Fresha: team+resource selector filter panel; cross-location bookings greyed with location label. Acuity: monthly view shows sync events as blocked time only.
2. **Appointment detail panel** — status dropdown (top-right), service/client/payment info, forms & notes section, edit/reschedule/cancel/no-show/checkout actions, print view.
3. **New appointment creation** — client search-or-create inline, service picker, staff picker, date/time with override capability (can book outside availability with warning), recurring setup (frequency + count), forms/codes/notes section, "schedule but don't send confirmation" option.
4. **Group appointment creation** — multiple clients in one slot, per-member status independence.
5. **Checkout/POS screen** — converts appointment → Completed + sale; tips, discounts/deals, product add-ons, part-payment.
6. **Waitlist panel** — Waiting/Expired/Booked tabs, filter by calendar, sort by request date or join date, manual book/remove actions, per-class waitlist grouping.
7. **Pending approvals list** — SimplyBook.me "Pending bookings" screen: accept/decline queue.
8. **Class sign-in/roster screen** — Mindbody: roster, waitlist section, overbook prompt, waitlist-notified checkboxes, check-in.

**Configuration screens**
9. **Services/catalog list** — grouped by category, drag-order, bulk edit (Fresha bulk-edits team/resources/locations across services).
10. **Service editor** — tabbed: details/pricing-and-duration (with variants + advanced per-staff/location matrix), team members, resources per location, locations, online booking rules, tax override, image.
11. **Availability/schedule manager** — weekly template editor with multiple blocks per day; date-specific overrides; holiday editor; N-weekly pattern selector; per-calendar timezone.
12. **Calendar management** — list of calendars (staff/locations), per-calendar settings, scheduling limits, blocked-time list.
13. **Scheduling limits panel** — global tab + per-calendar overrides: booking window, cancel/reschedule rules, intake edit window, increments, caps, minimize-gaps/look-busy.
14. **Staff/team management** — roles, permissions, calendar assignment, commission, shifts editor (visual weekly grid, repeating patterns, breaks).
15. **Time-off manager** — types config + per-staff entries.
16. **Resources manager** — resources, types, linking, availability limits, ordering.
17. **Intake form builder** — question-type palette, drag ordering, required toggles, service attachment matrix; internal forms/SOAP notes separate.
18. **Payment policy editor** — mode selection, deposit/fee values, windows, auto-cancel rule, advanced scoping; preview of auto-generated terms.
19. **Notification template center** — per-trigger templates, channel toggles, variables palette, timing config for up to 3 reminders (SimplyBook.me/Acuity), custom sender email/SMTP, test-send preview.
20. **Workflow/automation builder** — trigger+action model (Calendly): trigger types (booking created, X hours before, X hours after, cancellation, no-show marked), actions (email/SMS to host/invitee), template gallery, per-event-type assignment.
21. **Packages/gifts/subscriptions manager** — codes, redemption rules, expiry, per-client credit editing.
22. **Online booking settings** — marketplace profile, booking-page behavior toggles, client-cancel permissions, waitlist settings.
23. **Integrations panel** — calendar sync connections per user (check-for-conflicts calendars vs add-events-to calendar selection), video conferencing per-service link generation, payment processor connection.
24. **Reports dashboard** — see §10.
25. **Embed/website integration** — inline embed, popup widget, popup text, direct links per service/calendar/category.
26. **Audit/activity log** — booking change history.

## 4.2 Client side — the booking flow step by step

**Acuity/appointment-style flow:**
1. **Service selection** — categories collapsible; service cards with image, description (truncated + expand), duration, price; private types hidden without direct link.
2. **Calendar/time selection** — month or day template; timezone display + switcher (per mode); available days highlighted; slot list for chosen day; recurring option on slot selection ("Make recurring" / "Add another time"); conflicting recurring instances shown red/orange.
3. **Class flow variant** — list of offered sessions with spots remaining; full sessions show "Join waitlist" instead.
4. **Information entry** — name/email/phone always; custom form questions flow seamlessly below; file upload; terms checkbox.
5. **Payment step** — deposit/full/card-capture per policy; 3DS interruption; package/gift/coupon code redemption; pay-later option if enabled.
6. **Confirmation page** — details, add-to-calendar buttons (Google/Outlook/iCloud), custom post-booking message, change/cancel link.
7. **Confirmation email** — with manage links (reschedule/cancel/edit-forms per policy).
8. **Self-service management** — via email links or client account: reschedule (slot picker within policy window), cancel (with policy consequences shown: fee/refund), intake form editing, package purchase, waitlist entries view.
9. **Waitlist join flow** — date prefs (specific/range/any-next-14-days), time prefs, multiple preference sets, contact info, SMS consent.

**Calendly/meeting-style flow:**
1. Event-type landing (or routing form pre-qualification first) → 2. date picker with timezone detection → 3. time slots → 4. invitee questions + optional guests → 5. payment if paid event → 6. confirmation with calendar invitation/email.

**States the client UI must render:** loading availability, no-availability empty state (with waitlist CTA), slot-taken-during-checkout error, payment-failure retry, pending-approval interstitial, auto-cancellation warning states, series-summary states.

---

# 5. Notification Matrix

Channels: Email (E), SMS (S), WhatsApp (W), Push (P), in-app. Timing as documented.

| # | Trigger event | Recipient | Channel | Timing | Source/notes |
|---|---|---|---|---|---|
| 1 | Booking created | Client | E (+S optional) | Immediate | All products; optional toggle in Acuity; re-sendable |
| 2 | Booking created | Staff/host + owner | E, P, S | Immediate | Acuity booking alerts per-calendar; reply-to configurable per calendar; extra recipients via comma-separated emails on appointment |
| 3 | Booking needs approval | Staff | E/P | Immediate | SimplyBook.me pending queue |
| 4 | Booking approved/declined | Client | E | Immediate | Declined → standard cancellation email |
| 5 | Appointment reminder | Client | E, S, W | Configurable ×3 max; typical 24h + 1h | Acuity: up to 3 reminders, ⅓-lead-time rule, none if booked <1h before. Fresha: 2 default + 1 creatable, WhatsApp-first fallback cascade (And/Or toggle — Or = try WhatsApp, fall back to SMS, charged only for delivered). SimplyBook.me: up to 3 for both client AND provider |
| 6 | Appointment reminder | Staff | E, S, P | Same schedule | SimplyBook.me provider reminders |
| 7 | Rescheduled (by client) | Staff | E/P | Immediate | |
| 8 | Rescheduled (by staff) | Client | E (+S) | Immediate | Acuity reschedule confirmation optional; Fresha update automations |
| 9 | Cancelled (by client) | Staff | E/P | Immediate | |
| 10 | Cancelled (by staff/system) | Client | E | Immediate | Always sent if fee charged; optional otherwise (Fresha) |
| 11 | Auto-cancel for unpaid deposit | Client | E | At deadline | Fresha: automated notification confirmed in FAQ |
| 12 | Waitlist joined | Client | E | Immediate | Always sent (Acuity) |
| 13 | Waitlist joined | Staff | P | Immediate | Acuity admin-app push |
| 14 | Waitlist slot opened | Client | S (primary!), E, W | Immediate; sequential cascade with timeout in Fresha fifo mode | Acuity exact text documented: "Hi [name], a spot just opened for [type] at [biz] at [time]. Book now: [link]" — HIPAA strips type/biz |
| 15 | Waitlist promotion (auto) | Client | S/E | Immediate | Mindbody; delivery tracked by checkbox |
| 16 | Payment receipt | Client | E | Immediate on payment or manual payment log | Acuity; always sent for packages/subs |
| 17 | Payment failed | Client + company | E | Immediate | SimplyBook.me dedicated templates |
| 18 | Subscription renewal reminder | Client | E | Before charge | Acuity optional |
| 19 | Subscription charged | Client | E | Immediate | Always (Acuity) |
| 20 | Subscription cancelled/payment failed | Client | E | Immediate | Always — except manual admin cancellation is silent (Acuity footgun) |
| 21 | Follow-up after appointment | Client | E | Configurable, up to 6 follow-ups up to 1 year post-appointment | Acuity — the retention engine |
| 22 | No-show marked follow-up | Client | E | After marking | Calendly workflow template: "Email no-shows to book a new time" |
| 23 | Review/feedback request | Client | E/S | N days after (configurable, disable-able) | SimplyBook.me feedback-request-days setting; Fresha reviews |
| 24 | Rebooking/"book soon" reminder | Client | E/S | X weeks after last visit | SimplyBook.me Book Soon templates per service/provider; trigger = elapsed time since appointment |
| 25 | Membership lifecycle | Client | E/S | Activation, recurring payment success/error, period end, expires-today, expired | SimplyBook.me — 7 distinct membership triggers |
| 26 | Package activation | Client | E/S | Immediate | SimplyBook.me |
| 27 | Gift card purchase/issue | Client | E/S | Immediate | SimplyBook.me |
| 28 | Birthday/retention marketing | Client | E/S | Annual/campaign | Fresha marketing automations, Mindbody retention marketing |
| 29 | Daily agenda digest | Owner/staff | E | Morning | SimplyBook.me Daily Report feature (new/upcoming/cancelled) |
| 30 | Class series enrollment | Client | E | Immediate + per-session reminders | Acuity |

**Cross-cutting rules gathered:**
- One reminder per appointment even if multiple services inside it (Fresha).
- WhatsApp messages are template-locked (WhatsApp policy), one-way only, from the platform's verified business account — cannot be white-labeled (Fresha explicit).
- SMS/push are metered credits (SimplyBook.me, Fresha messaging balance); email free.
- Templates support variables scoped per trigger type.
- Client preference edits apply forward-only.
- HIPAA mode strips identifying content from texts.
- iCal attachment optional on emails.

---

# 6. Reminder/Scheduling Pipeline Architecture

Products don't publish their internals; the correct architecture is established in the engineering literature (dev.to reminder-system series, distributed task scheduler designs) and consistent with observed product behavior:

**The core pattern: database-as-schedule-of-record + periodic scanner + durable execution.**

1. **Model each reminder occurrence as data**, not as an in-memory or queue-native timer: `scheduled_notification {id, booking_id, trigger_type, due_at, channel, recipient, template, status: pending|sent|cancelled|failed, attempts, idempotency_key}`. Rows are created at booking time (and rebuilt on reschedule/cancel — cancel deletes pending rows).
2. **Why not pure queue-delay-per-booking:** hosted queues cap delay (SQS 15 min, most brokers far below the days/weeks horizon of appointment reminders); queue entries are invisible to cancellation logic. The dev.to series converges on exactly this: keep the calendar in Postgres, use delayed queue messages only for near-term work, cron to re-arm.
3. **Scanner loop:** every minute (or faster), `SELECT ... WHERE status='pending' AND due_at <= now() ORDER BY due_at LIMIT n FOR UPDATE SKIP LOCKED` — `SKIP LOCKED` gives multi-worker safety without coordination. Batch-dispatch to the send workers/queue.
4. **Downtime recovery for free:** because due rows persist, a server outage simply means rows are late — the scanner catches up on restart. Observed product behavior matches: reminders are "due-time-or-never" not "exact-time". Decide and document a staleness policy: a 24h reminder sent 20h late is useless — add `expires_after` per type; scanner skips (and marks expired) rows where `now() > due_at + expiry`.
5. **Exactly-once illusion:** at-least-once delivery + idempotency keys per (booking, trigger, occurrence). Unique constraint on `(booking_id, trigger_type, due_at)` prevents duplicate rows from rebuild races.
6. **Rebuild on mutation:** reschedule/cancel/delete triggers regeneration of pending rows. The one-third-lead-time rule (Acuity §3.8) is applied at row-creation time: when a booking is created closer than the reminder's lead time, create the row only if ≥⅓ lead remains.
7. **Timezone safety:** `due_at` computed as an instant from the booking's instant minus lead time — no wall-clock arithmetic anywhere in the pipeline, so DST never corrupts timing.
8. **Aggregate triggers need their own scanners:** daily digest (fan-out once per business per morning in business TZ — wall-clock sensitive! anchor by TZ), book-soon retention (scan appointments whose age crossed threshold), birthday campaigns, subscription renewals, package expiry, waitlist offer timeouts (cascading fifo), auto-cancel-unpaid-deposit deadlines. Each is the same pattern: durable row + scanner + idempotent executor.
9. **Waitlist offer cascade** specifically: on slot opening, create offer row for first-in-line with `offer_expires_at`; scanner promotes next-in-line on expiry — a state machine driven entirely by durable rows.

---

# 7. Payments in Booking

## 7.1 The three protection modes (industry-standard enumeration, per Fresha/Booksy)
1. **Full/deposit prepayment** — money captured at booking. Deposit configurable % or fixed; refundable-until window; applied to checkout total; forfeited on late-cancel/no-show per policy. Booksy: deposit deducted from total at checkout; kept on cancel/no-show.
2. **Card capture (card-on-file)** — no charge at booking; card verified (Booksy verifies before confirming); late-cancel/no-show fees charged post-hoc up to policy limit; declining cards produce draft-unpaid flows. Booksy: merchant chooses charge-or-waive per incident, or auto-charge setting.
3. **No policy** — default for staff-created bookings in Fresha.
Plus optional **full prepayment as client choice** (Fresha optional-full-prepayment feature).

## 7.2 No-show fee mechanics (documented exact behavior)
- Marking window: after start time, until end of same day only.
- At marking: choose fee amount up to policy cap; deposit-funded first, remainder charged to card or refundable difference.
- Charged fee is irreversible; undo-no-show exists but cannot reverse a processed charge.
- Insufficient funds → unpaid draft sale → blocks the no-show marking until draft cancelled (bizarre but documented; design better: decouple marking from collection).
- Group appointments: fees apply to registered client only; guests are walk-ins.
- Repeat-offender handling: client-group-scoped policies (require deposits only from clients with prior no-shows — Fresha's targeted escalation), blocklisting in Booksy.

## 7.3 Packages/packs credit accounting
- Credit pool types: count-per-type, minutes pool, dollar pool, unlimited (Acuity exact set).
- Consumption: code entered at booking; deduction at booking time; expiry enforced at redemption time not appointment time.
- Revenue recognition: purchase-date revenue in revenue report; per-appointment allocation formula `(package price ÷ total credits) × credits consumed` for service-value reporting.
- Editing package retroactively affects all holders; deletion destroys live credits — prefer discontinue.
- Subscriptions: recurring charges with success/error/expiry lifecycle notifications.

## 7.4 Refund automation
- Eligibility is automated (refundable-until windows, fee schedules); execution is staff-initiated in all surveyed products — full refund automation is deliberately absent because dispute/friction risk. Cancellation flow presents the policy outcome (keep vs refund vs partial) as a reviewable default.

---

# 8. Team/Staff Scheduling Specifics

## 8.1 Round-robin — Calendly's exact algorithms (documented)
Two modes:
- **Maximize availability:** any free host can be booked; ties broken by (a) priority stars, then (b) least-recently-booked, then (c) random. Pure availability union — maximizes bookable inventory.
- **Optimize for equal distribution:** tracks round-robin meeting counts per host; any host ≥3 meetings ahead of another has their availability HIDDEN until others catch up. Adding/removing a host resets all counters to zero. Distribution setting changes apply immediately forward, no carryover.
- Round-robin slots can be booked multiple times in the same time frame as long as distinct hosts remain.
- Rescheduling: default reassigns host by round-robin rules; configurable to keep original host.
- Not a pure rotation — it's availability-driven with fairness constraints layered on.

## 8.2 Collective events (multi-host)
- Availability = INTERSECTION of all hosts' free windows (Calendly documented: "show only the times when all selected hosts are available").
- All hosts added to the calendar event at booking.
- Advanced variant: required hosts + rotating host groups (multiple groups of hosts).
- Each host needs own seat/account; invitees don't.
- Shared vs team event types: shared = any host creates, flexible, no landing page; team = admin-managed, landing page, custom link — a governance distinction.

## 8.3 Permission models
- **Acuity:** Scheduling Administrator / View & Edit / View Only; per-calendar assignment; export as separate grant; new calendars not auto-granted to restricted users.
- **Calendly:** Owner/Admin/Team Manager/User roles; group admins; host-scoped editing.
- **Mindbody:** granular staff permissions — make reservations, make UNPAID reservations (separate!), capacity override prompts.
- Key separations to implement: view calendar / edit own appointments / edit others' / manage availability / manage services / manage payments / export data / override capacity / override availability. Staff normally rebook only their own; admins everything.

---

# 9. Group Classes Variant — how class booking differs from 1:1

1. **Time structure inverted:** appointments = client picks any slot inside availability; classes = business pre-offers specific sessions, clients pick from offerings. Class sessions are materialized entities (with recurrence on offering creation), not computed slots.
2. **Capacity & occupancy:** max people per class type; per-session occupancy counter; unlimited if blank converts to 1:1 (Acuity). Online capacity can be a subset of total (reserve drop-in spots — Mindbody).
3. **Blocking asymmetry:** classes ignore blocked time AND external sync blocks; they also block other appointment types on the same calendar while offered (Acuity).
4. **Resources:** one resource unit consumed at offering time regardless of enrollment; multiple overlapping classes not prevented by resources.
5. **Series enrollment:** all-or-nothing signup across sessions, single total price, closes after first session.
6. **Waitlists:** per-session, capped separately, three promotion models (§1.10). Mindbody adds: cancellation windows, lock windows, unpaid-restriction enforcement, overlapping-waitlist limits, members-priority waitlisting.
7. **Check-in:** roster/sign-in screen, attendance marking, visit recording — no analog in 1:1 (its analog is the Arrived/Completed status chain).
8. **Drop-in vs enrolled:** single-session purchase vs series/membership enrollment; pricing options validated at promotion time in Mindbody (auto-promote skipped if no valid payment).
9. **Cancellation semantics:** early vs late cancel is first-class for classes because the late window drives waitlist conversion economics.
10. **Cancellation of a session:** cancels all enrollees with notifications; deleting the type cancels all future sessions but preserves history.
11. **Sync behavior:** classes sync to external calendars as N individual appointments once ≥1 attendee — noisy by design.

---

# 10. Metrics That Matter

Documented report inventory (Acuity's exact list is the best baseline; Fresha/Mindbody add operational metrics):

**Acuity reports:** Appointments (count, total duration, total price; by type; appointment-date vs booked-date pivot — important dual-timeaxis!), Revenue (broken down by payment processor + cash; includes add-ons, tips, packages, gifts, subscriptions; EXCLUDES cancelled and no-show appointments), Users (admin-booked vs client-self-booked ratio — adoption metric), Intake form answers, Add-ons, Tips. Package value allocation formula (§7.3).

**Fresha reports:** Appointments cancellations & no-show summary (pattern detection per client), appointments list, sales/commission, rebooking rate (driven by Completed status), marketing performance per automation.

**The KPI set a serious booking engine must compute:**
1. **Utilization rate** = booked service hours ÷ available staff-hours per period (needs shift data + completed bookings; padding excluded or reported separately — decide and document).
2. **No-show rate** = no-shows ÷ (completed + no-shows) per period, per client, per service, per staff; the deposit-policy ROI metric.
3. **Cancellation rate** split early/late, and lead-time distribution of cancellations.
4. **Rebooking/retention rate** = % of completed clients with a subsequent booking within X days — the vertical-SaaS money metric.
5. **Revenue per service / per staff / per location / per available-hour** (revPASH-style — revenue per available service hour, the utilization-weighted efficiency metric).
6. **Booking lead time distribution** — how far ahead clients book (drives max-advance policy).
7. **Online vs staff booking ratio** (self-service adoption).
8. **Waitlist conversion rate** = offers ÷ bookings-completed, cascade depth stats.
9. **Fill rate for classes** = enrolled ÷ capacity per session; drop-in vs enrolled mix.
10. **Reminder effectiveness** — no-show rate segmented by reminder channels/timing.
11. **Package liability** — outstanding unused credit balance (a balance-sheet liability!).
12. **Deposit/penalty recovery** — fees charged vs waived vs failed.

---

## Appendix: key cross-product behavior differences (design decision checklist)

| Decision | Options observed | Recommendation evidence |
|---|---|---|
| Duration edit propagation | Retroactive (Acuity) vs prompt (Fresha) vs snapshot | Fresha prompt model safest |
| Waitlist promotion | Notify-all race (Acuity) / sequential cascade (Fresha) / auto-promote (Mindbody) | Implement all three as policy |
| Resource model | Quantity pool (Acuity) / typed entities w/ auto-assign (Fresha) | Fresha superset |
| Recurring materialization | Lazy 12-month rolling (Fresha) / count-capped upfront (Acuity) | Lazy rolling for infinite, capped for finite |
| Blocked time vs existing bookings | Never destructive (universal) | Universal invariant |
| Double-booking permission | Never online, staff override w/ warning (Fresha, Mindbody) | Role-based bypass |
| Cancel policy enforcement | Cutoff hours (most) / cancel-anytime (Booksy client-side) | Configurable per policy |
| Approval flows | Optional pending state (SimplyBook.me, Acuity) | Optional per service |
