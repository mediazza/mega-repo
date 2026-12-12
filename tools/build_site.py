"""Generate the WithdrawCheck marketing/reference website from tools/content.json.

Run from the repo root:  python3 tools/build_site.py
Content (scales, substances, conversion tables) comes from the app's own data,
so the website and the app always say the same thing.
"""
import json, os, html
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://withdrawcheck.nurseer.com"
APP = "withdrawcheck/"
C = json.load(open(os.path.join(ROOT, "tools", "content.json"), encoding="utf-8"))
TODAY = date.today().isoformat()

SLUG = {"ciwa-ar": "ciwa-ar", "ciwa-b": "ciwa-b", "cows": "cows", "pawss": "pawss", "auditc": "audit-c",
        "cage": "cage", "sows": "sows", "cws": "cannabis-withdrawal-scale", "mnws": "minnesota-nicotine-withdrawal-scale"}
GROUP = {"ciwa-ar": "Alcohol", "ciwa-b": "Benzodiazepines", "cows": "Opioids", "pawss": "Alcohol", "auditc": "Alcohol",
         "cage": "Alcohol", "sows": "Opioids", "cws": "Cannabis", "mnws": "Nicotine"}
TONE = {"low": "Low", "moderate": "Moderate", "high": "High", "severe": "Severe"}
DISCLAIMER = ("Supporting guidance only. WithdrawCheck never replaces clinical judgment, a prescriber's order "
              "or your facility's own protocol.")

e = lambda s: html.escape(str(s), quote=True)
en = lambda o: o["en"] if isinstance(o, dict) else o
pages = []  # (path, priority) for the sitemap


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/") + "</script>"


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + "/" + p} for i, (n, p) in enumerate(items)]}


def page(path, title, desc, body, schema=(), priority="0.7", active=""):
    """Write one page. path is '' for home or 'scales/cows/' style."""
    depth = path.count("/")
    r = "../" * depth or "./"
    nav = [("scales/", "Scales"), ("calculators/", "Calculators"), ("substances/", "Substances"), ("about/", "About")]
    links = "".join(f'<a href="{r}{p}"{" aria-current=page" if active == p else ""}>{n}</a>' for p, n in nav)
    doc = f"""<!doctype html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; manifest-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{path}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#0b1220">
<meta property="og:type" content="website">
<meta property="og:site_name" content="WithdrawCheck">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}/{path}">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}withdrawcheck/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}withdrawcheck/icon-180.png">
<link rel="stylesheet" href="{r}assets/site.css">
<script src="{r}assets/site.js"></script>
{"".join(ld(s) for s in schema)}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
 <div class="wrap bar">
  <a class="brand" href="{r}" aria-label="WithdrawCheck home"><span class="mark" aria-hidden="true">W</span>WithdrawCheck</a>
  <nav class="links" aria-label="Main">{links}</nav>
  <div class="bar-end">
   <button class="theme" type="button" data-theme-toggle aria-label="Switch between dark and day theme"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button>
   <a class="btn btn-sm" href="{r}{APP}">Open the tool</a>
   <details class="menu"><summary aria-label="Menu">☰</summary><nav aria-label="Mobile">{links}<a href="{r}{APP}">Open the tool</a></nav></details>
  </div>
 </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
 <div class="wrap foot-grid">
  <div><a class="brand" href="{r}"><span class="mark" aria-hidden="true">W</span>WithdrawCheck</a>
   <p class="dim">Free bilingual (English / Français) withdrawal assessment for nurses and clinicians. Works offline.</p></div>
  <div><h2>Scales</h2>{"".join(f'<a href="{r}scales/{SLUG[s["id"]]}/">{e(en(s["short"]))}</a>' for s in C["scales"][:5])}<a href="{r}scales/">All scales</a></div>
  <div><h2>Reference</h2><a href="{r}calculators/">Conversion calculators</a><a href="{r}substances/">Withdrawal timelines</a><a href="{r}about/">About &amp; sources</a><a href="{r}privacy/">Privacy</a></div>
 </div>
 <div class="wrap fine"><p>{DISCLAIMER}</p><p>© {date.today().year} WithdrawCheck</p></div>
</footer>
</body>
</html>
"""
    out = os.path.join(ROOT, path, "index.html") if path != "404" else os.path.join(ROOT, "404.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)
    if path != "404":
        pages.append((path, priority))


def cta(r, text="Open the free tool"):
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


# ---------- home ----------
def home():
    r = "./"
    feats = [("Nine validated scales", "CIWA-Ar, CIWA-B, COWS, PAWSS, AUDIT-C, CAGE, SOWS, Cannabis and Nicotine — every item with its scoring anchors and a live total."),
             ("Action at every score", "Each risk band shows what to do, when to notify the prescriber and how often to reassess — written for the bedside."),
             ("Conversion calculators", "Standard drinks, benzodiazepine to diazepam (Ashton Manual) and opioid to oral morphine equivalents (CDC 2022)."),
             ("English & Français", "Fully bilingual. Switch language at any time; the app remembers your choice."),
             ("Works offline", "Install it on a phone or computer and it keeps working with no signal — on any unit, at any hour."),
             ("Private by design", "No account, no tracking, no data sent anywhere. Answers stay on the device and clear with one tap.")]
    faq = [("Is WithdrawCheck free?", "Yes. It is free to use in any browser and free to install on a phone or computer."),
           ("Does it store patient information?", "No. There is no account and nothing is sent to a server. Answers stay on the device you are using and are cleared with “Clear all”."),
           ("Which scale should I use for alcohol withdrawal?", "Use PAWSS to predict who is at risk before withdrawal starts, and CIWA-Ar to measure and treat withdrawal once it begins. AUDIT-C and CAGE are screening tools for hazardous drinking."),
           ("When is a patient ready for buprenorphine?", "Most protocols start buprenorphine when the COWS score is 8 or more (often 8–12) with objective signs of withdrawal. WithdrawCheck shows a readiness check under the COWS calculator; always confirm with the prescriber."),
           ("Where do the conversion factors come from?", "Benzodiazepines use the Ashton Manual diazepam 10 mg equivalents; opioids use the CDC 2022 oral morphine milligram equivalent factors. Equivalences are approximate and estimate total exposure only."),
           ("Can I use it offline?", "Yes. Open the tool once, then add it to your home screen (iPhone: Share → Add to Home Screen; Android/desktop: Install app). It then works without internet.")]
    body = f"""
<section class="hero">
 <div class="wrap hero-grid">
  <div>
   <p class="eyebrow">Free · Bilingual · Offline</p>
   <h1>Withdrawal assessment, scored and explained at the bedside</h1>
   <p class="lede">WithdrawCheck brings nine validated withdrawal scales and the key substance calculators into one fast tool — with the risk band, nursing actions and reassessment interval at every score.</p>
   <div class="actions">{cta(r)}<a class="btn btn-ghost" href="scales/">Browse the scales</a></div>
   <ul class="ticks"><li>CIWA-Ar · COWS · CIWA-B</li><li>No account, no tracking</li><li>English &amp; Français</li></ul>
  </div>
  <figure class="phone"><img src="assets/app-screen.jpg" width="390" height="844" alt="WithdrawCheck showing the COWS opioid withdrawal scale with a live total score"></figure>
 </div>
</section>

<section class="band">
 <div class="wrap stats">
  <div><b>9</b><span>validated scales</span></div><div><b>4</b><span>substance calculators</span></div>
  <div><b>2</b><span>languages</span></div><div><b>0</b><span>data collected</span></div>
 </div>
</section>

<section class="sec">
 <div class="wrap">
  <div class="sec-head"><p class="eyebrow">Why WithdrawCheck</p><h2>Everything you need for a withdrawal assessment</h2></div>
  <div class="grid3">{"".join(f'<div class="card"><h3>{e(t)}</h3><p>{e(x)}</p></div>' for t, x in feats)}</div>
 </div>
</section>

<section class="sec alt">
 <div class="wrap">
  <div class="sec-head"><p class="eyebrow">Scales</p><h2>Validated withdrawal and screening scales</h2>
   <p class="dim">Each page lists every item, the scoring anchors and what each score means.</p></div>
  <div class="grid3">{"".join(scale_card(r, s) for s in C["scales"])}</div>
 </div>
</section>

<section class="sec">
 <div class="wrap two">
  <div><p class="eyebrow">How it works</p><h2>From first score to next step in seconds</h2>
   <ol class="steps"><li><b>Choose a scale or calculator.</b> Alcohol, opioids, benzodiazepines, cannabis, nicotine and other drugs.</li>
   <li><b>Score each item.</b> Tap the anchor that matches what you see and hear; the total updates as you go.</li>
   <li><b>Act on the band.</b> See the risk level, nursing interventions, who to notify and when to reassess.</li></ol>
   {cta(r, "Start an assessment")}</div>
  <div class="card evidence"><h3>Evidence and sources</h3>
   <ul><li>CIWA-Ar — Sullivan et al., 1989</li><li>COWS — Wesson &amp; Ling, 2003</li><li>CIWA-B — Busto et al., 1989</li>
   <li>PAWSS — Maldonado et al., 2014</li><li>Benzodiazepine equivalents — Ashton Manual</li><li>Opioid MME factors — CDC Clinical Practice Guideline, 2022</li></ul>
   <a href="about/">Read more about our sources →</a></div>
 </div>
</section>

<section class="sec alt">
 <div class="wrap narrow">
  <div class="sec-head"><p class="eyebrow">FAQ</p><h2>Frequently asked questions</h2></div>
  {"".join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)}
 </div>
</section>

<section class="sec">
 <div class="wrap cta-band"><h2>Ready for your next assessment?</h2><p>Free, bilingual and offline. No sign-up.</p>{cta(r)}</div>
</section>"""
    schema = [
        {"@context": "https://schema.org", "@type": "WebSite", "name": "WithdrawCheck", "url": SITE + "/", "inLanguage": ["en", "fr"]},
        {"@context": "https://schema.org", "@type": "WebApplication", "name": "WithdrawCheck", "url": SITE + "/" + APP,
         "applicationCategory": "HealthApplication", "operatingSystem": "Any (web browser), iOS, Android, Windows, macOS",
         "inLanguage": ["en", "fr"], "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"},
         "description": "Bilingual withdrawal assessment tool with CIWA-Ar, COWS, CIWA-B and six more scales plus substance conversion calculators. Works offline."},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}]
    page("", "WithdrawCheck — CIWA-Ar, COWS & withdrawal scales calculator for nurses",
         "Free bilingual withdrawal assessment tool: CIWA-Ar, COWS, CIWA-B, PAWSS, AUDIT-C, CAGE, SOWS, cannabis and nicotine scales, plus benzodiazepine and opioid conversion. Works offline.",
         body, schema, "1.0")


# ---------- scales ----------
def scales_index():
    r = "../"
    groups = {}
    for s in C["scales"]:
        groups.setdefault(GROUP[s["id"]], []).append(s)
    body = f"""<section class="page-head"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <span>Scales</span></nav>
<h1>Withdrawal assessment scales</h1>
<p class="lede">Nine validated scales for alcohol, opioid, benzodiazepine, cannabis and nicotine withdrawal and screening — with every item, the scoring anchors and the meaning of each score.</p>
<div class="actions">{cta(r, "Score a patient now")}</div></div></section>
<section class="sec"><div class="wrap">
{"".join(f'<h2 class="group">{g}</h2><div class="grid3">' + "".join(scale_card(r, s) for s in lst) + "</div>" for g, lst in groups.items())}
</div></section>"""
    page("scales/", "Withdrawal scales: CIWA-Ar, COWS, CIWA-B, PAWSS, SOWS & more | WithdrawCheck",
         "Every validated withdrawal and screening scale in one place: CIWA-Ar, CIWA-B, COWS, PAWSS, AUDIT-C, CAGE, SOWS, Cannabis Withdrawal Scale and Minnesota Nicotine Withdrawal Scale.",
         body, [crumbs([("Home", ""), ("Scales", "scales/")])], "0.9", "scales/")


def scale_page(s):
    r = "../../"
    slug, short, name = SLUG[s["id"]], en(s["short"]), en(s["name"])
    mx = max_score(s)
    related = [x for x in C["scales"] if GROUP[x["id"]] == GROUP[s["id"]] and x is not s] or C["scales"][:3]
    body = f"""<section class="page-head"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <a href="{r}scales/">Scales</a> / <span>{e(short)}</span></nav>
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
    schema = [crumbs([("Home", ""), ("Scales", "scales/"), (short, f"scales/{slug}/")]),
              {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": name, "url": f"{SITE}/scales/{slug}/",
               "about": {"@type": "MedicalRiskScore", "name": name}, "audience": {"@type": "MedicalAudience", "audienceType": "Clinician"},
               "lastReviewed": TODAY, "inLanguage": "en", "description": en(s["description"])}]
    page(f"scales/{slug}/", f"{short} — score calculator, items & interpretation | WithdrawCheck",
         f"{name}: {len(s['items'])} items, score 0–{mx}. {en(s['description'])}"[:300], body, schema, "0.8", "scales/")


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
<nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <span>Calculators</span></nav>
<h1>Substance conversion calculators</h1>
<p class="lede">Standard drinks, benzodiazepine to diazepam equivalents and opioid to oral morphine milligram equivalents (MME) — the reference tables behind the WithdrawCheck calculators.</p>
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
    schema = [crumbs([("Home", ""), ("Calculators", "calculators/")]),
              {"@context": "https://schema.org", "@type": "MedicalWebPage", "name": "Substance conversion calculators", "url": f"{SITE}/calculators/",
               "audience": {"@type": "MedicalAudience", "audienceType": "Clinician"}, "lastReviewed": TODAY}]
    page("calculators/", "Benzodiazepine equivalence, opioid MME & standard drink tables | WithdrawCheck",
         "Benzodiazepine to diazepam equivalence (Ashton Manual), opioid to oral morphine milligram equivalents (CDC 2022) and standard drink tables used in the WithdrawCheck calculators.",
         body, schema, "0.8", "calculators/")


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
<nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <span>Substances</span></nav>
<h1>Drug withdrawal timelines and what to watch for</h1>
<p class="lede">When withdrawal starts, peaks and settles for cocaine, cannabis, hallucinogens, amphetamines, inhalants, GHB and PCP — with the main risks and the signs that need escalation.</p>
<nav class="chips" aria-label="Substances">{"".join(f'<a href="#{x["id"]}">{e(en(x["name"]))}</a>' for x in C["drugs"])}</nav></div></section>
<section class="sec"><div class="wrap stack">{"".join(cards)}<p class="note">{DISCLAIMER}</p></div></section>"""
    page("substances/", "Drug withdrawal timelines: cocaine, cannabis, amphetamines, GHB & more | WithdrawCheck",
         "Withdrawal onset, peak and duration for cocaine, cannabis, hallucinogens, amphetamines, inhalants, GHB and PCP, with effects, main risks and warning signs for nurses.",
         body, [crumbs([("Home", ""), ("Substances", "substances/")])], "0.7", "substances/")


def about():
    r = "../"
    body = f"""<section class="page-head"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <span>About</span></nav>
<h1>About WithdrawCheck</h1><p class="lede">A free, bilingual bedside tool that helps nurses and clinicians assess substance withdrawal consistently and act on the result.</p></div></section>
<section class="sec"><div class="wrap narrow prose">
<h2>Who it is for</h2><p>Nurses, physicians, pharmacists and students working in emergency, inpatient, detox, mental health and community settings who assess or monitor withdrawal.</p>
<h2>What it does</h2><p>WithdrawCheck scores nine validated scales, shows the risk band with nursing interventions, notification and monitoring guidance, and converts substance use into standard units: standard drinks, diazepam equivalents and oral morphine equivalents.</p>
<h2>Sources</h2><ul>
<li>Sullivan JT et al. Assessment of alcohol withdrawal: the revised Clinical Institute Withdrawal Assessment for Alcohol scale (CIWA-Ar). Br J Addict. 1989.</li>
<li>Busto UE et al. A clinical scale to assess benzodiazepine withdrawal (CIWA-B). J Clin Psychopharmacol. 1989.</li>
<li>Wesson DR, Ling W. The Clinical Opiate Withdrawal Scale (COWS). J Psychoactive Drugs. 2003.</li>
<li>Handelsman L et al. Two new rating scales for opiate withdrawal (SOWS). Am J Drug Alcohol Abuse. 1987.</li>
<li>Maldonado JR et al. The Prediction of Alcohol Withdrawal Severity Scale (PAWSS). Alcohol. 2014.</li>
<li>Bush K et al. The AUDIT alcohol consumption questions (AUDIT-C). Arch Intern Med. 1998.</li>
<li>Ewing JA. Detecting alcoholism: the CAGE questionnaire. JAMA. 1984.</li>
<li>Allsop DJ et al. The Cannabis Withdrawal Scale. Drug Alcohol Depend. 2011.</li>
<li>Hughes JR, Hatsukami D. Signs and symptoms of tobacco withdrawal (MNWS). Arch Gen Psychiatry. 1986.</li>
<li>Ashton CH. Benzodiazepines: How They Work and How to Withdraw (the Ashton Manual). 2002.</li>
<li>Dowell D et al. CDC Clinical Practice Guideline for Prescribing Opioids for Pain — United States, 2022. MMWR.</li></ul>
<h2>Important</h2><p>{DISCLAIMER} Conversion factors are approximate. Follow your facility's protocol and confirm medication decisions with the prescriber and pharmacist.</p>
<div class="actions">{cta(r)}</div></div></section>"""
    page("about/", "About WithdrawCheck — purpose, audience and clinical sources",
         "Who WithdrawCheck is for, what it does and the published sources behind its withdrawal scales and conversion factors.",
         body, [crumbs([("Home", ""), ("About", "about/")])], "0.5", "about/")


def privacy():
    r = "../"
    body = f"""<section class="page-head"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><a href="{r}">Home</a> / <span>Privacy</span></nav>
<h1>Privacy</h1><p class="lede">WithdrawCheck collects nothing.</p></div></section>
<section class="sec"><div class="wrap narrow prose">
<ul><li><strong>No account.</strong> There is nothing to sign up for.</li>
<li><strong>No tracking.</strong> No analytics, advertising or third-party scripts. The pages' security policy blocks connections to any other site.</li>
<li><strong>No patient data leaves the device.</strong> Scores and entries exist only in the open page and are cleared with “Clear all” or by closing it.</li>
<li><strong>Two preferences are saved on your device:</strong> your theme (dark or day) and your language. Nothing else is stored.</li></ul>
<p>Last updated {TODAY}.</p></div></section>"""
    page("privacy/", "Privacy — WithdrawCheck collects no data", "WithdrawCheck has no account, no tracking and sends no patient data anywhere. Only your theme and language are saved on your device.",
         body, [crumbs([("Home", ""), ("Privacy", "privacy/")])], "0.3")


def notfound():
    body = """<section class="page-head center"><div class="wrap"><h1>Page not found</h1><p class="lede">The page you're looking for doesn't exist.</p>
<div class="actions"><a class="btn" href="/">Go to the home page</a><a class="btn btn-ghost" href="/withdrawcheck/">Open the tool</a></div></div></section>"""
    page("404", "Page not found | WithdrawCheck", "This page does not exist.", body)


home(); scales_index(); [scale_page(s) for s in C["scales"]]; calculators(); substances(); about(); privacy(); notfound()

open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE}/{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>\n" for p, pr in pages)
    + f"  <url><loc>{SITE}/{APP}</loc><lastmod>{TODAY}</lastmod><priority>0.9</priority></url>\n</urlset>\n")
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"{len(pages)} pages written")
