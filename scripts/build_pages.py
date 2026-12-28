#!/usr/bin/env python3
"""Entrada compatible del build de Pages (Issue #84/#82).

La implementación está troceada por responsabilidad en `scripts/pages/`:

- `pages.allowlist`: inventario público y gate de rutas prohibidas.
- `pages.references`: referencias locales del artefacto.
- `pages.artifact`: verificación fail-closed del artefacto construido.
- `pages.builder`: orquestación y CLI.

Desde la Issue #82 el showcase público, sus scripts y la proyección pública
del catálogo están retirados: el artefacto es planar y autocontenido, y el
gate anti-fugas se aplica a todo el artefacto. Este módulo sigue siendo el
punto de entrada del workflow de Pages:
`python3 scripts/build_pages.py --root . --out _site`.
"""

from __future__ import annotations

from pages.allowlist import (
    ALLOWLIST,
    FORBIDDEN_ARTIFACT_DIRS,
    FORBIDDEN_EXACT_NAMES,
    FORBIDDEN_NAME_PREFIXES,
    KNOWN_EXTENSIONS,
    ROOT,
    forbidden_public_path_reason,
    validate_allowlist,
)
from pages.artifact import (
    FORBIDDEN_ARTIFACT_TOKENS,
    forbidden_artifact_paths,
    leak_problems,
    load_internal_catalog,
    verify_artifact,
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
    "FORBIDDEN_ARTIFACT_DIRS",
    "FORBIDDEN_ARTIFACT_TOKENS",
    "FORBIDDEN_EXACT_NAMES",
    "FORBIDDEN_NAME_PREFIXES",
    "KNOWN_EXTENSIONS",
    "ROOT",
    "build",
    "check_local_references",
    "forbidden_artifact_paths",
    "forbidden_public_path_reason",
    "leak_problems",
    "load_internal_catalog",
    "main",
    "parse_args",
    "validate_allowlist",
    "verify_artifact",
]

if __name__ == "__main__":
    main()
