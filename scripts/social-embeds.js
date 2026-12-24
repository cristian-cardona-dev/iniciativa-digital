(() => {
  'use strict';

  const providerLabels = {
    youtube: 'YouTube',
    instagram: 'Instagram',
    tiktok: 'TikTok',
    linkedin: 'LinkedIn',
  };

  function normalizedHost(url) {
    let parsed;
    try {
      parsed = new URL(url, window.location.origin);
    } catch {
      return null;
    }
    if (parsed.protocol !== 'https:' && parsed.protocol !== 'http:') return null;
    return parsed.hostname.toLowerCase().replace(/^www\./, '');
  }

  function providerFromUrl(url) {
    const host = normalizedHost(url);
    if (!host) return null;
    if (host === 'youtube.com' || host === 'youtube-nocookie.com' || host === 'youtu.be') return 'youtube';
    if (host === 'instagram.com') return 'instagram';
    if (host === 'tiktok.com') return 'tiktok';
    if (host === 'linkedin.com') return 'linkedin';
    return null;
  }

  function safeHttpsUrl(url) {
    try {
      const parsed = new URL(url, window.location.origin);
      if (parsed.protocol !== 'https:') return null;
      return parsed.href;
    } catch {
      return null;
    }
  }

  function youtubeEmbedUrl(url) {
    let parsed;
    try {
      parsed = new URL(url, window.location.origin);
    } catch {
      return null;
    }
    if (parsed.protocol !== 'https:' && parsed.protocol !== 'http:') return null;

    const host = parsed.hostname.toLowerCase().replace(/^www\./, '');
    let videoId = '';
    if (host === 'youtu.be') {
      videoId = parsed.pathname.split('/').filter(Boolean)[0] || '';
    } else if (host === 'youtube.com' || host === 'youtube-nocookie.com') {
      videoId = parsed.searchParams.get('v') || '';
      if (!videoId) {
        const parts = parsed.pathname.split('/').filter(Boolean);
        const marker = parts.findIndex((part) => part === 'embed' || part === 'shorts' || part === 'live');
        videoId = marker >= 0 ? (parts[marker + 1] || '') : '';
      }
    }

    if (!/^[-_a-zA-Z0-9]{6,20}$/.test(videoId)) return null;
    return `https://www.youtube-nocookie.com/embed/${videoId}`;
  }

  function instagramIsOfficialPostUrl(url) {
    let parsed;
    try {
      parsed = new URL(url, window.location.origin);
    } catch {
      return false;
    }
    if (parsed.protocol !== 'https:') return false;
    const host = parsed.hostname.toLowerCase().replace(/^www\./, '');
    if (host !== 'instagram.com') return false;
    return /^\/(p|reel)\/[^/]+\/??/.test(parsed.pathname);
  }

  function tiktokEmbedUrl(url) {
    let parsed;
    try {
      parsed = new URL(url, window.location.origin);
    } catch {
      return null;
    }
    if (parsed.protocol !== 'https:') return null;
    const host = parsed.hostname.toLowerCase().replace(/^www\./, '');
    if (host !== 'tiktok.com') return null;

    let videoId = '';
    const playerMatch = parsed.pathname.match(/\/player\/v1\/([0-9]+)/);
    if (playerMatch) videoId = playerMatch[1];
    if (!videoId) {
      const videoMatch = parsed.pathname.match(/\/video\/([0-9]+)/);
      if (videoMatch) videoId = videoMatch[1];
    }
    if (!/^\d{6,}$/.test(videoId)) return null;

    return `https://www.tiktok.com/player/v1/${videoId}?controls=1&progress_bar=1&play_button=1&volume_control=1&fullscreen_button=1&timestamp=1&loop=0&music_info=0&description=0&rel=0&autoplay=0`;
  }

  function setStatus(host, state, text) {
    if (!host) return;
    host.dataset.state = state;
    const status = document.getElementById('showcase-detail-embed-status');
    if (status) status.textContent = text;
  }

  function fallbackLink(url, provider, fallback) {
    const safeUrl = safeHttpsUrl(url);
    if (!fallback || !safeUrl || providerFromUrl(safeUrl) !== provider) {
      if (fallback) {
        fallback.hidden = true;
        fallback.removeAttribute('href');
      }
      return;
    }
    fallback.hidden = false;
    fallback.href = safeUrl;
    fallback.target = '_blank';
    fallback.rel = 'noopener noreferrer';
    fallback.textContent = `Abrir contenido original en ${providerLabels[provider] || 'la plataforma'}`;
  }

  function clearEmbed(host, fallback) {
    if (host) {
      if (host.__issueEmbedTimer) window.clearTimeout(host.__issueEmbedTimer);
      host.replaceChildren();
      host.dataset.state = 'idle';
    }
    if (fallback) {
      fallback.hidden = true;
      fallback.removeAttribute('href');
      fallback.textContent = '';
    }
    const status = document.getElementById('showcase-detail-embed-status');
    if (status) status.textContent = '';
  }

  function renderEmbed(embed, host, fallback) {
    clearEmbed(host, fallback);
    if (!embed || typeof embed.url !== 'string') return;

    const url = embed.url;
    const provider = embed.provider || providerFromUrl(url);
    if (providerFromUrl(url) !== provider) {
      clearEmbed(host, fallback);
      return;
    }
    if (!provider) {
      clearEmbed(host, fallback);
      return;
    }

    if (provider === 'youtube') {
      const iframeSrc = youtubeEmbedUrl(url);
      if (!iframeSrc) {
        fallbackLink(url, provider, fallback);
        setStatus(host, 'external', 'YouTube disponible solo como enlace externo para esta URL.');
        return;
      }

      const status = document.createElement('p');
      status.className = 'showcase-embed-status';
      status.textContent = 'Cargando reproductor oficial de YouTube…';
      host.appendChild(status);

      const iframe = document.createElement('iframe');
      iframe.loading = 'lazy';
      iframe.src = iframeSrc;
      iframe.title = 'Contenido oficial de YouTube';
      iframe.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-presentation');
      iframe.setAttribute('allow', 'fullscreen');
      iframe.referrerPolicy = 'strict-origin-when-cross-origin';
      iframe.style.width = '100%';
      iframe.style.minHeight = '320px';
      iframe.style.border = '0';

      fallbackLink(url, provider, fallback);
      setStatus(host, 'loading', 'Cargando reproductor oficial de YouTube…');
      iframe.onload = () => {
        if (host.__issueEmbedTimer) window.clearTimeout(host.__issueEmbedTimer);
        status.textContent = 'Reproductor oficial cargado.';
        setStatus(host, 'ready', 'Reproductor oficial cargado.');
      };
      iframe.onerror = () => {
        if (host.__issueEmbedTimer) window.clearTimeout(host.__issueEmbedTimer);
        setStatus(host, 'error', 'No se pudo cargar el reproductor oficial. Usa el enlace externo.');
      };
      host.appendChild(iframe);
      host.__issueEmbedTimer = window.setTimeout(() => {
        if (host.dataset.state === 'loading') {
          setStatus(host, 'error', 'El reproductor no respondió. Usa el enlace externo.');
        }
      }, 8000);
      return;
    }

    if (provider === 'tiktok') {
      const iframeSrc = tiktokEmbedUrl(url);
      if (!iframeSrc) {
        fallbackLink(url, provider, fallback);
        setStatus(host, 'external', 'TikTok disponible solo como enlace externo para esta URL.');
        return;
      }

      const status = document.createElement('p');
      status.className = 'showcase-embed-status';
      status.textContent = 'Cargando reproductor oficial de TikTok…';
      host.appendChild(status);

      const iframe = document.createElement('iframe');
      iframe.loading = 'lazy';
      iframe.src = iframeSrc;
      iframe.title = 'Contenido oficial de TikTok';
      iframe.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-presentation');
      iframe.setAttribute('allow', 'fullscreen');
      iframe.referrerPolicy = 'strict-origin-when-cross-origin';
      iframe.style.width = '100%';
      iframe.style.minHeight = '320px';
      iframe.style.border = '0';

      fallbackLink(url, provider, fallback);
      setStatus(host, 'loading', 'Cargando reproductor oficial de TikTok…');
      iframe.onload = () => {
        if (host.__issueEmbedTimer) window.clearTimeout(host.__issueEmbedTimer);
        status.textContent = 'Reproductor oficial cargado.';
        setStatus(host, 'ready', 'Reproductor oficial cargado.');
      };
      iframe.onerror = () => {
        if (host.__issueEmbedTimer) window.clearTimeout(host.__issueEmbedTimer);
        setStatus(host, 'error', 'No se pudo cargar el reproductor oficial. Usa el enlace externo.');
      };
      host.appendChild(iframe);
      host.__issueEmbedTimer = window.setTimeout(() => {
        if (host.dataset.state === 'loading') {
          setStatus(host, 'error', 'El reproductor no respondió. Usa el enlace externo.');
        }
      }, 8000);
      return;
    }

    if (provider === 'instagram') {
      if (!instagramIsOfficialPostUrl(url)) {
        clearEmbed(host, fallback);
        return;
      }
      fallbackLink(url, provider, fallback);
      setStatus(host, 'external', 'Instagram oficial: enlace externo progresivo; no se cargan scripts ni datos hasta que el visitante continúe.');
      return;
    }

    if (provider === 'linkedin') {
      fallbackLink(url, provider, fallback);
      setStatus(host, 'external', 'LinkedIn oficial: enlace externo seguro; el iframe no está habilitado sin código público copiado y autorizado.');
    }
  }

  window.IssueSocialEmbeds = { providerFromUrl, renderEmbed };
})();
