// K-Drama Archive 클라이언트 엔진: 8축 교차 필터 · 통합 검색 · 유튜브 시어터 · 로컬 서랍 · 상세 탭
(function () {
  var DRAWER_KEY = 'meister77-drama-drawer';

  function loadDrawer() {
    try {
      var raw = JSON.parse(localStorage.getItem(DRAWER_KEY) || '{}');
      return { wish: raw.wish || [], watched: raw.watched || [] };
    } catch (e) {
      return { wish: [], watched: [] };
    }
  }
  function saveDrawer(d) { localStorage.setItem(DRAWER_KEY, JSON.stringify(d)); }

  function toggleDrawer(type, slug) {
    var d = loadDrawer();
    var arr = d[type] || [];
    var idx = arr.indexOf(slug);
    if (idx >= 0) arr.splice(idx, 1);
    else arr.push(slug);
    d[type] = arr;
    saveDrawer(d);
    syncDrawerButtons();
    return idx < 0;
  }

  function syncDrawerButtons() {
    var d = loadDrawer();
    var i18n = window.KDramaI18n;
    document.querySelectorAll('[data-drawer-btn]').forEach(function (btn) {
      var type = btn.getAttribute('data-drawer-btn');
      var slug = btn.getAttribute('data-slug');
      var on = (d[type] || []).indexOf(slug) >= 0;
      btn.classList.toggle('is-active', on);
      if (type === 'wish') btn.textContent = on ? i18n.t('btnWished') : i18n.t('btnWish');
      if (type === 'watched') btn.textContent = on ? i18n.t('btnWatchedDone') : i18n.t('btnWatched');
    });
  }

  function renderDramaCard(d, tax) {
    var lang = window.KDramaI18n.getLang();
    var title = window.KDramaI18n.pickTitle(d.titles);
    var subTitle = (lang === 'ko') ? (d.titles.en || '') : (d.titles.ko || '');
    var moodObj = (tax.moods || []).find(function (m) { return m.id === (d.moods || [])[0]; });
    var moodColor = moodObj ? moodObj.color : '#f43f5e';
    var vid = d.youtube && d.youtube.primary ? d.youtube.primary.id : '';
    var thumb = vid ? 'https://i.ytimg.com/vi/' + vid + '/hqdefault.jpg' : '';
    var epUnit = window.KDramaI18n.t('episodesUnit');
    var playLabel = window.KDramaI18n.t('playTrailer');
    var tropesHtml = (d.tropes || []).slice(0, 3).map(function (tid) {
      var tr = (tax.tropes || []).find(function (x) { return x.id === tid; });
      var lbl = tr ? (lang === 'ko' ? tr.ko : tr.en) : tid;
      return '<span class="mini-tag">#' + lbl + '</span>';
    }).join('');
    var net = (d.network || [])[0] || '';
    var netObj = (tax.networks || []).find(function (n) { return n.id === net; });
    var netLbl = netObj ? (lang === 'ko' ? netObj.ko : netObj.en) : net.toUpperCase();

    return (
      '<article class="drama-card">' +
      '  <a href="/drama/' + d.slug + '/" class="card-media">' +
      '    <div class="card-mood-bar" style="background:' + moodColor + '"></div>' +
      (thumb ? '<img src="' + thumb + '" alt="' + title.replace(/"/g, '&quot;') + '" loading="lazy">' : '') +
      '    <div class="card-badges">' +
      '      <span class="badge">' + d.year + '</span>' +
      (Number(d.year) >= 2025 ? '<span class="badge badge-new">' + window.KDramaI18n.t('badgeNew') + '</span>' : '') +
      '      <span class="badge">' + netLbl + '</span>' +
      (d.starter_pick ? '<span class="badge badge-starter">★ STARTER</span>' : '') +
      '    </div>' +
      '    <span class="card-play-tag">' + playLabel + '</span>' +
      '  </a>' +
      '  <div class="card-body">' +
      '    <a href="/drama/' + d.slug + '/"><h3 class="card-title">' + title + '</h3></a>' +
      '    <div class="card-sub">' + subTitle + ' · ' + d.episodes + epUnit + (d.peak_rating_pct ? ' · ' + d.peak_rating_pct + '%' : '') + '</div>' +
      '    <div class="card-tags">' + tropesHtml + '</div>' +
      '    <div class="card-foot">' +
      '      <button type="button" class="btn btn-ghost btn-sm" data-drawer-btn="wish" data-slug="' + d.slug + '"></button>' +
      '      <button type="button" class="btn btn-ghost btn-sm" data-drawer-btn="watched" data-slug="' + d.slug + '"></button>' +
      '    </div>' +
      '  </div>' +
      '</article>'
    );
  }

  function attachDrawerEvents() {
    document.addEventListener('click', function (e) {
      var btn = e.target.closest('[data-drawer-btn]');
      if (!btn) return;
      toggleDrawer(btn.getAttribute('data-drawer-btn'), btn.getAttribute('data-slug'));
    });
  }

  // Catalog 8-axis filtering
  function initCatalog(data) {
    var grid = document.getElementById('catalogGrid');
    if (!grid) return;
    var countEl = document.getElementById('catalogCount');
    var qEl = document.getElementById('fQuery');
    var eraEl = document.getElementById('fEra');
    var netEl = document.getElementById('fNetwork');
    var genreEl = document.getElementById('fGenre');
    var tropeEl = document.getElementById('fTrope');
    var moodEl = document.getElementById('fMood');
    var sourceEl = document.getElementById('fSource');
    var endingEl = document.getElementById('fEnding');
    var starterEl = document.getElementById('fStarter');
    var newEl = document.getElementById('fNewOnly');
    var sortEl = document.getElementById('fSort');
    var resetBtn = document.getElementById('fReset');

    var params = new URLSearchParams(location.search);
    if (params.get('q') && qEl) qEl.value = params.get('q');
    if (params.get('era') && eraEl) eraEl.value = params.get('era');
    if (params.get('network') && netEl) netEl.value = params.get('network');
    if (params.get('genre') && genreEl) genreEl.value = params.get('genre');
    if (params.get('trope') && tropeEl) tropeEl.value = params.get('trope');
    if (params.get('mood') && moodEl) moodEl.value = params.get('mood');
    if (params.get('new') === '1' && newEl) newEl.checked = true;

    function populateOptions() {
      var lang = window.KDramaI18n.getLang();
      var allTxt = window.KDramaI18n.t('optAll');
      function fill(sel, list) {
        if (!sel) return;
        var prev = sel.value;
        sel.innerHTML = '<option value="">' + allTxt + '</option>' + list.map(function (it) {
          return '<option value="' + it.id + '">' + (lang === 'ko' ? it.ko : it.en) + '</option>';
        }).join('');
        sel.value = prev;
      }
      fill(eraEl, data.taxonomy.eras);
      fill(netEl, data.taxonomy.networks);
      fill(genreEl, data.taxonomy.genres);
      fill(tropeEl, data.taxonomy.tropes);
      fill(moodEl, data.taxonomy.moods);
      fill(sourceEl, data.taxonomy.source_types);
      fill(endingEl, data.taxonomy.ending_types);
    }

    function apply() {
      var q = (qEl ? qEl.value : '').trim().toLowerCase();
      var era = eraEl ? eraEl.value : '';
      var net = netEl ? netEl.value : '';
      var genre = genreEl ? genreEl.value : '';
      var trope = tropeEl ? tropeEl.value : '';
      var mood = moodEl ? moodEl.value : '';
      var source = sourceEl ? sourceEl.value : '';
      var ending = endingEl ? endingEl.value : '';
      var starter = starterEl ? starterEl.checked : false;
      var onlyNew = newEl ? newEl.checked : false;
      var sort = sortEl ? sortEl.value : 'popular';

      var aliasMap = (data.actor_aliases && data.actor_aliases.aliases) || {};
      var expandedQueries = [q];
      if (q) {
        Object.keys(aliasMap).forEach(function (canonical) {
          var arr = aliasMap[canonical] || [];
          if (canonical.toLowerCase().indexOf(q) >= 0 || arr.some(function (a) { return a.toLowerCase().indexOf(q) >= 0; })) {
            expandedQueries.push(canonical.toLowerCase());
          }
        });
      }

      var list = data.dramas.filter(function (d) {
        if (era && d.era !== era) return false;
        if (net && (d.network || []).indexOf(net) < 0 && (d.global_ott || []).indexOf(net) < 0) return false;
        if (genre && d.genres.primary !== genre && (d.genres.secondary || []).indexOf(genre) < 0) return false;
        if (trope && (d.tropes || []).indexOf(trope) < 0) return false;
        if (mood && (d.moods || []).indexOf(mood) < 0) return false;
        if (source && d.creators.source !== source) return false;
        if (ending && d.ending_type !== ending) return false;
        if (starter && !d.starter_pick) return false;
        if (onlyNew && Number(d.year) < 2025) return false;
        if (q) {
          var hay = [
            d.titles.ko, d.titles.en, d.titles.ja, d.titles.zh,
            (d.creators.cast || []).join(' '),
            (d.creators.writers || []).join(' '),
            (d.creators.directors || []).join(' '),
            (d.creators.studios || []).join(' '),
            (d.tropes || []).join(' ')
          ].join(' ').toLowerCase();
          if (!expandedQueries.some(function (eq) { return hay.indexOf(eq) >= 0; })) return false;
        }
        return true;
      });

      list.sort(function (a, b) {
        if (sort === 'newest') return b.year - a.year;
        if (sort === 'oldest') return a.year - b.year;
        if (sort === 'rating') return (b.peak_rating_pct || 0) - (a.peak_rating_pct || 0);
        return (b.starter_pick ? 1 : 0) - (a.starter_pick ? 1 : 0) || b.year - a.year;
      });

      if (countEl) countEl.textContent = list.length + ' ' + window.KDramaI18n.t('resultCount');
      grid.innerHTML = list.map(function (d) { return renderDramaCard(d, data.taxonomy); }).join('');
      syncDrawerButtons();
    }

    populateOptions();
    apply();

    [qEl, eraEl, netEl, genreEl, tropeEl, moodEl, sourceEl, endingEl, starterEl, newEl, sortEl].forEach(function (el) {
      if (!el) return;
      el.addEventListener(el.tagName === 'INPUT' && el.type === 'text' ? 'input' : 'change', apply);
    });
    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        [qEl, eraEl, netEl, genreEl, tropeEl, moodEl, sourceEl, endingEl].forEach(function (el) { if (el) el.value = ''; });
        if (starterEl) starterEl.checked = false;
        if (newEl) newEl.checked = false;
        apply();
      });
    }
    document.addEventListener('kdrama:langchange', function () { populateOptions(); apply(); });
  }

  // YouTube Theater
  function initTheater(data) {
    var box = document.getElementById('theaterPlayer');
    if (!box) return;
    var idx = 0;
    var mode = 'primary';
    var list = data.dramas.slice();

    function render() {
      var d = list[idx];
      if (!d) return;
      var slot = (mode === 'ost' && d.youtube.ost) ? d.youtube.ost : d.youtube.primary;
      var title = window.KDramaI18n.pickTitle(d.titles);
      document.getElementById('theaterTitle').textContent = title + ' (' + d.year + ')';
      document.getElementById('theaterChannel').textContent = (slot.channel || 'Official') + ' · ' + (slot.title || '');
      document.getElementById('theaterSummary').textContent = window.KDramaI18n.getLang() === 'ko' ? d.summary_ko : d.summary_en;
      document.getElementById('theaterDetailLink').href = '/drama/' + d.slug + '/';
      document.getElementById('theaterCounter').textContent = (idx + 1) + ' / ' + list.length;
      box.innerHTML = '<div class="yt-lite" data-yt-id="' + slot.id + '" data-yt-title="' + title.replace(/"/g, '&quot;') + '"></div>';
      window.YTLite.initAll();
    }

    document.getElementById('theaterPrev').addEventListener('click', function () { idx = (idx - 1 + list.length) % list.length; render(); });
    document.getElementById('theaterNext').addEventListener('click', function () { idx = (idx + 1) % list.length; render(); });
    document.querySelectorAll('[data-theater-mode]').forEach(function (b) {
      b.addEventListener('click', function () {
        mode = b.getAttribute('data-theater-mode');
        document.querySelectorAll('[data-theater-mode]').forEach(function (x) { x.classList.toggle('is-active', x === b); });
        render();
      });
    });
    document.addEventListener('kdrama:langchange', render);
    render();
  }

  // My Drawer
  function initDrawerPage(data) {
    var root = document.getElementById('drawerGrid');
    if (!root) return;
    var activeTab = 'wish';

    function render() {
      var drawer = loadDrawer();
      var slugs = drawer[activeTab] || [];
      var items = data.dramas.filter(function (d) { return slugs.indexOf(d.slug) >= 0; });
      if (!items.length) {
        root.innerHTML = '<p style="color:var(--muted)">' + window.KDramaI18n.t('emptyDrawer') + '</p>';
      } else {
        root.innerHTML = items.map(function (d) { return renderDramaCard(d, data.taxonomy); }).join('');
        syncDrawerButtons();
      }
    }

    document.querySelectorAll('[data-drawer-tab]').forEach(function (b) {
      b.addEventListener('click', function () {
        activeTab = b.getAttribute('data-drawer-tab');
        document.querySelectorAll('[data-drawer-tab]').forEach(function (x) { x.classList.toggle('is-active', x === b); });
        render();
      });
    });
    document.addEventListener('kdrama:langchange', render);
    render();
  }

  // Detail page tabs & spoiler toggle
  function initDetailInteractions() {
    var tabs = document.querySelectorAll('[data-yt-tab]');
    var playerHost = document.getElementById('detailYtHost');
    if (tabs.length && playerHost) {
      var capEl = document.getElementById('detailYtCaption');
      tabs.forEach(function (btn) {
        btn.addEventListener('click', function () {
          tabs.forEach(function (x) { x.classList.remove('is-active'); });
          btn.classList.add('is-active');
          var vid = btn.getAttribute('data-yt-tab');
          var title = btn.getAttribute('data-yt-title') || 'YouTube Video';
          var ch = btn.getAttribute('data-yt-channel') || 'Official';
          playerHost.innerHTML = '<div class="yt-lite" data-yt-id="' + vid + '" data-yt-title="' + title.replace(/"/g, '&quot;') + '"></div>';
          if (capEl) capEl.textContent = '📺 ' + ch + ' — ' + title;
          window.YTLite.initAll();
        });
      });
    }
    document.querySelectorAll('.spoiler-mask').forEach(function (el) {
      el.addEventListener('click', function () { el.classList.toggle('revealed'); });
    });
  }

  // Home search form
  function initHomeSearch() {
    var form = document.getElementById('homeSearchForm');
    if (!form) return;
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var val = (document.getElementById('homeSearchInput').value || '').trim();
      location.href = '/catalog/' + (val ? '?q=' + encodeURIComponent(val) : '');
    });
  }

  function boot() {
    attachDrawerEvents();
    initDetailInteractions();
    initHomeSearch();
    syncDrawerButtons();
    document.addEventListener('kdrama:langchange', syncDrawerButtons);

    if (document.getElementById('catalogGrid') || document.getElementById('theaterPlayer') || document.getElementById('drawerGrid')) {
      fetch('/data/search_index.json')
        .then(function (r) { return r.json(); })
        .then(function (data) {
          initCatalog(data);
          initTheater(data);
          initDrawerPage(data);
        });
    }
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').catch(function () {});
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
