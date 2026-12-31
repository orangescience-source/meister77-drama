// K-DRAMA FOREST 방문자 조회수 카운터 (개인정보 미수집 · 로컬 즉시 동작 + 배포 시 API 자동 전환)
(function () {
  var SITE_KEY = 'kdrama-forest-site-views';
  var PAGE_KEY = 'kdrama-forest-page-views';
  var SESS_KEY = 'kdrama-forest-seen';

  function loadJson(k, fb) { try { return JSON.parse(localStorage.getItem(k) || '') || fb; } catch (e) { return fb; } }
  function t(k, v) { return window.KDramaI18n ? window.KDramaI18n.t(k, v) : k; }

  function updateCounters() {
    var path = location.pathname || '/';
    var seen = {};
    try { seen = JSON.parse(sessionStorage.getItem(SESS_KEY) || '{}'); } catch (e) {}

    var siteTotal = parseInt(localStorage.getItem(SITE_KEY) || '0', 10) || 0;
    var pages = loadJson(PAGE_KEY, {});
    var pageViews = pages[path] || 0;

    if (!seen[path]) {
      siteTotal += 1;
      pageViews += 1;
      pages[path] = pageViews;
      seen[path] = 1;
      localStorage.setItem(SITE_KEY, String(siteTotal));
      localStorage.setItem(PAGE_KEY, JSON.stringify(pages));
      try { sessionStorage.setItem(SESS_KEY, JSON.stringify(seen)); } catch (e) {}
    }

    // 배포 후 Cloudflare Worker / Vercel API가 설정된 경우 실시간 글로벌 조회수로 동기화
    var apiBase = window.KDRAMA_COUNTER_API || 'https://kdrama-forest-api.orangescience.workers.dev/api/visit';
    function render(sCnt, pCnt) {
      var siteEl = document.getElementById('siteVisitCounter');
      if (siteEl) siteEl.textContent = t('lblSiteViews', { n: Number(sCnt).toLocaleString() });
      var pageEl = document.getElementById('dramaViewCounter');
      if (pageEl) pageEl.textContent = t('lblDramaViews', { n: Number(pCnt).toLocaleString() });
    }

    render(siteTotal, pageViews);

    if (apiBase) {
      fetch(apiBase + '?path=' + encodeURIComponent(path))
        .then(function (r) { return r.json(); })
        .then(function (d) {
          if (d && d.site != null) render(d.site, d.page || pageViews);
        })
        .catch(function () {});
    }

    document.addEventListener('kdrama:langchange', function () {
      render(
        parseInt(localStorage.getItem(SITE_KEY) || String(siteTotal), 10),
        (loadJson(PAGE_KEY, {})[path] || pageViews)
      );
    });
  }

  // 해외 시청자를 위한 다국어 유튜버 리뷰·요약·리액션 링크 동적 생성
  function initYoutuberList() {
    var host = document.getElementById('youtuberReviewList');
    if (!host) return;
    var titlesRaw = host.getAttribute('data-titles');
    var titles = {};
    try { titles = JSON.parse(titlesRaw || '{}'); } catch (e) {}

    var QUERY_SUFFIX = {
      ko: ['드라마 결말포함 요약 리뷰', '드라마 명장면 리액션 분석', '드라마 OST 모음 비하인드', '드라마 숨은 의미 해석'],
      en: ['K-Drama full recap review', 'K-Drama reaction breakdown', 'K-Drama OST behind the scenes', 'K-Drama ending explained'],
      ja: ['韓国ドラマ あらすじ レビュー', '韓国ドラマ 名シーン リアクション', '韓国ドラマ OST メイキング', '韓国ドラマ 解説 考察'],
      es: ['K-Drama resumen reseña', 'K-Drama reacción mejores escenas', 'K-Drama OST detrás de cámaras', 'K-Drama final explicado'],
      ar: ['ملخص ومراجعة مسلسل كوري', 'ردة فعل وتحليل مسلسل كوري', 'أغاني OST مسلسل كوري', 'شرح نهاية مسلسل كوري'],
      de: ['K-Drama Zusammenfassung Review', 'K-Drama Reaktion Analyse', 'K-Drama OST Making-of', 'K-Drama Ende erklärt'],
      pt: ['dorama resumo review', 'dorama reação melhores cenas', 'dorama OST bastidores', 'dorama final explicado'],
      id: ['drakor alur cerita review', 'drakor reaksi adegan terbaik', 'drakor OST behind the scenes', 'drakor penjelasan ending'],
      hi: ['K-Drama recap review Hindi', 'K-Drama reaction breakdown', 'K-Drama OST behind the scenes', 'K-Drama ending explained'],
      zh: ['韩剧 深度解说 剧评', '韩剧 名场面 反应 解析', '韩剧 OST 幕后花絮', '韩剧 结局解析 彩蛋']
    };
    var CARD_KEYS = ['ytRev1', 'ytRev2', 'ytRev3', 'ytRev4'];

    function render() {
      var lang = window.KDramaI18n ? window.KDramaI18n.getLang() : 'ko';
      var title = (titles[lang] || titles.en || titles.ko || '');
      var suffixes = QUERY_SUFFIX[lang] || QUERY_SUFFIX.en;
      host.innerHTML = suffixes.map(function (suf, i) {
        var url = 'https://www.youtube.com/results?search_query=' + encodeURIComponent(title + ' ' + suf);
        return (
          '<a href="' + url + '" target="_blank" rel="noopener noreferrer" class="meta-box" style="display:flex;justify-content:space-between;align-items:center;gap:8px;transition:transform .15s">' +
          '  <span style="font-weight:800;font-size:0.88rem">' + t(CARD_KEYS[i]) + '</span>' +
          '  <span class="badge" style="background:var(--tomato);color:#fff;border:none">▶ YouTube</span>' +
          '</a>'
        );
      }).join('');
    }

    render();
    document.addEventListener('kdrama:langchange', render);
  }

  function boot() {
    updateCounters();
    initYoutuberList();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
