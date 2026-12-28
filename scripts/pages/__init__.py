"""Construcción del artefacto público de GitHub Pages (Issue #84/#82).

Responsabilidades separadas:
- allowlist: inventario público y gate de rutas prohibidas.
- references: resolución de referencias locales del artefacto.
- artifact: verificación fail-closed del artefacto construido y anti-fugas.
- builder: orquestación del build y CLI.

La proyección pública del catálogo y los scripts del showcase se retiraron
en la Issue #82; el catálogo sigue existiendo solo como fuente interna.
"""
