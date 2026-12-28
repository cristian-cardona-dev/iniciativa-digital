#!/usr/bin/env python3
"""Regresión de la retirada del showcase público (Issues #60/#82).

La portada aprobada no monta galería ni carga scripts externos. Este test
impide reintroducir runtime muerto o aprobaciones sintéticas de exhibición
sin derechos verificables.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
MANIFEST = ROOT / "content" / "catalog.manifest.json"
GALLERY_JS = ROOT / "scripts" / "showcase-gallery.js"

failures: list[str] = []

if not INDEX.exists():
    failures.append("falta index.html")
if not MANIFEST.exists():
    failures.append("falta content/catalog.manifest.json")
if GALLERY_JS.exists():
    failures.append("scripts/showcase-gallery.js debe estar retirado (Issue #82)")

if INDEX.exists():
    html = INDEX.read_text(encoding="utf-8")
    if "prefers-reduced-motion" not in html:
        failures.append("index.html falta prefers-reduced-motion")
    for marker in (
        'id="showcase-gallery"',
        "showcase-gallery.js",
        "social-embeds.js",
        "content/catalog.manifest.json",
        "IssueSocialEmbeds",
    ):
        if marker in html:
            failures.append(f"index.html reintroduce runtime retirado: {marker}")

if MANIFEST.exists():
    try:
        catalog = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"catalog JSON inválido: {exc}")
    else:
        if catalog.get("metadata", {}).get("synthetic") is not True:
            failures.append("el catálogo interno debe declarar metadata.synthetic=true")
        for flag in ("showcaseApproved", "socialApproved"):
            approved = [
                item
                for item in catalog.get("items", [])
                if isinstance(item, dict) and item.get(flag) is True
            ]
            if approved:
                failures.append(
                    f"no puede haber piezas con {flag}=true en un catálogo sintético sin derechos verificables: "
                    + ", ".join(str(item.get("id")) for item in approved)
                )

if failures:
    for failure in failures:
        print(f"FALLO: {failure}")
    raise SystemExit(1)

print("ISSUE60_OK")
