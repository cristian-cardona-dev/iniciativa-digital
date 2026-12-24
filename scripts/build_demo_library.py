#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "content" / "catalog.manifest.json"


def escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a local, non-public demo library preview")
    parser.add_argument("--out", default="_demo_library", help="Output directory relative to repository root")
    args = parser.parse_args()

    catalog = json.loads(MANIFEST.read_text(encoding="utf-8"))
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)

    assets = {asset.get("id"): asset for asset in catalog.get("assets", []) if isinstance(asset, dict)}
    for asset in catalog.get("assets", []):
        if not isinstance(asset, dict):
            continue
        asset_path = asset.get("path")
        if not isinstance(asset_path, str):
            continue
        source = ROOT / asset_path
        if not source.exists():
            continue
        destination = out / asset_path
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    for fallback in ("logo.svg", "logo-compact.svg"):
        source = ROOT / fallback
        if source.exists():
            shutil.copy2(source, out / fallback)

    cards: list[str] = []
    for item in catalog.get("items", []):
        item_id = escape(item.get("id", ""))
        title = escape(item.get("title", "Sin título"))
        categories = ", ".join(escape(category) for category in item.get("categories", []))
        formats = ", ".join(escape(item_format) for item_format in item.get("formats", []))
        brief = escape(item.get("brief", "Brief pendiente"))
        prompt = escape(item.get("prompt", "Prompt pendiente"))
        generation_status = escape(item.get("generation_status", "draft"))
        cost_estimated = item.get("cost_estimated", 0)
        cost_real = item.get("cost_real", 0)
        qa = item.get("qa", {}) if isinstance(item.get("qa", {}), dict) else {}
        qa_text = ", ".join(f"{escape(key)}: {escape(value)}" for key, value in qa.items())

        asset_id = item.get("asset_id")
        asset = assets.get(asset_id)
        asset_path = asset.get("path") if asset else None
        asset_src = escape(asset_path) if asset_path and (ROOT / asset_path).exists() else "logo.svg"

        cards.append(f"""
        <article class="demo-card" data-category="{' '.join(item.get('categories', []))}" data-format="{' '.join(item.get('formats', []))}">
          <img src="{asset_src}" alt="{title} — demo sintética">
          <div class="demo-card-copy">
            <span class="status">{generation_status}</span>
            <h2>{title}</h2>
            <p><b>Categorías:</b> {categories}</p>
            <p><b>Formatos:</b> {formats}</p>
            <p><b>Brief:</b> {brief}</p>
            <details><summary>Prompt y QA</summary><p><b>Prompt:</b> {prompt}</p><p><b>QA:</b> {qa_text}</p></details>
            <p class="cost">Coste estimado: {escape(cost_estimated)} · Coste real: {escape(cost_real)} · Sin job de pago</p>
          </div>
        </article>
        """)

    page = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Biblioteca local de demos · GEOS Digital</title>
<style>
:root{{--bg:#0B0B1A;--surface:#1F1F2E;--ink:#F5F7FF;--muted:#B3BDD2;--violet:#7D2AFF;--tech:#00E5FF;--cta:#FF2E8A}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:Arial,sans-serif}}main{{width:min(1180px,calc(100% - 32px));margin:auto;padding:48px 0 80px}}.notice{{border-left:4px solid var(--tech);padding:12px 16px;background:var(--surface);color:var(--muted)}}.filters{{display:flex;gap:8px;flex-wrap:wrap;margin:24px 0}}button{{border:1px solid var(--violet);background:var(--surface);color:var(--ink);padding:10px 14px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:20px}}.demo-card{{background:var(--surface);overflow:hidden}}.demo-card img{{width:100%;height:auto;aspect-ratio:16/10;object-fit:cover;background:var(--bg)}}.demo-card-copy{{padding:18px}}.demo-card h2{{font-size:22px;margin:8px 0}}.status{{display:inline-block;background:var(--violet);color:white;padding:4px 8px}}details{{margin-top:12px}}summary{{cursor:pointer}}.cost{{color:var(--muted);font-size:14px}}[hidden]{{display:none!important}}@media(max-width:600px){{main{{width:calc(100% - 24px);padding-top:24px}}}}
@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto}}}}
</style></head><body><main>
<div class="notice"><b>PREVIEW LOCAL — NO PUBLICADO.</b> Las piezas son sintéticas o reutilizadas. No consumen créditos ni representan clientes, derechos o autorizaciones reales.</div>
<h1>Biblioteca de demostraciones</h1>
<div class="filters"><button type="button" data-filter="all">Todas</button><button type="button" data-filter="UGC">UGC</button><button type="button" data-filter="influencer">Influencer</button><button type="button" data-filter="producto">Producto</button><button type="button" data-filter="educacion">Educación</button><button type="button" data-filter="3d">3D</button><button type="button" data-filter="animacion">Animación</button><button type="button" data-filter="motion-graphics">Motion graphics</button></div>
<div class="grid" id="demo-grid">{''.join(cards)}</div>
</main><script>
const buttons=[...document.querySelectorAll('[data-filter]')];const cards=[...document.querySelectorAll('.demo-card')];buttons.forEach(button=>button.addEventListener('click',()=>{{const filter=button.dataset.filter;cards.forEach(card=>{{card.hidden=filter!='all'&&!card.dataset.category.includes(filter)}})}}));
</script></body></html>"""

    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"out": str(out), "items": len(catalog.get("items", []))}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
