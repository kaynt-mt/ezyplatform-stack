# Local core-image portability root cause — 2026-12-14

> **Track B — evidence / mechanism / gap.** Scope: why local projects generated from this stack failed on machines other than the machine that had built the stack image. This is an image-distribution/portability analysis, not a claim that EzyPlatform core itself released a version newer than 1.6.3.

## Verdict

The failures were caused by **image distribution**, not by a newly released EzyPlatform core:

1. `ezy new --mode local` inherited `EZY_IMAGE=ezyplatform-stack/core:...` from this stack.
2. `ezyplatform-stack/core` is a **local-only image name**; there is no public Docker Hub repository with that name.
3. A project copied to another machine therefore tried to pull a non-existent repository and failed before the application could start.
4. The public `cppai/ezyplatform-app` image is still `1.6.1`, while this stack pins core `1.6.3` + EzyArticle `1.5.8`, so it is stale rather than a correct fallback.
5. The official `youngmonkeys/ezyplatform*` images are current at `1.6.3`, but they do **not** preinstall/activate EzyArticle, so they are not a drop-in replacement for generated EzyArticle content projects.

## Evidence

| Check | Observed result | Meaning |
|---|---|---|
| Docker Hub repository query for `ezyplatform-stack/core` | HTTP 404 | The generated image reference is not publicly pullable. |
| Docker Hub tags for `cppai/ezyplatform-app` | `latest`, `1.6.1`, `1.5.4`; `1.6.1`/`latest` last updated 2026-11-28 | The CPPAI public image was not updated to core 1.6.3. |
| Docker Hub tags for `youngmonkeys/ezyplatform` and `youngmonkeys/ezyplatform-only` | `1.6.3`/`latest` last updated 2026-12-03; linux/amd64 + linux/arm64 indexes | Upstream did publish current core images. |
| Inspect `youngmonkeys/ezyplatform:1.6.3` filesystem | zero `ezyarticle` entries under both `admin/plugins` and `web/plugins`; no pre-populated `.runtime` activation files | It is not equivalent to this stack's core+EzyArticle image. |
| Inspect this stack's locally built image | hundreds of `ezyarticle` files under admin/web plugin trees and `.runtime/*/plugins.txt` entries `{"name": "ezyarticle", "active": true}` | The generated content-project workflow depends on the custom preinstalled image. |
| Official core download probes | `latest` and `1.6.3` exist; `1.6.4`/`1.7.0` did not exist at check time | No evidence that the incident was caused by a newer core release. |

## Failure chain in generated projects

The pinned upstream CLI's local-project writer uses `EZY_IMAGE` in the generated `docker-compose.yml` and writes `.env` only once. The stack launcher previously supplied the local stack image name through `EZY_LOCAL_IMAGE`. That was correct only on the machine that had already run `./scripts/up.sh` and built the image. On another machine the generated project had no build recipe, so Compose treated the image as a registry reference and failed with pull access denied / repository not found.

Keeping `.env` unchanged on regeneration is correct for secrets and ports, but it also preserved the non-portable image reference. Therefore affected existing projects need an explicit repair, not just a new CLI run.

## Implemented correction

Newly generated local/both projects are now self-contained unless the user explicitly sets `EZY_LOCAL_IMAGE`:

- the launcher copies the small pinned build inputs (`Dockerfile`, `preinstall-modules.py`, `entrypoint.sh`) into `ezyplatform-image/` inside the generated project;
- the generated Compose service gets a `build:` recipe using the same core/EzyArticle versions and digest-pinned base images as this stack;
- `.env` uses the local-only `ezyplatform-local/core:...` tag, making it clear that this is built locally rather than pulled;
- `scripts/repair-ezy-local-project.py` converts existing generated projects in place, preserving unrelated `.env` lines and refusing to overwrite a custom image without `--force-image`.

This avoids requiring Docker Hub/GHCR publication credentials and keeps generated projects reproducible from pinned source. Publishing a prebuilt multiarch image can still be a later optimization, but it is not required for correctness.

## Execution verification

- Unit/integration tests cover parsing the stack build block, injecting it exactly once, copying the build context, preserving user image overrides, repairing an old project, previewing with `--check`, refusing a custom image, and recognizing an already portable project.
- A real `./scripts/ezy new myapp --mode local --no-start --yes` run generated `docker-compose.yml` with the local `build:` recipe, copied all three image build files, and wrote the portable `ezyplatform-local/core:...` tag; `docker compose config` accepted that generated project. The disposable generated passwords/environment were deleted after verification.
- A real `docker compose build ezyplatform` in a repaired temporary project completed successfully and tagged `ezyplatform-local/core:1.6.3-1.5.8-4cd08df` with image label version `1.6.3`.
- The built image contained EzyArticle files in both admin and web plugin trees and `.runtime` activation entries for EzyArticle.

## Residual operational constraints

- First build still needs network access to Docker Hub for the digest-pinned base images and to `ezyplatform.com` for the pinned platform/EzyArticle ZIPs.
- If pins change in a project that already has a same-named local image, use `docker compose up -d --build` or rerun the repair script so Docker rebuilds rather than reusing a stale cache/tag.
- Generated Compose mounts `ezyplatform-data` at `/app/ezyplatform`. Docker populates that named volume only when it is first created; rebuilding or changing the image does **not** rewrite application files already inside the volume. The repair script therefore warns when that volume exists. Any in-place upgrade of a project that previously booted must follow the volume-upgrade/backup procedure rather than deleting data casually.
- This correction does not install or activate additional marketplace plugins beyond the EzyArticle preinstall already defined by the pinned image build.
