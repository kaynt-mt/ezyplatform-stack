#!/usr/bin/env bash
set -euo pipefail

if command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
else
    PYTHON=python
fi

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

if [[ -n "${AGENTKIT_API_KEY:-}" ]]; then
    exec "$PYTHON" scripts/sync-upstream.py --require-agentkit
fi

echo "AGENTKIT_API_KEY is not set; syncing EzyPlatform skills only." >&2
exec "$PYTHON" scripts/sync-upstream.py --skip-agentkit
