#!/usr/bin/env python3
"""Standalone verifier for Issue #63 editorial-control UI."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
failures = []

required = (
    ROOT / "internal" / "editorial-control" / "editorial-control.html",
    ROOT / "internal" / "editorial-control" / "editorial-control.js",
)
for path in required:
    if not path.exists():
        failures.append(f"falta {path.relative_to(ROOT).as_posix()}")

html = required[0].read_text(encoding="utf-8") if required[0].exists() else ""
js = required[1].read_text(encoding="utf-8") if required[1].exists() else ""

# Issue #69: el HTML debe empezar con un doctype HTML válido
if not html.startswith("<!doctype html>"):
    failures.append("HTML no comienza con '<!doctype html>'")

# Issue #69: el HTML debe contener el aviso DEMO LOCAL persistente
DEMO_LOCAL = "DEMO LOCAL — no autoriza publicación ni cambia el sitio público"
if DEMO_LOCAL not in html:
    failures.append("HTML no contiene el aviso DEMO LOCAL")

for marker in ("editorial-control", "editorial-items", "state-select", "reason", "showcaseApproved", "socialApproved", "withdraw", "hash"):
    if marker not in html:
        failures.append(f"HTML falta {marker}")

# Check A: index.html must not reference editorial-control
HTML_IDX = ROOT / "index.html"
if HTML_IDX.exists():
    html_idx = HTML_IDX.read_text(encoding="utf-8")
    if "editorial-control.html" in html_idx:
        failures.append("Check A: index.html contiene 'editorial-control.html' (debe ausentarse)")
    if "Control editorial" in html_idx:
        failures.append("Check A: index.html contiene 'Control editorial' (debe ausentarse)")

for marker in ("catalog.manifest.json", "showcaseApproved", "socialApproved", "withdrawn", "hash", "localStorage"):
    if marker not in js:
        failures.append(f"JS falta {marker}")

# Check C: editorial-control.js constraints
if "innerHTML" in js:
    failures.append("Check C: editorial-control.js contiene 'innerHTML' (prohibido)")
if "Owner ficticio" in js:
    failures.append("Check C: editorial-control.js contiene 'Owner ficticio' (prohibido)")
if "textContent" not in js and "createElement" not in js:
    failures.append("Check C: editorial-control.js no contiene 'textContent' ni 'createElement' (requerido)")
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

if failures:
    for failure in failures:
        print(f"FALLO: {failure}")
    raise SystemExit(1)

print("EDITORIAL_CONTROL_OK")
