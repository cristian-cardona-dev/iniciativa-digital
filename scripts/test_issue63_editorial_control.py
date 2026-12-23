#!/usr/bin/env python3
"""Regression test for Issue #63 editorial-control UI."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / "editorial-control.html"
JS = ROOT / "scripts" / "editorial-control.js"
VERIFY = ROOT / "scripts" / "verify_web.py"
MANIFEST = ROOT / "content" / "catalog.manifest.json"

failures = []

for path in (HTML, JS, MANIFEST, VERIFY):
    if not path.exists():
        failures.append(f"falta {path.relative_to(ROOT).as_posix()}")

if HTML.exists():
    html = HTML.read_text(encoding="utf-8")
    for marker in (
        'id="editorial-control"',
        'id="editorial-items"',
        'id="state-select"',
        'id="reason"',
        'showcaseApproved',
        'socialApproved',
        'withdraw',
        'hash',
    ):
        if marker not in html:
            failures.append(f"editorial-control.html falta marcador: {marker}")

if JS.exists():
    js = JS.read_text(encoding="utf-8")
    for marker in (
        "catalog.manifest.json",
        "showcaseApproved",
        "socialApproved",
        "withdrawn",
        "hash",
        "localStorage",
    ):
        if marker not in js:
            failures.append(f"editorial-control.js falta marcador: {marker}")

if VERIFY.exists():
    verify = VERIFY.read_text(encoding="utf-8")
    if "check_issue63_editorial_control" not in verify:
        failures.append("scripts/verify_web.py no integra check_issue63_editorial_control")

if failures:
    for failure in failures:
        print(f"FALLO: {failure}")
    raise SystemExit(1)

print("EDITORIAL63_OK")
