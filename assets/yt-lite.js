// Lite YouTube Facade: 클릭 전까지 iframe을 로드하지 않아 초고속 로딩 + 16:9 자체 카드 유지
(function () {
  function mountLite(el) {
    if (!el || el.dataset.ytMounted) return;
    el.dataset.ytMounted = '1';
    var vid = el.dataset.ytId;
    var title = el.dataset.ytTitle || 'YouTube Official Video';
    if (!vid) return;

    el.innerHTML =
      '<img class="yt-thumb" src="https://i.ytimg.com/vi/' + vid + '/hqdefault.jpg" alt="' + title.replace(/"/g, '&quot;') + '" loading="lazy">' +
      '<button type="button" class="yt-play-btn" aria-label="Play video">' +
      '<svg viewBox="0 0 68 48" width="68" height="48"><path class="yt-bg" d="M66.52,7.74c-0.78-2.93-2.49-5.41-5.42-6.19C55.79,.13,34,0,34,0S12.21,.13,6.9,1.55 C3.97,2.33,2.27,4.81,1.48,7.74C0.06,13.05,0,24,0,24s0.06,10.95,1.48,16.26c0.78,2.93,2.49,5.41,5.42,6.19 C12.21,47.87,34,48,34,48s21.79-0.13,27.1-1.55c2.93-0.78,4.64-3.26,5.42-6.19C67.94,34.95,68,24,68,24S67.94,13.05,66.52,7.74z" fill="#e11d48"/><path d="M 45,24 27,14 27,34" fill="#fff"/></svg>' +
      '</button>';

    el.addEventListener('click', function () {
      var iframe = document.createElement('iframe');
      iframe.src = 'https://www.youtube-nocookie.com/embed/' + vid + '?autoplay=1&rel=0';
      iframe.title = title;
      iframe.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      iframe.allowFullscreen = true;
      iframe.className = 'yt-iframe';
      el.innerHTML = '';
      el.appendChild(iframe);
    }, { once: true });
  }

  function initAll() {
    document.querySelectorAll('.yt-lite').forEach(mountLite);
  }

  window.YTLite = { mount: mountLite, initAll: initAll };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initAll);
  } else {
    initAll();
  }
})();
