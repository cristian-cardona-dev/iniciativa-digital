#!/usr/bin/env python3
"""Orquestación y CLI del build del artefacto de Pages."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from .allowlist import (
    ALLOWLIST,
    MANIFEST_REL,
    PUBLIC_SCRIPTS,
    ROOT,
    validate_allowlist,
)
from .artifact import verify_artifact
from .catalog_projection import project_public_catalog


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


def _copy(root: Path, out: Path, rel: str, expected: set[str], dest: str | None = None) -> None:
    target = dest or rel
    destination = out / target
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / rel, destination)
    expected.add(target)


def build(root: Path, out: Path) -> None:
    # Gate 1: la allowlist no puede contener contenido interno ni la demo
    # editorial, incluso si alguien la añade por error o accidente.
    allowlist_problems = validate_allowlist(root, ALLOWLIST)
    if allowlist_problems:
        raise SystemExit(
            "ERROR: allowlist pública inválida:\n  - " + "\n  - ".join(allowlist_problems)
        )

    missing_scripts = [rel for rel in PUBLIC_SCRIPTS if not (root / rel).is_file()]
    if missing_scripts:
        raise SystemExit(
            f"ERROR: falta el script publico referenciado por index.html: {', '.join(missing_scripts)}"
        )
    manifest_path = root / MANIFEST_REL
    if not manifest_path.is_file():
        raise SystemExit(f"ERROR: falta {MANIFEST_REL}")
    try:
        catalog = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"ERROR: {MANIFEST_REL} no es JSON valido: {exc}")

    # La proyección se calcula ANTES de tocar la salida: un manifiesto
    # roto no destruye un artefacto anterior valido.
    public, asset_copies, warnings = project_public_catalog(catalog)

    _prepare_out(root, out)

    expected: set[str] = set()
    for rel in ALLOWLIST:
        _copy(root, out, rel, expected)
    for rel in PUBLIC_SCRIPTS:
        _copy(root, out, rel, expected)

    # Manifiesto PUBLICO: nunca se copia el manifiesto editorial interno.
    manifest_out = out / MANIFEST_REL
    manifest_out.parent.mkdir(parents=True, exist_ok=True)
    manifest_out.write_text(
        json.dumps(public, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    expected.add(MANIFEST_REL)

    for source, dest in asset_copies:
        _copy(root, out, source, expected, dest=dest)

    # Gate 2: fail-closed sobre el artefacto construido.
    problems = verify_artifact(out, expected, public, catalog)
    if problems:
        raise SystemExit(
            "ERROR: el artefacto de Pages no es autocontenido:\n  - "
            + "\n  - ".join(problems)
        )

    print(f"Publicacion: {len(expected)} archivos copiados en {out}")
    print(f"  - allowlist estatica: {len(ALLOWLIST)}")
    print(f"  - scripts publicos: {len(PUBLIC_SCRIPTS)}")
    print(
        f"  - manifiesto publico: {MANIFEST_REL} "
        f"({len(public['items'])} piezas aprobadas, {len(public['assets'])} assets)"
    )
    for source, _ in asset_copies:
        print(f"  - asset publico: {source}")
    for warning in warnings:
        print(f"AVISO: {warning}")


def main(argv=None) -> None:
    root, out = parse_args(argv)
    build(root, out)


if __name__ == "__main__":
    main()
