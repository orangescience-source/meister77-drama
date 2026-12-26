// K-Drama Archive v4.0: 4,800+ 전수 아카이브 & 글로벌 10개국 순위 (10개국어 완전 대응)
(function () {
  function esc(s) {
    return String(s || '').replace(/[&<>"']/g, function (m) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m];
    });
  }
  function t(k, v) { return window.KDramaI18n ? window.KDramaI18n.t(k, v) : k; }
  function tax(g, id, fb) { return window.KDramaI18n ? window.KDramaI18n.tax(g, id, fb) : (fb || id); }
  function pickTitle(titles) { return window.KDramaI18n ? window.KDramaI18n.pickTitle(titles) : (titles.ko || ''); }

  function initFullArchive() {
    var listEl = document.getElementById('archiveGrid');
    if (!listEl) return;

    var qEl = document.getElementById('archQuery');
    var eraEl = document.getElementById('archEra');
    var sortEl = document.getElementById('archSort');
    var countEl = document.getElementById('archCount');
    var updatedEl = document.getElementById('archUpdated');
    var moreBtn = document.getElementById('archLoadMore');

    var meta = { updated_at: '', total: 0 };
    var allItems = [];
    var filtered = [];
    var shown = 30;
    var PAGE_SIZE = 30;

    function fillEraSelect() {
      if (!eraEl) return;
      var prev = eraEl.value;
      var keys = ['2020s', '2010s', '2000s', '1990s', 'classic', 'unknown'];
      eraEl.innerHTML = '<option value="">' + esc(t('optAll')) + '</option>' + keys.map(function (k) {
        return '<option value="' + k + '">' + esc(tax('ERAS', k)) + '</option>';
      }).join('');
      eraEl.value = prev;
    }

    function cardHtml(it) {
      var lang = window.KDramaI18n ? window.KDramaI18n.getLang() : 'ko';
      var title = pickTitle(it.titles);
      var sub = (lang === 'ko') ? it.titles.en : it.titles.ko;
      var desc = (lang === 'ko') ? it.desc_ko : (it.desc_en || it.desc_ko);
      var isCurated = !!it.curated_slug;
      var wikiUrl = (lang === 'ko' && it.wiki_ko) ? it.wiki_ko : (it.wiki_en || it.wiki_ko);

      return (
        '<article class="block-card" style="margin:0;display:flex;flex-direction:column;gap:8px">' +
        '  <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap">' +
        '    <div style="display:flex;gap:6px;flex-wrap:wrap">' +
        '      <span class="badge">' + (it.year || esc(t('archYearUnknown'))) + '</span>' +
        '      <span class="badge">' + esc(tax('ERAS', it.era)) + '</span>' +
        (it.episodes ? '<span class="badge">' + it.episodes + ' ' + esc(t('episodesUnit')) + '</span>' : '') +
        (isCurated ? '<span class="badge badge-starter">' + esc(t('archCuratedBadge')) + '</span>' : '') +
        '    </div>' +
        '    <span style="font-size:0.76rem;color:var(--muted)">' + esc(t('archLangs', { n: it.sitelinks })) + '</span>' +
        '  </div>' +
        '  <h3 style="margin:0;font-size:1.06rem">' +
        (isCurated ? '<a href="/drama/' + it.curated_slug + '/" style="color:var(--accent)">' + esc(title) + '</a>' : esc(title)) +
        '  </h3>' +
        '  <div style="font-size:0.82rem;color:var(--muted)">' + esc(sub) + '</div>' +
        '  <p style="margin:0;font-size:0.88rem;color:var(--text);flex:1">' + esc(desc) + '</p>' +
        '  <div style="display:flex;gap:6px;flex-wrap:wrap;padding-top:8px;border-top:1px dashed var(--border)">' +
        (isCurated ? '<a href="/drama/' + it.curated_slug + '/" class="btn btn-primary btn-sm">' + esc(t('archBtnDetail')) + '</a>' : '') +
        '    <a href="' + it.yt_search + '" target="_blank" rel="noopener noreferrer" class="btn btn-ghost btn-sm">' + esc(t('archBtnYt')) + '</a>' +
        '    <a href="' + it.yt_ost_search + '" target="_blank" rel="noopener noreferrer" class="btn btn-ghost btn-sm">' + esc(t('archBtnOst')) + '</a>' +
        (wikiUrl ? '<a href="' + wikiUrl + '" target="_blank" rel="noopener noreferrer" class="btn btn-ghost btn-sm">' + esc(t('archBtnWiki')) + '</a>' : '') +
        '  </div>' +
        '</article>'
      );
    }

    function render() {
      var slice = filtered.slice(0, shown);
      if (updatedEl && meta.total) updatedEl.textContent = t('archUpdated', { date: meta.updated_at, total: meta.total.toLocaleString() });
      if (countEl) countEl.textContent = t('archCount', { n: filtered.length.toLocaleString(), total: allItems.length.toLocaleString() });
      listEl.innerHTML = slice.map(cardHtml).join('');
      if (moreBtn) {
        moreBtn.style.display = shown < filtered.length ? 'inline-flex' : 'none';
        moreBtn.textContent = t('archLoadMore', { shown: slice.length.toLocaleString(), total: filtered.length.toLocaleString() });
      }
    }

    function applyFilter() {
      var q = (qEl ? qEl.value : '').trim().toLowerCase();
      var era = eraEl ? eraEl.value : '';
      var sort = sortEl ? sortEl.value : 'popular';
      filtered = allItems.filter(function (it) {
        if (era && it.era !== era) return false;
        if (q) {
          var hay = [it.titles.ko, it.titles.en, it.titles.ja, it.titles.zh, it.desc_ko, it.desc_en, String(it.year || '')].join(' ').toLowerCase();
          if (hay.indexOf(q) < 0) return false;
        }
        return true;
      });
      filtered.sort(function (a, b) {
        if (sort === 'newest') return (b.year || 0) - (a.year || 0) || b.pop - a.pop;
        if (sort === 'oldest') return (a.year || 9999) - (b.year || 9999) || b.pop - a.pop;
        return b.pop - a.pop || (b.year || 0) - (a.year || 0);
      });
      shown = PAGE_SIZE;
      render();
    }

    fetch('/data/archive_all.json')
      .then(function (r) { return r.json(); })
      .then(function (data) {
        meta.updated_at = data.updated_at || '';
        meta.total = (data.items || []).length;
        allItems = data.items || [];
        fillEraSelect();
        applyFilter();
      });

    [qEl, eraEl, sortEl].forEach(function (el) {
      if (!el) return;
      el.addEventListener(el.tagName === 'INPUT' ? 'input' : 'change', applyFilter);
    });
    if (moreBtn) moreBtn.addEventListener('click', function () { shown += PAGE_SIZE; render(); });
    document.addEventListener('kdrama:langchange', function () { fillEraSelect(); render(); });
  }

  function initRankings() {
    var host = document.getElementById('rankingsList');
    if (!host) return;
    var tabsEl = document.getElementById('countryTabs');
    var metaEl = document.getElementById('rankingsMeta');
    var currentIso = 'KR';
    var rankData = null;

    function renderTabs() {
      if (!rankData || !tabsEl) return;
      tabsEl.innerHTML = rankData.countries.map(function (c) {
        return '<button type="button" class="chip ' + (c.iso === currentIso ? 'active' : '') + '" data-iso="' + c.iso + '">' + esc(tax('COUNTRIES', c.iso, c.en)) + '</button>';
      }).join('');
    }

    function renderList() {
      if (!rankData) return;
      if (metaEl) metaEl.textContent = t('rankMeta', { source: rankData.source, week: rankData.week, updated: rankData.updated_at });
      var items = (rankData.netflix && rankData.netflix[currentIso]) || [];
      if (!items.length) {
        host.innerHTML = '<p style="color:var(--muted)">' + esc(t('rankEmpty')) + '</p>';
        return;
      }
      host.innerHTML = items.map(function (it) {
        var medal = it.rank === 1 ? '🥇' : (it.rank === 2 ? '🥈' : (it.rank === 3 ? '🥉' : '#' + it.rank));
        var ytUrl = 'https://www.youtube.com/results?search_query=' + encodeURIComponent(it.title + ' official trailer');
        return (
          '<article class="block-card" style="margin:0;display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap">' +
          '  <div style="display:flex;align-items:center;gap:14px">' +
          '    <div style="font-size:1.45rem;font-weight:900;min-width:44px;text-align:center;color:var(--accent)">' + medal + '</div>' +
          '    <div>' +
          '      <div style="font-size:1.05rem;font-weight:800">' + esc(it.title) + '</div>' +
          '      <div style="font-size:0.82rem;color:var(--muted)">' + (it.season && it.season !== 'N/A' ? esc(it.season) + ' · ' : '') + esc(t('rankWeeks', { n: it.weeks })) + '</div>' +
          '    </div>' +
          '  </div>' +
          '  <div style="display:flex;gap:8px;flex-wrap:wrap">' +
          (it.slug ? '<a href="/drama/' + it.slug + '/" class="btn btn-primary btn-sm">' + esc(t('rankBtnDb')) + '</a>' : '') +
          '    <a href="' + ytUrl + '" target="_blank" rel="noopener noreferrer" class="btn btn-ghost btn-sm">' + esc(t('rankBtnYt')) + '</a>' +
          '  </div>' +
          '</article>'
        );
      }).join('');
    }

    fetch('/data/rankings.json')
      .then(function (r) { return r.json(); })
      .then(function (data) {
        rankData = data;
        renderTabs();
        tabsEl.addEventListener('click', function (e) {
          var b = e.target.closest('[data-iso]');
          if (!b) return;
          currentIso = b.getAttribute('data-iso');
          renderTabs();
          renderList();
        });
        renderList();
      });
    document.addEventListener('kdrama:langchange', function () { renderTabs(); renderList(); });
  }

  function boot() { initFullArchive(); initRankings(); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
