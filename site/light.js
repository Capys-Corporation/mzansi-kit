// Day or evening before the first paint, so that the page never flashes. The choice stays in this browser.
(function () {
  var d = document.documentElement, kept = null;
  try { kept = localStorage.getItem('light'); } catch (e) { /* private window: follow the device */ }
  d.dataset.light = kept || (window.matchMedia && matchMedia('(prefers-color-scheme: dark)').matches ? 'dusk' : 'day');
})();
