#!/usr/bin/env python3
"""Checker de artefacto desplegado para iniciativa-digital (y cualquier sitio estático).

Verifica que toda dependencia runtime referenciada por el HTML/CSS/JS/JSON
del artefacto construido (_site) existe dentro del propio artefacto.
Habría cazado el defecto de la galería: index.html cargaba
scripts/showcase-gallery.js, scripts/social-embeds.js y
content/catalog.manifest.json, pero la allowlist de build_pages.py
excluía scripts/ y content/, así que en Pages daban 404.

Uso:
    python3 artifact_checker.py <directorio_artefacto> [--json]

Salida: 0 si todo existe, 1 si falta algo, 2 si el directorio no existe.
Sin dependencias externas (solo stdlib).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SKIP_PREFIXES = ("http://", "https://", "//", "mailto:", "tel:", "data:",
                 "javascript:", "#", "blob:", "about:")
ASSET_EXTS = {".js", ".mjs", ".css", ".json", ".png", ".jpg", ".jpeg",
              ".gif", ".svg", ".webp", ".avif", ".ico", ".woff", ".woff2",
              ".ttf", ".mp4", ".webm", ".mp3", ".wav", ".pdf", ".txt",
              ".xml", ".html", ".htm"}


class RefParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.refs: list[str] = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("src", "href", "poster", "data-src") and value:
                self.refs.append(value)
            if name == "srcset" and value:
                for part in value.split(","):
                    url = part.strip().split(" ")[0]
                    if url:
                        self.refs.append(url)


def is_local(ref: str) -> bool:
    ref = ref.strip()
    return bool(ref) and not ref.lower().startswith(SKIP_PREFIXES)


def normalize(ref: str) -> str:
    path = urlsplit(ref.strip()).path
    return unquote(path)


def resolve(root: Path, source: Path, ref: str) -> Path | None:
    path = normalize(ref)
    if not path or path == "/":
        return None
    if path.startswith("/"):
        return root / path.lstrip("/")
    return (source.parent / path).resolve() if False else Path(
        __import__("os").path.normpath(source.parent / path))


def exists_in_artifact(root: Path, target: Path) -> bool:
    try:
        target.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    if target.is_file():
        return True
    if target.is_dir() and (target / "index.html").is_file():
        return True
    if target.suffix == "" and (target.with_suffix(".html")).is_file():
        return True
    return False


JS_STRING_RE = re.compile(r"""['"`]([^'"`\n]{1,300})['"`]""")
CSS_URL_RE = re.compile(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)")


def looks_like_asset(value: str) -> bool:
    if not is_local(value) or " " in value.strip():
        return False
    path = normalize(value)
    return Path(path).suffix.lower() in ASSET_EXTS


def collect_refs(root: Path) -> list[tuple[Path, str]]:
    refs: list[tuple[Path, str]] = []
    for source in sorted(root.rglob("*")):
        if not source.is_file():
            continue
        suffix = source.suffix.lower()
        try:
            text = source.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if suffix in (".html", ".htm"):
            parser = RefParser()
            parser.feed(text)
            refs += [(source, r) for r in parser.refs if is_local(r)]
            # referencias inline en scripts del propio HTML
            refs += [(source, m) for m in JS_STRING_RE.findall(text)
                     if looks_like_asset(m)]
        elif suffix == ".css":
            refs += [(source, m) for m in CSS_URL_RE.findall(text)
                     if is_local(m)]
        elif suffix in (".js", ".mjs"):
            refs += [(source, m) for m in JS_STRING_RE.findall(text)
                     if looks_like_asset(m)]
        elif suffix == ".json":
            try:
                data = json.loads(text)
            except json.JSONDecodeError:
                continue
            stack = [data]
            while stack:
                node = stack.pop()
                if isinstance(node, dict):
                    stack += list(node.values())
                elif isinstance(node, list):
                    stack += node
                elif isinstance(node, str) and looks_like_asset(node):
                    refs.append((source, node))
    # dedupe conservando orden
    seen, unique = set(), []
    for item in refs:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    return unique


def check(root: Path) -> dict:
    missing, checked = [], 0
    for source, ref in collect_refs(root):
        target = resolve(root, source, ref)
        if target is None:
            continue
        checked += 1
        # fetch()/rutas en JS y JSON se resuelven contra la URL de la
        # página (raíz del sitio), no contra la carpeta del script:
        # vale si existe relativo al origen o relativo a la raíz.
        root_target = root / normalize(ref).lstrip("/")
        if not (exists_in_artifact(root, target)
                or exists_in_artifact(root, root_target)):
            missing.append({
                "source": str(source.relative_to(root)),
                "reference": ref,
                "expected_in_artifact": str(
                    target.relative_to(root.resolve()))
                if str(target).startswith(str(root.resolve()))
                else str(target),
            })
    return {"artifact": str(root), "checked": checked,
            "missing": missing, "ok": not missing}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("artifact", help="directorio del artefacto (_site)")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.artifact)
    if not root.is_dir():
        print(f"ERROR: no existe el directorio {root}", file=sys.stderr)
        return 2
    result = check(root.resolve())
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    elif result["ok"]:
        print(f"OK: {result['checked']} referencias runtime, "
              f"todas existen en {root}")
    else:
        print(f"FALLO: {len(result['missing'])} referencias rotas "
              f"de {result['checked']} comprobadas en {root}:")
        for m in result["missing"]:
            print(f"  - {m['source']} -> {m['reference']} "
                  f"(falta {m['expected_in_artifact']})")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
