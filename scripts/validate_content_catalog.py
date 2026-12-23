#!/usr/bin/env python3
"""Validates the Issue #59 editorial content catalog with no dependencies."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "content" / "catalog.manifest.json"
SCHEMA = ROOT / "content" / "catalog.schema.json"
EXAMPLES = ROOT / "content" / "catalog.examples.json"
URL_RE = re.compile(r"^https?://")
STATES = {"draft", "in_review", "approved", "rejected", "withdrawn"}
LIFECYCLE_KEYS = ("published", "demo", "concept", "in_production")


def is_str(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def is_bool(value) -> bool:
    return isinstance(value, bool)


def is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def check_rights_fields(rights, ctx, errors: list[str]) -> None:
    if not isinstance(rights, dict):
        errors.append(f"{ctx} debe ser un objeto")
        return
    if not is_str(rights.get("license")) or not is_str(rights.get("attribution")):
        errors.append(f"{ctx} debe tener license y attribution no vacíos")


def check_consent_fields(consent, ctx, errors: list[str]) -> None:
    if not isinstance(consent, dict):
        errors.append(f"{ctx} debe ser un objeto")
        return
    if not isinstance(consent.get("required"), bool):
        errors.append(f"{ctx}.required debe ser booleano")
    if not is_str(consent.get("note")):
        errors.append(f"{ctx}.note debe ser un texto no vacío")


def check_accessibility_fields(access, ctx, errors: list[str]) -> None:
    if not isinstance(access, dict):
        errors.append(f"{ctx} debe ser un objeto")
        return
    if not is_str(access.get("alt")) or not is_str(access.get("description")):
        errors.append(f"{ctx} debe tener alt y description no vacíos")
    if "captions" not in access:
        errors.append(f"{ctx} falta captions")


def validate() -> list[str]:
    errors: list[str] = []
    for path in (MANIFEST, SCHEMA, EXAMPLES):
        if not path.exists():
            errors.append(f"falta {path.relative_to(ROOT).as_posix()}")
    if errors:
        return errors

    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        examples = json.loads(EXAMPLES.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"JSON inválido: {exc}"]

    metadata = manifest.get("metadata")
    if not isinstance(metadata, dict):
        errors.append("metadata debe ser un objeto")
    else:
        if metadata.get("issue") != 59:
            errors.append("metadata.issue debe ser 59")
        if metadata.get("synthetic") is not True:
            errors.append("metadata.synthetic debe ser true")

    taxonomy = manifest.get("taxonomy")
    if not isinstance(taxonomy, dict):
        errors.append("taxonomy debe ser un objeto")
        taxonomy = {}
    for key in ("types", "categories", "formats", "platforms", "audiences"):
        value = taxonomy.get(key)
        if not isinstance(value, list) or not value:
            errors.append(f"taxonomy.{key} debe ser una lista no vacía")
        elif any(not is_str(item) for item in value):
            errors.append(f"taxonomy.{key} contiene valores vacíos")

    duration = taxonomy.get("duration")
    if not isinstance(duration, dict):
        errors.append("taxonomy.duration debe ser un objeto")
    else:
        minimum = duration.get("min_seconds")
        maximum = duration.get("max_seconds")
        if not is_int(minimum) or minimum < 1:
            errors.append("taxonomy.duration.min_seconds debe ser entero >=1")
        if not is_int(maximum) or maximum < 1:
            errors.append("taxonomy.duration.max_seconds debe ser entero >=1")
        if is_int(minimum) and is_int(maximum) and maximum < minimum:
            errors.append("taxonomy.duration max_seconds debe ser >= min_seconds")

    states = manifest.get("states")
    if not isinstance(states, list) or set(states) != STATES:
        errors.append("states debe contener exactamente draft, in_review, approved, rejected, withdrawn")

    transitions = manifest.get("state_transitions")
    if not isinstance(transitions, dict):
        errors.append("state_transitions debe ser un objeto")
    else:
        for state in states if isinstance(states, list) else []:
            next_states = transitions.get(state)
            if not isinstance(next_states, list):
                errors.append(f"state_transitions.{state} debe ser una lista")
            elif any(next_state not in STATES for next_state in next_states):
                errors.append(f"state_transitions.{state} contiene estados desconocidos")

    items = manifest.get("items")
    assets = manifest.get("assets")
    versions = manifest.get("versions")
    campaigns = manifest.get("campaigns")
    if not isinstance(items, list) or not items:
        errors.append("items debe ser una lista no vacía")
        items = []
    if not isinstance(assets, list):
        errors.append("assets debe ser una lista")
        assets = []
    if not isinstance(versions, list):
        errors.append("versions debe ser una lista")
        versions = []
    if not isinstance(campaigns, list):
        errors.append("campaigns debe ser una lista")
        campaigns = []

    item_ids: set[str] = set()
    asset_ids: set[str] = set()
    version_ids: set[str] = set()
    campaign_ids: set[str] = set()
    item_flags: dict[str, str] = {}

    taxonomy_categories = set(taxonomy.get("categories", []) if isinstance(taxonomy.get("categories", []), list) else [])
    taxonomy_formats = set(taxonomy.get("formats", []) if isinstance(taxonomy.get("formats", []), list) else [])
    taxonomy_platforms = set(taxonomy.get("platforms", []) if isinstance(taxonomy.get("platforms", []), list) else [])
    taxonomy_audiences = set(taxonomy.get("audiences", []) if isinstance(taxonomy.get("audiences", []), list) else [])

    for campaign in campaigns:
        campaign_id = campaign.get("id") if isinstance(campaign, dict) else None
        if not is_str(campaign_id):
            errors.append("campaign sin id")
        elif campaign_id in campaign_ids:
            errors.append(f"campaign id duplicado: {campaign_id}")
        campaign_ids.add(campaign_id)

    for item in items:
        if not isinstance(item, dict):
            errors.append("item debe ser un objeto")
            continue
        item_id = item.get("id")
        if not is_str(item_id):
            errors.append("item sin id")
        elif item_id in item_ids:
            errors.append(f"item id duplicado: {item_id}")
        item_ids.add(item_id)

        required = ("title", "type", "categories", "formats", "platforms", "audience", "origin", "state", "published", "demo", "concept", "in_production", "showcaseApproved", "socialApproved")
        missing = [key for key in required if key not in item]
        if missing:
            errors.append(f"item {item_id or '?' } falta: {', '.join(missing)}")

        if item.get("origin") not in ("site", "external"):
            errors.append(f"item {item_id or '?'}.origin debe ser site/external")
        if item.get("state") not in STATES:
            errors.append(f"item {item_id or '?'}.state inválido")

        for key in ("published", "demo", "concept", "in_production", "showcaseApproved", "socialApproved"):
            if not is_bool(item.get(key)):
                errors.append(f"item {item_id or '?'}.{key} debe ser boolean")

        lifecycle_true = [key for key in LIFECYCLE_KEYS if item.get(key) is True]
        if len(lifecycle_true) > 1:
            errors.append(f"item {item_id or '?'} debe tener exactamente una bandera de ciclo verdadera (published/demo/concept/in_production)")
        if item.get("state") in ("draft", "in_review", "rejected", "withdrawn"):
            if lifecycle_true:
                errors.append(f"item {item_id or '?'} con state '{item.get('state')}' no puede tener banderas de ciclo")
        elif item.get("state") == "approved" and len(lifecycle_true) != 1:
            errors.append(f"item {item_id or '?'} con estado approved debe tener exactamente un flag published/demo/concept/in_production en true")
        if item.get("published") is True and item.get("showcaseApproved") is not True:
            errors.append(f"item {item_id or '?'} published=true requiere showcaseApproved=true")
        if item.get("socialApproved") is True:
            social_platforms = {"instagram", "youtube", "tiktok", "linkedin"}
            if not any(p in social_platforms for p in (item.get("platforms") or [])):
                errors.append(f"item {item_id or '?'} socialApproved=true requiere al menos una plataforma social")
        if item.get("duration_seconds") is not None:
            d = item.get("duration_seconds")
            if not is_int(d):
                errors.append(f"item {item_id or '?'} duration_seconds debe ser un entero o null")
            else:
                duration_cfg = taxonomy.get("duration") if isinstance(taxonomy.get("duration"), dict) else {}
                if is_int(duration_cfg.get("min_seconds")) and d < duration_cfg["min_seconds"]:
                    errors.append(f"item {item_id or '?'} duration_seconds menor que min_seconds")
                if is_int(duration_cfg.get("max_seconds")) and d > duration_cfg["max_seconds"]:
                    errors.append(f"item {item_id or '?'} duration_seconds mayor que max_seconds")
        if len(lifecycle_true) == 1 and is_str(item_id):
            item_flags[item_id] = lifecycle_true[0]

        for key, allowed in (("categories", taxonomy_categories), ("formats", taxonomy_formats), ("platforms", taxonomy_platforms)):
            values = item.get(key)
            if not isinstance(values, list) or not values:
                errors.append(f"item {item_id or '?'}.{key} debe ser una lista no vacía")
            else:
                unknown = [value for value in values if value not in allowed]
                if unknown:
                    errors.append(f"item {item_id or '?'}.{key} contiene valores no declarados: {unknown}")

        if item.get("audience") not in taxonomy_audiences:
            errors.append(f"item {item_id or '?'}.audience no pertenece a taxonomy.audiences")

        if not isinstance(item.get("assets", []), list):
            errors.append(f"item {item_id or '?'}.assets debe ser una lista")
        if not isinstance(item.get("versions", []), list):
            errors.append(f"item {item_id or '?'}.versions debe ser una lista")
        if not isinstance(item.get("campaigns", []), list):
            errors.append(f"item {item_id or '?'}.campaigns debe ser una lista")

    for asset in assets:
        if not isinstance(asset, dict):
            errors.append("asset debe ser un objeto")
            continue
        asset_id = asset.get("id")
        if not is_str(asset_id):
            errors.append("asset sin id")
        elif asset_id in asset_ids:
            errors.append(f"asset id duplicado: {asset_id}")
        asset_ids.add(asset_id)

        if asset.get("item") not in item_ids:
            errors.append(f"asset {asset_id or '?' } referencia item inexistente")
        if "path" not in asset and "url" not in asset:
            errors.append(f"asset {asset_id or '?' } falta path/url")
        if "path" in asset:
            path = ROOT / str(asset["path"])
            if not path.exists():
                errors.append(f"asset {asset_id or '?' } path inexistente: {asset['path']}")
        if "url" in asset:
            url = asset.get("url")
            if not is_str(url) or not URL_RE.match(url):
                errors.append(f"asset {asset_id or '?' }.url inválida")

        check_rights_fields(asset.get("rights"), f"asset {asset_id or '?'}.rights", errors)
        check_consent_fields(asset.get("consent"), f"asset {asset_id or '?'}.consent", errors)
        check_accessibility_fields(asset.get("accessibility"), f"asset {asset_id or '?'}.accessibility", errors)

    for version in versions:
        if not isinstance(version, dict):
            errors.append("version debe ser un objeto")
            continue
        version_id = version.get("id")
        if not is_str(version_id):
            errors.append("version sin id")
        elif version_id in version_ids:
            errors.append(f"version id duplicado: {version_id}")
        version_ids.add(version_id)

        if version.get("item") not in item_ids:
            errors.append(f"version {version_id or '?' } referencia item inexistente")
        if version.get("asset") not in asset_ids:
            errors.append(f"version {version_id or '?' } referencia asset inexistente")
        if not is_int(version.get("version_number")) or version["version_number"] < 1:
            errors.append(f"version {version_id or '?' }.version_number inválido")
        if version.get("item") in item_ids and version.get("asset") in asset_ids:
            version_asset = next((a for a in assets if isinstance(a, dict) and a.get("id") == version.get("asset")), None)
            if version_asset is not None and version_asset.get("item") != version.get("item"):
                errors.append(f"version {version_id or '?'} el asset '{version.get('asset')}' no pertenece al item '{version.get('item')}'")

        check_rights_fields(version.get("rights"), f"version {version_id or '?'}.rights", errors)
        check_consent_fields(version.get("consent"), f"version {version_id or '?'}.consent", errors)
        check_accessibility_fields(version.get("accessibility"), f"version {version_id or '?'}.accessibility", errors)

    for item in items:
        item_id = item.get("id")
        for asset_id in item.get("assets", []) or []:
            if asset_id not in asset_ids:
                errors.append(f"item {item_id} referencia asset inexistente: {asset_id}")
        for version_id in item.get("versions", []) or []:
            if version_id not in version_ids:
                errors.append(f"item {item_id} referencia version inexistente: {version_id}")
        for campaign_id in item.get("campaigns", []) or []:
            if campaign_id not in campaign_ids:
                errors.append(f"item {item_id} referencia campaign inexistente: {campaign_id}")

    if not isinstance(examples, dict):
        errors.append("catalog.examples.json debe ser un objeto")
    else:
        for key in ("published", "demo", "concept", "in_production"):
            values = examples.get(key)
            if not isinstance(values, list):
                errors.append(f"catalog.examples.json.{key} debe ser una lista")
            else:
                for item_id in values:
                    if item_id not in item_ids:
                        errors.append(f"catalog.examples.json.{key} referencia item inexistente: {item_id}")
        seen: set[str] = set()
        for key in ("published", "demo", "concept", "in_production"):
            values = examples.get(key)
            if not isinstance(values, list):
                continue
            for item_id in values:
                if item_id in seen:
                    errors.append(f"catalog.examples.json: id duplicado {item_id}")
                seen.add(item_id)
                if item_id in item_flags and item_flags[item_id] != key:
                    errors.append(f"catalog.examples.json: el item {item_id} no debe aparecer en el grupo {key} (su flag es {item_flags[item_id]})")
        for item_id in item_ids:
            if item_id in item_flags and item_id not in seen:
                errors.append(f"catalog.examples.json: el item {item_id} no aparece en el grupo {item_flags[item_id]}")

    if not isinstance(schema, dict):
        errors.append("catalog.schema.json debe ser un objeto")
    else:
        for key in ("$schema", "title", "type", "required", "properties", "definitions"):
            if key not in schema:
                errors.append(f"catalog.schema.json falta {key}")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        for error in errors:
            print(f"FALLO: {error}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
