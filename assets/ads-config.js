// K-DRAMA FOREST Google AdSense (웹) & AdMob (앱 TWA/WebView) 정책 준수 수익화 모듈
// 승인 후 enabled: true 및 publisherId("ca-pub-...")만 설정하면 안전 슬롯에만 자동 활성화됩니다.
window.KDRAMA_ADS_CONFIG = {
  enabled: false,
  publisherId: '', // 예: 'ca-pub-XXXXXXXXXXXXXXXX'
  slots: {
    home_mid: '',
    catalog_infeed: '',
    detail_sidebar: '',
    detail_bottom: ''
  },
  // AdSense/AdMob 정책 보호: 법적 고지·개인 노트 페이지에는 광고 미배치
  excludedPaths: ['/legal/', '/terms/', '/privacy/', '/me/']
};

(function () {
  var cfg = window.KDRAMA_ADS_CONFIG;
  if (!cfg || !cfg.enabled || !cfg.publisherId) return;
  if (cfg.excludedPaths.some(function (p) { return location.pathname.indexOf(p) === 0; })) return;

  var script = document.createElement('script');
  script.async = true;
  script.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + encodeURIComponent(cfg.publisherId);
  script.crossOrigin = 'anonymous';
  document.head.appendChild(script);

  document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('[data-ad-slot]').forEach(function (el) {
      var key = el.getAttribute('data-ad-slot');
      var slotId = cfg.slots[key];
      if (!slotId) return;
      el.style.display = 'block';
      el.innerHTML =
        '<div style="font-size:0.7rem;color:var(--muted);margin-bottom:4px;text-align:center">AD</div>' +
        '<ins class="adsbygoogle" style="display:block" data-ad-client="' + cfg.publisherId + '" data-ad-slot="' + slotId + '" data-ad-format="auto" data-full-width-responsive="true"></ins>';
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
    });
  });
})();
