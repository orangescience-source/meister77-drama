// K-Drama Archive v4.1: 비로그인 로컬 개인 맞춤 취향 엔진 (10개국어 완전 대응)
(function () {
  var PREF_KEY = 'meister77-drama-prefs';
  var DRAWER_KEY = 'meister77-drama-drawer';
  var NOTES_KEY = 'meister77-drama-notes';

  function loadJson(key, fb) {
    try { return JSON.parse(localStorage.getItem(key) || '') || fb; } catch (e) { return fb; }
  }
  function saveJson(key, val) { localStorage.setItem(key, JSON.stringify(val)); }
  function esc(s) {
    return String(s || '').replace(/[&<>"']/g, function (m) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m];
    });
  }
  function t(k, v) { return window.KDramaI18n ? window.KDramaI18n.t(k, v) : k; }
  function tax(g, id, fb) { return window.KDramaI18n ? window.KDramaI18n.tax(g, id, fb) : (fb || id); }
  function pickTitle(titles) { return window.KDramaI18n ? window.KDramaI18n.pickTitle(titles) : (titles.ko || ''); }

  function computeProfile(data) {
    var prefs = loadJson(PREF_KEY, { moods: [], genres: [] });
    var drawer = loadJson(DRAWER_KEY, { wish: [], watched: [] });
    var notes = loadJson(NOTES_KEY, {});
    var dmap = {};
    data.dramas.forEach(function (d) { dmap[d.slug] = d; });

    var moodW = {};
    var genreW = {};
    var tropeW = {};

    (prefs.moods || []).forEach(function (m) { moodW[m] = (moodW[m] || 0) + 5; });
    (prefs.genres || []).forEach(function (g) { genreW[g] = (genreW[g] || 0) + 5; });

    var interacted = new Set((drawer.wish || []).concat(drawer.watched || []).concat(Object.keys(notes)));
    interacted.forEach(function (slug) {
      var d = dmap[slug];
      if (!d) return;
      var n = notes[slug];
      var mult = (n && n.rating >= 4) ? 3 : ((drawer.watched || []).indexOf(slug) >= 0 ? 2 : 1.5);
      (d.moods || []).forEach(function (m) { moodW[m] = (moodW[m] || 0) + mult; });
      genreW[d.genres.primary] = (genreW[d.genres.primary] || 0) + mult;
      (d.genres.secondary || []).forEach(function (g) { genreW[g] = (genreW[g] || 0) + mult * 0.5; });
      (d.tropes || []).forEach(function (tId) { tropeW[tId] = (tropeW[tId] || 0) + mult * 0.7; });
    });

    var hasSignal = Object.keys(moodW).length > 0 || Object.keys(genreW).length > 0;
    return { prefs: prefs, moodW: moodW, genreW: genreW, tropeW: tropeW, watchedSet: new Set(drawer.watched || []), hasSignal: hasSignal };
  }

  function scoreDramas(data, profile) {
    return data.dramas.map(function (d) {
      var s = 0;
      var reasons = [];
      (d.moods || []).forEach(function (m) {
        if (profile.moodW[m]) {
          s += profile.moodW[m] * 3;
          reasons.push(tax('MOODS', m));
        }
      });
      if (profile.genreW[d.genres.primary]) {
        s += profile.genreW[d.genres.primary] * 3.5;
        reasons.push(tax('GENRES', d.genres.primary));
      }
      (d.genres.secondary || []).forEach(function (g) {
        if (profile.genreW[g]) s += profile.genreW[g] * 1.5;
      });
      (d.tropes || []).forEach(function (tId) {
        if (profile.tropeW[tId]) s += profile.tropeW[tId] * 1.8;
      });
      if (profile.watchedSet.has(d.slug)) s *= 0.35;
      if (d.starter_pick) s += 1.2;
      var pct = profile.hasSignal ? Math.min(99, Math.max(68, Math.round(62 + s * 1.4))) : (d.starter_pick ? 94 : 85);
      return { drama: d, score: s, pct: pct, reasons: Array.from(new Set(reasons)).slice(0, 2) };
    }).sort(function (a, b) { return b.score - a.score || b.drama.year - a.drama.year; });
  }

  function renderPrefSelector(container, data, onChange) {
    var prefs = loadJson(PREF_KEY, { moods: [], genres: [] });
    var moodHtml = data.taxonomy.moods.map(function (m) {
      var on = (prefs.moods || []).indexOf(m.id) >= 0;
      return '<button type="button" class="chip ' + (on ? 'active' : '') + '" data-pref-mood="' + m.id + '"><span class="mood-dot" style="background:' + m.color + '"></span>' + esc(tax('MOODS', m.id, m.en)) + '</button>';
    }).join('');
    var topGenres = data.taxonomy.genres.slice(0, 8);
    var genreHtml = topGenres.map(function (g) {
      var on = (prefs.genres || []).indexOf(g.id) >= 0;
      return '<button type="button" class="chip ' + (on ? 'active' : '') + '" data-pref-genre="' + g.id + '">' + esc(tax('GENRES', g.id, g.en)) + '</button>';
    }).join('');

    container.innerHTML =
      '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px">' +
      '  <strong style="font-size:0.95rem">' + esc(t('prefTitle')) + '</strong>' +
      '  <button type="button" id="btnResetPrefs" class="btn btn-ghost btn-sm">' + esc(t('resetFilters')) + '</button>' +
      '</div>' +
      '<div style="font-size:0.8rem;color:var(--muted);margin-bottom:6px">' + esc(t('prefMoodLbl')) + '</div>' +
      '<div class="pill-row" style="margin-top:0;margin-bottom:10px">' + moodHtml + '</div>' +
      '<div style="font-size:0.8rem;color:var(--muted);margin-bottom:6px">' + esc(t('prefGenreLbl')) + '</div>' +
      '<div class="pill-row" style="margin-top:0">' + genreHtml + '</div>';

    container.onclick = function (e) {
      var mb = e.target.closest('[data-pref-mood]');
      var gb = e.target.closest('[data-pref-genre]');
      var rb = e.target.closest('#btnResetPrefs');
      if (!mb && !gb && !rb) return;
      var cur = loadJson(PREF_KEY, { moods: [], genres: [] });
      if (rb) { cur = { moods: [], genres: [] }; }
      if (mb) {
        var mid = mb.getAttribute('data-pref-mood');
        var i = cur.moods.indexOf(mid);
        if (i >= 0) cur.moods.splice(i, 1); else cur.moods.push(mid);
      }
      if (gb) {
        var gid = gb.getAttribute('data-pref-genre');
        var j = cur.genres.indexOf(gid);
        if (j >= 0) cur.genres.splice(j, 1); else cur.genres.push(gid);
      }
      saveJson(PREF_KEY, cur);
      renderPrefSelector(container, data, onChange);
      onChange();
    };
  }

  function renderPersonalCards(gridEl, scored, limit) {
    var lang = window.KDramaI18n ? window.KDramaI18n.getLang() : 'ko';
    gridEl.innerHTML = scored.slice(0, limit).map(function (item) {
      var d = item.drama;
      var vid = d.youtube && d.youtube.primary ? d.youtube.primary.id : '';
      var thumb = vid ? 'https://i.ytimg.com/vi/' + vid + '/hqdefault.jpg' : '';
      var reasonTxt = item.reasons.length ? item.reasons.join(' · ') + ' ' + t('reasonSuffix') : t('reasonDefault');
      var subTitle = (lang === 'ko') ? d.titles.en : d.titles.ko;
      return (
        '<article class="drama-card">' +
        '  <a href="/drama/' + d.slug + '/" class="card-media">' +
        '    <div class="card-mood-bar" style="background:linear-gradient(90deg,#f86015,#ffca26,#9abc04)"></div>' +
        (thumb ? '<img src="' + thumb + '" alt="' + esc(pickTitle(d.titles)) + '" loading="lazy">' : '') +
        '    <div class="card-badges">' +
        '      <span class="badge badge-starter">' + esc(t('matchBadge', { pct: item.pct })) + '</span>' +
        '      <span class="badge">' + d.year + '</span>' +
        '    </div>' +
        '    <span class="card-play-tag">' + esc(t('playTrailer')) + '</span>' +
        '  </a>' +
        '  <div class="card-body">' +
        '    <a href="/drama/' + d.slug + '/"><h3 class="card-title">' + esc(pickTitle(d.titles)) + '</h3></a>' +
        '    <div class="card-sub">' + esc(subTitle) + ' · ' + esc(reasonTxt) + '</div>' +
        '  </div>' +
        '</article>'
      );
    }).join('');
  }

  function highlightForest(profile) {
    document.querySelectorAll('#genreForest a').forEach(function (a) {
      var href = a.getAttribute('href') || '';
      var m = href.match(/genre=([a-z_]+)/);
      a.classList.toggle('pref-highlight', !!(m && profile.genreW[m[1]]));
    });
    document.querySelectorAll('#moodForest a').forEach(function (a) {
      var href = a.getAttribute('href') || '';
      var m = href.match(/mood=([a-z_]+)/);
      a.classList.toggle('pref-highlight', !!(m && profile.moodW[m[1]]));
    });
  }

  function boot() {
    var prefHost = document.getElementById('myInterestBar');
    var recGrid = document.getElementById('personalRecGrid');
    var statusEl = document.getElementById('personalRecStatus');
    if (!prefHost && !recGrid) return;

    var cachedData = null;
    function refreshAll() {
      if (!cachedData) return;
      if (prefHost) renderPrefSelector(prefHost, cachedData, refreshCards);
      refreshCards();
    }
    function refreshCards() {
      var profile = computeProfile(cachedData);
      var scored = scoreDramas(cachedData, profile);
      if (statusEl) statusEl.textContent = profile.hasSignal ? t('prefActiveMsg') : t('prefIdleMsg');
      if (recGrid) renderPersonalCards(recGrid, scored, 4);
      setTimeout(function () { highlightForest(profile); }, 150);
    }

    fetch('/data/search_index.json')
      .then(function (r) { return r.json(); })
      .then(function (data) {
        cachedData = data;
        refreshAll();
      });
    document.addEventListener('kdrama:langchange', refreshAll);
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
