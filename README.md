# Iniciativa Digital

## Pull request validation

Before opening or updating a pull request, run the existing repository verifier:

```sh
python3 scripts/verify_web.py
```

The command prints `OK` when the public-site checks pass and returns a nonzero status if it finds a verification failure.

## Operación del repositorio (Issue #84)

La raíz contiene únicamente los assets del sitio público y la entrada del
proyecto; la evidencia de QA y el trabajo interno viven fuera de la raíz:

| Ruta | Responsabilidad | Publicada en Pages |
| --- | --- | --- |
| `index.html`, `privacidad.html`, `*.svg`, `desktop-screenshot.webp`, `llms.txt`, `robots.txt` | Sitio público (allowlist plana en `scripts/pages/allowlist.py`) | Sí |
| `scripts/pages/` | Build de Pages: `allowlist`, `references`, `artifact`, `builder` | No |
| `scripts/build_pages.py` | Entrada compatible del build (reexporta `scripts/pages/`) | No |
| `scripts/verifiers/` | Verificadores troceados: `site_checks`, `editorial_checks`, `publish_checks`, `hygiene_checks` | No |
| `scripts/verify_web.py` | Entrada compatible que ejecuta todos los checks | No |
| `content/` | Catálogo editorial interno sintético (`catalog.manifest.json`, schema y ejemplos) | No (retirado en Issue #82) |
| `internal/editorial-control/` | Demo editorial local (`DEMO LOCAL`), separada del sitio | No, bloqueada por gate |
| `docs/evidence/qa/` | Capturas y artefactos de QA; mapa histórico en `docs/evidence/README.md` | No |

### Build

```sh
npm run check
python scripts/build_pages.py --root . --out _site
python scripts/artifact_checker.py _site
```

`build_pages.py` construye `_site/` en dos gate fail-closed: primero valida
que la allowlist solo contenga archivos planos permitidos (nunca `internal/`,
`docs/`, `editorial-control*` ni `captura-*`), y después verifica el
artefacto completo: archivos exactos iguales a la allowlist, ausencia de
runtime/catálogo retirado, referencias locales resueltas y ausencia de tokens
o identificadores del catálogo interno. Si algo falla, el build termina con
código distinto de cero y `_site` no debe subirse. Para previsualizar la
biblioteca local de demos (nunca pública): `npm run build-demo-library`.

### Gate

```sh
npm run check          # todos los tests + verify_web.py + gate de higiene
python scripts/verify_web.py
npm run test-hygiene    # separación QA/demo editorial y pruebas negativas
npm run test-pages-artifact
```

El gate de higiene (`scripts/test_issue84_hygiene_gate.py`) falla si aparecen
capturas de QA en la raíz, si la demo editorial vuelve a la raíz o a `scripts/`,
si `verify_web.py`/`build_pages.py` vuelven a ser monolíticos, o si un intento
de incluir `editorial-control` o `captura-*` en la allowlist o en el artefacto
no es rechazado. Todos los cambios que afecten a la web pública deben pasar
`npm run check` antes de abrir o actualizar una PR.

### Deploy

`.github/workflows/pages.yml` se ejecuta en `push` a `main` y en
`workflow_dispatch`: hace checkout, ejecuta
`python3 scripts/build_pages.py --root . --out _site` y sube **solo** `_site`
con `actions/upload-pages-artifact@v4` + `actions/deploy-pages@v4`. Nunca se
sube el repositorio completo (`path: .` está prohibido por el gate). No hay
despliegues manuales desde sesiones de trabajo: la publicación ocurre al
fusionar en `main` mediante el pipeline autorizado.

### Rollback

Para revertir una publicación, abrir una PR que revierta el commit de `main`
que introdujo el cambio (o el conjunto de commits del despliegue), ejecutar
`npm run check` sobre ese estado y dejar que el workflow de Pages reconstruya
y despliegue `_site` desde `main`. Si se necesita reejecutar el despliegue del
SHA ya publicado, usar `workflow_dispatch` sobre ese commit. Nunca usar
`force-push` ni borrar historial: las capturas históricas y sus enlaces se
conservan en `docs/evidence/qa/` y en el historial de Git.

### Cómo añadir contenido real

1. Colocar el asset real en la raíz (o en la ruta pública prevista) y
   comprobar que tiene derechos, consentimiento y accesibilidad documentados.
   No inventar clientes, derechos, consentimientos ni datos legales.
2. Registrar la pieza en `content/catalog.manifest.json` con su estado,
   versiones y `rights`/`consent`/`accessibility`. El catálogo actual es
   sintético (`metadata.synthetic: true`): ninguna pieza puede activar
   `showcaseApproved: true` ni `socialApproved: true` sin rights/consent
   verificables y autorización humana explícita. Las aprobaciones son
   independientes y ninguna implica la otra.
3. Si el asset debe servirse desde la raíz pública, añadir **solo** su nombre
   plano a `ALLOWLIST` en `scripts/pages/allowlist.py`. La demo editorial de
   `internal/editorial-control/` y las capturas de QA jamás entran ahí.
4. Ejecutar `npm run check` (incluye validación de catálogo, gobernanza,
   gate anti-fugas de retirada, checker de artefacto y gate de higiene) y revisar
   el diff de `_site` antes de la PR. Publicar contenido es una decisión
   separada y requiere aprobación humana.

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

Capturas de evidencia (guardadas en `docs/evidence/qa/`, fuera de la raíz desde Issue #84; mapa de rutas históricas en `docs/evidence/README.md`): `docs/evidence/qa/captura-issue48-desktop-1440x900.png`, `docs/evidence/qa/captura-issue48-mobile-390x844.png`, `docs/evidence/qa/captura-issue48-tablet-768x1024.png`, `docs/evidence/qa/captura-issue48-servicios.png`, `docs/evidence/qa/captura-issue48-proyectos.png`, `docs/evidence/qa/captura-issue48-contacto.png`.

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

La página `internal/editorial-control/editorial-control.html` es un fixture
local separado físicamente del sitio público desde el Issue #84: no está
enlazada desde `index.html`, vive fuera de la allowlist y no puede
desplegarse en Pages (gate probado en
`scripts/test_issue84_hygiene_gate.py`). Es un ejemplo local del flujo
editorial; reutiliza `content/catalog.manifest.json` y permite revisar estados,
autorizaciones independientes para showcase y redes, retirada de showcase e
invalidación por hash/version. No realiza envíos reales, no conecta APIs ni
publica contenido externo.

Validaciones específicas: `python scripts/test_issue63_editorial_control.py`,
`python scripts/verify_editorial_control.py` y
`python scripts/verify_web.py`. Consulte también la documentación en
`internal/editorial-control/README.md` y `docs/governance-target-model.md`.

## Despliegue de Pages (allowlist, Issue #74)

Pages publica solo los archivos permitidos en el allowlist definido en
`scripts/pages/allowlist.py` (reexportado por `scripts/build_pages.py`, entrada
compatible del workflow). Los archivos publicados en la raíz son:
`index.html`,
`privacidad.html`, `favicon.svg`, `logo.svg`, `logo-compact.svg`,
`og-image.svg`, `assistant-concept.svg`, `desktop-screenshot.webp`,
`pillar-assistant.svg`, `pillar-automation.svg`, `pillar-content.svg`,
`pillar-growth.svg`, `reel-sample.svg`, `carousel-sample.svg`,
`post-sample.svg` y `story-sample.svg`.

Desde la Issue #82 **no hay dependencias anidadas en el artefacto**: la
portada no carga scripts externos y el showcase, sus embeds y la proyección
pública del catálogo se retiraron por completo (`scripts/showcase-gallery.js`,
`scripts/social-embeds.js`, `content/catalog.manifest.json` y `assets/`).

El build verifica el artefacto antes de publicar: si alguna
referencia local de HTML/CSS/JS apunta a un archivo ausente, si aparece
un archivo fuera de la allowlist plana (`scripts/`, `content/`, `assets/`,
`editorial-control`, fixtures, tests, capturas) o si algún texto del
artefacto contiene tokens o identificadores del catálogo interno, el build
falla y Pages no se despliega.

Los archivos de `internal/editorial-control/` (`editorial-control.html` y
`editorial-control.js`, antiguamente en la raíz y en `scripts/`),
`content/catalog.schema.json`, `content/catalog.examples.json`, los tests
(`scripts/test_*.py`), las capturas en `docs/evidence/qa/`, `README.md` y
`package.json` no se publican: el artefacto no los contiene y el gate
fail-closed rechaza cualquier intento de añadirlos a la allowlist o al
artefacto. El modelo de gobernanza del control editorial está en
`docs/governance-target-model.md`.

Validaciones: `npm run test-pages-artifact`, `npm run test-hygiene` (artefacto
construido, referencias locales, retirada del showcase, evidencia fuera de
raíz, demo editorial aislada y pruebas negativas de filtración) y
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

## Retirada del showcase público (Issue #82)

**Decisión registrada:** retirada completa del runtime y del catálogo público
no usado, en lugar de publicar un showcase sin derechos verificables.

Inventario verificado en `content/catalog.manifest.json` (12 piezas, 10
assets): `metadata.synthetic: true`, `rights.license` = «ejemplo ilustrativo
(datos sintéticos)», `consent.required: false` y ninguna pieza con derechos,
consentimiento ni autorización de exhibición reales. La única pieza que
declaraba `showcaseApproved: true` (`post-geos`, sintética) pasó a
`state: withdrawn`, `published: false`, `showcaseApproved: false`.

Alcance de la retirada:

- Eliminados `scripts/showcase-gallery.js`, `scripts/social-embeds.js` y
  `scripts/pages/catalog_projection.py`: ninguno era cargado por `index.html`.
- `_site/` publica únicamente la allowlist plana: sin `scripts/`, sin
  `content/catalog.manifest.json`, sin `assets/` proyectados.
- El catálogo sintético y la demo editorial local
  (`internal/editorial-control/`) permanecen como herramientas internas,
  separadas del sitio público por el gate fail-closed.
- Los tests `test_issue60_gallery.py`, `test_issue61_embeds.py`,
  `test_issue74_pages_artifact.py`, `test_artifact_checker.py` y
  `test_issue84_hygiene_gate.py` verifican la retirada y conservan (y
  refuerzan) el gate anti-fugas con pruebas negativas.

Requisitos para rehabilitar un showcase en el futuro (decisión humana
separada): piezas reales con derechos y consentimiento verificables, campos
públicos mínimos, embeds oficiales con fallback probado en navegador y
evidencia de QA enlazada al SHA publicado. Ningún ejemplo ficticio se
presenta como cliente real; las demos locales siguen declaradas como tales.

Evidencia de QA del artefacto construido (capturas desktop/móvil y alcance
de la QA pública por SHA): `docs/evidence/README.md`.

Validaciones específicas: `npm run test-gallery`, `npm run test-embeds`,
`npm run test-pages-artifact`, `npm run test-hygiene` y `npm run check`.

# Trigger CI for PR #17 merge
# CI trigger
# CI trigger v2
# CI trigger v3
