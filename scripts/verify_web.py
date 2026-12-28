#!/usr/bin/env python3
"""Verificador principal de la web pública (entrada compatible).

Desde el Issue #84 el verificador está troceado por responsabilidad en
`scripts/verifiers/`:

- `site_checks`: marca, metadatos, portada, redes, IA, calidad y contraste.
- `editorial_checks`: catálogo (#59), control editorial (#63) y gobernanza (#69).
- `publish_checks`: artefacto Pages (#74) y checker runtime (#75).
- `hygiene_checks`: evidencia de QA fuera de raíz y gate anti-filtración (#84).

Salida: OK o lista de fallos, código 1. `npm run check` ejecuta además los
tests independientes de cada responsabilidad.
"""

from __future__ import annotations

import sys

from verifiers.editorial_checks import (
    check_issue59_catalog,
    check_issue63_editorial_control,
    check_issue69_governance,
)
from verifiers.hygiene_checks import check_issue84_repo_hygiene
from verifiers.publish_checks import (
    check_issue74_pages_artifact,
    check_issue75_artifact_checker,
    check_pages_publication,
)
from verifiers.site_checks import (
    check_ai_readable,
    check_brand,
    check_cards,
    check_contrast,
    check_examples,
    check_hero,
    check_metadata,
    check_no_invented_claims,
    check_privacy,
    check_quality,
    check_socials,
    check_tracking,
)

CHECKS = (
    check_brand,
    check_examples,
    check_metadata,
    check_tracking,
    check_privacy,
    check_hero,
    check_cards,
    check_socials,
    check_ai_readable,
    check_no_invented_claims,
    check_quality,
    check_contrast,
    check_issue59_catalog,
    check_issue63_editorial_control,
    check_issue69_governance,
    check_issue74_pages_artifact,
    check_issue75_artifact_checker,
    check_pages_publication,
    check_issue84_repo_hygiene,
)


def main() -> int:
    failures: list[str] = []
    for check in CHECKS:
        check(failures)
    if failures:
        for failure in failures:
            print(f"FALLO: {failure}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
