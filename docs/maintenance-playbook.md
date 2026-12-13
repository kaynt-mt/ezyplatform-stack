## Logs-monitor operational controls (added 2026-12-11)

Before relying on logs-monitor:

1. **Treat access as privileged operator access.** Runtime proves a seller-only admin can read live logs and write webhook/retention settings; do not assume feature authorization.
2. **Control egress at the network/firewall layer; do not rely on an ingress reverse proxy alone.** `SlackLogbackAppender` connects directly from the application, arbitrary webhook URLs are accepted, and test delivery is real; loopback positive control proved the mechanism without external egress.
3. **Treat webhook URLs as visible secrets.** Settings HTML echoes the exact URL unmasked to users who can open the page.
4. **Never treat test 204 as immediate delivery proof.** Settings are cached/polled; runtime observed delayed activation. Verify asynchronously.
5. **Change-control retention reductions.** The scheduler deletes older matching log files after one minute and then every 1,440 minutes; deletion itself was not destructive-tested, but configuration is live.
6. **Use exact query parameters.** Correct names are `limit` and `beforeLineNumber`; omitting `limit` silently collapses scrollback to one line.
7. **Plan log backups separately.** Plugin state is settings plus files under `logs/`; database backup does not preserve log files and retention deletion has no plugin rollback.
8. **Restart after package removal when security posture matters.** Deleting settings/directories does not unload already-running appenders/classloaders in the live JVM.


# Maintenance playbook — upgrades, migrations, failure recovery

> **Track A — how-to / using / operating** *(mixed — primary A)*. Primarily an operational playbook for upgrade/migration/recovery. Its **default-OFF appender census** (§1b) is also a verified Track B evidence finding — see the Track B docs in the [docs index](README.md#the-two-research-tracks).

How to safely maintain a running EzyPlatform system: upgrade plugins/core, verify data before/after, roll back when things break. Synthesized from [backup-restore](backup-restore.md), [pilot-verification](plugins/pilot-verification.md), [test-report](plugins/test-report.md), [troubleshooting](troubleshooting.md) — plus dev-verified operational facts from the sandbox program.

**The sandbox-first pattern governs everything here: rehearse on a copy before touching the real system.** Every procedure below assumes you can afford to be wrong exactly once — on the rehearsal, not on production.

---

## 1. The core truths that shape all maintenance

| Truth | Consequence |
|---|---|
| **The volume trap** ([backup-restore](backup-restore.md#the-volume-upgrade-trap-read-before-any-restoreupgrade)): Docker populates a named volume only on first start | Redeploying a newer image does NOT upgrade an existing instance's files. "I deployed the new version" is not evidence the new version is running — verify the runtime version |
| Migrations run **once by filename** (`ezy_run_script_histories`) | Never edit a released migration file — it won't re-run and the edit does nothing. Add a new file. Rolling back code does NOT roll back applied SQL |
| **Appender/processor state is operator-controlled** (dev-verified 2026-11-30) | Renewal/marketing automation does not run unless the appenders are started — `GET /api/v1/settings/data-appenders` shows `started` per processor; state persists in `ezy_settings` across restarts. After any restore/migration, re-check these |
| **Most business automation is OFF by default** (full census 2026-11-30) | 176 appenders total, only 41 started out of the box — and the started set is almost entirely **search-index + keyword appenders** plus token renewal. Every piece of business automation — CRM portraits, analytics rollups, marketing execution, order expiry, delivery commissions — is default-OFF. See the census table below |
| Plugins carry transitive dependency closures | Upgrading one plugin may require its dependencies present at compatible versions; activation validates the closure (HTTP 403 `projectMissingDependencies`) |
| **Marketplace pins drift** (dev-verified: ecommerce 1.5.9→1.6.0, graphql 0.3.1→0.3.2 within one day; the stack's pins have since moved to match) | The marketplace serves *latest*, not your pinned version. `install-plugins.py` correctly refuses mismatches — do not bypass this check without reading the changelog. When the marketplace moves, verify the new version on the sandbox, then move the pin in `scripts/plugin-versions.tsv` — exactly what was done for ecommerce 1.6.0/graphql 0.3.2 |

---

## 1b. The default-OFF automation census (dev-verified 2026-11-30, 176 appenders)

**The single most important operational fact discovered in the deep-dive program: a fresh EzyPlatform install does almost no background automation.** What runs by default is search indexing, keyword indexing, admin-token renewal, and accounting report rollups — nothing customer-facing.

**ON by default (41):** the enumerated families are all `*_index`/`keywords` appenders (ecommerce×11, ezyarticle×5, ezyplatform×5, task×5, ezysupport×3, ezygame×2 = 31), `ezylogin_renew_admin_access_token` (1), `accounting_financial_report` + `accounting_quantity_report` + `accounting_account_balance_change_from_voucher` (3), `warehouse_product_quantity_from_operation` (1), `data_record_counts` (1), `ezyarticle_personalized_shared_feed_refill` (1) — **these itemize to 38; the remaining 3 are further index/keyword appenders across the same plugins not individually named here**. The exact 41-row list is reproducible live via `GET /api/v1/settings/data-appenders` filtered to `started:true` — treat that endpoint as the authoritative census, not this enumeration. (The 3 ezypayment subscription appenders show started on the sandbox only because they were manually started during verification — on a fresh install they are OFF.)

> **Version caveat — ecommerce 1.6.1+ (🫙 artifact-only, 2026-12-10):** the `warehouse_product_quantity_from_operation` and `ecommerce_product_quantity_change_from_order` bytecode no longer overrides `defaultStarted()` in 1.6.1/1.6.2, while it explicitly returned true in 1.6.0. The release-wave cockpit rehearsal did not verify these appenders, so treat the paragraph above as the verified **1.6.0-era** census, not proof of 1.6.1+ defaults. Check `GET /api/v1/settings/data-appenders` after any ecommerce upgrade before relying on native stock decrementing.

**OFF by default — business-critical automation that silently does nothing until started:**

| Plugin | Appenders | What you lose if never started |
|---|---|---|
| ezypayment (3) | `process_payment_subscription_order`, `expired_payment_subscription`, `request_payment_subscription` | **all subscription renewal automation** — no renewal payment requests, no expiry processing |
| ecommerce (21 of 32) | `expired_order`, `auto_approve_free_order`, `send_order_payment_request`, commission monthlies ×3, `delivery_orders` + index, geography indexes, `seller_commission_notification` | order expiry never fires (unpaid orders sit forever), free orders don't auto-approve, **no payment requests sent**, commissions never settle |
| ezymarketing (all 18) | campaign/segment/ad indexes, `conversion_events`, mail-open/click incrementers, cost posters | **the entire marketing engine** — no statistics, no conversion recording, campaign counters frozen |
| ezyrating (all 22) | journey rollups ×8 (incl. mail-click/order attribution), statistics ×6, realtime snapshots, backfills | **the entire analytics platform** — every journey/attribution table stays empty |
| ezycrm (all 10) | `customer_portrait` + backfill + watcher + statistic, `user_event_from_order`, subscriber + notification | no RFM portrait computation, no commerce-driven customer events, no subscriber notifications |
| ezydelivery (8 normal data appenders + custom notification handler) | seller commissions, expense-ledger entries, paid-debt processing, order-code keywords, status propagation, vehicle/ViettelPost synchronization; custom new-item notification has separate start semantics | no commission settlement, no ledger/debt automation, no status propagation — and enablement order can move money-adjacent state |
| ezychat (4) | `chat_reminder`, `online_history`, channel/profile indexes | scheduled reminders never fire, presence analytics empty |
| ezymail (2) | `gmail_api_access_token_refresh`, `update_mail_recipient` | **Gmail OAuth tokens expire and mail stops sending** — the silent mail-death scenario |
| ezyoa (3) | user/service indexes, `oa_user_message_notification` | OA message notifications undelivered |
| meeting/ezyaccount/ezyai/misc | indexes + link appenders | degraded search/automation in those plugins |

**Operational procedure — post-install activation checklist:**

```
1. GET /api/v1/settings/data-appenders  → inventory what exists
2. For each business capability you intend to use, start its appenders:
   PUT /api/v1/settings/data-appenders/{name}/start   → 204
3. Persisted in ezy_settings — survives restarts (verified)
4. Re-verify after every plugin install/upgrade/restore — new appenders
   arrive default-OFF and restores may reset state
```

**Do NOT blindly start everything:** some appenders are backfills (one-shot historical computation), some duplicate work in setups that don't use the feature, and the commission-settlement appenders move money-adjacent state — start what your operating model actually uses, document the choice.

---

## 2. Pre-upgrade verification (before touching anything)

**Capture the baseline — you cannot detect regression without a "before" picture:**

```powershell
# 1. version inventory — what is actually running (not what you think is running)
# runtime version, not image tag:
docker compose exec -T ezyplatform sed -n 's/^ezyplatform\.version=//p' /app/ezyplatform/settings/platform.properties
# per-plugin installed versions:
docker compose exec -T ezyplatform bash -lc 'for d in admin/plugins/*/ web/plugins/*/; do echo "$d: $(grep ^version= $d/module.properties 2>/dev/null | cut -d= -f2)"; done'

# 2. migration state
echo "SELECT module_name, COUNT(*), MAX(created_at) FROM ezy_run_script_histories GROUP BY module_name;" | docker compose exec -T mysql bash -lc 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -N 2>/dev/null'

# 3. appender states (which processors are running)
curl.exe -s -H "Authorization: Bearer $token" "http://<admin>/api/v1/settings/data-appenders?size=200" | python -c "import sys,json; [print(x['name'],x['started']) for x in json.load(sys.stdin)]"

# 4. data baseline — row counts of business-critical tables
echo "SELECT 'orders', COUNT(*) FROM ecommerce_orders UNION SELECT 'users', COUNT(*) FROM ezy_users UNION SELECT 'subscriptions', COUNT(*) FROM ezypayment_payment_subscriptions;" | docker compose exec -T mysql bash -lc 'mysql -u"$MYSQL_USER" -p"$MYSQL_PASSWORD" "$MYSQL_DATABASE" -N 2>/dev/null'

# 5. fresh backup — database + volume, matched pair (procedure in backup-restore.md)
```

---

## 3. Plugin upgrade procedure

### Sandbox-first rehearsal (the pattern)

1. **Rehearse on a copy**: restore the production backup onto a scratch compose project (procedure in [backup-restore.md](backup-restore.md) — the Restore section). This copy is disposable.
2. Perform the upgrade on the copy first. Record every step and every anomaly.
3. Only then repeat on the real system, with the rehearsal notes in hand.

### The upgrade itself

For a marketplace plugin (e.g. ezypayment 0.2.5 → newer):

```
1. Read the changelog if one exists (marketplace project page). If no
   changelog exists, treat the upgrade as higher-risk: inspect the new
   artifact's migration scripts before installing.
2. Upload/install the new version through the admin installer or cli.sh.
   - Versioned upgrades do NOT need deactivate/delete first (pilot-verification §3)
   - NEVER re-upload the same version expecting changes — same-version uploads
     do not replace installed JARs (pilot-verification evidence)
3. Activation is asynchronous. Poll ALL of these before declaring success:
   - admin/plugins|web/plugins/<name>/module.properties shows the new version
   - startup logs registered the expected routes (grep 'add mapping uri')
   - new migrations appear in ezy_run_script_histories exactly once
   - the plugin's smoke routes return expected results
4. Verify data survival: row counts from step-4 baseline unchanged (or
   intentionally changed); spot-check critical rows render correctly
5. Re-check appender states — upgrades may register new processors
   (default-off) or reset states
```

### Plugin update failure modes (from pilot-verification + test-report + sandbox evidence)

| Failure mode | Signature | Response |
|---|---|---|
| Same-version upload silently no-ops | version unchanged in module.properties despite "successful" upload | always bump version; this is platform behavior, not a bug you can fix |
| Migration fails mid-chain | plugin tables missing columns; startup errors in admin-server.log | restore backup; fix migration; retry on copy. Never hand-edit applied migrations forward |
| Dependency validation fails | HTTP 403 `projectMissingDependencies: X` at activation | install/activate dependencies first, in order — the platform validates the transitive closure |
| Parallel Admin/Web startup race | missing-table errors in first-boot logs, requests fail transiently | wait for both lanes fully up, retry — test-report documents this as a first-boot artifact, not corruption |
| CLI download intermittent failure | `NoSuchFileException` for `.zip.downloading` | retry CLI, or use admin-route install with verified signature — do NOT use Upload Project (no signature verification) |
| Theme cache desync after switching | stale theme active flags in `.runtime` cache | the installer script handles this; manually: clear cache entries for themes without modules |
| Plugin routes 404 despite "active" | plugin activated but platform not restarted | activation requires restart — `docker compose restart ezyplatform`, wait for both lanes |
| Mount-prefix confusion | `/api/v1/x` returns HTML error page but everything looks correct | the API actually lives at `/<plugin>/api/v1/x` — dev-verified across ezypayment, ezyoa, ezymarketing, ezymail, ezycrm, task, meeting; check the deep-dive for the correct prefix |

### December 2026 commerce-chain rehearsal notes (runtime-verified)

The 2026-12-10 isolated cockpit rehearsal upgraded `ecommerce 1.6.2`, `ezypayment 0.2.6`, `accounting 0.3.9`, `ezyerp 0.0.4`, and `ezyarticle 1.5.9` together on core 1.6.3. Operational lessons:

- the first combined install failed transiently with `cli.sh` exit 137 on a swapless host, then a targeted `--only ezyerp` retry succeeded; prefer dependency-ordered staged installs or add swap for large commerce-chain upgrades;
- configure EzyERP GL bank accounts **before** starting order GL appenders: documents created before the bank account existed stayed `DRAFT` and could not be posted (`bankAccountId required`);
- configure the separate ecommerce bank, shop bank account, and SePay `bankId` before expecting `/checkout/sepay` to render; otherwise buyers see a generic “Not found”;
- saving SePay settings invalidates checksums for already-open/pending payment pages; create a fresh payment URL (including the required `message` field) before asking the buyer to retry;
- accounting 0.3.9's voucher→ledger appender may advance while writing zero ledger rows unless accepted entry types are registered; verify actual rows, not just appender progress.

These are operational facts, not approval for wholesale pin adoption: stock appenders/inventory cutover, migration behavior, real SePay webhooks, ERP approval/contract/e-invoice paths, and GL repair remain open. Full evidence: [runtime-cockpit-release-verification-2026-12-10](research/runtime-cockpit-release-verification-2026-12-10.md).

### Accounting 0.3.9 operational guardrails (artifact + isolated-runtime evidence, 2026-12-10)

Accounting 0.3.9 must be upgraded and operated more conservatively than a normal plugin because it is the shared financial kernel:

- before upgrading from 0.3.8 or earlier, dump `accounting_invoices`, `accounting_voucher_invoices` and the full database outside the platform. The 0.3.9 migration runs bare `DROP TABLE IF EXISTS` for both invoice tables and removes their code paths; isolated runtime rehearsal confirmed filename-keyed re-execution destroys seeded pre-upgrade rows. There is no in-plugin archive or rollback;
- rehearse migration order/final DDL on a copy. `alter_tables_1.sql` rebuilds report/account-balance keys and `alter_report_tables.sql` backfills quantity-report structure; boot success alone is not evidence that indexes, unique keys or rows survived correctly;
- treat accounting as operational money movement, not statutory accounting. Keep statutory vouchers/invoices/books in EzyERP or an external accounting system with independent retention;
- restrict the broad `accounting` admin feature to a very small fully trusted group because formula editing is server-side Mozilla Rhino JavaScript editing; validation itself executes the formula, and runtime probes confirmed Java host-object expressions pass validation;
- explicitly inspect `GET /api/v1/settings/data-appenders` after install/upgrade. Runtime rehearsal confirmed only voucher→balance-change, financial-report and quantity-report appenders start on a fresh install; the transaction processor, account creation and most order/ledger/quantity source appenders are off unless deliberately started, so approved vouchers can sit PENDING silently. Copy misspelled setting keys such as `accounting_aleadger_entry_*` verbatim;
- never allow ordinary finance operators to create vouchers with a client-supplied lifecycle status; runtime rehearsal confirmed `status:"APPROVED"` at creation bypasses approval and mutates downstream balances. Reject direct-status creation at proxy/API-gateway level if the vendor does not fix it;
- treat invalid entity types/accounts as corruption risks: runtime rehearsal confirmed blank/zero entity fields are accepted for RECEIPT/PAYMENT because their handler subclasses are not registered as singletons, and missing accounts produced negative/shared phantom `account_id=0` balance rows;
- do not cancel ledger entries or balance changes as routine correction without understanding processing state: artifact logic can create inverse-only effects if the original was not processed first;
- do not rely on voucher `approved_by_*`/`approved_at` columns as approval evidence; runtime rehearsal confirmed endpoint approval leaves them unset. Use voucher history plus external immutable logs;
- do not hard-delete ledger master data, tax rates or payment terms without checking downstream references; most catalog deletes are hard deletes with no history.

Detailed evidence and residual runtime matrix: [accounting-deep-dive-2026-12-10](research/accounting-deep-dive-2026-12-10.md).

### EzyERP Vietnamese statutory-operation guardrails (artifact-derived, 2026-12-10)

Do not treat EzyERP 0.0.4 statutory output as filing-ready by default. Before any real payroll, tax, or accounting use:

- manually review legal master data every legal-effective-date boundary; for current post-2026-07-01 payroll correct the vãng lai PIT threshold to `5,000,000₫/lần` until the vendor ships a migration, but do not treat that parameter fix as sufficient because artifact payroll tests withholding on monthly aggregate rather than each payment instance. Multi-payment months require external per-payment review. January–June 2026 is transition-sensitive: NĐ253 Article 70(2) preserves filings made under prior texts and adjusts them in 2026 annual finalization, so do not rewrite historical Jan–Jun treatment without a payroll-specific legal review. Externally validate dependent registration/duplicate claims, medical/education deductions under NĐ253 Article 49, contract-duration-driven PIT/insurance eligibility, insurance salary floors, and statutory 14-day exceptions. Do **not** change regional minimum-wage dates — artifact values already match Nghị định 293/2025 (`2026-01-01`);
- have a Vietnamese accountant review generated VAT/CIT declarations against the current Luật108/NĐ252/TT89/TT90 framework, not the repealed TT80/TT94 frame; configure PIT period/deadline rules before relying on the tax workflow because they are not seeded. The CIT form uses current-period rather than prior-period revenue for rate selection in runtime rehearsal and emits important adjustment fields as zero; quarterly provisional CIT and provincial allocation are not automated; the separate Luật09/NĐ141 ≤1b exemption and NQ43/NĐ398 30% reduction must be calculated externally. Prepare Nghị định 174 Mẫu 01 externally whenever reduced-rate VAT items are sold because the artifact does not generate that mandatory appendix. Do not use artifact TT99 B01/B02/B03 output as statutory TT99 financial statements; reconcile TT133 B02 mã23 and TT99 B02 mã24 interest detail externally because artifact formulas capture only interest contra 335 and can omit direct cash/bank postings, and TT99 artifact numbering/name is itself wrong for that detail. TT58/2026 is an additional missing micro-enterprise regime, but TT58 Article 4(3) allows micro-enterprises to elect the small-and-medium regime consistently in a financial year. Externally review inventory-costing edge cases because FIFO/SPECIFIC fallback quantities silently use moving average; absence of retail-price/standard-cost methods is not itself a TT99 deviation when the enterprise correctly chooses specific-identification, weighted-average or FIFO, but it is a capability gap for enterprises whose policy requires one of those two TT99-listed methods. Compute doubtful-debt provisions and original-due-date aging outside the artifact, precompute fixed/variable overhead plus normal-capacity allocation before relying on product costing, leave fixed-asset residual values at zero and externally day-prorate start/disposal months until the vendor remediates depreciation, and externally inventory/reconcile foreign-currency monetary items because artifact revaluation omits several statutory account types, cannot distinguish non-monetary advances, and supports only one rate per currency-period. Do not treat generated B09 as a complete note because it lacks mandatory narrative disclosures. Do not adopt TT99 without a separate accountant-reviewed opening-balance migration because the artifact has no Article 29 conversion workflow and runtime rehearsal confirmed wrong mappings import silently while detailed conversion is rejected in the seeded chart; the manual detail-rule escape path exists but is unguided, so conversion mappings/detail rules require written accountant review before import. Forbid unpost/edit correction flows in production unless immutable external audit evidence exists because the artifact does not itself preserve full posted-content traces required by TT99 Article 28; have the accountant issue/approve internal rules for any customized simplified electronic-book forms instead of assuming Appendix III paper-layout conformity;
- confirm the real external e-invoice/e-filing/social-insurance provider and process first — the free artifact ships only manual/sandbox providers, so statutory production submission is not turnkey evidence; use artifact PIT/BHXH exports only as drafts until HTKK/BHXH schema acceptance is proven, externally validate dependent annex identity/registration data and certificate trust, and retain portal submission receipts independently; force/review the delivery revenue trigger, externally allocate deferred/multi-period revenue and installment interest, validate sell-contract milestones manually, and compute provisions/warranties outside the artifact before relying on revenue or expense recognition; externally classify current/noncurrent balances, fixed-asset disposal cash flows, cash equivalents, and indirect cash-flow adjustments before relying on generated statements because artifact formulas lack maturity dimensions and have confirmed classification gaps; treat artifact VAT/CIT declaration output strictly as a draft worksheet: runtime-exported XML is a generic envelope with empty taxpayer header fields and a repealed `80/2021/TT-BTC` label for post-2026-07-01 periods, not current TT89 authority-schema XML; externally calculate quarterly provisional CIT and the NĐ252 Article 24 80% exposure, prepare loss carry-forward/adjustment/allocation appendices, verify Law-67 tier year and prior-year revenue basis manually because runtime rehearsal proved the artifact uses current-period revenue, correct VAT adjustment rows outside the artifact, and file through validated HTKK/portal tooling rather than artifact XML; never use artifact “cancel” for an issued invoice as a legal correction because current TT91/NĐ254 requires notification/adjustment/replacement evidence and retention integrity; runtime rehearsal confirmed cancellation succeeds, duplicate issuance/duplicate invoice numbers are accepted, bogus invoice files are accepted, adjustment endpoints are absent, issuance overwrites operator-entered GL tax-row invoice references, and cancellation blanks those fields. Do not rely on artifact e-invoice records alone because they lack item-unit/decimal payload support, persisted item lines, seller snapshots, MCCQT storage, adjustment/replacement linkage, transmission-state controls, `01/BK-ĐCTT`/`06/ĐN-PSĐT` workflows, and XML validation; validate social-insurance `D02-LT`/`TK1-TS`/`TK3-TS` files against the production portal/I-VAN schema before relying on sandbox acceptance;
- handle employee advances, advance settlement aging and negative-cash enforcement externally until vendor support exists; runtime rehearsal confirmed negative cash is warning-only rather than blocking. Reconcile bank-statement matches manually because matching quality is unverified; restrict GL unpost/delete permission because runtime rehearsal confirmed a formerly posted voucher can be unposted and deleted end-to-end while orphan history cannot reconstruct line/account content; also restrict payment-offset deletion because allocation deletion is a hard unaudited delete that fully reverts balances; keep independent immutable audit logs/backups;
- reconcile GL receipt/payment documents against accounting vouchers after posting/regeneration; runtime rehearsal confirmed normal-path APPROVED→REVOKE_APPROVAL voucher status transitions, but the accounting plugin ledger still wrote zero rows for GL-generated RECEIPT vouchers, the side effect is warning-only after commit, has no visible retry/outbox or uniqueness guard, and runtime rehearsal confirmed manual-voucher reverse posting is absent even when the exposed setting is enabled;
- execute period-close steps in order, preview and reconcile POSTED document/entry counts after each step, and lock the period only after all prerequisite closing steps complete;
- maintain an external legal-parameter change log because seeded rates/brackets/wages are inserted only when tables are empty and are not automatically migrated on upgrade.

Detailed evidence: [ezyerp-vn-accounting-deep-dive-2026-12-10](research/ezyerp-vn-accounting-deep-dive-2026-12-10.md).

### EzyERP 0.0.6 production-costing guardrails (targeted runtime evidence, 2026-12-13)

Do not install or adopt `ezyerp 0.0.6` for inventory/product costing yet. Isolated runtime rehearsal confirmed the integrated month-end production-order path omitted positive direct material cost, rewrote finished receipt entries down to scrap-plus-labor-only values, and left aggregate stock balances unreconciled. Before any upgrade rehearsal, require a fixed-version test proving MATERIAL_ISSUE/MATERIAL_RETURN GL generation, correct 621→154 cost accumulation, reconciliation between stock ledger/cost layers/aggregate balances/GL inventory accounts, and a clean cancellation/reparenting case.

Other mandatory compensations until upstream remediation: disable negative stock or reconcile it explicitly; treat FIFO/SPECIFIC uncovered-layer fallback as noncompliant for affected quantities; externally compute fixed/variable overhead, normal-capacity allocation, and abnormal 621/622 transfers to 632; do not use the no-cost-reduction scrap mode for manufacturing scrap without accountant-approved rationale; restrict SCRAP_RECEIPT items to BOM-declared outputs procedurally; isolate ZK_PUSH devices at network level because approved serials have no protocol shared secret. Full evidence: [ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13](research/ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md).

Operational-asset expansion guardrails: do not run the `0.0.6` migration blind — scratch SQL proves fresh `inventory.sql` plus `alter-tables-4.sql` duplicates `sellable`; rehearse both fresh install and real old-schema upgrade before use. Do not treat an asset-count item marked `DOCUMENT_CREATED` as resolved until the linked correction document is completed/posted and still exists. Reject cross-branch scans unless upstream implements a real inter-branch workflow. If allocation confirmation is enabled, manually reconcile every rejection because rejection does not restore asset availability/custody; preferably implement/verify receiver self-service before relying on the control. Do not use the stock count print/export as a statutory fixed-asset inventory minute unless quantity + original cost + remaining value are separately compiled and accountant-approved. Reconcile requested vs created card ids after accounting-to-asset conversion. Full evidence: [ezyerp-0.0.6-operational-asset-statutory-deep-dive-2026-12-13](research/ezyerp-0.0.6-operational-asset-statutory-deep-dive-2026-12-13.md).

---

## 4. Core version upgrade procedure

Core upgrades differ from plugin upgrades: the binaries live in the volume.

```
1. Full backup (database + volume, matched pair) — non-negotiable
2. Rehearse restore + upgrade on the copy FIRST
3. The in-app upgrade path: the platform ships staged core updates —
   POST /api/v1/platform/install applies a staged update
   (ezy-plugin.py documentation; verify current procedure against the
   official docs for your target version)
4. The volume rule applies: if you upgrade by swapping images, existing
   volumes keep old binaries — the runtime version check in up.sh exists
   precisely to catch this (version mismatch = warning, not silent success)
5. After upgrade: full verification pass — versions, migrations, appenders,
   data baseline, plus a behavior smoke pass over business-critical flows
   (login, one order, one admin operation)
```

---

## 5. Rollback paths — honest assessment

| What broke | Rollback path | Caveats |
|---|---|---|
| Plugin code (no new migrations applied) | reinstall older ZIP + restart | verify version in module.properties after |
| Plugin code + migrations applied | **database restore required** — reinstalling the old ZIP does not un-apply SQL | this is why pre-upgrade backup is non-negotiable; migrations are one-way |
| Core upgrade | full restore of the matched backup pair onto wiped volumes | the most expensive rollback; rehearsal is the mitigation |
| Data corruption without structural change | targeted SQL repair OR selective table restore | requires knowing exactly what changed — another reason for the row-count baseline |

**The rollback rule:** you can only roll back to a state you actually captured. Backup + version inventory + migration history + appender states + row counts = the minimum capturable state.

---

## 6. Backup verification (a backup you never restored is not a backup)

From backup-restore.md and pilot-verification §4, verified practice:

- **Test restore quarterly** onto an isolated compose project: new empty volumes, extract volume archive before first platform start, start MySQL alone, load dump, then start platform.
- Verify after restore: plugin versions, migration rows, login behavior, media bytes (media needs the matched DB+volume pair — either alone is insufficient), encrypted settings readable (encryption-keys.txt is in the volume — lose it and encrypted data is dead even with a perfect DB backup).
- Backups contain password hashes, tokens, private media — treat as sensitive material: outside git, access-controlled, encrypted at rest.

---

## 7. Post-maintenance verification checklist

```
[ ] runtime version matches target (platform.properties, not image tag)
[ ] every plugin's module.properties version matches expectation
[ ] ezy_run_script_histories: new migrations exactly once, no missing chain entries
[ ] appender states match pre-maintenance baseline (or intended changes)
[ ] row counts match baseline (or intended changes explained)
[ ] smoke: admin login, one web-user login, one business-critical read,
    one business-critical write in a test record
[ ] logs: no new ERROR/BeanCreation failures in admin-server/web-server
[ ] for payment-relevant systems: appenders actually processing —
    check page_token advancement in ezy_settings over time, not just started=true
```

---

## 8. Operational health monitoring (dev-verified failure modes)

> **Companion doc:** [observability.md](observability.md) — the observability machinery itself:
> the **real liveness endpoint** (`/management/health-check`, unauthenticated 204), the **real
> `/management/*` metrics surface** (cpu/memory/disk/threads/request-per-second/route-inventory),
> the **200-HTML catch-all trap** that makes naive probes on guessed paths lie, and the
> **logs-monitor remote log API** (the real remote-observability win). Read it before building any
> monitoring — this section covers *what* to watch, that one covers *how the machinery works*.

The silent-failure risks worth monitoring, from infrastructure-vietnam §8.6 + sandbox verification:

| Risk | Detection |
|---|---|
| Automation appenders silently stopped | periodic check of `/api/v1/settings/data-appenders` — alert on `started=false` for processors you depend on. **Verified default-off**: ezypayment's 3 renewal appenders, marketing executors; ezylogin token renewal is on by default |
| Appenders running but stuck | watch `*_appender_page_token` values in `ezy_settings` — they carry `updatedAt`; a stuck processor shows a frozen timestamp |
| Mail silently unconfigured | send-test-mail endpoint exists per provider (`POST /ezymail/api/v1/settings/mail-delivery-services/{code}/send-test-mail`) — use it in ops checks; verified risk: no startup warning when mail is unconfigured |
| Webhook ingress silent failure | payment verify endpoint logs `paymentVerifyCallIp`/`paymentVerifiedCount` meta — monitor these counters when reconciliation is live |
| ezysupport host-control surface exposure | the nginx/certbot/crontab APIs exist — verify admin role granularity restricts them (OQ-007 open) before granting broad admin access |


---

## 8.1 Ecommerce 1.6.2 operational emergency checks (2026-12-10)

Runtime evidence in [research/ecommerce-deep-dive-2026-12-10.md](research/ecommerce-deep-dive-2026-12-10.md) shows three severe customer-facing behaviors in ecommerce 1.6.2. Until upstream fixes land, treat these as mandatory operational checks before exposing a shop:

1. **Do not expose quick checkout without a compensating control.** `POST /api/v1/products/{productCode}/orders/create` can correlate an existing customer by bare email/phone and, with ezylogin present, issue that customer's session cookie to the unauthenticated caller. Disable or protect the route itself at the reverse proxy/WAF until upstream validates credentials; merely hiding the quick-order UI does not close the public endpoint.
2. **Enable stock appenders deliberately and verify page-token advancement.** Fresh installs leave stock decrement/restock off. Enabling later starts from the latest existing order-history id, so historical already-approved orders are not retroactively decremented. Reconcile stock before enabling.
3. **Audit statuses and totals.** Search for non-enum order statuses, mirrored `payment_status` values, quantity>1 quick orders whose total equals one unit price, deleted-order orphans and arbitrary client delivery fees. These are integrity-repair/audit tasks, not routine cleanup.
4. **Upgrade rehearsal is mandatory.** Schema has no foreign keys and warehouse migration history includes destructive drops without visible backfill. Rehearse old-version upgrade on a copy before production.

---

## 8.2 Ezypayment 0.2.6 operational emergency checks (2026-12-10)

Before enabling or relying on subscription payments:

1. Start all three appenders explicitly and verify actual processing evidence, not only `started=true`: `ezypayment_process_payment_subscription_order`, `ezypayment_expired_payment_subscription`, `ezypayment_request_payment_subscription`. Fresh installs leave them off; in the 2026-12-10 sandbox the flags were not observed to hot-start within ~70 seconds, while restart caused execution. Do not assume a fresh install activates paid subscriptions.
2. Verify payment-service secrets are nonblank, unique per provider, rotated, and not exposed in browser/client configuration. Ecommerce activation does not enforce secret readiness. The simple whitespace-only blank-secret fail-open probe was runtime-refuted, but blank secrets still provide no meaningful authentication and are unsupported.
3. Treat bank checkout pages as weak integrity surfaces until upstream fixes them: restrict access where possible, monitor cross-user order-id access, and never manually approve solely because a buyer presents QR/payment-page evidence.
4. After any 0.2.5→0.2.6 upgrade, manually verify `index_creator_user_id_status_id` exists on `ezypayment_payment_subscriptions`; the same-filename migration can silently skip it.
5. Reconcile webhook/payment state operationally: duplicate/replayed callbacks are not controlled by a durable provider-event idempotency key, and a keyed wrong-amount callback can move a real order to PAYMENT_ERROR. Compare ecommerce orders, payment metadata, subscription expiry/history, and provider dashboards before manual correction; use correct-amount retry evidence before treating PAYMENT_ERROR as final.
6. Before deleting a payment plan, export it and search subscriptions for references. Deletion is a hard delete without a usage guard/history row.
7. After enabling automation, audit actorless history rows (`by_admin_id=0`, `by_user_id=0`) and incorrect `method_call` provenance before treating histories as audit evidence.


---

## 8.3 Ezydelivery 0.7.9 operational emergency checks (2026-12-10)

Before using ezydelivery for real freight or customer debt:

1. **Treat HTTP failure as ambiguous for declaration.** Runtime confirmed declaration can persist a delivery order/order lineage and then return 500. Reconcile by delivery order code/id before retrying; blind retry can rewrite lineage to a fresh order and orphan the original order.
2. **Configure master data before opening scan/declaration lanes:** default shop, country-matched warehouse, receiver data, currencies and delivery-service settings. Empty warehouse selection caused the runtime-confirmed partial-write 500.
3. **Set a positive max-days prefix value explicitly.** In 0.7.9 zero/unset bypasses the new stale-prefix cutoff; it does not disable prefix lookup.
4. **Verify accounting account provisioning before allocation.** Freight debt uses accounting DEBIT entries and Rhino formulas. If CREDIT/DEBIT accounts are missing, allocation can succeed while net customer debt never changes. Audit pending changes against account id `0`.
5. **Treat carrier callback keys as production secrets.** GHTK/ViettelPost/247Express use shared-secret equality rather than payload signing. Restrict ingress where possible, rotate keys, and audit callback histories. Do not rely on webhook-secret rotation for GHTK because the compared value is the client key.
6. **Do not enable financial/status appenders blindly.** Paid-debt dedupe is ineffective, status propagation starts from historical token zero, and commission logic depends on current-vs-history order status. Rehearse appenders on a copy and verify exact row effects before production enablement.
7. **Restrict shipping-request conversion and weight-correction permissions until runtime-verified.** Artifact evidence indicates bogus delivery-method fallback can mark items DELIVERED, zero weight is accepted, and multi-delete cleanup can be incomplete.
8. **Back up before migration.** Ezydelivery rebuilds primary keys on three tables and adds an index to core `ezy_users`; there are no down migrations.

## 8.4 EzyCRM 0.6.3 operational emergency checks (2026-12-10)

Before using ezycrm for real customer data, subscriber intake or event operations:

1. **Treat `ezycrm_customer_histories` as credential-bearing.** Runtime/artifact evidence confirms password hashes and activation keys are copied into customer-history rows even though the curated admin history response omits them. Restrict SQL, backup, replica and export access accordingly; do not treat CRM history as ordinary analytics data.
2. **Never use customer PUT as a patch API.** Runtime confirmed `{}` returns 204 while null-wiping fields. Writers must send complete desired customer state or use a controlled intermediate projection.
3. **Validate pipeline vocabularies externally.** `type`, `customerStatus`, `leadStage` and `lifecycleStage` accept arbitrary strings; enforce allowed values in upstream forms/integrations until plugin validation exists.
4. **Do not enable appenders wholesale.** All 10 concrete operational appenders are off by default for a reason: subscriber assignment can mass-mark non-deleted users as subscribers, keyword indexing replicates PII, and order-event processing full-backfills historical order data. Enable only after a written per-appender rollout decision.
5. **Treat subscriber intake as identity/role creation, not consent proof.** The endpoint accepts only email and creates archived users plus subscriber roles. Store independent consent evidence if the business needs it.
6. **Rehearse migrations before upgrade.** Some scripts drop columns/indexes and the customer-data value-size script was edited in place across versions; fresh and upgraded installs can diverge. Backup and compare schema/data on a copy.
7. **Do not rely on web event/check-in flows.** Web event/participant/check-in controllers are artifact-dead on stock installs. Rehearse admin event creation separately because runtime observed a persistence `ConstraintViolation` for a minimally valid event payload.
8. **Audit keyword indexes and exports as personal data.** Customer indexing can copy phone/email/tax/company/invoice fields into search indexes; retention/deletion must include derived indexes, not only CRM tables.

---

## 8.5 Omnichannel 0.0.4 operational emergency checks (2026-12-10)

Before enabling external publishing or marketing-event exports:

1. **Keep both background loops off until credentials/consent/recovery are decided.** Fresh-install channel booleans default false and both loops default off. Enabling a channel with blank or invalid credentials can consume and permanently drop conversion events because provider failures are swallowed per row while the cursor advances.
2. **Do not expect historical backfill.** First enablement initializes user-action/order cursors at the current maximum ids; existing rows are skipped. New rows during downtime are picked up later from the persisted cursor.
3. **Treat Facebook/GA4 URLs as secret-bearing.** Facebook pixel and GA4 collection credentials travel in URL query strings. Audit reverse-proxy, access-log, APM and error-reporting redaction before storing real tokens.
4. **Create strong platform encryption keys before saving tokens.** Omnichannel uses password-setting interfaces for Facebook/TikTok/GA4 secrets, but no omnichannel re-encryptor is visible; protection and rotation depend on core key custody.
5. **Do not casually probe the send-user-action stop/restart endpoints in production.** Artifact evidence shows a blocking stop-future design, and runtime observed restart produce no response within 8 seconds twice while the server stayed responsive. Test only in a sandbox with client-side timeouts/thread dumps until the exact mechanism is fixed or characterized.
6. **Assume failed conversion sends and failed auto-posts are skipped, not retried.** Monitor logs/provider delivery externally; manually replay or repost if business continuity matters.
7. **Treat attribution as degraded until the cookie defect is fixed.** Facebook/TikTok read `_ga` rather than `_fbp`/`_ttp`; correct browser click cookies are not consumed.
8. **Implement consent/data-minimization outside the plugin or keep exports disabled.** Email/phone are hashed, but IP, user agent, behavior/order data and TikTok user UUID still leave the platform, and plugin handlers do not populate available opt-out/limited-data-use fields.
9. **Validate auto-publish date configuration externally.** Status/cron are validated but published-from date is not; an invalid date blocks auto-publication in scheduler logs. Sparse settings PUTs can also clear secrets or disable booleans because they are replacement-style writes.

---

## 8.6 EzyMarketing 0.3.8 operational emergency checks (2026-12-10)

Before enabling campaigns, dynamic segments, workflow scripts or ads:

1. **Treat `campaigns_management` as database-read-equivalent.** Runtime confirmed dynamic segments execute arbitrary JPQL SELECTs and can read credential-shaped user fields. Do not grant this feature to ordinary marketing operators until upstream constrains query content.
2. **Treat `workflows_management` as server-code-execution-equivalent.** Workflow step scripts reach core JavaScript execution and save without parse validation. Restrict authoring to the same trust level as server administrators.
3. **Audit short URLs immediately.** Search for non-`http(s)` schemes, unrecognized statuses that still redirect, and unexpected internal targets; whether valid INACTIVATED rows are blocked remains unverified. Keep redirection method immediate unless intermediary mode is required; intermediary mode can cause server-side metadata fetches of stored targets.
4. **Do not casually probe workflow executor restart in production.** Runtime observed marketing executor restart produce no response within 8 seconds once while follow-up restart succeeded; test only in a sandbox with client timeouts/thread dumps.
5. **Do not assume configured marketing automation is running.** All 18 ezymarketing background processors are default-off, and the two workflow executors are a separate control plane. Enable deliberately, then verify page tokens/statistics/logs rather than settings alone.
6. **Verify ezyrating and its journey-order processing before trusting attribution.** Marketing ad-click/order attribution consumes ezyrating histories and is gated by ezyrating cursors. A green ezymarketing appender can still produce no attribution if ezyrating is absent or behind.
7. **Back up before upgrades from older versions.** Migration scripts drop legacy per-IP ad tables/columns and mutate ezyrating/ecommerce/core indexes; there are no rollback scripts.
8. **Enforce conversion and campaign vocabularies externally.** Runtime proved bogus campaign/workflow/short-url statuses persist and exact conversion replay is idempotent, but arbitrary tracking-code attribution can distort campaign economics. Audit conversion events by user/tracking code before using ROI reports.
9. **Treat marketing tables and ezyrating click/action history as behavioral personal data.** Conversion events, ad clicks, workflow logs and session attribution include user ids, IP/user-agent/referrer, behavioral events and timing. Establish consent/retention/deletion controls outside the plugin until upstream provides them.
10. **Reconcile ERP contract charges against marketing daily costs.** Artifact evidence shows deterministic ERP charge keys but marketing cost mirroring does not independently dedupe by charge key, and sell-contract currency mismatch can suppress both ERP charge and fallback cost. Do not treat either side as complete billing evidence without comparing ERP charge rows, marketing daily costs, ad contract status and accounting vouchers.

---

## 8.7 Ezymail 0.3.4 operational emergency checks (2026-12-10)

Before using ezymail for real transactional or marketing mail:

1. **Treat `mail_compose` and `mail_template_management` as server-code-execution-equivalent.** Runtime confirmed `JAVASCRIPT` arithmetic execution and THYMELEAF OGNL static execution. Restrict both features to fully trusted operators; do not delegate them to ordinary support staff.
2. **Audit templates/content for sensitive user-property reads.** Runtime canary evidence proves `user.password` and `user.activationKey` properties are template-accessible for real recipients. Because rendering happens once from the first recipient, shared bulk content or the broad mail log can expose that user's material. Search templates and mail content for `user.password`, `user.activationKey` and suspicious static OGNL/JavaScript before production.
3. **Always send explicit `attachmentMediaIds` in API compose.** Use `[]` for no attachments; omitted/null causes a 500 NPE. Invalid media ids are silently dropped, so reconcile attachments after send if they matter.
4. **Do not treat `SENT` as delivery.** Use a durable external provider and monitor `SEND_ERROR`, `SENDING` and `QUEUE_FULL`. Rows stranded in `SENDING` are not resendable through the normal endpoint; controlled `SEND_ERROR`/`QUEUE_FULL` rows are. Resend is duplicate-capable and rewrites timestamps.
5. **Do not use grouped templated mail for consent-sensitive email.** It shares one contentId, exposes recipients, skips suppression and cannot unsubscribe correctly. Use one recipient per send when suppression/privacy/tracking accuracy matters.
6. **Do not treat unsubscribe as global marketing consent.** Suppression is exact `(email,templateId)`, templateId-0 behavior is inconsistent, cc/bcc are never filtered, and copied/changed template ids bypass suppression. Keep an independent consent registry if compliance matters.
7. **Treat click/open analytics as untrusted behavioral data.** Public links are unexpired bearer capabilities; blank/unknown ids still redirect, real ids can forge click rows, scanners can create false opens, and clicked URLs are stored verbatim including query tokens. Do not click-track sensitive tokenized URLs.
8. **Restrict media attachment operations.** Ezymail does not visibly enforce media ownership/visibility when resolving attachment ids. Audit media permissions and do not allow untrusted composers to enumerate ids.
9. **Protect provider settings as credential-bearing.** PASSWORD storage/masking is reversible and endpoint-dependent. Rotate credentials if endpoint control is delegated or compromised; create strong platform encryption keys before saving provider secrets; do not expose the one-time Gmail refresh-token callback page.
10. **Enable/verify `ezymail_update_mail_recipient` deliberately if per-user mail history matters.** It is default-off and skips legacy rows whose recipient count defaulted to zero. `gmail_api_access_token_refresh` is also default-off, so Gmail OAuth mail can silently expire unless deliberately managed.
11. **Back up before older-version upgrades.** Fresh install converges despite noisy tolerated migration errors, but older-schema upgrades are unverified and participant/unsubscribe dirty data can violate uniqueness/single-row assumptions.

---

## 8.8 Ezyarticle 1.5.9 operational emergency checks (2026-12-10)

Before operating ezyarticle content, comments or template tooling:

1. **Block or proxy-deny anonymous `POST /api/v1/convert-content` immediately** unless a verified upstream patch/filter rejects executable content types. Runtime confirmed exact `JAVASCRIPT` arithmetic executes server-side and exact `THYMELEAF` renders server-side. Treat the endpoint as a server-side code execution boundary, not a harmless formatting utility.
2. **Treat `post_management`, page/template editing, conversion tooling and menu management as high-privilege roles.** Published raw HTML can execute in browsers; post/page `JAVASCRIPT`/`THYMELEAF` executes or renders server-side; background short-content indexing can also decorate content. Do not grant broad CMS permissions to low-trust authors.
3. **Keep comments disabled unless required.** They default off and auth-required. If enabled, require authentication, avoid anonymous comments, narrow statuses, moderate before display, and audit/reset untrusted comment `contentType` values. Runtime confirmed anonymous `JAVASCRIPT`/`THYMELEAF` comments execute/render when anonymous commenting is explicitly enabled.
4. **Audit existing content before previewing it.** Search posts/pages/comments/templates for exact `JAVASCRIPT`/`THYMELEAF` and active HTML. Do not use management preview as a safety boundary: authenticated preview itself renders active HTML and server-side decoration may already have occurred.
5. **Do not expose management ports/routes publicly.** Runtime confirms unauthenticated preview redirects to SSO/login in a correctly separated cockpit; verify the actual proxy rather than relying on route registration.
6. **Restrict extract-url/editor metadata tooling to trusted admins.** Direct localhost/private targets are rejected, but runtime proved redirect-to-loopback extraction through the authenticated admin route. Do not feed attacker-controlled URLs into it through automation.
7. **Assume post-management actors can search all draft titles and may mutate cross-post associations/metadata until upstream fixes ownership inconsistencies.** Runtime confirmed cross-admin draft title/slug search; artifact evidence identifies missing validators on media, schedule, metadata, author, relationship and create-product mutation paths.
8. **Treat scheduling as off until deliberately enabled.** `ezyarticle_schedule_post_status_appender` is default-off. If enabling it, understand that batches save post statuses before marking schedules processed without a visible transaction.
9. **Back up and capture migration logs before upgrades.** Fresh 1.5.9 install converges to 14 tables/43 migration rows but with substantial tolerated SQL noise. Older-version upgrades are unverified; compare final tables/indexes/data on a copy before production rollout.
10. **Audit custom links and menus for dangerous schemes.** `javascript:` URLs are accepted/persisted because validation is syntax-only. Rendering execution is no longer theoretical: runtime confirms executable `javascript:` custom links in both ezyblog and freestyle, and markdown-generated links in ezyarticle content. Enforce scheme policy at authoring/import and proxy/render boundaries until upstream validation exists.
11. **Verify personalized feeds before relying on them.** Shared feed refill is default-on and nontransactional delete-then-refill; guest identity depends on proxy/IP/user-agent semantics; cleanup is default-off. Runtime route availability is theme/setup-dependent.
12. **Be careful with hard delete.** The trash-delete endpoint does not enforce current TRASH for owned ids and cleanup is nontransactional. The post row/meta are removed but a `DELETED` post-history tombstone retains content/password. Export/backup posts and associations before using it, and do not treat hard delete as erasure of historical content.

---

## 8.9 Ezyblog 0.1.1 operational emergency checks (2026-12-10)

Before activating ezyblog or importing content into it:

1. **Treat ezyblog rendering as active-content rendering, not sanitized blogging.** Raw HTML scripts execute in posts/pages, and inherited exact `JAVASCRIPT`/`THYMELEAF` content reaches server-side execution/rendering. Restrict post/page publishing and contentType control accordingly.
2. **Do not enable anonymous comments without sanitization/moderation.** Runtime confirms commenter-controlled server-side contentType execution plus DOM XSS in comment content and guest authorName when anonymous comments are deliberately enabled.
3. **Audit titles, comments and author names before import/display.** Footer recent-post/recent-comment rendering concatenates values into `.html()`; active post titles and guest author names execute even when server-rendered cards look escaped.
4. **Block non-http(s) menu links at write and render boundaries.** Runtime confirms ezyblog renders persisted `javascript:` custom links verbatim and real clicks execute them. Also treat menu `linkText` as active HTML until fixed.
5. **Correct/accept wrong error semantics consciously.** Unknown single-segment paths currently return HTTP 200 with a Not found body; uptime/SEO tooling must not treat transport 200 as content existence.
6. **Align search behavior before relying on footer search.** Footer search omits `encodeURIComponent`; keywords containing `&` split into extra query parameters.
7. **Review third-party frontend asset policy.** CDN CSS/JS/fonts load without visible SRI; self-host or add integrity/crossorigin after compatibility testing.
8. **Remember comment guest data persists in localStorage.** On shared browsers, saved guest name/email/url remain until cleared; the stock theme also collects authorUrl without visibly rendering it.

---

## 8.10 Freestyle 0.3.0 operational emergency checks (2026-12-11)

Before activating freestyle or reusing it as a reference theme:

1. **Treat post/page/fragment/copyright editing as trusted-operator-only.** These fields are intentionally rendered as active HTML through `th:utext`/`ezy:utext`; runtime confirms copyright HTML is emitted unencoded.
2. **Assume numeric post ids are public capabilities for metadata disclosure.** Unauthenticated `shorted-posts-by-ids` returns draft/internal post metadata by id in freestyle 0.3.0; do not place sensitive drafts on a freestyle site without an upstream fix or reverse-proxy constraint.
3. **Audit menu items for active URL schemes.** Server-side menu rendering emits stored `customLink` verbatim into `href`; browser click execution of `javascript:` is confirmed. Enforce `http`, `https`, and `/` schemes externally.
4. **Treat comments as untrusted active DOM input.** Freestyle concatenates raw comment content into `.html()`; stored comment XSS executed in a real browser. Disable comments or sanitize/render defensively until upstream fixes the sink.
5. **Never sparse-patch freestyle settings.** A `{}` PUT can return 500 while clearing copyright/menu-position state. Send the complete intended payload and verify settings afterward.
6. **Validate post/page/menu ids before settings writes.** Freestyle accepts nonexistent ids and persists orphan post meta.
7. **Expect functional breakage in stock comment/menu rendering.** Comment authors can render as `undefined`, and the page-menu fallback JS has no `#menuList` target in the stock page DOM.
8. **Keep exactly one compatible ezyarticle-aware theme active and restart after changes.** Freestyle is behavioral subtype scanning plus shared state, not only templates.

---

## 8.11 Markdown 0.2.6 operational emergency checks (2026-12-11)

Before enabling markdown or rendering MARKDOWN content:

1. **Never treat conversion output as sanitized.** Runtime confirms active URL schemes, event-handler anchors, iframe HTML and complete HTML documents pass through; use a downstream allowlist sanitizer or trusted-author-only input.
2. **Prefer disabling or proxy-restricting public conversion endpoints.** Both web aliases are unauthenticated and identical; length validation is not rate limiting or abuse protection.
3. **Enforce URL schemes externally.** Markdown-generated links/images can carry `javascript:` into active ezyarticle rendering; browser click execution is confirmed.
4. **Treat admin conversion as broad authenticated-admin tooling.** The artifact is `@Authenticated` without `@EzyFeature`, and admin accepts input sizes rejected on the web lane.
5. **Inventory MARKDOWN posts/pages/comments before uninstall or settings changes.** Markdown decorates live ezyarticle rendering and editor selection through `markdown_accept_content_types`.
6. **Do not rely on `${...}`/`{{...}}` remaining literal.** Public HTTP uses an empty value map so variables disappear; event callers can supply raw values through `valueMap`.
7. **Restart after module removal/activation.** The plugin wires converters, decorators, editor registration and static assets into admin/web lanes.
8. **Back up rendering state rather than plugin tables.** There are no plugin tables; preserve `markdown_accept_content_types` and content inventory before rollback.

---

## 8.12 EzyBlockchain 0.0.4 operational emergency checks (2026-12-11)

Before relying on chain indexing or wallet binding:

1. **Treat every configured RPC URL as public.** Anonymous chain APIs return complete `rpcHttpUrls`; never place credentials or secret provider tokens in URL strings. Use a private egress proxy and rotate any exposed endpoints.
2. **Do not use wallet binding as strong login/authorization.** The proof signs only the wallet address and runtime replayed across two users; require a nonce/domain/expiry challenge before high-value use.
3. **Expect malformed wallet signatures to error.** Short or omitted signatures can return 500 rather than clean validation; monitor logs and do not expose the endpoint as a hardened public flow.
4. **Do not trust the processing flag as process health.** Runtime proves it can remain true after restart while no pipeline is active. Monitor actual scanner logs/lag and explicitly restart processors after runtime restarts.
5. **Operate exactly one scanner node per chain.** There is no distributed lease acquisition despite lease-shaped columns.
6. **Do not edit chain configuration casually.** Update logic can rewrite the scan cursor from submitted `startBlockHeight`; capture current processing height before changes.
7. **Treat scan rows as non-canonical analytics.** No confirmations/reorg handling exists; do not use rows alone for settlement, payment release or irreversible fulfillment.
8. **Archive scan data before chain deletion or uninstall.** Chain delete leaves blocks/transactions/transfers/addresses/NFTs orphaned and plugin removal does not clean generated tables.
9. **Validate RPC endpoints externally.** Chain registration does not verify `eth_chainId` or endpoint ownership and can configure server-side internal egress.
10. **Treat NFT ownership/metadata conservatively.** ERC721 transfer extraction reverses `from`/`to`, and overlong URI handling keeps the last 1200 characters, corrupting normal URL prefixes.
11. **Do not assume `storeAllData=false` works without integration.** It only indexes registered NFT contract addresses; the stock registry starts empty.

---

## 8.10 Ezyseo 0.1.2 operational emergency checks (2026-12-10)

Before granting `seo_management` or relying on generated SEO files:

1. **Block public sitemap traversal immediately.** Runtime proved anonymous `%2F`/`..` path traversal in `/api/v1/sitemaps/{linkType}` reads app-tree `.xml` files when the lexical intermediate directory exists (logback/dependencies/settings XML in the sandbox); privileged nested link types can create that precondition and it is not cleaned automatically. Reject encoded slash or dot segments at the proxy, disable the per-type public route until patched, and audit unexpected nested directories under upload `sitemaps`.
2. **Treat `seo_management` as server-code-execution-equivalent with filesystem-write impact.** Runtime proved the link URI converter script executes through core JavaScript and nested/traversal link types can self-seed a directory then write outside `upload/sitemaps`. Restrict it like server code and review any `getBean(...)` use.
3. **Never submit sparse settings bodies.** `PUT /settings` replaces all four fields; a script-only body reset limit to `0`, emptied robots and cleared exclusion types in runtime.
4. **Treat settings validation as syntax smoke-test only.** It executes one dummy link; scripts that fail on real links can still save and break manual/scheduled generation.
5. **Validate links before import/admin automation.** Reject XML metacharacters in `linkUri`, reject `/`, `\\`, `..`, control characters and mixed case ambiguities in `linkType`, and do not trust the plugin's length-only checks.
6. **Monitor generated files and logs, not just HTTP 204.** Runtime produced `Cannot write sitemap file ... No such file or directory` while the manual sitemap PUT returned 204 and the admin index showed `updatedAt=0`.
7. **Clean obsolete sitemap files explicitly.** Extinct link-type files remain publicly served after disappearing from the index; remove them through controlled deployment cleanup until upstream provides deletion.
8. **Redirect or document the real canonical endpoint.** `/sitemap.xml` is not a registered sitemap route; use `/api/v1/sitemaps` or provide a proxy redirect after verifying it.
9. **Treat converter output as untrusted XML.** Escape `<`, `>`, `&` and quotes or reject nonconforming URI values before generation; the stock serializers concatenate raw strings.
10. **Remember regeneration is always on.** It starts 3 seconds after config and runs hourly; expensive or failing converter scripts execute repeatedly without an ezyseo-level disable.

---

## 8.11 Ezyrating 0.4.6 operational emergency checks (2026-12-10)

Before enabling public ratings/action capture or importing reviews:

1. **Treat rating feedback as stored-XSS-capable.** Runtime proved accepted feedback becomes a published ezyarticle HTML `RATING_FEEDBACK` post and executes through public `.html()` rendering. Disable public feedback rendering or sanitize/patch upstream before production exposure.
2. **Keep anonymous ratings off unless abuse is explicitly accepted.** Runtime proved unauthenticated victim email/phone claims attach ratings to existing users when anonymous mode is enabled; unknown UUIDs produce 500 NPE.
3. **Do not trust rating facts.** Runtime accepted a nonexistent item id, bogus rating type and point 999; no purchase/ownership verification exists. Moderate or reconcile before using ratings in ranking, SEO or merchant decisions.
4. **Rate-limit action ingestion at the edge.** Plugin cooldown is bypassed immediately by changing mutable tuple fields such as `itemName`; anonymous ingestion accepts arbitrary analytics facts.
5. **Audit CORS/cookie posture before embedding `embed.js`.** Sandbox CORS reflected arbitrary origins with credentials and accepted cross-origin ingestion; credentialed impact depends on deployment cookie/proxy settings.
6. **Never sparse-PUT ezyrating settings.** Runtime one-field PUT returned 500 but still reset unrelated booleans and numeric fields before failing on null array settings. Always submit the complete preserved form and verify afterward.
7. **Treat rating admin/import roles as active-content roles.** Admin validation is weaker than public validation; the Excel preview concatenates spreadsheet values into `.html()` and import is sequential/nontransactional.
8. **Start appenders as an intentional pipeline set.** All 22 are default-off. Journey orders depend on the upstream journey-action watermark; downstream-only enablement can silently stale attribution.
9. **Monitor aggregation cursors and anomalies, not just appender started flags.** Batch mutation is nontransactional and failures may replay partial effects.
10. **Plan retention/erasure explicitly.** Active visitors have bounded cleanup only while processing runs; raw action/session/journey/rating rows have no general pruning path observed.


---

## 8.12 Ezysupport 0.6.4 operational emergency checks (2026-12-10)

Before exposing or automating ezysupport:

1. **Treat ezysupport as a host-control plane, not a support plugin.** Certbot shell interpolation remains runtime-confirmed. Network-restrict admin access and do not grant `devops` operationally unless host root through the platform is intentional.
2. **Do not treat `domain_management` as content-only.** Runtime proved an unsanitized stored domain such as `../delete-canary` can delete host files when the domain is deleted. Until patched, reject `/`, `\`, `..`, whitespace and shell metacharacters in domain names and restrict domain roles.
3. **Block or proxy-deny nginx/certbot host-control routes** on Docker/container deployments unless the deployment intentionally manages host nginx through the admin container. Shell execution still occurs even when nginx itself is absent.
4. **Do not edit PASSWORD domain metadata through the 0.6.4 admin UI unless fixed.** The edit modal prepopulates ciphertext; unchanged save double-encrypts it. Rotate any secret that may have been resubmitted this way.
5. **Never sparse-PUT ezysupport settings.** Runtime one-field PUT returned 500 yet wrote replacement/default values. Snapshot `ezy_settings`, submit complete forms and verify afterward.
6. **Verify captcha and spam controls before enabling contact-us.** Captcha is opt-in/fail-open when unconfigured, and the spam event is optional/fail-open. Runtime anonymous event-handler HTML was stored verbatim in ezymail.
7. **Treat contact-us submissions as active HTML and PII.** Sender email/name are attacker-controlled; `SENT` is storage state, not proof of delivery. Add edge rate limiting, retention/erasure and sanitization before admin/mail display.
8. **Validate social/contact URLs before rendering.** 0.6.4 persists `javascript:` profile/share URLs verbatim. Enforce scheme allowlists in upstream code or compensating templates.
9. **Treat `support_settings`, template management and message management as trusted-infrastructure roles.** They control timezone/socket SSL/admin injected code, active templates and persistent UI content.
10. **Expect noisy migrations.** Duplicate/missing index errors can be routine on fresh convergence; compare final schema and investigate real failures rather than relying on a clean log signal.

---

## 8.13 Consulting 0.1.7 intake/privacy emergency checks (2026-12-10)

Before exposing or automating consulting:

1. **Disable or edge-restrict public consultation-history routes/APIs.** Runtime proves arbitrary client-controlled `contactPhoneNumber` cookies disclose matching victim registrations without proof of phone control.
2. **Do not treat email-history failure as protection.** The email lane is broken/fragile; phone remains a working oracle.
3. **Rate-limit registration independently of ezysupport contact-us.** Consulting bypasses the spam-check wrapper, has no captcha field in the theme, accepts blank email and stores repeated identical submissions.
4. **Treat registration content as active HTML and PII.** Runtime stored event-handler markup verbatim; ezymail detail embeds mail content in an unsandboxed `srcdoc` iframe.
5. **Restrict service/content/product editing roles.** Public AJAX templates concatenate service titles/summaries, FAQ/document fields and history data into `.html()` without encoding.
6. **Audit `/documents/{code}` exposure.** Detail lookup is not constrained to the `document` category even though the list is.
7. **Snapshot shared plugin tables before activation/rollback.** Consulting owns no tables but mutates ecommerce/ezysupport/ezyarticle/ezymail data and creates bootstrap rows.
8. **Do not let authenticated crawlers hit admin convenience GETs.** `/consulting/branches` can create a default shop when none exists.
9. **Verify operator mail links and delivery.** `SENT` is local intake state, not delivery proof; stale `adminUrl` settings produce unusable links.
10. **Rehearse CRM/OA/task integration before relying on it.** Consulting does not create CRM customers, orders or tasks by default; `taskListUrl` depends on a separate trusted integration.

---

## 8.14 Lucky Wheel 0.0.1 operational emergency checks (2026-12-10)

Before exposing or reusing lucky-wheel:

1. **Treat it as a demo, not a production promotion engine.** It has no persistence, audit, winner management, prize fulfillment or wallet/points integration.
2. **Never rely on configured stock.** Runtime/bytecode prove every non-empty win decrements twice, stock is shared globally and restart resets it.
3. **Do not expose the shipped browser client unchanged.** It hardcodes plaintext `ws://127.0.0.1:2208/ws` and shared username `Guest`; the sixteenth same-identity session is denied while arbitrary other usernames bypass the cap.
4. **Add real spin budgets before any public test.** Inherited 120 requests/second/session limiting is not a spin budget and does not stop slower or distributed stock consumption.
5. **Include `socket/plugins/lucky-wheel/resources` exactly in socket startup classpath.** `resources/*` does not load `wheel.json`; the app can appear started while the spin controller is silently absent.
6. **Use the dynamic app id returned by `APP_ACCESS`.** Do not hardcode id 2.
7. **Run it only on an isolated hostname/subdomain.** The theme takes over `/` and uses shared root `/js/`/`/images/` namespaces.
8. **Review the socket management plane before exposing port 2208.** The sandbox listener answers `/management/health-check` unauthenticated on the same port.
9. **Do not copy embedded skeleton config/key files into runtime settings.** The jars contain generated key-shaped material and hardcoded local datasource defaults as packaging contamination.
10. **Restore theme/module state after demos.** Activation is all-or-nothing and affects the whole web root.

---

## 8.15 Task 0.0.1 operational emergency checks (2026-12-10)

Before using task for real delivery or KPI decisions:

1. **Do not stay on 0.0.1 in multi-admin environments.** In 0.0.1, runtime proves non-member admins with task access can still create/read/update/delete issues. Upgrade to `0.0.3` for real project object permissions.
2. **Revoke old lead membership after every lead transfer.** In 0.0.3 the transfer is additive: the old lead remains active ADMIN until explicitly removed/demoted.
3. **Treat MEMBER as a project operator/planner.** It can edit issues and manage sprints/versions, not merely comment or execute assigned work.
4. **Scope `task_management` as a high-power role.** It can mutate issue-KPI contribution links even though KPI administration has a separate feature name.
5. **Never use KPI values for compensation/performance decisions without reconciliation.** Owner existence is unchecked, progress duplicates count repeatedly, issue-link actuals are manual, and aggregate refresh/copy flows are multi-step.
6. **Rehearse carry-over before relying on it.** Exact rule is unmet remaining target: targetMin + prior carry-over − (progress actual + DONE/DONE issue contribution). It does not copy actual achievement forward.
7. **Run campaign instantiation once and reconcile counts.** No artifact evidence shows a template-type/campaign-type check, dedupe is exact-summary/sequential-only, and batch creation is non-atomic.
8. **Validate output references externally if they matter.** POST outputs accept arbitrary nonexistent positive ids even though URL schemes are constrained to http(s).
9. **Treat task content as untrusted active markup downstream.** Stock admin templates escape decisive fields, but APIs return raw HTML/Markdown.
10. **Back up all `task_*` tables plus referenced ezymarketing campaign rows.** There are no foreign keys, so application-level orphans can survive partial operations or plugin removal.
11. **Do not assume web-user access exists.** The web module ships no controllers; adding user-facing task access is new implementation work.
12. **Expect duplicate-index migration noise on fresh 0.0.3 installs.** Final `tables.sql` and the ALTER both create `index_plan_id_display_order_id`; upgrade-from-0.0.1 succeeds, fresh-order rehearsal errors with duplicate key. Verify migration history rather than deleting schema.

---

## 9. Maintenance-relevant verified facts quick reference

- Plugin admin APIs mount at `/<plugin>/api/v1/` not `/api/v1/` — automation scripts must use the correct prefix (all deep-dives, 2026-11-30).
- Response access tokens in ezylogin `/login` are returned **in cleartext** (`accessToken` field, 128 chars — verified 2026-11-30). Automation CAN capture them directly from the JSON API response (this is the documented web-lane pattern in verification-playbook). **Security consequence: any party that can complete a login holds a usable bearer token — protect credentials and treat login responses as secrets. The earlier note here claiming tokens are "masked" was wrong** — masking applies only in server-rendered HTML page contexts, not the JSON API.
- `graphql.packages_to_scan` default covers ezyarticle+ecommerce web controllers — adding graphql to an instance **changes the exposed web API surface** (storefront APIs appear). Treat installing graphql as an attack-surface-relevant change, not just an additive feature. Runtime 0.3.3 additionally proves a sparse settings save can write a malformed scanner config and unmount scanned controllers after restart.
- ecommerce migrations chain is 100+ scripts — long migration chains mean first-boot-after-upgrade takes minutes; do not kill the container during it.
- Web-user activation requires email by default; on instances without working mail, users cannot activate — mail configuration is a prerequisite for user-facing launch, verified in the sandbox (testuser stayed INACTIVATED until manually activated).

## Graphql operational controls (added 2026-12-11)

Before relying on graphql for integrations, headless APIs, webhooks, or agent automation:

1. **Treat admin MCP as potentially root-shell-equivalent in 0.3.3.** Runtime proves an `ai_tools`-only admin can use MCP to publish a public Rhino fetcher despite being denied the direct REST authoring endpoint. Network-restrict/proxy-filter `/graphql/mcp`; do not issue broad ai_tools tokens to lower-trust agents.
2. **Do not model MCP authorization as uniform.** Central dispatch has no authz; some tools check correctly while several high-impact checks use unregistered URIs. Maintain a per-tool allowlist at a proxy until upstream fixes the mappings.
3. **Audit script posts as code, not content.** `WEB_GRAPHQL_FETCHER_SCRIPT`, `ADMIN_GRAPHQL_FETCHER_SCRIPT`, and `EVENT_HANDLER_SCRIPT` rows execute as server-side Rhino when published/whitelisted. Include them in code review, backup, and incident response.
4. **Assume custom web fetchers are anonymous unless the script checks `userId`/`userRoles`.** Runtime proves custom fetcher scripts execute for anonymous visitors with null user context.
5. **Never sparse-PUT graphql settings.** `{}` returns 204 while writing false toggles/empty whitelist and a scanner file containing only `graphql.packages_to_scan_changed=true`; after restart scanned ezyarticle/ecommerce controllers can disappear. Always submit complete settings including full `graphql.packages_to_scan`.
6. **After every settings save or upgrade, restart-check scanner health.** Verify a known scanned JSON endpoint such as `/api/v1/products`; themed Not-found HTML can return HTTP 200 and must not be mistaken for success.
7. **Keep web MCP disabled unless anonymous utility access is intended.** Runtime proves explicit enablement allows anonymous ping/tools/list/product lookup.
8. **Restrict webhook egress deliberately.** Tokens are encrypted-shaped at rest and omitted from API responses, but artifact dispatch is fire-and-forget with no retry/ledger/status validation and no URL scheme/host restriction. Use allowlisted receiver networks and reconcile delivery externally.
9. **Backup `graphql_webhooks` plus generic ezyarticle script content/meta/term/index rows and `web/settings/graphql-config.properties`.** Script posts persist independently of the plugin-owned table.
10. **Rehearse 0.3.3 encryption-key rotation before rotating production keys.** The 0.3.3 delta wires webhook tokens into core re-encryption, but actual rotation behavior/mixed-row failure mode is still an open question.
11. **Restart after manual direct-SQL fragment cleanup.** Runtime cleanup showed direct SQL deletion can leave a page/fragment registration in memory until restart; use application delete paths when possible and verify/restart after manual cleanup.



## Ezydefence operational controls (added 2026-12-11)

1. **Verify forwarding-header behavior before relying on IP policy.** Runtime exact-IP enforcement works, but custom `trustedProxies` cannot constrain spoofed XFF because Jetty rewrites `remoteAddr` before the plugin runs. Enforce XFF/X-Real-IP overwrite/sanitization at the edge and run positive/negative TEST-NET controls in each deployment.
2. **Treat ezydefence as an exact-string emergency brake, not CIDR/WAF semantics.** Blacklist/whitelist/admin-IP entries do not parse networks; `203.0.113.0/24` is a literal string. Use edge ACLs for network ranges.
3. **Never use the defence token as a casual query-string secret.** It is plaintext settings, can enter browser history/admin UI, and correct use mints a one-year cookie without Secure/SameSite attributes in the observed runtime. Rotate it like a credential and prefer network/VPN controls.
4. **Do not rely on region blocking as a compliance boundary.** Unsupported/absent ranges fail open, first-use fetch is asynchronous, and private/local/CGNAT/ULA addresses bypass region ranges. Region scripts are hot server-side Rhino posts.
5. **Do not use monitored-service `restart` as a routine health operation.** Runtime reproduced restart-after-stop producing no response and leaving the flag false. Prefer verified stop/start, and treat service URLs as privileged SSRF/probing configuration because loopback/private URLs are accepted and `ok_condition` is ignored.
6. **Plan retention before busy-traffic use.** Every accepted non-management request can cause three DB transactions through a single worker; queue overflow silently drops observations and no traffic-row pruning/anonymization exists. Monitor row counts/queue lag and define external retention.
7. **Treat request/policy dashboards as active-content surfaces.** Unvalidated forwarding-header strings are stored/returned raw and templates contain unescaped sinks. Sanitize upstream, restrict dashboard roles, and do not click untrusted URLs/values until upstream output encoding is fixed.
8. **Rehearse upgrades from backups.** Fresh migrations converge noisily, but older-schema upgrades can hit legacy-column assumptions, partial nontransactional fragments and PK/index rebuilds on high-volume tables. Backup all `ezydefence_*` tables plus `ezydef_%` settings and region-script ezyarticle posts.

## Ezyaccount operational controls (added 2026-12-11)

Before relying on ezyaccount for member-facing profile, inbox/media or membership behavior:

1. **Do not treat the stock `/account` HTML shell as available.** Runtime proves it is not mounted in 0.2.4. If a custom integration activates it, rehearse template paths and active-content sinks before exposure.
2. **Never sparse-PUT settings or profile updates.** Admin `{}` writes false booleans/empty arrays; profile `{}` resets numeric meta to zero and blanks description. Always send complete intended objects and verify rows afterward.
3. **Do not enable member addition until integrator wiring is proven.** Stock role registry is empty; after custom registration, rehearse exactly which global roles are granted/revoked because artifact logic grants all registered `ezy_users` roles and removal does not revoke them.
4. **Do not mistake membership rows for authorization.** Enforce resource ownership/permissions in the consuming plugin; ezyaccount's permission evaluator is only an SPI.
5. **Treat activity parameters as sensitive plaintext.** No redaction/retention worker exists, and deleting member bindings leaves hidden orphan activity rows in SQL/backups.
6. **Treat ezycrm coexistence as a security boundary.** Profile updates create/update CRM customer/history rows; history snapshots can replicate password-hash/activation-key-shaped user fields. Restrict arbitrary `metadataKeys`/`metadataTextKeys` in client code because reset-token-shaped internal meta can be returned to the authenticated caller.
7. **Do not rely on phone-number verification.** It is self-asserted cookie state on a dormant HTML path, not OTP/proof and not an API control.
8. **Back up correlated stores together.** Include `ezyaccount_*`, user meta, ezycrm customer/history, media, letters/notifications and settings; `ezyaccount_*` alone does not capture the real state.

## Ezyai operational controls (added 2026-12-11)

Before relying on ezyai for production-like AI chat, tool execution or paid skill distribution:

1. **Treat per-skill tool whitelisting as provider-facing filtering only.** Add an execution-time allowlist/proxy or upstream fix before exposing tool-capable chat. Assume provider responses can invoke any registered cross-plugin MCP tool name.
2. **Allowlist provider endpoints and audit endpoint updates.** Runtime proves masked-key updates can preserve a credential while redirecting it to an arbitrary endpoint. Rotate keys after endpoint/operator changes and block private/loopback egress unless explicitly required.
3. **Do not rely on the stock admin chat stream as a health check in 0.2.0.** It is null-profile broken even when transport returns HTTP 200; use a controlled fake-provider user-channel rehearsal instead.
4. **Treat published ezyarticle/ecommerce content as potential AI egress.** Detail fetch is not confined to configured knowledge post types. Do not place sensitive data in published content merely because the type is excluded from list search.
5. **Never sparse-PUT settings or profile updates.** Send complete objects, verify rows afterward, and reject zero/negative knowledge/tool/chunk values operationally because validation does not.
6. **Treat skill packages as unsigned executable supply-chain artifacts.** Server zip validation is strong against traversal/bombs but does not scan malware, reject scripts or require `SKILL.md`; scan/sign/review packages outside the plugin.
7. **Treat rich descriptions as active HTML after privileged publish/approval.** Restrict `skill_library_management`, sanitize descriptions upstream, and prefer TEXT/MARKDOWN until output encoding is fixed.
8. **Remember paid locking is download locking, not confidentiality.** Public `/files` previews remain available and even authors are locked until purchase. Do not place sensitive full content in previewable leading lines.
9. **Back up database and filesystem atomically.** Include ezychat profile/settings/data-meta rows, ezyarticle skill/revision rows/meta/history/terms, ecommerce product/price/order rows and `upload/ezyai/skill-library/*.zip`; verify bot, catalog, download-token and buyer-unlock behavior after restore.

## Ezyrag operational controls (added 2026-12-11)

Before relying on ezyrag for production-like retrieval or memory:

1. **Treat `rag` as a provider-egress and vector-lifecycle capability.** Do not index drafts, private/deleted media, personal data or regulated content into third-party embedding providers without explicit approval and provider-retention review.
2. **Allowlist and audit vector endpoints.** Runtime proves masked-key updates can preserve a credential while redirecting Qdrant/EzyVector traffic to a new endpoint; rotate keys after endpoint/operator changes.
3. **Treat admin logs as credential-bearing after provider failures.** OpenAI authentication errors can echo the incorrect key in the logged provider response.
4. **Never sparse-PUT settings.** Runtime `{}` returned 204 but wrote blanks/zero. Read/merge/send complete objects and validate chunker/retriever/builder names before ingestion.
5. **Do not rely on collection state as enforcement.** INACTIVATED collections still ingest/search; collection deletion is internal-row-only; the collection row's service label does not choose the execution backend.
6. **Reconcile after every failure or lifecycle operation.** Compare `ezyrag_vector_collections`, `ezyrag_data_chunks`, `ezy_data_meta` and external vector points; orphaned vectors/chunks/metadata are expected failure modes.
7. **Back up all stores atomically.** Include both ezyrag tables, core chunk metadata, source posts/products/media/files, settings metadata and external vector backend state. MySQL-only rollback is incoherent.
8. **Do not claim chat vector RAG until the exact EzyAI/socket invocation is verified.** Socket startup/plugin visibility is only partial integration evidence.

## Ezyvector operational controls (added 2026-12-11)

Before exposing ezyvector or using it as an ezyrag backend:

1. **Configure a strong API key before exposure.** Fresh 0.0.5 state with no configured key accepts unauthenticated create/upsert/search. Verify a no-key negative control after every install/restore.
2. **Use header authentication only.** Query aliases `api-key`, `api_key` and `apikey` authenticate but are written to server request logs. Prefer controlled reverse-proxy rules that reject those parameters.
3. **Terminate untrusted forwarding headers at the edge.** Runtime shows a single spoofed XFF can bypass a loopback allowlist in sandbox/proxy posture; do not treat plugin IP rules as a substitute for network control.
4. **Treat the key as all-powerful and rotation as eventually consistent.** One key reads/writes every collection; `settings_management` can view it; old keys may live through the 15-second cache window. Never sparse-PUT settings: runtime proves `{}` preserves the key but clears a nonempty IP allowlist.
5. **Validate before calling the plugin.** Require positive point ids, exact dimensions, bounded vector size/batch/payload/search limit in the caller. Wrong-dimensional rows persist after a 400 and poison backfill.
6. **Do not trust status or rollups.** INACTIVATED does not block operations; points_count/min/max/indexVersion are stale display fields in 0.0.5.
7. **Do not treat delete as byte erasure.** DB rows disappear, but vector bytes and deleted HNSW nodes remain on disk/memory until an upstream compaction/erasure mechanism exists.
8. **Back up database and filesystem atomically.** Include all three ezyvector tables, settings and `data/ezyvector/collections/...`; reconcile rows, file slots, backfill progress and HNSW visibility after restore.
9. **Run a single writer/web replica unless upstream proves multi-node coherence.** HNSW indexes, build flags and write locks are JVM-local.
10. **Reconcile ezyrag/ezyvector collections after credential or endpoint failures.** Runtime proves ezyrag can persist an ACTIVATED row while ezyvector creation fails 401.


## PostgreSQL migration/observability controls (added 2026-12-11)

Before using PostgreSQL as the platform datasource:

1. **Do not treat plugin activation as a data migration.** It does not copy existing MySQL data. Build an explicit export/transform/load plan and reconcile row counts/business invariants.
2. **Rehearse the exact core/plugin/theme matrix from an empty PostgreSQL database before cutover.** This corpus verified converter mechanics and first-party non-alter SQL execution, not full platform boot or the official all-screens claim.
3. **Inventory runtime SQL outside migration scripts.** The converter only affects startup migration fragments; native MySQL-only SQL embedded in plugin code remains the deployer's problem.
4. **Never trust run-script history alone for ALTER files.** Core can swallow fragment failures yet mark the file run. After every upgrade compare expected tables/columns/indexes/constraints and inspect logs.
5. **Review converter edge types explicitly.** tinyint boolean heuristics, JSON→TEXT, enum/set constraint loss, ordinary-index downgrade of FULLTEXT/SPATIAL, unsigned bigint range, binary/string escaping, `ON UPDATE`, upserts and regex semantics need project-specific migration rules.
6. **Reject unsupported custom migration SQL before startup.** Runtime controls prove `ON DUPLICATE KEY UPDATE`, boolean `&&`, null-safe `<=>` fail; `UPDATE ... LIMIT` is also unconverted.
7. **Use PostgreSQL-native backup/PITR procedures.** Official VPS automation currently does not automate PostgreSQL backup. Define and rehearse `pg_dump`/WAL/snapshot restore plus media/file reconciliation.
8. **Restrict the `postgresql` feature to database operators.** The dashboard can expose JDBC metadata, DB usernames and active query literals.
9. **Watch dashboard connection overhead.** Auto-refresh defaults to 10 seconds and can fan out into five direct JDBC connections per refresh on PostgreSQL.


## Wordpress migration controls (added 2026-12-11)

Before evaluating or operating the wordpress plugin:

1. **Use a copied source database and read-only least-privilege credentials.** Never point first rehearsal at production WordPress and never write to the source.
2. **Treat `MIGRATED` as a starting hypothesis, not completion.** Reconcile row counts, users/admins, authors, terms, post-term links, comments, media and rendered pages independently because row failures can be swallowed.
3. **Do not blindly select `wp_users_to_ezy_admins`.** Artifact control flow does not inspect WordPress roles/capabilities and can create privileged admin rows for ordinary users.
4. **Plan password reset.** Copied hashes are not a reliable login migration and are duplicated into metadata.
5. **Transform content externally.** The plugin does not implement wpautop, blocks, shortcodes, link/media rewrites or real sanitization; active HTML can survive.
6. **Do not treat in-place media serving as migration.** Copy media deliberately into controlled storage; if compatibility serving is temporarily required, constrain the root, filesystem permissions and settings roles.
7. **Rotate source credentials after rehearsal.** Disconnect and clear settings before changing them; a second connect while connected does not revalidate/update.
8. **Require browser comparison and redirects before completion.** This aligns with the official migration skill and catches missing relationships/content transformation failures the plugin state cannot represent.

## Sites operational controls (added 2026-12-11)

Before relying on Sites as a fleet control plane:

1. **Treat node registration as credential-egress policy.** Runtime proves the caller bearer token is forwarded to whatever URL is registered, including an arbitrary controlled listener. Restrict `devops`, validate URLs outside the plugin, and review registry changes.
2. **Do not trust official loop protection for ADMIN/NODE chains.** Bounded nested proxying is runtime-proven; block proxy-shaped nested paths at the edge or wait for an upstream fix before exposing automation.
3. **Treat fleet health as heartbeat-derived, not live truth.** Remote admin/web/socket states are last self-reported values; heartbeat-loss is read-time display derivation, not a persisted central transition.
4. **Never sparse-PUT Sites settings or permission rules and never sparse-update servers.** `{}` clears permission rules or resets broad settings; omitted `publicHost` is cleared. Send complete desired state.
5. **Scope socket proxy rules narrowly.** Empty commands are wildcard grants, socket-monitor bypasses command granularity for privileged roles, and execution uses the shared `sites_socket_connector` devops identity rather than the original caller.
6. **Use the core target enable/start flow for socket.** Manual `.runtime/socket/info.txt` edits may not refresh the admin process cache; restart admin if manual edits are unavoidable. Remember Sites uses raw TCP 3005, not websocket 2208.
7. **Snapshot before upgrade.** 0.0.3 migration deletes legacy WEB/SOCKET rows and rewrites ADMIN rows to NODE; no rollback script ships.
8. **Back up control-plane state across stores.** Include `sites_servers`, `sites_*` rows in `ezy_settings`, each node's `settings/server.properties`, and connector admin/token rows if socket proxy was used.
9. **Regenerate duplicate node identities after cloning.** Nodes sharing `server.id` overwrite/update the same registry row and cannot be distinguished.
10. **Remove connector credentials during incident cleanup.** Socket proxy use can create `sites_socket_connector`, a devops role binding and persistent SOCKET_TOKEN rows; plugin removal alone does not prove they are gone.


## EzyOA operational controls (added 2026-12-10)

Before relying on ezyoa for real customer conversations or payment/order notifications:

1. **Configure a nonblank webhook secret for every Telegram service and verify provider signature configuration for every Zalo service.** Blank Telegram webhook secret is unauthenticated ingress.
2. **Do not rely on automatic follow-up responses until the upstream enum defect is fixed.** Runtime proves follow-up OA text can fail with `SocketUserType.ezyoa_oa_users` before saving the message.
3. **Treat `oa_settings` and template editors as server-side-code-capable.** Notification conditions execute server-side JavaScript and OA templates route through ezyarticle translation; JAVASCRIPT/THYMELEAF types execute server-side.
4. **Treat cloned OA-service code/name/app metadata as active admin markup.** Sanitize/render defensively in custom admin themes and do not copy the stock `.html()` concatenation pattern.
5. **Add external consent/suppression/audit controls before phone-based ZNS.** The built-in sender can use user phone numbers directly and has no suppression, quiet-hour, consent, retry, or rate-limit ledger.
6. **Reconcile ezychat, `ezyoa_oa_user_messages`, resources, and metadata after failures.** Message persistence is a multi-store composition without one encompassing transaction.
7. **Back up all five `ezyoa_*` tables plus linked ezychat channels/messages/resources/media/data-meta rows.** There are no foreign keys, so deletion/upgrade/partial failure can orphan cross-plugin state.
8. **Rehearse upgrades from the exact installed version.** `scripts.sql` is final-shape while alter scripts target legacy states; do not assume the migration chain is idempotent.
9. **Treat OA message appenders as default-off backlog-skipping automation.** First activation starts from the latest message id rather than backfilling older conversations.


## Meeting operational controls (added 2026-12-10)

Before relying on meeting for confidential or moderated sessions:

1. **Never sparse-PUT meeting settings.** `{}` returns 204 while resetting admin/user creation and guest-access booleans false; always send the complete intended state.
2. **Treat LiveKit/Jitsi setup endpoints as host-control-plane operations.** LiveKit provisioning downloads/runs host binaries and Jitsi setup produces secrets-bearing sudo scripts; use change control, checksum/version review, and separate infrastructure secrets.
3. **Do not treat kick/ban as complete removal.** Kick is immediately rejoinable; ban blocks meeting rejoin but runtime proves the banned participant can still post through the retained ezychat channel. Remove/reconcile ezychat membership externally until upstream fixes the split.
4. **Do not assume media tokens are revoked.** Default join-token TTL is six hours and no revocation store exists; shorten TTL and rehearse direct token reuse against a disposable real provider before sensitive use.
5. **Reconcile participants after provider errors.** Dead-provider joins can return 500 while the participant row remains JOINED, corrupting capacity/admission state.
6. **Rate-limit guest registration outside the plugin.** Registration creates persistent anonymous platform users before passcode validation.
7. **Do not rely on physical-room policy fields.** PASSCODE/guest/lobby/transcription/provider values are not inherited by meetings created with `roomId`; configure each meeting explicitly and reconcile orphan `room_id` rows after room deletion.
8. **Treat notes/transcripts/chat as raw active content at rest.** Stock templates escape inspected fields, but exports/custom UIs must preserve output encoding and must not inject raw values as HTML.
9. **Back up all eight `meeting_*` tables plus linked ezychat channels/members/messages and PASSWORD provider settings.** There are no foreign keys, and provider secrets are outside `meeting_provider_settings`.
10. **Do not promise recording, breakout rooms, CMS-backed meeting content, or built-in speech-to-text in 0.0.1.** Recording is absent; breakout/content-post fields are dead surface; transcription is external/manual REST ingestion only.

## Ezychat operations — do not skip before enabling realtime/support chat

1. **Verify the socket lane actually loaded ezychat.** Stock compose does not manage it, and the stock script can start a socket process while ezychat controllers are missing. Require startup-log evidence for the ezychat plugin/app before health-checking realtime.
2. **Never sparse-PUT ezychat settings.** Runtime proves an empty object returns 204 while materializing false/zero/blank replacement values. Always submit complete intentional settings or back up `ezy_settings` first.
3. **Keep web device registration off unless token custody is controlled.** Enabling it makes global device-token reassignment possible; audit `ezychat_user_devices` before enabling Firebase/APNs traffic.
4. **Treat webhook URLs as bearer capabilities.** Rotate after any leak, do not log full URLs/tokens, remember ingress is replayable and per-process rate-limited, and reconcile external send counts with persisted messages.
5. **Do not claim E2EE confidentiality from schema or enabled flags.** The server stores opaque cryptographic metadata. Only client-side protocol validation can establish confidentiality, and `e2eeGetDevices` currently exposes cross-channel device metadata.
6. **Reconcile message state after failures.** Message/mention/resource/status/counter writes are multi-step. After crashes or partial failures inspect message rows, statuses, channel counters, media rows and thread metadata together.
7. **Back up all 31 `ezychat_*` tables plus linked `ezy_medias`, `ezy_users`, `ezy_data_meta`, settings and uploaded files.** There are no foreign keys; channel/member/media deletion can orphan state.
8. **Treat support embedding as spam-sensitive.** Configure exact allowed origins, monitor guest user creation, and do not rely on Origin/Referer as anti-bot proof. The ezylogin `/users/contains` dependency is an anonymous account-existence oracle.
9. **Clean up polymorphic identities carefully.** USER-like and ADMIN-like member types are grouped for authorization but not interchangeable. Deleting users/admins/channels requires matching exact member type/id rows.
10. **Before upgrades, back up and expect destructive migration steps.** 0.4.x scripts drop anonymous users/unread counters and contain noisy legacy rename/index logic; rehearse fresh install and real version-to-version upgrade separately.

## Ezylogin identity operations — do not skip before production-like use

1. **Put external rate limiting/bot controls in front of identity endpoints.** `/users/contains` is an exact anonymous enumeration oracle, default wrong-password lockout was not observed after seven attempts, and the optional per-account lockout is a tradeoff because it leaks counters/thresholds and can be abused for account-lockout DoS. Prefer reverse-proxy/IP-aware rate limiting.
2. **Keep open/anonymous registration off unless intentional.** Both modes create durable ACTIVATED users when enabled; open-register bypasses activation by design and anonymous registration returns usable credentials directly.
3. **Do not expose browser OIDC as a public-client identity provider in 0.4.9.** Codes are persistent/replayable/plaintext/non-expiring, tokens are plaintext at rest, refresh tokens are reused rather than rotated, PKCE is absent, and PAR is broken.
4. **Treat OAuth database rows as credential-bearing.** Auth codes, access tokens, refresh tokens and client secrets are plaintext-equivalent; restrict dumps/backups and rotate after disclosure.
5. **When enforcing 2FA, revoke existing access tokens/sessions.** Runtime proves pre-enablement activated tokens remain valid even though new password logins require TOTP.
6. **Do not treat session rows as proof of live tokens.** Token deletion can leave ACTIVATED session residue; reconcile `ezy_user_access_tokens` and `ezylogin_user_sessions` during incident response.
7. **Do not claim geo/device session tracking in 0.4.9.** Normal login writes IP/user-agent only, despite schema columns for device/country/location.
8. **Serve only over HTTPS and harden cookies externally where possible.** Runtime cookies lack Secure/SameSite; socket token cookies are non-HttpOnly by artifact design.
9. **Before upgrades/key rotation, back up OAuth/session/meta/settings state.** Migration performs primary-key/index/column surgery, and 0.4.9 TOTP-secret re-encryption must be rehearsed before rotating encryption keys.
10. **Submit complete settings forms.** Primitive boolean/long fields reset when omitted in otherwise valid settings writes; never treat settings PUT as patch semantics.
## Socket Monitor operations (added 2026-12-11)

1. **Do not expose the socket lane casually.** Socket-monitor is read-only but reveals cross-zone command inventory, ports/session/threadpool/rate configuration and JVM thread metadata to accepted operators.
2. **Use 0.0.3.** 0.0.1/0.0.2 had the same command inventory without the interceptor/role-bootstrap hardening chain.
3. **Treat `devops` and `socket_management` as full-monitor grants.** Runtime proves feature labels do not narrow command access once the role gate passes.
4. **Protect socket/admin tokens as high-value credentials.** Token alone authenticates, and the same token can authenticate into non-admin socket zones.
5. **Scope Sites socket proxy rules command-by-command.** Empty commands wildcard-delegate into shared `sites_socket_connector` devops identity and can expose the full monitor surface.
6. **Do not trust `networkTraffic`/traffic-rate math without independent validation.** `networkTraffic` serializes empty and aggregate output-rate math double-counts socket output.
7. **Back up core admin role tables with socket operations.** The plugin has no tables, but startup inserts persistent `socket_management` and uninstall does not clean assignments.
