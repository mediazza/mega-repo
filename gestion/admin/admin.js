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
    { id: 'dashboard', label: 'Tableau de bord', ico: 'home', dash: true },
    { group: 'Contenu' },
    { id: 'articles', label: 'Articles', ico: 'doc', file: '_build/data/articles.json', pair: '_build/data/articles_fr.json', key: 'slug',
      title: function (a) { return a.title; }, sub: function (a) { return a.cat; },
      view: function (a, fr) { return fr && fr.slug ? '/articles/' + fr.slug + '/' : '/en/articles/' + a.slug + '/'; },
      help: 'Titre : 65 caractères max. Description : 70 à 160 caractères. Utilisez la barre d’outils pour les titres, listes, liens vers d’autres articles et graphiques.' },
    { id: 'cities', label: 'Ressources par ville', ico: 'pin', file: '_build/data/cities.json', title: function (v, k) { return provName(k); },
      sub: function (v) { return v.length + ' villes · ' + v.reduce(function (n, c) { return n + (c.res || []).length; }, 0) + ' ressources'; },
      help: 'Chaque province contient ses villes; chaque ville contient ses ressources. Cliquez une ressource pour la modifier.' },
    { id: 'therapy', label: 'Thérapie longue durée', ico: 'bed', file: '_build/data/therapy.json', key: 'id', title: function (c) { return c.name; },
      sub: function (c) { return [c.city, c.region].filter(Boolean).join(' · '); },
      view: function (c) { return '/provinces/quebec/therapie-long-terme/#c-' + c.id; },
      help: 'Latitude / longitude : position sur la carte (ex. 45.50 / -73.57).' },
    { id: 'provinces', label: 'Provinces et territoires', ico: 'map', file: '_build/data/provinces.json', pair: '_build/data/provinces_fr.json', key: 'slug',
      title: function (p) { return p.name; }, sub: function (p) { return p.abbr; }, view: function (p) { return '/en/provinces/' + p.slug + '/'; } },
    { id: 'national', label: 'Lignes nationales', ico: 'phone', file: '_build/data/national.json', pair: '_build/data/national_fr.json', title: function (n) { return n[0]; }, sub: function (n) { return n[1]; } },
    { group: 'Avancé' },
    { id: 'charts', label: 'Graphiques', ico: 'chart', file: '_build/data/charts.json', pair: '_build/data/charts_fr.json', title: function (c, k) { return c.title || k; }, sub: function (c, k) { return k; },
      help: 'Type : hbar, columns ou ranges. La version française ne remplace que les champs qu’elle contient (titre, unité, source…).' },
    { id: 'types', label: 'Types de ressources', ico: 'tag', file: '_build/data/types.json', title: function (v, k) { return k; }, sub: function (v) { return v[1]; } },
    { id: 'clinical', label: 'Contenu clinique', ico: 'pulse', file: '_build/content.json', title: function (v, k) { return k; },
      help: 'Échelles, substances et tables de conversion utilisées par les outils cliniques. Modifiez avec prudence.' },
    { id: 'settings', label: 'Réglages', ico: 'gear', file: '_build/data/site.json', single: true }
  ];
  var ICO = {  // 24×24 stroke icons
    home: 'M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10', doc: 'M7 3h7l5 5v13H7zM14 3v5h5M10 13h6M10 17h6', pin: 'M12 21s-7-6.5-7-12a7 7 0 0114 0c0 5.5-7 12-7 12zM12 11.5a2.5 2.5 0 100-5 2.5 2.5 0 000 5z',
    bed: 'M3 18V7M3 13h18v5M21 18v-3a3 3 0 00-3-3h-7v1M7 11.5a1.5 1.5 0 100-3 1.5 1.5 0 000 3z', map: 'M9 4L3 6v14l6-2 6 2 6-2V4l-6 2zM9 4v14M15 6v14',
    phone: 'M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2', chart: 'M4 20V4M4 20h16M8 16v-5M12 16V8M16 16v-8',
    tag: 'M3 12V4h8l10 10-8 8zM7.5 8.5h.01', pulse: 'M3 12h4l2-6 4 12 2-6h6', gear: 'M12 15a3 3 0 100-6 3 3 0 000 6zM19 12a7 7 0 00-.1-1.2l2-1.6-2-3.4-2.4 1a7 7 0 00-2-1.2L14 3h-4l-.5 2.6a7 7 0 00-2 1.2l-2.4-1-2 3.4 2 1.6a7 7 0 000 2.4l-2 1.6 2 3.4 2.4-1a7 7 0 002 1.2L10 21h4l.5-2.6a7 7 0 002-1.2l2.4 1 2-3.4-2-1.6c.1-.4.1-.8.1-1.2z',
    ext: 'M14 4h6v6M20 4l-9 9M18 14v6H4V6h6' };
  function icon(name) {
    var n = document.createElementNS('http://www.w3.org/2000/svg', 'svg'), p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    n.setAttribute('viewBox', '0 0 24 24'); n.setAttribute('class', 'ico'); n.setAttribute('aria-hidden', 'true'); p.setAttribute('d', ICO[name] || ''); n.appendChild(p); return n;
  }
  function provName(k) { var f = S.files['_build/data/provinces.json'], p = f && f.data.filter(function (x) { return x.slug === k; })[0]; return p ? p.name : k; }
  // fields with a fixed set of values get a menu instead of free text
  var ENUMS = {
    sec: [['covered', 'Couvert par l’aide sociale'], ['women', 'Femmes'], ['indigenous', 'Premières Nations et Inuits'], ['notcovered', 'Privé (non couvert)']],
    sex: [['Mixte', 'Mixte'], ['Hommes seulement', 'Hommes seulement'], ['Femmes seulement', 'Femmes seulement']],
    kind: [['province', 'Province'], ['territory', 'Territoire']],
    icon: ['chart', 'glass', 'clock', 'pill', 'shield', 'heart', 'brain', 'leaf', 'people', 'pin', 'phone', 'book', 'calc', 'building'].map(function (x) { return [x, x]; }),
    type: function () {
      if (S.sec.id === 'charts') return [['hbar', 'Barres horizontales'], ['columns', 'Colonnes'], ['ranges', 'Plages (min–max)']];
      var t = S.files['_build/data/types.json']; return S.sec.id === 'cities' && t ? Object.keys(t.data).map(function (k) { return [k, k + ' — ' + t.data[k][1]]; }) : null;
    }
  };
  var STAY = ['1 mois et moins', '1 à 3 mois', '3 mois et plus'];
  var SUGGEST = { cat: 1, region: 1, city: 1, unit: 1, hours: 1, drive: 1, cap: 1 };
  var LABELS = { slug: 'Identifiant (URL)', name: 'Nom', fr: 'Nom en français', fr_name: 'Nom en français', title: 'Titre', desc: 'Description',
    body: 'Contenu', cat: 'Catégorie', icon: 'Icône', related: 'Articles liés (identifiants)', stats: 'Chiffres clés', phone: 'Téléphone',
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
      var t = b64decode(j.content), f = S.files[path] = { data: JSON.parse(t), orig: t, sha: j.sha };
      var d = null; try { d = JSON.parse(localStorage.getItem('adm-draft:' + path)); } catch (e) {}
      if (d && !force) {
        if (d.sha === j.sha && d.text !== t && confirm('Des modifications non publiées de « ' + path.split('/').pop() + ' » (' + new Date(d.at).toLocaleString('fr-CA') + ') ont été retrouvées. Les reprendre?')) f.data = JSON.parse(d.text);
        else localStorage.removeItem('adm-draft:' + path);
      }
      if (force) localStorage.removeItem('adm-draft:' + path);
      return f;
    });
  }
  function dirty(path) { var f = S.files[path]; return !!f && text(f.data) !== f.orig; }
  function save(path, message) {
    var f = S.files[path], t = text(f.data);
    if (t === f.orig) return Promise.resolve();
    return gh('/repos/' + REPO + '/contents/' + enc(path), { method: 'PUT', body: { message: message, content: b64encode(t), sha: f.sha, branch: S.branch } })
      .then(function (j) { f.sha = j.content.sha; f.orig = t; try { localStorage.removeItem('adm-draft:' + path); } catch (e) {} });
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
      open(location.hash.slice(1) || 'dashboard');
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
    var nav = h('nav', { class: 'side', 'aria-label': 'Sections' }, SECTIONS.map(function (s) {
      if (s.group) return h('p', { class: 'side-g', text: s.group });
      return h('a', { href: '#' + s.id, 'data-id': s.id, onclick: function (ev) { ev.preventDefault(); open(s.id); } }, [icon(s.ico), h('span', { text: s.label }), h('i', { class: 'dot', title: 'Modifications non publiées' })]);
    }).concat([h('hr'), h('a', { href: '/', target: '_blank', rel: 'noopener' }, [icon('ext'), h('span', { text: 'Voir le site' })]),
      h('a', { href: 'https://github.com/' + REPO + '/actions', target: '_blank', rel: 'noopener' }, [icon('ext'), h('span', { text: 'Publications (GitHub)' })]), h('p', { id: 'build', class: 'muted small' })]));
    app.replaceChildren(h('div', { class: 'layout' }, [nav, h('section', { id: 'main', class: 'main' })]), h('div', { id: 'toasts', class: 'toasts', 'aria-live': 'polite' }));
    buildStatus();
  }
  function toast(msg, kind) {
    var t = h('div', { class: 'toast ' + (kind || ''), text: msg }), box = document.getElementById('toasts');
    if (!box) return; box.appendChild(t); setTimeout(function () { t.classList.add('out'); setTimeout(function () { t.remove(); }, 400); }, kind === 'err' ? 8000 : 3500);
  }
  function markNav() { SECTIONS.forEach(function (s) { var a = document.querySelector('.side a[data-id="' + s.id + '"]'); if (a && s.file) a.classList.toggle('dirty', secDirty(s)); }); }
  function anyDirty() { return Object.keys(S.files).some(dirty); }
  function open(id) {
    var sec = SECTIONS.filter(function (s) { return s.id === id && !s.group; })[0] || SECTIONS[0];
    if (S.sec && S.sec !== sec && secDirty(S.sec) && !confirm('Des modifications de « ' + S.sec.label + ' » ne sont pas publiées. Changer de section quand même? (Elles restent en mémoire jusqu’à la fermeture de la page.)')) return;
    S.sec = sec; S.sel = null;
    history.replaceState(null, '', '#' + sec.id);
    [].forEach.call(document.querySelectorAll('.side a[data-id]'), function (a) { a.classList.toggle('on', a.dataset.id === sec.id); });
    var main = document.getElementById('main');
    main.replaceChildren(h('p', { class: 'muted', text: 'Chargement…' }));
    if (sec.dash) return dashboard(main);
    Promise.all([load(sec.file), sec.pair ? load(sec.pair) : null].concat(DATA_FILES.map(function (f) { return load(f); }))).then(function () { sectionView(main); },
      function (e) { main.replaceChildren(h('p', { class: 'flash err', text: 'Impossible de charger : ' + e.message })); });
  }
  function secDirty(sec) { return !!sec.file && (dirty(sec.file) || (!!sec.pair && dirty(sec.pair))); }
  document.addEventListener('keydown', function (ev) {
    if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 's') { ev.preventDefault(); if (S.publish && S.sec && S.sec.file) S.publish(); }
  });
  window.addEventListener('beforeunload', function (ev) { if (anyDirty()) { ev.preventDefault(); ev.returnValue = ''; } });

  // ---------- collections ----------
  function items(sec) {  // [{k, v, label}] for a list or a dict root
    var d = S.files[sec.file].data;
    function sub(v, k) { try { return sec.sub ? String(sec.sub(v, k) || '') : ''; } catch (e) { return ''; } }
    if (Array.isArray(d)) return d.map(function (v, i) { return { k: i, v: v, label: String(sec.title(v, i) || '(sans titre)'), sub: sub(v, i) }; });
    return Object.keys(d).map(function (k) { return { k: k, v: d[k], label: String(sec.title(d[k], k) || k), sub: sub(d[k], k) }; });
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
    function refresh() { var d = secDirty(sec); status.textContent = d ? '● Modifications non publiées' : '✓ À jour'; status.classList.toggle('dirty', d); pub.disabled = !d; undo.disabled = !d; markNav(); }
    S.refresh = refresh; S.publish = function () { if (!pub.disabled) publish(); };
    var count = sec.single ? null : h('span', { class: 'pill', text: String(items(sec).length) });
    var head = h('div', { class: 'head sticky' }, [h('h1', {}, [sec.label + ' ', count]), h('span', { class: 'sp' }), status, undo, pub]);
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
          return h('button', { type: 'button', class: 'item' + (S.sel === it.k ? ' on' : ''), onclick: function () { S.sel = it.k; drawList(); drawPane(); pane.scrollIntoView({ block: 'start', behavior: 'smooth' }); } },
            [h('span', { text: it.label }), it.sub ? h('small', { text: it.sub }) : null]);
        }));
      };
      drawPane = function () {
        if (S.sel == null) { pane.replaceChildren(h('p', { class: 'muted', text: 'Choisissez un élément à gauche, ou « + Nouveau ».' })); return; }
        var d = S.files[sec.file].data, v = d[S.sel], pr = pairOf(sec, S.sel);
        var del = h('button', { type: 'button', class: 'danger', text: 'Supprimer', onclick: remove });
        var url = null; try { url = sec.view ? sec.view(v, pr && pr.obj[pr.key]) : null; } catch (e) {}
        var view = url ? h('a', { class: 'btn', href: url, target: '_blank', rel: 'noopener' }, [icon('ext'), ' Voir sur le site']) : null;
        var title = items(sec).filter(function (x) { return x.k === S.sel; })[0];
        var cols = [h('div', { class: 'card' }, [sec.pair ? h('h2', { text: 'English' }) : null, valueEditor(d, S.sel, TUPLES[sec.id], sec.key ? onKey : null)])];
        if (pr) {
          if (pr.obj[pr.key] === undefined) cols.push(h('div', { class: 'card' }, [h('h2', { text: 'Français' }), h('p', { class: 'muted', text: 'Pas de version française.' }),
            h('button', { type: 'button', text: 'Créer la version française', onclick: function () { pr.obj[pr.key] = blank(Object.values(pr.obj)[0], S.sec.id); changed(); drawPane(); } })]));
          else cols.push(h('div', { class: 'card' }, [h('h2', { text: 'Français' }), valueEditor(pr.obj, pr.key, TUPLES[sec.id])]));
        }
        pane.replaceChildren(h('div', { class: 'pane-head' }, [h('div', {}, [h('h2', { text: title ? title.label : '' }), title && title.sub ? h('small', { class: 'muted', text: title.sub }) : null]), h('span', { class: 'sp' }), view, del]),
          h('div', { class: 'cols' + (cols.length > 1 ? ' two' : '') }, cols));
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
        refresh(); flash(''); toast('Publié ✓ — le site sera à jour dans 1 à 3 minutes.', 'ok'); setTimeout(buildStatus, 15000);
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
  var draftTimer = 0;
  function changed() { if (S.refresh) S.refresh(); clearTimeout(draftTimer); draftTimer = setTimeout(saveDrafts, 600); }
  // unpublished edits survive a closed tab or a crash: kept per file in this browser, tied to the version they started from
  function saveDrafts() {
    Object.keys(S.files).forEach(function (p) {
      var f = S.files[p], t = text(f.data);
      try { if (t !== f.orig) localStorage.setItem('adm-draft:' + p, JSON.stringify({ sha: f.sha, text: t, at: Date.now() })); else localStorage.removeItem('adm-draft:' + p); } catch (e) {}
    });
  }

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
      var v = o[k], prim = v === null || typeof v !== 'object', ed;
      if (k === 'body' && typeof v === 'string' && window.AdmRich) {
        ed = AdmRich.create(v, function (html) { o[k] = html; changed(); }, refs());
        return h('div', { class: 'field wide' }, [h('span', { class: 'lab', text: label(k) }), ed]);
      }
      if (k === 'stay' && typeof v === 'string') return h('fieldset', { class: 'field checks' }, [h('legend', { class: 'lab', text: label(k) })].concat(STAY.map(function (opt) {
        var c = h('input', { type: 'checkbox', onchange: function () {
          var cur = o[k].split(/;\s*/).filter(Boolean).filter(function (x) { return x !== opt; });
          if (c.checked) cur.push(opt);
          o[k] = STAY.filter(function (x) { return cur.indexOf(x) >= 0; }).join('; '); changed();
        } });
        c.checked = v.split(/;\s*/).indexOf(opt) >= 0;
        return h('label', { class: 'chk' }, [c, ' ' + opt]);
      })));
      if (k === 'related' && Array.isArray(v)) return h('div', { class: 'field wide' }, [h('span', { class: 'lab', text: label(k) }), relatedEditor(o, k)]);
      var wide = !prim || LONG[k] || (typeof v === 'string' && v.length > 60);
      return h(prim ? 'label' : 'div', { class: 'field' + (prim ? '' : ' nested') + (wide ? ' wide' : '') }, [h('span', { class: 'lab', text: label(k) }), valueEditor(o, k, TUPLES[k], onKey && k === S.sec.key ? onKey : null)]);
    }));
  }
  function refs() {  // what the article editor can link to
    function d(n) { var f = S.files['_build/data/' + n + '.json']; return f ? f.data : null; }
    var A = d('articles') || [], P = d('provinces') || [], C = d('charts') || {};
    return { articles: A.map(function (a) { return [a.slug, a.title]; }), provinces: P.map(function (p) { return [p.slug, p.name]; }), charts: Object.keys(C) };
  }
  function relatedEditor(o, k) {  // chips + a menu of the other articles
    var box = h('div', { class: 'chips-ed' });
    function draw() {
      var all = refs().articles, title = {}; all.forEach(function (a) { title[a[0]] = a[1]; });
      var sel = h('select', { 'aria-label': 'Ajouter un article lié' }, [h('option', { value: '', text: '+ Ajouter un article lié…' })].concat(all.filter(function (a) { return o[k].indexOf(a[0]) < 0 && a[0] !== o.slug; }).map(function (a) { return h('option', { value: a[0], text: a[1] }); })));
      sel.addEventListener('change', function () { if (sel.value) { o[k].push(sel.value); changed(); draw(); } });
      box.replaceChildren.apply(box, o[k].map(function (slug, i) {
        return h('span', { class: 'chip-x' }, [title[slug] || slug, h('button', { type: 'button', 'aria-label': 'Retirer ' + (title[slug] || slug), text: '×', onclick: function () { o[k].splice(i, 1); changed(); draw(); } })]);
      }).concat([sel]));
    }
    draw();
    return box;
  }
  function primEditor(parent, k, onKey) {
    var v = parent[k], n;
    if (typeof v === 'boolean') {
      n = h('input', { type: 'checkbox', onchange: function () { parent[k] = n.checked; changed(); } }); n.checked = v;
    } else if (typeof v === 'number') {
      n = h('input', { type: 'number', step: 'any', value: v, oninput: function () { parent[k] = n.value === '' ? 0 : Number(n.value); changed(); } });
    } else {
      var s = v == null ? '' : String(v), long = LONG[k] || s.length > 90 || s.indexOf('\n') >= 0;
      var set = function () { parent[k] = (v === null && n.value === '') ? null : n.value; changed(); };
      var opts = typeof ENUMS[k] === 'function' ? ENUMS[k]() : ENUMS[k];
      if (opts && typeof k === 'string') {
        if (s && !opts.some(function (o) { return o[0] === s; })) opts = opts.concat([[s, s]]);
        n = h('select', { onchange: set }, (s ? [] : [h('option', { value: '', text: '— choisir —' })]).concat(opts.map(function (o) { return h('option', { value: o[0], text: o[1] }); })));
        n.value = s;
      } else if (long) {
        n = h('textarea', { rows: Math.min(8, Math.max(2, Math.ceil(s.length / 80))), oninput: set });
        n.value = s;
      } else {
        var type = k === 'email' ? 'email' : k === 'phone' ? 'tel' : k === 'url' ? 'url' : 'text';
        n = h('input', { type: type, value: s, oninput: set, placeholder: k === 'url' ? 'https://…' : k === 'phone' ? '819-555-0123' : null });
        if (SUGGEST[k]) {  // offer the values already used elsewhere in this section
          var id = 'dl-' + k, vals = {}, dl = document.getElementById(id);
          (function walk(x) { if (Array.isArray(x)) x.forEach(walk); else if (x && typeof x === 'object') Object.keys(x).forEach(function (f) { if (f === k && typeof x[f] === 'string' && x[f]) vals[x[f]] = 1; else walk(x[f]); }); })(S.files[S.sec.file].data);
          if (!dl) { dl = h('datalist', { id: id }); document.body.appendChild(dl); }
          dl.replaceChildren.apply(dl, Object.keys(vals).sort().map(function (x) { return h('option', { value: x }); }));
          n.setAttribute('list', id);
        }
      }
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

  // ---------- dashboard: content overview + visitor statistics (GoatCounter API) ----------
  var RANGES = [[7, '7 jours'], [30, '30 jours'], [90, '90 jours'], [365, '12 mois']];
  function dashboard(main) {
    main.replaceChildren(h('p', { class: 'muted', text: 'Chargement…' }));
    Promise.all(DATA_FILES.concat(['_build/data/site.json', '_build/data/therapy.json']).map(function (f) { return load(f); })).then(function () {
      var days = +(localStorage.getItem('adm-range') || 30);
      var code = (S.files['_build/data/site.json'].data.goatcounter || '').trim();
      if (!/^[a-z0-9-]{0,50}$/.test(code)) code = '';  // never send the API key to a host built from bad data
      var seg = h('div', { class: 'segctl', role: 'group', 'aria-label': 'Période' }, RANGES.map(function (r) {
        return h('button', { type: 'button', class: r[0] === days ? 'on' : '', 'aria-pressed': String(r[0] === days), text: r[1], onclick: function () {
          days = r[0]; localStorage.setItem('adm-range', days);
          [].forEach.call(seg.children, function (b) { var on = b === this; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); }, this);
          statsBox.classList.add('loading'); visitStats(code, days, statsBox);
        } });
      }));
      var statsBox = h('div', { class: 'statsbox' });
      main.replaceChildren(
        h('div', { class: 'head' }, [h('div', {}, [h('h1', { text: 'Tableau de bord' }), h('p', { class: 'muted', text: 'Addicto.ca · ' + new Date().toLocaleDateString('fr-CA', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }) })]), h('span', { class: 'sp' }), code ? seg : null]),
        contentTiles(), statsBox,
        h('div', { class: 'grid2' }, [healthCard(), activityCard()]));
      visitStats(code, days, statsBox);
    }, function (e) { main.replaceChildren(h('p', { class: 'flash err', text: 'Impossible de charger : ' + e.message })); });
  }
  function D(n) { return S.files['_build/data/' + n + '.json'].data; }
  function contentTiles() {
    var cities = D('cities'), nCities = 0, nRes = 0;
    Object.keys(cities).forEach(function (k) { nCities += cities[k].length; cities[k].forEach(function (c) { nRes += (c.res || []).length; }); });
    return h('div', { class: 'tiles' }, [['articles', D('articles').length, 'Articles', 'doc'], ['cities', nCities, 'Villes', 'pin'], ['cities', nRes, 'Ressources locales', 'phone'],
      ['therapy', D('therapy').length, 'Centres de thérapie', 'bed']].map(function (t) {
      return h('a', { class: 'tile', href: '#' + t[0], onclick: function (ev) { ev.preventDefault(); open(t[0]); } }, [icon(t[3]), h('b', { text: String(t[1]) }), h('span', { text: t[2] })]);
    }));
  }
  function healthCard() {  // things worth a look, each a link to its section
    var cities = D('cities'), noPhone = 0, noAddr = 0, A = D('articles'), AF = D('articles_fr'), T = D('therapy');
    Object.keys(cities).forEach(function (k) { cities[k].forEach(function (c) { (c.res || []).forEach(function (r) { if (!r.phone) noPhone++; if (!r.addr) noAddr++; }); }); });
    var seo = A.filter(function (a) { var f = AF[a.slug] || {}; return [a, f].some(function (x) { return !x.title || x.title.length > 65 || !x.desc || x.desc.length < 70 || x.desc.length > 160; }); }).length;
    var rows = [
      [noPhone, 'ressources sans téléphone', 'cities'], [noAddr, 'ressources sans adresse', 'cities'],
      [T.filter(function (c) { return !c.phone; }).length, 'centres de thérapie sans téléphone', 'therapy'],
      [T.filter(function (c) { return !c.addr; }).length, 'centres de thérapie sans adresse', 'therapy'],
      [A.filter(function (a) { return !AF[a.slug]; }).length, 'articles sans version française', 'articles'],
      [seo, 'articles avec titre ou description hors limites', 'articles']];
    return h('div', { class: 'card' }, [h('h2', { text: 'À vérifier' }), h('ul', { class: 'health' }, rows.map(function (r) {
      return h('li', { class: r[0] ? 'warn' : 'ok' }, [h('b', { text: r[0] ? String(r[0]) : '✓' }), h('a', { href: '#' + r[2], text: r[1], onclick: function (ev) { ev.preventDefault(); open(r[2]); } })]);
    }))]);
  }
  function activityCard() {
    var list = h('ul', { class: 'activity' }, [h('li', { class: 'muted', text: 'Chargement…' })]);
    gh('/repos/' + REPO + '/commits?per_page=7&path=_build/data&sha=' + encodeURIComponent(S.branch)).then(function (cs) {
      list.replaceChildren.apply(list, cs.map(function (c) {
        var who = c.author ? c.author.login : c.commit.author.name, when = ago(new Date(c.commit.author.date));
        return h('li', {}, [h('a', { href: c.html_url, target: '_blank', rel: 'noopener', text: c.commit.message.split('\n')[0] }), h('small', { class: 'muted', text: who + ' · ' + when })]);
      }));
    }).catch(function () { list.replaceChildren(h('li', { class: 'muted', text: 'Historique indisponible.' })); });
    return h('div', { class: 'card' }, [h('h2', { text: 'Modifications récentes' }), list]);
  }
  function ago(d) {
    var m = Math.round((Date.now() - d) / 60000);
    return m < 1 ? 'à l’instant' : m < 60 ? 'il y a ' + m + ' min' : m < 1440 ? 'il y a ' + Math.round(m / 60) + ' h' : 'il y a ' + Math.round(m / 1440) + ' j';
  }

  function visitStats(code, days, box) {
    if (!code) {
      box.replaceChildren(h('div', { class: 'card' }, [h('h2', { text: 'Activer les statistiques des visiteurs' }), h('ol', {}, [
        h('li', {}, ['Créez un compte gratuit sur ', h('a', { href: 'https://www.goatcounter.com/signup', target: '_blank', rel: 'noopener', text: 'goatcounter.com' }), ' et choisissez un code (ex. « addicto »).']),
        h('li', {}, ['Dans ', h('a', { href: '#settings', onclick: function (ev) { ev.preventDefault(); open('settings'); }, text: 'Réglages' }), ', inscrivez ce code et publiez.']),
        h('li', { text: 'Revenez ici et ajoutez une clé d’API GoatCounter.' })])]));
      return;
    }
    var key = localStorage.getItem('adm-gc-key') || '';
    if (!key) {
      var keyIn = h('input', { type: 'password', placeholder: 'Clé d’API GoatCounter', autocomplete: 'off' });
      box.replaceChildren(h('div', { class: 'card' }, [h('h2', { text: 'Connecter les statistiques' }),
        h('p', { class: 'help' }, ['Sur ', h('a', { href: 'https://' + code + '.goatcounter.com/user/api', target: '_blank', rel: 'noopener', text: code + '.goatcounter.com → User → API' }), ', créez une clé avec « Read statistics » et collez-la ici. Elle reste dans ce navigateur.']),
        h('div', { class: 'row' }, [keyIn, h('button', { type: 'button', class: 'primary', text: 'Connecter', onclick: function () { if (keyIn.value.trim()) { localStorage.setItem('adm-gc-key', keyIn.value.trim()); visitStats(code, days, box); } } })])]));
      return;
    }
    var now = new Date(), start = new Date(now - days * 864e5); start.setMinutes(0, 0, 0);
    var pstart = new Date(start - days * 864e5);
    function iso(d) { return d.toISOString().replace(/\.\d+Z$/, 'Z'); }
    function get(p, extra, from, to) {
      var qs = 'start=' + encodeURIComponent(iso(from || start)) + '&end=' + encodeURIComponent(iso(to || now)) + (extra || '');
      return fetch('https://' + code + '.goatcounter.com/api/v0/' + p + '?' + qs, { headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }, cache: 'no-store' })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { if (!r.ok) { var e = new Error(j.error || ('HTTP ' + r.status)); e.status = r.status; throw e; } return j; }); });
    }
    function daily(t) { return (t.stats || []).map(function (x) { return [x.day, x.daily || 0]; }); }
    Promise.all([get('stats/total'), get('stats/total', '', pstart, start).catch(function () { return null; })]).then(function (r) {
      var cur = r[0], prev = r[1], total = cur.total || 0, ptotal = prev ? prev.total || 0 : null, series = daily(cur), pseries = prev ? daily(prev) : null;
      var best = series.reduce(function (a, b) { return b[1] > a[1] ? b : a; }, ['', 0]);
      var avg = total / Math.max(1, series.length || days), pavg = ptotal == null ? null : ptotal / Math.max(1, (pseries || []).length || days);
      var devBox = h('div', { class: 'muted', text: '…' }), langBox = h('div', { class: 'muted', text: '…' });
      var mobileTile = stat('Sur mobile', '…', null, null);
      var chart = h('div', { class: 'chart' });
      box.classList.remove('loading');
      box.replaceChildren(
        h('div', { class: 'kpis' }, [stat('Visiteurs', AdmCharts.fmt(total), delta(total, ptotal), series.map(function (d) { return d[1]; })),
          stat('Par jour en moyenne', AdmCharts.fmt(avg), delta(avg, pavg), null),
          stat('Meilleure journée', AdmCharts.fmt(best[1]), null, null, best[0] ? new Date(best[0] + 'T12:00').toLocaleDateString('fr-CA', { day: 'numeric', month: 'long' }) : ''),
          mobileTile]),
        h('div', { class: 'card' }, [h('div', { class: 'card-h' }, [h('h2', { text: 'Visiteurs par jour' }), h('span', { class: 'muted small', text: 'comparé à la période précédente' })]), chart]),
        h('div', { class: 'grid3' }, [
          panel('Pages les plus vues', get('stats/hits', '&limit=8').then(function (j) { return (j.hits || []).map(function (x) { return { name: x.title || x.path, sub: x.path, href: x.path, count: x.count }; }); }), total, { link: true }),
          panel('Provenance', get('stats/toprefs', '&limit=8').then(function (j) { return (j.stats || []).map(function (x) { return { name: x.name || 'Accès direct', count: x.count }; }); }), total),
          panel('Pays', get('stats/locations', '&limit=8').then(function (j) { return j.stats || []; }), total),
          panel('Provinces canadiennes', get('stats/locations/CA', '&limit=13').then(function (j) { return j.stats || []; }), total),
          h('div', { class: 'card' }, [h('h2', { text: 'Appareils' }), devBox]),
          h('div', { class: 'card' }, [h('h2', { text: 'Langue du navigateur' }), langBox]),
          panel('Navigateurs', get('stats/browsers', '&limit=6').then(function (j) { return j.stats || []; }), total),
          panel('Systèmes', get('stats/systems', '&limit=6').then(function (j) { return j.stats || []; }), total)]),
        h('p', { class: 'help' }, ['Statistiques anonymes (GoatCounter, sans témoins). L’âge et le sexe ne sont pas recueillis. ',
          h('a', { href: 'https://' + code + '.goatcounter.com', target: '_blank', rel: 'noopener', text: 'Tableau de bord complet ↗' }), ' · ',
          h('a', { href: '#', text: 'Changer la clé d’API', onclick: function (ev) { ev.preventDefault(); localStorage.removeItem('adm-gc-key'); visitStats(code, days, box); } })]));
      AdmCharts.area(chart, { current: series, previous: pseries, names: ['Cette période', 'Période précédente'], label: 'Visiteurs par jour' });
      get('stats/sizes', '&limit=10').then(function (j) {
        var g = { Mobile: 0, Tablette: 0, Ordinateur: 0, Autre: 0 };
        (j.stats || []).forEach(function (x) { var n = (x.id || '') + ' ' + (x.name || ''); g[/phone/i.test(n) ? 'Mobile' : /tablet/i.test(n) ? 'Tablette' : /monitor|computer|desktop|laptop/i.test(n) ? 'Ordinateur' : 'Autre'] += x.count; });
        var rows = ['Mobile', 'Tablette', 'Ordinateur', 'Autre'].filter(function (k) { return g[k]; }).map(function (k) { return { name: k, count: g[k], other: k === 'Autre' }; });
        devBox.replaceChildren(rows.length ? AdmCharts.segBar(rows) : h('p', { class: 'muted', text: 'Aucune donnée.' }));
        var all = rows.reduce(function (a, r) { return a + r.count; }, 0);
        mobileTile.replaceWith(stat('Sur mobile', all ? Math.round(g.Mobile / all * 100) + ' %' : '–', null, null, 'des visiteurs'));
      }).catch(function (e) { devBox.textContent = 'Indisponible : ' + e.message; });
      get('stats/languages', '&limit=10').then(function (j) {
        var g = { Français: 0, Anglais: 0, Autre: 0 };
        (j.stats || []).forEach(function (x) { var n = (x.id || '') + ' ' + (x.name || ''); g[/^fr|french|fran/i.test(n) ? 'Français' : /^en|english|anglais/i.test(n) ? 'Anglais' : 'Autre'] += x.count; });
        var rows = ['Français', 'Anglais', 'Autre'].filter(function (k) { return g[k]; }).map(function (k) { return { name: k, count: g[k], other: k === 'Autre' }; });
        langBox.replaceChildren(rows.length ? AdmCharts.segBar(rows) : h('p', { class: 'muted', text: 'Aucune donnée.' }));
      }).catch(function (e) { langBox.textContent = 'Indisponible : ' + e.message; });
    }, function (e) {
      box.classList.remove('loading');
      box.replaceChildren(h('div', { class: 'card' }, [h('p', { class: 'flash err', text: 'GoatCounter a refusé la demande : ' + e.message + (e.status === 401 || e.status === 403 ? ' (clé d’API invalide)' : '') }),
        h('button', { type: 'button', text: 'Changer la clé d’API', onclick: function () { localStorage.removeItem('adm-gc-key'); visitStats(code, days, box); } })]));
    });
  }
  function delta(cur, prev) {
    if (prev == null) return null;
    if (!prev) return cur ? { text: 'nouveau', cls: 'up' } : null;
    var p = (cur - prev) / prev * 100;
    return { text: (p >= 0 ? '▲ ' : '▼ ') + Math.abs(Math.round(p)) + ' %', cls: p >= 0 ? 'up' : 'down', title: 'par rapport à la période précédente' };
  }
  function stat(labelTxt, value, d, spark, note) {
    return h('div', { class: 'kpi card' }, [h('span', { class: 'kpi-l', text: labelTxt }), h('b', { text: value }),
      h('div', { class: 'kpi-f' }, [d ? h('span', { class: 'delta ' + d.cls, text: d.text, title: d.title || '' }) : null, note ? h('span', { class: 'muted', text: note }) : null, d ? h('span', { class: 'muted', text: 'vs période préc.' }) : null]),
      spark && spark.length > 1 ? AdmCharts.spark(spark) : null]);
  }
  function panel(title, promise, total, opts) {
    var body = h('div', {}, [h('p', { class: 'muted', text: '…' })]);
    promise.then(function (rows) { body.replaceChildren(AdmCharts.meters(rows, total, opts)); }, function (e) { body.replaceChildren(h('p', { class: 'muted', text: 'Indisponible : ' + e.message })); });
    return h('div', { class: 'card' }, [h('h2', { text: title }), body]);
  }

  // ---------- boot ----------
  localStorage.removeItem('adm-token'); localStorage.removeItem('adm-remember');  // clear tokens saved in clear by the first version
  S.token = sessionStorage.getItem('adm-token');
  S.branch = localStorage.getItem('adm-branch') || DEFAULT_BRANCH;
  if (S.token) start().catch(function (e) { S.token = null; sessionStorage.removeItem('adm-token'); loginView(e.message); });
  else loginView();
})();
