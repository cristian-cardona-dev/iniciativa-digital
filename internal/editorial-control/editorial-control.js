(() => {
  const STORAGE_KEY = 'issue63-editorial-control-v1';
  const DEMO_OWNER = 'demo local (no real)';
  const DEFAULT_STATES = ['draft', 'in_review', 'approved', 'rejected', 'withdrawn'];

  let manifest = null;
  let decisions = readDecisions();

  const readDecisions = () => {
    try { return JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}'); }
    catch { return {}; }
  };

  const writeDecisions = (decisions) => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(decisions));
  };

  // Serializa las mutaciones para evitar carreras por operaciones
  // asíncronas concurrentes al guardar decisiones.
  let queue = Promise.resolve();
  const enqueue = (task) => {
    const run = queue.then(task);
    queue = run.then(() => {}, () => {});
    return run;
  };

  // Identidad de la versión exacta de cada pieza.
  const versionOf = (item) => (item.versions && item.versions.length > 0 ? item.versions[0] : null);
  const versionId = (item) => {
    const version = versionOf(item);
    if (version && typeof version === 'string') return version;
    return item.id ? `${item.id}-v1` : 'sin versión';
  };
  const versionHashPayload = (item) => JSON.stringify({ id: item.id, version: versionOf(item) ? versionOf(item).id : null });

  // Hash SHA-256 completo (64 caracteres) de la versión exacta.
  // Si WebCrypto no está disponible se devuelve null y se muestra
  // 'no disponible' en lugar de inventar un hash.
  const computeVersionHash = async (item) => {
    if (typeof crypto === 'undefined' || !crypto.subtle) return null;
    const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(versionHashPayload(item)));
    return Array.from(new Uint8Array(bytes)).map((b) => b.toString(16).padStart(2, '0')).join('');
  };

  // Invalida aprobaciones previas cuando cambia la versión/hashes:
  // si el hash de la versión cambió, se resetean showcaseApproved y
  // socialApproved y la razón queda fijada a la invalidación.
  const wasInvalidated = (previous, hash) =>
    !!(hash && previous && previous.hash && previous.hash !== hash);

  const setDecision = (item, patch) => {
    return enqueue(async () => {
      const hash = await computeVersionHash(item);
      const previous = decisions[item.id] || {};
      const invalidated = wasInvalidated(previous, hash);
      const next = { ...(previous || {}), hash, owner: DEMO_OWNER, updatedAt: new Date().toISOString(), ...patch };
      if (invalidated) {
        next.showcaseApproved = false;
        next.socialApproved = false;
        next.reason = 'Hash/version cambió; aprobaciones anteriores invalidadas.';
      }
      decisions[item.id] = next;
      writeDecisions(decisions);
      render();
    });
  };

  const withdraw = (item) => {
    setDecision(item, { state: 'withdrawn', showcaseApproved: false, socialApproved: false, reason: 'Retirada del showcase/local.' });
  };

  // Refresca los hashes de versión de todas las piezas y
  // invalida aprobaciones cuando cambia el contenido/version.
  const refreshVersionHashes = async () => {
    if (!manifest || !Array.isArray(manifest.items)) return;
    for (const item of manifest.items) {
      const hash = await computeVersionHash(item);
      const previous = decisions[item.id];
      if (previous && hash && previous.hash && previous.hash !== hash) {
        previous.showcaseApproved = false;
        previous.socialApproved = false;
        previous.reason = 'Hash/version cambió; aprobaciones anteriores invalidadas.';
      }
      if (hash && previous) {
        previous.hash = hash;
      }
    }
    writeDecisions(decisions);
  };

  const text = (value, fallback) => {
    if (value === null || value === undefined || value === '') return fallback || '';
    return String(value);
  };

  const render = () => {
    const container = document.getElementById('editorial-items');
    if (!container || !manifest) return;
    container.textContent = '';

    const states = Array.isArray(manifest.states) && manifest.states.length > 0 ? manifest.states : DEFAULT_STATES;

    (manifest.items || []).forEach((item) => {
      const decision = decisions[item.id] || {};
      const version = versionId(item);
      const hash = decision.hash || null;

      // Sin inserciones HTML: todos los textos provienen de textContent.
      const article = document.createElement('article');
      article.className = 'card';
      article.setAttribute('data-item-id', text(item.id, 'sin-id'));

      const eyebrow = document.createElement('div');
      eyebrow.className = 'eyebrow';
      eyebrow.textContent = text(item.type, 'contenido');

      const heading = document.createElement('h2');
      heading.textContent = text(item.title, 'Sin título');

      const versionDiv = document.createElement('div');
      versionDiv.className = 'meta';
      versionDiv.textContent = 'Versión: ' + version + ' · Hash: ' + (hash || 'hash no disponible (requiere WebCrypto)');

      const badgesDiv = document.createElement('div');
      badgesDiv.className = 'badges';
      const stateBadge = document.createElement('span');
      stateBadge.className = 'badge';
      stateBadge.textContent = text(decision.state || item.state || 'draft', 'draft');
      const showcaseSpan = document.createElement('span');
      showcaseSpan.className = 'badge' + (decision.showcaseApproved ? ' approved' : '');
      showcaseSpan.textContent = decision.showcaseApproved ? 'Showcase aprobado' : 'Showcase no aprobado';
      const socialSpan = document.createElement('span');
      socialSpan.className = 'badge' + (decision.socialApproved ? ' approved' : '');
      socialSpan.textContent = decision.socialApproved ? 'Redes aprobadas' : 'Redes no aprobadas';
      badgesDiv.appendChild(stateBadge);
      badgesDiv.appendChild(showcaseSpan);
      badgesDiv.appendChild(socialSpan);

      const metaDiv = document.createElement('div');
      metaDiv.className = 'meta';
      const rightsLines = (item.assets || []).map((assetId) => {
        const asset = (manifest.assets || []).find((candidate) => candidate && candidate.id === assetId);
        if (!asset) return 'asset sin datos';
        const license = text(asset.rights && asset.rights.license, 'sin licencia');
        const consent = asset.consent && asset.consent.required ? 'consentimiento requerido' : 'sin consentimiento requerido';
        return license + ' / ' + consent;
      });
      metaDiv.textContent = 'Derechos/consentimiento:' + (rightsLines.length > 0 ? ' ' + rightsLines.join(' · ') : ' Sin assets registrados');

      const flagsDiv = document.createElement('div');
      flagsDiv.className = 'flags';
      const showcaseFlag = document.createElement('label');
      showcaseFlag.className = 'flag';
      const showcaseInput = document.createElement('input');
      showcaseInput.type = 'checkbox';
      showcaseInput.setAttribute('data-showcase', text(item.id, ''));
      showcaseInput.checked = !!decision.showcaseApproved;
      const showcaseText = document.createElement('span');
      showcaseText.textContent = 'Aprobado para showcase';
      showcaseFlag.appendChild(showcaseInput);
      showcaseFlag.appendChild(showcaseText);
      const socialFlag = document.createElement('label');
      socialFlag.className = 'flag';
      const socialInput = document.createElement('input');
      socialInput.type = 'checkbox';
      socialInput.setAttribute('data-social', text(item.id, ''));
      socialInput.checked = !!decision.socialApproved;
      const socialText = document.createElement('span');
      socialText.textContent = 'Aprobado para redes';
      socialFlag.appendChild(socialInput);
      socialFlag.appendChild(socialText);
      flagsDiv.appendChild(showcaseFlag);
      flagsDiv.appendChild(socialFlag);

      const reasonBox = document.createElement('textarea');
      reasonBox.className = 'reason';
      reasonBox.setAttribute('data-reason', text(item.id, ''));
      reasonBox.placeholder = 'Razón visible...';
      reasonBox.value = text(decision.reason, '');

      const actionsDiv = document.createElement('div');
      actionsDiv.className = 'actions';
      const stateSelect = document.createElement('select');
      stateSelect.setAttribute('data-state', text(item.id, ''));
      stateSelect.setAttribute('aria-label', 'Estado de ' + text(item.title, 'la pieza'));
      states.forEach((state) => {
        const option = document.createElement('option');
        option.value = state;
        option.textContent = state;
        if (text(decision.state, item.state || 'draft') === state) option.selected = true;
        stateSelect.appendChild(option);
      });
      actionsDiv.appendChild(stateSelect);

      const saveButton = document.createElement('button');
      saveButton.type = 'button';
      saveButton.className = 'btn';
      saveButton.setAttribute('data-save', text(item.id, ''));
      saveButton.textContent = 'Guardar local';

      const withdrawButton = document.createElement('button');
      withdrawButton.type = 'button';
      withdrawButton.className = 'btn danger';
      withdrawButton.setAttribute('data-withdraw', text(item.id, ''));
      withdrawButton.textContent = 'Retirar';

      actionsDiv.appendChild(saveButton);
      actionsDiv.appendChild(withdrawButton);

      const hashLine = document.createElement('p');
      hashLine.className = 'hash';
      hashLine.textContent = 'Owner: ' + (decision.owner || DEMO_OWNER) + ' · Hash: ' + (hash || 'hash no disponible (requiere WebCrypto)');

      article.appendChild(eyebrow);
      article.appendChild(heading);
      article.appendChild(versionDiv);
      article.appendChild(badgesDiv);
      article.appendChild(metaDiv);
      article.appendChild(flagsDiv);
      article.appendChild(reasonBox);
      article.appendChild(actionsDiv);
      article.appendChild(hashLine);

      container.appendChild(article);
    });

    // Eventos: solo se leen valores del DOM y se guardan de forma
    // serializada (ver enqueue/setDecision).
    container.querySelectorAll('[data-save]').forEach((button) => {
      button.addEventListener('click', () => {
        const id = button.getAttribute('data-save');
        const item = (manifest.items || []).find((candidate) => candidate && candidate.id === id);
        if (!item) return;
        const stateSelect = container.querySelector('[data-state="' + id + '"]');
        const reasonBox = container.querySelector('[data-reason="' + id + '"]');
        const showcaseInput = container.querySelector('[data-showcase="' + id + '"]');
        const socialInput = container.querySelector('[data-social="' + id + '"]');
        setDecision(item, {
          state: stateSelect ? stateSelect.value : 'draft',
          reason: reasonBox ? reasonBox.value : '',
          showcaseApproved: showcaseInput ? showcaseInput.checked : false,
          socialApproved: socialInput ? socialInput.checked : false
        });
      });
    });

    container.querySelectorAll('[data-withdraw]').forEach((button) => {
      button.addEventListener('click', () => {
        const id = button.getAttribute('data-withdraw');
        const item = (manifest.items || []).find((candidate) => candidate && candidate.id === id);
        if (item) withdraw(item);
      });
    });
  };

  const init = async () => {
    const response = await fetch('../../content/catalog.manifest.json');
    if (!response.ok) throw new Error(`No se pudo cargar el catálogo: ${response.status}`);
    manifest = await response.json();
    await refreshVersionHashes();
    render();
    const status = document.getElementById('editorial-status');
    if (status) status.textContent = `${(manifest.items || []).length} piezas cargadas. Persistencia local ficticia; sin publicación real.`;
  };

  init().catch((error) => {
    const status = document.getElementById('editorial-status');
    if (status) status.textContent = `Error local: ${error.message}`;
  });
})();
