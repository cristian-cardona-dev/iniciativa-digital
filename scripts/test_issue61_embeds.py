#!/usr/bin/env python3
"""Regresión de la retirada de embeds del showcase (Issues #61/#82).

Sin catálogo real aprobado ni derechos/consentimiento verificables, no se
publica runtime de embeds ni se declaran URLs de terceros en el catálogo.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
EMBEDS_JS = ROOT / "scripts" / "social-embeds.js"
MANIFEST = ROOT / "content" / "catalog.manifest.json"

ALLOWED_PROVIDERS = frozenset({"youtube", "instagram", "tiktok", "linkedin", None})

failures: list[str] = []

if not INDEX.exists():
    failures.append("falta index.html")
if EMBEDS_JS.exists():
    failures.append("scripts/social-embeds.js debe estar retirado (Issue #82)")

if INDEX.exists():
    html = INDEX.read_text(encoding="utf-8")
    for marker in (
        "youtube-nocookie.com/embed/",
        "instagram.com/p/",
        "tiktok.com/embed/",
        "linkedin.com/embed/",
        "social-embeds.js",
    ):
        if marker in html:
            failures.append(f"index.html reintroduce embed retirado: {marker}")

if MANIFEST.exists():
    try:
        catalog = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"catalog JSON inválido: {exc}")
    else:
        for item in catalog.get("items", []):
            if not isinstance(item, dict):
                continue
            embed = item.get("embed")
            if embed is not None:
                if not isinstance(embed, dict):
                    failures.append(f"item {item.get('id', '?')} embed debe ser un objeto")
                    continue
                provider = embed.get("provider")
                url = embed.get("url")
                if provider not in ALLOWED_PROVIDERS:
                    failures.append(f"item {item.get('id', '?')} provider de embed no permitido")
                if url is not None and not isinstance(url, str):
                    failures.append(f"item {item.get('id', '?')} embed.url debe ser texto")
                if item.get("showcaseApproved") is True or item.get("socialApproved") is True:
                    failures.append(
                        f"item {item.get('id', '?')} declarado aprobado con embed sin derechos verificables"
                    )

if failures:
    for failure in failures:
        print(f"FALLO: {failure}")
    raise SystemExit(1)

print("ISSUE61_OK")
