"""Generate the Addicto.ca website, in French (default, at the root) and English (under /en/).

Run from the repo root:  python3 _build/build_site.py
- Clinical content (scales, substances, conversion tables) comes from content.json (bilingual).
- Site content (provinces, cities, articles, charts, therapy centres, settings): data/*.json, editable from /gestion/admin/.
- Article title cards: assets/img/<slug>.svg is drawn here; the JPEG for social previews (assets/covers/) by the admin.
- Real article photos (optional, replace the title card): drop assets/photos/<english-article-slug>.jpg (1200x630) and rebuild.
- Folders starting with "_" are not published by GitHub Pages (Jekyll), so this folder stays private.
"""
import hashlib, json, os, re, html, sys, shutil, unicodedata
from urllib.parse import quote
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "_build"))
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def load(name):  # site content, edited by hand or from /gestion/admin/
    return json.load(open(os.path.join(DATA, name + ".json"), encoding="utf-8"))


SITE_CFG = load("site")
REVIEWED = SITE_CFG["reviewed"]
CF = SITE_CFG.get("cf_beacon", "").strip().lower()  # Cloudflare Web Analytics site token (visitor statistics); empty = no tracking
assert re.fullmatch(r"([0-9a-f]{32})?", CF), "site.json cf_beacon must be the 32-character Cloudflare Web Analytics token"
assert re.fullmatch(r"(https://[a-z0-9-]+(\.[a-z0-9-]+)*\.workers\.dev/?)?", SITE_CFG.get("stats_url", "")), "site.json stats_url must be a https://….workers.dev address"
CF_SCRIPT, CF_CONNECT = (" https://static.cloudflareinsights.com", "; connect-src https://cloudflareinsights.com") if CF else ("", "")


def check_links(v, where="data"):
    """Content can be edited from /gestion/admin/: refuse link values that could run code or point to an odd scheme."""
    if isinstance(v, dict):
        for k, x in v.items():
            if isinstance(x, str) and x:
                if k == "url":
                    assert re.fullmatch(r"https?://[^\s\"'<>]+", x), f"{where}.{k}: links must start with https:// ({x!r})"
                elif k == "web":
                    assert re.fullmatch(r"(https?://)?[A-Za-z0-9.-]+\.[A-Za-z]{2,}(/[^\s\"'<>]*)?", x), f"{where}.{k}: not a web address ({x!r})"
                elif k == "email":
                    assert re.fullmatch(r"[^\s@<>\"']+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", x), f"{where}.{k}: not an email address ({x!r})"
            check_links(x, f"{where}.{k}")
    elif isinstance(v, list):
        for i, x in enumerate(v):
            check_links(x, f"{where}[{i}]")
        if len(v) == 2 and all(isinstance(x, str) for x in v) and where.endswith(".auth") and v[1]:
            assert re.fullmatch(r"https?://\S+", v[1]), f"{where}: health authority link must start with https://"

# site.js loads the beacon from this token, except on the owner's devices (flag set by opening the admin)
CF_TAG = f"""\n<meta name="cf-beacon" content="{CF}">""" if CF else ""
PROVINCES, P_FR, NATIONAL, NATIONAL_FR = load("provinces"), load("provinces_fr"), load("national"), load("national_fr")
ARTICLES, A_FR, CHARTS, CHARTS_FR = load("articles"), load("articles_fr"), load("charts"), load("charts_fr")
CITIES, TYPES, CENTRES = load("cities"), load("types"), load("therapy")
PORTAGE = load("portage")  # Portage's programs, as Portage sent them (Dec 2026): its own page, and each program on the city page nearest to it
import qc_outline as QCO

SITE, BRAND, EMAIL = "https://addicto.ca", "Addicto.ca", "egcamarketing@gmail.com"
C = json.load(open(os.path.join(ROOT, "_build", "content.json"), encoding="utf-8"))
TODAY = date.today().isoformat()
L = "fr"  # current language while generating

for _n, _d in (("cities", CITIES), ("therapy", CENTRES), ("provinces", PROVINCES), ("provinces_fr", P_FR), ("articles", ARTICLES), ("articles_fr", A_FR)):
    check_links(_d, _n)
check_links(PORTAGE, "portage")
for _p in PORTAGE:
    assert re.fullmatch(r"https://[^\s\"'<>]+", _p["url_fr"]), f"portage {_p['id']}: url_fr must start with https://"
    assert _p["city"] in [c["slug"] for c in CITIES[_p["prov"]]], f"portage {_p['id']}: unknown city {_p['prov']}/{_p['city']}"
for _a in ARTICLES:  # "checked on" date shown on each article: the day its facts were last checked against its sources
    assert re.fullmatch(r"(\d{4}-\d{2}-\d{2})?", _a.get("checked", "")), f"articles.json {_a['slug']}: checked must be a date like 2026-12-14"
    for _s in _a.get("sources", []) + A_FR.get(_a["slug"], {}).get("sources", []):
        assert isinstance(_s, dict) and _s.get("title") and _s.get("url"), f"articles {_a['slug']}: each source needs a title and a url"
# the admin refuses to delete articles the templates link to; keep its list in step with this file
_src = open(__file__, encoding="utf-8").read()
_adm = open(os.path.join(ROOT, "gestion", "admin", "admin.js"), encoding="utf-8").read()
_req = set(re.findall(r"'([a-z0-9-]+)'", re.search(r"REQUIRED_ARTICLES = \[(.*?)\];", _adm, re.S).group(1)))
assert _req == set(re.findall(r"article:([a-z0-9-]+)", _src)) - {"x"}, "update REQUIRED_ARTICLES in gestion/admin/admin.js"
for _a in ARTICLES + list(A_FR.values()):  # article bodies are HTML: no scripts, frames, inline handlers or javascript: links
    assert not re.search(r"<\s*(script|iframe|object|embed|form|meta|base|link)\b|\son\w+\s*=|javascript:", _a["body"], re.I), f"article {_a['slug']}: forbidden HTML"
    for _t in re.findall(r"<img\b[^>]*>", _a["body"], re.I):  # images: only files uploaded by the admin
        _m = re.fullmatch(r'<img src="/(assets/uploads/[a-z0-9-]+\.(?:jpg|png|webp))" alt="[^"<>]*" width="\d+" height="\d+" loading="lazy">', _t)
        assert _m and os.path.exists(os.path.join(ROOT, _m.group(1))), f"article {_a['slug']}: image not accepted: {_t}"



def T(fr, en):
    return fr if L == "fr" else en


def loc(o):
    return o[L] if isinstance(o, dict) else o


e = lambda s: html.escape(str(s), quote=True)
PROV = {p["slug"]: p for p in PROVINCES}
ART = {a["slug"]: a for a in ARTICLES}
HOME = load("home")  # home page text, editable from the admin
assert HOME["featured"] and all(x in ART for x in HOME["featured"]), "home.json featured: unknown article"
assert HOME["why_link"] in ART, "home.json why_link: unknown article"
HOME_OPTIONAL = ("tick1", "tick3", "eyebrow", "prov_eyebrow", "why_eyebrow", "tools_eyebrow")  # keep in step with the admin
_empty = [f"{l}.{k}" for l in ("en", "fr") for k in HOME[l] if k != "faq" and k not in HOME_OPTIONAL and not HOME[l][k].strip()]
assert not _empty, f"home.json: empty text {_empty}"
CITY = {(pk, c["slug"]): c for pk, lst in CITIES.items() for c in lst}
assert set(CITIES) == set(PROV) and set(P_FR) == set(PROV) and set(A_FR) == set(ART)

SCALE_SLUG = {"ciwa-ar": "ciwa-ar", "ciwa-b": "ciwa-b", "cows": "cows", "pawss": "pawss", "auditc": "audit-c",
              "cage": "cage", "sows": "sows", "cws": "cannabis-withdrawal-scale", "mnws": "minnesota-nicotine-withdrawal-scale"}
SCALE_FR = {"cannabis-withdrawal-scale": "echelle-sevrage-cannabis", "minnesota-nicotine-withdrawal-scale": "echelle-sevrage-nicotine-minnesota"}
GROUP = {"ciwa-ar": ("Alcool", "Alcohol"), "pawss": ("Alcool", "Alcohol"), "auditc": ("Alcool", "Alcohol"), "cage": ("Alcool", "Alcohol"),
         "ciwa-b": ("Benzodiazépines", "Benzodiazepines"), "cows": ("Opioïdes", "Opioids"), "sows": ("Opioïdes", "Opioids"),
         "cws": ("Cannabis", "Cannabis"), "mnws": ("Nicotine", "Nicotine")}
CALC = {"diazepam": ("equivalence-diazepam", "diazepam-equivalence"), "mme": ("equivalence-morphine", "morphine-equivalence"),
        "drinks": ("consommations-standard", "standard-drinks"), "timelines": ("delais-de-sevrage", "withdrawal-timelines")}
STATIC = {"about": ("a-propos/", "about/"), "contact": ("contact/", "contact/"), "privacy": ("confidentialite/", "privacy/"),
          "sitemap": ("plan-du-site/", "sitemap/"), "portage": ("portage/", "portage/")}
IN_FR = {"british-columbia": "en Colombie-Britannique", "alberta": "en Alberta", "saskatchewan": "en Saskatchewan", "manitoba": "au Manitoba",
         "ontario": "en Ontario", "quebec": "au Québec", "new-brunswick": "au Nouveau-Brunswick", "nova-scotia": "en Nouvelle-Écosse",
         "prince-edward-island": "à l'Île-du-Prince-Édouard", "newfoundland-and-labrador": "à Terre-Neuve-et-Labrador", "yukon": "au Yukon",
         "northwest-territories": "aux Territoires du Nord-Ouest", "nunavut": "au Nunavut"}


def tool_slug(k, lang):
    if k in CALC:
        return CALC[k][0 if lang == "fr" else 1]
    assert k in SCALE_SLUG.values(), k
    return SCALE_FR.get(k, k) if lang == "fr" else k


def path(key, lang=None):
    """Language-neutral page key -> site path without leading slash, e.g. 'province:quebec' -> 'provinces/quebec/'."""
    fr = (lang or L) == "fr"
    kind, _, rest = key.partition(":")
    if kind == "home":
        p = ""
    elif kind in ("provinces", "articles"):
        p = kind + "/"
    elif kind == "province":
        p = f"provinces/{P_FR[rest]['slug'] if fr else rest}/"
    elif kind == "city":
        pk, ck = rest.split(":")
        c = CITY[(pk, ck)]
        p = f"provinces/{P_FR[pk]['slug'] if fr else pk}/{c.get('slug_fr', ck) if fr else ck}/"
    elif kind == "article":
        assert rest in ART, rest
        p = f"articles/{A_FR[rest]['slug'] if fr else rest}/"
    elif kind == "qc-therapy":
        p = "provinces/quebec/therapie-long-terme/" if fr else "provinces/quebec/long-term-therapy/"
    elif kind == "qc-region":
        assert rest in REG, rest
        p = ("provinces/quebec/therapie-long-terme/" if fr else "provinces/quebec/long-term-therapy/") + rest + "/"
    elif kind == "tools":
        p = "outils/" if fr else "tools/"
    elif kind == "tool":
        p = ("outils/" if fr else "tools/") + tool_slug(rest, "fr" if fr else "en") + "/"
    else:
        p = STATIC[kind][0 if fr else 1]
    return p if fr else "en/" + p


def u(key):
    return "/" + path(key)


def prov(k):
    p = dict(PROV[k], key=k)
    if L == "fr":
        p.update(P_FR[k], key=k)
    return p


def art(k):
    a = dict(ART[k], key=k)
    if L == "fr":
        a.update(A_FR[k], key=k)
    return a


def cname(c):
    return c.get("fr_name", c["name"]) if L == "fr" else c["name"]


def in_prov(p):
    return T(IN_FR[p["key"]], f"in {p['name']}")


def national(qc=False):
    return [x for x in (NATIONAL_FR if L == "fr" else NATIONAL) if not (qc and x[1] == "988")]


BAD = []  # SEO length problems, reported at the end
pages = []  # page keys, collected during the French pass, for the sitemap

ICONS = {
 "print": '<path d="M6 9V2h12v7"/><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8"/>',
 "locate": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/><circle cx="12" cy="12" r="7"/>',
 "chart": '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 5-6"/>',
 "glass": '<path d="M8 2h8l-1 7a3 3 0 0 1-6 0z"/><path d="M12 12v8M8 22h8"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
 "pill": '<path d="M10.5 20.5a5 5 0 0 1-7-7l6-6a5 5 0 0 1 7 7z"/><path d="m8.5 8.5 7 7"/>',
 "shield": '<path d="M12 2l8 3v6c0 5-3.5 9-8 11-4.5-2-8-6-8-11V5z"/><path d="M12 8v6M9 11h6"/>',
 "heart": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8z"/>',
 "brain": '<path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 3 3V4zM15 4a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-3 3V4z"/>',
 "leaf": '<path d="M5 19c0-9 6-14 15-14 0 9-5 15-14 15"/><path d="m5 19 8-8"/>',
 "people": '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3 3-5 6-5s6 2 6 5"/><circle cx="17" cy="9" r="2.5"/><path d="M15.5 15c3 0 5.5 1.5 5.5 4.5"/>',
 "pin": '<path d="M12 21s7-6 7-12a7 7 0 0 0-14 0c0 6 7 12 7 12z"/><circle cx="12" cy="9" r="2.5"/>',
 "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/>',
 "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>',
 "calc": '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8M8 11h2M14 11h2M8 15h2M14 15h2M8 19h2M14 19h2"/>',
 "building": '<path d="M4 21V5l8-3 8 3v16"/><path d="M9 21v-5h6v5M8 8h2M14 8h2M8 12h2M14 12h2"/>',
}
LOGO_MARK = ('<svg class="logo-mark" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" class="lm-bg"/>'
             '<path d="M19 47 32 16l13 31M24.5 36h15" class="lm-a"/><circle cx="51" cy="46" r="4" class="lm-dot"/></svg>')


def icon(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def trail(*keys_names):
    """[(name, key)] -> (breadcrumb nav html, BreadcrumbList schema). The last item is the current page."""
    items = [(T("Accueil", "Home"), "home")] + list(keys_names)
    nav = '<nav class="crumbs" aria-label="' + T("Fil d'Ariane", "Breadcrumb") + '">' + " / ".join(
        [f'<a href="{u(k)}">{e(n)}</a>' for n, k in items[:-1]] + [f"<span>{e(items[-1][0])}</span>"]) + "</nav>"
    schema = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u(k)} for i, (n, k) in enumerate(items)]}
    return nav, schema


def tel(num):
    main, *ext = re.split(r",?\s*(?:ext\.?|poste)\s*", num, maxsplit=1, flags=re.I)  # "450-224-2944, ext. 6162" dials the extension after a pause
    return "tel:" + re.sub(r"[^0-9]", "", main) + ("," + re.sub(r"[^0-9]", "", ext[0]) if ext else "")


def portage_phone(x):
    return x["phone"] + (T(f", poste {x['ext']}", f", ext. {x['ext']}") if x["ext"] else "")


def portage_res(pk, ck):
    """Portage programs located in or nearest to this city, as resource_list() items."""
    return [{"type": "rehab", "name": x["name"], "fr": x["fr"], "phone": portage_phone(x), "url": T(x["url_fr"], x["url"]), "note": x["note"],
             "addr": T(*reversed(x["addr"])) if x["addr"] else T(*reversed(x["place"])), "portage": True}
            for x in PORTAGE if x["prov"] == pk and x["city"] == ck]


def report_href(what):
    """mailto link for 'this information is wrong'; nothing is collected by the site."""
    return "mailto:" + EMAIL + "?subject=" + quote(T("Correction : ", "Correction: ") + what)


def disclaimer():
    return T("Information seulement. Addicto.ca ne remplace pas un avis médical, le jugement clinique, l'ordonnance d'un prescripteur "
             "ni le protocole de votre établissement. En cas d'urgence, composez le 911.",
             "Information only. Addicto.ca does not replace medical advice, clinical judgment, a prescriber's order "
             "or your facility's protocol. In an emergency, call 911.")


def suicide_line(qc):
    if qc:
        return T('En cas de crise suicidaire, composez le <a href="tel:811">811</a>, option 2.',
                 'For a suicidal crisis, call <a href="tel:811">811</a> and press 2.')
    return T('En cas de crise suicidaire, appelez ou textez le <a href="tel:988">988</a> (au Québec : <a href="tel:811">811</a>, option 2).',
             'For a suicidal crisis, call or text <a href="tel:988">988</a> (in Quebec: <a href="tel:811">811</a>, option 2).')


def faq_html(faq):
    return "".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)


def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}


NAV = [("provinces", ("Trouver de l'aide", "Find help")), ("articles", ("Articles", "Articles")),
       ("tools", ("Outils cliniques", "Clinical tools")), ("about", ("À propos", "About")), ("contact", ("Contact", "Contact"))]


def page(key, title, desc, body, schema=(), priority="0.7", active="", image=None, kind="website", qc=False, scripts=()):
    """Write one page in the current language. key is language-neutral (see path())."""
    if title.endswith(" | " + BRAND) and len(title) > 62:
        title = title[: -len(" | " + BRAND)]  # keep the keywords when the brand would push past ~60 chars
    if not (len(title) <= 65 and 70 <= len(desc) <= 160):
        BAD.append((L, key, len(title), title, len(desc), desc))
    other = "en" if L == "fr" else "fr"
    here, alt = path(key), path(key, other)
    links = "".join(f'<a href="{u(k)}"{" aria-current=page" if active == k else ""}>{T(*n)}</a>' for k, n in NAV)
    img = image or f"{SITE}/assets/og.png"
    kind0 = key.split(":")[0]
    if kind0 in ("article", "tool", "city", "province", "qc-therapy", "qc-region") and "</nav>" in body:
        btn = f'<button type="button" class="print-btn" data-print hidden>{icon("print", "ico-sm")}{T("Imprimer", "Print")}</button>'
        body = body.replace("</nav>", "</nav>" + btn, 1)  # right after the breadcrumb
    if kind0 in ("city", "province", "qc-therapy", "qc-region"):
        body += (f'<div class="wrap report-line"><p>{T("Un numéro, une adresse ou un service a changé?", "A phone number, address or service has changed?")} '
                 f'<a href="{e(report_href(title.split(" | ")[0]))}">{T("Signalez-le-nous", "Let us know")}</a>.</p></div>')
    crisis = (T('Crise suicidaire : <a href="tel:811">811</a>, option 2', 'Suicidal crisis: <a href="tel:811">811</a>, option 2') if qc else
              T('Besoin d\'aide? Appelez ou textez le <a href="tel:988">988</a> (Québec : <a href="tel:811">811</a>, option 2)',
                'Need help now? Call or text <a href="tel:988">988</a> (Quebec: <a href="tel:811">811</a>, option 2)'))
    doc = f"""<!doctype html>
<html lang="{T("fr-CA", "en-CA")}" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{'<meta name="msvalidate.01" content="994120529FBA6E6C91401FCB87BAF98C">' + chr(10) if key == "home" else ""}<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'{CF_SCRIPT}; style-src 'self'; img-src 'self' data:{CF_CONNECT}; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">{CF_TAG}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{here}">
<link rel="alternate" hreflang="fr-CA" href="{SITE}/{path(key, "fr")}">
<link rel="alternate" hreflang="en-CA" href="{SITE}/{path(key, "en")}">
<link rel="alternate" hreflang="x-default" href="{SITE}/{path(key, "fr")}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#f2f8f3">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="{T("fr_CA", "en_CA")}">
<meta property="og:locale:alternate" content="{T("en_CA", "fr_CA")}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}/{here}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/app/icon-180.png">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="apple-mobile-web-app-title" content="Addicto">
<link rel="stylesheet" href="/assets/site.css">
<script src="/assets/site.js"></script>
{"".join(f'<script src="/assets/{s}" defer></script>' for s in scripts)}
{"".join(ld(s) for s in schema)}
</head>
<body>
<a class="skip" href="#main">{T("Aller au contenu", "Skip to content")}</a>
<div class="crisis"><div class="wrap">{icon("phone", "ico-sm")}<span>{crisis} · {T("Surdose ou urgence :", "Overdose or emergency:")} <a href="tel:911">911</a> · {T("Consommer seul :", "Using alone:")} <a href="tel:18886886677">1-888-688-6677</a></span></div></div>
<header class="topbar">
 <div class="wrap bar">
  <a class="brand" href="{u("home")}" aria-label="{BRAND} — {T("accueil", "home")}">{LOGO_MARK}<span>addicto<b>.ca</b></span></a>
  <nav class="links" aria-label="{T("Menu principal", "Main")}">{links}</nav>
  <div class="bar-end">
   <a class="lang" href="/{alt}" hreflang="{other}" lang="{other}" aria-label="{T("English version", "Version française")}">{other.upper()}</a>
   <button class="theme" type="button" data-theme-toggle aria-label="{T("Basculer entre le thème jour et nuit", "Switch between day and night theme")}"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
   <details class="menu"><summary aria-label="Menu">☰</summary><nav aria-label="{T("Menu mobile", "Mobile")}">{links}</nav></details>
  </div>
 </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
 <div class="wrap foot-grid">
  <div><a class="brand" href="{u("home")}">{LOGO_MARK}<span>addicto<b>.ca</b></span></a>
   <p class="dim">{T("Aide en dépendance, articles fondés sur les données probantes et outils cliniques pour les personnes partout au Canada — et pour les infirmières et cliniciens qui les soignent.", "Addiction help, evidence-based articles and clinical tools for people across Canada — and the nurses and clinicians who care for them.")}</p></div>
  <div><h2>{T("Trouver de l'aide", "Find help")}</h2><div class="foot-2col">{"".join(f'<a href="{u("province:" + p["slug"])}">{e(prov(p["slug"])["name"])}</a>' for p in PROVINCES)}</div></div>
  <div><h2>Articles</h2>{"".join(f'<a href="{u("article:" + a["slug"])}">{e(short_title(art(a["slug"])))}</a>' for a in ARTICLES[:6])}<a href="{u("articles")}">{T("Tous les articles", "All articles")}</a></div>
  <div><h2>{T("Outils", "Tools")}</h2><a href="{u("tool:diazepam")}">{T("Équivalence diazépam", "Diazepam equivalence")}</a><a href="{u("tool:mme")}">{T("Équivalence morphine (MME)", "Morphine equivalence (MME)")}</a><a href="{u("tool:drinks")}">{T("Verres standard", "Standard drinks")}</a><a href="{u("tool:ciwa-ar")}">CIWA-Ar</a><a href="{u("tool:cows")}">COWS</a><a href="{u("tools")}">{T("Tous les outils", "All tools")}</a>
   <h2 class="mt">{BRAND}</h2><a href="{u("about")}">{T("À propos", "About")}</a><a href="{u("contact")}">Contact</a><a href="{u("sitemap")}">{T("Plan du site", "Sitemap")}</a><a href="{u("privacy")}">{T("Confidentialité", "Privacy")}</a><a href="/{alt}" hreflang="{other}" lang="{other}">{T("English", "Français")}</a></div>
 </div>
 <div class="wrap fine"><p class="print-only">{SITE}/{here}</p><p>{disclaimer()}</p><p>© {date.today().year} {BRAND}</p></div>
</footer>
</body>
</html>
"""
    out = os.path.join(ROOT, here, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    if L == "fr":
        pages.append((key, priority))


def short_title(a):
    return a["title"].split(":")[0].strip()


# ---------- charts (inline SVG, styled by site.css; native <title> tooltips; data table for a11y) ----------
def fmt(v):
    s = f"{v:,.0f}" if v >= 100 else f"{v:g}"
    return s.replace(",", " ").replace(".", ",") if L == "fr" else s


def chart(name):
    c = dict(CHARTS[name])
    data = list(c["data"])
    if L == "fr":
        f = CHARTS_FR[name]
        c.update(title=f["title"], unit=f["unit"], source=f["source"], note=f["note"])
        if "labels" in f:
            data = [(f["labels"][i],) + tuple(d[1:]) for i, d in enumerate(data)]
        if "disp" in f:
            data = [d[:2] + (f["disp"][i],) for i, d in enumerate(data)]
    W = 640
    if c["type"] == "columns":
        n, H, top, bot = len(data), 260, 28, 30
        mx = max(v for _, v in data)
        bw = (W - 20) / n
        hi = max(range(n), key=lambda i: data[i][1])
        marks = []
        for i, (lab, v) in enumerate(data):
            h = (H - top - bot) * v / mx
            x, y = 10 + i * bw + bw * 0.2, H - bot - h
            show = i in (0, hi, n - 1)
            marks.append(f'<g><title>{e(lab)}{T(" :", ":")} {fmt(v)} {e(c["unit"])}</title><rect class="cbar" x="{x:.1f}" y="{y:.1f}" width="{bw * 0.6:.1f}" height="{h:.1f}" rx="4"/>'
                         + (f'<text class="val" x="{x + bw * 0.3:.1f}" y="{y - 8:.1f}" text-anchor="middle">{fmt(v)}</text>' if show else "")
                         + f'<text class="lab" x="{x + bw * 0.3:.1f}" y="{H - 10}" text-anchor="middle">{e(lab)}</text></g>')
        svg = f'<line class="axis" x1="10" y1="{H - bot}" x2="{W - 10}" y2="{H - bot}"/>' + "".join(marks)
        rows = [(lab, fmt(v)) for lab, v in data]
    elif c["type"] == "hbar":
        n = len(data); H = n * 56 + 8
        mx = max(d[1] for d in data)
        marks = []
        for i, (lab, v, disp) in enumerate(data):
            y = 8 + i * 56
            w = max(6, (W - 140) * v / mx)
            marks.append(f'<g><title>{e(lab)}{T(" :", ":")} {e(disp)}</title><text class="lab" x="0" y="{y + 14}">{e(lab)}</text>'
                         f'<rect class="cbar" x="0" y="{y + 22}" width="{w:.1f}" height="20" rx="4"/>'
                         f'<text class="val" x="{w + 10:.1f}" y="{y + 37}">{e(disp)}</text></g>')
        svg = "".join(marks)
        rows = [(lab, disp) for lab, v, disp in data]
    else:  # ranges on a shared axis
        n = len(data); top = 8; H = n * 56 + 40
        ax = c["axis_max"]; sx = lambda t: (W - 20) * t / ax
        ticks = [round(ax * k / 4) for k in range(5)]
        grid = "".join(f'<line class="grid" x1="{sx(t):.1f}" y1="{top}" x2="{sx(t):.1f}" y2="{H - 26}"/>'
                       f'<text class="lab" x="{sx(t):.1f}" y="{H - 8}" text-anchor="{"start" if t == 0 else "middle"}">{t} {e(c["unit"]) if t == ax else ""}</text>' for t in ticks)
        marks = []
        for i, (lab, a, b) in enumerate(data):
            y = top + i * 56
            marks.append(f'<g><title>{e(lab)}{T(" :", ":")} {a}–{b} {e(c["unit"])}</title><text class="lab" x="0" y="{y + 14}">{e(lab)}</text>'
                         f'<rect class="cbar" x="{sx(a):.1f}" y="{y + 22}" width="{max(6, sx(b) - sx(a)):.1f}" height="18" rx="4"/></g>')
        svg = grid + "".join(marks)
        rows = [(lab, f"{a}–{b} {c['unit']}") for lab, a, b in data]
    table = (f'<details class="data"><summary>{T("Afficher le tableau de données", "Show data table")}</summary><table><thead><tr><th scope="col">{T("Catégorie", "Category")}</th><th scope="col">{T("Valeur", "Value")}</th></tr></thead><tbody>'
             + "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in rows) + "</tbody></table></details>")
    return (f'<figure class="chart"><figcaption><strong>{e(c["title"])}</strong></figcaption>'
            f'<svg viewBox="-2 0 {W + 4} {H}" role="img" aria-label="{e(c["title"])}">{svg}</svg>'
            f'<p class="src">{T("Source :", "Source:")} {e(c["source"])}.{" " + e(c["note"]) if c.get("note") else ""}</p>{table}</figure>')


def resolve(text):
    """Replace [[a:slug|text]], [[p:slug|text]], [[t:key|text]] and [[chart:name]] tokens (English slugs / page keys)."""
    def sub(m):
        kind, rest = m.group(1), m.group(2)
        if kind == "chart":
            return chart(rest)
        target, label = rest.split("|", 1)
        key = {"a": "article:", "p": "province:", "t": ""}[kind] + target
        return f'<a href="{u(key)}">{label}</a>'
    return re.sub(r"\[\[(a|p|t|chart):([^\]]+)\]\]", sub, text)


# ---------- article covers ----------
def cover_svg(a):
    words, lines, cur = short_title(a).split(), [], ""
    for w in words:
        if len(cur) + len(w) > 22:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    text = "".join(f'<text x="80" y="{330 + i * 66 - (len(lines) - 1) * 33}" font-size="56" font-weight="800" fill="#f1f5f9" letter-spacing="-1">{e(t)}</text>' for i, t in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 630" font-family="system-ui,-apple-system,Segoe UI,Roboto,sans-serif">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1220"/><stop offset="1" stop-color="#0f3b3a"/></linearGradient></defs>
<rect width="1200" height="630" fill="url(#g)"/>
<circle cx="1010" cy="120" r="260" fill="#0d9488" opacity=".12"/><circle cx="1080" cy="560" r="180" fill="#5eead4" opacity=".07"/>
<g transform="translate(800 150) scale(14)" fill="none" stroke="#5eead4" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity=".9">{ICONS[a["icon"]]}</g>
<text x="80" y="140" font-size="26" font-weight="800" fill="#5eead4" letter-spacing="4">{e(a["cat"].upper())}</text>
{text}
<text x="80" y="560" font-size="28" font-weight="800" fill="#94a3b8">addicto<tspan fill="#5eead4">.ca</tspan></text>
</svg>"""


def cover(a):
    """(site-relative path, url) of the article image in the current language."""
    if os.path.exists(os.path.join(ROOT, "assets", "photos", a["key"] + ".jpg")):
        src = f"assets/photos/{a['key']}.jpg"
    else:
        src = f"assets/img/{a['slug']}.svg"
    return src, "/" + src


def cover_png(a):
    """The JPEG version of the title card for social previews, drawn and uploaded by the admin (gestion/admin/cover.js).
    The file name carries a hash of what is drawn on it, so a card with an old title is never used."""
    h = hashlib.sha1(f"{short_title(a)}\n{a['cat']}\n{a['icon']}".encode()).hexdigest()[:10]
    rel = f"assets/covers/{a['slug']}-{h}.jpg"
    return rel if os.path.exists(os.path.join(ROOT, rel)) else None


def read_mins(a):
    return max(2, round(len(re.sub(r"<[^>]+>", " ", a["body"]).split()) / 200))


def article_card(a):
    _, src = cover(a)
    return (f'<a class="card link acard" href="{u("article:" + a["key"])}"><img src="{src}" width="1200" height="630" alt="{T("Illustration :", "Illustration:")} {e(short_title(a))}" loading="lazy">'
            f'<span class="tag">{e(a["cat"])}</span><h3>{e(a["title"])}</h3><p>{e(a["desc"])}</p><span class="more">{read_mins(a)} {T("min de lecture", "min read")} →</span></a>')


def province_card(p):
    return (f'<a class="card link pcard" href="{u("province:" + p["key"])}">{icon("pin")}<span><b>{e(p["name"])}</b>'
            f'<small>{T("Territoire", "Territory") if p["kind"] == "territory" else "Province"} · {e(p["abbr"])} · {len(CITIES[p["key"]])} {T("ville", "city") if len(CITIES[p["key"]]) == 1 else T("villes", "cities")}</small></span></a>')


def city_card(pk, c):
    return f'<a class="card link pcard" href="{u(f"city:{pk}:{c["slug"]}")}">{icon("building")}<span><b>{e(cname(c))}</b><small>{len(c["res"])} {T("ressources locales", "local resources")}</small></span></a>'


def resource_list(items):
    """items: (name, phone, url, desc) tuples or city resource dicts."""
    out = []
    for it in items:
        name_html = None
        if isinstance(it, dict):
            name, phone, url = (it["fr"] if L == "fr" else it["name"]), it["phone"], it["url"]
            desc = (it["note"][0 if L == "en" else 1] if it["note"] else T(*reversed(TYPES[it["type"]])))
            tag = f'<span class="rtag">{e(TYPE_LABEL[it["type"]][0 if L == "fr" else 1])}</span>'
            addr = it.get("addr", "")
            if it.get("portage"):
                name_html = f'<a href="{u("portage")}">{e(name)}</a>'
        else:
            name, phone, url, desc = it
            tag, addr = "", ""
        btns = (f'<a class="call" href="{tel(phone)}">{icon("phone", "ico-sm")}{e(phone)}</a>' if phone else "") + \
               (f'<a class="web" href="{e(url)}" rel="noopener">{T("Site web", "Website")} ↗</a>' if url else "")
        out.append(f'<li class="res"><div>{tag}<h3>{name_html or e(name)}</h3><p>{e(desc)}</p>{f'<p class="addr">{icon("pin", "ico-sm")}{e(addr)}</p>' if addr else ""}</div><div class="res-act">{btns}</div></li>')
    return '<ul class="reslist">' + "".join(out) + "</ul>"


TYPE_LABEL = {"crisis": ("Ligne de crise", "Crisis line"), "intake": ("Accueil et orientation", "Intake"), "hospital": ("Hôpital", "Hospital"),
              "detox": ("Désintoxication", "Detox"), "rehab": ("Réadaptation", "Rehab"), "oat": ("Suboxone / méthadone", "Suboxone / methadone"),
              "harm": ("Réduction des méfaits", "Harm reduction"), "mh": ("Services publics", "Public services"), "counsel": ("Counselling", "Counselling")}


# ---------- home ----------
def home():
    H = HOME[L]
    featured = [art(x) for x in HOME["featured"]]
    faq = [(f["q"], f["a"]) for f in H["faq"] if f["q"].strip() and f["a"].strip()]
    n_cities = sum(len(v) for v in CITIES.values())
    body = f"""
<section class="hero">
 <div class="wrap hero-grid">
  <div>
   {f'<p class="eyebrow">{e(H["eyebrow"])}</p>' if H["eyebrow"].strip() else ""}
   <h1>{e(H["h1"])}</h1>
   <p class="lede">{e(H["lede"])}</p>
   <div class="actions"><a class="btn" href="{u("provinces")}">{e(H["btn_help"])}</a><a class="btn btn-ghost" href="{u("articles")}">{e(H["btn_articles"])}</a></div>
   <ul class="ticks">{"".join(f"<li>{e(x)}</li>" for x in (H["tick1"], f'{n_cities} {T("villes", "cities")}', H["tick3"]) if x.strip())}</ul>
  </div>
  <figure class="hero-art"><img src="{cover(featured[0])[1]}" width="1200" height="630" alt="{e(featured[0]["title"])}"></figure>
 </div>
</section>

<section class="sec" id="provinces">
 <div class="wrap">
  <div class="sec-head">{f'<p class="eyebrow">{e(H["prov_eyebrow"])}</p>' if H["prov_eyebrow"].strip() else ""}<h2>{e(H["prov_title"])}</h2>
   <p class="dim">{e(H["prov_text"])}</p></div>
  {near_box()}
  <div class="grid-prov">{"".join(province_card(prov(p["slug"])) for p in PROVINCES)}</div>
 </div>
</section>

<section class="sec alt">
 <div class="wrap">
  <div class="sec-head"><p class="eyebrow">Articles</p><h2>{e(H["art_title"])}</h2></div>
  <div class="grid3">{"".join(article_card(a) for a in featured)}</div>
  <div class="actions center"><a class="btn btn-ghost" href="{u("articles")}">{T(f"Voir les {len(ARTICLES)} articles", f"See all {len(ARTICLES)} articles")}</a></div>
 </div>
</section>

<section class="sec">
 <div class="wrap two">
  <div>{f'<p class="eyebrow">{e(H["why_eyebrow"])}</p>' if H["why_eyebrow"].strip() else ""}<h2>{e(H["why_title"])}</h2>
   <p class="dim">{e(H["why_text"])}</p>
   <div class="actions"><a class="btn btn-ghost" href="{u("article:" + HOME["why_link"])}">{e(H["why_link_text"])} →</a></div></div>
  <div>{chart(HOME["chart"])}</div>
 </div>
</section>

<section class="sec alt">
 <div class="wrap">
  <div class="sec-head">{f'<p class="eyebrow">{e(H["tools_eyebrow"])}</p>' if H["tools_eyebrow"].strip() else ""}<h2>{e(H["tools_title"])}</h2></div>
  <div class="grid4">
   <a class="card link" href="{u("tool:ciwa-ar")}">{icon("clock")}<h3>{T("Calculateur CIWA-Ar", "CIWA-Ar calculator")}</h3><p>{T("Cotez le sevrage d'alcool et obtenez les interventions selon le score.", "Score alcohol withdrawal and get the actions for each score.")}</p><span class="more">{T("Ouvrir", "Open")} →</span></a>
   <a class="card link" href="{u("tool:cows")}">{icon("clock")}<h3>{T("Calculateur COWS", "COWS calculator")}</h3><p>{T("Cotez le sevrage d'opioïdes, de 0 à 48.", "Score opioid withdrawal from 0 to 48.")}</p><span class="more">{T("Ouvrir", "Open")} →</span></a>
   <a class="card link" href="{u("tool:diazepam")}">{icon("pill")}<h3>{T("Équivalence diazépam", "Diazepam equivalence")}</h3><p>{T("Convertissez les benzodiazépines en équivalents diazépam (Manuel Ashton).", "Convert benzodiazepines to diazepam equivalents (Ashton Manual).")}</p><span class="more">{T("Calculer", "Calculate")} →</span></a>
   <a class="card link" href="{u("tool:mme")}">{icon("calc")}<h3>{T("Équivalence morphine (MME)", "Morphine equivalence (MME)")}</h3><p>{T("Convertissez les opioïdes en milligrammes d'équivalent morphine orale.", "Convert opioids to oral morphine milligram equivalents.")}</p><span class="more">{T("Calculer", "Calculate")} →</span></a>
  </div>
  <div class="actions center"><a class="btn btn-ghost" href="{u("tools")}">{T("Tous les outils cliniques", "All clinical tools")}</a></div>
 </div>
</section>

<section class="sec">
 <div class="wrap narrow">
  <div class="sec-head"><p class="eyebrow">FAQ</p><h2>{e(H["faq_title"])}</h2></div>
  {faq_html(faq)}
 </div>
</section>

<section class="sec">
 <div class="wrap cta-band"><h2>{e(H["cta_title"])}</h2><p>{e(H["cta_text"])}</p><a class="btn" href="{u("provinces")}">{e(H["cta_btn"])}</a></div>
</section>"""
    schema = [
        {"@context": "https://schema.org", "@type": "Organization", "name": BRAND, "alternateName": "Addicto", "url": SITE + "/", "logo": SITE + "/app/icon-512.png", "email": EMAIL,
         "description": H["desc"], "areaServed": {"@type": "Country", "name": "Canada"}},
        {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "alternateName": ["Addicto", "addicto.ca"], "url": SITE + u("home"), "inLanguage": T("fr-CA", "en-CA")},
        faq_ld(faq)]
    page("home", H["title"],
         H["desc"],
         body, schema, "1.0", scripts=("near.js",))


# ---------- provinces and cities ----------
POSTAL = {"A": "newfoundland-and-labrador", "B": "nova-scotia", "C": "prince-edward-island", "E": "new-brunswick", "G": "quebec", "H": "quebec",
          "J": "quebec", "K": "ontario", "L": "ontario", "M": "ontario", "N": "ontario", "P": "ontario", "R": "manitoba", "S": "saskatchewan",
          "T": "alberta", "V": "british-columbia", "Y": "yukon", "X0A": "nunavut", "X0B": "nunavut", "X0C": "nunavut", "X": "northwest-territories"}


def near_box():
    """Postal code -> province (first letter, or X0A-X0C for Nunavut); location -> nearest city. Filled by assets/near.js."""
    cities = [[cname(c), u(f"city:{pk}:{c['slug']}"), c["lat"], c["lon"], pk] for pk in CITIES for c in CITIES[pk] if isinstance(c.get("lat"), (int, float))]
    provs = {k: [prov(v)["name"], u("province:" + v), v] for k, v in POSTAL.items()}
    return (f'<div class="near card" data-near hidden data-cities="{e(json.dumps(cities, ensure_ascii=False))}" data-provs="{e(json.dumps(provs, ensure_ascii=False))}">'
            f'<h2>{T("Trouver de l'aide près de chez moi", "Find help near me")}</h2>'
            f'<div class="near-row"><label><span>{T("Code postal", "Postal code")}</span><input data-near-postal maxlength="7" autocomplete="postal-code" inputmode="text" placeholder="{T("ex. J8X 1A1", "e.g. M5V 2T6")}"></label>'
            f'<button type="button" class="btn" data-near-go>{T("Chercher", "Search")}</button><span class="dim">{T("ou", "or")}</span>'
            f'<button type="button" class="btn btn-ghost" data-near-geo>{icon("locate", "ico-sm")}{T("Utiliser ma position", "Use my location")}</button></div>'
            f'<div class="near-out" aria-live="polite"></div><p class="dim small">{T("Rien n'est envoyé : la recherche se fait sur votre appareil.", "Nothing is sent: the search runs on your device.")}</p></div>')


def provinces_index():
    nav, crumb = trail((T("Trouver de l'aide", "Find help"), "provinces"))
    ps = [prov(p["slug"]) for p in PROVINCES]
    cities = "".join(f'<div><h3><a href="{u("province:" + p["key"])}">{e(p["name"])}</a></h3><p class="chips">' +
                     "".join(f'<a href="{u(f"city:{p["key"]}:{c["slug"]}")}">{e(cname(c))}</a>' for c in CITIES[p["key"]]) + "</p></div>" for p in ps)
    body = f"""<section class="page-head"><div class="wrap">{nav}
<h1>{T("Aide en dépendance dans chaque province et territoire", "Addiction help in every province and territory")}</h1>
<p class="lede">{T("Choisissez votre province, votre territoire ou votre ville pour trouver les lignes d'aide, la désintoxication (gestion du sevrage), la thérapie et le suivi à long terme — services publics gratuits en premier.", "Choose your province, territory or city for helplines, detox (withdrawal management), rehab and long-term therapy — public, free services first.")}</p></div></section>
<section class="sec"><div class="wrap">
{near_box()}
<h2 class="group">Provinces</h2><div class="grid-prov">{"".join(province_card(p) for p in ps if p["kind"] == "province")}</div>
<h2 class="group">{T("Territoires", "Territories")}</h2><div class="grid-prov">{"".join(province_card(p) for p in ps if p["kind"] == "territory")}</div>
<h2 class="group" id="cities">{T("Par ville", "By city")}</h2><div class="city-index">{cities}</div>
<h2 class="group">{T("Partout au Canada", "Anywhere in Canada")}</h2>{resource_list(national())}
</div></section>"""
    page("provinces", T("Traitement des dépendances par province et ville | Addicto.ca", "Addiction treatment & rehab by province and city | Addicto.ca"),
         T("Lignes d'aide, désintoxication, thérapie et rétablissement gratuits pour les 10 provinces, les 3 territoires et les grandes villes du Canada.",
           "Free addiction helplines, detox, rehab and long-term recovery services for all 10 provinces, 3 territories and major cities in Canada."),
         body, [crumb], "0.9", "provinces", scripts=("near.js",))


def province_page(k):
    p = prov(k)
    n, terr, qc = p["name"], p["kind"] == "territory", p.get("suicide") == "811"
    first = p["crisis"][0]
    ip = in_prov(p)
    faq = [(T(f"Le traitement des dépendances est-il gratuit {ip}?", f"Is addiction treatment free in {n}?"),
            T(f"Oui. La gestion du sevrage, le counselling, les programmes de traitement publics et le traitement par agonistes opioïdes {ip} sont couverts pour les résidents{' — y compris un traitement approuvé hors du territoire' if terr else ''}. Les centres privés sont payants.",
              f"Yes. Public withdrawal management, counselling, treatment programs and opioid agonist treatment in {n} are covered for residents{' — including approved treatment outside the territory' if terr else ''}. Private rehab centres charge fees.")),
           (T(f"Ai-je besoin d'une référence pour un traitement {ip}?", f"Do I need a referral for addiction treatment in {n}?"), T("Habituellement non. ", "Usually not. ") + p["access"]),
           (T(f"Comment obtenir du Suboxone ou de la méthadone {ip}?", f"How do I get Suboxone or methadone in {n}?"), p["oat"])]
    cities = CITIES[k]
    nav, crumb = trail((T("Trouver de l'aide", "Find help"), "provinces"), (n, "province:" + k))
    body = f"""<section class="page-head"><div class="wrap">{nav}
<span class="tag">{T("Territoire", "Territory") if terr else "Province"} · {e(p["abbr"])}</span>
<h1>{T(f"Traitement des dépendances et thérapie {ip}", f"Addiction treatment and rehab in {e(n)}")}</h1>
<p class="lede">{e(p["intro"])}</p>
<div class="callout">{icon("phone")}<div><b>{T("Commencez ici :", "Start here:")} {e(first[0])}</b><span>{e(p["access"])}</span></div>{f'<a class="btn" href="{tel(first[1])}">{T("Appeler le", "Call")} {e(first[1])}</a>' if first[1] else ""}</div>
</div></section>
<section class="sec"><div class="wrap doc">
<article class="prose">
 <h2 id="help-now">{T(f"Obtenir de l'aide maintenant {ip}", f"Get help now in {e(n)}")}</h2>
 <p>{T('En cas de surdose, de convulsion ou de danger, composez le <a href="tel:911">911</a>.', 'If someone has overdosed, is having a seizure or is in danger, call <a href="tel:911">911</a>.')} {suicide_line(qc)}</p>
 {resource_list(p["crisis"])}
 <h2 id="cities">{T(f"Ressources par ville {ip}", f"Addiction resources by city in {e(n)}")}</h2>
 <p>{T("Lignes de crise, hôpitaux, désintoxication et services locaux :", "Local crisis lines, hospitals, detox and services:")}</p>
 <div class="grid2">{"".join(city_card(k, c) for c in cities)}</div>
 <h2 id="detox">{T("Désintoxication (gestion du sevrage)", "Detox (withdrawal management)")}</h2>
 <p>{T(f'Les services de gestion du sevrage accompagnent les premiers jours sans alcool ni drogue, avec un soutien médical au besoin. Le sevrage d\'<a href="{u("article:alcohol-withdrawal-symptoms")}">alcool</a> et de <a href="{u("article:benzodiazepine-dependence-and-tapering")}">benzodiazépines</a> peut être dangereux et devrait être supervisé médicalement.',
       f'Withdrawal management services help people through the first days without alcohol or drugs, with medical support when needed. Withdrawal from <a href="{u("article:alcohol-withdrawal-symptoms")}">alcohol</a> and <a href="{u("article:benzodiazepine-dependence-and-tapering")}">benzodiazepines</a> can be dangerous and should be medically supervised.')} {e(p["access"])}</p>
 <h2 id="rehab">{T("Thérapie : traitement externe et en résidence", "Rehab: outpatient and residential treatment")}</h2>
 <p>{T(f"Le traitement {ip} va du counselling externe et des programmes de jour intensifs au traitement en résidence (avec hébergement), habituellement de 28 à 90 jours.", f"Treatment in {e(n)} ranges from outpatient counselling and intensive day programs to residential (live-in) treatment, typically lasting 28 to 90 days.")} {T("Lorsqu'un programme n'est pas offert dans le territoire, les résidents peuvent être orientés vers des établissements partenaires dans d'autres provinces." if terr else "Les programmes publics sont gratuits mais peuvent avoir des listes d'attente; les centres privés sont payants.", "Where a program is not available in the territory, residents can be referred to partner facilities in other provinces." if terr else "Public programs are free but may have wait lists; private centres charge fees.")} {T(f'Informez-vous sur l\'agrément (Agrément Canada ou CARF) et sur le soutien aux médicaments. En savoir plus sur les <a href="{u("article:addiction-treatment-options")}">types de traitement</a>.', f'Ask about accreditation (Accreditation Canada or CARF) and whether medications for addiction are supported. Learn more about <a href="{u("article:addiction-treatment-options")}">types of addiction treatment</a>.')}</p>
 <h2 id="oat">{T("Traitement par agonistes opioïdes : Suboxone et méthadone", "Opioid agonist treatment: Suboxone and methadone")}</h2>
 <p>{e(p["oat"])} {T(f'Lisez sur le <a href="{u("article:suboxone-buprenorphine-treatment")}">Suboxone</a> et la <a href="{u("article:methadone-treatment")}">méthadone</a>.', f'Read about <a href="{u("article:suboxone-buprenorphine-treatment")}">Suboxone</a> and <a href="{u("article:methadone-treatment")}">methadone</a>.')}</p>
 <h2 id="long-term">{T("Thérapie à long terme et rétablissement", "Long-term therapy and recovery")}</h2>
 <p>{T(f'Le rétablissement se poursuit bien après la désintoxication ou la thérapie. {ip[0].upper() + ip[1:]}, le soutien à long terme comprend le counselling continu, la thérapie de groupe, les médicaments pour les troubles liés à l\'alcool et aux opioïdes, le logement de transition et supervisé, le soutien aux familles et les groupes de pairs comme les Alcooliques anonymes, les Narcotiques anonymes et SMART Recovery. Des programmes de guérison culturels et sur le territoire sont offerts aux Autochtones; la Ligne d\'écoute d\'espoir pour le mieux-être (1-855-242-3310) peut vous orienter. Voyez <a href="{u("article:addiction-recovery-and-relapse")}">rétablissement et rechute</a>.',
       f'Recovery continues long after detox or rehab. In {e(n)}, long-term supports include ongoing counselling, group therapy, medications for alcohol and opioid use disorder, recovery and supportive housing, family support, and peer groups such as Alcoholics Anonymous, Narcotics Anonymous and SMART Recovery. Culturally grounded and land-based healing programs are available for Indigenous people; the Hope for Wellness Help Line (1-855-242-3310) can help connect you. See <a href="{u("article:addiction-recovery-and-relapse")}">recovery and relapse</a>.')}</p>
 {f'<div class="callout">{icon("pin")}<div><b>{T("Carte des centres de thérapie à long terme", "Map of long-term therapy centres")}</b><span>{T(f"{len(CENTRES)} centres avec hébergement d\'un mois et plus : adresses, téléphones, coûts et places couvertes par l\'aide sociale.", f"{len(CENTRES)} residential centres (one month or more): addresses, phone numbers, costs and beds covered by social assistance.")}</span></div><a class="btn" href="{u("qc-therapy")}">{T("Voir la carte", "See the map")}</a></div>' if k == "quebec" else ""}
 <h2 id="harm-reduction">{T("Naloxone et réduction des méfaits", "Naloxone and harm reduction")}</h2>
 <p>{e(p["extra"])} {T(f'Apprenez à <a href="{u("article:naloxone-overdose-response")}">intervenir lors d\'une surdose</a>.', f'Learn how to <a href="{u("article:naloxone-overdose-response")}">respond to an overdose</a>.')}</p>
 <h2 id="national">{T(f"Services nationaux offerts {ip}", f"National services available in {e(n)}")}</h2>
 {resource_list(national(qc))}
 <h2 id="faq">{T("Questions fréquentes", "Frequently asked questions")}</h2>
 {faq_html(faq)}
 <p class="note">{T(f"Information révisée en décembre 2026. Les services, numéros et heures changent — confirmez auprès du service avant de vous déplacer. Une information est périmée? <a href=\"{u('contact')}\">Écrivez-nous</a>.", f"Information reviewed {REVIEWED}. Services, phone numbers and hours change — confirm with the service before you go. Spotted something out of date? <a href=\"{u('contact')}\">Tell us</a>.")}</p>
</article>
<aside>
 <div class="card sticky"><h3>{T("Sur cette page", "On this page")}</h3><a href="#help-now">{T("Aide immédiate", "Get help now")}</a><a href="#cities">{T("Par ville", "By city")}</a><a href="#detox">{T("Désintoxication", "Detox")}</a><a href="#rehab">{T("Thérapie", "Rehab")}</a><a href="#oat">Suboxone &amp; {T("méthadone", "methadone")}</a><a href="#long-term">{T("Long terme", "Long-term therapy")}</a><a href="#harm-reduction">Naloxone</a><a href="#faq">FAQ</a></div>
 <div class="card"><h3>{T("Villes", "Cities")}</h3>{"".join(f'<a href="{u(f"city:{k}:{c["slug"]}")}">{e(cname(c))}</a>' for c in cities)}</div>
 <div class="card"><h3>{T("Autres provinces", "Other provinces")}</h3>{"".join(f'<a href="{u("province:" + q["slug"])}">{e(prov(q["slug"])["name"])}</a>' for q in PROVINCES if q["slug"] != k)}</div>
</aside>
</div></section>"""
    schema = [crumb,
              {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": T(f"Traitement des dépendances {ip}", f"Addiction treatment and rehab in {n}"), "url": SITE + u("province:" + k),
               "about": {"@type": "MedicalCondition", "name": T("Trouble lié à l'usage de substances", "Substance use disorder")}, "spatialCoverage": {"@type": "AdministrativeArea", "name": f"{n}, Canada"},
               "lastReviewed": TODAY, "inLanguage": T("fr-CA", "en-CA")}, faq_ld(faq)]
    page("province:" + k, T(f"Traitement des dépendances et thérapie {ip} | Addicto.ca" if len(ip) < 24 else f"Traitement des dépendances {ip} | Addicto.ca", f"Addiction treatment and rehab in {n} | Addicto.ca"),
         T(f"Aide gratuite en dépendance {ip} : lignes d'aide, désintoxication, thérapie, Suboxone, méthadone et ressources par ville.",
           f"Free addiction help in {n}: helplines, detox, rehab, Suboxone and methadone, long-term recovery and resources by city."),
         body, schema, "0.9", "provinces", qc=qc)


def city_page(k, c):
    p = prov(k)
    n, pn, qc = cname(c), p["name"], p.get("suicide") == "811"
    key = f"city:{k}:{c['slug']}"
    auth, auth_url = c["auth"]
    ip = in_prov(p)
    local_now = sorted((r for r in c["res"] if r["type"] in ("crisis", "intake", "detox") and r["phone"]), key=lambda r: ("crisis", "intake", "detox").index(r["type"]))
    first = local_now[0] if local_now else None
    others = [x for x in CITIES[k] if x is not c]
    faq = [(T(f"Où trouver une désintoxication à {n}?", f"Where can I find detox in {n}?"),
            T(f"Les services publics de gestion du sevrage à {n} relèvent de {auth}. {p['access']}", f"Public withdrawal management in {n} is provided through {auth}. {p['access']}")),
           (T(f"Le traitement des dépendances est-il gratuit à {n}?", f"Is addiction treatment free in {n}?"),
            T(f"Oui, les services publics (désintoxication, counselling, thérapie et traitement par agonistes opioïdes) sont couverts pour les résidents {ip}. Les centres privés sont payants.",
              f"Yes. Public services — detox, counselling, rehab programs and opioid agonist treatment — are covered for residents of {pn}. Private centres charge fees.")),
           (T(f"Comment obtenir du Suboxone ou de la méthadone à {n}?", f"How do I get Suboxone or methadone in {n}?"), p["oat"])]
    nav, crumb = trail((T("Trouver de l'aide", "Find help"), "provinces"), (pn, "province:" + k), (n, key))
    callout = (f'<div class="callout">{icon("phone")}<div><b>{e(first["fr"] if L == "fr" else first["name"])}</b><span>{e(first["note"][0 if L == "en" else 1] if first["note"] else T(*reversed(TYPES[first["type"]])))}</span></div><a class="btn" href="{tel(first["phone"])}">{T("Appeler le", "Call")} {e(first["phone"])}</a></div>'
               if first else
               f'<div class="callout">{icon("phone")}<div><b>{T("Commencez ici :", "Start here:")} {e(p["crisis"][0][0])}</b><span>{e(p["access"])}</span></div>{f"<a class=btn href={tel(p["crisis"][0][1])}>{T("Appeler le", "Call")} {e(p["crisis"][0][1])}</a>" if p["crisis"][0][1] else ""}</div>')
    body = f"""<section class="page-head"><div class="wrap">{nav}
<span class="tag">{e(pn)}</span>
<h1>{T(f"Ressources en dépendance à {e(n)}", f"Addiction help and rehab in {e(n)}")}</h1>
<p class="lede">{T(f"Lignes de crise, hôpitaux, désintoxication, thérapie et traitement des opioïdes à {e(n)} ({e(pn)}). Services publics, gratuits pour les résidents : {e(auth)}.", f"Crisis lines, hospitals, detox, rehab and opioid treatment in {e(n)}, {e(pn)}. Public services are provided by {e(auth)} and are free for residents.")}</p>
{callout}
</div></section>
<section class="sec"><div class="wrap doc">
<article class="prose">
 <h2 id="help-now">{T(f"Obtenir de l'aide maintenant à {e(n)}", f"Get help now in {e(n)}")}</h2>
 <p>{T('En cas de surdose, de convulsion ou de danger, composez le <a href="tel:911">911</a> ou rendez-vous à l\'urgence la plus proche.', 'If someone has overdosed, is having a seizure or is in danger, call <a href="tel:911">911</a> or go to the nearest emergency department.')} {suicide_line(qc)}</p>
 <h2 id="local">{T(f"Services et ressources locales à {e(n)}", f"Local services and resources in {e(n)}")}</h2>
 {resource_list(c["res"] + portage_res(k, c["slug"]))}
 {f'<div class="callout">{icon("pin")}<div><b>{T("Carte des centres de thérapie à long terme", "Map of long-term therapy centres")}</b><span>{T(f"{len(CENTRES)} centres avec hébergement d\'un mois et plus : adresses, téléphones, coûts et places couvertes par l\'aide sociale.", f"{len(CENTRES)} residential centres (one month or more): addresses, phone numbers, costs and beds covered by social assistance.")}</span></div><a class="btn" href="{u("qc-therapy")}">{T("Voir la carte", "See the map")}</a></div>' if k == "quebec" else ""}
 <h2 id="provincial">{T(f"Lignes d'aide {ip}", f"{e(pn)} helplines")}</h2>
 {resource_list(p["crisis"])}
 <h2 id="detox">{T(f"Désintoxication et thérapie à {e(n)}", f"Detox and rehab in {e(n)}")}</h2>
 <p>{T(f"À {e(n)}, la gestion du sevrage, le counselling externe et l'orientation vers un traitement en résidence passent par {e(auth)}.", f"In {e(n)}, withdrawal management, outpatient counselling and referral to residential treatment go through {e(auth)}.")} {e(p["access"])} {T(f'Le sevrage d\'<a href="{u("article:alcohol-withdrawal-symptoms")}">alcool</a> ou de <a href="{u("article:benzodiazepine-dependence-and-tapering")}">benzodiazépines</a> peut être dangereux : ne l\'entreprenez pas seul si vous consommez tous les jours.', f'Withdrawal from <a href="{u("article:alcohol-withdrawal-symptoms")}">alcohol</a> or <a href="{u("article:benzodiazepine-dependence-and-tapering")}">benzodiazepines</a> can be dangerous: do not stop alone if you use every day.')}</p>
 {f'<p><a class="btn btn-ghost btn-sm" href="{e(auth_url)}" rel="noopener">{e(auth)} ↗</a></p>' if auth_url else ""}
 <h2 id="oat">{T(f"Suboxone et méthadone à {e(n)}", f"Suboxone and methadone in {e(n)}")}</h2>
 <p>{e(p["oat"])} {T(f'Comparez le <a href="{u("article:suboxone-buprenorphine-treatment")}">Suboxone</a> et la <a href="{u("article:methadone-treatment")}">méthadone</a>.', f'Compare <a href="{u("article:suboxone-buprenorphine-treatment")}">Suboxone</a> and <a href="{u("article:methadone-treatment")}">methadone</a>.')}</p>
 <h2 id="harm-reduction">{T("Naloxone et réduction des méfaits", "Naloxone and harm reduction")}</h2>
 <p>{e(p["extra"])} {T(f'Voyez comment <a href="{u("article:naloxone-overdose-response")}">intervenir lors d\'une surdose</a>.', f'See how to <a href="{u("article:naloxone-overdose-response")}">respond to an overdose</a>.')}</p>
 <h2 id="national">{T("Services nationaux", "National services")}</h2>
 {resource_list(national(qc))}
 <h2 id="faq">{T("Questions fréquentes", "Frequently asked questions")}</h2>
 {faq_html(faq)}
 {f'<h2 id="nearby">{T(f"Autres villes {ip}", f"Other cities in {e(pn)}")}</h2><div class="grid2">' + "".join(city_card(k, x) for x in others) + "</div>" if others else ""}
 <p class="note">{T(f"Information révisée en décembre 2026. Les services, numéros et heures changent — confirmez auprès du service avant de vous déplacer. Une ressource manque? <a href=\"{u('contact')}\">Écrivez-nous</a>.", f"Information reviewed {REVIEWED}. Services, phone numbers and hours change — confirm with the service before you go. Missing a resource? <a href=\"{u('contact')}\">Tell us</a>.")}</p>
</article>
<aside>
 <div class="card sticky"><h3>{T("Sur cette page", "On this page")}</h3><a href="#help-now">{T("Aide immédiate", "Get help now")}</a><a href="#local">{T("Ressources locales", "Local resources")}</a><a href="#provincial">{T("Lignes provinciales", "Provincial lines")}</a><a href="#detox">{T("Désintoxication", "Detox and rehab")}</a><a href="#oat">Suboxone &amp; {T("méthadone", "methadone")}</a><a href="#faq">FAQ</a>
  <hr><a class="btn btn-sm" href="{u("province:" + k)}">{T("Toute la province", "All of")} {e(pn)}</a></div>
 {f'<div class="card"><h3>{T("Autres villes", "Other cities")}</h3>' + "".join(f'<a href="{u(f"city:{k}:{x["slug"]}")}">{e(cname(x))}</a>' for x in others) + "</div>" if others else ""}
</aside>
</div></section>"""
    schema = [crumb,
              {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": T(f"Ressources en dépendance à {n}", f"Addiction help and rehab in {n}"), "url": SITE + u(key),
               "about": {"@type": "MedicalCondition", "name": T("Trouble lié à l'usage de substances", "Substance use disorder")},
               "spatialCoverage": {"@type": "City", "name": n, "containedInPlace": {"@type": "AdministrativeArea", "name": f"{pn}, Canada"}},
               "lastReviewed": TODAY, "inLanguage": T("fr-CA", "en-CA")}, faq_ld(faq)]
    page(key, T(f"Dépendance et désintox à {n} : ressources | Addicto.ca", f"Addiction help, detox and rehab in {n} | Addicto.ca"),
         T(f"Ressources en dépendance à {n} ({pn}) : lignes de crise, hôpitaux, désintoxication, thérapie, Suboxone et méthadone.",
           f"Addiction resources in {n}, {pn}: crisis lines, hospitals, detox, rehab, Suboxone and methadone, and free public services."),
         body, schema, "0.8", "provinces", qc=qc)


# ---------- Quebec long-term therapy directory + map ----------
TH_SEC = [("covered", ("Couverts par l'aide sociale — hommes et mixtes", "Covered by social assistance — men and mixed"), ("Aide sociale", "Social assistance")),
          ("women", ("Couverts par l'aide sociale — femmes", "Covered by social assistance — women"), ("Femmes", "Women")),
          ("indigenous", ("Centres pour les Premières Nations et les Inuits", "Centres for First Nations and Inuit"), ("Autochtones", "Indigenous")),
          ("notcovered", ("Centres privés (non couverts par l'aide sociale)", "Private centres (not covered by social assistance)"), ("Privés", "Private"))]
TH_SEX = {"Mixte": "Mixed", "Hommes seulement": "Men only", "Femmes seulement": "Women only"}
TH_STAY = [("1 mois et moins", "1 month or less"), ("1 à 3 mois", "1 to 3 months"), ("3 mois et plus", "3 months or more")]
TH_REGIONS = ["Outaouais", "Laurentides", "Laval", "Lanaudière", "Montréal", "Montérégie", "Estrie", "Centre-du-Québec", "Mauricie",
              "Chaudière-Appalaches", "Capitale-Nationale", "Bas-Saint-Laurent", "Côte-Nord", "Nord-du-Québec"]
TH_ORDER = sorted(CENTRES, key=lambda c: ([s for s, _, _ in TH_SEC].index(c["sec"]), TH_REGIONS.index(c["region"]), c["name"]))
TH_NUM = {c["id"]: n for n, c in enumerate(TH_ORDER, 1)}


def region_slug(r):
    return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", r).encode("ascii", "ignore").decode().lower()).strip("-")


for _pk, _cs in CITIES.items():
    for _c in _cs:
        if "lat" in _c or "lon" in _c:
            assert isinstance(_c.get("lat"), (int, float)) and isinstance(_c.get("lon"), (int, float)) and 41 < _c["lat"] < 84 and -142 < _c["lon"] < -52, \
                f"cities.json {_pk}/{_c['slug']}: lat/lon must be numbers inside Canada"
REG = {region_slug(r): r for r in TH_REGIONS if any(c["region"] == r for c in CENTRES)}
for _c in CENTRES:
    assert _c["region"] in TH_REGIONS, f"therapy centre {_c['name']}: unknown region {_c['region']!r} (add it to TH_REGIONS)"


def th_xy(lon, lat):
    return ((lon - QCO.LON0) / (QCO.LON1 - QCO.LON0) * QCO.W, (QCO.LAT1 - lat) / (QCO.LAT1 - QCO.LAT0) * QCO.H)


def th_spread(pts, r):
    """Push overlapping markers apart (few points, so O(n^2) is fine). pts: [[x, y]] modified in place."""
    for _ in range(80):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx, dy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
                d = (dx * dx + dy * dy) ** .5 or .01
                if d < 2 * r + 1:
                    k = (2 * r + 1 - d) / 2 / d
                    pts[i][0] -= dx * k; pts[i][1] -= dy * k; pts[j][0] += dx * k; pts[j][1] += dy * k
                    moved = True
        if not moved:
            break


def th_tags(c):
    stays = [T(*x) for x in TH_STAY if x[0] in c["stay"]]
    return ([T(c["sex"], TH_SEX.get(c["sex"], c["sex"]))] if c["sex"] else []) + stays


def th_map():
    """Static SVG that works without JavaScript (numbered markers + Montréal inset); assets/therapy.js adds zoom, pan,
    popups and filters on top of it (the inset is then replaced by zooming)."""
    W, H = QCO.W, QCO.H
    ix0, iy0 = th_xy(-74.58, 46.30); ix1, iy1 = th_xy(-72.80, 45.20)  # inset window in map units
    IX, IY, IW = 14, 14, 330
    ih = IW * (iy1 - iy0) / (ix1 - ix0)
    sc = IW / (ix1 - ix0)
    placed = [c for c in TH_ORDER if c["lat"] and c["lat"] < QCO.LAT1]
    inside = lambda c: ix0 <= th_xy(c["lon"], c["lat"])[0] <= ix1 and iy0 <= th_xy(c["lon"], c["lat"])[1] <= iy1

    def marks(sel, r, cls=""):
        true = [th_xy(c["lon"], c["lat"]) for c in sel]
        pts = [list(t) for t in true]
        th_spread(pts, r)
        out = []
        for c, (tx, ty), (x, y) in zip(sel, true, pts):
            n = TH_NUM[c["id"]]
            out.append(f'<a href="#c-{c["id"]}" class="m m-{c["sec"]}{cls}" data-id="{c["id"]}" data-x="{tx:.1f}" data-y="{ty:.1f}" aria-label="{n}. {e(c["name"])}">'
                       f'<title>{n}. {e(c["name"])}</title><line x1="{tx:.1f}" y1="{ty:.1f}" x2="{x:.1f}" y2="{y:.1f}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}"/>'
                       f'<text x="{x:.1f}" y="{y + r * .38:.1f}" font-size="{r * 1.05:.2f}">{n}</text></a>')
        return "".join(out)
    main = [c for c in placed if not inside(c)]
    # markers inside the inset window are drawn on the main map too (as JS-managed markers), hidden by CSS until JS runs
    hidden_main = marks([c for c in placed if inside(c)], 11, " js-only")
    gx, gy = th_xy(-75.70, 45.48)
    cities = [("Québec", -71.21, 46.81, 14, 18), ("Sherbrooke", -71.89, 45.40, 14, 18), ("Trois-Rivières", -72.55, 46.35, 14, -12),
              ("Rimouski", -68.52, 48.45, 14, 18), ("Baie-Comeau", -68.15, 49.22, 14, 18), ("Sept-Îles", -66.38, 50.21, -14, 4),
              ("Maniwaki", -75.97, 46.38, 14, 18), ("Montréal", -73.57, 45.50, -14, 16)]
    lbl = "".join(f'<text class="lbl{" js-only" if nm == "Montréal" else ""}" data-x="{th_xy(lo, la)[0]:.1f}" data-y="{th_xy(lo, la)[1]:.1f}" data-dx="{dx}" data-dy="{dy}" x="{th_xy(lo, la)[0] + dx:.0f}" y="{th_xy(lo, la)[1] + dy:.0f}"{" text-anchor=end" if dx < 0 else ""}>{nm}</text>'
                  for nm, lo, la, dx, dy in cities)
    return f"""<svg class="thsvg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="thmap-t" data-w="{W}" data-h="{H}" data-geo="{QCO.LON0},{QCO.LON1},{QCO.LAT0},{QCO.LAT1}">
<title id="thmap-t">{T("Carte des centres de thérapie à long terme au Québec", "Map of long-term therapy centres in Quebec")}</title>
<rect class="sea" x="-2000" y="-2000" width="{W + 4000}" height="{H + 4000}"/><path class="nb" d="{QCO.OTHER}"/><path id="qc" class="qc" d="{QCO.QC}"/>
<g class="no-js-only"><rect class="inset-box" x="{ix0:.1f}" y="{iy0:.1f}" width="{ix1 - ix0:.1f}" height="{iy1 - iy0:.1f}"/>
<line class="inset-lead" x1="{IX + IW}" y1="{IY + ih:.1f}" x2="{ix0:.1f}" y2="{iy0:.1f}"/></g>
{lbl}<g class="home" data-x="{gx:.1f}" data-y="{gy:.1f}"><rect x="{gx - 6:.1f}" y="{gy - 6:.1f}" width="12" height="12"/><text class="lbl b" data-x="{gx:.1f}" data-y="{gy:.1f}" data-dx="0" data-dy="24" x="{gx:.0f}" y="{gy + 24:.0f}" text-anchor="middle">Gatineau</text></g>
<g class="marks">{marks(main, 11)}{hidden_main}</g>
<g class="no-js-only"><rect class="inset-bg" x="{IX - 2}" y="{IY - 2}" width="{IW + 4}" height="{ih + 4:.1f}"/>
<svg x="{IX}" y="{IY}" width="{IW}" height="{ih:.1f}" viewBox="{ix0:.1f} {iy0:.1f} {ix1 - ix0:.1f} {iy1 - iy0:.1f}">
<rect class="sea" x="{ix0:.1f}" y="{iy0:.1f}" width="{ix1 - ix0:.1f}" height="{iy1 - iy0:.1f}"/><use href="#qc"/>{marks([c for c in placed if inside(c)], 11 / sc, " inset-m")}</svg>
<text class="lbl b" x="{IX + IW - 8}" y="{IY + 18}" text-anchor="end">{T("Grand Montréal", "Greater Montréal")}</text></g>
</svg>"""


def th_card(c, onmap=True):
    n = TH_NUM[c["id"]]
    tags = th_tags(c)
    web = c["web"]
    sec_short = [s for s in TH_SEC if s[0] == c["sec"]][0][2]
    where = c["city"] or T("Adresse non publiée", "Address not published")
    rows = [(T("Clientèle", "Who it serves"), c["clients"] or (T(c["sex"], TH_SEX.get(c["sex"], c["sex"])) if c["sex"] else "")),
            (T("Durée du séjour", "Length of stay"), ", ".join(T(*x) for x in TH_STAY if x[0] in c["stay"])),
            (T("Places", "Capacity"), c["cap"]),
            (T("Coûts", "Cost"), c["cost"] or (T("Couvert par l'aide sociale (à confirmer avec le centre)", "Covered by social assistance (confirm with the centre)") if c["sec"] in ("covered", "women") else "")),
            (T("Heures", "Hours"), c["hours"]),
            (T("Adresse", "Address"), c["addr"]),
            (T("Temps de route", "Driving time"), f'{T("env.", "about")} {c["drive"]} {T("depuis Gatineau", "from Gatineau")}' if c["drive"] else "")]
    dl = "".join(f"<div><dt>{k}</dt><dd>{e(v)}</dd></div>" for k, v in rows if v)
    links = (f'<a class="web" href="https://{e(web)}" rel="noopener">{T("Site web", "Website")} ↗</a>' if web else "") + \
            (f'<a class="web" href="mailto:{e(c["email"])}">{e(c["email"])}</a>' if c["email"] else "") + \
            (f'<a class="web onmap" href="#thmap" data-id="{c["id"]}">{icon("pin", "ico-sm")}{T("Voir sur la carte", "Show on map")}</a>' if c["lat"] and onmap else "") + \
            (f'<a class="web" href="{u("portage")}">{T("Tous les programmes de Portage", "All Portage programs")} →</a>' if c["id"].startswith("portage-") else "") + \
            f'<a class="web report" href="{e(report_href(c["name"]))}">{T("Signaler une erreur", "Report an error")}</a>'
    call = f'<a class="call" href="{tel(c["phone"].split(" ")[0])}">{icon("phone", "ico-sm")}{e(c["phone"])}</a>' if c["phone"] else ""
    search = " ".join([c["name"], c["city"], c["region"]]).lower()
    return (f'<li class="tc" id="c-{c["id"]}" data-sec="{c["sec"]}" data-region="{e(c["region"])}" data-q="{e(search)}" data-n="{n}" data-name="{e(c["name"])}"{f' data-lat="{c["lat"]}" data-lon="{c["lon"]}"' if c["lat"] else ""} '
            f'data-city="{e(where)}" data-phone="{e(c["phone"])}" data-tel="{e(tel(c["phone"].split(" ")[0])) if c["phone"] else ""}" data-tags="{e(" · ".join(tags))}" data-addr="{e(c["addr"])}" data-sl="{T(*sec_short)}">'
            f'<details><summary><span class="num m-{c["sec"]}">{n}</span><span class="tc-name"><b>{e(c["name"])}</b><small>{e(where)} · {e(c["region"])}</small></span>'
            f'<span class="tc-tags">{"".join(f"<span>{e(t)}</span>" for t in tags)}</span><span class="tc-more" aria-hidden="true"></span></summary>'
            f'<div class="tc-body"><dl>{dl}</dl><div class="tc-act">{links}</div></div></details>{call and f"<div class=tc-call>{call}</div>"}</li>')


def therapy_page():
    k = "quebec"
    p = prov(k)
    key = "qc-therapy"
    nav, crumb = trail((T("Trouver de l'aide", "Find help"), "provinces"), (p["name"], "province:" + k), (T("Thérapie à long terme", "Long-term therapy"), key))
    secs = ""
    for s, lab, _ in TH_SEC:
        cs = [c for c in TH_ORDER if c["sec"] == s]
        secs += f'<section class="th-sec" data-sec="{s}"><h2 id="{s}"><span class="k m-{s}"></span>{T(*lab)} <small>({len(cs)})</small></h2>'
        for reg in TH_REGIONS:
            rc = [c for c in cs if c["region"] == reg]
            if rc:
                secs += f'<div class="th-reg"><h3>{e(reg)}</h3><ul class="tclist">{"".join(th_card(c) for c in rc)}</ul></div>'
        secs += "</section>"
    north = [c for c in TH_ORDER if c["lat"] and c["lat"] >= QCO.LAT1]
    north_btn = "".join(f'<a class="north m-{c["sec"]}" href="#c-{c["id"]}" data-id="{c["id"]}"><span>{TH_NUM[c["id"]]}</span>↑ Kuujjuaq · {T("env. 1 500 km au nord", "about 1,500 km north")}</a>' for c in north)
    regions_opts = "".join(f'<option value="{e(r)}">{e(r)}</option>' for r in TH_REGIONS if any(c["region"] == r for c in CENTRES))
    chips = f'<button type="button" class="chip on" data-f="all">{T("Tous", "All")} <small>{len(CENTRES)}</small></button>' + "".join(
        f'<button type="button" class="chip" data-f="{s}"><span class="k m-{s}"></span>{T(*short)} <small>{sum(c["sec"] == s for c in CENTRES)}</small></button>' for s, _, short in TH_SEC)
    faq = [(T("Qu'est-ce que l'aide financière de dernier recours?", "What is last-resort financial assistance?"),
            T("C'est l'aide sociale du Québec (programmes d'aide sociale et de solidarité sociale). Les personnes qui la reçoivent peuvent obtenir une prestation spéciale qui couvre l'hébergement dans une ressource certifiée en dépendance. Le centre vous aide à faire la demande.",
              "It is Quebec's social assistance (the Social Assistance and Social Solidarity programs). People who receive it can get a special benefit that covers a stay in a certified addiction resource. The centre helps you apply.")),
           (T("Faut-il une référence pour entrer en thérapie?", "Do I need a referral for residential therapy?"),
            T("La plupart des centres acceptent les demandes directes; certains demandent une évaluation du centre de réadaptation en dépendance public (CRD) de votre région ou une désintoxication préalable. Appelez le centre ou le 811, option 2.",
              "Most centres accept direct requests; some ask for an assessment by your region's public addiction rehabilitation centre (CRD) or a completed detox first. Call the centre, or 811 option 2.")),
           (T("Que demander avant de choisir un centre?", "What should I ask before choosing a centre?"),
            T(f'Le délai d\'attente, la durée du programme, les règles (sorties, cellulaire, visites), le suivi médical et la gestion de la médication, l\'accueil des personnes sous traitement par agonistes opioïdes ou avec un trouble de santé mentale, les coûts et le suivi après la thérapie. Voyez notre <a href="{u("article:choosing-residential-therapy-quebec")}">guide pour choisir une thérapie</a>.',
              f'The wait time, program length, house rules (outings, phones, visits), medical follow-up and how medications are handled, whether people on opioid agonist treatment or with a mental health condition are accepted, costs, and aftercare. See our <a href="{u("article:choosing-residential-therapy-quebec")}">guide to choosing a residential therapy</a>.'))]
    n_cov = sum(c["sec"] in ("covered", "women") for c in CENTRES)
    body = f"""<section class="page-head"><div class="wrap">{nav}
<span class="tag">Québec · {len(CENTRES)} {T("centres", "centres")}</span>
<h1>{T("Thérapie à long terme au Québec : carte des centres", "Long-term addiction therapy in Quebec: map of centres")}</h1>
<p class="lede">{T(f"{len(CENTRES)} centres de thérapie avec hébergement d'un mois et plus, dont {n_cov} couverts par l'aide sociale. Filtrez par type ou par région, puis touchez un centre pour voir son téléphone et son adresse.", f"{len(CENTRES)} residential therapy centres (one month or more), {n_cov} of them covered by social assistance. Filter by type or region, then tap a centre to see its phone number and address.")}</p>
</div></section>
<section class="sec"><div class="wrap">
{near_centres_box()}
<nav class="chips th-regions" aria-label="{T("Centres par région", "Centres by region")}"><b>{T("Par région :", "By region:")}</b>{"".join(f'<a href="{u("qc-region:" + rs)}">{e(r)} <small>{sum(c["region"] == r for c in CENTRES)}</small></a>' for rs, r in REG.items())}</nav>
<div class="thx" id="thx">
 <div class="thx-bar" hidden>
  <div class="chips" role="group" aria-label="{T("Type de centre", "Type of centre")}">{chips}</div>
  <div class="thx-f"><label><span class="sr-only">{T("Région", "Region")}</span><select id="thx-region"><option value="">{T("Toutes les régions", "All regions")}</option>{regions_opts}</select></label>
  <label><span class="sr-only">{T("Rechercher", "Search")}</span><input id="thx-q" type="search" placeholder="{T("Nom ou ville…", "Name or town…")}" autocomplete="off"></label>
  <output id="thx-count" aria-live="polite"></output></div>
 </div>
 <figure class="thmap" id="thmap">
  <div class="thmap-view">{th_map()}
   <div class="thmap-zoom" hidden><button type="button" data-z="in" aria-label="{T("Zoom avant", "Zoom in")}">+</button><button type="button" data-z="out" aria-label="{T("Zoom arrière", "Zoom out")}">−</button><button type="button" data-z="reset" aria-label="{T("Vue d'ensemble", "Reset view")}">⤢</button><button type="button" data-z="mtl" class="txt">{T("Montréal", "Montréal")}</button><button type="button" data-z="qc" class="txt">{T("Québec", "Québec")}</button></div>
   {north_btn}
   <div class="thpop" id="thpop" hidden role="dialog" aria-live="polite"></div>
  </div>
  <figcaption>{"".join(f'<span><i class="k m-{s}"></i>{T(*short)}</span>' for s, _, short in TH_SEC)}<span><i class="k home"></i>{T("Gatineau (point de départ des temps de route)", "Gatineau (driving times measured from here)")}</span><span class="thmap-help" hidden>{T("Glissez pour déplacer, pincez ou utilisez + et − pour zoomer.", "Drag to move, pinch or use + and − to zoom.")}</span></figcaption>
 </figure>
 <p class="note"><b>{T("Avant d'appeler :", "Before you call:")}</b> {T('Une thérapie fermée ne remplace pas la désintoxication : le sevrage d\'alcool ou de benzodiazépines doit être encadré médicalement. Pour une évaluation publique et gratuite, appelez le centre de réadaptation en dépendance de votre région ou le <a href="tel:811">811</a>, option 2. Les renseignements des centres sont publiés tels quels.', 'Residential therapy does not replace detox: alcohol or benzodiazepine withdrawal needs medical supervision. For a free public assessment, call your region\'s addiction rehabilitation centre or <a href="tel:811">811</a>, option 2. Centre details are shown as published, in French.')}</p>
 <div class="th-list">{secs}<p class="th-empty" hidden>{T("Aucun centre ne correspond à ces filtres.", "No centre matches these filters.")}</p></div>
</div>
<div class="doc th-after"><article class="prose">
 <h2 id="faq">{T("Questions fréquentes", "Frequently asked questions")}</h2>
 {faq_html(faq)}
 <p class="note">{T(f"Source : bottin régional de thérapie à long terme (décembre 2026). Les coûts, places et conditions changent — confirmez directement auprès du centre. Une erreur? <a href=\"{u('contact')}\">Écrivez-nous</a>.", f"Source: regional long-term therapy directory (December 2026). Costs, beds and conditions change — confirm directly with the centre. Spotted an error? <a href=\"{u('contact')}\">Tell us</a>.")}</p>
</article>
<aside><div class="card"><h3>{T("Villes du Québec", "Quebec cities")}</h3>{"".join(f'<a href="{u(f"city:{k}:{c["slug"]}")}">{e(cname(c))}</a>' for c in CITIES[k])}<hr><a class="btn btn-sm" href="{u("province:" + k)}">{T("Tout le Québec", "All of Quebec")}</a></div></aside></div>
</div></section>"""
    schema = [crumb, {"@context": "https://schema.org", "@type": "ItemList", "name": T("Centres de thérapie à long terme au Québec", "Long-term therapy centres in Quebec"), "url": SITE + u(key),
                      "itemListElement": [{"@type": "ListItem", "position": TH_NUM[c["id"]], "item": {"@type": "MedicalClinic", "name": c["name"], **({"telephone": c["phone"]} if c["phone"] else {}),
                                           **({"address": c["addr"]} if c["addr"] else {})}} for c in TH_ORDER]}, faq_ld(faq)]
    page(key, T("Thérapie à long terme au Québec : carte des centres | Addicto.ca", "Long-term addiction therapy in Quebec: centres map | Addicto.ca"),
         T("Carte des centres de thérapie en dépendance d'un mois et plus au Québec : adresses, téléphones, coûts, aide sociale, hommes, femmes, Autochtones.",
           "Map of Quebec residential addiction therapy centres (1 month+): addresses, phone numbers, costs, social assistance, men, women and Indigenous programs."),
         body, schema, "0.8", "provinces", qc=True, scripts=("therapy.js", "near.js"))


def near_centres_box():
    """Filled by assets/near.js from the centres' coordinates; hidden without JavaScript."""
    return (f'<div class="near near-c card" data-near-centres hidden><div class="near-row"><p><b>{T("Quels centres sont les plus près de moi?", "Which centres are closest to me?")}</b></p>'
            f'<button type="button" class="btn btn-sm" data-near-geo>{icon("locate", "ico-sm")}{T("Utiliser ma position", "Use my location")}</button></div>'
            f'<ol class="near-out" aria-live="polite"></ol><p class="dim small">{T("Votre position reste sur votre appareil : rien n'est envoyé.", "Your location stays on your device: nothing is sent.")}</p></div>')


def region_page(rs):
    reg, key = REG[rs], "qc-region:" + rs
    cs = [c for c in TH_ORDER if c["region"] == reg]
    n, n_cov = len(cs), sum(c["sec"] in ("covered", "women") for c in cs)
    pl = "s" if n > 1 else ""
    nav, crumb = trail((T("Trouver de l'aide", "Find help"), "provinces"), (prov("quebec")["name"], "province:quebec"),
                       (T("Thérapie à long terme", "Long-term therapy"), "qc-therapy"), (reg, key))
    secs = "".join(f'<h2 id="{s}"><span class="k m-{s}"></span>{T(*lab)} <small>({len(x)})</small></h2><ul class="tclist">{"".join(th_card(c, False) for c in x)}</ul>'
                   for s, lab, _ in TH_SEC for x in [[c for c in cs if c["sec"] == s]] if x)
    others = "".join(f'<a href="{u("qc-region:" + o)}">{e(r)}</a>' for o, r in REG.items() if o != rs)
    body = f"""<section class="page-head"><div class="wrap">{nav}
<span class="tag">Québec · {e(reg)}</span>
<h1>{T(f"Thérapie à long terme en dépendance — {reg}", f"Long-term addiction therapy — {reg}")}</h1>
<p class="lede">{T(f"{n} centre{pl} de thérapie avec hébergement d'un mois et plus dans la région {reg}" + ((", tous couverts par l'aide sociale" if n > 1 else ", couvert par l'aide sociale") if n_cov == n else f", dont {n_cov} couvert{'s' if n_cov > 1 else ''} par l'aide sociale" if n_cov else "") + ". Touchez un centre pour voir son téléphone, son adresse et ses conditions.",
                    f"{n} residential addiction therapy centre{pl} (one month or more) in the {reg} region" + ((", all covered by social assistance" if n > 1 else ", covered by social assistance") if n_cov == n else f", {n_cov} covered by social assistance" if n_cov else "") + ". Tap a centre to see its phone number, address and conditions.")}</p>
</div></section>
<section class="sec"><div class="wrap doc"><article class="prose th-region">
{near_centres_box() if n > 1 else ""}
<div class="th-list">{secs}</div>
<p class="note"><b>{T("Avant d'appeler :", "Before you call:")}</b> {T('Une thérapie fermée ne remplace pas la désintoxication : le sevrage d\'alcool ou de benzodiazépines doit être encadré médicalement. Pour une évaluation publique et gratuite, appelez le centre de réadaptation en dépendance de votre région ou le <a href="tel:811">811</a>, option 2. Confirmez les coûts, places et conditions directement auprès du centre.', 'Residential therapy does not replace detox: alcohol or benzodiazepine withdrawal needs medical supervision. For a free public assessment, call your region\'s addiction rehabilitation centre or <a href="tel:811">811</a>, option 2. Confirm costs, beds and conditions directly with the centre.')}</p>
<p><a class="btn" href="{u("qc-therapy")}">{T("Voir la carte de tous les centres du Québec", "See the map of all Quebec centres")}</a></p>
<h2 id="regions">{T("Autres régions", "Other regions")}</h2>
<nav class="chips" aria-label="{T("Autres régions", "Other regions")}">{others}</nav>
</article>
<aside><div class="card sticky"><div class="help-box"><b>{T("Besoin d'aide maintenant?", "Need help now?")}</b><span>{T('Crise suicidaire : <a href="tel:811">811</a>, option 2 · Urgence ou surdose : <a href="tel:911">911</a>', 'Suicidal crisis: <a href="tel:811">811</a>, option 2 · Emergency or overdose: <a href="tel:911">911</a>')}</span><a class="btn btn-sm" href="{u("province:quebec")}">{T("Toutes les ressources du Québec", "All Quebec resources")}</a></div></div></aside>
</div></section>"""
    schema = [crumb, {"@context": "https://schema.org", "@type": "ItemList", "name": T(f"Centres de thérapie en dépendance — {reg}", f"Addiction therapy centres — {reg}"), "url": SITE + u(key),
                      "itemListElement": [{"@type": "ListItem", "position": i, "item": {"@type": "MedicalClinic", "name": c["name"], **({"telephone": c["phone"]} if c["phone"] else {}),
                                           **({"address": c["addr"]} if c["addr"] else {})}} for i, c in enumerate(cs, 1)]}]
    page(key, T(f"Thérapie en dépendance — {reg} | Addicto.ca", f"Addiction therapy centres — {reg}, Quebec | Addicto.ca"),
         T(f"Centres de thérapie en dépendance avec hébergement — région {reg} ({n}) : téléphones, adresses, coûts, durée du séjour et aide sociale.",
           f"Residential addiction therapy centres in the {reg} region of Quebec ({n}): phone numbers, addresses, costs, length of stay and social assistance."),
         body, schema, "0.7", "provinces", qc=True, scripts=("near.js",))

# ---------- articles ----------
def articles_index():
    cats = []
    for a in ARTICLES:
        c = art(a["slug"])["cat"]
        if c not in cats:
            cats.append(c)
    slug = lambda c: re.sub(r"[^a-z]+", "-", c.lower().replace("é", "e").replace("ï", "i")).strip("-")
    nav, crumb = trail(("Articles", "articles"))
    body = f"""<section class="page-head"><div class="wrap">{nav}
<h1>{T("Articles sur la dépendance, la consommation et le traitement", "Articles on addiction, substance use and treatment")}</h1>
<p class="lede">{T("Des guides fondés sur les données probantes sur les opioïdes, l'alcool, les stimulants, le cannabis et les benzodiazépines — leurs risques, complications et traitements, d'après les lignes directrices canadiennes.", "Evidence-based guides on opioids, alcohol, stimulants, cannabis and benzodiazepines — their risks, complications and treatments, written from Canadian guidelines.")}</p>
<nav class="chips" aria-label="{T("Sujets", "Topics")}">{"".join(f'<a href="#{slug(c)}">{e(c)}</a>' for c in cats)}</nav></div></section>
<section class="sec"><div class="wrap">
{"".join(f'<h2 class="group" id="{slug(c)}">{e(c)}</h2><div class="grid3">' + "".join(article_card(art(a["slug"])) for a in ARTICLES if art(a["slug"])["cat"] == c) + "</div>" for c in cats)}
</div></section>"""
    page("articles", T("Articles sur la dépendance : opioïdes, alcool, Suboxone", "Addiction articles: opioids, alcohol, Suboxone & methadone"),
         T("Articles fondés sur les données probantes : crise des opioïdes, alcool, sevrage, Suboxone, méthadone, naloxone, stimulants, cannabis et traitement au Canada.",
           "Evidence-based articles on the opioid crisis, alcohol, withdrawal, Suboxone, methadone, naloxone, stimulants, cannabis and addiction treatment in Canada."),
         body, [crumb], "0.9", "articles")


def article_page(k, i):
    a = art(k)
    body_html = resolve(a["body"])
    heads = re.findall(r"<h2>(.*?)</h2>", body_html)
    ids = [re.sub(r"[^a-z0-9]+", "-", h.lower().translate(str.maketrans("àâçéèêëîïôûùü", "aaceeeeiiouuu"))).strip("-") for h in heads]
    for h, hid in zip(heads, ids):
        body_html = body_html.replace(f"<h2>{h}</h2>", f'<h2 id="{hid}">{h}</h2>', 1)
    words = len(re.sub(r"<[^>]+>", " ", body_html).split())
    prev_a, next_a = art(ARTICLES[i - 1]["slug"]), art(ARTICLES[(i + 1) % len(ARTICLES)]["slug"])
    src_rel, src = cover(a)
    sources = sorted({(CHARTS_FR[m]["source"] if L == "fr" else CHARTS[m]["source"]) for m in re.findall(r"\[\[chart:([^\]]+)\]\]", a["body"])})
    checked = date.fromisoformat(a["checked"]) if a.get("checked") else date.today()
    checked_txt = (f"{checked.day}{'er' if checked.day == 1 else ''} " + ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"][checked.month - 1] + f" {checked.year}") if L == "fr" else f"{checked.strftime('%B')} {checked.day}, {checked.year}"
    links = [f'<li><a href="{e(s["url"])}" rel="noopener">{e(s["title"])}</a></li>' for s in a.get("sources", [])]
    links += [f"<li>{e(s)}</li>" for s in sources]
    nav, crumb = trail(("Articles", "articles"), (short_title(a), "article:" + k))
    body = f"""<section class="page-head art-head"><div class="wrap narrow">{nav}
<span class="tag">{e(a["cat"])}</span>
<h1>{e(a["title"])}</h1>
<p class="lede">{e(a["desc"])}</p>
<p class="meta">{words // 200 or 2} {T("min de lecture", "min read")} · {T("Vérifié le", "Checked on")} <time datetime="{checked.isoformat()}">{checked_txt}</time> · {(T("Révisé par ", "Reviewed by ") + e(a["reviewer"])) if a.get("reviewer") else T("Par l'équipe d'addicto.ca", "By the addicto.ca team")}</p>
</div></section>
<section class="sec art-sec"><div class="wrap doc">
<article class="prose">
 <figure class="cover"><img src="{src}" width="1200" height="630" alt="{T("Illustration :", "Illustration:")} {e(short_title(a))}"></figure>
 <div class="stats3">{"".join(f'<div><b>{e(v)}</b><span>{e(t)}</span></div>' for v, t in a["stats"])}</div>
 {body_html}
 {f'<h2 id="sources">Sources</h2><ul class="sources">' + "".join(links) + "</ul>" if links else ""}
 <p class="note">{T(f"Vérifié par l'équipe d'addicto.ca le {checked_txt} à partir des sources ci-dessus. Une erreur ou une information périmée? Écrivez à", f"Checked by the addicto.ca team on {checked_txt} against the sources above. Spotted an error or something out of date? Email")} <a href="{report_href(a["title"])}">{EMAIL}</a>.</p>
 <p class="note">{disclaimer()} {suicide_line(False)}</p>
 <nav class="prevnext" aria-label="{T("Autres articles", "More articles")}">
  <a href="{u("article:" + prev_a["key"])}"><small>← {T("Précédent", "Previous")}</small><b>{e(prev_a["title"])}</b></a>
  <a href="{u("article:" + next_a["key"])}" class="next"><small>{T("Suivant", "Next")} →</small><b>{e(next_a["title"])}</b></a>
 </nav>
 <h2 id="related">{T("Articles liés", "Related articles")}</h2>
 <div class="grid2">{"".join(article_card(art(s)) for s in a["related"])}</div>
 <h2 id="find-help">{T("Trouver de l'aide dans votre province", "Find help in your province")}</h2>
 <nav class="chips" aria-label="Provinces">{"".join(f'<a href="{u("province:" + p["slug"])}">{e(prov(p["slug"])["name"])}</a>' for p in PROVINCES)}</nav>
</article>
<aside>
 <div class="card sticky"><h3>{T("Dans cet article", "In this article")}</h3>{"".join(f'<a href="#{hid}">{h}</a>' for h, hid in zip(heads, ids))}
  <hr><div class="help-box"><b>{T("Besoin d'aide maintenant?", "Need help now?")}</b><span>{T('Crise : <a href="tel:988">988</a> (Québec : <a href="tel:811">811</a>) · Urgence <a href="tel:911">911</a>', 'Crisis: <a href="tel:988">988</a> (Quebec: <a href="tel:811">811</a>) · Emergency <a href="tel:911">911</a>')}</span><a class="btn btn-sm" href="{u("provinces")}">{T("Trouver des services", "Find services")}</a></div></div>
 <div class="card"><h3>{T("Tous les articles", "All articles")}</h3>{"".join(f'<a href="{u("article:" + x["slug"])}"{" aria-current=page" if x["slug"] == k else ""}>{e(short_title(art(x["slug"])))}</a>' for x in ARTICLES)}</div>
</aside>
</div></section>"""
    png = cover_png(a)
    og_img = f"{SITE}/{src_rel}" if src_rel.endswith(".jpg") else f"{SITE}/{png}" if png else None
    schema = [crumb,
              {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"],
               "image": [og_img or f"{SITE}/assets/og.png"],
               "datePublished": checked.isoformat(), "dateModified": checked.isoformat(), "inLanguage": T("fr-CA", "en-CA"), "wordCount": words,
               "author": {"@type": "Organization", "name": BRAND, "url": SITE + "/"},
               "publisher": {"@type": "Organization", "name": BRAND, "logo": {"@type": "ImageObject", "url": SITE + "/app/icon-512.png"}},
               "mainEntityOfPage": SITE + u("article:" + k), "articleSection": a["cat"]}]
    page("article:" + k, f"{a['title']} | {BRAND}", a["desc"], body, schema, "0.8", "articles",
         image=og_img, kind="article")


# ---------- tools ----------
def scale_card(s):
    sl = SCALE_SLUG[s["id"]]
    return (f'<a class="card link" href="{u("tool:" + sl)}"><span class="tag">{T(*GROUP[s["id"]])}</span>'
            f'<h3>{e(loc(s["short"]))}</h3><p>{e(loc(s["description"]))}</p><span class="more">{len(s["items"])} items · {T("score", "score")} 0–{max_score(s)} →</span></a>')


def calc_cards():
    return f"""<a class="card link" href="{u("tool:diazepam")}">{icon("pill")}<h3>{T("Équivalence diazépam", "Diazepam equivalence")}</h3><p>{T("Convertissez la dose quotidienne de 16 benzodiazépines en équivalent diazépam (Manuel Ashton).", "Convert the daily dose of 16 benzodiazepines to the diazepam equivalent (Ashton Manual).")}</p><span class="more">{T("Calculer", "Calculate")} →</span></a>
 <a class="card link" href="{u("tool:mme")}">{icon("calc")}<h3>{T("Équivalence morphine (MME)", "Morphine equivalence (MME)")}</h3><p>{T("Convertissez les opioïdes en milligrammes d'équivalent morphine orale par jour (CDC 2022).", "Convert opioids to oral morphine milligram equivalents per day (CDC 2022).")}</p><span class="more">{T("Calculer", "Calculate")} →</span></a>
 <a class="card link" href="{u("tool:drinks")}">{icon("glass")}<h3>{T("Verres standard", "Standard drinks")}</h3><p>{T("Comptez les verres standard de bière, de vin et de spiritueux et comparez aux repères canadiens.", "Count standard drinks of beer, wine and spirits and compare with Canada's guidance.")}</p><span class="more">{T("Calculer", "Calculate")} →</span></a>
 <a class="card link" href="{u("tool:timelines")}">{icon("brain")}<h3>{T("Délais de sevrage", "Withdrawal timelines")}</h3><p>{T("Début, pic et durée du sevrage pour 7 classes de drogues.", "Onset, peak and duration of withdrawal for 7 drug classes.")}</p><span class="more">{T("Voir", "View")} →</span></a>"""


def tools_hub():
    groups = {}
    for s in C["scales"]:
        groups.setdefault(T(*GROUP[s["id"]]), []).append(s)
    nav, crumb = trail((T("Outils cliniques", "Clinical tools"), "tools"))
    body = f"""<section class="page-head"><div class="wrap">{nav}
<h1>{T("Outils cliniques pour l'évaluation du sevrage", "Clinical tools for withdrawal assessment")}</h1>
<p class="lede">{T("Calculateurs d'équivalence et échelles de sevrage validées, interactifs et gratuits, pour les infirmières, médecins, pharmaciens et étudiants. Rien n'est enregistré ni envoyé.", "Free interactive equivalence calculators and validated withdrawal scales for nurses, physicians, pharmacists and students. Nothing is saved or sent.")}</p></div></section>
<section class="sec"><div class="wrap">
<h2 class="group">{T("Calculateurs", "Calculators")}</h2><div class="grid2">{calc_cards()}</div>
{"".join(f'<h2 class="group">{T("Échelles", "Scales")} — {g}</h2><div class="grid3">' + "".join(scale_card(s) for s in lst) + "</div>" for g, lst in groups.items())}
</div></section>"""
    page("tools", T("Outils cliniques : CIWA-Ar, COWS, équivalences | Addicto.ca", "Clinical tools: CIWA-Ar, COWS & equivalence calculators | Addicto.ca"),
         T("Outils cliniques gratuits : CIWA-Ar, COWS, CIWA-B et 6 autres échelles, calculateurs d'équivalence diazépam et morphine (MME) et verres standard.",
           "Free clinical tools: CIWA-Ar, COWS, CIWA-B and 6 more scales, diazepam and morphine (MME) equivalence calculators, and a standard drink counter."),
         body, [crumb], "0.9", "tools")


def max_score(s):
    return sum(max(o["value"] for o in (i.get("options") or s["options"])) for i in s["items"])


def band_panel(b):
    if "note" in b:
        what = f"<p>{e(loc(b['note']))}</p>"
    else:
        what = (("<p class=\"alert\">" + e(T("Risque de convulsions — maintenir les précautions contre les convulsions : ridelles rembourrées, aspiration et oxygène à portée de main, déambulation supervisée. Les convulsions de sevrage peuvent survenir sans avertissement.",
                                              "Seizure risk — keep seizure precautions in place: padded bed rails, suction and oxygen at hand, supervised ambulation. Withdrawal seizures can occur without warning.")) + "</p>" if b.get("seizure") else "")
                + f"<h4>{T('Quoi faire', 'What to do')}</h4><ul>" + "".join(f"<li>{e(a)}</li>" for a in b["actions"][L]) + "</ul>"
                f"<p><strong>{T('Aviser / escalader :', 'Notify / escalate:')}</strong> {e(loc(b['notify']))}</p><p><strong>{T('Surveillance :', 'Monitoring:')}</strong> {e(loc(b['monitoring']))}</p>")
    return what


def scale_page(s):
    sl = SCALE_SLUG[s["id"]]
    short, name = loc(s["short"]), loc(s["name"])
    mx, n = max_score(s), len(s["items"])
    related = [x for x in C["scales"] if GROUP[x["id"]] == GROUP[s["id"]] and x is not s] or C["scales"][:3]
    qs = []
    for i, it in enumerate(s["items"]):
        opts = it.get("options") or s["options"]
        hint = f'<p class="hint">{e(loc(it["hint"]))}</p>' if it.get("hint") else ""
        if s["input"] == "select":
            qs.append(f'<div class="q q-sel"><label for="q{i}"><span class="n">{i + 1}</span>{e(loc(it["label"]))}</label>'
                      f'<select id="q{i}" name="q{i}"><option value="">—</option>' + "".join(f'<option value="{o["value"]}">{o["value"]} — {e(loc(o["label"]))}</option>' for o in opts) + "</select></div>")
        else:
            row = not it.get("options") and all(len(loc(o["label"])) < 14 for o in opts)
            qs.append(f'<fieldset class="q"><legend><span class="n">{i + 1}</span>{e(loc(it["label"]))}</legend>{hint}<div class="opts{" opts-row" if row else ""}">'
                      + "".join(f'<label class="opt"><input type="radio" name="q{i}" value="{o["value"]}"><span class="v">{o["value"]}</span><span class="t">{e(loc(o["label"]))}</span></label>' for o in opts)
                      + "</div></fieldset>")
    bands = "".join(f'<div class="sband" data-band data-min="{b["min"]}" data-max="{b["max"]}" hidden><span class="pill t-{b["tone"]}">{e(loc(b["label"]))}</span>{band_panel(b)}</div>' for b in s["bands"])
    table = "".join(f'<tr><td class="num">{b["min"] if b["min"] == b["max"] else str(b["min"]) + "–" + str(b["max"])}</td><td><span class="pill t-{b["tone"]}">{e(loc(b["label"]))}</span></td><td>'
                    + (e(loc(b["note"])) if "note" in b else e("; ".join(b["actions"][L][:2]))) + "</td></tr>" for b in s["bands"])
    nav, crumb = trail((T("Outils cliniques", "Clinical tools"), "tools"), (short, "tool:" + sl))
    body = f"""<section class="page-head"><div class="wrap">{nav}
<span class="tag">{T(*GROUP[s["id"]])}</span>
<h1>{T(f"Calculateur {e(short)}", f"{e(short)} calculator")}</h1>
<p class="lede">{e(name)}. {e(loc(s["description"]))}</p>
<div class="facts"><div><b>{n}</b><span>items</span></div><div><b>0–{mx}</b><span>{T("score", "score range")}</span></div><div><b>{len(s["bands"])}</b><span>{T("niveaux", "risk bands")}</span></div></div></div></section>
<section class="sec"><div class="wrap doc tool">
<article>
 <p class="howto"><strong>{T("Comment coter :", "How to score:")}</strong> {e(loc(s["howTo"]))}</p>
 <form id="scale" class="scale-form" data-scale data-items="{n}" autocomplete="off">{"".join(qs)}</form>
 <a class="minibar" href="#result" aria-hidden="true" tabindex="-1">Score <b data-total>0</b> / {mx}</a>
 <h2 id="interpretation">{T(f"Interprétation du score {e(short)}", f"{e(short)} score interpretation")}</h2>
 <div class="table"><table><thead><tr><th scope="col">Score</th><th scope="col">{T("Niveau", "Band")}</th><th scope="col">{T("Conduite", "Summary")}</th></tr></thead><tbody>{table}</tbody></table></div>
 <p class="note">{disclaimer()}</p>
</article>
<aside>
 <div class="card sticky result" id="result" aria-live="polite">
  <h3>{T("Résultat", "Result")}</h3>
  <p class="total"><b data-total>0</b> <span class="dim">/ {mx}</span></p>
  <p class="dim small"><span data-count>0</span> / {n} {T("items cotés", "items scored")}</p>
  <p class="dim small" data-empty>{T("Cotez les items pour voir le niveau et les interventions.", "Score the items to see the band and actions.")}</p>
  {bands}
  <button class="btn btn-ghost btn-sm" type="reset" form="scale">{T("Tout effacer", "Clear all")}</button>
  <p class="dim small">{T("Rien n'est enregistré ni envoyé.", "Nothing is saved or sent.")}</p>
 </div>
 <div class="card"><h3>{T("Échelles liées", "Related scales")}</h3>{"".join(f'<a href="{u("tool:" + SCALE_SLUG[x["id"]])}">{e(loc(x["short"]))}</a>' for x in related)}<a href="{u("tools")}">{T("Tous les outils", "All tools")}</a></div>
</aside>
</div></section>"""
    schema = [crumb, {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": name, "url": SITE + u("tool:" + sl),
                      "about": {"@type": "MedicalRiskScore", "name": name}, "audience": {"@type": "MedicalAudience", "audienceType": "Clinician"},
                      "lastReviewed": TODAY, "inLanguage": T("fr-CA", "en-CA"), "description": loc(s["description"])}]
    page("tool:" + sl, T(f"Calculateur {short} : échelle et interprétation | Addicto.ca", f"{short} calculator: scoring and interpretation | Addicto.ca"),
         T(f"Calculateur {short} en ligne : {n} items, score de 0 à {mx}, niveau de sévérité et interventions infirmières en direct. Gratuit, rien n'est enregistré.",
           f"Free online {short} calculator: {n} items, score 0–{mx}, with the severity band and nursing actions shown as you go. Nothing is saved."),
         body, schema, "0.8", "tools", scripts=("tools.js",))


def equiv_page(kind):
    benzo = kind == "diazepam"
    rows = C["benzo"] if benzo else C["opioid"]
    unit = T("mg de diazépam/jour", "mg diazepam/day") if benzo else T("MME/jour", "MME/day")
    opts = "".join(f'<option value="{x["id"]}" data-r="{x["ratio"]}" data-t="{x["type"]}">{e(x[L])}</option>' for x in rows)

    def factor(x):
        if x["type"] == "special":
            return T("Ne pas convertir", "Do not convert")
        return (f"× {x['ratio']}" if x["type"] == "mul" else f"÷ {x['ratio']}").replace(".", "," if L == "fr" else ".")

    def ex(x):
        if x["type"] == "special":
            return "—"
        v = round(10 / x["ratio"], 2) if x["type"] == "mul" else round(10 * x["ratio"], 2)
        return f"{fmt(v)} mg ≈ 10 mg {T('de diazépam', 'diazepam') if benzo else T('de morphine orale', 'oral morphine')}"
    table = "".join(f'<tr><td>{e(x[L])}</td><td class="num">{factor(x)}</td><td>{ex(x)}</td></tr>' for x in rows)
    if benzo:
        title, h1 = T("Calculateur d'équivalence diazépam (benzodiazépines)", "Diazepam equivalence calculator for benzodiazepines"), T("Calculateur d'équivalence en diazépam", "Benzodiazepine to diazepam equivalence calculator")
        lede = T("Entrez chaque benzodiazépine, la dose et le nombre de prises par jour : l'équivalent quotidien en diazépam s'affiche, avec le total. Facteurs du Manuel Ashton (équivalents de 10 mg de diazépam).",
                 "Enter each benzodiazepine, the dose and the times per day to get the daily diazepam equivalent and the total. Factors from the Ashton Manual (diazepam 10 mg equivalents).")
        extra = T(f'<h2 id="use">Utilisation clinique</h2><p>L\'équivalence en diazépam sert surtout à planifier une <a href="{u("article:benzodiazepine-dependence-and-tapering")}">diminution graduelle</a> : on passe souvent au diazépam, à longue action, puis on réduit d\'environ 10 % toutes les 1 à 4 semaines. Les symptômes se suivent avec l\'<a href="{u("tool:ciwa-b")}">échelle CIWA-B</a>.</p>',
                  f'<h2 id="use">Clinical use</h2><p>Diazepam equivalence is mainly used to plan a <a href="{u("article:benzodiazepine-dependence-and-tapering")}">gradual taper</a>: patients are often switched to long-acting diazepam, then reduced by about 10% every 1 to 4 weeks. Symptoms are tracked with the <a href="{u("tool:ciwa-b")}">CIWA-B scale</a>.</p>')
        desc = T("Convertissez l'alprazolam, le lorazépam, le clonazépam et 13 autres benzodiazépines en équivalent diazépam quotidien (Manuel Ashton). Gratuit, en ligne.",
                 "Convert alprazolam, lorazepam, clonazepam and 13 other benzodiazepines to the daily diazepam equivalent (Ashton Manual). Free online calculator.")
        thresholds = ""
    else:
        title, h1 = T("Calculateur d'équivalence morphine (MME) des opioïdes", "Opioid morphine equivalent (MME) calculator"), T("Calculateur d'équivalence morphine (MME)", "Opioid to oral morphine equivalent (MME) calculator")
        lede = T("Entrez chaque opioïde, la dose et le nombre de prises par jour pour obtenir les milligrammes d'équivalent morphine orale par jour (MME). Facteurs du guide clinique du CDC (2022). Timbre de fentanyl : entrez les mcg/h et 1 fois par jour.",
                 "Enter each opioid, the dose and the times per day to get oral morphine milligram equivalents per day (MME). Factors from the CDC Clinical Practice Guideline (2022). Fentanyl patch: enter mcg/h and 1 time per day.")
        extra = T(f'<h2 id="use">Seuils de risque</h2><p>Le risque de surdose augmente avec la dose quotidienne : à partir d\'environ 50 MME/jour, réévaluez les bienfaits et les risques et offrez de la <a href="{u("article:naloxone-overdose-response")}">naloxone</a>; évitez d\'augmenter au-delà de 90 MME/jour sans justification. La méthadone et la buprénorphine ne se convertissent pas de façon linéaire — voyez le <a href="{u("article:suboxone-buprenorphine-treatment")}">Suboxone</a> et la <a href="{u("article:methadone-treatment")}">méthadone</a>.</p>',
                  f'<h2 id="use">Risk thresholds</h2><p>Overdose risk rises with the daily dose: from about 50 MME/day, reassess benefits and risks and offer <a href="{u("article:naloxone-overdose-response")}">naloxone</a>; avoid increasing beyond 90 MME/day without careful justification. Methadone and buprenorphine do not convert linearly — see <a href="{u("article:suboxone-buprenorphine-treatment")}">Suboxone</a> and <a href="{u("article:methadone-treatment")}">methadone</a>.</p>')
        desc = T("Convertissez l'oxycodone, l'hydromorphone, le fentanyl et d'autres opioïdes en milligrammes d'équivalent morphine orale par jour (CDC 2022). Gratuit.",
                 "Convert oxycodone, hydromorphone, fentanyl patches and other opioids to oral morphine milligram equivalents per day (CDC 2022). Free online calculator.")
        thresholds = (f'<p class="alert" data-mme="90" hidden>{T("90 MME/jour ou plus : risque de surdose élevé. Évitez d’augmenter sans justification; offrez de la naloxone.", "90 MME/day or more: high overdose risk. Avoid increasing without justification; offer naloxone.")}</p>'
                      f'<p class="warn" data-mme="50" hidden>{T("50 MME/jour ou plus : risque accru. Réévaluez et offrez de la naloxone.", "50 MME/day or more: increased risk. Reassess and offer naloxone.")}</p>')
    nav, crumb = trail((T("Outils cliniques", "Clinical tools"), "tools"), (h1, "tool:" + kind))
    row = (f'<div class="eq-row" data-row><label><span>{T("Médicament", "Medication")}</span><select name="drug"><option value="">{T("Choisir…", "Choose…")}</option>{opts}</select></label>'
           f'<label><span>{T("Dose (mg)", "Dose (mg)")}</span><input name="dose" type="number" inputmode="decimal" min="0" step="any"></label>'
           f'<label><span>{T("Fois / jour", "Times / day")}</span><input name="n" type="number" inputmode="numeric" min="0" step="1" value="1"></label>'
           f'<output class="eq-out" data-out>—</output><button class="x" type="button" data-remove aria-label="{T("Retirer", "Remove")}">×</button></div>')
    body = f"""<section class="page-head"><div class="wrap">{nav}
<span class="tag">{T("Calculateur", "Calculator")}</span>
<h1>{h1}</h1>
<p class="lede">{lede}</p></div></section>
<section class="sec"><div class="wrap doc tool">
<article>
 <form id="calc" class="calc" data-equiv data-dnc="{T("Ne pas convertir", "Do not convert")}" data-unit="{unit}" autocomplete="off">
  <div data-rows>{row}</div>
  <button class="btn btn-ghost btn-sm" type="button" data-add>+ {T("Ajouter un médicament", "Add a medication")}</button>
 </form>
 <a class="minibar" href="#result" aria-hidden="true" tabindex="-1">Total <b data-total>0</b> {unit}</a>
 {extra}
 <h2 id="table">{T("Tableau des facteurs de conversion", "Conversion factor table")}</h2>
 <div class="table"><table><thead><tr><th scope="col">{T("Médicament", "Medication")}</th><th scope="col">{T("Facteur", "Factor")}</th><th scope="col">{T("Équivalence", "Equivalent")}</th></tr></thead><tbody>{table}</tbody></table></div>
 <p class="note">{T("Les équivalences sont approximatives et servent à estimer l'exposition totale seulement — jamais à substituer un médicament dose pour dose; individualisez avec le prescripteur et le pharmacien.", "Equivalences are approximate and estimate total exposure only — never use them to switch one drug for another dose-for-dose; individualize with the prescriber and pharmacist.")} {disclaimer()}</p>
</article>
<aside>
 <div class="card sticky result" id="result" aria-live="polite"><h3>Total</h3><p class="total"><b data-total>0</b> <span class="dim">{unit}</span></p>{thresholds}
  <button class="btn btn-ghost btn-sm" type="reset" form="calc">{T("Tout effacer", "Clear all")}</button><p class="dim small">{T("Rien n'est enregistré ni envoyé.", "Nothing is saved or sent.")}</p></div>
 <div class="card"><h3>{T("Autres outils", "Other tools")}</h3><a href="{u("tool:mme" if benzo else "tool:diazepam")}">{T("Équivalence morphine (MME)", "Morphine equivalence (MME)") if benzo else T("Équivalence diazépam", "Diazepam equivalence")}</a><a href="{u("tool:drinks")}">{T("Verres standard", "Standard drinks")}</a><a href="{u("tool:ciwa-b" if benzo else "tool:cows")}">{"CIWA-B" if benzo else "COWS"}</a><a href="{u("tools")}">{T("Tous les outils", "All tools")}</a></div>
</aside>
</div></section>"""
    schema = [crumb, {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": h1, "url": SITE + u("tool:" + kind),
                      "audience": {"@type": "MedicalAudience", "audienceType": "Clinician"}, "lastReviewed": TODAY, "inLanguage": T("fr-CA", "en-CA")}]
    page("tool:" + kind, title, desc, body, schema, "0.9", "tools", scripts=("tools.js",))


def drinks_page():
    groups = "".join(f'<fieldset class="dgroup"><legend>{e(loc(g["label"]))}</legend>' + "".join(
        f'<label class="dr"><span>{e(loc(f["label"]))}<small>{fmt(f["units"])} {T("verre(s) standard", "standard drink(s)")}</small></span><input type="number" inputmode="numeric" min="0" step="1" placeholder="0" data-u="{f["units"]}" aria-label="{e(loc(f["label"]))}"></label>'
        for f in g["formats"]) + "</fieldset>" for g in C["alcohol"])
    bands = [(0, 2, "low", T("Risque faible", "Low risk")), (3, 6, "moderate", T("Risque modéré", "Moderate risk")), (7, 9999, "severe", T("Risque de plus en plus élevé", "Increasingly high risk"))]
    h1 = T("Calculateur de verres standard d'alcool", "Standard drink calculator")
    nav, crumb = trail((T("Outils cliniques", "Clinical tools"), "tools"), (h1, "tool:drinks"))
    body = f"""<section class="page-head"><div class="wrap">{nav}
<span class="tag">{T("Calculateur", "Calculator")}</span>
<h1>{h1}</h1>
<p class="lede">{T("Entrez le nombre de chaque format consommé pour obtenir le total en verres standard canadiens (13,45 g d'alcool) et le comparer aux Repères canadiens sur l'alcool et la santé.", "Enter how many of each format were consumed to get the total in Canadian standard drinks (13.45 g of alcohol) and compare it with Canada's Guidance on Alcohol and Health.")}</p></div></section>
<section class="sec"><div class="wrap doc tool">
<article>
 <form id="calc" class="calc" data-drinks autocomplete="off">
  <label class="period"><span>{T("Période", "Period")}</span><select name="period"><option value="week">{T("Par semaine", "Per week")}</option><option value="day">{T("Par jour", "Per day")}</option></select></label>
  {groups}
 </form>
 <a class="minibar" href="#result" aria-hidden="true" tabindex="-1">Total <b data-total>0</b> {T("verres", "drinks")}</a>
 <h2 id="guidance">{T("Repères canadiens sur l'alcool et la santé", "Canada's Guidance on Alcohol and Health")}</h2>
 {chart("alcohol-guidance")}
 <p>{T(f'Une consommation quotidienne importante peut entraîner un <a href="{u("article:alcohol-withdrawal-symptoms")}">sevrage dangereux</a>. Pour évaluer le risque, utilisez l\'<a href="{u("tool:audit-c")}">AUDIT-C</a> et la <a href="{u("tool:pawss")}">PAWSS</a>; en savoir plus sur le <a href="{u("article:alcohol-use-disorder")}">trouble lié à l\'usage d\'alcool</a>.', f'Heavy daily drinking can lead to <a href="{u("article:alcohol-withdrawal-symptoms")}">dangerous withdrawal</a>. To assess risk, use the <a href="{u("tool:audit-c")}">AUDIT-C</a> and <a href="{u("tool:pawss")}">PAWSS</a>; read about <a href="{u("article:alcohol-use-disorder")}">alcohol use disorder</a>.')}</p>
 <p class="note">{disclaimer()}</p>
</article>
<aside>
 <div class="card sticky result" id="result" aria-live="polite"><h3>Total</h3>
  <p class="total"><b data-total>0</b> <span class="dim" data-unit-week>{T("verres / semaine", "drinks / week")}</span><span class="dim" data-unit-day hidden>{T("verres / jour", "drinks / day")}</span></p>
  <p class="dim small" data-weekly hidden>≈ <b data-week>0</b> {T("verres par semaine", "drinks per week")}</p>
  {"".join(f'<div class="sband" data-band data-min="{a}" data-max="{b}" hidden><span class="pill t-{t}">{e(lab)}</span></div>' for a, b, t, lab in bands)}
  <button class="btn btn-ghost btn-sm" type="reset" form="calc">{T("Tout effacer", "Clear all")}</button><p class="dim small">{T("Rien n'est enregistré ni envoyé.", "Nothing is saved or sent.")}</p></div>
 <div class="card"><h3>{T("Autres outils", "Other tools")}</h3><a href="{u("tool:audit-c")}">AUDIT-C</a><a href="{u("tool:ciwa-ar")}">CIWA-Ar</a><a href="{u("tool:pawss")}">PAWSS</a><a href="{u("tools")}">{T("Tous les outils", "All tools")}</a></div>
</aside>
</div></section>"""
    schema = [crumb, {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": h1, "url": SITE + u("tool:drinks"), "lastReviewed": TODAY, "inLanguage": T("fr-CA", "en-CA")}]
    page("tool:drinks", T("Calculateur de verres standard d'alcool | Addicto.ca", "Standard drink calculator: beer, wine, spirits | Addicto.ca"),
         T("Convertissez la bière, le vin, les spiritueux et les prêts-à-boire en verres standard canadiens et comparez aux repères canadiens de 2023 sur l'alcool.",
           "Convert beer, wine, spirits and coolers into Canadian standard drinks and compare your weekly total with Canada's 2023 Guidance on Alcohol and Health."),
         body, schema, "0.8", "tools", scripts=("tools.js",))


def timelines_page():
    cards = []
    for x in C["drugs"]:
        t = x["timeline"]
        watch = x["watchFor"][L]
        cards.append(f"""<article class="card drug" id="{x['id']}"><div class="drug-head"><h2>{e(loc(x['name']))}</h2><span class="tag">{e(loc(x['drugClass']))}</span></div>
<p class="risk"><strong>{T("Risque principal :", "Main risk:")}</strong> {e(loc(x['risk']))}</p>
<div class="timeline"><div><span>{T("Début", "Starts")}</span>{e(loc(t['onset']))}</div><div><span>{T("Pic", "Peaks")}</span>{e(loc(t['peak']))}</div><div><span>{T("Durée", "Lasts")}</span>{e(loc(t['duration']))}</div></div>
<div class="cols"><div><h3>{T("Effets", "Effects")}</h3><ul>{"".join(f"<li>{e(i)}</li>" for i in x['effects'][L])}</ul></div>
<div><h3>{T("Sevrage", "Withdrawal")}</h3><p>{e(loc(x['withdrawal']))}</p></div>
<div><h3>{T("À surveiller", "Watch for")}</h3>{"<ul>" + "".join(f"<li>{e(i)}</li>" for i in watch) + "</ul>" if isinstance(watch, list) else f"<p>{e(watch)}</p>"}</div></div></article>""")
    h1 = T("Délais de sevrage des drogues et signes à surveiller", "Drug withdrawal timelines and what to watch for")
    nav, crumb = trail((T("Outils cliniques", "Clinical tools"), "tools"), (T("Délais de sevrage", "Withdrawal timelines"), "tool:timelines"))
    body = f"""<section class="page-head"><div class="wrap">{nav}
<h1>{h1}</h1>
<p class="lede">{T("Quand le sevrage commence, culmine et se résorbe pour la cocaïne, le cannabis, les hallucinogènes, les amphétamines, les solvants, le GHB et le PCP — avec les principaux risques et les signes qui exigent une escalade.", "When withdrawal starts, peaks and settles for cocaine, cannabis, hallucinogens, amphetamines, inhalants, GHB and PCP — with the main risks and the signs that need escalation.")}</p>
<nav class="chips" aria-label="{T("Substances", "Substances")}">{"".join(f'<a href="#{x["id"]}">{e(loc(x["name"]))}</a>' for x in C["drugs"])}</nav></div></section>
<section class="sec"><div class="wrap stack">{"".join(cards)}<p class="note">{T(f'Pour l\'alcool et les opioïdes, voyez le <a href="{u("article:alcohol-withdrawal-symptoms")}">sevrage d\'alcool</a> et le <a href="{u("article:opioid-withdrawal-timeline")}">sevrage d\'opioïdes</a>.', f'For alcohol and opioids, see <a href="{u("article:alcohol-withdrawal-symptoms")}">alcohol withdrawal</a> and <a href="{u("article:opioid-withdrawal-timeline")}">opioid withdrawal</a>.')} {disclaimer()}</p></div></section>"""
    page("tool:timelines", T("Délais de sevrage : cocaïne, cannabis, GHB et plus | Addicto.ca", "Drug withdrawal timelines: cocaine, cannabis, GHB & more | Addicto.ca"),
         T("Début, pic et durée du sevrage de la cocaïne, du cannabis, des hallucinogènes, des amphétamines, des solvants, du GHB et du PCP, et signes d'alerte.",
           "Withdrawal onset, peak and duration for cocaine, cannabis, hallucinogens, amphetamines, inhalants, GHB and PCP, with main risks and warning signs."),
         body, [crumb], "0.7", "tools")


# ---------- about, contact, privacy, sitemap ----------
def about():
    nav, crumb = trail((T("À propos", "About"), "about"))
    body = f"""<section class="page-head"><div class="wrap">{nav}
<h1>{T("À propos d'", "About ")}{BRAND}</h1><p class="lede">{T(f"{BRAND} aide les personnes au Canada à trouver des services en dépendance, à comprendre la consommation et ses traitements, et offre aux cliniciens des outils d'évaluation rapides et validés.", f"{BRAND} helps people in Canada find addiction services, understand substance use and its treatments, and gives clinicians fast, validated assessment tools.")}</p></div></section>
<section class="sec"><div class="wrap narrow prose">
<h2>{T("Ce que nous faisons", "What we do")}</h2><ul><li><strong>{T("Trouver de l'aide", "Find help")} :</strong> {T("une page pour chaque province, territoire et grande ville, avec les lignes d'aide publiques, la désintoxication, la thérapie et le soutien à long terme.", "a page for every province, territory and major city listing public helplines, detox, rehab and long-term support.")}</li>
<li><strong>{T("Comprendre", "Understand")} :</strong> {T("des articles clairs sur la crise des opioïdes, l'alcool, les stimulants, le cannabis, les benzodiazépines et les traitements comme le Suboxone et la méthadone.", "plain-language articles on the opioid crisis, alcohol, stimulants, cannabis, benzodiazepines and treatments such as Suboxone and methadone.")}</li>
<li><strong>{T("Évaluer", "Assess")} :</strong> {T("des calculateurs gratuits et neuf échelles de sevrage validées, en français et en anglais.", "free calculators and nine validated withdrawal scales, in French and English.")}</li></ul>
<h2>{T("Notre façon d'écrire", "How we write")}</h2><p>{T("Le contenu s'appuie sur les lignes directrices cliniques canadiennes (CRISM, CCDUS), l'Agence de la santé publique du Canada, l'Organisation mondiale de la Santé et la recherche évaluée par les pairs, citées sur chaque page. Nous listons d'abord les services publics et n'acceptons aucun paiement pour une inscription.", "Content is based on Canadian clinical guidelines (CRISM, CCSA), the Public Health Agency of Canada, the World Health Organization and peer-reviewed research, cited on each page. We list public services first and do not accept payment for listings.")}</p>
<h2>{T("Sources cliniques des outils", "Clinical sources for the tools")}</h2><ul>
<li>Sullivan JT et al. CIWA-Ar. Br J Addict. 1989.</li><li>Busto UE et al. CIWA-B. J Clin Psychopharmacol. 1989.</li><li>Wesson DR, Ling W. COWS. J Psychoactive Drugs. 2003.</li>
<li>Handelsman L et al. SOWS. Am J Drug Alcohol Abuse. 1987.</li><li>Maldonado JR et al. PAWSS. Alcohol. 2014.</li><li>Bush K et al. AUDIT-C. Arch Intern Med. 1998.</li>
<li>Ewing JA. CAGE. JAMA. 1984.</li><li>Allsop DJ et al. Cannabis Withdrawal Scale. Drug Alcohol Depend. 2011.</li><li>Hughes JR, Hatsukami D. MNWS. Arch Gen Psychiatry. 1986.</li>
<li>Ashton CH. Benzodiazepines: How They Work and How to Withdraw. 2002.</li><li>Dowell D et al. CDC Clinical Practice Guideline for Prescribing Opioids for Pain, 2022. MMWR.</li></ul>
<h2>{T("Important", "Important")}</h2><p>{disclaimer()}</p>
<div class="actions"><a class="btn" href="{u("provinces")}">{T("Trouver de l'aide", "Find help")}</a><a class="btn btn-ghost" href="{u("contact")}">{T("Nous joindre", "Contact us")}</a></div></div></section>"""
    page("about", T("À propos d'Addicto.ca — qui nous sommes", "About Addicto.ca — who we are and how we write"),
         T("Qui nous sommes, notre façon d'écrire et les lignes directrices et recherches derrière les ressources, articles et outils cliniques d'Addicto.ca.",
           "Who we are, how we write and the guidelines and research behind Addicto.ca's addiction resources, articles and clinical tools."),
         body, [crumb], "0.5", "about")


def contact():
    mail = lambda subj: f"mailto:{EMAIL}?subject=" + subj.replace(" ", "%20")
    nav, crumb = trail(("Contact", "contact"))
    body = f"""<section class="page-head"><div class="wrap">{nav}
<h1>{T("Joindre ", "Contact ")}{BRAND}</h1><p class="lede">{T("Une question, une correction ou une ressource à ajouter? Écrivez-nous — nous lisons chaque message.", "Questions, corrections or a resource we should list? Email us — we read every message.")}</p></div></section>
<section class="sec"><div class="wrap narrow">
<div class="callout warn">{icon("phone")}<div><b>{T("Cette boîte n'est pas surveillée pour les urgences.", "This inbox is not monitored for emergencies.")}</b><span>{T(f'Si vous ou une autre personne êtes en danger, composez le 911. En cas de crise suicidaire : 988, ou 811 (option 2) au Québec. Pour trouver un traitement, consultez la <a href="{u("provinces")}">page de votre province</a>.', f'If you or someone else is in danger, call 911. For a suicidal crisis, call or text 988 (811, option 2, in Quebec). To find treatment, see your <a href="{u("provinces")}">province page</a>.')}</span></div></div>
<div class="grid2 mt">
 <a class="card link" href="{mail(T("Question", "Question"))}"><h3>{T("Questions générales", "General questions")}</h3><p>{T("Sur le site, les articles ou les outils cliniques.", "About the site, the articles or the clinical tools.")}</p><span class="more">{EMAIL} →</span></a>
 <a class="card link" href="{mail(T("Suggérer une ressource", "Suggest a resource"))}"><h3>{T("Suggérer une ressource", "Suggest a resource")}</h3><p>{T("Un service public ou agréé à ajouter dans votre province ou votre ville.", "A public or accredited service we should list in your province or city.")}</p><span class="more">{T("Écrivez-nous", "Email us")} →</span></a>
 <a class="card link" href="{mail(T("Correction", "Correction"))}"><h3>{T("Signaler une erreur", "Report an error")}</h3><p>{T("Un numéro périmé, un lien brisé ou une correction clinique.", "An outdated phone number, a broken link or a clinical correction.")}</p><span class="more">{T("Écrivez-nous", "Email us")} →</span></a>
 <a class="card link" href="{mail(T("Partenariat", "Partnership"))}"><h3>{T("Cliniciens et organismes", "Clinicians and organizations")}</h3><p>{T("Commentaires sur les outils, ou leur utilisation dans votre service.", "Feedback on the tools, or using them in your service.")}</p><span class="more">{T("Écrivez-nous", "Email us")} →</span></a>
</div>
<p class="dim mt">{T("Merci de ne pas envoyer de renseignements personnels sur la santé par courriel.", "Please don't send personal health information by email.")}</p></div></section>"""
    page("contact", T("Nous joindre | Addicto.ca", "Contact us | Addicto.ca"),
         T(f"Une question, une ressource en dépendance à suggérer ou une correction à signaler? Écrivez-nous à {EMAIL}.",
           f"A question, an addiction resource to suggest or a correction to report? Email us at {EMAIL}."),
         body, [crumb, {"@context": "https://schema.org", "@type": "ContactPage", "name": T("Nous joindre", "Contact Addicto.ca"), "url": SITE + u("contact")}], "0.4", "contact")


def privacy():
    nav, crumb = trail((T("Confidentialité", "Privacy"), "privacy"))
    body = f"""<section class="page-head"><div class="wrap">{nav}
<h1>{T("Confidentialité", "Privacy")}</h1><p class="lede">{T("Addicto.ca ne recueille aucune donnée personnelle.", "Addicto.ca collects no personal data.")}</p></div></section>
<section class="sec"><div class="wrap narrow prose">
<ul><li><strong>{T("Aucun compte.", "No account.")}</strong> {T("Il n'y a rien à créer.", "There is nothing to sign up for.")}</li>
{T("<li><strong>Statistiques anonymes, sans témoins.</strong> Nous comptons les visites avec Cloudflare Web Analytics, un outil sans témoins : la page vue, le site d'où vous venez, le navigateur, le système, le type d'appareil, le pays (déduit de la connexion) et la vitesse de chargement. Aucun témoin (cookie), aucun identifiant personnel, aucun suivi d'un site à l'autre. Aucune publicité.</li>", "<li><strong>Anonymous statistics, no cookies.</strong> We count visits with Cloudflare Web Analytics, a cookie-free tool: the page viewed, the site you came from, browser, operating system, device type, country (derived from the connection) and page load speed. No cookies, no personal identifiers, no tracking across sites. No advertising.</li>") if CF else T("<li><strong>Aucun suivi.</strong> Aucun outil d'analyse, de publicité ni script tiers. La politique de sécurité des pages bloque toute connexion vers un autre site.</li>", "<li><strong>No tracking.</strong> No analytics, advertising or third-party scripts. The pages' security policy blocks connections to any other site.</li>")}
<li><strong>{T("Aucune donnée de patient ne quitte l'appareil.", "No patient data leaves the device.")}</strong> {T("Les scores et calculs existent seulement dans la page ouverte et s'effacent avec « Tout effacer » ou en la fermant.", "Scores and calculations exist only in the open page and are cleared with “Clear all” or by closing it.")}</li>
<li><strong>{T("Sur votre appareil seulement :", "On your device only:")}</strong> {T("votre thème (jour ou nuit), un compteur de visites qui sert à proposer l'installation du site comme appli à la 3e et à la 5e visite, et une copie des pages consultées pour les lire hors ligne. Rien de cela n'est envoyé; effacer les données du site dans votre navigateur supprime tout.", "your theme (day or night), a visit counter used to offer installing the site as an app on your 3rd and 5th visit, and a copy of the pages you viewed so you can read them offline. None of this is sent anywhere; clearing the site's data in your browser removes it all.")}</li></ul>
<p>{T("Dernière mise à jour", "Last updated")} {TODAY}.</p></div></section>"""
    page("privacy", T("Confidentialité — aucune donnée personnelle | Addicto.ca", "Privacy — no personal data | Addicto.ca"),
         T("Addicto.ca n'a aucun compte, aucun témoin et n'envoie aucune donnée de patient. Statistiques de visite anonymes seulement.",
           "Addicto.ca has no accounts, no cookies and sends no patient data anywhere. Only anonymous visit statistics.") if CF else
         T("Addicto.ca n'a aucun compte, aucun suivi et n'envoie aucune donnée de patient. Seuls votre thème, un compteur de visites et les pages lues hors ligne restent sur votre appareil.",
           "Addicto.ca has no account, no tracking and sends no patient data anywhere. Only your theme, a visit counter and pages saved for offline reading stay on your device."),
         body, [crumb], "0.3")


PORTAGE_KIND = {"youth": ("Jeunes de 14 à 21 ans", "Youth aged 14 to 21"), "community": ("Soutien communautaire, 14 à 21 ans", "Community support, ages 14 to 21"),
                "adult": ("Adultes", "Adults"), "mother": ("Mères et enfants", "Mothers and children"), "mental": ("Santé mentale et dépendance", "Mental health and addiction")}


def portage_page():
    nav, crumb = trail((T("Trouver de l'aide", "Find help"), "provinces"), ("Portage", "portage"))
    def item(x):
        city = CITY[(x["prov"], x["city"])]
        where = T(*reversed(x["addr"])) if x["addr"] else T(*reversed(x["place"]))
        ph = portage_phone(x)
        return (f'<li class="res" id="{x["id"]}"><div><span class="rtag">{T(*PORTAGE_KIND[x["kind"]])}</span><h3>{e(T(x["fr"], x["name"]))}</h3>'
                f'<p>{e(x["note"][0 if L == "en" else 1])}</p><p class="addr">{icon("pin", "ico-sm")}{e(where)}</p>'
                f'<p class="small dim">{T("Voir aussi :", "See also:")} <a href="{u(f"city:{x["prov"]}:{x["city"]}")}">{T("ressources à", "resources in")} {e(cname(city))}</a></p></div>'
                f'<div class="res-act"><a class="call" href="{tel(ph)}">{icon("phone", "ico-sm")}{e(ph)}</a>'
                f'<a class="web" href="{e(T(x["url_fr"], x["url"]))}" rel="noopener">{T("Site web", "Website")} ↗</a></div></li>')
    secs = "".join(f'<h2 id="{pk}">{e(prov(pk)["name"])} <small>({len(xs)})</small></h2><ul class="reslist">{"".join(item(x) for x in xs)}</ul>'
                   for pk in ("quebec", "new-brunswick") for xs in [[x for x in PORTAGE if x["prov"] == pk]] if xs)
    n = len(PORTAGE)
    body = f"""<section class="page-head"><div class="wrap">{nav}
<span class="tag">{T("Québec et Nouveau-Brunswick", "Quebec and New Brunswick")}</span>
<h1>{T("Portage : centres de traitement des dépendances", "Portage: addiction treatment centres")}</h1>
<p class="lede">{T(f"Les {n} programmes de Portage au Québec et au Nouveau-Brunswick, tous gratuits : centres pour les jeunes de 14 à 21 ans, centres pour adultes, un centre mère-enfant et un centre en santé mentale et dépendance. Téléphones, adresses et liens vers chaque programme.",
                    f"All {n} Portage programs in Quebec and New Brunswick, all free: centres for youth aged 14 to 21, adult centres, a mother and child centre and a mental health and addiction centre. Phone numbers, addresses and links to each program.")}</p>
</div></section>
<section class="sec"><div class="wrap narrow prose">
{secs}
<p class="note">{T("Information fournie par Portage en décembre 2026. Les adresses des deux centres de Montréal sont confidentielles. Confirmez les places et les conditions d'admission directement auprès du programme.",
                    "Information provided by Portage in December 2026. The addresses of the two Montreal centres are confidential. Confirm availability and admission criteria directly with the program.")}
 {T("Un numéro ou une adresse a changé?", "A phone number or address has changed?")} <a href="{e(report_href("Portage"))}">{T("Signalez-le-nous", "Let us know")}</a>.</p>
<p>{suicide_line(False)} {T('En cas d\'urgence ou de surdose, composez le <a href="tel:911">911</a>.', 'In an emergency or overdose, call <a href="tel:911">911</a>.')}</p>
</div></section>"""
    schema = [crumb, {"@context": "https://schema.org", "@type": "Organization", "name": "Portage", "url": "https://portage.ca",
                      "subOrganization": [{"@type": "MedicalClinic", "name": T(x["fr"], x["name"]), "telephone": portage_phone(x), "url": T(x["url_fr"], x["url"]),
                                           **({"address": T(*reversed(x["addr"]))} if x["addr"] else {})} for x in PORTAGE]}]
    page("portage", T("Portage : centres de traitement des dépendances", "Portage addiction treatment centres: all programs"),
         T("Les 8 programmes gratuits de Portage au Québec et au Nouveau-Brunswick : jeunes, adultes, mère-enfant, santé mentale. Téléphones et adresses.",
           "Portage's 8 free addiction programs in Quebec and New Brunswick: youth, adults, mother and child, mental health. Phone numbers and addresses."),
         body, schema, "0.6", "provinces")


def sitemap_page():
    groups = [(T("Pages principales", "Main pages"), [("home", T("Accueil", "Home")), ("provinces", T("Trouver de l'aide", "Find help")), ("articles", "Articles"), ("tools", T("Outils cliniques", "Clinical tools")), ("about", T("À propos", "About")), ("contact", "Contact"), ("privacy", T("Confidentialité", "Privacy"))])]
    for p in PROVINCES:
        q = prov(p["slug"])
        groups.append((q["name"], [("province:" + q["key"], q["name"])] + [(f"city:{q['key']}:{c['slug']}", cname(c)) for c in CITIES[q["key"]]]))
    groups.append((T("Thérapie à long terme au Québec", "Long-term therapy in Quebec"), [("qc-therapy", T("Carte de tous les centres", "Map of all centres"))] + [("qc-region:" + rs, r) for rs, r in REG.items()]))
    groups.append((T("Organismes", "Organizations"), [("portage", "Portage")]))
    groups.append(("Articles", [("article:" + a["slug"], art(a["slug"])["title"]) for a in ARTICLES]))
    groups.append((T("Outils cliniques", "Clinical tools"), [("tool:diazepam", T("Équivalence diazépam", "Diazepam equivalence")), ("tool:mme", T("Équivalence morphine (MME)", "Morphine equivalence (MME)")),
                   ("tool:drinks", T("Verres standard", "Standard drinks")), ("tool:timelines", T("Délais de sevrage", "Withdrawal timelines"))]
                   + [("tool:" + SCALE_SLUG[s["id"]], loc(s["name"])) for s in C["scales"]]))
    nav, crumb = trail((T("Plan du site", "Sitemap"), "sitemap"))
    body = f"""<section class="page-head"><div class="wrap">{nav}<h1>{T("Plan du site", "Sitemap")}</h1><p class="lede">{T("Toutes les pages d'", "Every page on ")}{BRAND}.</p></div></section>
<section class="sec"><div class="wrap sitemap">{"".join(f'<div><h2>{e(g)}</h2><ul>' + "".join(f'<li><a href="{u(k)}">{e(t)}</a></li>' for k, t in items) + "</ul></div>" for g, items in groups)}</div></section>"""
    page("sitemap", T("Plan du site | Addicto.ca", "Sitemap | Addicto.ca"),
         T("Toutes les pages d'Addicto.ca : ressources par province et par ville, articles sur la dépendance et le traitement, et outils cliniques.",
           "All pages on Addicto.ca: resources by province and city, articles on addiction and treatment, and clinical tools."),
         body, [crumb], "0.3")


def notfound():
    doc = f"""<!doctype html><html lang="fr-CA" data-theme="light"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; base-uri 'none'; form-action 'none'">
<title>Page introuvable — Page not found | Addicto.ca</title><meta name="robots" content="noindex"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/site.css"><script src="/assets/site.js"></script></head><body><main id="main">
<section class="page-head center"><div class="wrap"><a class="brand" href="/">{LOGO_MARK}<span>addicto<b>.ca</b></span></a>
<h1>Page introuvable</h1><p class="lede">La page demandée n'existe pas ou a été déplacée.</p>
<div class="actions"><a class="btn" href="/">Accueil</a><a class="btn btn-ghost" href="/provinces/">Trouver de l'aide</a><a class="btn btn-ghost" href="/outils/">Outils cliniques</a></div>
<p class="lede mt" lang="en">Page not found. <a href="/en/">English home</a> · <a href="/en/provinces/">Find help</a> · <a href="/en/tools/">Clinical tools</a></p>
<p class="dim">Urgence / Emergency : <a href="tel:911">911</a> · Crise / Crisis : <a href="tel:988">988</a> (Québec : <a href="tel:811">811</a>)</p></div></section></main></body></html>
"""
    open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(doc)


def redirect(old, new):
    """Old English URL -> new page (GitHub Pages has no server redirects)."""
    out = os.path.join(ROOT, old, "index.html")
    if os.path.exists(out):
        return  # a real page lives here
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; base-uri \'none\'; form-action \'none\'">'
        f'<title>Moved | Addicto.ca</title><meta name="robots" content="noindex">'
        f'<link rel="canonical" href="{SITE}{new}"><meta http-equiv="refresh" content="0; url={new}"></head>'
        f'<body><p>This page has moved: <a href="{new}">{SITE}{new}</a></p></body></html>\n')


# ---------- build ----------
GENERATED = ["provinces", "articles", "outils", "en", "a-propos", "contact", "confidentialite", "plan-du-site", "portage",
             "tools", "scales", "calculators", "substances", "about", "privacy", "sitemap", os.path.join("assets", "img")]
for d in GENERATED:
    shutil.rmtree(os.path.join(ROOT, d), ignore_errors=True)
os.makedirs(os.path.join(ROOT, "assets", "img"))
json.dump(ICONS, open(os.path.join(ROOT, "assets", "img", "icons.json"), "w", encoding="utf-8"))  # for the admin's title cards

for L in ("fr", "en"):
    for a in ARTICLES:
        x = art(a["slug"])
        assert all(s in ART for s in x["related"]), a["slug"]
        open(os.path.join(ROOT, "assets", "img", x["slug"] + ".svg"), "w", encoding="utf-8").write(cover_svg(x))
    home(); provinces_index()
    for p in PROVINCES:
        province_page(p["slug"])
        for c in CITIES[p["slug"]]:
            city_page(p["slug"], c)
    therapy_page(); [region_page(rs) for rs in REG]
    articles_index(); [article_page(a["slug"], i) for i, a in enumerate(ARTICLES)]
    tools_hub(); [scale_page(s) for s in C["scales"]]; equiv_page("diazepam"); equiv_page("mme"); drinks_page(); timelines_page()
    about(); contact(); privacy(); portage_page(); sitemap_page()
notfound()

# old English URLs from the first version of the site
L = "en"
for k, new in [("scales", "tools"), ("calculators", "tools"), ("substances", "tool:timelines"), ("about", "about"), ("privacy", "privacy"), ("sitemap", "sitemap"), ("tools", "tools")]:
    redirect(k, u(new))
for s in C["scales"]:
    redirect(f"scales/{SCALE_SLUG[s['id']]}", u("tool:" + SCALE_SLUG[s["id"]]))
for k in list(CALC) + list(SCALE_SLUG.values()):
    redirect(f"tools/{tool_slug(k, 'en')}", u("tool:" + k))
for p in PROVINCES:
    redirect(f"provinces/{p['slug']}", u("province:" + p["slug"]))
for a in ARTICLES:
    redirect(f"articles/{a['slug']}", u("article:" + a["slug"]))

for b in BAD:
    print("SEO LENGTH", b)
assert not BAD, f"{len(BAD)} titles/descriptions out of range"
alt = lambda k: "".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{SITE}/{path(k, lg)}"/>' for h, lg in (("fr-CA", "fr"), ("en-CA", "en"), ("x-default", "fr")))
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + "".join(f"  <url><loc>{SITE}/{path(k, lg)}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority>{alt(k)}</url>\n" for k, pr in pages for lg in ("fr", "en"))
    + "</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /gestion/\nSitemap: {SITE}/sitemap.xml\n")
print(f"{len(pages)} pages x 2 languages written")
