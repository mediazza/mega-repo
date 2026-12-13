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

// Print button (pages that offer one) and fully expanded sections on paper.
(function () {
  document.addEventListener("DOMContentLoaded", function () {
    [].forEach.call(document.querySelectorAll("[data-print]"), function (b) {
      b.hidden = false;
      b.addEventListener("click", function () { window.print(); });
    });
  });
  var opened = [];
  window.addEventListener("beforeprint", function () {
    opened = [].filter.call(document.querySelectorAll("details:not([open])"), function (d) { d.open = true; return true; });
  });
  window.addEventListener("afterprint", function () { opened.forEach(function (d) { d.open = false; }); opened = []; });
})();
