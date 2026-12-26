// K-DRAMA FOREST 작가 · 감독 · 제작사 · 배우별 모아보기 허브 (/creators/)
(function () {
  function esc(s) {
    return String(s || '').replace(/[&<>"']/g, function (m) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m];
    });
  }
  function t(k, v) { return window.KDramaI18n ? window.KDramaI18n.t(k, v) : k; }
  function pickTitle(titles) { return window.KDramaI18n ? window.KDramaI18n.pickTitle(titles) : (titles.ko || ''); }

  function initCreators() {
    var listEl = document.getElementById('creatorsIndex');
    var detailEl = document.getElementById('creatorDetail');
    if (!listEl || !detailEl) return;

    var qEl = document.getElementById('creatorSearch');
    var roleBtns = document.querySelectorAll('[data-role-tab]');
    var params = new URLSearchParams(location.search);
    var activeRole = params.get('role') || 'all';
    var selectedName = params.get('name') || '';

    var indexData = [];
    var dramaList = [];
    var aliasMap = {};

    function buildIndex(dramas) {
      var map = {};
      function add(role, name, d) {
        if (!name) return;
        var key = role + '::' + name;
        if (!map[key]) map[key] = { role: role, name: name, dramas: [] };
        if (!map[key].dramas.some(function (x) { return x.slug === d.slug; })) {
          map[key].dramas.push(d);
        }
      }
      dramas.forEach(function (d) {
        (d.creators.writers || []).forEach(function (w) { add('writer', w, d); });
        (d.creators.directors || []).forEach(function (dir) { add('director', dir, d); });
        (d.creators.studios || []).forEach(function (st) { add('studio', st, d); });
        (d.creators.cast || []).forEach(function (c) { add('cast', c, d); });
      });
      return Object.values(map).sort(function (a, b) {
        return b.dramas.length - a.dramas.length || a.name.localeCompare(b.name);
      });
    }

    function roleLabel(role) {
      var m = { writer: 'lblWriter', director: 'lblDirector', studio: 'lblStudio', cast: 'lblCast' };
      return t(m[role] || 'optAll');
    }

    function renderSelected() {
      if (!selectedName) {
        detailEl.style.display = 'none';
        return;
      }
      var matched = dramaList.filter(function (d) {
        var c = d.creators || {};
        return (c.writers || []).indexOf(selectedName) >= 0 ||
               (c.directors || []).indexOf(selectedName) >= 0 ||
               (c.studios || []).indexOf(selectedName) >= 0 ||
               (c.cast || []).indexOf(selectedName) >= 0;
      });
      detailEl.style.display = 'block';
      var cards = matched.map(function (d) {
        var vid = d.youtube && d.youtube.primary ? d.youtube.primary.id : '';
        var thumb = vid ? 'https://i.ytimg.com/vi/' + vid + '/hqdefault.jpg' : '';
        var awCnt = (d.awards || []).length;
        return (
          '<article class="drama-card">' +
          '  <a href="/drama/' + d.slug + '/" class="card-media">' +
          (thumb ? '<img src="' + thumb + '" alt="' + esc(pickTitle(d.titles)) + '" loading="lazy">' : '') +
          '    <div class="card-badges"><span class="badge">' + d.year + '</span>' + (awCnt ? '<span class="badge badge-starter">🏆 ' + awCnt + '</span>' : '') + '</div>' +
          '    <span class="card-play-tag">' + esc(t('playTrailer')) + '</span>' +
          '  </a>' +
          '  <div class="card-body">' +
          '    <a href="/drama/' + d.slug + '/"><h3 class="card-title">' + esc(pickTitle(d.titles)) + '</h3></a>' +
          '    <div class="card-sub">' + esc(d.titles.en) + ' · ' + d.episodes + ' ' + esc(t('episodesUnit')) + '</div>' +
          '  </div>' +
          '</article>'
        );
      }).join('');

      detailEl.innerHTML =
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:14px">' +
        '  <h2 style="margin:0">🎬 ' + esc(selectedName) + ' (' + matched.length + ' ' + esc(t('resultCount')) + ')</h2>' +
        '  <button type="button" id="btnCloseCreator" class="btn btn-ghost btn-sm">' + esc(t('resetFilters')) + '</button>' +
        '</div>' +
        '<div class="card-grid">' + cards + '</div>';

      document.getElementById('btnCloseCreator').onclick = function () {
        selectedName = '';
        history.replaceState(null, '', '/creators/');
        renderSelected();
      };
    }

    function renderGrid() {
      var q = (qEl ? qEl.value : '').trim().toLowerCase();
      var list = indexData.filter(function (it) {
        if (activeRole !== 'all' && it.role !== activeRole) return false;
        if (q) {
          var aliases = (aliasMap[it.name] || []).join(' ').toLowerCase();
          if (it.name.toLowerCase().indexOf(q) < 0 && aliases.indexOf(q) < 0) return false;
        }
        return true;
      });
      listEl.innerHTML = list.map(function (it) {
        var on = it.name === selectedName;
        return (
          '<button type="button" class="chip ' + (on ? 'active' : '') + '" data-pick-creator="' + esc(it.name) + '" style="padding:9px 14px">' +
          '  <span style="opacity:0.75;font-size:0.76rem">[' + esc(roleLabel(it.role)) + ']</span> ' +
          '  <strong>' + esc(it.name) + '</strong>' +
          '  <span class="badge">' + it.dramas.length + '</span>' +
          '</button>'
        );
      }).join('');
    }

    roleBtns.forEach(function (b) {
      b.classList.toggle('is-active', b.getAttribute('data-role-tab') === activeRole);
      b.addEventListener('click', function () {
        activeRole = b.getAttribute('data-role-tab');
        roleBtns.forEach(function (x) { x.classList.toggle('is-active', x === b); });
        renderGrid();
      });
    });

    if (qEl) qEl.addEventListener('input', renderGrid);
    listEl.addEventListener('click', function (e) {
      var btn = e.target.closest('[data-pick-creator]');
      if (!btn) return;
      selectedName = btn.getAttribute('data-pick-creator');
      history.replaceState(null, '', '/creators/?name=' + encodeURIComponent(selectedName));
      renderGrid();
      renderSelected();
      detailEl.scrollIntoView({ behavior: 'smooth' });
    });

    fetch('/data/search_index.json')
      .then(function (r) { return r.json(); })
      .then(function (data) {
        dramaList = data.dramas || [];
        aliasMap = (data.actor_aliases && data.actor_aliases.aliases) || {};
        indexData = buildIndex(dramaList);
        renderGrid();
        renderSelected();
      });
    document.addEventListener('kdrama:langchange', function () { renderGrid(); renderSelected(); });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initCreators);
  else initCreators();
})();
