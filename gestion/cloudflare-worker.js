// Cloudflare Worker : statistiques Cloudflare Web Analytics pour le tableau de bord d'Addicto.ca.
// L'API de Cloudflare refuse les appels faits depuis un navigateur ; le tableau de bord passe donc par ce Worker.
//
// MISE EN PLACE (une seule fois, gratuit) :
//  1. dash.cloudflare.com → Web Analytics → « Add a site » → addicto.ca → Done.
//     Dans « Manage site », copiez le token du code JS (32 caractères) → Admin → Réglages → « Jeton Cloudflare ».
//  2. Identifiant du compte : page d'accueil du compte Cloudflare → menu « ⋯ » du compte → « Copy account ID ».
//  3. Clé d'API : My Profile → API Tokens → Create Token → Create Custom Token.
//     Permissions : Account › Account Analytics › Read et Account › Workers Scripts › Read. Créez-la et copiez-la (elle ne s'affiche qu'une fois).
//  4. Workers & Pages → Create → Create Worker → nommez-le (ex. addicto-stats) → Deploy → Edit code.
//     Remplacez tout le code par ce fichier → Deploy.
//  5. Le Worker → Settings → Variables and Secrets → Add :
//       CF_ACCOUNT_ID  (Text)   = l'identifiant de l'étape 2
//       CF_API_TOKEN   (Secret) = la clé de l'étape 3
//       CF_SITE_TAG    (Text, facultatif) = seulement si ce compte Cloudflare suit plusieurs sites
//       CF_SITE_WORKER (Text, facultatif) = nom du Worker du site, « addicto-site » par défaut
//  6. Copiez l'adresse du Worker (https://addicto-stats.VOTRE-COMPTE.workers.dev)
//     → Admin → Réglages → « Adresse du Worker de statistiques » → Publier.
//
// Sécurité : seul un jeton GitHub qui peut modifier le dépôt obtient une réponse. Le tableau de bord envoie
// son jeton GitHub ; le Worker demande à GitHub s'il peut modifier le dépôt et ne le conserve jamais.
// La clé Cloudflare reste dans le Worker (secret) et n'est jamais envoyée au navigateur.

const REPO = 'mediazza/mega-repo';
const ORIGIN = 'https://addicto.ca';
const CHUNK_DAYS = 31;  // one GraphQL query covers at most this many days
const LISTS = { pages: 'requestPath', refs: 'refererHost', countries: 'countryName', devices: 'deviceType', browsers: 'userAgentBrowser', systems: 'userAgentOS' };

export default {
  async fetch(req, env) {
    const cors = { 'Access-Control-Allow-Origin': ORIGIN, 'Access-Control-Allow-Headers': 'Authorization', 'Access-Control-Allow-Methods': 'GET', 'Access-Control-Max-Age': '86400', Vary: 'Origin' };
    const out = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { ...cors, 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } });
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    if (req.method !== 'GET') return out({ error: 'GET seulement' }, 405);

    const tok = (req.headers.get('Authorization') || '').replace(/^Bearer\s+/i, '');
    if (!/^(github_pat_|gh[pousr]_)[A-Za-z0-9_]{20,255}$/.test(tok)) return out({ error: 'jeton GitHub manquant' }, 401);
    const g = await fetch('https://api.github.com/repos/' + REPO, { headers: { Authorization: 'Bearer ' + tok, 'User-Agent': 'addicto-stats-worker', Accept: 'application/vnd.github+json' } });
    const repo = g.ok ? await g.json() : null;
    if (!repo || !repo.permissions || !repo.permissions.push) return out({ error: 'accès refusé : ce jeton GitHub ne peut pas modifier le site' }, 403);

    const account = String(env.CF_ACCOUNT_ID || '').trim(), site = String(env.CF_SITE_TAG || '').trim();
    if (!/^[0-9a-f]{32}$/i.test(account)) return out({ error: 'CF_ACCOUNT_ID manquant ou invalide dans les réglages du Worker' }, 500);
    if (site && !/^[0-9a-f]{32}$/i.test(site)) return out({ error: 'CF_SITE_TAG invalide dans les réglages du Worker' }, 500);
    if (!env.CF_API_TOKEN) return out({ error: 'CF_API_TOKEN manquant dans les réglages du Worker' }, 500);

    const params = new URL(req.url).searchParams;
    if (params.has('deploy')) {  // latest publication of the site Worker, for the admin's status line
      const script = String(env.CF_SITE_WORKER || 'addicto-site').trim();
      if (!/^[a-z0-9-]{1,63}$/.test(script)) return out({ error: 'CF_SITE_WORKER invalide' }, 500);
      const r = await fetch(`https://api.cloudflare.com/client/v4/accounts/${account}/workers/scripts/${script}/deployments`, { headers: { Authorization: 'Bearer ' + env.CF_API_TOKEN } });
      const j = await r.json().catch(() => ({}));
      const d = j.result && j.result.deployments && j.result.deployments[0];
      if (!r.ok || !d) return out({ error: 'publication introuvable' + (j.errors && j.errors[0] ? ' : ' + j.errors[0].message : '') }, 502);
      return out({ stage: 'deploy', status: 'success', at: d.created_on, url: `https://dash.cloudflare.com/${account}/workers/services/view/${script}/production/deployments` });
    }
    const days = Math.min(184, Math.max(1, parseInt(params.get('days'), 10) || 30));
    const end = new Date(), start = new Date(end - days * 864e5), pstart = new Date(start - days * 864e5);
    const state = { visits: true, extra: true };
    async function gql(query) {
      const r = await fetch('https://api.cloudflare.com/client/v4/graphql', { method: 'POST', headers: { Authorization: 'Bearer ' + env.CF_API_TOKEN, 'Content-Type': 'application/json' }, body: JSON.stringify({ query }) });
      const j = await r.json().catch(() => ({}));
      if (!r.ok || (j.errors && j.errors.length)) throw new Error((j.errors && j.errors[0] && j.errors[0].message) || ('Cloudflare HTTP ' + r.status));
      return j.data.viewer.accounts[0] || {};
    }
    function query(from, to, withLists) {
      // values are built here and checked above, so inlining them in the query is safe
      const f = `{datetime_geq: "${from.toISOString()}", datetime_lt: "${to.toISOString()}"${site ? `, siteTag: "${site}"` : ''}}`;
      const set = `rumPageloadEventsAdaptiveGroups(filter: ${f}`;
      let q = `series: ${set}, limit: 200, orderBy: [date_ASC]) { count ${state.visits ? 'sum { visits }' : ''} dimensions { date } }`;
      if (withLists) for (const [k, dim] of Object.entries(LISTS)) q += `\n${k}: ${set}, limit: 25, orderBy: [count_DESC]) { count dimensions { name: ${dim} } }`;
      if (withLists && state.extra) {  // for the Audience page: every page (sections, languages, provinces) and the hour of each view
        q += `\npaths: ${set}, limit: 1000, orderBy: [count_DESC]) { count dimensions { name: requestPath } }`;
        q += `\nhours: ${set}, limit: 1000, orderBy: [datetimeHour_ASC]) { count dimensions { datetimeHour } }`;
      }
      return `{ viewer { accounts(filter: {accountTag: "${account}"}) { ${q} } } }`;
    }
    async function run(from, to, withLists) {
      try { return await gql(query(from, to, withLists)); }
      catch (e) {  // older schemas have no visit count: fall back to page views only
        if (state.visits && /visits/i.test(e.message)) { state.visits = false; return run(from, to, withLists); }
        if (state.extra && withLists && /datetimeHour|limit/i.test(e.message)) { state.extra = false; return run(from, to, withLists); }
        throw e;
      }
    }
    function chunks(from, to) {
      const c = [];
      for (let a = from; a < to; a = new Date(Math.min(to, a.getTime() + CHUNK_DAYS * 864e5))) c.push([a, new Date(Math.min(to, a.getTime() + CHUNK_DAYS * 864e5))]);
      return c;
    }
    async function period(from, to, withLists) {
      const res = [], errors = [];
      const parts = chunks(from, to);
      res.push(await run(parts[0][0], parts[0][1], withLists).catch(e => { errors.push(e.message); return null; }));  // settles state.visits first
      (await Promise.all(parts.slice(1).map(p => run(p[0], p[1], withLists).catch(e => { errors.push(e.message); return null; })))).forEach(r => res.push(r));
      const ok = res.filter(Boolean);
      if (!ok.length) throw new Error(errors[0] || 'aucune donnée');
      const byDay = {};
      for (let d = new Date(from); d <= to; d = new Date(d.getTime() + 864e5)) byDay[d.toISOString().slice(0, 10)] = [0, 0];
      const lists = {}, paths = {}, hours = {};
      for (const r of ok) {
        for (const x of r.series || []) { const k = x.dimensions.date; byDay[k] = byDay[k] || [0, 0]; byDay[k][0] += x.count; byDay[k][1] += (x.sum && x.sum.visits) || 0; }
        if (withLists) for (const k of Object.keys(LISTS)) {
          lists[k] = lists[k] || {};
          for (const x of r[k] || []) { const n = x.dimensions.name || ''; lists[k][n] = (lists[k][n] || 0) + x.count; }
        }
        for (const x of r.paths || []) paths[x.dimensions.name || '/'] = (paths[x.dimensions.name || '/'] || 0) + x.count;
        for (const x of r.hours || []) hours[x.dimensions.datetimeHour] = (hours[x.dimensions.datetimeHour] || 0) + x.count;
      }
      const series = Object.keys(byDay).sort().map(k => [k, byDay[k][0], byDay[k][1]]);
      const o = { views: series.reduce((a, s) => a + s[1], 0), visits: state.visits ? series.reduce((a, s) => a + s[2], 0) : null, series, partial: errors.length > 0 };
      for (const k of Object.keys(lists)) o[k] = Object.entries(lists[k]).sort((a, b) => b[1] - a[1]).slice(0, 10);
      if (withLists && state.extra) { o.paths = Object.entries(paths).sort((a, b) => b[1] - a[1]).slice(0, 1000); o.hours = Object.entries(hours).sort(); }
      return o;
    }
    try {
      const current = await period(start, end, true);
      const previous = await period(pstart, start, false).catch(() => null);  // may be older than the 6 months Cloudflare keeps
      return out({ v: 2, days, visits: state.visits, current, previous });
    } catch (e) {
      return out({ error: 'Cloudflare : ' + e.message }, 502);
    }
  },
};
