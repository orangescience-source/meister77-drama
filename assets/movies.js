// K-DRAMA FOREST · 한국 영화(K-FILM) 정밀 20편 필터 & Wikidata 전수 영화 아카이브
(function () {
  function esc(s) {
    return String(s || '').replace(/[&<>"']/g, function (m) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m];
    });
  }
  function t(k, v) { return window.KDramaI18n ? window.KDramaI18n.t(k, v) : k; }
  function tax(g, id, fb) { return window.KDramaI18n ? window.KDramaI18n.tax(g, id, fb) : (fb || id); }
  function pickTitle(titles) { return window.KDramaI18n ? window.KDramaI18n.pickTitle(titles) : (titles.ko || ''); }
  function getLang() { return window.KDramaI18n ? window.KDramaI18n.getLang() : 'ko'; }

  function initMoviesPage() {
    var grid = document.getElementById('moviesGrid');
    if (!grid) return;

    var qEl = document.getElementById('movQuery');
    var eraEl = document.getElementById('movEra');
    var genreEl = document.getElementById('movGenre');
    var moodEl = document.getElementById('movMood');
    var milEl = document.getElementById('movMillion');
    var awdEl = document.getElementById('movAward');
    var newEl = document.getElementById('movNew');
    var cntEl = document.getElementById('movCount');

    var archGrid = document.getElementById('movArchiveGrid');
    var archQ = document.getElementById('movArchQuery');
    var archCnt = document.getElementById('movArchCount');
    var archMore = document.getElementById('movArchMore');

    var curated = [];
    var archItems = [];
    var archFiltered = [];
    var archShown = 24;

    function fillSelects() {
      var eras = ['2020s', '2010s', '2000s', '1990s', 'classic'];
      var genres = ['thriller', 'human', 'revenge_action', 'romance', 'comedy', 'horror', 'sageuk', 'fantasy'];
      var moods = ['edge_of_seat', 'deep_resonance', 'tearjerker', 'cider_thrill', 'dark_intense', 'laugh_out_loud', 'warm_healing', 'heart_flutter'];
      if (eraEl) eraEl.innerHTML = '<option value="">' + esc(t('optAll')) + '</option>' + eras.map(function (k) { return '<option value="' + k + '">' + esc(tax('ERAS', k)) + '</option>'; }).join('');
      if (genreEl) genreEl.innerHTML = '<option value="">' + esc(t('optAll')) + '</option>' + genres.map(function (k) { return '<option value="' + k + '">' + esc(tax('GENRES', k)) + '</option>'; }).join('');
      if (moodEl) moodEl.innerHTML = '<option value="">' + esc(t('optAll')) + '</option>' + moods.map(function (k) { return '<option value="' + k + '">' + esc(tax('MOODS', k)) + '</option>'; }).join('');
    }

    function renderCurated() {
      var q = (qEl && qEl.value || '').trim().toLowerCase();
      var era = eraEl ? eraEl.value : '';
      var gen = genreEl ? genreEl.value : '';
      var mood = moodEl ? moodEl.value : '';
      var onlyMil = milEl && milEl.checked;
      var onlyAwd = awdEl && awdEl.checked;
      var onlyNew = newEl && newEl.checked;

      var list = curated.filter(function (m) {
        if (era && m.era !== era) return false;
        if (gen && (m.genres || []).indexOf(gen) < 0) return false;
        if (mood && (m.moods || []).indexOf(mood) < 0) return false;
        if (onlyMil && !m.million_club) return false;
        if (onlyAwd && !m.festival_award) return false;
        if (onlyNew && Number(m.year) < 2025) return false;
        if (q) {
          var hay = [
            m.titles.ko, m.titles.en, m.titles.ja, m.titles.zh,
            (m.directors || []).join(' '), (m.cast || []).join(' '), (m.studios || []).join(' '),
            m.summary_ko, m.summary_en
          ].join(' ').toLowerCase();
          if (hay.indexOf(q) < 0) return false;
        }
        return true;
      });

      if (cntEl) cntEl.textContent = list.length + ' ' + t('resultCount');
      var lang = getLang();
      grid.innerHTML = list.map(function (m) {
        var vid = m.youtube && m.youtube.primary ? m.youtube.primary.id : '';
        var thumb = vid ? ('https://i.ytimg.com/vi/' + vid + '/hqdefault.jpg') : '';
        var title = pickTitle(m.titles);
        var summary = lang === 'ko' ? m.summary_ko : (m.summary_en || m.summary_ko);
        var tags = (m.genres || []).slice(0, 3).map(function (g) {
          return '<span class="mini-tag">#' + esc(tax('GENRES', g)) + '</span>';
        }).join('');
        return (
          '<article class="drama-card">' +
          '  <a href="/movie/' + m.slug + '/" class="card-media">' +
          (thumb ? '<img src="' + thumb + '" alt="' + esc(title) + '" loading="lazy">' : '') +
          '    <div class="card-badges">' +
          '      <span class="badge">' + m.year + '</span>' +
          (Number(m.year) >= 2025 ? '<span class="badge badge-new">' + esc(t('badgeNew')) + '</span>' : '') +
          (m.million_club ? '<span class="badge badge-starter">10M+</span>' : '') +
          (m.festival_award ? '<span class="badge">🏆</span>' : '') +
          '    </div>' +
          '    <span class="card-play-tag">' + esc(t('playTrailer')) + '</span>' +
          '  </a>' +
          '  <div class="card-body">' +
          '    <a href="/movie/' + m.slug + '/"><h3 class="card-title">' + esc(title) + '</h3></a>' +
          '    <div class="card-sub">' + esc((m.directors || []).join(', ')) + ' · ' + m.runtime_min + 'm · ' + m.admissions_m + 'M</div>' +
          '    <p style="margin:6px 0 8px;font-size:0.83rem;color:var(--muted);line-height:1.45">' + esc(summary.slice(0, 95)) + (summary.length > 95 ? '…' : '') + '</p>' +
          '    <div class="card-tags">' + tags + '</div>' +
          '  </div>' +
          '</article>'
        );
      }).join('');
    }

    function renderArchive() {
      if (!archGrid) return;
      var q = (archQ && archQ.value || '').trim().toLowerCase();
      archFiltered = archItems.filter(function (it) {
        if (!q) return true;
        var hay = [it.titles.ko, it.titles.en, it.titles.ja, it.titles.zh, it.year || '', it.desc_ko || '', it.desc_en || ''].join(' ').toLowerCase();
        return hay.indexOf(q) >= 0;
      });
      if (archCnt) archCnt.textContent = t('archCount', { n: archFiltered.length, total: archItems.length });
      var slice = archFiltered.slice(0, archShown);
      var lang = getLang();
      archGrid.innerHTML = slice.map(function (it) {
        var title = pickTitle(it.titles);
        var sub = lang === 'ko' ? it.titles.en : it.titles.ko;
        var desc = lang === 'ko' ? it.desc_ko : (it.desc_en || it.desc_ko);
        var wiki = (lang === 'ko' && it.ko_wiki) ? it.ko_wiki : (it.en_wiki || it.ko_wiki);
        var ytUrl = 'https://www.youtube.com/results?search_query=' + encodeURIComponent(it.titles.ko + ' 영화 예고편');
        return (
          '<article class="block-card" style="margin:0;display:flex;flex-direction:column;gap:8px">' +
          '  <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">' +
          '    <span class="badge">' + (it.year || esc(t('archYearUnknown'))) + '</span>' +
          '    <span style="font-size:0.75rem;color:var(--muted)">' + esc(t('archLangs', { n: it.sitelinks })) + '</span>' +
          '  </div>' +
          '  <h3 style="margin:0;font-size:1.02rem">' +
          (it.curated_slug ? '<a href="/movie/' + it.curated_slug + '/" style="color:var(--accent)">' + esc(title) + '</a>' : esc(title)) +
          '  </h3>' +
          '  <div style="font-size:0.8rem;color:var(--muted)">' + esc(sub) + '</div>' +
          (desc ? '<p style="margin:0;font-size:0.82rem;color:var(--text)">' + esc(desc) + '</p>' : '') +
          '  <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:auto">' +
          (it.curated_slug ? '<a class="btn btn-primary btn-sm" href="/movie/' + it.curated_slug + '/">' + esc(t('archBtnDetail')) + '</a>' : '') +
          '    <a class="btn btn-ghost btn-sm" href="' + ytUrl + '" target="_blank" rel="noopener noreferrer">' + esc(t('archBtnYt')) + '</a>' +
          (wiki ? '<a class="btn btn-ghost btn-sm" href="' + esc(wiki) + '" target="_blank" rel="noopener noreferrer">' + esc(t('archBtnWiki')) + '</a>' : '') +
          '  </div>' +
          '</article>'
        );
      }).join('');
      if (archMore) {
        archMore.style.display = archShown < archFiltered.length ? 'inline-flex' : 'none';
        archMore.textContent = t('archLoadMore', { shown: Math.min(archShown, archFiltered.length), total: archFiltered.length });
      }
    }

    fillSelects();
    var sp = new URLSearchParams(window.location.search);
    if (newEl && sp.get('new') === '1') newEl.checked = true;
    [qEl, eraEl, genreEl, moodEl, milEl, awdEl, newEl].forEach(function (el) {
      if (el) el.addEventListener(el.tagName === 'INPUT' && el.type === 'text' ? 'input' : 'change', renderCurated);
    });
    if (archQ) archQ.addEventListener('input', function () { archShown = 24; renderArchive(); });
    if (archMore) archMore.addEventListener('click', function () { archShown += 24; renderArchive(); });

    fetch('/data/movies.json').then(function (r) { return r.json(); }).then(function (d) {
      curated = Array.isArray(d) ? d : [];
      renderCurated();
    });
    fetch('/data/movies_archive.json').then(function (r) { return r.json(); }).then(function (d) {
      archItems = (d && d.items) ? d.items : [];
      renderArchive();
    }).catch(function () {});

    document.addEventListener('kdrama:langchange', function () { fillSelects(); renderCurated(); renderArchive(); });
  }

  document.addEventListener('DOMContentLoaded', initMoviesPage);
})();
