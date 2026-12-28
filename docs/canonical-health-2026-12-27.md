# Diagnostico canonicalHealth=degraded (Issue #80)

Fecha: 2026-12-27. Repositorio canonico local:
`C:\Users\CARDONA\AppData\Local\Temp\opencode\iniciativa-digital-mission`.

## Senal observada

El probe de salud del bridge (`probeCanonicalDirectoryCached`, usado por
`canonicalRepositories` en `packages/opencode-bridge/src/index.ts`) ejecuta:

1. `git rev-parse --show-toplevel` -> OK (`status 0`).
2. `git for-each-ref` -> OK (`status 0`, refs inventariadas).
3. `git rev-list --objects --all --missing=print` -> devuelve 6 objetos
   marcados con `?` (faltantes).

`canonicalHealth` se calcula como `degraded` si algun probe no esta OK. El
estado actual sigue siendo `degraded` y la causa esta acotada al inventario
de objetos alcanzables desde refs locales antiguas, no a `main`.

## Objetos faltantes (6)

- `95d2cacb279714482594df9e0928f704facabcbe` (commit, PR #23)
- `8ccf255d1f8b328ca330fa8915b548aeeaa8b177` (tree)
- `777b07d2bc8580c13dac6a46131e3c6f87607b70`
- `158a9b4150b8e035424f95e8c8942a9d11145acb`
- `31970c2600689ef643919373185333bbae3eb57c`
- `78e44d6967d4acd3c560abd72452837abf731116` (commit, PR #16)

`git cat-file -t <sha>` devuelve `could not get object info` para los seis.

## Alcance: refs afectadas

- `refs/heads/issueflow/1453786090/{12,13,26,27,28,29,30,31,32,34,40,41,42}`
  y `refs/remotes/origin/issueflow/1453786090/12/...` junto con
  `refs/remotes/pull/{24,25,33,35}`: 5 objetos faltantes (cadena de PR #23).
- `refs/remotes/origin/issueflow/1453786090/8/gen1-2026-12-12T22-58-48` y
  `refs/remotes/pull/15`: 1 objeto faltante (`78e44d6`, PR #16).

## Comprobacion de ramas activas

| Ref | Objetos recorridos | Faltantes |
| --- | --- | --- |
| `refs/heads/main` (`b19e51d`) | 142 | 0 |
| `HEAD` (worktree sobre `main`) | 142 | 0 |
| `refs/remotes/origin/main` (`a18df78`) | 339 | 0 |
| `refs/heads/issueflow/1453786090/80/gen1-2026-12-26T21-50-30` | 339 | 0 |

## Causa raiz

1. El repo canonico es shallow (`.git/shallow` contiene
   `1c2830cd...` y `f1317520...`) y conserva refs locales/remotas de ramas
   antiguas de ciclos anteriores (`issueflow/*`, `pull/*`).
2. Esas refs apuntan a commits/trees cuyo historial no esta en el object store
   local; los objetos fueron podados o nunca se descargaron completos. El
   intento de empaquetado `objects/pack/missing-objects.{pack,idx,rev}` existe
   (mtime 2026-12-22/23) pero no contiene los 6 objetos faltantes; ademas hay
   un `pack-1b94...pack` sin `.idx` (`count-objects` reporta `garbage: 1`).
3. El probe del orquestador recorre `--all`, por lo que incluye esas refs
   obsoletas y marca `canonicalHealth=degraded` aunque `main`, `origin/main` y
   la rama activa tienen conectividad completa (0 faltantes).

No hay evidencia de dano en `main` ni en el artefacto de Pages; el defecto de
senal es del inventario de refs obsoletas en el repo canonico y del alcance
`--all` del probe.

## Accion y seguimiento

- No se borraron refs ni objetos del repo canonico en esta sesion (requiere
  decision del propietario del orquestador).
- Seguimiento en IssueFlow: https://github.com/cristian-cardona-dev/issueflow/issues/39
  (hardening del health probe del repositorio canonico, Causa12). Recomendacion:
  podar refs obsoletas (`refs/remotes/pull/*` y ramas `issueflow/*` terminadas)
  o limitar el probe a refs activas (`main` + rama del ciclo), y verificar
  conectividad de `main` antes de propagar `degraded`.
- Comando de verificacion reproducible:
  `git -C <canonical> rev-list --objects --all --missing=print`.
