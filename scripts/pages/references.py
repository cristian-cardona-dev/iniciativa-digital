#!/usr/bin/env python3
"""Resolución de referencias locales del artefacto de Pages."""

from __future__ import annotations

import re
from pathlib import Path

from .allowlist import KNOWN_EXTENSIONS

REF_ATTR_RE = re.compile(r"""(?is)\b(?:src|href|poster)\s*=\s*["']([^"']*)["']""")
SRCSET_ATTR_RE = re.compile(r"""(?is)\bsrcset\s*=\s*["']([^"']*)["']""")
CSS_URL_RE = re.compile(r"""(?is)url\(\s*["']?([^"')]+)["']?\s*\)""")
INLINE_SCRIPT_RE = re.compile(r"(?is)<script\b[^>]*>(.*?)</script>")
JS_STRING_RE = re.compile(r"""(?:"([^\n"]*)"|'([^\n']*)'|`([^`\n]*)`)""")


def _local_ref_values(text: str) -> list[str]:
    """Referencias locales candidatas en el texto de un fichero."""
    values: list[str] = []
    values.extend(REF_ATTR_RE.findall(text))
    for srcset in SRCSET_ATTR_RE.findall(text):
        for candidate in srcset.split(","):
            parts = candidate.strip().split()
            if parts:
                values.append(parts[0])
    values.extend(CSS_URL_RE.findall(text))
    for script in INLINE_SCRIPT_RE.findall(text):
        for match in JS_STRING_RE.finditer(script):
            values.append(next(group for group in match.groups() if group is not None))
    return values


def _js_string_values(text: str) -> list[str]:
    return [
        next(group for group in match.groups() if group is not None)
        for match in JS_STRING_RE.finditer(text)
    ]


def _iter_local_refs(values):
    for raw in values:
        value = raw.strip()
        if not value:
            continue
        if value.startswith(("#", "mailto:", "tel:", "sms:", "data:", "javascript:", "//")):
            continue
        if "://" in value:
            continue
        value = value.split("#", 1)[0].split("?", 1)[0]
        if not value:
            continue
        name = value.rsplit("/", 1)[-1]
        extension = name.rsplit(".", 1)[1].lower() if "." in name else ""
        if extension not in KNOWN_EXTENSIONS:
            continue
        yield value


def check_local_references(out: Path) -> list[str]:
    """Toda referencia local del artefacto debe resolverse a un fichero.

    - HTML/SVG: atributos src/href/poster/srcset y url() del CSS.
    - HTML: literales de cadena de los scripts inline (base: el directorio
      del propio HTML, que es la base del documento).
    - JS: literales de cadena con extensión conocida, resueltos contra la
      raíz del artefacto (los scripts se cargan desde páginas raíz).
    """
    problems: list[str] = []
    out = Path(out)
    root_resolved = out.resolve()

    def check(base: Path, ref: str, rel: str) -> None:
        target = base / ref
        try:
            resolved = target.resolve()
        except OSError:
            problems.append(f"{rel}: referencia local inválida: {ref}")
            return
        if resolved != root_resolved and root_resolved not in resolved.parents:
            problems.append(f"{rel}: referencia local fuera del artefacto: {ref}")
            return
        if not resolved.is_file():
            problems.append(f"{rel}: referencia local ausente en el artefacto: {ref}")

    for path in sorted(out.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix not in (".html", ".htm", ".svg", ".css", ".js", ".mjs"):
            continue
        rel = path.relative_to(out).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if suffix in (".html", ".htm", ".svg"):
            for ref in _iter_local_refs(_local_ref_values(text)):
                check(path.parent, ref, rel)
        elif suffix == ".css":
            for ref in _iter_local_refs(CSS_URL_RE.findall(text)):
                check(path.parent, ref, rel)
        elif suffix in (".js", ".mjs"):
            # Los scripts se ejecutan en el contexto del documento raíz.
            for ref in _iter_local_refs(_js_string_values(text)):
                check(out, ref, rel)
    return problems
