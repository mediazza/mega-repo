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
