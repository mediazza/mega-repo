/* Visitor statistics: skipped in browsers where the admin was opened (the owner's devices). */
(function () {
  var m = document.querySelector('meta[name="cf-beacon"]'), off;
  try { off = localStorage.getItem('addicto-notrack'); } catch (e) {}
  if (!m || off) return;
  var s = document.createElement('script');
  s.type = 'module'; s.src = 'https://static.cloudflareinsights.com/beacon.min.js';
  s.setAttribute('data-cf-beacon', JSON.stringify({ token: m.content }));
  document.head.appendChild(s);
})();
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

// Installable site: register the service worker, then on the 3rd and 5th visit offer to add Addicto to the home
// screen or desktop. Visits are counted in this browser only (localStorage); nothing is sent anywhere.
(function () {
  if (!("serviceWorker" in navigator) || /^\/(gestion|app)\//.test(location.pathname)) return;
  window.addEventListener("load", function () { navigator.serviceWorker.register("/sw.js").catch(function () {}); });

  var standalone = matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
  var V = "addicto-visits", A = "addicto-install-asked", ASK_AT = [3, 5], visits = 0, asked = 0, deferred = null;
  try {
    visits = +localStorage.getItem(V) || 0; asked = +localStorage.getItem(A) || 0;
    if (!sessionStorage.getItem(V)) { sessionStorage.setItem(V, "1"); localStorage.setItem(V, String(++visits)); }
  } catch (e) { return; }
  if (standalone) return;
  var due = ASK_AT.filter(function (n) { return visits >= n && asked < n; }).pop();  // milestone reached and not asked yet
  window.addEventListener("beforeinstallprompt", function (ev) { ev.preventDefault(); deferred = ev; });  // Chrome, Edge, Android
  window.addEventListener("appinstalled", function () { try { localStorage.setItem(A, "99"); } catch (e) {} close(); });
  if (!due) return;

  var ua = navigator.userAgent, ios = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var macSafari = !ios && /Macintosh/.test(ua) && /Safari\//.test(ua) && !/Chrome|Chromium|Edg|Firefox/.test(ua);
  var fr = document.documentElement.lang.indexOf("fr") === 0, box = null;
  function t(f, e) { return fr ? f : e; }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  function close() { if (box) { box.remove(); box = null; } }
  function done() { try { localStorage.setItem(A, String(due)); } catch (e) {} close(); }
  function show() {
    var how = deferred ? null : ios ? t("Touchez le bouton Partager (carré avec une flèche), puis « Sur l’écran d’accueil ».", "Tap the Share button (square with an arrow), then “Add to Home Screen”.")
      : macSafari ? t("Dans le menu Fichier, choisissez « Ajouter au Dock ».", "In the File menu, choose “Add to Dock”.") : null;
    if (!deferred && !how) return;  // this browser cannot install sites: say nothing
    box = el("aside", "install");
    box.setAttribute("aria-label", t("Installer Addicto", "Install Addicto"));
    var img = el("img"); img.src = "/app/icon-192.png"; img.alt = ""; img.width = 48; img.height = 48;
    var txt = el("div", "install-t");
    txt.appendChild(el("b", null, t("Gardez Addicto à portée de main", "Keep Addicto close at hand")));
    txt.appendChild(el("p", null, how || t("Ajoutez le site à votre écran d’accueil ou à votre bureau : il s’ouvre comme une appli, même hors ligne pour les pages déjà lues.", "Add the site to your home screen or desktop: it opens like an app, even offline for pages you have read.")));
    var acts = el("div", "install-a");
    if (deferred) {
      var go = el("button", "btn btn-sm", t("Installer", "Install")); go.type = "button";
      go.addEventListener("click", function () {
        deferred.prompt();
        deferred.userChoice.then(function (c) { try { localStorage.setItem(A, c.outcome === "accepted" ? "99" : String(due)); } catch (e) {} deferred = null; close(); });
      });
      acts.appendChild(go);
    }
    var later = el("button", "btn btn-sm btn-ghost", how ? t("Compris", "Got it") : t("Plus tard", "Not now")); later.type = "button";
    later.addEventListener("click", done);
    acts.appendChild(later);
    box.appendChild(img); box.appendChild(txt); box.appendChild(acts);
    document.body.appendChild(box);
  }
  window.addEventListener("load", function () { setTimeout(show, 4000); });  // let the page settle first; beforeinstallprompt has fired by then
})();
