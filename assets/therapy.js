/* Long-term therapy map: zoom, pan, popups and filters on top of the static SVG (the page works without it). */
(function () {
  var root = document.getElementById('thx'), svg = root && root.querySelector('.thsvg');
  if (!svg) return;
  var view = svg.parentNode, pop = document.getElementById('thpop'), fr = document.documentElement.lang !== 'en';
  var W = +svg.dataset.w, H = +svg.dataset.h, geo = svg.dataset.geo.split(',').map(Number);
  var vb = { x: 0, y: 0, w: W, h: H }, openId = null, raf = 0, needPan = false;
  function aspect() { var b = svg.getBoundingClientRect(); return b.width ? b.height / b.width : H / W; }
  root.classList.add('js');
  root.querySelector('.thx-bar').hidden = false;
  root.querySelector('.thmap-zoom').hidden = false;
  root.querySelector('.thmap-help').hidden = false;

  var marks = [].slice.call(svg.querySelectorAll('.marks .m')).map(function (a) {
    return { a: a, id: a.dataset.id, x: +a.dataset.x, y: +a.dataset.y, c: a.querySelector('circle'), l: a.querySelector('line'), t: a.querySelector('text'), on: true };
  });
  var labels = [].slice.call(svg.querySelectorAll('.lbl[data-x]'));
  var home = svg.querySelector('.home'), homeRect = home.querySelector('rect');
  var cards = {};
  [].slice.call(root.querySelectorAll('li.tc')).forEach(function (li) { cards[li.id.slice(2)] = li; });

  function proj(lon, lat) { return [(lon - geo[0]) / (geo[1] - geo[0]) * W, (geo[3] - lat) / (geo[3] - geo[2]) * H]; }
  function pxPerUnit() { return (svg.getBoundingClientRect().width || W) / vb.w; }

  function layout() {
    raf = 0;
    svg.setAttribute('viewBox', vb.x + ' ' + vb.y + ' ' + vb.w + ' ' + vb.h);
    var s = pxPerUnit(), r = (view.clientWidth < 600 ? 10 : 12) / s, on = marks.filter(function (m) { return m.on; });
    var p = on.map(function (m) { return [m.x, m.y]; });
    for (var it = 0; it < 40; it++) {           // push overlapping markers apart, in map units
      var moved = false;
      for (var i = 0; i < p.length; i++) for (var j = i + 1; j < p.length; j++) {
        var dx = p[j][0] - p[i][0], dy = p[j][1] - p[i][1], d = Math.sqrt(dx * dx + dy * dy) || 0.01, min = 2.15 * r;
        if (d < min) { var k = (min - d) / 2 / d; p[i][0] -= dx * k; p[i][1] -= dy * k; p[j][0] += dx * k; p[j][1] += dy * k; moved = true; }
      }
      if (!moved) break;
    }
    marks.forEach(function (m) { m.a.style.display = m.on ? '' : 'none'; });
    on.forEach(function (m, i) {
      var x = p[i][0], y = p[i][1];
      m.px = x; m.py = y;
      m.c.setAttribute('cx', x); m.c.setAttribute('cy', y); m.c.setAttribute('r', r);
      m.l.setAttribute('x1', m.x); m.l.setAttribute('y1', m.y); m.l.setAttribute('x2', x); m.l.setAttribute('y2', y);
      m.t.setAttribute('x', x); m.t.setAttribute('y', y + r * 0.38); m.t.setAttribute('font-size', r * 1.05);
    });
    labels.forEach(function (t) {
      t.style.fontSize = (12 / s) + 'px';
      t.setAttribute('x', +t.dataset.x + t.dataset.dx * 0.9 / s); t.setAttribute('y', +t.dataset.y + t.dataset.dy * 0.9 / s);
    });
    var hs = 9 / s;
    homeRect.setAttribute('x', +home.dataset.x - hs / 2); homeRect.setAttribute('y', +home.dataset.y - hs / 2);
    homeRect.setAttribute('width', hs); homeRect.setAttribute('height', hs);
    placePop();
  }
  function redraw() { if (!raf) raf = requestAnimationFrame(layout); }

  function clamp() {
    vb.w = Math.min(W, Math.max(W / 16, vb.w)); vb.h = vb.w * aspect();
    // neighbouring provinces and states are drawn too, so allow some overrun past the edges (less at the bottom, where the outline stops)
    vb.x = vb.w >= W ? (W - vb.w) / 2 : Math.min(W - vb.w * 0.7, Math.max(-vb.w * 0.3, vb.x));
    vb.y = vb.h >= H ? (H - vb.h) / 2 : Math.min(H - vb.h * 0.88, Math.max(-vb.h * 0.3, vb.y));
  }
  // zoom by factor f keeping map point (ux, uy) fixed on screen
  function zoomAt(f, ux, uy) {
    var nw = Math.min(W, Math.max(W / 16, vb.w / f)), g = nw / vb.w;
    vb.x = ux - (ux - vb.x) * g; vb.y = uy - (uy - vb.y) * g; vb.w = nw; clamp(); redraw();
  }
  // the map box is taller than the map on phones: start on southern Quebec, where most centres are
  function home0() {
    if (aspect() > H / W * 1.2) { var p = proj(-72.7, 46.0); centreOn(p[0], p[1], W * 0.4); } else centreOn(W / 2, H / 2, W);
  }
  function centreOn(x, y, w) { vb.w = w; vb.h = w * aspect(); vb.x = x - vb.w / 2; vb.y = y - vb.h / 2; clamp(); redraw(); }
  function toMap(cx, cy) {
    var b = svg.getBoundingClientRect();
    return [vb.x + (cx - b.left) / b.width * vb.w, vb.y + (cy - b.top) / b.height * vb.h];
  }

  root.querySelector('.thmap-zoom').addEventListener('click', function (ev) {
    var z = ev.target.closest('button'); if (!z) return;
    var cx = vb.x + vb.w / 2, cy = vb.y + vb.h / 2, p;
    if (z.dataset.z === 'in') zoomAt(1.8, cx, cy);
    else if (z.dataset.z === 'out') zoomAt(1 / 1.8, cx, cy);
    else if (z.dataset.z === 'reset') { home0(); closePop(); }
    else if (z.dataset.z === 'mtl') { p = proj(-73.62, 45.58); centreOn(p[0], p[1], W / 6); }
    else if (z.dataset.z === 'qc') { p = proj(-71.25, 46.85); centreOn(p[0], p[1], W / 6); }
  });

  // drag to pan, two fingers to pinch; a drag never counts as a click on a marker
  var pts = {}, start = null, dragged = false;
  svg.addEventListener('pointerdown', function (ev) {
    pts[ev.pointerId] = [ev.clientX, ev.clientY]; start = [ev.clientX, ev.clientY]; dragged = false;
  });
  svg.addEventListener('pointermove', function (ev) {
    var prev = pts[ev.pointerId]; if (!prev) return;
    var ids = Object.keys(pts);
    if (ids.length === 1) {
      if (!dragged) {
        if (Math.abs(ev.clientX - start[0]) + Math.abs(ev.clientY - start[1]) < 6) return;
        dragged = true; svg.setPointerCapture(ev.pointerId);
      }
      pts[ev.pointerId] = [ev.clientX, ev.clientY];
      var s = pxPerUnit(); vb.x -= (ev.clientX - prev[0]) / s; vb.y -= (ev.clientY - prev[1]) / s; clamp(); redraw();
    } else if (ids.length === 2) {
      dragged = true; pts[ev.pointerId] = [ev.clientX, ev.clientY];
      var a = pts[ids[0]], b = pts[ids[1]], o = ids[0] == ev.pointerId ? [prev, b] : [a, prev];
      var d1 = Math.hypot(a[0] - b[0], a[1] - b[1]), d0 = Math.hypot(o[0][0] - o[1][0], o[0][1] - o[1][1]) || d1;
      var m = toMap((a[0] + b[0]) / 2, (a[1] + b[1]) / 2);
      zoomAt(d1 / d0, m[0], m[1]);
    }
  });
  function up(ev) { delete pts[ev.pointerId]; }
  svg.addEventListener('pointerup', up); svg.addEventListener('pointercancel', up);
  svg.addEventListener('click', function (ev) {
    if (dragged) { ev.preventDefault(); ev.stopPropagation(); dragged = false; return; }
    var a = ev.target.closest('.m');
    if (a) { ev.preventDefault(); openPop(a.dataset.id); } else closePop();
  }, true);
  svg.addEventListener('dblclick', function (ev) { ev.preventDefault(); var m = toMap(ev.clientX, ev.clientY); zoomAt(2, m[0], m[1]); });
  svg.addEventListener('wheel', function (ev) {
    if (!ev.ctrlKey && !ev.metaKey) return;      // plain wheel keeps scrolling the page
    ev.preventDefault(); var m = toMap(ev.clientX, ev.clientY); zoomAt(Math.exp(-ev.deltaY * 0.004), m[0], m[1]);
  }, { passive: false });

  // popup
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  function openPop(id) {
    var li = cards[id], d = li.dataset; openId = id;
    pop.textContent = '';
    var x = el('button', 'x', '×'); x.type = 'button'; x.setAttribute('aria-label', fr ? 'Fermer' : 'Close'); x.addEventListener('click', closePop);
    var h = el('p', 'h'); h.appendChild(el('span', 'num m-' + d.sec, d.n)); h.appendChild(el('b', '', d.name));
    pop.appendChild(x); pop.appendChild(h);
    pop.appendChild(el('p', 'w', d.city + ' · ' + d.region));
    pop.appendChild(el('p', 't', d.sl + (d.tags ? ' · ' + d.tags : '')));
    if (d.addr) pop.appendChild(el('p', 'a', d.addr));
    var act = el('p', 'act');
    if (d.tel) { var c = el('a', 'call', d.phone); c.href = d.tel; act.appendChild(c); }
    var f = el('a', 'more', fr ? 'Voir la fiche' : 'Full details'); f.href = '#' + li.id;
    f.addEventListener('click', function (ev) { ev.preventDefault(); showCard(id); });
    act.appendChild(f); pop.appendChild(act);
    pop.hidden = false; needPan = true;
    marks.forEach(function (m) { m.a.classList.toggle('sel', m.id === id); });
    placePop();
  }
  function closePop() { openId = null; pop.hidden = true; marks.forEach(function (m) { m.a.classList.remove('sel'); }); }
  function placePop() {
    if (!openId) return;
    var m = marks.filter(function (k) { return k.id === openId; })[0];
    if (!m || !m.on) return closePop();
    var b = svg.getBoundingClientRect(), vbx = view.getBoundingClientRect(), s = b.width / vb.w;
    var x = b.left - vbx.left + (m.px - vb.x) * s, y = b.top - vbx.top + (m.py - vb.y) * s;
    var out = x < 0 || y < 0 || x > b.width || y > b.height;
    pop.style.visibility = out ? 'hidden' : '';
    var pw = pop.offsetWidth, ph = pop.offsetHeight, vw = view.clientWidth;
    if (vw < 600) {  // phones: sheet at the bottom of the map; pan once so the marker stays visible above it
      var top0 = view.clientHeight - ph - 6;
      pop.style.left = '6px'; pop.style.top = top0 + 'px'; pop.style.visibility = '';
      if (needPan) { needPan = false; if (y > top0 - 30) { vb.y += (y - top0 / 2) / s; redraw(); } }  // unclamped on purpose: may scroll past the outline's bottom
      return;
    }
    var left = Math.max(6, Math.min(vw - pw - 84, x - pw / 2)), top = y - ph - 16;
    if (top < 6) top = y + 16;
    pop.style.left = left + 'px'; pop.style.top = top + 'px';
  }
  function showCard(id) {
    var li = cards[id]; if (!li) return;
    li.querySelector('details').open = true;
    history.replaceState(null, '', '#' + li.id);
    li.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  function fromHash() { var m = /^#c-(.+)$/.exec(location.hash); if (m && cards[m[1]]) cards[m[1]].querySelector('details').open = true; }
  window.addEventListener('hashchange', fromHash); fromHash();
  window.addEventListener('resize', function () { clamp(); redraw(); });
  document.addEventListener('keydown', function (ev) { if (ev.key === 'Escape') closePop(); });

  // "show on map" on each card
  root.addEventListener('click', function (ev) {
    var a = ev.target.closest('a.onmap'); if (!a) return;
    ev.preventDefault();
    var m = marks.filter(function (k) { return k.id === a.dataset.id; })[0]; if (!m) return;
    view.scrollIntoView({ behavior: 'smooth', block: 'center' });
    centreOn(m.x, m.y, W / 5); layout(); openPop(m.id);
  });

  // filters
  var sec = 'all', reg = document.getElementById('thx-region'), q = document.getElementById('thx-q'), out = document.getElementById('thx-count');
  root.querySelector('.chips').addEventListener('click', function (ev) {
    var b = ev.target.closest('.chip'); if (!b) return;
    sec = b.dataset.f;
    [].forEach.call(root.querySelectorAll('.chip'), function (c) { c.classList.toggle('on', c === b); c.setAttribute('aria-pressed', c === b); });
    filter();
  });
  reg.addEventListener('change', filter); q.addEventListener('input', filter);
  function norm(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function filter() {
    var r = reg.value, t = norm(q.value.trim()), n = 0, shown = {};
    Object.keys(cards).forEach(function (id) {
      var d = cards[id].dataset, ok = (sec === 'all' || d.sec === sec) && (!r || d.region === r) && (!t || norm(d.q).indexOf(t) >= 0);
      cards[id].hidden = !ok; shown[id] = ok; if (ok) n++;
    });
    [].forEach.call(root.querySelectorAll('.th-reg, .th-sec'), function (g) { g.hidden = !g.querySelector('li.tc:not([hidden])'); });
    [].forEach.call(root.querySelectorAll('.north'), function (a) { a.hidden = !shown[a.dataset.id]; });
    root.querySelector('.th-empty').hidden = n > 0;
    marks.forEach(function (m) { m.on = !!shown[m.id]; });
    out.textContent = n + (fr ? (n > 1 ? ' centres' : ' centre') : (n === 1 ? ' centre' : ' centres'));
    // zoom to what is left when a region is picked
    if (r) {
      var sel = marks.filter(function (m) { return m.on; });
      if (sel.length) {
        var xs = sel.map(function (m) { return m.x; }), ys = sel.map(function (m) { return m.y; });
        var x0 = Math.min.apply(0, xs), x1 = Math.max.apply(0, xs), y0 = Math.min.apply(0, ys), y1 = Math.max.apply(0, ys);
        centreOn((x0 + x1) / 2, (y0 + y1) / 2, Math.max(W / 10, (x1 - x0) * 1.6, (y1 - y0) * 1.6 / aspect()));
      }
    } else redraw();
  }
  home0(); filter();
})();
