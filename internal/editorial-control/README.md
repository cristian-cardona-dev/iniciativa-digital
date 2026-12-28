# Control editorial (fixture local, no público)

Esta carpeta contiene la demo editorial del Issue #63 separada físicamente del
sitio público desde el Issue #84:

- `editorial-control.html`: interfaz local con aviso `DEMO LOCAL`.
- `editorial-control.js`: decisiones ficticias en `localStorage`; no llama APIs
  reales, no publica contenido y calcula hashes de versión con WebCrypto.

Rutas históricas movidas conservando el historial de Git:

| Ruta histórica | Ruta actual |
| --- | --- |
| `editorial-control.html` | `internal/editorial-control/editorial-control.html` |
| `scripts/editorial-control.js` | `internal/editorial-control/editorial-control.js` |

Uso local (solo desde la raíz del repositorio, sin despliegue):

```sh
python3 -m http.server 8000
# abrir http://127.0.0.1:8000/internal/editorial-control/editorial-control.html
```

El HTML carga `editorial-control.js` desde esta misma carpeta y el manifiesto
editorial interno desde `../../content/catalog.manifest.json`.

Ningún archivo bajo `internal/` puede entrar en `scripts/build_pages.py`: la
allowlist solo admite nombres de archivo planos en la raíz, excluye `internal/`
y el gate de publicación falla si aparece `editorial-control` o `internal/` en
el artefacto. Ver `scripts/test_issue84_hygiene_gate.py`.
