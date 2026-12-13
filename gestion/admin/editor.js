/* Rich-text editor for article bodies.
   Stored format is the small HTML subset the site uses (h2, h3, p, ul/ol/li, strong, em, a, blockquote, and figures with
   an image from /assets/uploads/) plus tokens:
   [[a:slug|text]] [[p:slug|text]] [[t:key|text]] for internal links and [[chart:name]] for charts. Tokens are shown as
   chips; everything else outside the subset is dropped when the HTML is read, so pasted content cannot smuggle in
   markup (the build and the admin also refuse scripts and the like). */
(function () {
  'use strict';
  var BLOCKS = { H2: 1, H3: 1, P: 1, UL: 1, OL: 1, BLOCKQUOTE: 1 };
  var INLINE = { STRONG: 'strong', B: 'strong', EM: 'em', I: 'em', A: 'a', BR: 'br' };
  var TOKEN = /\[\[(a|p|t|chart):([^\]|]+)(?:\|([^\]]*))?\]\]/g;
  var KIND = { a: 'Article', p: 'Province', t: 'Page', chart: 'Graphique' };

  function h(tag, attrs, kids) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      var v = attrs[k];
      if (k === 'class') n.className = v; else if (k === 'text') n.textContent = v;
      else if (k.slice(0, 2) === 'on') n.addEventListener(k.slice(2), v); else if (v != null && v !== false) n.setAttribute(k, v === true ? '' : v);
    });
    (kids || []).forEach(function (c) { if (c) n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return n;
  }
  function esc(t) { return t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  var IMG = /^\/assets\/uploads\/[a-z0-9-]+\.(jpg|png|webp)$/;  // the build accepts only these images
  var BLOB = {};  // just-uploaded images, shown from memory until the site is rebuilt
  function figure(src, alt, w, hgt, cap) {  // a non-editable block; data-fig holds its stored HTML
    var html = '<figure><img src="' + src + '" alt="' + esc(alt).replace(/"/g, '&quot;') + '" width="' + w + '" height="' + hgt + '" loading="lazy">' + (cap ? '<figcaption>' + esc(cap) + '</figcaption>' : '') + '</figure>';
    return h('figure', { class: 'tok-fig', contenteditable: 'false', 'data-fig': html }, [h('img', { src: BLOB[src] || src, alt: alt }), cap ? h('figcaption', { text: cap }) : null]);
  }
  function readFigure(n) {  // <figure> or <img> from stored or pasted HTML -> block, or null when the image is not ours
    var img = n.tagName === 'IMG' ? n : n.querySelector('img'), src = img && img.getAttribute('src');
    if (!src || !IMG.test(src)) return null;
    var cap = n.querySelector && n.querySelector('figcaption');
    return figure(src, img.getAttribute('alt') || '', +img.getAttribute('width') || 1200, +img.getAttribute('height') || 800, cap ? cap.textContent.trim() : '');
  }
  function safeHref(u) { return /^(https?:\/\/|mailto:|tel:|\/|#)/i.test(u || '') ? u : null; }

  function chip(t, k, text) {
    var tok = '[[' + t + ':' + k + (text != null ? '|' + text : '') + ']]';
    if (t === 'chart') return h('div', { class: 'tok-block', contenteditable: 'false', 'data-tok': tok, title: tok }, ['📊 Graphique : ' + k]);
    return h('span', { class: 'tok', contenteditable: 'false', 'data-tok': tok, title: KIND[t] + ' : ' + k }, [text || k]);
  }

  // stored HTML -> editor DOM (only the allowed subset survives; DOMParser documents are inert)
  function read(html) {
    var doc = new DOMParser().parseFromString('<body>' + (html || '') + '</body>', 'text/html'), out = document.createDocumentFragment();
    doc.querySelectorAll('script,style,template,noscript,iframe,object,embed,svg,math').forEach(function (n) { n.remove(); });  // drop, don't keep their text
    function inline(src, dst) {
      src.childNodes.forEach(function (n) {
        if (n.nodeType === 3) { textWithTokens(n.nodeValue, dst, false); return; }
        if (n.nodeType !== 1) return;
        var t = INLINE[n.tagName];
        if (t === 'br') { dst.appendChild(h('br')); return; }
        if (t === 'a') { var href = safeHref(n.getAttribute('href')); var a = h('a', href ? { href: href } : {}); inline(n, a); dst.appendChild(a); return; }
        if (t) { var e = h(t); inline(n, e); dst.appendChild(e); return; }
        inline(n, dst);  // unknown inline element: keep its text
      });
    }
    function textWithTokens(text, dst, block) {
      var last = 0;
      text.replace(TOKEN, function (m, t, k, label, i) {
        if (i > last) dst.appendChild(document.createTextNode(text.slice(last, i)));
        dst.appendChild(chip(t, k, label));
        last = i + m.length;
      });
      if (last < text.length) dst.appendChild(document.createTextNode(text.slice(last)));
    }
    doc.body.childNodes.forEach(function (n) {
      if (n.nodeType === 3) {  // top-level text: chart tokens live here, between blocks
        var tx = n.nodeValue.trim(); if (!tx) return;
        var p = null;
        tx.split(/(\[\[chart:[^\]]+\]\])/).forEach(function (part) {
          var m = /^\[\[chart:([^\]]+)\]\]$/.exec(part);
          if (m) { out.appendChild(chip('chart', m[1])); p = null; }
          else if (part.trim()) { if (!p) { p = h('p'); out.appendChild(p); } textWithTokens(part, p); }
        });
        return;
      }
      if (n.nodeType !== 1) return;
      if (n.tagName === 'FIGURE' || n.tagName === 'IMG') { var f = readFigure(n); if (f) out.appendChild(f); return; }
      if (n.tagName === 'UL' || n.tagName === 'OL') {
        var list = h(n.tagName.toLowerCase());
        n.querySelectorAll(':scope > li').forEach(function (li) { var l = h('li'); inline(li, l); list.appendChild(l); });
        out.appendChild(list); return;
      }
      var b = h(BLOCKS[n.tagName] ? n.tagName.toLowerCase() : 'p'); inline(n, b); out.appendChild(b);
    });
    return out;
  }

  // editor DOM -> stored HTML, one block per line like the existing content
  function write(root) {
    function inline(n) {
      var s = '';
      n.childNodes.forEach(function (c) {
        if (c.nodeType === 3) { s += esc(c.nodeValue.replace(/ /g, ' ')); return; }
        if (c.nodeType !== 1) return;
        if (c.dataset && c.dataset.tok) { s += c.dataset.tok; return; }
        var t = INLINE[c.tagName];
        if (t === 'br') { s += '<br>'; return; }
        if (t === 'a') { var href = safeHref(c.getAttribute('href')); s += href ? '<a href="' + esc(href).replace(/"/g, '&quot;') + '">' + inline(c) + '</a>' : inline(c); return; }
        if (t) { var x = inline(c); s += x.trim() ? '<' + t + '>' + x + '</' + t + '>' : x; return; }
        s += inline(c);
      });
      return s;
    }
    var blocks = [];
    root.childNodes.forEach(function (n) {
      if (n.nodeType === 3) { if (n.nodeValue.trim()) blocks.push('<p>' + esc(n.nodeValue.trim()) + '</p>'); return; }
      if (n.nodeType !== 1) return;
      if (n.dataset.tok) { blocks.push(n.dataset.tok); return; }
      if (n.dataset.fig) { blocks.push(n.dataset.fig); return; }
      if (n.tagName === 'UL' || n.tagName === 'OL') {
        var items = [].map.call(n.querySelectorAll(':scope > li'), function (li) { return '<li>' + inline(li).trim() + '</li>'; }).filter(function (x) { return x !== '<li></li>'; });
        if (items.length) blocks.push('<' + n.tagName.toLowerCase() + '>\n' + items.join('\n') + '\n</' + n.tagName.toLowerCase() + '>');
        return;
      }
      var tag = BLOCKS[n.tagName] ? n.tagName.toLowerCase() : 'p', body = inline(n).trim();
      if (body && body !== '<br>') blocks.push('<' + tag + '>' + body.replace(/(<br>)+$/, '') + '</' + tag + '>');
    });
    return '\n' + blocks.join('\n') + '\n';
  }

  /* create(value, onChange, refs) -> element. refs = {articles: [[slug, title]], provinces: [[slug, name]], charts: [name]} */
  function create(value, onChange, refs) {
    var ed = h('div', { class: 'rte-area', contenteditable: 'true', role: 'textbox', 'aria-multiline': 'true', 'aria-label': 'Contenu de l’article', spellcheck: 'true' });
    var src = h('textarea', { class: 'rte-src code', rows: '22', 'aria-label': 'Code HTML', hidden: true });
    ed.appendChild(read(value));
    var mode = 'rich';
    function emit() { onChange(mode === 'rich' ? write(ed) : src.value); }
    ed.addEventListener('input', emit);
    src.addEventListener('input', emit);
    ed.addEventListener('paste', function (ev) {  // paste as cleaned HTML (Word, web pages…) or plain text
      ev.preventDefault();
      var d = ev.clipboardData, html = d.getData('text/html');
      if (html) { insertNodes(read(html)); }
      else document.execCommand('insertText', false, d.getData('text/plain'));
      emit();
    });
    ed.addEventListener('keydown', function (ev) {
      if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'k') { ev.preventDefault(); link(); }
    });
    function insertNodes(frag) {
      var sel = getSelection();
      if (!sel.rangeCount || !ed.contains(sel.anchorNode)) { ed.appendChild(frag); return; }
      var r = sel.getRangeAt(0); r.deleteContents(); var last = frag.lastChild; r.insertNode(frag);
      if (last) { r.setStartAfter(last); r.collapse(true); sel.removeAllRanges(); sel.addRange(r); }
    }
    function cmd(c, v) { ed.focus(); document.execCommand(c, false, v); emit(); refresh(); }
    function block(tag) { cmd('formatBlock', '<' + tag + '>'); }
    var saved = null;
    function keep() { var sel = getSelection(); saved = sel.rangeCount && ed.contains(sel.anchorNode) ? sel.getRangeAt(0).cloneRange() : null; }
    function restore() { ed.focus(); if (saved) { var sel = getSelection(); sel.removeAllRanges(); sel.addRange(saved); } }
    function link() {
      keep();
      var url = prompt('Adresse du lien (https://…, tel:… ou mailto:…) :', 'https://');
      if (!url) return; if (!safeHref(url)) { alert('Le lien doit commencer par https://, tel:, mailto: ou /'); return; }
      restore(); if (getSelection().isCollapsed) { insertNodes(h('a', { href: url }, [url])); emit(); } else cmd('createLink', url);
    }
    // internal link / chart picker
    var pick = h('div', { class: 'rte-pick', hidden: true });
    function picker(kind) {
      keep();
      var opts = kind === 'chart' ? (refs.charts || []).map(function (c) { return [c, c]; }) : kind === 'p' ? refs.provinces || [] : refs.articles || [];
      var sel = h('select', {}, opts.map(function (o) { return h('option', { value: o[0], text: o[1] + (o[1] !== o[0] ? ' (' + o[0] + ')' : '') }); }));
      var txt = h('input', { type: 'text', placeholder: 'Texte du lien (facultatif)' });
      var r = getSelection(); if (r.rangeCount && ed.contains(r.anchorNode)) txt.value = r.toString();
      pick.replaceChildren(h('b', { text: kind === 'chart' ? 'Insérer un graphique' : kind === 'p' ? 'Lien vers une province' : 'Lien vers un article' }), sel,
        kind === 'chart' ? null : txt,
        h('button', { type: 'button', class: 'primary', text: 'Insérer', onclick: function () {
          restore();
          if (kind === 'chart') {
            var c = chip('chart', sel.value), sl = getSelection(), at = sl.rangeCount ? sl.anchorNode : null;
            while (at && at.parentNode !== ed) at = at.parentNode;
            if (at && at !== ed) ed.insertBefore(c, at.nextSibling); else ed.appendChild(c);
          } else {
            var label = txt.value.trim() || sel.options[sel.selectedIndex].text.replace(/ \([^)]*\)$/, '');
            insertNodes(chip(kind, sel.value, label)); insertNodes(document.createTextNode(' '));
          }
          pick.hidden = true; emit();
        } }),
        h('button', { type: 'button', text: 'Annuler', onclick: function () { pick.hidden = true; } }));
      pick.hidden = false; sel.focus();
    }
    // image: resized in the browser (max 1600 px wide, JPEG) so pages stay light, then uploaded by refs.upload
    var file = h('input', { type: 'file', accept: 'image/jpeg,image/png,image/webp', hidden: true });
    file.addEventListener('change', function () {
      var f = file.files[0]; file.value = ''; if (!f) return;
      if (!refs.upload) { alert('Envoi d’images indisponible.'); return; }
      var alt = (prompt('Description de l’image pour les personnes aveugles (obligatoire) :') || '').trim();
      if (!alt) { alert('Ajoutez une description pour insérer l’image.'); return; }
      var cap = (prompt('Légende sous l’image (facultatif, ex. source ou crédit photo) :') || '').trim();
      var url = URL.createObjectURL(f), im = new Image();
      im.onload = function () {
        var W = Math.min(1600, im.naturalWidth), H = Math.round(im.naturalHeight * W / im.naturalWidth), c = h('canvas');
        c.width = W; c.height = H; var g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.drawImage(im, 0, 0, W, H);
        URL.revokeObjectURL(url);
        c.toBlob(function (blob) {
          var base = f.name.replace(/\.[^.]*$/, '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'image';
          var name = base + '-' + Date.now().toString(36) + '.jpg';
          imgBtn.disabled = true; imgBtn.textContent = '…';
          refs.upload(blob, name).then(function (src) {
            BLOB[src] = URL.createObjectURL(blob);
            restore(); var fig = figure(src, alt, W, H, cap), sl = getSelection(), at = sl.rangeCount ? sl.anchorNode : null;
            while (at && at.parentNode !== ed) at = at.parentNode;
            if (at && at !== ed) ed.insertBefore(fig, at.nextSibling); else ed.appendChild(fig);
            emit();
          }, function (e) { alert('Échec de l’envoi de l’image : ' + e.message); }).then(function () { imgBtn.disabled = false; imgBtn.textContent = '🖼'; });
        }, 'image/jpeg', 0.85);
      };
      im.onerror = function () { URL.revokeObjectURL(url); alert('Image illisible.'); };
      im.src = url;
    });
    function toggleFull() {
      var on = !wrap.classList.contains('full');
      wrap.classList.toggle('full', on); document.body.classList.toggle('rte-open', on);
      fullBtn.classList.toggle('on', on); fullBtn.setAttribute('aria-pressed', String(on));
      if (on) ed.focus();
    }
    function toggleSource() {
      if (mode === 'rich') { src.value = write(ed); mode = 'src'; src.hidden = false; ed.hidden = true; }
      else { ed.replaceChildren(read(src.value)); mode = 'rich'; src.hidden = true; ed.hidden = false; }
      bar.querySelectorAll('button[data-rich]').forEach(function (b) { b.disabled = mode !== 'rich'; });
      srcBtn.classList.toggle('on', mode === 'src');
    }
    function btn(label, title, fn, extra) {
      var b = h('button', Object.assign({ type: 'button', title: title, 'aria-label': title, 'data-rich': '1', text: label }, extra || {}));
      b.addEventListener('mousedown', function (ev) { ev.preventDefault(); });  // keep the text selection
      b.addEventListener('click', fn);
      return b;
    }
    var fmtSel = h('select', { 'aria-label': 'Style du paragraphe', 'data-rich': '1', class: 'rte-fmt' }, [['p', 'Paragraphe'], ['h2', 'Titre'], ['h3', 'Sous-titre'], ['blockquote', 'Citation']].map(function (o) { return h('option', { value: o[0], text: o[1] }); }));
    fmtSel.addEventListener('change', function () { block(fmtSel.value); });
    var imgBtn = btn('🖼', 'Insérer une image', function () { keep(); file.click(); });
    var fullBtn = h('button', { type: 'button', text: '⛶', title: 'Plein écran (Échap pour sortir)', 'aria-label': 'Plein écran', 'aria-pressed': 'false', class: 'rte-srcbtn', onclick: toggleFull });
    var srcBtn = h('button', { type: 'button', text: '</>', title: 'Code HTML', 'aria-label': 'Afficher le code HTML', class: 'rte-srcbtn', onclick: toggleSource });
    var bar = h('div', { class: 'rte-bar', role: 'toolbar', 'aria-label': 'Mise en forme' }, [
      fmtSel, h('span', { class: 'sep' }),
      btn('B', 'Gras (Ctrl+B)', function () { cmd('bold'); }, { class: 'b' }),
      btn('I', 'Italique (Ctrl+I)', function () { cmd('italic'); }, { class: 'i' }),
      h('span', { class: 'sep' }),
      btn('•', 'Liste à puces', function () { cmd('insertUnorderedList'); }),
      btn('1.', 'Liste numérotée', function () { cmd('insertOrderedList'); }),
      h('span', { class: 'sep' }),
      btn('🔗', 'Lien externe (Ctrl+K)', link),
      btn('↪ Article', 'Lien vers un article du site', function () { picker('a'); }),
      btn('↪ Province', 'Lien vers une province', function () { picker('p'); }),
      btn('📊', 'Insérer un graphique', function () { picker('chart'); }), imgBtn,
      btn('✕ Lien', 'Retirer le lien', function () { cmd('unlink'); }),
      h('span', { class: 'sp' }),
      btn('↶', 'Annuler (Ctrl+Z)', function () { cmd('undo'); }), btn('↷', 'Rétablir (Ctrl+Y)', function () { cmd('redo'); }),
      srcBtn, fullBtn]);
    function refresh() {  // show the current block style in the select
      var sel = getSelection(), n = sel.rangeCount ? sel.anchorNode : null;
      while (n && n !== ed && !(n.nodeType === 1 && BLOCKS[n.tagName])) n = n.parentNode;
      if (n && n !== ed && /^(P|H2|H3|BLOCKQUOTE)$/.test(n.tagName)) fmtSel.value = n.tagName.toLowerCase();
    }
    document.addEventListener('selectionchange', function () { if (ed.isConnected && ed.contains(getSelection().anchorNode)) refresh(); });
    var words = h('small', { class: 'rte-count' });
    function count() { var t = (mode === 'rich' ? ed.textContent : src.value.replace(/<[^>]+>/g, ' ')).trim(); var n = t ? t.split(/\s+/).length : 0; words.textContent = n + ' mots · ' + Math.max(1, Math.round(n / 220)) + ' min de lecture'; }
    ed.addEventListener('input', count); src.addEventListener('input', count); count();
    var wrap = h('div', { class: 'rte' }, [bar, pick, ed, src, words, file]);
    wrap.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && wrap.classList.contains('full')) { ev.preventDefault(); toggleFull(); } });
    return wrap;
  }

  window.AdmRich = { create: create, read: read, write: write };
})();
