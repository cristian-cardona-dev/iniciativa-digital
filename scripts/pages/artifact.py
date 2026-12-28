#!/usr/bin/env python3
"""Verificación fail-closed del artefacto de Pages (Issues #69/#74/#84)."""

from __future__ import annotations

from pathlib import Path

from .allowlist import MANIFEST_REL
from .catalog_projection import FORBIDDEN_MANIFEST_TOKENS, _walk_keys
from .references import check_local_references

# Tokens internos que no deben aparecer en NINGÚN texto del artefacto.
FORBIDDEN_ARTIFACT_TOKENS = (
    "editorial-control",
    "DEMO LOCAL",
    "localStorage",
    "sessionStorage",
    "catalog.examples",
    "catalog.schema",
    "job_id",
    "asset_id",
    "cost_estimated",
    "cost_real",
    "generation_status",
    "socialApproved",
    "state_transitions",
)

def forbidden_artifact_paths(out: Path) -> list[str]:
    """Ningún archivo ni carpeta interna puede estar en el artefacto."""
    problems: list[str] = []
    out = Path(out)
    for path in sorted(out.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(out).as_posix()
        parts = rel.split("/")
        name = parts[-1]
        if parts[0] in ("internal", "docs", ".github", "_demo_library"):
            problems.append(f"directorio interno en el artefacto: {rel}")
        elif (
            name.startswith("editorial-control")
            or name.startswith("captura-")
            or name.startswith("test_")
            or name.endswith(".py")
            or name.endswith(".md")
            or name in (".gitignore", "package.json")
        ):
            problems.append(f"archivo prohibido en el artefacto: {rel}")
    return problems


def leak_problems(public: dict, catalog: dict, out: Path) -> list[str]:
    """El manifiesto público no puede filtrar piezas ni metadatos internos."""
    problems: list[str] = []
    try:
        raw = (out / MANIFEST_REL).read_text(encoding="utf-8")
    except OSError as exc:
        return [f"no se pudo leer {MANIFEST_REL} del artefacto: {exc}"]

    for token in FORBIDDEN_MANIFEST_TOKENS:
        if token in raw:
            problems.append(f"{MANIFEST_REL} contiene el token interno {token}")

    public_ids = {
        item.get("id") for item in public.get("items", []) if isinstance(item, dict)
    }
    for item in catalog.get("items") or []:
        if not isinstance(item, dict) or item.get("showcaseApproved") is True:
            continue
        item_id = item.get("id")
        if isinstance(item_id, str) and item_id in public_ids:
            problems.append(f"el manifiesto público incluye la pieza no aprobada {item_id}")
        for field in ("id", "title", "prompt"):
            value = item.get(field)
            if isinstance(value, str) and value and value in raw:
                problems.append(
                    f"el manifiesto público filtra '{field}' de la pieza no aprobada {item_id}"
                )

    # Ningún fichero del artefacto puede arrastrar marcadores internos.
    for path in sorted(out.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in (
            ".html",
            ".htm",
            ".js",
            ".css",
            ".json",
            ".svg",
            ".txt",
        ):
            continue
        rel = path.relative_to(out).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for token in FORBIDDEN_ARTIFACT_TOKENS:
            if token in text:
                problems.append(f"{rel}: contiene el token interno '{token}'")
    return problems


def verify_artifact(
    out: Path,
    expected: set[str],
    public: dict,
    catalog: dict,
) -> list[str]:
    """Problemas que impiden publicar el artefacto (lista vacía = ok)."""
    problems: list[str] = []
    actual = {
        path.relative_to(out).as_posix() for path in out.rglob("*") if path.is_file()
    }
    for rel in sorted(expected - actual):
        problems.append(f"falta en el artefacto: {rel}")
    for rel in sorted(actual - expected):
        problems.append(f"archivo fuera de la allowlist pública: {rel}")
    problems.extend(forbidden_artifact_paths(out))
    problems.extend(leak_problems(public, catalog, out))
    problems.extend(check_local_references(out))
    return problems


__all__ = [
    "FORBIDDEN_ARTIFACT_TOKENS",
    "forbidden_artifact_paths",
    "leak_problems",
    "verify_artifact",
    "_walk_keys",
]
