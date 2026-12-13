// "Find help near me": postal code -> province, location -> nearest cities or therapy centres.
// Everything runs in the browser; the position is never sent anywhere.
(function () {
  var fr = document.documentElement.lang.indexOf("fr") === 0;
  function t(a, b) { return fr ? a : b; }
  function km(lat1, lon1, lat2, lon2) {
    var r = Math.PI / 180, dLat = (lat2 - lat1) * r, dLon = (lon2 - lon1) * r;
    var a = Math.sin(dLat / 2) * Math.sin(dLat / 2) + Math.cos(lat1 * r) * Math.cos(lat2 * r) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    return 6371 * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }
  function fmtKm(d) { return (d < 10 ? d.toFixed(1) : Math.round(d)).toString().replace(".", fr ? "," : ".") + " km"; }
  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (text != null) n.textContent = text;
    return n;
  }
  function locate(out, then) {
    if (!navigator.geolocation) { out.textContent = t("Votre navigateur ne permet pas la localisation.", "Your browser cannot share its location."); return; }
    out.textContent = t("Recherche de votre position…", "Finding your location…");
    navigator.geolocation.getCurrentPosition(function (p) { then(p.coords.latitude, p.coords.longitude); }, function (e) {
      out.textContent = e.code === 1 ? t("Localisation refusée. Entrez plutôt votre code postal ou choisissez votre province.", "Location was refused. Enter your postal code or choose your province instead.")
        : t("Position introuvable pour le moment. Réessayez ou choisissez votre province.", "Could not find your location. Try again or choose your province.");
    }, { timeout: 12000, maximumAge: 600000 });
  }

  // cities (home page, provinces page)
  var box = document.querySelector("[data-near]");
  if (box) {
    var cities = JSON.parse(box.getAttribute("data-cities")), provs = JSON.parse(box.getAttribute("data-provs"));
    var out = box.querySelector(".near-out"), input = box.querySelector("[data-near-postal]");
    box.hidden = false;
    function show(title, list) {
      out.replaceChildren();
      if (title) out.appendChild(title);
      if (list.length) {
        var ul = el("ul", { class: "near-list" });
        list.forEach(function (c) {
          var li = el("li"), a = el("a", { href: c[1] }, c[0]);
          li.appendChild(a);
          if (c.d != null) li.appendChild(el("span", { class: "dim" }, " · " + fmtKm(c.d)));
          ul.appendChild(li);
        });
        out.appendChild(ul);
      }
    }
    function postal() {
      var v = (input.value || "").toUpperCase().replace(/\s+/g, "");
      if (!/^[ABCEGHJ-NPRSTVXY]\d[A-Z](\d[A-Z]\d)?$/.test(v)) {
        out.textContent = t("Entrez un code postal canadien valide (ex. J8X 1A1) ou au moins ses 3 premiers caractères.", "Enter a valid Canadian postal code (e.g. M5V 2T6) or at least its first 3 characters.");
        return;
      }
      var p = provs[v.slice(0, 3)] || provs[v[0]];
      if (!p) { out.textContent = t("Code postal non reconnu.", "Postal code not recognised."); return; }
      var head = el("p"), a = el("a", { href: p[1], class: "btn btn-sm" }, t("Ressources : ", "Resources: ") + p[0]);
      head.appendChild(a);
      show(head, cities.filter(function (c) { return c[4] === p[2]; }));
      if (out.querySelector(".near-list")) out.insertBefore(el("p", { class: "dim" }, t("Villes avec une page de ressources :", "Cities with a resource page:")), out.querySelector(".near-list"));
    }
    box.querySelector("[data-near-go]").addEventListener("click", postal);
    input.addEventListener("keydown", function (ev) { if (ev.key === "Enter") { ev.preventDefault(); postal(); } });
    box.querySelector("[data-near-geo]").addEventListener("click", function () {
      locate(out, function (lat, lon) {
        var near = cities.map(function (c) { var x = c.slice(); x.d = km(lat, lon, c[2], c[3]); return x; }).sort(function (a, b) { return a.d - b.d; }).slice(0, 3);
        show(el("p", {}, t("Les villes les plus proches avec une page de ressources :", "The nearest cities with a resource page:")), near);
      });
    });
  }

  // therapy centres (Quebec long-term therapy page and regional pages)
  var cbox = document.querySelector("[data-near-centres]");
  if (cbox) {
    var items = [].slice.call(document.querySelectorAll("li.tc[data-lat]"));
    if (!items.length) return;
    var cout = cbox.querySelector(".near-out");
    cbox.hidden = false;
    cbox.querySelector("[data-near-geo]").addEventListener("click", function () {
      locate(cout, function (lat, lon) {
        var near = items.map(function (li) { return { li: li, d: km(lat, lon, +li.getAttribute("data-lat"), +li.getAttribute("data-lon")) }; })
          .sort(function (a, b) { return a.d - b.d; }).slice(0, 5);
        cout.replaceChildren();
        near.forEach(function (x) {
          var li = el("li"), a = el("a", { href: "#" + x.li.id }, x.li.getAttribute("data-name"));
          a.addEventListener("click", function () { var d = x.li.querySelector("details"); if (d) d.open = true; });
          li.appendChild(a);
          li.appendChild(el("span", { class: "dim" }, " · " + x.li.getAttribute("data-city") + " · " + t("à vol d'oiseau ", "straight line ") + fmtKm(x.d)));
          cout.appendChild(li);
        });
      });
    });
  }
})();
