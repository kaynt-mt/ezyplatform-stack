#!/usr/bin/env python3
"""Scan scripts/plugin-versions.tsv for pins that drifted behind the marketplace latest.

Read-only diagnostic: does not install or modify anything. Prints which pins are
current, which drifted (the issue-48 failure mode), and which were skipped.
"""
import importlib.util
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ip", ROOT / "scripts" / "install-plugins.py")
ip = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ip)

drifted = []
ok = []
skipped = []

with open(ROOT / "scripts" / "plugin-versions.tsv", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        name = parts[0]
        version = parts[1].split("/")[0]
        if name in ip.BLOCKED_PLUGINS:
            skipped.append(f"{name} (blocked on this core)")
            continue
        try:
            ip.check_release(name, version)
            ok.append(f"{name} {version}")
        except ValueError as e:
            first = str(e).splitlines()[0]
            marker = "got '"
            served = first.split(marker)[-1].rstrip("'") if marker in first else first
            drifted.append((name, version, served))
        except Exception as e:  # network errors etc. — not evidence of drift
            skipped.append(f"{name} (probe error: {type(e).__name__})")
        time.sleep(0.3)

print("=== DRIFTED (pin behind marketplace latest) ===")
for name, ver, served in drifted:
    print(f"  {name}: pin {ver} -> marketplace serves {served}")
if not drifted:
    print("  (none)")

print(f"\n=== CURRENT ({len(ok)}) ===")
for x in ok:
    print(f"  {x}")

print(f"\n=== SKIPPED ({len(skipped)}) ===")
for x in skipped:
    print(f"  {x}")
