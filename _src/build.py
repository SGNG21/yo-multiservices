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
        "logo": URL + "/assets/img/logo.svg",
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


def header(path):
    links = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == path else ""
        links.append(f'<a href="{href}"{cur}>{label}</a>')
    return f"""<a class="skip" href="#contenu">Aller au contenu</a>
<header>
<nav aria-label="Navigation principale">
<a class="logo" href="index.html" aria-label="Yo Multi Services, accueil"><b>YO.</b> MULTI SERVICES<small>ENTRETIEN &amp; AMÉNAGEMENT · YONNE</small></a>
{chr(10).join(links)}
<a class="btn" href="devis.html">Mon devis ↗</a>
</nav>
</header>"""


def footer():
    communes = ", ".join(SITE["communes"][:8])
    contact = []
    if SITE.get("telephone"):
        contact.append(f'<a href="tel:{SITE["telephone"].replace(" ", "")}">{SITE["telephone"]}</a>')
    if SITE.get("email"):
        contact.append(f'<a href="mailto:{SITE["email"]}">{SITE["email"]}</a>')
    return f"""<section class="section dark">
<div class="wrap">
<h2>Un projet dans l’Yonne ?</h2>
<p>Décrivez votre besoin et votre commune : nous revenons vers vous pour en parler.</p>
<a class="btn" href="devis.html">Préparer ma demande de devis ↗</a>
</div>
</section>
<footer>
<div class="wrap grid">
<div>
<h2 class="h3">YO. MULTI SERVICES</h2>
<p>Entretien, petits travaux intérieurs et aménagement extérieur pour les particuliers de l’Yonne (89).</p>
<p class="muted">Secteur : {communes} et alentours. <a href="zone.html">Voir tout le secteur</a></p>
</div>
<div>
<h2 class="h3">Prestations</h2>
<a href="nettoyage.html">Nettoyage &amp; entretien</a>
<a href="interieur.html">Petits travaux intérieurs</a>
<a href="exterieur.html">Aménagement extérieur</a>
<a href="faq.html">Questions fréquentes</a>
</div>
<div>
<h2 class="h3">Contact</h2>
{chr(10).join(contact)}
<a href="devis.html">Demande de devis</a>
<a href="{SITE["facebook"]}" rel="noopener" target="_blank">Page Facebook ↗</a>
<a href="mentions.html">Mentions légales &amp; confidentialité</a>
</div>
</div>
<div class="wrap"><small>© {date.today().year} Yo Multi Services · Yonne (89)</small></div>
</footer>
<a class="btn sticky" href="devis.html">Demander un devis</a>"""


def render(src):
    raw = src.read_text(encoding="utf-8")
    m = re.match(r"<!---(.*?)--->\s*", raw, re.S)
    meta = json.loads(m.group(1))
    body = raw[m.end():]
    path = src.name
    canonical = page_url(path)
    crumbs = [("index.html", "Accueil")] + [tuple(c) for c in meta.get("crumbs", [])]
    ld = [business_ld()] + meta.get("jsonld", [])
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
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#163b2e">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://images.unsplash.com">
<link rel="stylesheet" href="assets/css/style.css">
<script type="application/ld+json">
{ld_json}
</script>{scripts}
</head>
<body>
{header(path)}
<main id="contenu">
{body.strip()}
</main>
{footer() if meta.get("footer_cta", True) else footer().split("</section>", 1)[1].lstrip()}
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
