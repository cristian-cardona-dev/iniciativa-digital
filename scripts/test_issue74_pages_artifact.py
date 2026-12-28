#!/usr/bin/env python3
"""Test independiente para la Issue #74 y la retirada de la Issue #82.

Comprueba que `scripts/build_pages.py` produce un artefacto plano,
autocontenido y sin runtime/catálogo público muerto: todas las referencias
locales resuelven, no hay scripts externos ni manifiesto ni `assets/`
proyectados, y el gate anti-fugas detecta cualquier intento de filtrar el
catálogo editorial interno, la demo editorial o evidencia de QA. Incluye
pruebas negativas de todos los vectores.
"""

from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "scripts" / "build_pages.py"
INTERNAL_MANIFEST = ROOT / "content" / "catalog.manifest.json"
PACKAGE = ROOT / "package.json"
VERIFY_WEB = ROOT / "scripts" / "verify_web.py"
README = ROOT / "README.md"

sys.path.insert(0, str(ROOT / "scripts"))
import build_pages  # noqa: E402

ATTR_REF_RE = re.compile(r"""(?is)\b(?:src|href|poster)\s*=\s*["']([^"']*)["']""")
INLINE_SCRIPT_RE = re.compile(r"(?is)<script\b[^>]*>(.*?)</script>")
STRING_RE = re.compile(r"""(?:"([^\n"]*)"|'([^\n']*)'|`([^`\n]*)`)""")

# Tokens internos y de runtime retirado prohibidos en el artefacto.
FORBIDDEN_TOKENS = (
    "editorial-control",
    "DEMO LOCAL",
    "localStorage",
    "sessionStorage",
    "catalog.examples",
    "catalog.schema",
    "catalog.manifest.json",
    "showcase-gallery.js",
    "social-embeds.js",
    "showcaseApproved",
    "socialApproved",
    "state_transitions",
    "job_id",
    "cost_estimated",
    "cost_real",
    "generation_status",
    '"prompt":',
    '"rights":',
    '"consent":',
    '"metadata":',
    '"taxonomy":',
)

FORBIDDEN_FILE_PARTS = (
    "editorial-control",
    "internal",
    ".github",
    "docs",
    "_demo_library",
)

RETIRED_DIRS = ("scripts", "content", "assets")

TEXT_EXTENSIONS = (".html", ".htm", ".js", ".css", ".json", ".svg", ".txt")


def walk_files(directory: Path) -> set[str]:
    return {
        path.relative_to(directory).as_posix()
        for path in directory.rglob("*")
        if path.is_file()
    }


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def is_external_ref(value: str) -> bool:
    return value.startswith(
        ("#", "mailto:", "tel:", "sms:", "data:", "javascript:", "//")
    ) or "://" in value


# ---------------------------------------------------------------------------
# Check B: el artefacto contiene exactamente la allowlist plana.
# ---------------------------------------------------------------------------


def expected_files() -> set[str]:
    return set(build_pages.ALLOWLIST)


def check_expected_files(out: Path) -> list[str]:
    problems: list[str] = []
    actual = walk_files(out)
    expected = expected_files()
    for rel in sorted(expected - actual):
        problems.append(f"falta en el artefacto: {rel}")
    for rel in sorted(actual - expected):
        problems.append(f"archivo no permitido en el artefacto: {rel}")
    for rel in sorted(actual):
        parts = rel.split("/")
        name = parts[-1]
        if parts[0] in RETIRED_DIRS:
            problems.append(f"runtime o catálogo retirado en el artefacto: {rel}")
        elif any(part.startswith(FORBIDDEN_FILE_PARTS) for part in parts):
            problems.append(f"contenido interno en el artefacto: {rel}")
        elif (
            name.startswith("test_")
            or name.startswith("captura-")
            or name.endswith(".py")
            or name.endswith(".md")
            or name in ("package.json", "README.md", ".gitignore")
        ):
            problems.append(f"contenido prohibido en el artefacto: {rel}")
    return problems


# ---------------------------------------------------------------------------
# Check C: toda referencia local del artefacto resuelve a un fichero.
# ---------------------------------------------------------------------------


def scan_html_references(out: Path) -> list[str]:
    """Escaneo independiente de atributos y scripts inline de los HTML."""
    problems: list[str] = []
    for html in sorted(out.rglob("*.html")):
        rel = html.relative_to(out).as_posix()
        text = html.read_text(encoding="utf-8")
        candidates = list(ATTR_REF_RE.findall(text))
        for script in INLINE_SCRIPT_RE.findall(text):
            candidates.extend(
                next(group for group in match.groups() if group is not None)
                for match in STRING_RE.finditer(script)
            )
        for raw in candidates:
            value = raw.strip().split("#", 1)[0].split("?", 1)[0]
            if not value or is_external_ref(raw.strip()):
                continue
            name = value.rsplit("/", 1)[-1]
            extension = name.rsplit(".", 1)[1].lower() if "." in name else ""
            if extension not in build_pages.KNOWN_EXTENSIONS:
                continue
            if not (html.parent / value).is_file():
                problems.append(f"{rel}: referencia local ausente: {value}")
    return problems


def check_local_references(out: Path) -> list[str]:
    problems = scan_html_references(out)
    problems.extend(build_pages.check_local_references(out))
    return problems


# ---------------------------------------------------------------------------
# Check D: gate anti-fugas del catálogo editorial interno.
# ---------------------------------------------------------------------------


def check_leaks(out: Path, internal: dict | None = None) -> list[str]:
    problems: list[str] = []
    if internal is None:
        internal = load_json(INTERNAL_MANIFEST)
    raw_internal = INTERNAL_MANIFEST.read_text(encoding="utf-8")
    for path in sorted(out.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        rel = path.relative_to(out).as_posix()
        text = path.read_text(encoding="utf-8")
        if text == raw_internal:
            problems.append(f"{rel}: manifiesto editorial interno copiado al artefacto")
        for token in FORBIDDEN_TOKENS:
            if token in text:
                problems.append(f"{rel}: contiene el token interno o retirado '{token}'")
        for item in internal.get("items", []):
            if not isinstance(item, dict):
                continue
            item_id = item.get("id")
            if isinstance(item_id, str) and item_id and item_id in text:
                problems.append(f"{rel}: filtra el id interno '{item_id}'")
            prompt = item.get("prompt")
            if isinstance(prompt, str) and len(prompt) > 20 and prompt in text:
                problems.append(f"{rel}: filtra un prompt interno")
    return problems


# ---------------------------------------------------------------------------
# Check E: contenido prohibido (demo editorial, capturas, tests).
# ---------------------------------------------------------------------------


def check_forbidden_content(out: Path) -> list[str]:
    problems: list[str] = []
    for path in sorted(out.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(out).as_posix()
        parts = rel.split("/")
        name = parts[-1]
        if parts[0] in RETIRED_DIRS:
            problems.append(f"{rel}: runtime o catálogo retirado en el artefacto")
        elif any(part.startswith(FORBIDDEN_FILE_PARTS) for part in parts):
            problems.append(f"{rel}: contenido interno en el artefacto")
        elif (
            name.startswith("test_")
            or name.startswith("captura-")
            or name.endswith(".py")
            or name.endswith(".md")
            or name in ("package.json", "README.md", ".gitignore")
        ):
            problems.append(f"{rel}: contenido prohibido en el artefacto")
        if path.suffix.lower() in TEXT_EXTENSIONS:
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for token in FORBIDDEN_TOKENS:
                if token in text:
                    problems.append(f"{rel}: contiene el token interno '{token}'")
    return problems


# ---------------------------------------------------------------------------
# Check F: coherencia de la retirada en portada y catálogo interno.
# ---------------------------------------------------------------------------


def check_withdrawal(out: Path) -> list[str]:
    problems: list[str] = []
    index = out / "index.html"
    html = index.read_text(encoding="utf-8")
    for marker in (
        'id="showcase-gallery"',
        "showcase-gallery.js",
        "social-embeds.js",
        "content/catalog.manifest.json",
        "IssueSocialEmbeds",
    ):
        if marker in html:
            problems.append(f"index.html reintroduce showcase retirado: {marker}")
    for rel in ("scripts/showcase-gallery.js", "scripts/social-embeds.js", "content/catalog.manifest.json"):
        if (out / rel).exists():
            problems.append(f"el artefacto publica runtime/catálogo retirado: {rel}")
    if (out / "assets").exists():
        problems.append("el artefacto publica el directorio assets/ retirado")

    internal = load_json(INTERNAL_MANIFEST)
    if internal.get("metadata", {}).get("synthetic") is not True:
        problems.append("el catálogo interno debe declarar metadata.synthetic=true")
    approved = [
        item.get("id")
        for item in internal.get("items", [])
        if isinstance(item, dict) and item.get("showcaseApproved") is True
    ]
    if approved:
        problems.append(f"catálogo sintético con showcaseApproved=true: {approved}")
    return problems


# ---------------------------------------------------------------------------
# Check G: pruebas negativas. Los chequeos deben fallar ante artefactos
# rotos, filtrados o con contenido retirado reintroducido.
# ---------------------------------------------------------------------------


def check_negative_proofs(out: Path, workspace: Path) -> list[str]:
    problems: list[str] = []
    internal = load_json(INTERNAL_MANIFEST)

    # G1: falta un asset referenciado por index.html.
    broken = workspace / "neg1"
    shutil.copytree(out, broken)
    (broken / "reel-dulcero.svg").unlink()
    if not check_local_references(broken):
        problems.append("G1: check_local_references no detecta reel-dulcero.svg ausente")

    # G2: una referencia local rota inyectada en index.html.
    broken = workspace / "neg2"
    shutil.copytree(out, broken)
    index = broken / "index.html"
    index.write_text(
        index.read_text(encoding="utf-8").replace(
            "</body>", '<img src="missing-image.svg" alt="prueba"></body>', 1
        ),
        encoding="utf-8",
    )
    if not scan_html_references(broken):
        problems.append("G2: el escaneo de HTML no detecta missing-image.svg ausente")

    # G3: reintroducir showcase-gallery.js referenciado desde index.html.
    broken = workspace / "neg3"
    shutil.copytree(out, broken)
    (broken / "scripts").mkdir()
    (broken / "scripts" / "showcase-gallery.js").write_text(
        "fetch('./content/catalog.manifest.json')", encoding="utf-8"
    )
    index = broken / "index.html"
    index.write_text(
        index.read_text(encoding="utf-8").replace(
            "</body>", '<script src="scripts/showcase-gallery.js"></script></body>', 1
        ),
        encoding="utf-8",
    )
    if not check_expected_files(broken):
        problems.append("G3: check_expected_files no detecta scripts/showcase-gallery.js")
    if not check_local_references(broken):
        problems.append("G3: check_local_references no detecta el script retirado sin manifiesto")
    if not build_pages.verify_artifact(broken):
        problems.append("G3: verify_artifact no rechaza el runtime retirado")

    # G4: inyectar el manifiesto interno como si fuera público.
    broken = workspace / "neg4"
    shutil.copytree(out, broken)
    (broken / "content").mkdir()
    shutil.copy2(INTERNAL_MANIFEST, broken / "content" / "catalog.manifest.json")
    if not check_expected_files(broken):
        problems.append("G4: check_expected_files no detecta content/catalog.manifest.json")
    if not check_leaks(broken):
        problems.append("G4: check_leaks no detecta el manifiesto interno filtrado")
    if not build_pages.verify_artifact(broken):
        problems.append("G4: verify_artifact no rechaza el manifiesto interno")

    # G5: inyectar un asset proyectado en assets/.
    broken = workspace / "neg5"
    shutil.copytree(out, broken)
    (broken / "assets").mkdir()
    shutil.copy2(out / "post-sample.svg", broken / "assets" / "post-sample.svg")
    if not check_expected_files(broken):
        problems.append("G5: check_expected_files no detecta assets/post-sample.svg")

    # G6: colar la demo editorial aislada en internal/.
    broken = workspace / "neg6"
    shutil.copytree(out, broken)
    internal_dir = broken / "internal" / "editorial-control"
    internal_dir.mkdir(parents=True)
    shutil.copy2(
        ROOT / "internal" / "editorial-control" / "editorial-control.html",
        internal_dir / "editorial-control.html",
    )
    if not check_expected_files(broken):
        problems.append("G6: check_expected_files no detecta internal/editorial-control")
    if not check_forbidden_content(broken):
        problems.append("G6: check_forbidden_content no detecta internal/editorial-control")

    # G7: inyectar social-embeds.js.
    broken = workspace / "neg7"
    shutil.copytree(out, broken)
    (broken / "scripts").mkdir()
    (broken / "scripts" / "social-embeds.js").write_text(
        "// embeds\nconst state = localStorage;\n", encoding="utf-8"
    )
    if not check_forbidden_content(broken):
        problems.append("G7: check_forbidden_content no detecta scripts/social-embeds.js")

    # G8: una pieza aprobada en el catálogo interno filtra su id al artefacto.
    mutated = copy.deepcopy(internal)
    target = next(item for item in mutated["items"] if isinstance(item, dict))
    target["showcaseApproved"] = True
    broken = workspace / "neg8"
    shutil.copytree(out, broken)
    index = broken / "index.html"
    index.write_text(
        index.read_text(encoding="utf-8").replace(
            "</body>", f'<span data-id="{target["id"]}"></span></body>', 1
        ),
        encoding="utf-8",
    )
    if not check_leaks(broken, mutated):
        problems.append("G8: check_leaks no detecta el id de una pieza aprobada filtrada")

    # G9: vectores de fuga dentro de un archivo permitido (index.html) deben
    # ser detectados por el gate de producción verify_artifact, no solo por
    # los helpers del test.
    sample = next(item for item in internal["items"] if isinstance(item, dict))
    prompt = sample.get("prompt", "")
    for label, payload in (
        ("token interno", '"prompt":'),
        ("id de catálogo", str(sample["id"])),
        ("prompt interno", prompt),
    ):
        probe = workspace / f"neg9-{label[:5]}"
        shutil.copytree(out, probe)
        index = probe / "index.html"
        index.write_text(
            index.read_text(encoding="utf-8").replace(
                "</body>", f"<!-- {payload.replace('--', '- -')} --></body>", 1
            ),
            encoding="utf-8",
        )
        gate_problems = build_pages.verify_artifact(probe, root=ROOT)
        if not gate_problems:
            problems.append(f"G9: verify_artifact no detecta fuga de {label} en index.html")

    return problems


# ---------------------------------------------------------------------------
# Check H: integración con npm run check, verify_web.py y README.
# ---------------------------------------------------------------------------


def check_wiring() -> list[str]:
    problems: list[str] = []
    if PACKAGE.exists():
        package = load_json(PACKAGE)
        check_cmd = package.get("scripts", {}).get("check", "")
        if "test_issue74_pages_artifact.py" not in check_cmd:
            problems.append("package.json: check no ejecuta test_issue74_pages_artifact.py")
        if "test-pages-artifact" not in package.get("scripts", {}):
            problems.append("package.json: falta el script test-pages-artifact")
    else:
        problems.append("falta package.json")
    if VERIFY_WEB.exists():
        source = VERIFY_WEB.read_text(encoding="utf-8")
        if "check_issue74_pages_artifact" not in source:
            problems.append("verify_web.py no integra check_issue74_pages_artifact")
    else:
        problems.append("falta scripts/verify_web.py")
    if README.exists():
        if "Issue #74" not in README.read_text(encoding="utf-8"):
            problems.append("README.md no documenta la Issue #74")
    else:
        problems.append("falta README.md")
    return problems


def print_failures(failures: list[str]) -> None:
    for failure in failures:
        print(f"FALLO: {failure}")
    if not failures:
        print("ISSUE74_OK")


def main() -> int:
    failures: list[str] = []

    if not BUILD.exists():
        failures.append("falta scripts/build_pages.py")
        print_failures(failures)
        return 1
    if not INTERNAL_MANIFEST.exists():
        failures.append("falta content/catalog.manifest.json")
        print_failures(failures)
        return 1

    with tempfile.TemporaryDirectory() as tmp:
        workspace = Path(tmp)
        out = workspace / "_site"
        result = subprocess.run(
            [
                sys.executable,
                str(BUILD),
                "--root",
                str(ROOT),
                "--out",
                str(out),
            ],
            capture_output=True,
            text=True,
            cwd=str(ROOT),
            timeout=120,
        )
        if result.returncode != 0:
            failures.append(
                "build_pages.py fallo: "
                + (result.stderr or result.stdout).strip()[:600]
            )
        else:
            failures.extend(check_expected_files(out))
            failures.extend(check_local_references(out))
            failures.extend(check_leaks(out))
            failures.extend(check_forbidden_content(out))
            failures.extend(check_withdrawal(out))
            failures.extend(check_negative_proofs(out, workspace))

    failures.extend(check_wiring())
    print_failures(failures)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
