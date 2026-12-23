#!/usr/bin/env python3
"""Standalone verifier for Issue #63 editorial-control UI."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []

required = (
    ROOT / "editorial-control.html",
    ROOT / "scripts" / "editorial-control.js",
)
for path in required:
    if not path.exists():
        failures.append(f"falta {path.relative_to(ROOT).as_posix()}")

html = required[0].read_text(encoding="utf-8") if required[0].exists() else ""
js = required[1].read_text(encoding="utf-8") if required[1].exists() else ""

for marker in ("editorial-control", "editorial-items", "state-select", "reason", "showcaseApproved", "socialApproved", "withdraw", "hash"):
    if marker not in html:
        failures.append(f"HTML falta {marker}")

for marker in ("catalog.manifest.json", "showcaseApproved", "socialApproved", "withdrawn", "hash", "localStorage"):
    if marker not in js:
        failures.append(f"JS falta {marker}")

if failures:
    for failure in failures:
        print(f"FALLO: {failure}")
    raise SystemExit(1)

print("EDITORIAL_CONTROL_OK")
