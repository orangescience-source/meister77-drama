// K-Drama Archive v3.0: OTT 구독 관리 노트 · 개인 감상 기록노트 · 클린 감상평 커뮤니티 (10개국어 완전 대응)
(function () {
  var NOTES_KEY = 'meister77-drama-notes';
  var SUBS_KEY = 'meister77-drama-subs';
  var REVIEWS_KEY = 'meister77-drama-reviews';
  var DRAWER_KEY = 'meister77-drama-drawer';
  var LAST_POST_KEY = 'meister77-drama-lastpost';
  var CHECKLIST_KEY = 'meister77-drama-checklist';

  var OTT_CATALOG = [
    { id: 'netflix', name: 'Netflix', defaultPrice: 13500 },
    { id: 'tving', name: 'TVING', defaultPrice: 9500 },
    { id: 'disneyplus', name: 'Disney+', defaultPrice: 9900 },
    { id: 'wavve', name: 'Wavve', defaultPrice: 7900 },
    { id: 'coupangplay', name: 'Coupang Play', defaultPrice: 7890 },
    { id: 'appletv', name: 'Apple TV+', defaultPrice: 6500 },
    { id: 'viki', name: 'Rakuten Viki', defaultPrice: 8000 },
    { id: 'kocowa', name: 'KOCOWA+', defaultPrice: 9000 }
  ];

  var PRAISE_POINTS = [
    { id: 'directing', key: 'ptDirecting' },
    { id: 'acting', key: 'ptActing' },
    { id: 'script', key: 'ptScript' },
    { id: 'ost', key: 'ptOst' },
    { id: 'lingering', key: 'ptLingering' },
    { id: 'binge', key: 'ptBinge' }
  ];

  var BAD_PATTERNS = [
    /시발|씨발|ㅅㅂ|ㅆㅂ|병신|ㅂㅅ|개새끼|새끼|지랄|ㅈㄹ|미친놈|미친년|존나|ㅈㄴ|꺼져|죽어라|쓰레기같/i,
    /\bfuck\b|\bshit\b|\bbitch\b|\basshole\b|\bidiot\b|\bkill yourself\b/i,
    /https?:\/\/|www\.|bit\.ly|t\.me\/|카톡\s*아이디|텔레그램|도박|토토|무료\s*충전/i
  ];

  var RAND_KO = [['따뜻한', '설레는', '밤샘', '감성', '별빛', '제주'], ['도깨비', '시청자', '감귤', '고래', '무전기', '커피']];
  var RAND_EN = [['Warm', 'Cozy', 'Starry', 'Midnight', 'Mint', 'Coral'], ['Viewer', 'Goblin', 'Whale', 'Tangerine', 'Binger', 'Fan']];

  function t(k, v) { return window.KDramaI18n ? window.KDramaI18n.t(k, v) : k; }
  function pickTitle(titles) { return window.KDramaI18n ? window.KDramaI18n.pickTitle(titles) : (titles.ko || ''); }
  function getLang() { return window.KDramaI18n ? window.KDramaI18n.getLang() : 'ko'; }
  function loadJson(key, fb) { try { return JSON.parse(localStorage.getItem(key) || '') || fb; } catch (e) { return fb; } }
  function saveJson(key, val) { localStorage.setItem(key, JSON.stringify(val)); }
  function esc(str) {
    return String(str || '').replace(/[&<>"']/g, function (m) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m];
    });
  }

  function statusLabel(st) {
    var m = { wish: 'stWish', watching: 'stWatching', watched: 'stWatched', paused: 'stPaused' };
    return t(m[st] || 'stWish');
  }

  function checkCleanText(text) {
    var trimmed = (text || '').trim();
    if (trimmed.length < 10) return { ok: false, reason: t('cErrShort') };
    if (trimmed.length > 300) return { ok: false, reason: t('cErrLong') };
    for (var i = 0; i < BAD_PATTERNS.length; i++) {
      if (BAD_PATTERNS[i].test(trimmed)) return { ok: false, reason: t('cErrBad') };
    }
    return { ok: true };
  }

  function randomNick() {
    var pair = getLang() === 'ko' ? RAND_KO : RAND_EN;
    var a = pair[0][Math.floor(Math.random() * pair[0].length)];
    var n = pair[1][Math.floor(Math.random() * pair[1].length)];
    return a + '_' + n + '_' + Math.floor(100 + Math.random() * 900);
  }

  function buildMarkdownForNote(drama, note) {
    var tags = (drama.tropes || []).map(function (x) { return '#' + x; }).join(' ');
    var lines = [
      '---',
      'title: "' + drama.titles.ko + ' (' + drama.year + ')"',
      'title_en: "' + drama.titles.en + '"',
      'status: "' + statusLabel(note.status) + '"',
      'progress: "' + (note.ep || 0) + '/' + drama.episodes + '"',
      'rating: ' + (note.rating || 0),
      'favorite: ' + (note.fav ? 'true' : 'false'),
      'updated: "' + (note.updated || new Date().toISOString().slice(0, 10)) + '"',
      'url: "https://drama.meister77.com/drama/' + drama.slug + '/"',
      '---', '',
      '# ' + pickTitle(drama.titles) + ' (' + drama.year + ')',
      '- **Rating:** ' + (note.rating || 0) + '/5',
      '- **Progress:** ' + (note.ep || 0) + '/' + drama.episodes,
      '- **Tags:** ' + tags, '',
      '## Review',
      note.memo || '-', ''
    ];
    if (note.quote) lines.push('## Favorite Quote', '> ' + note.quote, '');
    if (drama.youtube && drama.youtube.primary) {
      lines.push('## Official YouTube', 'https://www.youtube.com/watch?v=' + drama.youtube.primary.id, '');
    }
    return lines.join('\n');
  }

  function downloadFile(filename, content, mime) {
    var blob = new Blob([content], { type: mime || 'text/plain;charset=utf-8' });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 300);
  }

  function initDetailJournal(dramaMap) {
    var host = document.getElementById('detailJournalHost');
    if (!host) return;
    var slug = host.getAttribute('data-slug');
    var drama = dramaMap[slug];
    if (!drama) return;

    var notes = loadJson(NOTES_KEY, {});
    var cur = notes[slug] || { status: 'wish', ep: 0, rating: 5, fav: false, memo: '', quote: '', updated: '' };

    var stEl = document.getElementById('noteStatus');
    var epEl = document.getElementById('noteEp');
    var rtEl = document.getElementById('noteRating');
    var favEl = document.getElementById('noteFav');
    var memoEl = document.getElementById('noteMemo');
    var quoteEl = document.getElementById('noteQuote');
    var msgEl = document.getElementById('noteSaveMsg');

    if (stEl) stEl.value = cur.status || 'wish';
    if (epEl) { epEl.max = drama.episodes; epEl.value = cur.ep || 0; }
    if (rtEl) rtEl.value = cur.rating || 5;
    if (favEl) favEl.checked = !!cur.fav;
    if (memoEl) memoEl.value = cur.memo || '';
    if (quoteEl) quoteEl.value = cur.quote || '';

    function saveNote() {
      var all = loadJson(NOTES_KEY, {});
      var updated = {
        status: stEl.value,
        ep: Math.max(0, Math.min(drama.episodes, parseInt(epEl.value || '0', 10) || 0)),
        rating: parseFloat(rtEl.value || '5'),
        fav: !!favEl.checked,
        memo: (memoEl.value || '').trim(),
        quote: (quoteEl.value || '').trim(),
        updated: new Date().toISOString().slice(0, 10)
      };
      all[slug] = updated;
      saveJson(NOTES_KEY, all);

      var drawer = loadJson(DRAWER_KEY, { wish: [], watched: [] });
      if (updated.status === 'wish' && drawer.wish.indexOf(slug) < 0) drawer.wish.push(slug);
      if (updated.status === 'watched' && drawer.watched.indexOf(slug) < 0) drawer.watched.push(slug);
      saveJson(DRAWER_KEY, drawer);

      if (msgEl) { msgEl.textContent = t('jSavedMsg', { date: updated.updated }); msgEl.style.color = '#1e7e56'; }
      return updated;
    }

    document.getElementById('btnSaveNote').addEventListener('click', saveNote);
    document.getElementById('btnCopyMd').addEventListener('click', function () {
      var n = saveNote();
      var md = buildMarkdownForNote(drama, n);
      navigator.clipboard.writeText(md).then(function () {
        if (msgEl) { msgEl.textContent = t('jCopiedMsg'); msgEl.style.color = '#2563eb'; }
      }).catch(function () { downloadFile(slug + '-note.md', md, 'text/markdown;charset=utf-8'); });
    });
    document.getElementById('btnDownloadMd').addEventListener('click', function () {
      downloadFile(slug + '-note.md', buildMarkdownForNote(drama, saveNote()), 'text/markdown;charset=utf-8');
    });
    document.getElementById('btnShareFromNote').addEventListener('click', function () {
      var n = saveNote();
      var revText = document.getElementById('revText');
      var revRate = document.getElementById('revRating');
      if (revText) revText.value = n.memo || '';
      if (revRate) revRate.value = Math.round(n.rating || 5);
      var sec = document.getElementById('communitySection');
      if (sec) sec.scrollIntoView({ behavior: 'smooth' });
    });

    // Clean Community
    var revListEl = document.getElementById('reviewList');
    var revForm = document.getElementById('reviewForm');
    var revNick = document.getElementById('revNick');
    var revMsg = document.getElementById('revMsg');
    var pointBox = document.getElementById('revPointChips');
    var selectedPoints = [];

    if (revNick && !revNick.value) revNick.value = randomNick();
    var randBtn = document.getElementById('btnRandNick');
    if (randBtn) randBtn.addEventListener('click', function () { revNick.value = randomNick(); });

    function renderPoints() {
      if (!pointBox) return;
      pointBox.innerHTML = PRAISE_POINTS.map(function (p) {
        var on = selectedPoints.indexOf(p.id) >= 0;
        return '<button type="button" class="chip ' + (on ? 'active' : '') + '" data-point="' + p.id + '">' + esc(t(p.key)) + '</button>';
      }).join('');
    }
    if (pointBox) {
      renderPoints();
      pointBox.addEventListener('click', function (e) {
        var b = e.target.closest('[data-point]');
        if (!b) return;
        var pid = b.getAttribute('data-point');
        var idx = selectedPoints.indexOf(pid);
        if (idx >= 0) selectedPoints.splice(idx, 1);
        else if (selectedPoints.length < 2) selectedPoints.push(pid);
        renderPoints();
      });
    }

    var API_BASE = window.KDRAMA_API_BASE || 'https://kdrama-forest-api.orangescience.workers.dev';
    var TURNSTILE_SITEKEY = '0x4AAAAAAHKViEsSegiPpy4r';
    var turnstileToken = '';
    var turnstileWidgetId = null;

    (function mountTurnstile() {
      var slot = document.getElementById('turnstileSlot');
      if (!slot || !TURNSTILE_SITEKEY) return;
      function renderWidget() {
        if (!window.turnstile || turnstileWidgetId !== null) return;
        slot.innerHTML = '';
        turnstileWidgetId = window.turnstile.render(slot, {
          sitekey: TURNSTILE_SITEKEY,
          theme: 'light',
          callback: function (tok) { turnstileToken = tok || ''; },
          'expired-callback': function () { turnstileToken = ''; },
          'error-callback': function () { turnstileToken = ''; }
        });
      }
      if (window.turnstile) { renderWidget(); return; }
      var existing = document.querySelector('script[data-kdrama-turnstile]');
      if (existing) { existing.addEventListener('load', renderWidget); return; }
      var sc = document.createElement('script');
      sc.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';
      sc.async = true;
      sc.defer = true;
      sc.setAttribute('data-kdrama-turnstile', '1');
      sc.onload = renderWidget;
      document.head.appendChild(sc);
    })();

    function drawReviewItems(list) {
      if (!list.length) {
        revListEl.innerHTML = '<p style="color:var(--muted);font-size:0.9rem">' + esc(t('cEmpty')) + '</p>';
        return;
      }
      revListEl.innerHTML = list.map(function (r) {
        var ptsArr = Array.isArray(r.points) ? r.points : (function () { try { return JSON.parse(r.points || '[]'); } catch (e) { return []; } })();
        var pts = ptsArr.map(function (pid) {
          var po = PRAISE_POINTS.find(function (x) { return x.id === pid; });
          return '<span class="mini-tag">' + esc(po ? t(po.key) : pid) + '</span>';
        }).join('');
        var txt = r.body || r.text || '';
        var dt = r.created_at || r.date || '';
        var bodyHtml = r.spoiler
          ? '<div class="spoiler-mask" onclick="this.classList.toggle(\'revealed\')"><span>' + esc(t('cSpoilerMask')) + '</span><span class="spoiler-val">' + esc(txt) + '</span></div>'
          : '<p style="margin:8px 0 0;color:var(--text)">' + esc(txt) + '</p>';
        return (
          '<article class="review-item">' +
          '  <div class="review-head">' +
          '    <div><strong>' + esc(r.nick) + '</strong> <span style="color:var(--gold)">' + '★'.repeat(r.rating) + '</span> <span class="badge">' + esc((r.lang || 'ko').toUpperCase()) + '</span></div>' +
          '    <div style="display:flex;gap:8px;align-items:center"><span style="color:var(--muted);font-size:0.78rem">' + esc(dt) + '</span>' +
          '      <button type="button" class="btn btn-ghost btn-sm" data-report-id="' + esc(r.id) + '">' + esc(t('cReport')) + '(' + (r.reports || 0) + ')</button>' +
          '    </div>' +
          '  </div>' +
          (pts ? '<div class="pill-row" style="margin-top:8px">' + pts + '</div>' : '') +
          bodyHtml +
          '</article>'
        );
      }).join('');
    }

    function renderReviews() {
      fetch(API_BASE + '/api/reviews?slug=' + encodeURIComponent(slug))
        .then(function (res) { if (!res.ok) throw new Error('HTTP ' + res.status); return res.json(); })
        .then(function (data) { drawReviewItems(data.items || []); })
        .catch(function () {
          var allRev = loadJson(REVIEWS_KEY, {});
          var list = (allRev[slug] || []).filter(function (r) { return (r.reports || 0) < 3; });
          drawReviewItems(list);
        });
    }

    if (revListEl) {
      revListEl.addEventListener('click', function (e) {
        var btn = e.target.closest('[data-report-id]');
        if (!btn) return;
        var rid = btn.getAttribute('data-report-id');
        fetch(API_BASE + '/api/report', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ id: rid })
        }).then(function () { renderReviews(); }).catch(function () {
          var allRev = loadJson(REVIEWS_KEY, {});
          var target = (allRev[slug] || []).find(function (x) { return x.id === rid; });
          if (target) { target.reports = (target.reports || 0) + 1; saveJson(REVIEWS_KEY, allRev); renderReviews(); }
        });
      });
    }

    if (revForm) {
      revForm.addEventListener('submit', function (e) {
        e.preventDefault();
        var hp = document.getElementById('revHp');
        if (hp && hp.value) return;
        var last = parseInt(localStorage.getItem(LAST_POST_KEY) || '0', 10);
        if (Date.now() - last < 5000) { revMsg.textContent = t('cErrFast'); revMsg.style.color = '#d97706'; return; }
        var nick = (revNick.value || '').trim().slice(0, 14) || randomNick();
        var text = (document.getElementById('revText').value || '').trim();
        var checkBody = checkCleanText(text);
        if (!checkBody.ok) { revMsg.textContent = '⚠️ ' + checkBody.reason; revMsg.style.color = '#e11d48'; return; }

        var payload = {
          slug: slug,
          nick: nick,
          rating: parseInt(document.getElementById('revRating').value || '5', 10),
          points: selectedPoints.slice(),
          spoiler: !!document.getElementById('revSpoiler').checked,
          text: text,
          lang: getLang(),
          turnstileToken: turnstileToken,
          hp: ''
        };
        fetch(API_BASE + '/api/reviews', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        })
          .then(function (res) { return res.json().then(function (d) { if (!res.ok) throw new Error(d.error || 'error'); return d; }); })
          .then(function () {
            localStorage.setItem(LAST_POST_KEY, String(Date.now()));
            document.getElementById('revText').value = '';
            document.getElementById('revSpoiler').checked = false;
            if (window.turnstile && turnstileWidgetId !== null) window.turnstile.reset(turnstileWidgetId);
            turnstileToken = '';
            revMsg.textContent = t('cOkMsg'); revMsg.style.color = '#1e7e56';
            renderReviews();
          })
          .catch(function (err) {
            if (err && err.message === 'abuse_blocked') {
              revMsg.textContent = '⚠️ ' + t('cErrBad'); revMsg.style.color = '#e11d48';
              return;
            }
            if (err && err.message === 'turnstile_failed') {
              revMsg.textContent = '⚠️ ' + t('cBotNote'); revMsg.style.color = '#e11d48';
              if (window.turnstile && turnstileWidgetId !== null) window.turnstile.reset(turnstileWidgetId);
              turnstileToken = '';
              return;
            }
            var allRev = loadJson(REVIEWS_KEY, {});
            var list = allRev[slug] || [];
            list.unshift({
              id: 'rev_' + Date.now(), nick: payload.nick, rating: payload.rating,
              points: payload.points, spoiler: payload.spoiler, text: payload.text,
              lang: payload.lang, date: new Date().toISOString().slice(0, 10), reports: 0
            });
            allRev[slug] = list;
            saveJson(REVIEWS_KEY, allRev);
            localStorage.setItem(LAST_POST_KEY, String(Date.now()));
            document.getElementById('revText').value = '';
            document.getElementById('revSpoiler').checked = false;
            revMsg.textContent = t('cOkMsg'); revMsg.style.color = '#1e7e56';
            renderReviews();
          });
      });
    }
    renderReviews();
    document.addEventListener('kdrama:langchange', function () { renderPoints(); renderReviews(); });
  }

  function initMyNoteHub(data) {
    var subHost = document.getElementById('ottSubManager');
    if (!subHost) return;
    var dramaMap = {};
    data.dramas.forEach(function (d) { dramaMap[d.slug] = d; });

    function renderSubs() {
      var subs = loadJson(SUBS_KEY, { active: ['netflix'], prices: {} });
      var drawer = loadJson(DRAWER_KEY, { wish: [], watched: [] });
      var notes = loadJson(NOTES_KEY, {});
      var wishSet = new Set(drawer.wish || []);
      Object.keys(notes).forEach(function (s) { if (notes[s].status === 'wish') wishSet.add(s); });
      var wishDramas = Array.from(wishSet).map(function (s) { return dramaMap[s]; }).filter(Boolean);

      var totalMonthly = 0;
      var gridHtml = OTT_CATALOG.map(function (o) {
        var on = (subs.active || []).indexOf(o.id) >= 0;
        var price = (subs.prices && subs.prices[o.id] != null) ? subs.prices[o.id] : o.defaultPrice;
        if (on) totalMonthly += Number(price) || 0;
        var matchCnt = wishDramas.filter(function (d) { return (d.global_ott || []).indexOf(o.id) >= 0 || (d.network || []).indexOf(o.id) >= 0; }).length;
        return (
          '<label class="sub-chip ' + (on ? 'active' : '') + '">' +
          '  <input type="checkbox" data-ott-toggle="' + o.id + '" ' + (on ? 'checked' : '') + '>' +
          '  <span><strong>' + o.name + '</strong> <small>(₩' + Number(price).toLocaleString() + ' · ♥' + matchCnt + ')</small></span>' +
          '</label>'
        );
      }).join('');

      var bestNext = null;
      var bestCnt = 0;
      OTT_CATALOG.forEach(function (o) {
        if ((subs.active || []).indexOf(o.id) >= 0) return;
        var c = wishDramas.filter(function (d) { return (d.global_ott || []).indexOf(o.id) >= 0 || (d.network || []).indexOf(o.id) >= 0; }).length;
        if (c > bestCnt) { bestCnt = c; bestNext = o; }
      });

      var insight = bestNext
        ? t('subSwitchRec', { n: bestCnt, ott: bestNext.name })
        : (wishDramas.length ? t('subAllCovered') : t('subNeedWish'));

      subHost.innerHTML =
        '<div class="sub-grid">' + gridHtml + '</div>' +
        '<div class="sub-summary">' +
        '  <div>' + esc(t('subMonthly')) + ' <strong style="color:var(--accent)">₩' + totalMonthly.toLocaleString() + '</strong></div>' +
        '  <div>' + esc(insight) + '</div>' +
        '</div>';
    }

    subHost.addEventListener('change', function (e) {
      var cb = e.target.closest('[data-ott-toggle]');
      if (!cb) return;
      var oid = cb.getAttribute('data-ott-toggle');
      var subs = loadJson(SUBS_KEY, { active: ['netflix'], prices: {} });
      subs.active = subs.active || [];
      var idx = subs.active.indexOf(oid);
      if (cb.checked && idx < 0) subs.active.push(oid);
      if (!cb.checked && idx >= 0) subs.active.splice(idx, 1);
      saveJson(SUBS_KEY, subs);
      renderSubs();
    });

    function renderNotesList() {
      var listHost = document.getElementById('myNotesList');
      if (!listHost) return;
      var notes = loadJson(NOTES_KEY, {});
      var slugs = Object.keys(notes);
      if (!slugs.length) {
        listHost.innerHTML = '<p style="color:var(--muted)">' + esc(t('emptyNotes')) + '</p>';
        return;
      }
      listHost.innerHTML = slugs.map(function (s) {
        var d = dramaMap[s];
        var n = notes[s];
        if (!d) return '';
        return (
          '<article class="block-card" style="margin:0">' +
          '  <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">' +
          '    <a href="/drama/' + s + '/"><strong>' + (n.fav ? '★ ' : '') + esc(pickTitle(d.titles)) + ' (' + d.year + ')</strong></a>' +
          '    <span class="badge">' + esc(statusLabel(n.status)) + ' · ' + (n.ep || 0) + '/' + d.episodes + ' · ★' + (n.rating || 0) + '</span>' +
          '  </div>' +
          '  <p style="margin:8px 0 6px;color:var(--text);font-size:0.92rem">' + esc(n.memo || '-') + '</p>' +
          (n.quote ? '<div style="font-size:0.84rem;color:var(--accent)">“' + esc(n.quote) + '”</div>' : '') +
          '</article>'
        );
      }).join('');
    }

    var btnAllMd = document.getElementById('btnExportAllMd');
    if (btnAllMd) btnAllMd.addEventListener('click', function () {
      var notes = loadJson(NOTES_KEY, {});
      var mdAll = Object.keys(notes).map(function (s) { return dramaMap[s] ? buildMarkdownForNote(dramaMap[s], notes[s]) : ''; }).filter(Boolean).join('\n---\n\n');
      if (!mdAll) return;
      downloadFile('my-kdrama-notes.md', mdAll, 'text/markdown;charset=utf-8');
    });
    var btnBackup = document.getElementById('btnExportJson');
    if (btnBackup) btnBackup.addEventListener('click', function () {
      downloadFile('kdrama-archive-backup.json', JSON.stringify({ version: '4.1', exportedAt: new Date().toISOString(), drawer: loadJson(DRAWER_KEY, {}), subs: loadJson(SUBS_KEY, {}), notes: loadJson(NOTES_KEY, {}) }, null, 2), 'application/json;charset=utf-8');
    });
    var restoreInput = document.getElementById('inputRestoreJson');
    if (restoreInput) restoreInput.addEventListener('change', function () {
      var f = restoreInput.files && restoreInput.files[0];
      if (!f) return;
      var reader = new FileReader();
      reader.onload = function () {
        try {
          var obj = JSON.parse(String(reader.result || '{}'));
          if (obj.drawer) saveJson(DRAWER_KEY, obj.drawer);
          if (obj.subs) saveJson(SUBS_KEY, obj.subs);
          if (obj.notes) saveJson(NOTES_KEY, obj.notes);
          location.reload();
        } catch (err) {}
      };
      reader.readAsText(f);
    });
    var btnPrint = document.getElementById('btnPrintDiary');
    if (btnPrint) btnPrint.addEventListener('click', function () { window.print(); });

    // 노션(Notion) 데이터베이스 바로 가져오기용 CSV (UTF-8 BOM)
    var btnNotionCsv = document.getElementById('btnExportNotionCsv');
    if (btnNotionCsv) {
      btnNotionCsv.addEventListener('click', function () {
        var notes = loadJson(NOTES_KEY, {});
        var drawer = loadJson(DRAWER_KEY, { wish: [], watched: [] });
        var slugs = Array.from(new Set(Object.keys(notes).concat(drawer.wish || []).concat(drawer.watched || [])));
        if (!slugs.length) return;
        function csvCell(v) { return '"' + String(v == null ? '' : v).replace(/"/g, '""') + '"'; }
        var rows = [['Title (KO)', 'Title (EN)', 'Year', 'Status', 'Episodes', 'Rating', 'Favorite', 'Review', 'Quote', 'YouTube URL', 'Detail URL'].map(csvCell).join(',')];
        slugs.forEach(function (s) {
          var d = dramaMap[s];
          if (!d) return;
          var n = notes[s] || { status: (drawer.watched || []).indexOf(s) >= 0 ? 'watched' : 'wish', ep: 0, rating: '', fav: false, memo: '', quote: '' };
          var yt = d.youtube && d.youtube.primary ? 'https://www.youtube.com/watch?v=' + d.youtube.primary.id : '';
          rows.push([
            d.titles.ko, d.titles.en, d.year, statusLabel(n.status), (n.ep || 0) + '/' + d.episodes,
            n.rating || '', n.fav ? '★' : '', n.memo || '', n.quote || '', yt, 'https://drama.meister77.com/drama/' + d.slug + '/'
          ].map(csvCell).join(','));
        });
        downloadFile('kdrama-forest-notion.csv', '\uFEFF' + rows.join('\n'), 'text/csv;charset=utf-8');
      });
    }

    // 5대 K-드라마 정복 미션 & 레벨 배지
    function renderMissions() {
      var host = document.getElementById('missionBoard');
      if (!host) return;
      var drawer = loadJson(DRAWER_KEY, { wish: [], watched: [] });
      var notes = loadJson(NOTES_KEY, {});
      var checks = loadJson(CHECKLIST_KEY, []);
      var watched = drawer.watched || [];
      var noteList = Object.keys(notes).filter(function (s) { return (notes[s].memo || '').trim().length > 0; });
      var eras = new Set(watched.map(function (s) { return dramaMap[s] ? dramaMap[s].era : null; }).filter(Boolean));
      var awardWatched = watched.filter(function (s) { return dramaMap[s] && (dramaMap[s].awards || []).length > 0; });
      var doneChecks = checks.filter(function (c) { return c.done; });

      var missions = [
        { key: 'm1', cur: Math.min(1, watched.length), goal: 1 },
        { key: 'm2', cur: Math.min(3, eras.size), goal: 3 },
        { key: 'm3', cur: Math.min(3, noteList.length), goal: 3 },
        { key: 'm4', cur: Math.min(3, awardWatched.length), goal: 3 },
        { key: 'm5', cur: Math.min(1, doneChecks.length), goal: 1 }
      ];
      var cleared = missions.filter(function (m) { return m.cur >= m.goal; }).length;
      var badgeLbl = cleared >= 5 ? '👑 K-DRAMA MASTER' : (cleared >= 3 ? '🌳 FOREST KEEPER' : (cleared >= 1 ? '🌿 EXPLORER' : '🌱 SPROUT'));

      host.innerHTML =
        '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:12px">' +
        '  <span class="badge badge-starter" style="font-size:0.86rem;padding:6px 14px">' + badgeLbl + ' (' + cleared + '/5)</span>' +
        '  <div style="flex:1;min-width:160px;height:10px;border-radius:999px;background:var(--cream);overflow:hidden;border:1px solid var(--border)"><div style="height:100%;width:' + Math.round((cleared / 5) * 100) + '%;background:linear-gradient(90deg,var(--kiwi),var(--carrot))"></div></div>' +
        '</div>' +
        '<div class="meta-kv">' +
        missions.map(function (m) {
          var ok = m.cur >= m.goal;
          return '<div class="meta-box" style="' + (ok ? 'background:var(--surface-kiwi);border-color:var(--kiwi)' : '') + '"><span class="v">' + (ok ? '✅ ' : '🎯 ') + esc(t(m.key)) + '</span><span class="k">' + m.cur + ' / ' + m.goal + '</span></div>';
        }).join('') +
        '</div>';
    }

    // 나만의 커스텀 드라마 체크리스트
    function renderChecklist() {
      var host = document.getElementById('customChecklist');
      if (!host) return;
      var items = loadJson(CHECKLIST_KEY, []);
      if (!items.length) {
        host.innerHTML = '<p style="margin:8px 0 0;color:var(--muted);font-size:0.88rem">' + esc(t('chkEmpty')) + '</p>';
        return;
      }
      host.innerHTML = items.map(function (it) {
        return (
          '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;padding:8px 12px;border-radius:12px;background:var(--cream);margin-top:8px">' +
          '  <label style="display:flex;align-items:center;gap:8px;cursor:pointer;flex:1"><input type="checkbox" data-chk-toggle="' + it.id + '" ' + (it.done ? 'checked' : '') + '><span style="' + (it.done ? 'text-decoration:line-through;opacity:0.6' : 'font-weight:700') + '">' + esc(it.text) + '</span></label>' +
          '  <button type="button" class="btn btn-ghost btn-sm" data-chk-del="' + it.id + '">×</button>' +
          '</div>'
        );
      }).join('');
    }

    var chkForm = document.getElementById('checklistForm');
    if (chkForm) {
      chkForm.addEventListener('submit', function (e) {
        e.preventDefault();
        var inp = document.getElementById('chkInput');
        var val = (inp.value || '').trim();
        if (!val) return;
        var items = loadJson(CHECKLIST_KEY, []);
        items.unshift({ id: 'c_' + Date.now(), text: val, done: false });
        saveJson(CHECKLIST_KEY, items);
        inp.value = '';
        renderChecklist();
        renderMissions();
      });
    }
    var chkHost = document.getElementById('customChecklist');
    if (chkHost) {
      chkHost.addEventListener('click', function (e) {
        var del = e.target.closest('[data-chk-del]');
        if (del) {
          var id = del.getAttribute('data-chk-del');
          saveJson(CHECKLIST_KEY, loadJson(CHECKLIST_KEY, []).filter(function (x) { return x.id !== id; }));
          renderChecklist();
          renderMissions();
        }
      });
      chkHost.addEventListener('change', function (e) {
        var cb = e.target.closest('[data-chk-toggle]');
        if (!cb) return;
        var id = cb.getAttribute('data-chk-toggle');
        var items = loadJson(CHECKLIST_KEY, []);
        var tItem = items.find(function (x) { return x.id === id; });
        if (tItem) { tItem.done = cb.checked; saveJson(CHECKLIST_KEY, items); renderChecklist(); renderMissions(); }
      });
    }

    renderSubs();
    renderNotesList();
    renderMissions();
    renderChecklist();
    document.addEventListener('kdrama:langchange', function () { renderSubs(); renderNotesList(); renderMissions(); renderChecklist(); });
  }

  function boot() {
    if (!document.getElementById('detailJournalHost') && !document.getElementById('ottSubManager')) return;
    fetch('/data/search_index.json').then(function (r) { return r.json(); }).then(function (data) {
      var map = {};
      data.dramas.forEach(function (d) { map[d.slug] = d; });
      initDetailJournal(map);
      initMyNoteHub(data);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
