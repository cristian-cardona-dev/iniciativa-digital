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
and `.nav-cta`, `.card` (applied to `.need`, `.path`, `.project`, `.demo`,
`.agreement`), `.badge`, `.section-head`, `.cta`, the `.glass` modifier and
the restrained `.wave` primitive.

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

# Trigger CI for PR #17 merge
# CI trigger
# CI trigger v2
# CI trigger v3
