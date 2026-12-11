# file-manager

A **Google-Drive-like document-management layer** built on the platform media library — not a standalone file store. Two storage spaces (a shared SYSTEM space + a per-admin/per-user private space), hierarchical folders, multi-file upload, copy/move within and across spaces, **sharing by link** (public / login-only / specific-users, with password + expiry + download/upload permission flags), "Shared with me" + "Links I shared" pages, per-space trash with restore and auto-clean, **storage quotas** enforced atomically at the DB layer, file versioning, recent-access tracking, and granular per-operation admin RBAC.

- **Marketplace version on core 1.6.1:** `0.0.1` · free · category `utilities` · modules `web-plugin` + `admin-plugin` (NO socket module) · package `org.youngmonkeys.file.manager` · author `tvd12`. **Requires ezyarticle installed** (declared `dependencies=ezyarticle` in both module.properties).
- **Verified:** 2026-12-02 on the native dev runtime (`C:\ezyplatform-dev-site`, admin `9190` / web `8180`, core 1.6.1, ezyarticle 1.5.8 + freestyle present). This is the first deep-dive performed entirely against the native runtime with a from-scratch plugin install.
- **Method:** installed via platform CLI (`install file-manager -v`); complete route extraction from live `/management/apis` on both lanes; entity model from the shipped migration DDL + live `information_schema`; end-to-end live probes (folder create → upload → attach → share → enforce) with real evidence; bytecode analysis (`javap -p -c`) of `file-manager-{admin,web}-plugin-0.0.1.jar` + `file-manager-sdk-0.0.1.jar`.
- **Runtime census:** **102 file-manager routes on the admin lane** (86 API + 16 views/static) under `/file-manager/`; **62 on the web lane** (51 API + 11 views/static) under `/api/v1/file-manager/` + `/file-manager/`. **9 tables.** Web lane total route count 496 (healthy — confirms clean-runtime scanning per OQ-62, no degradation).

---

## Feature inventory

Status: ✅ dev-verified · 🫙 artifact-only · ❌ absent · ❓ unknown (→ open-questions)

| Feature | Status | Evidence |
|---|---|---|
| **Media-library reuse** (files ARE platform media rows) | ✅ dev-verified (live + DB + bytecode) | `FileManagerMediaService` wraps platform `MediaService`; `markAsFileManagerMedia` sets `groupName="file_manager"`, `status="PROTECTED"`, `notPublic=true`, `accessToOwnerOnly`. DB proof: `file_manager_files.media_id=1` → `ezy_medias` id 1 with `group_name='file_manager'`, `status='PROTECTED'`, `public_media=0`. **Vendor claim CONFIRMED** — it reuses the media library, no parallel blob store |
| Two storage spaces (SYSTEM shared + per-admin/per-user private) | ✅ dev-verified | `FileManagerOwnerType` enum `SYSTEM/ADMIN/USER`; `SYSTEM_OWNER_ID=0`. Live: dashboard returns `systemUsage{ownerType:SYSTEM,ownerId:0}` + `myUsage{ownerType:ADMIN,ownerId:1}`. Transferred file got `ownerType:SYSTEM,ownerId:0,creatorType:ADMIN` |
| Space isolation | ✅ dev-verified | file id 1 (ADMIN space) queried via `/system/files/1` → `404 {"file":"notFound"}`. Spaces are isolated at the service layer by `(owner_type, owner_id)` scoping on every query |
| Hierarchical folders | ✅ dev-verified | `POST /my/folders/add {"name","parentId"}` → 200 creates folder with materialized `id_path` (`/1/`). Multi-level via `parent_id`; `id_path` enables descendant-containment checks |
| Multi-file upload with progress/cancel | 🫙 artifact-only | `POST /my/media/upload` + `POST /system/media/upload` routes live; progress/cancel is client-side JS (`file-manager.js`), not server-verified. Upload itself verified working (below) |
| **Upload media-type constraint** (JPEG/PNG only in practice) | ✅ dev-verified (constraint) | Uploads delegate to platform `AdminMediaControllerService.addMedia` — the **platform media library's** type gate. PNG/JPEG accepted (200, media created); **txt/pdf/zip/docx/gif/mp3/mp4/svg/csv/json all rejected `400 {"fileType":"invalid"}`** — even real valid GIF/PDF. The gate content-sniffs and only accepts raster photo types. **This is a platform media-library constraint inherited by file-manager, NOT a file-manager bug** — but it means file-manager v0.0.1 is effectively an image/document store only for JPEG/PNG through the standard upload path |
| Copy/move within a space | ✅ dev-verified | copy file 1 → new file id 3 with **new media_id 3** (deep media copy, consumes quota). Same-owner move uses efficient reparenting |
| Copy/move across spaces (transfer) | ✅ dev-verified | `POST /transfers/copy` my→system → file id 4 `ownerType:SYSTEM`. Cross-owner "move" = copy-then-delete-originals. Cycle prevention: copying a folder into its own descendant → `400 targetFolderId invalid` |
| **Sharing by link** (PUBLIC/LOGGED_IN/SPECIFIC) | ✅ dev-verified | `FileManagerShareAccessType` enum `PUBLIC/LOGGED_IN/SPECIFIC`. PUBLIC share serves file bytes anonymously; SPECIFIC anonymous → `403 loginRequired`. Access enforcement verified live |
| Share password protection | ✅ dev-verified | password share: no pw → `403 passwordRequired`; wrong pw → `403 passwordInvalid`; correct pw → `200 {"shareKey":"***"}`. Passwords BCrypt-hashed via platform `PasswordManager` (bytecode) |
| Share expiry | ✅ dev-verified | `checkViewer` throws `expired` when `isExpired(now)`. Live: DB-seeded past expiry → `403 {"share":"expired"}`. Note: the create-time validator rejects past `expiredAt` (`400 expiredAt invalid`), so expired shares can't be created directly — enforcement is for time passing after creation |
| Share download permission | ✅ dev-verified (with a GAP) | `downloadAllowed=false` → `/download` → `403 {"share":"downloadDenied"}`. **BUT `/view` still streams the identical bytes** — see the security gap below |
| Share upload-into-shared-folder | ✅ routes+artifact | `POST /share-links/{token}/files/add` + `/media/upload` routes; `getUploadFolder` enforces `uploadAllowed` (`uploadDenied`) + requires a logged-in viewer (`loginRequired`). Not live-probed end-to-end |
| "Shared with me" + "Links I shared" pages | ✅ routes+live | `GET /my/shared-with-me`, `GET /my/shares`, `GET /my/target-shares` all live (empty but 200). Views `/file-manager/shared-with-me`, `/file-manager/shares` render |
| Per-space trash with restore | ✅ dev-verified | trash file 2 → `status:TRASHED` + `trashedAt` set; restore → back to `ACTIVE`, `trashedAt=0`. Trash listing per space |
| Trash auto-clean | ✅ artifact+bytecode | `AdminFileManagerTrashCleanupWorker` scheduled via `AdminScheduler.scheduleAtFixRate` — **every 60 min** (5-min initial delay), batch 100 × up to 100 batches/run, deletes items trashed before `now - retentionDays` (default 30) |
| **Storage quotas** | ✅ dev-verified end-to-end | Set quota 100 bytes on ADMIN/1 (73 used) → attach 73-byte file → **`400 {"storage":"quotaExceeded"}`**; raise to 1000 → success, usage 146. **Atomic DB enforcement** (below). Quotas: global/per-admin/per-user/per-system + per-owner override rows |
| Per-owner quota override | ✅ dev-verified | `PUT /quotas {ownerType,ownerId,maxSize}` → 204; row in `file_manager_quotas`; `getMaxSize` reads it before falling back to type defaults |
| Granular per-operation admin RBAC | ✅ dev-verified | `GET /permissions` → `{systemView,systemUpload,systemEdit,systemDelete,systemShare,systemTrashManage,personalUse,crossSpaceTransfer,quotaManage,settingsManage}` all true for superadmin. 10 feature flags `file_manager_*` mapped to URIs in `AdminFileManagerFeatures` — wireable into admin roles |
| File versioning | ✅ dev-verified | upload fresh media → `POST /files/1/versions/add` → version becomes 2, mediaId updates; `GET /files/1/versions` returns chain v2(NEW_VERSION,current)+v1(CREATED). `file_manager_file_histories` records every action. Cap `file_manager_max_file_versions` default 10 |
| Recent-access tracking | ✅ dev-verified | `file_manager_recent_accesses` row written on folder-path access (`accessor_type/id`, `target_type/id`, `access_count`). 60-second update interval throttle |
| File/folder history (audit) | ✅ dev-verified | `file_manager_file_histories`/`_folder_histories` record `CREATED/NEW_VERSION/VERSION_RESTORED/RENAMED/MOVED/TRASHED/RESTORED/DELETED` with actor. Two index appenders `file_manager_{file,folder}_histories_index` **started=true** (ON by default — unusual) |
| English + Vietnamese UI | ✅ artifact | `messages.properties` + `messages_vi.properties` ship on both lanes (+ `messages_ar` Arabic). Thymeleaf templates under `resources/templates/file-manager/` for every page |
| Share token security | ✅ artifact | `SecureRandom.nextBytes(24)` + Base64url → 32-char unpredictable tokens; `UNIQUE key_share_token`. Tokens masked (`****`) in API responses but embedded in `adminUrl`/`webUrl`. Share access keys compared with `MessageDigest.isEqual` (constant-time) |

### What file-manager does NOT do

| Gap | Status |
|---|---|
| General-purpose document storage (PDF/txt/zip/docx) | ❌ **VERIFIED 2026-12-02 — constrained by the platform media library.** The upload path only accepts JPEG/PNG raster images; all document/archive/other-media types rejected `400 fileType invalid`. The vendor's "document management" framing is overstated for v0.0.1 — it is effectively an image/file store bounded by what `MediaService` accepts. (Whether the platform media library can be configured to accept more types is ❓ — see open questions) |
| `downloadAllowed=false` actually protecting content | ❌ **VERIFIED GAP** — `/view` bypasses it (see security section) |
| Socket/realtime lane | ❌ — no socket module exists (web+admin only). No realtime file events |
| True cross-space "move" | ❌ — cross-owner move is copy-then-delete, not atomic. Same-owner move is a real move |
| Public file serving by direct URL | ❌ **by design** — files are private; anonymous direct access → `401`. Only share-links expose content |

---

## Complete endpoint inventory

Runtime-extracted from live `/management/apis` on both lanes. **Admin: 86 API + 16 views/static. Web: 51 API + 11 views/static.** Admin mount prefix `/file-manager/api/v1/` (API) and `/file-manager/` (views); web lane `/api/v1/file-manager/` (API) + `/file-manager/` (views).

The surface is symmetric: **`my/*`** = the caller's personal space, **`system/*`** = the shared SYSTEM space (admin lane), **`share-links/{token}/*`** = anonymous/authenticated share access, **`transfers/*`** = cross-space, plus admin-only **`quotas`/`settings`/`dashboard`/`permissions`**.

### Files & folders — personal space (my) — both lanes

| Method+Path | Purpose |
|---|---|
| `POST /my/folders/add` · `PUT /my/folders/{folderId}/rename` | create/rename folder. Contract: `{name, parentId}` — `parentId:0` = root |
| `GET /my/folders/{folderId}/folders` · `/files` · `/path` | list child folders/files; breadcrumb path (writes recent-access) |
| `POST /my/media/upload` | upload media (multipart field `file`) → creates a platform media row. Returns media `{id,...}` |
| `POST /my/files/add` | attach an uploaded media as a file. Contract `{folderId, mediaId, name}` — **the media-id-first model**: upload then attach |
| `GET /my/files/{fileId}` · `/download` | file metadata; stream bytes (gated) |
| `PUT /my/files/{fileId}/rename` | rename |
| `POST /my/files/{fileId}/versions/add` · `GET /my/files/{fileId}/versions` · `GET .../versions/{versionId}/download` · `POST .../versions/{versionId}/restore` | versioning |
| `POST /my/items/copy` · `/move` · `/trash` | bulk copy/move/trash. Contract `{fileIds[], folderIds[], targetFolderId}` |
| `GET /my/search/files` · `/search/folders` | search (keyword) |
| `GET /my/trash/files` · `/trash/folders` · `POST /my/trash/restore` · `/trash/delete` · `/trash/empty` | trash lifecycle |
| `GET /my/storage-usage` | quota usage `{usedSize, maxSize, unlimited, remainingSize}` |

### System space — admin lane only

Mirror of `my/*` under `/system/*` (`/system/folders/add`, `/system/files/add`, `/system/media/upload`, `/system/items/*`, `/system/trash/*`, `/system/storage-usage`, `/system/search/*`, `/system/shares*`). Web lane exposes only read-only system access (`GET /system/files/{id}`, `/download`, `/view`, folder listings) — **no system write on the web lane**, correct since system-space management is an admin function.

### Sharing — both lanes

| Method+Path | Purpose |
|---|---|
| `POST /my/shares/add` · `PUT /my/shares/{shareId}` · `DELETE /my/shares/{shareId}` · `GET /my/shares` · `GET /my/shares/{shareId}` | share CRUD. Create contract: `{targetType:FILE\|FOLDER, targetId, accessType:PUBLIC\|LOGGED_IN\|SPECIFIC, password?, expiredAt, downloadAllowed, uploadAllowed, recipients:[{type,id}], updatePassword}` |
| `GET /my/shared-with-me` · `GET /my/target-shares` | shares others gave me; shares on my items |
| `GET /share-recipients/suggest` | recipient autocomplete |
| `GET /share-links/{shareToken}` | open a share (increments view count) — anonymous for PUBLIC |
| `GET /share-links/{shareToken}/files/{fileId}` · `/download` · `/view` | shared file metadata + streaming |
| `GET /share-links/{shareToken}/folders/{folderId}/files` · `/folders` · `/path` | browse a shared folder tree |
| `POST /share-links/{shareToken}/password` | submit password → share-access-key cookie |
| `POST /share-links/{shareToken}/files/add` · `/media/upload` | upload into a shared folder (requires uploadAllowed + login) |
| `GET /file-manager/s/{shareToken}` | the share-opening view page (the URL embedded in adminUrl/webUrl) |

### Transfers / quotas / settings / dashboard — admin lane

| Method+Path | Purpose |
|---|---|
| `POST /transfers/copy` · `/transfers/move` | cross-space copy/move. Contract adds `{sourceOwnerType, targetOwnerType}` |
| `GET /quotas` · `PUT /quotas` · `DELETE /quotas/{ownerType}/{ownerId}` · `GET /quotas/{ownerType}/{ownerId}/usage` · `POST .../usage/recalculate` | quota management |
| `GET /quota-defaults` · `PUT /quota-defaults` | global/admin/user/system default quota sizes |
| `GET /settings` (HTML form) · `PUT /settings` | plugin settings (full-form save, no partial update) |
| `GET /dashboard` | storage overview `{systemUsage, myUsage, file counts, share counts, recent files}` |
| `GET /permissions` | caller's operation-permission map (the 10 feature flags) |

### Admin views (16) / Web views (11)

Admin: `/file-manager/` `/dashboard` `/my-files` `/system-files` `/shares` `/shared-with-me` `/trash` `/quotas` `/settings` `/share-open` + `/s/{shareToken}` + static css/js. Web: `/file-manager` `/my-files` `/my-shares` `/shared-with-me` `/system-files` `/trash` `/share-open` + `/s/{shareToken}` + static.

---

## Entity model — 9 tables, with relationships

Extracted from the shipped `resources/scripts/scripts.sql` and confirmed live in `information_schema`. Platform-standard style: **no FK constraints** — logical references validated at the service layer. Polymorphic ownership throughout: `owner_type` (`SYSTEM`/`ADMIN`/`USER`) + `owner_id` (0 for SYSTEM). `creator_type`/`creator_id` track who acted. Composite indexes optimized for keyset pagination.

**Storage core:**
- **`file_manager_folders`** (15 cols) — PK `id`, UNIQUE `(owner_type,owner_id,parent_id,name,trashed_root_id)`. `parent_id` hierarchy + **`id_path` materialized path** (`/1/3/`) — the descendant-containment mechanism used for share scoping and copy-cycle prevention. `trashed_root_id` (the top-most trashed ancestor), `trashed_at`, `status` ACTIVE/TRASHED.
- **`file_manager_files`** (18 cols) — PK `id`, **UNIQUE `media_id`** (one file per media row — enforces the media-library linkage). `folder_id`, `extension`, `media_type`, `mime_type`, `file_size`, **`version`** (current version number), `trashed_root_type/id` (files can be trashed directly or via a parent folder), `status`. Indexes on `(owner,folder,status,name)`, `(owner,file_size)` — for quota accounting.
- **`file_manager_file_histories`** (18) — full audit: `file_id`, `version`, `action` (CREATED/NEW_VERSION/VERSION_RESTORED/RENAMED/MOVED/TRASHED/RESTORED/DELETED), `media_id` (the media for that version — **old versions keep their own media_id**, enabling version restore/download), snapshot of name/ext/mime/size, actor.
- **`file_manager_folder_histories`** (13) — folder audit mirror.

**Sharing:**
- **`file_manager_shares`** (18 cols) — PK `id`, **UNIQUE `share_token`** (64-char column; 32-char base64url tokens). Polymorphic target `target_type`(FILE/FOLDER)+`target_id`. `access_type` (default `LOGGED_IN`), **`password_hash`** (nullable — presence = protected), `expired_at`, `download_permission` (default ALLOWED) + `upload_permission` (default DENIED), `view_count` denormalized, `status` ACTIVE/REVOKED. Index `(status, expired_at)` for expiry scans.
- **`file_manager_share_recipients`** (7) — `share_id` + polymorphic `recipient_type`/`recipient_id`, UNIQUE `(share_id,recipient_type,recipient_id)`. The SPECIFIC-access allowlist.

**Quotas + accounting:**
- **`file_manager_quotas`** (9) — UNIQUE `(owner_type,owner_id)`, `max_size` (0=unlimited). Per-owner override rows.
- **`file_manager_storage_usages`** (9) — UNIQUE `(owner_type,owner_id)`, **`used_size`** (signed bigint — can go negative transiently), `file_count`, `active_file_count`, `active_share_count`. The denormalized accounting counters the quota check reads.

**Engagement:**
- **`file_manager_recent_accesses`** (11) — UNIQUE `(accessor_type,accessor_id,target_type,target_id)`, `access_count`, `accessed_at`. Powers "recent files" on the dashboard.

**Relationship map:** `files.media_id` → `ezy_medias.id` (the platform media library — **the only hard cross-plugin reference**); `folders` 1—N `folders`(parent_id)/`files` · `files` 1—N `file_histories` · `shares` 1—N `share_recipients` · `shares` polymorphically reference file/folder · quotas/storage_usages keyed by owner. Everything user/admin-linked by bare id.

---

## Integration surfaces

- **Admin APIs:** the full `/file-manager/api/v1/` inventory — automation-complete for external document sync, migration, quota ops, share management.
- **Web APIs:** `/api/v1/file-manager/` — the end-user document surface (personal space + share access + read-only system). Powers a customer-facing file portal.
- **Settings keys (14, prefix `file_manager_`):** `allow_user_use_file_manager` (default false), `allow_user_view_system_files` (false), `max_upload_file_size` (0=use platform default), `allowed_extensions` (empty=allow all that pass the media-type gate), `trash_retention_days` (30), `max_file_versions` (10), `default_share_access_type` (LOGGED_IN), `default_share_expiration_days` (0), `default_share_download_allowed` (true), `default_share_upload_allowed` (false), `public_share_password_required` (false), `global_quota_size` (0), `admin_quota_size` (-1=unset→global), `user_quota_size` (-1). Write via `PUT /file-manager/api/v1/settings` (full-form only).
- **Data appenders (2):** `file_manager_file_histories_index`, `file_manager_folder_histories_index` — both **started=true** (ON by default, unlike most of the ecosystem).
- **Trash-cleanup scheduler:** `AdminScheduler`-driven worker, fixed-rate 60 min. Not a data-appender — always running once the admin lane boots.
- **Page-fragment contract:** registers fragment names for `file_manager_{my_files,my_shares,share_open,shared_with_me,system_files,trash}` pages via ezyarticle's `PageFragmentManager` — the same theme-composition mechanism as ezyarticle.
- **View-decorator internal events:** `file_manager_{my_files,my_shares,share_open,shared_with_me,system_files,trash}_view_decorator` — extension points for other plugins/themes to inject view data.

## Composable behaviors

**The media-library reuse is the canonical composition.** file-manager does not reinvent blob storage — it layers folder/share/quota semantics on top of the platform `MediaService`/`FileSystemManager`. Every file is a platform media row hardened to `PROTECTED` + `notPublic` + `accessToOwnerOnly`, so the platform's existing media-serving machinery (`WebMediaControllerService`) does the actual byte streaming while file-manager adds the permission/share-link gate in front. **Consequence: anything that hardens or extends the platform media library automatically affects file-manager** — and conversely, file-manager's files are visible in the platform media library (grouped under `file_manager`).

**File serving is defense-in-depth.** A file is protected at two layers: (1) the platform media row is `notPublic`/`PROTECTED` so the media library won't serve it publicly, and (2) file-manager's `/download`/`/view` endpoints enforce ownership/share-link/password/expiry before delegating to `streamMedia`. The share-link layer is the *only* way anonymous users reach content.

**Dependency direction:** file-manager → ezyarticle (for `PageFragmentManager` only — see the dependency finding) → platform core. Nothing else depends on file-manager. It is a leaf capability plugin.

---

## The ezyarticle dependency — RESOLVED (2026-12-02, artifact-verified)

**Why file-manager requires ezyarticle, precisely.** Scanning all three jars for `ezyarticle` references: exactly **2 classes** touch ezyarticle, both for the same reason —

1. `org.youngmonkeys.file.manager.config.FileManagerPageFragmentConfig` (sdk) injects `org.youngmonkeys.ezyarticle.sdk.manager.PageFragmentManager` and calls `registerFragmentNames`.
2. `WebFileManagerViewControllerService` (web) references `org.youngmonkeys.ezyarticle.web.manager.WebPageFragmentManager`.

**The dependency is purely for the page-fragment composition contract** — the same mechanism ezyarticle themes use to inject content fragments into pages. file-manager registers its page-fragment slots (`file_manager_my_files`, etc.) so its pages compose within the platform's rendering pipeline. It does **NOT** use ezyarticle posts for file metadata, does **NOT** use ezyarticle pages for its UI content. The compile-time `systemPath` dependency on `ezyarticle-sdk`/`ezyarticle-web-plugin` jars (in `dependencies.xml`) exists only to resolve `PageFragmentManager`/`WebPageFragmentManager`.

**Consequence:** file-manager cannot boot without ezyarticle because the bean-injection of `PageFragmentManager` would fail — exactly the same coupling mechanism documented in the ezyarticle catch-all finding. This is a narrow, single-purpose dependency, not a deep content coupling.

---

## Security model — sharing + quota + file-serving (verified 2026-12-02)

**Sharing-access enforcement chain** (`FileManagerShareAccessService`, bytecode + live):
1. `loadShareAccess`: token must exist + share status ACTIVE, else `404 share notFound`. Target file/folder must be ACTIVE.
2. `checkViewer`: (a) `isExpired(now)` → `expired`; (b) owner always passes; (c) PUBLIC passes; (d) otherwise viewer must be logged in (`loginRequired`); (e) SPECIFIC additionally requires `isShareRecipient` (`notRecipient`).
3. `checkShareKey`: if password-protected and not owner, the request must carry a valid share-access-key (else `passwordRequired`/`passwordInvalid`).
4. Folder-scope containment: `getSharedFolderOrThrow` uses `FileManagerIdPaths.isSameOrDescendant` so a folder share only exposes its own subtree — you cannot escape to a sibling/parent via a crafted folderId. Files validate their folder is within the shared root.

**Cryptographic posture (all positive):**
- Share passwords → platform `PasswordManager.hashPassword` (BCrypt) at rest; verified via `isMatchingPassword`.
- Share tokens → `SecureRandom` 24 bytes base64url (192 bits entropy).
- Share access keys → `MessageDigest.isEqual` constant-time comparison.
- Password cookie `file_manager_share_<token>` → **HttpOnly + Secure**.

**Quota enforcement (atomic, race-safe):**
- `getMaxSize` resolution: per-owner quota row → else SYSTEM→unlimited(0); ADMIN→`admin_quota_size` setting; USER→`user_quota_size`; negative(-1)→fall back to `global_quota_size`. 0 = unlimited.
- `checkStorage` is a pre-check, but the real enforcement is `increaseStorageUsage` → `updateToIncreaseUsageWithinMaxSize` — a **conditional SQL UPDATE that only succeeds if within quota**; 0 rows updated → `FileManagerQuotaExceededException`. Race-safe at the DB layer.
- Enforced on upload, copy (target owner), and share-upload. Verified live (400 quotaExceeded).

**File-serving gate:** anonymous direct access to `/my/files/{id}/download` or `/system/files/{id}/download` → `401 token invalid`. Web lane rejects admin tokens (correct lane isolation — web users need user tokens). Owner + correct-lane token → streams bytes.

---

## Confirmed security concerns (verified 2026-12-02)

1. **`downloadAllowed=false` is bypassable via `/view` — CONFIRMED GAP.** `viewFile` and `downloadFile` in `WebFileManagerShareLinkControllerService` are byte-identical except `viewFile` uses `getSharedFile` (no download-permission check) while `downloadFile` uses `getSharedFileToDownload` (enforces it) — **both then call the same `streamFile`→`streamMedia`**. Verified live: a share with `downloadAllowed=false` returns `403 downloadDenied` on `/download` but `200` + the full file bytes on `/view`. **The download-permission flag only gates the `/download` path, not content access** — anyone who can view can obtain identical bytes. The flag is effectively cosmetic for non-image files (and even for images, the bytes are served). Treat "disable download" as not-a-security-control in v0.0.1.

2. **Share URL ports are wrong on a non-default-port install** — `adminUrl`/`webUrl` in share responses used `9090`/`8080` (the platform defaults) even though the dev-site runs on `9190`/`8180`. The `web_url`/`admin_url` platform settings are not configured for this instance, so generated share links point at the wrong port. Cosmetic/config (fixable via settings) but operators must set the correct base URLs or share links break.

3. **Path traversal:** folder/file **names** containing `.`/`..` are rejected by the validator (bytecode `ldc "."`/`ldc ".."` checks) — no traversal via names. File bytes are served by media-id through the platform `FileSystemManager.getMediaFilePath` (server-generated hashed filenames), not by user-controlled paths — no traversal in the file-serving path. Positive.

4. **No rate-limiting observed** on the password-attempt endpoint (`/share-links/{token}/password`) — unlimited password guesses against a share. Combined with BCrypt verification (slow) this is partially self-mitigating, but there is no lockout. ✅ answered 2026-12-11: ezydefence does not provide meaningful default brute-force protection (see [open-questions](../open-questions.md) row 74).

---

## Known gaps + open questions

- ~~Does file-manager reuse the platform media library~~ — **resolved 2026-12-02: YES, fully.** See the media-reuse finding; files are `ezy_medias` rows hardened to PROTECTED. No parallel blob store.
- ~~The sharing-permission model~~ — **resolved 2026-12-02.** Full enforcement chain verified; one gap (`/view` bypasses download-denied).
- ~~Quota enforcement~~ — **resolved 2026-12-02: atomic DB-level conditional update, race-safe.** Verified live.
- ~~The ezyarticle dependency~~ — **resolved 2026-12-02: page-fragment composition only** (2 classes, `PageFragmentManager`/`WebPageFragmentManager`). Not content coupling.
- **Upload media-type ceiling — can the platform media library accept PDF/txt/zip?** — file-manager inherits whatever `MediaService` accepts; only JPEG/PNG pass in practice. Whether the platform media type detection is configurable (a setting/allowlist) or hardcoded is ❓ — determines if file-manager can ever be a general document store. → open questions.
- **Password-attempt rate-limiting** — no lockout observed on the share-password endpoint. Whether any platform layer throttles it is ❓.
- **Upload-into-shared-folder end-to-end** — routes + enforcement logic verified in bytecode (`uploadDenied`/`loginRequired`) but not live-probed with a real second user. Residual.
- **`PUT /settings` requires a full-form payload** — partial updates rejected with unrelated-field errors (`trashRetentionDays invalid` etc.). Operators must submit all fields. Verified live.

## Evidence log — 2026-12-02

1. **Install:** `install file-manager -v` via platform CLI (windows classpath workaround — `cli.sh` glob fails on Windows, used `java -cp 'lib/*' CLI` directly). Both lanes' files extracted; activated `admin-plugin` + `web-plugin`. Lane restart required regenerating the `lane-{admin,web}-cmdline.txt` modules-classpath snapshots to include file-manager entries (Windows CLI cannot start/stop lanes — the dev-site uses detached snapshots).
2. **Route extraction:** live `/management/apis` with bearer token — admin 2299 total routes / 102 file-manager; web 496 total / 62 file-manager. (Note: `/management/apis` returns `401` without a token once security initializes — the earlier no-token 200 was a boot-transient.)
3. **Schema:** 9 tables created by migrations on boot; column detail from shipped `scripts.sql` + `information_schema`. `ezy_medias` confirmed present.
4. **Live probes (all real):** folder create → 200 `ownerType:ADMIN`; PNG upload → media id 1; attach → file id 1 (`mediaId:1`); DB shows `ezy_medias` id 1 `group_name=file_manager,status=PROTECTED,public_media=0`; storage usage `usedSize=73` exact. Quota: set 100B → attach 73B → `400 quotaExceeded`; raise to 1000 → success (usage 146). Share PUBLIC → anonymous `/download`+`/view` stream real PNG bytes; invalid token → `404`. downloadAllowed=false → `/download` `403 downloadDenied` but `/view` `200` bytes. Password share → no/wrong/correct pw → `passwordRequired`/`passwordInvalid`/`200 shareKey`. SPECIFIC anon → `403 loginRequired`. DB-seeded expiry → `403 expired`. Copy → deep media copy (new media_id). Transfer my→system → `ownerType:SYSTEM`. Trash→restore → ACTIVE. Versioning: fresh media → version 2, chain correct. Anonymous direct `/my/files/1/download` → `401`; admin token on web lane → `401`; cross-space `/system/files/1` → `404`.
5. **Upload-type matrix (live):** png/jpg → 200; txt/pdf/zip/docx/gif/mp3/mp4/svg/csv/json → `400 fileType invalid` (even valid GIF/PDF). Upload delegates to platform `AdminMediaControllerService.addMedia`.
6. **Bytecode analysis (javap -p -c):** `FileManagerMediaService` (media reuse/transform), `FileManagerShareAccessService` (enforcement chain), `FileManagerShareService` (BCrypt/SecureRandom/MessageDigest), `FileManagerQuotaService` (atomic quota update), `FileManagerTransferService` (copy/move/cycle-check), `FileManagerSettingService` (settings vocabulary), `AdminFileManagerFeatures` (10 feature flags), `WebFileManagerShareLinkControllerService` (the view/download gap), `FileManagerPageFragmentConfig` (ezyarticle coupling), trash-cleanup worker/schedule, request-model contracts. Jars `file-manager-{admin,web}-plugin-0.0.1.jar`, `file-manager-sdk-0.0.1.jar`.
7. Test artifacts: folder id 1, files id 1-4, media id 1/2/3/5, shares id 1-5, several `.png` files left in the dev DB + media storage (my/system spaces). Quota reset to unlimited afterward.
8. **Dev-site state change:** file-manager installed+activated on both lanes; lane cmdline snapshots regenerated (originals backed up to `D:\ezyplatform-sandbox\lane-*-cmdline.bak`). freestyle/ezyarticle rendering confirmed intact afterward (`/` 200, `/posts` 200). MySQL (actually MySQL 8.4.13, not MariaDB as sometimes documented) had to be started — it was down, causing initial 500s.
---

## Lane-B artifact refresh — 2026-12-10 (bytecode diff)

`file-manager 0.0.2` is bytecode-proven to be nearly identical to 0.0.1: no class additions/removals or bytecode changes in sdk/web jars, and only the file/folder index appenders changed in admin. Existing 0.0.1 runtime findings therefore carry forward, including the `/view` versus `downloadAllowed` behavior and share/security model. The new artifact review also underscores that trash cleanup is irreversible deletion, public share links are capability URLs with optional passwords, and recent-access tracking has no privacy-retention worker. Evidence: [lane-B artifact report](../research/free-plugin-lane-b-platform-infrastructure-2026-12-10.md#13-file-manager).


[Back to the plugin index](README.md)
