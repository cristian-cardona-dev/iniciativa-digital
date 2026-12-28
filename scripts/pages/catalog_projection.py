#!/usr/bin/env python3
"""Proyección pública sanitizada del catálogo editorial (Issues #59/#74)."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlsplit

from .allowlist import ASSETS_DIR, MANIFEST_REL

# Campos que la galería pública necesita para renderizar una pieza.
PUBLIC_ITEM_FIELDS = (
    "id",
    "title",
    "categories",
    "formats",
    "brief",
    "demo",
    "concept",
    "showcaseApproved",
    "assets",
)

# Campos opcionales: solo se publican si superan la validación.
OPTIONAL_ITEM_FIELDS = (
    "embed",
    "externalUrl",
)

# Campos de un registro de asset en la proyección pública.
PUBLIC_ASSET_FIELDS = (
    "id",
    "path",
    "accessibility",
)

# Campos internos/privados que jamás pueden aparecer en la proyección
# pública (prompts, costes, trazabilidad, derechos, consentimientos,
# gobernanza editorial y metadatos internos).
FORBIDDEN_PUBLIC_KEYS = frozenset(
    {
        "prompt",
        "qa",
        "generation_status",
        "cost_estimated",
        "cost_real",
        "job_id",
        "asset_id",
        "versions",
        "version_number",
        "campaigns",
        "state",
        "published",
        "socialApproved",
        "in_production",
        "origin",
        "duration_seconds",
        "audience",
        "platforms",
        "rights",
        "consent",
        "metadata",
        "taxonomy",
        "states",
        "state_transitions",
        "item",
        "note",
        "language",
        "synthetic",
        "issue",
    }
)

# Tokens internos (forma de clave JSON) que no deben aparecer en el
# manifiesto público. La forma con dos puntos evita falsos positivos con
# palabras comunes del texto del sitio (p. ej. 'consentimiento').
FORBIDDEN_MANIFEST_TOKENS = (
    '"prompt":',
    '"qa":',
    '"rights":',
    '"consent":',
    '"campaigns":',
    '"versions":',
    '"metadata":',
    '"taxonomy":',
    '"state":',
    '"published":',
    '"in_production":',
    '"socialApproved":',
    '"generation_status":',
)

# Hosts oficiales admitidos para embeds (espejo de social-embeds.js).
EMBED_PROVIDERS = {
    "youtube.com": "youtube",
    "youtube-nocookie.com": "youtube",
    "youtu.be": "youtube",
    "instagram.com": "instagram",
    "tiktok.com": "tiktok",
    "linkedin.com": "linkedin",
}


def _normalized_https_host(url: str) -> str | None:
    """Host normalizado (sin www.) si la URL es https absoluta; si no None."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return None
    if parts.scheme != "https" or not parts.hostname:
        return None
    return parts.hostname.lower().removeprefix("www.")


def _validated_embed(embed):
    """Devuelve {provider,url} si el embed es publicable; si no, None."""
    if not isinstance(embed, dict):
        return None
    url = embed.get("url")
    if not isinstance(url, str):
        return None
    host = _normalized_https_host(url)
    if host is None or host not in EMBED_PROVIDERS:
        return None
    provider = embed.get("provider")
    expected = EMBED_PROVIDERS[host]
    if provider is not None and (not isinstance(provider, str) or provider != expected):
        return None
    return {"provider": expected, "url": url}


def _is_https_url(value) -> bool:
    return isinstance(value, str) and _normalized_https_host(value) is not None


def validate_asset_source(path, item_id: str) -> str:
    """Valida el path de un asset aprobado y devuelve su ruta relativa posix.

    Falla (SystemExit) si la ruta es absoluta, escapa de la raíz o apunta
    a contenido interno prohibido: el artefacto público jamás debe
    arrastrar fuentes internas, fixtures, evidencia de QA ni manifiestos
    privados.
    """
    if not isinstance(path, str) or not path.strip():
        raise SystemExit(
            f"ERROR: la pieza aprobada {item_id} referencia un asset sin path"
        )
    normalized = path.replace("\\", "/").strip()
    if normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized):
        raise SystemExit(f"ERROR: asset con ruta absoluta: {path}")
    parts = [part for part in normalized.split("/") if part not in ("", ".")]
    if any(part == ".." for part in parts):
        raise SystemExit(f"ERROR: asset con ruta fuera del repositorio: {path}")
    rel = "/".join(parts)
    if rel.startswith(
        (
            "internal/",
            "scripts/",
            "content/",
            ".github/",
            "_demo_library/",
            "docs/",
        )
    ):
        raise SystemExit(f"ERROR: asset que apunta a contenido interno: {path}")
    name = parts[-1]
    if (
        name.startswith("editorial-control")
        or name.startswith("captura-")
        or name.startswith(".")
        or name.endswith(".md")
        or name in ("README.md", "package.json")
    ):
        raise SystemExit(f"ERROR: asset prohibido para la publicación: {path}")
    return rel


def _walk_keys(node):
    if isinstance(node, dict):
        for key, value in node.items():
            yield key
            yield from _walk_keys(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk_keys(value)


def public_manifest_problems(public) -> list[str]:
    """Problemas estructurales de la proyección pública (lista vacía = ok)."""
    problems: list[str] = []
    if not isinstance(public, dict) or set(public) != {"items", "assets"}:
        return ["el manifiesto público solo debe contener 'items' y 'assets'"]
    if not isinstance(public["items"], list) or not isinstance(public["assets"], list):
        return ["'items' y 'assets' deben ser listas"]

    forbidden_seen = sorted(set(_walk_keys(public)) & FORBIDDEN_PUBLIC_KEYS)
    for key in forbidden_seen:
        problems.append(f"el manifiesto público expone el campo interno '{key}'")

    seen_ids: set[str] = set()
    for item in public["items"]:
        if not isinstance(item, dict):
            problems.append("item no válido en el manifiesto público")
            continue
        item_id = item.get("id", "?")
        if item.get("showcaseApproved") is not True:
            problems.append(f"item {item_id} sin showcaseApproved=true explícito")
        unknown = set(item) - set(PUBLIC_ITEM_FIELDS) - set(OPTIONAL_ITEM_FIELDS)
        if unknown:
            problems.append(
                f"item {item_id} con campos no publicables: {', '.join(sorted(unknown))}"
            )
        if not isinstance(item_id, str) or not item_id:
            problems.append("item sin id en el manifiesto público")
        elif item_id in seen_ids:
            problems.append(f"id duplicado en el manifiesto público: {item_id}")
        else:
            seen_ids.add(item_id)

    asset_ids: set[str] = set()
    for asset in public["assets"]:
        if not isinstance(asset, dict):
            problems.append("asset no válido en el manifiesto público")
            continue
        asset_id = asset.get("id", "?")
        unknown = set(asset) - set(PUBLIC_ASSET_FIELDS)
        if unknown:
            problems.append(
                f"asset {asset_id} con campos no publicables: {', '.join(sorted(unknown))}"
            )
        path = asset.get("path")
        if not isinstance(path, str) or not path.startswith(f"{ASSETS_DIR}/"):
            problems.append(f"asset {asset_id} con path fuera de {ASSETS_DIR}/: {path}")
        accessibility = asset.get("accessibility")
        if not isinstance(accessibility, dict) or set(accessibility) != {"alt"}:
            problems.append(
                f"asset {asset_id}: accessibility solo debe contener 'alt'"
            )
        if asset_id in asset_ids:
            problems.append(f"asset duplicado en el manifiesto público: {asset_id}")
        asset_ids.add(asset_id)

    return problems


def project_public_catalog(catalog: dict) -> tuple[dict, list[tuple[str, str]], list[str]]:
    """Deriva la proyección pública sanitizada del manifiesto editorial.

    Devuelve (manifiesto_público, pares (origen, destino) de assets,
    avisos). Solo las piezas con showcaseApproved=true; nunca fallback a
    estados como 'approved' ni a ningún otro campo. Falla si una pieza
    aprobada referencia un asset inexistente o inseguro.
    """
    warnings: list[str] = []
    items = catalog.get("items")
    if not isinstance(items, list):
        raise SystemExit(f"ERROR: {MANIFEST_REL} no contiene una lista de items")

    assets_by_id = {}
    for asset in catalog.get("assets") or []:
        if isinstance(asset, dict) and asset.get("id") is not None:
            assets_by_id[asset["id"]] = asset

    public_items: list[dict] = []
    public_assets: list[dict] = []
    asset_copies: list[tuple[str, str]] = []
    seen_assets: set[str] = set()

    for item in items:
        # Aprobación explícita de showcase, sin ningún fallback.
        if not isinstance(item, dict) or item.get("showcaseApproved") is not True:
            continue
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id:
            raise SystemExit("ERROR: una pieza aprobada no tiene id")

        record = {field: item[field] for field in PUBLIC_ITEM_FIELDS if field in item}
        record["showcaseApproved"] = True

        if item.get("embed") is not None:
            embed = _validated_embed(item["embed"])
            if embed is None:
                warnings.append(
                    f"pieza {item_id}: embed no publicable, se omite de la proyección"
                )
            else:
                record["embed"] = embed
        if item.get("externalUrl") is not None:
            if _is_https_url(item["externalUrl"]):
                record["externalUrl"] = item["externalUrl"]
            else:
                warnings.append(
                    f"pieza {item_id}: externalUrl no https, se omite de la proyección"
                )

        public_items.append(record)

        for asset_id in record.get("assets") or []:
            if asset_id in seen_assets:
                continue
            asset = assets_by_id.get(asset_id)
            if asset is None:
                raise SystemExit(
                    f"ERROR: la pieza aprobada {item_id} referencia el asset inexistente {asset_id}"
                )
            source = validate_asset_source(asset.get("path"), item_id)
            seen_assets.add(asset_id)
            raw_accessibility = asset.get("accessibility")
            accessibility = raw_accessibility if isinstance(raw_accessibility, dict) else {}
            alt = accessibility.get("alt")
            public_assets.append(
                {
                    "id": asset_id,
                    "path": f"{ASSETS_DIR}/{source}",
                    "accessibility": {
                        "alt": alt
                        if isinstance(alt, str) and alt
                        else record.get("title") or "Pieza aprobada"
                    },
                }
            )
            asset_copies.append((source, f"{ASSETS_DIR}/{source}"))

    public = {"items": public_items, "assets": public_assets}
    problems = public_manifest_problems(public)
    if problems:
        raise SystemExit(
            "ERROR: proyección pública inválida: " + "; ".join(problems)
        )
    return public, asset_copies, warnings
