#!/usr/bin/env bash
set -euo pipefail

resolve_python() {
    local candidate
    for candidate in python3 python; do
        if command -v "$candidate" >/dev/null 2>&1 && \
            "$candidate" -c 'import sys; raise SystemExit(sys.version_info < (3, 11))' >/dev/null 2>&1; then
            PYTHON="$candidate"
            return 0
        fi
    done
    echo 'Python 3.11+ is required; install Python 3.11 or newer and make it available as python3/python.' >&2
    return 1
}
resolve_python

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

if [[ -n "${AGENTKIT_API_KEY:-}" ]]; then
    exec "$PYTHON" scripts/sync-upstream.py --require-agentkit
fi

echo "AGENTKIT_API_KEY is not set; syncing EzyPlatform skills only." >&2
exec "$PYTHON" scripts/sync-upstream.py --skip-agentkit
