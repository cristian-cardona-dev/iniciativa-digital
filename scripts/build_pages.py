#!/usr/bin/env python3
"""Entrada compatible del build de Pages (Issue #84).

La implementación está troceada por responsabilidad en `scripts/pages/`:

- `pages.allowlist`: inventario público y gate de rutas prohibidas.
- `pages.catalog_projection`: proyección sanitizada del catálogo editorial.
- `pages.references`: referencias locales del artefacto.
- `pages.artifact`: verificación fail-closed del artefacto construido.
- `pages.builder`: orquestación y CLI.

Este módulo conserva los símbolos públicos utilizados por verificadores y
tests históricos, y sigue siendo el punto de entrada del workflow de Pages:
`python3 scripts/build_pages.py --root . --out _site`.
"""

from __future__ import annotations

from pages.allowlist import (
    ALLOWLIST,
    ASSETS_DIR,
    FORBIDDEN_EXACT_NAMES,
    FORBIDDEN_NAME_PREFIXES,
    KNOWN_EXTENSIONS,
    MANIFEST_REL,
    PUBLIC_SCRIPTS,
    ROOT,
    forbidden_public_path_reason,
    validate_allowlist,
)
from pages.artifact import (
    FORBIDDEN_ARTIFACT_TOKENS,
    forbidden_artifact_paths,
    leak_problems,
    verify_artifact,
)
from pages.catalog_projection import (
    EMBED_PROVIDERS,
    FORBIDDEN_MANIFEST_TOKENS,
    FORBIDDEN_PUBLIC_KEYS,
    OPTIONAL_ITEM_FIELDS,
    PUBLIC_ASSET_FIELDS,
    PUBLIC_ITEM_FIELDS,
    project_public_catalog,
    public_manifest_problems,
    validate_asset_source,
)
from pages.references import (
    CSS_URL_RE,
    INLINE_SCRIPT_RE,
    JS_STRING_RE,
    REF_ATTR_RE,
    SRCSET_ATTR_RE,
    check_local_references,
)
from pages.builder import build, main, parse_args

__all__ = [
    "ALLOWLIST",
    "ASSETS_DIR",
    "EMBED_PROVIDERS",
    "FORBIDDEN_ARTIFACT_TOKENS",
    "FORBIDDEN_EXACT_NAMES",
    "FORBIDDEN_MANIFEST_TOKENS",
    "FORBIDDEN_NAME_PREFIXES",
    "FORBIDDEN_PUBLIC_KEYS",
    "KNOWN_EXTENSIONS",
    "MANIFEST_REL",
    "OPTIONAL_ITEM_FIELDS",
    "PUBLIC_ASSET_FIELDS",
    "PUBLIC_ITEM_FIELDS",
    "PUBLIC_SCRIPTS",
    "ROOT",
    "build",
    "check_local_references",
    "forbidden_artifact_paths",
    "forbidden_public_path_reason",
    "leak_problems",
    "main",
    "parse_args",
    "project_public_catalog",
    "public_manifest_problems",
    "validate_allowlist",
    "validate_asset_source",
    "verify_artifact",
]

if __name__ == "__main__":
    main()
