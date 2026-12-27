# Modelo de gobierno del control editorial (Issue #69)

Documentación del modelo de gobernanza del control editorial real, derivado de la separación del control editorial (demo local) de la web pública.

## Contexto (#69)

El auditor encontró que el control editorial entregado para #63 es una demo ficticia local, erróneamente enlazada desde el pie de página público.

## Decisión de contención

- `internal/editorial-control/editorial-control.html` y `internal/editorial-control/editorial-control.js` permanecen en el repositorio como fixtures locales únicamente (separados físicamente del sitio desde Issue #84): no están enlazados desde `index.html`, están excluidos de la publicación en Pages (allowlist explícita en `scripts/pages/allowlist.py`) y un gate con pruebas negativas bloquea cualquier intento de publicarlos.

## Arquitectura objetivo del control editorial real

- GitHub Pages es estática y no puede hacer cumplir autenticación, roles ni almacenamiento compartido/append-only de decisiones.
- El flujo real requiere un servidor autorizado autenticado (o un proceso de aprobación de PR firmado/verificable) con identidad Owner, roles/permisos mínimos, y un rastro de auditoría.
- Los permisos de exhibición (showcase) y de publicación social permanecen independientes (banderas de aprobación separadas).
- Las decisiones están vinculadas al SHA-256 completo de la versión exacta del contenido y de cada activo.
- Cualquier cambio en el contenido, las metadatos o los activos invalida las aprobaciones almacenadas.
- La retirada bloquea la exposición en el próximo build/deploy y deja evidencia (quién/quándo) en el registro de decisión.
