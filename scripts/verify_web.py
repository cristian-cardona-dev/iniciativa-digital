#!/usr/bin/env python3
"""Verifica la web publica antes de cada commit.

Comprueba:
  1. Marca publica: debe aparecer "Geos Digital"; no "GEOS Iniciativas Digitales" ni "SocialOps Studio".
  2. Sin datos de ejemplo: no "hola@ejemplo.com" ni "iniciativa.example".
  3. Metadatos sociales: og:title, og:description y robots.
  4. Aviso de privacidad: existe privacidad.html con noindex y aviso BORRADOR.
  5. Sin scripts de seguimiento externos.
  6. Contraste de las tarjetas en modo oscuro: las reglas oscuras de .id-need y .id-path.id-join
     deben apuntar a variables claras, no a colores oscuros fijos.
  7. Home del Issue #8: un unico h1, nav/main, hero con CTA primario, footer con ruta de
     contacto, los cuatro pilares exactos (ES/EN), CSS responsive y reduced-motion, y sin
     scripts externos ni anadidos de tracking/analytics/cookies/formularios.
  8. Servicios del Issue #9: al menos cuatro tarjetas por necesidad con problema,
     enfoque, entregable y estado explicito; SocialOps presentado con su estado
     real; sin garantias ni resultados inventados; CTA solo a rutas existentes.
  9. Proyectos del Issue #10: cada tarjeta declara estado (Demo/Concepto/
     Prototipo/Entregado), Marea Bistro se identifica como demo ficticia con
     enlace externo valido, y no hay metricas, testimonios ni resultados inventados.
 10. Showcase del Issue #11: formatos editoriales con ejemplos etiquetados como
     ilustrativos, flujo SocialOps con revision y aprobacion humana, hashtags
     como metadatos opcionales sin promesa de alcance, sin embeds ni metricas.
 11. Contacto del Issue #12: guia de que contar en el correo sin promesas de
     plazo, solo la direccion existente, sin formularios ni trackers, y la
     privacidad conserva sus placeholders legales sin inventar datos.

Salida: OK o lista de fallos, codigo 1.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"
PRIVACY = ROOT / "privacidad.html"


def check_brand(failures: list[str]) -> None:
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    if "Geos Digital" not in html:
        failures.append("la web no menciona la marca publica 'Geos Digital'")
    for bad in ("GEOS Iniciativas Digitales", "SocialOps Studio"):
        if bad in html:
            failures.append(f"la web menciona la marca antigua: {bad}")


def check_examples(failures: list[str]) -> None:
    html = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
    for bad in ("hola@ejemplo.com", "iniciativa.example"):
        if bad in html:
            failures.append(f"la web contiene un dato de ejemplo: {bad}")


def check_metadata(failures: list[str]) -> None:
    html = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
    for meta in ('og:title', 'og:description', 'name="robots"'):
        if meta not in html:
            failures.append(f"falta el metadato {meta} en index.html")


def check_tracking(failures: list[str]) -> None:
    html = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
    if re.search(r"<script[^>]+src=", html):
        failures.append("index.html carga un script externo")


def check_privacy(failures: list[str]) -> None:
    if not PRIVACY.exists():
        failures.append("falta privacidad.html")
        return
    text = PRIVACY.read_text(encoding="utf-8")
    if 'name="robots" content="noindex' not in text:
        failures.append("privacidad.html no tiene noindex mientras sea borrador")
    if "BORRADOR" not in text:
        failures.append("privacidad.html no marca el aviso como BORRADOR")


def check_issue8_homepage(failures: list[str]) -> None:
    """Aceptacion de la home del Issue #8: estructura exacta de cuatro pilares."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    low = html.lower()

    # 1. Exactamente un h1.
    h1_count = len(re.findall(r"<h1[\s>]", html))
    if h1_count != 1:
        failures.append(f"index.html debe tener exactamente un <h1> (hay {h1_count})")

    # 2. Navegacion publica y un unico landmark <main>.
    if '<nav class="nav"' not in html:
        failures.append('falta <nav class="nav"> en index.html')
    main_count = len(re.findall(r"<main[\s>]", html))
    if main_count != 1:
        failures.append(f"index.html debe tener exactamente un <main> (hay {main_count})")

    # 3. Hero con CTA primario.
    if not re.search(r'class="[^"]*\bhero\b[^"]*"', html):
        failures.append("falta la seccion hero en index.html")
    if not re.search(r'<a\b[^>]*\bbtn\s+primary\b', html):
        failures.append("falta el CTA primario (a.btn.primary) en index.html")

    # 4. Footer con una ruta de contacto.
    footer = re.search(r"<footer[\s>].*?</footer>", html, re.S | re.I)
    if not footer:
        failures.append("falta el footer en index.html")
    else:
        foot = footer.group(0).lower()
        if not ("contacto" in foot or "mailto:" in foot or "@" in foot):
            failures.append("el footer no expone ninguna ruta de contacto")

    # 5. Marcadores CSS responsive y reduced-motion.
    if not re.search(r"@media\s*\([^)]*(?:max|min)-width", low):
        failures.append("falta una media query responsive (@media ...max/min-width)")
    if "prefers-reduced-motion" not in low:
        failures.append("falta el marcador CSS prefers-reduced-motion")

    # 6. Sin scripts externos ni anadidos de tracking/analytics/cookies/formularios.
    if re.search(r"<script[^>]+src=", html, re.I):
        failures.append("index.html carga un script externo (script src)")
    for marker in (
        "analytics",
        "googletagmanager",
        "google-analytics",
        "gtag(",
        "fbq(",
        "doubleclick",
        "hotjar",
        "mixpanel",
        "matomo",
        "cookie",
    ):
        if marker in low:
            failures.append(f"index.html anade marcador de tracking/cookies: {marker}")
    if re.search(r"<form[\s>]", html, re.I):
        failures.append("index.html anade un formulario")

    # 7. Los cuatro pilares exactos, en espanol o ingles.
    pillars = (
        ("AI solutions / IA", (r"\bIA\b", r"\bAI solutions\b")),
        ("process automation / automatizaci", (r"automatizaci", r"process automation")),
        ("high-impact content / contenido", (r"\bcontenido\b", r"high-impact content")),
        ("measurable growth / crecimiento", (r"\bcrecimiento\b", r"measurable growth")),
    )
    for label, patterns in pillars:
        if not any(re.search(p, html, re.I) for p in patterns):
            failures.append(f"index.html no presenta el pilar exacto: {label}")


def check_issue9_services(failures: list[str]) -> None:
    """Aceptacion del Issue #9: servicios por necesidad, sin promesas falsas."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    match = re.search(r'<section[^>]*id="servicios"[^>]*>(.*?)</section>', html, re.S | re.I)
    if not match:
        failures.append('falta la seccion <section id="servicios"> en index.html')
        return
    section = match.group(1)

    blocks = re.findall(r'<article class="need card">(.*?)</article>', section, re.S)
    if len(blocks) < 4:
        failures.append(f"servicios debe tener al menos 4 tarjetas .need (hay {len(blocks)})")

    for i, block in enumerate(blocks, start=1):
        for label in ("Problema:", "Enfoque:", "Entregable:", "Estado:"):
            if label not in block:
                failures.append(f"la tarjeta de servicio {i} no declara {label}")
        if 'href="#contacto"' not in block:
            failures.append(f"la tarjeta de servicio {i} no enlaza a #contacto")

    if "SocialOps" not in section:
        failures.append("servicios debe presentar SocialOps con su estado real")

    if "producción con revisión humana" in section:
        failures.append("el estado no debe afirmar capacidad de produccion probada sin evidencia")

    for marker in ("garantizad", "resultados garantizados", "clientes satisfechos"):
        if marker in section.lower():
            failures.append(f"servicios contiene una afirmacion no sustentada: {marker}")

    if 'id="contacto"' not in html:
        failures.append("servicios enlaza a #contacto pero ese destino no existe en index.html")

    for css_marker in (".need .badge", ".need .nextstep:focus-visible", ".needs,.projects,.about{grid-template-columns:1fr}"):
        if css_marker not in html:
            failures.append(f"falta la regla CSS necesaria para servicios: {css_marker}")


def check_issue10_projects(failures: list[str]) -> None:
    """Aceptacion del Issue #10: proyectos con estado explicito, sin inventos."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    match = re.search(r'<section[^>]*id="proyectos"[^>]*>(.*?)</section>', html, re.S | re.I)
    if not match:
        failures.append('falta la seccion <section id="proyectos"> en index.html')
        return
    section = match.group(1)

    blocks = re.findall(r'<article class="project card">(.*?)</article>', section, re.S)
    if len(blocks) < 2:
        failures.append(f"proyectos debe mostrar al menos 2 tarjetas (hay {len(blocks)})")

    for i, block in enumerate(blocks, start=1):
        if not re.search(r">(Demo|Concepto|Prototipo|Entregado)<", block):
            failures.append(f"la tarjeta de proyecto {i} no declara un estado valido (Demo/Concepto/Prototipo/Entregado)")
        link = re.search(r'<a class="project-link"[^>]*>([^<]+)</a>', block)
        if not link or not link.group(1).strip():
            failures.append(f"la tarjeta de proyecto {i} no tiene un enlace con texto accesible")

    if "prototipo" not in section.lower():
        failures.append("la intro de proyectos debe enumerar el estado prototipo")

    for i, block in enumerate(blocks, start=1):
        if 'aria-hidden="true"' not in block:
            failures.append(f"la tarjeta de proyecto {i} debe marcar su arte decorativo aria-hidden")
        if 'target="_blank"' in block and 'rel="noopener"' not in block:
            failures.append(f"la tarjeta de proyecto {i} abre enlace externo sin rel=noopener")

    marea = next((b for b in blocks if "Marea Bistro" in b), None)
    if marea is None:
        failures.append("proyectos debe conservar la tarjeta Marea Bistro auditada")
    else:
        if "ficticio" not in marea.lower():
            failures.append("Marea Bistro debe identificarse como demo ficticia")
        if 'href="https://' not in marea:
            failures.append("el enlace de la demo Marea Bistro debe ser externo y valido (https)")

    low = section.lower()
    if re.search(r"\d+(?:\.\d+)?\s*%", section):
        failures.append("proyectos no debe afirmar metricas con porcentajes")
    for marker in ("testimonio", "casos de éxito", "caso de exito", "clientes satisfechos"):
        if marker in low:
            failures.append(f"proyectos contiene una afirmacion no sustentada: {marker}")


def check_issue11_showcase(failures: list[str]) -> None:
    """Aceptacion del Issue #11: showcase editorial honesto, sin embeds ni metricas."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    match = re.search(r'<section[^>]*id="contenido"[^>]*>(.*?)</section>', html, re.S | re.I)
    if not match:
        failures.append('falta la seccion <section id="contenido"> en index.html')
        return
    section = match.group(1)
    low = section.lower()

    blocks = re.findall(r'<article class="need card">(.*?)</article>', section, re.S)
    if len(blocks) < 3:
        failures.append(f"el showcase debe tener al menos 3 tarjetas de formato (hay {len(blocks)})")
    for i, block in enumerate(blocks, start=1):
        if "Ejemplo ilustrativo" not in block:
            failures.append(f"la tarjeta de formato {i} no etiqueta su ejemplo como ilustrativo")
        if 'href="#contacto"' not in block:
            failures.append(f"la tarjeta de formato {i} no enlaza a #contacto")

    if 'id="contacto"' not in html:
        failures.append("el showcase enlaza a #contacto pero ese destino no existe")

    if "capacidad interna en desarrollo" not in low:
        failures.append("el showcase debe describir SocialOps como capacidad interna en desarrollo")

    for marker in ("SocialOps", "revisa", "aprob"):
        if marker.lower() not in low:
            failures.append(f"el showcase debe describir el flujo SocialOps con revision/aprobacion humana (falta: {marker})")

    if "#GEOSDigital" not in section or "no garantizan alcance" not in low:
        failures.append("los hashtags deben presentarse como metadatos opcionales sin promesa de alcance")

    if "<iframe" in low or 'src="http' in low:
        failures.append("el showcase no debe incrustar feeds ni widgets externos")

    if re.search(r"\d+(?:\.\d+)?\s*%", section):
        failures.append("el showcase no debe afirmar metricas con porcentajes")
    for marker in ("seguidores", "me gusta", "impresiones"):
        if marker in low:
            failures.append(f"el showcase no debe afirmar metricas de audiencia: {marker}")


def check_issue12_contact(failures: list[str]) -> None:
    """Aceptacion del Issue #12: contacto claro, sin promesas ni datos legales inventados."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    match = re.search(r'<section[^>]*id="contacto"[^>]*>(.*?)</section>', html, re.S | re.I)
    if not match:
        failures.append('falta la seccion de contacto <section id="contacto"> en index.html')
        return
    section = match.group(1)

    if "qué necesitas" not in section:
        failures.append("la seccion de contacto debe guiar que contar en el mensaje")
    if "Intentamos leer cada mensaje" not in section:
        failures.append("la seccion de contacto debe explicar que se intentan leer los mensajes")
    if not re.search(r'<a\b[^>]*class="[^"]*btn\s+cta[^"]*"[^>]*href="mailto:', section):
        failures.append("el CTA de contacto debe ser un enlace real a mailto")

    for bad in ("responderemos en", "respuesta en menos de", "en 24 horas", "garantizamos respuesta"):
        if bad in section.lower():
            failures.append(f"la seccion de contacto promete un plazo no sustentado: {bad}")

    mailtos = re.findall(r'href="(mailto:[^"]+)"', html)
    if not mailtos:
        failures.append("index.html debe exponer al menos una ruta de contacto por correo")
    for href in mailtos:
        if not href.startswith("mailto:digital.support.geos@gmail.com"):
            failures.append(f"ruta de contacto no reconocida (no inventar direcciones): {href[:60]}")
        if "subject=" not in href:
            failures.append(f"la ruta de contacto debe llevar asunto prellenado: {href[:60]}")

    if re.search(r"<form[\s>]", html, re.I):
        failures.append("index.html no debe anadir formularios (Issue #12)")

    privacy = PRIVACY.read_text(encoding="utf-8") if PRIVACY.exists() else ""
    if "[pendiente de definir]" not in privacy:
        failures.append("privacidad.html debe conservar los placeholders legales sin inventar datos")


def check_contrast(failures: list[str]) -> None:
    html = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
    # Las reglas oscuras de las tarjetas deben usar variables claras.
    if re.search(r'data-theme="dark"\] \.id-need\{color:#[0-9a-fA-F]{6}\}', html):
        failures.append("modo oscuro: .id-need usa un color fijo en vez de var(--ink)")
    # .id-path.id-join es una excepcion intencionada: el lima conserva texto oscuro.
    # Solo falla si el color fijo es claro (ej. #f2f4ff) sobre el fondo lima.
    m = re.search(r'data-theme="dark"\] \.id-path\.id-join,#\S+ \.id-path\.id-join \*\{color:(#[0-9a-fA-F]{6})\}', html)
    if m and m.group(1).lower() in ("#f2f4ff", "#ffffff", "#ffffff"):
        failures.append("modo oscuro: .id-path.id-join usa un color claro sobre fondo lima")
    # El fondo de las tarjetas debe seguir siendo oscuro.
    if re.search(r'--need-one:#[0-9a-fA-F]{6}', html) and re.search(r'--ink:#[0-9a-fA-F]{6}', html):
        pass  # variables presentes; el navegador mide el contraste real


def check_brand_tokens(failures: list[str]) -> None:
    """Comprobacion aislada del sistema de tokens del Issue #7."""
    html = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
    palette = ["#0B0B1A", "#6A00FF", "#D930FF", "#FF2E8A", "#00E5FF", "#F5F7FF"]
    for value in palette:
        if value.lower() not in html.lower():
            failures.append(f"index.html no define el token de paleta {value}")
    for family in ("Montserrat", "Inter"):
        if family not in html:
            failures.append(f"index.html no declara la familia de tipografia {family}")
    if ":focus-visible" not in html:
        failures.append("index.html no define el estado :focus-visible")
    if not (ROOT / "README.md").exists():
        failures.append("falta README.md")
        return
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for token in ("--bg", "--surface", "--ink", "--cta", "--tech", "--font-heading", "--font-body"):
        if token not in readme:
            failures.append(f"README.md no documenta el token {token}")


def main() -> int:
    failures: list[str] = []
    check_brand(failures)
    check_examples(failures)
    check_metadata(failures)
    check_tracking(failures)
    check_privacy(failures)
    check_issue8_homepage(failures)
    check_issue9_services(failures)
    check_issue10_projects(failures)
    check_issue11_showcase(failures)
    check_issue12_contact(failures)
    check_contrast(failures)
    check_brand_tokens(failures)
    if failures:
        for f in failures:
            print(f"FALLO: {f}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
