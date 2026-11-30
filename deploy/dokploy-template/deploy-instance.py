#!/usr/bin/env python3
"""Deploy a fresh EzyPlatform instance on Dokploy through its REST API.

Implements the automation sequence documented in docs/dokploy-deployment.md
using the Dokploy public API surface (plain HTTP + `x-api-key` header). The
script is idempotent where Dokploy allows it and safe to re-run: it reuses an
existing project/compose service when found by name.

Credentials are read from the environment or command-line arguments and are
never written to disk or committed:

  DOKPLOY_BASE_URL   e.g. https://dokploy.example.com  (no trailing slash)
  DOKPLOY_API_KEY    API key from Dokploy -> Settings -> API Keys
  GHCR_USERNAME      GitHub username that can read the private GHCR package
  GHCR_PAT           GitHub PAT with read:packages for registry seeding

Usage:
  python deploy-instance.py \
    --instance-name site-test \
    --web-domain site-test.example.com \
    --admin-domain site-test-admin.example.com \
    --project ezyplatform-fleet

Note: the admin domain must be a single-level subdomain (site-test-admin),
never a multi-level one (admin.site-test), because Cloudflare Universal SSL
does not cover multi-level subdomains and the edge TLS handshake then fails.

Optional:
  --server-id <id>       target worker server (default: Dokploy host)
  --image <tag>          override golden image (default ghcr.io/kaynt-mt/...:1.6.1-base.1)
  --skip-registry        do not (re)create the ghcr registry entry
  --deploy               trigger deployment immediately (default: only configure)
  --dry-run              print the planned API calls without executing them
"""

from __future__ import annotations

import argparse
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
COMPOSE_FILE = SCRIPT_DIR / "blueprints" / "ezyplatform-base" / "docker-compose.yml"

DEFAULT_IMAGE = "ghcr.io/kaynt-mt/ezyplatform-golden:1.6.1-base.1"
DB_ENV = "ezyplatform"


class DokployError(RuntimeError):
    pass


class Dokploy:
    def __init__(self, base_url: str, api_key: str, dry_run: bool = False):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.dry_run = dry_run

    def _url(self, path: str, query: dict | None = None) -> str:
        url = f"{self.base_url}/api/{path}"
        if query:
            url += "?" + urllib.parse.urlencode(query)
        return url

    def call(self, method: str, path: str, body: dict | None = None, query: dict | None = None):
        if self.dry_run:
            print(f"DRY-RUN {method} {path} body={json.dumps(body)[:200] if body else '-'}")
            return {"_dry_run": True}
        url = self._url(path, query)
        data = None
        headers = {
            "accept": "application/json",
            "x-api-key": self.api_key,
            # Cloudflare bot protection (error 1010 browser_signature_banned) rejects
            # the default Python-urllib user agent even for authenticated API calls,
            # so present a conventional browser UA.
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ezyplatform-deploy/1.0",
        }
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read().decode("utf-8")
                if not raw.strip():
                    return {}
                try:
                    return json.loads(raw)
                except json.JSONDecodeError:
                    return {"_raw": raw}
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise DokployError(f"{method} {path} -> HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise DokployError(f"{method} {path} -> connection error: {exc.reason}") from exc

    def get(self, path, query=None):
        return self.call("GET", path, query=query)

    def post(self, path, body=None):
        return self.call("POST", path, body=body)


def log(msg: str) -> None:
    print(f"[deploy] {msg}", flush=True)


def gen_password(length: int = 32) -> str:
    # alphanumeric only, avoids shell/compose escaping edge cases
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    return "".join(secrets.choice(alphabet) for _ in range(length))


def find_project(client: Dokploy, name: str):
    projects = client.get("project.all")
    items = projects if isinstance(projects, list) else projects.get("data", projects)
    if isinstance(items, dict):
        # some versions wrap in a key
        for v in items.values():
            if isinstance(v, list):
                items = v
                break
    if not isinstance(items, list):
        return None, projects
    for p in items:
        if isinstance(p, dict) and p.get("name") == name:
            return p, projects
    return None, projects


def project_environment_id(project: dict) -> str | None:
    envs = project.get("environments") or []
    for env in envs:
        if env.get("isDefault"):
            return env.get("environmentId")
    if envs:
        return envs[0].get("environmentId")
    return None


def find_compose_in_project(project: dict, name: str):
    for env in project.get("environments") or []:
        for svc in env.get("compose") or env.get("composes") or []:
            if isinstance(svc, dict) and svc.get("name") == name:
                return svc
    # some shapes nest compose at project level
    for svc in project.get("compose") or project.get("composes") or []:
        if isinstance(svc, dict) and svc.get("name") == name:
            return svc
    return None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Deploy a fresh EzyPlatform instance on Dokploy")
    parser.add_argument("--instance-name", required=True, help="Compose service name, e.g. site-test")
    parser.add_argument("--web-domain", required=True)
    parser.add_argument("--admin-domain", required=True)
    parser.add_argument("--project", default="ezyplatform-fleet")
    parser.add_argument("--server-id", default=None)
    parser.add_argument("--image", default=DEFAULT_IMAGE)
    parser.add_argument("--skip-registry", action="store_true")
    parser.add_argument("--deploy", action="store_true", help="trigger deployment after configuring")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    base_url = os.environ.get("DOKPLOY_BASE_URL", "").strip()
    api_key = os.environ.get("DOKPLOY_API_KEY", "").strip()
    if not args.dry_run and (not base_url or not api_key):
        print("ERROR: set DOKPLOY_BASE_URL and DOKPLOY_API_KEY (or use --dry-run)", file=sys.stderr)
        return 2

    compose_text = COMPOSE_FILE.read_text(encoding="utf-8")
    client = Dokploy(base_url or "https://dokploy.example", api_key or "dry", dry_run=args.dry_run)

    # 1. project + environment. The project.create response does not echo the
    # full project object with its environments, so always re-resolve the project
    # from project.all afterwards to get a populated environments[] array.
    log(f"resolving project {args.project!r}")
    project, _raw = find_project(client, args.project)
    if project is None:
        log(f"project not found; creating {args.project!r}")
        client.post("project.create", {"name": args.project, "description": "EzyPlatform instances"})
        project, _raw = find_project(client, args.project)
    if project is None and not args.dry_run:
        raise DokployError(f"project {args.project!r} not found even after create")
    project_id = (project or {}).get("projectId") or (project or {}).get("id")
    env_id = project_environment_id(project or {})
    log(f"projectId={project_id} environmentId={env_id}")
    if not env_id and not args.dry_run:
        raise DokployError("could not resolve environmentId for project")

    # 2. registry seeding (docker login on target host)
    if not args.skip_registry:
        ghcr_user = os.environ.get("GHCR_USERNAME", "").strip()
        ghcr_pat = os.environ.get("GHCR_PAT", "").strip()
        if ghcr_user and ghcr_pat:
            log("seeding ghcr.io registry (docker login on target host)")
            body = {
                "registryName": "ghcr",
                "username": ghcr_user,
                "password": ghcr_pat,
                "registryUrl": "ghcr.io",
                "registryType": "cloud",
                "imagePrefix": ghcr_user,
            }
            if args.server_id:
                body["serverId"] = args.server_id
            try:
                client.post("registry.create", body)
                log("registry created/seeded")
            except DokployError as exc:
                log(f"registry.create note (may already exist): {exc}")
        else:
            log("GHCR_USERNAME/GHCR_PAT not set; skipping registry seeding")

    # 3. compose service (reuse if exists)
    log(f"resolving compose service {args.instance_name!r}")
    existing = find_compose_in_project(project, args.instance_name)
    compose_id = None
    if existing:
        compose_id = existing.get("composeId") or existing.get("id")
        log(f"reusing existing compose service composeId={compose_id}")
    else:
        body = {
            "name": args.instance_name,
            "environmentId": env_id,
            "sourceType": "raw",
            "composeType": "docker-compose",
            "composeFile": compose_text,
        }
        if args.server_id:
            body["serverId"] = args.server_id
        created = client.post("compose.create", body)
        compose_id = created.get("composeId") or created.get("id")
        log(f"created compose service composeId={compose_id}")
    if not compose_id and not args.dry_run:
        raise DokployError("could not resolve composeId")

    # 4. environment variables
    mysql_root = gen_password()
    mysql_pw = gen_password()
    env_text = "\n".join([
        f"EZY_GOLDEN_IMAGE={args.image}",
        f"MYSQL_ROOT_PASSWORD={mysql_root}",
        f"MYSQL_PASSWORD={mysql_pw}",
        "MYSQL_DATABASE=ezyplatform",
        "MYSQL_USER=ezyplatform",
        "MYSQL_MEMORY_LIMIT=384m",
        "EZY_MEMORY_LIMIT=1024m",
        "ADMIN_MIN_HEAP_SIZE=128m",
        "ADMIN_MAX_HEAP_SIZE=256m",
        "WEB_MIN_HEAP_SIZE=128m",
        "WEB_MAX_HEAP_SIZE=384m",
        "STARTUP_TIMEOUT_SECONDS=600",
        "TZ=Asia/Ho_Chi_Minh",
    ])
    log("saving environment variables (fresh random DB passwords)")
    client.post("compose.saveEnvironment", {"composeId": compose_id, "env": env_text, "createEnvFile": True})

    # ensure fresh pulls of the golden image tag
    try:
        client.post("compose.update", {"composeId": compose_id, "pullImages": True})
    except DokployError as exc:
        log(f"compose.update pullImages note: {exc}")

    # 5. domains (must be set before deploy; written into Traefik labels)
    for host, port in ((args.web_domain, 8080), (args.admin_domain, 9090)):
        log(f"configuring domain {host} -> ezyplatform:{port} (HTTPS + Let's Encrypt)")
        client.post("domain.create", {
            "host": host,
            "composeId": compose_id,
            "serviceName": "ezyplatform",
            "port": port,
            "path": "/",
            "https": True,
            "certificateType": "letsencrypt",
            "domainType": "compose",
        })

    # 6. deploy
    if args.deploy:
        log("triggering deployment")
        result = client.post("compose.deploy", {"composeId": compose_id})
        log(f"deploy queued: {json.dumps(result)[:200]}")
        log(f"NOTE: poll deployment.allByCompose?composeId={compose_id} for status")
    else:
        log("configured only (no --deploy). Re-run with --deploy to start the instance.")

    log(f"DONE composeId={compose_id}")
    log("next: open https://" + args.admin_domain + "/setup-admin once the container is healthy")
    return 0


if __name__ == "__main__":
    sys.exit(main())
