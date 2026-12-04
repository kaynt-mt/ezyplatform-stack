# AICoLE.vn × EzyPlatform — migration feasibility analysis (brainstorm output)

> **Type:** brainstorm exploration output — evidence-backed advisory, not an approved plan.
> **Date:** 2026-12-03 · **Client context:** dev/partner of the AICoLE product owner; goals: self-host data + reduce infra cost + learn/prove EzyPlatform.
> **Evidence discipline:** live-site probing (2026-12-03), HTTP headers, feature-matrix, integration-surfaces, plugin deep-dives (ezyai/ezyocr/ezypayment — all verified 2026-11-30).

---

## 1. What aicole.vn actually is (verified)

**Not a website — a complete multi-tenant B2B SaaS** for Vietnamese gyms/PTs:

- **Current stack (verified via HTTP response headers):** Next.js on **Vercel** + **Supabase** (project `qndkconwneprlimlcpuq` leaked via CSP `connect-src`), Sentry monitoring.
- **Domain core:** OCR of InBody slips (270/570/970 — 20/20 verified accuracy claimed) → ISSA/NASM/ACSM metrics computation (FFMI, body-fat %, training phase) → 6-group health-risk screening → AI-drafted workout/nutrition/advice plan → PT approve/edit → public link for client (no login) with 25-muscle-group body-map.
- **Surrounding machinery:** gym multi-tenancy (owner dashboard, PT team management, per-gym data isolation), SaaS billing 124k/149k VND/month via **manual bank transfer** + 14-day trial, InBody progress tracking over time, demo-booking forms, blog/marketing, FAQ.
- **Roadmap (theirs):** online payment + e-invoice (Q4/2026), revenue reporting, member-management software integration.

## 2. EzyPlatform capability mapping

| AICoLE need | EzyPlatform answer | Level |
|---|---|---|
| Auth, 2FA, tokens | ezylogin ✅ live-tested | L1 turnkey |
| Gym multi-tenancy + PT teams | ezyaccount (double-polymorphic membership) ✅ + own domain authz | L1+L2 |
| SaaS subscription + trial + renewal | ezypayment ✅ execution-verified — **request-based** (customer transfers each cycle), no auto-charge. **Matches AICoLE's current bank-transfer model exactly** | L2 |
| Bank-transfer auto-detection | ezypayment SePay/Pay2S webhook ✅ execution-verified (memo `PAYUser{id}Order{id}`) | L2 |
| Marketing/blog/FAQ/landing | ezyarticle + aware theme (⚠ rendering NOT turnkey with stock theme) | L1 engine / L2 render |
| Contact/demo forms | ezysupport ✅ | L2 |
| Transactional email | ezymail ✅ live-verified via templated system-event | L1 |
| Zalo plan-link delivery (VN-critical) | ezyoa ✅ Zalo OA + ZNS machinery | L2 config |
| Gym-client CRM | ezycrm ✅ (73-col record) — domain fields stay in own plugin | L2 |
| **InBody OCR** | ezyocr **❌ unusable** — desktop scan-station script distribution only, NO server-side upload/process API | L4 build |
| **LLM plan drafting** | ezyai **❓ unproven** — adapters exist in artifact but no public SPI, zero completions ever executed | L4 build (call LLM API directly) |
| **ISSA/NASM metrics + risk-screening engine** | nothing | L4 build |
| **Workout plan + body-map + client link** | nothing | L4 build |
| Owner dashboard + conversion analytics | build in own plugin | L4 build |
| E-invoice | ❌ absent in platform (OQ-35) — both platforms need external provider | tie |

## 3. The honest verdict

**Technically feasible: yes.** The composition architecture is clear — a custom Java plugin owns the L4 domain core; the platform composes identity, billing, mail, Zalo, CRM, content around it. Same meta-pattern as booking-scheduling and client-portal archetypes.

**But it is a rewrite, not a "web migration".** ~60-70% of product value lives in the domain core EzyPlatform provides nothing for: OCR pipeline, exercise-science computation, LLM prompt engineering, PT approval workflow, body-map UI. The ~30-40% the platform does cover (auth, billing, mail, Zalo, CMS) is already working fine on Supabase + Next.js.

**Cost truth:** ~24-38 dev-weeks for full migration (client-portal archetype effort model), excluding Supabase data migration and parallel-running. Spartan Fitness uses the product daily — no-downtime migration adds cost.

## 4. The three options (with failure modes)

### A — Full migration (rewrite on EzyPlatform)
- **Key assumption:** team can build Java + EzyPlatform capability AND the OCR/LLM pipeline rewritten in Java matches current quality (20/20 InBody accuracy is hard-won IP).
- **Fails first when:** the product owner rejects 6-9 months of rewrite for a revenue-generating product.
- **Right when:** self-hosting + proving EzyPlatform is the strategic goal worth trading product velocity for.

### B — Strangler/hybrid (Next.js stays, surrounding layer moves to Ezy)
- Keep Next.js frontend + domain core on current stack; EzyPlatform on a VPS handles: bank-transfer billing automation (ezypayment+SePay), Zalo OA/ZNS plan delivery (ezyoa), transactional email (ezymail), marketing site (ezyarticle), CRM. App consumes Ezy via admin APIs (system-account bearer pattern, verified).
- **Effort:** ~6-10 dev-weeks first slice.
- **Key assumption:** sensitive health data staying on Supabase is acceptable short-term — partially undermines the self-host goal.
- **Fails first when:** operating two stacks with a 1-2 person team costs more in time than the Vercel/Supabase bill saves.

### C — Stay, borrow ideas only
- Build SePay webhook + Zalo OA directly in Next.js/Supabase (1-2 weeks each). Zero migration.
- **Key assumption:** at current scale (a few gyms) Vercel/Supabase cost is tens of USD/month — less than VPS + EzyPlatform ops time.
- **Fails the learning/proving-EzyPlatform goal entirely.**

## 5. Recommendation — modified B: single first slice

**Recommended direction: hybrid, but start with ONE slice only — Zalo OA + automated bank-transfer billing.** Evidence:

1. **Real existing pain:** AICoLE currently collects via manual bank transfer (stated on pricing page); ezypayment+SePay detection is execution-verified end-to-end on this repo's sandbox.
2. **Zalo is the real client channel** (plan links already sent via Zalo manually); ezyoa machinery exists.
3. Slice is small enough to genuinely learn EzyPlatform (plugin install, system accounts, admin APIs, event bridge) without touching the fragile domain core.
4. Creates a consulting story for the product owner: "automate collection + Zalo delivery in 4-6 weeks" beats "rewrite for 6-9 months".
5. If the slice succeeds, full migration becomes a data-backed decision instead of a gamble.

**Recommendation's own key assumption:** the owner cares enough about billing/Zalo automation to fund 4-6 dev-weeks. **Fails first when:** clients mostly pay yearly/quarterly and manual collection isn't actually painful — then pivot to the cheapest slice (ezyarticle marketing site) or accept C.

## 6. Unresolved questions to verify before pitching the owner

1. Actual monthly Vercel/Supabase bill — if <$50/month, the cost-saving argument is weak at current scale.
2. Hours/week spent on manual transfer reconciliation — the business case for the ezypayment slice.
3. Supabase region of the health data — the PDPL-2025 "where is the data" question is the strongest long-term self-host argument.
4. Whether ezyai can be reused for LLM drafting (❓ no public SPI, never executed) — full migration likely means calling LLM APIs directly in the plugin regardless.
5. Team size and Java capability — gates every Ezy-touching option.

## 7. Contract record (ak-brainstorm)

- **Outcome:** evidence-based migrate/hybrid/stay decision material for the product owner
- **Constraints:** production SaaS with real customers (Spartan Fitness), no downtime tolerance; PDPL 2025 sensitive health data; small team
- **Non-goals:** marketing-page-only migration; e-invoice integration (external provider needed on both platforms)
- **Acceptance criteria:** decision document with effort estimates and risk list — satisfied by this document
- **Trade-offs / Better approaches:** sections 4-5 — recommended direction is modified-B, not the user's implied full migration, because the evidence (rewrite cost vs. surrounding-layer value) shows the surrounding layer is the only part where EzyPlatform's leverage is real today
