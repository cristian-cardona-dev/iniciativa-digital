#!/usr/bin/env python3
"""Verificaciones de catálogo editorial, demo local y gobernanza (#59/#63/#69)."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))
import build_pages  # noqa: E402

EDITORIAL_DIR = ROOT / "internal" / "editorial-control"


def check_issue59_catalog(failures: list[str]) -> None:
    """Aceptación del Issue #59: fuente de verdad editorial y manifiesto validado."""
    content = ROOT / "content"
    manifest = content / "catalog.manifest.json"
    schema = content / "catalog.schema.json"
    examples = content / "catalog.examples.json"

    for path in (manifest, schema, examples):
        if not path.exists():
            failures.append(f"falta {path.relative_to(ROOT).as_posix()} (Issue #59)")

    if failures:
        return

    try:
        catalog = json.loads(manifest.read_text(encoding="utf-8"))
        json.loads(schema.read_text(encoding="utf-8"))
        example_data = json.loads(examples.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"catalogo/editorial JSON invalido (Issue #59): {exc}")
        return

    if catalog.get("metadata", {}).get("issue") != 59:
        failures.append("catalog.manifest.json debe identificar metadata.issue=59")
    if catalog.get("metadata", {}).get("synthetic") is not True:
        failures.append("catalog.manifest.json debe marcar los datos como sintéticos")

    states = {"draft", "in_review", "approved", "rejected", "withdrawn"}
    if set(catalog.get("states", [])) != states:
        failures.append("catalog.manifest.json debe declarar exactamente los cinco estados editoriales")

    items = catalog.get("items", [])
    assets = catalog.get("assets", [])
    versions = catalog.get("versions", [])
    campaigns = catalog.get("campaigns", [])

    item_ids = {item.get("id") for item in items if isinstance(item, dict)}
    asset_ids = {asset.get("id") for asset in assets if isinstance(asset, dict)}
    version_ids = {version.get("id") for version in versions if isinstance(version, dict)}
    campaign_ids = {campaign.get("id") for campaign in campaigns if isinstance(campaign, dict)}

    if len(item_ids) != len(items):
        failures.append("catalog.manifest.json contiene IDs de items duplicados")
    if len(asset_ids) != len(assets):
        failures.append("catalog.manifest.json contiene IDs de assets duplicados")
    if len(version_ids) != len(versions):
        failures.append("catalog.manifest.json contiene IDs de versions duplicados")

    required_item_fields = (
        "id", "title", "type", "categories", "formats", "platforms",
        "audience", "origin", "state", "published", "demo", "concept",
        "in_production", "showcaseApproved", "socialApproved",
    )
    for item in items:
        item_id = item.get("id", "?")
        missing = [field for field in required_item_fields if field not in item]
        if missing:
            failures.append(f"item {item_id} falta: {', '.join(missing)}")
        for bool_field in ("published", "demo", "concept", "in_production", "showcaseApproved", "socialApproved"):
            if not isinstance(item.get(bool_field), bool):
                failures.append(f"item {item_id}.{bool_field} debe ser boolean")
        if item.get("origin") not in ("site", "external"):
            failures.append(f"item {item_id}.origin debe ser site/external")
        if item.get("state") not in states:
            failures.append(f"item {item_id}.state debe pertenecer a states")
        for ref_key, ref_ids, ref_set in (
            ("assets", item.get("assets", []), asset_ids),
            ("versions", item.get("versions", []), version_ids),
            ("campaigns", item.get("campaigns", []), campaign_ids),
        ):
            if not isinstance(ref_ids, list):
                failures.append(f"item {item_id}.{ref_key} debe ser una lista")
            else:
                for ref_id in ref_ids:
                    if ref_id not in ref_set:
                        failures.append(f"item {item_id}.{ref_key} referencia inexistente: {ref_id}")

    for asset in assets:
        asset_id = asset.get("id", "?")
        if asset.get("item") not in item_ids:
            failures.append(f"asset {asset_id} referencia item inexistente")
        for section in ("rights", "consent", "accessibility"):
            if not isinstance(asset.get(section), dict):
                failures.append(f"asset {asset_id} falta {section}")
        if "path" not in asset and "url" not in asset:
            failures.append(f"asset {asset_id} falta path/url")
        if "path" in asset and not (ROOT / str(asset["path"])).exists():
            failures.append(f"asset {asset_id} path inexistente: {asset['path']}")

    for version in versions:
        version_id = version.get("id", "?")
        if version.get("item") not in item_ids:
            failures.append(f"version {version_id} referencia item inexistente")
        if version.get("asset") not in asset_ids:
            failures.append(f"version {version_id} referencia asset inexistente")
        if not isinstance(version.get("version_number"), int) or version["version_number"] < 1:
            failures.append(f"version {version_id} tiene version_number invalido")

    for key in ("published", "demo", "concept", "in_production"):
        values = example_data.get(key)
        if not isinstance(values, list):
            failures.append(f"catalog.examples.json.{key} debe ser una lista")
        else:
            for item_id in values:
                if item_id not in item_ids:
                    failures.append(f"catalog.examples.json.{key} referencia item inexistente: {item_id}")


def check_issue63_editorial_control(failures: list[str]) -> None:
    """Aceptación del Issue #63: demo editorial aislada en internal/."""
    html_path = EDITORIAL_DIR / "editorial-control.html"
    js_path = EDITORIAL_DIR / "editorial-control.js"
    manifest = ROOT / "content" / "catalog.manifest.json"

    if not html_path.exists():
        failures.append("falta internal/editorial-control/editorial-control.html (Issue #63/#84)")
    if not js_path.exists():
        failures.append("falta internal/editorial-control/editorial-control.js (Issue #63/#84)")
    if not manifest.exists():
        failures.append("falta content/catalog.manifest.json (Issue #63)")

    if html_path.exists():
        html = html_path.read_text(encoding="utf-8")
        if not html.startswith("<!doctype html>"):
            failures.append("Check #69: editorial-control.html no comienza con '<!doctype html>'")
        if "DEMO LOCAL — no autoriza publicación ni cambia el sitio público" not in html:
            failures.append("Check #69: editorial-control.html no contiene el aviso DEMO LOCAL")
        if "Owner ficticio" in html:
            failures.append("Check #69: editorial-control.html contiene 'Owner ficticio' (prohibido)")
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

    if js_path.exists():
        js = js_path.read_text(encoding="utf-8")
        if "innerHTML" in js:
            failures.append("Check #69: editorial-control.js contiene 'innerHTML' (prohibido)")
        if "Owner ficticio" in js:
            failures.append("Check #69: editorial-control.js contiene 'Owner ficticio' (prohibido)")
        if "textContent" not in js and "createElement" not in js:
            failures.append("Check #69: editorial-control.js no contiene 'textContent' ni 'createElement' (requerido)")
        for token in ("showcaseApproved", "socialApproved", "withdrawn", "hash", "catalog.manifest.json"):
            if token not in js:
                failures.append(f"Check #69: editorial-control.js debe contener el token '{token}'")
        if "2166136261" in js:
            failures.append("Check #69: editorial-control.js contiene la constante FNV 2166136261 (prohibida)")
        if "16777619" in js:
            failures.append("Check #69: editorial-control.js contiene la constante FNV 16777619 (prohibida)")
        if ".slice(0, 32)" in js:
            failures.append("Check #69: editorial-control.js contiene '.slice(0, 32)' (prohibido)")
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


def check_issue69_governance(failures: list[str]) -> None:
    """Checks #A, #D, #E, #F de la Issue #69."""
    # Check A: index.html must not contain 'editorial-control.html' or 'Control editorial'
    html_idx = ROOT / "index.html"
    if html_idx.exists():
        html = html_idx.read_text(encoding="utf-8")
        if "editorial-control.html" in html:
            failures.append("Check A: index.html contiene 'editorial-control.html' (debe ausentarse)")
        if "Control editorial" in html:
            failures.append("Check A: index.html contiene 'Control editorial' (debe ausentarse)")

    # Check D: .github/workflows/pages.yml constraints
    pages_wf = ROOT / ".github" / "workflows" / "pages.yml"
    if pages_wf.exists():
        pw = pages_wf.read_text(encoding="utf-8")
        if "python3 scripts/build_pages.py" not in pw:
            failures.append("Check D: .github/workflows/pages.yml no contiene 'python3 scripts/build_pages.py' (build step)")
        if "path: _site" not in pw:
            failures.append("Check D: .github/workflows/pages.yml no contiene 'path: _site' en upload step")
        if "path: ." in pw:
            failures.append("Check D: .github/workflows/pages.yml contiene 'path: .' (prohibido)")
    else:
        failures.append("Check D: falta .github/workflows/pages.yml")

    # Check E: allowlist pública (módulo pages.allowlist, reexportado por build_pages.py)
    allowlist_items = build_pages.ALLOWLIST
    forbidden_exact = {
        "editorial-control.html",
        "editorial-control.js",
        "README.md",
        "package.json",
    }
    for item in allowlist_items:
        if (
            item in forbidden_exact
            or item.endswith(".md")
            or item.startswith("captura-")
            or item.startswith(("scripts/", "content/", ".github/", "internal/", "docs/"))
        ):
            failures.append(f"Check E: path prohibido '{item}' debe estar fuera de ALLOWLIST")
    for problem in build_pages.validate_allowlist(ROOT):
        failures.append(f"Check E: {problem}")
    with tempfile.TemporaryDirectory() as tmpdir:
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "build_pages.py"), "--root", str(ROOT), "--out", tmpdir],
            capture_output=True, text=True, cwd=str(ROOT),
        )
        if result.returncode != 0:
            failures.append(f"Check E: build_pages.py fallo al ejecutarse: {result.stderr}")
        else:
            output_files = {p.name for p in Path(tmpdir).glob("*") if p.is_file()}
            if output_files != set(allowlist_items):
                failures.append(
                    f"Check E: set de archivos en output ({sorted(output_files)}) "
                    f"no coincide con ALLOWLIST ({sorted(set(allowlist_items))})"
                )

    # Check F: Catalog negative invariant
    manifest_path = ROOT / "content" / "catalog.manifest.json"
    if not manifest_path.exists():
        failures.append("Check F: falta content/catalog.manifest.json")
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        items = manifest.get("items", [])

        def published_needs_effective_approval(item: dict) -> bool:
            """True si el item está publicado pero no cumple el invariant:
            state == 'approved' y al menos una de showcaseApproved/socialApproved."""
            if item.get("published") is not True:
                return False
            if item.get("state") != "approved":
                return True
            if not item.get("showcaseApproved", False) and not item.get("socialApproved", False):
                return True
            return False

        for item in items:
            if published_needs_effective_approval(item):
                failures.append(
                    f"Check F: item '{item.get('id', '?')}' publicada=True pero sin aprobaciones efectivas"
                )

        mutated = copy.deepcopy(manifest)
        target = None
        for item in mutated["items"]:
            if not item.get("published"):
                item["published"] = True
                target = item
                break
        if target is None:
            failures.append("Check F: no se pudo crear una mutación de prueba")
        elif not published_needs_effective_approval(target):
            failures.append("Check F: la función no detecta la mutación (published=True sin aprobaciones efectivas)")
