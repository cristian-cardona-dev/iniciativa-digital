# Iniciativa Digital

## Pull request validation

Before opening or updating a pull request, run the existing repository verifier:

```sh
python3 scripts/verify_web.py
```

The command prints `OK` when the public-site checks pass and returns a nonzero status if it finds a verification failure.

## Brand system tokens

`index.html` holds the single source of truth for the GEOS Digital visual
foundation (Issue #7, Epic #6). The tokens are CSS custom properties declared
in the `:root` block of the inline stylesheet.

Palette (exact reference values):

| Token | Value | Use |
| --- | --- | --- |
| `--bg` | `#0B0B1A` | Page background / primary surface |
| `--surface` | `#1F1F2E` | Card, panel and input surfaces |
| `--ink` | `#F5F7FF` | Primary text / contrast |
| `--muted` | `#B3BDD2` | Secondary text (not for long body copy over neon) |
| `--violet` | `#7D2AFF` | Violet accent (lightened from `#6A00FF` in Issue #13 for AA large-text contrast on `--bg`) |
| `--magenta` | `#D930FF` | Magenta accent |
| `--cta` | `#FF2E8A` | CTA accent (buttons/CTAs use dark text on it) |
| `--tech` | `#00E5FF` | Technology accent (decoration, lines and focus) |
| `--on-accent` | `#0B0B1A` | Text over accent buttons/CTAs (AA >= 4.5) |
| `--hero-bg` | `#0F172A` | Hero background: azul profundo (Issue #44) |
| `--hero-ink` | `#FFFFFF` | Hero text: blanco sobre azul profundo |
| `--hero-muted` | `#B3BDD2` | Hero secondary text (AA >= 4.5 sobre `--hero-bg`) |
| `--hero-accent` | `#7C3AED` | Hero accent: violeta en el titular (AA grande >= 3.0) |

Typography: Bodoni BD BT for headings and body/UI (the requested font,
issue #40). The token stacks are `--font-heading` (Bodoni BD BT) and
`--font-body` (Bodoni BD BT); both fall back to system fonts and no external
font is loaded (no third-party runtime dependency).

Note on availability: Bodoni BD BT is a commercial font (Bitstream/Monotype)
and is not included in this repository. It is declared only as a CSS family
name, so it is applied only on machines where it is installed; every other
visitor falls back to `Segoe UI`/`Arial`, meaning the requested typography
will not be visible to them.

Proposed free alternative (if real availability is required for all
visitors): *Bodoni Moda* (SIL OFL), which can be self-hosted locally (or
served from a font CDN), so the site would no longer depend on a commercial
font.

### Roles semánticos (Issue #42)

`index.html` define un único conjunto de tokens con roles semánticos:
fondo (`--bg`), superficie (`--surface`), texto (`--ink`/`--muted`),
borde (`--line`), primario (`--cta`), secundario (`--tech`),
acento (`--violet`) y estado (`--violet-soft`/`--tint-*`).
`--on-accent` define el texto sobre los acentos (CTA/primario): oscuro
sobre `--cta` (AA >= 4.5). Fuera de las definiciones de tokens no
deben quedar literales de color.

Also defined: spacing scale (`--space-1` to `--space-5`), radii
(`--radius-sm`, `--radius-md`, `--radius-lg`, `--radius-xl`), layout width
(`--container`), borders (`--border`), shadows (`--shadow-1`, `--shadow-2`),
gradients (`--grad-brand`, `--grad-tech`, `--grad-cta`) and the focus ring
(`--focus-ring`).

## Hero y navegación (Issue #44)

`index.html` renueva la primera impresión de la portada sin alterar el
mensaje comercial aprobado:

- **Barra ordenada:** logo (izquierda), navegación y CTA de contacto
  `Contacto → #contacto` (derecha), más el selector de tema. El enlace
  existente `Súmate → #sumate` se conserva dentro del menú.
- **Hero premium:** panel de azul profundo (`--hero-bg`) con texto
  blanco (`--hero-ink`), acento violeta en el titular (`--hero-accent`)
  y eyebrow con barra violeta. Estos tokens son fijos: el hero conserva
  el mismo aspecto en el tema claro.
- **Jerarquía de acciones:** la primaria (`Explorar soluciones`, `.btn
  primary`) es dominante con halo violeta (`--hero-glow`); la secundaria
  (`Conocer la iniciativa`) es discreta (`.btn.ghost`).
- **Composición visual:** el mockup web (demo interactivo, sin cambios
  funcionales) se atenúa como panel de cristal y un mockup móvil
  decorativo (`aria-hidden`) completa la escena sin competir con el
  mensaje.
- **Estados unificados:** menú, botones, CTA y tema definen hover,
  `:focus-visible` (con `--focus-ring`) y `:active` con el mismo patrón.
- **Menú móvil:** por debajo de 1240px la navegación se pliega tras un
  botón con `aria-expanded`/`aria-controls`; el panel se abre/cierra con
  clic, enlace pulsado y `Escape`, los enlaces miden 48px y al volver a
  escritorio el menú se restablece.

Reusable patterns: `.btn` (variants `.primary`, `.soft`, `.ghost`), `.nav`
and `.nav-cta`, the shared card rule (`.card,.demo,.need,.path,.project,
.agreement,.step`, with `.pillar` cards carrying the `card` class), `.badge`
(variants `.badge--tech`), `.section-head`, `.cta`, the `.glass` modifier,
the `.chip`/`.role` pills and the restrained `.wave` primitive.

## Tarjetas unificadas (Issue #45)

`index.html` define un único patrón de tarjeta reutilizable para todas
las tarjetas del sitio, eliminando la apariencia multicolor y desigual:

- **Patrón único:** una sola regla (`.card,.demo,.need,.path,.project,
  .agreement,.step`; las tarjetas `.pillar` llevan la clase `card`)
  aporta superficie `--surface`, borde `--border`, radio `--card-radius`
  y sombra `--shadow-1`; el nuevo token `--card-padding` (20px, en el
  bloque `:root`) unifica el padding de `.need`, `.pillar`, `.path`,
  `.agreement`, `.step`, `.project-copy` y `.demo-window`. Los radios y
  paddings literales de tarjeta (22px, 18px, 14px, 12px, 20px)
  desaparecen. Los elementos `.chip` y `.role` son píldoras, no
  tarjetas, y quedan fuera de este patrón a propósito.
- **Superficies neutras:** ninguna tarjeta usa un color saturado de
  fondo. El fondo violeta de `.agreement` se sustituye por `--surface`
  con acento de borde violeta (`border-left:3px solid var(--violet)`).
  En el tema claro las tarjetas son blancas sobre `--bg` gris claro.
  `check_issue45_card_system` parsea las reglas CSS y falla si cualquier
  regla de tarjeta declara un fondo distinto de `--surface`.
- **Acentos:** violeta (`--violet-soft`) es el acento por defecto de los
  badges, los chips de número y los estados de tarjeta; el turquesa
  queda reservado a la variante puntual `.badge--tech`, al anillo de
  foco `--focus-ring` y a los tokens decorativos; el coral `--cta`
  sigue reservado a los CTA (`.btn.primary`, `.cta`, `.review button`).
  Los estados hover de `.btn.ghost`, `.nav-toggle` y `.theme` usan
  violeta, no turquesa.
- **Iconografía:** la etiqueta de cada tarjeta de servicio y formato es
  ahora un `.badge` igual al de los pilares; los números de los pasos
  son chips violetas de 30px con la misma tipografía; la flecha de ruta
  mantiene 38px sobre un círculo violeta.
- **Títulos y descripciones:** `.need`, `.pillar` y `.project-copy`
  comparten el mismo ritmo (badge → `h3` con `margin:0` → descripción →
  acciones alineadas al fondo con `margin-top:auto`).
- **Botones y enlaces:** el control «Ver más» reutiliza `.btn.ghost`
  (`.btn ghost expand-toggle`) y hereda sus estados normalizados;
  `.nextstep`/`.project-link` comparten patrón (texto en tinta,
  subrayado en hover, `--focus-ring` en foco y `translateY(1px)` en
  active). `.chip`, `.review button` y las tarjetas (`.card:hover`,
  `.card:focus-within`) completan los estados hover/focus/active con
  transiciones comunes.
- **Coordinación:** se conservan sin cambios las ilustraciones de los
  pilares del Issue #31 y las muestras visuales del Issue #30.

## Portfolio y tarjetas de proyectos (Issue #46)

`index.html` renueva la sección `#proyectos` sin alterar el contenido de
cada proyecto:

- **Cuadrícula uniforme y adaptable:** `.projects` usa
  `repeat(auto-fit,minmax(min(100%,var(--project-col-min)),1fr))` con
  `align-items:stretch`, de modo que las columnas se calculan desde el
  ancho disponible (token `--project-col-min`, 320px) y las tarjetas de
  una fila mantienen igual altura; en ≤900px colapsa a una sola columna
  con el marcador compartido `.needs,.projects,.about{grid-template-columns:1fr}`.
- **Media con proporción constante:** el nuevo token `--media-ratio`
  (8/5) fija `aspect-ratio` en `.project-art`, que ahora es de sangrado
  completo (sin padding interior) con `border-bottom` de separación. La
  captura de la demo (1440×900 = 8/5) encaja sin recorte; el mockup del
  concepto (800×460) solo pierde ~4% por lado con el recorte central
  `object-fit:cover; object-position:center`, que nunca deforma la
  imagen. `width`/`height` declarados ahora coinciden con el tamaño real
  (1440×900; antes decía 1280×720).
- **Respaldo si la imagen falla:** `.project-art` tiene fondo neutro
  `var(--bg)` y el texto alternativo se estila en `--muted`/`--text-xs`,
  de modo que un error de carga deja un hueco neutro legible en lugar de
  un icono roto.
- **Jerarquía clara:** cada tarjeta presenta badge (categoría) → `h3`
  (nombre, con `text-wrap:balance`) → `p` (descripción en `--muted`) →
  `.project-link` (acción). `.project` es flex-column y `.project-copy`
  usa `flex:1`, así la acción queda anclada al fondo y las tarjetas de
  una misma fila alinean sus elementos aunque el texto varíe en largo.
- **Interacciones sutiles y accesibles:** el media hace un zoom de
  `scale(1.04)` en `.project:hover` y `.project:focus-within`, dentro de
  `@media (prefers-reduced-motion:no-preference)` para no afectar a quien
  pide movimiento reducido; se mantienen los estados heredados del
  patrón `.card` (borde violeta, sombra, elevación) y de `.project-link`.
- **Peso y carga:** la captura `desktop-screenshot.png` (1440×900,
  1.120.379 B) se reconvirtió a `desktop-screenshot.webp` (1440×900,
  179.264 B, calidad 85, diferencia media ~1,6/255 = 0,6%), un −84% de
  peso sin pérdida visible; el PNG original se eliminó al quedar sin
  referencias. Ambas imágenes declaran `loading="lazy"`,
  `decoding="async"` y sus dimensiones reales (sin CLS).
- **Conservación:** títulos, categorías (`Demo`/`Concepto`), descripciones,
  etiquetas (`CONCEPTO / PROTOTIPO NO PRODUCTIVO`) y destinos
  (demo externa con `target="_blank" rel="noopener"`, `#sumate`) quedan
  intactos; la captura se verifica con `check_issue46_portfolio`.

## Secciones informativas, contacto y footer (Issue #47)

`index.html` unifica las secciones informativas, el bloque de contacto y
el footer bajo un mismo sistema visual de bandas alternas:

- **Bandas alternas claro/azul profundo:** `.band-deep` se aplica a
  `#servicios`, `#contenido` y `#sumate` (fondo `--hero-bg`/azul
  profundo con texto claro), mientras `#soluciones`, `#proyectos` y
  `#nosotros` conservan la banda clara; la alternancia se conserva en
  móvil (≤900px) porque cada sección apila su contenido llevando su
  banda consigo.
- **Cabecera de sección unificada:** todas las secciones usan el mismo
  patrón `.section-head` (epígrafe `.eyebrow` + `h2` + `p` introductorio
  con el mismo ritmo de márgenes) con la escala tipográfica del Issue
  #43; desaparecen estilos de titular sueltos por sección.
- **Nueva sección `#nosotros`:** presenta el bloque institucional
  (quiénes somos / cómo trabajamos) con tarjetas que reutilizan el
  marcador compartido `.needs,.projects,.about{grid-template-columns:1fr}`
  y el patrón de tarjetas unificado del Issue #45.
- **Formulario de contacto validado:** un único `<form id="contact-form">`
  con validación puramente cliente (sin red): al enviar vacío o inválido
  marca los campos con `aria-invalid="true"` y mensajes `.field-error`,
  enfoca el primer error y anuncia el estado en un live region
  (`#cf-status` con `role="status"` y la clase `is-error`); con datos
  válidos muestra el estado de
  éxito `#cf-success` con un enlace `mailto:digital.support.geos@gmail.com?subject=…`
  que abre el cliente de correo del visitante. Ninguna petición XHR/Fetch
  sale de la página (verificado con captura de red en cero requests).
- **Footer rediseñado:** un solo `<footer>` con bloque de marca, columna
  de enlaces (`<ul class="footer-links">`, sin `<nav>` adicional que
  rompa el conteo de `check_issue13`), contacto directo (`mailto:`) y
  nota legal; conserva un único `<script>` inline sin `src`.
- **Responsive y accesibilidad:** foco visible por teclado en todos los
  controles (`:focus-visible`), contraste AA en estados de error
  (`--danger`) y textos secundarios (`--muted`), y un solo `<h1>`,
  `<header>`, `<nav>`, `<main>` y `<footer>` en todo el documento.
- **Verificación:** `scripts/verify_web.py` incorpora
  `check_issue47_sections` (ítem 26 de la docstring) que valida bandas,
  cabeceras, formulario único, footer y ausencia de marcadores
  prohibidos (analytics/cookies).

### Typography scale (Issue #43)

`index.html` declares a single typography scale in the `:root` token
block, so every heading and component uses tokens instead of ad-hoc
`px`/`rem` literals outside the token blocks:

| Token | Value | Use |
| --- | --- | --- |
| `--heading-1` | `clamp(2.5rem, 6vw, 4.5rem)` | `h1` |
| `--heading-2` | `clamp(1.8rem, 3.5vw, 2.6rem)` | `h2` |
| `--heading-3` | `1.35rem` | `h3` |
| `--heading-4` | `1.1rem` | `h4` |
| `--line-height-heading` | `1.15` | line-height for h1..h6 |
| `--line-height-body` | `1.5` | line-height for body copy and `.lead` |
| `--text-xs` | `0.75rem` | labels, badges, micro text |
| `--text-sm` | `0.875rem` | buttons, chips, links, secondary text |
| `--text-md` | `1.1rem` | lead text |
| `--text-lg` | `1.25rem` | larger emphasized text |

The heading sizes are fluid (`clamp`) for desktop/tablet, so no fixed
size overrides are needed in the responsive media queries; the previous
overrides (`.hero h1{font-size:44px}`, `.section-head h2{font-size:40px}`,
`.end h2{font-size:34px}`, `.section-head h2,.end h2{font-size:29px}`)
were removed and the base heading scale applies at every breakpoint.

## Tipografía (Issue #43)

`index.html` define una escala tipográfica única en el bloque `:root`
(tokens `--heading-1`..`--heading-4`, line-heights `--line-height-heading`
y `--line-height-body`, y textos `--text-xs`..`--text-lg`). Todas las
reglas de encabezados (`h1`..`h4`) y de componentes (botones, badges,
etiquetas, microcopy, tarjetas) usan estas variables; no quedan
literales de `font-size`/`line-height` fuera de los tokens.

| Token | Valor | Uso |
| --- | --- | --- |
| `--heading-1` | `clamp(2.5rem, 6vw, 4.5rem)` | `h1` (fluido en desktop/tablet) |
| `--heading-2` | `clamp(1.8rem, 3.5vw, 2.6rem)` | `h2` (fluido en desktop/tablet) |
| `--heading-3` | `1.35rem` | `h3` |
| `--heading-4` | `1.1rem` | `h4` |
| `--line-height-heading` | `1.15` | line-height de encabezados |
| `--line-height-body` | `1.5` | cuerpo, lead y textos de tarjeta |
| `--text-xs` | `0.75rem` | etiquetas, badges, microcopy |
| `--text-sm` | `0.875rem` | controles y enlaces de acción |
| `--text-md` | `1.1rem` | lead / textos destacados |
| `--text-lg` | `1.25rem` | textos de apoyo |

La familia de tipografía sigue siendo Bodoni BD BT (primera familia en
`--font-heading` y `--font-body`), sin Montserrat ni Inter.

## Logos

`index.html` integra el logotipo vectorial de GEOS Digital (Issue #34),
recreado a partir de la referencia original adjunta a la issue. El logo se
sirve desde los archivos locales del propio repositorio, sin hotlinks ni
dependencias externas:

- `logo.svg`: variante principal (símbolo con aro circular glossy
  violeta a magenta, cinta angular gruesa que conecta tres esferas
  volumétricas y chevron a la derecha; incluye el wordmark
  "GEOS Digital" y dimensiones 280×48).
- `logo-compact.svg`: variante compacta (misma geometría, sin brillos).
- `favicon.svg`: favicon SVG derivado del mismo símbolo (32×32).

El header y el footer referencian `logo.svg`; el selector de tema usa
`logo-compact.svg`. `favicon.svg` se declara en el `<head>` de
`index.html` con `rel="icon"`.

## Imagen OG (Issue #32)

`og-image.svg` es el asset local de la imagen social Open Graph: 1200×630,
basada en el logotipo aprobado en la Issue #26 y en la paleta de los
tokens. `index.html` la referencia con `og:image`, `og:image:width`,
`og:image:height`, `og:image:alt` y `twitter:card`/`twitter:image`, usando
la URL absoluta de GitHub Pages bajo `/iniciativa-digital/`.

## Muestras de contenido (Issue #30)

El showcase del Issue #11 (`#contenido`) incluye una muestra visual
local para cada formato editorial: `reel-sample.svg` (portada de Reel),
`carousel-sample.svg` (carrusel breve), `post-sample.svg` (post) y
`story-sample.svg` (historia). Son archivos SVG originales con el mismo
sistema de tokens, sin feeds, embeds ni scripts externos, y cada una
declara la etiqueta "Ejemplo ilustrativo".

## Auditoría final del rediseño (Issue #48)

Auditoría del estado integrado de `main` (SHA `96fcbb662b1bd3f190055db286a809f6ad88a14c`) sobre los criterios de la issue #48: revisión de móvil, tablet y escritorio en anchos representativos; corrección de desbordamientos, saltos de layout y alineaciones; contraste y foco visible en elementos interactivos; navegación por teclado y etiquetas accesibles; animaciones, transiciones y preferencia de movimiento reducido; optimización de imágenes y ausencia de cambios de layout durante la carga; verificación de navegación, formularios, CTAs y enlaces; comparación visual de las secciones.

Matriz de viewports (dimensiones exactas, viewport emulado en Chrome):

| Viewport | Dispositivo | Resultado |
| --- | --- | --- |
| 320×700 | móvil mínimo | sin desbordamiento horizontal |
| 360×800 | móvil | sin desbordamiento horizontal |
| 390×844 | móvil | sin desbordamiento horizontal |
| 768×1024 | tableta | sin desbordamiento horizontal |
| 1440×900 | escritorio | sin desbordamiento horizontal |

Capturas de evidencia (guardadas en la raíz del repositorio): `captura-issue48-desktop-1440x900.png`, `captura-issue48-mobile-390x844.png`, `captura-issue48-tablet-768x1024.png`, `captura-issue48-servicios.png`, `captura-issue48-proyectos.png`, `captura-issue48-contacto.png`.

Defectos encontrados y corregidos:

- Topbar desbordado en anchos ≤360px (el botón de tema y el logo compacto sobresalían del viewport). Corrección: en `@media(max-width:420px)` se oculta el tagline del logo (`.brand small{display:none}`) y el ancho del logo se reduce a 96px (`.brand-mark{width:96px}`).
- Las imágenes del logo no declaraban dimensiones (`width`/`height`), lo que permitía layout shift (CLS) al cargar la cabecera y el footer. Se añadieron las dimensiones reales: `logo.svg` 280×48 y `logo-compact.svg` 32×32.

Criterios verificados: sin desbordamientos en la matriz; contraste AA computado desde las variables CSS (tema oscuro y claro, ver `check_contrast`); foco visible por teclado (`:focus-visible` con `--focus-ring`); navegación por teclado (saltar al contenido, orden de foco, menú móvil con `aria-expanded`/`aria-controls`, cierre con Escape); etiquetas accesibles en todos los controles interactivos; estados hover/focus/active normalizados; `prefers-reduced-motion` anula animaciones y transiciones globalmente; imágenes con `loading`/`decoding` y dimensiones reales donde aplica; formulario de contacto con validación en el navegador, `aria-invalid`, mensajes de error y estado de éxito; enlaces internos resueltos y enlaces externos con `rel="noopener"`.

Verificación determinista: `python scripts/verify_web.py` imprime `OK`; `npm run check` ejecuta el mismo verificador y también imprime `OK`. El nuevo chequeo `check_issue48_final_audit` valida el topbar compacto en ≤420px y las dimensiones de los logos.

Trazabilidad: skills cargadas y usadas — `issueflow-verify` (comprobaciones deterministas), `issueflow-status` (contrato de estado), `superpowers-verification-before-completion` (evidencia antes de afirmar completitud). No hay subagentes (no disponibles para el executor); MCP usada para el navegador (emulación de viewport y mediciones DOM). `update-changelog` y `validate` se cargaron pero no aplicadas (el README no tiene tabla de changelog ni el flujo de planes del skill validate).

## Catálogo editorial de contenido (Issue #59)

El catálogo editorial de piezas vive en `content/catalog.manifest.json` y
usa `content/catalog.schema.json` como contrato estructural. Los ejemplos se
definen en `content/catalog.examples.json` y no representan permisos reales.

La taxonomía separa:

- origen: `site` / `external`;
- estados: `draft`, `in_review`, `approved`, `rejected`, `withdrawn`;
- publicación: `published`, `demo`, `concept`, `in_production`;
- autorizaciones independientes: `showcaseApproved` y `socialApproved`.

Assets y versiones contienen derechos, consentimiento y metadatos de
accesibilidad (alt text, captions y descripción). La aprobación en una
plataforma no implica aprobación en la otra. Cambios de contenido o asset
requieren revisar y renovar aprobaciones según su hash/version.

Validaciones:

- `python scripts/validate_content_catalog.py`
- `python scripts/test_issue59_catalog.py`
- `npm run check`

## Control editorial (Issue #63)

La página `editorial-control.html` es un fixture local: no está enlazada
desde el sitio público ni desplegada en Pages. Es un ejemplo local del flujo
editorial; reutiliza `content/catalog.manifest.json` y permite revisar estados,
autorizaciones independientes para showcase y redes, retirada de showcase e
invalidación por hash/version. No realiza envíos reales, no conecta APIs ni
publica contenido externo.

Validaciones específicas: `python scripts/test_issue63_editorial_control.py`,
`python scripts/verify_editorial_control.py` y
`python scripts/verify_web.py`. Consulte también la documentación en
docs/governance-target-model.md.

## Despliegue de Pages (allowlist)

Pages publica solo los archivos permitidos en el allowlist definido en
`scripts/build_pages.py`. Los archivos publicados en la raíz son:
`index.html`,
`privacidad.html`, `favicon.svg`, `logo.svg`, `logo-compact.svg`,
`og-image.svg`, `assistant-concept.svg`, `desktop-screenshot.webp`,
`pillar-assistant.svg`, `pillar-automation.svg`, `pillar-content.svg`,
`pillar-growth.svg`, `reel-sample.svg`, `carousel-sample.svg`,
`post-sample.svg` y `story-sample.svg`.

Además de la allowlist raíz, el artefacto conserva sus rutas anidadas
con las dependencias públicas que `index.html` carga en tiempo de
ejecución (Issue #74):

- `scripts/social-embeds.js` y `scripts/showcase-gallery.js`, los dos
  únicos scripts públicos.
- `content/catalog.manifest.json`, que en el artefacto es una
  **proyección pública** derivada del manifiesto editorial: solo piezas
  con `showcaseApproved=true` y solo los campos necesarios para
  renderizar (id, título, categorías, formatos, brief, demo, concepto y
  assets). Sin prompts, costes, job/asset IDs, QA, derechos,
  consentimientos, estados ni registros no aprobados. Si no hay piezas
  aprobadas, la proyección queda vacía y la galería muestra su estado
  vacío; nunca se filtra una pieza no aprobada como respaldo.
- `assets/`, con únicamente los archivos referenciados por esa
  proyección pública.

El build verifica el artefacto antes de publicar: si alguna
referencia local de HTML/CSS/JS apunta a un archivo ausente, si aparece
un archivo fuera de la allowlist pública (`editorial-control`,
fixtures, tests, manifiesto interno, capturas) o si la proyección
contiene campos internos, el build falla y Pages no se despliega.

Los archivos `editorial-control.html`, `editorial-control.js`,
`scripts/editorial-control.js`, `content/catalog.schema.json`,
`content/catalog.examples.json`, los tests (`scripts/test_*.py`), las
capturas, `README.md` y `package.json` no se publican: el artefacto no
los contiene. El modelo de gobernanza del control editorial está en
docs/governance-target-model.md.

Validaciones: `npm run test-pages-artifact` (artefacto construido,
referencias locales, proyección sanitizada y pruebas negativas) y
`npm run check`.

## Biblioteca local de demos (Issue #62)

La Issue #62 amplía el catálogo con formatos UGC, influencer, publicidad,
educación, 3D, animación y motion graphics. Cada pieza conserva brief, prompt,
estado de generación, QA, coste y job/asset de trazabilidad. Los datos son
sintéticos y reutilizados; no se consumen créditos ni se atribuyen derechos,
clientes o resultados reales.

`npm run build-demo-library` genera una preview local en `_demo_library/`.
Ese directorio no se publica y no se enlaza desde `index.html` hasta aprobación
específica. `npm run test-demo-library` verifica categorías, formatos,
trazabilidad, costes y assets.

## Galería multimedia (Issue #60)

La sección `#showcase-gallery` carga únicamente piezas con
`showcaseApproved=true`. Presenta filtros por categoría/formato, detalle
accesible en `<dialog>`, estados vacío/error y carga diferida de imágenes.
No ejecuta feeds ni integraciones sociales externas.

Validaciones específicas: `npm run test-gallery`, navegador real y
`npm run check`.

## Embeds sociales oficiales (Issue #61)

El detalle de galería admite URLs oficiales de YouTube, Instagram, TikTok y
LinkedIn mediante allowlist de hosts. YouTube usa el dominio no cookie; los
embeds se crean solo al abrir el detalle y con `loading=lazy`. Se conserva un
fallback externo con `noopener noreferrer`. No hay scraping, API privada,
tracking previo ni tokens expuestos.

Validaciones específicas: `npm run test-embeds` y `npm run check`.

# Trigger CI for PR #17 merge
# CI trigger
# CI trigger v2
# CI trigger v3

## Gate CI de artefacto + QA real antes de deploy (Issue #80)

El mismo gate reutilizable `.github/workflows/ci-gate.yml` (`workflow_call`)
se ejecuta en PR (`.github/workflows/pr-validation.yml`) y antes de desplegar
en Pages (`.github/workflows/pages.yml`). El gate:

1. construye el artefacto con `python3 scripts/build_pages.py --root . --out _site`;
2. ejecuta `python3 scripts/artifact_checker.py _site` (dependencias runtime,
   sin 404) y `npm run check` (tests y verificador);
3. sube el artefacto `pages-site-<sha>` y lo reutilizan los jobs de QA;
4. ejecuta Playwright Chromium + axe-core con
   `node scripts/qa/browser_qa.mjs --dist _site` sobre todas las paginas HTML
   del artefacto en escritorio (1440x900) y movil (390x844): render, consola
   sin errores, red sin 4xx/5xx propios, peticiones propias sin fallo y axe sin
   violaciones critical/serious;
5. ejecuta Lighthouse CI con `.lighthouserc.json` y la baseline documentada en
   `docs/lighthouse-baseline.md` (performance en `warn`, accessibility/best
   practices/SEO de portada en `error`, SEO de la privacidad en `warn` porque es
   borrador legal `noindex`).

Cada job de QA publica su informe como artefacto (`qa-browser-<sha>` y
`qa-lighthouse-<sha>`). El directorio oculto `.lighthouseci` se sube con
`include-hidden-files: true` y `if-no-files-found: error` para que un informe
Lighthouse ausente haga fallar el gate en lugar de pasar sin evidencia.

`.github/workflows/pages.yml` solo despliega con `needs: gate`, descargando el
artefacto exacto producido por el gate (`pages-site-<sha>`) y publicandolo en
`github-pages`; no reconstruye el sitio en el job de deploy. Despues del deploy,
el job `public-qa` ejecuta la misma QA de navegador contra la URL publicada
(`--url` + `--expected-sha`) y sube su informe como artefacto.
`pr-validation.yml` invoca exactamente el mismo gate reutilizable. Todas las
acciones de los workflows estan fijadas por SHA completo de 40 hex y los
permisos se limitan a `contents: read`, salvo `pages: write` + `id-token: write`
en el job `deploy`.

Comandos locales:

```sh
npm ci
npm run build-pages
npm run check-artifact
npm run check
npm run qa-browser
npm run qa-lighthouse
npm run test-issue80
```

Evidencias: informes de QA en `qa-report/browser/report.json` y
`qa-report/browser/summary.md` (capturas en `qa-report/browser/screenshots/`);
Lighthouse en `.lighthouseci/`; en CI se enlazan los artefactos
`pages-site-<sha>`, `qa-browser-<sha>`, `qa-lighthouse-<sha>` y
`qa-public-<sha>`. El diagnostico de `canonicalHealth=degraded` y su enlace al
seguimiento de IssueFlow estan en
`docs/canonical-health-2026-12-27.md`.
