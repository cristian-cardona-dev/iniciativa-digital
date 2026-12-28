#!/usr/bin/env python3
"""Gate de higiene y separación demo editorial / sitio público (Issue #84).

Incluye pruebas negativas: intentar publicar la demo editorial (tanto por
la allowlist como copiándola al artefacto) o añadir capturas de QA a la
raíz hace fallar el gate antes de publicar.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import artifact_checker  # noqa: E402
import build_pages  # noqa: E402
from pages import artifact as artifact_mod  # noqa: E402
from pages import builder as builder_mod  # noqa: E402

QA_DIR = ROOT / "docs" / "evidence" / "qa"
EDITORIAL_DIR = ROOT / "internal" / "editorial-control"
VERIFY = SCRIPTS / "verify_web.py"
BUILD = SCRIPTS / "build_pages.py"
README = ROOT / "README.md"
PACKAGE = ROOT / "package.json"


def check_root_hygiene(failures: list[str]) -> None:
    for path in sorted(ROOT.glob("captura-*.png")):
        failures.append(f"captura de QA en la raíz: {path.name}")
    for name in ("desktop-1440x900.png", "mobile-390x844.png"):
        if (ROOT / name).exists():
            failures.append(f"captura de QA en la raíz: {name}")
    for name in ("editorial-control.html", "editorial-control.js"):
        if (ROOT / name).exists():
            failures.append(f"demo editorial en la raíz: {name}")
    if (SCRIPTS / "editorial-control.js").exists():
        failures.append("demo editorial aún en scripts/editorial-control.js")
    for retired in ("showcase-gallery.js", "social-embeds.js"):
        if (SCRIPTS / retired).exists():
            failures.append(f"runtime del showcase retirado aún en scripts/{retired} (Issue #82)")

    if not QA_DIR.is_dir():
        failures.append("falta docs/evidence/qa/")
    else:
        captures = sorted(QA_DIR.glob("*.png"))
        if len(captures) < 20:
            failures.append(f"faltan capturas de QA en docs/evidence/qa/ (hay {len(captures)})")
        for expected in (
            "captura-issue48-desktop-1440x900.png",
            "captura-issue48-mobile-390x844.png",
            "captura-issue48-tablet-768x1024.png",
            "captura-issue48-servicios.png",
            "captura-issue48-proyectos.png",
            "captura-issue48-contacto.png",
            "desktop-1440x900.png",
            "mobile-390x844.png",
        ):
            if not (QA_DIR / expected).is_file():
                failures.append(f"falta evidencia histórica: docs/evidence/qa/{expected}")
    if not (ROOT / "docs" / "evidence" / "README.md").is_file():
        failures.append("falta el mapa de evidencia docs/evidence/README.md")

    for name in ("editorial-control.html", "editorial-control.js", "README.md"):
        if not (EDITORIAL_DIR / name).is_file():
            failures.append(f"falta la demo editorial aislada: internal/editorial-control/{name}")
    if (EDITORIAL_DIR / "editorial-control.html").exists():
        html = (EDITORIAL_DIR / "editorial-control.html").read_text(encoding="utf-8")
        if 'src="editorial-control.js"' not in html:
            failures.append("la demo aislada no carga su JS local (editorial-control.js)")
        if "DEMO LOCAL — no autoriza publicación ni cambia el sitio público" not in html:
            failures.append("la demo aislada perdió el aviso DEMO LOCAL")
    if (EDITORIAL_DIR / "editorial-control.js").exists():
        js = (EDITORIAL_DIR / "editorial-control.js").read_text(encoding="utf-8")
        if "../../content/catalog.manifest.json" not in js:
            failures.append("la demo aislada no resuelve el manifiesto interno desde internal/editorial-control/")
    index = (ROOT / "index.html").read_text(encoding="utf-8")
    if "editorial-control" in index or "internal/" in index:
        failures.append("index.html referencia contenido interno")


def check_split_responsibilities(failures: list[str]) -> None:
    for module in (
        "scripts/verifiers/__init__.py",
        "scripts/verifiers/site_checks.py",
        "scripts/verifiers/editorial_checks.py",
        "scripts/verifiers/publish_checks.py",
        "scripts/verifiers/hygiene_checks.py",
        "scripts/pages/__init__.py",
        "scripts/pages/allowlist.py",
        "scripts/pages/references.py",
        "scripts/pages/artifact.py",
        "scripts/pages/builder.py",
    ):
        if not (ROOT / module).is_file():
            failures.append(f"falta módulo troceado: {module}")
    for path, limit in ((VERIFY, 150), (BUILD, 150)):
        lines = len(path.read_text(encoding="utf-8").splitlines())
        if lines > limit:
            failures.append(f"{path.relative_to(ROOT)} sigue monolítico ({lines} líneas > {limit})")
    if PACKAGE.is_file():
        check_cmd = json.loads(PACKAGE.read_text(encoding="utf-8")).get("scripts", {}).get("check", "")
        if "test_issue84_hygiene_gate.py" not in check_cmd:
            failures.append("package.json: check no ejecuta test_issue84_hygiene_gate.py")
    if README.is_file():
        readme = README.read_text(encoding="utf-8")
        for marker in (
            "docs/evidence/qa/",
            "internal/editorial-control/",
            "scripts/verifiers/",
            "scripts/pages/",
            "## Operación",
            "### Build",
            "### Gate",
            "### Deploy",
            "### Rollback",
            "contenido real",
        ):
            if marker not in readme:
                failures.append(f"README.md no documenta: {marker}")


def check_publication_gate(failures: list[str], workspace: Path) -> None:
    out = workspace / "_site"
    result = subprocess.run(
        [sys.executable, str(BUILD), "--root", str(ROOT), "--out", str(out)],
        capture_output=True, text=True, cwd=str(ROOT), timeout=120,
    )
    if result.returncode != 0:
        failures.append("build_pages.py falló: " + (result.stderr or result.stdout).strip()[:600])
        return

    paths = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
    for rel in sorted(paths):
        if rel.startswith(("internal/", "docs/")) or "editorial-control" in rel or rel.startswith("captura-"):
            failures.append(f"contenido interno en el artefacto: {rel}")
    checker = artifact_checker.check(out)
    if not checker["ok"]:
        failures.append(f"artifact_checker detectó referencias rotas: {checker['missing'][:3]}")

    expected = set(build_pages.ALLOWLIST)
    if paths != expected:
        failures.append(f"artefacto != allowlist plana: extra={sorted(paths - expected)[:5]}")

    # Negativo 1: añadir la demo editorial a la allowlist debe fallar el build.
    for injected in ("editorial-control.html", "internal/editorial-control/editorial-control.html"):
        reasons = build_pages.validate_allowlist(ROOT, build_pages.ALLOWLIST + (injected,))
        if not reasons:
            failures.append(f"gate de allowlist no rechaza '{injected}'")
        with patch.object(builder_mod, "ALLOWLIST", build_pages.ALLOWLIST + (injected,)):
            try:
                builder_mod.build(ROOT, workspace / "blocked_build")
                failures.append(f"build() publicó con '{injected}' en la allowlist")
            except SystemExit:
                pass
    for rel, expected_reason in (
        ("internal/editorial-control/editorial-control.html", "solo se admiten archivos planos"),
        ("editorial-control.html", "nombre prohibido"),
        ("captura-issue48-desktop-1440x900.png", "nombre prohibido"),
        ("docs/evidence/qa/captura-issue48-desktop-1440x900.png", "solo se admiten archivos planos"),
    ):
        reason = build_pages.forbidden_public_path_reason(rel)
        if not reason or expected_reason not in reason:
            failures.append(f"forbidden_public_path_reason no clasifica '{rel}': {reason}")

    # Negativo 2: colar la demo o una captura dentro del artefacto debe fallar verify_artifact.
    broken = workspace / "leaked"
    shutil.copytree(out, broken)
    (broken / "editorial-control.html").write_text(
        (EDITORIAL_DIR / "editorial-control.html").read_text(encoding="utf-8"), encoding="utf-8"
    )
    (broken / "captura-issue48-desktop-1440x900.png").write_bytes(b"\x89PNG")
    (broken / "internal" / "editorial-control").mkdir(parents=True)
    shutil.copy2(EDITORIAL_DIR / "editorial-control.js", broken / "internal" / "editorial-control" / "editorial-control.js")
    problems = build_pages.verify_artifact(broken, expected)
    if not any("editorial-control" in p for p in problems):
        failures.append("verify_artifact no detecta editorial-control en el artefacto")
    if not any("captura-" in p for p in problems):
        failures.append("verify_artifact no detecta captura de QA en el artefacto")
    if not artifact_mod.forbidden_artifact_paths(broken):
        failures.append("forbidden_artifact_paths no detecta contenido interno")

    # Negativo 3: reintroducir runtime o catálogo retirado debe fallar el gate.
    (broken / "scripts").mkdir(exist_ok=True)
    (broken / "scripts" / "showcase-gallery.js").write_text("// retirado", encoding="utf-8")
    (broken / "content").mkdir(exist_ok=True)
    shutil.copy2(ROOT / "content" / "catalog.manifest.json", broken / "content" / "catalog.manifest.json")
    problems = build_pages.verify_artifact(broken, expected)
    if not any("scripts/showcase-gallery.js" in p for p in problems):
        failures.append("verify_artifact no detecta scripts/showcase-gallery.js reintroducido")
    if not any("content/catalog.manifest.json" in p for p in problems):
        failures.append("verify_artifact no detecta content/catalog.manifest.json reintroducido")


def main() -> int:
    failures: list[str] = []
    check_root_hygiene(failures)
    check_split_responsibilities(failures)
    with tempfile.TemporaryDirectory() as tmp:
        check_publication_gate(failures, Path(tmp))
    for failure in failures:
        print(f"FALLO: {failure}")
    if failures:
        return 1
    print("ISSUE84_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
