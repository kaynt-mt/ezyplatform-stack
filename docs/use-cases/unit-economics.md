# Unit economics — the business-model layer for operational software in Vietnam

**Read this when you have a product idea and need honest answers to money questions**:
what monetization models exist for my case, what does the evidence say about their
economics, what churn and pricing math will I actually face, and which go-to-market
channels actually work for Vietnamese micro-SMEs.

This is reference material, not a proposal and not a pitch. Nothing in here tells
you what to build. It tells you what the economics of your choices will look like
once you do.

Evidence discipline: claims are tagged **[VERIFIED]** (named source, documented),
**[ESTIMATE]** (reasoned from adjacent data, treat as a planning input to be
replaced by your own measurement), or **[INFERENCE]** (our reasoning from the
cited facts). Do not quote the estimates back at investors or co-founders as facts.
All figures are in VND unless noted; USD conversions at ~25,000 VND/USD are
approximate throughout.

---

## 1. Purpose — how to use this reference

The archetype documents in this directory (booking-scheduling.md, and its siblings)
answer the question *"what do I build and how hard is it?"* This document answers
the question that decides whether any of that work is worth doing: *"does the
money work?"*

Pair them. The archetype doc tells you the build cost in dev-weeks; this document
tells you whether the revenue side can ever pay that cost back. A product that
takes 6 months to build and serves a segment whose unit economics cap your revenue
at 1.3M VND per customer acquired is a very specific kind of bet — you should
know you are making it before you write the first entity.

The structure follows the money in order:

1. **Section 2** — churn math first, because churn is the term almost everyone
   gets wrong and it dominates every other number.
2. **Section 3** — the inventory of monetization models with evidence per model:
   what each one requires mathematically, when it works, when it fails.
3. **Section 4** — customer acquisition: what GTM channels exist for Vietnamese
   micro-SMEs and what they really cost.
4. **Section 5** — a fill-in worksheet combining all of it, with two fully worked
   examples.
5. **Sections 6-7** — Vietnam-specific structural factors, and what can only be
   learned by experiment.

One warning before the numbers: **the single most common failure pattern in this
space is building for a segment whose maximum tolerable customer acquisition cost
is lower than the cost of every channel that reaches it.** Sections 2 and 4 are
the two halves of that trap. Read them together.

---

## 2. The churn baseline math — the number that governs everything

### 2.1 The SMB churn reality

Small-business SaaS churns at **3-5% per month** as a rule of thumb, with a
median around **4.2% per month** across SMB-focused SaaS benchmarks (recurring-revenue
industry benchmarks, e.g. ProfitWell/Recurly cohort analyses) **[VERIFIED as a
benchmark range; your niche will differ]**. Monthly churn of 4.2% implies:

```
average customer lifetime = 1 / churn = 1 / 0.042 ≈ 24 months
```

Twenty-four months. That is the median expected lifetime of the SMB customer you
are about to spend money acquiring. Not your fanatic early adopters — the median
customer, the one who signed up because a salesperson was persistent or a friend
mentioned it in a Zalo group.

Compare: enterprise SaaS churns at well under 1% per month. The difference is not
product quality. It is structural, and the structure matters for how you price.

### 2.2 Why your customers leave: death dominates

The top cause of churn in SMB software is **the customer going out of business** —
not dissatisfaction, not a competitor, not price. **[VERIFIED — consistent finding
across SMB SaaS churn analyses; small-business failure rates mechanically dominate
voluntary churn at this segment]**

This fact reshapes strategy in ways most founders miss:

1. **You cannot retain your way out of it.** No amount of customer-success effort
   fixes a closed salon. A large fraction of your churn is environmentally fixed.
   If micro-businesses in your niche die at 2-3% per month on their own, your
   churn floor is 2-3% even with a perfect product. **[INFERENCE]**
2. **Pricing power is capped by survival economics, not perceived value.** Your
   customer is perpetually close to the edge. Every fixed cost is scrutinized
   against survival. This is why the magic price points in section 3.1 sit where
   they sit.
3. **Contract structures are partially a hedge against death-churn.** A 12-month
   prepay converts death-of-customer from an immediate revenue stop into revenue
   already collected. This is one reason annual/24-month prepaid contracts are
   standard practice in Vietnamese SMB software (KiotViet sells majority 2-year
   prepaid) — it is not merely customer lock-in, it is mortality insurance for
   the vendor. It is also why customers resent it: they understand exactly what
   is being insured and who bears the cost. **[INFERENCE]**

### 2.3 The core equations

Three formulas govern everything in this document. They are simple; the discipline
is in using honest inputs.

```
LTV (lifetime value)        = ARPU x gross margin / monthly churn rate
CAC payback period (months) = CAC / (ARPU x gross margin)
LTV : CAC ratio             = LTV / CAC
```

Rules of thumb from global SaaS practice **[VERIFIED as conventional benchmarks]**:
- **Payback under 12 months** is the conventional ceiling. For SMB-focused products
  where death-of-customer creates mortality risk on the CAC itself, **under 5-6
  months** is the safer target — you need to recover acquisition cost well inside
  the 24-month median lifetime because the distribution around that median is wide.
- **LTV:CAC of 3x or better** is the conventional floor for a sustainable business.
  Below 3x you are buying revenue at a price that leaves nothing for product,
  mistakes, or the inevitable worse-than-expected cohorts.

Note that these two constraints are not redundant. Payback is about cash flow;
LTV:CAC is about value creation. You must satisfy **both**. The binding one at
Vietnamese price points is usually the LTV:CAC ratio — worked out below.

**Gross margin** for pure software is typically 75-85% (hosting, support, payment
costs deducted). Anything involving payment facilitation, ZNS/SMS message costs,
or human onboarding runs lower. Use 80% for pure SaaS as a planning default, then
recompute with your real numbers.

### 2.4 Worked examples at Vietnamese price points

Using 80% gross margin and the 4.2% median churn benchmark:

| ARPU (VND/mo) | Lifetime (mo) | LTV (VND) | Max CAC @ 12-mo payback | Max CAC @ 6-mo payback | Max CAC @ LTV:CAC = 3x |
|---|---|---|---|---|---|
| 99,000 | 23.8 | 1,886,000 | 950,000 | 475,000 | **629,000** |
| 199,000 | 23.8 | 3,790,000 | 1,910,000 | 955,000 | **1,263,000** |
| 250,000 | 23.8 | 4,762,000 | 2,400,000 | 1,200,000 | **1,587,000** |
| 490,000 | 23.8 | 9,333,000 | 4,704,000 | 2,352,000 | **3,111,000** |

Read the bold column. At 250k VND/month ARPU (~$10), the LTV:CAC = 3x constraint
caps your acquisition spend at roughly **1.3-1.6M VND (~$53-64) per customer**.
This is the origin of the "1.3M VND ceiling" you will see referenced throughout
the EzyPlatform use-case research. At 99k ARPU it collapses to ~630k VND — the
cost of a few hours of one salesperson's time.

Now compare those ceilings with what acquisition actually costs in Vietnam
(section 4). A direct-sales touch — a rep visiting a salon, doing installation —
costs multiple millions of VND per closed customer in fully-loaded labor. The
math of KiotViet only works because they sell 2-year prepaid contracts (upfront
cash changes both the payback and the effective LTV) at higher ARPU with a sales
machine tuned over a decade. **At 99-199k self-serve price points, paid direct
sales is mathematically excluded. Your acquisition must be nearly free — referrals,
community seeding, inbound — or the business does not exist.** This is the central
constraint that shapes the entire GTM section.

Sensitivity check: churn is the highest-leverage input. At 3% monthly churn the
250k-ARPU 3x-ratio ceiling rises to 2.2M VND; at 5% it falls to 1.33M VND — at
which point both constraints sit near 1.2-1.3M and the model has no slack at all
for a single mispriced channel or a worse-than-expected cohort. A one-point
improvement in churn is worth more than a 20% price increase. This is why
activation and onboarding economics (section 2.5) matter more than pricing
experiments.

### 2.5 The churn-activation interaction — churn is decided in week one

Churn is not uniformly distributed across the customer lifetime. Customers who
never activate — never complete setup, never use the core workflow with real
data — churn in months 1-3 regardless of price, regardless of contracts they
verbally agreed to. The churn curve for SMB software is front-loaded: a brutal
first 90 days, then a much flatter tail for whoever survives it.

The strongest quantified evidence for activation leverage comes from the online-course
industry — a different archetype, but the retention mechanics are the same shape.
The **Ruzuku study** (27,000 courses, 1.3 million enrollments) **[VERIFIED]** found:

- Cohort-based courses complete at **53.4%** vs **41.9%** for self-paced — structure
  and social expectation materially move completion.
- Students active in the **first week** complete at **78.2%** vs **17.2%** for those
  not active in week one — a **4.55x multiplier** on the single earliest behavioral
  signal.

Translate this to operational software: the merchant who has not loaded their
services, staff, and schedule (booking), or their product catalog (POS), or their
first invoice (client portal) within the first week is functionally already
churned — they just haven't told you yet. The corollaries:

1. **First-week activation is the highest-leverage retention intervention that
   exists.** Not engagement campaigns in month 4, not win-back offers. Week one.
2. **Onboarding is therefore not a cost center to minimize — it is the mechanism
   that determines your churn input in every formula above.** The SMB evidence is
   blunt: onboarding failure accounts for **35-50% of SMB SaaS churn** **[VERIFIED
   as a commonly cited benchmark range across SMB SaaS post-mortems]**. Section 4.5
   prices this in.
3. **Self-serve onboarding is a myth at this segment.** Vietnamese micro-SME owners
   do not complete multi-step software setup alone at scale. This is not a
   Vietnam-specific character flaw — it is the global SMB pattern, amplified by
   lower software literacy. What varies is only how the onboarding labor gets
   delivered and paid for.

---

## 3. Monetization model inventory — the evidence per model

Six model families cover essentially everything being built in this space. For
each: what it is, what the evidence says, when it works, when it fails, and what
the math requires.

### 3.1 Subscription SaaS

**What it is:** flat recurring fee, monthly or annual, tiered or untiered.

**The Vietnam price-point evidence** (verified market research, November 2026):

| Product | Segment | Price (VND/mo) | Contract structure |
|---|---|---|---|
| KiotViet | POS/retail, F&B | 270,000-490,000 per branch | majority 2-year prepaid |
| Sapo | POS/omnichannel retail | 170,000+ | annual common |
| Myspa | salon/spa management | 99,000-399,000 | 12-month lock-in |
| SalonHero | salon management | 289,000 | — |
| iSpa Pro | spa/salon | 99,000 | — |
| StudioFlow | studio management | 299,000 | — |
| GymMaster | fitness/gyms | 250,000-1,250,000 | billed annually |
| Hifunnel | course/funnel platform | 490,000-1,960,000 | — |

Three facts fall out of this table:

1. **The magic price point for micro-SMEs is 99,000-199,000 VND/month with no
   contract lock-in.** That is where willingness-to-pay resistance is lowest and
   the "trivial compared to my Facebook ad spend" anchoring (section 4.4) is
   strongest. **[VERIFIED as a market-positioning observation across the vendor
   set above; the "magic" characterization is INFERENCE]**
2. **Contract locking (12-24 months) is the incumbent norm** — GymMaster bills
   annually as standard practice and claims ~90% of the Vietnamese fitness-software
   market doing it; KiotViet's machine runs on 2-year prepay. It is also
   **increasingly resented**. Merchants have been burned by locked contracts for
   software they stopped using in month two. **No-contract is a genuine
   differentiator in positioning** — but read section 2.2 first: the contract is
   partly mortality insurance for the vendor, so removing it means your churn math
   must absorb the full death-of-customer rate and you must win the cash-flow
   cost of monthly collection. There is no free differentiator.
3. **Annual billing and upfront cash change the formulas.** A 12-month prepay at
   250k/mo (often discounted to ~210k effective) means ~2.5-3M VND cash at signing.
   Payback on CAC becomes immediate for any CAC below that amount — the entire
   section 2.4 constraint table loosens dramatically. This is the mechanical reason
   KiotViet can afford 1,200 direct sales staff (section 4.2). It is not that
   direct sales is cheap; it is that prepay finances it.

**When subscription works:** the product is used weekly-or-more in operations
(booking, POS, invoicing), the merchant can see it working, price sits at or below
the triviality threshold relative to ad spend.

**When it fails:** perceived value is sporadic (used once a month), the buyer is
pre-revenue or hobbyist, or the segment has been burned into subscription fatigue
(section 6.2).

**What the math requires:** ARPU and churn such that max-CAC (bold column, section
2.4) exceeds what your realistic channel costs. At 99-199k self-serve, that means
near-zero-cost channels only.

### 3.2 Transaction fees / payment facilitation — the global evidence and why it does not transfer

**What it is:** software is cheap or free; revenue comes from a margin on payments
flowing through the platform.

**The global evidence is overwhelming** **[VERIFIED]**:

- **Toast** (US restaurant operating system): payments/financial services generate
  roughly **82% of revenue vs ~15% from SaaS subscription fees**. Toast is the
  canonical proof that in restaurant software, the software is the acquisition
  channel and payments are the business.
- **Fresha** (global beauty/wellness booking marketplace): free core software,
  monetizes payment processing; reportedly processes **~$15B in annual payment
  volume**, profitable, valued above **$1B**.
- **Square** and **Shopify** show the same shape: merchant-solutions/payments
  revenue dwarfs subscription revenue.

Founders looking at Vietnam see this and write "payment facilitation" into their
monetization slide. **Stop. The mechanism that makes this model work does not
exist in Vietnam, and the reasons are structural, not temporary.**

**Why the model does not transfer:**

1. **There is no interchange to skim.** The US model is built on card interchange:
   every card transaction carries 1.5-3% in network/issuer fees, and the payment
   facilitator positions themselves in that flow, keeping a slice. Vietnam's
   dominant cashless rail is **VietQR bank transfer** — account-to-account, priced
   at or near zero for consumers and merchants, mandated cheap by policy. A
   merchant receiving a VietQR transfer pays essentially nothing today. You cannot
   insert a 2% facilitation fee into a transaction that currently costs 0% and is
   culturally understood to be free. **[VERIFIED as the structural description;
   the fee-sensitivity characterization is INFERENCE]**
2. **The licensing wall.** Operating as a payment intermediary in Vietnam requires
   a State Bank of Vietnam license. Under **Decree 52/2024/ND-CP** (the successor
   regime to Decree 101 on non-cash payments), the minimum charter capital for a
   payment intermediary service is **50 billion VND (~$2M)** plus compliance
   apparatus. This is not a startup-line-item; it is a multi-year regulatory
   project. The viable path is partnering with licensed aggregators — but then
   the aggregator captures most of whatever thin margin exists, and see point 1:
   there is little margin to begin with. **[VERIFIED — decree requirement]**
3. **Money legally flows direct to merchant accounts.** The Vietnamese model for
   platform-adjacent payments is direct settlement: customer transfers go to the
   merchant's own bank account. Reconciliation software (the "Bank Hub" pattern)
   watches and matches; it never touches the money. You can sell reconciliation
   as software value — but you cannot take a percentage of money you never hold.

**The margin reality check** — even if you could position in the flow, what is it
worth per merchant? Take a salon doing **60-150M VND/month revenue** **[ESTIMATE —
typical single-location range from market observations]**. Cashless share of
transactions currently runs **30-60%** depending on location and clientele
**[ESTIMATE]**. Even if you capture **0.5%** of facilitated volume (generous —
aggregators would leave you less):

| Monthly revenue | Cashless share | Facilitated volume | Your 0.5% margin |
|---|---|---|---|
| 60M VND | 30% | 18M | 90,000 VND/mo |
| 60M VND | 60% | 36M | 180,000 VND/mo |
| 100M VND | 45% | 45M | 225,000 VND/mo |
| 150M VND | 60% | 90M | 450,000 VND/mo |

The payment margin per merchant is **90k-450k VND/month** — the same order of
magnitude as a subscription fee, not a replacement for it. In the US, payments
out-earn SaaS 5-to-1 (Toast). In Vietnam, payments *might* match SaaS 1-to-1 in
the best case, per merchant. The model isn't zero — as an additional revenue
line layered on subscription it is meaningful — but the "free software monetized
by payments" inversion is arithmetically dead. **[INFERENCE from the verified
structural facts]**

**The Vietnam-adapted version that does work:** cheap subscription software +
marketplace commission on genuinely-new-clients-only (3.3) + adjacent services
(e-invoice compliance, ZNS message resale, onboarding services, hardware where
relevant). The adjacent-services layer is unglamorous — but it is where margin
actually lives when payments are free. KiotViet's economics include hardware and
implementation services, not just SaaS fees. **[INFERENCE]**

### 3.3 Marketplace commission — the new-clients-only rule

**What it is:** the platform aggregates demand (a consumer-facing marketplace) and
charges merchants a commission on transactions it delivers.

**The evidence draws the sharpest line in this entire document** **[VERIFIED]**:

- **Booksy** charges up to **30% commission** — including on clients the merchant
  already had who merely rebook through the platform. It is consistently the
  most-hated pricing model in the vertical-SaaS industry, generating the bulk of
  user complaints, because it taxes the merchant's existing demand.
- **Fresha** charges **20% commission on first bookings from genuinely new clients
  only** — and is tolerated, even praised, because the framing is correct: this is
  a customer-acquisition cost, and merchants compare it directly against what they
  pay Facebook for a new client.

The merchant's line is exact and you should treat it as a law:

> **Commission on demand you created = acceptable. Commission on demand they
> already had = theft.**

Violating this line does not just cause complaints — it structurally caps your
marketplace adoption, because established merchants (the ones with the demand you
want) will refuse to put their existing client book anywhere near your platform,
and only desperate empty merchants join. A marketplace of only desperate merchants
delivers poor consumer experience and the flywheel never starts.

**Vietnam commission tolerance is proven at 15-30% — but only for incremental
demand.** The evidence: merchant acceptance of GrabFood and ShopeeFood commission
structures, which run in that range. F&B merchants pay it — bitterly but at scale —
precisely because the platforms deliver customers the merchant would not otherwise
have. The tolerance exists. The condition is incrementality. **[VERIFIED as
market-observed commission ranges and acceptance; incrementality reasoning is
INFERENCE]**

**When marketplace commission works:** you genuinely control a demand channel
(consumer traffic, a booking marketplace with real volume), and commissions apply
only to verifiably new clients.

**When it fails:** when you don't control demand (then the commission is pure
rent and churn follows), or when you blur the new-vs-existing line (then you are
Booksy, and the resentment math compounds against you).

**What the math requires:** commission x average transaction x incremental
transactions per merchant per month must exceed what the subscription you are
subsidizing would have cost. Worked example in section 5.3.

### 3.4 Freemium — hard limits at this segment

**What it is:** a free tier as the top of funnel; conversion to paid.

**The evidence:** freemium conversion rates run **2-5% in global SaaS** **[VERIFIED
benchmark]**. In Vietnam, expect **1-3%** — lower willingness to pay, higher
tolerance for living within free-tier limits **[ESTIMATE — reasoned from
willingness-to-pay evidence; no direct Vietnamese freemium cohort data exists in
our research]**.

What this means arithmetically: at a 2% conversion rate, every paying customer
carries the serving cost of 50 free users. Free users at the micro-SME segment
are not zero-cost — they generate support load in Zalo groups, they consume
onboarding attention (which, per section 2.5, is the scarce resource), and they
still churn out of business at the environmental rate. The freemium math only
closes if the free tier is either (a) genuinely near-zero marginal cost to serve
and self-serve-activating, or (b) a deliberately loss-leading seeding mechanism
for a network/marketplace play where the free users ARE the inventory. **[INFERENCE]**

**When it works:** developer tools, horizontal productivity, products with strong
in-product viral loops. Rarely: Vietnamese micro-SME operational software.

**When it fails here:** when onboarding requires human touch (the free tier then
consumes the most expensive resource you have), and when the free tier becomes
the permanent home for 97% of users who would have paid 99k for a well-positioned
cheap tier instead.

### 3.5 Perpetual license — the documented demand you probably shouldn't serve

**The evidence:** subscription fatigue is documented among Vietnamese micro-SMEs,
and **demand for perpetual-license (one-time payment) options exists** **[VERIFIED
as a documented market sentiment]**. The psychology is legible: micro-business
owners think like asset buyers, not service subscribers; a one-time 5M VND payment
feels concrete in a way 200k/month forever does not, even when the latter is
cheaper over any horizon.

**The arithmetic problem:** a perpetual license at any price the segment would pay
(3-10M VND) front-loads revenue but permanently caps LTV, while your cost structure
(hosting, support, updates, ZNS resale) recurs forever. You are selling an annuity
obligation for a fixed price. The companies that make perpetual work either charge
annual maintenance (a subscription in a trench coat) or accept that they are in
the license-sales business with its feast-famine revenue curve and constant
new-logo pressure. **[INFERENCE]**

Honest assessment: the demand is real, serving it literally is usually a mistake,
and the correct response is to address the underlying objection — fear of lock-in
to software that stops being maintained, resentment of paying forever for a tool
that becomes muscle-memory infrastructure — with structure: no-contract monthly,
lifetime-price guarantees, data-export guarantees. Selling actual perpetual
licenses to micro-SMEs is occasionally right for offline-capable single-machine
software; it is nearly never right for a platform-dependent SaaS.

### 3.6 Hybrid structures — what the survivors actually run

Almost nobody at scale runs a pure model. The observed successful shapes:

- **Subscription + services** (KiotViet): prepaid subscription contracts +
  hardware + implementation. Services are low-margin but drive activation —
  and activation determines churn (2.5).
- **Subscription + new-client commission** (the Fresha shape adapted): cheap or
  free base subscription, 15-20% commission on verifiably-new-client first
  transactions, payment convenience layered on top.
- **Tiered subscription + usage resale**: base platform fee + pass-through-plus-margin
  on consumables the customer would buy anyway — ZNS messages, SMS, e-invoice
  volumes. Consumables have the property that usage grows with the customer's
  success, so this revenue line partially self-expands.
- **Marketplace commission + SaaS for the supply side**: free/cheap tools for
  merchants, commission on demand delivered. Requires the demand side to exist —
  the hardest cold-start problem in this document.

**When hybrid works:** when each revenue line is justified to the merchant on its
own terms (software fee for software, commission for new demand, usage fees for
consumables) rather than feeling like stacked rent. Vietnamese merchants are
acutely sensitive to the feeling of being taxed from multiple directions for one
thing. **[INFERENCE]**

**What the math requires:** the worksheet in section 5 handles hybrid structures
by treating each revenue line separately and summing — ARPU in the formulas becomes
blended ARPU across lines, and the churn input must reflect the stickiness the
hybrid structure actually achieves (multi-line relationships churn lower — but
only after activation).

---

## 4. The CAC/GTM reality — what it costs to acquire a Vietnamese micro-SME customer

### 4.1 The channel inventory, honestly priced

The complete list of channels that demonstrably move micro-SME software in Vietnam:

| Channel | Evidence | Real cost structure | Scales? |
|---|---|---|---|
| Direct sales + physical installation | KiotViet runs ~1,200 direct sales staff **[VERIFIED]** | Multi-million VND fully-loaded cost per close; only viable with prepaid contracts at 270k+ ARPU | Yes, brutally, if prepay finances it |
| Zalo/Facebook group word-of-mouth | The dominant channel for micro-SME software discovery **[VERIFIED as market observation]** | Near-zero marginal cost but requires seeding labor and time; uncompensated advocacy | Slowly, then suddenly |
| Referral commissions | KiotViet pays 200-500k VND per referral **[VERIFIED]** | Fixed cost per converted referral; fits inside the 1.3M ceiling with room | Yes — the most math-compatible paid channel at low ARPU |
| Facebook ads (direct response) | Merchants themselves spend 15-50M/mo on FB ads; you can too | VN SaaS lead costs are cheap in global terms but conversion to paid micro-SME contracts is poor without a sales touch | Partially — economics degrade below ~490k ARPU |
| Content marketing/SEO | Weak evidence for this segment | High time cost, slow compounding | Not as a primary channel — the segment doesn't search for software, it asks its groups |
| Review platforms | **Do not exist** — there is no Vietnamese G2/Trustpilot equivalent for this segment **[VERIFIED as absence]** | n/a | n/a — a structural hole in the market |
| Marketplace/app-store distribution | Weak for operational software in VN | n/a | No |

### 4.2 The KiotViet machine — what direct sales actually requires

Because founders consistently underestimate this, the shape of the dominant
player's distribution deserves exact treatment **[VERIFIED facts]**:

- **~1,200 direct sales staff** doing outbound and physical installation.
- Majority of contracts sold as **2-year prepaid**.
- **200-500k VND referral commissions** running alongside.
- **10 years to reach profitability.**
- **$45M raised from KKR** to finance the machine.

Read those five facts as one sentence: *even at 270-490k ARPU with 2-year prepay,
the Vietnamese SMB SaaS distribution problem required a decade, over a thousand
salespeople, and tens of millions of dollars of patient capital to solve at
scale.* If your plan assumes you will solve it faster and cheaper at lower ARPU,
the burden of proof is on the specific mechanism you have that KiotViet lacks.
(One legitimate candidate: the e-invoice mandate tailwind, section 6.1 — KiotViet
built against no such forcing function for most of its decade. Another: serving
a vertical niche densely enough that word-of-mouth compounds within it, which
KiotViet's horizontal spread dilutes.)

### 4.3 Word-of-mouth is not a free lunch — it is the only lunch

Zalo and Facebook groups are where Vietnamese micro-SME owners actually make
software decisions: they post "ai dùng phần mềm nào tốt?" and buy what three
peers vouch for. The implications **[INFERENCE from verified channel dominance]**:

1. **Your first 20 customers are not revenue — they are distribution infrastructure.**
   Their success stories, in their own words, in their own groups, are the only
   acquisition asset that compounds at this segment. This argues for hand-delivering
   early customers at below-cost economics and treating the cost as CAC, which it is.
2. **Referral mechanics must be designed, not hoped for.** KiotViet pays 200-500k
   per referral because passive goodwill underperforms engineered referral. At
   250k ARPU / 80% margin, a 300k referral bounty is recouped in 1.5 months of
   gross margin — comfortably inside even the 6-month payback constraint. Referral
   is the one paid channel that fits the section 2.4 math at low price points.
3. **The absent review-platform layer means reputation is decentralized and
   unverifiable** — which cuts both ways: incumbents can't lock in reputation
   advantages either, but you cannot shortcut trust with review acquisition. There
   is no G2 to buy placement on. The trust must be manufactured peer-to-peer.

### 4.4 The anchoring fact that explains all buying behavior

Vietnamese spas and salons spend **15-50M VND/month on Facebook ads** **[VERIFIED
as the documented range for the segment]**. Software costing 200k-1M/month is
trivial **if — and only if — it demonstrably improves the ROI of that ad spend**:
better booking conversion from the ads they already run, fewer no-shows on the
bookings the ads produced, reactivation of clients the ads already paid to acquire.

**The buying decision is anchored against ad spend, not against other software.**
The merchant is not comparing your 250k/month to KiotViet's 270k/month. They are
comparing it to the 30M they pour into Facebook and the leak rate of that funnel.
This is the single most useful positioning fact in this document: it means your
sales narrative should be denominated in recovered ad-spend waste ("you lose 20%
of bookings to no-shows — that is X million of your monthly ad spend evaporating")
rather than software-category comparisons. It also explains the price ceiling: a
tool positioned as improving a 30M/month machine can charge 1M/month easily; a
tool positioned as "management software" cannot charge 300k. Same product. **[INFERENCE]**

### 4.5 Onboarding is not optional — price it into the model

Section 2.5 established that onboarding failure drives 35-50% of SMB churn and
that self-serve activation does not happen at this segment. The economic
consequence: **high-touch onboarding is a mandatory cost of service, not a
premium add-on.** You must price it in.

What it costs **[ESTIMATE]**: a competent onboarding session — remote or physical,
getting services/staff/catalog loaded, first workflows exercised, the owner
walking through a complete cycle — runs 2-4 hours of skilled labor plus scheduling
overhead, call it 300-800k VND fully loaded per activated customer. Against the
section 2.4 CAC ceilings, notice what this does: at 199k ARPU the *onboarding
cost alone* can consume most of the LTV:CAC=3x budget *before any acquisition
spend at all*. The implications are structural:

1. Onboarding cost belongs in your unit economics as either CAC or COGS — be
   honest about which, and watch gross margin fall if it's COGS.
2. Anything that compresses onboarding — migration tools from the incumbents'
   data formats, templated setups per vertical, onboarding done by commissioned
   partners rather than staff — is worth more than most feature development.
3. KiotViet's physical-installation model is not quaint — it is the correct
   response to the activation problem at their ARPU, financed by prepay. If you
   choose lower ARPU and no contracts, you must find a cheaper activation
   mechanism, and "they'll figure it out themselves" is not one.

---

## 5. Unit-economics worksheet — fill this in before building anything

### 5.1 The framework

Fill every cell. Inputs tagged (E) are inherently estimates — write your honest
guess, then plan the experiment (section 7) that replaces it with measurement.

| Input | Formula/source | Your value |
|---|---|---|
| ARPU — blended monthly revenue per customer across all revenue lines (subscription + commission + usage) | pricing decision + hybrid structure | ____ (E) |
| Gross margin (%) | 1 − (hosting + support + message costs + payment costs + onboarding-if-COGS) / revenue | ____ (E) |
| Monthly churn | benchmark 4.2% until measured; adjust for contract structure | ____ (E) |
| Avg lifetime (months) | = 1 / churn | = computed |
| **LTV** | = ARPU × margin × lifetime | = computed |
| CAC by channel — sales labor, ads, referral bounty, onboarding-if-CAC, allocated founder time | channel evidence, section 4 | ____ (E) per channel |
| **Payback (months)** | = CAC / (ARPU × margin) | = computed, per channel |
| **LTV:CAC** | = LTV / CAC | = computed, per channel |
| Verdict | payback < 6-12 months AND ratio > 3x for at least one scalable channel | pass/fail |

The contract-structure adjustments that change the inputs:
- **Prepay/annual**: effective LTV rises (death-churn partially prepaid), payback
  accelerates toward zero, but conversion rate falls — model both.
- **No-contract**: churn input must absorb full environmental + voluntary churn,
  but conversion friction drops and positioning improves.

### 5.2 Worked example A — pure subscription SaaS at 199k VND/month

Scenario: vertical operational SaaS (e.g. salon booking), no contract lock-in,
monthly billing, referral+WOM distribution, remote high-touch onboarding.

| Input | Value | Basis |
|---|---|---|
| ARPU | 199,000 VND/mo | price point evidence, section 3.1 |
| Gross margin | 75% | 80% baseline minus ZNS/message costs (E) |
| Monthly churn | 5.0% | benchmark 4.2% + no-contract penalty (E) |
| Lifetime | 20 months | = 1/0.05 |
| **LTV** | **2,985,000 VND** | = 199k × 0.75 × 20 |
| CAC: referral bounty | 300,000 | KiotViet-range bounty |
| CAC: onboarding labor | 500,000 | 3h remote, fully loaded (E) |
| CAC: seeding/marketing allocation | 200,000 | community labor amortized (E) |
| **Total CAC** | **1,000,000 VND** | |
| Payback | 6.7 months | = 1.0M / (199k × 0.75) |
| **LTV:CAC** | **3.0x** | = 2.985M / 1.0M |

Verdict: **passes, barely.** This business works on paper at exactly the
conventional thresholds — which means it works only if the estimates hold. The
fragile input is churn: at 6% monthly churn (lifetime 16.7 months), LTV falls to
2.49M, ratio to 2.5x, and the model fails. The leverage input is activation —
every point of churn improvement via onboarding quality is worth more than any
pricing experiment. Also note what is NOT in this model: founder opportunity cost,
support beyond onboarding, or any paid-ad acquisition. There is no slack for a
paid channel. If WOM/referral does not materialize, this business does not exist.

### 5.3 Worked example B — hybrid: cheap subscription + new-client marketplace commission

Scenario: booking platform, 99k/mo base subscription + 20% commission on first
visits of verifiably-new clients delivered by the platform, deposit-facilitation
convenience included.

Additional inputs **[ESTIMATE-heavy — this example's commission line is
speculative until you have demand-side data]**:

- Average transaction value: 350,000 VND (salon service mid-range) (E)
- New clients delivered per merchant per month, once marketplace has demand: 3 (E)
- Commission: 20% of first visit only
- Commission revenue per merchant: 3 × 350k × 20% = 210,000 VND/mo

| Input | Value | Basis |
|---|---|---|
| Blended ARPU | 99k subscription + 210k commission = **309,000 VND/mo** | |
| Gross margin | 72% | payment/reconciliation costs on commission line (E) |
| Monthly churn | 4.5% | stickiness from demand dependency (E — the key speculation: merchants dependent on you for new clients churn less) |
| Lifetime | 22.2 months | |
| **LTV** | **4,945,000 VND** | = 309k × 0.72 × 22.2 |
| CAC: referral + onboarding + seeding | 1,100,000 | slightly higher — marketplace explanation cost (E) |
| Payback | 4.9 months | |
| **LTV:CAC** | **4.5x** | |

Verdict: **on paper, clearly better** — the commission line roughly doubles LTV.
The catch is upstream: the entire model depends on the "3 new clients per merchant
per month" input, which depends on the marketplace having consumer demand, which
is the cold-start problem this document cannot solve for you. A marketplace with
no demand delivers zero commission and your blended ARPU collapses back to 99k —
at which point the CAC budget is ~700k total and onboarding alone nearly breaks
it. The honest reading: **hybrid marketplace models are superior at steady state
and strictly worse during cold start.** Sequence accordingly — the common pattern
is SaaS-first distribution building the merchant base, marketplace switched on
when density exists in a geography or vertical (the Fresha path, and the reason
it took years and significant capital).

### 5.4 What neither example includes — the honest omissions

- **Founder labor at market rate.** Both models are negative-margin in year one
  if you price your own time honestly. That is normal for the stage, but know it.
- **The death spiral interaction**: churn inputs assume a maintained product.
  Cutting product investment to hit profitability raises churn, and the model
  is nonlinear in exactly the wrong direction.
- **Market expansion**: these are single-vertical, single-geography economics.
  The TAM question — how many salons/gyms/tutors exist within reach of your
  channels — is separate and necessary. Vietnam has hundreds of thousands of
  household businesses, but addressable-by-you is a much smaller number that
  deserves its own worksheet.

---

## 6. Vietnam-specific structural factors

### 6.1 The e-invoice mandate — a once-in-a-decade GTM tailwind [VERIFIED]

**Decree 70/2025/ND-CP** extends mandatory e-invoicing: household businesses
(hộ kinh doanh) with revenue of **1 billion VND/year or more** must adopt compliant
e-invoice systems, with the rollout enforced across 2025-2027. This is millions of
micro-businesses forced — by law, on a deadline — to adopt compliant software,
many of them touching business software seriously for the first time.

Why this matters beyond the invoicing category itself: forced adoption is the
activation event that SMB software normally cannot manufacture. A household
business that must adopt e-invoice software this year is (a) actively searching
— a rare state for this segment, (b) already paying for software — breaking the
zero-to-one psychological barrier, and (c) integrating their operations into
digital record-keeping that adjacent software (booking, CRM, inventory) can
attach to. The mandate functions as subsidized top-of-funnel for the entire
micro-SME software market. Products that bundle or integrate compliant e-invoicing
inherit the tailwind; products that ignore it compete against vendors who don't.

This is time-limited. The forcing function peaks during the compliance window
and decays after adoption normalizes. **[INFERENCE]** If the tailwind matters to
your plan, the window is now-ish, not 2028.

### 6.2 Subscription fatigue [VERIFIED as documented sentiment]

Vietnamese micro-SMEs exhibit documented subscription fatigue — resistance to
stacking monthly fees, resentment of lock-in contracts for software they stopped
using, preference signals toward perpetual options (section 3.5). Practical
consequences: expect price-objection framing around "another monthly fee," expect
contract-locking to be a competitive vulnerability of incumbents you can position
against, and expect that every additional subscription line in a merchant's life
raises the bar for the next one. The correct responses are structural (no-contract
confidence, pricing anchored to ad-spend ROI per section 4.4) rather than
rhetorical.

### 6.3 The cashless-transition curve [INFERENCE from verified rails]

VietQR/bank-transfer cashless share of consumer payments is rising from its
current estimated 30-60% band (segment-dependent) toward saturation over the
coming years — driven by free rails, bank-app ubiquity, and government
non-cash-payment policy. Relevance: (a) the payment-margin math in section 3.2
improves as volume share grows — slowly, and it never escapes the no-interchange
ceiling, but the 90k-450k range drifts upward with cashless share; (b) deposit
and prepay mechanics become frictionless as cashless normalizes, improving the
viability of no-show-protection features that drive merchant ROI; (c)
reconciliation software value grows with transfer volume. Treat the direction as
reliable and the pace as uncertain.

### 6.4 Seasonality [mostly UNKNOWN — marked honestly]

Consumer-service verticals in Vietnam have strong Tet seasonality (pre-Tet demand
spike in beauty/services, post-Tet demand trough and staffing disruption) — the
direction is obvious and documented in merchant behavior, but we have **no
quantified magnitude data in the research base** for how seasonality affects
software churn or purchasing timing. Hypotheses worth testing (section 7):
purchasing decisions cluster in the post-Tet business-planning window; churn
spikes in post-Tet business-closure season; annual-contract renewal timing
interacts with the calendar. Treat all of this as unmeasured.

---

## 7. Open questions — what only experiment can answer, and how to test cheaply

Everything tagged (E) above is an experiment waiting to happen. The ones that
matter most, in order of leverage:

**1. Actual churn in your niche.** The 4.2% median is a cross-industry benchmark.
Your vertical, at your price point, with your onboarding quality, will differ —
and per section 2.4, a point of churn is worth more than any other input. Cheap
test: not cheap, unfortunately — churn only reveals itself in cohorts over months.
The honest structure: instrument activation and first-week behavior as leading
indicators from day one (the 4.55x multiplier evidence says week-one activation
is your earliest reliable signal), and price the first 90 days as the measurement
window. Cohort-retain 20 pilot customers before scaling spend.

**2. Pricing tolerance per vertical.** The 99-199k magic point is inference from
market positioning, not conjoint analysis. Cheap test: price discrimination by
cohort — sell the first 10 customers at 149k, the next 10 at 249k, compare close
rates and objections. Van Westendorp-style survey questions in Zalo groups cost
nothing and are directionally useful despite bias. Watch especially for the
anchoring effect of section 4.4: the same price framed against ad-spend ROI vs
framed as software cost produces different tolerance.

**3. Real conversion rates.** Freemium conversion (1-3% estimate), referral
conversion, group-seeding conversion — all unmeasured for your product. Cheap
test: landing-page smoke tests per channel with real price-displayed signup
flows (measure to payment-intent, not email capture — micro-SME email captures
are worthless as intent signal).

**4. Onboarding cost and its activation effect.** Measure hours-per-activation
in your first 20 onboardings and the activation-rate difference between onboarded
and self-serve customers. This single measurement calibrates the CAC model,
the churn model, and the scalability ceiling simultaneously.

**5. Marketplace cold-start density.** If your model includes commission on
delivered demand: what minimum merchant density in one district/city produces
consumer-side utility? Unknown and vertical-specific. Cheap test: one district,
hand-built supply, manual demand injection (you run the Facebook ads yourself,
measure cost-per-delivered-client against the commission it would generate).
This test doubles as calibration of the section 4.4 anchoring claim.

**6. The e-invoice attachment rate.** What fraction of mandate-driven e-invoice
adopters will attach adjacent software within 12 months? This determines the real
value of the 6.1 tailwind. No cheap test — but partnership/integration experiments
with e-invoice providers are the highest-leverage BD work available in the
window.

**Meta-principle for all of it:** at these ARPUs, no experiment may cost more
than a few million VND or the experiment itself breaks the unit economics it is
measuring. The advantage you have over KiotViet circa 2014 is that measurement
is nearly free now. Use it before you build, not after.

---

## Cross-references

- [README.md](README.md) — the use-case index and capability vocabulary
- [booking-scheduling.md](booking-scheduling.md) — the archetype doc whose build
  costs this document's revenue math must pay back
- [infrastructure-vietnam.md](infrastructure-vietnam.md) — payment rails, ZNS,
  e-invoice technical detail underlying sections 3.2 and 6.1
- [../use-case-consulting.md](../use-case-consulting.md) — the market landscape
  evidence behind the segment-level claims
