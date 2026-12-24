#!/usr/bin/env python3
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "content" / "catalog.manifest.json"
BUILDER = ROOT / "scripts" / "build_demo_library.py"
INDEX = ROOT / "index.html"

failures: list[str] = []

if not MANIFEST.exists():
    failures.append("falta content/catalog.manifest.json")
if not BUILDER.exists():
    failures.append("falta scripts/build_demo_library.py")

if MANIFEST.exists():
    try:
        catalog = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"manifest JSON inválido: {exc}")
        catalog = {}

    items = catalog.get("items", [])
    if not isinstance(items, list):
        failures.append("items debe ser una lista")
        items = []

    categories = {category for item in items if isinstance(item, dict) for category in item.get("categories", [])}
    minimum_categories = {"realismo", "UGC", "influencer", "producto", "publicidad", "storytelling", "educacion", "2d", "3d", "animacion", "motion-graphics"}
    missing_categories = sorted(minimum_categories - categories)
    if missing_categories:
        failures.append("faltan categorías de demo: " + ", ".join(missing_categories))

    formats = {item_format for item in items if isinstance(item, dict) for item_format in item.get("formats", [])}
    if len(formats) < 6:
        failures.append(f"biblioteca debe cubrir al menos 6 formatos reales; tiene {len(formats)}")

    for item in items:
        item_id = item.get("id", "?") if isinstance(item, dict) else "?"
        for field in ("brief", "prompt", "qa", "generation_status"):
            if field not in item:
                failures.append(f"item {item_id} falta {field}")
        if item.get("generation_status") not in ("reuse", "concept", "draft"):
            failures.append(f"item {item_id} generation_status debe ser reuse/concept/draft")
        for field in ("cost_estimated", "cost_real", "job_id", "asset_id"):
            if field not in item:
                failures.append(f"item {item_id} falta trazabilidad {field}")

        cost_estimated = item.get("cost_estimated")
        cost_real = item.get("cost_real")
        if cost_estimated not in (0, None, 0.0) or cost_real not in (0, None, 0.0):
            failures.append(f"item {item_id} no debe declarar coste de pago sin autorización")

        qa = item.get("qa")
        if not isinstance(qa, dict) or not qa:
            failures.append(f"item {item_id} qa debe ser un objeto no vacío")

        assets = item.get("assets", [])
        if not isinstance(assets, list):
            failures.append(f"item {item_id} assets debe ser una lista")
            continue
        for asset_id in assets:
            asset = next((a for a in catalog.get("assets", []) if isinstance(a, dict) and a.get("id") == asset_id), None)
            if asset:
                asset_path = asset.get("path")
                if asset_path and not (ROOT / asset_path).exists():
                    failures.append(f"item {item_id} referencia asset inexistente: {asset_path}")

if INDEX.exists():
    html = INDEX.read_text(encoding="utf-8")
    if 'href="demo-library.html"' in html:
        failures.append("demo-library.html no debe enlazarse públicamente desde index.html antes de aprobación")

out_dir = ROOT / "_demo_library"
if BUILDER.exists():
    result = subprocess.run([sys.executable, str(BUILDER), "--out", "_demo_library"], cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        failures.append("build_demo_library.py falló: " + result.stderr.strip())
    else:
        built_index = out_dir / "index.html"
        if not built_index.exists():
            failures.append("build_demo_library.py no genera _demo_library/index.html")
        else:
            built_html = built_index.read_text(encoding="utf-8")
            if "class=\"demo-card\"" not in built_html:
                failures.append("preview local no contiene demo-card")
            if "PREVIEW LOCAL — NO PUBLICADO" not in built_html:
                failures.append("preview local no declara estado no publicado")

            for marker in (
                'id="demo-search"',
                'data-category-filter',
                'data-format-filter',
                'id="demo-empty"',
                'id="demo-detail"',
                'id="demo-detail-prompt"',
                'id="demo-detail-trace"',
                'data-demo-open',
                'showModal',
                'aria-live="polite"',
                'rel="icon"',
            ):
                if marker not in built_html:
                    failures.append(f"preview local falta interacción accesible: {marker}")

        if MANIFEST.exists():
            try:
                catalog = json.loads(MANIFEST.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                catalog = {}
            for asset in catalog.get("assets", []):
                asset_path = asset.get("path")
                if asset_path:
                    built_asset = out_dir / asset_path
                    if not built_asset.exists():
                        failures.append(f"preview local no contiene asset: {asset_path}")

if failures:
    for failure in failures:
        print(f"FALLO: {failure}")
    raise SystemExit(1)

print("ISSUE62_OK")
