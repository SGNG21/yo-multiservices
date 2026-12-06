#!/usr/bin/env python3
"""Génère les pages HTML du site à partir de _src/pages/*.html.

Chaque fichier de _src/pages commence par un bloc de réglages entre
<!--- et --->, au format JSON (titre, description, fil d'Ariane...).
L'en-tête, le pied de page, les balises SEO, sitemap.xml et robots.txt
sont communs et produits ici : on les modifie une seule fois.

Usage : python3 _src/build.py   (depuis la racine du dépôt)
"""
import json
import re
from datetime import date
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / "_src" / "pages"
SITE = json.loads((ROOT / "_src" / "site.json").read_text(encoding="utf-8"))
URL = SITE["url"].rstrip("/")

NAV = [
    ("index.html", "Accueil"),
    ("services.html", "Services"),
    ("realisations.html", "Réalisations"),
    ("zone.html", "Secteur"),
    ("apropos.html", "À propos"),
]


def page_url(path):
    return URL + "/" if path == "index.html" else f"{URL}/{path}"


def abs_url(u):
    return u if u.startswith("http") else f"{URL}/{u}"


def business_ld():
    ld = {
        "@context": "https://schema.org",
        "@type": "HomeAndConstructionBusiness",
        "@id": URL + "/#entreprise",
        "name": SITE["name"],
        "description": SITE["description"],
        "url": URL + "/",
        "image": abs_url(SITE["image"]),
        "logo": URL + "/assets/img/logo-blanc.png",
        "slogan": "L'excellence au service de vos espaces verts",
        "areaServed": [{"@type": "AdministrativeArea", "name": "Yonne (89)"}]
        + [{"@type": "City", "name": c} for c in SITE["communes"]],
        "sameAs": [SITE["facebook"]],
        "knowsLanguage": "fr",
    }
    # Champs remplis seulement quand ils sont renseignés dans site.json
    if SITE.get("telephone"):
        ld["telephone"] = SITE["telephone"]
    if SITE.get("email"):
        ld["email"] = SITE["email"]
    if SITE.get("ville"):
        ld["address"] = {
            "@type": "PostalAddress",
            "addressLocality": SITE["ville"],
            "postalCode": SITE.get("code_postal", ""),
            "addressRegion": "Bourgogne-Franche-Comté",
            "addressCountry": "FR",
        }
    return ld


def breadcrumb_ld(crumbs):
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": page_url(p)}
            for i, (p, n) in enumerate(crumbs)
        ],
    }


SERVICES = [
    ("tonte", "Tonte & débroussaillage"),
    ("taille", "Taille de haies & arbustes"),
    ("elagage", "Élagage & abattage"),
    ("nettoyage", "Nettoyage terrasses & allées"),
    ("debarras", "Vide maison, garage & grange"),
    ("montage", "Montage de meubles"),
    ("entretien", "Entretien des espaces verts"),
    ("dechets", "Évacuation de déchets verts"),
]


def tel_href():
    return "tel:+33" + SITE["telephone"].replace(" ", "")[1:]


def header(path):
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == path else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    return f"""<a class="skip" href="#contenu">Aller au contenu</a>
<header>
<nav class="wrap" aria-label="Navigation principale">
<a class="brand" href="index.html" title="Yo Multi-Services, accueil"><img class="logo" src="assets/img/logo-header.png" alt="Yo Multi-Services, paysagiste" width="140" height="70"></a>
<button class="mobile" onclick="document.querySelector('.links').classList.toggle('open')" aria-label="Ouvrir le menu">☰</button>
<div class="links">
{chr(10).join(links)}
<a class="btn" href="devis.html">Devis gratuit ↗</a>
</div>
</nav>
</header>"""


def quote_form(selected=""):
    opts = "".join(
        f'<option value="{k}"{" selected" if k == selected else ""}>{escape(n)}</option>' for k, n in SERVICES
    )
    return f"""<form class="form" id="quote">
<h3>Demande de devis gratuit</h3>
<label>Nom et prénom<input name="nom" required autocomplete="name"></label>
<label>Téléphone<input name="tel" type="tel" required autocomplete="tel"></label>
<label>Adresse e-mail<input name="email" type="email" autocomplete="email"></label>
<label>Commune (Yonne)<input name="commune" required autocomplete="address-level2"></label>
<label>Prestation<select name="service" required><option value="">Sélectionnez une prestation</option>{opts}<option value="autre">Autre demande</option></select></label>
<label>Votre projet<textarea name="message" required placeholder="Surface, accès, besoins, disponibilités…"></textarea></label>
<button>Préparer ma demande ↗</button>
<small>Ce formulaire ouvre votre messagerie avec la demande prête à envoyer : ajoutez-y vos photos si besoin. Aucune donnée n’est enregistrée sur le site.</small>
</form>"""


def contact_section():
    return f"""<section class="section contact" id="contact">
<div class="wrap split">
<div>
<div class="eyebrow">Parlons de votre projet</div>
<h2>Un projet dans l’Yonne ?<br>Contactez-moi.</h2>
<p>Expliquez votre besoin et votre commune, et recevez un devis gratuit et personnalisé.</p>
<h3><a href="{tel_href()}">{SITE["telephone"]}</a></h3>
<a href="mailto:{SITE["email"]}">{SITE["email"]}</a>
</div>
{quote_form()}
</div>
</section>"""


def footer():
    communes = ", ".join(SITE["communes"][:8])
    return f"""<footer class="footer">
<div class="wrap">
<div><b>YO MULTI-SERVICES</b><br>Paysagiste & multi-services dans l’Yonne (89)<br><i>L’excellence au service de vos espaces verts</i><small>{communes}… <a href="zone.html"><u>Secteur d’intervention</u></a></small></div>
<div><a href="{tel_href()}">{SITE["telephone"]}</a><br><a href="mailto:{SITE["email"]}">{SITE["email"]}</a></div>
<div><a href="services.html">Prestations</a> · <a href="realisations.html">Réalisations</a><br><a href="faq.html">FAQ</a> · <a href="mentions.html">Mentions légales</a> · <a href="{SITE["facebook"]}" rel="noopener" target="_blank">Facebook ↗</a></div>
</div>
<div class="wrap"><small>© {date.today().year} Yo Multi-Services · Yonne (89)</small></div>
</footer>"""


def render(src):
    raw = src.read_text(encoding="utf-8")
    m = re.match(r"<!---(.*?)--->\s*", raw, re.S)
    meta = json.loads(m.group(1))
    body = raw[m.end():]
    path = src.name
    canonical = page_url(path)
    crumbs = [("index.html", "Accueil")] + [tuple(c) for c in meta.get("crumbs", [])]
    ld = [business_ld()] + meta.get("jsonld", [])
    body = body.replace("{{form}}", quote_form(meta.get("service", "")))
    if len(crumbs) > 1:
        ld.append(breadcrumb_ld(crumbs))
        trail = "".join(
            f'<li><a href="{p}">{escape(n)}</a></li>' if i < len(crumbs) - 1
            else f'<li aria-current="page">{escape(n)}</li>'
            for i, (p, n) in enumerate(crumbs)
        )
        body = body.replace("{{crumbs}}", f'<nav class="crumbs" aria-label="Fil d’Ariane"><ol>{trail}</ol></nav>')
    image = abs_url(meta.get("image", SITE["image"]))
    robots = meta.get("robots", "index,follow,max-image-preview:large")
    scripts = "".join(f'\n<script src="{s}" defer></script>' for s in meta.get("scripts", []))
    ld_json = json.dumps(ld if len(ld) > 1 else ld[0], ensure_ascii=False, indent=1)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(meta["title"])}</title>
<meta name="description" content="{escape(meta["description"])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
<meta name="geo.region" content="FR-89">
<meta name="geo.placename" content="Yonne">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Yo Multi Services">
<meta property="og:title" content="{escape(meta["title"])}">
<meta property="og:description" content="{escape(meta["description"])}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{image}">
<meta property="og:image:alt" content="Logo Yo Multi-Services, paysagiste dans l’Yonne">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#163b2e">
<link rel="icon" href="assets/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="assets/img/apple-touch-icon.png">
<link rel="stylesheet" href="assets/css/style.css">
<script type="application/ld+json">
{ld_json}
</script>{scripts}
</head>
<body>
{header(path)}
<main id="contenu">
{body.strip()}
{contact_section() if meta.get("footer_cta", True) else ""}
</main>
{footer()}
<script src="assets/js/site.js" defer></script>
</body>
</html>
"""


def main():
    built = []
    for src in sorted(PAGES.glob("*.html")):
        (ROOT / src.name).write_text(render(src), encoding="utf-8")
        meta = json.loads(re.match(r"<!---(.*?)--->", src.read_text(encoding="utf-8"), re.S).group(1))
        if "noindex" not in meta.get("robots", ""):
            built.append((src.name, meta.get("priority", "0.6")))
    today = date.today().isoformat()
    urls = "\n".join(
        f"  <url><loc>{page_url(p)}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>"
        for p, pr in sorted(built, key=lambda x: (x[0] != "index.html", x[0]))
    )
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /maquette/\nDisallow: /_src/\n\nSitemap: {URL}/sitemap.xml\n",
        encoding="utf-8",
    )
    print(f"{len(list(PAGES.glob('*.html')))} pages générées, {len(built)} dans le sitemap.")


if __name__ == "__main__":
    main()
