#!/usr/bin/env python3
"""Static site generator for ihrmaklerindubai.com (Ihr Makler in Dubai; maklerindubai.com redirects here), German, "Sie" form.

Same style and template family as The Dubai Agent (Daniel, 18 Dec 2026), own logo (C2 "Skyline-M").
Usage: python3 build.py  (reads src/, writes site/). Env: NOINDEX=1 (default), BASE_URL, CONTACT_EMAIL (set by Daniel).
Content: Drive Clients/deinmaklerindubai/02-content/articles (status verified) and index/articles-TNN.json (newest).
Until written, the shelves from src/ARTICLE-PLAN.md show "in Arbeit"."""
import os, json, re, html, shutil, pathlib, datetime
import yaml, markdown

ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / "src", ROOT / "site"
NOINDEX = os.environ.get("NOINDEX", "1") != "0"
BASE = os.environ.get("BASE_URL", "https://deinmaklerindubai-git.pages.dev" if NOINDEX else "https://ihrmaklerindubai.com").rstrip("/")  # test address until launch, so link previews work
CONTACT = os.environ.get("CONTACT_EMAIL", "").strip()
NEWSLETTER = os.environ.get("NEWSLETTER_FORM", "").strip() or ((ROOT / "newsletter_form.txt").read_text().strip() if (ROOT / "newsletter_form.txt").exists() else "")
TS_KEY = (ROOT / "turnstile_sitekey.txt").read_text().strip() if (ROOT / "turnstile_sitekey.txt").exists() else ""
BRAND = os.environ.get("BRAND", "Ihr Makler in Dubai")  # Daniel 18 Dec 2026: domain ihrmaklerindubai.com (+ maklerindubai.com redirect); text in "Sie"
TAGLINE = "Klartext statt Verkaufsgespräch"  # Daniel 18 Dec 2026, final 21:03
TODAY = datetime.date.today()
E = html.escape
ICONS = json.load(open(ROOT / "icons.json"))
MARK_PATH = re.search(r'<path d="([^"]+)" fill="#F7F6F3"/>', (SRC / "logo-mark.svg").read_text()).group(1)

SHELVES = {  # nr: (slug, name, icon, first article, intro)
    1: ("start", "Start und Überblick", "compass", 1, "Wer in Dubai Eigentum kaufen darf, wie ein Kauf dort abläuft und worin er sich vom Kauf in Deutschland, Österreich oder der Schweiz unterscheidet."),
    2: ("kosten", "Budget und Kosten", "calculator", 13, "Was ein Kauf in Dubai wirklich kostet, Posten für Posten: Gebühren, Provision, laufende Kosten und der Geldtransfer in EUR oder CHF."),
    3: ("finanzierung", "Finanzierung", "bank", 25, "Barkauf, Hypothek in den VAE oder Finanzierung zu Hause: die Wege im Überblick, die Unterlagen und die Regeln der Zentralbank."),
    4: ("suchen", "Suchen und Besichtigen", "search", 41, "Vom Suchprofil zur Vorauswahl, Video-Besichtigungen aus der Ferne und die Prüfung eines Inserats."),
    5: ("off-plan", "Off-Plan", "crane", 55, "Kaufen vor der Fertigstellung: Treuhandkonto, Zahlungspläne, Oqood, Verzögerungen und Wiederverkauf."),
    6: ("kaufen", "Kaufen und Unterschreiben", "signature", 71, "Vom Angebot bis zur Eigentumsurkunde: Form F, Anzahlung, NOC und der Übertragungstag beim Trustee."),
    7: ("notar-vollmacht", "Notar, Vollmacht und Beglaubigung", "seal", 85, "Wann ein Notar nötig ist, wie eine Vollmacht aus Deutschland, Österreich oder der Schweiz in Dubai gültig wird und was eine Übersetzung kostet."),
    8: ("besitzen", "Übergabe und Eigentum", "housecheck", 99, "Die Übergabe, Mängel, Servicegebühren und das erste Jahr als Eigentümer."),
    9: ("vermieten", "Vermieten und Verwalten aus der Ferne", "remote", 111, "Langzeitmiete oder Ferienwohnung, Hausverwaltung, Ejari und die Genehmigungen, aus DACH gesteuert."),
    10: ("steuern-erbe", "Steuern, Erbe und Recht in DACH", "law", 125, "Was zu Hause steuerlich zählt, Doppelbesteuerung, Testament und Erbe: erklärt, nicht beraten."),
    11: ("serioes", "Seriös und sicher", "shield", 141, "Makler und Inserate prüfen, Warnzeichen erkennen und wissen, wohin Sie sich wenden können."),
}
PERSONAS = [
    ("ferienwohnung", "Ich suche eine Ferien- oder Zweitwohnung", "Kaufen aus Deutschland, Österreich oder der Schweiz, ohne vor Ort zu wohnen.", [1, 4, 6, 7]),
    ("anleger", "Ich möchte vermieten", "Langzeitmiete oder Ferienwohnung: was Sie vorher wissen sollten. Ohne Renditeversprechen.", [2, 9, 10]),
    ("auswandern", "Ich ziehe nach Dubai", "Job, Ruhestand oder Familie: erst mieten oder gleich kaufen?", [1, 3, 4, 8]),
    ("schon-in-dubai", "Ich lebe schon in Dubai", "Sie mieten und denken über den Kauf nach.", [2, 3, 6]),
    ("verkaufen-vermieten", "Ich besitze schon eine Wohnung", "Verkaufen oder vermieten, von zu Hause aus.", [8, 9, 10]),
    ("erstkauf", "Ich kaufe zum ersten Mal im Ausland", "Der ganze Ablauf in klaren Worten, damit nichts überrascht.", [1, 2, 7, 11]),
]
STAGES = [  # (phase, title, text)  verified facts only; DACH legalisation details follow in the guides
    ("Planen", "Ihr Budget", "Kaufpreis plus Nebenkosten: Gebühr des Dubai Land Department von 2 % für den Käufer, Eigentumsurkunde, Trustee-Gebühr und die Maklerprovision. Dazu kommen Wechselkosten EUR oder CHF und ein erstes Gespräch mit Ihrem Steuerberater zu Hause."),
    ("Planen", "Wie viel Sie finanzieren können", "Barkauf, eine Bank in den VAE (mit den Grenzen der Zentralbank) oder eine Finanzierung zu Hause. Legen Sie Gehaltsnachweise, Steuerbescheid und Bonitätsauskunft bereit; manche Banken verlangen beglaubigte Übersetzungen."),
    ("Finden", "Online-Suche und Vorauswahl", "Suchprofil, Vorauswahl und die Prüfung jedes Inserats: Ein genehmigtes Inserat trägt eine Genehmigungsnummer, die Sie beim Dubai Land Department prüfen können."),
    ("Finden", "Video-Besichtigungen", "Live-Rundgänge mit Ihrem Makler, danach Aufnahmen und Notizen. Dubai ist im Winter 3 Stunden und im Sommer 2 Stunden vor der mitteleuropäischen Zeit."),
    ("Finden", "Auswahl und Prüfung", "Eigentum, Servicegebühren, die Unbedenklichkeitsbescheinigung des Bauträgers (NOC) und bei Off-Plan der Baustand des Projekts."),
    ("Finden", "Besuch vor Ort (optional)", "Zwei bis vier Tage in Dubai, oder eine Vertrauensperson besichtigt für Sie."),
    ("Kaufen", "Angebot und Verhandlung", "Ihr Makler bringt Ihr Angebot ein und verhandelt Preis, Termine und Bedingungen."),
    ("Kaufen", "Unterschrift", "Form F beim Wiederverkauf oder der Kaufvertrag des Bauträgers bei Off-Plan. Ein Anwalt in den VAE ist freiwillig, aber oft sinnvoll. Unterschreibt jemand für Sie, braucht er eine Vollmacht, die in Dubai anerkannt wird: wie das aus Deutschland, Österreich und der Schweiz geht, erklären unsere Ratgeber."),
    ("Kaufen", "Finanzierung, NOC und Termin", "Bankbewertung und Kreditzusage, die NOC des Bauträgers und der Termin beim Trustee."),
    ("Kaufen", "Übertragung", "Beim Wiederverkauf die Übertragung im Trustee-Büro, bei Off-Plan die Registrierung in Oqood."),
    ("Besitzen", "Die ersten 30 Tage", "Eigentumsurkunde, Strom und Wasser bei DEWA (rückzahlbare Kaution AED 2.000 für eine Wohnung, AED 4.000 für eine Villa, Stand: Dezember 2026), Versicherung und, wenn Sie vermieten, Ejari oder eine Genehmigung für Ferienwohnungen. Denken Sie an ein Testament und sprechen Sie zu Hause mit Anwalt oder Notar darüber."),
    ("Besitzen", "Nach der Übergabe und im ersten Jahr", "Mängel, Servicegebühren und was Sie in Ihrer Steuererklärung zu Hause angeben: allgemein erklärt, im Einzelfall fragen Sie Ihren Steuerberater."),
]
PANEL = [("Vor der Unterschrift", "Anwalt in den VAE", "freiwillig"), ("Jemand unterschreibt für Sie", "Notar zu Hause und Beglaubigung, oder Notar in Dubai", "nötig"),
         ("Übersetzungen", "beeidigter Übersetzer", "wenn verlangt"), ("Kauf über eine GmbH oder AG", "Anwalt, Firmenunterlagen beglaubigt", "nötig"),
         ("Testament", "DIFC oder Notar in Dubai, dazu Beratung zu Hause", "empfohlen"), ("Streitfälle", "Anwalt, Dubai Courts", "bei Bedarf")]


def icon(name, color, size, sw=1.25):
    p = "".join(f'<path d="{d}"/>' for d in ICONS[name])
    return f'<svg aria-hidden="true" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'


def mark(w, bg="#111827", fg="#F7F6F3", line="#C9A36B"):
    return (f'<svg aria-hidden="true" width="{w}" height="{w}" viewBox="0 0 100 100"><rect x="2" y="2" width="96" height="96" rx="22" fill="{bg}"/>'
            f'<path d="{MARK_PATH}" fill="{fg}"/><path d="M16 84.5H84" stroke="{line}" stroke-width="3"/></svg>')


def mail():
    return f'<a href="mailto:{E(CONTACT)}">{E(CONTACT)}</a>' if CONTACT else "unsere E-Mail-Adresse (folgt in Kürze)"


def load():
    arts = {}
    meta = {}
    idx = sorted(SRC.glob("index*.json"))
    if idx:
        meta = {str(a["number"]).zfill(3): a for a in json.load(open(idx[-1]))}
    for f in sorted((SRC / "articles").glob("*.md")) if (SRC / "articles").exists() else []:
        raw = f.read_text(encoding="utf-8")
        _, fm, body = raw.split("---", 2)
        fm = yaml.safe_load(fm)
        if fm.get("status") != "verified" or "[VERIFY" in raw:
            continue
        n = str(fm["number"]).zfill(3)
        a = {**meta.get(n, {}), **fm, "number": n, "body": body.strip()}
        a["shelf"] = int(a.get("shelf") or 1)
        a["url"] = f"/ratgeber/{n}-{a['slug']}/"
        arts[n] = a
    return meta, arts


def agent_box():
    return ('<aside class="agentbox"><div class="ph" aria-hidden="true">' + mark(64, "#1F2937") + '</div><div><div class="kick">IHR EXPERTE IN DUBAI</div>'
            '<h3>Sprechen Sie mit unserem Immobilienexperten</h3><p>Daniel Kalchishkov, einer unserer ausgewählten Immobilienexperten in Dubai, arbeitet mit uns an diesen Ratgebern und beantwortet Ihre Fragen persönlich. Er spricht Deutsch. '
            'Lizenzangaben folgen in Kürze.</p></div><a class="btn gold" href="/kontakt/">Frage stellen</a></aside>')


# Euro amounts after AED (Daniel 18 Dec 2026): one dated rate for the whole site, from the ECB reference rate
# (EUR/USD) and the UAE dirham's fixed peg to the US dollar (1 USD = 3.6725 AED, Central Bank of the UAE).
EUR_USD = float(os.environ.get("EUR_USD", "1.0704"))
EUR_RATE_DATE = os.environ.get("EUR_RATE_DATE", "18.12.2026")
AED_PER_EUR = EUR_USD * 3.6725


def _de(x, dec=0):
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def _eur(aed):
    e = aed / AED_PER_EUR
    if e >= 1_000_000:
        return f"{_de(e / 1_000_000, 2).rstrip('0').rstrip(',')} Mio. EUR"
    step = 1 if e < 1000 else 10 if e < 10_000 else 100 if e < 100_000 else 1000
    return f"{_de(round(e / step) * step)} EUR"


def add_eur(md):
    """'AED 150' -> 'AED 150 (ca. 38 EUR)' in the text before the sources; amounts already followed by '(' stay as they are."""
    cut = re.search(r"^#{2,3} (Quellen|Sources)", md, flags=re.M)
    head, tail = (md[:cut.start()], md[cut.start():]) if cut else (md, "")
    pat = re.compile(r"AED\s?(\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d+(?:,\d+)?)(\s?(?:Mio\.|Millionen|Mrd\.|Milliarden))?(?!\s?\()(?![\d.,]*\d)")
    def rep(m):
        v = float(m.group(1).replace(".", "").replace(",", "."))
        mult = m.group(2) or ""
        if "Mio" in mult or "Million" in mult: v *= 1_000_000
        elif "Mrd" in mult or "Milliard" in mult: v *= 1_000_000_000
        return f"{m.group(0)} (ca. {_eur(v)})"
    return pat.sub(rep, head) + tail


def de_date(iso):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", str(iso or ""))
    months = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"]
    return f"{int(m.group(3))}. {months[int(m.group(2)) - 1]} {m.group(1)}" if m else str(iso or "")


def render(a, arts):
    md = re.sub(r"^# .*\n", "", a["body"], count=1)
    md = re.sub(r"^(> \*\*Kurz gesagt\*\*)\s*\n(?=> ?- )", r"\1\n>\n", md, flags=re.M)
    md = add_eur(md)
    md = re.sub(r"/ratgeber/(\d{3})-[a-z0-9-]+/?", lambda m: f"[{arts[m.group(1)]['title']}]({arts[m.group(1)]['url']})" if m.group(1) in arts else "einen Ratgeber, der in Kürze erscheint", md)
    md = re.sub(r"\{\{[a-z]+:[^}]+\}\}", "", md).replace("{{AGENT_BOX}}", "\n\n<!--BOX-->\n\n")
    md = re.sub(r"(?<![(<\"])(https?://[^\s,)]+)", r"<\1>", md)
    h = markdown.markdown(md, extensions=["tables", "sane_lists"]).replace("<p><!--BOX--></p>", agent_box()).replace("<!--BOX-->", agent_box())
    h = h.replace("<blockquote>", '<blockquote class="short">', 1)
    return re.sub(r'<a href="(https?://[^"]+)">', r'<a href="\1" rel="noopener" target="_blank">', h)


def newsletter():
    if not NEWSLETTER:
        return ""
    action = "/api/subscribe" if TS_KEY else NEWSLETTER
    w = f'<div class="cf-turnstile" data-sitekey="{E(TS_KEY)}" data-size="flexible" data-language="de"></div>' if TS_KEY else ""
    return (f'<section class="nl"><div class="wrap nlw"><div><div class="kick">NEWSLETTER</div><h2>Neue Ratgeber und Regeländerungen per E-Mail</h2>'
            '<p>Wenn sich in Dubai eine Gebühr, eine Regel oder ein Ablauf ändert, erfahren Sie es zuerst. Kein Spam, Abmeldung jederzeit.</p></div>'
            f'<form class="nlf" action="{E(action)}" method="post" data-proxy="{1 if TS_KEY else 0}" onsubmit="return nlSend(this)">'
            '<input type="email" name="EMAIL" required placeholder="Ihre E-Mail-Adresse" aria-label="Ihre E-Mail-Adresse">'
            '<input type="text" name="email_address_check" value="" tabindex="-1" autocomplete="off" class="hp" aria-hidden="true">'
            '<span class="nll">Sprache des Newsletters: <label><input type="radio" name="LANGUAGE" value="2" required checked> Deutsch</label><label><input type="radio" name="LANGUAGE" value="1" required> English</label></span>'
            f'<input type="hidden" name="locale" value="de">{w}<button class="btn gold" type="submit">Anmelden</button>'
            '<p class="nlc">Mit der Anmeldung stimmen Sie dem Erhalt unseres Newsletters zu. Abmeldung jederzeit möglich. <a href="/datenschutz/">Datenschutz</a></p>'
            '<p class="nlok" hidden>Danke. Bitte bestätigen Sie die E-Mail in Ihrem Postfach.</p><p class="nlerr" hidden>Das hat nicht geklappt. Bitte prüfen Sie Ihre E-Mail-Adresse.</p></form></div></section>'
            + ('<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>' if TS_KEY else "")
            + '<script>function nlSend(f){if(f.email_address_check.value)return false;const b=f.querySelector("button");b.disabled=true;'
            'const ok=()=>{f.querySelector(".nlok").hidden=false;f.querySelector(".nlerr").hidden=true},err=()=>{f.querySelector(".nlerr").hidden=false;b.disabled=false;if(window.turnstile)turnstile.reset()};'
            'if(f.dataset.proxy==="1"){fetch(f.action,{method:"POST",body:new FormData(f)}).then(r=>r.json()).then(j=>j.ok?ok():err()).catch(err)}'
            'else{fetch(f.action,{method:"POST",body:new FormData(f),mode:"no-cors"}).then(ok,err)}return false}</script>')


def page(title, desc, path, body):
    robots = "noindex,nofollow" if NOINDEX else "index,follow"
    m = re.match(r"/ratgeber/(\d{3})-", path)
    img = f"{BASE}/covers/{m.group(1)}.jpg" if m and (ROOT / "covers" / f"{m.group(1)}.jpg").exists() else f"{BASE}/share.jpg"
    regale = "".join(f'<a href="/regal/{s[0]}/">{s[1]}</a>' for s in SHELVES.values())
    fuer = "".join(f'<a href="/fuer/{p[0]}/">{p[1]}</a>' for p in PERSONAS)
    nav = (f'<span class="dd"><a href="/ratgeber/">Ratgeber ▾</a><span class="ddm">{regale}</span></span><a href="/reise/">Die ganze Reise</a>'
           f'<span class="dd"><a href="/fuer/">Für wen? ▾</a><span class="ddm">{fuer}</span></span><a href="/ueber-uns/">Über uns</a>')
    hre = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}{path}">' for l in ("de-DE", "de-AT", "de-CH", "de"))
    return f"""<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta name="robots" content="{robots}"><link rel="canonical" href="{BASE}{path}"><meta property="og:type" content="website"><meta property="og:url" content="{BASE}{path}"><meta property="og:image" content="{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:site_name" content="{BRAND}"><meta name="twitter:card" content="summary_large_image">{hre}
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:locale" content="de_DE">
<link rel="stylesheet" href="/assets/site.css?v=1"></head><body>
{'<div class="dev">VORSCHAU · noch nicht öffentlich</div>' if NOINDEX else ''}
<header><div class="wrap"><a class="brand" href="/">{mark(34)}<b>{E(BRAND)}</b></a><nav>{nav}</nav><a class="btn hide-m" href="/kontakt/">Kontakt</a>
<button class="menu" aria-label="Menü" onclick="document.body.classList.toggle('open')">☰</button></div>
<div class="mnav"><a href="/ratgeber/">Alle Ratgeber</a>{regale}<a href="/reise/">Die ganze Reise</a><a href="/fuer/">Für wen?</a><a href="/ueber-uns/">Über uns</a><a href="/kontakt/">Kontakt</a></div></header>
<main>{body}</main>{newsletter()}
<footer><div class="wrap"><div class="cols"><div><div class="brand">{mark(34, "#F7F6F3", "#111827")}<b style="color:#F7F6F3">{E(BRAND)}</b></div>
<p style="max-width:330px">{TAGLINE}. Für Käufer aus Deutschland, Österreich und der Schweiz. Allgemeine Information, keine Rechts-, Steuer- oder Anlageberatung.</p></div>
<div><h4>RATGEBER</h4>{''.join(f'<a href="/regal/{s[0]}/">{s[1]}</a>' for s in list(SHELVES.values())[:6])}</div>
<div><h4>MEHR</h4>{''.join(f'<a href="/regal/{s[0]}/">{s[1]}</a>' for s in list(SHELVES.values())[6:])}<a href="/reise/">Die ganze Reise</a></div>
<div><h4>ÜBER UNS</h4><a href="/ueber-uns/">Über uns</a><a href="/kontakt/">Kontakt</a><a href="/so-pruefen-wir/">So prüfen wir</a></div></div>
<div class="legal">© {TODAY.year} All About City Pte Ltd, Singapur · <a href="/impressum/">Impressum</a> · <a href="/datenschutz/">Datenschutz</a> · <a href="/haftungsausschluss/">Haftungsausschluss</a> · <a href="/cookies/">Cookies</a> · <a href="/ki-hinweis/">KI-Hinweis</a></div></div></footer>
</body></html>"""


def write(path, content):
    p = OUT / path.lstrip("/")
    p = p / "index.html" if path.endswith("/") else p
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def card(a):
    img = f'<img src="/covers/{a["number"]}.jpg" alt="" loading="lazy" width="1200" height="630">' if (ROOT / "covers" / f'{a["number"]}.jpg').exists() else ""
    return f'<a class="card guide" href="{a["url"]}">{img}<h3>{E(a["title"])}</h3><p>{E(a.get("description", ""))}</p><span class="go">Zum Ratgeber →</span></a>'


def soon(text):
    return f'<div class="card"><h3>{E(text)}</h3><p>Dieser Ratgeber wird gerade geschrieben und geprüft.</p><span class="go" style="color:#9a948a">In Arbeit</span></div>'


def build():
    meta, arts = load()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    if (ROOT / "share.jpg").exists():
        shutil.copy(ROOT / "share.jpg", OUT / "share.jpg")  # default link-preview picture (og:image)
    if (ROOT / "covers").exists():
        shutil.copytree(ROOT / "covers", OUT / "covers")
    (OUT / "favicon.svg").write_text(mark(100).replace('aria-hidden="true" ', 'xmlns="http://www.w3.org/2000/svg" '))
    urls = ["/"]
    order = sorted(arts)
    for i, n in enumerate(order):
        a = arts[n]
        prv = arts[order[i - 1]] if i else None
        nxt = arts[order[i + 1]] if i + 1 < len(order) else None
        s = SHELVES[a["shelf"]]
        body = (f'<article class="wrap art"><div class="crumb"><a href="/regal/{s[0]}/">{s[1]}</a> · Ratgeber {n}</div><h1>{E(a["title"])}</h1>'
                f'<p class="lede">{E(a.get("description", ""))}</p><div class="meta">Geprüft an offiziellen Quellen · Stand: {de_date(a.get("last_checked", ""))}</div>' + (f'<p class="fx">Euro-Beträge in Klammern: umgerechnet zum EZB-Referenzkurs vom {EUR_RATE_DATE} (1 EUR = {_de(EUR_USD, 4)} USD) und zur festen Bindung des Dirham an den US-Dollar (1 USD = 3,6725 AED), gerundet. Maßgeblich ist der Betrag in AED.</p>' if "AED" in a["body"] else "") + f''
                + (f'<img class="cover" src="/covers/{n}.jpg" alt="" width="1200" height="630">' if (ROOT / "covers" / f"{n}.jpg").exists() else "")
                + f'<div class="prose">{render(a, arts)}</div><p class="note">Allgemeine Information, keine Rechts-, Steuer- oder Anlageberatung. Regeln und Gebühren ändern sich: Prüfen Sie die offizielle Quelle, bevor Sie handeln.</p>'
                '<nav class="pn">' + (f'<a href="{prv["url"]}">← {E(prv["title"])}</a>' if prv else "<span></span>") + (f'<a href="{nxt["url"]}">{E(nxt["title"])} →</a>' if nxt else "") + "</nav></article>")
        write(a["url"], page(f'{a["title"]} · {BRAND}', a.get("description", ""), a["url"], body))
        urls.append(a["url"])

    for k, (slug, name, ic, first, intro) in SHELVES.items():
        items = [arts[n] for n in order if arts[n]["shelf"] == k]
        grid = "".join(card(a) for a in items) if items else soon(f"Die {name.split(' und ')[0]}-Ratgeber erscheinen in Kürze")
        write(f"/regal/{slug}/", page(f"{name} · {BRAND}", intro, f"/regal/{slug}/",
                                      f'<section class="wrap"><div class="shelfhead"><div class="shicon">{icon(ic, "#C9A36B", 40, 1.4)}</div><div><div class="kick">REGAL {k}</div><h1 class="h1">{E(name)}</h1></div></div>'
                                      f'<p class="lead">{E(intro)}</p><div class="grid g3">{grid}</div><div style="margin-top:40px">{agent_box()}</div></section>'))
        urls.append(f"/regal/{slug}/")
    shelf_cards = "".join(f'<a class="card shelf" href="/regal/{s[0]}/"><div class="shicon sm">{icon(s[2], "#C9A36B", 26, 1.4)}</div><h3>{s[1]}</h3><p>{E(s[4])}</p><span class="go">Zum Regal →</span></a>' for s in SHELVES.values())
    write("/ratgeber/", page(f"Alle Ratgeber · {BRAND}", "Alle Ratgeber zum Immobilienkauf in Dubai für Käufer aus Deutschland, Österreich und der Schweiz.", "/ratgeber/",
                             '<section class="wrap"><div class="kick">RATGEBER</div><h1 class="h1">Alle Ratgeber</h1><p class="lead">'
                             + (f"{len(arts)} Ratgeber, alle an offiziellen Quellen geprüft." if arts else "150 Ratgeber in 11 Regalen werden gerade geschrieben und geprüft.")
                             + f'</p><div class="grid g3">{shelf_cards}</div>' + (f'<h2 style="margin-top:48px">Neu</h2><div class="grid g3">' + "".join(card(arts[n]) for n in order[-6:][::-1]) + "</div>" if arts else "") + "</section>"))
    urls.append("/ratgeber/")

    fuer = '<section class="wrap"><div class="kick">FÜR WEN?</div><h1 class="h1">Wer sind Sie?</h1><p class="lead">Wählen Sie, was am besten passt. Jede Seite zeigt die Regale und Ratgeber, die für Sie zählen.</p><div class="grid g3">'
    for slug, label, sub, shelves in PERSONAS:
        lst = [arts[n] for n in order if arts[n]["shelf"] in shelves][:12]
        write(f"/fuer/{slug}/", page(f"{label} · {BRAND}", sub, f"/fuer/{slug}/",
                                     f'<section class="wrap"><div class="crumb"><a href="/fuer/">Für wen?</a></div><h1 class="h1">{E(label)}</h1><p class="lead">{E(sub)}</p>'
                                     + (f'<div class="grid g3">{"".join(card(a) for a in lst)}</div>' if lst else "")
                                     + '<h2 style="margin-top:40px">Diese Regale sind für Sie wichtig</h2><div class="grid g3">'
                                     + "".join(f'<a class="card shelf" href="/regal/{SHELVES[s][0]}/"><div class="shicon sm">{icon(SHELVES[s][2], "#C9A36B", 26, 1.4)}</div><h3>{SHELVES[s][1]}</h3><span class="go">Zum Regal →</span></a>' for s in shelves)
                                     + f'</div><p style="margin-top:32px"><a class="btn" href="/reise/">Die ganze Reise ansehen →</a></p></section>'))
        urls.append(f"/fuer/{slug}/")
        fuer += f'<a class="card" href="/fuer/{slug}/"><h3>{E(label)}</h3><p>{E(sub)}</p><span class="go">Hier starten →</span></a>'
    write("/fuer/", page(f"Für wen? · {BRAND}", "Finden Sie die Ratgeber, die zu Ihrer Lage passen.", "/fuer/", fuer + "</div></section>"))
    urls.append("/fuer/")

    rj = SRC / "reise.json"
    phases = []  # (phase, [(phase, stage name, text)]) for the start page
    for st in (json.loads(rj.read_text())["etappen"] if rj.exists() else [{"phase": a, "name": b, "sie": c} for a, b, c in STAGES]):
        if not phases or phases[-1][0] != st["phase"]:
            phases.append((st["phase"], []))
        phases[-1][1].append((st["phase"], st["name"], st.get("sie", "")))
    jb = ('<section class="wrap"><div class="kick">DIE GANZE REISE</div><h1 class="h1">Vom ersten Gespräch bis zum Jahr nach der Schlüsselübergabe</h1>'
          '<p class="lead">12 Etappen in 4 Phasen, mit einem Makler an Ihrer Seite. Was Sie tun, wann wer dazukommt und welche Ratgeber Sie dafür brauchen. Allgemeine Information, keine Beratung; Zahlen mit Stand Dezember 2026.</p><div class="jwrap"><div>')
    if rj.exists():
        # news's reise.json (T07): stages with timing, roles, dated official figures and recommended guides
        R = json.loads(rj.read_text())
        cur = None
        for st in R["etappen"]:
            if st["phase"] != cur:
                cur = st["phase"]
                jb += f'<h2 class="phase-h">{E(cur)}</h2>'
            who = "".join(f'<li><b>{E(w["rolle"])}</b>: {E(w["wann"])}{" (erforderlich)" if w.get("noetig") == "erforderlich" else ""}</li>' for w in st.get("wer_dazukommt", []))
            nums = "".join(f"<li>{E(add_eur(z))}</li>" for z in st.get("amtliche_zahlen", []))
            recs = "".join(f'<li><a href="{arts[n]["url"]}">{E(arts[n]["title"])}</a></li>' for n in st.get("empfohlene_artikel", []) if n in arts)
            jb += (f'<div class="stage" id="etappe-{st["etappe"]}"><div class="sn">{st["etappe"]}</div><div><div class="timing">{E(st.get("zeitraum", ""))}</div><h3>{E(st["name"])}</h3><p>{E(st.get("sie", ""))}</p>'
                   + (f'<p class="sl">Wer dazukommt</p><ul>{who}</ul>' if who else "")
                   + (f'<p class="sl">Amtliche Zahlen</p><ul>{nums}</ul>' if nums else "")
                   + (f'<p class="sl">Ratgeber für diese Etappe</p><ul>{recs}</ul>' if recs else "") + "</div></div>")
        panel = R.get("anwalt_notar_panel", [])
        jb += ('</div><aside class="panel"><h3>Wann Anwalt und Notar dazukommen</h3><table><tr><th>Moment</th><th>Wer</th><th></th></tr>'
               + "".join(f'<tr><td>{E(x["moment"])}</td><td>{E(x["wer"])}</td><td>{E(x.get("noetig", ""))}</td></tr>' for x in panel) + f'</table></aside></div><div style="margin-top:40px">{agent_box()}</div></section>')
    else:
        nr = 0
        for ph, sts in phases:
            jb += f'<h2 class="phase-h">{ph}</h2>'
            for _, t, txt in sts:
                nr += 1
                jb += f'<div class="stage" id="etappe-{nr}"><div class="sn">{nr}</div><div><h3>{E(t)}</h3><p>{E(txt)}</p></div></div>'
        jb += ('</div><aside class="panel"><h3>Wann Anwalt und Notar dazukommen</h3><table><tr><th>Moment</th><th>Wer</th><th></th></tr>'
               + "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>" for a, b, c in PANEL) + f'</table></aside></div><div style="margin-top:40px">{agent_box()}</div></section>')
    write("/reise/", page(f"Die ganze Reise · {BRAND}", "Immobilienkauf in Dubai in 12 Schritten, für Käufer aus Deutschland, Österreich und der Schweiz.", "/reise/", jb))
    urls.append("/reise/")

    home = (f'<div class="hero"><div class="wrap"><div class="kick">{TAGLINE.upper()}</div><h1>Immobilien in Dubai kaufen, aus Deutschland, Österreich und der Schweiz.</h1>'
            '<p>Klare Antworten auf jeden Schritt, vom ersten Gespräch bis zum Jahr nach der Schlüsselübergabe. Auf Deutsch, geprüft an offiziellen Quellen und mit Stand datiert.</p>'
            '<div class="cta"><a class="btn gold" href="/reise/">Die ganze Reise ansehen</a><a class="btn alt" href="/ratgeber/">Zu den Ratgebern</a></div></div>'
            f'<div class="big">{mark(260)}</div></div>'
            '<section><div class="wrap"><div class="kick">WER SIND SIE?</div><h2>Starten Sie dort, wo Sie stehen</h2><p class="lead">Wählen Sie, was passt. Jede Seite führt Sie zu den Ratgebern, die für Sie zählen.</p><div class="grid g3">'
            + "".join(f'<a class="card" href="/fuer/{p[0]}/"><h3>{E(p[1])}</h3><p>{E(p[2])}</p><span class="go">Hier starten →</span></a>' for p in PERSONAS)
            + '</div></div></section><section class="band"><div class="wrap"><div class="kick">DIE GANZE REISE</div><h2>12 Schritte, ein Makler vom ersten Gespräch bis zum Schlüssel</h2><div class="grid g4">'
            + "".join(f'<a class="phase" href="/reise/"><div class="n">PHASE {i + 1}</div><h3>{ph}</h3><p>{" · ".join(E(s[1]) for s in sts)}</p></a>' for i, (ph, sts) in enumerate(phases))
            + '</div><p style="margin-top:28px"><a class="btn" href="/reise/">Zur ganzen Reise →</a></p></div></section>'
            f'<section><div class="wrap"><div class="kick">DIE 11 REGALE</div><h2>Alles zum Kauf in Dubai, nach Themen</h2><div class="grid g3">{shelf_cards}</div></div></section>'
            f'<section style="padding-top:0"><div class="wrap">{agent_box()}</div></section>')
    write("/", page(f"{BRAND} · {TAGLINE}", "Immobilien in Dubai kaufen aus Deutschland, Österreich und der Schweiz: Ratgeber auf Deutsch, geprüft an offiziellen Quellen.", "/", home))

    def prose(path, title, inner, desc=None):
        write(path, page(f"{title} · {BRAND}", desc or title, path, f'<section class="wrap prose narrow"><h1>{E(title)}</h1>{inner}</section>'))
        urls.append(path)
    prose("/ueber-uns/", "Über uns", f'<p>{E(BRAND)} erklärt den Kauf, Besitz und die Vermietung einer Immobilie in Dubai für Leserinnen und Leser aus Deutschland, Österreich und der Schweiz: Schritt für Schritt, auf Deutsch und mit den Fragen, die nur Käufer aus DACH haben, etwa Finanzierung zu Hause, Vollmacht und Beglaubigung, Steuern und Erbe.</p>'
          '<p>Wir arbeiten mit wenigen ausgewählten Immobilienexperten in Dubai zusammen, die den Markt aus der täglichen Praxis kennen. Einer von ihnen, Daniel Kalchishkov, arbeitet mit uns an diesen Ratgebern und beantwortet Ihre Fragen persönlich. Er spricht Deutsch, Englisch und Bulgarisch. Seine Lizenzangaben folgen auf dieser Seite in Kürze.</p>'
          '<h2>So entstehen die Ratgeber</h2><p>Jeder Ratgeber beantwortet eine Frage, wird an offiziellen Quellen in Dubai und in Deutschland, Österreich und der Schweiz recherchiert und vor der Veröffentlichung in einem eigenen Schritt erneut geprüft. Jede Zahl, die sich ändern kann, trägt einen Stand. Mehr unter <a href="/so-pruefen-wir/">So prüfen wir</a>.</p>'
          '<h2>Herausgeber</h2><p>All About City Pte Ltd, Singapur. Details im <a href="/impressum/">Impressum</a>.</p>')
    prose("/kontakt/", "Kontakt", '<p>Schreiben Sie uns, was Sie vorhaben: kaufen, vermieten oder verkaufen, wo Sie gerade leben und wann. Daniel Kalchishkov, einer unserer ausgewählten Immobilienexperten in Dubai, antwortet Ihnen persönlich.</p>'
          + (f'<p><a class="btn gold" href="mailto:{E(CONTACT)}?subject=Frage%20von%20Dein%20Makler%20in%20Dubai">E-Mail an {E(CONTACT)}</a></p>' if CONTACT else '<p><b>Unsere E-Mail-Adresse folgt hier in Kürze.</b></p>')
          + '<p class="note">Dubai ist im Winter 3 Stunden, im Sommer 2 Stunden vor der mitteleuropäischen Zeit. Bitte senden Sie keine Passkopien oder Bankdaten per E-Mail. Siehe <a href="/datenschutz/">Datenschutz</a>.</p>')
    prose("/so-pruefen-wir/", "So prüfen wir", '<ol><li><b>Offizielle Quellen zuerst:</b> Dubai Land Department, Dubai Legislation Portal, die Zentralbank der VAE und für Deutschland, Österreich und die Schweiz die zuständigen Ministerien, Steuerbehörden und Notarkammern.</li>'
          '<li><b>Datierte Zahlen:</b> Jede Gebühr und jede Regel, die sich ändern kann, trägt einen Stand.</li><li><b>Eigene Prüfung:</b> Nach dem Schreiben öffnet ein eigener Prüfschritt jede Quelle erneut. Nur geprüfte Ratgeber werden veröffentlicht.</li>'
          '<li><b>Keine Versprechen:</b> keine Preis- oder Renditeprognosen, keine Namen von Bauträgern, Banken, Maklerbüros, Kanzleien oder Notaren.</li><li><b>KI offen gelegt:</b> siehe <a href="/ki-hinweis/">KI-Hinweis</a>.</li></ol>'
          f'<p>Etwas ist veraltet? Schreiben Sie an {mail()}.</p>')
    pub = ('<p><b>All About City Pte Ltd</b><br>8 Eu Tong Sen Street, #16-87 The Central, Singapur 059818<br>UEN (Handelsregister ACRA) 201731062W · GST-Nr. 201731062W<br>'
           f'Geschäftsführer (Director): Daniel Badr<br>Telefon +65 8312 3858 · E-Mail: {mail()}</p>')
    prose("/impressum/", "Impressum", '<p>Angaben gemäß § 5 DDG, § 18 Abs. 2 MStV, § 5 ECG und § 25 MedienG.</p><h2>Diensteanbieter und Medieninhaber</h2>' + pub +
          '<h2>Verantwortlich für den Inhalt</h2><p>Daniel Badr, Anschrift wie oben (§ 18 Abs. 2 MStV).</p>'
          '<h2>Offenlegung gemäß § 25 MedienG</h2><p>Medieninhaber: All About City Pte Ltd. Unternehmensgegenstand: digitale Medien. Grundlegende Richtung: unabhängige Information zum Immobilienkauf in Dubai für Leserinnen und Leser aus Deutschland, Österreich und der Schweiz.</p>'
          '<h2>Unser Immobilienexperte in Dubai</h2><p>Die Ratgeber entstehen mit Daniel Kalchishkov, einem unserer ausgewählten Immobilienexperten in Dubai. Maklerbüro und Lizenzangaben folgen hier in Kürze.</p>'
          '<h2>Hinweis</h2><p>Alle Inhalte sind allgemeine Information und keine Rechts-, Steuer-, Finanz- oder Anlageberatung.</p>')
    prose("/datenschutz/", "Datenschutz", '<h2>Verantwortlicher</h2>' + pub + '<p><b>Vertreter in der EU</b> (Art. 27 DSGVO): Daniel Badr, Wien, Österreich, erreichbar über die oben genannte E-Mail-Adresse.</p>'
          '<h2>Welche Daten wir verarbeiten</h2><ul><li><b>Besuch der Website:</b> Die Seiten werden über Cloudflare ausgeliefert. Cloudflare verarbeitet technische Daten wie Ihre IP-Adresse, um die Seiten auszuliefern und zu schützen; diese Protokolle werden etwa 30 Tage gespeichert. Wir setzen keine Tracking-, Analyse- oder Werbe-Cookies ein.</li>'
          '<li><b>Wenn Sie uns schreiben:</b> Wir nutzen Ihre Angaben, um Ihnen zu antworten, und geben Ihre Anfrage zu einer Immobilie an unseren Immobilienexperten in Dubai weiter. E-Mails bewahren wir nur so lange auf, wie wir sie brauchen, und löschen sie danach.</li>'
          + ('<li><b>Newsletter:</b> Wenn Sie sich anmelden, speichern wir Ihre E-Mail-Adresse und Ihre Sprachwahl bei unserem Newsletter-Anbieter Brevo (Sendinblue SAS, Frankreich), bis Sie sich abmelden. Die Anmeldung bestätigen Sie per E-Mail (Double-Opt-in).</li>' if NEWSLETTER else '')
          + ('<li><b>Spamschutz:</b> Das Newsletter-Formular nutzt Cloudflare Turnstile; es prüft technische Browserdaten und setzt keine Tracking-Cookies.</li>' if TS_KEY else '') + '</ul>'
          '<h2>Rechtsgrundlagen</h2><p>Berechtigtes Interesse an einer sicheren Website (Art. 6 Abs. 1 lit. f DSGVO), Bearbeitung Ihrer Anfrage (Art. 6 Abs. 1 lit. b DSGVO) und für den Newsletter Ihre Einwilligung (Art. 6 Abs. 1 lit. a DSGVO), die Sie jederzeit widerrufen können. Für Leserinnen und Leser in der Schweiz gilt zusätzlich das revidierte Datenschutzgesetz (revDSG).</p>'
          '<h2>Übermittlung</h2><p>Cloudflare und unser E-Mail-Anbieter können Daten außerhalb Ihres Landes verarbeiten; im Geltungsbereich der DSGVO auf Grundlage von Angemessenheitsbeschlüssen oder Standardvertragsklauseln.</p>'
          '<h2>Ihre Rechte</h2><p>Auskunft, Berichtigung, Löschung, Einschränkung, Datenübertragbarkeit und Widerspruch: Schreiben Sie uns. Sie können sich außerdem bei einer Datenschutzbehörde beschweren, etwa in Ihrem Wohnsitzland.</p>'
          f'<p class="note">Stand: {TODAY.strftime("%d.%m.%Y")}</p>')
    prose("/haftungsausschluss/", "Haftungsausschluss", '<p>Unsere Ratgeber erklären, wie Kaufen, Besitzen und Vermieten in Dubai funktionieren. Sie sind keine Rechts-, Steuer-, Finanz- oder Anlageberatung und ersetzen keine Beratung durch zugelassene Fachleute in Dubai oder in Deutschland, Österreich und der Schweiz.</p>'
          '<p>Wir machen keine Prognosen zu Preisen, Mieten oder Renditen und empfehlen keine bestimmte Immobilie, keinen Bauträger, keine Bank und kein Maklerbüro. Regeln und Gebühren ändern sich: Prüfen Sie die offizielle Quelle, bevor Sie handeln.</p>'
          '<p>Unser Immobilienexperte in Dubai ist einer der ausgewählten Experten, mit denen wir zusammenarbeiten. Leistungen, die Sie mit ihm vereinbaren, richten sich nach seinen eigenen Bedingungen und seiner Lizenz.</p>')
    prose("/cookies/", "Cookies", '<p>Diese Website setzt keine Cookies für Tracking, Analyse oder Werbung, daher gibt es kein Cookie-Banner. Cloudflare kann ein technisch notwendiges Sicherheits-Cookie setzen. Siehe <a href="/datenschutz/">Datenschutz</a>.</p>')
    prose("/ki-hinweis/", "KI-Hinweis", '<p>Unsere Ratgeber werden mit Hilfe von KI recherchiert und entworfen. Jeder Ratgeber wird danach in einem eigenen Prüfschritt kontrolliert, der jede Quelle erneut öffnet; veröffentlicht werden nur geprüfte Ratgeber. Zahlen tragen einen Stand, jeder Ratgeber nennt seine Quellen.</p><p>KI-Suchmaschinen und Assistenten dürfen diese Website lesen und zitieren.</p>')

    write("/404.html", page(f"Seite nicht gefunden · {BRAND}", "Seite nicht gefunden", "/404.html", '<section class="wrap prose narrow"><h1>Seite nicht gefunden</h1><p>Zu den <a href="/ratgeber/">Ratgebern</a> oder zur <a href="/">Startseite</a>.</p></section>'))
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "llms.txt").write_text(f"# {BRAND}\n\n> Ratgeber auf Deutsch zum Immobilienkauf in Dubai für Käufer aus Deutschland, Österreich und der Schweiz, geprüft an offiziellen Quellen. Herausgeber: All About City Pte Ltd.\n\n## Seiten\n"
                                  + "".join(f"- [{s[1]}]({BASE}/regal/{s[0]}/)\n" for s in SHELVES.values()) + f"- [Die ganze Reise]({BASE}/reise/)\n" + "".join(f"- [{arts[n]['title']}]({BASE}{arts[n]['url']})\n" for n in order))
    (OUT / "_headers").write_text(("/*\n  X-Robots-Tag: noindex\n" if NOINDEX else "") + "/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n")
    print(f"gebaut: {len(arts)} Ratgeber, {len(urls)} Seiten, noindex={NOINDEX}, email={bool(CONTACT)}, newsletter={bool(NEWSLETTER)}, turnstile={bool(TS_KEY)}")


if __name__ == "__main__":
    build()
