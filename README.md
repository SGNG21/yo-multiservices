# Yo Multi-Services — site vitrine du paysagiste (Yonne, 89)

Site statique multipage (HTML/CSS/JS, sans framework), optimisé pour le référencement local dans l'Yonne.

## Pages
`index`, `services`, 8 pages de prestation (`tonte`, `taille`, `elagage`, `nettoyage`, `debarras`, `montage`, `entretien`, `dechets`), `realisations`, `zone`, `apropos`, `faq`, `devis`, `mentions` (noindex), `404` (noindex).
Design, photos et textes repris de la maquette V3/V4 de Geo (`maquette/v3/`) et du flyer officiel (`maquette/flyer-officiel.jpg`).
Plus `sitemap.xml` et `robots.txt`.

## Modifier le site
Les fichiers `.html` à la racine sont **générés** : ne pas les modifier à la main.

1. Contenu d'une page : `_src/pages/<page>.html` (titre, description et fil d'Ariane dans le bloc `<!--- ... --->` en tête).
2. Infos communes (domaine, téléphone, email, ville, communes) : `_src/site.json`.
3. En-tête, pied de page, balises SEO, sitemap, robots : `_src/build.py`.
4. Puis : `python3 _src/build.py`

## SEO en place
- Une URL, un `<title>` et une meta description par page, ciblés « Yonne (89) » et communes.
- Données structurées : `HomeAndConstructionBusiness` (zone desservie), `Service` par prestation, `FAQPage`, `BreadcrumbList`.
- Balises canonical, Open Graph, `geo.region FR-89`, sitemap, robots.
- Plus de `noindex` (sauf mentions légales et 404).

## À compléter avant la mise en ligne
- `_src/site.json` : `url` (actuellement yo-multiservices.vercel.app, à remplacer par le domaine définitif), `ville`, `code_postal`.
- `_src/pages/mentions.html` : champs `[À COMPLÉTER]` (SIRET, adresse, hébergeur…).
- Photos : captures Facebook (≈240 px) agrandies x2 et accentuées ; fond de l’accueil (`hero-bg.jpg`) volontairement flouté. À remplacer par les originaux quand disponibles (garder les mêmes noms de fichiers).
- Logo officiel : `maquette/logo-officiel.png` (déclinaisons dans `assets/img/` : logo-header, logo-blanc, favicon, og-image).
- Valider les communes desservies.

La maquette d'origine (fichier unique) est conservée dans `maquette/`.
