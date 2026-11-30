# Deploying Multiple EzyPlatform Instances on Dokploy

This runbook covers deploying many isolated, fresh EzyPlatform instances (>15 instances on one or more servers) from **Dokploy UI** using:

1. **One Private Golden Image** (`deploy/golden/`) containing core `1.6.1`, `EzyArticle 1.5.8`, and your fixed base bundle of free and private/paid plugins & themes.
2. **One Dokploy Custom Template** (`deploy/dokploy-template/`) compliant with Dokploy **Isolated Deployments**, memory-tuned per-instance MySQL 8.0, per-runtime JVM heap limits, and dual Traefik HTTPS domains (`8080` Web + `9090` Admin).

The local development workflow (`compose.yaml`, `./scripts/up.sh`, `scripts/`) stays completely untouched.

---

## 1. Configure your fixed base plugin/theme bundle

Edit `deploy/golden/base-modules.tsv` using 5 tab-separated columns:

```tsv
source	name	version	url_or_path	sha256
```

- `marketplace`: downloads the pinned release from EzyPlatform Marketplace for the base core version (`url_or_path` = `-`). Refer to `scripts/plugin-versions.tsv` for verified free versions on core `1.6.1` (never activate `semi-theme` on `1.6.1`).
- `local`: installs a private or paid ZIP placed in `deploy/golden/private-modules/<file>.zip`. That folder's `.gitignore` blocks `*.zip` and `*.jar` so private archives are never committed to Git.
- Always record the 64-character lowercase `sha256` digest so CI rejects corrupted or tampered archives.

### Build locally to test before pushing

Ensure the stack core image exists locally (built via `./scripts/up.sh` or `docker build`), then build the Golden Image:

```bash
docker build \
  --platform linux/amd64 \
  -f deploy/golden/Dockerfile \
  --build-arg BASE_CORE_IMAGE=ezyplatform-stack/core:1.6.1-1.5.8-4cd08df \
  --build-arg GOLDEN_VERSION=1.6.1-base.1 \
  -t ghcr.io/<your-org>/ezyplatform-golden:1.6.1-base.1 \
  deploy/golden
```

### Build and push via GitHub Actions (private GHCR)

1. Make sure the GHCR package `ghcr.io/<your-org>/ezyplatform-golden` visibility is set to **Private**.
2. If you have private/paid plugin ZIPs, store a `.tar.gz` containing those ZIPs in private storage and set repository secrets `PRIVATE_MODULES_TAR_URL` (and optionally `PRIVATE_MODULES_AUTH_HEADER`).
3. Run `.github/workflows/build-golden-image.yml` (`workflow_dispatch`) with an immutable version tag like `1.6.1-base.1`, or push a Git tag `golden-1.6.1-base.1`. Never deploy `:latest`.

---

## 2. Connect Private Registry & Custom Template in Dokploy

### 2.1 Private Registry Auth (one-time per Dokploy instance)

1. Create a fine-grained GitHub PAT (or classic PAT) with `read:packages` only.
2. In **Dokploy → Settings → Registry**, add `ghcr.io` with that token.
3. For **multi-server Dokploy**, verify every worker server can pull from `ghcr.io` via Dokploy's configured registry credentials.

### 2.2 Option A: Quick test via Dokploy Base64 Import

Update `EZY_GOLDEN_IMAGE` in `deploy/dokploy-template/blueprints/ezyplatform-base/template.toml` to your real private image tag, validate, and generate the Base64 string:

```bash
python3 deploy/dokploy-template/manage-template.py --check
python3 deploy/dokploy-template/manage-template.py --base64 ezyplatform-base
```

In Dokploy: **Create Compose Service → Advanced → Import**, paste the Base64 string, click **Import**, verify **Isolated Deployments** is enabled, update the two domains in the **Domains** tab, and click **Deploy**.

### 2.3 Option B: Self-hosted Custom Template Base URL (recommended for >15 instances)

The template directory (`meta.json`, `docker-compose.yml`, `template.toml`, `logo.svg`) contains **no secrets and no plugin JARs**. To keep even the template list internal:

1. Deploy `deploy/dokploy-template/Dockerfile.static` as a tiny static service inside Dokploy (for example at an internal/private URL reachable by the Dokploy server).
2. In Dokploy **Templates → Settings / Base URL**, point to that static service URL.
3. Whenever you update `blueprints/ezyplatform-base/meta.json` (for example bumping `version` to `1.6.1-base.2`), run:
   ```bash
   python3 deploy/dokploy-template/manage-template.py --sync-meta
   python3 deploy/dokploy-template/manage-template.py --check
   ```

---

## 3. Deploy a new instance from Dokploy UI (1-click flow)

1. Create or open a Project → **Create Service → Template → EzyPlatform Base**.
2. Pick the target **Server** (Server 1 while below ~75% RAM, or Server 2+ as you scale out).
3. Dokploy automatically generates unique 32-character `MYSQL_ROOT_PASSWORD` and `MYSQL_PASSWORD` values and attaches an isolated Docker network to Traefik.
4. In the **Domains** tab, replace the two placeholder domains:
   - Service `ezyplatform`, Port `8080` → `site-a.com` (enable HTTPS / Let's Encrypt)
   - Service `ezyplatform`, Port `9090` → `admin.site-a.com` (enable HTTPS / Let's Encrypt)
5. Click **Deploy**.
6. **Immediately** open `https://admin.site-a.com/setup-admin` and create the super admin account.

### Hardening `/setup-admin` and the Admin domain

Until the first super admin is created, `/setup-admin` is unauthenticated. Treat the window between Deploy and first-admin creation as sensitive:

- Complete `/setup-admin` immediately after the container reports healthy.
- Strongly recommended: protect `admin.<domain>` behind **Cloudflare Access**, VPN, IP allowlist, or Traefik BasicAuth middleware in Dokploy so the Admin panel is not exposed to the open internet.
- Do **not** expose EzyPlatform Socket ports (`3005`, `2208`, `2812/udp`) unless your base bundle explicitly requires the Socket runtime.

---

## 4. RAM budgeting & scaling across servers

Each EzyPlatform stack runs **1 MySQL 8.0 container** (memory-tuned via `--performance-schema=OFF`, `--innodb-buffer-pool-size=64M`, `--max-connections=50`) plus **2 Java 11 JVMs** (`admin/vm-options.txt` and `web/vm-options.txt` written on startup by `entrypoint-golden.sh`).

Default per-instance template limits:
- `MYSQL_MEMORY_LIMIT=384m` (~120–200 MB typical RSS)
- `EZY_MEMORY_LIMIT=1024m` (`ADMIN_MAX_HEAP_SIZE=256m`, `WEB_MAX_HEAP_SIZE=384m`, leaving headroom for JVM metaspace/off-heap)
- Combined budget: **~0.8–1.2 GB RSS per active instance** (measure your real private bundle with `docker stats --no-stream` on 2 live instances and adjust the env vars per site).

| Server RAM | Safe target capacity (keep ~25% headroom for OS/Dokploy/Traefik/bursts) |
|---|---|
| 16 GB | ~10–12 instances |
| 32 GB | ~20–24 instances |
| 64 GB | ~40–48 instances |

When Server 1 approaches ~75% steady RAM usage, attach Server 2 in **Dokploy → Servers** and select Server 2 when deploying new instances from the exact same Template.

---

## 5. Backups & safe upgrades (critical volume rule)

### Backups
- Configure Dokploy's built-in **MySQL Backups** (scheduled dump to S3/R2) per instance.
- Back up the `ezyplatform-data` volume (`/app/ezyplatform`), especially `settings/encryption-keys.txt` and uploaded media/files.

### Upgrading EXISTING instances vs. NEW instances

**Critical Docker volume behavior:** `ezyplatform-data:/app/ezyplatform` is a named Docker volume. Docker populates it from the Golden Image **only on the very first container start when the volume is empty**.

- **New instances** deployed after bumping `EZY_GOLDEN_IMAGE` in `template.toml` automatically get the new core and base plugin bundle.
- **Existing running instances** will **NOT** be upgraded merely by changing `EZY_GOLDEN_IMAGE` and clicking Redeploy — Docker keeps the older `/app/ezyplatform` binaries inside the existing `ezyplatform-data` volume.
- To upgrade an existing instance safely:
  1. Take a fresh MySQL dump + `ezyplatform-data` volume backup first.
  2. Upgrade core/plugins through EzyPlatform's own **Admin UI / CLI upgrade workflow** (Download → verify compatibility → Apply & Restart) or test the migration on a staging copy first.
  3. Never delete volumes (`freshVolumes` / `down -v`) on a live site.
