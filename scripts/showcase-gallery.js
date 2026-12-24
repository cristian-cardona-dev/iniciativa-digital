(() => {
  'use strict';

  const grid = document.getElementById('showcase-grid');
  const filters = document.getElementById('showcase-filters');
  const loading = document.getElementById('showcase-loading');
  const count = document.getElementById('showcase-result-count');
  const empty = document.getElementById('showcase-empty');
  const error = document.getElementById('showcase-error');
  const detail = document.getElementById('showcase-detail');

  if (!grid || !filters || !loading || !count || !empty || !error || !detail) return;

  let approvedItems = [];
  let lastOpener = null;

  function getAsset(item, assets) {
    const assetId = Array.isArray(item.assets) ? item.assets[0] : null;
    return assetId ? assets.find((asset) => asset.id === assetId) : null;
  }

  function formatRatio(formats) {
    const format = Array.isArray(formats) ? formats[0] : '';
    if (format === 'short' || format === 'story') return '9 / 16';
    if (format === 'carousel') return '16 / 9';
    if (format === 'post' || format === 'static-image') return '1 / 1';
    if (format === '3d-scene') return '16 / 10';
    return '16 / 9';
  }

  function assetFallback(media, label) {
    media.addEventListener('error', () => {
      media.src = 'logo.svg';
      media.alt = `Vista no disponible — asset local no encontrado: ${label}`;
    });
  }

  function renderCard(item, asset) {
    const card = document.createElement('article');
    card.className = 'showcase-card';
    card.dataset.category = (item.categories || []).join(' ');
    card.dataset.format = (item.formats || []).join(' ');

    const media = document.createElement('img');
    media.className = 'showcase-card-media';
    media.loading = 'lazy';
    media.decoding = 'async';
    media.src = asset?.path || 'logo.svg';
    media.alt = asset?.accessibility?.alt || `${item.title || 'Pieza'} — demo sintética`;
    media.style.aspectRatio = formatRatio(item.formats);
    assetFallback(media, item.title || 'Pieza aprobada');

    const copy = document.createElement('div');
    copy.className = 'showcase-card-copy';

    const state = document.createElement('span');
    state.className = 'showcase-state';
    state.textContent = item.demo ? 'Demo sintética' : item.concept ? 'Concepto' : 'Pieza aprobada';

    const format = document.createElement('span');
    format.className = 'showcase-state';
    format.textContent = (item.formats || []).join(' · ') || 'Formato no definido';

    const title = document.createElement('h3');
    title.textContent = item.title || 'Pieza sin título';

    const brief = document.createElement('p');
    brief.textContent = item.brief || 'Sin brief editorial disponible.';

    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'showcase-open';
    button.textContent = 'Abrir detalle';
    button.setAttribute('aria-haspopup', 'dialog');
    button.addEventListener('click', (event) => {
      lastOpener = event.currentTarget;
      openDetail(item, asset);
    });

    copy.append(state, format, title, brief, button);
    card.append(media, copy);
    return card;
  }

  function openDetail(item, asset) {
    const title = document.getElementById('showcase-detail-title');
    const media = document.getElementById('showcase-detail-media');
    const body = document.getElementById('showcase-detail-body');
    if (!title || !media || !body) return;

    title.textContent = item.title || 'Pieza aprobada';
    media.src = asset?.path || 'logo.svg';
    media.alt = asset?.accessibility?.alt || `${item.title || 'Pieza'} — demo sintética`;
    media.style.aspectRatio = formatRatio(item.formats);
    assetFallback(media, item.title || 'Pieza aprobada');

    const categories = (item.categories || []).join(', ') || 'Sin categoría';
    const formats = (item.formats || []).join(', ') || 'Sin formato';
    const state = item.demo ? 'Demo sintética' : item.concept ? 'Concepto' : 'Pieza aprobada';
    body.textContent = `${item.brief || 'Sin brief editorial disponible.'} Estado: ${state}. Categorías: ${categories}. Formato: ${formats}.`;

    const embedHost = document.getElementById('showcase-detail-embed');
    const fallback = document.getElementById('showcase-detail-fallback');
    if (embedHost && fallback) {
      if (window.IssueSocialEmbeds) {
        window.IssueSocialEmbeds.renderEmbed(item.embed || null, embedHost, fallback);
      } else {
        embedHost.replaceChildren();
        fallback.hidden = true;
        fallback.removeAttribute('href');
        if (typeof item.externalUrl === 'string') {
          try {
            const external = new URL(item.externalUrl, window.location.origin);
            if (external.protocol === 'https:' && external.hostname !== window.location.hostname) {
              fallback.href = external.href;
              fallback.target = '_blank';
              fallback.rel = 'noopener noreferrer';
              fallback.textContent = 'Abrir contenido original';
              fallback.hidden = false;
            }
          } catch {}
        }
      }
    }

    if (typeof detail.showModal === 'function') detail.showModal();
  }

  function applyFilter(filter) {
    let visible = 0;
    grid.querySelectorAll('.showcase-card').forEach((card) => {
      const matches = filter === 'all'
        || card.dataset.category.split(' ').includes(filter)
        || card.dataset.format.split(' ').includes(filter);
      card.hidden = !matches;
      if (matches) visible += 1;
    });

    count.textContent = visible === 1
      ? '1 pieza aprobada visible'
      : `${visible} piezas aprobadas visibles`;
    empty.hidden = visible !== 0;
  }

  filters.addEventListener('click', (event) => {
    const button = event.target.closest('[data-showcase-filter]');
    if (!button) return;
    filters.querySelectorAll('[data-showcase-filter]').forEach((candidate) => {
      candidate.setAttribute('aria-pressed', String(candidate === button));
    });
    applyFilter(button.dataset.showcaseFilter || 'all');
  });

  const closeDetail = document.getElementById('showcase-detail-close');
  if (closeDetail) {
    closeDetail.addEventListener('click', () => {
      const embedHost = document.getElementById('showcase-detail-embed');
      const fallback = document.getElementById('showcase-detail-fallback');
      const embedStatus = document.getElementById('showcase-detail-embed-status');
      if (embedHost) embedHost.replaceChildren();
      if (fallback) {
        fallback.hidden = true;
        fallback.removeAttribute('href');
        fallback.textContent = '';
      }
      if (embedStatus) embedStatus.textContent = '';
      if (typeof detail.close === 'function') detail.close();
    });
  }

  detail.addEventListener('close', () => {
    if (lastOpener && typeof lastOpener.focus === 'function') lastOpener.focus();
  });

  loading.hidden = false;
  count.textContent = '';
  empty.hidden = true;
  error.hidden = true;
  grid.setAttribute('aria-busy', 'true');

  fetch('./content/catalog.manifest.json', { cache: 'no-store' })
    .then((response) => {
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      return response.json();
    })
    .then((catalog) => {
      const assets = Array.isArray(catalog.assets) ? catalog.assets : [];
      approvedItems = (Array.isArray(catalog.items) ? catalog.items : [])
        .filter((item) => item && item.showcaseApproved === true);

      grid.replaceChildren();
      approvedItems.forEach((item) => grid.append(renderCard(item, getAsset(item, assets))));
      loading.hidden = true;
      grid.setAttribute('aria-busy', 'false');
      applyFilter('all');
      error.hidden = true;
    })
    .catch(() => {
      grid.replaceChildren();
      loading.hidden = true;
      grid.setAttribute('aria-busy', 'false');
      count.textContent = '';
      empty.hidden = true;
      error.hidden = false;
    });
})();
