// Interactive tools: withdrawal scales, equivalence calculators, standard drinks. Nothing is stored or sent.
(function () {
  var lang = document.documentElement.lang.slice(0, 2);
  var num = function (v, d) {
    return Number(v).toLocaleString(lang === "fr" ? "fr-CA" : "en-CA", { maximumFractionDigits: d == null ? 1 : d });
  };
  var $ = function (sel, el) { return (el || document).querySelector(sel); };
  var setText = function (sel, v) { $$(sel).forEach(function (el) { el.textContent = v; }); };
  var $$ = function (sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); };

  function showBand(total, answered) {
    $$("[data-band]").forEach(function (b) {
      b.hidden = !answered || total < +b.dataset.min || total > +b.dataset.max;
    });
    var empty = $("[data-empty]");
    if (empty) empty.hidden = !!answered;
  }

  // Scales: sum the chosen value of every item.
  var scale = $("form[data-scale]");
  if (scale) {
    var update = function () {
      var total = 0, answered = 0, names = {};
      $$("input[type=radio], select", scale).forEach(function (el) { names[el.name] = 1; });
      Object.keys(names).forEach(function (n) {
        var el = scale.elements[n], v = el.value;  // RadioNodeList.value is the checked one, or ""
        if (v !== "") { total += +v; answered++; }
      });
      setText("[data-total]", total);
      $("[data-count]").textContent = answered;
      showBand(total, answered);
    };
    scale.addEventListener("change", update);
    scale.addEventListener("reset", function () { setTimeout(update); });
    update();
  }

  // Benzodiazepine / opioid equivalence: one row per medication.
  var eq = $("form[data-equiv]");
  if (eq) {
    var rows = $("[data-rows]", eq), tmpl = $("[data-row]", eq).cloneNode(true);
    var rowValue = function (row) {
      var opt = row.querySelector("select").selectedOptions[0];
      var dose = parseFloat(row.querySelector("[name=dose]").value), n = parseFloat(row.querySelector("[name=n]").value);
      var out = row.querySelector("[data-out]");
      if (!opt || !opt.value) { out.textContent = "—"; return 0; }
      if (opt.dataset.t === "special") { out.textContent = eq.dataset.dnc; return 0; }
      if (!(dose > 0) || !(n > 0)) { out.textContent = "—"; return 0; }
      var daily = dose * n, r = +opt.dataset.r;
      var v = opt.dataset.t === "mul" ? daily * r : daily / r;
      out.textContent = num(v) + " " + eq.dataset.unit;
      return v;
    };
    var update = function () {
      var total = $$("[data-row]", eq).reduce(function (s, row) { return s + rowValue(row); }, 0);
      setText("[data-total]", num(total));
      var hi = $("[data-mme='90']"), mid = $("[data-mme='50']");
      if (hi) { hi.hidden = total < 90; mid.hidden = total < 50 || total >= 90; }
    };
    eq.addEventListener("input", update);
    eq.addEventListener("click", function (ev) {
      if (ev.target.closest("[data-add]")) {
        var r = tmpl.cloneNode(true);
        rows.appendChild(r);
        r.querySelector("select").focus();
      } else if (ev.target.closest("[data-remove]")) {
        var row = ev.target.closest("[data-row]");
        if ($$("[data-row]", eq).length > 1) row.remove(); else eq.reset();
        update();
      }
    });
    eq.addEventListener("reset", function () {
      setTimeout(function () { $$("[data-row]", eq).slice(1).forEach(function (r) { r.remove(); }); update(); });
    });
    update();
  }

  // Standard drinks: quantity x units per format; compare the weekly total with Canada's guidance.
  var dr = $("form[data-drinks]");
  if (dr) {
    var update = function () {
      var total = $$("input[data-u]", dr).reduce(function (s, i) { return s + (Math.max(0, parseFloat(i.value)) || 0) * +i.dataset.u; }, 0);
      var perDay = dr.elements.period.value === "day", week = perDay ? total * 7 : total;
      setText("[data-total]", num(total));
      $("[data-unit-week]").hidden = perDay;
      $("[data-unit-day]").hidden = !perDay;
      $("[data-weekly]").hidden = !perDay;
      $("[data-week]").textContent = num(week);
      showBand(Math.ceil(week), total > 0);
    };
    dr.addEventListener("input", update);
    dr.addEventListener("reset", function () { setTimeout(update); });
    update();
  }
})();
