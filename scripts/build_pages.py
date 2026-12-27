#!/usr/bin/env python3
"""Construye el directorio de publicacion para GitHub Pages.

El workflow de Pages ejecuta este script despues del checkout y sube
unicamente el directorio de salida. La publicacion usa una allowlist
explicita: solo se copian los archivos listados en ALLOWLIST; el resto
del repositorio (editorial-control, tests, .github, README, package.json,
capturas, etc.) queda fuera de la web publica.

Ademas de la allowlist estatica, el artefacto incluye las dependencias
publicas que index.html referencia en tiempo de ejecucion (Issue #74):

1. PUBLIC_SCRIPTS: scripts/social-embeds.js y scripts/showcase-gallery.js,
   copiados preservando su ruta anidada (nunca aplanados en la raiz).
2. content/catalog.manifest.json: aqui es una PROYECCION PUBLICA
   sanitizada del manifiesto editorial interno. Solo incluye piezas con
   showcaseApproved=true (sin fallback a otros estados) y solo los campos
   necesarios para renderizar: sin prompts, costes, job/asset IDs,
   derechos, consentimientos, QA, campanas, versiones ni estados.
3. assets/: unicamente los archivos referenciados por esa proyeccion,
   con sus rutas reescritas dentro del artefacto.

Antes de publicar, verify_artifact() comprueba que el artefacto es
autocontenido: cualquier referencia local sin archivo, archivo fuera de
la allowlist publica o campo interno en el manifiesto publico hace
fallar el build (fail closed).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

# La raiz del repositorio es el padre del directorio de este script.
ROOT = Path(__file__).resolve().parent.parent

# Allowlist explicita: solo estos archivos (rutas relativas al repo,
# separadas por posix) se publican. Elementos prohibidos en la
# publicacion (nunca en ALLOWLIST): editorial-control.html,
# editorial-control.js, cualquier ruta bajo scripts/, content/,
# .github/, README.md, package.json, cualquier .md, y capturas
# (captura-*). Esta lista se mantiene intacta por contrato con los
# Checks E de test_issue69_governance.py y verify_web.py: los archivos
# de la allowlist se copian en la RAIZ del artefacto.
ALLOWLIST = (
    "index.html",
    "privacidad.html",
    "favicon.svg",
    "logo.svg",
    "logo-compact.svg",
    "og-image.svg",
    "assistant-concept.svg",
    "desktop-screenshot.webp",
    "pillar-assistant.svg",
    "pillar-automation.svg",
    "pillar-content.svg",
    "pillar-growth.svg",
    "reel-sample.svg",
    "carousel-sample.svg",
    "post-sample.svg",
    "story-sample.svg",
    "reel-dulcero.svg",
    "marea-paella.svg",
    "marea-bistro-demo.svg",
    "sal-navaja-demo.svg",
    "sensaciones-kids-catalogo.svg",
    "llms.txt",
    "robots.txt",
)

# Dependencias JS publicas referenciadas por index.html en tiempo de
# ejecucion. Se copian preservando su ruta anidada dentro del artefacto.
PUBLIC_SCRIPTS = (
    "scripts/social-embeds.js",
    "scripts/showcase-gallery.js",
)

# Ruta del manifiesto dentro del artefacto (la que la galeria hace
# fetch con './content/catalog.manifest.json'). Su contenido es la
# proyeccion publica, nunca el manifiesto editorial interno.
MANIFEST_REL = "content/catalog.manifest.json"

# Destino de los assets de la proyeccion publica.
ASSETS_DIR = "assets"

# Campos que la galeria publica necesita para renderizar una pieza.
PUBLIC_ITEM_FIELDS = (
    "id",
    "title",
    "categories",
    "formats",
    "brief",
    "demo",
    "concept",
    "showcaseApproved",
    "assets",
)

# Campos opcionales: solo se publican si superan la validacion.
OPTIONAL_ITEM_FIELDS = (
    "embed",
    "externalUrl",
)

# Campos de un registro de asset en la proyeccion publica.
PUBLIC_ASSET_FIELDS = (
    "id",
    "path",
    "accessibility",
)

# Campos internos/privados que jamas pueden aparecer en la proyeccion
# publica (prompts, costes, trazabilidad, derechos, consentimientos,
# gobernanza editorial y metadatos internos).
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
        "note",
        "language",
        "synthetic",
        "issue",
    }
)

# Tokens internos que no deben aparecer en NINGUN texto del artefacto.
FORBIDDEN_ARTIFACT_TOKENS = (
    "editorial-control",
    "DEMO LOCAL",
    "localStorage",
    "sessionStorage",
    "catalog.examples",
    "catalog.schema",
    "job_id",
    "asset_id",
    "cost_estimated",
    "cost_real",
    "generation_status",
    "socialApproved",
    "state_transitions",
)

# Tokens internos (forma de clave JSON) que no deben aparecer en el
# manifiesto publico. La forma con dos puntos evita falsos positivos con
# palabras comunes del texto del sitio (p. ej. 'consentimiento').
FORBIDDEN_MANIFEST_TOKENS = (
    '"prompt":',
    '"qa":',
    '"rights":',
    '"consent":',
    '"campaigns":',
    '"versions":',
    '"metadata":',
    '"taxonomy":',
    '"state":',
    '"published":',
    '"in_production":',
    '"socialApproved":',
    '"generation_status":',
)

# Hosts oficiales admitidos para embeds (espejo de social-embeds.js).
EMBED_PROVIDERS = {
    "youtube.com": "youtube",
    "youtube-nocookie.com": "youtube",
    "youtu.be": "youtube",
    "instagram.com": "instagram",
    "tiktok.com": "tiktok",
    "linkedin.com": "linkedin",
}

# Extensiones que se consideran referencias locales de fichero.
KNOWN_EXTENSIONS = frozenset(
    {
        "html",
        "htm",
        "js",
        "mjs",
        "css",
        "json",
        "svg",
        "png",
        "jpg",
        "jpeg",
        "webp",
        "gif",
        "ico",
        "woff",
        "woff2",
        "ttf",
        "otf",
        "eot",
        "txt",
        "xml",
        "webmanifest",
        "pdf",
    }
)

REF_ATTR_RE = re.compile(r"""(?is)\b(?:src|href|poster)\s*=\s*["']([^"']*)["']""")
SRCSET_ATTR_RE = re.compile(r"""(?is)\bsrcset\s*=\s*["']([^"']*)["']""")
CSS_URL_RE = re.compile(r"""(?is)url\(\s*["']?([^"')]+)["']?\s*\)""")
INLINE_SCRIPT_RE = re.compile(r"(?is)<script\b[^>]*>(.*?)</script>")
JS_STRING_RE = re.compile(r"""(?:\"([^\n\"]*)\"|'([^\n']*)'|`([^`\n]*)`)""")


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Copia los archivos de la allowlist a un directorio de salida."
    )
    parser.add_argument(
        "--root",
        default=str(ROOT),
        help="raiz del repositorio (por defecto la raiz del repo)",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="directorio de salida (por defecto <root>/_site)",
    )
    args = parser.parse_args(argv)
    root = Path(args.root)
    if args.out is not None:
        out = Path(args.out)
    else:
        out = root / "_site"
    return root, out


def _normalized_https_host(url: str) -> str | None:
    """Host normalizado (sin www.) si la URL es https absoluta; si no None."""
    try:
        parts = urlsplit(url)
    except ValueError:
        return None
    if parts.scheme != "https" or not parts.hostname:
        return None
    return parts.hostname.lower().removeprefix("www.")


def _validated_embed(embed):
    """Devuelve {provider,url} si el embed es publicable; si no, None."""
    if not isinstance(embed, dict):
        return None
    url = embed.get("url")
    if not isinstance(url, str):
        return None
    host = _normalized_https_host(url)
    if host is None or host not in EMBED_PROVIDERS:
        return None
    provider = embed.get("provider")
    expected = EMBED_PROVIDERS[host]
    if provider is not None and (not isinstance(provider, str) or provider != expected):
        return None
    return {"provider": expected, "url": url}


def _is_https_url(value) -> bool:
    return isinstance(value, str) and _normalized_https_host(value) is not None


def validate_asset_source(path, item_id: str) -> str:
    """Valida el path de un asset aprobado y devuelve su ruta relativa posix.

    Falla (SystemExit) si la ruta es absoluta, escapa de la raiz o apunta
    a contenido interno prohibido: el artefacto publico jamas debe
    arrastrar fuentes internas, fixtures ni manifiestos privados.
    """
    if not isinstance(path, str) or not path.strip():
        raise SystemExit(
            f"ERROR: la pieza aprobada {item_id} referencia un asset sin path"
        )
    normalized = path.replace("\\", "/").strip()
    if normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized):
        raise SystemExit(f"ERROR: asset con ruta absoluta: {path}")
    parts = [part for part in normalized.split("/") if part not in ("", ".")]
    if any(part == ".." for part in parts):
        raise SystemExit(f"ERROR: asset con ruta fuera del repositorio: {path}")
    rel = "/".join(parts)
    if rel.startswith(
        ("scripts/", "content/", ".github/", "_demo_library/", "docs/")
    ):
        raise SystemExit(f"ERROR: asset que apunta a contenido interno: {path}")
    name = parts[-1]
    if (
        name.startswith("editorial-control")
        or name.startswith("captura-")
        or name.startswith(".")
        or name.endswith(".md")
        or name in ("README.md", "package.json")
    ):
        raise SystemExit(f"ERROR: asset prohibido para la publicacion: {path}")
    return rel


def _walk_keys(node):
    if isinstance(node, dict):
        for key, value in node.items():
            yield key
            yield from _walk_keys(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk_keys(value)


def public_manifest_problems(public) -> list[str]:
    """Problemas estructurales de la proyeccion publica (lista vacia = ok)."""
    problems: list[str] = []
    if not isinstance(public, dict) or set(public) != {"items", "assets"}:
        return ["el manifiesto publico solo debe contener 'items' y 'assets'"]
    if not isinstance(public["items"], list) or not isinstance(public["assets"], list):
        return ["'items' y 'assets' deben ser listas"]

    forbidden_seen = sorted(set(_walk_keys(public)) & FORBIDDEN_PUBLIC_KEYS)
    for key in forbidden_seen:
        problems.append(f"el manifiesto publico expone el campo interno '{key}'")

    seen_ids: set[str] = set()
    for item in public["items"]:
        if not isinstance(item, dict):
            problems.append("item no valido en el manifiesto publico")
            continue
        item_id = item.get("id", "?")
        if item.get("showcaseApproved") is not True:
            problems.append(f"item {item_id} sin showcaseApproved=true explicito")
        unknown = set(item) - set(PUBLIC_ITEM_FIELDS) - set(OPTIONAL_ITEM_FIELDS)
        if unknown:
            problems.append(
                f"item {item_id} con campos no publicables: {', '.join(sorted(unknown))}"
            )
        if not isinstance(item_id, str) or not item_id:
            problems.append("item sin id en el manifiesto publico")
        elif item_id in seen_ids:
            problems.append(f"id duplicado en el manifiesto publico: {item_id}")
        else:
            seen_ids.add(item_id)

    asset_ids: set[str] = set()
    for asset in public["assets"]:
        if not isinstance(asset, dict):
            problems.append("asset no valido en el manifiesto publico")
            continue
        asset_id = asset.get("id", "?")
        unknown = set(asset) - set(PUBLIC_ASSET_FIELDS)
        if unknown:
            problems.append(
                f"asset {asset_id} con campos no publicables: {', '.join(sorted(unknown))}"
            )
        path = asset.get("path")
        if not isinstance(path, str) or not path.startswith(f"{ASSETS_DIR}/"):
            problems.append(f"asset {asset_id} con path fuera de {ASSETS_DIR}/: {path}")
        accessibility = asset.get("accessibility")
        if not isinstance(accessibility, dict) or set(accessibility) != {"alt"}:
            problems.append(
                f"asset {asset_id}: accessibility solo debe contener 'alt'"
            )
        if asset_id in asset_ids:
            problems.append(f"asset duplicado en el manifiesto publico: {asset_id}")
        asset_ids.add(asset_id)

    return problems


def project_public_catalog(catalog: dict) -> tuple[dict, list[tuple[str, str]], list[str]]:
    """Deriva la proyeccion publica sanitizada del manifiesto editorial.

    Devuelve (manifiesto_publico, pares (origen, destino) de assets,
    avisos). Solo las piezas con showcaseApproved=true; nunca fallback a
    estados como 'approved' ni a ningun otro campo. Falla si una pieza
    aprobada referencia un asset inexistente o inseguro.
    """
    warnings: list[str] = []
    items = catalog.get("items")
    if not isinstance(items, list):
        raise SystemExit(f"ERROR: {MANIFEST_REL} no contiene una lista de items")

    assets_by_id = {}
    for asset in catalog.get("assets") or []:
        if isinstance(asset, dict) and asset.get("id") is not None:
            assets_by_id[asset["id"]] = asset

    public_items: list[dict] = []
    public_assets: list[dict] = []
    asset_copies: list[tuple[str, str]] = []
    seen_assets: set[str] = set()

    for item in items:
        # Aprobacion explicita de showcase, sin ningun fallback.
        if not isinstance(item, dict) or item.get("showcaseApproved") is not True:
            continue
        item_id = item.get("id")
        if not isinstance(item_id, str) or not item_id:
            raise SystemExit("ERROR: una pieza aprobada no tiene id")

        record = {field: item[field] for field in PUBLIC_ITEM_FIELDS if field in item}
        record["showcaseApproved"] = True

        if item.get("embed") is not None:
            embed = _validated_embed(item["embed"])
            if embed is None:
                warnings.append(
                    f"pieza {item_id}: embed no publicable, se omite de la proyeccion"
                )
            else:
                record["embed"] = embed
        if item.get("externalUrl") is not None:
            if _is_https_url(item["externalUrl"]):
                record["externalUrl"] = item["externalUrl"]
            else:
                warnings.append(
                    f"pieza {item_id}: externalUrl no https, se omite de la proyeccion"
                )

        public_items.append(record)

        for asset_id in record.get("assets") or []:
            if asset_id in seen_assets:
                continue
            asset = assets_by_id.get(asset_id)
            if asset is None:
                raise SystemExit(
                    f"ERROR: la pieza aprobada {item_id} referencia el asset inexistente {asset_id}"
                )
            source = validate_asset_source(asset.get("path"), item_id)
            seen_assets.add(asset_id)
            raw_accessibility = asset.get("accessibility")
            accessibility = raw_accessibility if isinstance(raw_accessibility, dict) else {}
            alt = accessibility.get("alt")
            public_assets.append(
                {
                    "id": asset_id,
                    "path": f"{ASSETS_DIR}/{source}",
                    "accessibility": {
                        "alt": alt
                        if isinstance(alt, str) and alt
                        else record.get("title") or "Pieza aprobada"
                    },
                }
            )
            asset_copies.append((source, f"{ASSETS_DIR}/{source}"))

    public = {"items": public_items, "assets": public_assets}
    problems = public_manifest_problems(public)
    if problems:
        raise SystemExit(
            "ERROR: proyeccion publica invalida: " + "; ".join(problems)
        )
    return public, asset_copies, warnings


def _local_ref_values(text: str) -> list[str]:
    """Referencias locales candidatas en el texto de un fichero."""
    values: list[str] = []
    values.extend(REF_ATTR_RE.findall(text))
    for srcset in SRCSET_ATTR_RE.findall(text):
        for candidate in srcset.split(","):
            parts = candidate.strip().split()
            if parts:
                values.append(parts[0])
    values.extend(CSS_URL_RE.findall(text))
    for script in INLINE_SCRIPT_RE.findall(text):
        for match in JS_STRING_RE.finditer(script):
            values.append(next(group for group in match.groups() if group is not None))
    return values


def _js_string_values(text: str) -> list[str]:
    return [
        next(group for group in match.groups() if group is not None)
        for match in JS_STRING_RE.finditer(text)
    ]


def _iter_local_refs(values):
    for raw in values:
        value = raw.strip()
        if not value:
            continue
        if value.startswith(("#", "mailto:", "tel:", "sms:", "data:", "javascript:", "//")):
            continue
        if "://" in value:
            continue
        value = value.split("#", 1)[0].split("?", 1)[0]
        if not value:
            continue
        name = value.rsplit("/", 1)[-1]
        extension = name.rsplit(".", 1)[1].lower() if "." in name else ""
        if extension not in KNOWN_EXTENSIONS:
            continue
        yield value


def check_local_references(out: Path) -> list[str]:
    """Toda referencia local del artefacto debe resolverse a un fichero.

    - HTML/SVG: atributos src/href/poster/srcset y url() del CSS.
    - HTML: literales de cadena de los scripts inline (base: el directorio
      del propio HTML, que es la base del documento).
    - JS: literales de cadena con extension conocida, resueltos contra la
      raiz del artefacto (los scripts se cargan desde paginas raiz).
    """
    problems: list[str] = []
    out = Path(out)
    root_resolved = out.resolve()

    def check(base: Path, ref: str, rel: str) -> None:
        target = (base / ref)
        try:
            resolved = target.resolve()
        except OSError:
            problems.append(f"{rel}: referencia local invalida: {ref}")
            return
        if resolved != root_resolved and root_resolved not in resolved.parents:
            problems.append(f"{rel}: referencia local fuera del artefacto: {ref}")
            return
        if not resolved.is_file():
            problems.append(f"{rel}: referencia local ausente en el artefacto: {ref}")

    for path in sorted(out.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix not in (".html", ".htm", ".svg", ".css", ".js", ".mjs"):
            continue
        rel = path.relative_to(out).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if suffix in (".html", ".htm", ".svg"):
            for ref in _iter_local_refs(_local_ref_values(text)):
                check(path.parent, ref, rel)
        elif suffix == ".css":
            for ref in _iter_local_refs(CSS_URL_RE.findall(text)):
                check(path.parent, ref, rel)
        elif suffix in (".js", ".mjs"):
            # Los scripts se ejecutan en el contexto del documento raiz.
            for ref in _iter_local_refs(_js_string_values(text)):
                check(out, ref, rel)
    return problems


def leak_problems(public: dict, catalog: dict, out: Path) -> list[str]:
    """El manifiesto publico no puede filtrar piezas ni metadatos internos."""
    problems: list[str] = []
    try:
        raw = (out / MANIFEST_REL).read_text(encoding="utf-8")
    except OSError as exc:
        return [f"no se pudo leer {MANIFEST_REL} del artefacto: {exc}"]

    for token in FORBIDDEN_MANIFEST_TOKENS:
        if token in raw:
            problems.append(f"{MANIFEST_REL} contiene el token interno {token}")

    public_ids = {
        item.get("id") for item in public.get("items", []) if isinstance(item, dict)
    }
    for item in catalog.get("items") or []:
        if not isinstance(item, dict) or item.get("showcaseApproved") is True:
            continue
        item_id = item.get("id")
        if isinstance(item_id, str) and item_id in public_ids:
            problems.append(f"el manifiesto publico incluye la pieza no aprobada {item_id}")
        for field in ("id", "title", "prompt"):
            value = item.get(field)
            if isinstance(value, str) and value and value in raw:
                problems.append(
                    f"el manifiesto publico filtra '{field}' de la pieza no aprobada {item_id}"
                )

    # Ningun fichero del artefacto puede arrastrar marcadores internos.
    for path in sorted(out.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in (
            ".html",
            ".htm",
            ".js",
            ".css",
            ".json",
            ".svg",
            ".txt",
        ):
            continue
        rel = path.relative_to(out).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for token in FORBIDDEN_ARTIFACT_TOKENS:
            if token in text:
                problems.append(f"{rel}: contiene el token interno '{token}'")
    return problems


def verify_artifact(
    out: Path,
    expected: set[str],
    public: dict,
    catalog: dict,
) -> list[str]:
    """Problemas que impiden publicar el artefacto (lista vacia = ok)."""
    problems: list[str] = []
    actual = {
        path.relative_to(out).as_posix() for path in out.rglob("*") if path.is_file()
    }
    for rel in sorted(expected - actual):
        problems.append(f"falta en el artefacto: {rel}")
    for rel in sorted(actual - expected):
        problems.append(f"archivo fuera de la allowlist publica: {rel}")
    problems.extend(public_manifest_problems(public))
    problems.extend(leak_problems(public, catalog, out))
    problems.extend(check_local_references(out))
    return problems


def _prepare_out(root: Path, out: Path) -> None:
    """Vacia y crea el directorio de salida con protecciones basicas."""
    if out.exists():
        if not out.is_dir():
            raise SystemExit(f"ERROR: la salida {out} no es un directorio")
        resolved = out.resolve()
        for protected in (root.resolve(), ROOT.resolve()):
            if resolved == protected:
                raise SystemExit(f"ERROR: la salida {out} no puede ser la raiz")
        if (out / ".git").exists():
            raise SystemExit(f"ERROR: la salida {out} contiene un .git")
        shutil.rmtree(out)
    out.mkdir(parents=True)


def _copy(root: Path, out: Path, rel: str, expected: set[str], dest: str | None = None) -> None:
    target = dest or rel
    destination = out / target
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(root / rel, destination)
    expected.add(target)


def build(root: Path, out: Path) -> None:
    if not root.is_dir():
        raise SystemExit(f"ERROR: la raiz {root} no existe")
    missing = [rel for rel in ALLOWLIST if not (root / rel).is_file()]
    if missing:
        raise SystemExit(f"ERROR: falta en la allowlist: {', '.join(missing)}")
    missing_scripts = [rel for rel in PUBLIC_SCRIPTS if not (root / rel).is_file()]
    if missing_scripts:
        raise SystemExit(
            f"ERROR: falta el script publico referenciado por index.html: {', '.join(missing_scripts)}"
        )
    manifest_path = root / MANIFEST_REL
    if not manifest_path.is_file():
        raise SystemExit(f"ERROR: falta {MANIFEST_REL}")
    try:
        catalog = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise SystemExit(f"ERROR: {MANIFEST_REL} no es JSON valido: {exc}")

    # La proyeccion se calcula ANTES de tocar la salida: un manifiesto
    # roto no destruye un artefacto anterior valido.
    public, asset_copies, warnings = project_public_catalog(catalog)

    _prepare_out(root, out)

    expected: set[str] = set()
    for rel in ALLOWLIST:
        _copy(root, out, rel, expected)
    for rel in PUBLIC_SCRIPTS:
        _copy(root, out, rel, expected)

    # Manifiesto PUBLICO: nunca se copia el manifiesto editorial interno.
    manifest_out = out / MANIFEST_REL
    manifest_out.parent.mkdir(parents=True, exist_ok=True)
    manifest_out.write_text(
        json.dumps(public, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    expected.add(MANIFEST_REL)

    for source, dest in asset_copies:
        _copy(root, out, source, expected, dest=dest)

    problems = verify_artifact(out, expected, public, catalog)
    if problems:
        raise SystemExit(
            "ERROR: el artefacto de Pages no es autocontenido:\n  - "
            + "\n  - ".join(problems)
        )

    print(f"Publicacion: {len(expected)} archivos copiados en {out}")
    print(f"  - allowlist estatica: {len(ALLOWLIST)}")
    print(f"  - scripts publicos: {len(PUBLIC_SCRIPTS)}")
    print(
        f"  - manifiesto publico: {MANIFEST_REL} "
        f"({len(public['items'])} piezas aprobadas, {len(public['assets'])} assets)"
    )
    for source, _ in asset_copies:
        print(f"  - asset publico: {source}")
    for warning in warnings:
        print(f"AVISO: {warning}")


def main(argv=None) -> None:
    root, out = parse_args(argv)
    build(root, out)


if __name__ == "__main__":
    main()
