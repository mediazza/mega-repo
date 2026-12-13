// Theme: day by default; a saved choice ("withdrawcheck-theme", shared with the app) wins.
(function () {
  var KEY = "withdrawcheck-theme", root = document.documentElement;
  try { root.dataset.theme = localStorage.getItem(KEY) === "dark" ? "dark" : "light"; } catch (e) {}
  document.addEventListener("click", function (ev) {
    if (!ev.target.closest("[data-theme-toggle]")) return;
    var next = root.dataset.theme === "light" ? "dark" : "light";
    root.dataset.theme = next;
    try { localStorage.setItem(KEY, next); } catch (e) {}
  });
})();

// Anonymous visit counter (GoatCounter, no cookies); only when a site code is set in /gestion/admin/ settings.
(function () {
  var m = document.querySelector('meta[name="gc"]');
  if (!m || navigator.webdriver || !/^[a-z0-9-]+$/.test(m.content) || /^(localhost|127\.|\[::1\])/.test(location.hostname)) return;
  var ref = document.referrer.indexOf(location.origin) === 0 ? "" : document.referrer;
  new Image().src = "https://" + m.content + ".goatcounter.com/count?p=" + encodeURIComponent(location.pathname) +
    "&t=" + encodeURIComponent(document.title) + "&r=" + encodeURIComponent(ref) + "&s=" + screen.width +
    "&rnd=" + Math.random().toString(36).slice(2, 7);
})();
