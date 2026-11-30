# Feature matrix — "can the platform do X?" lookup table

Machine-readable capability index for consulting. Rows are capabilities; columns tell you which plugin provides it, whether it's dev-verified, how complete it is, and where the details live.

**How to read:**
- **Status** — the verification level of the *capability claim*, per the verification-playbook honesty discipline: `✅ dev-verified` (observed running on the sandbox) · `🫙 artifact+` (strong artifact evidence plus partial runtime evidence) · `🫙 artifact` (bytecode/class evidence only) · `❌ absent` · `❓ unknown` (in [open-questions](open-questions.md))
- **Completeness** — `full` (production-ready as-is) / `partial` (meaningful pieces missing or requiring caveated setup) / `config` (capability is configuration of existing machinery, not code) / `build` (requires custom development)
- This matrix reflects the **verified** state as of 2026-11-30 across 10 deep-dived plugins. Rows for plugins not yet deep-dived are marked accordingly. When a deep-dive updates, this matrix must update in the same commit.

---

## Identity and access

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| User registration + login | ezylogin | ✅ | full | [ezylogin](plugins/ezylogin.md) |
| Email activation flow | ezylogin | ✅ | full | [ezylogin](plugins/ezylogin.md) |
| 2FA (email code) | ezylogin | ✅ | full | [ezylogin](plugins/ezylogin.md) |
| Password recovery | ezylogin | ✅ | full | [ezylogin](plugins/ezylogin.md) |
| Access token lifecycle (renew/revoke) | ezylogin | ✅ | full (scopes ❓ OQ-011) | [ezylogin](plugins/ezylogin.md) |
| Multiple named admin tokens + auto-renewal | ezylogin | ✅ | full | [ezylogin](plugins/ezylogin.md), [integration-surfaces](integration-surfaces.md) |
| OAuth2/OIDC **client** (login with external providers) | ezylogin | ✅ routes | partial (provider configs unverified) | [ezylogin](plugins/ezylogin.md) |
| **OAuth2/OIDC server — platform as identity provider** | ezylogin | ✅ routes | full-looking (authorize/token/jwks/introspect/par) | [ezylogin](plugins/ezylogin.md) |
| CLI device-authorization token flow | ezylogin | ✅ | full (powers all ezy-* tooling) | [ezylogin](plugins/ezylogin.md) |
| Anonymous/guest accounts | ezylogin | ✅ routes | full | [ezylogin](plugins/ezylogin.md) |
| Multi-member organization accounts | ezyaccount | ✅ routes | full | [ezyaccount](plugins/ezyaccount.md) |
| RBAC admin roles | core | ✅ | granularity ❓ OQ-007 | integration-surfaces §1 |
| OTP (SMS/email one-time-passcode beyond 2FA email) | — | ❓ | — | not yet surveyed |

## Payments and commerce

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| Product catalog (media/categories/i18n/inventory) | ecommerce | ✅ | full | [ecommerce](plugins/ecommerce.md) |
| Multi-merchant shops + branches + agencies | ecommerce | ✅ | full | [ecommerce](plugins/ecommerce.md) |
| Orders + lifecycle state machine | ecommerce | ✅ | full | [ecommerce](plugins/ecommerce.md) |
| Vouchers (incl. commission-type) | ecommerce | ✅ | full | [ecommerce](plugins/ecommerce.md) |
| Warehouses + stock actions | ecommerce | ✅ | full | [ecommerce](plugins/ecommerce.md) |
| Affiliate tokens + seller commissions | ecommerce | ✅ | full | [ecommerce](plugins/ecommerce.md) |
| Vietnam administrative geography masterdata | ecommerce | ✅ | full | [ecommerce](plugins/ecommerce.md) |
| Multi-currency + exchange rates | ecommerce | ✅ | full | [ecommerce](plugins/ecommerce.md) |
| Payment provider SPI | ecommerce | 🫙 | full (implement to extend) | [ecommerce](plugins/ecommerce.md) |
| Payment QR generation per order | ecommerce | ✅ route | full | [ecommerce](plugins/ecommerce.md) |
| **Bank-transfer checkout: SePay, Pay2S, PayFS** | ezypayment | ✅ | config (setup merchant account + keys) | [ezypayment](plugins/ezypayment.md) |
| **Automatic bank-transfer detection** (webhook → order approval) | ezypayment | 🫙 artifact+ | partial — machinery complete; end-to-end live test + memo-format unknown (OQ-002 residual) | [ezypayment](plugins/ezypayment.md) |
| Buyer-side transfer declaration → merchant review | ezypayment | ✅ | full | [ezypayment](plugins/ezypayment.md) |
| PayPal checkout | ezypayment | 🫙 artifact | ❓ unverified | [ezypayment](plugins/ezypayment.md) |
| VNPay | ezypayment | 🫙 artifact | ❓ depth unknown | [ezypayment](plugins/ezypayment.md) |
| Payment plans + subscriptions | ezypayment | ✅ | full | [ezypayment](plugins/ezypayment.md) |
| **Subscription renewal automation** | ezypayment | ✅ | partial — exists but off by default; payment-**request**-based, not auto-charge | [ezypayment](plugins/ezypayment.md) |
| Trial periods | ezypayment | 🫙 | full-looking | [ezypayment](plugins/ezypayment.md) |
| Storefront/cart/checkout web APIs | ecommerce + graphql | ✅ | config — automatic once graphql installed (default scan covers ecommerce) | [ecommerce](plugins/ecommerce.md), [graphql](plugins/graphql.md) |
| Refunds | — | ❌ absent | build | [ezypayment](plugins/ezypayment.md) |
| Stored-credential auto-charge | — | ❌ absent | build | [ezypayment](plugins/ezypayment.md) |

## Messaging and notification

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| **Zalo OA integration** | ezyoa | ✅ | config (OA setup + credentials) | [ezyoa](plugins/ezyoa.md) |
| **ZNS templated notifications** | ezyoa | 🫙 artifact+ | config + external template approval | [ezyoa](plugins/ezyoa.md) |
| Zalo sandbox environment | ezyoa | ✅ | full (dev/testing) | [ezyoa](plugins/ezyoa.md) |
| Zalo webhook ingress incl. signature verification | ezyoa | 🫙 artifact+ | full | [ezyoa](plugins/ezyoa.md) |
| Zalo follower sync + user detail | ezyoa | 🫙 | full | [ezyoa](plugins/ezyoa.md) |
| Messenger + Telegram Bot | ezyoa | ✅ routes | ❓ depth unverified | [ezyoa](plugins/ezyoa.md) |
| OA-user ↔ platform-user linking | ezyoa | ✅ routes | full | [ezyoa](plugins/ezyoa.md) |
| Scenario auto-response messaging | ezyoa | ✅ routes | full | [ezyoa](plugins/ezyoa.md) |
| Transactional email send API | ezymail | ✅ | full | [ezymail](plugins/ezymail.md) |
| Mail providers: SMTP/Gmail-OAuth2/Mailgun/Mailchimp/MS-Graph/SES + sandbox | ezymail | ✅ routes | full | [ezymail](plugins/ezymail.md) |
| Mail delivery tracking + spam ops | ezymail | ✅ | full | [ezymail](plugins/ezymail.md) |
| SMS | — | ❌ absent | build (or external) | — |
| Team/community chat channels | ezychat | ✅ | full | [ezychat](plugins/ezychat.md) |
| E2EE chat | ezychat | ✅ routes+migration | ❓ key model unverified | [ezychat](plugins/ezychat.md) |
| Chat webhook ingress (external → channel) | ezychat | ✅ | full | [ezychat](plugins/ezychat.md) |
| Realtime socket delivery | ezychat + socket lane | ❓ | unverified (no socket in dev compose) | [ezychat](plugins/ezychat.md) |

## Marketing and CRM

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| Customer records w/ pipeline (lead/lifecycle stages) | ezycrm | ✅ | full | [ezycrm](plugins/ezycrm.md) |
| Customer auto-provisioning from platform activity | ezycrm | ✅ | partial (rules unknown) | [ezycrm](plugins/ezycrm.md) |
| Marketing campaigns | ezymarketing | ✅ | full | [ezymarketing](plugins/ezymarketing.md) |
| **Drip/follow-up workflow automation** | ezymarketing | ✅ | partial — executor control APIs exist; default state unverified | [ezymarketing](plugins/ezymarketing.md) |
| **Direct enrollment API** (answer: yes, exists) | ezymarketing | ✅ | full | [ezymarketing](plugins/ezymarketing.md) |
| Participant segments (incl. script-defined) | ezymarketing | ✅ routes | full (scripting semantics ❓) | [ezymarketing](plugins/ezymarketing.md) |
| Marketing cost tracking | ezymarketing | ✅ | full | [ezymarketing](plugins/ezymarketing.md) |
| Contact forms pipeline | ezysupport | ✅ | full | [ezysupport](plugins/ezysupport.md) |
| FAQs + recruitment | ezysupport | ✅ | full | [ezysupport](plugins/ezysupport.md) |

## Work management and collaboration

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| Projects + issues + comments | task | ✅ routes | ❓ 0.0.1 maturity — pilot required | [task](plugins/task.md) |
| Sprints + versions | task | ✅ routes | ❓ same caveat | [task](plugins/task.md) |
| KPI plans/metrics/reviews linked to issues | task | ✅ routes | ❓ same caveat | [task](plugins/task.md) |
| Online meetings (LiveKit/Jitsi orchestration) | meeting | ✅ routes | partial — media server not included; 0.0.1 maturity | [meeting](plugins/meeting.md) |
| Meeting guest registration + invitations | meeting | ✅ routes | full-looking | [meeting](plugins/meeting.md) |
| Meeting notes + in-meeting chat | meeting | ✅ routes | full-looking | [meeting](plugins/meeting.md) |

## Platform-level integration machinery

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| System-account bearer automation over all admin APIs | core + all plugins | ✅ | full — 1000+ admin routes measured across plugins | [integration-surfaces](integration-surfaces.md) |
| Outbound webhooks (platform → external) | graphql plugin | 🫙 artifact | config (fire-and-forget, no retry) | integration-surfaces §2c — deep-dive pending |
| Inbound event bridge `/graphql/api/v1/system-event` | graphql plugin | ✅ | config — auth + whitelist both enforced | [graphql](plugins/graphql.md) |
| Low-code Rhino fetchers/handlers | graphql plugin | ✅ authoring API verified | partial — hardening ❓ OQ-008 | [graphql](plugins/graphql.md) |
| MCP server for agent operation | graphql plugin | ✅ | full — 78 admin tools enumerated | [graphql](plugins/graphql.md) |
| Controlled read-only JPQL data fetching | graphql plugin | ✅ | full — JPQL-against-entities is the practical mode | [graphql](plugins/graphql.md) |
| REST exposure of plugin web controllers (packages_to_scan) | graphql plugin | ✅ | automatic — default scan covers ezyarticle+ecommerce; override for custom packages | [graphql](plugins/graphql.md) |
| Host infrastructure management (nginx/certbot/cron) | ezysupport | ✅ routes | full — **security-critical surface** | [ezysupport](plugins/ezysupport.md) |
| Runtime i18n message editing | ezysupport | ✅ | full | [ezysupport](plugins/ezysupport.md) |

## Confirmed absences (build-required)

| Capability | Status | Notes |
|---|---|---|
| SMS sending | ❌ absent in verified plugins | compose externally; ZNS covers much of the VN use-case |
| Refunds automation | ❌ absent | bank-transfer refunds are operational/manual per provider reality |
| Durable event delivery (outbox/retry) | ❌ absent | platform webhooks are fire-and-forget; money-critical flows need own pattern (pilot-verification confirms no dedup in notification service either) |
| Shipping-carrier API integration | ❌ absent in ecommerce scan | delivery pipeline is internal tracking |
| E-invoice (hóa đơn điện tử) | ❌ absent | external provider integration needed (MISA etc. — research backlog OQ-106) |

---

## Usage example for consulting

Question: *"Can I build a membership site with recurring payments and Zalo notifications?"*

Reading this matrix:
1. Membership subscriptions → ezypayment ✅ (renewal automation exists — start the appenders)
2. Recurring collection → ⚠️ payment-**request**-based (member pays each cycle), no auto-charge — set expectations or plan build
3. Zalo notifications → ezyoa ✅ config-level, ZNS templates need Zalo-side approval
4. Payment confirmation → automatic detection machinery exists (🫙 artifact+, verify memo format) + buyer-declaration fallback ✅
5. Renewal reminders → ezymarketing follow-up workflows ✅ or ezypayment's own notification scheduling

Verdict in one sentence: **viable with configuration + provider onboarding; the only build items are memo-format reconciliation hardening and optionally true auto-charge.**
