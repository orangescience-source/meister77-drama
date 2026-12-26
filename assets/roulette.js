// K-DRAMA FOREST "🎲 오늘 뭐 보지?" 3초 룰렛 (관심사·미시청작 우선 · 10개국어 대응)
(function () {
  var PREF_KEY = 'meister77-drama-prefs';
  var DRAWER_KEY = 'meister77-drama-drawer';

  function loadJson(k, fb) { try { return JSON.parse(localStorage.getItem(k) || '') || fb; } catch (e) { return fb; } }
  function t(k) { return window.KDramaI18n ? window.KDramaI18n.t(k) : k; }
  function pickTitle(titles) { return window.KDramaI18n ? window.KDramaI18n.pickTitle(titles) : (titles.ko || ''); }
  function getLang() { return window.KDramaI18n ? window.KDramaI18n.getLang() : 'ko'; }
  function esc(s) {
    return String(s || '').replace(/[&<>"']/g, function (m) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m];
    });
  }

  function initRoulette() {
    var btn = document.getElementById('btnSpinRoulette');
    var resultEl = document.getElementById('rouletteResult');
    if (!btn || !resultEl) return;

    var dramas = [];
    var currentPick = null;

    function renderPick(d, spinning) {
      if (!d) return;
      var title = pickTitle(d.titles);
      var sum = getLang() === 'ko' ? d.summary_ko : d.summary_en;
      var vid = d.youtube && d.youtube.primary ? d.youtube.primary.id : '';
      var thumb = vid ? 'https://i.ytimg.com/vi/' + vid + '/hqdefault.jpg' : '';
      resultEl.style.display = 'block';
      resultEl.innerHTML =
        '<div style="display:grid;grid-template-columns:minmax(180px,240px) 1fr;gap:16px;align-items:center">' +
        '  <div class="card-media" style="border-radius:14px">' +
        (thumb ? '<img src="' + thumb + '" alt="' + esc(title) + '">' : '') +
        '    <div class="card-badges"><span class="badge badge-starter">' + (spinning ? '🎲 ...' : '🎉 PICK!') + '</span><span class="badge">' + d.year + '</span></div>' +
        '  </div>' +
        '  <div>' +
        '    <h3 style="margin:0 0 6px;font-size:1.2rem;color:var(--forest)">' + esc(title) + '</h3>' +
        '    <p style="margin:0 0 12px;font-size:0.88rem;color:var(--muted)">' + esc(sum) + '</p>' +
        (spinning ? '' : '<a href="/drama/' + d.slug + '/" class="btn btn-primary btn-sm">' + esc(t('openDetail')) + '</a>') +
        '  </div>' +
        '</div>';
    }

    function pickCandidate() {
      var prefs = loadJson(PREF_KEY, { moods: [], genres: [] });
      var drawer = loadJson(DRAWER_KEY, { wish: [], watched: [] });
      var watched = new Set(drawer.watched || []);
      var pool = dramas.filter(function (d) { return !watched.has(d.slug); });
      if (!pool.length) pool = dramas.slice();

      var matched = pool.filter(function (d) {
        var mOk = !(prefs.moods && prefs.moods.length) || (d.moods || []).some(function (m) { return prefs.moods.indexOf(m) >= 0; });
        var gOk = !(prefs.genres && prefs.genres.length) || prefs.genres.indexOf(d.genres.primary) >= 0;
        return mOk && gOk;
      });
      var finalPool = matched.length ? matched : pool;
      return finalPool[Math.floor(Math.random() * finalPool.length)];
    }

    fetch('/data/search_index.json')
      .then(function (r) { return r.json(); })
      .then(function (data) { dramas = data.dramas || []; });

    btn.addEventListener('click', function () {
      if (!dramas.length) return;
      btn.disabled = true;
      var ticks = 0;
      var timer = setInterval(function () {
        ticks += 1;
        var rnd = dramas[Math.floor(Math.random() * dramas.length)];
        renderPick(rnd, true);
        if (ticks >= 7) {
          clearInterval(timer);
          currentPick = pickCandidate();
          renderPick(currentPick, false);
          btn.disabled = false;
        }
      }, 95);
    });

    document.addEventListener('kdrama:langchange', function () {
      if (currentPick) renderPick(currentPick, false);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initRoulette);
  else initRoulette();
})();
