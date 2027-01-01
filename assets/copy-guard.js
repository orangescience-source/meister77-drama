/* K-DRAMA FOREST 무단 복제·미러링·임베드·드래그 복사 방지 가드 (assets/copy-guard.js) */
(function () {
  'use strict';

  var HOST = (location.hostname || '').toLowerCase();
  var ALLOWED =
    HOST === 'drama.meister77.com' ||
    HOST === 'localhost' ||
    HOST === '127.0.0.1' ||
    /\.pages\.dev$/.test(HOST) ||
    location.protocol === 'file:';

  if (!ALLOWED) {
    location.replace('https://drama.meister77.com' + location.pathname);
    return;
  }

  if (window.top !== window.self) {
    try {
      if ((window.top.location.hostname || '').toLowerCase() !== HOST) {
        window.top.location.href = 'https://drama.meister77.com' + location.pathname;
      }
    } catch (e) {
      document.documentElement.innerHTML = '';
      return;
    }
  }

  function isAllowedTarget(el) {
    if (!el || !el.closest) return false;
    return Boolean(el.closest('input, textarea, select, [contenteditable="true"], .prompt-box, .allow-copy, pre, code'));
  }

  var style = document.createElement('style');
  style.textContent =
    'body{-webkit-user-select:none;-moz-user-select:none;user-select:none}' +
    'input,textarea,select,[contenteditable="true"],.prompt-box,.allow-copy,pre,code{-webkit-user-select:text;-moz-user-select:text;user-select:text}' +
    'img{ -webkit-user-drag:none; user-drag:none; }';
  (document.head || document.documentElement).appendChild(style);

  ['contextmenu', 'copy', 'cut', 'dragstart'].forEach(function (evName) {
    document.addEventListener(evName, function (e) {
      if (!isAllowedTarget(e.target)) e.preventDefault();
    });
  });

  document.addEventListener('keydown', function (e) {
    var k = (e.key || '').toLowerCase();
    var ctrl = e.ctrlKey || e.metaKey;
    if (
      e.key === 'F12' ||
      (ctrl && e.shiftKey && (k === 'i' || k === 'j' || k === 'c')) ||
      (ctrl && k === 'u') ||
      (ctrl && (k === 'c' || k === 's') && !isAllowedTarget(e.target))
    ) {
      e.preventDefault();
    }
  });
})();
