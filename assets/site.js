// Theme shares the app's saved choice ("withdrawcheck-theme"): dark by default, like the app.
(function () {
  var KEY = "withdrawcheck-theme", root = document.documentElement;
  try { root.dataset.theme = localStorage.getItem(KEY) === "light" ? "light" : "dark"; } catch (e) {}
  document.addEventListener("click", function (ev) {
    if (!ev.target.closest("[data-theme-toggle]")) return;
    var next = root.dataset.theme === "light" ? "dark" : "light";
    root.dataset.theme = next;
    try { localStorage.setItem(KEY, next); } catch (e) {}
  });
})();
