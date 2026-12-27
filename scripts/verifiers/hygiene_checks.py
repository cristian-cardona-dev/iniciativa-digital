#!/usr/bin/env python3
"""Higiene del repo y separación demo editorial / sitio público (Issue #84)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def check_issue84_repo_hygiene(failures: list[str]) -> None:
    """Evidencia de QA fuera de raíz y demo editorial aislada con gate."""
    for path in sorted(ROOT.glob("captura-*.png")):
        failures.append(f"higiene: captura de QA en la raíz: {path.name}")
    for name in ("desktop-1440x900.png", "mobile-390x844.png"):
        if (ROOT / name).exists():
            failures.append(f"higiene: captura de QA en la raíz: {name}")
    for name in ("editorial-control.html", "editorial-control.js"):
        if (ROOT / name).exists():
            failures.append(f"higiene: demo editorial en la raíz: {name}")
    if (ROOT / "scripts" / "editorial-control.js").exists():
        failures.append("higiene: demo editorial en scripts/ (debe estar en internal/editorial-control/)")

    qa_dir = ROOT / "docs" / "evidence" / "qa"
    if not qa_dir.is_dir() or len(list(qa_dir.glob("*.png"))) < 20:
        failures.append("higiene: faltan capturas de QA en docs/evidence/qa/")

    # Gate de publicación con pruebas negativas (allowlist y artefacto).
    test_py = ROOT / "scripts" / "test_issue84_hygiene_gate.py"
    if not test_py.exists():
        failures.append("higiene: falta scripts/test_issue84_hygiene_gate.py")
        return
    result = subprocess.run(
        [sys.executable, str(test_py)],
        capture_output=True, text=True, cwd=str(ROOT), timeout=300,
    )
    if result.returncode != 0:
        output = (result.stdout + result.stderr).strip().replace("\n", " | ")
        failures.append(f"higiene: test_issue84_hygiene_gate.py fallo: {output[:700]}")
