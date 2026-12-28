# Lighthouse CI baseline (Issue #80)

Fecha de medicion: 2026-12-27. Entorno local: worktree del repositorio en Windows,
Chromium headless, `preset: desktop` de Lighthouse CI sobre el artefacto
construido por `python scripts/build_pages.py --root . --out _site`.

El gate `ci-gate.yml` ejecuta `npx lhci autorun --config=.lighthouserc.json`
contra las dos paginas HTML del artefacto (`index.html` y `privacidad.html`).
Los informes HTML/JSON de cada ejecucion se publican como artefacto
`qa-lighthouse-<sha>` (retencion 7 dias).

## Baseline medida

| Pagina | Performance | Accessibility | Best practices | SEO |
| --- | --- | --- | --- | --- |
| `index.html` | 0.90 en la mejor ejecucion local; 0.73 y 0.77 en ejecuciones con TBT variable (590 ms / valle del runner) | 1.00 | 1.00 | 1.00 |
| `privacidad.html` | 1.00 | 1.00 | 1.00 | 0.54 |

## Presupuestos y estado real

- **Accessibility** (`error`, minScore 0.95), **Best practices** (`error`,
  minScore 0.95) y **SEO de `index.html`** (`error`, minScore 0.95): el gate
  falla si bajan del presupuesto.
- **Performance** (`warn`, minScore 0.90): queda como aviso, no como error,
  porque la metrica local varia con la carga del runner (TBT). El baseline
  queda registrado arriba y en el informe de cada ejecucion; no se oculta un
  resultado bajo.
- **SEO de `privacidad.html`**: se mantiene en `warn` (minScore 0.90) y el
  score real 0.54 se documenta sin fingir verde. La pagina es un borrador legal
  con `noindex,follow` intencional y placeholders `[pendiente de definir]`;
  no se modifico su contenido legal ni se anadio `meta description` porque
  requiere revision legal. Cuando se apruebe el texto legal, se actualizara el
  baseline.

## Correcciones de baseline aplicadas en esta fase

- `index.html`: enlace de marca sin `aria-label` redundante y nombre accesible
  preservado en movil con patron visualmente oculto (corrige axe
  `label-content-name-mismatch` / `link-name`).
- `privacidad.html`: enlace `#615cff` -> `#5a54f0` sobre `#f4f6ff` (contraste
  4.34 -> 4.92, axe `color-contrast`); `link rel="icon"` al `favicon.svg` local
  (elimina 404 de `/favicon.ico`). Sin cambios de texto legal.
