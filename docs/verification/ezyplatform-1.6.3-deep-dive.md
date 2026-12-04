# EzyPlatform 1.6.3 upgrade deep-dive

Date: 2026-12-04. Scope: the new core release line 1.6.1 → 1.6.3 on a fresh isolated Compose project (`ezy163test`) using the stack-pinned Docker build. This is a focused release verification, not a repeat of every historical plugin deep-dive.

## Version evidence

- Official marketplace download probe: `1.6.3` is the newest real platform ZIP; `1.6.4`, `1.7.0`, and `2.0.0` return 404. The release-notes endpoint incorrectly falls back to the latest notes for unknown versions, so download probes are the stronger evidence.
- Runtime: `/api/v1/platform/version` returned `currentVersion: 1.6.3`, `latestVersion: 1.6.3`, Java 11.
- Image/runtime inspection: `settings/platform.properties` = `1.6.3`; preinstalled EzyArticle module = `1.5.8`; runtime JDK = OpenJDK 11.0.33.
- `./scripts/ezy --version` = `ezy 0.5.2`; the pinned CLI and Docker upstream revisions did not change.

## 1.6.3 artifact verification

Bytecode/API inspection of the jars inside the running image confirms the two release-note mechanisms:

- `FileMetadata` now has `submittedFileName` and `getSubmittedFileName()`.
- Executing `MediaTypes.getMediaFolder("SOURCE_CODE")` against the runtime jar returned `source-codes` (hyphenated), not `source_codes`.
- A real multipart upload named `deepdive original_name.png` was accepted and the Admin API response preserved `originalName` exactly, including the space and underscore.

## 1.6.2 media-access verification

Live probes used a temporary local admin on the isolated project and PNG uploads through `POST /api/v1/media/add`:

- Public `ADDED` media: anonymous `GET /api/v1/media/{hash}.png` on Web returned HTTP 200 with the exact 70-byte PNG body.
- Private media (`notPublic=true`): the same anonymous Web request returned HTTP 500 with an empty body. The log shows `MediaNotFoundException` escaping from `WebApiMediaController`; the file is not exposed, but the status is a server error rather than a clean 403/404.
- Owner-only media (`accessToOwnerOnly=true` through the update API): anonymous Web access likewise returned HTTP 500/empty rather than a clean denial. Admin cookies on the Web lane did not make it accessible because admin identity is not a Web user identity.
- Public media whose DB status was changed from `ADDED` to `PROTECTED`: before the change Web returned 200/70 bytes; after the change it returned 500/empty. This confirms `PROTECTED` is excluded from the default public-status lane, but again the error mapping is poor.

Artifact inspection also confirms the new extension points exist in the runtime jars: `CheckMediaAccessEvent` schema fetchers on Admin/Web, `MediaStatusManager.addPublicStatuses(...)` / `isPublicStatus(...)`, `AdminMediaStatusManager`, `WebMediaStatusManager`, and `AdminEncryptedDataReEncryptor.reEncrypt(...)`.

## Plugin catalog refresh

The pinned manifest was re-probed against `platformVersion=1.6.3`. EzyArticle remains `1.5.8`. Marketplace bumps reflected in `scripts/plugin-versions.tsv` are:

- `graphql` 0.3.2 → 0.3.3
- `ezychat` 0.3.9 → 0.4.1
- `ezydelivery` 0.7.8 → 0.7.9
- `ezysupport` 0.6.3 → 0.6.4
- `ezylogin` 0.4.8 → 0.4.9
- `ezyoa` 0.4.3 → 0.4.4

For those six ZIPs, the downloaded module artifacts were inspected: every embedded `module.properties` version matches the new pin, and the module-type layout matches the existing catalog. Golden-image module SHA-256 values were refreshed where the artifact changed (`ezysupport` 0.6.4). This is artifact-level verification; it is not a full runtime regression matrix for every plugin.

## Regression notes and unverified items

- **Private/protected media denial leaks as HTTP 500.** This is safe from a disclosure perspective in the tested cases, but operationally incorrect and worth reporting upstream. It may predate 1.6.2; no claim is made that 1.6.2 introduced it.
- Disk-upload percentage enforcement, encryption-key re-encryption callbacks, and plugin event handlers were artifact-verified only; no custom plugin was written to exercise those callbacks.
- Per-plugin deep-dive Markdown pages still contain detailed observations made against their earlier versions. The catalog table and manifest were refreshed, but every narrative page has not been re-verified end-to-end on the bumped plugin versions.
- The original shared checkout runtime volume was not upgraded or deleted. The verification used a separate project on ports 19090/18080.
