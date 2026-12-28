#!/usr/bin/env python3
"""Verificación fail-closed del artefacto de Pages (Issues #69/#74/#84/#82).

Desde la retirada del showcase (#82) el artefacto es planar y autocontenido:
exactamente ALLOWLIST, sin scripts externos, sin manifiesto público de
catálogo y sin `assets/` proyectados. El gate anti-fugas se conserva y
refuerza: comprueba rutas prohibidas, tokens internos, identificadores del
catálogo editorial y referencias locales resueltas.
"""

from __future__ import annotations

import json
from pathlib import Path

from .allowlist import (
    ALLOWLIST,
    FORBIDDEN_ARTIFACT_DIRS,
    FORBIDDEN_EXACT_NAMES,
    FORBIDDEN_NAME_PREFIXES,
    ROOT,
)
from .references import check_local_references

# Tokens internos y de runtime retirado que no deben aparecer en NINGÚN
# texto del artefacto público.
FORBIDDEN_ARTIFACT_TOKENS = (
    "editorial-control",
    "DEMO LOCAL",
    "localStorage",
    "sessionStorage",
    "catalog.examples",
    "catalog.schema",
    "catalog.manifest.json",
    "showcase-gallery.js",
    "social-embeds.js",
    "showcaseApproved",
    'showcaseApproved":',
    "socialApproved",
    "state_transitions",
    "job_id",
    "asset_id",
    "cost_estimated",
    "cost_real",
    "generation_status",
    '"prompt":',
    '"rights":',
    '"consent":',
    '"metadata":',
    '"taxonomy":',
)

# Extensiones de texto inspeccionadas en busca de fugas.
TEXT_EXTENSIONS = frozenset(
    {".html", ".htm", ".js", ".css", ".json", ".svg", ".txt"}
)


def forbidden_artifact_paths(out: Path) -> list[str]:
    """Ningún archivo ni carpeta interna o de runtime retirado puede estar en el artefacto."""
    problems: list[str] = []
    out = Path(out)
    for path in sorted(out.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(out).as_posix()
        parts = rel.split("/")
        name = parts[-1]
        if parts[0] in FORBIDDEN_ARTIFACT_DIRS:
            problems.append(f"directorio interno o retirado en el artefacto: {rel}")
        elif (
            name.startswith(FORBIDDEN_NAME_PREFIXES)
            or name.startswith("captura-")
            or name.startswith("test_")
            or name.endswith(".py")
            or name.endswith(".md")
            or name in FORBIDDEN_EXACT_NAMES
        ):
            problems.append(f"archivo prohibido en el artefacto: {rel}")
    return problems


def load_internal_catalog(root: Path) -> dict:
    """Carga el catálogo editorial interno; falla cerrado si no es legible."""
    internal = Path(root) / "content" / "catalog.manifest.json"
    try:
        catalog = json.loads(internal.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"ERROR: no se pudo cargar {internal} para el gate anti-fugas: {exc}")
    if not isinstance(catalog, dict) or not isinstance(catalog.get("items"), list):
        raise SystemExit(f"ERROR: {internal} no contiene una lista de items")
    return catalog


def leak_problems(out: Path, catalog: dict) -> list[str]:
    """El artefacto no puede filtrar tokens internos ni piezas del catálogo."""
    problems: list[str] = []
    out = Path(out)

    for path in sorted(out.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        rel = path.relative_to(out).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for token in FORBIDDEN_ARTIFACT_TOKENS:
            if token in text:
                problems.append(f"{rel}: contiene el token interno o retirado '{token}'")
        for item in catalog.get("items") or []:
            if not isinstance(item, dict):
                continue
            item_id = item.get("id")
            if isinstance(item_id, str) and item_id and item_id in text:
                problems.append(f"{rel}: filtra el id de catálogo interno '{item_id}'")
            prompt = item.get("prompt")
            if isinstance(prompt, str) and len(prompt) > 20 and prompt in text:
                problems.append(f"{rel}: filtra un prompt interno del catálogo")
    return problems


def verify_artifact(
    out: Path,
    expected: set[str] | None = None,
    catalog: dict | None = None,
    root: Path = ROOT,
) -> list[str]:
    """Problemas que impiden publicar el artefacto (lista vacía = ok)."""
    problems: list[str] = []
    out = Path(out)
    actual = {
        path.relative_to(out).as_posix() for path in out.rglob("*") if path.is_file()
    }
    allowed = set(expected) if expected is not None else set(ALLOWLIST)
    for rel in sorted(allowed - actual):
        problems.append(f"falta en el artefacto: {rel}")
    for rel in sorted(actual - allowed):
        problems.append(f"archivo fuera de la allowlist pública: {rel}")
    problems.extend(forbidden_artifact_paths(out))
    problems.extend(leak_problems(out, catalog if catalog is not None else load_internal_catalog(root)))
    problems.extend(check_local_references(out))
    return problems


__all__ = [
    "FORBIDDEN_ARTIFACT_TOKENS",
    "forbidden_artifact_paths",
    "leak_problems",
    "load_internal_catalog",
    "verify_artifact",
]
