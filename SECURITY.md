# Security Policy

## Reporting a vulnerability

If you find a security issue in this stack's own code or documentation, please
report it privately rather than opening a public issue:

- Open a [GitHub Security Advisory](https://github.com/kaynt-mt/ezyplatform-stack/security/advisories/new) on this repository, or
- Contact the repository owner through GitHub.

Do not include real credentials, tokens, or production URLs in any report.

For vulnerabilities in upstream dependencies (EzyPlatform core, CPPAI tooling,
Young Monkeys plugins, Dokploy, MySQL), report them to those projects directly.

## Secrets: what must never be committed

The following must **never** be committed to this repository or pasted into
issues/PRs/chat:

- `.env` files (auto-generated database passwords) — already gitignored
- `environment.json` from app projects — contains access tokens
- Dokploy API keys (`DOKPLOY_API_KEY`)
- GitHub Personal Access Tokens (`GHCR_PAT`)
- AgentKit API keys (`AGENTKIT_API_KEY`) and any paid kit files
- Private/paid plugin ZIPs or JARs — `deploy/golden/private-modules/` is gitignored for this reason
- `settings/platform-key.txt` from any running instance — the immutable platform key that encrypts
  stored secrets. (Note: on core 1.6.1 there is **no** `encryption-keys.txt`; the file that actually
  exists is `settings/platform-key.txt`. Backing up a file named `encryption-keys.txt` yields nothing.)
- Real database passwords

See [docs/credentials-setup.md](docs/credentials-setup.md) for how to create
and supply each credential correctly.

## If a secret is exposed

1. **Rotate it immediately** at its source (delete + recreate):
   - Dokploy API key → Dokploy panel, Settings → API Keys
   - GitHub PAT → GitHub Settings → Developer settings
   - AgentKit key → your AgentKit provider
   - Database password → update `.env` + MySQL, or redeploy the instance
2. If it was committed to Git, rotating is still required — history scrubbing
   alone is not sufficient because forks/clones may already have the value.
3. Check access logs (Dokploy deployments, GHCR pull activity, admin logins)
   for unexpected use.

## Production deployment security checklist

When deploying instances with this stack (see
[docs/dokploy-deployment.md](docs/dokploy-deployment.md)):

- **Create the first admin immediately** — `/setup-admin` is unauthenticated
  until the first super admin exists. This window is internet-facing.
- **Protect the admin domain** — Cloudflare Access, IP allowlist, VPN, or
  Traefik BasicAuth. The admin panel should not sit open on the internet.
- **Use single-level subdomains** for admin (`site-a-admin.example.com`) —
  multi-level subdomains fail TLS under Cloudflare Universal SSL anyway.
- **Keep the GHCR image private** if it contains anything beyond the free
  marketplace bundle.
- **Never expose MySQL or socket ports** — the template uses internal `expose`
  only; do not add host port publishing.
- **Set up backups** (Dokploy MySQL backups to S3/R2 + `ezyplatform-data`
  volume, especially `settings/platform-key.txt` — the file that actually exists on 1.6.1, **not**
  `encryption-keys.txt` which does not exist) before relying on an instance.
- **Then harden the application layer** — see
  [docs/security-hardening.md](docs/security-hardening.md) for the execution-verified
  application-level findings this checklist does not cover (at-rest credential storage,
  login lockout, CORS, security headers, TRACE).

## Scope

This is a development/deployment toolkit. The security of deployed instances
also depends on your server, Dokploy, Cloudflare, and EzyPlatform
configurations — this file covers only what this repository controls.
