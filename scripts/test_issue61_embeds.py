#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
SCRIPT = ROOT / "scripts" / "social-embeds.js"
MANIFEST = ROOT / "content" / "catalog.manifest.json"

failures: list[str] = []

if not INDEX.exists():
    failures.append("falta index.html")
if not SCRIPT.exists():
    failures.append("falta scripts/social-embeds.js")

if INDEX.exists():
    html = INDEX.read_text(encoding="utf-8")
    for marker in (
        'id="showcase-detail-embed"',
        'id="showcase-detail-fallback"',
        'id="showcase-detail-media"',
        'src="logo.svg"',
        'data-social-embed',
    ):
        if marker not in html:
            failures.append(f"index.html falta marcador Issue61: {marker}")

if SCRIPT.exists():
    js = SCRIPT.read_text(encoding="utf-8")
    for marker in (
        "youtube-nocookie.com",
        "instagram.com",
        "tiktok.com",
        "player/v1",
        "linkedin.com",
        "loading = 'lazy'",
        "sandbox",
        "'_blank'",
        "noopener",
        "noreferrer",
        "provider",
        "dataset.state",
        "onload",
        "onerror",
    ):
        if marker not in js:
            failures.append(f"social-embeds.js falta marcador: {marker}")
    for forbidden in ("api_secret", "access_token", "scraping", "scraper"):
        if forbidden.lower() in js.lower():
            failures.append(f"social-embeds.js contiene mecanismo prohibido: {forbidden}")
    mismatch_guard = "if (providerFromUrl(url) !== provider) {\n      clearEmbed(host, fallback);"
    if mismatch_guard not in js:
        failures.append("social-embeds.js debe rechazar mismatch de proveedor sin crear fallback")

    for forbidden in ("/embed/v2/", "instagram.com/p/${encodeURIComponent(match[1])}/embed/"):
        if forbidden in js:
            failures.append(f"social-embeds.js usa integración no oficial/no vigente: {forbidden}")

    if "new URL(url, window.location.origin)" not in js:
        failures.append("social-embeds.js debe normalizar URLs antes de validar hosts")

if MANIFEST.exists():
    try:
        catalog = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"catalog JSON inválido: {exc}")
        catalog = {}

    for item in catalog.get("items", []):
        if not isinstance(item, dict):
            continue
        embed = item.get("embed")
        if embed is not None:
            if not isinstance(embed, dict):
                failures.append(f"item {item.get('id','?')} embed debe ser un objeto")
                continue
            provider = embed.get("provider")
            url = embed.get("url")
            if provider not in ("youtube", "instagram", "tiktok", "linkedin", None):
                failures.append(f"item {item.get('id','?')} provider de embed no permitido")
            if url is not None and not isinstance(url, str):
                failures.append(f"item {item.get('id','?')} embed.url debe ser texto")

if failures:
    for failure in failures:
        print(f"FALLO: {failure}")
    raise SystemExit(1)

print("ISSUE61_OK")
