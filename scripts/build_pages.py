#!/usr/bin/env python3
"""Construye el directorio de publicacion para GitHub Pages.

El workflow de Pages ejecuta este script despues del checkout y sube
unicamente el directorio de salida. La publicacion usa una allowlist
explicita: solo se copian los archivos listados en ALLOWLIST; el resto
del repositorio (editorial-control, scripts, contenido, .github,
README, package.json, capturas, etc.) queda fuera de la web publica.
"""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

# La raiz del repositorio es el padre del directorio de este script.
ROOT = Path(__file__).resolve().parent.parent

# Allowlist explicita: solo estos archivos (rutas relativas al repo,
# separadas por posix) se publican. Elementos prohibidos en la
# publicacion (nunca en ALLOWLIST): editorial-control.html,
# editorial-control.js, cualquier ruta bajo scripts/, content/,
# .github/, README.md, package.json, cualquier .md, y capturas
# (captura-*).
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
)


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Copia los archivos de la allowlist a un directorio de salida."
    )
    parser.add_argument(
        "--root",
        default=str(ROOT),
        help="raiz del repositorio (por defecto la raiz del repo)",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="directorio de salida (por defecto <root>/_site)",
    )
    args = parser.parse_args(argv)
    root = Path(args.root)
    if args.out is not None:
        out = Path(args.out)
    else:
        out = root / "_site"
    return root, out


def build(root: Path, out: Path) -> None:
    if not root.is_dir():
        raise SystemExit(f"ERROR: la raiz {root} no existe")
    missing = [rel for rel in ALLOWLIST if not (root / rel).is_file()]
    if missing:
        raise SystemExit(f"ERROR: falta en la allowlist: {', '.join(missing)}")
    out.mkdir(parents=True, exist_ok=True)
    for rel in ALLOWLIST:
        # Copia plana: el destino usa el nombre del archivo.
        shutil.copy2(root / rel, out / Path(rel).name)
    print(f"Publicacion: {len(ALLOWLIST)} archivos copiados en {out}")
    for rel in ALLOWLIST:
        print(f"  - {rel}")


def main(argv=None) -> None:
    root, out = parse_args(argv)
    build(root, out)


if __name__ == "__main__":
    main()
