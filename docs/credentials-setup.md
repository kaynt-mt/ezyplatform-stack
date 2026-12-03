# Credentials and keys setup guide

> **Track A — how-to / using / operating.** Operational procedure: answers "how do I do X?" For verified mechanism/gap truth, see the Track B docs in the [docs index](README.md#the-two-research-tracks).

This guide tells you — or your automation/agent — exactly **where to create
each credential** this stack needs, what scope it requires, and how to supply
it. Nothing here is committed to Git. Follow it top to bottom for a full setup.

Credentials are grouped by what you are doing:

| I am setting up... | Sections I need |
|---|---|
| Local development only | None — no credentials needed for local dev. `up.sh` auto-generates DB passwords. |
| Dokploy production deployment | [1. Dokploy API key](#1-dokploy-api-key), [2. GitHub PAT for GHCR](#2-github-pat-for-ghcr), optionally [3. Private plugin bundle](#3-private-plugin-bundle-optional) |
| AgentKit (optional) | [4. AgentKit API key](#4-agentkit-api-key-optional) |

---

## 1. Dokploy API key

**Needed for:** the deployment automation (`deploy-instance.py`) and any
API-driven Dokploy management.

**Where to create it:**
1. Sign in to your Dokploy panel.
2. Go to **Settings → API Keys** (in some versions: **Profile/User → API Keys**).
3. Click **Create API Key**, give it a name (e.g. `ezyplatform-deploy`), copy it immediately — it is shown only once.

**How to supply it** — as an environment variable, never in Git:

```bash
# Linux / macOS / Git-Bash
export DOKPLOY_BASE_URL="https://your-dokploy-host"   # no trailing slash
export DOKPLOY_API_KEY="paste-the-key-here"
```

```powershell
# Windows PowerShell
$env:DOKPLOY_BASE_URL = "https://your-dokploy-host"
$env:DOKPLOY_API_KEY = "paste-the-key-here"
```

**Security notes:**
- Treat it like a password. Anyone with it controls your Dokploy instance.
- If it is ever pasted in chat, logs, or a screenshot — **rotate it** (delete
  and create a new one in the same Dokploy screen).
- Dokploy sits behind Cloudflare here: scripts calling its API must send a
  normal browser User-Agent, or Cloudflare bot protection returns error 1010.
  `deploy-instance.py` already does this.

---

## 2. GitHub PAT for GHCR

**Needed only if your golden image GHCR package is PRIVATE.** If you build the
free-only bundle and keep the image public, you can skip this for pulling —
but you still need `GITHUB_TOKEN` (auto-provided) to push in CI.

**Where to create it:**
1. Go to <https://github.com/settings/tokens> (or GitHub → your avatar → **Settings → Developer settings → Personal access tokens**).
2. Choose **Tokens (classic)** → **Generate new token (classic)**, or use a fine-grained token scoped to your org.
3. Required scope: **`read:packages`** only. Do not grant more.
4. Copy the token.

**Where it is used — two distinct places:**

**(a) Dokploy registry login** — so Dokploy can pull your private image:
- In Dokploy → **Settings → Registry**, add `ghcr.io` with your GitHub username and this PAT.
- Or let `deploy-instance.py` seed it via `registry.create` (uses `GHCR_USERNAME`/`GHCR_PAT` env vars below).

**(b) deploy-instance.py registry seeding:**

```bash
export GHCR_USERNAME="your-github-username"
export GHCR_PAT="paste-the-read-packages-token"
```

**Security notes:**
- `read:packages` is read-only — it cannot push or modify anything. Keep it minimal.
- The golden image being public means anyone can pull and inspect it. Only add
  private/paid plugins to the image **after** switching the package to private
  (GitHub → the package → **Settings → Change visibility → Private**).

---

## 3. Private plugin bundle (optional)

**Needed only if your golden image includes private/paid plugin ZIPs** that
cannot be committed to Git.

The CI workflow `.github/workflows/build-golden-image.yml` can fetch a
`.tar.gz` of those ZIPs at build time. **Where to configure:**
1. Upload your `.tar.gz` of plugin ZIPs to private storage reachable by URL
   (e.g. a signed URL, private S3/R2 object, or a GitHub release asset in a
   private repo).
2. In your GitHub repository → **Settings → Secrets and variables → Actions →
   New repository secret**, add:
   - `PRIVATE_MODULES_TAR_URL` — the download URL.
   - `PRIVATE_MODULES_AUTH_HEADER` — (optional) an `Authorization: Bearer ...`
     header value if the URL needs auth.

These are repository secrets — they never appear in the repo or in logs.

---

## 4. AgentKit API key (optional)

**Needed only if you own an AgentKit license** and want the `ak-*` skills.
Skip entirely otherwise — the core and EzyPlatform skills work without it.

**Where to create it:** your AgentKit account/provider dashboard. This stack
does not issue it.

**How to supply it** — environment variable only, never in Git or prompts:

```bash
export AGENTKIT_API_KEY="your-key"
```

For CI/Devin blueprint builds, store it as an organization or repository
secret. See [docs/template-setup.md](template-setup.md#4-optional-add-agentkit)
for license boundaries — do not share keys or kit files with unauthorized users.

---

## Quick checklist for an agent doing a full Dokploy setup

If you are an AI agent (or scripting this) doing a complete production setup,
gather these **before** starting — do not invent or hardcode any of them:

- [ ] `DOKPLOY_BASE_URL` — user's Dokploy panel URL
- [ ] `DOKPLOY_API_KEY` — from Dokploy Settings → API Keys
- [ ] Target domain + confirm it uses **single-level** subdomains for admin
      (`site-a-admin.example.com`, never `admin.site-a.example.com`)
- [ ] Golden image tag — confirm whether public (free-only) or private
- [ ] If private: `GHCR_USERNAME` + `GHCR_PAT` (read:packages only)
- [ ] GitHub repo secrets `PRIVATE_MODULES_TAR_URL` if using paid plugins
- [ ] Confirm the user will create the first admin at `/setup-admin`
      immediately after deploy

Never write any of these values to a file in the repository, never echo them
into logs, and redact them in any report.
