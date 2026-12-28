#!/usr/bin/env python3
"""Orquestación y CLI del build del artefacto de Pages (Issue #82: retirada)."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

from .allowlist import ALLOWLIST, ROOT, validate_allowlist
from .artifact import load_internal_catalog, verify_artifact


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


def _prepare_out(root: Path, out: Path) -> None:
    """Vacia y crea el directorio de salida con protecciones basicas."""
    if out.exists():
        if not out.is_dir():
            raise SystemExit(f"ERROR: la salida {out} no es un directorio")
        resolved = out.resolve()
        for protected in (root.resolve(), ROOT.resolve()):
            if resolved == protected:
                raise SystemExit(f"ERROR: la salida {out} no puede ser la raiz")
        if (out / ".git").exists():
            raise SystemExit(f"ERROR: la salida {out} contiene un .git")
        shutil.rmtree(out)
    out.mkdir(parents=True)


def _copy(root: Path, out: Path, rel: str, expected: set[str]) -> None:
    destination = out / rel
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / rel, destination)
    expected.add(rel)


def build(root: Path, out: Path) -> None:
    # Gate 1: la allowlist no puede contener contenido interno ni la demo
    # editorial, incluso si alguien la añade por error o accidente.
    allowlist_problems = validate_allowlist(root, ALLOWLIST)
    if allowlist_problems:
        raise SystemExit(
            "ERROR: allowlist pública inválida:\n  - " + "\n  - ".join(allowlist_problems)
        )

    # El gate anti-fugas necesita el catálogo interno del root solicitado;
    # si falta o está roto, el build falla cerrado antes de tocar la salida.
    catalog = load_internal_catalog(root)

    expected: set[str] = set()
    _prepare_out(root, out)

    for rel in ALLOWLIST:
        _copy(root, out, rel, expected)

    # Gate 2: fail-closed sobre el artefacto construido. Sin scripts
    # externos, sin manifiesto público de catálogo y sin assets proyectados.
    problems = verify_artifact(out, expected, catalog, root)
    if problems:
        raise SystemExit(
            "ERROR: el artefacto de Pages no es autocontenido:\n  - "
            + "\n  - ".join(problems)
        )

    print(f"Publicacion: {len(expected)} archivos copiados en {out}")
    print(f"  - allowlist estatica: {len(ALLOWLIST)}")
    print("  - showcase publico: retirado (Issue #82)")


def main(argv=None) -> None:
    root, out = parse_args(argv)
    build(root, out)


if __name__ == "__main__":
    main()
