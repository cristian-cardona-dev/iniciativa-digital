#!/usr/bin/env python3
"""Verificaciones de la portada pública (marca, contenido, calidad y AA)."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX = ROOT / "index.html"
PRIVACY = ROOT / "privacy.html"
PRIVACY_REDIRECT = ROOT / "privacidad.html"

SOCIALS = (
    "https://www.instagram.com/geos.digital/",
    "https://www.tiktok.com/@geosdigital",
    "https://www.facebook.com/1458244724041417",
)
REEL_URL = "https://www.instagram.com/geos.digital/reel/DhPlALoA6ol/"
DEMO_URL = "https://cristian-cardona-dev.github.io/marea-bistro-demo/"
BARBER_DEMO_URL = "https://cristian-cardona-dev.github.io/barberia-demo/"
SENSACIONES_URL = "https://sensaciones-kids.pages.dev"
BRASA_DEMO_URL = "https://digitalsupportgeos-droid.github.io/brasa-burger-demo/"
CANONICAL = "https://cristian-cardona-dev.github.io/iniciativa-digital/"


def _html() -> str:
    return INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""


def check_brand(failures: list[str]) -> None:
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = _html()
    if "GEOS Digital" not in html:
        failures.append("la web no menciona la marca publica 'GEOS Digital'")
    for bad in ("GEOS Iniciativas Digitales", "SocialOps Studio"):
        if bad in html:
            failures.append(f"la web menciona la marca antigua: {bad}")


def check_examples(failures: list[str]) -> None:
    html = _html()
    for bad in ("hola@ejemplo.com", "iniciativa.example"):
        if bad in html:
            failures.append(f"la web contiene un dato de ejemplo: {bad}")


def check_metadata(failures: list[str]) -> None:
    html = _html()
    for meta in (
        "<title>",
        'name="description"',
        'name="robots"',
        "og:title",
        "og:description",
        "og:image",
        "og:url",
        "twitter:card",
        f'rel="canonical" href="{CANONICAL}"',
        'lang="es"',
    ):
        if meta not in html:
            failures.append(f"falta el metadato {meta} en index.html")


def check_tracking(failures: list[str]) -> None:
    html = _html()
    if re.search(r"<script[^>]+src=", html):
        failures.append("index.html carga un script externo")
    for bad in ("google-analytics", "googletagmanager", "facebook.net/en_US/fbevents"):
        if bad in html:
            failures.append(f"index.html contiene tracking externo: {bad}")


def check_privacy(failures: list[str]) -> None:
    if not PRIVACY.exists():
        failures.append("falta privacy.html")
        return
    text = PRIVACY.read_text(encoding="utf-8")
    for marker in (
        "digital.support.geos@gmail.com",
        "user.info.basic",
        "video.upload",
        "video.publish",
        "data-deletion.html",
    ):
        if marker not in text:
            failures.append(f"privacy.html no menciona {marker}")
    if "[pendiente de definir]" in text or "BORRADOR" in text:
        failures.append("privacy.html sigue marcada como borrador con placeholders")
    if not PRIVACY_REDIRECT.exists():
        failures.append("falta privacidad.html (redireccion a privacy.html)")
    elif "privacy.html" not in PRIVACY_REDIRECT.read_text(encoding="utf-8"):
        failures.append("privacidad.html no redirige a privacy.html")
    for page in ("socialops-tiktok.html", "terms.html", "data-deletion.html"):
        if not (ROOT / page).exists():
            failures.append(f"falta {page}")
    html = _html()
    for page in ("socialops-tiktok.html", "terms.html", "privacy.html", "data-deletion.html"):
        if f'href="{page}"' not in html:
            failures.append(f"index.html no enlaza {page} en el pie")


def check_hero(failures: list[str]) -> None:
    html = _html()
    for marker in (
        "Agencia de gestión de contenido",
        "Vídeos, imágenes, webs",
        "y automatizaciones.",
        "Torrevieja",
        "Idea",
        "Producción",
        "Tu revisión",
        "Publicación",
        "¿Qué necesita tu negocio esta semana?",
    ):
        if marker not in html:
            failures.append(f"hero: falta el texto aprobado: {marker}")
    # Checklist: gancho visual interactivo, sin formulario ni envio.
    if html.count('type="checkbox"') < 4:
        failures.append("hero: la checklist debe tener 4 casillas de servicios")
    if "<form" in html:
        failures.append("hero: la checklist es solo gancho visual; no debe haber formulario")
    # Sin carrusel en el hero (decision expresa de Grethel).
    hero = html.split('id="ejemplos"')[0]
    for bad in ("carousel", "data-carousel", "hero-carousel", "slide-track"):
        if bad in hero.lower():
            failures.append(f"hero: no debe haber carrusel en el hero ({bad})")


def check_cards(failures: list[str]) -> None:
    html = _html()
    if html.count('class="card"') != 4:
        failures.append(f"debe haber exactamente 4 tarjetas de servicio (hay {html.count(chr(34)+'card'+chr(34))})")
    # Misma altura uniforme: grid estirado y tarjetas a altura completa.
    for marker in ("align-items: stretch", ".card-wrap { height: 100%"):
        if marker not in html:
            failures.append(f"tarjetas: falta la regla de altura uniforme: {marker}")
    for marker in (
        "Reels y vídeos cortos",
        "624",
        "11.085",
        "Posts y carruseles",
        "Respuestas y procesos",
        "Webs para captar clientes",
        "Borrador listo · pendiente de tu OK",
        "Marea Bistro",
        "DEMO",
        REEL_URL,
        DEMO_URL,
        'src="reel-dulcero.svg"',
        'src="marea-paella.svg"',
        'src="marea-bistro-demo.svg"',
        "Demos para",
        "Sal &amp; Navaja",
        "Barbería",
        BARBER_DEMO_URL,
        'src="sal-navaja-demo.svg"',
        BRASA_DEMO_URL,
        'src="brasa-burger-demo.svg"',
    ):
        if marker not in html:
            failures.append(f"tarjetas: falta el contenido aprobado: {marker}")
    # Miniatura HD del reel: dimensiones declaradas de alta resolucion.
    if 'width="1152" height="2096"' not in html:
        failures.append("tarjetas: la miniatura del reel debe declarar dimensiones HD 1152x2096")
    for asset in ("reel-dulcero.svg", "marea-paella.svg", "marea-bistro-demo.svg", "sal-navaja-demo.svg", "sensaciones-kids-catalogo.svg", "brasa-burger-demo.svg"):
        if not (ROOT / asset).exists():
            failures.append(f"tarjetas: falta el asset local {asset}")
    if html.count('class="demo-card') != 4:
        failures.append("demos: debe haber 4 tarjetas (Marea, Sal & Navaja, Sensaciones Kids y BRASA Burger Club)")
    if html.count('class="chip demo"') < 3:
        failures.append("demos: Marea, Sal & Navaja y BRASA deben llevar chip DEMO")
    if html.count('class="chip catalogo"') != 1:
        failures.append("demos: Sensaciones Kids debe llevar chip CATALOGO")
    # Marea es demo ficticia: nunca como cliente real.
    if "demo ficticia" not in html and "no es un cliente real" not in html:
        failures.append("tarjetas: Marea Bistro debe identificarse como demo ficticia")


def check_socials(failures: list[str]) -> None:
    html = _html()
    for url in SOCIALS:
        if html.count(url) < 3:
            failures.append(f"redes: {url} debe enlazarse en cabecera, Siguenos y pie")
    for bad in ("youtube.com/@", "linkedin.com/company", "wa.me/", "api.whatsapp.com"):
        if bad in html:
            failures.append(f"redes: no inventar redes no verificadas ({bad})")
    if 'id="siguenos"' not in html:
        failures.append("redes: falta la seccion Siguenos")


def check_ai_readable(failures: list[str]) -> None:
    html = _html()
    for marker in ('id="que-es-geos-digital"', 'id="preguntas-frecuentes"', "Qué es GEOS Digital", "Preguntas frecuentes"):
        if marker not in html:
            failures.append(f"IA: falta la seccion visible: {marker}")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    if not blocks:
        failures.append("IA: falta el bloque JSON-LD")
    types: set[str] = set()
    same_as: list[str] = []
    for block in blocks:
        try:
            data = json.loads(block)
        except json.JSONDecodeError as exc:
            failures.append(f"IA: JSON-LD invalido: {exc}")
            continue
        nodes = data.get("@graph", [data]) if isinstance(data, dict) else []
        for node in nodes:
            if isinstance(node, dict):
                if node.get("@type"):
                    types.add(str(node["@type"]))
                if isinstance(node.get("sameAs"), list):
                    same_as.extend(str(u) for u in node["sameAs"])
    for required in ("ProfessionalService", "ItemList", "VideoObject", "FAQPage"):
        if required not in types:
            failures.append(f"IA: JSON-LD sin tipo requerido: {required}")
    for url in SOCIALS:
        if url not in same_as:
            failures.append(f"IA: JSON-LD sameAs sin la red verificada {url}")
    llms = ROOT / "llms.txt"
    if not llms.exists():
        failures.append("IA: falta llms.txt")
    else:
        text = llms.read_text(encoding="utf-8")
        for marker in ("GEOS Digital", "Torrevieja", REEL_URL, DEMO_URL, BARBER_DEMO_URL, "Sal & Navaja", SENSACIONES_URL, "Sensaciones Kids", BRASA_DEMO_URL, "BRASA Burger Club"):
            if marker not in text:
                failures.append(f"IA: llms.txt no menciona: {marker}")
    robots = ROOT / "robots.txt"
    if not robots.exists():
        failures.append("IA: falta robots.txt")
    else:
        text = robots.read_text(encoding="utf-8")
        for agent in ("GPTBot", "ClaudeBot", "PerplexityBot"):
            if agent not in text:
                failures.append(f"IA: robots.txt no contempla el rastreador {agent}")


def check_no_invented_claims(failures: list[str]) -> None:
    html = _html().lower()
    for bad in ("clientes satisfechos", "garantizamos", "resultados garantizados", "testimonio"):
        if bad in html:
            failures.append(f"claims: posible afirmacion no sustentada: {bad}")


def check_quality(failures: list[str]) -> None:
    html = _html()
    if len(re.findall(r"<h1[\s>]", html)) != 1:
        failures.append("calidad: debe haber exactamente un h1")
    levels = [int(n) for n in re.findall(r"<h([1-6])[\s>]", html)]
    for prev, cur in zip(levels, levels[1:]):
        if cur > prev + 1:
            failures.append(f"calidad: salto de jerarquia de encabezados h{prev} -> h{cur}")
            break
    for landmark in ("<header", "<main", "<footer", "<nav"):
        if landmark not in html:
            failures.append(f"calidad: falta el landmark {landmark}")
    ids = set(re.findall(r'id="([^"]+)"', html))
    for anchor in re.findall(r'href="#([^"]+)"', html):
        if anchor not in ids:
            failures.append(f"calidad: ancla interna sin destino: #{anchor}")
    for img in re.findall(r"<img\b[^>]*>", html):
        if 'alt="' not in img:
            failures.append(f"calidad: imagen sin texto alternativo: {img[:80]}")
    if "prefers-reduced-motion" not in html:
        failures.append("calidad: falta el respeto a prefers-reduced-motion")
    if "@media" not in html:
        failures.append("calidad: falta CSS responsive (@media)")


def _relative_luminance(hex_color: str) -> float:
    raw = hex_color.lstrip("#")
    parts = [int(raw[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    parts = [p / 12.92 if p <= 0.03928 else ((p + 0.055) / 1.055) ** 2.4 for p in parts]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def _contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = sorted((_relative_luminance(fg), _relative_luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def check_contrast(failures: list[str]) -> None:
    html = _html()
    tokens = dict(re.findall(r"(--[a-z-]+):\s*(#[0-9a-fA-F]{6})\s*;", html))
    pairs = (("--ink", "--cream"), ("--ink-soft", "--cream"), ("--violet", "--cream"))
    for fg, bg in pairs:
        if fg not in tokens or bg not in tokens:
            failures.append(f"contraste: faltan tokens {fg}/{bg}")
            continue
        ratio = _contrast_ratio(tokens[fg], tokens[bg])
        minimum = 3.0 if fg == "--violet" else 4.5
        if ratio < minimum:
            failures.append(f"contraste: {fg} sobre {bg} es {ratio:.2f}:1 (< {minimum}:1)")
