# Feature matrix — "can the platform do X?" lookup table

> **Track B — evidence / mechanism / gap.** Verified truth: answers "what does the platform actually do, verifiably?" For how-to/operating guidance, see the Track A docs in the [docs index](README.md#the-two-research-tracks).

Machine-readable capability index for consulting. Rows are capabilities; columns tell you which plugin provides it, whether it's dev-verified, how complete it is, and where the details live.

> **Foundation first — read this before relying on the matrix.** The authoritative starting point for
> "what exists to reuse" is the maintainer's own reuse ladder:
> [`../skills/upstream/ezy-develop/references/plugins.md`](../skills/upstream/ezy-develop/references/plugins.md)
> (business-need → plugin → tables-to-reuse, plus the core tables/services like `ezy_settings`,
> `ezy_data_mappings`, `ezy_medias`). That is Young Monkeys' canonical answer to "is there already a
> plugin/table for this". **This matrix does not replace it — it is the evidence-verified completeness
> layer on top.** The maintainer's table says *what to reach for*; this matrix says *whether it actually
> works, how completely, and with what caveats* — verified with the status discipline below. Start from
> the maintainer's reuse ladder, then use this matrix to check verified depth before you commit to
> reusing or building. See [AGENTS.md](../AGENTS.md) "leverage before research".

**How to read:**
- **Status** — the verification level of the *capability claim*, per the verification-playbook honesty discipline: `✅ dev-verified` · `🫙 artifact+` (strong artifact evidence plus partial runtime evidence) · `🫙 artifact` (bytecode/class evidence only) · `❌ absent` · `❓ unknown` (in [open-questions](open-questions.md)). **`✅` cells always carry a qualifier** — read it: `✅ live-probed` means observed running end-to-end on the sandbox, but `✅ routes` means only route-registration evidence and `✅ schema` means only schema evidence (neither is observed behavior). The qualifier is the honest signal.
- **Completeness** — `full` (production-ready as-is) / `partial` (meaningful pieces missing or requiring caveated setup) / `config` (capability is configuration of existing machinery, not code) / `build` (requires custom development)
- This matrix reflects the **verified** state as of 2026-11-30 across 24+ deep-dived plugins. Rows for plugins not yet deep-dived are marked accordingly. When a deep-dive updates, this matrix must update in the same commit.

---

## Identity and access

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| User registration + login | ezylogin | ✅ live-tested | full | [ezylogin](plugins/ezylogin.md) |
| Email activation flow | ezylogin | ✅ live-tested | full | [ezylogin](plugins/ezylogin.md) |
| **2FA — email code + authenticator app (TOTP), both users AND admins** | ezylogin | ⚠️ partial | user TOTP end-to-end positive, but pre-existing tokens remain valid after enablement; email/admin lanes not fully replayed | [ezylogin](plugins/ezylogin.md) |
| Password recovery | ezylogin | ⚠️ partial | flow works and reset invalidates old token, but reset token is plaintext/no-expiry in ezylogin meta model | [ezylogin](plugins/ezylogin.md) |
| Access token lifecycle (renew/revoke) | ezylogin | ⚠️ partial | renewal extends/reuses rather than rotates; deletion invalidates tokens but can diverge from session rows; scope model partly undocumented | [ezylogin](plugins/ezylogin.md) |
| Session inventory/token lifecycle | ezylogin | ⚠️ partial | IP/user-agent plus token-hash custody real; geo/device fields are schema-only in normal writer, repeated logins reuse one token, and token deletion can diverge from session status | [ezylogin](plugins/ezylogin.md) |
| Multiple named admin tokens + auto-renewal | ezylogin | ✅ | full | [ezylogin](plugins/ezylogin.md), [integration-surfaces](integration-surfaces.md) |
| OAuth2/OIDC **client** (login with external providers) | ezylogin | ⚠️ partial | provider settings/routes exist; non-SSO callback uses `state` as return URL rather than server-bound CSRF state, real-provider matrix open | [ezylogin](plugins/ezylogin.md) |
| **OAuth2/OIDC server ×2 — dual lanes (user + admin)** | ezylogin | ⚠️ partial | basic user-lane authorize/token/userinfo/introspect/revoke works, but browser flow lacks PKCE, uses persistent replayable plaintext codes/tokens, does not rotate refresh tokens, and PAR is broken in 0.4.9 | [ezylogin](plugins/ezylogin.md) |
| **Cross-instance federation** (one EzyPlatform as IdP for others) | ezylogin | ⚠️ partial | architectural surfaces exist, but browser OIDC custody/PAR defects make it unsafe as a production IdP without upstream fixes/compensating controls | [ezylogin](plugins/ezylogin.md) |
| OIDC client management + redirect-uri whitelists + SSO audit logs | ezylogin | ✅ routes+schema | full | [ezylogin](plugins/ezylogin.md) |
| JWT/encryption-key rotation support | ezylogin | ⚠️ partial | TOTP re-encryption classes exist in 0.4.9, but rotation trigger/partial-failure behavior unrehearsed | [ezylogin](plugins/ezylogin.md) |
| CLI device-authorization token flow | ezylogin | ✅ artifact-strong | loopback-only, S256 PKCE, single-use, short expiry, constant-time comparison; full approval flow not replayed in this pass | [ezylogin](plugins/ezylogin.md) |
| Anonymous/guest accounts | ezylogin | ⚠️ partial | off by default; enabling creates durable ACTIVATED users and anonymous registration returns usable random credentials directly | [ezylogin](plugins/ezylogin.md) |
| Multi-member organization accounts | ezyaccount | ⚠️ runtime-corrected 2026-12-11 | not stock-functional — broad polymorphic schema/SPI exists, but stock API is user+blank-entity only, role registry is empty, member-add cannot work without integrator registration, and no controller enforces the permission SPI | [ezyaccount](plugins/ezyaccount.md) |
| Self-service account/profile + inbox/media activation | ezyaccount | ✅ runtime 2026-12-11 | partial — strong auth/ownership/password positives, but HTML shell absent, sparse writes destructive, malformed business contact data accepted, and ezycrm integration can expose arbitrary self meta/create credential-bearing CRM history | [ezyaccount](plugins/ezyaccount.md) |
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
| **Automatic bank-transfer detection** (webhook → order approval) | ezypayment | 🫙 artifact+ | partial — machinery complete incl. documented memo format `PAYUser{userId}Order{orderId}`; live end-to-end webhook test with real provider credentials outstanding (OQ-002 residual) | [ezypayment](plugins/ezypayment.md) |
| Buyer-side transfer declaration → merchant review | ezypayment | ✅ | full | [ezypayment](plugins/ezypayment.md) |
| PayPal checkout | ezypayment | 🫙 artifact | ❓ unverified | [ezypayment](plugins/ezypayment.md) |
| VNPay | ezypayment | 🫙 artifact | ❓ depth unknown | [ezypayment](plugins/ezypayment.md) |
| Payment plans + subscriptions | ezypayment | ✅ | full | [ezypayment](plugins/ezypayment.md) |
| **Subscription renewal automation** | ezypayment | ✅ | partial — appenders OFF by default (verified: fresh-install state; sandbox shows started because manually started); payment-**request**-based, not auto-charge | [ezypayment](plugins/ezypayment.md) |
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
| Transactional email — templated event-driven send | ezymail | ✅ **live-verified end-to-end 2026-11-30** | full — `${var}` render + SENT confirmed. **Caveat: system-event bridge is raw-JSON — strings+parameters only; typed/Long fields fail (OQ-33)** | [ezymail](plugins/ezymail.md) |
| Transactional email — direct-compose REST | ezymail | ⚠️ probed | **broken in 0.3.4** — valid payloads 500 NPE in MailAttachmentService (OQ-16 ASK-MAINTAINER) | [ezymail](plugins/ezymail.md) |
| Mail providers: SMTP/Gmail-OAuth2/Mailgun/Mailchimp/MS-Graph/SES + sandbox | ezymail | ✅ routes | full — incl. per-provider test-mail endpoint | [ezymail](plugins/ezymail.md) |
| Mail open/click tracking + unsubscribe (per-template, expirable) | ezymail | ✅ schema+routes | full | [ezymail](plugins/ezymail.md) |
| Mail template management (copy/preview/find-by-name) | ezymail | ✅ routes | full | [ezymail](plugins/ezymail.md) |
| Multi-language mail content (content_languages + md5 integrity) | ezymail | ✅ schema | full-looking | [ezymail](plugins/ezymail.md) |
| **Full mail server — SMTP 25 + submission 587 + IMAP 143, inbound+outbound, self-hosted** | mail-server | ✅ **live-verified end-to-end 2026-12-01** | full — real server, not a relay client | [mail-server](plugins/mail-server.md) |
| Authenticated mail over TLS (STARTTLS on all ports) | mail-server | ✅ **live-probed authenticated round-trip** | full — needs a keystore; verified send+receive | [mail-server](plugins/mail-server.md) |
| DKIM signing + SPF/DMARC record guidance (auto-generated keypair) | mail-server | ✅ dev-verified | full | [mail-server](plugins/mail-server.md) |
| Multi-domain mailboxes + aliases (incl. SRS) + mailing lists | mail-server | ✅ dev-verified | full | [mail-server](plugins/mail-server.md) |
| Per-mailbox app passwords (bcrypt) for SMTP/IMAP auth | mail-server | ✅ live-probed | full | [mail-server](plugins/mail-server.md) |
| Webmail (read/send mail in admin UI) | mail-server | ✅ routes+schema | full | [mail-server](plugins/mail-server.md) |
| SMS | — | ❌ absent | build (or external) | — |
| Chat webhook ingress (external → channel, token-rotatable, hashed at rest) | ezychat | ⚠️ partial | token custody/auth positive, but ingress is replayable and per-process rate-limited | [ezychat](plugins/ezychat.md) |
| Realtime socket delivery | ezychat + socket lane | ⚠️ partial | strict token/membership controls verified after manual classpath startup, but stock compose/script startup is fragile and controllers can be absent | [ezychat](plugins/ezychat.md) |
| Social cross-posting (Facebook pages) | omnichannel | ✅ routes | partial — OAuth connect flow exists; needs real platform credentials | [omnichannel](plugins/omnichannel.md) |
| Ad-platform event forwarding (Pixel/GA4/TikTok) | omnichannel | 🫙 artifact+ | partial — handlers in bytecode; nothing flowed end-to-end | [omnichannel](plugins/omnichannel.md) |
| External developer-app registration | omnichannel | ✅ routes | full-looking | [omnichannel](plugins/omnichannel.md) |

## AI and search

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| AI chat-service configuration (ChatGPT/Claude/DeepSeek/Gemini/Grok/Qwen adapters) | ezyai | ⚠️ runtime-corrected 2026-12-11 | fake-provider end-to-end positive control exists, but stock admin stream is null-profile broken; endpoint mutation can redirect a preserved masked key, and no real provider compatibility is proven | [ezyai](plugins/ezyai.md) |
| Skill library publish/install workflow (marketplace skills) | ezyai | ⚠️ runtime-corrected 2026-12-11 | workflow/revision/package/purchase locking is real, but scripts are accepted unsigned/unscanned, `/files` preview is public for paid packages, seller currency selection is artifact-defective, and rich descriptions can become active public HTML | [ezyai](plugins/ezyai.md) |
| AI skill tool execution boundary | ezyai + cross-plugin MCP handlers | ⚠️ runtime-corrected 2026-12-11 | per-skill allowed-tool-names filters provider-advertised tools only; runtime proves non-advertised registered tools execute, so do not treat it as least privilege | [ezyai](plugins/ezyai.md) |
| RAG pipeline (chunk → embed → vector store → retrieval) | ezyrag | ⚠️ runtime-corrected 2026-12-11 | controlled-provider pipeline works end-to-end, but lifecycle is nontransactional, draft/private content can egress, inactive status is not enforced, and cross-collection vectors can go stale | [ezyrag](plugins/ezyrag.md) |
| Embedded vector storage (collections/segments/points) | ezyvector | ⚠️ runtime-corrected 2026-12-11 | real cosine exact/HNSW search works, but fresh-install blank-key bypass, query-key logging, sparse-settings fail-open, nontransactional writes, zero-id exact/index divergence, dead rollups and no byte-erasure deletion make it unsafe without controls | [ezyvector](plugins/ezyvector.md) |
| Chat-tool knowledge search over collections | ezyai + ezyrag socket lanes | ⚠️ partial runtime 2026-12-11 | ezyrag socket startup/plugin visibility is proven and bridge classes are artifact-backed, but exact EzyAI chat/tool invocation and collection isolation remain unresolved | [ezyai](plugins/ezyai.md), [ezyrag](plugins/ezyrag.md) |

## Security and operations

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| IP blacklist/URI whitelist enforcement (**time-bounded blocks** with admin attribution) | ezydefence | ✅ runtime 2026-12-11 | partial — exact-string policies only; CIDR-shaped rows do not act as networks; whitelist edit defect; web-lane enforcement only | [ezydefence](plugins/ezydefence.md) |
| Admin-panel IP restriction | ezydefence | ✅ runtime 2026-12-11 | partial — exact-IP gate works and token bypass works, but token custody is weak and backend errors fail open | [ezydefence](plugins/ezydefence.md) |
| Region-based IP rules | ezydefence | ✅ runtime+artifact 2026-12-11 | partial — Rhino-backed custom scripts enforce after async load, but absent/unsupported regions fail open and local/private IPs bypass | [ezydefence](plugins/ezydefence.md) |
| Observed-traffic recording (IP × URI aggregate counters, multi-domain aware) | ezydefence | ✅ runtime+artifact 2026-12-11 | partial — aggregate rows increment correctly but unvalidated client strings can carry stored-XSS input; 3 writes/request, no pruning, queue cap 10000 | [ezydefence](plugins/ezydefence.md) |
| **Active service health-checking** (probe URL + nominal ok-condition + interval, shop/user-linkable) | ezydefence | ✅ runtime 2026-12-11 | partial — loopback/private URLs accepted, 404 counts as UP, `ok_condition` ignored, restart-after-stop can hang | [ezydefence](plugins/ezydefence.md) |
| **Realtime backup client-fleet** (db snapshots + platform-file replication + S3 + multi-instance server) | data-backup | ✅ live-probed with operational caveat | snapshot+binlog+manual PITR replay verified after exact-version MySQL tooling; restore path still external/manual; container recreation loses ad-hoc tooling so deployment must bake it in | [data-backup](plugins/data-backup.md) |
| Backup DB privilege provisioning (least-privilege backup accounts) | data-backup | ✅ live-probed | privileges were provisioned successfully in sandbox, but repeatable deployment must automate them together with exact-version client tools | [data-backup](plugins/data-backup.md) |
| Markdown conversion/editing | markdown | ⚠️ runtime-corrected 2026-12-11 | partial/high-sensitivity — conversion/editor integration works, but public unauthenticated aliases are not sanitizers, active HTML/URL schemes pass through, admin lane is coarse/uncapped, and output reaches active ezyarticle rendering | [markdown](plugins/markdown.md) |
| Aware-theme rendering + interface settings | freestyle | ⚠️ runtime-corrected 2026-12-11 | partial/high-sensitivity — feature-gated settings and normal rendering work, but public id-based draft/internal metadata disclosure, stored comment DOM XSS, executable custom links, destructive sparse settings and orphan meta require controls | [freestyle](plugins/freestyle.md) |
| Log browsing/tail/search + Slack forwarding | logs-monitor | ⚠️ runtime-corrected 2026-12-11 | partial/high-sensitivity — real log browsing/tail/history and webhook delivery work, but any authenticated admin role can read/configure, arbitrary webhook egress is possible, retention is destructive, and socket streaming is absent | [logs-monitor](plugins/logs-monitor.md) |
| PostgreSQL monitoring dashboard (active queries/connections/tables) | postgresql | ⚠️ runtime-corrected 2026-12-11 | sensitive read-only — static SQL/auth/feature gate/escaping positive, but feature admins can see JDBC metadata, DB usernames and first 300 chars of active query literals; auto-refresh opens repeated direct JDBC connections | [postgresql](plugins/postgresql.md) |
| MySQL→PostgreSQL startup migration conversion | postgresql | ⚠️ runtime-corrected 2026-12-11 | partial/high-blast-radius — real core migration integration and positive first-party non-alter rehearsal, but alter failures can be marked run, semantic-loss/unsupported MySQL edges remain, runtime plugin SQL and existing data are outside scope | [postgresql](plugins/postgresql.md) |
| **Multi-node fleet management + cross-node HTTP/socket proxying** | sites | ⚠️ runtime-corrected 2026-12-11 | partial/high-risk — shared-database heartbeat registry and real HTTP/socket proxying, but arbitrary registered URLs receive caller tokens, ADMIN/NODE proxy chaining works, and socket delegation uses shared devops service identity | [sites](plugins/sites.md) |
| Socket realtime observability/introspection (read-only monitoring commands) | socket-monitor | ⚠️ runtime-corrected 2026-12-11 | partial/high-sensitivity — commands work, but token-only login plus coarse role gate exposes full topology/settings/thread inventory; `networkTraffic` broken and feature labels do not narrow access | [socket-monitor](plugins/socket-monitor.md) |
| WordPress content migration (resumable) | wordpress | ⚠️ runtime-corrected 2026-12-11 | partial/high-risk — fixture import works narrowly but is not turnkey: row failures can still finish `MIGRATED`, post-term mapping is defective, raw active HTML survives, media is not copied, comments/roles are not filtered, credentials are exposed, and rollback/browser verification are absent | [wordpress](plugins/wordpress.md) |
| Markdown→HTML rendering service + editor assets | markdown | ✅ routes | full | [markdown](plugins/markdown.md) |
| **Multi-chain blockchain scanning** (processor lifecycle, per-business scan cursors) | ezyblockchain | ⚠️ runtime-corrected 2026-12-11 | partial/high-sensitivity — controlled empty-block scan works, but scanner is local/non-resuming after restart, lacks reorg/confirmation/lease semantics, chain edit can reset cursor, and delete orphans indexed data | [ezyblockchain](plugins/ezyblockchain.md) |
| Block-explorer infrastructure (normalized blocks/transactions/transfers incl. NFTs) | ezyblockchain | ⚠️ runtime-corrected 2026-12-11 | partial — normalized explorer surface/schema exists and real RPC works, but public output is non-canonical analytics rather than settlement truth; selective/NFT-heavy indexing unproven | [ezyblockchain](plugins/ezyblockchain.md) |
| Wallet linking (users + admins) | ezyblockchain | ⚠️ runtime-corrected 2026-12-11 | weak/high-sensitivity — real personal_sign proof exists, but message is only the address with no nonce/expiry/domain; same static signature runtime-replayed across two users; malformed signatures error 500 | [ezyblockchain](plugins/ezyblockchain.md) |
| **Scriptable OCR pipelines** (Python business scripts, draft→publish) | ezyocr | ✅ live-probed | full — seeded CN-waybill script verified; desktop station app | [ezyocr](plugins/ezyocr.md) |
| OCR desktop-app update distribution (signed, cached) | ezyocr | ✅ live-probed | full | [ezyocr](plugins/ezyocr.md) |
| IoT device registry (MQTT credential shape, live connection status) | ezyiot | ✅ schema+routes | partial — registry only, no telemetry | [ezyiot](plugins/ezyiot.md) |
| **MQTT broker — standard MQTT 3.1.1, mandatory auth, binds 1883** | ezyiot + socket lane | ✅ **live-probed 2026-12-01** | full at transport+auth layer — needs correct socket startup (modules classpath); topic/payload shapes undocumented | [ezyiot](plugins/ezyiot.md) |
| **Game platform core** (games/rooms/achievements/metrics/bundles/releases) | ezygame | ✅ live-probed | partial — management plane works on 1.6.1 (9/9 probes 200); narrow defect: first-boot metric seeding lost (OQ-32); 51-table Silkroad-shaped MMORPG world model socket-only | [ezygame](plugins/ezygame.md) |
| Game-client distribution (versioned bundles/releases, force-update, checksums) | ezygame | ✅ routes+schema | full-looking — self-hosted Steam-style update channel | [ezygame](plugins/ezygame.md) |
| SQL/JS-defined game metrics + leaderboards + threshold achievements | ezygame | ✅ schema+routes | full-looking — admin-authored expressions | [ezygame](plugins/ezygame.md) |
| Bot account provisioning (role-based, game-master assigned) | ezygame | ✅ routes + UI-verified | full | [ezygame](plugins/ezygame.md) |
| Game-server fleet orchestration (instances, heartbeat, **bot scaling**, broker connections) | game-master-server | ✅ routes | partial — socket-dependent; broker architecture artifact | [game-master-server](plugins/game-master-server.md) |
| Prize-wheel gamification | lucky-wheel | ✅ probed | partial — reference implementation of 5 module types; wheel logic socket-only, zero persistence, prizes static-config | [lucky-wheel](plugins/lucky-wheel.md) |
| Socket-app architecture pattern (games as socket applications in own zones) | lucky-wheel + ezychat | 🫙 artifact | reference implementation exists — socket lane unverifiable in dev compose | [lucky-wheel](plugins/lucky-wheel.md) |

## Content and SEO

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| **CMS content engine — posts/pages/taxonomy/menus/comments, 21 post types** | ezyarticle | ✅ dev-verified 2026-12-01 | full as an *engine* — but see rendering caveat | [ezyarticle](plugins/ezyarticle.md) |
| **⚠ Content rendering out-of-the-box — REQUIRES an aware theme** | ezyarticle + theme | ✅ dev-verified 2026-12-01 | **partial/setup-required** — with only the stock `welcome` theme, NO content routes register and probes hit the HTTP-200 catch-all; you MUST install+activate an ezyarticle-aware theme (`freestyle`/`ezyblog`/`consulting`) or implement the page-fragment contract. **The single biggest onboarding trap** | [ezyarticle](plugins/ezyarticle.md) · [theme-system](theme-system.md) |
| Row-based multi-language content (posts_i18n translations) | ezyarticle | ✅ live-probed 2026-12-01 | full — **renders at runtime via the `lang` cookie** (NOT `?language=` param, which has no effect); falls back to site-default language when absent, to base content when no translation exists | [ezyarticle](plugins/ezyarticle.md) |
| Content versioning (full revision history) | ezyarticle | ✅ schema+routes | full | [ezyarticle](plugins/ezyarticle.md) |
| EditorJS + TinyMCE authoring, JSON→HTML | ezyarticle | ✅ live-probed | full — EditorJS verified live; list items need object-form `items` | [ezyarticle](plugins/ezyarticle.md) |
| Personalization engine (polymorphic feeds + cursor refill) | ezyarticle | ✅ dev-verified | full — feeds target guest/ezy_users/arbitrary entities; refill appender ON by default | [ezyarticle](plugins/ezyarticle.md) |
| Post-level password protection | ezyarticle | ✅ live-probed | full — per-post cookie tokens; **BCrypt-hashed** (OQ-64 verified-artifact) | [ezyarticle](plugins/ezyarticle.md) |
| Comments with moderation + threaded + guest identity | ezyarticle | ✅ live-probed | full — moderation gate enforced (verified `postComment:notAllowed`) | [ezyarticle](plugins/ezyarticle.md) |
| Q&A subsystem (questions/answers) | ezyarticle web lane | 🫙 artifact+route | partial/infrastructure — real controllers+services (`GET /questions`, `/questions/{slug}`) but no admin UI, no shipped templates (theme-supplied); the paid `stackask` builds on this | [ezyarticle](plugins/ezyarticle.md) |
| Markdown→HTML rendering | markdown plugin (**NOT** ezyarticle) | ✅ live-probed | partial — ezyarticle `convert-content` echoes MD unchanged (it is a templating engine); the separate `markdown` plugin renders but is NOT XSS-safe for untrusted input (blacklist policy — `javascript:`/event-handlers/`<iframe>` pass) | [ezyarticle](plugins/ezyarticle.md), [markdown](plugins/markdown.md) |
| Blog / content site (rendered, themed) | freestyle / ezyblog / consulting themes | ✅ live-probed 2026-12-01 | full once correctly installed — freestyle home + posts + pages render out-of-the-box with zero manual seeding (verified); caveat: jars must be correctly placed + exactly one active theme | [ezyblog](plugins/ezyblog.md), [freestyle](plugins/freestyle.md) |
| WordPress → platform migration | wordpress | ✅ artifact+ | partial — real entity mapping verified (posts/pages/comments/terms); media NOT copied, served in-place from WP uploads | [wordpress](plugins/wordpress.md) |
| Sitemap management (editable, served) | ezyseo | ✅ routes + carried-forward probe | partial — manual vs generated content unknown | [ezyseo](plugins/ezyseo.md) |
| Robots.txt platform-served | ezyseo | ✅ carried-forward probe | partial — editability unverified (no robots editing route found) | [ezyseo](plugins/ezyseo.md) |

## Analytics

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| User-item star ratings (+ CMS-backed reviews, Excel import, embeddable widget) | ezyrating | ✅ routes+schema | full | [ezyrating](plugins/ezyrating.md) |
| **Multi-touch attribution** (first-touch/linear/last-touch revenue computed side-by-side) | ezyrating | ✅ schema | full-looking — rare GA-grade capability | [ezyrating](plugins/ezyrating.md) |
| Customer-journey analytics (touchpoint graph with entry/assist/close decomposition, path revenue) | ezyrating | ✅ schema+routes | partial — **all 22 appenders OFF by default** (census-verified); no events generated | [ezyrating](plugins/ezyrating.md) |
| Visitor/session tracking with engagement depth (duration + scroll-percent per step) | ezyrating | ✅ schema | full-looking | [ezyrating](plugins/ezyrating.md) |
| Search-quality analytics (per-keyword known/empty result counts) | ezyrating | ✅ schema | full-looking | [ezyrating](plugins/ezyrating.md) |
| Realtime visitor snapshots + hourly rollups | ezyrating | ✅ schema+routes | partial — rollup pipeline OFF by default | [ezyrating](plugins/ezyrating.md) |

## Marketing and CRM

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| Customer records w/ pipeline (lead/lifecycle stages) | ezycrm | ✅ | full — 73-col customer record incl. follow-up scheduling + marketing consent | [ezycrm](plugins/ezycrm.md) |
| **B2B company records with VN tax data** (company_tax_code, tax authority, legal rep — e-invoice-ready) | ezycrm | ✅ schema | full | [ezycrm](plugins/ezycrm.md) |
| **RFM customer portraits + churn scoring** (recomputes via API) | ezycrm | ✅ schema+routes | full | [ezycrm](plugins/ezycrm.md) |
| Commerce rollups on customer (revenue/orders/AOV/loyalty tier) | ezycrm | ✅ schema | full | [ezycrm](plugins/ezycrm.md) |
| Staff assignment with per-staff commission tracking | ezycrm | ✅ routes | full | [ezycrm](plugins/ezycrm.md) |
| **Events management** (sessions/locations/participants/check-in/user-groups) | ezycrm | ✅ routes | full — rivals standalone event plugins | [ezycrm](plugins/ezycrm.md) |
| Customer auto-provisioning from platform activity | ezycrm | ✅ | partial (rules unknown) | [ezycrm](plugins/ezycrm.md) |
| Customer dedup/merge | ezycrm | ❌ **verified absent 2026-11-30** | zero merge classes in plugin+sdk — duplicates require manual SQL or external process | [ezycrm](plugins/ezycrm.md) |
| Marketing campaigns | ezymarketing | ✅ | full — incl. template-bootstrapped campaign creation | [ezymarketing](plugins/ezymarketing.md) |
| **Drip workflow engine — anchor-relative delays, overdue policies, exit-on-purchase/unsubscribe, cron runs** | ezymarketing | ✅ schema+routes | full-looking — state machine execution per participant. **Handler catalog verified 2026-11-30**: 4 built-ins (send_email, send_new_post digest, send_product_rating, javascript escape hatch); **no ZNS/OA step — requires javascript-handler or custom plugin** | [ezymarketing](plugins/ezymarketing.md) |
| **Dual workflow executors** (campaign + follow-up, independent control) | ezymarketing | ✅ routes | full | [ezymarketing](plugins/ezymarketing.md) |
| **Direct enrollment API** | ezymarketing | ⚠️ corrected | campaign/segment management exists, but follow-up enrollment is trigger/event-driven only; workflow-run creation is not a participant-enrollment shortcut | [ezymarketing](plugins/ezymarketing.md) |
| Participant segments (incl. **query-defined dynamic audiences**) | ezymarketing | ✅ runtime-verified mechanism | powerful but dangerous — fetch text is arbitrary JPQL/SQL-like query input, not sandboxed JavaScript; restrict feature access | [ezymarketing](plugins/ezymarketing.md) |
| **Marketing cost economics** (time-bounded cost rates, daily costs, CPA overviews) | ezymarketing | ✅ schema+routes | full | [ezymarketing](plugins/ezymarketing.md) |
| **Conversion attribution** (attribution windows, amount-bearing, ingestion API) | ezymarketing | ✅ artifact+partial runtime | full-looking but trust-sensitive — endpoint idempotence/user binding verified; client trackingCode attribution can be manipulated | [ezymarketing](plugins/ezymarketing.md) |
| On-site advertisements (positions, popup, contracts) | ezymarketing | ✅ routes | full-looking | [ezymarketing](plugins/ezymarketing.md) |
| Campaign URL shortener with source attribution | ezymarketing | ✅ runtime-verified redirects | functional but unsafe validation — no scheme/status enforcement; bogus statuses still redirect and unsafe schemes propagate verbatim | [ezymarketing](plugins/ezymarketing.md) |
| Contact forms pipeline | ezysupport | ✅ | full | [ezysupport](plugins/ezysupport.md) |
| FAQs + recruitment | ezysupport | ✅ | full | [ezysupport](plugins/ezysupport.md) |

## Work management and collaboration

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| Projects + issues + comments | task | ✅ runtime | ⚠️ 0.0.3 object permissions verified; lead revocation and operational controls still required | [task](plugins/task.md) |
| Sprints + versions | task | ✅ runtime/artifact | ⚠️ MEMBER can manage both; treat as operator/planner authority | [task](plugins/task.md) |
| **KPI subsystem** (metric dictionary, plan chaining, target bands, carry-over, daily retrospectives) | task | ✅ runtime | ⚠️ real but not authority-safe: owner unchecked, duplicate progress counts, issue-link actuals manual | [task](plugins/task.md) |
| Online meetings (LiveKit/Jitsi orchestration) | meeting | ⚠️ partial | moderation split-brain; real media server/token revocation unverified; 0.0.1 maturity | [meeting](plugins/meeting.md) |
| Meeting guest registration + invitations | meeting | ⚠️ partial | invitations strong; guest registration creates anonymous users before passcode admission | [meeting](plugins/meeting.md) |
| Meeting notes + in-meeting chat | meeting | ⚠️ partial | notes strict; banned participants retain direct ezychat access | [meeting](plugins/meeting.md) |
| Team/community chat channels | ezychat | ✅ | full-looking — polymorphic members incl. non-user identities; exact membership controls runtime-proven | [ezychat](plugins/ezychat.md) |
| **E2EE chat — MLS protocol shape** (epochs/commits/welcomes/key-packages) | ezychat | ⚠️ partial | server orchestration exists and socket commands execute, but cryptography is client-side/unverified; cross-channel device metadata enumeration proven | [ezychat](plugins/ezychat.md) |
| Chat polls + reminders + reactions + threading | ezychat | ✅ schema+routes | full | [ezychat](plugins/ezychat.md) |
| **Embeddable support-chat widget** (launcher customization, origin whitelisting) | ezychat | ⚠️ partial | full feature surface, but guest-account creation and account-existence precheck are privacy/spam-sensitive | [ezychat](plugins/ezychat.md) |
| Presence analytics (online-time per user per day) | ezychat | ✅ schema+routes | full | [ezychat](plugins/ezychat.md) |

## Finance and fulfillment

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| **Programmable accounting kernel** (entity-polymorphic accounts, per-currency balances, decimal-as-string) | accounting | ✅ schema+routes | full-looking — not statutory bookkeeping | [accounting](plugins/accounting.md) |
| **JavaScript formula engine for pricing** (per-user/admin overrides, audit) | accounting | ✅ live-probed | full — formulas verified containing literal JS; engine/sandboxing ❓ OQ-22 | [accounting](plugins/accounting.md) |
| Vouchers with three-party model + state machine + processed-queue mutations | accounting | ✅ schema+routes | full-looking | [accounting](plugins/accounting.md) |
| Financial reporting lattice (4 time grains × financial/quantity cubes) | accounting | ✅ schema | full-looking | [accounting](plugins/accounting.md) |
| **Contract lifecycle management** (partners, Vietnamese auto-numbering `NNN/YYYY/HĐxx`, direction, 7 VN contract types, appendices, statuses) | ezyerp | ✅ live-probed | full — create+numbering verified end-to-end in DB | [ezyerp](plugins/ezyerp.md) |
| **Periodic contract billing composed on ecommerce orders + accounting vouchers** (weekly/monthly/quarterly/yearly, toggleable background tasks) | ezyerp | ✅ artifact+wiring | partial — wiring verified (creates ecommerce orders + accounting vouchers); live billing run not completed (needs billing product + linked user) | [ezyerp](plugins/ezyerp.md) |
| **HR/payroll/attendance suite** (departments, employees, leave, work shifts, locations, web/QR/device punch, VN insurance/PIT master data, payroll calculation, payslips, payment batches) | ezyerp 0.0.2 | ✅ live-probed | partial-but-real — employee+web punch+GENERIC_HTTP device ingestion+attendance CSV import+payroll calculate/approve/pay verified; generic payroll XLSX import persists PERIOD_INPUT values and recalculation; attendance→payroll requires explicit WORK_DAYS SOURCE/ATTENDANCE; unknown device verify types are stored rather than rejected; ZKTeco/physical command flows unverified | [ezyerp](plugins/ezyerp.md) |
| **Approval workflow engine** (groups, definitions, form/process schemas, serial numbers, approval center) | ezyerp 0.0.2 | ✅ dev-verified | approve/reject/transfer/return, NUMBER widget, conditional + parallel branches, and CONTRACT binding verified; definition creation/activation APIs are absent or silently no-op for built-ins; invalid serial patterns can cause duplicate serial 500s | [ezyerp](plugins/ezyerp.md) |
| **Payroll payment → accounting voucher composition** | ezyerp 0.0.2 + accounting | ✅ live-probed | full for manual/cash batch path — confirming payment created payroll voucher + real `accounting_vouchers` PAYMENT row | [ezyerp](plugins/ezyerp.md) |
| **E-invoice/e-filing integration framework** | ezyerp 0.0.2 | ✅ live-probed | sandbox e-invoice lifecycle verified end-to-end: contract billing → ecommerce order → PROCESSING/ISSUED invoice → XML download/cancel; statutory sandbox e-filing verified for monthly PIT declaration and insurance submission: generated forms → PKCS12 XMLDSig signed files → T-VAN/I-VAN sandbox transactions → receipts → acceptance; manual/sandbox/internal extension framework incl. secret encryption-at-rest; no production T-VAN/I-VAN/e-invoice/bank vendor adapter ships in 0.0.2 | [ezyerp](plugins/ezyerp.md) |
| **PDF digital signing — PAdES + RFC 3161 timestamp, internal CA, public CRL, AES-256-GCM filesystem master key, multi-signer workflows, OTP/PIN, guest signing** | ezyerp | ✅ artifact (crypto) + live-verified CA/CRL init | partial — crypto + CA/CRL/master-key verified live; end-to-end signing round-trip + PDF ingestion unverified (OQ-76/77); internal CA is self-signed | [ezyerp](plugins/ezyerp.md) |
| **Generic approval workflow engine** (versioned form/process schemas, branches/parallel/CC/handler, drafts, tasks, events, serials, export) | ezyerp 0.0.3 | ✅ live-probed | partial — submit→approve verified end-to-end; only Contract has a built-in binding, other seeded templates start disabled and need business bindings/configuration | [ezyerp](plugins/ezyerp.md) |
| **HR core + leave + attendance** (polymorphic employees, departments/managers, leave types/policies/balances, shifts, locations, device/manual punches, daily recalculation, periods/locks) | ezyerp 0.0.3 | ✅ live partial | partial — employee create/read and manual-punch→recalculate verified; shift/overtime/leave/device correctness unverified | [ezyerp](plugins/ezyerp.md) |
| **Payroll/insurance/PIT framework** (salary components/formulas, templates/assignments, payroll items/values/sources, payment batches, insurance submissions/reconciliation/benefits, PIT declarations/finalization) | ezyerp 0.0.3 | 🫙 artifact+seeded config | framework present and seeded, but calculation correctness/current Vietnamese legal values unverified | [ezyerp](plugins/ezyerp.md) |
| **Inventory/stock ledger** (items/units/BOM, warehouses, balances/costs/reservations, documents, ledger, lots/serials) | ezyerp 0.0.3 | 🫙 artifact+routes | framework present, composed on ecommerce variant dimensions; no end-to-end stock movement verified | [ezyerp](plugins/ezyerp.md) |
| **Operational asset custody/count/lease/document layer** (assets, holdings/history, allocation/transfer/recovery/loss/repair/maintenance/lease, QR scan/count import/export, asset requests, accounting conversion) | ezyerp 0.0.5/0.0.6 | ✅ targeted runtime + artifact | real machinery but unsafe as statutory fixed-asset control plane: fresh migration conflict, draft-resolution audit gap, cross-branch scan dead-end, allocation rejection non-reversal, no receiver web surface, TT99 value-substance gap | [ezyerp](plugins/ezyerp.md) |
| **E-invoice/e-filing/bank/tax integration SPI** | ezyerp 0.0.3 | ✅ framework live-probed | manual/sandbox/internal providers + encrypted config + activation/test verified; real vendor connectors absent and require custom SPI implementation | [ezyerp](plugins/ezyerp.md) |
| **Cross-border freight forwarding** (declare-then-match, consolidation warehouses, VN–CN shape) | ezydelivery | ✅ routes+schema | full-looking — barcode-scan warehouse stations | [ezydelivery](plugins/ezydelivery.md) |
| Fleet management (owner/driver/renter parties, border-gate routes) | ezydelivery | ✅ schema | full-looking — border-gate masterdata ❓ OQ-24 | [ezydelivery](plugins/ezydelivery.md) |
| Weight-based shipping billing via accounting formulas | ezydelivery | ✅ live-probed | full — formulas seeded with ezydelivery provenance | [ezydelivery](plugins/ezydelivery.md) |
| Debtor management + QR-payment + OA dunning campaigns | ezydelivery | ✅ routes | full-looking | [ezydelivery](plugins/ezydelivery.md) |
| Collaborator network with commission settlement | ezydelivery | ✅ routes | full-looking | [ezydelivery](plugins/ezydelivery.md) |
| End-customer shipment tracking portal | ezydelivery | ❓ | **web lane absent at runtime** — OQ-21 | [ezydelivery](plugins/ezydelivery.md) |

## Platform-level integration machinery

| Capability | Provider | Status | Completeness | Deep-dive |
|---|---|---|---|---|
| System-account bearer automation over all admin APIs | core + all plugins | ✅ | full — 1000+ admin routes measured across plugins | [integration-surfaces](integration-surfaces.md) |
| Outbound webhooks (platform → external) | graphql plugin | 🫙 artifact custody/dispatch | config — encrypted-shaped token custody verified; fire-and-forget/no retry artifact-only | [graphql](plugins/graphql.md) |
| Inbound event bridge `/graphql/api/v1/system-event` | graphql plugin | ✅ | config — auth + whitelist both enforced | [graphql](plugins/graphql.md) |
| Low-code Rhino fetchers/handlers | graphql plugin | ✅ | full execution lifecycle — published post-backed scripts run hot; unsandboxed trusted-code boundary | [graphql](plugins/graphql.md) |
| MCP server for agent operation | graphql plugin | ✅ | full surface — 78 admin tools; **authz inconsistent, ai_tools is not least-privilege in 0.3.3** | [graphql](plugins/graphql.md) |
| Controlled read-only JPQL/native-SQL data fetching | graphql plugin | ✅ | full select-only reads across plugin schema — validator hardened, power remains broad | [graphql](plugins/graphql.md) |
| REST exposure of plugin web controllers (packages_to_scan) | graphql plugin | ✅ | automatic — sparse settings/config can silently unmount scanned controllers on restart | [graphql](plugins/graphql.md) |
| Public web MCP utility server | graphql plugin | ✅ | default-off; when enabled intentionally anonymous ping/tools/commerce lookup surface | [graphql](plugins/graphql.md) |
| Host infrastructure management (nginx/certbot/cron) | ezysupport | ✅ routes | full — **security-critical surface** | [ezysupport](plugins/ezysupport.md) |
| Runtime i18n message editing | ezysupport | ✅ | full | [ezysupport](plugins/ezysupport.md) |

## Confirmed absences (build-required)

| Capability | Status | Notes |
|---|---|---|
| SMS sending | ❌ absent in verified plugins | compose externally; ZNS covers much of the VN use-case |
| Refunds automation | ❌ absent | bank-transfer refunds are operational/manual per provider reality |
| Durable event delivery (outbox/retry) | ❌ absent | platform webhooks are fire-and-forget; money-critical flows need own pattern (pilot-verification confirms no dedup in notification service either) |
| Shipping-carrier API integration | ❌ absent in ecommerce scan | delivery pipeline is internal tracking |
| Production e-invoice vendor connectivity (hóa đơn điện tử) | ⚠️ framework only in ezyerp 0.0.3 | integration SPI + manual/sandbox providers exist, but no real vendor connector (MISA/VNPT/etc.) is bundled; build/custom implementation still required |

---

## Usage example for consulting

Question: *"Can I build a membership site with recurring payments and Zalo notifications?"*

Reading this matrix:
1. Membership subscriptions → ezypayment ✅ (renewal automation exists — start the appenders)
2. Recurring collection → ⚠️ payment-**request**-based (member pays each cycle), no auto-charge — set expectations or plan build
3. Zalo notifications → ezyoa ✅ config-level, ZNS templates need Zalo-side approval
4. Payment confirmation → automatic detection machinery exists (🫙 artifact+, memo format documented as `PAYUser{userId}Order{orderId}`; live end-to-end webhook test with real provider credentials outstanding) + buyer-declaration fallback ✅
5. Renewal reminders → ezymarketing follow-up workflows ✅ or ezypayment's own notification scheduling

Verdict in one sentence: **viable with configuration + provider onboarding; the only build items are running the live end-to-end webhook verification with real provider credentials and optionally true auto-charge.**
