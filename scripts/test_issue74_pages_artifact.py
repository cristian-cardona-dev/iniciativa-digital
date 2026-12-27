#!/usr/bin/env python3
"""Test independiente para la Issue #74: artefacto de Pages autocontenido.

Comprueba que scripts/build_pages.py produce un artefacto con todas las
dependencias locales referenciadas por HTML/CSS/JS, rutas anidadas
preservadas, una proyeccion PUBLICA del catalogo con solo piezas
aprobadas para showcase y sin metadatos internos, y solo los assets
referenciados por esa proyeccion. Incluye pruebas negativas: los
chequeos deben fallar ante artefactos rotos o filtrados.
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
import build_pages  # noqa: E402  (misma carpeta que este test)

ATTR_REF_RE = re.compile(r"""(?is)\b(?:src|href|poster)\s*=\s*["']([^"']*)["']""")
INLINE_SCRIPT_RE = re.compile(r"(?is)<script\b[^>]*>(.*?)</script>")
STRING_RE = re.compile(r"""(?:\"([^\n\"]*)\"|'([^\n']*)'|`([^`\n]*)`)""")

# Campos internos que no pueden aparecer en la proyeccion publica.
FORBIDDEN_PUBLIC_KEYS = frozenset(
    {
        "prompt",
        "qa",
        "generation_status",
        "cost_estimated",
        "cost_real",
        "job_id",
        "asset_id",
        "versions",
        "version_number",
        "campaigns",
        "state",
        "published",
        "socialApproved",
        "in_production",
        "origin",
        "duration_seconds",
        "audience",
        "platforms",
        "rights",
        "consent",
        "metadata",
        "taxonomy",
        "states",
        "state_transitions",
        "item",
    }
)

ALLOWED_ITEM_KEYS = frozenset(
    {
        "id",
        "title",
        "categories",
        "formats",
        "brief",
        "demo",
        "concept",
        "showcaseApproved",
        "assets",
        "embed",
        "externalUrl",
    }
)
ALLOWED_ASSET_KEYS = frozenset({"id", "path", "accessibility"})

# Tokens internos que no deben aparecer en ningun fichero del artefacto.
FORBIDDEN_TOKENS = (
    "editorial-control",
    "DEMO LOCAL",
    "localStorage",
    "sessionStorage",
    "catalog.examples",
    "catalog.schema",
    "job_id",
    "cost_estimated",
    "cost_real",
    "generation_status",
    "socialApproved",
    "state_transitions",
    '"prompt"',
)

FORBIDDEN_FILE_PARTS = (
    "editorial-control",
    "internal",
    ".github",
    "docs",
    "_demo_library",
)


def walk_files(directory: Path) -> set[str]:
    return {
        path.relative_to(directory).as_posix()
        for path in directory.rglob("*")
        if path.is_file()
    }


def allowlist_items() -> list[str]:
    return list(build_pages.ALLOWLIST)


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def walk_keys(node):
    if isinstance(node, dict):
        for key, value in node.items():
            yield key
            yield from walk_keys(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk_keys(value)


def is_external_ref(value: str) -> bool:
    return value.startswith(
        ("#", "mailto:", "tel:", "sms:", "data:", "javascript:", "//")
    ) or "://" in value


# ---------------------------------------------------------------------------
# Check B: el artefacto contiene exactamente lo permitido.
# ---------------------------------------------------------------------------


def expected_files(public: dict) -> set[str]:
    allowed = set(allowlist_items())
    allowed |= set(build_pages.PUBLIC_SCRIPTS)
    allowed.add(build_pages.MANIFEST_REL)
    for asset in public.get("assets", []):
        allowed.add(asset["path"])
    return allowed


def check_expected_files(out: Path, public: dict) -> list[str]:
    problems: list[str] = []
    actual = walk_files(out)
    expected = expected_files(public)
    for rel in sorted(expected - actual):
        problems.append(f"falta en el artefacto: {rel}")
    for rel in sorted(actual - expected):
        problems.append(f"archivo no permitido en el artefacto: {rel}")
    for rel in sorted(actual):
        parts = rel.split("/")
        name = parts[-1]
        if any(part.startswith(FORBIDDEN_FILE_PARTS) for part in parts):
            problems.append(f"contenido interno en el artefacto: {rel}")
        elif (
            name.startswith("test_")
            or name.endswith(".py")
            or name.endswith(".md")
            or name.startswith("captura-")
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

    index = out / "index.html"
    gallery = out / "scripts" / "showcase-gallery.js"
    manifest = out / "content" / "catalog.manifest.json"
    # La nueva portada aprobada (2026-12-26) no referencia los scripts
    # del showcase; las referencias locales de index.html ya se validan
    # genericamente en scan_html_references/build_pages.
    if gallery.exists():
        js = gallery.read_text(encoding="utf-8")
        if "./content/catalog.manifest.json" not in js:
            problems.append("showcase-gallery.js no solicita ./content/catalog.manifest.json")
    if not manifest.is_file():
        problems.append("falta content/catalog.manifest.json en el artefacto")
    return problems


# ---------------------------------------------------------------------------
# Check D: el manifiesto publico solo contiene piezas aprobadas y sin
# metadatos internos.
# ---------------------------------------------------------------------------


def public_manifest_problems(public: dict, internal: dict) -> list[str]:
    problems: list[str] = []
    if not isinstance(public, dict) or set(public) != {"items", "assets"}:
        return ["el manifiesto publico solo debe contener 'items' y 'assets'"]

    approved = {
        item.get("id")
        for item in internal.get("items", [])
        if isinstance(item, dict) and item.get("showcaseApproved") is True
    }
    items = [item for item in public["items"] if isinstance(item, dict)]
    ids = [item.get("id") for item in items]
    if set(ids) != approved:
        problems.append(
            f"las piezas publicadas {sorted(map(str, ids))} no coinciden con las aprobadas {sorted(map(str, approved))}"
        )
    if len(ids) != len(set(ids)):
        problems.append("ids duplicados en el manifiesto publico")

    for item in items:
        item_id = item.get("id", "?")
        if item.get("showcaseApproved") is not True:
            problems.append(f"pieza {item_id} sin showcaseApproved=true explicito")
        unknown = set(item) - ALLOWED_ITEM_KEYS
        if unknown:
            problems.append(
                f"pieza {item_id} con campos no publicables: {', '.join(sorted(unknown))}"
            )

    forbidden = sorted(set(walk_keys(public)) & FORBIDDEN_PUBLIC_KEYS)
    for key in forbidden:
        problems.append(f"el manifiesto publico expone el campo interno '{key}'")

    referenced: set = set()
    for item in items:
        referenced.update(item.get("assets") or [])
    assets = [asset for asset in public.get("assets", []) if isinstance(asset, dict)]
    asset_ids = {asset.get("id") for asset in assets}
    if asset_ids != referenced:
        problems.append(
            f"assets publicados {sorted(map(str, asset_ids))} != referenciados {sorted(map(str, referenced))}"
        )
    for asset in assets:
        asset_id = asset.get("id", "?")
        unknown = set(asset) - ALLOWED_ASSET_KEYS
        if unknown:
            problems.append(
                f"asset {asset_id} con campos no publicables: {', '.join(sorted(unknown))}"
            )
        path = asset.get("path")
        if not isinstance(path, str) or not path.startswith("assets/"):
            problems.append(f"asset {asset_id} con path invalido: {path}")
        accessibility = asset.get("accessibility")
        if not isinstance(accessibility, dict) or set(accessibility) != {"alt"}:
            problems.append(f"asset {asset_id}: accessibility solo debe contener 'alt'")
    return problems


def raw_leak_problems(public: dict, internal: dict, raw: str) -> list[str]:
    problems: list[str] = []
    if raw == INTERNAL_MANIFEST.read_text(encoding="utf-8"):
        problems.append("el manifiesto publico es identico al manifiesto editorial interno")
    for token in FORBIDDEN_TOKENS:
        if token in raw:
            problems.append(f"el manifiesto publico contiene el token interno '{token}'")
    public_ids = {
        item.get("id") for item in public.get("items", []) if isinstance(item, dict)
    }
    for item in internal.get("items", []):
        if not isinstance(item, dict) or item.get("showcaseApproved") is True:
            continue
        item_id = item.get("id")
        if isinstance(item_id, str) and item_id in public_ids:
            problems.append(f"se publico la pieza no aprobada {item_id}")
        for field in ("id", "title", "prompt", "brief"):
            value = item.get(field)
            if isinstance(value, str) and value and value in raw:
                problems.append(
                    f"el manifiesto publico filtra '{field}' de la pieza no aprobada {item_id}"
                )
    return problems


def check_public_manifest(out: Path) -> list[str]:
    try:
        public = load_json(out / "content" / "catalog.manifest.json")
        internal = load_json(INTERNAL_MANIFEST)
    except (OSError, json.JSONDecodeError) as exc:
        return [f"no se pudo leer el manifiesto: {exc}"]
    raw = (out / "content" / "catalog.manifest.json").read_text(encoding="utf-8")
    problems = public_manifest_problems(public, internal)
    problems.extend(raw_leak_problems(public, internal, raw))
    return problems


# ---------------------------------------------------------------------------
# Check E: solo se copian los assets referenciados por la proyeccion.
# ---------------------------------------------------------------------------


def check_assets(out: Path, public: dict) -> list[str]:
    problems: list[str] = []
    assets_dir = out / "assets"
    expected = {asset["path"] for asset in public.get("assets", [])}
    actual = walk_files(assets_dir) if assets_dir.exists() else set()
    actual = {f"assets/{rel}" for rel in actual}
    for rel in sorted(expected - actual):
        problems.append(f"asset referenciado ausente del artefacto: {rel}")
    for rel in sorted(actual - expected):
        problems.append(f"asset copiado sin registro publico que lo referencie: {rel}")
    return problems


# ---------------------------------------------------------------------------
# Check F: el artefacto no contiene editorial-control, fixtures, tests,
# manifiesto interno ni contenido no aprobado.
# ---------------------------------------------------------------------------


def check_forbidden_content(out: Path) -> list[str]:
    problems: list[str] = []
    for path in sorted(out.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(out).as_posix()
        parts = rel.split("/")
        name = parts[-1]
        if any(part.startswith(FORBIDDEN_FILE_PARTS) for part in parts):
            problems.append(f"{rel}: contenido interno en el artefacto")
        elif (
            name.startswith("test_")
            or name.endswith(".py")
            or name.endswith(".md")
            or name.startswith("captura-")
            or name in ("package.json", "README.md", ".gitignore")
        ):
            problems.append(f"{rel}: contenido prohibido en el artefacto")
        if path.suffix.lower() in (
            ".html",
            ".htm",
            ".js",
            ".css",
            ".json",
            ".svg",
            ".txt",
            ".md",
        ):
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for token in FORBIDDEN_TOKENS:
                if token in text:
                    problems.append(f"{rel}: contiene el token interno '{token}'")
    return problems


# ---------------------------------------------------------------------------
# Check G: estados vacio/error de la galeria y proyeccion sin aprobaciones.
# ---------------------------------------------------------------------------


def check_states(out: Path) -> list[str]:
    problems: list[str] = []
    index = out / "index.html"
    gallery = out / "scripts" / "showcase-gallery.js"
    # Los estados de la galeria ya no viven en index.html (nueva portada
    # aprobada 2026-12-26); se verifican en showcase-gallery.js.
    if gallery.exists():
        js = gallery.read_text(encoding="utf-8")
        for marker in (
            "empty.hidden = visible !== 0",
            "showcaseApproved === true",
            ".catch(",
        ):
            if marker not in js:
                problems.append(f"showcase-gallery.js falta el marcador {marker}")

    # Sin piezas aprobadas: proyeccion vacia valida, sin fallback.
    internal = load_json(INTERNAL_MANIFEST)
    mutated = copy.deepcopy(internal)
    for item in mutated.get("items", []):
        item["showcaseApproved"] = False
    public, asset_copies, _ = build_pages.project_public_catalog(mutated)
    if public["items"] or public["assets"] or asset_copies:
        problems.append(
            "la proyeccion sin aprobaciones debe ser vacia (no hay fallback a piezas no aprobadas)"
        )
    problems.extend(public_manifest_problems(public, mutated))
    return problems


# ---------------------------------------------------------------------------
# Check H: pruebas negativas. Los chequeos deben fallar ante artefactos
# rotos, filtrados o con contenido prohibido.
# ---------------------------------------------------------------------------


def check_negative_proofs(out: Path, workspace: Path) -> list[str]:
    problems: list[str] = []

    # H1: falta un script referenciado por index.html.
    broken = workspace / "neg1"
    shutil.copytree(out, broken)
    (broken / "scripts" / "showcase-gallery.js").unlink()
    if not (check_expected_files(broken, load_json(out / "content" / "catalog.manifest.json"))):
        problems.append("H1: check_expected_files no detecta scripts/showcase-gallery.js ausente")
    # La nueva portada ya no referencia showcase-gallery.js desde
    # index.html; la deteccion de referencias locales rotas se prueba
    # borrando un asset que la portada si referencia.
    broken_ref = workspace / "neg1b"
    shutil.copytree(out, broken_ref)
    (broken_ref / "reel-dulcero.svg").unlink()
    if not check_local_references(broken_ref):
        problems.append("H1: check_local_references no detecta reel-dulcero.svg ausente")

    # H2: una referencia local rota inyectada en index.html.
    broken = workspace / "neg2"
    shutil.copytree(out, broken)
    index = broken / "index.html"
    html = index.read_text(encoding="utf-8")
    index.write_text(
        html.replace(
            "</body>",
            '<img src="missing-image.svg" alt="prueba"></body>',
            1,
        ),
        encoding="utf-8",
    )
    if not scan_html_references(broken):
        problems.append("H2: el escaneo de HTML no detecta missing-image.svg ausente")

    # H3: una referencia rota inyectada en un fichero JS publico.
    broken = workspace / "neg3"
    shutil.copytree(out, broken)
    probe = broken / "scripts" / "social-embeds.js"
    probe.write_text(
        probe.read_text(encoding="utf-8") + "\nconst probe = 'missing-probe.svg';\n",
        encoding="utf-8",
    )
    if not build_pages.check_local_references(broken):
        problems.append("H3: el escaneo de JS no detecta missing-probe.svg ausente")

    # H4: manifiesto publico con una pieza no aprobada y un campo interno.
    broken = workspace / "neg4"
    shutil.copytree(out, broken)
    manifest_path = broken / "content" / "catalog.manifest.json"
    public = load_json(manifest_path)
    internal = load_json(INTERNAL_MANIFEST)
    unapproved = next(
        item
        for item in internal["items"]
        if item.get("showcaseApproved") is not True
    )
    leaked = copy.deepcopy(unapproved)
    public["items"].append(leaked)
    public["items"][0]["prompt"] = "prompt interno que no debe publicarse"
    manifest_path.write_text(json.dumps(public, ensure_ascii=False), encoding="utf-8")
    detected = public_manifest_problems(public, internal) + raw_leak_problems(
        public, internal, manifest_path.read_text(encoding="utf-8")
    )
    if not detected:
        problems.append("H4: los chequeos no detectan pieza no aprobada ni campo prompt")
    if not build_pages.public_manifest_problems(public):
        problems.append("H4: build_pages.public_manifest_problems no detecta el prompt")

    # H5: un fichero prohibido dentro del artefacto.
    broken = workspace / "neg5"
    shutil.copytree(out, broken)
    (broken / "editorial-control.html").write_text(
        "<!doctype html><title>interno</title>", encoding="utf-8"
    )
    if not check_expected_files(broken, load_json(out / "content" / "catalog.manifest.json")):
        problems.append("H5: check_expected_files no detecta editorial-control.html")
    if not check_forbidden_content(broken):
        problems.append("H5: check_forbidden_content no detecta editorial-control.html")

    # H6: falta un asset referenciado por la proyeccion publica.
    broken = workspace / "neg6"
    shutil.copytree(out, broken)
    (broken / "assets" / "post-sample.svg").unlink()
    public = load_json(out / "content" / "catalog.manifest.json")
    if not check_assets(broken, public):
        problems.append("H6: check_assets no detecta assets/post-sample.svg ausente")

    # H7: la demo editorial aislada en internal/ se cuela en el artefacto.
    broken = workspace / "neg7"
    shutil.copytree(out, broken)
    internal_dir = broken / "internal" / "editorial-control"
    internal_dir.mkdir(parents=True)
    shutil.copy2(
        ROOT / "internal" / "editorial-control" / "editorial-control.html",
        internal_dir / "editorial-control.html",
    )
    if not check_expected_files(broken, public):
        problems.append("H7: check_expected_files no detecta internal/editorial-control")
    if not check_forbidden_content(broken):
        problems.append("H7: check_forbidden_content no detecta internal/editorial-control")

    return problems


# ---------------------------------------------------------------------------
# Check I: integracion con npm run check, verify_web.py y README.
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
            try:
                public = load_json(out / "content" / "catalog.manifest.json")
            except (OSError, json.JSONDecodeError) as exc:
                public = {"items": [], "assets": []}
                failures.append(f"manifiesto publico ilegible: {exc}")
            failures.extend(check_expected_files(out, public))
            failures.extend(check_local_references(out))
            failures.extend(check_public_manifest(out))
            failures.extend(check_assets(out, public))
            failures.extend(check_forbidden_content(out))
            failures.extend(check_states(out))
            failures.extend(check_negative_proofs(out, workspace))

    failures.extend(check_wiring())
    print_failures(failures)
    return 1 if failures else 0


def print_failures(failures: list[str]) -> None:
    for failure in failures:
        print(f"FALLO: {failure}")
    if not failures:
        print("ISSUE74_OK")


if __name__ == "__main__":
    sys.exit(main())
