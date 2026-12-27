#!/usr/bin/env python3
"""Test independiente para la Issue #80: gate CI de artefacto + QA real antes de deploy.

Valida estaticamente:
- workflow reutilizable `ci-gate.yml` con build, artifact_checker, tests,
  Playwright/axe y Lighthouse sobre el artefacto;
- `pr-validation.yml` y `pages.yml` invocan el mismo gate;
- `pages.yml` despliega solo tras el gate y descarga su artefacto;
- QA publica post-deploy enlazada contra la URL desplegada;
- acciones fijadas por SHA completo y permisos minimos;
- baseline de Lighthouse registrada sin fingir verde;
- diagnostico canonicalHealth con evidencia y enlace a IssueFlow.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"
CI_GATE = WORKFLOWS / "ci-gate.yml"
PR_VALIDATION = WORKFLOWS / "pr-validation.yml"
PAGES = WORKFLOWS / "pages.yml"
BROWSER_QA = ROOT / "scripts" / "qa" / "browser_qa.mjs"
LIGHTHOUSE_CONFIG = ROOT / ".lighthouserc.json"
LIGHTHOUSE_BASELINE = ROOT / "docs" / "lighthouse-baseline.md"
CANONICAL_DIAGNOSIS = ROOT / "docs" / "canonical-health-2026-12-27.md"
README = ROOT / "README.md"
PACKAGE = ROOT / "package.json"

SHA_ACTION_RE = re.compile(
    r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}$"
)
USES_RE = re.compile(r"^\s*-?\s*uses:\s*([^\s#]+)", re.MULTILINE)


def read(path: Path, failures: list[str]) -> str:
    if not path.exists():
        failures.append(f"falta {path.relative_to(ROOT).as_posix()}")
        return ""
    return path.read_text(encoding="utf-8")


def check_action_pins(text: str, label: str, failures: list[str]) -> None:
    for raw in USES_RE.findall(text):
        uses = raw.strip().strip("\"'")
        if uses.startswith("./"):
            continue
        if not SHA_ACTION_RE.match(uses):
            failures.append(f"{label}: accion sin SHA completo de 40 hex: {uses}")


def check_minimal_permissions(text: str, label: str, failures: list[str]) -> None:
    for forbidden in (
        "contents: write",
        "actions: write",
        "checks: write",
        "statuses: write",
        "pull-requests: write",
        "packages: write",
        "write-all",
    ):
        if forbidden in text:
            failures.append(f"{label}: permiso no minimo prohibido: {forbidden}")
    if "permissions: {}" in text and label == "ci-gate.yml":
        failures.append(f"{label}: permissions vacio no es el contrato esperado")


def check_ci_gate(failures: list[str]) -> None:
    text = read(CI_GATE, failures)
    if not text:
        return
    for marker in (
        "workflow_call:",
        "outputs:",
        "artifact_name:",
        "jobs:",
        "  build:",
        "  browser-qa:",
        "  lighthouse:",
        "needs: build",
        "permissions:\n  contents: read",
        "python3 scripts/build_pages.py --root . --out _site",
        "python3 scripts/artifact_checker.py _site",
        "npm run check",
        "uses: actions/upload-artifact@",
        "name: pages-site-${{ github.sha }}",
        "path: _site",
        "uses: actions/download-artifact@",
        "node scripts/qa/browser_qa.mjs --dist _site",
        "--expected-sha \"${{ github.sha }}\"",
        "qa-report/browser",
        "npx lhci autorun --config=.lighthouserc.json",
        "qa-lighthouse-${{ github.sha }}",
        "include-hidden-files: true",
        "if-no-files-found: error",
        "npx playwright install --with-deps chromium",
        "npm ci",
    ):
        if marker not in text:
            failures.append(f"ci-gate.yml: falta marcador requerido: {marker}")
    if text.count("uses: actions/download-artifact@") < 2:
        failures.append("ci-gate.yml: browser-qa y lighthouse deben descargar el artefacto del gate")
    if re.search(r"(?m)^\s*path:\s*\./?\s*$", text):
        failures.append("ci-gate.yml: contiene 'path: .' (prohibido)")
    check_action_pins(text, "ci-gate.yml", failures)
    check_minimal_permissions(text, "ci-gate.yml", failures)


def check_pr_validation(failures: list[str]) -> None:
    text = read(PR_VALIDATION, failures)
    if not text:
        return
    for marker in (
        "pull_request:",
        "branches: [main]",
        "uses: ./.github/workflows/ci-gate.yml",
        "permissions:\n  contents: read",
    ):
        if marker not in text:
            failures.append(f"pr-validation.yml: falta marcador requerido: {marker}")
    if "workflows/pages.yml" in text:
        failures.append("pr-validation.yml: no debe invocar pages.yml")
    check_action_pins(text, "pr-validation.yml", failures)
    check_minimal_permissions(text, "pr-validation.yml", failures)


def check_pages(failures: list[str]) -> None:
    text = read(PAGES, failures)
    if not text:
        return
    for marker in (
        "push:",
        "branches: [main]",
        "workflow_dispatch:",
        "jobs:",
        "  gate:",
        "uses: ./.github/workflows/ci-gate.yml",
        "  deploy:",
        "needs: gate",
        "name: ${{ needs.gate.outputs.artifact_name }}",
        "uses: actions/download-artifact@",
        "uses: actions/configure-pages@",
        "uses: actions/upload-pages-artifact@",
        "path: _site",
        "uses: actions/deploy-pages@",
        "  public-qa:",
        "needs: deploy",
        "DEPLOYED_URL: ${{ needs.deploy.outputs.page_url }}",
        "node scripts/qa/browser_qa.mjs",
        "--url \"$DEPLOYED_URL\"",
        "--expected-sha \"$EXPECTED_SHA\"",
        "--page index.html",
        "--page privacidad.html",
        "qa-report/public",
    ):
        if marker not in text:
            failures.append(f"pages.yml: falta marcador requerido: {marker}")
    if re.search(r"(?m)^\s*path:\s*\./?\s*$", text):
        failures.append("pages.yml: contiene 'path: .' (prohibido)")
    if "scripts/build_pages.py" in text:
        failures.append("pages.yml: no debe reconstruir el sitio; debe desplegar el artefacto del gate")
    if text.count("pages: write") != 1 or text.count("id-token: write") != 1:
        failures.append("pages.yml: pages:write e id-token:write deben limitarse al job deploy")
    # El job deploy debe aparecer despues del gate y con needs: gate.
    deploy_match = re.search(r"^  deploy:\n(.*?)(?=^  [a-z-]+:|\Z)", text, re.MULTILINE | re.DOTALL)
    if deploy_match:
        deploy_block = deploy_match.group(1)
        if "needs: gate" not in deploy_block:
            failures.append("pages.yml: el job deploy no depende de gate")
        if "download-artifact@" not in deploy_block:
            failures.append("pages.yml: deploy no descarga el artefacto del gate")
        if "upload-pages-artifact@" not in deploy_block or "deploy-pages@" not in deploy_block:
            failures.append("pages.yml: deploy no publica el artefacto con Pages")
    else:
        failures.append("pages.yml: no se encontro el bloque del job deploy")
    public_match = re.search(r"^  public-qa:\n(.*?)\Z", text, re.MULTILINE | re.DOTALL)
    if not public_match or "needs: deploy" not in public_match.group(1):
        failures.append("pages.yml: public-qa debe ejecutarse despues de deploy")
    check_action_pins(text, "pages.yml", failures)
    check_minimal_permissions(text, "pages.yml", failures)


def check_browser_qa_script(failures: list[str]) -> None:
    text = read(BROWSER_QA, failures)
    if not text:
        return
    for marker in (
        "from \"playwright\"",
        "axe-core/axe.min.js",
        "chromium.launch",
        "page.on(\"console\"",
        "page.on(\"pageerror\"",
        "page.on(\"response\"",
        "page.on(\"requestfailed\"",
        "ownHttpErrors",
        "ownRequestFailures",
        "axe.run(document",
        "critical",
        "serious",
        "desktop",
        "mobile",
        "--dist",
        "--url",
        "--expected-sha",
        "discoverHtmlPages",
        "report.json",
        "summary.md",
        "screenshots",
        "GITHUB_STEP_SUMMARY",
    ):
        if marker not in text:
            failures.append(f"browser_qa.mjs: falta marcador de QA real: {marker}")
    if "consoleErrors" in text and "for (const error of consoleErrors)" not in text:
        failures.append("browser_qa.mjs: no falla ante errores de consola")


def check_lighthouse(failures: list[str]) -> None:
    if not LIGHTHOUSE_CONFIG.exists():
        failures.append("falta .lighthouserc.json")
    else:
        try:
            config = json.loads(LIGHTHOUSE_CONFIG.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            failures.append(f".lighthouserc.json invalido: {exc}")
            config = {}
        collect = config.get("ci", {}).get("collect", {})
        if collect.get("staticDistDir") != "./_site":
            failures.append(".lighthouserc.json: staticDistDir debe ser ./_site")
        matrix = config.get("ci", {}).get("assert", {}).get("assertMatrix", [])
        if len(matrix) < 2:
            failures.append(".lighthouserc.json: assertMatrix debe cubrir index y privacidad")
        else:
            by_pattern = {entry.get("matchingUrlPattern", ""): entry.get("assertions", {}) for entry in matrix}
            index_assertions = next((v for k, v in by_pattern.items() if "index" in k), {})
            privacy_assertions = next((v for k, v in by_pattern.items() if "privacidad" in k), {})
            for assertions, label in ((index_assertions, "index"), (privacy_assertions, "privacidad")):
                for key in ("categories:accessibility", "categories:best-practices"):
                    entry = assertions.get(key)
                    if not entry or entry[0] != "error" or entry[1].get("minScore", 0) < 0.95:
                        failures.append(f".lighthouserc.json: {label} debe exigir {key} error >= 0.95")
                perf = assertions.get("categories:performance")
                if not perf or perf[0] != "warn" or perf[1].get("minScore", 0) < 0.9:
                    failures.append(f".lighthouserc.json: {label} debe registrar performance warn >= 0.9")
            seo_index = index_assertions.get("categories:seo")
            if not seo_index or seo_index[0] != "error" or seo_index[1].get("minScore", 0) < 0.95:
                failures.append(".lighthouserc.json: index debe exigir SEO error >= 0.95")
            seo_privacy = privacy_assertions.get("categories:seo")
            if not seo_privacy or seo_privacy[0] != "warn":
                failures.append(".lighthouserc.json: privacidad debe registrar SEO como warn (borrador noindex)")
    baseline = read(LIGHTHOUSE_BASELINE, failures)
    for marker in ("Issue #80", "privacidad.html", "noindex", "0.54", "0.90", "Performance"):
        if marker not in baseline:
            failures.append(f"docs/lighthouse-baseline.md: falta evidencia de baseline: {marker}")


def check_docs_and_package(failures: list[str]) -> None:
    readme = read(README, failures)
    for marker in (
        "Issue #80",
        "ci-gate.yml",
        "browser_qa.mjs",
        "lighthouse",
        "canonical-health-2026-12-27.md",
    ):
        if marker.lower() not in readme.lower():
            failures.append(f"README.md: falta documentacion de Issue #80: {marker}")
    canonical = read(CANONICAL_DIAGNOSIS, failures)
    for marker in (
        "95d2cacb279714482594df9e0928f704facabcbe",
        "78e44d6967d4acd3c560abd72452837abf731116",
        "rev-list --objects --all --missing=print",
        "issues/39",
        "main",
    ):
        if marker not in canonical:
            failures.append(f"docs/canonical-health-2026-12-27.md: falta evidencia: {marker}")
    if PACKAGE.exists():
        package = json.loads(PACKAGE.read_text(encoding="utf-8"))
        scripts = package.get("scripts", {})
        for name in ("qa-browser", "qa-lighthouse", "build-pages", "check-artifact", "test-issue80"):
            if name not in scripts:
                failures.append(f"package.json: falta script {name}")
        if "test_issue80_ci_gate.py" not in scripts.get("check", ""):
            failures.append("package.json: check no ejecuta test_issue80_ci_gate.py")
        deps = package.get("devDependencies", {})
        for dep in ("playwright", "axe-core", "@lhci/cli"):
            if dep not in deps:
                failures.append(f"package.json: falta devDependency {dep}")
        lock = ROOT / "package-lock.json"
        if not lock.exists():
            failures.append("falta package-lock.json para npm ci")
        else:
            lock_data = json.loads(lock.read_text(encoding="utf-8"))
            lock_deps = lock_data.get("packages", {}).get("", {}).get("devDependencies", {})
            for dep in ("playwright", "axe-core", "@lhci/cli"):
                if dep not in lock_deps:
                    failures.append(f"package-lock.json: falta devDependency {dep}")
    else:
        failures.append("falta package.json")


def check_negative_pin_proof(failures: list[str]) -> None:
    unpinned = "steps:\n  - uses: actions/checkout@v6\n"
    errors: list[str] = []
    check_action_pins(unpinned, "neg", errors)
    if not errors:
        failures.append("prueba negativa: check_action_pins no detecta una accion sin SHA")


def main() -> int:
    failures: list[str] = []
    check_ci_gate(failures)
    check_pr_validation(failures)
    check_pages(failures)
    check_browser_qa_script(failures)
    check_lighthouse(failures)
    check_docs_and_package(failures)
    check_negative_pin_proof(failures)

    if failures:
        for failure in failures:
            print(f"FALLO: {failure}")
        return 1
    print("ISSUE80_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
