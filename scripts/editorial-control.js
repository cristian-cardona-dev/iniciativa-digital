(() => {
  const STORAGE_KEY = 'issue63-editorial-control-v1';

  const simpleHash = async (text) => {
    if (typeof crypto !== 'undefined' && crypto.subtle) {
      const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
      return Array.from(new Uint8Array(bytes)).map((b) => b.toString(16).padStart(2, '0')).join('').slice(0, 32);
    }
    let hash = 2166136261;
    for (let i = 0; i < text.length; i += 1) {
      hash ^= text.charCodeAt(i);
      hash = Math.imul(hash, 16777619);
    }
    return (hash >>> 0).toString(16).padStart(8, '0');
  };

  const readDecisions = () => {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}'); }
    catch { return {}; }
  };

  const writeDecisions = (decisions) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(decisions));
  };

  const withdraw = (item, decision, reason) => {
    decision.state = 'withdrawn';
    decision.showcaseApproved = false;
    decision.socialApproved = false;
    decision.reason = reason || 'Retirada del showcase/local.';
    decision.updatedAt = new Date().toISOString();
  };

  const setDecision = (decisions, item, patch) => {
    const version = item.versions && item.versions[0] ? item.versions[0] : `${item.id}-v1`;
    const baseText = JSON.stringify({ item, version });
    simpleHash(baseText).then((hash) => {
      const previous = decisions[item.id];
      if (previous && previous.hash !== hash) {
        previous.showcaseApproved = false;
        previous.socialApproved = false;
        previous.reason = 'Hash/version cambió; aprobaciones anteriores invalidadas.';
      }
      const next = { ...(previous || {}), hash, owner: 'Owner ficticio', updatedAt: new Date().toISOString(), ...patch };
      decisions[item.id] = next;
      writeDecisions(decisions);
      render();
    });
  };

  let manifest;
  let decisions = readDecisions();

  const render = () => {
    const container = document.getElementById('editorial-items');
    const status = document.getElementById('editorial-status');
    if (!container) return;

    container.innerHTML = manifest.items.map((item) => {
      const version = item.versions && item.versions[0] ? item.versions[0] : `${item.id}-v1`;
      const versionText = typeof version === 'string' ? version : JSON.stringify(version);
      const decision = decisions[item.id] || {
        state: item.state || 'draft',
        reason: '',
        showcaseApproved: item.showcaseApproved === true,
        socialApproved: item.socialApproved === true,
        hash: versionText,
        owner: 'Owner ficticio',
        updatedAt: '',
      };

      const rights = (item.assets || []).map((assetId) => {
        const asset = manifest.assets.find((candidate) => candidate.id === assetId);
        return asset ? `${asset.rights?.license || 'sin licencia'} / ${asset.consent?.required ? 'consentimiento requerido' : 'sin consentimiento requerido'}` : 'asset sin datos';
      }).join('<br>') || 'Sin assets registrados';

      return `<article class="card" data-item-id="${item.id}">
        <div class="eyebrow">${item.type || 'contenido'}</div>
        <h2>${item.title}</h2>
        <div class="meta">Versión/hash: ${versionText}</div>
        <div class="badges">
          <span class="badge">${decision.state}</span>
          ${decision.showcaseApproved ? '<span class="badge approved">Showcase aprobado</span>' : '<span class="badge">Showcase no aprobado</span>'}
          ${decision.socialApproved ? '<span class="badge approved">Redes aprobadas</span>' : '<span class="badge">Redes no aprobadas</span>'}
        </div>
        <p class="meta"><b>Derechos/consentimiento:</b><br>${rights}</p>
        <div class="flags">
          <label class="flag"><input type="checkbox" data-showcase="${item.id}" ${decision.showcaseApproved ? 'checked' : ''}> Aprobado para showcase</label>
          <label class="flag"><input type="checkbox" data-social="${item.id}" ${decision.socialApproved ? 'checked' : ''}> Aprobado para redes</label>
        </div>
        <textarea class="reason" data-reason="${item.id}" aria-label="Razón para ${item.title}" placeholder="Razón visible...">${decision.reason || ''}</textarea>
        <div class="actions">
          <select data-state="${item.id}" aria-label="Estado de ${item.title}">
            ${['draft','in_review','approved','rejected','withdrawn'].map((state) => `<option ${decision.state === state ? 'selected' : ''}>${state}</option>`).join('')}
          </select>
          <button class="btn" type="button" data-save="${item.id}">Guardar local</button>
          <button class="btn secondary" type="button" data-simulate="${item.id}">Simular cambio hash</button>
          <button class="btn danger" type="button" data-withdraw="${item.id}">Retirar showcase</button>
        </div>
        <p class="hash">Owner: ${decision.owner || 'Owner ficticio'} · Hash: ${decision.hash || versionText}</p>
      </article>`;
    }).join('');

    container.querySelectorAll('[data-save]').forEach((button) => {
      button.addEventListener('click', () => {
        const id = button.getAttribute('data-save');
        const item = manifest.items.find((candidate) => candidate.id === id);
        const state = container.querySelector(`[data-state="${id}"]`).value;
        const reason = container.querySelector(`[data-reason="${id}"]`).value;
        const showcaseApproved = container.querySelector(`[data-showcase="${id}"]`).checked;
        const socialApproved = container.querySelector(`[data-social="${id}"]`).checked;
        setDecision(decisions, item, { state, reason, showcaseApproved, socialApproved });
      });
    });

    container.querySelectorAll('[data-simulate]').forEach((button) => {
      button.addEventListener('click', () => {
        const id = button.getAttribute('data-simulate');
        const item = manifest.items.find((candidate) => candidate.id === id);
        const old = decisions[id] || {};
        const fakeChangedHash = `${old.hash || id}-changed-${Date.now()}`;
        decisions[id] = { ...old, hash: fakeChangedHash, showcaseApproved:false, socialApproved:false, reason:'Hash/version cambió; aprobaciones invalidadas.', state:'in_review', updatedAt:new Date().toISOString(), owner:'Owner ficticio' };
        writeDecisions(decisions);
        render();
      });
    });

    container.querySelectorAll('[data-withdraw]').forEach((button) => {
      button.addEventListener('click', () => {
        const id = button.getAttribute('data-withdraw');
        const item = manifest.items.find((candidate) => candidate.id === id);
        setDecision(decisions, item, { state:'withdrawn', showcaseApproved:false, socialApproved:false, reason:'Retirada del showcase. El asset original no se elimina.' });
      });
    });

    status.textContent = `${manifest.items.length} piezas cargadas. Persistencia local ficticia; sin publicación real.`;
  };

  const init = async () => {
    const response = await fetch('content/catalog.manifest.json');
    if (!response.ok) throw new Error(`No se pudo cargar el catálogo: ${response.status}`);
    manifest = await response.json();
    render();
  };

  init().catch((error) => {
    const status = document.getElementById('editorial-status');
    if (status) status.textContent = `Error local: ${error.message}`;
  });
})();
