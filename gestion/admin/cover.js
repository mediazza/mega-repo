/* Title cards for articles: the same picture for every article, with its category and title drawn on it.
   svg() mirrors cover_svg() in _build/build_site.py; image() turns it into the 1200×630 JPEG that social networks show
   (they do not read SVG). name() mirrors cover_png(): the file name carries a hash of what is drawn. */
(function () {
  'use strict';
  function esc(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#x27;'); }
  function short(a) { return String(a.title || '').split(':')[0].trim(); }
  function svg(a, icons) {
    var lines = [], cur = '';
    short(a).split(/\s+/).filter(Boolean).forEach(function (w) {
      if (cur.length + w.length > 22) { lines.push(cur); cur = w; } else cur = (cur + ' ' + w).trim();
    });
    lines.push(cur);
    var text = lines.map(function (t, i) {
      return '<text x="80" y="' + (330 + i * 66 - (lines.length - 1) * 33) + '" font-size="56" font-weight="800" fill="#f1f5f9" letter-spacing="-1">' + esc(t) + '</text>';
    }).join('');
    return '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" font-family="system-ui,-apple-system,Segoe UI,Roboto,sans-serif">' +
      '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1220"/><stop offset="1" stop-color="#0f3b3a"/></linearGradient></defs>' +
      '<rect width="1200" height="630" fill="url(#g)"/>' +
      '<circle cx="1010" cy="120" r="260" fill="#0d9488" opacity=".12"/><circle cx="1080" cy="560" r="180" fill="#5eead4" opacity=".07"/>' +
      '<g transform="translate(800 150) scale(14)" fill="none" stroke="#5eead4" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity=".9">' + ((icons || {})[a.icon] || '') + '</g>' +
      '<text x="80" y="140" font-size="26" font-weight="800" fill="#5eead4" letter-spacing="4">' + esc(String(a.cat || '').toUpperCase()) + '</text>' + text +
      '<text x="80" y="560" font-size="28" font-weight="800" fill="#94a3b8">addicto<tspan fill="#5eead4">.ca</tspan></text></svg>';
  }
  function url(a, icons) { return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg(a, icons)); }
  function name(a) {  // assets/covers/<slug>-<sha1(title, cat, icon)[:10]>.jpg
    var data = new TextEncoder().encode(short(a) + '\n' + (a.cat || '') + '\n' + (a.icon || ''));
    return crypto.subtle.digest('SHA-1', data).then(function (b) {
      var hex = Array.from(new Uint8Array(b), function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
      return 'assets/covers/' + a.slug + '-' + hex.slice(0, 10) + '.jpg';
    });
  }
  function image(a, icons) {  // -> Promise<Blob> (JPEG)
    return new Promise(function (ok, fail) {
      var img = new Image();
      img.onload = function () {
        var c = document.createElement('canvas'); c.width = 1200; c.height = 630;
        c.getContext('2d').drawImage(img, 0, 0, 1200, 630);
        c.toBlob(function (b) { if (b) ok(b); else fail(new Error('image vide')); }, 'image/jpeg', 0.9);
      };
      img.onerror = function () { fail(new Error('dessin de la vignette impossible')); };
      img.src = url(a, icons);
    });
  }
  window.AdmCover = { svg: svg, url: url, name: name, image: image };
})();
