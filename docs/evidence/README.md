# Evidencia de QA (Issue #84)

Las capturas de QA y artefactos de verificación viven fuera de la raíz del
repositorio, en `docs/evidence/qa/`. `docs/` está excluido del artefacto
público de GitHub Pages (allowlist en `scripts/pages/allowlist.py`).

Los archivos se movieron desde la raíz del repositorio conservando el
historial de Git (los blobs originales y sus commits siguen disponibles);
la tabla sirve de mapa para cualquier enlace histórico a la ruta antigua.

| Ruta histórica (raíz) | Ruta actual |
| --- | --- |
| `captura-editorial-desktop-1440x900.png` | `docs/evidence/qa/captura-editorial-desktop-1440x900.png` |
| `captura-editorial-mobile-390x844.png` | `docs/evidence/qa/captura-editorial-mobile-390x844.png` |
| `captura-footer-mobile-390x844.png` | `docs/evidence/qa/captura-footer-mobile-390x844.png` |
| `captura-formulario-desktop-1440x900.png` | `docs/evidence/qa/captura-formulario-desktop-1440x900.png` |
| `captura-formulario-error-1440x900.png` | `docs/evidence/qa/captura-formulario-error-1440x900.png` |
| `captura-formulario-exito-1440x900.png` | `docs/evidence/qa/captura-formulario-exito-1440x900.png` |
| `captura-issue48-contacto.png` | `docs/evidence/qa/captura-issue48-contacto.png` |
| `captura-issue48-desktop-1440x900.png` | `docs/evidence/qa/captura-issue48-desktop-1440x900.png` |
| `captura-issue48-mobile-390x844.png` | `docs/evidence/qa/captura-issue48-mobile-390x844.png` |
| `captura-issue48-proyectos.png` | `docs/evidence/qa/captura-issue48-proyectos.png` |
| `captura-issue48-servicios.png` | `docs/evidence/qa/captura-issue48-servicios.png` |
| `captura-issue48-tablet-768x1024.png` | `docs/evidence/qa/captura-issue48-tablet-768x1024.png` |
| `captura-proyecto-1-marea-desktop-1440x900.png` | `docs/evidence/qa/captura-proyecto-1-marea-desktop-1440x900.png` |
| `captura-proyecto-1-marea-imagen-fallida-1440x900.png` | `docs/evidence/qa/captura-proyecto-1-marea-imagen-fallida-1440x900.png` |
| `captura-proyecto-1-marea-mobile-390x844.png` | `docs/evidence/qa/captura-proyecto-1-marea-mobile-390x844.png` |
| `captura-proyecto-2-asistente-desktop-1440x900.png` | `docs/evidence/qa/captura-proyecto-2-asistente-desktop-1440x900.png` |
| `captura-proyecto-2-asistente-mobile-390x844.png` | `docs/evidence/qa/captura-proyecto-2-asistente-mobile-390x844.png` |
| `captura-secciones-desktop-1440x900.png` | `docs/evidence/qa/captura-secciones-desktop-1440x900.png` |
| `captura-secciones-mobile-390x844.png` | `docs/evidence/qa/captura-secciones-mobile-390x844.png` |
| `desktop-1440x900.png` | `docs/evidence/qa/desktop-1440x900.png` |
| `mobile-390x844.png` | `docs/evidence/qa/mobile-390x844.png` |

Los directorios `_site/`, `_demo_library/` y `_e2e/` son generados y están
ignorados en `.gitignore`; nunca forman parte de la evidencia versionada.

## Retirada del showcase (Issue #82)

Capturas del artefacto `_site` construido desde el HEAD de la PR
(`python scripts/build_pages.py --root . --out _site` +
`python scripts/artifact_checker.py _site` → OK: 23 archivos, 7 referencias
runtime), en navegador Chromium headless (Playwright) sobre servidor local
de `_site` (`index.html` y `privacidad.html` HTTP 200, cero errores de
consola/página, cero peticiones a `scripts/`, `content/` ni `assets/`, cero
scripts externos, sin desbordamiento horizontal a 1440×900 y 390×844 y textos
de demo honestamente etiquetados):

- `docs/evidence/qa/captura-issue82-retirada-desktop-1440x900.png`
- `docs/evidence/qa/captura-issue82-retirada-mobile-390x844.png`

La QA de la URL pública por SHA se realiza una vez fusionado el commit en
`main` y desplegado por `.github/workflows/pages.yml` (la publicación es una
decisión del pipeline autorizado, no de esta sesión).
