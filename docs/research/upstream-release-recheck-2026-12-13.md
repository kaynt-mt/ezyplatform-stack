# Upstream release recheck — 2026-12-13

**Track B — evidence / mechanism / gap.** Point-in-time recheck after the completed free-plugin deep-dive chain. This file records exact upstream drift evidence; it is **not runtime proof** and does not adopt new plugin pins.

Independent-review limitation: creation of a child cross-check session was refused by the platform quota gate (`out_of_quota`). This recheck is therefore parent-only; do not cite it as independently reviewed.

## Scope and method

Checked on 2026-12-13 UTC:

1. Re-queried `GET https://ezyplatform.com/api/v1/market/items?limit=100&lang=en` and `GET https://ezyplatform.com/api/v1/skill-library/skills?limit=100` with an explicit user agent. `limit=100` still works; larger limits are rejected.
2. Rehashed exact free artifacts through `/api/v1/released-projects/<name>/<version>/download` for the packages that could affect the existing corpus.
3. Compared marketplace metadata with [`scripts/plugin-versions.tsv`](../../scripts/plugin-versions.tsv), the per-plugin deep-dive chain, and [`upstream.lock.json`](../../upstream.lock.json).
4. Rehashed every pinned skill package through `/api/v1/skill-library/skills/<id>/package` and inspected the three unpinned skill packages.
5. Rechecked pinned git revisions for `ezyplatform-cli`, `ezyplatform-docker`, and `agents-plugins`, plus the AgentKit installer and the linux/amd64 archives its pins name.

## Exact plugin delta

The marketplace catalog still returns **65 items** and the maximum marketplace id is still `104` (`ezyerp`). No new installable plugin/theme project was detected after the 2026-12-10 inventory. The meaningful plugin drift is two version bumps:

| Marketplace `latestVersion.updatedAt` | Package | Corpus baseline | Current latest | Evidence status |
|---|---|---|---|---|
| 2026-12-12 07:46:35 UTC | `ezyerp` | deep-dived through `0.0.4` | **`0.0.6`** | artifact diff complete; runtime/statutory re-review **not done** |
| 2026-12-12 15:49:52 UTC | `task` | deep-dived `0.0.1` | **`0.0.3`** | artifact diff complete; runtime re-review **not done** |

The prior December-wave artifacts used by the corpus were rehashed and are unchanged for `ezychat 0.4.2` (`25b1be77c6b752bcf6bd8079f2ea633360c55b59ecbaa73e05f0981cb133df3b`), `accounting 0.3.9` (`a1853a5d958dd97c699cde44da0cd03f36582e1617d28d6768bd391f8bf1b40d`), `ecommerce 1.6.2` (`2bbdcf04ecfbedd929eeead61c6111b97f0c7abeb440eeee5968b235037cc14d`), `ezyarticle 1.5.9` (`cdb3a04cea1b8c261ea4d850b41217359d86779bc9a954f12b6f507f22a56a3a`), and `ezypayment 0.2.6` (`4911680ccb07f4a233c711d86cf498c6142027d896a0fd53a0ad75661e32c3ea`). This rules out silent replacement for those exact downloads as observed now; it does not prove every unrehashed marketplace item byte-for-byte.

`elearning 0.8.7` remains paid and outside artifact inspection without purchase permission.

## EzyERP `0.0.4` → `0.0.5` → `0.0.6` artifact delta 🫙

Exact ZIP facts:

| Version | ZIP SHA-256 | ZIP bytes | Entries |
|---|---|---:|---:|
| `0.0.4` | `7bf760a8e259b1e5575767dd38eb4cc7c43d78422543e24574b80bab10615a46` | 38,211,047 | 479 |
| `0.0.5` | `bd200293bb1cbfeb053f3120ea7c7568e4b6ee24580bf3aa6948fc1b4544cb38` | 39,903,072 | 547 |
| `0.0.6` | `01b9a067318c9bc5674323ef1f090b9ae142e8f4b8c0ebcb27c184ad9df48e7c` | 40,482,393 | 574 |

Class-inventory deltas:

| Step | SDK class add/remove/change | Admin class add/remove/change | Web class add/remove/change | Main static evidence |
|---|---:|---:|---:|---|
| `0.0.4` → `0.0.5` | +383 / -0 / 11 | +268 / -0 / 11 | +45 / -0 / 0 | new `asset.sql` (542 lines), 51 asset templates, jsQR/PDF support resources |
| `0.0.5` → `0.0.6` | +115 / -0 / 50 | +90 / -1 / 43 | +16 / -0 / 0 | new `production.sql` (143 lines), 18 production templates, `alter-tables-4.sql`, inventory schema changes |

The class counts are exact class-entry comparisons inside the jars. Changed-class counts are exact byte/CRC inequality counts, but they are not semantic evidence by themselves because normal recompilation/version metadata can perturb bytecode; the decisive evidence is the added class/resource inventory.

New or changed domain surface in `0.0.6` includes production BOMs, production orders/materials, material requirements/reports, stock-document components, topping assignments, sellable/topping inventory flags, BOM unit/conversion/scrap/recovery fields, and production-order costing classes. Newly added SDK classes include `ErpProductionBom`, `ErpProductionOrder`, `ErpProductionOrderMaterial`, `ErpStockDocumentComponent`, `ErpToppingAssignment`, and `ErpGlProductionOrderCostingMethod`. Admin controllers/decorators/services for production BOMs, production orders, material requirements/reports, stock-document components, and topping assignments are present in the artifact.

Dependency metadata in `module.properties` now reads:

- web: `ecommerce,accounting,ezyarticle,ezylogin,ezymail,ezycrm`
- admin: `ecommerce,accounting,ezyarticle,ezycrm`

The addition of `ezylogin` and `ezymail` on the web lane is significant because it broadens the dependency chain and startup/privacy boundary compared with the older ERP artifact.

Migration-sensitive SQL evidence in `alter-tables-4.sql`:

- `ezyerp_inventory_items` gains `sellable`, `is_topping`, and an index on `(is_topping,item_type,status,id)`.
- `ezyerp_inventory_components` gains BOM/unit/conversion/scrap/line-type/recovery/output/sort fields.
- the old unique key on parent/component product keys is dropped and replaced by a larger BOM-aware unique key.
- `UPDATE ezyerp_inventory_components SET unit_quantity = quantity` backfills one derived field, but no evidence yet proves that all new derived fields are correctly backfilled for existing data.

The marketplace description now explicitly markets accounting, warehouse, production, assets, HR/payroll/attendance, insurance/tax, approval workflow, e-invoice, and PDF contract signing. Treat this as vendor marketing until the artifact and runtime behavior are verified. **No statutory/accounting correctness claim is made here.** Because EzyERP touches Vietnamese accounting/tax boundaries, `0.0.6` requires the same exact legal-text comparison discipline as the earlier ERP work before any adoption guidance changes.

## Task `0.0.1` → `0.0.2` → `0.0.3` artifact delta 🫙

Exact ZIP facts:

| Version | ZIP SHA-256 | ZIP bytes | Entries |
|---|---|---:|---:|
| `0.0.1` | `b996c35d1440232d4d69d48704e0519d24f6b97601f9c3970afcb27a5584715a` | 1,237,322 | 72 |
| `0.0.2` | `f099f6db194496c46b5fafd32d13e45d475e990a346517f19aec0a6e0c2a4534` | 1,595,601 | 77 |
| `0.0.3` | `137240698b59a4c812dbe8620062f3dfd8f9b3090b0f4921aea936740a2d7e21` | 1,596,137 | 78 |

Class-inventory deltas:

| Step | SDK class add/remove/change | Admin class add/remove/change | Web class add/remove/change | Main static evidence |
|---|---:|---:|---:|---|
| `0.0.1` → `0.0.2` | +146 / -0 / 49 | +89 / -17 / 68 | +82 / -0 / 0 | project creator/admin members, project members UI, my-work/dashboard fragments, tables/index changes |
| `0.0.2` → `0.0.3` | **0 / 0 / 0** | **0 / 0 / 0** | **0 / 0 / 0** | only packaging/version metadata plus `alter_to_add_kpi_plan_item_plan_id_display_order_index.sql` |

The exact zero class-entry CRC delta for `0.0.2` → `0.0.3` is strong artifact evidence that `0.0.3` is not a behavior-changing code release. Its meaningful addition is upgrade migration SQL:

```sql
ALTER TABLE `task_kpi_plan_items`
ADD INDEX `index_plan_id_display_order_id` (`plan_id`, `display_order`, `id`);
```

The fresh-install `tables.sql` already contained the same index in `0.0.2`; `0.0.3` therefore looks like an upgrade-path index backfill rather than a functional change. This still needs migration-runtime verification because a duplicate/missing index failure can have operational impact on existing databases.

The larger `0.0.1` → `0.0.2` jump is functional, not just packaging: SDK classes grow 341 → 487, admin classes 277 → 349, web classes 45 → 127. It adds member/my-work/dashboard surfaces and must not be treated as covered by the `0.0.1` deep-dive. In particular, the `0.0.1` finding “project membership is not authorization” must be retested because membership machinery itself changed.

## Current manifest drift

`scripts/plugin-versions.tsv` still does not represent current upstream for six entries:

| Project | Manifest/release TSV | Current marketplace | Interpretation |
|---|---|---|---|
| `ezyarticle` | `1.5.8` | `1.5.9` | already deep-dived at `1.5.9`; pin adoption still a separate decision |
| `ecommerce` | `1.6.0` | `1.6.2` | already deep-dived at `1.6.2`; pin adoption still blocked by unresolved runtime concerns |
| `ezypayment` | `0.2.5` | `0.2.6` | already deep-dived at `0.2.6`; pin adoption still a separate decision |
| `accounting` | `0.3.8` | `0.3.9` | already deep-dived at `0.3.9`; pin adoption still a separate decision |
| `ezychat` | `0.4.1` | `0.4.2` | already deep-dived at `0.4.2`; artifact rehash unchanged |
| `task` | `0.0.1` | **`0.0.3`** | **new drift; not runtime-reviewed** |

`ezyerp` is not pinned in the TSV at all; the corpus has partial/deep statutory evidence through `0.0.4`, but no `0.0.5/0.0.6` runtime or legal review.

## Skill-library delta

The public skill library now has **16 items**. All **13 previously pinned packages still hash-match exactly**; no silent replacement was detected for ids `1626` through `1700` that are pinned in `upstream.lock.json`.

Current unpinned/newer items:

| Updated | Id | Slug | Package SHA-256 | Static decision |
|---|---:|---|---|---|
| 2026-12-10 07:21:59 UTC | 1705 | `dung-video-capcut-theo-mau` | `8a25445115c16650e1a54fcb6efa6664b491704cd21739716ee13cd30ea4f455` | remain catalog-only/excluded |
| 2026-12-11 09:36:19 UTC | 1720 | `viet-tai-lieu-du-an-tren-cho` | `533de7cfb64baf2ebaea92a9a6387391c33675c3a7eca9afc8011828b20edf6c` | pinned/vendored in this update |
| 2026-12-11 10:10:20 UTC | 1721 | `tu-van-trien-khai-va-demo-nhanh-cho-doanh-nghiep` | `8ae081a90bb8889ae4382cfd9cca3e659c5c958d110f9a8a23916465c871f62e` | pinned/vendored in this update |

Package facts and static review:

- `1720` (`ezyplatform-marketplace-docs`): 4 files, 3 executable/script files, 77,671 uncompressed bytes. It manages marketplace project docs/description/tags/intro video through `ezydocs.js`, uses EzyLogin CLI browser approval, stores a bearer token in `~/.ezyplatform/credentials.json`, and explicitly says not to print or commit that file/token. No hardcoded credential, unexpected exfiltration host, destructive shell pattern, or unsafe zip path was found in static review. It is still an unpinned-at-runtime publishing workflow: using it writes marketplace data and requires owner approval.
- `1721` (`ezyplatform-consulting-demo`): 15 files, 3 executable/script files, 138,309 uncompressed bytes. It is a consulting/demo orchestration skill with admin API writes, plugin installation, page-app generation, backup/change logging, token use, and optional local database bootstrap. Its own rules restrict use to demo sites, require honest demo labels, and forbid printing secrets. No hardcoded credential, unexpected exfiltration host, or unsafe zip path was found in static review. It is powerful automation, not a passive document; runtime behavior is not yet verified.
- `1705` (`bo-skill-video-capcut`): now 47 files, 28 executable/script files, 251,841 uncompressed bytes. Its package hash changed from the previously recorded `a2b9490d2263eb6015aa438f0822da8fcdc76184f3eedaaff8ebfd0441790d19` to the current `8a254451…f455`; the old package bytes are not available in this checkout, so no byte-level old/new diff is claimed. The exclusion rationale still holds: non-EzyPlatform CapCut/YouTube tooling, nested `.gitattributes`/`.gitignore`, installer/CRLF package hazards, unpinned dependencies/model download, and writes under user-level agent skill directories.

Pinning `1720`/`1721` is package provenance, not runtime endorsement. Both skills must still be treated as powerful write-capable automation until independently runtime-reviewed.

## Tooling and supply-chain drift

Pinned git revisions are unchanged and still match upstream `main` exactly:

| Source | Pinned revision | Current `main`/`HEAD` |
|---|---|---|
| `cppai-vn/ezyplatform-cli` | `b2331ee417207d76fb3dbe5707d01bb7a7560bfe` | same |
| `cppai-vn/ezyplatform-docker` | `4cd08df44fc53f27b111d929e784aa674265e785` | same |
| `cppai-vn/agents-plugins` | `3ec632b24e3ae2883f5698b2830b1a6e01cb1147` | same |

AgentKit installer drift **did occur again** after the 2026-12-10 inventory:

- `https://agentkit.best/install.sh` redirects to `https://releases.agentkit.best/install.sh`.
- Current installer length: 35,262 bytes; SHA-256 `259e3e776c830bb246948015f80fa9ff7b605e5660c1ee7b1899e2cf4d891a0a`.
- Server `Last-Modified`: `Sun, 13 Dec 2026 01:43:50 GMT`.
- Pinned stable CLI remains `3.3.2`; beta pin in the installer is `3.4.0-beta.27`.
- The signed channel pointers currently also name stable `3.3.2` and beta `3.4.0-beta.27` (created 2026-12-13 around 03:31 UTC). Signature verification itself was not independently reimplemented here.

Static installer review found no `eval`, no credential/token/secret access pattern, and no unexpected host outside `agentkit.best`, `releases.agentkit.best`, GitHub release URLs, and documentation links. The installer now uses direct per-OS/architecture archive pins for pinned channels, verifies exact SHA-256 and byte size, strictly extracts only the expected binary, rejects absolute/parent/backslash archive paths, uses a private workdir, and falls back to a pinned bootstrap verifier for unpinned/custom installs. The linux/amd64 artifacts named by the installer were independently downloaded and matched exactly:

- stable `3.3.2` archive: 20,224,729 bytes, SHA-256 `8cc3124d3f1d41475515e2d18467bda0fee9a74e56fc47742e25f6315195463d`;
- bootstrap verifier `2.2.0-beta.8` archive: 17,932,463 bytes, SHA-256 `a800fb65dcd6a25331f41326a589c5f9383760f8659707de9d09642fcac71968`.

The lock was therefore refreshed to the current installer hash as a supply-chain pin update. This is not an AgentKit feature/version upgrade: `agentkit.cli_version` and both kit versions remain `3.3.2`.

## Sync verification

After adding exact pins for `1720` and `1721` and refreshing the installer pin:

- `python3 scripts/sync-upstream.py --skip-agentkit` completed and produced **35 skills in `.agents/skills`** without AgentKit.
- `python3 scripts/sync-upstream.py --refresh-ezy-skills` completed and produced **35 Ezy skills in `skills/upstream`**.
- `python3 scripts/sync-upstream.py` completed with cached licensed AgentKit engineer+marketing kits and produced **183 skills in `.agents/skills`**.

These counts are sync-output facts, not proof the new workflows are safe or correct at runtime. `python3 -I skills/upstream/ezyplatform-consulting-demo/scripts/ezyconsult.py --help` exits 0 and prints its command surface; `ezyconsult.py` also passes `py_compile`. Node is not installed on this review VM, so the JavaScript files were not syntax-executed here.

## Immediate follow-up order

1. Deep-dive `ezyerp 0.0.6` first because the release expands production/inventory/costing and still sits inside the legally sensitive Vietnamese accounting/tax boundary. It must include exact current legal-text comparison where the implementation makes statutory claims.
2. Deep-dive `task 0.0.3` second, emphasizing the `0.0.1` → `0.0.2` functional membership/work-management expansion plus the `0.0.3` upgrade-index migration.
3. Runtime-review `1720`/`1721` before treating them as approved operating procedures; they are pinned supply artifacts only.
4. Keep `1705` excluded unless the maintainer explicitly chooses complete free-skill coverage and designs package normalization.
5. Watch AgentKit closely: the installer and signed channel metadata changed within hours of this recheck even though stable remained `3.3.2`.
