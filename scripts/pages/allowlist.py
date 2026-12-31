#!/usr/bin/env python3
"""Allowlist pública y gate de rutas prohibidas (Issues #84/#82).

Solo nombres de archivo planos en la raíz pueden entrar en ALLOWLIST. Desde
la retirada del showcase (Issue #82) el artefacto público no publica scripts
externos, manifiesto de catálogo ni directorio `assets/`: la portada es
autocontenida y el catálogo editorial sintético permanece exclusivamente en
`content/` para uso interno. El gate fail-closed rechaza cualquier ruta
anidada o contenido interno (`internal/`, `docs/`, `scripts/`, `content/`,
`.github/`, `_demo_library/`), de modo que ni la demo editorial ni un
catálogo no aprobado puedan publicarse por accidente.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Allowlist explícita: solo estos archivos (rutas relativas al repo,
# separadas por posix) se publican en la raíz del artefacto. Elementos
# prohibidos: editorial-control, internal/, fixtures, tests, .github/,
# README.md, package.json, cualquier .md y capturas de QA (captura-*).
ALLOWLIST = (
    "index.html",
    "socialops-tiktok.html",
    "terms.html",
    "privacy.html",
    "data-deletion.html",
    "privacidad.html",
    "favicon.svg",
    "logo.svg",
    "logo-compact.svg",
    "og-image.svg",
    "assistant-concept.svg",
    "desktop-screenshot.webp",
    "pillar-assistant.svg",
    "pillar-automation.svg",
    "pillar-content.svg",
    "pillar-growth.svg",
    "reel-sample.svg",
    "carousel-sample.svg",
    "post-sample.svg",
    "story-sample.svg",
    "reel-dulcero.svg",
    "marea-paella.svg",
    "marea-bistro-demo.svg",
    "sal-navaja-demo.svg",
    "sensaciones-kids-catalogo.svg",
    "brasa-burger-demo.svg",
    "llms.txt",
    "robots.txt",
)

# Retirada completa del showcase público (Issue #82): la portada no carga
# scripts externos ni manifiesto de catálogo. Estos espacios de nombre están
# prohibidos en el artefacto para impedir reintroducir runtime muerto.
FORBIDDEN_ARTIFACT_DIRS = frozenset(
    {
        "scripts",
        "content",
        "assets",
        "internal",
        "docs",
        ".github",
        "_demo_library",
    }
)

# Prefijos de nombre prohibidos en la raíz del artefacto.
FORBIDDEN_NAME_PREFIXES = (
    "editorial-control",
    "captura-",
    "test_",
    ".",
)

FORBIDDEN_EXACT_NAMES = frozenset(
    {
        "README.md",
        "package.json",
        ".gitignore",
    }
)

# Extensiones que se consideran referencias locales de fichero.
KNOWN_EXTENSIONS = frozenset(
    {
        "html",
        "htm",
        "js",
        "mjs",
        "css",
        "json",
        "svg",
        "png",
        "jpg",
        "jpeg",
        "webp",
        "gif",
        "ico",
        "woff",
        "woff2",
        "ttf",
        "otf",
        "eot",
        "txt",
        "xml",
        "webmanifest",
        "pdf",
    }
)


def forbidden_public_path_reason(rel: str) -> str | None:
    """Motivo por el que una ruta no puede figurar en ALLOWLIST, o None."""
    if not isinstance(rel, str) or not rel.strip():
        return "ruta vacía"
    normalized = rel.replace("\\", "/").strip()
    if normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized):
        return "ruta absoluta"
    parts = [part for part in normalized.split("/") if part not in ("", ".")]
    if any(part == ".." for part in parts):
        return "ruta fuera del repositorio"
    if len(parts) != 1:
        return "solo se admiten archivos planos en la raíz del artefacto"
    name = parts[0]
    if name.startswith(FORBIDDEN_NAME_PREFIXES):
        return "nombre prohibido en la publicación"
    if name.endswith(".md") or name in FORBIDDEN_EXACT_NAMES:
        return "documentación o configuración interna"
    return None


def validate_allowlist(root: Path, allowlist=ALLOWLIST) -> list[str]:
    """Problemas que impiden publicar (lista vacía = ok).

    Gate fail-closed: rechaza cualquier intento de añadir la demo editorial,
    capturas de QA o rutas anidadas a la allowlist, y comprueba que cada
    archivo permitido existe en `root`.
    """
    problems: list[str] = []
    root = Path(root)
    for rel in allowlist:
        reason = forbidden_public_path_reason(rel)
        if reason:
            problems.append(f"ruta prohibida en ALLOWLIST '{rel}': {reason}")
        elif not (root / rel).is_file():
            problems.append(f"falta en la allowlist: {rel}")
    return problems
