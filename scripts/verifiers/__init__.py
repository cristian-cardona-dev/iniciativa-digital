"""Verificadores del repositorio troceados por responsabilidad (Issue #84).

- site_checks: portada pública, marca, metadatos, accesibilidad y contraste.
- editorial_checks: catálogo, control editorial y gobernanza (#59/#63/#69).
- publish_checks: artefacto de Pages y checker (#74/#75).
- hygiene_checks: separación de QA/demo editorial y gate de publicación (#84).
"""

from . import editorial_checks, hygiene_checks, publish_checks, site_checks

__all__ = [
    "site_checks",
    "editorial_checks",
    "publish_checks",
    "hygiene_checks",
]
