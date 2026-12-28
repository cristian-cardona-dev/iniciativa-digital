#!/usr/bin/env python3
"""Verifica la web publica antes de cada commit.

Reescrito el 2026-12-26 para la nueva portada de GEOS Digital aprobada por
Grethel (PR #79), que sustituye a la portada anterior. Conserva las
protecciones genericas del verificador anterior (marca, sin datos de
ejemplo, metadatos, sin scripts externos/tracking, privacidad en borrador,
contraste WCAG computado, landmarks y jerarquia de encabezados, anclas
internas, textos alternativos) y los checks de catalogo editorial (#59),
control editorial (#63), gobernanza (#69), artefacto Pages (#75) y
publicacion Pages. Los checks acoplados a secciones retiradas de la
portada anterior (pilares, SocialOps, showcase, formulario de contacto,
paleta oscura) se sustituyen por checks equivalentes de la nueva portada:

  1. Hero: antetitulo de agencia, titular con los 4 servicios, proceso
     Idea/Produccion/Revision/Publicacion, checklist solo como gancho
     visual (sin formulario ni envio) y SIN carrusel en el hero.
  2. Cuatro tarjetas de servicio a la misma altura uniforme (grid con
     align-items:stretch y altura 100%), con ejemplos propios: reel del
     dulcero con miniatura HD enlazada a Instagram, imagen de Marea,
     chat de automatizaciones con borrador pendiente de OK y web demo
     Marea Bistro etiquetada DEMO (demo ficticia, no cliente real).
     Seccion "Demos para negocios locales" con 2 demos ficticias
     enlazadas y etiquetadas DEMO: Marea Bistro (restaurante) y
     Sal & Navaja (barberia en Torrevieja), mas la tarjeta del
     catalogo de Sensaciones Kids (chip CATALOGO, sin etiqueta DEMO),
     tambien en llms.txt.
  3. Redes sociales verificadas (Instagram, TikTok, Facebook) en
     cabecera, seccion Siguenos y pie; sin YouTube, LinkedIn ni WhatsApp
     (no constan en la bio actual; no inventar redes).
  4. Legibilidad por IA: HTML semantico, meta/OG/Twitter, canonical,
     JSON-LD valido (ProfessionalService con sameAs, catalogo de
     servicios, VideoObject, FAQPage), secciones visibles "Que es GEOS
     Digital" y "Preguntas frecuentes", llms.txt y robots.txt presentes
     permitiendo rastreadores de IA.
  5. Sin clientes, cifras, precios ni resultados inventados.
  6. Parallax/animaciones con respeto a prefers-reduced-motion y
     responsive en movil.

Salida: OK o lista de fallos, codigo 1.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
PRIVACY = ROOT / "privacidad.html"

SOCIALS = (
    "https://www.instagram.com/geos.digital/",
    "https://www.tiktok.com/@geosdigital",
    "https://www.facebook.com/1458244724041417",
)
REEL_URL = "https://www.instagram.com/geos.digital/reel/DhPlALoA6ol/"
DEMO_URL = "https://cristian-cardona-dev.github.io/marea-bistro-demo/"
BARBER_DEMO_URL = "https://cristian-cardona-dev.github.io/barberia-demo/"
SENSACIONES_URL = "https://sensaciones-kids.pages.dev"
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
        failures.append("falta privacidad.html")
        return
    text = PRIVACY.read_text(encoding="utf-8")
    if 'name="robots" content="noindex' not in text:
        failures.append("privacidad.html no tiene noindex mientras sea borrador")
    if "BORRADOR" not in text:
        failures.append("privacidad.html no marca el aviso como BORRADOR")
    if "[pendiente de definir]" not in text:
        failures.append("privacidad.html debe conservar los placeholders legales sin inventar datos")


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
    ):
        if marker not in html:
            failures.append(f"tarjetas: falta el contenido aprobado: {marker}")
    # Miniatura HD del reel: dimensiones declaradas de alta resolucion.
    if 'width="1152" height="2096"' not in html:
        failures.append("tarjetas: la miniatura del reel debe declarar dimensiones HD 1152x2096")
    for asset in ("reel-dulcero.svg", "marea-paella.svg", "marea-bistro-demo.svg", "sal-navaja-demo.svg", "sensaciones-kids-catalogo.svg"):
        if not (ROOT / asset).exists():
            failures.append(f"tarjetas: falta el asset local {asset}")
    if html.count('class="demo-card') != 3:
        failures.append("demos: debe haber 3 tarjetas (Marea, Sal & Navaja y Sensaciones Kids)")
    if html.count('class="chip demo"') < 2:
        failures.append("demos: Marea y Sal & Navaja deben llevar chip DEMO")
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
        for marker in ("GEOS Digital", "Torrevieja", REEL_URL, DEMO_URL, BARBER_DEMO_URL, "Sal & Navaja", SENSACIONES_URL, "Sensaciones Kids"):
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



def check_issue59_catalog(failures: list[str]) -> None:
    """Aceptacion del Issue #59: fuente de verdad editorial y manifiesto validado."""
    content = ROOT / "content"
    manifest = content / "catalog.manifest.json"
    schema = content / "catalog.schema.json"
    examples = content / "catalog.examples.json"

    for path in (manifest, schema, examples):
        if not path.exists():
            failures.append(f"falta {path.relative_to(ROOT).as_posix()} (Issue #59)")

    if failures:
        return

    try:
        catalog = json.loads(manifest.read_text(encoding="utf-8"))
        json.loads(schema.read_text(encoding="utf-8"))
        example_data = json.loads(examples.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        failures.append(f"catalogo/editorial JSON invalido (Issue #59): {exc}")
        return

    if catalog.get("metadata", {}).get("issue") != 59:
        failures.append("catalog.manifest.json debe identificar metadata.issue=59")
    if catalog.get("metadata", {}).get("synthetic") is not True:
        failures.append("catalog.manifest.json debe marcar los datos como sintéticos")

    states = {"draft", "in_review", "approved", "rejected", "withdrawn"}
    if set(catalog.get("states", [])) != states:
        failures.append("catalog.manifest.json debe declarar exactamente los cinco estados editoriales")

    items = catalog.get("items", [])
    assets = catalog.get("assets", [])
    versions = catalog.get("versions", [])
    campaigns = catalog.get("campaigns", [])

    item_ids = {item.get("id") for item in items if isinstance(item, dict)}
    asset_ids = {asset.get("id") for asset in assets if isinstance(asset, dict)}
    version_ids = {version.get("id") for version in versions if isinstance(version, dict)}
    campaign_ids = {campaign.get("id") for campaign in campaigns if isinstance(campaign, dict)}

    if len(item_ids) != len(items):
        failures.append("catalog.manifest.json contiene IDs de items duplicados")
    if len(asset_ids) != len(assets):
        failures.append("catalog.manifest.json contiene IDs de assets duplicados")
    if len(version_ids) != len(versions):
        failures.append("catalog.manifest.json contiene IDs de versions duplicados")

    required_item_fields = (
        "id", "title", "type", "categories", "formats", "platforms",
        "audience", "origin", "state", "published", "demo", "concept",
        "in_production", "showcaseApproved", "socialApproved",
    )
    for item in items:
        item_id = item.get("id", "?")
        missing = [field for field in required_item_fields if field not in item]
        if missing:
            failures.append(f"item {item_id} falta: {', '.join(missing)}")
        for bool_field in ("published", "demo", "concept", "in_production", "showcaseApproved", "socialApproved"):
            if not isinstance(item.get(bool_field), bool):
                failures.append(f"item {item_id}.{bool_field} debe ser boolean")
        if item.get("origin") not in ("site", "external"):
            failures.append(f"item {item_id}.origin debe ser site/external")
        if item.get("state") not in states:
            failures.append(f"item {item_id}.state debe pertenecer a states")
        for ref_key, ref_ids, ref_set in (
            ("assets", item.get("assets", []), asset_ids),
            ("versions", item.get("versions", []), version_ids),
            ("campaigns", item.get("campaigns", []), campaign_ids),
        ):
            if not isinstance(ref_ids, list):
                failures.append(f"item {item_id}.{ref_key} debe ser una lista")
            else:
                for ref_id in ref_ids:
                    if ref_id not in ref_set:
                        failures.append(f"item {item_id}.{ref_key} referencia inexistente: {ref_id}")

    for asset in assets:
        asset_id = asset.get("id", "?")
        if asset.get("item") not in item_ids:
            failures.append(f"asset {asset_id} referencia item inexistente")
        for section in ("rights", "consent", "accessibility"):
            if not isinstance(asset.get(section), dict):
                failures.append(f"asset {asset_id} falta {section}")
        if "path" not in asset and "url" not in asset:
            failures.append(f"asset {asset_id} falta path/url")
        if "path" in asset and not (ROOT / str(asset["path"])).exists():
            failures.append(f"asset {asset_id} path inexistente: {asset['path']}")

    for version in versions:
        version_id = version.get("id", "?")
        if version.get("item") not in item_ids:
            failures.append(f"version {version_id} referencia item inexistente")
        if version.get("asset") not in asset_ids:
            failures.append(f"version {version_id} referencia asset inexistente")
        if not isinstance(version.get("version_number"), int) or version["version_number"] < 1:
            failures.append(f"version {version_id} tiene version_number invalido")

    for key in ("published", "demo", "concept", "in_production"):
        values = example_data.get(key)
        if not isinstance(values, list):
            failures.append(f"catalog.examples.json.{key} debe ser una lista")
        else:
            for item_id in values:
                if item_id not in item_ids:
                    failures.append(f"catalog.examples.json.{key} referencia item inexistente: {item_id}")


def check_issue63_editorial_control(failures: list[str]) -> None:
    """Aceptacion del Issue #63: control editorial, autorizaciones y retirada local."""
    html_path = ROOT / "editorial-control.html"
    js_path = ROOT / "scripts" / "editorial-control.js"
    manifest = ROOT / "content" / "catalog.manifest.json"

    if not html_path.exists():
        failures.append("falta editorial-control.html (Issue #63)")
    if not js_path.exists():
        failures.append("falta scripts/editorial-control.js (Issue #63)")
    if not manifest.exists():
        failures.append("falta content/catalog.manifest.json (Issue #63)")

    if html_path.exists():
        html = html_path.read_text(encoding="utf-8")
        # Issue #69: doctype y aviso DEMO LOCAL
        if not html.startswith("<!doctype html>"):
            failures.append("Check #69: editorial-control.html no comienza con '<!doctype html>'")
        if "DEMO LOCAL — no autoriza publicación ni cambia el sitio público" not in html:
            failures.append("Check #69: editorial-control.html no contiene el aviso DEMO LOCAL")
        if "Owner ficticio" in html:
            failures.append("Check #69: editorial-control.html contiene 'Owner ficticio' (prohibido)")
        # Existing markers
        for marker in (
            'id="editorial-control"',
            'id="editorial-items"',
            'id="state-select"',
            'id="reason"',
            'showcaseApproved',
            'socialApproved',
            'withdraw',
            'hash',
        ):
            if marker not in html:
                failures.append(f"editorial-control.html falta marcador: {marker}")

    if js_path.exists():
        js = js_path.read_text(encoding="utf-8")
        # Issue #69: restricciones de js
        if "innerHTML" in js:
            failures.append("Check #69: editorial-control.js contiene 'innerHTML' (prohibido)")
        if "Owner ficticio" in js:
            failures.append("Check #69: editorial-control.js contiene 'Owner ficticio' (prohibido)")
        if "textContent" not in js and "createElement" not in js:
            failures.append("Check #69: editorial-control.js no contiene 'textContent' ni 'createElement' (requerido)")
        # Tokens must be present
        for token in ("showcaseApproved", "socialApproved", "withdrawn", "hash", "catalog.manifest.json"):
            if token not in js:
                failures.append(f"Check #69: editorial-control.js debe contener el token '{token}'")
        # Must not contain FNV constants
        if "2166136261" in js:
            failures.append("Check #69: editorial-control.js contiene la constante FNV 2166136261 (prohibida)")
        if "16777619" in js:
            failures.append("Check #69: editorial-control.js contiene la constante FNV 16777619 (prohibida)")
        if ".slice(0, 32)" in js:
            failures.append("Check #69: editorial-control.js contiene '.slice(0, 32)' (prohibido)")

        # Existing markers
        for marker in (
            "catalog.manifest.json",
            "showcaseApproved",
            "socialApproved",
            "withdrawn",
            "hash",
            "localStorage",
        ):
            if marker not in js:
                failures.append(f"editorial-control.js falta marcador: {marker}")


def check_issue69_governance(failures: list[str]) -> None:
    """Checks #A, #D, #E, #F de la Issue #69."""
    # Check A: index.html must not contain 'editorial-control.html' or 'Control editorial'
    html_idx = ROOT / "index.html"
    if html_idx.exists():
        html = html_idx.read_text(encoding="utf-8")
        if "editorial-control.html" in html:
            failures.append("Check A: index.html contiene 'editorial-control.html' (debe ausentarse)")
        if "Control editorial" in html:
            failures.append("Check A: index.html contiene 'Control editorial' (debe ausentarse)")

    # Check D: .github/workflows/pages.yml must call the reusable gate
    # (ci-gate.yml) and deploy only after it, using the gate-built artifact
    # into 'path: _site'; 'path: .' is forbidden. The gate runs the build,
    # artifact_checker, tests, browser QA and Lighthouse.
    pages_wf = ROOT / ".github" / "workflows" / "pages.yml"
    gate_wf = ROOT / ".github" / "workflows" / "ci-gate.yml"
    if pages_wf.exists():
        pw = pages_wf.read_text(encoding="utf-8")
        for marker in (
            "uses: ./.github/workflows/ci-gate.yml",
            "needs: gate",
            "name: ${{ needs.gate.outputs.artifact_name }}",
            "path: _site",
        ):
            if marker not in pw:
                failures.append(f"Check D: .github/workflows/pages.yml no contiene '{marker}'")
        if re.search(r"(?m)^\s*path:\s*\./?\s*$", pw):
            failures.append("Check D: .github/workflows/pages.yml contiene 'path: .' (prohibido)")
    else:
        failures.append("Check D: falta .github/workflows/pages.yml")
    if gate_wf.exists():
        gate = gate_wf.read_text(encoding="utf-8")
        for marker in (
            "workflow_call:",
            "python3 scripts/build_pages.py",
            "python3 scripts/artifact_checker.py _site",
            "npm run check",
            "scripts/qa/browser_qa.mjs",
            "lhci autorun",
            "path: _site",
        ):
            if marker not in gate:
                failures.append(f"Check D: .github/workflows/ci-gate.yml no contiene '{marker}'")
        if re.search(r"(?m)^\s*path:\s*\./?\s*$", gate):
            failures.append("Check D: .github/workflows/ci-gate.yml contiene 'path: .' (prohibido)")
    else:
        failures.append("Check D: falta .github/workflows/ci-gate.yml")

    # Check E: scripts/build_pages.py ALLOWLIST
    build_py = ROOT / "scripts" / "build_pages.py"
    if build_py.exists():
        bp = build_py.read_text(encoding="utf-8")
        # Extract ALLOWLIST items from the ALLOWLIST tuple specifically
        allowlist_match = re.search(r"ALLOWLIST\s*=\s*\((.*?)\)", bp, re.DOTALL)
        if not allowlist_match:
            failures.append("Check E: no se pudo encontrar ALLOWLIST en scripts/build_pages.py")
        else:
            allowlist_items = re.findall(r'"([^"]*)"', allowlist_match.group(1))
            # Forbidden paths must not be in ALLOWLIST
            forbidden_exact = {
                "editorial-control.html",
                "editorial-control.js",
                "README.md",
                "package.json",
            }
            for item in allowlist_items:
                if (
                    item in forbidden_exact
                    or item.endswith(".md")
                    or item.startswith("captura-")
                    or item.startswith(("scripts/", "content/", ".github/"))
                ):
                    failures.append(f"Check E: path prohibido '{item}' debe estar fuera de ALLOWLIST")
            # Check that ALLOWLIST items exist
            for item in allowlist_items:
                if not (ROOT / item).is_file():
                    failures.append(f"Check E: elemento ALLOWLIST '{item}' no existe en el repositorio")
            # Verify by running the module: output dir files must equal ALLOWLIST set exactly
            import subprocess
            import tempfile
            with tempfile.TemporaryDirectory() as tmpdir:
                result = subprocess.run(
                    [sys.executable, str(build_py), "--root", str(ROOT), "--out", tmpdir],
                    capture_output=True, text=True, cwd=str(ROOT),
                )
                if result.returncode != 0:
                    failures.append(f"Check E: build_pages.py fallo al ejecutarse: {result.stderr}")
                else:
                    output_files = {p.name for p in Path(tmpdir).glob("*") if p.is_file()}
                    if output_files != set(allowlist_items):
                        failures.append(
                            f"Check E: set de archivos en output ({sorted(output_files)}) "
                            f"no coincide con ALLOWLIST ({sorted(set(allowlist_items))})"
                        )
    else:
        failures.append("Check E: falta scripts/build_pages.py")

    # Check F: Catalog negative invariant
    manifest_path = ROOT / "content" / "catalog.manifest.json"
    if not manifest_path.exists():
        failures.append("Check F: falta content/catalog.manifest.json")
    else:
        import copy
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        items = manifest.get("items", [])

        def published_needs_effective_approval(item: dict) -> bool:
            """True si el item está publicado pero no cumple el invariant:
            state == 'approved' y al menos una de showcaseApproved/socialApproved."""
            if item.get("published") is not True:
                return False
            if item.get("state") != "approved":
                return True
            if not item.get("showcaseApproved", False) and not item.get("socialApproved", False):
                return True
            return False

        # La manifest real debe cumplir el invariant
        for item in items:
            if published_needs_effective_approval(item):
                failures.append(
                    f"Check F: item '{item.get('id', '?')}' publicada=True pero sin aprobaciones efectivas"
                )

        # Prueba negativa: deep-copy, fijar published=True sin aprobaciones
        mutated = copy.deepcopy(manifest)
        target = None
        for item in mutated["items"]:
            if not item.get("published"):
                item["published"] = True
                target = item
                break
        if target is None:
            failures.append("Check F: no se pudo crear una mutación de prueba")
        elif not published_needs_effective_approval(target):
            failures.append("Check F: la función no detecta la mutación (published=True sin aprobaciones efectivas)")


def check_issue74_pages_artifact(failures: list[str]) -> None:
    """Issue #74: el artefacto de Pages debe construirse autocontenido.

    Ejecuta el test independiente que valida rutas anidadas, dependencias
    locales, la proyeccion publica sanitizada del catalogo y la ausencia
    de contenido interno en el artefacto.
    """
    test_py = ROOT / "scripts" / "test_issue74_pages_artifact.py"
    if not test_py.exists():
        failures.append("Check #74: falta scripts/test_issue74_pages_artifact.py")
        return
    import subprocess

    result = subprocess.run(
        [sys.executable, str(test_py)],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
        timeout=300,
    )
    if result.returncode != 0:
        output = (result.stdout + result.stderr).strip().replace("\n", " | ")
        failures.append(f"Check #74: test_issue74_pages_artifact.py fallo: {output[:700]}")


def check_issue75_artifact_checker(failures: list[str]) -> None:
    """Issue #75: el checker de artefacto queda cableado en la verificacion.

    Ejecuta los tests del checker (incluido el caso real de la galeria
    rota en Pages) y comprueba el artefacto construido con build_pages.py:
    toda dependencia runtime referenciada debe existir en el artefacto.
    """
    import subprocess
    import tempfile

    test_py = ROOT / "scripts" / "test_artifact_checker.py"
    checker_py = ROOT / "scripts" / "artifact_checker.py"
    build_py = ROOT / "scripts" / "build_pages.py"
    for required in (test_py, checker_py, build_py):
        if not required.exists():
            failures.append(f"Check #75: falta {required.relative_to(ROOT)}")
            return
    result = subprocess.run(
        [sys.executable, str(test_py)],
        capture_output=True, text=True, cwd=str(ROOT), timeout=300,
    )
    if result.returncode != 0:
        output = (result.stdout + result.stderr).strip().replace("\n", " | ")
        failures.append(f"Check #75: test_artifact_checker.py fallo: {output[:700]}")
        return
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "_site"
        build = subprocess.run(
            [sys.executable, str(build_py), "--out", str(out)],
            capture_output=True, text=True, cwd=str(ROOT), timeout=300,
        )
        if build.returncode != 0:
            output = (build.stdout + build.stderr).strip().replace("\n", " | ")
            failures.append(f"Check #75: build_pages.py fallo: {output[:700]}")
            return
        check = subprocess.run(
            [sys.executable, str(checker_py), str(out)],
            capture_output=True, text=True, cwd=str(ROOT), timeout=300,
        )
        if check.returncode != 0:
            output = (check.stdout + check.stderr).strip().replace("\n", " | ")
            failures.append(f"Check #75: artifact_checker fallo: {output[:700]}")


def check_pages_publication(failures: list[str]) -> None:
    """Pages must redeploy on every merge/push to main and remain manual."""
    workflow = (ROOT / ".github" / "workflows" / "pages.yml")
    if not workflow.exists():
        failures.append("FALLO: falta .github/workflows/pages.yml")
        return
    text = workflow.read_text(encoding="utf-8")
    if "push:" not in text:
        failures.append("FALLO: Pages no tiene trigger push a main")
    if "branches: [main]" not in text:
        failures.append("FALLO: el trigger push de Pages debe limitarse a main")
    if "workflow_dispatch:" not in text:
        failures.append("FALLO: Pages debe conservar el despliegue manual")

def main() -> int:
    failures: list[str] = []
    check_brand(failures)
    check_examples(failures)
    check_metadata(failures)
    check_tracking(failures)
    check_privacy(failures)
    check_hero(failures)
    check_cards(failures)
    check_socials(failures)
    check_ai_readable(failures)
    check_no_invented_claims(failures)
    check_quality(failures)
    check_contrast(failures)
    check_issue59_catalog(failures)
    check_issue63_editorial_control(failures)
    check_issue69_governance(failures)
    check_issue74_pages_artifact(failures)
    check_issue75_artifact_checker(failures)
    check_pages_publication(failures)
    if failures:
        for f in failures:
            print(f"FALLO: {f}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
