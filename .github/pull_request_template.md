## Qué cambia y por qué

- Issue / fase:
- Tipo: <!-- feat | fix | docs | chore -->

## Evidencia (del HEAD actual; si haces push, actualízala)

| Prueba | Valor |
|---|---|
| SHA HEAD de esta PR | ` ` |
| CI (run + resultado) | |
| Artefacto `_site` construido + `artifact_checker` | |
| URL pública verificada (tras deploy) | |

- [ ] `python3 scripts/verify_web.py` OK
- [ ] `python3 scripts/build_pages.py --root . --out _site` + `python3 scripts/artifact_checker.py _site` OK (sin dependencias runtime rotas)
- [ ] QA visual/funcional del criterio de aceptación (describe qué viste):
- [ ] Sin secretos ni datos personales en el diff
- [ ] Cierre de issue solo con evidencia del artefacto desplegado (SHA desplegado = SHA mergeado)
