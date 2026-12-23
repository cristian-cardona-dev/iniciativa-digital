#!/usr/bin/env python3
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
MANIFEST = CONTENT / "catalog.manifest.json"
SCHEMA = CONTENT / "catalog.schema.json"
EXAMPLES = CONTENT / "catalog.examples.json"
VALIDATOR = ROOT / "scripts" / "validate_content_catalog.py"
VERIFY = ROOT / "scripts" / "verify_web.py"

failures = []

for path in (MANIFEST, SCHEMA, EXAMPLES, VALIDATOR):
    if not path.exists():
        failures.append(f"falta {path.relative_to(ROOT).as_posix()}")

verify_text = VERIFY.read_text(encoding="utf-8") if VERIFY.exists() else ""
if "check_issue59_catalog" not in verify_text:
    failures.append("verify_web.py no integra check_issue59_catalog")

if MANIFEST.exists():
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"catalog.manifest.json inválido: {exc}")
    else:
        if not isinstance(manifest.get("items"), list) or not manifest["items"]:
            failures.append("catalog.manifest.json debe contener items")
        if not isinstance(manifest.get("assets"), list):
            failures.append("catalog.manifest.json debe contener assets")
        if not isinstance(manifest.get("versions"), list):
            failures.append("catalog.manifest.json debe contener versions")

        ids = [item.get("id") for item in manifest.get("items", [])]
        if len(ids) != len(set(ids)):
            failures.append("IDs de items duplicados")

        for item in manifest.get("items", []):
            required = ("id", "title", "type", "categories", "formats", "platforms", "audience", "origin", "state", "published", "demo", "concept", "in_production", "showcaseApproved", "socialApproved")
            missing = [key for key in required if key not in item]
            if missing:
                failures.append(f"item {item.get('id', '?')} falta: {', '.join(missing)}")

        asset_ids = {asset.get("id") for asset in manifest.get("assets", [])}
        version_ids = {version.get("id") for version in manifest.get("versions", [])}
        item_ids = set(ids)
        campaign_ids = {campaign.get("id") for campaign in manifest.get("campaigns", [])}

        for item in manifest.get("items", []):
            for asset_id in item.get("assets", []) or []:
                if asset_id not in asset_ids:
                    failures.append(f"item {item['id']} referencia asset inexistente: {asset_id}")
            for version_id in item.get("versions", []) or []:
                if version_id not in version_ids:
                    failures.append(f"item {item['id']} referencia version inexistente: {version_id}")
            for campaign_id in item.get("campaigns", []) or []:
                if campaign_id not in campaign_ids:
                    failures.append(f"item {item['id']} referencia campaign inexistente: {campaign_id}")

        for asset in manifest.get("assets", []):
            if asset.get("item") not in item_ids:
                failures.append(f"asset {asset.get('id', '?')} referencia item inexistente")
            for key in ("rights", "consent", "accessibility"):
                if not isinstance(asset.get(key), dict):
                    failures.append(f"asset {asset.get('id', '?')} falta {key}")
            for required_asset_path in ("path", "url"):
                if required_asset_path in asset:
                    break

        for version in manifest.get("versions", []):
            if version.get("item") not in item_ids:
                failures.append(f"version {version.get('id', '?')} referencia item inexistente")
            if version.get("asset") not in asset_ids:
                failures.append(f"version {version.get('id', '?')} referencia asset inexistente")

        # version -> asset -> item: el item del version debe coincidir con el item del asset
        asset_by_id = {a.get("id"): a for a in manifest.get("assets", []) if isinstance(a, dict)}
        for version in manifest.get("versions", []):
            version_id = version.get("id", "?")
            if version.get("asset") in asset_by_id:
                expected_item = asset_by_id[version["asset"]].get("item")
                if version.get("item") != expected_item:
                    failures.append(f"version {version_id} item no coincide con el item del asset {version.get('asset')}")

        item_by_id = {i.get("id"): i for i in manifest.get("items", []) if isinstance(i, dict)}
        LIFECYCLE_KEYS = ("published", "demo", "concept", "in_production")
        flag_by_item = {}
        for item in manifest.get("items", []):
            flags = [k for k in LIFECYCLE_KEYS if item.get(k) is True]
            if len(flags) == 1:
                flag_by_item[item.get("id")] = flags[0]

        if EXAMPLES.exists():
            try:
                examples = json.loads(EXAMPLES.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                failures.append(f"catalog.examples.json inválido: {exc}")
            else:
                if not isinstance(examples, dict):
                    failures.append("catalog.examples.json debe ser un objeto")
                else:
                    for key in LIFECYCLE_KEYS:
                        if not isinstance(examples.get(key), list):
                            failures.append(f"examples.{key} debe ser una lista")
                    for key in examples:
                        if key not in LIFECYCLE_KEYS:
                            failures.append(f"examples.{key} no es un grupo de ciclo válido")
                    seen_items = []
                    for key in LIFECYCLE_KEYS:
                        for item_id in examples.get(key) or []:
                            if item_id not in item_ids:
                                failures.append(f"examples.{key} referencia item inexistente: {item_id}")
                                continue
                            if item_id in seen_items:
                                failures.append(f"examples duplica item: {item_id}")
                            seen_items.append(item_id)
                            item = item_by_id.get(item_id)
                            if item is None:
                                continue
                            flags = [k for k in LIFECYCLE_KEYS if item.get(k) is True]
                            if len(flags) != 1 or flags[0] != key:
                                failures.append(f"examples.{key} contiene item {item_id} cuyo flag de ciclo no es {key}")
                            if item.get("state") not in ("approved",):
                                failures.append(f"examples.{key} contiene item {item_id} con state '{item.get('state')}'")
                    for item_id, flag in flag_by_item.items():
                        if item_id not in seen_items:
                            failures.append(f"item {item_id} con flag {flag} no aparece en examples.{flag}")
                    for item_id in seen_items:
                        if item_id not in flag_by_item:
                            failures.append(f"examples contiene item {item_id} sin flag de ciclo único")

for failure in failures:
    print(f"FALLO: {failure}")
if failures:
    sys.exit(1)
print("CATALOG59_OK")
