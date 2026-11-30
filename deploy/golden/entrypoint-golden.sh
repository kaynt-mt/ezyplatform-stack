#!/usr/bin/env bash
set -Eeuo pipefail

# Configure EzyPlatform per-runtime JVM heap bounds through the official
# admin/vm-options.txt and web/vm-options.txt files before handing off to the
# upstream entrypoint. Leaving a variable unset preserves any existing setting.

validate_heap_size() {
    local var_name="$1"
    local value="$2"
    if [[ ! "$value" =~ ^[1-9][0-9]*[kKmMgG]$ ]]; then
        echo "Error: $var_name must be a valid JVM heap size like 128m, 384m, or 1g (got '$value')" >&2
        exit 1
    fi
}

upsert_vm_option() {
    local file="$1"
    local key="$2"
    local value="$3"
    local tmp="${file}.tmp.$$"

    mkdir -p "$(dirname "$file")"
    if [[ -f "$file" ]]; then
        grep -v "^${key}=" "$file" > "$tmp" || true
    else
        : > "$tmp"
    fi
    printf '%s=%s\n' "$key" "$value" >> "$tmp"
    mv "$tmp" "$file"
}

apply_lane_heap() {
    local lane="$1"
    local min_var="$2"
    local max_var="$3"
    local min_val="${!min_var:-}"
    local max_val="${!max_var:-}"
    local vm_file="${EZY_ROOT:-/app/ezyplatform}/${lane}/vm-options.txt"

    if [[ -n "$min_val" ]]; then
        validate_heap_size "$min_var" "$min_val"
        upsert_vm_option "$vm_file" "MIN_HEAP_SIZE" "$min_val"
    fi
    if [[ -n "$max_val" ]]; then
        validate_heap_size "$max_var" "$max_val"
        upsert_vm_option "$vm_file" "MAX_HEAP_SIZE" "$max_val"
    fi
}

apply_lane_heap admin ADMIN_MIN_HEAP_SIZE ADMIN_MAX_HEAP_SIZE
apply_lane_heap web WEB_MIN_HEAP_SIZE WEB_MAX_HEAP_SIZE

exec "${UPSTREAM_ENTRYPOINT:-/app/entrypoint.sh}" "$@"
