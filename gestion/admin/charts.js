/* Small SVG/HTML charts for the admin dashboard (no library: the page CSP allows only this site's scripts).
   Data labels are inserted with textContent; every chart has a table or visible numbers, so tooltips never gate a value. */
(function () {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  function s(tag, attrs, kids) {
    var n = document.createElementNS(NS, tag);
    Object.keys(attrs || {}).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    (kids || []).forEach(function (c) { if (c) n.appendChild(c); });
    return n;
  }
  function h(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function fmt(n) { return Math.round(n).toLocaleString('fr-CA'); }
  function niceMax(v) {  // 1, 2, 2.5, 5 × 10^k at or above v, so gridlines land on round numbers
    if (v <= 4) return 4;
    var p = Math.pow(10, Math.floor(Math.log10(v))), m = [1, 2, 2.5, 5, 10].filter(function (x) { return x * p >= v; })[0];
    return m * p;
  }
  function day(d) { var p = d.split('-'); return +p[2] + ' ' + ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'][+p[1] - 1]; }

  /* Area chart of one series over days, with an optional dashed comparison line (the previous period, aligned by
     position). Crosshair + tooltip on hover/focus, and a data table under a <details>. */
  function area(el, opts) {
    var cur = opts.current, prev = opts.previous || null, names = opts.names || ['Période actuelle', 'Période précédente'];
    function draw() {
      var W = Math.max(320, el.clientWidth), H = opts.height || 240, L = 44, R = 12, T = 12, B = 28;
      var max = niceMax(Math.max.apply(null, cur.map(function (d) { return d[1]; }).concat(prev ? prev.map(function (d) { return d[1]; }) : []).concat([1])));
      var n = cur.length, x = function (i) { return L + (n < 2 ? (W - L - R) / 2 : i * (W - L - R) / (n - 1)); };
      var y = function (v) { return T + (1 - v / max) * (H - T - B); };
      var svg = s('svg', { viewBox: '0 0 ' + W + ' ' + H, width: W, height: H, role: 'img', 'aria-label': opts.label || '' });
      for (var g = 0; g <= 4; g++) {
        var gv = max * g / 4;
        svg.appendChild(s('line', { x1: L, x2: W - R, y1: y(gv), y2: y(gv), class: 'grid' }));
        var t = s('text', { x: L - 8, y: y(gv) + 4, class: 'axis', 'text-anchor': 'end' }); t.textContent = fmt(gv); svg.appendChild(t);
      }
      var ticks = Math.min(n, Math.max(2, Math.floor((W - L - R) / 90)));
      for (var k = 0; k < ticks; k++) {
        var i = Math.round(k * (n - 1) / Math.max(1, ticks - 1));
        var tx = s('text', { x: x(i), y: H - 8, class: 'axis', 'text-anchor': k === 0 ? 'start' : k === ticks - 1 ? 'end' : 'middle' });
        tx.textContent = day(cur[i][0]); svg.appendChild(tx);
      }
      var line = cur.map(function (d, i) { return (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(d[1]).toFixed(1); }).join('');
      svg.appendChild(s('path', { d: line + 'L' + x(n - 1).toFixed(1) + ' ' + y(0) + 'L' + x(0).toFixed(1) + ' ' + y(0) + 'Z', class: 'area' }));
      if (prev) svg.appendChild(s('path', { d: prev.slice(0, n).map(function (d, i) { return (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(d[1]).toFixed(1); }).join(''), class: 'prev' }));
      svg.appendChild(s('path', { d: line, class: 'line' }));
      var hair = s('line', { y1: T, y2: H - B, class: 'hair', visibility: 'hidden' }), dot = s('circle', { r: 4, class: 'dot', visibility: 'hidden' });
      svg.appendChild(hair); svg.appendChild(dot);
      var hit = s('rect', { x: L, y: T, width: W - L - R, height: H - T - B, fill: 'transparent', tabindex: 0, 'aria-label': 'Explorer les valeurs (flèches gauche et droite)' });
      svg.appendChild(hit);
      var tip = h('div', 'tip'); tip.hidden = true;
      var at = -1;
      function show(i) {
        at = Math.max(0, Math.min(n - 1, i));
        var px = x(at); hair.setAttribute('x1', px); hair.setAttribute('x2', px); hair.setAttribute('visibility', 'visible');
        dot.setAttribute('cx', px); dot.setAttribute('cy', y(cur[at][1])); dot.setAttribute('visibility', 'visible');
        tip.replaceChildren(h('div', 'tip-d', day(cur[at][0])), row(fmt(cur[at][1]), names[0], 'k-cur'), prev && prev[at] ? row(fmt(prev[at][1]), names[1] + ' (' + day(prev[at][0]) + ')', 'k-prev') : null);
        tip.hidden = false;
        var left = px / W * el.clientWidth;
        tip.style.left = Math.max(0, Math.min(el.clientWidth - tip.offsetWidth, left - tip.offsetWidth / 2)) + 'px';
      }
      function row(v, name, k) { var r = h('div', 'tip-r'); r.appendChild(h('i', k)); r.appendChild(h('b', null, v)); r.appendChild(h('span', null, name)); return r; }
      function hide() { at = -1; tip.hidden = true; hair.setAttribute('visibility', 'hidden'); dot.setAttribute('visibility', 'hidden'); }
      hit.addEventListener('pointermove', function (ev) {
        var b = svg.getBoundingClientRect(), px = (ev.clientX - b.left) / b.width * W;
        show(Math.round((px - L) / ((W - L - R) / Math.max(1, n - 1))));
      });
      hit.addEventListener('pointerleave', hide);
      hit.addEventListener('blur', hide);
      hit.addEventListener('keydown', function (ev) {
        if (ev.key === 'ArrowRight' || ev.key === 'ArrowLeft') { ev.preventDefault(); show((at < 0 ? n - 1 : at) + (ev.key === 'ArrowRight' ? 1 : -1)); }
      });
      var plot = h('div', 'plot'); plot.appendChild(svg); plot.appendChild(tip);
      return plot;
    }
    var legend = h('div', 'legend');
    if (prev) [[names[0], 'k-cur'], [names[1], 'k-prev']].forEach(function (x) { var l = h('span'); l.appendChild(h('i', x[1])); l.appendChild(document.createTextNode(x[0])); legend.appendChild(l); });
    var table = h('details', 'datatable'); table.appendChild(h('summary', null, 'Voir les données'));
    var tb = h('table'), head = h('tr'); ['Jour', names[0]].concat(prev ? [names[1]] : []).forEach(function (c) { head.appendChild(h('th', null, c)); }); tb.appendChild(head);
    cur.forEach(function (d, i) { var r = h('tr'); r.appendChild(h('td', null, d[0])); r.appendChild(h('td', null, fmt(d[1]))); if (prev) r.appendChild(h('td', null, prev[i] ? fmt(prev[i][1]) : '–')); tb.appendChild(r); });
    table.appendChild(tb);
    var plotBox = h('div');
    el.replaceChildren(legend, plotBox, table);
    function render() { plotBox.replaceChildren(draw()); }
    render();
    var w = el.clientWidth;
    new ResizeObserver(function () { if (Math.abs(el.clientWidth - w) > 4) { w = el.clientWidth; render(); } }).observe(el);
  }

  /* Tiny trend line for a stat tile (decorative: the tile shows the number). */
  function spark(values) {
    var W = 120, H = 32, max = Math.max.apply(null, values.concat([1])), n = values.length;
    var d = values.map(function (v, i) { return (i ? 'L' : 'M') + (n < 2 ? W / 2 : i * W / (n - 1)).toFixed(1) + ' ' + (H - 2 - v / max * (H - 4)).toFixed(1); }).join('');
    return s('svg', { viewBox: '0 0 ' + W + ' ' + H, class: 'spark', 'aria-hidden': 'true', preserveAspectRatio: 'none' }, [s('path', { d: d })]);
  }

  /* One whole split into a few parts: a segmented bar with a legend that carries the numbers (identity never by color
     alone). Colors come in fixed slot order (validated: blue, orange, aqua; "Autre" stays gray). */
  var SLOTS = ['s1', 's2', 's3', 's4'];
  function segBar(rows) {
    var total = rows.reduce(function (a, r) { return a + r.count; }, 0) || 1;
    var bar = h('div', 'seg'), legend = h('div', 'seg-legend');
    rows.forEach(function (r, i) {
      var pct = r.count / total * 100, cls = r.other ? 's-other' : SLOTS[i];
      var part = h('span', cls); part.style.width = pct + '%'; part.title = r.name + ' : ' + fmt(r.count) + ' (' + Math.round(pct) + ' %)';
      part.tabIndex = 0; part.setAttribute('aria-label', part.title);
      bar.appendChild(part);
      var l = h('div', 'seg-l'); l.appendChild(h('i', cls)); l.appendChild(h('span', 'n', r.name)); l.appendChild(h('b', null, Math.round(pct) + ' %')); l.appendChild(h('small', null, fmt(r.count)));
      legend.appendChild(l);
    });
    var box = h('div'); box.appendChild(bar); box.appendChild(legend);
    return box;
  }

  /* Ranked rows (name, figure, bar), one hue: magnitude only. */
  function meters(rows, total, opts) {
    opts = opts || {};
    if (!rows.length) return h('p', 'muted', 'Aucune donnée pour cette période.');
    var max = Math.max.apply(null, rows.map(function (r) { return r.count; }).concat([1]));
    var box = h('div', 'meters');
    rows.forEach(function (r) {
      var row = h('div', 'meter');
      var name = opts.link && r.href ? h('a', 'n', r.name) : h('span', 'n', r.name);
      if (opts.link && r.href) { name.href = r.href; name.target = '_blank'; name.rel = 'noopener'; }
      if (r.sub) name.title = r.sub;
      row.appendChild(name);
      row.appendChild(h('span', 'v', fmt(r.count) + (total ? ' · ' + Math.round(r.count / total * 100) + ' %' : '')));
      var track = h('span', 'track'), fill = h('i'); fill.style.width = (r.count / max * 100) + '%'; track.appendChild(fill); row.appendChild(track);
      box.appendChild(row);
    });
    return box;
  }

  /* Heatmap: rows × columns of counts, one hue (darker = more). Each cell has its number as a tooltip and label. */
  function heat(grid, rowNames, colNames, unit) {
    var max = Math.max.apply(null, [].concat.apply([1], grid));
    var box = h('div', 'heat'); box.setAttribute('role', 'table'); box.setAttribute('aria-label', 'Pages vues par jour et par heure');
    var head = h('div', 'heat-r'); head.setAttribute('role', 'row'); head.appendChild(h('span', 'heat-n'));
    colNames.forEach(function (c, j) { head.appendChild(h('span', 'heat-c', j % 3 ? '' : c)); });
    box.appendChild(head);
    grid.forEach(function (row, i) {
      var r = h('div', 'heat-r'); r.setAttribute('role', 'row'); r.appendChild(h('span', 'heat-n', rowNames[i]));
      row.forEach(function (v, j) {
        var c = h('span', 'heat-x' + (v ? '' : ' zero')); c.setAttribute('role', 'cell');
        if (v) c.style.opacity = (0.12 + 0.88 * v / max).toFixed(2);
        c.title = rowNames[i] + ' ' + colNames[j] + ' : ' + fmt(v) + ' ' + unit; c.setAttribute('aria-label', c.title);
        r.appendChild(c);
      });
      box.appendChild(r);
    });
    return box;
  }

  window.AdmCharts = { area: area, spark: spark, segBar: segBar, meters: meters, heat: heat, fmt: fmt };
})();
