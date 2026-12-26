// K-DRAMA FOREST 앱 설치 분기: Android → Play Store(또는 PWA 설치) / iPhone(iOS) → 모바일 웹 앱 모드
window.KDRAMA_ANDROID_APP_URL = ''; // Google Play 출시 후 URL 입력 시 안드로이드에서 즉시 스토어로 이동 (예: 'https://play.google.com/store/apps/details?id=com.meister77.kdramaforest')

(function () {
  var deferredPrompt = null;
  var ua = navigator.userAgent || '';
  var isIOS = /iPhone|iPad|iPod/i.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var isAndroid = /Android/i.test(ua);

  function t(k) { return window.KDramaI18n ? window.KDramaI18n.t(k) : k; }

  document.addEventListener('DOMContentLoaded', function () {
    // 아이폰/아이패드는 웹에서 바로 앱처럼 사용 → 상단 안드로이드 앱 설치 버튼 숨김
    if (isIOS) {
      document.documentElement.classList.add('is-ios-webapp');
      document.querySelectorAll('[data-install-app]').forEach(function (btn) {
        btn.style.display = 'none';
      });
    }
  });

  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferredPrompt = e;
    if (!isIOS) {
      document.querySelectorAll('[data-install-app]').forEach(function (btn) {
        btn.style.display = 'inline-flex';
      });
    }
  });

  window.addEventListener('appinstalled', function () {
    deferredPrompt = null;
    document.querySelectorAll('[data-install-app]').forEach(function (btn) {
      btn.textContent = '✅ ' + t('pwaInstalled');
    });
  });

  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-install-app]');
    if (!btn) return;
    if (isAndroid && window.KDRAMA_ANDROID_APP_URL) {
      window.open(window.KDRAMA_ANDROID_APP_URL, '_blank', 'noopener,noreferrer');
      return;
    }
    if (deferredPrompt) {
      deferredPrompt.prompt();
      deferredPrompt.userChoice.then(function () { deferredPrompt = null; });
    } else if (window.KDRAMA_ANDROID_APP_URL) {
      window.open(window.KDRAMA_ANDROID_APP_URL, '_blank', 'noopener,noreferrer');
    } else {
      alert(t('pwaGuide'));
    }
  });
})();
