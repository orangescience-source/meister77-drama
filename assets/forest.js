// K-Drama Forest (/forest/): 10개국어 완전 대응 + 언어 전환 시 실시간 재렌더링
(function () {
  function esc(s) {
    return String(s || '').replace(/[&<>"']/g, function (m) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m];
    });
  }
  function t(k, v) { return window.KDramaI18n ? window.KDramaI18n.t(k, v) : k; }
  function tax(g, id, fb) { return window.KDramaI18n ? window.KDramaI18n.tax(g, id, fb) : (fb || id); }
  function pickTitle(titles) { return window.KDramaI18n ? window.KDramaI18n.pickTitle(titles) : (titles.ko || ''); }

  var state = { archive: null, curated: null, rankings: null, activeEra: '2010s' };

  function renderAll() {
    if (!state.archive || !state.curated) return;
    renderKpiStrip(state.archive, state.curated, state.rankings);
    renderEraSkyline(state.archive, state.curated);
    renderGenreMoodForest(state.curated);
    renderCreatorGraph(state.curated);
    renderGlobalForest(state.archive, state.rankings);
    renderMyForest(state.curated);
  }

  function renderKpiStrip(archive, curated, rankings) {
    var el = document.getElementById('forestKpi');
    if (!el) return;
    var kpis = [
      { n: (archive.total || 0).toLocaleString(), lbl: t('forestKpi1'), color: '#19532b' },
      { n: '8 · 48', lbl: t('forestKpi2'), color: '#9abc04' },
      { n: '10', lbl: t('forestKpi3'), color: '#f86015' },
      { n: (rankings.countries || []).length + ' ' + t('countriesUnit'), lbl: t('forestKpi4'), color: '#d42518' }
    ];
    el.innerHTML = kpis.map(function (k) {
      return (
        '<div class="block-card" style="margin:0;text-align:center;border-top:4px solid ' + k.color + '">' +
        '  <div style="font-size:1.75rem;font-weight:900;color:' + k.color + '">' + k.n + '</div>' +
        '  <div style="font-size:0.84rem;color:var(--muted);margin-top:4px">' + esc(k.lbl) + '</div>' +
        '</div>'
      );
    }).join('');
  }

  function renderEraSkyline(archive, curated) {
    var box = document.getElementById('eraSkyline');
    var preview = document.getElementById('eraPreview');
    if (!box) return;

    var eras = [
      { id: 'classic', color: '#9abc04' },
      { id: '1990s', color: '#ffca26' },
      { id: '2000s', color: '#f86015' },
      { id: '2010s', color: '#d42518' },
      { id: '2020s', color: '#19532b' }
    ];
    var counts = archive.era_counts || {};
    var maxCnt = Math.max.apply(null, eras.map(function (e) { return counts[e.id] || 1; }));

    function showEra(eraObj) {
      state.activeEra = eraObj.id;
      var items = (archive.items || []).filter(function (x) { return x.era === eraObj.id; }).slice(0, 6);
      var lbl = tax('ERAS', eraObj.id);
      preview.innerHTML =
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px">' +
        '  <strong style="font-size:1.05rem;color:' + eraObj.color + '">🌲 ' + esc(lbl) + ' (' + (counts[eraObj.id] || 0).toLocaleString() + ' ' + t('resultCount') + ')</strong>' +
        '  <a href="/archive/" class="more-link">' + esc(t('forestOpenArch')) + '</a>' +
        '</div>' +
        '<div class="pill-row" style="margin-top:0">' +
        items.map(function (it) {
          var href = it.curated_slug ? '/drama/' + it.curated_slug + '/' : it.yt_search;
          var target = it.curated_slug ? '' : ' target="_blank" rel="noopener noreferrer"';
          return '<a href="' + href + '"' + target + ' class="chip">' + esc(pickTitle(it.titles)) + ' (' + (it.year || '') + ') · 🌍' + it.sitelinks + '</a>';
        }).join('') +
        '</div>';
    }

    box.innerHTML =
      '<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:14px;align-items:end;min-height:210px;padding:18px 8px 6px">' +
      eras.map(function (e) {
        var c = counts[e.id] || 0;
        var h = Math.max(36, Math.round((c / maxCnt) * 165));
        return (
          '<button type="button" data-era-bar="' + e.id + '" style="background:none;border:0;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:8px;padding:0">' +
          '  <span style="font-weight:800;font-size:0.88rem;color:var(--text)">' + c.toLocaleString() + '</span>' +
          '  <div style="width:100%;max-width:110px;height:' + h + 'px;border-radius:18px 18px 8px 8px;background:linear-gradient(180deg,' + e.color + ', #fff8df);border:1.5px solid rgba(74,44,42,0.12);box-shadow:var(--shadow-sm)"></div>' +
          '  <span style="font-weight:700;font-size:0.82rem;color:var(--muted)">' + esc(tax('ERAS', e.id)) + '</span>' +
          '</button>'
        );
      }).join('') +
      '</div>';

    box.onclick = function (ev) {
      var btn = ev.target.closest('[data-era-bar]');
      if (!btn) return;
      var found = eras.find(function (x) { return x.id === btn.getAttribute('data-era-bar'); });
      if (found) showEra(found);
    };
    var curEra = eras.find(function (x) { return x.id === state.activeEra; }) || eras[3];
    showEra(curEra);
  }

  function renderGenreMoodForest(curated) {
    var gHost = document.getElementById('genreForest');
    var mHost = document.getElementById('moodForest');
    if (!gHost || !mHost) return;

    var gCount = {};
    var mCount = {};
    curated.dramas.forEach(function (d) {
      gCount[d.genres.primary] = (gCount[d.genres.primary] || 0) + 1;
      (d.genres.secondary || []).forEach(function (sg) { gCount[sg] = (gCount[sg] || 0) + 0.5; });
      (d.moods || []).forEach(function (m) { mCount[m] = (mCount[m] || 0) + 1; });
    });

    gHost.innerHTML = curated.taxonomy.genres.map(function (g) {
      var cnt = Math.round(gCount[g.id] || 0);
      return (
        '<a href="/catalog/?genre=' + g.id + '" class="meta-box" style="display:flex;justify-content:space-between;align-items:center">' +
        '  <span><strong>' + esc(tax('GENRES', g.id, g.en)) + '</strong></span>' +
        '  <span class="badge">' + cnt + '+</span>' +
        '</a>'
      );
    }).join('');

    mHost.innerHTML = curated.taxonomy.moods.map(function (m) {
      var cnt = mCount[m.id] || 0;
      return (
        '<a href="/catalog/?mood=' + m.id + '" class="chip" style="padding:10px 16px;font-size:0.9rem;border-color:' + m.color + '">' +
        '  <span class="mood-dot" style="background:' + m.color + ';width:11px;height:11px"></span>' +
        '  <span>' + esc(tax('MOODS', m.id, m.en)) + ' <small style="color:var(--muted)">(' + cnt + ')</small></span>' +
        '</a>'
      );
    }).join('');
  }

  function renderCreatorGraph(curated) {
    var host = document.getElementById('creatorGraph');
    if (!host) return;
    var lang = window.KDramaI18n ? window.KDramaI18n.getLang() : 'ko';
    var clusters = [
      { ko: '김은숙 작가', en: 'Kim Eun-sook', color: '#d42518', slugs: ['secret-garden-2010', 'goblin-2016', 'the-glory-2022'] },
      { ko: '박지은 작가', en: 'Park Ji-eun', color: '#f86015', slugs: ['my-love-from-the-star-2013', 'crash-landing-on-you-2019', 'queen-of-tears-2024'] },
      { ko: '김은희 작가', en: 'Kim Eun-hee', color: '#19532b', slugs: ['signal-2016', 'kingdom-2019'] },
      { ko: '신원호·이우정', en: 'Shin Won-ho & Lee Woo-jung', color: '#5f7a00', slugs: ['reply-1988-2015', 'hospital-playlist-2020'] },
      { ko: '김원석 감독', en: 'Kim Won-seok', color: '#19532b', slugs: ['misaeng-2014', 'signal-2016', 'my-mister-2018', 'when-life-gives-you-tangerines-2025'] },
      { ko: '이병훈 감독', en: 'Lee Byung-hoon', color: '#f86015', slugs: ['hur-jun-1999', 'jewel-in-the-palace-2003'] }
    ];
    var dmap = {};
    curated.dramas.forEach(function (d) { dmap[d.slug] = d; });

    host.innerHTML = clusters.map(function (cl) {
      var cname = (lang === 'ko') ? cl.ko : cl.en;
      var nodes = cl.slugs.map(function (s) {
        var d = dmap[s];
        if (!d) return '';
        return '<a href="/drama/' + s + '/" class="chip" style="border-color:' + cl.color + '">' + esc(pickTitle(d.titles)) + ' (' + d.year + ')</a>';
      }).join('<span style="color:var(--muted);font-weight:800">→</span>');
      return (
        '<div style="padding:14px 16px;border-radius:16px;background:var(--cream);border:1.5px solid #f4e3b2;display:flex;flex-direction:column;gap:10px">' +
        '  <div style="font-weight:800;color:' + cl.color + '">🌿 ' + esc(cname) + ' · ' + esc(t('forestCreatorSuffix')) + '</div>' +
        '  <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">' + nodes + '</div>' +
        '</div>'
      );
    }).join('');
  }

  function renderGlobalForest(archive, rankings) {
    var topEl = document.getElementById('globalKnownTop');
    var mapEl = document.getElementById('countryTop1Map');
    if (topEl) {
      var top10 = (archive.items || []).slice().sort(function (a, b) { return b.sitelinks - a.sitelinks; }).slice(0, 10);
      topEl.innerHTML = top10.map(function (it, i) {
        var href = it.curated_slug ? '/drama/' + it.curated_slug + '/' : it.yt_search;
        var tgt = it.curated_slug ? '' : ' target="_blank" rel="noopener noreferrer"';
        return (
          '<a href="' + href + '"' + tgt + ' class="meta-box" style="display:flex;justify-content:space-between;align-items:center;gap:8px">' +
          '  <span><strong style="color:var(--accent)">#' + (i + 1) + '</strong> ' + esc(pickTitle(it.titles)) + ' <small style="color:var(--muted)">(' + (it.year || '') + ')</small></span>' +
          '  <span class="badge">🌍 ' + it.sitelinks + ' ' + esc(t('langsUnit')) + '</span>' +
          '</a>'
        );
      }).join('');
    }
    if (mapEl && rankings && rankings.countries) {
      mapEl.innerHTML = rankings.countries.map(function (c) {
        var list = (rankings.netflix && rankings.netflix[c.iso]) || [];
        var top1 = list[0];
        return (
          '<a href="/rankings/" class="meta-box" style="display:block;background:var(--surface-mint);border-color:#c6ebd3">' +
          '  <div style="font-weight:800;font-size:0.9rem">' + esc(tax('COUNTRIES', c.iso, c.en)) + '</div>' +
          '  <div style="font-size:0.84rem;color:var(--text);margin-top:4px">🥇 ' + esc(top1 ? top1.title : '-') + '</div>' +
          '</a>'
        );
      }).join('');
    }
  }

  function renderMyForest(curated) {
    var host = document.getElementById('myDramaForest');
    if (!host) return;
    var drawer = {};
    try { drawer = JSON.parse(localStorage.getItem('meister77-drama-drawer') || '{}'); } catch (e) {}
    var watched = drawer.watched || [];
    var wish = drawer.wish || [];
    var dmap = {};
    curated.dramas.forEach(function (d) { dmap[d.slug] = d; });

    if (!watched.length && !wish.length) {
      host.innerHTML = '<p style="margin:0;color:var(--muted)">' + esc(t('forestMyEmpty')) + '</p>';
      return;
    }
    var trees = watched.map(function (s) {
      var d = dmap[s];
      return '<a href="/drama/' + s + '/" class="chip" style="background:#eefaf1;border-color:#2f9e6f">🌳 ' + esc(d ? pickTitle(d.titles) : s) + ' (' + esc(t('stWatched')) + ')</a>';
    }).concat(wish.map(function (s) {
      var d = dmap[s];
      return '<a href="/drama/' + s + '/" class="chip" style="background:#fff0f1;border-color:#ff9482">🌱 ' + esc(d ? pickTitle(d.titles) : s) + ' (' + esc(t('stWish')) + ')</a>';
    }));
    host.innerHTML = '<div class="pill-row" style="margin-top:0">' + trees.join('') + '</div>';
  }

  function initForest() {
    if (!document.getElementById('forestRoot')) return;
    Promise.all([
      fetch('/data/archive_all.json').then(function (r) { return r.json(); }),
      fetch('/data/search_index.json').then(function (r) { return r.json(); }),
      fetch('/data/rankings.json').then(function (r) { return r.json(); })
    ]).then(function (res) {
      state.archive = res[0];
      state.curated = res[1];
      state.rankings = res[2];
      renderAll();
    });
    document.addEventListener('kdrama:langchange', renderAll);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initForest);
  else initForest();
})();
