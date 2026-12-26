// K-Drama Archive 10개국어 전환 엔진 (i18n-dict.js 기반 + 템플릿 치환 + 아랍어 RTL)
(function () {
  var KEY = 'meister77-lang';
  var VALID = /^(ko|en|ja|es|ar|de|pt|id|hi|zh)$/;
  var LANGS = [
    { code: 'ko', label: '🇰🇷 한국어' },
    { code: 'en', label: '🇺🇸 English' },
    { code: 'ja', label: '🇯🇵 日本語' },
    { code: 'es', label: '🇪🇸 Español' },
    { code: 'ar', label: '🇸🇦 العربية' },
    { code: 'de', label: '🇩🇪 Deutsch' },
    { code: 'pt', label: '🇧🇷 Português' },
    { code: 'id', label: '🇮🇩 Bahasa Indonesia' },
    { code: 'hi', label: '🇮🇳 हिन्दी' },
    { code: 'zh', label: '🇨🇳 中文' }
  ];

  function detectLang() {
    var qs = new URLSearchParams(location.search).get('lang');
    if (qs && VALID.test(qs)) { localStorage.setItem(KEY, qs); return qs; }
    var saved = localStorage.getItem(KEY);
    if (saved && VALID.test(saved)) return saved;
    var nav = (navigator.language || 'ko').slice(0, 2).toLowerCase();
    return VALID.test(nav) ? nav : 'ko';
  }

  var currentLang = detectLang();

  function getDict() {
    return window.KDRAMA_DICT || { UI: {}, ERAS: {}, GENRES: {}, MOODS: {}, COUNTRIES: {} };
  }

  function t(key, vars) {
    var ui = getDict().UI || {};
    var langMap = ui[currentLang] || ui.ko || {};
    var val = langMap[key] || (ui.en && ui.en[key]) || (ui.ko && ui.ko[key]) || key;
    if (vars) {
      Object.keys(vars).forEach(function (k) {
        val = val.replace(new RegExp('\\{' + k + '\\}', 'g'), String(vars[k]));
      });
    }
    return val;
  }

  function tax(group, id, fallback) {
    var g = getDict()[group] || {};
    var item = g[id];
    if (!item) return fallback || id;
    return item[currentLang] || item.en || item.ko || fallback || id;
  }

  function pickTitle(titles) {
    if (!titles) return '';
    if (titles[currentLang]) return titles[currentLang];
    if (currentLang === 'ko') return titles.ko;
    return titles.en || titles.ko;
  }

  function applyLang(lang) {
    if (!VALID.test(lang)) lang = 'ko';
    currentLang = lang;
    localStorage.setItem(KEY, lang);
    document.documentElement.lang = lang;
    document.documentElement.dir = (lang === 'ar') ? 'rtl' : 'ltr';

    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      var k = el.getAttribute('data-i18n');
      var val = t(k);
      if (el.getAttribute('data-i18n-html') === '1') el.innerHTML = val;
      else el.textContent = val;
    });
    document.querySelectorAll('[data-i18n-placeholder]').forEach(function (el) {
      el.placeholder = t(el.getAttribute('data-i18n-placeholder'));
    });
    document.querySelectorAll('[data-ko][data-en]').forEach(function (el) {
      el.textContent = (lang === 'ko') ? el.getAttribute('data-ko') : (el.getAttribute('data-' + lang) || el.getAttribute('data-en'));
    });

    var sel = document.getElementById('langSelect');
    if (sel && sel.value !== lang) sel.value = lang;
    document.dispatchEvent(new CustomEvent('kdrama:langchange', { detail: { lang: lang } }));
  }

  function initSwitcher() {
    var sel = document.getElementById('langSelect');
    if (sel) {
      sel.innerHTML = LANGS.map(function (l) {
        return '<option value="' + l.code + '">' + l.label + '</option>';
      }).join('');
      sel.value = currentLang;
      sel.addEventListener('change', function () { applyLang(sel.value); });
    }
    applyLang(currentLang);
  }

  window.KDramaI18n = {
    getLang: function () { return currentLang; },
    setLang: applyLang,
    t: t,
    tax: tax,
    pickTitle: pickTitle,
    LANGS: LANGS
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initSwitcher);
  } else {
    initSwitcher();
  }
})();
