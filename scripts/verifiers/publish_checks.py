#!/usr/bin/env python3
"""Verificaciones de artefacto de Pages y publicación (#74/#75)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def check_issue74_pages_artifact(failures: list[str]) -> None:
    """Issue #74: el artefacto de Pages debe construirse autocontenido.

    Ejecuta el test independiente que valida rutas anidadas, dependencias
    locales, la proyección pública sanitizada del catálogo y la ausencia
    de contenido interno en el artefacto.
    """
    test_py = ROOT / "scripts" / "test_issue74_pages_artifact.py"
    if not test_py.exists():
        failures.append("Check #74: falta scripts/test_issue74_pages_artifact.py")
        return
    result = subprocess.run(
        [sys.executable, str(test_py)],
        capture_output=True,
        text=True,
        cwd=str(ROOT),
        timeout=300,
    )
    if result.returncode != 0:
        output = (result.stdout + result.stderr).strip().replace("\n", " | ")
        failures.append(f"Check #74: test_issue74_pages_artifact.py fallo: {output[:700]}")


def check_issue75_artifact_checker(failures: list[str]) -> None:
    """Issue #75: el checker de artefacto queda cableado en la verificación.

    Ejecuta los tests del checker (incluido el caso real de la galería
    rota en Pages) y comprueba el artefacto construido con build_pages.py:
    toda dependencia runtime referenciada debe existir en el artefacto.
    """
    test_py = ROOT / "scripts" / "test_artifact_checker.py"
    checker_py = ROOT / "scripts" / "artifact_checker.py"
    build_py = ROOT / "scripts" / "build_pages.py"
    for required in (test_py, checker_py, build_py):
        if not required.exists():
            failures.append(f"Check #75: falta {required.relative_to(ROOT)}")
            return
    result = subprocess.run(
        [sys.executable, str(test_py)],
        capture_output=True, text=True, cwd=str(ROOT), timeout=300,
    )
    if result.returncode != 0:
        output = (result.stdout + result.stderr).strip().replace("\n", " | ")
        failures.append(f"Check #75: test_artifact_checker.py fallo: {output[:700]}")
        return
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "_site"
        build = subprocess.run(
            [sys.executable, str(build_py), "--out", str(out)],
            capture_output=True, text=True, cwd=str(ROOT), timeout=300,
        )
        if build.returncode != 0:
            output = (build.stdout + build.stderr).strip().replace("\n", " | ")
            failures.append(f"Check #75: build_pages.py fallo: {output[:700]}")
            return
        check = subprocess.run(
            [sys.executable, str(checker_py), str(out)],
            capture_output=True, text=True, cwd=str(ROOT), timeout=300,
        )
        if check.returncode != 0:
            output = (check.stdout + check.stderr).strip().replace("\n", " | ")
            failures.append(f"Check #75: artifact_checker fallo: {output[:700]}")


def check_pages_publication(failures: list[str]) -> None:
    """Pages must redeploy on every merge/push to main and remain manual."""
    workflow = ROOT / ".github" / "workflows" / "pages.yml"
    if not workflow.exists():
        failures.append("FALLO: falta .github/workflows/pages.yml")
        return
    text = workflow.read_text(encoding="utf-8")
    if "push:" not in text:
        failures.append("FALLO: Pages no tiene trigger push a main")
    if "branches: [main]" not in text:
        failures.append("FALLO: el trigger push de Pages debe limitarse a main")
    if "workflow_dispatch:" not in text:
        failures.append("FALLO: Pages debe conservar el despliegue manual")
