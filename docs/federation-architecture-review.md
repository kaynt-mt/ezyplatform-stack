# Multi-instance federation — architecture review

> **Track B — evidence / mechanism / gap** *(mixed — primary B)*. Primarily an evidence-grounded analysis of what the platform actually supports for federation. It also recommends an architecture (§5–6) — a Track A how-to-build input. See the [docs index](README.md#the-two-research-tracks).

Technical evaluation of how to connect independent EzyPlatform instances so users
can collaborate across them. Compares the **two competing federation models** —
hub-and-spoke vs peer-to-peer — then analyzes each implementation layer against
what EzyPlatform actually supports.

**Document structure:** §0 frames the two models and the verdict. §0.7 is the
reuse-first re-baseline — what existing platform surfaces absorb before any custom
work. §1-4 analyze each technical layer (SSO, meetings, chat, provisioning) plus
the connect-handshake protocol. §5 gives the recommended architecture. §6 deep-dives
into implementation specifics: exact sequence diagrams, data models, Kafka event
schema, failure-mode matrix, security analysis. Read §0 for the decision; read §5-6
before building anything.

---

## §0. The two federation models — this decision comes before everything else

### Why this document analyzes two models, not one

The original framing assumed **hub-and-spoke**: one central "Ezy Master" instance
acts as the identity provider for all satellite instances, Slack-workspace-style
centralized control. But the platform maintainers' actual advice points the other
way:

- **Anh Dũng (platform creator), on multi-tenant vs per-tenant instances** — when
  asked about putting multiple sub-companies as tenants on one database, his answer
  was to deploy a separate EzyPlatform per tenant instead (simpler operations,
  simpler backup). Multi-tenant is technically possible — *"chỉ thêm 1 bảng gắn
  userId với shopId"* (just add one table mapping userId to shopId) — but not
  preferred. His framing: *"EzyPlatform ra đời thì nó auto kill SaaS"* — cheap,
  easy per-tenant deploys kill the multi-tenant SaaS model. **The platform's
  philosophy is many small instances, not few big ones.**
- **Anh Đức, on cramming everything into one Ezy** — *"đút hết mọi thứ vào Ezy
  chưa chắc tốt"* (stuffing everything into Ezy isn't necessarily good). Converting
  a single-tenant app to multi-tenant means reworking authentication, phân quyền
  (authorization), file handling, caching, sessions — touching everything.
- **Anh Đức's proposed model — "Ezy Connect", peer-to-peer**: *"Site A gửi yêu cầu
  Connect tới Site B. Site B cấp cho Site A những quyền gì"* — Site A sends a
  Connect request to Site B; Site B grants Site A specific permissions. The model
  is **Slack Connect** (two independent workspaces pair and mutually grant access),
  not a corporate SSO master controlling satellites.

### Model A: Hub-and-spoke (Ezy Master as central IdP)

```
                    ┌──────────────┐
                    │  Ezy Master  │
                    │  (OIDC IdP,  │
                    │   user       │
                    │   registry)  │
                    └──────┬───────┘
              ┌────────────┼────────────┐
              │ trust      │ trust      │ trust
              ▼            ▼            ▼
       ┌──────────┐ ┌──────────┐ ┌──────────┐
       │Instance B│ │Instance C│ │Instance D│
       │(consumer)│ │(consumer)│ │(consumer)│
       └──────────┘ └──────────┘ └──────────┘
```

- One instance is special: it holds the master user registry, runs the OIDC provider,
  everyone trusts its tokens.
- Users authenticate at Master; satellite instances consume master-issued tokens.
- Cross-instance communication implies routing identity through the hub's namespace.
- **Failure mode**: Master down → no new logins anywhere. Master compromised →
  everything compromised.
- **Organizational fit**: a corporate group with a real center — a holding company
  with subsidiaries, where HQ legitimately administers everyone.

### Model B: Peer-to-peer (Ezy Connect)

```
  ┌──────────┐  connect pair 1   ┌──────────┐
  │Instance A│◄─────────────────►│Instance B│
  │(sovereign│  mutual grants    │(sovereign│
  │ IdP)     │                   │ IdP)     │
  └────┬─────┘                   └──────────┘
       │  connect pair 2
       │      ┌──────────┐
       └─────►│Instance C│
              │(sovereign│
              │ IdP)     │
              └──────────┘
```

- No instance is special. Every instance is its own identity provider.
- Connections are **bilateral relationships**: A pairs with B, B pairs with C —
  but that does NOT connect A to C (no transitive trust).
- Each pair carries its own permission grants: what A's users may see/do on B,
  scoped per-pair, granted by the receiving side.
- **Failure mode**: any single instance failure affects only its own users and its
  own shared channels. No systemic blast radius.
- **Organizational fit**: independent companies collaborating — agencies with
  clients, companies in a loose group, partner ecosystems — where no party accepts
  being administered by another.

### The comparison that decides it

| Dimension | Hub-and-spoke (Master) | Peer-to-peer (Ezy Connect) |
|---|---|---|
| **Identity authority** | Centralized — Master owns all users | Distributed — each instance owns its users |
| **Trust topology** | Star: everyone trusts Master | Mesh: pairwise trust, no transitive trust |
| **Blast radius** | Master down/compromised = everything | One instance down = its own users only |
| **Onboarding a new instance** | Register as client at Master (central admin acts) | Pair with each partner it needs (bilateral acts) |
| **User experience — one login?** | Yes, true SSO: one account, all instances | Partial: one account per home instance + federated access tokens for peers |
| **Permission granularity** | Central roles pushed down | Per-pair grants: B decides exactly what A's users get |
| **Data sovereignty** | Weak — master registry sees everything | Strong — profiles materialize on peers only when shared (sync-on-share) |
| **Organizational fit** | Corporation with subsidiaries (real HQ authority) | Independent organizations collaborating |
| **Infra cost** | Master is critical infrastructure (HA needed) | No shared critical component except broker (and brokerless is viable) |
| **Decommissioning** | Master can never die without migration pain | Remove pairs one at a time; instance exits cleanly |
| **Aligns with maintainer advice** | Contradicts it ("deploy riêng mỗi tenant") | Matches it ("Site A gửi yêu cầu Connect tới Site B") |
| **Effort delta vs other model** | Saves the handshake protocol; costs central HA + provisioning sync | Costs handshake + per-pair permission model; saves central infrastructure entirely |

### Verdict: **peer-to-peer first, hub-and-spoke as the degenerate case**

**Recommendation: implement the Ezy Connect model (B).** Reasons:

1. **It matches the platform philosophy and the maintainers' explicit advice.**
   Anh Dũng's answer to multi-tenancy was per-tenant deploys; anh Đức's connect
   model is the natural complement — many sovereign instances, pairwise links.
   Fighting the platform's grain is how federation projects die.
2. **The actual use case is collaboration between organizations that are already
   deployed separately** — the user's stated need. These instances exist; nobody
   wants to re-home their users onto a master. Hub-and-spoke's first step is
   exactly that re-homing, which is why it's the wrong starting point.
3. **Peer-to-peer degrades gracefully.** Every added pair is independent value;
   there is no big-bang central component to build and harden before anything works.
4. **Hub-and-spoke is a special case of the mesh anyway.** If a corporate group
   later wants central administration, they can designate one instance as the
   "primary" and have every other instance pair with it with broad grants —
   the connect protocol carries that relationship fine. The reverse migration
   (spokes out of a hub) is far uglier.

**What hub-and-spoke still wins**: true single-login SSO UX (one password, one
account, instances are transparent), and centralized deprovisioning (fire someone
once, everywhere). If the organization is one corporation with subsidiaries — where
HQ employment IS the identity fact — hub-and-spoke is honest architecture and this
document's hub-mode analysis (§1, §6.1) covers it. For everyone else, connect pairs
with per-instance home accounts are the honest model — and Slack, whose Connect
product faced exactly this choice, chose the mesh.

**The analysis below therefore covers both models where they differ, and treats
everything else (meetings, chat transport, data models) as shared infrastructure
that works identically under either.**

---

## §0.5 The connect handshake — the protocol peer-to-peer adds

The handshake is the one protocol hub-and-spoke doesn't need. It is how two
sovereign instances establish a pair. Modeled on Slack Connect's invitation flow:

```
Admin@A                                  Admin@B
   │                                        │
   │ 1. A generates connect invitation:     │
   │    - random one-time token             │
   │    - A's instance descriptor:          │
   │      {instance_id, base_url,           │
   │       oidc_discovery_url, jwks_uri,    │
   │       protocol_version, pubkey}        │
   │    - requested permission scopes       │
   │      (e.g. directory-sharing,          │
   │       channel-sharing, chat)           │
   │    - expiry (e.g. 72h)                 │
   │                                        │
   │ 2. delivers URL to B out-of-band ─────►│
   │    (email/Zalo/QR — humans choose      │
   │     their channel; the protocol does   │
   │     not need a federation-wide         │
   │     discovery mechanism)               │
   │                                        │
   │                          3. Admin@B opens link,
   │                             reviews what A requests,
   │                             decides the GRANT:
   │                             - accept all / subset /
   │                               reject
   │                             - B's own requested
   │                               scopes for the reverse
   │                               direction
   │                                        │
   │                          4. B completes its half:
   │                             calls A's connect-accept
   │                             endpoint with:
   │                             - the one-time token
   │                             - B's instance descriptor
   │                             - B's granted scopes
   │                                        │
   │◄───────────────────────────────────────│
   │                                        │
   │ 5. A validates, persists the pair:     │
   │    both sides now hold:                │
   │    - peer descriptor + JWKS            │
   │    - granted scopes in each direction  │
   │      (asymmetric by design!)           │
   │    - pair status = ACTIVE              │
   │                                        │
   │ 6. both sides exchange initial JWKS    │
   │    fetch + health-check ping;          │
   │    key rotation handled by periodic    │
   │    JWKS re-fetch (same as OIDC)        │
```

**Design rules:**

1. **Grants are directional and asymmetric.** B may grant A "your users may join
   channels we share with you" while A grants B only "directory lookup". Never
   assume symmetry; model both directions separately.
2. **The one-time token bootstraps trust; after that, each instance authenticates
   peer-to-peer calls with its own signing key** (the peer verifies against the
   JWKS captured at handshake time, refreshed periodically).
3. **No transitive trust, ever.** A paired with B and B paired with C gives A and C
   nothing. If they need each other, they handshake. This is a feature: it prevents
   the accidental intra-net that made inter-org tools infamous.
4. **Revocation is unilateral and immediate.** Either side can suspend the pair;
   the other side learns on next contact (401 on peer calls) or via revocation
   notice. Suspension means: no new federated sessions, existing federated tokens
   fail validation (they're checked against pair status), shared channels freeze
   for the revoked side's members. Data already shared stays shared (you cannot
   un-send messages) — this must be in the UI copy when admins connect.
5. **Human trust bootstrap is out of band and that's correct.** The admins of two
   companies know each other already — the handshake formalizes an existing human
   relationship; it doesn't create one.

**Permission scopes — initial vocabulary** (extensible, versioned in the handshake):

| Scope | Meaning |
|---|---|
| `directory:lookup` | Peer may resolve user identities (name, avatar) for users it shares channels with |
| `channel:share` | Peer may be invited into channels homed on this instance |
| `channel:host-remote` | Peer's users may create channels homed here that include local members (rarely granted — powerful) |
| `chat:realtime` | Peer's users may open federated socket sessions |
| `meet:join` | Peer's users may join meetings on this instance with federated identity (not guest) |

**Hub-mode note:** in hub-and-spoke deployment, this handshake still exists but
collapses to a trivial case — the hub pre-approves all satellites with full scopes
through central admin action, effectively automating both halves. Nothing in the
protocol changes; only who initiates and how much humans review.

---

## §0.6 Verdict summary

| Layer | Verdict | Evidence |
|-------|---------|----------|
| **Federation model** | **Peer-to-peer connect pairs** — matches platform philosophy, actual use case, and degrades gracefully; hub-and-spoke covered as degenerate case | §0 |
| **Identity/SSO** | ✅ **Sound and implementable today** — every EzyLogin instance is ALREADY a full OIDC provider; peering means configuring mutual consumer trust, not building identity infrastructure | §1 |
| **Meeting** | ✅ **Sound** — shared media server is architecturally correct under either model; LiveKit/Jitsi are multi-tenant by design | §2 |
| **Chat** | ⚠️ **Partially sound** — broker-based events are the correct pattern, but requires significant custom development; simpler alternatives exist for Phase 1 | §3 |
| **User provisioning** | ❌ **The critical gap** — OIDC handles authentication but NOT user record creation or role assignment on the receiving instance; in peer-to-peer this is per-pair, which is actually simpler than hub-wide | §4 |

---

## §0.7 The reuse-first re-baseline — read before accepting any effort estimate in this document

**This section was added after the discovery documented in
[integration-surfaces.md](integration-surfaces.md): significant pieces of the
federation machinery this document originally specified as custom-build already
exist in the platform.** The original analysis remains correct about the *design*;
what changes is *how much code it takes*. This section re-baselines each layer.

### What already exists, verified against marketplace artifacts

| Federation need | What this doc originally said | What actually exists today |
|---|---|---|
| Instance-to-instance event transport | Custom plugin publishing to Kafka + consumers, or custom signed HTTP relay | **GraphQL plugin's system endpoints (outbound webhooks) + `/api/v1/system-event` (inbound whitelisted event bridge)** — the platform's documented microservices mechanism. Outbound: `graphql_webhooks` table rows carry `event_name`, `endpoint_url`, per-endpoint bearer token encrypted at rest; the relay POSTs event payloads to each active endpoint. Inbound: whitelisted event names routed to handlers. **Pairing them across two instances = a working event channel with zero custom code.** *(Corrected path: the inbound bridge is `/graphql/api/v1/system-event`, admin-lane-only — verified in [plugins/graphql.md](plugins/graphql.md); the unprefixed `/api/v1/system-event` is a mirrored-docs artifact.)* Limits: fire-and-forget delivery (no outbox/retry); whitelist management is manual; receiver-side handlers must exist |
| Thin logic glue (shadow-user creation, profile sync, lightweight reactions) | Java plugin code in the federation plugin | **Rhino-script event handlers authored via the GraphQL plugin** — stored as posts, hot-reloaded, callable with `getBean()` access to platform services. The receiving side of the event bridge can execute admin-authored scripts. For the *simple* federation reactions (create shadow record, update profile cache, log an audit row), script handlers may suffice — no compile/deploy cycle |
| Data access for debugging/ops | Custom admin screens in the federation plugin | **MCP server + `admin_graphql_data_fetching`** — read-only SELECT access with guardrails, plus schema discovery via `get_sql_scripts`. Federation state (fed_pairs, shadow users) becomes inspectable by operators and agents with zero tooling built |
| Message injection into channels | Custom federation channel write path | **ezychat's webhook ingress** `POST /ezychat/api/v1/webhooks/{id}/{token}/messages` — external systems post into channels today. For *async notification-style* cross-instance messaging (the Phase 1 simplification), this exists |
| Machine identity for peer API calls | Part of the custom federation plugin | **Admin access tokens as bearer credentials** — a system account per pair direction, tokens managed in ezylogin's first-class token management. Peer API calls can authenticate as system-account bearer calls against admin APIs |

### What genuinely remains custom (unchanged from the original analysis)

1. **The connect handshake protocol itself** — the invitation/grant/revoke state
   machine, per-pair scope model, fingerprint verification UX. No platform surface
   covers bilateral trust establishment. This is the irreducible core.
2. **Federated socket login** — validating peer-issued JWTs for realtime sessions
   requires the custom `SocketLoginController` extension regardless.
3. **Cross-instance channel semantics** — the home-instance single-copy model,
   federated membership representation in ezychat, `ChannelMemberInformationFetcher`
   implementation. Chat's hard parts remain hard.
4. **Durability where it matters** — the platform's webhook relay is
   fire-and-forget. Deprovisioning events (user deactivated → revoke federated
   access) are security-critical and **must not** ride a fire-and-forget channel
   without a compensating control. Either: pair the webhook push with a
   receiver-side periodic reconciliation pull (compare active-user lists per pair),
   or implement the outbox pattern for lifecycle events only. The lighter answer —
   periodic reconciliation pull using existing admin APIs — is newly viable
   because the admin APIs needed for it already exist.

### Revised effort distribution

Original estimate: identity/handshake 15%, meetings 10%, chat federation 75%,
total 3.5-5.5 months. The re-baseline does not change the *shape* — chat is still
the bulk — but it compresses the non-chat parts and derisks everything:

- **Phase 1 (handshake + federated identity) shrinks meaningfully.** The handshake
  state machine is small; the event transport it would have needed is now
  config-only; shadow-user creation logic can start as Rhino scripts and graduate
  to Java only if complexity demands. Realistic revision: **3-5 weeks → 2-4 weeks.**
- **A new Phase 1.5 becomes nearly free**: async cross-instance notifications
  ("you were mentioned in a channel on instance B") via system endpoints →
  system-event → script handler → ezychat webhook injection. This was previously
  buried inside the heavy Phase 3. It can now ship in week 2 as a genuinely useful
  intermediate capability.
- **Phase 3 chat federation is unchanged at 8-14 weeks** — the realtime/socket/
  channel-semantics core is untouched by all discovered surfaces.
- **Phase 0 verification gains items**: the `/graphql/api/v1/system-event`
  authentication question is **already answered** — it is admin-lane-only, anonymous
  → 401, non-whitelisted event → 403 ([plugins/graphql.md](plugins/graphql.md), verified
  2026-11-30). Still open: verify webhook relay behavior end-to-end on dev;
  verify whether script handlers can access the services shadow-provisioning needs.

**The honest meta-lesson** (why this section exists): the original analysis
under-weighted existing platform surfaces because the artifact-level facts were
not yet in the repo. The correct default posture for all future design work in
this repository is: *inventory what exists first, at the artifact level; design
custom work only for the gaps.*

---

## Layer 1: Identity — EzyLogin as both provider and consumer

### What EzyLogin already does (verified from docs)

EzyLogin is **not just an OAuth2 client** — it implements a complete OIDC Provider:

- **OIDC Discovery** at `.well-known/openid-configuration` — publishes authorization,
  token, userinfo, JWKS, introspection, revocation, PAR, and logout endpoints
- **RS256-signed JWT id_tokens** with `iss`, `sub`, `aud`, `iat`, `exp`, `nonce`, `sid` claims
- **JWKS endpoint** for key verification
- **Authorization Code Flow + Refresh Token + PAR + RP-initiated logout**
- **Client registration** — admin UI + REST API at `/api/v1/oauth20-client-ids`
- **Centralized SSO logout** — `id_token_hint` + `sid` revoke the whole session

**The consequence for peer-to-peer federation is significant**: every EzyPlatform
instance is *already* a full identity provider. Peer-to-peer federation does not
require deploying any central identity infrastructure — the capability is baked
into every instance. The federation problem is reduced to: **mutual trust
configuration + federated token validation + user provisioning**, none of which
need a hub.

### The peer-to-peer trust pattern — implementable today

Each side of a connect pair plays both roles:

```
Instance A                              Instance B
┌─────────────────────────┐            ┌─────────────────────────┐
│ EzyLogin                │            │ EzyLogin                │
│  ├─ OIDC Provider ──────┼────────────┼─► (B's users can be     │
│  │  (serves A's users,  │  tokens    │   authenticated by A    │
│  │   issues tokens that │  for B's   │   when visiting A —     │
│  │   B validates vs     │  users     │   B validates A-issued  │
│  │   A's JWKS)          │            │   tokens vs A's JWKS)   │
│  ├─ OAuth2 Consumer ◄───┼────────────┼── OIDC Provider         │
│  │  (validates B-issued │  tokens    │   (symmetric: B serves  │
│  │   tokens vs B's JWKS │  for A's   │   its users, A validates│
│  │   when B's users     │  users     │   when they visit B)    │
│  │   visit A)           │            │                         │
│  └─ Client registry     │            │  └─ Client registry     │
│    (B registered as     │            │    (A registered as     │
│     a client)           │            │     a client)           │
└─────────────────────────┘            └─────────────────────────┘
```

The consumer side works out of the box. EzyLogin's **"Other OAuth2.0 settings"**
admin screen configures any external OAuth2 provider — authorization endpoint, token
endpoint, client credentials, display name, icon. **No code needed** for the basic
redirect flow. What the federation plugin adds on top: JWKS-based token validation
for federated socket/API access, pair-aware permission enforcement, and the
provisioning hook (§4).

The official docs explicitly name the hub use case too: *"Công ty có các app như
Admin Portal, Billing Portal, Support Portal và muốn user đăng nhập một lần qua
EzyLogin"* — the same machinery serves both topologies; only the registration
pattern differs.

### Caveats discovered

1. **Generic provider config only asks for authorization + token endpoints** — no
   OIDC discovery, `id_token` verification, or userinfo mapping configuration.
   Whether the consumer validates `id_token` signatures via JWKS or just calls
   userinfo with the access token is undocumented — **must verify before relying on
   for security-sensitive federation**. For peer-to-peer federation, this matters
   less than it seems: the federation plugin can implement its own validation layer
   against the peer's JWKS (documented, standard RS256 verification) rather than
   relying on the generic-consumer internals.

2. **EzyLogin-as-provider is OAuth2.0+OIDC hybrid** — the userinfo endpoint
   (`/v1/oauth2/user`) requires `client_secret` even on userinfo calls, which is
   non-standard. A generic consumer must handle this. Between two Ezy instances
   this is symmetric and fine — both sides implement the same non-standard behavior.

3. **User provisioning is the real gap** — see §4.

### Hub-mode degenerate case

If the deployment is hub-and-spoke (§0), nothing above changes except topology:
satellites configure consumer trust toward the Master only, Master registers each
satellite as a client, and satellites do not peer with each other. The Master's
availability becomes critical infrastructure (see §6.5 failure matrix).

### Verdict: ✅ Sound

The identity layer is architecturally correct and implementable today under either
model. EzyLogin's built-in provider capability eliminates the need for Keycloak or
any separate identity platform — a significant simplification.

---

## Layer 2: Shared meeting cluster

### Analysis

LiveKit and Jitsi are both designed as multi-tenant media servers. A single LiveKit
or Jitsi cluster can serve multiple independent applications — each connecting with
its own API keys/tokens. The key question is: **can instance A create a meeting and
instance B's users join it?**

**The answer is yes, architecturally:**
- LiveKit generates access tokens per-room, per-participant. If instance A creates
  a room on the shared LiveKit server, instance B's users can join with tokens
  generated by either instance (as long as both use the same LiveKit API key/secret
  or the server is configured for multi-tenant access).
- The meeting plugin's provider SPI allows custom providers — a custom provider
  implementation could generate cross-instance join tokens.

**The simplest implementation:**
1. Deploy one LiveKit/Jitsi cluster for the group
2. Configure all Ezy instances to use the same media server endpoint
3. Instance A creates a meeting → gets the `/meeting/m/<code>` join link
4. Share the link with users on instance B (via email, chat, or API)
5. Users join through the link — the meeting plugin handles the media server interaction

**The harder problem is identity in the meeting** — when user from instance B joins
a meeting created on instance A, what identity do they appear as? If guests are
allowed, this is fine. If authenticated identity is required, you need the SSO layer
working first.

### Verdict: ✅ Sound

The shared media server approach is correct. The main complexity is not the media
server itself but the identity/access control layer around it.

---

## Layer 3: Cross-company chat & directory

### What exists

- **EzyChat webhooks** (since v0.3.5): *"let other tools and services post messages
  into a channel automatically"* — a ready-made ingress point for cross-instance
  message injection.
- **`ChannelMemberInformationFetcher` SPI** — external plugins can supply user
  information to EzyChat, designed for resolving identities that don't live in the
  local user table.
- **EzyMQ** — first-party Young Monkeys library supporting Kafka, RabbitMQ, ActiveMQ,
  MQTT. The EzyFox scale-up architecture explicitly uses Kafka for socket server
  message distribution.

### What doesn't exist

- **Events are strictly in-process** — the official docs state explicitly:
  *"Events are isolated per component (admin ≠ web ≠ socket). Events cannot be
  shared across servers."* No cross-instance event federation out of the box.
- **Socket push is local-only** — the server pushes to sessions it can route locally.
  Multi-node distribution requires external infrastructure even within one instance.

### The correct implementation pattern

```
Instance A                          Message Broker                    Instance B
┌──────────────┐              ┌──────────────────┐              ┌──────────────┐
│ User sends   │              │ Kafka/RabbitMQ   │              │ Consumer     │
│ message to   │──publish──►  │ topic:           │──consume──►  │ plugin       │
│ cross-org    │              │ cross-org-chat   │              │              │
│ channel      │              │                  │              │ → validate   │
│              │              │                  │              │ → store msg  │
│              │              │                  │              │ → push via   │
│              │              │                  │              │   local      │
│              │              │                  │              │   socket     │
└──────────────┘              └──────────────────┘              └──────────────┘
```

### Verdict: ⚠️ Partially sound — correct pattern but heavy lift

The broker-based approach is architecturally correct (it's how Slack Connect and
Microsoft Teams federation work internally). But it requires:

1. **Custom plugin on each instance** to publish/consume cross-instance messages
2. **Message broker infrastructure** (Kafka/RabbitMQ cluster)
3. **User identity resolution** across instances (mapped via SSO)
4. **Presence/typing indicators** — extremely complex cross-instance
5. **Message ordering guarantees** — partial ordering per channel

**Critical design lesson from Slack Connect** (slack.engineering, 2019):
Slack explicitly evaluated and **rejected** the duplicate-data-both-sides model.
The naive version of the proposal — "Ezy A fires an event to Ezy B to **store**
and push socket" — implies store-and-forward duplication. Slack chose instead:
**one copy of the shared channel, homed on the originating workspace; the other
side routes reads/writes to it.** Reasons: write consistency, no divergent
histories, no unread-count sync nightmares.

For EzyPlatform federation the correct design is:
- A cross-company channel has a **home instance** (where it was created)
- All messages, history, pins, files live there — single source of truth
- Members from other instances are **federated members** — their home instance
  holds a reference (channel id, home instance URL, membership state)
- Real-time delivery via **federated socket login** (client connects to the
  foreign instance's socket using a JWT issued by their own home instance,
  verified by the channel-home instance against the home's JWKS captured at
  handshake time) — the `SocketLoginController` is documented as extensible
- **Kafka relay as fallback** for instances where direct connections are
  undesirable, and for lifecycle/directory events regardless

**Simpler Phase 1 alternative**: use EzyChat webhooks for asynchronous notification
delivery, plus per-pair directory lookup. Real-time cross-instance chat is a
Phase 3+ feature.

---

## Layer 4: The critical gap — user provisioning

### The problem

OIDC solves *authentication* — proving who the user is. It does **not** solve:
- Creating a **local user record** on the receiving instance's database
- Assigning **roles/permissions** on the receiving instance
- Keeping user data **in sync** across the pair

EzyPlatform's authorization (roles, permissions, feature flags) is keyed to **local
user/admin rows** in each instance's own MySQL database. When `john@companyA.com` —
whose home is Instance A — first accesses Instance B through the pair, B needs:
1. A local user record (or shadow record) for John on B
2. A decision about what John may do on B (scoped by the pair's grants, not by
   anything A says — **authorization is always the receiver's sovereign decision**)
3. Refreshed profile info (name, avatar) when it changes at home

**Important nuance the peer-to-peer model improves**: in hub-and-spoke, provisioning
is hub-wide — every user exists (or fails to exist) everywhere, and keeping the
mesh consistent is heavy. In peer-to-peer, provisioning is **lazy and scoped**: a
federated user materializes on B only when they first interact with B through the
pair, and the sync-on-share rule (§6.6) means B never learns about A's users it
has no relationship with. The hard enterprise problem shrinks to a manageable
per-pair one.

### What doesn't exist

- **No SCIM provisioning** — EzyLogin does not implement SCIM
- **No documented JIT (just-in-time) provisioning** — whether EzyLogin auto-creates
  a local user on first external-OAuth2 login is **undocumented and must be verified**
- **No role/group mapping** from token claims to local roles — nor should there be,
  in the peer model: role decisions belong to the receiver, informed by the pair's
  grants, not by claims the sender asserts

### Recommended approaches (in order of complexity)

**Option A: Shadow records on first federated contact (peer model default — recommended)**
- No pre-provisioning at all. When a federated user first joins a shared channel
  or opens a peer instance through the pair, the federation plugin creates a
  **shadow user record**: enough identity to render (name, avatar, home-instance
  reference) without a full local account or local credentials.
- The shadow cannot log in locally, owns no local resources, and is permissioned
  purely through the pair's granted scopes.
- This is exactly how Slack Connect represents external members — and it sidesteps
  the entire "sync two full account databases" nightmare.

**Option B: JIT full provisioning (when federated users need to be first-class local users)**
- Check whether EzyLogin auto-creates a local user on first external-OAuth2 login
  (it does have registration flows for Google/Facebook social login, suggesting some
  auto-provisioning path exists) **[VERIFY]**
- If yes: customize the provisioning handler to tag federation metadata (home
  instance, pair id, federation key) and apply the pair's default role template
- If no: implement a custom event handler that creates the local user record on
  first federated authentication
- Right choice when the partner organization's people genuinely work *inside* your
  instance day-to-day (embedded teams), wrong choice for occasional collaboration

**Option C: Manual pre-provisioning (acceptable for small-scale Phase 1)**
- Admin on the receiving instance creates accounts manually for the partner's users
- Works for a handful of cross-org users; collapses beyond ~20-30 accounts per pair

**Option D: Hub-mode SCIM-like sync (hub-and-spoke deployments only)**
- If running the hub model: custom plugin on each satellite polling the Master's
  user API, creating/updating/deactivating local records, mapping group membership
  to local roles
- This is the enterprise-correct answer for corporate groups and the most work —
  one more reason the peer model wins for independent organizations

---

## Recommended architecture

```
   Instance A (sovereign)                Instance B (sovereign)
  ┌───────────────────────────┐          ┌───────────────────────────┐
  │ EzyLogin (OIDC provider   │          │ EzyLogin (OIDC provider   │
  │  + consumer)              │          │  + consumer)              │
  │ Federation plugin:        │◄──pair──►│ Federation plugin:        │
  │  ├─ connect handshake     │  AB      │  ├─ connect handshake     │
  │  ├─ peer JWKS cache       │          │  ├─ peer JWKS cache       │
  │  ├─ shadow users          │          │  ├─ shadow users          │
  │  ├─ fed socket login      │          │  ├─ fed socket login      │
  │  └─ outbox/inbox          │          │  └─ outbox/inbox          │
  │ Own DB, own users,        │          │ Own DB, own users,        │
  │ own plugins, own keys     │          │ own plugins, own keys     │
  └─────────────┬─────────────┘          └─────────────┬─────────────┘
                │                                      │
                │      connect pair AC                 │  connect pair BC
                │          ┌────────────────┐          │  (independent of AB —
                └─────────►│  Instance C    │◄─────────┘   no transitive trust)
                           │  (sovereign)   │
                           └────────────────┘

   Optional shared services (deployed per-pair or per-group as needed):
   ┌──────────────────────────────────────────────────┐
   │  ├─ Media server (LiveKit/Jitsi cluster)         │
   │  │   multi-tenant by design; per-instance keys   │
   │  ├─ Message broker (Kafka/RabbitMQ)              │
   │  │   lifecycle + relay transport, Phase 3+       │
   │  └─ (no central identity service — none needed)  │
   └──────────────────────────────────────────────────┘

   Hub-mode degenerate case: designate one instance "primary";
   every other instance pairs with it with broad scopes.
   Same plugin, same protocol, different topology.
```

## Implementation roadmap

Total realistic estimate: **3.5–5.5 months** for a team of 1–2 Java developers
familiar with EzyPlatform plugin development. Effort distribution:
**identity/handshake 15%, meetings 10%, chat federation 75%.**
(The handshake + per-pair permission model is new work that hub-and-spoke wouldn't
need; in exchange, all central-infrastructure work — master HA, hub-wide
provisioning sync — disappears.)

### Phase 0 — Verification spikes (1–2 weeks, do this FIRST)
- Verify: does generic-OAuth2 login on a consumer instance auto-create local users?
- Verify: what userinfo/claims mapping exists? Is `id_token` verified?
- Verify: can one client registration on instance A serve as "the peer client" for
  B, and what does `sub` look like? (**Critical**: EzyLogin's `sub` is per
  client-user relation — the same user has DIFFERENT subs under different client
  registrations. Either dedicate one client registration per pair or use email as
  the federation key — see §6.1.)
- Verify: exact provider config on Meeting plugin for external LiveKit with per-instance keys
- Verify: `SocketLoginController` extension point — confirm a custom subclass can
  be injected and what the session object exposes
- **Deliverable**: two test instances authenticating each other's users through
  manually configured consumer trust

### Phase 1 — Connect handshake + federated identity (3–5 weeks)
- Federation plugin skeleton on both instances: `fed_pairs`, `fed_users`,
  handshake endpoints (request/accept/revoke), peer JWKS cache with rotation
- Invitation-link UI for admins (generate, review scopes, grant)
- Shadow-user provisioning on first federated contact (Option A in §4)
- Federated API token validation middleware (validate peer-issued JWTs vs cached JWKS)
- **Deliverable**: two instances paired; a user from A can be resolved and
  displayed on B with correct identity; revocation works

### Phase 2 — Shared meeting cluster (1–2 weeks, parallel with Phase 1)
- LiveKit cluster deployment, per-instance API key pairs, provider config on each instance
- **Deliverable**: cross-instance meetings via invitation + federated-identity join
- **Note**: cross-company meetings already work TODAY via one-time invitation links
  and guest access — this phase makes them first-class

### Phase 3 — Chat federation (8–14 weeks; the bulk of the project)
- Federated member type + `ChannelMemberInformationFetcher` implementation resolving
  shadow users (2–3 weeks)
- Federated socket login controller — validates home-instance JWTs against cached
  peer JWKS (2–3 weeks)
- Cross-instance channel model: home-instance channels, remote membership,
  invitation flow, admin UI (3–4 weeks)
- Kafka outbox/relay for lifecycle events + optional message relay (2–3 weeks)
- Hardening: idempotency, retry, ordering, audit (ongoing)
- **Deliverable**: cross-instance channels with realtime chat, correct per Slack's
  single-copy model

### Phase 4 — Polish & presence (2–4 weeks)
- Approximate presence ("active today"), read-receipt semantics across pairs,
  retention-policy reconciliation per pair

Dependencies: Phase 1 before 3 (chat federation needs federated identity).
Phase 2 independent. Kafka infrastructure before Phase 3 relay work.

## Risks and alternatives

| Risk | Impact | Mitigation |
|------|--------|------------|
| JIT provisioning doesn't exist | Federated users can't get local records automatically | Shadow-record design (Option A) mostly sidesteps this; verify anyway |
| EzyLogin OIDC non-standard userinfo | Cross-instance userinfo calls need client_secret handling | Documented behavior; federation plugin implements it deliberately rather than relying on generic consumer config |
| Handshake bootstrap phishing | A malicious instance tricks an admin into pairing | Out-of-band verification ritual (compare instance fingerprints over a call/Zalo); UI must show peer fingerprint prominently |
| Meeting identity mismatch | Users appear anonymous in cross-instance meetings | Accept for Phase 1 (guest access); integrate federated identity in Phase 2 |
| Message broker operational complexity | Additional infrastructure to manage | Start brokerless (direct peer-to-peer API calls + webhooks); add broker only when message relay volume justifies it |
| Profile divergence across pairs | Stale names/avatars on peers | Lazy refresh on contact + periodic re-fetch for active federated users; divergence is cosmetic, not security-relevant |
| Pair-key compromise | Attacker impersonates the peer instance | Per-pair keys mean blast radius is one pair; revocation is unilateral; JWKS rotation on a schedule |

### Alternative: Keycloak as external identity infrastructure

If EzyLogin's OIDC implementation proves too non-standard or limited in the spikes:
- Deploy Keycloak as a **neutral** identity provider both sides trust (works for
  either topology — it's an external hub for identity only, not for data)
- Configure each Ezy instance as a generic OAuth2 consumer pointing to Keycloak
- Cost: additional infrastructure + learning curve, and users now have Keycloak
  accounts disconnected from any instance's home
- Benefit: battle-tested OIDC implementation, SCIM support, better documentation

**Recommendation**: try instance-native federation first. It's simpler, everything
needed is already deployed, and the peer model matches how the organizations
actually relate. Fall back to Keycloak only if verification reveals blocking issues.

---

# §6. Implementation deep-dive — the specifics you need before building

This section is the engineering reference: exact flows, exact data models, exact
failure modes. Everything here is derived from EzyLogin/EzyChat documented behavior
plus the industry patterns analyzed in §3 — where behavior is unverified, it is
marked **[VERIFY]**.

## 6.1 Sequence diagram — first federated access across a connect pair

Setup: instances A and B have completed the connect handshake (§0.5). User
`lan@companyA.com` — whose home is Instance A — needs to interact with Instance B
(e.g. she was invited into a channel homed on B, or needs to open B's shared
workspace). Her first federated access:

```
Lan's browser        Instance B (receiving side)         Instance A (home IdP)
    │                        │                                  │
    │  click shared-channel invitation link                     │
    │  (points to B, carries channel ref + inviter context)     │
    │───────────────────────>│                                  │
    │                        │──┐                               │
    │                        │  │ no local session;             │
    │                        │  │ invitation valid;             │
    │                        │  │ pair AB active with           │
    │                        │  │ scope channel:share           │
    │                        │<─┘                               │
    │  302 to A's /oauth2/auth?                                 │
    │    client_id=<pair-AB-client-on-A>                        │
    │    &redirect_uri=<B's fed callback>                       │
    │    &scope=openid&state=...                                │
    │<───────────────────────│                                  │
    │                        │                                  │
    │  GET /oauth2/auth?...  │                                  │
    │─────────────────────────────────────────────────────────>│
    │  (Lan logs in at her HOME instance — she has an          │
    │   account here already, possibly an active session)      │
    │  302 redirect back to B with ?code=AUTH_CODE             │
    │<─────────────────────────────────────────────────────────│
    │                        │                                  │
    │  GET /fed/oauth2/callback?code=...&state=...              │
    │───────────────────────>│                                  │
    │                        │  POST /v1/oauth2/token           │
    │                        │  (code, pair client_secret)      │
    │                        │─────────────────────────────────>│
    │                        │  access_token + id_token         │
    │                        │  (RS256, iss=A, aud=pair-client) │
    │                        │<─────────────────────────────────│
    │                        │                                  │
    │                        │──┐                               │
    │                        │  │ B validates:                 │
    │                        │  │ 1. id_token signature vs     │
    │                        │  │    cached JWKS of A          │
    │                        │  │ 2. iss == A's registered     │
    │                        │  │    issuer in fed_pairs       │
    │                        │  │ 3. aud == the pair client    │
    │                        │  │ 4. pair status still ACTIVE  │
    │                        │<─┘                               │
    │                        │                                  │
    │                        │  (optional) GET /v1/oauth2/user  │
    │                        │  Bearer access_token +           │
    │                        │  client_secret [non-standard!]   │
    │                        │─────────────────────────────────>│
    │                        │  {sub, email, name, avatar...}   │
    │                        │<─────────────────────────────────│
    │                        │                                  │
    │                        │──┐                               │
    │                        │  │ PROVISIONING BRANCH:         │
    │                        │  │ fed_users lookup by          │
    │                        │  │ (home_instance=A, email)     │
    │                        │<─┘                               │
    │                        │                                  │
    │             ┌──────────┴──────────┐                      │
    │             │ EXISTS (returning)  │ NEW (first contact)  │
    │             │ → refresh profile   │ → create SHADOW      │
    │             │   fields if stale   │   record: no local   │
    │             │ → session scoped to │   password, no local │
    │             │   pair grants       │   roles; identity    │
    │             │                     │   renderable, perms  │
    │             │                     │   purely from pair   │
    │             │                     │   scopes + channel   │
    │             │                     │   membership         │
    │             └─────────────────────┘                      │
    │  federated session cookie                                │
    │<───────────────────────│                                  │
```

**Design decisions this diagram exposes:**

1. **The user authenticates at HOME, not at a hub.** In peer-to-peer there is no
   master login — Lan proves herself to her own instance A, and B trusts the proof
   because of the pair. This is exactly how Slack Connect external members
   authenticate, and it means: no new passwords, no central account creation, and
   B never sees Lan's credentials.
2. **The federation key problem**: EzyLogin's `sub` is scoped per user-client
   relation. Within one pair this is fine — A registers exactly ONE client for the
   pair with B, so `sub` is stable for Lan within the AB relationship. Across pairs
   it diverges (her sub under A's client-for-B differs from her sub under A's
   client-for-C), but **nothing needs cross-pair correlation** — pairs are
   independent by design. Practical key hierarchy:
   - Primary key within a pair: `(home_instance, email)` — human-readable, stable enough
   - Stored as metadata: the pair-scoped `sub` for token validation
   - Email-change handling: see failure matrix (§6.5)
3. **First-contact provisioning is lazy and minimal** — the shadow record. If full
   local accounts are needed instead (Option B in §4), this is where a JIT hook
   creates them; whether EzyLogin's generic external-OAuth2 flow auto-registers
   users determines if that hook is 50 lines or 500 **[VERIFY]**. But note the
   shadow path doesn't depend on that verification at all — one more reason it's
   the recommended default.
4. **No "workspace switcher" is needed in the peer model** — instead, each shared
   channel/resource carries its home instance's URL, and the client follows links
   across instances transparently, acquiring federated sessions as needed. The UX
   primitive is the *cross-instance link that just works*, not a workspace menu.
   (Hub-mode note: in hub-and-spoke the classic workspace switcher IS trivial
   because the user is always logged in at the master — one of the few genuine UX
   wins of the hub.)

**Hub-mode variant of this diagram**: replace Instance A with the group Master —
the flow is identical, except every satellite's pair client lives on the same IdP,
and Lan's home IS the master rather than a peer. All validation steps unchanged.

## 6.2 Sequence diagram — cross-company channel message delivery (the correct, Slack-style design)

Channel `#abc-project` is **homed on Instance A**. Members: users on A (local) and
users on B (federated). User Bob@B sends a message:

```
Bob@B browser      Instance B            Instance A (channel home)     Kafka
    │                  │                       │                        │
    │──┐ OPTION 1: Direct-to-home (preferred)                           │
    │  │ Bob's client connects directly to Instance A's socket          │
    │  │ using a JWT issued by B (his home instance)                    │
    │  │                                                               │
    │  POST msg ──────────────────────────────>│                        │
    │  (via A's socket/REST, authenticated     │                        │
    │   by federated login controller —        │                        │
    │   validates B-issued JWT vs cached JWKS  │                        │
    │   of B + pair AB status + channel        │                        │
    │   membership)                          │                        │
    │                  │                       │──┐                     │
    │                  │                       │  │ store in A's DB     │
    │                  │                       │  │ (single source of   │
    │                  │                       │  │  truth)             │
    │                  │                       │<─┘                     │
    │                  │                       │                        │
    │                  │                       │── publish event ──────>│
    │                  │                       │   topic: channel-abc   │
    │                  │                       │   {type:msg.created,   │
    │                  │                       │    channel, msg,       │
    │                  │                       │    author, ts}         │
    │                  │                       │                        │
    │  push via A's socket (Bob connected)      │                        │
    │<─────────────────────────────────────────│                        │
    │                  │                       │                        │
    │                  │<──────────────────────────── consume ──────────│
    │                  │  (B consumes for its   │                        │
    │                  │   locally-connected    │                        │
    │                  │   users who are NOT    │                        │
    │                  │   directly connected   │                        │
    │                  │   to A)                │                        │
    │                  │── push to local socket users                    │
    │                  │   (WITHOUT re-storing as canonical copy —       │
    │                  │    at most a cache)    │                        │
```

**Why this shape:**
- **Single source of truth** — messages exist canonically only on A. Slack learned
  this the hard way: duplicated storage → divergent edit/delete states, unread-count
  drift, retention conflicts.
- **Two delivery paths, one semantic**: direct-to-home connection (low latency, no
  relay) for clients that can hold a second socket; broker relay for everything else
  (offline sync, notification fanout, lifecycle events).
- **Kafka partitioning by channel id** preserves per-channel ordering — the only
  ordering guarantee chat actually needs.

**The federated socket login controller** is the pivotal custom component:

```
Standard SocketLoginController (per docs, extensible):
  validates instance-local access token
  
FederatedSocketLoginController extends it:
  1. If token is instance-local → delegate to parent
  2. Else if token is a federated JWT (iss claim matches a registered peer):
     a. look up the pair by issuer; reject if pair status != ACTIVE
     b. verify RS256 signature against the ISSUING PEER's cached JWKS
        (re-fetch on unknown kid — key rotation tolerance)
     c. check aud == the pair-scoped client id, exp/iat sane
     d. extract email + pair-scoped sub
     e. resolve or create the federated member shadow record (lazy provisioning)
     f. issue socket session scoped to: the channels shared with this member
        and nothing else — the session object must carry federation scope,
        not instance-wide identity
```

## 6.3 The federation plugin — data model

The plugin that must be built (web + socket + admin lanes) on each instance:

**Table `fed_pairs`** — the connect-pair registry (the handshake's output):
```
id, pair_code (uuid), peer_base_url, peer_issuer,
peer_jwks_uri, peer_jwks_cache_json, peer_jwks_fetched_at,
peer_client_id, peer_client_secret_enc (the client WE use to call THEM),
our_client_id_on_peer (the client THEY use to call US),
granted_scopes_json (what WE grant them — we enforce),
received_scopes_json (what THEY grant us — they enforce),
status (PENDING | ACTIVE | SUSPENDED | REVOKED),
handshake_token_hash, handshake_expires_at,
peer_fingerprint (displayed in admin UI for out-of-band verification),
created_at, activated_at, revoked_at
UNIQUE(peer_issuer)
```

**Table `fed_users`** — federated identity mapping (shadow records):
```
id, pair_id, home_instance_url,
federation_key (email — unique within the pair),
pair_scoped_sub (the sub the home IdP issues for this pair's client),
display_name, avatar_url,
local_user_id (nullable — set only if upgraded to full local account, Option B),
status (ACTIVE | DEACTIVATED),
is_shadow (1 for shadow-only identities, 0 if full local link),
profile_synced_at, created_at, updated_at
UNIQUE(pair_id, federation_key), UNIQUE(pair_id, pair_scoped_sub)
```

**Table `fed_channels`** — cross-instance channel registry:
```
id, channel_uuid (globally unique),
home_instance_url (null if homed HERE — local_channel_id set instead),
local_channel_id (null if homed on the peer),
pair_id (which pair this channel crosses),
name, type, status, created_by_fed_user_id, created_at
UNIQUE(channel_uuid)
```

**Table `fed_channel_members`** — membership across instances:
```
id, channel_id, fed_user_id, role, joined_at,
notify_level, last_read_message_id (for cross-instance unread),
UNIQUE(channel_id, fed_user_id)
```

**Table `fed_outbox`** — reliable event publication (the outbox pattern):
```
id, event_type, aggregate_type, aggregate_id,
payload_json, target_topic, status (PENDING | PUBLISHED | FAILED),
attempts, next_retry_at, created_at, published_at
```
A background processor (checkpointed AdminDataAppender — the platform's standard)
scans PENDING rows and publishes to Kafka. This is mandatory: in-process events are
not durable (platform constraint), and EzyChat's own architecture doc warns about
exactly-once delivery — the outbox is the only honest answer.

**Table `fed_inbox`** — idempotent event consumption:
```
id, event_id (globally unique, assigned at publication),
event_type, payload_hash, consumed_at
UNIQUE(event_id)  ← duplicate delivery is silently ignored
```

## 6.4 Kafka topic schema

```
fed.pair.<pair-code>.lifecycle    — pair-scoped lifecycle events
  keyed by: federation_key
  events: user.deactivated, user.profile.updated, pair.suspended, pair.revoked
  note: ONE TOPIC PER PAIR — blast radius isolation; a peer only ever
        sees events about users shared within that pair

fed.pair.<pair-code>.channel.<channel-uuid>  — one topic per shared channel
  keyed by: message_id (or channel_uuid for partition pinning)
  events: message.created, message.updated, message.deleted,
          reaction.added/removed, typing.started (ephemeral, short retention),
          member.joined/left
  retention: 7 days for message events; typing topics: 1 hour

fed.pair.<pair-code>.inbox.<instance-code>  — per-instance notification fanout
  events: mention.created, channel.invited, channel.added
```

Note the topic namespacing change from hub-mode thinking: **everything is scoped
per pair**, because peers must never receive data about relationships they are not
part of. A group-wide `fed.directory.sync` topic contradicts sync-on-share and is
deliberately absent.

Event envelope (all topics):
```json
{
  "eventId": "uuid-v4",
  "eventType": "message.created",
  "occurredAt": "2026-11-30T10:15:00Z",
  "originInstance": "https://a.company.com",
  "pairCode": "uuid-of-pair",
  "schemaVersion": 1,
  "payload": { "...type-specific..." }
}
```
`schemaVersion` is mandatory from day one — version skew across independently
deployed instances is a certainty, not a risk. Peers upgrade on their own schedules;
that is the defining constraint of peer-to-peer federation.

## 6.5 Failure-mode matrix

| Failure | Effect if unhandled | Required handling |
|---|---|---|
| Peer instance A down | A's users can't authenticate new federated sessions anywhere; channels homed on A are unreachable for everyone; **other pairs and other instances unaffected** — this is the mesh's payoff | Existing federated sessions on B survive until token expiry; B's UI marks A-homed channels unavailable; automatic recovery when A returns |
| Kafka down | Cross-instance relay delivery stops; local chat unaffected | Outbox rows accumulate as PENDING; publisher retries with backoff; consumers resume from last committed offset. No data loss — this is why the outbox exists. Direct-to-home socket path unaffected |
| Duplicate event delivery | Without idempotency: duplicated notifications, double-processed membership changes | `fed_inbox` unique constraint on eventId — second insert fails silently |
| Peer JWKS rotation | Old cached keys reject valid tokens → federated users suddenly fail auth | JWKS cache with short TTL (minutes) + retry-fetch on unknown `kid`; alarm if re-fetch fails persistently (pair may be broken) |
| User's email changed at home | federation_key mismatch → orphan shadow accounts | `pair_scoped_sub` is the stable fallback key — tokens still validate; profile-refresh events carry both keys; re-keying workflow updates federation_key |
| Clock skew between instances | Message timestamps appear out of order | Kafka timestamps for ordering within channel; display timestamps informational only |
| Split brain after network partition | Instances diverge in membership state | Channel-home instance is authoritative; on reconnect, full state resync (not event replay) for membership |
| User deactivated at home | Shadow sessions elsewhere retain access until token expiry | Deactivation is a pair-scoped lifecycle event (must-be-delivered: hence outbox); receivers invalidate federated sessions on consume; short token TTL bounds the worst case |
| Pair revoked while channels active | Orphaned shared channels, confused users | Revocation freezes channels for the revoked side's members; data stays with the home instance; UI must communicate this state honestly |
| Malicious peer sends forged events | Injected messages, fake membership changes | Consumers validate `originInstance` + `pairCode` against topic ACL expectations; Kafka ACLs enforce one principal per pair (§6.6) |

**Hub-mode additional rows** (only if running hub-and-spoke): Master IdP down = no
new logins ANYWHERE (the systemic risk the mesh avoids) — requires standby replica,
automated failover, and mandatory health monitoring from day one.

## 6.6 Security analysis

**What the design protects:**
- Instance isolation remains cryptographically hard — each instance keeps its own
  secret key, own DB, own access tokens. Federation adds *bridges*, never shares
  the keys themselves.
- Master JWT verification is standard RS256/audience validation — no shared secrets
  between instances for identity.

**What the design exposes (and the required mitigation):**

1. **Per-pair client credentials**: each pair has its own client registration on
   each side. A leaked pair secret compromises exactly one direction of one pair —
   nothing else. This is a structural advantage over hub-and-spoke's shared-master-client
   pattern; protect the `peer_client_secret_enc` column with encryption at rest
   regardless.
2. **Broker access control**: any instance that can publish to `fed.pair.*` topics
   could forge events. Mitigation: Kafka ACLs per pair principal (each pair
   authenticates with its own credentials; each side publishes only to topics of
   channels it hosts + its own lifecycle stream), and consumers must validate
   `originInstance` + `pairCode` against ACL expectations. **Brokerless alternative**:
   for low-volume federation, skip Kafka entirely — direct peer-to-peer HTTPS event
   POSTs signed with the pair key, same outbox/inbox durability pattern. This removes
   the broker as shared infrastructure AND as a shared attack surface.
3. **Replay of captured federated JWTs**: JWTs are bearer tokens. Mitigation: short TTL
   (minutes), TLS everywhere (non-negotiable), audience restriction to the pair client.
4. **Directory data leakage**: syncing full rosters to peers violates inter-company
   privacy in most relationships. Mitigation: sync-on-share only — a federated user's
   profile materializes on B only when they join a channel shared with B, and pair-scoped
   topics mean peers never learn about users outside their pair. A revoked pair stops
   all future sync; already-shared data remains (communicate this in the connect UI).
5. **Handshake phishing**: a malicious instance tricks an admin into pairing. Mitigation:
   the `peer_fingerprint` displayed prominently in the admin UI, compared out-of-band
   (phone call, Zalo message) before activation — the same ritual as Signal's safety
   numbers. Enterprise-culture resistance to this ritual is the real risk; make it
   one click and 30 seconds.
6. **E2EE is explicitly out of scope** for federated channels in this design —
   cross-instance key verification is an unsolved-hard problem (matrix.org scale).
   Product must surface this honestly in UI: federated channels are
   transport-encrypted but server-readable. (EzyChat's local E2EE since v0.3.6 does
   not extend across instances without solving cross-instance key verification.)

## 6.7 What NOT to build — and why

1. **Do not build a master/hub instance by default** — unless the organization is a
   genuine corporation-with-subsidiaries, the hub is the wrong shape: it contradicts
   the maintainers' own architectural advice, creates systemic blast radius, and its
   first step (re-homing everyone's users) is the most expensive one. The mesh
   degrades to a hub naturally when one instance pairs with everyone with broad
   grants — keep that as a topology choice, not an architecture requirement.
2. **Do not build full-directory sync** — privacy violation by design in most
   inter-company relationships; Slack and Microsoft both scope visibility to shared
   spaces. Sync-on-share only.
3. **Do not build transitive trust** — A-B paired and B-C paired must never give A-C
   anything. Transitivity is how inter-org tools accidentally become intra-nets.
4. **Do not build message duplication into member instances** — divergent state,
   unread-count drift, retention conflicts. Cache at most; canonical copy stays home.
5. **Do not federate authorization** — roles and permissions stay local per instance,
   always. Federation carries identity plus the pair's granted scopes, never authority
   over the receiver's resources. The receiver decides.
6. **Do not build cross-instance presence in Phase 1** — approximate ("active today")
   at most. Real presence requires edge-cache infrastructure (Slack's Flannel) that
   is disproportionate here.
7. **Do not use MQTT/Mosquitto for federation events** — EzyMQ supports it but MQTT
   is the wrong durability model for this. Kafka first, RabbitMQ acceptable, or
   brokerless signed HTTPS POSTs for low volume.
8. **Do not skip the outbox** even in Phase 1 minimal mode — delivery without durable
   outbox + retry means lost lifecycle events, which means deactivated users retaining
   access on peer instances. That specific failure is a security incident, not a bug.
9. **Do not build multi-tenant instead** — the maintainers considered and set aside
   the multi-tenant path for good reasons (auth/phân quyền/file/caching/session all
   need reworking; per-tenant deploys are cheap). Federation of sovereign instances
   is the platform-philosophy-aligned answer to the same underlying need.
