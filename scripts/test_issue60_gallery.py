#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
MANIFEST = ROOT / "content" / "catalog.manifest.json"
SCRIPT = ROOT / "scripts" / "showcase-gallery.js"

failures: list[str] = []

if not INDEX.exists():
    failures.append("falta index.html")
if not MANIFEST.exists():
    failures.append("falta content/catalog.manifest.json")
if not SCRIPT.exists():
    failures.append("falta scripts/showcase-gallery.js")

if INDEX.exists():
    html = INDEX.read_text(encoding="utf-8")
    for marker in (
        'id="showcase-gallery"',
        'id="showcase-filters"',
        'id="showcase-grid"',
        'id="showcase-loading"',
        'id="showcase-result-count"',
        'id="showcase-detail"',
        'id="showcase-detail-media"',
        'src="logo.svg"',
        'aria-live="polite"',
        'data-showcase-filter',
    ):
        if marker not in html:
            failures.append(f"index.html falta marcador Issue60: {marker}")
    if "prefers-reduced-motion" not in html:
        failures.append("index.html falta prefers-reduced-motion")

if SCRIPT.exists():
    js = SCRIPT.read_text(encoding="utf-8")
    for marker in (
        "showcaseApproved",
        "showcase-grid",
        "showcase-detail",
        "showcase-empty",
        "showcase-error",
        "showcase-loading",
        "showcase-result-count",
        "showModal",
        "media.addEventListener('error'",
        "detail.addEventListener('close'",
    ):
        if marker not in js:
            failures.append(f"showcase-gallery.js falta marcador: {marker}")

if MANIFEST.exists():
    try:
        catalog = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"catalog JSON inválido: {exc}")
        catalog = {}

    assets = {asset.get("id"): asset for asset in catalog.get("assets", []) if isinstance(asset, dict)}
    approved = [item for item in catalog.get("items", []) if isinstance(item, dict) and item.get("showcaseApproved") is True]
    if not approved:
        failures.append("no hay piezas con showcaseApproved=true")
    for item in approved:
        item_id = item.get("id", "?")
        for asset_id in item.get("assets", []):
            asset = assets.get(asset_id)
            if not asset:
                failures.append(f"pieza aprobada {item_id} referencia asset inexistente")
                continue
            path = asset.get("path")
            if path and not (ROOT / path).exists():
                failures.append(f"pieza aprobada {item_id} asset inexistente: {path}")

if failures:
    for failure in failures:
        print(f"FALLO: {failure}")
    raise SystemExit(1)

print("ISSUE60_OK")
