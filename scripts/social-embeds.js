(() => {
  'use strict';

  const providerLabels = {
    youtube: 'YouTube',
    instagram: 'Instagram',
    tiktok: 'TikTok',
    linkedin: 'LinkedIn',
  };

  function providerFromUrl(url) {
    let parsed;
    try {
      parsed = new URL(url, window.location.origin);
    } catch {
      return null;
    }

    const host = parsed.hostname.toLowerCase().replace(/^www\./, '');
    if (host === 'youtube.com' || host === 'youtube-nocookie.com' || host === 'youtu.be') return 'youtube';
    if (host === 'instagram.com') return 'instagram';
    if (host === 'tiktok.com') return 'tiktok';
    if (host === 'linkedin.com') return 'linkedin';
    return null;
  }

  function youtubeEmbedUrl(url) {
    const parsed = new URL(url, window.location.origin);
    let videoId = '';
    if (parsed.hostname.toLowerCase().replace(/^www\./, '') === 'youtu.be') {
      videoId = parsed.pathname.split('/').filter(Boolean)[0] || '';
    } else {
      videoId = parsed.searchParams.get('v') || '';
      if (!videoId) {
        const parts = parsed.pathname.split('/').filter(Boolean);
        const embedIndex = parts.indexOf('embed');
        videoId = embedIndex >= 0 ? (parts[embedIndex + 1] || '') : (parts.pop() || '');
      }
    }
    if (!/^[-_a-zA-Z0-9]{6,}$/.test(videoId)) return null;
    return `https://www.youtube-nocookie.com/embed/${videoId}`;
  }

  function instagramEmbedUrl(url) {
    const parsed = new URL(url, window.location.origin);
    if (parsed.hostname.toLowerCase().replace(/^www\./, '') !== 'instagram.com') return null;
    const match = parsed.pathname.match(/\/p\/([^/]+)\/?/);
    if (!match) return null;
    return `https://www.instagram.com/p/${encodeURIComponent(match[1])}/embed/`;
  }

  function tiktokEmbedUrl(url) {
    const parsed = new URL(url, window.location.origin);
    if (parsed.hostname.toLowerCase().replace(/^www\./, '') !== 'tiktok.com') return null;
    const match = parsed.pathname.match(/\/video\/([0-9]+)/);
    if (!match) return null;
    return `https://www.tiktok.com/embed/v2/${match[1]}`;
  }

  function fallbackLink(url, provider, fallback) {
    if (!fallback) return;
    fallback.hidden = false;
    fallback.href = url;
    fallback.target = '_blank';
    fallback.rel = 'noopener noreferrer';
    fallback.textContent = `Abrir contenido original en ${providerLabels[provider] || 'la plataforma'}`;
  }

  function clearEmbed(host, fallback) {
    if (host) host.replaceChildren();
    if (fallback) {
      fallback.hidden = true;
      fallback.removeAttribute('href');
      fallback.textContent = '';
    }
  }

  function renderEmbed(embed, host, fallback) {
    clearEmbed(host, fallback);
    if (!embed || typeof embed.url !== 'string') {
      fallbackLink(embed?.url || '', embed?.provider || 'linkedin', fallback);
      return;
    }

    const provider = embed.provider || providerFromUrl(embed.url);
    const url = embed.url;
    const providerLabel = providerLabels[provider] || 'la plataforma';

    if (providerFromUrl(url) !== provider) {
      clearEmbed(host, fallback);
      return;
    }

    let iframeSrc = null;
    if (provider === 'youtube') iframeSrc = youtubeEmbedUrl(url);
    if (provider === 'instagram') iframeSrc = instagramEmbedUrl(url);
    if (provider === 'tiktok') iframeSrc = tiktokEmbedUrl(url);

    if (!iframeSrc) {
      fallbackLink(url, provider, fallback);
      return;
    }

    const iframe = document.createElement('iframe');
    iframe.loading = 'lazy';
    iframe.src = iframeSrc;
    iframe.title = `Contenido oficial de ${providerLabel}`;
    iframe.setAttribute('sandbox', 'allow-scripts allow-same-origin allow-presentation');
    iframe.referrerPolicy = 'strict-origin-when-cross-origin';
    iframe.style.width = '100%';
    iframe.style.minHeight = '320px';
    iframe.style.border = '0';
    host.appendChild(iframe);
    fallbackLink(url, provider, fallback);
  }

  window.IssueSocialEmbeds = { providerFromUrl, renderEmbed };
})();
