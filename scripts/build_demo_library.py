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
        <article class="demo-card" data-category="{' '.join(item.get('categories', []))}" data-format="{' '.join(item.get('formats', []))}" data-item-id="{item_id}">
          <img data-demo-media src="{asset_src}" alt="{title} — demo sintética">
          <div class="demo-card-copy">
            <span class="status">{generation_status}</span>
            <h2>{title}</h2>
            <p><b>Categorías:</b> {categories}</p>
            <p><b>Formatos:</b> {formats}</p>
            <p>{brief}</p>
            <button type="button" class="demo-open" data-demo-open="{item_id}" aria-haspopup="dialog">Ver detalle</button>
            <p class="cost">Coste estimado: {escape(cost_estimated)} · Coste real: {escape(cost_real)} · Sin job de pago</p>
          </div>
        </article>
        """)

    page = f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" type="image/svg+xml" href="logo.svg"><title>Biblioteca local de demos · GEOS Digital</title>
<style>
:root{{--bg:#0B0B1A;--surface:#1F1F2E;--ink:#F5F7FF;--muted:#B3BDD2;--violet:#7D2AFF;--tech:#00E5FF;--cta:#FF2E8A;--focus:#00E5FF}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font-family:Arial,sans-serif}}main{{width:min(1180px,calc(100% - 32px));margin:auto;padding:48px 0 80px}}.notice{{border-left:4px solid var(--tech);padding:12px 16px;background:var(--surface);color:var(--muted)}}.toolbar{{display:grid;grid-template-columns:minmax(220px,1fr) auto;gap:16px;align-items:end;margin:24px 0 12px}}.search-label{{display:grid;gap:8px}}input{{min-height:44px;width:100%;border:1px solid var(--muted);background:var(--surface);color:var(--ink);padding:10px 12px}}.count{{color:var(--muted);margin:0 0 18px}}.filter-group{{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}}.filter-group h2{{width:100%;font-size:16px;margin:8px 0 2px}}button{{min-height:44px;border:1px solid var(--violet);background:var(--surface);color:var(--ink);padding:10px 14px;cursor:pointer}}button[aria-pressed="true"]{{background:var(--violet);color:white}}:focus-visible,input:focus-visible{{outline:3px solid var(--focus);outline-offset:3px}}.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}}.demo-card{{background:var(--surface);overflow:hidden}}.demo-card img{{width:100%;aspect-ratio:16/10;object-fit:cover;display:block;background:var(--bg)}}.demo-card-copy{{padding:18px;display:flex;flex-direction:column;gap:10px}}.demo-card h2{{font-size:22px;margin:8px 0}}.status{{display:inline-block;width:max-content;background:var(--violet);color:white;padding:4px 8px}}.demo-open{{align-self:flex-start;background:var(--cta);color:#0B0B1A;border:0}}.cost{{color:var(--muted);font-size:14px;margin:0}}.demo-empty{{padding:18px;background:var(--surface);border-left:4px solid var(--tech);color:var(--muted)}}[hidden]{{display:none!important}}dialog{{width:min(760px,calc(100% - 32px));border:1px solid var(--muted);background:var(--surface);color:var(--ink);padding:18px}}dialog::backdrop{{background:rgba(11,11,26,.82)}}.demo-detail-media{{width:100%;aspect-ratio:16/10;object-fit:cover;background:var(--bg)}}.demo-detail-close{{float:right}}.demo-detail-prompt,.demo-detail-trace{{margin:12px 0;color:var(--ink)}}.demo-detail-trace{{color:var(--muted);font-size:14px}}@media(max-width:900px){{.grid{{grid-template-columns:repeat(2,minmax(0,1fr))}}.toolbar{{grid-template-columns:1fr}}}}@media(max-width:560px){{main{{width:calc(100% - 24px);padding-top:24px}}.grid{{grid-template-columns:1fr}}.filter-group{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(prefers-reduced-motion:reduce){{*{{scroll-behavior:auto;transition:none}}}}
</style></head><body><main>
<div class="notice"><b>PREVIEW LOCAL — NO PUBLICADO.</b> Las piezas son sintéticas o reutilizadas. No consumen créditos ni representan clientes, derechos o autorizaciones reales.</div>
<h1>Biblioteca de demostraciones</h1>
<div class="toolbar"><label class="search-label" for="demo-search">Buscar por título, brief o formato<input id="demo-search" type="search" autocomplete="off" placeholder="Ejemplo: educación, 3D, reel"></label><p id="demo-count" class="count" aria-live="polite">Cargando demostraciones…</p></div>
<div class="filter-group" aria-label="Filtros por categoría"><h2>Categoría</h2><button type="button" data-category-filter="all" aria-pressed="true">Todas</button><button type="button" data-category-filter="UGC" aria-pressed="false">UGC</button><button type="button" data-category-filter="influencer" aria-pressed="false">Influencer</button><button type="button" data-category-filter="producto" aria-pressed="false">Producto</button><button type="button" data-category-filter="publicidad" aria-pressed="false">Publicidad</button><button type="button" data-category-filter="storytelling" aria-pressed="false">Storytelling</button><button type="button" data-category-filter="educacion" aria-pressed="false">Educación</button><button type="button" data-category-filter="3d" aria-pressed="false">3D</button><button type="button" data-category-filter="animacion" aria-pressed="false">Animación</button><button type="button" data-category-filter="motion-graphics" aria-pressed="false">Motion graphics</button></div>
<div class="filter-group" aria-label="Filtros por formato"><h2>Formato</h2><button type="button" data-format-filter="all" aria-pressed="true">Todos</button><button type="button" data-format-filter="short" aria-pressed="false">Corto</button><button type="button" data-format-filter="carousel" aria-pressed="false">Carrusel</button><button type="button" data-format-filter="post" aria-pressed="false">Post</button><button type="button" data-format-filter="static-image" aria-pressed="false">Imagen</button><button type="button" data-format-filter="3d-scene" aria-pressed="false">Escena 3D</button><button type="button" data-format-filter="animation" aria-pressed="false">Animación</button><button type="button" data-format-filter="motion-graphics" aria-pressed="false">Motion graphics</button></div>
<div class="grid" id="demo-grid">{''.join(cards)}</div>
<p id="demo-empty" class="demo-empty" hidden>No hay demostraciones que coincidan con la búsqueda y los filtros.</p>
</main>
<dialog id="demo-detail" aria-labelledby="demo-detail-title">
  <button type="button" id="demo-detail-close" class="demo-detail-close" aria-label="Cerrar detalle">Cerrar ×</button>
  <img id="demo-detail-media" class="demo-detail-media" src="logo.svg" alt="Vista previa local de demostración" loading="lazy">
  <h2 id="demo-detail-title"></h2>
  <p id="demo-detail-body"></p>
  <p id="demo-detail-prompt" class="demo-detail-prompt"></p>
  <p id="demo-detail-trace" class="demo-detail-trace"></p>
</dialog>
<script id="demo-catalog" type="application/json">{json.dumps(catalog, ensure_ascii=False)}</script>
<script>
const catalog=JSON.parse(document.getElementById('demo-catalog').textContent||'{{}}');
const items=Array.isArray(catalog.items)?catalog.items:[];
const assets=Array.isArray(catalog.assets)?catalog.assets:[];
const cards=[...document.querySelectorAll('.demo-card')];
const search=document.getElementById('demo-search');
const count=document.getElementById('demo-count');
const empty=document.getElementById('demo-empty');
const dialog=document.getElementById('demo-detail');
let category='all';let format='all';let lastOpener=null;
function applyFilters(){{
  const query=(search.value||'').trim().toLowerCase();let visible=0;
  cards.forEach(card=>{{
    const haystack=(card.textContent+' '+card.dataset.category+' '+card.dataset.format).toLowerCase();
    const categoryMatch=category==='all'||(card.dataset.category||'').split(' ').includes(category);
    const formatMatch=format==='all'||(card.dataset.format||'').split(' ').includes(format);
    const visibleNow=categoryMatch&&formatMatch&&(!query||haystack.includes(query));
    card.hidden=!visibleNow;if(visibleNow)visible++;
  }});
  count.textContent=visible===1?'1 demostración visible':'{{}} demostraciones visibles'.replace('{{}}',String(visible));
  empty.hidden=visible!==0;
}}
function setPressed(selector,value,attr){{document.querySelectorAll(selector).forEach(button=>button.setAttribute('aria-pressed',String(button.getAttribute(attr)===value)));}}
document.querySelectorAll('[data-category-filter]').forEach(button=>button.addEventListener('click',()=>{{category=button.dataset.categoryFilter;setPressed('[data-category-filter]',category,'data-category-filter');applyFilters();}}));
document.querySelectorAll('[data-format-filter]').forEach(button=>button.addEventListener('click',()=>{{format=button.dataset.formatFilter;setPressed('[data-format-filter]',format,'data-format-filter');applyFilters();}}));
search.addEventListener('input',applyFilters);
document.querySelectorAll('[data-demo-media]').forEach(image=>image.addEventListener('error',()=>{{image.src='logo.svg';image.alt='Vista no disponible — asset local no encontrado';}}));
document.querySelectorAll('[data-demo-open]').forEach(button=>button.addEventListener('click',()=>{{
  lastOpener=button;const item=items.find(candidate=>candidate.id===button.dataset.demoOpen);if(!item)return;
  const asset=assets.find(candidate=>candidate.id===item.asset_id)||null;
  document.getElementById('demo-detail-title').textContent=item.title||'Demostración';
  const media=document.getElementById('demo-detail-media');media.src=asset?.path||'logo.svg';media.alt=asset?.accessibility?.alt||((item.title||'Demostración')+' — demo sintética');
  const qa=item.qa&&typeof item.qa==='object'?Object.entries(item.qa).map(([key,value])=>key+': '+value).join(' · '):'QA pendiente';
  document.getElementById('demo-detail-body').textContent=(item.brief||'Brief pendiente')+' Categorías: '+((item.categories||[]).join(', ')||'sin categoría')+'. Formatos: '+((item.formats||[]).join(', ')||'sin formato')+'. QA: '+qa+'.';
  document.getElementById('demo-detail-prompt').textContent='Prompt: '+String(item.prompt||'Prompt pendiente')+' Estado creativo: '+String(item.generation_status||'draft')+'.';
  const assetTrace=asset?'Asset: '+String(asset.id||item.asset_id||'sin ID')+' · Ruta: '+String(asset.path||'sin ruta')+' · Derechos: '+String(asset.rights?.license||'pendiente')+' · Consentimiento: '+String(asset.consent?.required?'sí':'no'):'Asset: sin asset aprobado · se usa logo local';
  document.getElementById('demo-detail-trace').textContent='Trazabilidad — '+assetTrace+' · Job: '+String(item.job_id||'sin job')+' · Coste estimado: '+String(item.cost_estimated||0)+' · Coste real: '+String(item.cost_real||0)+' · Sin generación de pago.';
  if(typeof dialog.showModal==='function')dialog.showModal();
}}));
const closeButton=document.getElementById('demo-detail-close');closeButton.addEventListener('click',()=>dialog.close());
dialog.addEventListener('close',()=>{{if(lastOpener&&typeof lastOpener.focus==='function')lastOpener.focus();}});dialog.addEventListener('click',event=>{{if(event.target===dialog)dialog.close();}});
applyFilters();
</script></body></html>"""

    (out / "index.html").write_text(page, encoding="utf-8")
    (out / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"out": str(out), "items": len(catalog.get("items", []))}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
