# Per-plugin deep-dive chain — branch and evidence protocol

Date: 2026-12-10  
Status: controlling process note for the post-EzyERP plugin research chain  
Scope: free plugins/themes in the December 2025 upstream release inventory, excluding EzyERP because its first deep-dive is already in the release-wave branch.

## 1. Chain rule requested by the repository owner

Each plugin/theme gets exactly one deep-dive PR. Each later branch must be created from the immediately preceding PR branch, and each PR must target that preceding branch as its base. Do not manually rebase the stack branches into one another; use the repository's normal stacked-PR workflow.

The chain starts from `devin/1796870019-ezy-release-research` (PR #55), because that branch contains the corrected EzyERP and statutory-baseline evidence needed by several downstream plugins.

## 2. Evidence standard for every plugin

A plugin deep-dive is not complete when its ZIP was merely inspected. The minimum evidence package is:

1. exact artifact coordinates: file name, size, SHA-256, module types, versions, dependencies, Java compatibility, class counts and route counts;
2. exact schema/migration review: every SQL file, every destructive statement, every unique index or missing uniqueness constraint, and upgrade-order consequences;
3. artifact-level behavioral reading of decisive services, validators, state machines, appenders, scheduled jobs, controllers and integration SPIs;
4. runtime verification in the isolated sandbox for behavior that can affect money, security, privacy, destructive data handling, legal evidence, or cross-plugin integration;
5. security/privacy boundary review, including authentication, feature granularity, server-side execution surfaces, PII exposure, hard deletes, audit history and secrets handling;
6. legal/regulatory boundary review where the plugin can create, transform, store or erase financial, tax, invoice, employment, personal or evidentiary data;
7. explicit separation of `runtime-confirmed`, `artifact-only`, `deployment-dependent`, and `unverified` claims;
8. unresolved questions in `docs/open-questions.md`; no guessing;
9. independent cross-checking sessions where feasible, but parent spot-checking of decisive claims before integration;
10. public-repository hygiene: no session links, credentials, tokens, private URLs, machine-local paths or private user information.

The iron rule remains: no claim without evidence. Runtime confirmation of behavior is not legal certification.

## 3. Ordered backlog

The first item is fixed because the accounting plugin is a shared financial kernel and directly affects EzyERP. The rest are ordered broadly by dependency and risk; the order may be adjusted before a branch is started if upstream releases or maintainer guidance change the priority, but the one-plugin-per-PR chain rule does not change.

| # | Plugin/theme | Rationale for position |
|---:|---|---|
| 1 | `accounting` | Shared financial kernel; voucher, ledger, balance, transfer, reporting and formula trust boundaries affect downstream commerce/ERP claims |
| 2 | `ecommerce` | Principal dependency of accounting and commerce plugins; orders, shops, balances, payment states and inventory semantics feed later runtime fixtures |
| 3 | `ezypayment` | Money movement and provider trust boundary; depends on ecommerce/accounting semantics |
| 4 | `ezydelivery` | Commerce fulfillment state machine; affects order/revenue/quantity evidence |
| 5 | `ezycrm` | Customer/debt/partner data; integrates with commerce financial reporting |
| 6 | `omnichannel` | Cross-channel order/customer synchronization; high data-consistency risk |
| 7 | `ezymarketing` | Campaign/customer data and commerce triggers |
| 8 | `ezyarticle` | Content foundation used by themes/content plugins; lower financial risk but broad blast radius |
| 9 | `ezyblog` | Builds on article/content semantics |
| 10 | `ezyseo` | SEO metadata, redirects and content rendering risk |
| 11 | `ezyrating` | User-generated content, moderation and integrity boundaries |
| 12 | `ezysupport` | Contact/support forms and PII capture |
| 13 | `consulting` | Business-form workflow and customer-data handling |
| 14 | `lucky-wheel` | Randomness, prize and abuse-control boundary |
| 15 | `task` | Shared task/scheduling semantics; can affect plugin automation |
| 16 | `ezyoa` | Organizational attendance/employee data; privacy-sensitive |
| 17 | `meeting` | Scheduling/user data and integration surface |
| 18 | `postgresql` | Infrastructure/database compatibility and migration risk |
| 19 | `data-backup` | Backup/restore correctness and destructive-restore risk |
| 20 | `logs-monitor` | Operational observability and sensitive log exposure |
| 21 | `sites` | Multi-site routing/configuration risk |
| 22 | `markdown` | Rendering/XSS/content pipeline boundary |
| 23 | `socket-monitor` | Runtime socket observability and operational access |
| 24 | `ezydefence` | Security-control plugin; must verify what protections are real versus nominal |
| 25 | `graphql` | API exposure surface, authorization and schema introspection risk |
| 26 | `ezyaccount` | Account/profile/user-data behavior |
| 27 | `ezymail` | Outbound mail trust boundary and template/secrets handling |
| 28 | `ezylogin` | Authentication/session/security-critical behavior |
| 29 | `mail-server` | Local mail infrastructure and secret/spam boundary |
| 30 | `file-manager` | File read/write/upload authorization and path traversal risk |
| 31 | `semi-theme` | Theme correctness, content rendering and frontend security baseline |
| 32 | `freestyle` | Reference/free-form theme behavior; migration target for content projects |
| 33 | `wordpress` | WordPress import/interoperability claims and migration risk |
| 34 | `ezyvector` | Vector storage/embedding dependency for AI plugins |
| 35 | `ezyai` | AI provider secrets, prompt/data egress and model integration boundary |
| 36 | `ezyrag` | Retrieval/data leakage and corpus ingestion boundary |
| 37 | `ezychat` | User conversations, privacy and real-time integration |
| 38 | `game-master-server` | Game server coordination and socket integration |
| 39 | `ezygame` | Game identity/session/runtime integration |
| 40 | `ezyblockchain` | Financial/adjacent asset integration; external-chain trust boundary |
| 41 | `ezyiot` | Device/external-event ingestion and operational risk |
| 42 | `ezyocr` | Document/image processing, privacy and external-service dependency |

## 4. Branch naming and PR metadata

Use `devin/<unix-seconds>-<plugin-slug>-deep-dive` for branch names. The first branch is `devin/1796907070-accounting-deep-dive`. Each PR description must state:

- the exact plugin/version analyzed;
- artifact hash and upstream source;
- what was runtime-verified versus artifact-only;
- destructive migration and backup requirements;
- security/privacy/legal boundaries;
- open questions and non-goals.

## 5. Lane use within the owner-approved limit

The owner limited concurrency to this coordinator plus at most three independent lanes, using Free lanes where available. Lanes may gather evidence independently, but their reports are not authoritative until the coordinator spot-checks decisive raw evidence. Conflicts must remain explicit in the final report rather than being averaged away.

## 6. Non-goals

This chain does not implement plugin fixes, does not certify legal compliance, does not modify production systems, and does not inspect paid artifacts without permission. It produces a public, evidence-disciplined research corpus that operators can use to decide whether and how to adopt each free plugin.
