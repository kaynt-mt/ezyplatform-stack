# Free Marketplace packages on EzyPlatform 1.6.3

This catalog covers the **40 free Marketplace entries** tracked in the [installer manifest](../../scripts/plugin-versions.tsv): **39 installable on core 1.6.3** — 38 free plugins (including 3 plugin+theme hybrids: `consulting`, `freestyle`, `lucky-wheel`) plus 1 standalone free theme (`ezyblog`) — and **1 blocked on core 1.6.3** (`semi-theme` `1.0.2/1.0.1`, whose `modules/list.html` ships 5 Thymeleaf 3.1.7 incompatible `onclick` expressions). See the [test report](test-report.md) to reproduce the sandbox, read the HTTP and Socket results, and learn why 18 paid packages requiring download permission are out of scope. **Plus additional free plugins not in the manifest** (released/appeared after the manifest was pinned): [`mail-server`](mail-server.md) `0.0.1` deep verification / `0.0.2` targeted release delta (2026-12-15) — the architecturally-canonical full mail server, deep-dived and verified end-to-end; and [`file-manager`](file-manager.md) `0.0.1` (first seen in a 2026-12-02 re-enumeration, when the marketplace total went 63 → 64) — a document-management layer (folders, link-sharing with password/expiry, trash, storage quotas) built on the platform media library, deep-dived; and [`ezyerp`](ezyerp.md) `0.0.3` full live baseline / `0.0.4` partial runtime checkpoint / `0.0.6` targeted production-statutory gate / `0.1.0` trial-deployed (operability runbook, 2026-12-16; the 0.0.6 costing gate is not cleared) (first seen as `0.0.1` in a 2026-12-03 re-enumeration, then expanded on 2026-12-07) — now a **broad ERP suite**: contracts + PDF signing plus HR, attendance, leave, payroll, insurance, PIT, approval workflow, inventory, GL accounting, and integration SPI for e-invoice/e-filing/bank/tax-certificate services, deep-dived and partially live-verified. Marketplace re-enumeration 2026-12-02 showed `ezydelivery` bumped `0.7.8` → `0.7.9`; 2026-12-03 showed `file-manager` bumped `0.0.1` → `0.0.2` and the skill library grew to 11 (ids `1679`/`1680` new beyond the pinned max `1676`). **Re-enumeration later on 2026-12-03: still 65 items, zero new plugin names** — so no new installable plugin exists; the only new items are the two skills. Id `1680` `ezyplatform-mail-server-check` (with its dependency id `1679` `ezyplatform-ezylogin-cli-login`) is deep-dived in [`../skills/ezyplatform-mail-server-check.md`](../skills/ezyplatform-mail-server-check.md) — the first skill (not plugin) deep-dive in this corpus. **2026-12-15 re-enumeration: 66 market items; the new non-module utility is `ezyplatform-disk-space 0.0.1`, artifact endpoint still unresolved.** See [../research/marketplace-release-delta-2026-12-15.md](../research/marketplace-release-delta-2026-12-15.md). **2026-12-16 re-enumeration: 67 market items; the new entry is [`s3-storage`](s3-storage.md) `1.0.0`** — S3-compatible object-storage backend for the media library, runtime-verified the same day on disposable MinIO (conditional production candidate, not a default pin).

## How to read

- Versions and module types were checked against the [manifest](../../scripts/plugin-versions.tsv) and the installed package's `module.properties`. When the ZIP and module metadata disagree, the version column lists both (`ZIP/module`). All 40 rows below match the manifest exactly on core **1.6.1**.
- The profiles are based on 89 installed module lanes across the 40 entries. They draw on plugin and SDK JARs (`jar`/class files and `javap -v` against the 1.6.1 Marketplace artifacts), HTTP annotations, Socket entry loaders, menus, templates, configuration files, and bundled DDL. Do not add JARs, ZIPs, or configuration values to the repository.
- **Static analysis is not functional testing.** Class names show where to look next; they do not prove an extension is public or enabled. `CREATE TABLE` identifies declared tables but does not prove migrations ran. The mounted route can have a different prefix from the annotation. Each profile lists sandbox observations separately, distinguishing verified 1.6.1 runtime evidence from route checks carried forward from the 1.5.9 run, including 401 responses and error pages returned with HTTP 200.

## Document tiers — read this before trusting a profile's depth

The profiles are **not uniform in verification depth**. Three tiers coexist:

- **Full deep-dives** — complete endpoint inventories, entity models with relationships, status-marked feature tables, integration surfaces, dated evidence logs. These are the most trustworthy: `ecommerce`, `ezypayment`, `ezymail`, `ezymarketing`, `ezycrm`, `ezyrating`, `ezyoa`, `ezychat`, `ezysupport`, `ezylogin`, `graphql`, `ezydefence`, `accounting`, `ezydelivery`, `ezyiot`, `ezyocr`, `ezygame`, `game-master-server`, `lucky-wheel`, `meeting`, `task`, `omnichannel`, `consulting`, `data-backup`, `ezyarticle` (the content backbone — includes the critical catch-all/theme-coupling finding), `ezyblog` (theme activation/rendering evidence), `ezyseo` (SEO script/filesystem/runtime evidence), `ezyaccount` (identity/profile/member-SPI evidence), `ezyai` (AI gateway/tool/skill-library evidence), `ezyrag` (RAG ingestion/vector/provider-egress evidence), `ezyvector` (embedded vector storage/HNSW/auth/consistency evidence), `sites` (fleet-registry/proxy/credential-forwarding evidence), `socket-monitor` (socket observability/authorization evidence), `logs-monitor` (operational log/webhook/retention evidence), `freestyle` (behavioral theme/status-filter/output-encoding/menu-link evidence), `markdown` (public conversion/sanitizer/resource-boundary evidence), `ezyblockchain` (EVM indexing/RPC/wallet-proof evidence), `postgresql` (database migration-converter/dashboard evidence), `wordpress` (WordPress migration-control/media-boundary evidence), `mail-server` (the architecturally-canonical reference — full SMTP/IMAP implementation with verified authenticated-TLS end-to-end evidence), `file-manager` (the canonical media-library-reuse example — a folder/share/quota semantic layer over `ezy_medias`, with strong share-security and atomic quota enforcement verified live), `ezyerp` (now a broad ERP suite — contract/PDF signing plus a generic approval engine verified live end-to-end, HR/attendance/payroll/inventory/integration SPI mapped in 0.0.3, plus 0.0.4 GL partial runtime evidence and 0.0.6 targeted production/statutory evidence; billing composed on ecommerce orders + accounting vouchers).
- **Thin route-extraction profiles** — none remain after the 2026-12-11 wordpress deep-dive. Historical thin-profile markers in older research should still be read as route-registration evidence, not behavior verification.
- **Legacy artifact-scan profiles** — pre-deep-dive documents in a different format (no status markers, no integration surfaces): `semi-theme` (intentionally — it is blocked on 1.6.1 and cannot be runtime-verified).

Supporting documents that are not plugin profiles: [coexistence.md](coexistence.md) (author checklist), [test-report.md](test-report.md) (the sandbox reproduction report), [pilot-verification.md](pilot-verification.md) (lifecycle recipe), [../verification/ezyagent-chat-deep-dive.md](../verification/ezyagent-chat-deep-dive.md) (cross-plugin EzyChat+EzyAI agent-chat deep-dive and live verification).

## Catalog

| Package | Version | Modules | Scope |
|---|---|---|---|
| [accounting](accounting.md) | `0.3.8` | admin-plugin, web-plugin | Accounting: accounts, users, and a transaction ledger |
| [consulting](consulting.md) | `0.1.7` | admin-plugin, web-plugin, theme | Consulting: customers, staff, documents, and a dedicated theme |
| [data-backup](data-backup.md) | `0.0.9` | admin-plugin | Data backups and scheduled snapshots |
| [ecommerce](ecommerce.md) | `1.6.0` | admin-plugin, web-plugin, socket-plugin | Catalog, stores, shopping carts, orders, and checkout |
| [ezyaccount](ezyaccount.md) | `0.2.4` | admin-plugin, web-plugin | Self-service account/profile, inbox/media activation, member/audit SPI |
| [ezyai](ezyai.md) | `0.2.0` | admin-plugin, web-plugin, socket-plugin | AI provider gateway, chatbot tool execution, knowledge retrieval, MCP bridge, and marketplace skill library |
| [ezyarticle](ezyarticle.md) | `1.5.8` | admin-plugin, web-plugin, socket-plugin | Articles, content pages, taxonomy, and publishing |
| [ezyblockchain](ezyblockchain.md) | `0.0.4` | admin-plugin, web-plugin | EVM chain registry/indexing/explorer plus weak nonceless wallet binding — public RPC disclosure, local non-canonical scanner and data-lifecycle gaps require controls |
| [ezyblog](ezyblog.md) | `0.1.1` | theme | Standalone blog theme rendering EzyArticle posts, pages, and comments |
| [ezychat](ezychat.md) | `0.4.2` runtime/artifact deep dive; `0.4.3` artifact-only latest | admin-plugin, web-plugin, socket-plugin, socket-app | Channels, profiles, conversations, realtime socket app/plugin, webhooks, notification devices, protected media and MLS-shaped E2EE orchestration |
| [ezycrm](ezycrm.md) | `0.6.3` runtime/artifact deep dive; `0.6.4` artifact-only latest | admin-plugin, web-plugin | Customers, staff assignments, groups, and history |
| [ezydefence](ezydefence.md) | `0.1.6` | admin-plugin, web-plugin | Exact-IP emergency filtering, URI ACLs, admin-IP gate, fixed-window rate blocks, region scripts, request telemetry and monitored services — useful coarse control, not a comprehensive WAF |
| [ezydelivery](ezydelivery.md) | `0.7.9` | admin-plugin, web-plugin | Shipment codes, barcode scanning, and delivery |
| [ezyerp](ezyerp.md) | `0.0.3` live baseline; `0.0.4` artifact + partial runtime; `0.0.6` targeted production/statutory gate; `0.0.9` artifact-only latest (not adopted in manifest) | admin-plugin, web-plugin | Broad ERP suite: contract lifecycle + PDF digital signing, HR/employees, leave/attendance/overtime, payroll/insurance/PIT, generic approval workflow, inventory/stock, production/BOM costing, fixed assets, GL accounting, and integration SPI for e-invoice/e-filing/bank/tax-certificate services; `0.0.5/0.0.6` operational asset/statutory expansion adds migration/count/custody blockers (see [ezyerp](ezyerp.md)) |
| [ezygame](ezygame.md) | `0.1.1` | admin-plugin, web-plugin, socket-plugin | Metrics, events, achievements, game accounts, guilds, and a Socket module |
| [ezyiot](ezyiot.md) | `0.0.4` | admin-plugin, web-plugin, socket-plugin | Devices, configuration, and a Socket module |
| [ezylogin](ezylogin.md) | `0.4.9` | admin-plugin, web-plugin | Registration/login/reset, 2FA, sessions, CLI device authorization, inbound OAuth/SSO, OIDC-shaped provider lanes |
| [ezymail](ezymail.md) | `0.3.4` | admin-plugin, web-plugin | Email templates, drafts, and delivery tracking |
| [ezymarketing](ezymarketing.md) | `0.3.8` | admin-plugin, web-plugin | Advertising, campaigns, and shortened links |
| [ezyoa](ezyoa.md) | `0.4.4` | admin-plugin, web-plugin | Official Accounts, workflows, and notifications |
| [ezyocr](ezyocr.md) | `0.0.3` | admin-plugin | OCR workflows and recognition configuration |
| [ezypayment](ezypayment.md) | `0.2.5` | admin-plugin, web-plugin | Payment services, plans, and subscriptions |
| [ezyrag](ezyrag.md) | `0.0.7` | admin-plugin, web-plugin, socket-plugin | RAG ingestion/vector retrieval — working controlled-provider pipeline, but privacy/lifecycle/credential boundaries require compensating controls |
| [ezyrating](ezyrating.md) | `0.4.6` | admin-plugin, web-plugin | Ratings/reviews plus first-party behavior analytics, customer journeys, and attribution |
| [ezyseo](ezyseo.md) | `0.1.2` | admin-plugin, web-plugin | Sitemaps, links, and robots directives |
| [ezysupport](ezysupport.md) | `0.6.4` | admin-plugin, web-plugin | Contact forms, FAQs, recruitment, and support content |
| [ezyvector](ezyvector.md) | `0.0.5` | admin-plugin, web-plugin | Embedded vector storage/search — real cosine/HNSW backend, but fresh-install blank-key bypass, nontransactional consistency, zero-id divergence, dead rollups and deletion-retention boundaries require controls |
| [file-manager](file-manager.md) | `0.0.1` | admin-plugin, web-plugin | Document management on the platform media library: folder hierarchy, link sharing (public/login/specific-users + password + expiry), per-space trash, storage quotas — a semantic layer over `ezy_medias`, not a separate blob store |
| [freestyle](freestyle.md) | `0.3.0` | admin-plugin, theme | Behavioral ezyarticle-aware reference theme plus admin settings — useful architecture reference, but public id-based metadata disclosure, stored comment DOM XSS, executable custom links, destructive sparse settings and orphan meta require controls |
| [game-master-server](game-master-server.md) | `0.0.8` | admin-plugin, web-plugin, socket-plugin | Game master and instance management |
| [graphql](graphql.md) | `0.3.3` | admin-plugin, web-plugin, socket-plugin | Low-code Rhino fetchers/event handlers, controlled SQL/JPQL, dynamic REST scanning, system-event webhooks, admin/web MCP — high-privilege integration engine; ai_tools is not least-privilege in 0.3.3 |
| [logs-monitor](logs-monitor.md) | `0.0.5` | admin-plugin, web-plugin, socket-plugin | Privileged log browsing/tail/search plus generic outbound webhook forwarding and destructive retention configuration — not least-privilege; no live socket console API |
| [lucky-wheel](lucky-wheel.md) | `0.0.1` | admin-plugin, web-plugin, theme, socket-plugin, socket-app | Prize wheel with Admin, Web, theme, and Socket modules |
| [mail-server](mail-server.md) | `0.0.1` deep verification; `0.0.2` targeted dashboard/IP-control runtime delta | admin-plugin, web-plugin, socket-plugin | Full mail server: SMTP/submission/IMAP with STARTTLS, DKIM/SPF/DMARC, multi-domain, aliases, mailing lists, webmail — VERIFIED end-to-end authenticated TLS |
| [markdown](markdown.md) | `0.2.6` | admin-plugin, web-plugin | Markdown conversion/editor integration — useful but not a sanitizer; public unauthenticated aliases, active HTML/URL-scheme pass-through, uncapped admin lane and ezyarticle rendering chain require controls |
| [meeting](meeting.md) | `0.0.1` | admin-plugin, web-plugin | Online meetings, rooms, invitations, notes, and transcripts over LiveKit or Jitsi |
| [omnichannel](omnichannel.md) | `0.0.4` | admin-plugin, web-plugin | External channel management and social network connections |
| [postgresql](postgresql.md) | `0.0.1` | admin-plugin | PostgreSQL migration converter plus sensitive read-only datasource/query dashboard — positive first-party SQL coverage but alter-history, semantic-loss, data-migration and backup boundaries require rehearsal |
| [semi-theme](semi-theme.md) | `1.0.2/1.0.1` | admin-plugin | Admin module for interface support; **blocked on core 1.6.3** (Thymeleaf 3.1.7) |
| [sites](sites.md) | `0.0.4` | admin-plugin, web-plugin shell | Shared-database fleet registry, heartbeat-derived lane state, cross-node HTTP proxy and socket command delegation — useful but credential-forwarding/loop/permission boundaries require controls |
| [socket-monitor](socket-monitor.md) | `0.0.3` | socket-plugin | Socket monitoring module and entry loader |
| [task](task.md) | `0.0.3` runtime deep dive; `0.0.4` artifact-only latest | admin-plugin, web-plugin | Jira-style projects, boards, sprints, issues, releases, KPI, and campaigns; 0.0.3 object-permission correction with residual lead/KPI/migration risks |
| [wordpress](wordpress.md) | `0.1.4` | admin-plugin, web-plugin | WordPress import control plane plus in-place media compatibility server — runtime-corrected as reference material only, not turnkey migration |

## Patterns to reuse in plugin development

| Need | Reference plugins or patterns | Limits to verify |
| --- | --- | --- |
| Sign-in, accounts, and notifications | [EzyAccount](ezyaccount.md), [EzyLogin](ezylogin.md), [EzyMail](ezymail.md) | Reuse core identity where appropriate, but enforce resource permissions separately. Test email with simulated SMTP. |
| Forms, filters, and history | [EzyCRM](ezycrm.md), [EzySupport](ezysupport.md) | Use the workflows and data organization as examples. A pattern alone does not require a runtime dependency. |
| Content and interfaces | [EzyArticle](ezyarticle.md), [EzyBlog](ezyblog.md), [Freestyle](freestyle.md), [Markdown](markdown.md) | Test rendering with a fixture and the selected theme. Check media permissions and sanitize user input. |
| Real-time features, connectors, and queries | [EzyChat](ezychat.md), [EzyOA](ezyoa.md), [Omnichannel](omnichannel.md), [GraphQL](graphql.md) | Add these only when needed. Verify access on the actual routes and check their dependencies. |
| Multi-module packaging and deep transitive dependencies | [Meeting](meeting.md), [Consulting](consulting.md), [Lucky Wheel](lucky-wheel.md) | Declare only direct dependencies in `module.properties`; the platform resolves the transitive closure. Meeting's closure pulls in six other packages, so verify dependency order and migration logs before trusting HTTP 200. |
| Money movement + bookkeeping composition (reuse checkout/payment + ledger instead of building your own) | [EzyERP](ezyerp.md) — billing/top-up create ecommerce orders and accounting vouchers; payment collection inherits ezypayment for free | The composition is wiring, not automatic: `ezyerp_billing_product_id`/`top_up_product_id` must reference real ecommerce products and the partner needs a linked user. Verify the order appender consumes order status before trusting end-to-end billing. |
| Document signing / non-repudiation | [EzyERP](ezyerp.md) — the only free PAdES/RFC-3161 signing pipeline | The internal CA is self-signed (`Localhost Internal Root CA`); external legal evidentiary value needs trusted-root configuration. PDF ingestion through the media gate is a confirmed open question (OQ-73 sibling) — verify before promising the feature. |

See the [stack's plugin build skill](../../skills/ezy-build-plugin/SKILL.md) for agent skills and new plugin builds. This index covers runtime plugins and evidence from installed packages.

For new Java plugins, use the end-to-end [plugin lifecycle verification recipe](pilot-verification.md) before treating the runtime as proven. When several plugins must share one host as a unified internal app, follow the [multi-plugin coexistence checklist](coexistence.md); for when to reuse a core service versus own your pipeline, see [core service reuse boundaries](../research/core-service-reuse-boundaries.md).

## The rest of the marketplace — what this catalog does NOT cover

The full marketplace has **67 items** (enumerated 2026-12-16 via `GET /api/v1/market/items?limit=100`; historical counts were 63 on 2026-12-01, 64 on 2026-12-02, 65 from 2026-12-03 through the 2026-12-13 recheck, and 66 on 2026-12-15). The 40 free entries above plus the deep-dived post-manifest additions (`mail-server`, `file-manager`, `ezyerp`) are the verified core. The remainder falls into two groups you should know exist — they are **out of verification scope** (paid entries return `403` on download, so nothing below is verified; treat the descriptions as vendor marketing, not evidence), but a consulting answer of "the platform can't do X" is wrong if a paid plugin does X.

### Free items not in the verified catalog

These are free but outside the installer manifest (mostly non-plugin deliverables or very new), so they carry no deep-dive:

| Package | Version | What it is |
|---|---|---|
| `ezyplatform-app` | `0.0.2` | Desktop app to manage EzyPlatform sites; 0.0.2 adds macOS EzyChat/E2EE features, polls, reminders, channel webhooks/panels, backup-scan infected-file deletion, recent access history, and Windows socket presence |
| `ezyplatform-backup` | `0.0.5` | **The missing backup server** — the external pull-based counterpart to the [data-backup](data-backup.md) plugin (which is only the platform-side client). A single cross-platform binary (Linux/macOS/Windows) that continuously pulls realtime backups off a server: near-realtime DB replication via MySQL binlog / PostgreSQL WAL streaming, git-like content-addressed file versioning (sha256+gzip, deletions are journal entries so nothing is overwritten), **point-in-time restore of DB + files to the same timestamp**, ransomware anomaly detection, and append-only semantics (the server cannot request deletions — significant anti-ransomware/anti-tamper property). Usage: `./ezyplatform-backup --url https://admin.<host> --access-token-file token.txt --output <dir>`. This answers the plugin's open question about what the backup server is and materially strengthens the disaster-recovery story. *CLI/artifact-verified 2026-12-04: 0.0.5 halves server-side poll pressure versus 0.0.4 defaults; 0.0.4 added `restore-files --time-source downloaded` for compromise-resistant point-in-time file restores. Live pull/replication/restore remains unverified here — see [data-backup](data-backup.md) and [backup-restore](../backup-restore.md).* |
| `ezyplatform-scanner` | `0.0.1` | Verify platform/module files against signed market hash lists and scan live homes or `ezyplatform-backup` stores for threats. CLI-verified exit contract: 0 clean, 1 changed/unverified, 2 error; JSON output and custom trusted-market keys are supported. Not yet run against a real infected fixture here |
| `welcome` | `0.0.2` | Simple welcome theme (the default active theme on a fresh install) |
| `mail-server` | `0.0.2` | covered — see [mail-server](mail-server.md) (the exception: deep-dived despite being post-manifest; 0.0.2 targeted runtime delta documented) |
| `ezyplatform-disk-space` | `0.0.1` | utility listed in the market catalog, but absent from released-projects; artifact endpoint/provenance unresolved — see [marketplace release delta](../research/marketplace-release-delta-2026-12-15.md) |

### Paid plugins (18) — capabilities invisible to this catalog

| Package | Price | Category | Vendor description |
|---|---|---|---|
| `elearning` | $25 | e-learning | Online Learning Made Easy |
| `publishing` | $25 | website | Allow authors to publish posts |
| `stackask` | $25 | website | Question and Answer (StackOverflow-style) |
| `retail` | $25 | ecommerce | Retail theme |
| `fashion` | $25 | ecommerce | Fashion theme |
| `ai-skill-marketplace` | $25 | ai | Marketplace theme for AI agent skills |
| `ezysmashers` | $25 | game | Realtime MMO Game (incl. socket-app) |
| `community` | $50 | website | Connect, engage and grow your community |
| `story` | $150 | content | Build your story website |
| `official-shipping` | $150 | logistics | Official Shipping Management |
| `tournament` | $300 | event | Tournament theme |
| `logistics` | $300 | logistics | Logistics theme |
| `dropship` | $597 | logistics | Dropship theme |
| `zalo-sandbox` | $5 | sandbox | Zalo Sandbox Environment |
| `viettel-post-sandbox` | $5 | logistics | Viettel Post APIs |
| `code` | $5 | editor | Code editor (admin) |
| `enhancement` | $3 | utilities | Admin UI enhancement |
| `ezytank` | $5 | game | Multiplayer online tank game (incl. socket-app) |

**Consulting note:** several paid items fill gaps the free catalog flags as absences or partials — e.g. Q&A (`stackask`), e-learning (`elearning`), community forums (`community`), advanced logistics (`logistics`/`dropship`/`official-shipping`), and additional realtime games (`ezysmashers`/`ezytank`). When a user needs one of these verticals, the honest answer is "not in the free verified set, but a paid plugin exists — unverified by this repository."
