#!/usr/bin/env python3
"""Verifica la web publica antes de cada commit.

Comprueba:
  1. Marca publica: debe aparecer "Geos Digital"; no "GEOS Iniciativas Digitales" ni "SocialOps Studio".
  2. Sin datos de ejemplo: no "hola@ejemplo.com" ni "iniciativa.example".
  3. Metadatos sociales: og:title, og:description y robots.
  4. Aviso de privacidad: existe privacidad.html con noindex y aviso BORRADOR.
  5. Sin scripts de seguimiento externos.
  6. Contraste WCAG computado desde las variables CSS reales en tema oscuro
     y claro (texto normal >= 4.5:1; acento de titulares grandes >= 3.0:1).
  7. Home del Issue #8: un unico h1, nav/main, hero con CTA primario, footer con ruta de
     contacto, los cuatro pilares exactos (ES/EN), CSS responsive y reduced-motion, y sin
     scripts externos ni anadidos de tracking/analytics/cookies; el unico formulario
     admitido es el de contacto del Issue #47.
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
     plazo, solo la direccion existente, sin trackers ni formularios ajenos al
     privacidad conserva sus placeholders legales sin inventar datos.
 12. Calidad del Issue #13: contraste WCAG computado desde las variables CSS
     (ambos temas), landmarks unicos, jerarquia de encabezados sin saltos,
     anchors internas resueltas, enlace de salto, metadatos semanticos.

  13. Proyectos del Issue #28: la tarjeta Marea Bistro muestra una imagen
     local dentro de .project-art, con alt text, sin hotlinks, y conserva
     la etiqueta Demo y la aclaracion de ficcion.

  14. Proyectos del Issue #29: la tarjeta "Asistente para tareas
     repetitivas" muestra un mockup local de un asistente conceptual
     (clasificar una solicitud, preparar una respuesta como borrador y
     la revision humana antes del envio), con alt text, sin hotlinks,
     y conserva la etiqueta Concepto y el marcador
     CONCEPTO / PROTOTIPO NO PRODUCTIVO.

  15. Muestras del Issue #30: el showcase del Issue #11 muestra una
     muestra visual local para cada formato (Reel, carrusel, post y
     historia), con alt text, dimensiones width/height y src local,
     cada tarjeta conserva la etiqueta "Ejemplo ilustrativo" y los
     assets vectoriales declaran esa etiqueta.

 16. Imagen OG del Issue #32: asset local de 1200x630 basado en el
    logotipo de la Issue #26 y la paleta de la web, con la propuesta
    de valor presente; index.html declara og:image, dimensiones y
    twitter:card, sin métricas, clientes ni claims no demostrados.

  17. Ilustraciones del Issue #31: cada pilar de la sección de soluciones
     muestra una imagen local distinta y relacionada con su descripción,
     con alt text, dimensiones width/height y src local; los assets
     comparten la paleta del sistema y marcan la decoración redundante
     con aria-hidden; el panel de indicadores se marca como ilustrativo
     sin métricas ficticias.

  18. Logotipo del Issue #34: el SVG de la referencia se recrea en
    assets locales (logo.svg, logo-compact.svg, favicon.svg) con
    aro circular glossy (violeta a magenta), cinta angular gruesa
    que conecta tres esferas volumétricas y chevron a la derecha;
    logo.svg incluye el wordmark y dimensiones 280x48; index.html
    integra el logo en el header, el footer y el selector de tema,
    sin el bloque genérico del logo anterior.

  19. Tipografia del Issue #40: la fuente solicitada es Bodoni BD BT.

  20. Acordeon del Issue #41: cada tarjeta .need.card muestra su resumen
     inicial (etiqueta, titulo, primera informacion y acciones) y un
     control accesible "Ver más" (boton nativo con type="button",
     aria-expanded, aria-controls) que expande/contrae el resto de la
     informacion sin quitarla del HTML; el contenido colapsado se
     oculta con hidden y el script actualiza aria-expanded y la
     etiqueta "Ver menos".

  21. Paleta unificada del Issue #42: un unico conjunto de tokens en
      :root/body.light con roles semanticos (fondo, superficie, texto,
      borde, primario, secundario y estado) documentado, sin literales
      de color fuera de las definiciones de tokens, y el token de
      texto sobre acentos (--on-accent) para los botones sobre
      --cta.

  22. Tipografia del Issue #43: escala tipografica unificada con
      tokens (--heading-1..4, --line-height-heading/--line-height-body,
      --text-xs..--text-lg), line-heights de encabezados y cuerpo
      consistentes, sin literales de tamano/line-height fuera de los
      tokens, sin overrides de tamano por componente, manteniendo
      Bodoni BD BT a la cabeza de las pilas de fuente.

  23. Hero y navegacion del Issue #44: tokens del hero (azul profundo
      #0F172A, texto blanco #FFFFFF y acento violeta #7C3AED) usados
      por las reglas CSS del hero; barra ordenada logo -> boton de menu
      -> navegacion -> CTA de contacto (#contacto) conservando el
      enlace Súmate; estados unificados hover/focus/active en menu y
      botones; accion primaria dominante y secundaria discreta dentro
      del hero con el mensaje comercial intacto; composicion visual con
      mockup movil decorativo; y menu movil accesible (aria-expanded,
      aria-controls, cierre con Escape y enlaces de 48px) sin ocultar
      los enlaces de navegacion.

  24. Tarjetas unificadas del Issue #45: patron visual unico para todas
      las tarjetas (superficie --surface, borde --border, radio
      --card-radius, sombra --shadow-1 y padding --card-padding), sin
      fondos saturados en tarjetas, violeta como acento principal de los
      badges (turquesa solo en la variante puntual .badge--tech),
      iconografia unificada (etiqueta de tarjeta como badge, chip de
      numero y flecha de 38px) y estados hover/focus/active normalizados
      en tarjetas, botones y enlaces; conserva las ilustraciones del
      Issue #31 y las muestras del Issue #30.

  25. Portfolio del Issue #46: cuadrícula uniforme y adaptable de
      proyectos (auto-fit con columna mínima, colapso a una columna en
      móvil), media con proporción constante --media-ratio (8/5) y
      object-fit:cover sin deformar, fondo neutro de respaldo si la
      imagen falla, jerarquía badge → nombre → descripción → acción con
      la acción anclada al fondo, interacción hover/foco sutil guardada
      por prefers-reduced-motion, carga diferida con dimensiones reales
      (lazy + decoding async + width/height correctos) y la captura de
      la demo servida en WebP optimizado; conserva título, categoría,
      descripción, etiqueta y destino originales de cada proyecto.

  26. Secciones, contacto y footer del Issue #47: ritmo vertical unificado
      (--section-pad/--section-gap), bandas alternas claro/profundo desde
      #soluciones con el token --hero-bg, cabecera .section-head en cada
      sección informativa, panel de roles sobre el patrón de tarjeta,
      formulario de contacto accesible (etiquetas visibles, ayuda y error por
      aria-describedby, estados con --danger, validación en el navegador sin
      endpoint externo ni envíos por red) y footer con lista de enlaces
      coherente con la navegación, ruta de contacto y sin redes inventadas.

  27. Catalogo editorial del Issue #59: manifiesto JSON, schema y ejemplos
      coherentes, IDs únicos, relaciones validas, assets locales existentes,
      derechos/consentimiento/accesibilidad presentes y autorizaciones
      showcase/social independientes sin atribuir permisos reales.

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

    # 6. Sin scripts externos ni anadidos de tracking/analytics/cookies.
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


def check_issue28_demo_image(failures: list[str]) -> None:
    """Aceptacion del Issue #28: la tarjeta Marea Bistro muestra una imagen local."""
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
    marea = next((b for b in blocks if "Marea Bistro" in b), None)
    if marea is None:
        failures.append("proyectos debe conservar la tarjeta Marea Bistro")
        return
    art = re.search(r'<div class="project-art"[^>]*>(.*?)</div>', marea, re.S)
    if not art or "<img" not in art.group(1):
        failures.append("la tarjeta Marea Bistro debe mostrar una imagen dentro de .project-art")
        return
    img_tag = re.search(r'<img\b[^>]*>', art.group(1))
    if not img_tag:
        failures.append("la tarjeta Marea Bistro debe incluir una etiqueta img")
        return
    if "alt=" not in img_tag.group(0):
        failures.append("la imagen de Marea Bistro debe tener alt text")
    src_match = re.search(r'src="([^"]+)"', img_tag.group(0))
    if not src_match:
        failures.append("la imagen de Marea Bistro no tiene src")
    else:
        src_value = src_match.group(1)
        if re.match(r"^https?://", src_value):
            failures.append("la imagen de Marea Bistro no es local (hotlink)")
        elif not (ROOT / src_value).exists():
            failures.append(f"la imagen {src_value} no existe en el repositorio")
    if ">Demo<" not in marea:
        failures.append("la tarjeta Marea Bistro debe conservar la etiqueta Demo")
    if "ficticio" not in marea.lower():
        failures.append("la tarjeta Marea Bistro debe conservar la aclaracion de ficcion")


def check_issue29_concept_image(failures: list[str]) -> None:
    """Aceptacion del Issue #29: la tarjeta del concepto muestra un mockup local."""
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
    block = next((b for b in blocks if "Asistente para tareas repetitivas" in b), None)
    if block is None:
        failures.append("proyectos debe conservar la tarjeta 'Asistente para tareas repetitivas'")
        return
    art = re.search(r'<div class="project-art"[^>]*>(.*?)</div>', block, re.S)
    if not art or "<img" not in art.group(1):
        failures.append("la tarjeta 'Asistente para tareas repetitivas' debe mostrar una imagen dentro de .project-art")
        return
    img_tag = re.search(r'<img\b[^>]*>', art.group(1))
    if not img_tag:
        failures.append("la tarjeta 'Asistente para tareas repetitivas' debe incluir una etiqueta img")
        return
    if "alt=" not in img_tag.group(0):
        failures.append("la imagen del concepto de asistente debe tener alt text")
    else:
        alt_match = re.search(r'alt="([^"]*)"', img_tag.group(0))
        if alt_match and "revisión humana" not in alt_match.group(1).lower():
            failures.append("el alt text de la imagen del concepto debe mencionar la revisión humana")
    src_match = re.search(r'src="([^"]+)"', img_tag.group(0))
    if not src_match:
        failures.append("la imagen del concepto de asistente no tiene src")
    else:
        src_value = src_match.group(1)
        if re.match(r"^https?://", src_value):
            failures.append("la imagen del concepto de asistente no es local (hotlink)")
        elif not (ROOT / src_value).exists():
            failures.append(f"la imagen {src_value} no existe en el repositorio")
    # Etiquetado como CONCEPTO / PROTOTIPO NO PRODUCTIVO y aclaracion de que
    # el mockup no es un servicio desplegado ni un trabajo de cliente.
    if ">Concepto<" not in block:
        failures.append("la tarjeta del concepto debe conservar la etiqueta Concepto")
    low = block.lower()
    for marker in ("concepto / prototipo no productivo", "no es un servicio desplegado", "revisión humana"):
        if marker not in low:
            failures.append(f"la tarjeta del concepto debe indicar que es un concepto/prototipo no productivo (falta: {marker})")
    if src_match and not re.match(r"^https?://", src_match.group(1)):
        asset = ROOT / src_match.group(1)
        if asset.exists() and asset.suffix.lower() in (".svg", ".htm", ".html"):
            try:
                text = asset.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                text = ""
            for marker in ("CONCEPTO", "PROTOTIPO NO PRODUCTIVO", "Revisión humana"):
                if marker not in text:
                    failures.append(f"el asset {src_match.group(1)} debe indicar: {marker}")


def check_issue30_samples(failures: list[str]) -> None:
    """Aceptacion del Issue #30: muestras visuales de Reels, carruseles, posts y historias."""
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
    if len(blocks) < 4:
        failures.append(f"el showcase debe tener al menos 4 tarjetas de formato (hay {len(blocks)})")
    for i, block in enumerate(blocks, start=1):
        if "Ejemplo ilustrativo" not in block:
            failures.append(f"la tarjeta de formato {i} no etiqueta su ejemplo como ilustrativo")
        if 'href="#contacto"' not in block:
            failures.append(f"la tarjeta de formato {i} no enlaza a #contacto")
        imgs = re.findall(r'<img\b[^>]*>', block)
        if not imgs:
            failures.append(f"la tarjeta de formato {i} no muestra una imagen local")
            continue
        for img_tag in imgs:
            if "alt=" not in img_tag:
                failures.append(f"la imagen de la tarjeta de formato {i} no tiene alt text")
            alt_match = re.search(r'alt="([^"]*)"', img_tag)
            if alt_match and not alt_match.group(1).strip():
                failures.append(f"la imagen de la tarjeta de formato {i} tiene alt text vacio")
            src_match = re.search(r'src="([^"]+)"', img_tag)
            if not src_match:
                failures.append(f"la imagen de la tarjeta de formato {i} no tiene src")
            else:
                src_value = src_match.group(1)
                if re.match(r"^https?://", src_value):
                    failures.append(f"la imagen de la tarjeta de formato {i} no es local (hotlink)")
                elif not (ROOT / src_value).exists():
                    failures.append(f"la imagen {src_value} no existe en el repositorio")
                elif src_value and (ROOT / src_value).suffix.lower() in (".svg", ".htm", ".html"):
                    try:
                        asset_text = (ROOT / src_value).read_text(encoding="utf-8")
                    except UnicodeDecodeError:
                        asset_text = ""
                    if "Ejemplo ilustrativo" not in asset_text:
                        failures.append(f"el asset {src_value} debe indicar: Ejemplo ilustrativo")
            if not re.search(r'\bwidth="', img_tag) or not re.search(r'\bheight="', img_tag):
                failures.append(f"la imagen de la tarjeta de formato {i} debe tener dimensiones width/height")

    for fmt in ("reel", "carrusel", "post", "historia"):
        if fmt not in low:
            failures.append(f"el showcase debe reconocer el formato {fmt}")


def check_issue31_pillar_images(failures: list[str]) -> None:
    """Aceptacion del Issue #31: ilustracion local y compartida para cada pilar."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    match = re.search(r'<section[^>]*id="soluciones"[^>]*>(.*?)</section>', html, re.S | re.I)
    if not match:
        failures.append('falta la seccion <section id="soluciones"> en index.html')
        return
    section = match.group(1)
    blocks = re.findall(r'<article class="pillar card">(.*?)</article>', section, re.S)
    if len(blocks) != 4:
        failures.append(f"los pilares deben ser 4 (hay {len(blocks)})")
    keywords = ("asistente", "supervisión", "composición", "panel")
    srcs = []
    for i, block in enumerate(blocks, start=1):
        imgs = re.findall(r'<img\b[^>]*>', block)
        if not imgs:
            failures.append(f"el pilar {i} no muestra una imagen")
            continue
        for img_tag in imgs:
            if "alt=" not in img_tag:
                failures.append(f"la imagen del pilar {i} no tiene alt text")
            alt_match = re.search(r'alt="([^"]*)"', img_tag)
            if alt_match and alt_match.group(1).strip():
                alt_low = alt_match.group(1).lower()
                if i <= len(keywords) and keywords[i - 1] not in alt_low:
                    failures.append(f"la imagen del pilar {i} no esta relacionada con su descripcion (falta: {keywords[i - 1]})")
            else:
                failures.append(f"la imagen del pilar {i} tiene alt text vacio")
            src_match = re.search(r'src="([^"]+)"', img_tag)
            if not src_match:
                failures.append(f"la imagen del pilar {i} no tiene src")
                continue
            src_value = src_match.group(1)
            if re.match(r"^https?://", src_value):
                failures.append(f"la imagen del pilar {i} no es local (hotlink)")
                continue
            if not (ROOT / src_value).exists():
                failures.append(f"la imagen {src_value} del pilar {i} no existe en el repositorio")
                continue
            if not re.search(r'\bwidth="', img_tag) or not re.search(r'\bheight="', img_tag):
                failures.append(f"la imagen del pilar {i} debe tener dimensiones width/height")
            srcs.append(src_value)
            # El asset SVG comparte la paleta y el lenguaje visual del sistema.
            try:
                text = (ROOT / src_value).read_text(encoding="utf-8")
            except UnicodeDecodeError:
                text = ""
            for color in ("#0B0B1A", "#1F1F2E", "#303b57", "#7D2AFF", "#00E5FF", "#F5F7FF", "#B3BDD2"):
                if color.lower() not in text.lower():
                    failures.append(f"el asset {src_value} no usa el token de paleta {color}")
            if 'aria-hidden="true"' not in text:
                failures.append(f"el asset {src_value} debe marcar la decoracion redundante con aria-hidden")
            if "<title" not in text or "<desc" not in text:
                failures.append(f"el asset {src_value} debe tener title y desc")
    if len(srcs) != len(set(srcs)):
        failures.append("las imagenes de los pilares no son distintas")
    growth = next((b for b in blocks if "Crecimiento medible" in b), None)
    if growth is None:
        failures.append("faltan los pilares con sus ilustraciones")
    else:
        if "ilustrativo" not in growth.lower():
            failures.append("el pilar de Crecimiento medible debe marcar su panel como ilustrativo")
        if re.search(r"\d+(?:\.\d+)?\s*%", growth):
            failures.append("el pilar de Crecimiento medible no debe afirmar metricas")


def check_issue32_og_image(failures: list[str]) -> None:
    """Aceptacion del Issue #32: imagen OG local de 1200x630 con logo y valor."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    base = "https://cristian-cardona-dev.github.io/iniciativa-digital/"
    m = re.search(r'<meta property="og:image" content="([^"]+)"', html)
    if not m:
        failures.append("index.html no tiene el metadato og:image")
        return
    url = m.group(1)
    if not url.startswith("http"):
        failures.append("og:image debe ser una URL absoluta")
    elif not url.startswith(base):
        failures.append(f"og:image debe apuntar a {base} (hay {url})")
    for name, expected in (("og:image:width", "1200"), ("og:image:height", "630")):
        mm = re.search(r'<meta property="%s" content="([^"]+)"' % name, html)
        if not mm:
            failures.append(f"index.html no tiene el metadato {name}")
        elif mm.group(1) != expected:
            failures.append(f"{name} debe ser {expected} (hay {mm.group(1)})")
    if 'name="twitter:card" content="summary_large_image"' not in html:
        failures.append('index.html no tiene twitter:card summary_large_image')
    m_twitter = re.search(r'<meta name="twitter:image" content="([^"]+)"', html)
    if not m_twitter or m_twitter.group(1) != url:
        failures.append("twitter:image debe coincidir con og:image")
    # La imagen referenciada existe en el repositorio (ruta local, sin hotlink).
    path_match = re.match(r"^https?://[^/]+/(.+)$", url)
    if not path_match:
        failures.append("og:image debe ser una URL con ruta local")
        return
    filename = path_match.group(1).rstrip("/").split("/")[-1]
    asset = ROOT / filename
    if not asset.exists():
        failures.append(f"la imagen {filename} no existe en el repositorio")
        return
    suffix = asset.suffix.lower()
    if suffix == ".png":
        data = asset.read_bytes()
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            failures.append("og-image no es un PNG valido")
        else:
            width = int.from_bytes(data[16:20], "big")
            height = int.from_bytes(data[20:24], "big")
            if (width, height) != (1200, 630):
                failures.append(f"el PNG del OG debe ser 1200x630 (hay {width}x{height})")
    elif suffix == ".svg":
        try:
            text = asset.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = ""
        if not (re.search(r'\bwidth="1200"', text) and re.search(r'\bheight="630"', text)):
            failures.append("el SVG del OG debe ser 1200x630 (width=1200 height=630)")
        for color in ("#0B0B1A", "#7D2AFF", "#00E5FF", "#FF2E8A", "#F5F7FF", "#B3BDD2"):
            if color not in text:
                failures.append(f"el SVG del OG no usa el token de paleta {color}")
        if "GEOS Digital" not in text:
            failures.append("el SVG del OG no incluye el logotipo GEOS Digital")
        for value in ("Soluciones", "comunidad"):
            if value not in text:
                failures.append(f"el SVG del OG no incluye la propuesta de valor ({value})")
    else:
        failures.append(f"el asset del OG no es un SVG ni un PNG (es {suffix})")
    # Sin métricas, clientes ni claims no demostrados.
    if suffix in (".svg", ".htm", ".html"):
        try:
            text = asset.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = ""
        for marker in ("%", "clientes satisfechos", "testimonio", "resultados garantizados"):
            if marker in text:
                failures.append(f"el asset del OG contiene una afirmacion no sustentada: {marker}")


def check_issue34_logo(failures: list[str]) -> None:
    """Aceptacion del Issue #34: logotipo GEOS Digital fiel a la referencia."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    # El bloque generico del logo anterior no debe volver a introducirse.
    for bad in ('M4 28 L16 9 L28 28 Z', 'M12 28 L16 15 L20 28 Z'):
        if bad in html:
            failures.append(f"index.html vuelve a contener el bloque generico del logo: {bad}")
    for name in ("logo.svg", "logo-compact.svg", "favicon.svg"):
        if not (ROOT / name).exists():
            failures.append(f"falta el asset del logotipo {name}")
    if 'src="logo.svg"' not in html:
        failures.append('index.html no referencia el asset logo.svg')
    if 'src="logo-compact.svg"' not in html:
        failures.append('index.html no referencia el asset logo-compact.svg')
    if 'href="favicon.svg"' not in html:
        failures.append('index.html no declara el favicon favicon.svg')
    for name in ("logo.svg", "logo-compact.svg", "favicon.svg"):
        path = ROOT / name
        if not path.exists():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            failures.append(f"el asset {name} no es texto legible")
            continue
        if not re.search(r"<svg[\s>]", text) or not re.search(r'viewBox="[^"]+"', text):
            failures.append(f"el asset {name} no es un SVG con viewBox")
            continue
        if "<title" not in text or "<desc" not in text:
            failures.append(f"el asset {name} debe tener title y desc")
        # El degradado del aro va de violeta a magenta.
        i_violet = text.find("#7D2AFF")
        i_magenta = text.find("#D930FF")
        if i_violet < 0 or i_magenta < 0 or i_violet > i_magenta:
            failures.append(f"el asset {name} el degradado debe ir de violeta a magenta")
        if not re.search(r'<circle[^>]*fill="none"[^>]*stroke="url\(#', text):
            failures.append(f"el asset {name} no declara el aro circular con degradado")
        # Tres esferas volumétricas.
        spheres = len(re.findall(r'<circle[^>]*fill="url\(#', text))
        if spheres < 3:
            failures.append(f"el asset {name} debe tener tres esferas volumétricas (hay {spheres})")
        # Cinta angular gruesa (en logo.svg y logo-compact.svg).
        if name in ("logo.svg", "logo-compact.svg") and not re.search(r'stroke-width="(1[0-9]|[2-9][0-9])"', text):
            failures.append(f"el asset {name} debe tener una cinta angular gruesa (stroke-width >= 10)")
        # Chevron a la derecha.
        if not re.search(r'<path[^>]*d="M [^"]*L [^"]*L ', text):
            failures.append(f"el asset {name} debe tener el chevron a la derecha")
        # logo.svg incluye el wordmark "GEOS Digital".
        if name == "logo.svg" and "GEOS Digital" not in text:
            failures.append("logo.svg no incluye el wordmark 'GEOS Digital'")
        # logo.svg tiene dimensiones estables (280x48) para el .brand-mark.
        if name == "logo.svg" and (not re.search(r'\bwidth="280"', text) or not re.search(r'\bheight="48"', text)):
            failures.append("logo.svg debe declarar width=280 height=48 para dimensiones estables en el .brand-mark")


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

    # Issue #47: se sustituye la prohibicion absoluta de formularios por un
    # formulario unico de contacto (id=contact-form) sin endpoint externo.
    forms = re.findall(r"<form[^>]*>", html, re.I)
    if len(forms) > 1:
        failures.append("index.html no debe anadir mas de un formulario (Issue #12/#47)")
    elif forms and 'id="contact-form"' not in forms[0]:
        failures.append("index.html no debe anadir formularios ajenos al de contacto (Issue #12/#47)")

    privacy = PRIVACY.read_text(encoding="utf-8") if PRIVACY.exists() else ""
    if "[pendiente de definir]" not in privacy:
        failures.append("privacidad.html debe conservar los placeholders legales sin inventar datos")


def _relative_luminance(hex_color: str) -> float:
    raw = hex_color.lstrip("#")
    def channel(start: int) -> float:
        value = int(raw[start:start + 2], 16) / 255
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4
    return 0.2126 * channel(0) + 0.7152 * channel(2) + 0.0722 * channel(4)


def _contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = sorted((_relative_luminance(fg), _relative_luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def _css_hex_vars(block: str) -> dict[str, str]:
    return dict(re.findall(r'(--[a-z0-9-]+):\s*(#[0-9a-fA-F]{6})', block))


def check_contrast(failures: list[str]) -> None:
    """Contraste WCAG computado desde las variables reales (oscuro y claro)."""
    html = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
    root_match = re.search(r":root\{(.*?)\n\}", html, re.S)
    light_match = re.search(r"body\.light\{(.*?)\n\}", html, re.S)
    if not root_match:
        failures.append("no se encontro el bloque :root de tokens en index.html")
        return
    dark = _css_hex_vars(root_match.group(1))
    light = {**dark, **(_css_hex_vars(light_match.group(1)) if light_match else {})}

    # Texto normal: AA >= 4.5. Texto CTA oscuro sobre --cta: >= 4.5.
    # Acento violeta (titulares grandes): AA texto grande >= 3.0.
    text_pairs = (("--ink", "--bg"), ("--muted", "--bg"), ("--ink", "--surface"), ("--muted", "--surface"))
    for theme_name, theme in (("oscuro", dark), ("claro", light)):
        for fg_name, bg_name in text_pairs:
            fg, bg = theme.get(fg_name), theme.get(bg_name)
            if not fg or not bg:
                failures.append(f"tema {theme_name}: falta la variable {fg_name} o {bg_name}")
                continue
            ratio = _contrast_ratio(fg, bg)
            if ratio < 4.5:
                failures.append(f"tema {theme_name}: contraste {fg_name} sobre {bg_name} = {ratio:.2f} (< 4.5)")
        cta = theme.get("--cta")
        if not cta:
            failures.append(f"tema {theme_name}: falta la variable --cta")
        elif _contrast_ratio("#0B0B1A", cta) < 4.5:
            failures.append(f"tema {theme_name}: texto oscuro sobre --cta < 4.5")
        violet, bg = theme.get("--violet"), theme.get("--bg")
        if violet and bg and _contrast_ratio(violet, bg) < 3.0:
            failures.append(f"tema {theme_name}: acento --violet sobre --bg < 3.0 para texto grande")
        tech = theme.get("--tech")
        for bg_name in ("--bg", "--surface"):
            bgv = theme.get(bg_name)
            if tech and bgv and _contrast_ratio(tech, bgv) < 4.5:
                failures.append(f"tema {theme_name}: --tech sobre {bg_name} < 4.5")


def check_issue13_quality(failures: list[str]) -> None:
    """Calidad tecnica determinista del Issue #13: estructura, anclas, metadatos."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    low = html.lower()

    if '<html lang="es"' not in low:
        failures.append('falta lang="es" en <html>')
    if 'name="viewport"' not in low:
        failures.append("falta el meta viewport responsive")
    if 'name="color-scheme"' not in low:
        failures.append("falta el meta color-scheme")
    if 'rel="canonical"' not in low:
        failures.append("falta el enlace canonico")
    if not re.search(r"<title>[^<]{3,}</title>", html):
        failures.append("falta un <title> con contenido")
    if 'name="description"' not in low:
        failures.append("falta el meta description")

    for tag in ("header", "nav", "main", "footer"):
        count = len(re.findall(rf"<{tag}[\s>]", html))
        if count != 1:
            failures.append(f"debe haber exactamente un <{tag}> (hay {count})")

    html_no_comments = re.sub(r"<!--.*?-->", "", html, flags=re.S)
    levels = [int(m) for m in re.findall(r"<h([1-6])[\s>]", html_no_comments)]
    if not levels or levels[0] != 1:
        failures.append("la jerarquia de encabezados debe empezar en h1")
    for prev, cur in zip(levels, levels[1:]):
        if cur > prev + 1:
            failures.append(f"salto de jerarquia de encabezados h{prev} -> h{cur}")
            break

    ids = set(re.findall(r'id="([^"]+)"', html))
    for anchor in re.findall(r'href="#([^"]+)"', html):
        if anchor and anchor not in ids:
            failures.append(f"enlace interno sin destino: #{anchor}")
    if 'class="skip-link"' not in html or 'href="#main-content"' not in html or 'id="main-content"' not in html:
        failures.append("falta el enlace de salto al contenido principal")

    for link in re.findall(r"<a\b[^>]*>(.*?)</a>", html, re.S):
        text = re.sub(r"<[^>]+>", "", link).strip()
        if not text:
            failures.append("hay un enlace sin texto accesible")
            break

    for img in re.findall(r"<img\b[^>]*>", html):
        if "alt=" not in img:
            failures.append("hay una imagen sin texto alternativo")
            break


def check_brand_tokens(failures: list[str]) -> None:
    """Comprobacion aislada del sistema de tokens del Issue #7."""
    html = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
    palette = ["#0B0B1A", "#7D2AFF", "#D930FF", "#FF2E8A", "#00E5FF", "#F5F7FF"]
    for value in palette:
        if value.lower() not in html.lower():
            failures.append(f"index.html no define el token de paleta {value}")
    for family in ("Bodoni BD BT",):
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


def check_issue40_typography(failures: list[str]) -> None:
    """Aceptacion del Issue #40: Bodoni BD BT es la fuente de la web."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    for old in ("Montserrat", "Inter"):
        if old in html:
            failures.append(f"index.html debe usar Bodoni BD BT en lugar de {old}")
    for token in ("--font-heading", "--font-body"):
        m = re.search(re.escape(token) + r":\s*'([^']+)'", html)
        if not m:
            failures.append(f"index.html no declara la pila de familias de {token}")
        elif m.group(1) != "Bodoni BD BT":
            failures.append(f"{token} debe empezar por la familia 'Bodoni BD BT'")


def check_issue41_cards_accordion(failures: list[str]) -> None:
    """Aceptacion del Issue #41: tarjetas con resumen inicial y control 'Ver más'."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    blocks = re.findall(r'<article class="need card">(.*?)</article>', html, re.S)
    if not blocks:
        failures.append("no hay tarjetas .need.card para el acordeon del Issue #41")
        return
    for i, block in enumerate(blocks, start=1):
        if "Ver más" not in block:
            failures.append(f"la tarjeta de necesidad {i} no tiene el control 'Ver más'")
        if 'aria-expanded="false"' not in block:
            failures.append(f'la tarjeta de necesidad {i} debe iniciar colapsada (aria-expanded="false")')
        if not re.search(r'<button[^>]*>\s*Ver más\s*</button>', block):
            failures.append(f"la tarjeta de necesidad {i} no tiene un boton cuyo texto es 'Ver más'")
        if not re.search(r'<button[^>]*type="button"', block):
            failures.append(f"la tarjeta de necesidad {i} debe usar un boton real (type=\"button\")")
        ctrl = re.search(r'<button[^>]*\baria-controls="([^"]+)"', block)
        if not ctrl:
            failures.append(f"la tarjeta de necesidad {i} no declara aria-controls en el control 'Ver más'")
            continue
        cid = ctrl.group(1)
        if not re.search(r'\bid="%s"' % re.escape(cid), html):
            failures.append(f"la tarjeta de necesidad {i} apunta a un id inexistente: {cid}")
            continue
        if not re.search(r'<[^>]*\bid="%s"[^>]*\bhidden\b' % re.escape(cid), html):
            failures.append(f"la tarjeta de necesidad {i} debe ocultar su contenido colapsado (hidden)")
    # el script mantiene el estado del acordeon (aria-expanded y etiqueta)
    script = re.search(r'<script>(.*?)</script>', html, re.S)
    if not script or "aria-expanded" not in script.group(1) or "Ver menos" not in script.group(1):
        failures.append("el script debe actualizar aria-expanded y la etiqueta 'Ver menos'")


def check_issue42_palette(failures: list[str]) -> None:
    """Aceptacion del Issue #42: un unico conjunto de tokens con roles
    semanticos y sin colores arbitrarios fuera de las definiciones."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", html, re.S)
    if not style:
        failures.append("index.html no tiene bloque <style>")
        return
    css = style.group(1)
    in_token_block = False
    token_lines: list[str] = []
    for line in css.splitlines():
        stripped = line.strip()
        if stripped.startswith(":root{") or stripped.startswith("body.light{"):
            in_token_block = True
            token_lines.append(line)
            continue
        if in_token_block:
            token_lines.append(line)
            if stripped == "}":
                in_token_block = False
            continue
        if re.search(r"#[0-9a-fA-F]{3,8}\b|rgba?\(", line):
            failures.append(
                "fuera de las definiciones de tokens hay un literal de color: " + stripped[:70]
            )
    token_text = "\n".join(token_lines)
    if "Roles sem" not in token_text:
        failures.append(
            "faltan los roles semanticos (fondo, superficie, texto, borde, primario, secundario y estado) en el bloque de tokens"
        )
    if "--on-accent" not in token_text:
        failures.append("faltan los tokens de color sobre los acentos (--on-accent)")


def check_issue44_hero_nav(failures: list[str]) -> None:
    """Aceptacion del Issue #44: hero premium y navegacion accesible."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")

    # 1. Tokens del hero: azul profundo, texto blanco y acento violeta.
    for token, value in (
        ("--hero-bg", "#0F172A"),
        ("--hero-ink", "#FFFFFF"),
        ("--hero-accent", "#7C3AED"),
    ):
        if not re.search(re.escape(token) + r"\s*:\s*" + re.escape(value), html):
            failures.append(f"index.html no define {token}:{value}")

    # 2. El CSS del hero usa esos tokens (sin literales de color).
    hero_css = re.search(r"\.hero\{[^}]*\}", html)
    if not hero_css:
        failures.append("falta la regla CSS del hero")
    else:
        for token in ("var(--hero-bg)", "var(--hero-ink)"):
            if token not in hero_css.group(0):
                failures.append(f"el hero debe usar {token} (Issue #44)")
    if not re.search(r"\.hero h1 em\{[^}]*var\(--hero-accent\)", html):
        failures.append("el acento del titular del hero debe usar --hero-accent")

    # 3. Barra ordenada: logo -> boton de menu -> navegacion -> CTA de contacto.
    header = re.search(r"<header[^>]*>(.*?)</header>", html, re.S)
    if not header:
        failures.append("falta el header en index.html")
    else:
        block = header.group(1)
        positions = [
            block.find('class="brand"'),
            block.find('id="nav-toggle"'),
            block.find('<nav class="nav"'),
            block.find('class="nav-cta"'),
        ]
        if any(p < 0 for p in positions):
            failures.append("la barra debe tener logo, boton de menu, navegacion y CTA")
        elif positions != sorted(positions):
            failures.append("el orden de la barra debe ser logo, menu, navegacion y CTA (Issue #44)")
        if not re.search(r'<a class="nav-cta" href="#contacto">Contacto</a>', block):
            failures.append("el CTA de la barra debe ser un enlace a #contacto")
        if '<a href="#sumate">Súmate</a>' not in block:
            failures.append("el menu debe conservar el enlace Súmate existente")

    # 4. Estados unificados hover/focus/active del menu y de los botones.
    for marker in (
        ".nav a:hover{",
        ".nav a:focus-visible{",
        ".nav a:not(.nav-cta):active{",
        ".nav a.nav-cta:hover{",
        ".nav a.nav-cta:focus-visible{",
        ".nav a.nav-cta:active{",
        ".nav-toggle:hover{",
        ".nav-toggle:focus-visible{",
        ".nav-toggle:active{",
        ".theme:hover{",
        ".theme:active{",
        ".btn:active{",
        ".cta:active{",
    ):
        if marker not in html:
            failures.append(f"falta el estado unificado de interaccion: {marker}")

    # 5. Hero: primaria dominante, secundaria discreta y mensaje intacto.
    hero = re.search(r'<section class="hero">(.*?)</section>', html, re.S)
    if not hero:
        failures.append("falta la seccion hero en index.html")
    else:
        block = hero.group(1)
        if 'class="btn primary"' not in block:
            failures.append("el hero debe mantener la accion primaria (btn primary)")
        if 'class="btn ghost"' not in block:
            failures.append("el hero debe usar una accion secundaria discreta (btn ghost)")
        if 'class="btn soft"' in block:
            failures.append("el hero no debe dejar una secundaria con el mismo peso visual")
        for message in (
            "Soluciones útiles,",
            "hechas en comunidad.",
            "Unimos a personas con distintas habilidades",
            "No necesitas saber de tecnología para aportar una buena idea.",
        ):
            if message not in block:
                failures.append(f"el hero debe conservar el mensaje comercial: {message}")
        if not re.search(r'<div class="hero-phone" aria-hidden="true">', block):
            failures.append("el hero debe incluir el mockup movil decorativo (aria-hidden)")
        if 'class="hero-visual"' not in block:
            failures.append("el hero debe envolver su visual en .hero-visual")

    # 6. Menu movil accesible y responsive.
    if 'id="nav-toggle"' not in html or 'aria-controls="nav-menu"' not in html:
        failures.append("falta el boton accesible del menu movil (aria-controls)")
    if 'id="nav-menu"' not in html:
        failures.append("falta el id del panel de navegacion")
    if ".nav a:not(.nav-cta){display:none}" in html:
        failures.append("el menu no debe ocultar los enlaces de navegacion (Issue #44)")
    if "@media(max-width:1240px)" not in html:
        failures.append("falta el corte responsive del menu movil (@media max-width:1240px)")
    script = re.search(r"<script>(.*?)</script>", html, re.S)
    if not script:
        failures.append("falta el script de la pagina")
    else:
        for marker in ("setNav", "nav-toggle", "aria-expanded", "Escape"):
            if marker not in script.group(1):
                failures.append(f"el script debe gestionar el menu movil (falta: {marker})")


def check_issue43_typography(failures: list[str]) -> None:
    """Aceptacion del Issue #43: tipografia consistente con escala de tokens."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", html, re.S)
    if not style:
        failures.append("index.html no tiene bloque <style>")
        return
    css = style.group(1)

    # Tokens de escala tipografica declarados en :root.
    for token in (
        "--heading-1",
        "--heading-2",
        "--heading-3",
        "--heading-4",
        "--line-height-heading",
        "--line-height-body",
        "--text-xs",
        "--text-sm",
        "--text-md",
        "--text-lg",
    ):
        if not re.search(re.escape(token) + r":", css):
            failures.append(f"falta el token de tipografia {token}")

    # Reglas base de encabezado unificadas con la escala y line-heights.
    if not re.search(r"h1,h2,h3,h4,h5,h6\{[^}]*line-height:var\(--line-height-heading\)", css):
        failures.append("faltan line-heights de encabezado unificadas con var(--line-height-heading)")
    for n in (1, 2, 3, 4):
        if not re.search(r"h%d\{font-size:var\(--heading-%d\)" % (n, n), css):
            failures.append(f"falta la regla base h{n} con el token de tamano --heading-{n}")

    # Sin literales de tamano/line-height fuera de los bloques de tokens.
    in_token_block = False
    for line in css.splitlines():
        stripped = line.strip()
        if stripped.startswith(":root{") or stripped.startswith("body.light{"):
            in_token_block = True
            continue
        if in_token_block:
            if stripped == "}":
                in_token_block = False
            continue
        if re.search(r"font-size:\s*[\d.]", line) or re.search(r"line-height:\s*[\d.]", line):
            failures.append("fuera de los tokens hay un tamano/line-height literal: " + stripped[:70])

    # Sin overrides de tamano por componente ni ajustes fijos en el responsive.
    for bad in (
        ".section-head h2{font-size:",
        ".end h2{font-size:",
        ".hero h1{font-size:",
        ".path b{font-size:",
        ".need h3{font-size:",
        ".pillar h3{font-size:",
    ):
        if bad in css:
            failures.append("no debe haber overrides de tamano por componente: " + bad)
    for fixed in (
        "font-size:44px",
        "font-size:40px",
        "font-size:34px",
        "font-size:29px",
        "font-size:17px",
        "font-size:21px",
        "font-size:19px",
        "line-height:1.55",
        "line-height:1.7",
    ):
        if fixed in css:
            failures.append("no debe quedar un literal de tamano/line-height: " + fixed)


def check_issue45_card_system(failures: list[str]) -> None:
    """Aceptacion del Issue #45: patron unico de tarjetas y acentos."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", html, re.S)
    if not style:
        failures.append("index.html no tiene bloque <style>")
        return
    css = style.group(1)

    # 1. Tokens del patron de tarjeta en :root.
    for token in ("--card-radius", "--card-padding"):
        if not re.search(re.escape(token) + r"\s*:", css):
            failures.append(f"falta el token {token} de las tarjetas (Issue #45)")

    # 2. Regla unica: superficie, borde, radio y sombra por token.
    shared = re.search(
        r"\.card,\.demo,\.need,\.path,\.project,\.agreement,\.step\{([^}]*)\}", css
    )
    if not shared:
        failures.append(
            "falta la regla unica de tarjetas (.card,.demo,.need,.path,.project,.agreement,.step)"
        )
    else:
        for token in ("var(--surface)", "var(--border)", "var(--card-radius)", "var(--shadow-1)"):
            if token not in shared.group(1):
                failures.append(f"la regla unica de tarjetas no usa {token}")

    # 3. Padding unico por token en cada tarjeta.
    for selector in (".need{", ".pillar{", ".path{", ".agreement{", ".step{",
                     ".project-copy{", ".demo-window{"):
        block = re.search(r"(?m)^\s*" + re.escape(selector) + r"[^}]*\}", css)
        if not block:
            failures.append(f"falta la regla {selector[:-1]}")
        elif "var(--card-padding)" not in block.group(0):
            failures.append(f"{selector[:-1]} no usa var(--card-padding) (patron unico)")

    # 4. Superficies neutras: se parsean reglas reales (no subcadenas) para que
    #    reañadir un fondo saturado a cualquier tarjeta rompa la verificacion.
    card_classes = {"card", "demo", "need", "pillar", "path", "project", "agreement", "step"}
    neutral_backgrounds = ("var(--surface)", "var(--bg)", "var(--hero-panel)", "transparent")

    def _last_compound(selector: str) -> str:
        return re.split(r"[ >+~]", selector.strip())[-1]

    def _classes(compound: str) -> set[str]:
        return set(re.findall(r"\.([A-Za-z][\w-]*)", compound))

    rules = [
        ([s.strip() for s in m.group(1).split(",")], m.group(2))
        for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)
    ]
    for selectors, declarations in rules:
        if not any(_classes(_last_compound(sel)) & card_classes for sel in selectors):
            continue
        background = re.search(r"background(?:-color)?\s*:\s*([^;]+)", declarations)
        if background and background.group(1).strip() not in neutral_backgrounds:
            failures.append(
                f"la tarjeta {', '.join(selectors)} usa un fondo no neutro: {background.group(1).strip()}"
            )

    shared_selectors = (
        {s.strip() for s in shared.group(0).split("{")[0].split(",")} if shared else set()
    )
    for selector in (".card", ".demo", ".need", ".pillar", ".path", ".project", ".agreement", ".step"):
        if selector in shared_selectors:
            continue
        class_lists = [
            value.split()
            for value in re.findall(r'class="([^"]*)"', html)
            if selector[1:] in value.split()
        ]
        if not class_lists or not all("card" in value for value in class_lists):
            failures.append(
                f"la tarjeta {selector} no esta cubierta por la regla unica ni por la clase card"
            )

    # 5. Violeta como acento principal; turquesa solo puntual.
    badge = re.search(r"\.badge\{([^}]*)\}", css)
    if not badge or "var(--violet-soft)" not in badge.group(1):
        failures.append("el badge por defecto debe usar el acento violeta (--violet-soft)")
    if not re.search(r"\.badge--tech\{", css):
        failures.append("falta la variante puntual .badge--tech (turquesa)")
    if not re.search(r"\.step span\{[^}]*var\(--violet-soft\)", css):
        failures.append("los numeros de paso deben usar el chip violeta del sistema")

    # 6. Iconografia unificada en el HTML: etiquetas de tarjeta como badge.
    labels = re.findall(r'<article class="need card"><span class="badge">', html)
    if len(labels) < 8:
        failures.append(
            f"las tarjetas de servicio y formato deben usar la etiqueta badge unificada (hay {len(labels)})"
        )
    if re.search(r'<article class="need card"><span>[^<]*</span>', html):
        failures.append("queda una etiqueta de tarjeta sin el patron badge unificada")

    # 7. Estados unificados de tarjeta, botones y enlaces.
    for marker in (
        ".card:hover",
        ".card:focus-within",
        ".chip:active{",
        ".expand-toggle:active{",
        ".review button:focus-visible{",
        ".project-link:hover{",
        ".project-link:focus-visible{",
        ".need .nextstep:focus-visible",
    ):
        if marker not in html:
            failures.append(f"falta el estado unificado de interaccion: {marker}")
    toggles = re.findall(r'<button class="btn ghost expand-toggle"', html)
    if len(toggles) < 8:
        failures.append(
            f"el control 'Ver mas' debe reutilizar el patron .btn.ghost (hay {len(toggles)})"
        )

    # 8. Coordinacion con el Issue #31: las ilustraciones se conservan.
    if html.count('src="pillar-') != 4:
        failures.append("las cuatro ilustraciones de pilares del Issue #31 deben conservarse")
    if html.count("-sample.svg\"") != 4:
        failures.append("las cuatro muestras visuales del Issue #30 deben conservarse")


def check_issue46_portfolio(failures: list[str]) -> None:
    """Aceptacion del Issue #46: portfolio renovado con cuadricula uniforme
    y adaptable, media de proporcion constante sin deformar, optimizacion
    de peso y carga, y conservacion de titulo, categoria, descripcion,
    etiqueta y destino de cada proyecto."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", html, re.S)
    if not style:
        failures.append("index.html no tiene bloque <style>")
        return
    css = style.group(1)

    # 1. Tokens de la proporcion de media y de la columna minima.
    if not re.search(r"--media-ratio\s*:\s*8/5", css):
        failures.append("falta el token --media-ratio:8/5 (Issue #46)")
    if not re.search(r"--project-col-min\s*:", css):
        failures.append("falta el token --project-col-min (Issue #46)")

    # 2. Cuadricula uniforme y adaptable.
    grid = re.search(r"\.projects\{([^}]*)\}", css)
    if not grid:
        failures.append("falta la regla .projects (Issue #46)")
    else:
        decl = grid.group(1)
        if "repeat(auto-fit" not in decl:
            failures.append(".projects debe usar una cuadricula adaptable (repeat(auto-fit ...))")
        if "var(--project-col-min)" not in decl:
            failures.append(".projects debe limitar la columna minima con --project-col-min")
        if "align-items:stretch" not in decl:
            failures.append(".projects debe alinear las tarjetas a igual altura (align-items:stretch)")
    if ".needs,.projects,.about{grid-template-columns:1fr}" not in css:
        failures.append("falta el colapso a una columna en movil (.needs,.projects,.about)")

    # 3. Media con proporcion constante, recorte central sin deformar y
    #    fondo neutro de respaldo cuando la imagen no carga.
    art = re.search(r"\.project-art\{([^}]*)\}", css)
    if not art:
        failures.append("falta la regla .project-art (Issue #46)")
    else:
        decl = art.group(1)
        if "aspect-ratio:var(--media-ratio)" not in decl:
            failures.append(".project-art debe usar la proporcion constante --media-ratio")
        if "background:var(--bg)" not in decl:
            failures.append(".project-art debe declarar fondo neutro (respaldo si la imagen falla)")
        if "overflow:hidden" not in decl:
            failures.append(".project-art debe recortar el media con overflow:hidden")
    img_rule = re.search(r"\.project-art img\{([^}]*)\}", css)
    if not img_rule:
        failures.append("falta la regla .project-art img (Issue #46)")
    else:
        if "object-fit:cover" not in img_rule.group(1):
            failures.append("las imagenes de proyecto deben usar object-fit:cover (sin deformar)")
        if "object-position:center" not in img_rule.group(1):
            failures.append("las imagenes de proyecto deben centrar el recorte (object-position:center)")

    # 4. Interaccion sutil y accesible: zoom guardado por reduced-motion.
    if "@media (prefers-reduced-motion:no-preference)" not in css:
        failures.append("falta el guardado prefers-reduced-motion:no-preference (Issue #46)")
    for marker in (
        ".project:hover .project-art img",
        ".project:focus-within .project-art img",
    ):
        if marker not in css:
            failures.append(f"falta la interaccion sutil del media: {marker}")

    # 5. Jerarquia y conservacion del contenido de cada proyecto.
    match = re.search(r'<section[^>]*id="proyectos"[^>]*>(.*?)</section>', html, re.S)
    if not match:
        failures.append('falta la seccion <section id="proyectos"> en index.html')
        return
    section = match.group(1)
    blocks = re.findall(r'<article class="project card">(.*?)</article>', section, re.S)
    if len(blocks) < 2:
        failures.append(f"proyectos debe mantener al menos 2 tarjetas (hay {len(blocks)})")
        return
    expected = (
        {
            "title": "Marea Bistro",
            "badge": ">Demo<",
            "href": 'href="https://cristian-cardona-dev.github.io/marea-bistro-demo/#hero"',
            "src": "desktop-screenshot.webp",
            "size": ('width="1440"', 'height="900"'),
        },
        {
            "title": "Asistente para tareas repetitivas",
            "badge": ">Concepto<",
            "href": 'href="#sumate"',
            "src": "assistant-concept.svg",
            "size": ('width="800"', 'height="460"'),
        },
    )
    for i, (block, exp) in enumerate(zip(blocks, expected), start=1):
        if exp["title"] not in block:
            failures.append(f"la tarjeta de proyecto {i} debe conservar el titulo {exp['title']}")
        if exp["badge"] not in block:
            failures.append(f"la tarjeta de proyecto {i} debe conservar su categoria {exp['badge']}")
        if exp["href"] not in block:
            failures.append(f"la tarjeta de proyecto {i} debe conservar su destino original")
        # Jerarquia visible: categoria (badge) -> nombre (h3) -> descripcion (p) -> accion.
        positions = [
            block.find(exp["badge"]),
            block.find("<h3>"),
            block.find("<p>"),
            block.find('class="project-link"'),
        ]
        if any(p < 0 for p in positions) or positions != sorted(positions):
            failures.append(
                f"la tarjeta de proyecto {i} debe presentar la jerarquia badge -> h3 -> p -> enlace"
            )
        img = re.search(r"<img\b[^>]*>", block)
        if not img:
            failures.append(f"la tarjeta de proyecto {i} no muestra imagen")
            continue
        tag = img.group(0)
        if exp["src"] not in tag:
            failures.append(f"la tarjeta de proyecto {i} debe servir {exp['src']}")
        for attr in exp["size"]:
            if attr not in tag:
                failures.append(
                    f"la tarjeta de proyecto {i} debe declarar la dimension real {attr} (Issue #46)"
                )
        if 'loading="lazy"' not in tag or 'decoding="async"' not in tag:
            failures.append(
                f"la tarjeta de proyecto {i} debe cargar su imagen diferida (lazy + decoding async)"
            )
        src_match = re.search(r'src="([^"]+)"', tag)
        if src_match and not re.match(r"^https?://", src_match.group(1)):
            if not (ROOT / src_match.group(1)).exists():
                failures.append(f"la imagen {src_match.group(1)} no existe en el repositorio")

    # 6. Peso: la captura de la demo se sirve en WebP optimizado.
    if "desktop-screenshot.png" in html:
        failures.append("la demo debe servirse en WebP optimizado, no en el PNG original (Issue #46)")
    webp = ROOT / "desktop-screenshot.webp"
    if not webp.exists():
        failures.append("falta desktop-screenshot.webp (Issue #46)")
    elif webp.stat().st_size > 400_000:
        failures.append(
            f"desktop-screenshot.webp pesa {webp.stat().st_size} B y debe quedar por debajo de 400000 B"
        )


def check_issue47_sections(failures: list[str]) -> None:
    """Aceptacion del Issue #47: secciones informativas unificadas,
    formulario de contacto accesible y footer coherente."""
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", html, re.S)
    css = style.group(1) if style else ""

    # 1. Tokens de ritmo vertical y de estado del formulario.
    for token in ("--section-pad", "--section-gap", "--danger", "--danger-soft"):
        if not re.search(re.escape(token) + r"\s*:", css):
            failures.append(f"falta el token {token} (Issue #47)")
    if "section{padding:var(--section-pad) 0" not in css:
        failures.append("falta el ritmo unico de secciones: section{padding:var(--section-pad) 0")
    if ".section-head{display:flex" not in css:
        failures.append("falta la cabecera unificada .section-head")

    # 2. Bandas alternas claro/profundo desde #soluciones hasta el cierre.
    for sid in ("servicios", "contenido", "sumate"):
        if not re.search(r'<section class="band-deep" id="%s"' % sid, html):
            failures.append(f"la seccion #{sid} debe ser una banda profunda (band-deep)")
    for sid in ("soluciones", "proyectos", "nosotros"):
        if not re.search(r'<section id="%s"' % sid, html):
            failures.append(f"la seccion #{sid} debe conservar el fondo claro")
    if ".band-deep{background:var(--hero-bg)" not in css:
        failures.append("las bandas profundas deben reutilizar el token --hero-bg")

    # 3. Cabecera comun en todas las secciones informativas.
    for sid in ("soluciones", "servicios", "proyectos", "contenido", "nosotros", "sumate"):
        match = re.search(r'<section[^>]*id="%s"[^>]*>(.*?)</section>' % sid, html, re.S)
        if not match:
            failures.append(f"falta la seccion #{sid}")
        elif 'class="section-head"' not in match.group(1):
            failures.append(f"#{sid} debe usar la cabecera unificada .section-head")

    # 4. Nosotros comparte el patron de tarjeta con beneficios y pilares.
    roles = re.search(r"\.roles\{([^}]*)\}", css)
    if not roles or "var(--card-padding)" not in roles.group(1):
        failures.append("el panel de roles debe usar el patron de tarjeta (Issue #47)")

    # 5. Formulario de contacto accesible y sin envio a terceros.
    form = re.search(r'<form[^>]*id="contact-form"[^>]*>(.*?)</form>', html, re.S)
    if not form:
        failures.append("falta el formulario de contacto id=contact-form")
    else:
        block = form.group(0)
        if "novalidate" not in block:
            failures.append("el formulario debe usar novalidate para mostrar errores propios")
        if re.search(r'<form[^>]*\baction\s*=', block, re.I):
            failures.append("el formulario no debe declarar action (sin envio a terceros)")
        for field in ("cf-name", "cf-email", "cf-msg"):
            if not re.search(r'<label[^>]*for="%s"' % field, block):
                failures.append(f"el campo {field} debe tener etiqueta visible asociada")
            if 'aria-describedby="%s-hint %s-error"' % (field, field) not in block:
                failures.append(f"el campo {field} debe describir su ayuda y su error (aria-describedby)")
            if not re.search(r'<[^>]*id="%s-error"[^>]*\bhidden\b' % field, block):
                failures.append(f"el campo {field} debe reservar su mensaje de error (hidden)")
        if not re.search(r'<input[^>]*id="cf-email"[^>]*\btype="email"', block):
            failures.append("el campo de correo debe usar type=email")
        if block.count("required") < 3:
            failures.append("los tres campos obligatorios deben declarar required")
        if 'role="status"' not in block:
            failures.append("el resultado del envio debe anunciarse con role=status")
        if not re.search(r'<button[^>]*type="submit"', block):
            failures.append("el formulario debe usar un boton nativo type=submit")
        if 'id="cf-open"' not in block or "mailto:digital.support.geos@gmail.com" not in block:
            failures.append("el exito debe ofrecer una ruta mailto local para enviar el mensaje")
    if "fetch(" in html or "XMLHttpRequest" in html:
        failures.append("index.html no debe enviar datos por red (Issue #47)")

    # 6. La validacion vive en el unico bloque de script existente.
    script = re.search(r"<script>(.*?)</script>", html, re.S)
    if not script:
        failures.append("falta el script de la pagina")
    else:
        for marker in ("contact-form", "aria-invalid", "cf-status", "mailto:digital.support.geos@gmail.com?subject="):
            if marker not in script.group(1):
                failures.append(f"el script debe validar el formulario (falta: {marker})")

    # 7. Footer unificado, coherente con la navegacion y sin datos inventados.
    footer = re.search(r"<footer[\s>].*?</footer>", html, re.S)
    if not footer:
        failures.append("falta el footer en index.html")
    else:
        block = footer.group(0)
        if '<ul class="footer-links"' not in block:
            failures.append("el footer debe listar sus enlaces en una lista (sin un segundo nav)")
        if re.search(r"<nav[\s>]", block, re.I):
            failures.append("el footer no debe anadir un landmark nav adicional")
        if "privacidad.html" not in block:
            failures.append("el footer debe conservar el enlace a privacidad.html")
        if "mailto:digital.support.geos@gmail.com" not in block:
            failures.append("el footer debe exponer la direccion de contacto existente")
        if 'src="logo.svg"' not in block:
            failures.append("el footer debe conservar el logotipo del sistema")
        if ".footer{display:flex" not in css or ".footer-links{" not in css:
            failures.append("falta el estilo unificado del footer con tokens del sistema")
    for social in ("facebook.com", "instagram.com", "linkedin.com", "twitter.com"):
        if social in html:
            failures.append(f"no inventar redes sociales en el footer (Issue #47): {social}")


def check_issue48_final_audit(failures: list[str]) -> None:
    """Aceptacion del Issue #48: pulido final del rediseño.

    - Topbar que cabe en el viewport en anchos muy estrechos (<=420px):
      el tagline del logo y el ancho del logo se reducen.
    - Logos con dimensiones (width/height) para evitar layout shift (CLS).
    """
    if not INDEX.exists():
        failures.append("falta index.html")
        return
    html = INDEX.read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", html, re.S)
    css = style.group(1) if style else ""

    # 1. Topbar compacto en <=420px: el topbar (logo, botón de menú y
    #    selector de tema) debe caber en el viewport sin desbordarse.
    if "@media(max-width:420px){" not in css:
        failures.append("falta el bloque @media(max-width:420px) para el topbar")
    if ".brand small{display:none}" not in css:
        failures.append("en <=420px el tagline del logo debe ocultarse (.brand small{display:none})")
    if ".brand-mark{width:96px}" not in css:
        failures.append("en <=420px el .brand-mark debe reducirse a 96px (.brand-mark{width:96px})")

    # 2. Logos con dimensiones reales (width/height) para evitar CLS.
    expected = (
        '<img class="brand-mark" src="logo.svg" alt="Logotipo GEOS Digital" width="280" height="48">',
        '<img class="logo-compact" src="logo-compact.svg" alt="" width="32" height="32">',
    )
    for tag in expected:
        if tag not in html:
            failures.append("falta la etiqueta img con dimensiones: " + tag[:70])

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

    # Check D: .github/workflows/pages.yml constraints
    pages_wf = ROOT / ".github" / "workflows" / "pages.yml"
    if pages_wf.exists():
        pw = pages_wf.read_text(encoding="utf-8")
        if "python3 scripts/build_pages.py" not in pw:
            failures.append("Check D: .github/workflows/pages.yml no contiene 'python3 scripts/build_pages.py' (build step)")
        if "path: _site" not in pw:
            failures.append("Check D: .github/workflows/pages.yml no contiene 'path: _site' en upload step")
        if "path: ." in pw:
            failures.append("Check D: .github/workflows/pages.yml contiene 'path: .' (prohibido)")
    else:
        failures.append("Check D: falta .github/workflows/pages.yml")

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
    check_issue28_demo_image(failures)
    check_issue29_concept_image(failures)
    check_issue30_samples(failures)
    check_issue31_pillar_images(failures)
    check_issue32_og_image(failures)
    check_issue34_logo(failures)
    check_issue11_showcase(failures)
    check_issue12_contact(failures)
    check_issue13_quality(failures)
    check_contrast(failures)
    check_brand_tokens(failures)
    check_issue40_typography(failures)
    check_issue41_cards_accordion(failures)
    check_issue42_palette(failures)
    check_issue43_typography(failures)
    check_issue44_hero_nav(failures)
    check_issue45_card_system(failures)
    check_issue46_portfolio(failures)
    check_issue47_sections(failures)
    check_issue48_final_audit(failures)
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
