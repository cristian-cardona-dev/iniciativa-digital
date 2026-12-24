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

        if EXAMPLES.exists():
            try:
                examples = json.loads(EXAMPLES.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                failures.append(f"catalog.examples.json inválido: {exc}")
            else:
                for key in ("published", "demo", "concept", "in_production"):
                    if not isinstance(examples.get(key), list):
                        failures.append(f"examples.{key} debe ser una lista")
                    else:
                        for item_id in examples[key]:
                            if item_id not in item_ids:
                                failures.append(f"examples.{key} referencia item inexistente: {item_id}")

for failure in failures:
    print(f"FALLO: {failure}")
if failures:
    sys.exit(1)
print("CATALOG59_OK")
