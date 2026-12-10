"""Extractor for the "plugin-dependencies" projection.

Reads the plugin ecosystem of this repository — the pinned plugins in
scripts/plugin-versions.tsv plus the inter-plugin dependency graph captured in
scripts/plugin-deps-snapshot.json — and emits it as a graph/v0 extraction:

- one entity per plugin, carrying its pinned version, module types and hub role
- one relationship per dependency (consumer -> required plugin)

Entities are layered by their role in the dependency graph (foundation plugins
many others depend on, down to standalone plugins), which is how maintainers
describe this system. The renderer groups by the `layer` data field.

Rules: read only files in the examined revision (request.root); never the
network or the clock, so the same revision always gives the same extraction.
"""

import json
from pathlib import Path

from projections import request, result

TSV = "scripts/plugin-versions.tsv"
SNAPSHOT = "scripts/plugin-deps-snapshot.json"


def read_lines(path):
    try:
        return Path(path).read_text(encoding="utf-8").splitlines()
    except OSError:
        return []


def parse_tsv(root):
    """Parse plugin-versions.tsv into {name: {"pinned", "moduleTypes"}}."""
    plugins = {}
    for line in read_lines(Path(root) / TSV):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        name, versions, kinds = parts[0], parts[1], parts[2]
        release = versions.partition("/")[0]
        plugins[name] = {
            "pinned": release,
            "moduleTypes": [k.strip() for k in kinds.split(",") if k.strip()],
        }
    return plugins


def parse_snapshot(root):
    """Read the dependency snapshot if present ({} when absent)."""
    try:
        data = json.loads((Path(root) / SNAPSHOT).read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("plugins"), dict):
            return data
    except (OSError, ValueError):
        pass
    return {"plugins": {}}


def main():
    root = request.root
    pins = parse_tsv(root)
    snapshot = parse_snapshot(root)
    snap_plugins = snapshot.get("plugins", {})

    # Count dependents (how many plugins depend on each) to classify hub role.
    dependents = {}
    edges = {}
    for name, meta in snap_plugins.items():
        for dep in meta.get("dependencies", []):
            edges.setdefault(name, []).append(dep)
            dependents[dep] = dependents.get(dep, 0) + 1

    entities = {}
    for name in sorted(pins):
        pin = pins[name]
        snap = snap_plugins.get(name, {})
        n_dependents = dependents.get(name, 0)
        deps = sorted(snap.get("dependencies", edges.get(name, [])))

        # Layer by hub role — how maintainers think of this ecosystem.
        if n_dependents >= 5:
            layer = "foundation"
        elif n_dependents >= 1:
            layer = "shared"
        elif deps:
            layer = "consumer"
        else:
            layer = "standalone"

        marketplace = snap.get("marketplaceVersion")
        drift = bool(marketplace and marketplace != pin["pinned"])

        # Compact module badges: admin/web/socket/theme/app — the full
        # "-plugin" suffix is noise every card would repeat.
        short_modules = [
            t.replace("-plugin", "").replace("socket-app", "app")
            for t in pin["moduleTypes"]
        ]
        # No `dependents` count in data: it is derived from the other plugins'
        # edges, so any change elsewhere would falsely mark this item modified.
        # Hub importance is visible in the inbound relationships themselves.
        data = {
            "version": pin["pinned"],
            "modules": " ".join(short_modules),
        }
        if marketplace and drift:
            data["marketplace"] = marketplace
        if drift:
            data["pinDrift"] = "drifted"
        if name in snap and snap.get("probeError"):
            data["probeError"] = snap["probeError"]

        # kind carries the architecture layer, so the renderer groups by it.
        entities[f"plugin:{name}"] = {
            "kind": layer,
            "label": name,
            "data": data,
            "evidence": [{"kind": "file", "source": TSV}],
        }

    # Dependency edges, consumer -> required plugin. Only between pinned plugins
    # that both appear as entities.
    relationships = {}
    for name in sorted(pins):
        snap = snap_plugins.get(name, {})
        for dep in sorted(snap.get("dependencies", edges.get(name, []))):
            if f"plugin:{dep}" not in entities:
                continue
            rel_id = f"depends:{name}->{dep}"
            relationships[rel_id] = {
                "kind": "depends-on",
                "from": f"plugin:{name}",
                "to": f"plugin:{dep}",
                "data": {},
                "evidence": [{"kind": "file", "source": SNAPSHOT}],
            }

    result(entities=entities, relationships=relationships)


main()
