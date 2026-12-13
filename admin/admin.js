/* Addicto.ca administration.
   The site is static (GitHub Pages): this page edits the JSON content files in the GitHub repository through the
   GitHub API, with a personal access token that stays in this browser. A GitHub Action then rebuilds the pages.
   Visitor statistics come from the GoatCounter API. */
(function () {
  'use strict';
  var REPO = 'mediazza/mega-repo', DEFAULT_BRANCH = 'claude/relaxed-hamilton-uao5e1', API = 'https://api.github.com';
  var app = document.getElementById('app');
  // GitHub Pages cannot send X-Frame-Options / frame-ancestors, so refuse to run inside a frame (clickjacking)
  if (window.top !== window.self) { app.textContent = 'Cette page ne peut pas être affichée dans un cadre.'; try { window.top.location = window.location.href; } catch (e) {} return; }
  var S = { token: null, branch: null, files: {}, sec: null, sel: null };

  var SECTIONS = [
    { id: 'articles', label: 'Articles', file: '_build/data/articles.json', pair: '_build/data/articles_fr.json', key: 'slug',
      title: function (a) { return a.title; },
      help: 'Corps en HTML. Liens internes : [[a:slug|texte]] (article), [[p:slug|texte]] (province), [[t:tool:audit-c|texte]] (outil), graphique : [[chart:nom]]. Titre : 65 caractères max. Description : 70 à 160 caractères.' },
    { id: 'cities', label: 'Ressources par ville', file: '_build/data/cities.json', title: function (v, k) { return k; },
      help: 'Chaque province contient ses villes; chaque ville contient ses ressources (type, nom, téléphone, site, adresse, note EN/FR). Types possibles : voir « Types de ressources ».' },
    { id: 'therapy', label: 'Thérapie longue durée (Québec)', file: '_build/data/therapy.json', key: 'id', title: function (c) { return c.name; },
      help: 'sec : covered, women, indigenous ou notcovered. lat/lon : position sur la carte (ex. 45.50 / -73.57).' },
    { id: 'provinces', label: 'Provinces et territoires', file: '_build/data/provinces.json', pair: '_build/data/provinces_fr.json', key: 'slug', title: function (p) { return p.name; } },
    { id: 'national', label: 'Lignes nationales', file: '_build/data/national.json', pair: '_build/data/national_fr.json', title: function (n) { return n[0]; } },
    { id: 'charts', label: 'Graphiques', file: '_build/data/charts.json', pair: '_build/data/charts_fr.json', title: function (c, k) { return k; },
      help: 'type : hbar, columns ou ranges. La version française ne remplace que les champs qu’elle contient (titre, unité, source…).' },
    { id: 'types', label: 'Types de ressources', file: '_build/data/types.json', title: function (v, k) { return k; } },
    { id: 'clinical', label: 'Contenu clinique', file: '_build/content.json', title: function (v, k) { return k; },
      help: 'Échelles, substances et tables de conversion utilisées par les outils cliniques. Modifiez avec prudence.' },
    { id: 'settings', label: 'Réglages', file: '_build/data/site.json', single: true },
    { id: 'stats', label: 'Statistiques', stats: true }
  ];
  var LABELS = { slug: 'Identifiant (URL)', name: 'Nom', fr: 'Nom en français', fr_name: 'Nom en français', title: 'Titre', desc: 'Description',
    body: 'Contenu (HTML)', cat: 'Catégorie', icon: 'Icône', related: 'Articles liés (identifiants)', stats: 'Chiffres clés', phone: 'Téléphone',
    url: 'Site web', web: 'Site web', addr: 'Adresse', note: 'Note', type: 'Type', res: 'Ressources', auth: 'Autorité de santé', email: 'Courriel',
    hours: 'Heures', clients: 'Clientèle', cost: 'Coûts', cap: 'Places', sex: 'Sexe', stay: 'Durée du séjour', region: 'Région', city: 'Ville',
    drive: 'Temps de route depuis Gatineau', sec: 'Section', lat: 'Latitude', lon: 'Longitude', intro: 'Introduction', access: 'Accès aux services',
    crisis: 'Lignes de crise', oat: 'Traitement par agonistes opioïdes', extra: 'Autres renseignements', abbr: 'Abréviation', kind: 'Genre',
    reviewed: 'Date de révision affichée sur le site', goatcounter: 'Code GoatCounter (ex. « addicto » pour addicto.goatcounter.com)',
    unit: 'Unité', source: 'Source', data: 'Données', labels: 'Libellés', disp: 'Valeurs affichées' };
  var TUPLES = { note: ['English', 'Français'], auth: ['Nom', 'Site web'], stats: ['Valeur', 'Libellé'], data: ['Libellé', 'Valeur'],
    crisis: ['Nom', 'Téléphone', 'Autre contact', 'Description'], national: ['Nom', 'Téléphone', 'Autre contact', 'Description'], types: ['English', 'Français'] };
  var LONG = { body: 1, intro: 1, access: 1, oat: 1, extra: 1, desc: 1, note: 1, cost: 1 };

  // ---------- helpers ----------
  function h(tag, attrs, kids) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      var v = attrs[k];
      if (k === 'class') n.className = v;
      else if (k === 'text') n.textContent = v;
      else if (k.slice(0, 2) === 'on') n.addEventListener(k.slice(2), v);
      else if (v === true) n.setAttribute(k, '');
      else if (v !== false && v != null) n.setAttribute(k, v);
    });
    (kids || []).forEach(function (c) { if (c != null && c !== false) n.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return n;
  }
  function clone(v) { return JSON.parse(JSON.stringify(v)); }
  function blank(v, k) {  // an empty value with the same shape, for "add"; k = field name, so fixed pairs (EN/FR…) keep their slots
    if (typeof v === 'string') return '';
    if (typeof v === 'number') return 0;
    if (typeof v === 'boolean') return false;
    if (Array.isArray(v)) return TUPLES[k] && v.every(function (x) { return x === null || typeof x !== 'object'; }) ? v.map(function (x) { return blank(x); }) : [];
    if (v && typeof v === 'object') { var o = {}; Object.keys(v).forEach(function (f) { o[f] = blank(v[f], f); }); return o; }
    return null;
  }
  function b64decode(s) { return new TextDecoder().decode(Uint8Array.from(atob(s.replace(/\s/g, '')), function (c) { return c.charCodeAt(0); })); }
  function b64encode(s) {
    var bytes = new TextEncoder().encode(s), bin = '';
    for (var i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return btoa(bin);
  }
  function text(data) { return JSON.stringify(data, null, 1); }  // same layout as the build's json.dump(indent=1), so diffs stay small
  function flash(msg, kind) {
    var f = document.getElementById('flash'); if (!f) return;
    f.className = 'flash ' + (kind || ''); f.textContent = msg; f.hidden = !msg;
  }

  // ---------- GitHub ----------
  function gh(path, opt) {
    opt = opt || {};
    var headers = { Authorization: 'Bearer ' + S.token, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' };
    if (opt.body) headers['Content-Type'] = 'application/json';
    return fetch(API + path, { method: opt.method || 'GET', headers: headers, body: opt.body ? JSON.stringify(opt.body) : undefined, cache: 'no-store' })
      .then(function (r) {
        return r.text().then(function (t) {
          var j = null; try { j = t ? JSON.parse(t) : null; } catch (e) {}
          if (!r.ok) { var err = new Error((j && j.message) || ('HTTP ' + r.status)); err.status = r.status; throw err; }
          return j;
        });
      });
  }
  function enc(p) { return p.split('/').map(encodeURIComponent).join('/'); }
  function load(path, force) {
    if (S.files[path] && !force) return Promise.resolve(S.files[path]);
    return gh('/repos/' + REPO + '/contents/' + enc(path) + '?ref=' + encodeURIComponent(S.branch)).then(function (j) {
      var t = b64decode(j.content);
      S.files[path] = { data: JSON.parse(t), orig: t, sha: j.sha };
      return S.files[path];
    });
  }
  function dirty(path) { var f = S.files[path]; return !!f && text(f.data) !== f.orig; }
  function save(path, message) {
    var f = S.files[path], t = text(f.data);
    if (t === f.orig) return Promise.resolve();
    return gh('/repos/' + REPO + '/contents/' + enc(path), { method: 'PUT', body: { message: message, content: b64encode(t), sha: f.sha, branch: S.branch } })
      .then(function (j) { f.sha = j.content.sha; f.orig = t; });
  }

  // ---------- login ----------
  // ---------- sign-in ----------
  // The GitHub token is the real key. "Utilisateur + mot de passe" encrypts it on this device (PBKDF2 600 000 rounds +
  // AES-GCM, Web Crypto) so the password never appears in the site's public code and the token is never stored in clear.
  var enc8 = new TextEncoder();
  function b64(u8) { return btoa(String.fromCharCode.apply(null, u8)); }
  function unb64(s) { return Uint8Array.from(atob(s), function (c) { return c.charCodeAt(0); }); }
  function vaultKey(user, pass, salt) {
    return crypto.subtle.importKey('raw', enc8.encode(user.trim().toLowerCase() + '\n' + pass), 'PBKDF2', false, ['deriveKey']).then(function (base) {
      return crypto.subtle.deriveKey({ name: 'PBKDF2', salt: salt, iterations: 600000, hash: 'SHA-256' }, base, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
    });
  }
  function lockToken(user, pass, token) {
    var salt = crypto.getRandomValues(new Uint8Array(16)), iv = crypto.getRandomValues(new Uint8Array(12));
    return vaultKey(user, pass, salt).then(function (k) { return crypto.subtle.encrypt({ name: 'AES-GCM', iv: iv }, k, enc8.encode(token)); })
      .then(function (ct) { localStorage.setItem('adm-vault', JSON.stringify({ v: 1, salt: b64(salt), iv: b64(iv), ct: b64(new Uint8Array(ct)) })); });
  }
  function unlockToken(user, pass) {
    var v = JSON.parse(localStorage.getItem('adm-vault'));
    return vaultKey(user, pass, unb64(v.salt)).then(function (k) { return crypto.subtle.decrypt({ name: 'AES-GCM', iv: unb64(v.iv) }, k, unb64(v.ct)); })
      .then(function (pt) { return new TextDecoder().decode(pt); }, function () { throw new Error('Nom d’utilisateur ou mot de passe incorrect.'); });
  }
  function loginView(err, withToken) {
    document.getElementById('logout').hidden = true;
    document.getElementById('who').textContent = '';
    var msg = h('p', { class: 'flash err', hidden: !err, text: err || '' });
    if (localStorage.getItem('adm-vault') && !withToken) {
      var user = h('input', { type: 'text', autocomplete: 'username', required: true, value: 'admin' });
      var pass = h('input', { type: 'password', autocomplete: 'current-password', required: true });
      var btn = h('button', { class: 'primary', type: 'submit', text: 'Se connecter' });
      app.replaceChildren(h('form', { class: 'card login', onsubmit: function (ev) {
        ev.preventDefault(); btn.disabled = true; btn.textContent = 'Vérification…';
        unlockToken(user.value, pass.value).then(function (t) { S.token = t; return start(); })
          .catch(function (e) { S.token = null; loginView(e.message); });
      } }, [h('h1', { text: 'Administration' }), msg,
        h('label', {}, ['Nom d’utilisateur', user]), h('label', {}, ['Mot de passe', pass]), btn,
        h('p', { class: 'small muted' }, [h('a', { href: '#', text: 'Se connecter avec un jeton GitHub', onclick: function (ev) { ev.preventDefault(); loginView('', true); } }), ' · ',
          h('a', { href: '#', text: 'Oublier cet appareil', onclick: function (ev) {
            ev.preventDefault(); if (confirm('Effacer l’identifiant enregistré sur cet appareil? Il faudra le jeton GitHub pour en créer un nouveau.')) { localStorage.removeItem('adm-vault'); loginView(); }
          } })])]));
      pass.focus();
      return;
    }
    var tok = h('input', { type: 'password', id: 'tok', autocomplete: 'off', required: true, placeholder: 'github_pat_…' });
    var br = h('input', { type: 'text', id: 'br', value: localStorage.getItem('adm-branch') || DEFAULT_BRANCH, required: true });
    var nu = h('input', { type: 'text', autocomplete: 'username', value: 'admin' });
    var np = h('input', { type: 'password', autocomplete: 'new-password', minlength: '10' });
    var np2 = h('input', { type: 'password', autocomplete: 'new-password' });
    var form = h('form', { class: 'card login', onsubmit: function (ev) {
      ev.preventDefault();
      if (np.value && np.value !== np2.value) { loginView('Les deux mots de passe ne correspondent pas.', true); return; }
      if (np.value && !nu.value.trim()) { loginView('Choisissez un nom d’utilisateur.', true); return; }
      S.token = tok.value.trim(); S.branch = br.value.trim();
      localStorage.setItem('adm-branch', S.branch);
      var user = nu.value, pass = np.value;
      start().then(function () { if (pass) return lockToken(user, pass, S.token); })
        .catch(function (e) { S.token = null; loginView(e.message, true); });
    } }, [
      h('h1', { text: 'Administration' }),
      h('p', {}, ['Première connexion sur cet appareil : collez un jeton d’accès GitHub. Il n’est envoyé qu’à GitHub. ',
        h('strong', { text: 'Ne partagez jamais ce jeton.' })]),
      h('details', {}, [h('summary', { text: 'Créer un jeton (2 minutes)' }), h('ol', {}, [
        h('li', {}, ['Ouvrez ', h('a', { href: 'https://github.com/settings/personal-access-tokens/new', target: '_blank', rel: 'noopener', text: 'GitHub → Fine-grained token' }), '.']),
        h('li', { text: 'Repository access : « Only select repositories » → ' + REPO + '.' }),
        h('li', { text: 'Permissions → Repository : Contents « Read and write », Actions « Read-only ».' }),
        h('li', { text: 'Choisissez une date d’expiration, générez le jeton et collez-le ici.' })])]),
      msg,
      h('label', {}, ['Jeton GitHub', tok]),
      h('label', {}, ['Branche publiée par GitHub Pages', br]),
      h('fieldset', {}, [h('legend', { text: 'Ensuite, se connecter avec un nom d’utilisateur et un mot de passe (sur cet appareil)' }),
        h('label', {}, ['Nom d’utilisateur', nu]), h('label', {}, ['Mot de passe (10 caractères ou plus)', np]), h('label', {}, ['Confirmer le mot de passe', np2]),
        h('p', { class: 'small muted', text: 'Laissez vide pour ne rien enregistrer. Le jeton est alors oublié à la fermeture de l’onglet.' })]),
      h('button', { class: 'primary', type: 'submit', text: 'Se connecter' })
    ]);
    app.replaceChildren(form);
    tok.focus();
  }
  function start() {
    app.replaceChildren(h('p', { class: 'muted', text: 'Connexion…' }));
    return gh('/repos/' + REPO).then(function (repo) {
      if (repo.permissions && !repo.permissions.push) throw new Error('Ce jeton peut lire le dépôt mais pas le modifier : donnez-lui « Contents : Read and write ».');
      return gh('/repos/' + REPO + '/branches/' + encodeURIComponent(S.branch)).catch(function (e) {
        throw new Error(e.status === 404 ? 'La branche « ' + S.branch + ' » n’existe pas.' : e.message);
      });
    }).then(function () {
      sessionStorage.setItem('adm-token', S.token);  // this tab only; the device login keeps an encrypted copy
      gh('/user').then(function (u) { document.getElementById('who').textContent = u.login; }).catch(function () {});
      document.getElementById('logout').hidden = false;
      shell();
      open(location.hash.slice(1) || 'articles');
    }, function (e) {
      if (e.status === 401) throw new Error('Jeton refusé par GitHub (invalide ou expiré).');
      if (e.status === 404) throw new Error('Dépôt introuvable avec ce jeton : vérifiez qu’il donne accès à ' + REPO + '.');
      throw e;
    });
  }
  document.getElementById('logout').addEventListener('click', function () {
    if (anyDirty() && !confirm('Des modifications ne sont pas publiées. Se déconnecter quand même?')) return;
    sessionStorage.removeItem('adm-token');
    S.token = null; S.files = {}; loginView();
  });

  // ---------- layout ----------
  function shell() {
    var nav = h('nav', { class: 'side' }, SECTIONS.map(function (s) {
      return h('a', { href: '#' + s.id, 'data-id': s.id, text: s.label, onclick: function (ev) { ev.preventDefault(); open(s.id); } });
    }).concat([h('hr'), h('a', { href: 'https://github.com/' + REPO + '/actions', target: '_blank', rel: 'noopener', text: 'Publications (GitHub) ↗' }), h('p', { id: 'build', class: 'muted small' })]));
    app.replaceChildren(h('div', { class: 'layout' }, [nav, h('section', { id: 'main', class: 'main' })]));
    buildStatus();
  }
  function anyDirty() { return Object.keys(S.files).some(dirty); }
  function open(id) {
    var sec = SECTIONS.filter(function (s) { return s.id === id; })[0] || SECTIONS[0];
    if (S.sec && S.sec !== sec && secDirty(S.sec) && !confirm('Des modifications de « ' + S.sec.label + ' » ne sont pas publiées. Changer de section quand même? (Elles restent en mémoire jusqu’à la fermeture de la page.)')) return;
    S.sec = sec; S.sel = null;
    history.replaceState(null, '', '#' + sec.id);
    [].forEach.call(document.querySelectorAll('.side a[data-id]'), function (a) { a.classList.toggle('on', a.dataset.id === sec.id); });
    var main = document.getElementById('main');
    main.replaceChildren(h('p', { class: 'muted', text: 'Chargement…' }));
    if (sec.stats) return statsView(main);
    Promise.all([load(sec.file), sec.pair ? load(sec.pair) : null]).then(function () { sectionView(main); },
      function (e) { main.replaceChildren(h('p', { class: 'flash err', text: 'Impossible de charger : ' + e.message })); });
  }
  function secDirty(sec) { return !sec.stats && (dirty(sec.file) || (!!sec.pair && dirty(sec.pair))); }
  window.addEventListener('beforeunload', function (ev) { if (anyDirty()) { ev.preventDefault(); ev.returnValue = ''; } });

  // ---------- collections ----------
  function items(sec) {  // [{k, v, label}] for a list or a dict root
    var d = S.files[sec.file].data;
    if (Array.isArray(d)) return d.map(function (v, i) { return { k: i, v: v, label: String(sec.title(v, i) || '(sans titre)') }; });
    return Object.keys(d).map(function (k) { return { k: k, v: d[k], label: String(sec.title(d[k], k) || k) }; });
  }
  function pairOf(sec, k) {  // the French object that goes with item k, or undefined
    if (!sec.pair) return undefined;
    var p = S.files[sec.pair].data, d = S.files[sec.file].data;
    if (Array.isArray(p)) return { obj: p, key: k };
    return { obj: p, key: Array.isArray(d) ? d[k][sec.key] : k };
  }

  function sectionView(main) {
    var sec = S.sec, list, q, pane, drawList, drawPane;
    var status = h('span', { class: 'status' });
    var pub = h('button', { class: 'primary', type: 'button', text: 'Publier', onclick: publish });
    var undo = h('button', { type: 'button', text: 'Annuler les modifications', onclick: function () {
      if (!confirm('Revenir à la version publiée?')) return;
      Promise.all([load(sec.file, true), sec.pair ? load(sec.pair, true) : null]).then(function () { S.sel = null; sectionView(main); flash(''); });
    } });
    function refresh() { var d = secDirty(sec); status.textContent = d ? 'Modifications non publiées' : 'À jour'; status.classList.toggle('dirty', d); pub.disabled = !d; undo.disabled = !d; }
    S.refresh = refresh;
    var head = h('div', { class: 'head' }, [h('h1', { text: sec.label }), h('span', { class: 'sp' }), status, undo, pub]);
    var kids = [head, h('p', { id: 'flash', class: 'flash', hidden: true })];
    if (sec.help) kids.push(h('p', { class: 'help', text: sec.help }));
    if (sec.single) {
      kids.push(h('div', { class: 'card' }, [objEditor(S.files[sec.file].data)]));
      kids.push(h('p', { class: 'help', text: 'Après avoir publié un code GoatCounter, le site compte les visites (sans témoins) et la page Confidentialité l’indique automatiquement.' }));
    } else {
      list = h('div', { class: 'list' }); q = h('input', { type: 'search', placeholder: 'Rechercher…', oninput: function () { drawList(); } });
      pane = h('div', { class: 'pane' });
      kids.push(h('div', { class: 'split' }, [h('div', { class: 'col' }, [h('div', { class: 'row' }, [q, h('button', { type: 'button', text: '+ Nouveau', onclick: add })]), list]), pane]));
      drawList = function () {
        var t = q.value.trim().toLowerCase();
        list.replaceChildren.apply(list, items(sec).filter(function (it) { return !t || (it.label + ' ' + it.k).toLowerCase().indexOf(t) >= 0; }).map(function (it) {
          return h('button', { type: 'button', class: 'item' + (S.sel === it.k ? ' on' : ''), onclick: function () { S.sel = it.k; drawList(); drawPane(); } },
            [h('span', { text: it.label }), typeof it.k === 'string' && it.k !== it.label ? h('small', { text: it.k }) : null]);
        }));
      };
      drawPane = function () {
        if (S.sel == null) { pane.replaceChildren(h('p', { class: 'muted', text: 'Choisissez un élément à gauche, ou « + Nouveau ».' })); return; }
        var d = S.files[sec.file].data, v = d[S.sel], pr = pairOf(sec, S.sel);
        var del = h('button', { type: 'button', class: 'danger', text: 'Supprimer', onclick: remove });
        var cols = [h('div', { class: 'card' }, [sec.pair ? h('h2', { text: 'English' }) : null, valueEditor(d, S.sel, TUPLES[sec.id], sec.key ? onKey : null)])];
        if (pr) {
          if (pr.obj[pr.key] === undefined) cols.push(h('div', { class: 'card' }, [h('h2', { text: 'Français' }), h('p', { class: 'muted', text: 'Pas de version française.' }),
            h('button', { type: 'button', text: 'Créer la version française', onclick: function () { pr.obj[pr.key] = blank(Object.values(pr.obj)[0], S.sec.id); changed(); drawPane(); } })]));
          else cols.push(h('div', { class: 'card' }, [h('h2', { text: 'Français' }), valueEditor(pr.obj, pr.key, TUPLES[sec.id])]));
        }
        pane.replaceChildren(h('div', { class: 'row end' }, [del]), h('div', { class: 'cols' + (cols.length > 1 ? ' two' : '') }, cols));
      };
      S.redraw = function () { drawList(); };
      drawList(); drawPane();
    }
    main.replaceChildren.apply(main, kids);
    refresh();

    function onKey(oldK, newK) {  // primary key renamed: follow it in the French file and in related links
      if (sec.pair && !Array.isArray(S.files[sec.pair].data)) renameKey(S.files[sec.pair].data, oldK, newK);
      if (sec.id === 'articles') S.files[sec.file].data.forEach(function (a) { a.related = (a.related || []).map(function (r) { return r === oldK ? newK : r; }); });
    }
    function add() {
      var d = S.files[sec.file].data, list = Array.isArray(d), tmpl = list ? d[0] : d[Object.keys(d)[0]];
      var k = null;
      if (!list || sec.key) {
        k = (prompt('Identifiant du nouvel élément (lettres minuscules, chiffres et tirets, ex. « nouveau-centre ») :') || '').trim();
        if (!k) return;
        if (!/^[a-z0-9-]+$/.test(k)) return alert('Identifiant invalide : lettres minuscules, chiffres et tirets seulement.');
        if (list ? d.some(function (x) { return x[sec.key] === k; }) : k in d) return alert('Cet identifiant existe déjà.');
      }
      var v = blank(tmpl, sec.id);
      if (list) { if (sec.key) v[sec.key] = k; d.push(v); S.sel = d.length - 1; } else { d[k] = v; S.sel = k; }
      if (sec.pair) {
        var p = S.files[sec.pair].data;
        if (Array.isArray(p)) p.push(blank(p[0], sec.id)); else p[k] = blank(p[Object.keys(p)[0]], sec.id);
      }
      changed(); drawList(); drawPane();
    }
    function remove() {
      var d = S.files[sec.file].data, it = items(sec).filter(function (x) { return x.k === S.sel; })[0];
      if (!confirm('Supprimer « ' + it.label + ' »' + (sec.pair ? ' (versions anglaise et française)' : '') + '? Le changement sera en ligne après « Publier ».')) return;
      var pr = pairOf(sec, S.sel);
      if (pr) { if (Array.isArray(pr.obj)) pr.obj.splice(pr.key, 1); else delete pr.obj[pr.key]; }
      if (Array.isArray(d)) {
        var gone = d[S.sel][sec.key];
        d.splice(S.sel, 1);
        if (sec.id === 'articles') d.forEach(function (a) { a.related = (a.related || []).filter(function (r) { return r !== gone; }); });
      } else delete d[S.sel];
      S.sel = null; changed(); drawList(); drawPane();
    }
    function publish() {
      pub.disabled = true; flash('Vérification…');
      Promise.all(DATA_FILES.map(function (f) { return load(f); })).then(function () {
        var errs = validate(sec).concat(crossCheck(sec));
        if (errs.length) { refresh(); flash('À corriger avant de publier : ' + errs.slice(0, 12).join(' · ') + (errs.length > 12 ? ' · (+' + (errs.length - 12) + ')' : ''), 'err'); return; }
        send();
      }, function (e) { refresh(); flash('Vérification impossible : ' + e.message, 'err'); });
    }
    function send() {
      flash('Publication…');
      var msg = 'Admin : mise à jour de « ' + sec.label + ' »';
      save(sec.file, msg).then(function () { return sec.pair ? save(sec.pair, msg + ' (FR)') : null; }).then(function () {
        refresh(); flash('Publié. Le site sera à jour dans 1 à 3 minutes.', 'ok'); setTimeout(buildStatus, 15000);
      }, function (e) {
        refresh();
        flash(e.status === 409 ? 'Le fichier a changé ailleurs entre-temps. Copiez vos modifications, cliquez « Annuler les modifications » puis recommencez.' : 'Échec de la publication : ' + e.message, 'err');
      });
    }
  }
  // Links between files that the build (_build/build_site.py) relies on. Files of the section being saved are checked as
  // edited; the others as published, since only this section is saved.
  var DATA_FILES = ['articles', 'articles_fr', 'charts', 'charts_fr', 'provinces', 'provinces_fr', 'cities', 'types'].map(function (n) { return '_build/data/' + n + '.json'; });
  // article and province keys the site's own templates link to (grep "article:" and "quebec" in build_site.py)
  var REQUIRED_ARTICLES = ['addiction-recovery-and-relapse', 'addiction-treatment-options', 'alcohol-use-disorder', 'alcohol-withdrawal-symptoms',
    'benzodiazepine-dependence-and-tapering', 'choosing-residential-therapy-quebec', 'methadone-treatment', 'naloxone-overdose-response',
    'opioid-crisis-in-canada', 'opioid-withdrawal-timeline', 'suboxone-buprenorphine-treatment'];
  var REQUIRED_PROVINCES = ['quebec', 'ontario'];
  function crossCheck(sec) {
    var e = [], mine = [sec.file, sec.pair];
    function get(n) { var f = '_build/data/' + n + '.json', x = S.files[f]; return mine.indexOf(f) >= 0 ? x.data : JSON.parse(x.orig); }
    var A = get('articles'), AF = get('articles_fr'), C = get('charts'), CF = get('charts_fr'), P = get('provinces'), PF = get('provinces_fr'), CI = get('cities'), TY = get('types');
    var aSlugs = {}, pSlugs = {};
    A.forEach(function (a) { aSlugs[a.slug] = 1; });
    P.forEach(function (p) { pSlugs[p.slug] = 1; });
    REQUIRED_ARTICLES.forEach(function (k) { if (!aSlugs[k]) e.push('l’article « ' + k + ' » est utilisé par les pages du site : modifiez-le au lieu de le supprimer ou de le renommer'); });
    REQUIRED_PROVINCES.forEach(function (k) { if (!pSlugs[k]) e.push('la province « ' + k + ' » est utilisée par les pages du site'); });
    A.forEach(function (a) {
      [[a.body, 'EN'], [AF[a.slug] && AF[a.slug].body, 'FR']].forEach(function (b) {
        String(b[0] || '').replace(/\[\[(a|p|chart):([^\]|]+)/g, function (m, t, k) {
          if (t === 'a' && !aSlugs[k]) e.push(a.slug + ' (' + b[1] + ') : lien vers l’article inconnu « ' + k + ' »');
          if (t === 'p' && !pSlugs[k]) e.push(a.slug + ' (' + b[1] + ') : lien vers la province inconnue « ' + k + ' »');
          if (t === 'chart' && !(C[k] && CF[k] && CF[k].source)) e.push(a.slug + ' (' + b[1] + ') : graphique « ' + k + ' » manquant (ou sans source en français)');
        });
      });
    });
    P.forEach(function (p) {
      if (!PF[p.slug]) e.push('province « ' + p.slug + ' » : version française manquante');
      if (!CI[p.slug]) e.push('province « ' + p.slug + ' » : aucune entrée dans « Ressources par ville »');
    });
    Object.keys(CI).forEach(function (pk) {
      if (!pSlugs[pk]) e.push('« Ressources par ville » : province inconnue « ' + pk + ' »');
      var seen = {};
      (CI[pk] || []).forEach(function (c) {
        if (!/^[a-z0-9-]+$/.test(c.slug || '')) e.push(pk + ' : identifiant de ville invalide « ' + c.slug + ' »');
        if (seen[c.slug]) e.push(pk + ' : ville en double « ' + c.slug + ' »'); seen[c.slug] = 1;
        (c.res || []).forEach(function (r) { if (!TY[r.type]) e.push(pk + '/' + c.slug + ' : type de ressource inconnu « ' + r.type + ' » (voir « Types de ressources »)'); });
      });
    });
    return e;
  }
  function renameKey(obj, oldK, newK) {  // keeps the key order
    if (oldK === newK || !(oldK in obj)) return;
    var keys = Object.keys(obj), vals = keys.map(function (k) { return obj[k]; });
    keys.forEach(function (k) { delete obj[k]; });
    keys.forEach(function (k, i) { obj[k === oldK ? newK : k] = vals[i]; });
  }
  function changed() { if (S.refresh) S.refresh(); }

  function validate(sec) {
    var e = [], d = S.files[sec.file].data;
    if (sec.key && Array.isArray(d)) {
      var seen = {};
      d.forEach(function (x) {
        var k = x[sec.key];
        if (!/^[a-z0-9-]+$/.test(k || '')) e.push('identifiant invalide « ' + k + ' »');
        if (seen[k]) e.push('identifiant en double « ' + k + ' »'); seen[k] = 1;
      });
    }
    if (sec.id === 'articles') {
      var fr = S.files[sec.pair].data, frSeen = {};
      d.forEach(function (a) {
        (a.related || []).forEach(function (r) { if (!seen[r]) e.push(a.slug + ' : article lié inconnu « ' + r + ' »'); });
        [[a, 'EN'], [fr[a.slug], 'FR']].forEach(function (p) {
          var x = p[0]; if (!x) return e.push(a.slug + ' : version française manquante');
          if (!x.title || x.title.length > 65) e.push(a.slug + ' (' + p[1] + ') : titre de 1 à 65 caractères (' + (x.title || '').length + ')');
          if (!x.desc || x.desc.length < 70 || x.desc.length > 160) e.push(a.slug + ' (' + p[1] + ') : description de 70 à 160 caractères (' + (x.desc || '').length + ')');
        });
        var fs = fr[a.slug] && fr[a.slug].slug;
        if (fs) { if (!/^[a-z0-9-]+$/.test(fs)) e.push('identifiant FR invalide « ' + fs + ' »'); if (frSeen[fs]) e.push('identifiant FR en double « ' + fs + ' »'); frSeen[fs] = 1; }
      });
    }
    if (sec.id === 'settings' && !/^[a-z0-9-]{0,50}$/.test(d.goatcounter || '')) e.push('code GoatCounter : lettres minuscules, chiffres et tirets seulement');
    // same rules as the build (check_links): links must be http(s), article HTML may not contain scripts or frames
    [S.files[sec.file].data, sec.pair && S.files[sec.pair].data].forEach(function (root) { if (root) walk(root, ''); });
    function walk(v, where) {
      if (Array.isArray(v)) { v.forEach(function (x, i) { walk(x, where + '[' + i + ']'); }); if (/\.auth$/.test(where) && v[1] && !/^https?:\/\/\S+$/.test(v[1])) e.push(where + ' : le lien doit commencer par https://'); return; }
      if (!v || typeof v !== 'object') return;
      Object.keys(v).forEach(function (k) {
        var x = v[k], at = where + '.' + k;
        if (typeof x === 'string' && x) {
          if (k === 'url' && !/^https?:\/\/[^\s"'<>]+$/.test(x)) e.push(at + ' : le lien doit commencer par https://');
          if (k === 'web' && !/^(https?:\/\/)?[A-Za-z0-9.-]+\.[A-Za-z]{2,}(\/[^\s"'<>]*)?$/.test(x)) e.push(at + ' : adresse web invalide');
          if (k === 'email' && !/^[^\s@<>"']+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/.test(x)) e.push(at + ' : courriel invalide');
          if (k === 'body' && /<\s*(script|iframe|object|embed|form|meta|base|link)\b|\son\w+\s*=|javascript:/i.test(x)) e.push(at + ' : HTML interdit (script, iframe, formulaire, on…=, javascript:)');
        }
        walk(x, at);
      });
    }
    return e;
  }

  // ---------- value editors (edit the data in place) ----------
  function label(k) { return LABELS[k] || String(k); }
  function summaryOf(v) {
    if (Array.isArray(v)) return v.filter(function (x) { return typeof x === 'string'; })[0] || (v.length + ' éléments');
    if (v && typeof v === 'object') return v.name || v.title || v.slug || v.id || Object.values(v).filter(function (x) { return typeof x === 'string' && x; })[0] || '…';
    return String(v);
  }
  function valueEditor(parent, k, tuple, onKey) {
    var v = parent[k];
    if (Array.isArray(v)) return arrEditor(v, k, tuple);
    if (v && typeof v === 'object') return objEditor(v, onKey);
    return primEditor(parent, k, onKey);
  }
  function objEditor(o, onKey) {
    return h('div', { class: 'obj' }, Object.keys(o).map(function (k) {
      var v = o[k], prim = v === null || typeof v !== 'object';
      return h(prim ? 'label' : 'div', { class: 'field' + (prim ? '' : ' nested') }, [h('span', { class: 'lab', text: label(k) }), valueEditor(o, k, TUPLES[k], onKey && k === S.sec.key ? onKey : null)]);
    }));
  }
  function primEditor(parent, k, onKey) {
    var v = parent[k], n;
    if (typeof v === 'boolean') {
      n = h('input', { type: 'checkbox', onchange: function () { parent[k] = n.checked; changed(); } }); n.checked = v;
    } else if (typeof v === 'number') {
      n = h('input', { type: 'number', step: 'any', value: v, oninput: function () { parent[k] = n.value === '' ? 0 : Number(n.value); changed(); } });
    } else {
      var s = v == null ? '' : String(v), long = k === 'body' || LONG[k] || s.length > 90 || s.indexOf('\n') >= 0;
      var set = function () { parent[k] = (v === null && n.value === '') ? null : n.value; changed(); };
      if (long) {
        n = h('textarea', { rows: k === 'body' ? 22 : Math.min(8, Math.max(2, Math.ceil(s.length / 80))), class: k === 'body' ? 'code' : '', oninput: set });
        n.value = s;
      } else n = h('input', { type: 'text', value: s, oninput: set });
      if (onKey) {
        var old = s;
        n.addEventListener('change', function () { onKey(old, n.value); old = n.value; if (S.redraw) S.redraw(); changed(); });
      }
      if (k === 'title' || k === 'desc') {  // live length hint for SEO fields
        var c = h('small', { class: 'count' });
        var upd = function () { var L = n.value.length, ok = k === 'title' ? L <= 65 : L >= 70 && L <= 160; c.textContent = L + (k === 'title' ? ' / 65' : ' (70–160)'); c.classList.toggle('bad', !ok); };
        n.addEventListener('input', upd); upd();
        return h('span', { class: 'withcount' }, [n, c]);
      }
    }
    return n;
  }
  function arrEditor(arr, k, tuple) {
    var box = h('div', { class: 'arr' });
    var isTuple = tuple && arr.length === tuple.length && arr.every(function (x) { return x === null || typeof x !== 'object'; });
    function draw() {
      var rows = arr.map(function (v, i) {
        var tools = isTuple ? [] : [
          h('button', { type: 'button', class: 'mini', title: 'Monter', 'aria-label': 'Monter', disabled: i === 0, text: '↑', onclick: function (ev) { ev.preventDefault(); arr.splice(i - 1, 0, arr.splice(i, 1)[0]); changed(); draw(); } }),
          h('button', { type: 'button', class: 'mini', title: 'Descendre', 'aria-label': 'Descendre', disabled: i === arr.length - 1, text: '↓', onclick: function (ev) { ev.preventDefault(); arr.splice(i + 1, 0, arr.splice(i, 1)[0]); changed(); draw(); } }),
          h('button', { type: 'button', class: 'mini danger', title: 'Retirer', 'aria-label': 'Retirer', text: '×', onclick: function (ev) { ev.preventDefault(); if (typeof v !== 'object' || confirm('Retirer « ' + summaryOf(v) + ' »?')) { arr.splice(i, 1); changed(); draw(); } } })];
        if (v !== null && typeof v === 'object') {
          var inner = Array.isArray(v) && tuple && !isTuple ? arrEditor(v, i, tuple) : valueEditor(arr, i, TUPLES[k]);
          if (Array.isArray(v) && tuple && v.length === tuple.length) return h('div', { class: 'tuple-row' }, [inner, h('span', { class: 'tools' }, tools)]);
          return h('details', { class: 'item-d' }, [h('summary', {}, [h('span', { text: summaryOf(v) }), h('span', { class: 'tools' }, tools)]), inner]);
        }
        var ed = primEditor(arr, i);
        return isTuple ? h('label', { class: 'field' }, [h('span', { class: 'lab', text: tuple[i] }), ed]) : h('div', { class: 'prim-row' }, [ed, h('span', { class: 'tools' }, tools)]);
      });
      if (!isTuple) rows.push(h('button', { type: 'button', class: 'add', text: '+ Ajouter', onclick: function (ev) {
        ev.preventDefault(); arr.push(arr.length ? blank(arr[arr.length - 1], k) : ''); changed(); draw();
        var last = box.querySelector(':scope > details:last-of-type'); if (last) last.open = true;
      } }));
      box.replaceChildren.apply(box, rows);
    }
    draw();
    return box;
  }

  // ---------- build status ----------
  function buildStatus() {
    var el = document.getElementById('build'); if (!el) return;
    gh('/repos/' + REPO + '/actions/runs?per_page=1&branch=' + encodeURIComponent(S.branch)).then(function (j) {
      var r = j.workflow_runs && j.workflow_runs[0]; if (!r) { el.textContent = ''; return; }
      var st = r.status !== 'completed' ? '⏳ Mise à jour du site en cours…' : r.conclusion === 'success' ? '✓ Dernière mise à jour réussie' : '✗ Dernière mise à jour échouée';
      el.replaceChildren(h('a', { href: r.html_url, target: '_blank', rel: 'noopener', text: st }), h('br'), new Date(r.updated_at).toLocaleString('fr-CA'));
      if (r.status !== 'completed') setTimeout(buildStatus, 15000);
    }).catch(function () { el.textContent = ''; });  // the token may not have Actions access; the status is optional
  }

  // ---------- statistics (GoatCounter) ----------
  var STATS = [['locations', 'Pays'], ['languages', 'Langues'], ['sizes', 'Appareils (taille d’écran)'], ['browsers', 'Navigateurs'],
    ['systems', 'Systèmes d’exploitation'], ['toprefs', 'Provenance (sites référents)'], ['campaigns', 'Campagnes']];
  function statsView(main) {
    load('_build/data/site.json').then(function (f) {
      var code = (f.data.goatcounter || '').trim();
      if (!/^[a-z0-9-]{0,50}$/.test(code)) code = '';  // never send the API key to a host built from bad data
      var kids = [h('div', { class: 'head' }, [h('h1', { text: 'Statistiques des visiteurs' })])];
      if (!code) {
        kids.push(h('div', { class: 'card' }, [h('h2', { text: 'Activer les statistiques' }), h('ol', {}, [
          h('li', {}, ['Créez un compte gratuit sur ', h('a', { href: 'https://www.goatcounter.com/signup', target: '_blank', rel: 'noopener', text: 'goatcounter.com' }), ' et choisissez un code (ex. « addicto »).']),
          h('li', {}, ['Dans ', h('a', { href: '#settings', onclick: function (ev) { ev.preventDefault(); open('settings'); }, text: 'Réglages' }), ', inscrivez ce code et cliquez « Publier ».']),
          h('li', { text: 'Revenez ici et ajoutez une clé d’API GoatCounter pour voir les chiffres.' })]),
          h('p', { class: 'help', text: 'GoatCounter ne dépose aucun témoin (cookie) et ne conserve pas les adresses IP : pas de bandeau de consentement nécessaire. Il ne fournit pas l’âge ni le sexe des visiteurs.' })]));
        return main.replaceChildren.apply(main, kids);
      }
      var key = localStorage.getItem('adm-gc-key') || '';
      var keyIn = h('input', { type: 'password', value: key, placeholder: 'Clé d’API GoatCounter', autocomplete: 'off' });
      var range = h('select', {}, [['7', '7 derniers jours'], ['30', '30 derniers jours'], ['90', '90 derniers jours'], ['365', '12 derniers mois']].map(function (o) { return h('option', { value: o[0], text: o[1] }); }));
      range.value = '30';
      var out = h('div', { class: 'stats' });
      var go = function () { localStorage.setItem('adm-gc-key', keyIn.value.trim()); stats(code, keyIn.value.trim(), +range.value, out); };
      range.addEventListener('change', go);
      kids.push(h('div', { class: 'card row wrap' }, [keyIn, h('button', { type: 'button', class: 'primary', text: 'Afficher', onclick: go }), range,
        h('a', { href: 'https://' + code + '.goatcounter.com', target: '_blank', rel: 'noopener', text: 'Tableau de bord GoatCounter ↗' })]),
        h('p', { class: 'help' }, ['Clé d’API : GoatCounter → Settings → API → « Read statistics ». Elle reste dans ce navigateur. ',
          'Données anonymes : pays, langue, appareil, navigateur et provenance. L’âge et le sexe ne sont pas recueillis (choix de confidentialité).']), out);
      main.replaceChildren.apply(main, kids);
      if (key) go();
    });
  }
  function stats(code, key, days, out) {
    if (!key) { out.replaceChildren(h('p', { class: 'flash err', text: 'Ajoutez la clé d’API GoatCounter.' })); return; }
    var end = new Date(), startD = new Date(Date.now() - days * 864e5);
    startD.setMinutes(0, 0, 0);
    var iso = function (d) { return d.toISOString().replace(/\.\d+Z$/, 'Z'); };
    var qs = 'start=' + encodeURIComponent(iso(startD)) + '&end=' + encodeURIComponent(iso(end));
    var get = function (p, extra) {
      return fetch('https://' + code + '.goatcounter.com/api/v0/' + p + '?' + qs + (extra || ''), { headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }, cache: 'no-store' })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) throw new Error(j.error || ('HTTP ' + r.status)); return j; }); });
    };
    out.replaceChildren(h('p', { class: 'muted', text: 'Chargement des statistiques…' }));
    get('stats/total').then(function (t) {
      var total = t.total || 0, daily = (t.stats || []).map(function (s) { return [s.day, s.daily || 0]; });
      var max = Math.max.apply(null, daily.map(function (d) { return d[1]; }).concat([1]));
      var chart = h('div', { class: 'daychart', role: 'img', 'aria-label': 'Visiteurs par jour' }, daily.map(function (d) {
        var b = h('span', { title: d[0] + ' : ' + d[1] }); b.style.height = (d[1] / max * 100) + '%'; return b;
      }));
      var best = daily.reduce(function (a, b) { return b[1] > a[1] ? b : a; }, ['', 0]);
      out.replaceChildren(
        h('div', { class: 'kpis' }, [kpi(total.toLocaleString('fr-CA'), 'visiteurs'), kpi(Math.round(total / Math.max(1, days)).toLocaleString('fr-CA'), 'par jour en moyenne'),
          kpi(best[1].toLocaleString('fr-CA'), 'meilleure journée' + (best[0] ? ' (' + best[0] + ')' : ''))]),
        h('div', { class: 'card' }, [h('h2', { text: 'Visiteurs par jour' }), chart]),
        panel('Pages les plus vues', get('stats/hits', '&limit=15').then(function (j) { return (j.hits || []).map(function (x) { return { name: x.path + (x.title ? ' — ' + x.title : ''), count: x.count }; }); }), total));
      var grid = h('div', { class: 'grid' }, STATS.map(function (s) {
        return panel(s[1], get('stats/' + s[0], '&limit=10').then(function (j) { return j.stats || []; }), total);
      }));
      out.appendChild(grid);
    }, function (e) {
      out.replaceChildren(h('p', { class: 'flash err', text: 'GoatCounter a refusé la demande : ' + e.message + '. Vérifiez la clé d’API et le code du site.' }));
    });
  }
  function kpi(n, l) { return h('div', { class: 'kpi card' }, [h('b', { text: n }), h('span', { text: l })]); }
  function panel(title, promise, total) {
    var body = h('div', { class: 'bars' }, [h('p', { class: 'muted', text: '…' })]);
    promise.then(function (rows) {
      if (!rows.length) return body.replaceChildren(h('p', { class: 'muted', text: 'Aucune donnée pour cette période.' }));
      var max = Math.max.apply(null, rows.map(function (r) { return r.count; }).concat([1]));
      body.replaceChildren.apply(body, rows.map(function (r) {
        var bar = h('i'); bar.style.width = (r.count / max * 100) + '%';
        return h('div', { class: 'bar' }, [h('span', { class: 'n', text: r.name || '(inconnu)' }), h('span', { class: 'v', text: r.count + (total ? ' · ' + Math.round(r.count / total * 100) + ' %' : '') }), bar]);
      }));
    }, function (e) { body.replaceChildren(h('p', { class: 'muted', text: 'Indisponible : ' + e.message })); });
    return h('div', { class: 'card' }, [h('h2', { text: title }), body]);
  }

  // ---------- boot ----------
  localStorage.removeItem('adm-token'); localStorage.removeItem('adm-remember');  // clear tokens saved in clear by the first version
  S.token = sessionStorage.getItem('adm-token');
  S.branch = localStorage.getItem('adm-branch') || DEFAULT_BRANCH;
  if (S.token) start().catch(function (e) { S.token = null; sessionStorage.removeItem('adm-token'); loginView(e.message); });
  else loginView();
})();
