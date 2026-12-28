#!/usr/bin/env python3
"""Allowlist pública y gate de rutas prohibidas (Issue #84).

Solo nombres de archivo planos en la raíz pueden entrar en ALLOWLIST. Las
dependencias anidadas (scripts públicos, manifiesto proyectado y assets
aprobados) se añaden explícitamente en el builder, nunca por copia de
directorios. `internal/`, `docs/`, `scripts/`, `content/` y `.github/` están
fuera de la publicación, de modo que la demo editorial no puede publicarse
por accidente incluso si alguien intenta añadirla a la allowlist.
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
    "llms.txt",
    "robots.txt",
)

# Dependencias JS públicas referenciadas por index.html en tiempo de
# ejecución. Se copian preservando su ruta anidada dentro del artefacto.
PUBLIC_SCRIPTS = (
    "scripts/social-embeds.js",
    "scripts/showcase-gallery.js",
)

# Ruta del manifiesto dentro del artefacto (la que la galería hace
# fetch con './content/catalog.manifest.json'). Su contenido es la
# proyección pública, nunca el manifiesto editorial interno.
MANIFEST_REL = "content/catalog.manifest.json"

# Destino de los assets de la proyección pública.
ASSETS_DIR = "assets"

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
