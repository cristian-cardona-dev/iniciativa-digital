"""Construcción del artefacto público de GitHub Pages (Issue #84).

Responsabilidades separadas:
- allowlist: inventario público y gate de rutas prohibidas.
- catalog_projection: proyección sanitizada del catálogo editorial.
- references: resolución de referencias locales del artefacto.
- artifact: verificación fail-closed del artefacto construido.
- builder: orquestación del build y CLI.
"""
