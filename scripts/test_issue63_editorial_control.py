#!/usr/bin/env python3
"""Regression test for Issue #63 editorial-control UI."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDITORIAL_DIR = ROOT / "internal" / "editorial-control"
HTML = EDITORIAL_DIR / "editorial-control.html"
JS = EDITORIAL_DIR / "editorial-control.js"
VERIFY = ROOT / "scripts" / "verify_web.py"
MANIFEST = ROOT / "content" / "catalog.manifest.json"

failures = []

for path in (HTML, JS, MANIFEST, VERIFY):
    if not path.exists():
        failures.append(f"falta {path.relative_to(ROOT).as_posix()}")

if HTML.exists():
    html = HTML.read_text(encoding="utf-8")
    if not html.startswith("<!doctype html>"):
        failures.append("editorial-control.html no comienza con '<!doctype html>'")
    if "DEMO LOCAL — no autoriza publicación ni cambia el sitio público" not in html:
        failures.append("editorial-control.html no contiene el aviso DEMO LOCAL")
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

# Check A: index.html must not reference editorial-control
HTML_IDX = ROOT / "index.html"
if HTML_IDX.exists():
    html_idx = HTML_IDX.read_text(encoding="utf-8")
    if "editorial-control.html" in html_idx:
        failures.append("Check A: index.html contiene 'editorial-control.html' (debe ausentarse)")
    if "Control editorial" in html_idx:
        failures.append("Check A: index.html contiene 'Control editorial' (debe ausentarse)")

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

    # Check C: editorial-control.js constraints
    if "innerHTML" in js:
        failures.append("Check C: editorial-control.js contiene 'innerHTML' (prohibido)")
    if "Owner ficticio" in js:
        failures.append("Check C: editorial-control.js contiene 'Owner ficticio' (prohibido)")
    if "textContent" not in js and "createElement" not in js:
        failures.append("Check C: editorial-control.js no contiene 'textContent' ni 'createElement' (requerido)")
    if "localStorage" not in js:
        failures.append("Check C: editorial-control.js no contiene 'localStorage' (requerido)")
    # Tokens must be present
    for token in ("showcaseApproved", "socialApproved", "withdrawn", "hash", "catalog.manifest.json"):
        if token not in js:
            failures.append(f"Check C: editorial-control.js debe contener el token '{token}'")
    # Must not contain FNV constants
    if "2166136261" in js:
        failures.append("Check C: editorial-control.js contiene la constante FNV 2166136261 (prohibida)")
    if "16777619" in js:
        failures.append("Check C: editorial-control.js contiene la constante FNV 16777619 (prohibida)")
    if ".slice(0, 32)" in js:
        failures.append("Check C: editorial-control.js contiene '.slice(0, 32)' (prohibido)")

if VERIFY.exists():
    verify = VERIFY.read_text(encoding="utf-8")
    if "check_issue63_editorial_control" not in verify:
        failures.append("scripts/verify_web.py no integra check_issue63_editorial_control")

if failures:
    for failure in failures:
        print(f"FALLO: {failure}")
    raise SystemExit(1)

print("EDITORIAL63_OK")
