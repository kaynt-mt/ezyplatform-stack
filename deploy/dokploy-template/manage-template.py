#!/usr/bin/env python3
"""Validate Dokploy Custom Templates, sync root meta.json, and emit Base64 imports.

Matches upstream Dokploy's template catalog rules (Dokploy/templates
build-scripts/generate-meta.js) and Compose Advanced -> Import Base64 schema
(Dokploy apps/dokploy/server/api/routers/compose.ts).
"""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
import tomllib
from pathlib import Path

REQUIRED_META_FIELDS = ("id", "name", "version", "description", "links", "logo", "tags")
REQUIRED_LINKS = ("github", "website", "docs")
SERVICE_HEADER_RE = re.compile(r"^  ([A-Za-z0-9_.-]+):\s*$")


def extract_compose_services(compose_text: str) -> set[str]:
    services: set[str] = set()
    in_services = False
    for line in compose_text.splitlines():
        if re.match(r"^services:\s*$", line):
            in_services = True
            continue
        if in_services and line and not line.startswith((" ", "\t", "#")):
            in_services = False
        if in_services:
            match = SERVICE_HEADER_RE.match(line)
            if match:
                services.add(match.group(1))
    return services


def check_compose_isolated_invariants(compose_text: str, label: str) -> list[str]:
    errors: list[str] = []
    for lineno, raw in enumerate(compose_text.splitlines(), start=1):
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if re.match(r"^\s*container_name\s*:", raw):
            errors.append(f"{label}:{lineno}: container_name is forbidden in Dokploy templates")
        if re.match(r"^\s*ports\s*:", raw):
            errors.append(f"{label}:{lineno}: host ports are forbidden in Dokploy templates (use expose)")
        if "dokploy-network" in stripped:
            errors.append(f"{label}:{lineno}: dokploy-network must not be declared (Isolated Deployments manages networks)")
    return errors


def validate_blueprints(root: Path) -> tuple[list[dict], list[str]]:
    blueprints_dir = root / "blueprints"
    if not blueprints_dir.is_dir():
        return [], [f"missing blueprints directory: {blueprints_dir}"]

    errors: list[str] = []
    entries: list[dict] = []

    dirs = sorted(p for p in blueprints_dir.iterdir() if p.is_dir())
    if not dirs:
        return [], [f"no blueprint folders found in {blueprints_dir}"]

    for bp_dir in dirs:
        bp_id = bp_dir.name
        meta_path = bp_dir / "meta.json"
        compose_path = bp_dir / "docker-compose.yml"
        toml_path = bp_dir / "template.toml"

        for required in (meta_path, compose_path, toml_path):
            if not required.is_file():
                errors.append(f"{bp_id}: missing {required.name}")

        if meta_path.is_file():
            try:
                entry = json.loads(meta_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"{bp_id}/meta.json: invalid JSON ({exc})")
                entry = None
            if entry is not None:
                if not isinstance(entry, dict):
                    errors.append(f"{bp_id}/meta.json: must be a single JSON object")
                else:
                    if entry.get("id") != bp_id:
                        errors.append(f"{bp_id}/meta.json: id must be {bp_id!r}, got {entry.get('id')!r}")
                    for field in REQUIRED_META_FIELDS:
                        if entry.get(field) in (None, ""):
                            errors.append(f"{bp_id}/meta.json: missing required field {field!r}")
                    links = entry.get("links")
                    if isinstance(links, dict):
                        for key in REQUIRED_LINKS:
                            if links.get(key) is None:
                                errors.append(f"{bp_id}/meta.json: links missing required field {key!r}")
                    elif links is not None:
                        errors.append(f"{bp_id}/meta.json: links must be an object")
                    tags = entry.get("tags")
                    if not isinstance(tags, list) or not tags:
                        errors.append(f"{bp_id}/meta.json: tags must be a non-empty array")
                    logo = entry.get("logo")
                    if isinstance(logo, str) and logo and not (bp_dir / logo).is_file():
                        errors.append(f"{bp_id}: logo file {logo!r} not found")
                    entries.append(entry)

        services: set[str] = set()
        if compose_path.is_file():
            compose_text = compose_path.read_text(encoding="utf-8")
            errors.extend(check_compose_isolated_invariants(compose_text, f"{bp_id}/docker-compose.yml"))
            services = extract_compose_services(compose_text)
            if not services:
                errors.append(f"{bp_id}/docker-compose.yml: no services found")

        if toml_path.is_file():
            try:
                parsed = tomllib.loads(toml_path.read_text(encoding="utf-8"))
            except tomllib.TOMLDecodeError as exc:
                errors.append(f"{bp_id}/template.toml: invalid TOML ({exc})")
                parsed = None
            if parsed is not None:
                config = parsed.get("config")
                if not isinstance(config, dict):
                    errors.append(f"{bp_id}/template.toml: missing [config] table")
                else:
                    domains = config.get("domains", [])
                    if not isinstance(domains, list) or not domains:
                        errors.append(f"{bp_id}/template.toml: expected at least one [[config.domains]] entry")
                    else:
                        for idx, dom in enumerate(domains):
                            svc = dom.get("serviceName")
                            port = dom.get("port")
                            host = dom.get("host")
                            if not svc or (services and svc not in services):
                                errors.append(
                                    f"{bp_id}/template.toml: domain[{idx}] serviceName {svc!r} not in compose services {sorted(services)}"
                                )
                            if not isinstance(port, int) or port <= 0 or port > 65535:
                                errors.append(f"{bp_id}/template.toml: domain[{idx}] invalid port {port!r}")
                            if not isinstance(host, str) or not host:
                                errors.append(f"{bp_id}/template.toml: domain[{idx}] missing host")

    entries.sort(key=lambda item: str(item.get("id", "")))
    return entries, errors


def build_base64_import(root: Path, blueprint_id: str) -> str:
    bp_dir = root / "blueprints" / blueprint_id
    compose_path = bp_dir / "docker-compose.yml"
    toml_path = bp_dir / "template.toml"
    if not compose_path.is_file() or not toml_path.is_file():
        raise FileNotFoundError(f"Blueprint {blueprint_id!r} missing docker-compose.yml or template.toml in {bp_dir}")
    payload = {
        "compose": compose_path.read_text(encoding="utf-8"),
        "config": toml_path.read_text(encoding="utf-8"),
    }
    return base64.b64encode(json.dumps(payload).encode("utf-8")).decode("ascii")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Dokploy templates and generate Base64 import strings.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Path to dokploy-template directory",
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Validate all blueprints and verify root meta.json")
    mode.add_argument("--sync-meta", action="store_true", help="Regenerate root meta.json from blueprints/*/meta.json")
    mode.add_argument("--base64", metavar="BLUEPRINT_ID", help="Print Dokploy Advanced -> Import Base64 string")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    entries, errors = validate_blueprints(root)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    rendered_meta = json.dumps(entries, indent=2) + "\n"
    root_meta = root / "meta.json"

    if args.sync_meta:
        root_meta.write_text(rendered_meta, encoding="utf-8")
        print(f"Wrote {root_meta} ({len(entries)} blueprint(s))")
        return 0

    if args.check:
        if not root_meta.is_file():
            print(f"ERROR: missing root {root_meta}; run --sync-meta", file=sys.stderr)
            return 1
        if root_meta.read_text(encoding="utf-8") != rendered_meta:
            print(f"ERROR: {root_meta} is out of sync with blueprints/*/meta.json; run --sync-meta", file=sys.stderr)
            return 1
        print(f"OK: {len(entries)} Dokploy blueprint(s) validated")
        return 0

    print(build_base64_import(root, args.base64))
    return 0


if __name__ == "__main__":
    sys.exit(main())
