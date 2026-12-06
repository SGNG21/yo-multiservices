#!/usr/bin/env python3
"""Génère le site statique à partir de _src/.

- _src/site.json : infos de l'entreprise (contact, prestations, villes, URL).
- _src/pages/*.html : contenu de chaque page. En tête, un bloc <!--- {...} --->
  en JSON : title, description, crumbs, summary (« En bref » pour les IA),
  faq (questions/réponses, ajoutées en FAQPage), jsonld, priority, robots...
- Ce script ajoute l'en-tête, le pied de page, les balises SEO, les données
  structurées, et produit sitemap.xml, robots.txt, llms.txt et llms-full.txt.

Usage : python3 _src/build.py   (depuis la racine du dépôt)
"""
import json
import re
from datetime import date
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "_src" / "pages"
SITE = json.loads((ROOT / "_src" / "site.json").read_text(encoding="utf-8"))
URL = SITE["url"].rstrip("/")
TODAY = date.today().isoformat()
SERVICES = [(s["slug"], s["name"]) for s in SITE["services"]]
PHOTOS = {p["slug"]: p for p in json.loads((ROOT / "_src" / "photos.json").read_text(encoding="utf-8"))}
CARD_PHOTO = {
    "tonte": "pelouse-tondue-grand-terrain", "taille": "haie-laurier-taillee-au-cordeau",
    "elagage": "elagage-arbre-echelle", "nettoyage": "terrasse-nettoyee-haute-pression",
    "debarras": "cour-videe-debarras", "montage": "montage-armoire-miroir",
    "entretien": "jardin-entretenu-abri-bois", "dechets": "tas-de-dechets-verts",
}
BA_PAIRS = [
    ("haie-avant-taille", "haie-apres-taille", "Taille de haie le long d’un grillage", "taille"),
    ("haie-grillage-avant", "haie-grillage-apres", "Haie de thuyas remise au carré", "taille"),
    ("conifere-avant-taille", "conifere-apres-taille", "Taille d’un conifère", "taille"),
]

NAV = [
    ("index.html", "Accueil"),
    ("services.html", "Prestations"),
    ("realisations.html", "Réalisations"),
    ("zone.html", "Secteur"),
    ("apropos.html", "À propos"),
]

AI_BOTS = [
    "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
    "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended", "Bingbot",
    "Googlebot", "DuckAssistBot", "MistralAI-User", "CCBot",
]


def page_url(path):
    return URL + "/" if path == "index.html" else f"{URL}/{path}"


def abs_url(u):
    return u if u.startswith("http") else f"{URL}/{u}"


def tel_href():
    return "tel:+33" + SITE["telephone"].replace(" ", "")[1:]


def tel_intl():
    return "+33 " + SITE["telephone"][1:]


# ---------------------------------------------------------------- données structurées

def business_ld():
    ld = {
        "@context": "https://schema.org",
        "@type": "HomeAndConstructionBusiness",
        "@id": URL + "/#entreprise",
        "name": SITE["name"],
        "alternateName": ["YO Multi-Services Paysagiste", "Yo Multi Services"],
        "description": SITE["description"],
        "slogan": "L'excellence au service de vos espaces verts",
        "url": URL + "/",
        "image": abs_url(SITE["image"]),
        "logo": {"@type": "ImageObject", "url": URL + "/assets/img/logo-blanc.png", "width": 600, "height": 302},
        "telephone": tel_intl(),
        "email": SITE["email"],
        "priceRange": "Sur devis gratuit",
        "currenciesAccepted": "EUR",
        "knowsLanguage": "fr",
        "knowsAbout": [
            "Paysagisme", "Entretien de jardin", "Tonte de pelouse", "Débroussaillage", "Taille de haies",
            "Élagage", "Abattage d'arbres", "Nettoyage haute pression", "Débarras", "Montage de meubles",
            "Évacuation de déchets verts",
        ],
        "areaServed": [{"@type": "AdministrativeArea", "name": "Yonne (89)", "containedInPlace": {"@type": "AdministrativeArea", "name": "Bourgogne-Franche-Comté"}}]
        + [{"@type": "City", "name": c} for c in SITE["communes"]],
        "contactPoint": {
            "@type": "ContactPoint", "telephone": tel_intl(), "email": SITE["email"],
            "contactType": "customer service", "areaServed": "FR-89", "availableLanguage": "fr",
        },
        "hasOfferCatalog": {
            "@type": "OfferCatalog", "name": "Prestations Yo Multi-Services",
            "itemListElement": [
                {"@type": "Offer", "url": page_url(s["slug"] + ".html"), "description": "Devis gratuit",
                 "itemOffered": {"@type": "Service", "name": s["name"], "description": s["short"].replace("’", "'")}}
                for s in SITE["services"]
            ],
        },
        "sameAs": [SITE["facebook"]],
        "founder": {"@type": "Person", "name": SITE["dirigeant"]},
        "foundingDate": SITE["creation"],
        "legalName": SITE["dirigeant"] + " (Yo Multi-Services)",
        "taxID": SITE["siren"],
        "vatID": SITE["tva"],
        "naics": "561730",
        "isicV4": "8130",
        "identifier": [
            {"@type": "PropertyValue", "propertyID": "SIRET", "value": SITE["siret"]},
            {"@type": "PropertyValue", "propertyID": "SIREN", "value": SITE["siren"]},
            {"@type": "PropertyValue", "propertyID": "NAF", "value": SITE["naf"] + " " + SITE["naf_label"]},
        ],
    }
    if SITE.get("ville"):
        ld["address"] = {
            "@type": "PostalAddress", "addressLocality": SITE["ville"], "postalCode": SITE.get("code_postal", ""),
            "addressRegion": "Bourgogne-Franche-Comté", "addressCountry": "FR",
        }
    return ld


def website_ld():
    return {
        "@context": "https://schema.org", "@type": "WebSite", "@id": URL + "/#site",
        "url": URL + "/", "name": SITE["name"], "inLanguage": "fr-FR", "publisher": {"@id": URL + "/#entreprise"},
    }


def webpage_ld(path, meta):
    return {
        "@context": "https://schema.org", "@type": meta.get("pagetype", "WebPage"), "@id": page_url(path) + "#page",
        "url": page_url(path), "name": unescape(meta["title"]), "description": meta["description"],
        "inLanguage": "fr-FR", "isPartOf": {"@id": URL + "/#site"}, "about": {"@id": URL + "/#entreprise"},
        "dateModified": TODAY,
        "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".tldr", "h1"]},
    }


def breadcrumb_ld(crumbs):
    return {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": page_url(p)} for i, (p, n) in enumerate(crumbs)
        ],
    }


def faq_ld(faq):
    return {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
            for q, a in faq
        ],
    }


# ---------------------------------------------------------------- images

def img(slug, sizes="(max-width: 700px) 100vw, 50vw", eager=False, alt=None):
    p = PHOTOS[slug]
    src = f"assets/img/chantiers/{slug}"
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="{src}.webp" srcset="{src}-sm.webp {p["sw"]}w, {src}.webp {p["w"]}w" sizes="{sizes}" '
            f'width="{p["w"]}" height="{p["h"]}" alt="{escape(alt if alt is not None else p["alt"])}" {load} decoding="async">')


CARD_SIZES = "(max-width: 480px) 100vw, (max-width: 980px) 50vw, 300px"


FEATURE_ORDER = ["taille", "elagage", "tonte", "entretien", "nettoyage", "dechets", "debarras", "montage"]


def cards(exclude=""):
    out = []
    by = {s["slug"]: s for s in SITE["services"]}
    if exclude:
        i = FEATURE_ORDER.index(exclude)
        order = [FEATURE_ORDER[(i + k) % 8] for k in range(1, 5)]
        sizes, cls = CARD_SIZES, "grid tiles"
    else:
        order, cls = FEATURE_ORDER, "grid tiles feature"
    for n, slug in enumerate(order):
        s = by[slug]
        big = not exclude and n in (0, 1, 6, 7)
        sz = "(max-width: 600px) 100vw, (max-width: 980px) 50vw, 600px" if big else CARD_SIZES
        out.append(f'<a class="tile reveal{" big" if big else ""}" href="{slug}.html">{img(CARD_PHOTO[slug], sz)}'
                   f'<span class="tile-body"><span class="tile-n">{FEATURE_ORDER.index(slug) + 1:02d}</span><h3>{escape(s["name"])}</h3><span class="tile-p">{s["short"]}</span></span></a>')
    return f'<div class="{cls}">\n' + "\n".join(out) + "\n</div>"


def gallery(slugs, filters=False):
    items = []
    for sl in slugs:
        p = PHOTOS[sl]
        cap = p["alt"].split(",")[0].split(" par YO")[0].replace("Avant : ", "").replace("Après : ", "")
        items.append(f'<figure class="reveal" data-cat="{p["cat"]}"><button class="zoom" type="button" data-full="assets/img/chantiers/{sl}.webp" aria-label="Agrandir : {escape(cap)}">'
                     f'{img(sl, "(max-width: 700px) 50vw, 400px")}</button><figcaption>{escape(cap)}</figcaption></figure>')
    return '<div class="gallery">\n' + "\n".join(items) + '\n</div>\n<dialog id="photo" aria-label="Photo agrandie"><button type="button" class="close">Fermer ×</button><img alt=""></dialog>'


def before_after(cat=None):
    out = []
    for a, b, title, c in BA_PAIRS:
        if cat and c != cat:
            continue
        out.append(f'<figure class="ba reveal"><div class="ba-pair" style="--pos:50%"><div class="ba-before"><span class="tag">Avant</span>{img(a, "(max-width: 600px) 100vw, 400px")}</div>'
                   f'<div class="ba-after"><span class="tag after">Après</span>{img(b, "(max-width: 600px) 100vw, 400px")}</div>'
                   f'<input class="ba-range" type="range" min="0" max="100" value="50" aria-label="Comparer avant et après : {escape(title)}"><span class="ba-handle" aria-hidden="true"></span></div>'
                   f'<figcaption>{escape(title)} <small>Glissez pour comparer</small></figcaption></figure>')
    return '<div class="ba-grid">' + "\n".join(out) + "</div>" if out else ""


def villes_chips():
    return '<ul class="chips">' + "".join(f'<li><a href="{v["slug"]}.html">{v["nom"]}</a></li>' for v in SITE["villes"]) + "".join(
        f"<li>{c}</li>" for c in SITE["communes"] if c not in [v["nom"] for v in SITE["villes"]]) + "</ul>"


def expand(body):
    split = "(max-width: 850px) 100vw, 560px"
    body = re.sub(r"\{\{img:([\w-]+)(\|eager)?\}\}", lambda m: img(m.group(1), split, eager=bool(m.group(2))), body)
    body = re.sub(r"\{\{cards(?::([\w-]+))?\}\}", lambda m: cards(m.group(1) or ""), body)
    body = re.sub(r"\{\{gallery:([^}]*)\}\}", lambda m: gallery(m.group(1).split(",")), body)
    body = re.sub(r"\{\{ba(?::(\w+))?\}\}", lambda m: before_after(m.group(1)), body)
    return body.replace("{{villes}}", villes_chips())


# ---------------------------------------------------------------- blocs HTML

def header(path):
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == path else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    return f"""<a class="skip" href="#contenu">Aller au contenu</a>
<header id="top">
<nav class="wrap" aria-label="Navigation principale">
<a class="brand" href="index.html" title="Yo Multi-Services, accueil"><img class="logo" src="assets/img/logo-header.webp" alt="Yo Multi-Services, paysagiste" width="119" height="60"></a>
<button class="mobile" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="menu">☰</button>
<div class="links" id="menu">
{chr(10).join(links)}
<a class="nav-tel" href="{tel_href()}">{SITE["telephone"]}</a>
<a class="btn" href="devis.html">Devis gratuit</a>
</div>
</nav>
</header>"""


def quote_form(selected=""):
    opts = "".join(
        f'<option value="{escape(n)}" data-k="{k}"{" selected" if k == selected else ""}>{escape(n)}</option>' for k, n in SERVICES
    )
    return f"""<form class="form" id="quote" action="https://formsubmit.co/{SITE["email"]}" method="POST" enctype="multipart/form-data">
<h2 class="form-title">Demande de devis gratuit</h2>
<input type="hidden" name="_subject" value="Nouvelle demande de devis (site internet)">
<input type="hidden" name="_template" value="table">
<input type="hidden" name="_next" value="{URL}/merci.html">
<input type="text" name="_honey" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<label>Nom et prénom<input name="Nom" required autocomplete="name"></label>
<label>Téléphone<input name="Telephone" type="tel" required autocomplete="tel"></label>
<label>Adresse e-mail<input name="email" type="email" autocomplete="email"></label>
<label>Commune (Yonne)<input name="Commune" required autocomplete="address-level2"></label>
<label>Prestation<select name="Prestation" required><option value="">Sélectionnez une prestation</option>{opts}<option value="Autre demande" data-k="autre">Autre demande</option></select></label>
<label>Votre projet<textarea name="Projet" required placeholder="Surface, accès, besoins, disponibilités…"></textarea></label>
<label class="drop"><input type="file" name="Photo" accept="image/*" multiple data-max="4"><span class="drop-ico" aria-hidden="true">+</span><span><b>Ajouter des photos</b><br><small>Jardin, haie, arbre, pièce à vider… 4 photos maximum, facultatif</small></span></label>
<div class="previews" aria-live="polite"></div>
<button type="submit">Envoyer ma demande ↗</button>
<small>Votre demande et vos photos sont envoyées directement par e-mail à Yo Multi-Services. Les photos sont allégées automatiquement avant l’envoi. Rien n’est conservé sur ce site.</small>
</form>"""


def contact_section():
    return f"""<section class="section contact" id="contact">
<div class="wrap split">
<div>
<div class="eyebrow">Parlons de votre projet</div>
<h2>Un projet dans l’Yonne ?<br><em>Parlons-en.</em></h2>
<p class="lead">Décrivez votre besoin, ajoutez quelques photos : vous recevez un devis gratuit et personnalisé.</p>
<ul class="promise">
<li><b>Devis gratuit</b><span>Sans engagement, établi selon votre terrain et vos accès.</span></li>
<li><b>Photos acceptées</b><span>Jusqu’à 4 photos jointes à votre demande.</span></li>
<li><b>Toute l’Yonne (89)</b><span>Auxerre, Sens, Joigny, Migennes, Avallon, Tonnerre…</span></li>
</ul>
<p class="big-tel"><a href="{tel_href()}">{SITE["telephone"]}</a></p>
<a class="mail" href="mailto:{SITE["email"]}">{SITE["email"]}</a>
</div>
{quote_form()}
</div>
</section>"""


def summary_block(text):
    return f"""<section class="tldr-band" aria-label="En bref">
<div class="wrap"><div class="tldr"><span class="tldr-k">En bref</span><p>{text}</p></div></div>
</section>"""


def faq_block(faq, title="Questions fréquentes"):
    items = "\n".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in faq)
    return f"""<section class="section faq-band">
<div class="wrap prose">
<div class="eyebrow">FAQ</div>
<h2>{title}</h2>
{items}
<p class="faq-more"><a class="more" href="faq.html">Toutes les questions</a></p>
</div>
</section>"""


def footer():
    services = "".join(f'<a href="{k}.html">{escape(n)}</a>' for k, n in SERVICES)
    villes = "".join(f'<a href="{v["slug"]}.html">Paysagiste {v["nom"]}</a>' for v in SITE["villes"])
    return f"""<footer class="footer">
<div class="wrap foot-grid">
<div>
<img src="assets/img/logo-header.webp" alt="" width="119" height="60" loading="lazy" class="foot-logo">
<p>Paysagiste & multi-services dans l’Yonne (89).<br><i>L’excellence au service de vos espaces verts.</i></p>
<p><a href="{tel_href()}">{SITE["telephone"]}</a><br><a href="mailto:{SITE["email"]}">{SITE["email"]}</a></p>
</div>
<div><b>Prestations</b>{services}</div>
<div><b>Secteur</b>{villes}<a href="zone.html">Toute l’Yonne</a></div>
<div><b>Infos</b><a href="realisations.html">Réalisations</a><a href="apropos.html">À propos</a><a href="faq.html">FAQ</a><a href="devis.html">Devis gratuit</a><a href="mentions.html">Mentions légales</a><a href="{SITE["facebook"]}" rel="noopener" target="_blank">Facebook ↗</a></div>
</div>
<div class="wrap foot-bottom"><small>© {date.today().year} Yo Multi-Services · Paysagiste et multi-services dans l’Yonne (89)</small></div>
</footer>"""


# ---------------------------------------------------------------- page

CSS = None


def inline_css():
    global CSS
    if CSS is None:
        raw = (ROOT / "assets" / "css" / "style.css").read_text(encoding="utf-8")
        raw = re.sub(r"/\*.*?\*/", "", raw, flags=re.S)
        raw = re.sub(r"\s*\n\s*", "", raw)
        raw = re.sub(r"\s*([{};,>])\s*", r"\1", raw)
        CSS = raw
    return CSS


def read_page(src):
    raw = src.read_text(encoding="utf-8")
    m = re.match(r"<!---(.*?)--->\s*", raw, re.S)
    return json.loads(m.group(1)), raw[m.end():]


def render(src):
    meta, body = read_page(src)
    path = src.name
    canonical = page_url(path)
    crumbs = [("index.html", "Accueil")] + [tuple(c) for c in meta.get("crumbs", [])]
    ld = [business_ld(), website_ld(), webpage_ld(path, meta)] + meta.get("jsonld", [])
    body = expand(body.replace("{{form}}", quote_form(meta.get("service", ""))))
    if len(crumbs) > 1:
        ld.append(breadcrumb_ld(crumbs))
        trail = "".join(
            f'<li><a href="{p}">{escape(n)}</a></li>' if i < len(crumbs) - 1
            else f'<li aria-current="page">{escape(n)}</li>'
            for i, (p, n) in enumerate(crumbs)
        )
        body = body.replace("{{crumbs}}", f'<nav class="crumbs" aria-label="Fil d’Ariane"><ol>{trail}</ol></nav>')
    if meta.get("summary"):
        if "{{summary}}" in body:
            body = body.replace("{{summary}}", summary_block(meta["summary"]))
        else:
            body = body.replace("</section>", "</section>\n" + summary_block(meta["summary"]), 1)
    if meta.get("faq"):
        ld.append(faq_ld(meta["faq"]))
        block = faq_block(meta["faq"], meta.get("faq_title", "Questions fréquentes"))
        body = body.replace("{{faq}}", block) if "{{faq}}" in body else body + "\n" + block
    image = abs_url(meta.get("image", SITE["image"]))
    robots = meta.get("robots", "index,follow,max-image-preview:large,max-snippet:-1")
    preload = "".join(
        f'\n<link rel="preload" as="image" href="{p.split("|")[0]}" fetchpriority="high"' + (f' media="{p.split("|")[1]}"' if "|" in p else "") + ">"
        for p in meta.get("preload", []))
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":"))
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(meta["title"])}</title>
<meta name="description" content="{escape(meta["description"])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" type="text/plain" href="{URL}/llms.txt" title="Résumé du site pour les assistants IA">
<meta name="geo.region" content="FR-89">
<meta name="geo.placename" content="Yonne, Bourgogne-Franche-Comté">
<meta name="author" content="Yo Multi-Services">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Yo Multi-Services">
<meta property="og:title" content="{escape(meta["title"])}">
<meta property="og:description" content="{escape(meta["description"])}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Logo Yo Multi-Services, paysagiste dans l’Yonne">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#101a13">
<link rel="icon" href="assets/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="preload" as="font" type="font/woff2" href="assets/fonts/fraunces.woff2" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="assets/fonts/inter-tight.woff2" crossorigin>{preload}
<style>{inline_css()}</style>
<script>document.documentElement.classList.add('js')</script>
<script type="application/ld+json">{ld_json}</script>
</head>
<body>
{header(path)}
<main id="contenu">
{body.strip()}
{contact_section() if meta.get("footer_cta", True) else ""}
</main>
{footer()}
<nav class="mbar" aria-label="Contact rapide"><a href="{tel_href()}">Appeler</a><a class="btn" href="devis.html">Devis gratuit</a></nav>
<script src="assets/js/site.js" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- fichiers annexes

def text_of(html):
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", unescape(t)).strip()


def write_llms(pages):
    s = SITE
    services = "\n".join(f"- [{x['name']}]({page_url(x['slug'] + '.html')}) : {x['short']}" for x in s["services"])
    villes = "\n".join(f"- [Paysagiste à {v['nom']} ({v['cp']})]({page_url(v['slug'] + '.html')})" for v in s["villes"])
    head = f"""# Yo Multi-Services

> Yo Multi-Services (« YO Multi-Services Paysagiste ») est un paysagiste et prestataire multi-services à domicile dans l'Yonne (89, Bourgogne-Franche-Comté). Il intervient chez les particuliers pour la tonte, le débroussaillage, la taille de haies, l'élagage et l'abattage, le nettoyage de terrasses et d'allées, le vide maison / garage / grange, le montage de meubles et l'évacuation de déchets verts et de ferraille. Devis gratuit.

- Entreprise : {s['dirigeant']}, entrepreneur individuel, SIRET {s['siret']}, code NAF {s['naf']} ({s['naf_label']}), créée le 5 mai 2026
- Téléphone : {s['telephone']} ({tel_intl()})
- E-mail : {s['email']}
- Zone : Yonne (89), notamment {", ".join(s['communes'][:10])}
- Tarifs : sur devis gratuit, selon la surface, les accès et le volume
- Slogan : « L'excellence au service de vos espaces verts »
- Facebook : {s['facebook']}
- Site : {URL}/

## Prestations
{services}

## Secteur d'intervention
- [Toute l'Yonne (89)]({page_url('zone.html')})
{villes}

## Pages utiles
- [Demande de devis gratuit]({page_url('devis.html')})
- [Questions fréquentes]({page_url('faq.html')})
- [Réalisations (photos de chantiers)]({page_url('realisations.html')})
- [À propos]({page_url('apropos.html')})

## Version complète
- [llms-full.txt]({URL}/llms-full.txt) : texte intégral des pages
"""
    (ROOT / "llms.txt").write_text(head, encoding="utf-8")
    full = [head, "\n---\n"]
    for path, meta in pages:
        html = (ROOT / path).read_text(encoding="utf-8")
        main = re.search(r'<main id="contenu">(.*?)</main>', html, re.S).group(1)
        main = re.sub(r'<section class="section contact".*?</section>', "", main, flags=re.S)
        full.append(f"\n## {unescape(meta['title'])}\nURL : {page_url(path)}\n\n{text_of(main)}\n")
    (ROOT / "llms-full.txt").write_text("".join(full), encoding="utf-8")


def main():
    pages = []
    for src in sorted(PAGES.glob("*.html")):
        (ROOT / src.name).write_text(render(src), encoding="utf-8")
        meta, _ = read_page(src)
        if "noindex" not in meta.get("robots", ""):
            pages.append((src.name, meta))
    urls = "\n".join(
        f"  <url><loc>{page_url(p)}</loc><lastmod>{TODAY}</lastmod><priority>{m.get('priority', '0.6')}</priority></url>"
        for p, m in sorted(pages, key=lambda x: (x[0] != "index.html", x[0]))
    )
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )
    bots = "\n".join(f"User-agent: {b}\nAllow: /\n" for b in AI_BOTS)
    (ROOT / "robots.txt").write_text(
        f"# Moteurs de recherche et assistants IA bienvenus\n{bots}\nUser-agent: *\nAllow: /\nDisallow: /maquette/\nDisallow: /_src/\n\nSitemap: {URL}/sitemap.xml\n# Résumé pour les IA : {URL}/llms.txt\n",
        encoding="utf-8",
    )
    write_llms(pages)
    print(f"{len(list(PAGES.glob('*.html')))} pages générées, {len(pages)} dans le sitemap, llms.txt à jour.")


if __name__ == "__main__":
    main()
