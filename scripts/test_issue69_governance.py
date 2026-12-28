#!/usr/bin/env python3
"""Test independiente para Issue #69: separar el demo editorial del sitio público
y cerrar la brecha de autorización."""

import json
import copy
import subprocess
import sys
import tempfile
import re
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def check_a_index_no_editorial_reference(failures: list[str]) -> None:
    """Check A: index.html must not contain 'editorial-control.html' and must not
    contain the text 'Control editorial'."""
    html_path = ROOT / "index.html"
    if not html_path.exists():
        failures.append("Check A: falta index.html")
        return
    html = html_path.read_text(encoding="utf-8")
    if "editorial-control.html" in html:
        failures.append("Check A: index.html contiene 'editorial-control.html' (debe ausentarse)")
    if "Control editorial" in html:
        failures.append("Check A: index.html contiene 'Control editorial' (debe ausentarse)")


def check_b_editorial_html_demo_local(failures: list[str]) -> None:
    """Check B: editorial-control.html must start with '<!doctype html>', contain
    'DEMO LOCAL — no autoriza publicación ni cambia el sitio público', and contain
    the markers: id="editorial-control", id="editorial-items", id="state-select",
    id="reason", 'showcaseApproved', 'socialApproved', 'withdraw', 'hash'."""
    html_path = ROOT / "editorial-control.html"
    if not html_path.exists():
        failures.append("Check B: falta editorial-control.html")
        return
    html = html_path.read_text(encoding="utf-8")
    if not html.startswith("<!doctype html>"):
        failures.append("Check B: editorial-control.html no comienza con '<!doctype html>'")
    demo_local = "DEMO LOCAL — no autoriza publicación ni cambia el sitio público"
    if demo_local not in html:
        failures.append(f"Check B: editorial-control.html no contiene '{demo_local}'")
    for marker in (
        'id="editorial-control"',
        'id="editorial-items"',
        'id="state-select"',
        'id="reason"',
        'showcaseApproved',
        'socialApproved',
        'withdraw',
        'hash',
    ):
        if marker not in html:
            failures.append(f"Check B: editorial-control.html falta marcador: {marker}")


def check_c_editorial_js_constraints(failures: list[str]) -> None:
    """Check C: editorial-control.js must not contain 'innerHTML', must not contain
    'Owner ficticio', must contain 'textContent' or 'createElement', must contain
    'localStorage', must contain tokens 'showcaseApproved', 'socialApproved',
    'withdrawn', 'hash', 'catalog.manifest.json', must not contain FNV constants
    2166136261 or 16777619, must not contain '.slice(0, 32)'."""
    js_path = ROOT / "scripts" / "editorial-control.js"
    if not js_path.exists():
        failures.append("Check C: falta scripts/editorial-control.js")
        return
    js = js_path.read_text(encoding="utf-8")
    if "innerHTML" in js:
        failures.append("Check C: editorial-control.js contiene 'innerHTML' (prohibido)")
    if "Owner ficticio" in js:
        failures.append("Check C: editorial-control.js contiene 'Owner ficticio' (prohibido)")
    if "textContent" not in js and "createElement" not in js:
        failures.append("Check C: editorial-control.js no contiene 'textContent' ni 'createElement' (requerido)")
    if "localStorage" not in js:
        failures.append("Check C: editorial-control.js no contiene 'localStorage' (requerido)")
    for token in ("showcaseApproved", "socialApproved", "withdrawn", "hash", "catalog.manifest.json"):
        if token not in js:
            failures.append(f"Check C: editorial-control.js debe contener el token '{token}'")
    if "2166136261" in js:
        failures.append("Check C: editorial-control.js contiene la constante FNV 2166136261 (prohibida)")
    if "16777619" in js:
        failures.append("Check C: editorial-control.js contiene la constante FNV 16777619 (prohibida)")
    if ".slice(0, 32)" in js:
        failures.append("Check C: editorial-control.js contiene '.slice(0, 32)' (prohibido)")


def check_d_pages_yml(failures: list[str]) -> None:
    """Check D: .github/workflows/pages.yml must call the reusable gate
    (ci-gate.yml) and deploy only after it (needs: gate), downloading the
    artifact built and verified by the gate into 'path: _site'; it must not
    contain 'path: .'. The reusable gate must run the Pages build, the
    artifact checker, the repository tests, Playwright/axe and Lighthouse."""
    pages_wf = ROOT / ".github" / "workflows" / "pages.yml"
    gate_wf = ROOT / ".github" / "workflows" / "ci-gate.yml"
    if not pages_wf.exists():
        failures.append("Check D: falta .github/workflows/pages.yml")
        return
    pw = pages_wf.read_text(encoding="utf-8")
    for marker in (
        "uses: ./.github/workflows/ci-gate.yml",
        "needs: gate",
        "name: ${{ needs.gate.outputs.artifact_name }}",
        "path: _site",
    ):
        if marker not in pw:
            failures.append(f"Check D: .github/workflows/pages.yml no contiene '{marker}'")
    if re.search(r"(?m)^\s*path:\s*\./?\s*$", pw):
        failures.append("Check D: .github/workflows/pages.yml contiene 'path: .' (prohibido)")
    if not gate_wf.exists():
        failures.append("Check D: falta .github/workflows/ci-gate.yml")
        return
    gate = gate_wf.read_text(encoding="utf-8")
    for marker in (
        "workflow_call:",
        "python3 scripts/build_pages.py",
        "python3 scripts/artifact_checker.py _site",
        "npm run check",
        "scripts/qa/browser_qa.mjs",
        "lhci autorun",
        "path: _site",
    ):
        if marker not in gate:
            failures.append(f"Check D: .github/workflows/ci-gate.yml no contiene '{marker}'")
    if re.search(r"(?m)^\s*path:\s*\./?\s*$", gate):
        failures.append("Check D: .github/workflows/ci-gate.yml contiene 'path: .' (prohibido)")


def check_e_build_pages_allowlist(failures: list[str]) -> None:
    """Check E: scripts/build_pages.py must define an ALLOWLIST; every path in
    ALLOWLIST must exist in the repo; none of the forbidden paths may be in ALLOWLIST:
    editorial-control.html, editorial-control.js, any path under 'scripts/', 'content/',
    '.github/', README.md, package.json, any .md, capture files (captura-*). Also verify
    by running it as a subprocess with --out <temp dir>: the set of files in the output
    dir must equal the ALLOWLIST set exactly."""
    build_py = ROOT / "scripts" / "build_pages.py"
    if not build_py.exists():
        failures.append("Check E: falta scripts/build_pages.py")
        return
    bp = build_py.read_text(encoding="utf-8")

    # Extract ALLOWLIST items from the ALLOWLIST tuple specifically
    allowlist_match = re.search(r"ALLOWLIST\s*=\s*\((.*?)\)", bp, re.DOTALL)
    if not allowlist_match:
        failures.append("Check E: no se pudo encontrar ALLOWLIST en scripts/build_pages.py")
        return
    allowlist_items = re.findall(r'"([^"]*)"', allowlist_match.group(1))

    # Forbidden paths must not be in ALLOWLIST
    forbidden_exact = {
        "editorial-control.html",
        "editorial-control.js",
        "README.md",
        "package.json",
    }
    for item in allowlist_items:
        if (
            item in forbidden_exact
            or item.endswith(".md")
            or item.startswith("captura-")
            or item.startswith(("scripts/", "content/", ".github/"))
        ):
            failures.append(f"Check E: path prohibido '{item}' debe estar fuera de ALLOWLIST")

    # Check that ALLOWLIST items exist in repo
    for item in allowlist_items:
        if not (ROOT / item).is_file():
            failures.append(f"Check E: elemento ALLOWLIST '{item}' no existe en el repositorio")

    # Verify by running the module: output dir files must equal ALLOWLIST set exactly
    tmpdir = tempfile.mkdtemp()
    try:
        result = subprocess.run(
            [sys.executable, str(build_py), "--root", str(ROOT), "--out", tmpdir],
            capture_output=True, text=True, cwd=str(ROOT),
            timeout=30,
        )
        if result.returncode != 0:
            failures.append(f"Check E: build_pages.py fallo al ejecutarse: {result.stderr}")
        else:
            output_files = {p.name for p in Path(tmpdir).glob("*") if p.is_file()}
            if output_files != set(allowlist_items):
                failures.append(
                    f"Check E: set de archivos en output ({sorted(output_files)}) "
                    f"no coincide con ALLOWLIST ({sorted(set(allowlist_items))})"
                )
    except Exception as e:
        failures.append(f"Check E: excepcion al ejecutar build_pages.py: {e}")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def check_f_catalog_negative_invariant(failures: list[str]) -> None:
    """Check F: Catalog negative invariant.
    Load content/catalog.manifest.json; for every item: if item['published'] is True
    then item['state'] must be 'approved' and at least one of
    item['showcaseApproved'], item['socialApproved'] must be True.
    Implement it as a function and prove it catches violations:
    deep-copy the manifest, flip one item's 'published' to True without approvals,
    and assert the check fails for that mutated item."""
    manifest_path = ROOT / "content" / "catalog.manifest.json"
    if not manifest_path.exists():
        failures.append("Check F: falta content/catalog.manifest.json")
        return
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = manifest.get("items", [])

    def published_needs_effective_approval(item: dict) -> bool:
        """True si el item está publicado pero no cumple el invariant:
        state == 'approved' y al menos una de showcaseApproved/socialApproved."""
        if item.get("published") is not True:
            return False
        if item.get("state") != "approved":
            return True
        if not item.get("showcaseApproved", False) and not item.get("socialApproved", False):
            return True
        return False

    # La manifest real debe cumplir el invariant
    for item in items:
        if published_needs_effective_approval(item):
            failures.append(
                f"Check F: item '{item.get('id', '?')}' publicada=True pero sin aprobaciones efectivas"
            )

    # Prueba negativa: deep-copy, fijar published=True sin aprobaciones
    mutated = copy.deepcopy(manifest)
    target = None
    for item in mutated["items"]:
        if not item.get("published"):
            item["published"] = True
            target = item
            break
    if target is None:
        failures.append("Check F: no se pudo crear una mutación de prueba")
    elif not published_needs_effective_approval(target):
        failures.append("Check F: la función no detecta la mutación (published=True sin aprobaciones efectivas)")


def main() -> int:
    failures: list[str] = []

    check_a_index_no_editorial_reference(failures)
    check_b_editorial_html_demo_local(failures)
    check_c_editorial_js_constraints(failures)
    check_d_pages_yml(failures)
    check_e_build_pages_allowlist(failures)
    check_f_catalog_negative_invariant(failures)

    if failures:
        for failure in failures:
            print(f"FALLO: {failure}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
