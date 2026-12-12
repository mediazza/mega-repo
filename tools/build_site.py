"""Generate the Addicto.ca website.

Run from the repo root:  python3 tools/build_site.py
- Clinical content (scales, substances, conversion tables) comes from the app's own data (content.json).
- Province resources: tools/content_provinces.py. Articles and charts: tools/content_articles.py.
- Real article photos: drop assets/photos/<article-slug>.jpg (1200x630) and rebuild; otherwise the
  generated illustration in assets/img/<slug>.svg is used.
"""
import json, os, re, html, sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from content_provinces import P as PROVINCES, NATIONAL, REVIEWED
from content_articles import A as ARTICLES, CHARTS

SITE = "https://addicto.ca"
BRAND = "Addicto.ca"
APP = "app/"
EMAIL = "contact@addicto.ca"
C = json.load(open(os.path.join(ROOT, "tools", "content.json"), encoding="utf-8"))
TODAY = date.today().isoformat()

SLUG = {"ciwa-ar": "ciwa-ar", "ciwa-b": "ciwa-b", "cows": "cows", "pawss": "pawss", "auditc": "audit-c",
        "cage": "cage", "sows": "sows", "cws": "cannabis-withdrawal-scale", "mnws": "minnesota-nicotine-withdrawal-scale"}
GROUP = {"ciwa-ar": "Alcohol", "ciwa-b": "Benzodiazepines", "cows": "Opioids", "pawss": "Alcohol", "auditc": "Alcohol",
         "cage": "Alcohol", "sows": "Opioids", "cws": "Cannabis", "mnws": "Nicotine"}
DISCLAIMER = ("Information only. Addicto.ca does not replace medical advice, clinical judgment, a prescriber's order "
              "or your facility's protocol. In an emergency, call 911.")

e = lambda s: html.escape(str(s), quote=True)
en = lambda o: o["en"] if isinstance(o, dict) else o
pages = []  # (path, priority) for the sitemap
ART = {a["slug"]: a for a in ARTICLES}
PROV = {p["slug"]: p for p in PROVINCES}

# 24x24 stroke icons (drawn for this site)
ICONS = {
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
}
LOGO_MARK = ('<svg class="logo-mark" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="16" class="lm-bg"/>'
             '<path d="M19 47 32 16l13 31M24.5 36h15" class="lm-a"/><circle cx="51" cy="46" r="4" class="lm-dot"/></svg>')


def icon(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + "/" + p} for i, (n, p) in enumerate(items)]}


def crumb_nav(r, items):
    """items: [(name, path)]; last one is the current page."""
    parts = [f'<a href="{r}{p}">{e(n)}</a>' for n, p in items[:-1]] + [f"<span>{e(items[-1][0])}</span>"]
    return '<nav class="crumbs" aria-label="Breadcrumb">' + " / ".join(parts) + "</nav>"


def tel(num):
    return "tel:" + re.sub(r"[^0-9]", "", num)


NAV = [("provinces/", "Find help"), ("articles/", "Articles"), ("tools/", "Tools"), ("about/", "About"), ("contact/", "Contact")]


def page(path, title, desc, body, schema=(), priority="0.7", active="", image=None, kind="website"):
    """Write one page. path is '' for home or 'scales/cows/' style; '404' for the error page."""
    if title.endswith(" | " + BRAND) and len(title) > 62:
        title = title[: -len(" | " + BRAND)]  # keep the keywords when the brand would push past ~60 chars
    assert path == "404" or (len(title) <= 65 and 70 <= len(desc) <= 160), (path, len(title), len(desc))
    depth = path.count("/")
    r = "../" * depth or "./"
    if path == "404":
        r = "/"
    links = "".join(f'<a href="{r}{p}"{" aria-current=page" if active == p else ""}>{n}</a>' for p, n in NAV)
    img = image or f"{SITE}/assets/og.png"
    canonical = f"{SITE}/{path}" if path != "404" else SITE + "/"
    doc = f"""<!doctype html>
<html lang="en-CA" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="{"noindex" if path == "404" else "index, follow, max-image-preview:large"}">
<meta name="theme-color" content="#0b1220">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="en_CA">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}assets/logo.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}app/icon-180.png">
<link rel="stylesheet" href="{r}assets/site.css">
<script src="{r}assets/site.js"></script>
{"".join(ld(s) for s in schema)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="crisis"><div class="wrap">{icon("phone", "ico-sm")}<span>Need help now? Call or text <a href="tel:988">988</a> · Overdose or emergency: <a href="tel:911">911</a> · Using alone: <a href="tel:18886886677">1-888-688-6677</a></span></div></div>
<header class="topbar">
 <div class="wrap bar">
  <a class="brand" href="{r}" aria-label="{BRAND} home">{LOGO_MARK}<span>addicto<b>.ca</b></span></a>
  <nav class="links" aria-label="Main">{links}</nav>
  <div class="bar-end">
   <button class="theme" type="button" data-theme-toggle aria-label="Switch between dark and day theme"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
   <a class="btn btn-sm" href="{r}{APP}">Clinical tool</a>
   <details class="menu"><summary aria-label="Menu">☰</summary><nav aria-label="Mobile">{links}<a href="{r}{APP}">Clinical tool</a></nav></details>
  </div>
 </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
 <div class="wrap foot-grid">
  <div><a class="brand" href="{r}">{LOGO_MARK}<span>addicto<b>.ca</b></span></a>
   <p class="dim">Addiction help, evidence-based articles and clinical tools for people across Canada — and the nurses and clinicians who care for them.</p></div>
  <div><h2>Find help</h2><div class="foot-2col">{"".join(f'<a href="{r}provinces/{p["slug"]}/">{e(p["name"])}</a>' for p in PROVINCES)}</div></div>
  <div><h2>Articles</h2>{"".join(f'<a href="{r}articles/{a["slug"]}/">{e(short_title(a))}</a>' for a in ARTICLES[:6])}<a href="{r}articles/">All articles</a></div>
  <div><h2>Tools</h2><a href="{r}{APP}">Clinical tool</a><a href="{r}scales/">Withdrawal scales</a><a href="{r}calculators/">Calculators</a><a href="{r}substances/">Withdrawal timelines</a>
   <h2 class="mt">{BRAND}</h2><a href="{r}about/">About</a><a href="{r}contact/">Contact</a><a href="{r}sitemap/">Sitemap</a><a href="{r}privacy/">Privacy</a></div>
 </div>
 <div class="wrap fine"><p>{DISCLAIMER}</p><p>© {date.today().year} {BRAND}</p></div>
</footer>
</body>
</html>
"""
    out = os.path.join(ROOT, path, "index.html") if path != "404" else os.path.join(ROOT, "404.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    if path != "404":
        pages.append((path, priority, title))


def short_title(a):
    return a["title"].split(":")[0]


# ---------- charts (inline SVG, styled by site.css; native <title> tooltips; data table for a11y) ----------
def fmt(v):
    return f"{v:,.0f}" if v >= 100 else f"{v:g}"


def chart(name):
    c = CHARTS[name]
    W = 640
    if c["type"] == "columns":
        n, H, top, bot = len(c["data"]), 260, 28, 30
        mx = max(v for _, v in c["data"])
        bw = (W - 20) / n
        hi = max(range(n), key=lambda i: c["data"][i][1])
        marks = []
        for i, (lab, v) in enumerate(c["data"]):
            h = (H - top - bot) * v / mx
            x, y = 10 + i * bw + bw * 0.2, H - bot - h
            show = i in (0, hi, n - 1)
            marks.append(f'<g><title>{e(lab)}: {fmt(v)} {e(c["unit"])}</title><rect class="cbar" x="{x:.1f}" y="{y:.1f}" width="{bw * 0.6:.1f}" height="{h:.1f}" rx="4"/>'
                         + (f'<text class="val" x="{x + bw * 0.3:.1f}" y="{y - 8:.1f}" text-anchor="middle">{fmt(v)}</text>' if show else "")
                         + f'<text class="lab" x="{x + bw * 0.3:.1f}" y="{H - 10}" text-anchor="middle">{e(lab)}</text></g>')
        svg = f'<line class="axis" x1="10" y1="{H - bot}" x2="{W - 10}" y2="{H - bot}"/>' + "".join(marks)
        rows = [(lab, f"{fmt(v)}") for lab, v in c["data"]]
    elif c["type"] == "hbar":
        n = len(c["data"]); H = n * 56 + 8
        mx = max(d[1] for d in c["data"])
        marks = []
        for i, (lab, v, disp) in enumerate(c["data"]):
            y = 8 + i * 56
            w = max(6, (W - 140) * v / mx)
            marks.append(f'<g><title>{e(lab)}: {e(disp)}</title><text class="lab" x="0" y="{y + 14}">{e(lab)}</text>'
                         f'<rect class="cbar" x="0" y="{y + 22}" width="{w:.1f}" height="20" rx="4"/>'
                         f'<text class="val" x="{w + 10:.1f}" y="{y + 37}">{e(disp)}</text></g>')
        svg = "".join(marks)
        rows = [(lab, disp) for lab, v, disp in c["data"]]
    else:  # ranges on a shared axis
        n = len(c["data"]); top = 8; H = n * 56 + 40
        ax = c["axis_max"]; sx = lambda t: (W - 20) * t / ax
        ticks = [round(ax * k / 4) for k in range(5)]
        grid = "".join(f'<line class="grid" x1="{sx(t):.1f}" y1="{top}" x2="{sx(t):.1f}" y2="{H - 26}"/>'
                       f'<text class="lab" x="{sx(t):.1f}" y="{H - 8}" text-anchor="{"start" if t == 0 else "middle"}">{t} {e(c["unit"]) if t == ax else ""}</text>' for t in ticks)
        marks = []
        for i, (lab, a, b) in enumerate(c["data"]):
            y = top + i * 56
            marks.append(f'<g><title>{e(lab)}: {a}–{b} {e(c["unit"])}</title><text class="lab" x="0" y="{y + 14}">{e(lab)}</text>'
                         f'<rect class="cbar" x="{sx(a):.1f}" y="{y + 22}" width="{max(6, sx(b) - sx(a)):.1f}" height="18" rx="4"/></g>')
        svg = grid + "".join(marks)
        rows = [(lab, f"{a}–{b} {c['unit']}") for lab, a, b in c["data"]]
    table = ('<details class="data"><summary>Show data table</summary><table><thead><tr><th scope="col">Category</th><th scope="col">Value</th></tr></thead><tbody>'
             + "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in rows) + "</tbody></table></details>")
    return (f'<figure class="chart"><figcaption><strong>{e(c["title"])}</strong></figcaption>'
            f'<svg viewBox="-2 0 {W + 4} {H}" role="img" aria-label="{e(c["title"])}">{svg}</svg>'
            f'<p class="src">Source: {e(c["source"])}.{" " + e(c["note"]) if c.get("note") else ""}</p>{table}</figure>')


def resolve(text, r):
    """Replace [[a:slug|text]], [[p:slug|text]], [[t:path|text]] and [[chart:name]] tokens."""
    def sub(m):
        kind, rest = m.group(1), m.group(2)
        if kind == "chart":
            return chart(rest)
        target, label = rest.split("|", 1)
        if kind == "a":
            assert target in ART, target
            return f'<a href="{r}articles/{target}/">{label}</a>'
        if kind == "p":
            assert target in PROV, target
            return f'<a href="{r}provinces/{target}/">{label}</a>'
        return f'<a href="{r}{target}">{label}</a>'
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


def cover(a, r):
    photo = os.path.join(ROOT, "assets", "photos", a["slug"] + ".jpg")
    src = f"assets/photos/{a['slug']}.jpg" if os.path.exists(photo) else f"assets/img/{a['slug']}.svg"
    return src, f'{r}{src}'


def article_card(a, r):
    _, src = cover(a, r)
    words = len(re.sub(r"<[^>]+>", " ", a["body"]).split())
    return (f'<a class="card link acard" href="{r}articles/{a["slug"]}/"><img src="{src}" width="1200" height="630" alt="" loading="lazy">'
            f'<span class="tag">{e(a["cat"])}</span><h3>{e(a["title"])}</h3><p>{e(a["desc"])}</p><span class="more">{max(2, round(words / 200))} min read →</span></a>')


def province_card(p, r):
    return (f'<a class="card link pcard" href="{r}provinces/{p["slug"]}/">{icon("pin")}<span><b>{e(p["name"])}</b>'
            f'<small>{"Territory" if p["kind"] == "territory" else "Province"} · {e(p["abbr"])}</small></span></a>')


def cta(r, text="Open the clinical tool"):
    return f'<a class="btn" href="{r}{APP}">{text}</a>'


def max_score(s):
    return sum(max(o["value"] for o in (i.get("options") or s["options"])) for i in s["items"])


def band_rows(s):
    out = []
    for b in s["bands"]:
        if "note" in b:
            what = f"<p>{e(en(b['note']))}</p>"
        else:
            what = ("<ul>" + "".join(f"<li>{e(a)}</li>" for a in b["actions"]["en"]) + "</ul>"
                    f"<p><strong>Notify:</strong> {e(en(b['notify']))}</p><p><strong>Monitoring:</strong> {e(en(b['monitoring']))}</p>")
        rng = f"{b['min']}" if b["min"] == b["max"] else f"{b['min']}–{b['max']}"
        out.append(f'<tr><td class="num">{rng}</td><td><span class="pill t-{b["tone"]}">{e(en(b["label"]))}</span></td><td>{what}</td></tr>')
    return "".join(out)


def items_html(s):
    if s["input"] == "rows":  # each item has its own anchors
        return "".join(
            f'<details class="item"><summary><span class="n">{i + 1}</span>{e(en(it["label"]))}'
            f'<span class="dim small">0–{max(o["value"] for o in it["options"])} pts</span></summary>'
            + (f'<p class="dim">{e(en(it["hint"]))}</p>' if it.get("hint") else "")
            + '<ol class="anchors">' + "".join(f'<li><b>{o["value"]}</b>{e(en(o["label"]))}</li>' for o in it["options"]) + "</ol></details>"
            for i, it in enumerate(s["items"]))
    legend = ""
    if s["options"]:
        if s["input"] == "select":
            legend = f'<p class="dim">Each item is rated {s["options"][0]["value"]}–{s["options"][-1]["value"]}.</p>'
        else:
            legend = '<p class="legend">' + " · ".join(f'<b>{o["value"]}</b> {e(en(o["label"]))}' for o in s["options"]) + "</p>"
    rows = []
    for i, it in enumerate(s["items"]):
        opts = it.get("options")
        extra = ('<ol class="anchors">' + "".join(f'<li><b>{o["value"]}</b>{e(en(o["label"]))}</li>' for o in opts) + "</ol>") if opts else ""
        rows.append(f'<li><span class="n">{i + 1}</span><div>{e(en(it["label"]))}{extra}</div></li>')
    return legend + '<ol class="itemlist">' + "".join(rows) + "</ol>"


def scale_card(r, s):
    return (f'<a class="card link" href="{r}scales/{SLUG[s["id"]]}/"><span class="tag">{GROUP[s["id"]]}</span>'
            f'<h3>{e(en(s["short"]))}</h3><p>{e(en(s["description"]))}</p><span class="more">{len(s["items"])} items · score 0–{max_score(s)} →</span></a>')



# ---------- scales ----------
def scales_index():
    r = "../"
    groups = {}
    for s in C["scales"]:
        groups.setdefault(GROUP[s["id"]], []).append(s)
    body = f"""<section class="page-head"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <a href="{r}tools/">Tools</a> / <span>Scales</span></nav>
<h1>Withdrawal assessment scales</h1>
<p class="lede">Nine validated scales for alcohol, opioid, benzodiazepine, cannabis and nicotine withdrawal and screening — with every item, the scoring anchors and the meaning of each score.</p>
<div class="actions">{cta(r, "Score a patient now")}</div></div></section>
<section class="sec"><div class="wrap">
{"".join(f'<h2 class="group">{g}</h2><div class="grid3">' + "".join(scale_card(r, s) for s in lst) + "</div>" for g, lst in groups.items())}
</div></section>"""
    page("scales/", "Withdrawal scales: CIWA-Ar, COWS, CIWA-B, PAWSS & more | Addicto.ca",
         "Nine validated withdrawal and screening scales in one place: CIWA-Ar, CIWA-B, COWS, PAWSS, AUDIT-C, CAGE, SOWS, cannabis and nicotine withdrawal scales.",
         body, [crumbs([("Home", ""), ("Tools", "tools/"), ("Scales", "scales/")])], "0.9", "tools/")


def scale_page(s):
    r = "../../"
    slug, short, name = SLUG[s["id"]], en(s["short"]), en(s["name"])
    mx = max_score(s)
    related = [x for x in C["scales"] if GROUP[x["id"]] == GROUP[s["id"]] and x is not s] or C["scales"][:3]
    body = f"""<section class="page-head"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <a href="{r}tools/">Tools</a> / <a href="{r}scales/">Scales</a> / <span>{e(short)}</span></nav>
<span class="tag">{GROUP[s["id"]]}</span>
<h1>{e(name)}</h1>
<p class="lede">{e(en(s["description"]))}</p>
<div class="facts"><div><b>{len(s["items"])}</b><span>items</span></div><div><b>0–{mx}</b><span>score range</span></div><div><b>{len(s["bands"])}</b><span>risk bands</span></div></div>
<div class="actions">{cta(r, f"Score {e(short)} now")}</div></div></section>
<section class="sec"><div class="wrap doc">
<article>
 <h2 id="how-to-score">How to score the {e(short)}</h2><p>{e(en(s["howTo"]))}</p>
 <h2 id="items">{e(short)} items and scoring</h2>{items_html(s)}
 <h2 id="interpretation">{e(short)} score interpretation</h2>
 <div class="table"><table><thead><tr><th scope="col">Score</th><th scope="col">Band</th><th scope="col">What to do</th></tr></thead><tbody>{band_rows(s)}</tbody></table></div>
 <p class="note">{DISCLAIMER}</p>
</article>
<aside>
 <div class="card sticky"><h3>On this page</h3><a href="#how-to-score">How to score</a><a href="#items">Items and scoring</a><a href="#interpretation">Score interpretation</a>
 <hr><p class="dim small">Score it live with the total, band and actions shown as you go.</p>{cta(r, "Open the calculator")}</div>
 <div class="card"><h3>Related scales</h3>{"".join(f'<a href="{r}scales/{SLUG[x["id"]]}/">{e(en(x["short"]))}</a>' for x in related)}</div>
</aside>
</div></section>"""
    schema = [crumbs([("Home", ""), ("Tools", "tools/"), ("Scales", "scales/"), (short, f"scales/{slug}/")]),
              {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": name, "url": f"{SITE}/scales/{slug}/",
               "about": {"@type": "MedicalRiskScore", "name": name}, "audience": {"@type": "MedicalAudience", "audienceType": "Clinician"},
               "lastReviewed": TODAY, "inLanguage": "en", "description": en(s["description"])}]
    page(f"scales/{slug}/", f"{short} scale: scoring guide and calculator | Addicto.ca",
         f"{short}: {len(s['items'])} items, score 0–{mx}. Every item, scoring anchor and score interpretation, with a free online calculator.", body, schema, "0.8", "tools/")


# ---------- calculators ----------
def fmt_factor(x):
    if x["type"] == "special":
        return "Do not convert"
    return f"× {x['ratio']}" if x["type"] == "mul" else f"÷ {x['ratio']}"


def calculators():
    r = "../"
    alc = "".join(f'<tr><th scope="rowgroup" colspan="2">{e(en(g["label"]))}</th></tr>' + "".join(
        f'<tr><td>{e(en(f["label"]))}</td><td class="num">{f["units"]}</td></tr>' for f in g["formats"]) for g in C["alcohol"])
    def eq(rows, unit):
        out = []
        for x in rows:
            if x["type"] == "special":
                ex = "—"
            else:
                ex = round(10 / x["ratio"], 2) if x["type"] == "mul" else round(10 * x["ratio"], 2)
                ex = f"{ex:g} mg ≈ 10 mg {unit}"
            out.append(f'<tr><td>{e(x["en"])}</td><td class="num">{fmt_factor(x)}</td><td>{ex}</td></tr>')
        return "".join(out)
    body = f"""<section class="page-head"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <a href="{r}tools/">Tools</a> / <span>Calculators</span></nav>
<h1>Substance conversion calculators</h1>
<p class="lede">Standard drinks, benzodiazepine to diazepam equivalents and opioid to oral morphine milligram equivalents (MME) — the reference tables behind the Addicto calculators.</p>
<div class="actions">{cta(r, "Use the calculators")}</div></div></section>
<section class="sec"><div class="wrap doc">
<article>
 <h2 id="alcohol">Standard drinks (alcohol units)</h2>
 <p>One standard drink contains about 13.6 g of pure alcohol (Canadian standard). Count every format consumed in a typical day to estimate the daily total.</p>
 <div class="table"><table><thead><tr><th scope="col">Format</th><th scope="col">Standard drinks</th></tr></thead><tbody>{alc}</tbody></table></div>
 <h2 id="benzodiazepines">Benzodiazepine to diazepam equivalence</h2>
 <p>Multiply or divide the daily dose by the factor to get the diazepam-equivalent dose. Factors follow the Ashton Manual (diazepam 10 mg equivalents).</p>
 <div class="table"><table><thead><tr><th scope="col">Medication</th><th scope="col">Factor</th><th scope="col">Equivalent</th></tr></thead><tbody>{eq(C["benzo"], "diazepam")}</tbody></table></div>
 <h2 id="opioids">Opioid to oral morphine equivalents (MME)</h2>
 <p>Multiply the total daily dose by the factor to get oral morphine milligram equivalents per day (CDC Clinical Practice Guideline, 2022). Fentanyl patches are entered in mcg/h. Methadone and buprenorphine are not converted because their equivalence is non-linear.</p>
 <div class="table"><table><thead><tr><th scope="col">Medication</th><th scope="col">Factor</th><th scope="col">Equivalent</th></tr></thead><tbody>{eq(C["opioid"], "oral morphine")}</tbody></table></div>
 <p class="note">Equivalences are approximate and estimate total exposure only. Never use them to switch one drug for another dose-for-dose; individualize with the prescriber and pharmacist. {DISCLAIMER}</p>
</article>
<aside><div class="card sticky"><h3>On this page</h3><a href="#alcohol">Standard drinks</a><a href="#benzodiazepines">Benzodiazepines</a><a href="#opioids">Opioids (MME)</a><hr>{cta(r, "Open the calculators")}</div></aside>
</div></section>"""
    schema = [crumbs([("Home", ""), ("Tools", "tools/"), ("Calculators", "calculators/")]),
              {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": "Substance conversion calculators", "url": f"{SITE}/calculators/",
               "audience": {"@type": "MedicalAudience", "audienceType": "Clinician"}, "lastReviewed": TODAY}]
    page("calculators/", "Benzodiazepine, opioid MME & standard drink tables | Addicto.ca",
         "Benzodiazepine to diazepam equivalence (Ashton Manual), opioid to oral morphine equivalents (CDC 2022) and standard drink tables for clinicians.",
         body, schema, "0.8", "tools/")


# ---------- substances ----------
def substances():
    r = "../"
    cards = []
    for x in C["drugs"]:
        t = x["timeline"]
        cards.append(f"""<article class="card drug" id="{x['id']}"><div class="drug-head"><h2>{e(en(x['name']))}</h2><span class="tag">{e(en(x['drugClass']))}</span></div>
<p class="risk"><strong>Main risk:</strong> {e(en(x['risk']))}</p>
<div class="timeline"><div><span>Starts</span>{e(en(t['onset']))}</div><div><span>Peaks</span>{e(en(t['peak']))}</div><div><span>Lasts</span>{e(en(t['duration']))}</div></div>
<div class="cols"><div><h3>Effects</h3><ul>{"".join(f"<li>{e(i)}</li>" for i in x['effects']['en'])}</ul></div>
<div><h3>Withdrawal</h3><p>{e(en(x['withdrawal']))}</p></div>
<div><h3>Watch for</h3>{"<ul>" + "".join(f"<li>{e(i)}</li>" for i in x['watchFor']['en']) + "</ul>" if isinstance(x['watchFor']['en'], list) else f"<p>{e(en(x['watchFor']))}</p>"}</div></div></article>""")
    body = f"""<section class="page-head"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <a href="{r}tools/">Tools</a> / <span>Substances</span></nav>
<h1>Drug withdrawal timelines and what to watch for</h1>
<p class="lede">When withdrawal starts, peaks and settles for cocaine, cannabis, hallucinogens, amphetamines, inhalants, GHB and PCP — with the main risks and the signs that need escalation.</p>
<nav class="chips" aria-label="Substances">{"".join(f'<a href="#{x["id"]}">{e(en(x["name"]))}</a>' for x in C["drugs"])}</nav></div></section>
<section class="sec"><div class="wrap stack">{"".join(cards)}<p class="note">{DISCLAIMER}</p></div></section>"""
    page("substances/", "Drug withdrawal timelines: cocaine, cannabis, GHB & more | Addicto.ca",
         "Withdrawal onset, peak and duration for cocaine, cannabis, hallucinogens, amphetamines, inhalants, GHB and PCP, with main risks and warning signs.",
         body, [crumbs([("Home", ""), ("Tools", "tools/"), ("Substances", "substances/")])], "0.7", "tools/")


def privacy():
    r = "../"
    body = f"""<section class="page-head"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <span>Privacy</span></nav>
<h1>Privacy</h1><p class="lede">Addicto.ca collects nothing.</p></div></section>
<section class="sec"><div class="wrap narrow prose">
<ul><li><strong>No account.</strong> There is nothing to sign up for.</li>
<li><strong>No tracking.</strong> No analytics, advertising or third-party scripts. The pages' security policy blocks connections to any other site.</li>
<li><strong>No patient data leaves the device.</strong> Scores and entries exist only in the open page and are cleared with “Clear all” or by closing it.</li>
<li><strong>Two preferences are saved on your device:</strong> your theme (dark or day) and your language. Nothing else is stored.</li></ul>
<p>Last updated {TODAY}.</p></div></section>"""
    page("privacy/", "Privacy — Addicto.ca collects no data", "Addicto.ca has no account, no tracking and sends no patient data anywhere. Only your theme and language are saved on your device.",
         body, [crumbs([("Home", ""), ("Privacy", "privacy/")])], "0.3")



# ---------- home ----------
def home():
    r = "./"
    featured = [ART[s] for s in ("opioid-crisis-in-canada", "alcohol-use-disorder", "suboxone-buprenorphine-treatment",
                                 "methadone-treatment", "alcohol-withdrawal-symptoms", "addiction-treatment-options")]
    faq = [("Is addiction treatment free in Canada?", "Public addiction services — withdrawal management, counselling, many residential programs and opioid agonist treatment — are covered by provincial and territorial health plans. Private rehab centres charge fees. Each province page lists the public access point."),
           ("Where do I start if I want help?", "Call your province's addiction helpline or intake line (listed on each province page), talk to a family doctor or nurse practitioner, or walk in to a rapid-access addiction clinic where available. In a crisis, call or text 988."),
           ("What are Suboxone and methadone?", "They are medications for opioid use disorder. Both prevent withdrawal and cravings and cut the risk of death by more than half. Suboxone (buprenorphine/naloxone) is first-line in Canada; methadone is an effective alternative."),
           ("Is Addicto.ca a medical service?", "No. Addicto.ca provides information, links to public services and clinical tools for professionals. It does not replace medical advice. In an emergency, call 911.")]
    body = f"""
<section class="hero">
 <div class="wrap hero-grid">
  <div>
   <p class="eyebrow">Canada-wide · Free · Evidence-based</p>
   <h1>Addiction help, information and tools across Canada</h1>
   <p class="lede">Find public addiction treatment, detox and long-term recovery services in your province, understand substance use and its treatments, and use validated clinical tools — all in one place.</p>
   <div class="actions"><a class="btn" href="provinces/">Find help in your province</a><a class="btn btn-ghost" href="articles/">Read the articles</a></div>
   <ul class="ticks"><li>All 13 provinces and territories</li><li>Written from Canadian guidelines</li><li>No tracking</li></ul>
  </div>
  <figure class="hero-art"><img src="assets/img/{featured[0]["slug"]}.svg" width="1200" height="630" alt="Chart icon over a teal background: the opioid crisis in Canada"></figure>
 </div>
</section>

<section class="sec" id="provinces">
 <div class="wrap">
  <div class="sec-head"><p class="eyebrow">Find help</p><h2>Addiction treatment and rehab by province and territory</h2>
   <p class="dim">Helplines, detox, rehab and long-term therapy in each province and territory, with public services first.</p></div>
  <div class="grid-prov">{"".join(province_card(p, r) for p in PROVINCES)}</div>
 </div>
</section>

<section class="sec alt">
 <div class="wrap">
  <div class="sec-head"><p class="eyebrow">Articles</p><h2>Understand addiction, its risks and its treatments</h2></div>
  <div class="grid3">{"".join(article_card(a, r) for a in featured)}</div>
  <div class="actions center"><a class="btn btn-ghost" href="articles/">See all {len(ARTICLES)} articles</a></div>
 </div>
</section>

<section class="sec">
 <div class="wrap two">
  <div><p class="eyebrow">The scale of the problem</p><h2>Why it matters</h2>
   <p class="dim">Opioid deaths in Canada more than doubled between 2016 and 2023, and alcohol remains the substance that causes the most harm overall. Treatment works: opioid agonist treatment alone cuts the risk of death by more than half.</p>
   <div class="actions"><a class="btn btn-ghost" href="articles/opioid-crisis-in-canada/">The opioid crisis in Canada →</a></div></div>
  <div>{chart("opioid-deaths")}</div>
 </div>
</section>

<section class="sec alt">
 <div class="wrap">
  <div class="sec-head"><p class="eyebrow">For nurses and clinicians</p><h2>Clinical tools and calculators</h2></div>
  <div class="grid4">
   <a class="card link" href="{APP}">{icon("calc")}<h3>Clinical tool</h3><p>Score CIWA-Ar, COWS and 7 more scales with actions at every score. Bilingual, works offline.</p><span class="more">Open →</span></a>
   <a class="card link" href="scales/">{icon("clock")}<h3>Withdrawal scales</h3><p>Every item, scoring anchor and interpretation for 9 validated scales.</p><span class="more">Browse →</span></a>
   <a class="card link" href="calculators/">{icon("pill")}<h3>Calculators</h3><p>Standard drinks, benzodiazepine equivalence and opioid MME tables.</p><span class="more">View →</span></a>
   <a class="card link" href="substances/">{icon("brain")}<h3>Withdrawal timelines</h3><p>When withdrawal starts, peaks and ends for 7 drug classes.</p><span class="more">View →</span></a>
  </div>
 </div>
</section>

<section class="sec">
 <div class="wrap narrow">
  <div class="sec-head"><p class="eyebrow">FAQ</p><h2>Common questions</h2></div>
  {"".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)}
 </div>
</section>

<section class="sec">
 <div class="wrap cta-band"><h2>Ready to take the first step?</h2><p>Free, confidential public services are available in every province and territory.</p><a class="btn" href="provinces/">Find help near you</a></div>
</section>"""
    schema = [
        {"@context": "https://schema.org", "@type": "Organization", "name": BRAND, "url": SITE + "/", "logo": SITE + "/app/icon-512.png", "email": EMAIL},
        {"@context": "https://schema.org", "@type": "WebSite", "name": BRAND, "url": SITE + "/", "inLanguage": "en-CA"},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    page("", "Addicto.ca — Addiction help and rehab resources across Canada",
         "Free addiction treatment, detox, rehab and recovery services in every Canadian province, plus articles on opioids, alcohol, Suboxone and methadone.",
         body, schema, "1.0")


# ---------- provinces ----------
def provinces_index():
    r = "../"
    body = f"""<section class="page-head"><div class="wrap">{crumb_nav(r, [("Home", ""), ("Find help", "provinces/")])}
<h1>Addiction help in every province and territory</h1>
<p class="lede">Choose your province or territory for helplines, detox (withdrawal management), rehab and long-term therapy — public, free services first.</p></div></section>
<section class="sec"><div class="wrap">
<h2 class="group">Provinces</h2><div class="grid-prov">{"".join(province_card(p, r) for p in PROVINCES if p["kind"] == "province")}</div>
<h2 class="group">Territories</h2><div class="grid-prov">{"".join(province_card(p, r) for p in PROVINCES if p["kind"] == "territory")}</div>
<h2 class="group">Anywhere in Canada</h2>{resource_list(NATIONAL)}
</div></section>"""
    page("provinces/", "Addiction treatment & rehab resources by province | Addicto.ca",
         "Free addiction helplines, detox, rehab and long-term recovery services for all 10 provinces and 3 territories in Canada.",
         body, [crumbs([("Home", ""), ("Find help", "provinces/")])], "0.9", "provinces/")


def resource_list(items):
    out = []
    for name, phone, url, desc in items:
        btns = (f'<a class="call" href="{tel(phone)}">{icon("phone", "ico-sm")}{e(phone)}</a>' if phone else "") + \
               (f'<a class="web" href="{e(url)}" rel="noopener">Website ↗</a>' if url else "")
        out.append(f'<li class="res"><div><h3>{e(name)}</h3><p>{e(desc)}</p></div><div class="res-act">{btns}</div></li>')
    return '<ul class="reslist">' + "".join(out) + "</ul>"


def province_page(p):
    r = "../../"
    n, slug = p["name"], p["slug"]
    terr = p["kind"] == "territory"
    first = p["crisis"][0]
    faq = [(f"Is addiction treatment free in {n}?", f"Yes. Public withdrawal management, counselling, treatment programs and opioid agonist treatment in {n} are covered for residents{' — including approved treatment outside the territory' if terr else ''}. Private rehab centres charge fees."),
           (f"Do I need a referral for addiction treatment in {n}?", f"Usually not. {p['access']}"),
           (f"How do I get Suboxone or methadone in {n}?", p["oat"])]
    body = f"""<section class="page-head"><div class="wrap">{crumb_nav(r, [("Home", ""), ("Find help", "provinces/"), (n, f"provinces/{slug}/")])}
<span class="tag">{"Territory" if terr else "Province"} · {e(p["abbr"])}</span>
<h1>Addiction treatment and rehab in {e(n)}</h1>
<p class="lede">{e(p["intro"])}</p>
<div class="callout">{icon("phone")}<div><b>Start here: {e(first[0])}</b><span>{e(p["access"])}</span></div>{f'<a class="btn" href="{tel(first[1])}">Call {e(first[1])}</a>' if first[1] else ""}</div>
</div></section>
<section class="sec"><div class="wrap doc">
<article class="prose">
 <h2 id="help-now">Get help now in {e(n)}</h2>
 <p>If someone has overdosed, is having a seizure or is in danger, call <a href="tel:911">911</a>. For a suicidal crisis, call or text <a href="tel:988">988</a>.</p>
 {resource_list(p["crisis"])}
 <h2 id="detox">Detox (withdrawal management)</h2>
 <p>Withdrawal management services help people through the first days without alcohol or drugs, with medical support when needed. Withdrawal from <a href="{r}articles/alcohol-withdrawal-symptoms/">alcohol</a> and <a href="{r}articles/benzodiazepine-dependence-and-tapering/">benzodiazepines</a> can be dangerous and should be medically supervised. {e(p["access"])}</p>
 <h2 id="rehab">Rehab: outpatient and residential treatment</h2>
 <p>Treatment in {e(n)} ranges from outpatient counselling and intensive day programs to residential (live-in) treatment, typically lasting 28 to 90 days. {"Where a program is not available in the territory, residents can be referred to partner facilities in other provinces." if terr else "Public programs are free but may have wait lists; private centres charge fees."} Ask about accreditation (Accreditation Canada or CARF) and whether medications for addiction are supported. Learn more about <a href="{r}articles/addiction-treatment-options/">types of addiction treatment</a>.</p>
 <h2 id="oat">Opioid agonist treatment: Suboxone and methadone</h2>
 <p>{e(p["oat"])} Read about <a href="{r}articles/suboxone-buprenorphine-treatment/">Suboxone</a> and <a href="{r}articles/methadone-treatment/">methadone</a>.</p>
 <h2 id="long-term">Long-term therapy and recovery</h2>
 <p>Recovery continues long after detox or rehab. In {e(n)}, long-term supports include ongoing counselling, group therapy, medications for alcohol and opioid use disorder, recovery and supportive housing, family support, and peer groups such as Alcoholics Anonymous, Narcotics Anonymous and SMART Recovery. Culturally grounded and land-based healing programs are available for Indigenous people; the Hope for Wellness Help Line (1-855-242-3310) can help connect you. See <a href="{r}articles/addiction-recovery-and-relapse/">recovery and relapse</a>.</p>
 <h2 id="harm-reduction">Naloxone and harm reduction</h2>
 <p>{e(p["extra"])} Learn how to <a href="{r}articles/naloxone-overdose-response/">respond to an overdose</a>.</p>
 <h2 id="national">National services available in {e(n)}</h2>
 {resource_list(NATIONAL)}
 <h2 id="faq">Frequently asked questions</h2>
 {"".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)}
 <p class="note">Information reviewed {REVIEWED}. Services, phone numbers and hours change — confirm with the service before you go. Spotted something out of date? <a href="{r}contact/">Tell us</a>.</p>
</article>
<aside>
 <div class="card sticky"><h3>On this page</h3><a href="#help-now">Get help now</a><a href="#detox">Detox</a><a href="#rehab">Rehab</a><a href="#oat">Suboxone &amp; methadone</a><a href="#long-term">Long-term therapy</a><a href="#harm-reduction">Naloxone</a><a href="#faq">FAQ</a></div>
 <div class="card"><h3>Other provinces</h3>{"".join(f'<a href="{r}provinces/{q["slug"]}/">{e(q["name"])}</a>' for q in PROVINCES if q is not p)}</div>
</aside>
</div></section>"""
    schema = [crumbs([("Home", ""), ("Find help", "provinces/"), (n, f"provinces/{slug}/")]),
              {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": f"Addiction treatment and rehab in {n}", "url": f"{SITE}/provinces/{slug}/",
               "about": {"@type": "MedicalCondition", "name": "Substance use disorder"}, "spatialCoverage": {"@type": "AdministrativeArea", "name": f"{n}, Canada"},
               "lastReviewed": TODAY, "inLanguage": "en-CA"},
              {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                  {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    page(f"provinces/{slug}/", f"Addiction treatment and rehab in {n} | Addicto.ca",
         f"Free addiction help in {n}: helplines, detox, rehab, Suboxone and methadone, and long-term recovery services, public options first.",
         body, schema, "0.9", "provinces/")


# ---------- articles ----------
def articles_index():
    r = "../"
    cats = []
    for a in ARTICLES:
        if a["cat"] not in cats:
            cats.append(a["cat"])
    body = f"""<section class="page-head"><div class="wrap">{crumb_nav(r, [("Home", ""), ("Articles", "articles/")])}
<h1>Articles on addiction, substance use and treatment</h1>
<p class="lede">Evidence-based guides on opioids, alcohol, stimulants, cannabis and benzodiazepines — their risks, complications and treatments, written from Canadian guidelines.</p>
<nav class="chips" aria-label="Topics">{"".join(f'<a href="#{c.lower().replace(" ", "-")}">{e(c)}</a>' for c in cats)}</nav></div></section>
<section class="sec"><div class="wrap">
{"".join(f'<h2 class="group" id="{c.lower().replace(" ", "-")}">{e(c)}</h2><div class="grid3">' + "".join(article_card(a, r) for a in ARTICLES if a["cat"] == c) + "</div>" for c in cats)}
</div></section>"""
    page("articles/", "Addiction articles: opioids, alcohol, Suboxone & methadone",
         "Evidence-based articles on the opioid crisis, alcohol, withdrawal, Suboxone, methadone, naloxone, stimulants, cannabis and addiction treatment in Canada.",
         body, [crumbs([("Home", ""), ("Articles", "articles/")])], "0.9", "articles/")


def article_page(a, i):
    r = "../../"
    slug = a["slug"]
    body_html = resolve(a["body"], r)
    heads = re.findall(r"<h2>(.*?)</h2>", body_html)
    ids = [re.sub(r"[^a-z0-9]+", "-", h.lower()).strip("-") for h in heads]
    for h, hid in zip(heads, ids):
        body_html = body_html.replace(f"<h2>{h}</h2>", f'<h2 id="{hid}">{h}</h2>', 1)
    words = len(re.sub(r"<[^>]+>", " ", body_html).split())
    mins = max(2, round(words / 200))
    prev_a, next_a = ARTICLES[i - 1], ARTICLES[(i + 1) % len(ARTICLES)]
    src_rel, src = cover(a, r)
    sources = sorted({CHARTS[m]["source"] for m in re.findall(r"\[\[chart:([^\]]+)\]\]", a["body"])})
    body = f"""<section class="page-head art-head"><div class="wrap narrow">{crumb_nav(r, [("Home", ""), ("Articles", "articles/"), (short_title(a), f"articles/{slug}/")])}
<span class="tag">{e(a["cat"])}</span>
<h1>{e(a["title"])}</h1>
<p class="lede">{e(a["desc"])}</p>
<p class="meta">{mins} min read · Updated <time datetime="{TODAY}">{date.today().strftime("%B %Y")}</time> · By the {BRAND} editorial team</p>
</div></section>
<section class="sec art-sec"><div class="wrap doc">
<article class="prose">
 <figure class="cover"><img src="{src}" width="1200" height="630" alt="{e(a["cat"])} illustration for the article {e(short_title(a))}"></figure>
 <div class="stats3">{"".join(f'<div><b>{e(v)}</b><span>{e(t)}</span></div>' for v, t in a["stats"])}</div>
 {body_html}
 {f'<h2 id="sources">Sources</h2><ul class="sources">' + "".join(f"<li>{e(s)}</li>" for s in sources) + "</ul>" if sources else ""}
 <p class="note">{DISCLAIMER} If you are in crisis, call or text 988.</p>
 <nav class="prevnext" aria-label="More articles">
  <a href="{r}articles/{prev_a["slug"]}/"><small>← Previous</small><b>{e(prev_a["title"])}</b></a>
  <a href="{r}articles/{next_a["slug"]}/" class="next"><small>Next →</small><b>{e(next_a["title"])}</b></a>
 </nav>
 <h2 id="related">Related articles</h2>
 <div class="grid2">{"".join(article_card(ART[s], r) for s in a["related"])}</div>
 <h2 id="find-help">Find help in your province</h2>
 <nav class="chips" aria-label="Provinces">{"".join(f'<a href="{r}provinces/{p["slug"]}/">{e(p["name"])}</a>' for p in PROVINCES)}</nav>
</article>
<aside>
 <div class="card sticky"><h3>In this article</h3>{"".join(f'<a href="#{hid}">{h}</a>' for h, hid in zip(heads, ids))}
  <hr><div class="help-box"><b>Need help now?</b><span>Call or text <a href="tel:988">988</a> · Emergency <a href="tel:911">911</a></span><a class="btn btn-sm" href="{r}provinces/">Find services</a></div></div>
 <div class="card"><h3>All articles</h3>{"".join(f'<a href="{r}articles/{x["slug"]}/"{" aria-current=page" if x is a else ""}>{e(short_title(x))}</a>' for x in ARTICLES)}</div>
</aside>
</div></section>"""
    schema = [crumbs([("Home", ""), ("Articles", "articles/"), (short_title(a), f"articles/{slug}/")]),
              {"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"],
               "image": [f"{SITE}/{src_rel}" if src_rel.endswith(".jpg") else f"{SITE}/assets/og.png"],
               "datePublished": TODAY, "dateModified": TODAY, "inLanguage": "en-CA", "wordCount": words,
               "author": {"@type": "Organization", "name": BRAND, "url": SITE + "/"},
               "publisher": {"@type": "Organization", "name": BRAND, "logo": {"@type": "ImageObject", "url": SITE + "/app/icon-512.png"}},
               "mainEntityOfPage": f"{SITE}/articles/{slug}/", "articleSection": a["cat"]}]
    page(f"articles/{slug}/", f"{a['title']} | {BRAND}", a["desc"], body, schema, "0.8", "articles/",
         image=f"{SITE}/{src_rel}" if src_rel.endswith(".jpg") else None, kind="article")


# ---------- tools hub, about, contact, sitemap ----------
def tools():
    r = "../"
    body = f"""<section class="page-head"><div class="wrap">{crumb_nav(r, [("Home", ""), ("Tools", "tools/")])}
<h1>Clinical tools for withdrawal assessment</h1>
<p class="lede">Validated withdrawal scales, conversion calculators and withdrawal timelines for nurses, physicians, pharmacists and students.</p>
<div class="actions">{cta(r, "Open the clinical tool")}</div></div></section>
<section class="sec"><div class="wrap grid2">
 <a class="card link" href="{r}{APP}">{icon("calc")}<h3>Addicto clinical tool</h3><p>Score CIWA-Ar, CIWA-B, COWS, PAWSS, AUDIT-C, CAGE, SOWS, the Cannabis and Nicotine withdrawal scales, and convert alcohol, benzodiazepine and opioid use — with risk bands and nursing actions. English and French; installable; works offline.</p><span class="more">Open the tool →</span></a>
 <a class="card link" href="{r}scales/">{icon("clock")}<h3>Withdrawal scales</h3><p>Every item, scoring anchor and score interpretation for 9 validated scales.</p><span class="more">Browse scales →</span></a>
 <a class="card link" href="{r}calculators/">{icon("pill")}<h3>Conversion calculators</h3><p>Standard drinks, benzodiazepine to diazepam (Ashton Manual) and opioid to oral morphine (CDC 2022) tables.</p><span class="more">View tables →</span></a>
 <a class="card link" href="{r}substances/">{icon("brain")}<h3>Withdrawal timelines</h3><p>Onset, peak and duration of withdrawal for cocaine, cannabis, amphetamines, GHB and more.</p><span class="more">View timelines →</span></a>
</div>
<div class="wrap"><h2 class="group">Popular scales</h2><div class="grid3">{"".join(scale_card(r, s) for s in C["scales"][:3])}</div></div></section>"""
    page("tools/", "Clinical tools: CIWA-Ar, COWS & withdrawal calculators | Addicto.ca",
         "Free clinical tools for withdrawal assessment: CIWA-Ar, COWS, CIWA-B and 6 more scales, benzodiazepine and opioid conversion tables, and withdrawal timelines.",
         body, [crumbs([("Home", ""), ("Tools", "tools/")])], "0.8", "tools/")


def about():
    r = "../"
    body = f"""<section class="page-head"><div class="wrap">{crumb_nav(r, [("Home", ""), ("About", "about/")])}
<h1>About {BRAND}</h1><p class="lede">{BRAND} helps people in Canada find addiction services, understand substance use and its treatments, and gives clinicians fast, validated assessment tools.</p></div></section>
<section class="sec"><div class="wrap narrow prose">
<h2>What we do</h2><ul><li><strong>Find help:</strong> a page for every province and territory listing public helplines, detox, rehab and long-term support.</li>
<li><strong>Understand:</strong> plain-language articles on the opioid crisis, alcohol, stimulants, cannabis, benzodiazepines and treatments such as Suboxone and methadone.</li>
<li><strong>Assess:</strong> a free bilingual clinical tool with nine validated withdrawal scales and conversion calculators.</li></ul>
<h2>How we write</h2><p>Content is based on Canadian clinical guidelines (CRISM, CCSA), the Public Health Agency of Canada, the World Health Organization and peer-reviewed research, cited on each page. We list public services first and do not accept payment for listings.</p>
<h2>Clinical sources for the tools</h2><ul>
<li>Sullivan JT et al. CIWA-Ar. Br J Addict. 1989.</li><li>Busto UE et al. CIWA-B. J Clin Psychopharmacol. 1989.</li><li>Wesson DR, Ling W. COWS. J Psychoactive Drugs. 2003.</li>
<li>Handelsman L et al. SOWS. Am J Drug Alcohol Abuse. 1987.</li><li>Maldonado JR et al. PAWSS. Alcohol. 2014.</li><li>Bush K et al. AUDIT-C. Arch Intern Med. 1998.</li>
<li>Ewing JA. CAGE. JAMA. 1984.</li><li>Allsop DJ et al. Cannabis Withdrawal Scale. Drug Alcohol Depend. 2011.</li><li>Hughes JR, Hatsukami D. MNWS. Arch Gen Psychiatry. 1986.</li>
<li>Ashton CH. Benzodiazepines: How They Work and How to Withdraw. 2002.</li><li>Dowell D et al. CDC Clinical Practice Guideline for Prescribing Opioids for Pain, 2022. MMWR.</li></ul>
<h2>Important</h2><p>{DISCLAIMER}</p>
<div class="actions"><a class="btn" href="{r}provinces/">Find help</a><a class="btn btn-ghost" href="{r}contact/">Contact us</a></div></div></section>"""
    page("about/", "About Addicto.ca — who we are and how we write",
         "Who we are, how we write and the guidelines and research behind Addicto.ca's addiction resources, articles and clinical tools.",
         body, [crumbs([("Home", ""), ("About", "about/")])], "0.5", "about/")


def contact():
    r = "../"
    mail = lambda subj: f"mailto:{EMAIL}?subject=" + subj.replace(" ", "%20")
    body = f"""<section class="page-head"><div class="wrap">{crumb_nav(r, [("Home", ""), ("Contact", "contact/")])}
<h1>Contact {BRAND}</h1><p class="lede">Questions, corrections or a resource we should list? Email us — we read every message.</p></div></section>
<section class="sec"><div class="wrap narrow">
<div class="callout warn">{icon("phone")}<div><b>This inbox is not monitored for emergencies.</b><span>If you or someone else is in danger, call 911. For a suicidal crisis, call or text 988. To find treatment, see your <a href="{r}provinces/">province page</a>.</span></div></div>
<div class="grid2 mt">
 <a class="card link" href="{mail("Question")}"><h3>General questions</h3><p>About the site, the articles or the clinical tool.</p><span class="more">{EMAIL} →</span></a>
 <a class="card link" href="{mail("Suggest a resource")}"><h3>Suggest a resource</h3><p>A public or accredited service we should list in your province.</p><span class="more">Email us →</span></a>
 <a class="card link" href="{mail("Correction")}"><h3>Report an error</h3><p>An outdated phone number, a broken link or a clinical correction.</p><span class="more">Email us →</span></a>
 <a class="card link" href="{mail("Partnership")}"><h3>Clinicians and organizations</h3><p>Feedback on the tools, or using them in your service.</p><span class="more">Email us →</span></a>
</div>
<p class="dim mt">Please don't send personal health information by email.</p></div></section>"""
    page("contact/", "Contact Addicto.ca", f"Contact Addicto.ca to ask a question, suggest an addiction resource or report a correction. Email {EMAIL}.",
         body, [crumbs([("Home", ""), ("Contact", "contact/")]),
                {"@context": "https://schema.org", "@type": "ContactPage", "name": "Contact Addicto.ca", "url": f"{SITE}/contact/"}], "0.4", "contact/")


def sitemap_page():
    r = "../"
    groups = [("Main pages", [("", "Home"), ("provinces/", "Find help by province"), ("articles/", "Articles"), ("tools/", "Clinical tools"), ("about/", "About"), ("contact/", "Contact"), ("privacy/", "Privacy")]),
              ("Provinces and territories", [(f"provinces/{p['slug']}/", p["name"]) for p in PROVINCES]),
              ("Articles", [(f"articles/{a['slug']}/", a["title"]) for a in ARTICLES]),
              ("Clinical tools", [(APP, "Addicto clinical tool"), ("scales/", "Withdrawal scales"), ("calculators/", "Conversion calculators"), ("substances/", "Withdrawal timelines")]
               + [(f"scales/{SLUG[s['id']]}/", en(s["name"])) for s in C["scales"]])]
    body = f"""<section class="page-head"><div class="wrap">{crumb_nav(r, [("Home", ""), ("Sitemap", "sitemap/")])}<h1>Sitemap</h1><p class="lede">Every page on {BRAND}.</p></div></section>
<section class="sec"><div class="wrap sitemap">{"".join(f'<div><h2>{e(g)}</h2><ul>' + "".join(f'<li><a href="{r}{p}">{e(t)}</a></li>' for p, t in items) + "</ul></div>" for g, items in groups)}</div></section>"""
    page("sitemap/", "Sitemap | Addicto.ca", "All pages on Addicto.ca: province resources, articles on addiction and treatment, and clinical tools.",
         body, [crumbs([("Home", ""), ("Sitemap", "sitemap/")])], "0.3")


def notfound():
    body = """<section class="page-head center"><div class="wrap"><h1>Page not found</h1><p class="lede">The page you're looking for doesn't exist or has moved.</p>
<div class="actions"><a class="btn" href="/">Home</a><a class="btn btn-ghost" href="/provinces/">Find help</a><a class="btn btn-ghost" href="/articles/">Articles</a></div></div></section>"""
    page("404", "Page not found | Addicto.ca", "This page does not exist.", body)


# ---------- build ----------
os.makedirs(os.path.join(ROOT, "assets", "img"), exist_ok=True)
for a in ARTICLES:
    assert all(s in ART for s in a["related"]), a["slug"]
    open(os.path.join(ROOT, "assets", "img", a["slug"] + ".svg"), "w", encoding="utf-8").write(cover_svg(a))

home(); provinces_index(); [province_page(p) for p in PROVINCES]
articles_index(); [article_page(a, i) for i, a in enumerate(ARTICLES)]
tools(); scales_index(); [scale_page(s) for s in C["scales"]]; calculators(); substances()
about(); contact(); privacy(); sitemap_page(); notfound()

open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE}/{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n" for p, pr, _ in pages)
    + f"  <url><loc>{SITE}/{APP}</loc><lastmod>{TODAY}</lastmod><priority>0.8</priority></url>\n</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"{len(pages)} pages written")
