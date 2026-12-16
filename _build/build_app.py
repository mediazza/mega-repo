"""Build the Addicto app (app/index.html) from the original single-file build.

Run from the repo root:  python3 _build/build_app.py
_build/app-source.html is the untouched original WithdrawCheck build (minified React).
Every fix is an exact text replacement below, so each one is visible and reviewable.
"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, out = os.path.join(ROOT, "_build", "app-source.html"), os.path.join(ROOT, "app", "index.html")
h = open(src, encoding="utf-8").read()
def rep(old, new):
    global h
    assert h.count(old) == 1, old
    h = h.replace(old, new)
# 1. truncated Google Fonts @import left an unclosed quote that killed the whole stylesheet
rep('<style>600;700;800&display=swap";', '<style>')
# 2. naloxone: 0.4 mg is the IV/IM/SC dose; intranasal spray is 4 mg
rep('0.4 mg intranasal (IN) or intramuscular (IM).', '4 mg intranasal spray (IN), or 0.4 mg intramuscular (IM) / IV.')
rep('0,4 mg par voie intranasale (IN) ou intramusculaire (IM).', '4 mg en vaporisateur intranasal (IN), ou 0,4 mg par voie intramusculaire (IM) / IV.')
# 3. clorazepate 15 mg ≈ diazepam 10 mg (was x20)
# 4. remember chosen language between launches
rep('[t,a]=it.useState(null)',
    '[t,wcSetLang]=it.useState(()=>{try{var v=localStorage.getItem("withdrawcheck-lang");if(v==="en"||v==="fr"){document.documentElement.lang=v;return v}}catch{}return null}),'
    'a=(v)=>{try{v?localStorage.setItem("withdrawcheck-lang",v):localStorage.removeItem("withdrawcheck-lang")}catch{}if(v)document.documentElement.lang=v;wcSetLang(v)}')
# 5. "Clear all" wipes every tab: confirm first
rep('B=()=>p(su)', 'B=()=>{confirm(c.clearAll+"?")&&p(su)}')
# 6. installable PWA: manifest, icons, offline service worker
rep('<title>WithdrawCheck</title>', '''<title>WithdrawCheck</title>
    <link rel="manifest" href="manifest.webmanifest" />
    <link rel="apple-touch-icon" href="icon-180.png" />
    <script>
      if ("serviceWorker" in navigator && location.protocol.startsWith("http"))
        addEventListener("load", function () { navigator.serviceWorker.register("sw.js"); });
    </script>''')

import re, json, hashlib, base64
def entry(i, en, fr, ratio, typ):
    return '{id:%s,label:y(%s,%s),ratio:%s,type:"%s"}' % (json.dumps(i), json.dumps(en, ensure_ascii=False), json.dumps(fr, ensure_ascii=False), ratio, typ)
# 7. Benzodiazepines -> diazepam 10 mg equivalents, Ashton Manual (2002) table
BENZO = [
 ("alprazolam","Alprazolam (Xanax)","Alprazolam (Xanax)",20,"mul"),          # 0.5 mg = 10
 ("bromazepam","Bromazepam (Lectopam)","Bromazépam (Lectopam)",1.67,"mul"),  # 6 mg = 10
 ("chlordiazepoxide","Chlordiazepoxide (Librium)","Chlordiazépoxide (Librium)",2.5,"div"),  # 25 mg = 10
 ("clobazam","Clobazam (Frisium)","Clobazam (Frisium)",2,"div"),             # 20 mg = 10
 ("clonazepam","Clonazepam (Rivotril)","Clonazépam (Rivotril)",20,"mul"),    # 0.5 mg = 10
 ("clorazepate","Clorazepate (Tranxene)","Clorazépate (Tranxene)",1.5,"div"),# 15 mg = 10
 ("diazepam","Diazepam (Valium)","Diazépam (Valium)",1,"mul"),
 ("estazolam","Estazolam (ProSom)","Estazolam (ProSom)",5,"mul"),            # 2 mg = 10
 ("flurazepam","Flurazepam (Dalmane)","Flurazépam (Dalmane)",3,"div"),       # 30 mg = 10
 ("lorazepam","Lorazepam (Ativan)","Lorazépam (Ativan)",10,"mul"),           # 1 mg = 10
 ("midazolam","Midazolam (Versed)","Midazolam (Versed)",0,"special"),        # no oral equivalence: manual
 ("nitrazepam","Nitrazepam (Mogadon)","Nitrazépam (Mogadon)",1,"mul"),       # 10 mg = 10
 ("oxazepam","Oxazepam (Serax)","Oxazépam (Serax)",2,"div"),                 # 20 mg = 10
 ("quazepam","Quazepam (Doral)","Quazépam (Doral)",2,"div"),                 # 20 mg = 10
 ("temazepam","Temazepam (Restoril)","Témazépam (Restoril)",2,"div"),        # 20 mg = 10
 ("triazolam","Triazolam (Halcion)","Triazolam (Halcion)",20,"mul"),         # 0.5 mg = 10
]
# 8. Opioids -> oral morphine milligram equivalents (MME/day), CDC 2022 guideline factors
OPIOID = [
 ("morphine","Morphine, oral (MS Contin, Statex)","Morphine orale (MS Contin, Statex)",1,"mul"),
 ("hydromorphone","Hydromorphone, oral (Dilaudid)","Hydromorphone orale (Dilaudid)",5,"mul"),
 ("oxycodone","Oxycodone, oral (OxyContin, Supeudol)","Oxycodone orale (OxyContin, Supeudol)",1.5,"mul"),
 ("oxycocet","Oxycodone + acetaminophen (Percocet, Oxycocet) — enter mg of oxycodone","Oxycodone + acétaminophène (Percocet, Oxycocet) — entrer les mg d'oxycodone",1.5,"mul"),
 ("codeine","Codeine, oral (Tylenol #3, Empracet)","Codéine orale (Tylenol no 3, Empracet)",0.15,"mul"),
 ("tramadol","Tramadol (Ultram, Tridural)","Tramadol (Ultram, Tridural)",0.2,"mul"),
 ("tapentadol","Tapentadol (Nucynta)","Tapentadol (Nucynta)",0.4,"mul"),
 ("fentanyl","Fentanyl patch (Duragesic) — enter mcg/h, times/day = 1","Timbre de fentanyl (Duragesic) — entrer les mcg/h, fois/jour = 1",2.4,"mul"),
 ("methadone","Methadone — non-linear, do not convert","Méthadone — non linéaire, ne pas convertir",0,"special"),
 ("buprenorphine","Buprenorphine (Suboxone, Sublocade) — do not convert","Buprénorphine (Suboxone, Sublocade) — ne pas convertir",0,"special"),
 ("anileridine","Anileridine (Leritine) — discontinued, no validated factor","Aniléridine (Leritine) — retirée, aucun facteur validé",0,"special"),
]
def table(name, nxt, rows):
    global h
    pat = re.compile(re.escape(name + "=[") + r".*?" + re.escape("]," + nxt + "=["), re.S)
    assert len(pat.findall(h)) == 1, name
    h = pat.sub(lambda m: name + "=[" + ",".join(entry(*r) for r in rows) + "]," + nxt + "=[", h)
table("ds", "fs", BENZO)
table("fs", "kn", OPIOID)
rep('resultOpioidsLabel:"Total equivalence — morphine"', 'resultOpioidsLabel:"Oral morphine equivalent (MME/day)"')
rep('resultOpioidsLabel:"Équivalence totale — morphine"', 'resultOpioidsLabel:"Équivalent morphine orale (MME/jour)"')
rep("The ${e} equivalence shows on the right and the total stays at the top.`",
    "The ${e} equivalence shows on the right and the total stays at the top. Factors: Ashton Manual (benzodiazepines, diazepam 10 mg) and CDC 2022 (opioids, oral morphine). Equivalences are approximate and for estimating total exposure only — never to switch drugs dose-for-dose; individualize with the prescriber and pharmacist.`")
rep("L'équivalence en ${e} s'affiche à droite et le total reste en haut.`",
    "L'équivalence en ${e} s'affiche à droite et le total reste en haut. Facteurs : Manuel Ashton (benzodiazépines, diazépam 10 mg) et CDC 2022 (opioïdes, morphine orale). Les équivalences sont approximatives et servent à estimer l'exposition totale seulement — jamais à substituer un médicament dose pour dose; individualiser avec le prescripteur et le pharmacien.`")
# 10. Rename WithdrawCheck -> Addicto (visible name only; storage keys stay lowercase "withdrawcheck-*"
#     so saved theme and language survive)
h = h.replace("WithdrawCheck", "Addicto")
h = re.sub(r'<link rel="icon" href="data:[^"]*" />', '<link rel="icon" href="icon.svg" type="image/svg+xml" />', h)  # Addicto.ca logo
# 9. Security: strict CSP (inline scripts pinned by hash), no network, no referrer
hashes = " ".join("'sha256-%s'" % base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
                  for s in re.findall(r"<script>(.*?)</script>", h, re.S))
csp = ("default-src 'none'; script-src %s; style-src 'unsafe-inline'; img-src 'self' data:; "
       "manifest-src 'self'; worker-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'") % hashes
rep('<meta charset="utf-8" />', '<meta charset="utf-8" />\n    <meta http-equiv="Content-Security-Policy" content="%s" />\n    <meta name="referrer" content="no-referrer" />' % csp)
open(out, "w", encoding="utf-8").write(h)
