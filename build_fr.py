#!/usr/bin/env python3
"""
build_fr.py — regenerate the French /fr/ pages from the English source pages.

Usage:
    python3 build_fr.py

The English pages at the repo root are the single source of truth for layout,
CSS, scripts, and structure. This script copies each English page, swaps in the
French text from the CATALOG below, fixes relative asset paths (../), sets the
French <title>/meta/canonical/og, and flips the EN/FR toggle — then writes the
result to /fr/<page>.

WHEN YOU EDIT THE ENGLISH PAGES:
  • Layout / CSS / script / image changes  -> just re-run this script; they
    propagate to /fr/ automatically (French is derived from the English file).
  • English *text* changes (copy, titles, alts) -> update the matching French
    string in the CATALOG (or ALT map) below, then re-run.
"""
import re, os

# pre-filled enquiry links: the English pages carry these, the French build swaps them
PREFILL = [
    ('href="https://wa.me/96178902628?text=Hello%20Atelier%20Sans%20Titre.%20We%20are%20planning%20an%20event.%0ADate%3A%0APlace%3A%0AGuests%3A"',
     'href="https://wa.me/96178902628?text=Bonjour%20Atelier%20Sans%20Titre.%20Nous%20pr%C3%A9parons%20un%20%C3%A9v%C3%A9nement.%0ADate%20%3A%0ALieu%20%3A%0AInvit%C3%A9s%20%3A"'),
    ('href="mailto:hello@ateliersanstitre.com?subject=Event%20enquiry&amp;body=Hello%20Atelier%20Sans%20Titre.%20We%20are%20planning%20an%20event.%0ADate%3A%0APlace%3A%0AGuests%3A"',
     'href="mailto:hello@ateliersanstitre.com?subject=Demande%20%3A%20%C3%A9v%C3%A9nement&amp;body=Bonjour%20Atelier%20Sans%20Titre.%20Nous%20pr%C3%A9parons%20un%20%C3%A9v%C3%A9nement.%0ADate%20%3A%0ALieu%20%3A%0AInvit%C3%A9s%20%3A"'),
]

ROOT = os.path.dirname(os.path.abspath(__file__))
FRDIR = os.path.join(ROOT, "fr")
os.makedirs(FRDIR, exist_ok=True)
BASE = "https://ateliersanstitre.com"

# ── toggle markup (navigation between / and /fr/) ──
def en_toggle(fr_href):
    return ('    <div class="lang-toggle">\n'
            '      <span class="lang-btn active" aria-current="page">EN</span>\n'
            '      <span class="lang-sep">/</span>\n'
            f'      <a class="lang-btn" href="{fr_href}" hreflang="fr">FR</a>\n'
            '    </div>')

def fr_toggle(en_href):
    return ('    <div class="lang-toggle">\n'
            f'      <a class="lang-btn" href="{en_href}" hreflang="en">EN</a>\n'
            '      <span class="lang-sep">/</span>\n'
            '      <span class="lang-btn active" aria-current="page">FR</span>\n'
            '    </div>')

def fr_paths(s):
    s = s.replace('href="favicon.png"', 'href="../favicon.png"')
    s = s.replace('src="favicon.png"', 'src="../favicon.png"')
    s = s.replace('href="Fonts/', 'href="../Fonts/')
    s = s.replace("url('Fonts/", "url('../Fonts/")
    s = s.replace('src="brand_assets/', 'src="../brand_assets/')
    s = re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + m.group(1).replace('brand_assets/', '../brand_assets/') + '"', s)  # every candidate
    s = s.replace('href="brand_assets/', 'href="../brand_assets/')
    # French accessible names
    s = s.replace('aria-label="Open menu"', 'aria-label="Ouvrir le menu"')
    s = s.replace('aria-label="Main"', 'aria-label="Principale"')
    s = s.replace('aria-label="Featured work"', 'aria-label="Projet à la une"')
    return s

def translate(html, fr_map, literals, group_desc=None):
    for en, fr in literals:
        assert en in html, f"literal not found: {en[:50]!r}"
        html = html.replace(en, fr)
    if group_desc:
        en, fr = group_desc
        assert en in html, "group-desc not found"
        html = html.replace(en, fr)
    for key, fr in fr_map.items():
        pat = r'<(\w+)([^>]*\bdata-i18n="' + re.escape(key) + r'"[^>]*)>(.*?)</\1>'
        html, n = re.subn(pat, lambda m: f'<{m.group(1)}{m.group(2)}>{fr}</{m.group(1)}>', html, flags=re.S)
        if n == 0:
            print(f"  ! translation key absent (skipped): {key}")
    return html

# ── French alt-text for images (same set across pages) ──
ALT = {
 "Concept render, a long dark table with a single line of light":"Rendu de concept, une longue table sombre et une seule ligne de lumière",
 "Concept render, a long table laid outdoors under draped fabric":"Rendu de concept, une longue table dressée dehors sous un drapé",
 "Marc Azzi, founder, architect and scenographer, Atelier Sans Titre, Beirut":"Marc Azzi, fondateur, architecte et scénographe, Atelier Sans Titre, Beyrouth",
 "Red Room, a private dinner at Cheriff Tabet Gallery, Beirut, on Instagram":"Red Room, un dîner privé à la Galerie Cheriff Tabet, Beyrouth, sur Instagram",
 "The long table at Cheriff Tabet Gallery, Beirut, on Instagram":"La longue table à la Galerie Cheriff Tabet, Beyrouth, sur Instagram",
 "Martini glasses on the bar at Cheriff Tabet Gallery, Beirut, on Instagram":"Des verres à martini sur le bar à la Galerie Cheriff Tabet, Beyrouth, sur Instagram",
 "Scenography and event production by Atelier Sans Titre, Beirut":"Scénographie et production événementielle par Atelier Sans Titre, Beyrouth",
 "Fashion show scenography by Atelier Sans Titre, Beirut":"Scénographie de défilé de mode par Atelier Sans Titre, Beyrouth",
 "Runway set design for a fashion show, Beirut":"Décor de podium pour un défilé de mode, Beyrouth",
 "Fashion show staging and lighting by Atelier Sans Titre, Beirut":"Mise en scène et éclairage de défilé par Atelier Sans Titre, Beyrouth",
 "Brand experience installation for a product launch, Beirut":"Installation d'expérience de marque pour un lancement de produit, Beyrouth",
 "Immersive brand activation by Atelier Sans Titre, Beirut":"Activation de marque immersive par Atelier Sans Titre, Beyrouth",
 "Brand experience scenography by Atelier Sans Titre, Beirut":"Scénographie d'expérience de marque par Atelier Sans Titre, Beyrouth",
 "Special event production by Atelier Sans Titre, Beirut":"Production d'événement spécial par Atelier Sans Titre, Beyrouth",
 "Gala dinner scenography in Beirut":"Scénographie de dîner de gala à Beyrouth",
 "Cultural event staging by Atelier Sans Titre, Beirut":"Mise en scène d'événement culturel par Atelier Sans Titre, Beyrouth",
 "Gala dinner scenography by Atelier Sans Titre, part of the Azzi Studios ecosystem, Beirut":"Scénographie de dîner de gala par Atelier Sans Titre, membre de l'écosystème Azzi Studios, Beyrouth",
 "Atelier Sans Titre scenography on Instagram, Beirut":"Scénographie Atelier Sans Titre sur Instagram, Beyrouth",
 "Atelier Sans Titre event production on Instagram, Beirut":"Production événementielle Atelier Sans Titre sur Instagram, Beyrouth",
 "Atelier Sans Titre brand experience on Instagram, Beirut":"Expérience de marque Atelier Sans Titre sur Instagram, Beyrouth",
 "Atelier Sans Titre, scenography and event production studio, Beirut":"Atelier Sans Titre, studio de scénographie et de production événementielle, Beyrouth",
 "Atelier Sans Titre studio, LED wall installation, Beirut":"Studio Atelier Sans Titre, installation de mur LED, Beyrouth",
 "Home of Atelier Sans Titre in Beirut, Lebanon":"Siège d'Atelier Sans Titre à Beyrouth, Liban",
 "Atelier Sans Titre studio location, Beirut, Lebanon":"Emplacement du studio Atelier Sans Titre, Beyrouth, Liban",
 "Scenography and event production by Atelier Sans Titre in Beirut, Lebanon":"Scénographie et production événementielle par Atelier Sans Titre à Beyrouth, Liban",
 "Downtown Beirut, a street between stone facades":"Le centre-ville de Beyrouth, une rue entre des façades de pierre",
 "Nejmeh Square, Beirut, the clock tower at midday":"La place de l'Étoile à Beyrouth, la tour de l'horloge à midi",
 "Beirut at night from above, the marina and the coast road":"Beyrouth la nuit vue d'en haut, la marina et la corniche",
 "Concept render, a lit linen vault with guests walking through":"Rendu de concept, une voûte de lin éclairée que des invités traversent",
 "Concept render, a steel plinth against grey plaster in daylight":"Rendu de concept, un socle en acier contre un enduit gris, en lumière du jour",
 "Concept render, a wall of red light with guests in silhouette":"Rendu de concept, un mur de lumière rouge et des invités en silhouette",
 "Concept render, a long dinner table under a draped canopy at dusk":"Rendu de concept, une longue table de dîner sous un voile tendu, au crépuscule",
 "Concept render, an exhibition opening hung with framed pictures":"Rendu de concept, un vernissage aux murs couverts de tableaux encadrés",
 "Concept render, a long candlelit table in a dark hall":"Rendu de concept, une longue table aux chandelles dans une salle sombre",
 "Concept render, a gallery of framed images with a long table":"Rendu de concept, une galerie de tableaux encadrés et une longue table",
 "Concept render, a curved metal wall on a blue floor":"Rendu de concept, un mur de métal courbe sur un sol bleu",
 "Concept render, long tables under light shafts in a stone hall":"Rendu de concept, de longues tables sous des rais de lumière dans une salle de pierre",
 "Concept render, an empty runway lit by a line of light":"Rendu de concept, un podium vide éclairé par une ligne de lumière",
 "Concept render, a wall of red fluted glass catching the light":"Rendu de concept, un mur de verre cannelé rouge qui accroche la lumière",
 "Concept render, a hand drawing a stage plan":"Rendu de concept, une main dessinant un plan de scène",
 "Concept render, a dark salon with a vertical slit of warm light":"Rendu de concept, un salon sombre fendu d'une ligne verticale de lumière chaude",
 "Concept render, a corridor washed in red light":"Rendu de concept, un couloir baigné de lumière rouge",
 "A private dinner at Cheriff Tabet Gallery, Beirut, under red light: one long table laid with candles and flowers":"Un dîner privé à la Galerie Cheriff Tabet, Beyrouth, sous lumière rouge : une longue table dressée avec bougies et fleurs",
 "The long table down Cheriff Tabet Gallery, Beirut, candles and flowers under red light":"La longue table le long de la Galerie Cheriff Tabet, Beyrouth, bougies et fleurs sous lumière rouge",
 "Martini glasses lined up on the bar at Cheriff Tabet Gallery, Beirut, under red light, paintings behind":"Des verres à martini alignés sur le bar de la Galerie Cheriff Tabet, Beyrouth, sous lumière rouge, des tableaux derrière",
 "A private dinner hosted by Marc Azzi at Cheriff Tabet Gallery, Beirut, one long table under red light":"Un dîner privé organisé par Marc Azzi à la Galerie Cheriff Tabet, Beyrouth, une longue table sous lumière rouge",
}

NAV = {'skip':'Aller au contenu','nav-private':'Privé','nav-brands':'Marques','nav-concepts':'Projets','nav-weddings':'Mariages','nav-redroom':'Red Room','nav-about':'À propos','nav-faq':'FAQ','nav-contact':'Contact'}
TAGS = {'tag-fashion':'Mode','tag-jewellery':'Joaillerie','tag-beauty':'Beauté','tag-spirits':'Spiritueux','tag-automotive':'Automobile','tag-culture':'Culture & Arts'}
FOOT = {'footer-tagline':'Nous concevons les lieux qui rassemblent','footer-location':'Beyrouth, Liban','copyright':'© 2026 Atelier Sans Titre. Tous droits réservés.','ecosystem':"Fait partie de l'écosystème créatif Azzi Studios.",'legal-privacy':'Confidentialité','legal-notice':'Mentions légales'}

PROJ = {
 'proj-e1-t':'The Vernissage','proj-e1-d':'Concept · Marques',
 'proj-e2-t':'The Long Table','proj-e2-d':'Concept · Privé',
 'proj-e3-t':'After Dark','proj-e3-d':'Concept · Marques',
 'proj-b1-t':'The Couture Salon','proj-b1-d':'Concept · Marques',
 'proj-b2-t':'Hall of Images','proj-b2-d':'Concept · Marques',
 'proj-b3-t':'Silhouettes','proj-b3-d':'Concept · Marques',
    'proj-dr-t':'Red Room','proj-dr-d':'Réalisé 2026 · Privé',
    'proj-s1-t':'The Vault','proj-s1-d':'Concept · Marques','proj-s2-t':'The Plinth','proj-s2-d':'Concept · Marques',
 'proj-f1-t':'Three Rooms','proj-f1-d':'Concept · Marques',
 'proj-f2-t':'Three Rooms','proj-f2-d':'Concept · Marques',
 'proj-f3-t':'Three Rooms','proj-f3-d':'Concept · Marques',
}

# ── CATALOG: per-page French text + URLs ──
PAGES = {
'index.html': dict(
    en_url=f"{BASE}/", fr_url=f"{BASE}/fr/", en_canon=f"{BASE}/", fr_canon=f"{BASE}/fr/",
    en_title="Atelier Sans Titre · Event Scenography, Beirut",
    fr_title="Atelier Sans Titre · Scénographie événementielle, Beyrouth",
    en_desc="Event scenography studio in Beirut. Weddings and private events, brand and corporate events, fashion shows. We design where people gather.",
    fr_desc="Studio de scénographie événementielle à Beyrouth. Mariages, événements privés, événements de marque, défilés. Nous concevons les lieux qui rassemblent.",
    en_toggle_href="fr/index.html", fr_toggle_href="../index.html", json_en=None, json_fr=None,
    fr_map={**NAV, **TAGS, **FOOT, **PROJ,
        'tagline':'<strong>Nous concevons les lieux<span class="d-br"><br></span> qui rassemblent.</strong>',
        'tagline-sub':'Scénographie événementielle pour mariages, célébrations privées, marques et défilés. Depuis Beyrouth.',
        'tagline-cta':'Parlez-nous de votre événement →',
        'side-private-label':'Privé','side-private-line':'Pour ceux que vous aimez. Mariages, fiançailles et dîners privés.',
        'side-brands-label':'Marques','side-brands-line':"Pour ceux que vous voulez impressionner. Défilés, lancements et événements d'entreprise.",
        'work-label':'Concepts',
        'work-desc':'Études des lieux que nous concevons.',
        'location-sub':'Notre base. Notre perspective.',
        'location-heading':'Beyrouth<br><span class="arrow">→ Liban</span>',
        'location-body':"Atelier Sans Titre est un studio de scénographie événementielle fondé à Beyrouth en 2026 par Marc Azzi, architecte et scénographe. Nous concevons des <a href=\"weddings.html\">mariages</a>, des <a href=\"private.html\">événements privés</a>, des <a href=\"brand-experiences.html\">événements de marque et d'entreprise</a> et des <a href=\"fashion-shows.html\">défilés</a> partout au Liban, et dans la région quand un projet le demande.",
        'insta-label':'Suivez-nous sur Instagram',
        'cta-title':'Parlez-nous de votre événement.',
        'cta-body':'Réservations ouvertes pour 2027. Une date, un lieu, le nombre d\'invités. Nous répondrons par un espace.',
        'cta-link':'Écrivez-nous'},
    literals=[],
    group_desc=None,
),
'work.html': dict(
    en_url=f"{BASE}/work.html", fr_url=f"{BASE}/fr/work.html", en_canon=f"{BASE}/work.html", fr_canon=f"{BASE}/fr/work.html",
    en_title="Work · Red Room and Concept Studies · Atelier Sans Titre",
    fr_title="Projets · Red Room et études de concept · Atelier Sans Titre",
    en_desc="Red Room, a private dinner built in Beirut in 2026, and concept studies by Atelier Sans Titre for private events, brand events and fashion shows.",
    fr_desc="Red Room, un dîner privé réalisé à Beyrouth en 2026, et des études de concepts pour des événements privés, des événements de marque et des défilés.",
    en_toggle_href="fr/work.html", fr_toggle_href="../work.html",
    fr_map={**NAV, **TAGS, **FOOT, **PROJ,
        'work-h1':'<strong>Projets</strong>',
        'cta-title':'Parlez-nous de votre événement.',
        'cta-body':'Réservations ouvertes pour 2027. Une date, un lieu, le nombre d\'invités. Nous répondrons par un espace.',
        'cta-link':'Écrivez-nous',
        'work-standfirst':'Le premier dîner que nous avons réalisé, et des études des lieux que nous concevons.',
        'disc-built-label':'Réalisé',
          'disc-concepts-label':'Concepts',
          'disc-private-label':'Privé',
        'disc-brands-label':'Marques'},
    literals=[], group_desc=None,
    json_en='{"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "name": "Work · Red Room and Concept Studies · Atelier Sans Titre", "url": "https://ateliersanstitre.com/work.html", "inLanguage": "en", "isPartOf": {"@type": "WebSite", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://ateliersanstitre.com/"}, {"@type": "ListItem", "position": 2, "name": "Work", "item": "https://ateliersanstitre.com/work.html"}]}, {"@type": ["Organization", "LocalBusiness"], "@id": "https://ateliersanstitre.com/#org", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com", "logo": "https://ateliersanstitre.com/brand_assets/logo.png", "telephone": "+96178902628", "email": "hello@ateliersanstitre.com", "address": {"@type": "PostalAddress", "addressLocality": "Beirut", "addressCountry": "LB"}}, {"@type": "WebSite", "@id": "https://ateliersanstitre.com/#website", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}]}',
    json_fr='{"@context": "https://schema.org", "@graph": [{"@type": "CollectionPage", "name": "Projets · Red Room et études de concept · Atelier Sans Titre", "url": "https://ateliersanstitre.com/fr/work.html", "inLanguage": "fr", "isPartOf": {"@type": "WebSite", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": "https://ateliersanstitre.com/fr/"}, {"@type": "ListItem", "position": 2, "name": "Projets", "item": "https://ateliersanstitre.com/fr/work.html"}]}, {"@type": ["Organization", "LocalBusiness"], "@id": "https://ateliersanstitre.com/#org", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com", "logo": "https://ateliersanstitre.com/brand_assets/logo.png", "telephone": "+96178902628", "email": "hello@ateliersanstitre.com", "address": {"@type": "PostalAddress", "addressLocality": "Beirut", "addressCountry": "LB"}}, {"@type": "WebSite", "@id": "https://ateliersanstitre.com/#website", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}]}',
),
'about.html': dict(
    en_url=f"{BASE}/about.html", fr_url=f"{BASE}/fr/about.html", en_canon=f"{BASE}/about.html", fr_canon=f"{BASE}/fr/about.html",
    en_title="Scenography Studio in Beirut · About · Atelier Sans Titre",
    fr_title="Studio de scénographie, Beyrouth · Atelier Sans Titre",
    en_desc="Event scenography studio in Beirut, founded by Marc Azzi, architect. Weddings, private events, brand and corporate events, fashion shows.",
    fr_desc="Studio de scénographie événementielle à Beyrouth, fondé par Marc Azzi, architecte. Mariages, événements privés, événements de marque, défilés.",
    en_desc2="Event scenography studio in Beirut, founded by Marc Azzi, architect. Weddings, private events, brand and corporate events, fashion shows.",
    fr_desc2="Studio de scénographie événementielle à Beyrouth, fondé par Marc Azzi, architecte. Mariages, événements privés, événements de marque, défilés.",
    en_toggle_href="fr/about.html", fr_toggle_href="../about.html",
    fr_map={**NAV, **FOOT,
        'about-h1':'Un studio de <strong>scénographie événementielle</strong><span class="m-br"><br></span> à <strong>Beyrouth</strong>.',
        "studio-sectors":"Pour les marques, le travail touche la mode, la joaillerie, la beauté, les spiritueux, l'automobile, l'art et la culture.",
        "howwework-label":"Notre méthode",
        "howwework-body":"<strong>Concept.</strong> Nous lisons le brief et parcourons le lieu à l'heure où vous l'utiliserez, et répondons par une idée d'espace.<br><strong>Conception.</strong> L'idée est dessinée, maquettée et chiffrée jusqu'à ce qu'elle tienne.<br><strong>Réalisation.</strong> Nous la produisons sur place : fabrication, lumière, technique, et la conduite finale.",
        "howwework-cta":"Voir les concepts",
        "cta-title":"Parlez-nous de votre événement.",
        "cta-body":"Réservations ouvertes pour 2027. Une date, un lieu, le nombre d'invités. Nous répondrons par un espace.",
        "cta-link":"Écrivez-nous",
        "credits":"Photographies © leurs auteurs respectifs.<br>Images de projets publiées avec l'accord des clients.",
        'page-title':'À propos',
        'page-desc':"Studio de scénographie événementielle à Beyrouth, fondé par Marc Azzi, architecte. Mariages, événements privés, événements de marque, défilés.",
        'studio-label':'Le Studio',
        'studio-p1':"Atelier Sans Titre est un studio de scénographie événementielle à Beyrouth, fondé en 2026 par Marc Azzi, architecte et scénographe.",
          'studio-p1b':"Nous concevons des <a href=\"weddings.html\">mariages</a> et des <a href=\"private.html\">événements privés</a>, des <a href=\"brand-experiences.html\">événements de marque et d'entreprise</a>, et des <a href=\"fashion-shows.html\">défilés</a> : la pièce, la lumière, la façon dont on y entre. Puis nous les organisons, les construisons et dirigeons l'événement.",
        'studio-p2':'Le studio reste indépendant, à dessein. Vous travaillez avec la personne qui a dessiné la pièce, de la première visite du lieu au dernier invité.',
        'fashion-sec-label':'Marques',
        'fashion-sec-desc':"Mode, événements de marque et d'entreprise.",
        'brand-sec-label':'Privé',
        'brand-sec-desc':'Mariages et événements privés.'},
    literals=[('<span class="sec-desc" style="text-align:left;">Atelier Sans Titre is part of<span class="m-br"><br></span> <strong style="font-weight:700;">Azzi Studios</strong> creative ecosystem.</span>',
               '<span class="sec-desc" style="text-align:left;">Atelier Sans Titre fait partie de l\'écosystème créatif <strong style="font-weight:700;">Azzi Studios</strong>.</span>')],
    group_desc=None,
    json_en='{"@context": "https://schema.org", "@graph": [{"@type": "AboutPage", "name": "Scenography Studio in Beirut · About · Atelier Sans Titre", "url": "https://ateliersanstitre.com/about.html", "isPartOf": {"@type": "WebSite", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}, "about": {"@id": "https://ateliersanstitre.com/#org"}, "mainEntity": {"@id": "https://ateliersanstitre.com/#marc"}}, {"@type": "Person", "@id": "https://ateliersanstitre.com/#marc", "name": "Marc Azzi", "jobTitle": "Founder, architect and scenographer", "worksFor": {"@id": "https://ateliersanstitre.com/#org"}, "url": "https://ateliersanstitre.com/about.html", "image": "https://ateliersanstitre.com/brand_assets/about-hero.jpg"}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://ateliersanstitre.com/"}, {"@type": "ListItem", "position": 2, "name": "About", "item": "https://ateliersanstitre.com/about.html"}]}, {"@type": ["Organization", "LocalBusiness"], "@id": "https://ateliersanstitre.com/#org", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com", "logo": "https://ateliersanstitre.com/brand_assets/logo.png", "telephone": "+96178902628", "email": "hello@ateliersanstitre.com", "address": {"@type": "PostalAddress", "addressLocality": "Beirut", "addressCountry": "LB"}}, {"@type": "WebSite", "@id": "https://ateliersanstitre.com/#website", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}]}',
    json_fr='{"@context": "https://schema.org", "@graph": [{"@type": "AboutPage", "name": "Studio de scénographie à Beyrouth · À propos · Atelier Sans Titre", "url": "https://ateliersanstitre.com/fr/about.html", "inLanguage": "fr", "isPartOf": {"@type": "WebSite", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}, "about": {"@id": "https://ateliersanstitre.com/#org"}, "mainEntity": {"@id": "https://ateliersanstitre.com/#marc"}}, {"@type": "Person", "@id": "https://ateliersanstitre.com/#marc", "name": "Marc Azzi", "jobTitle": "Fondateur, architecte et scénographe", "worksFor": {"@id": "https://ateliersanstitre.com/#org"}, "url": "https://ateliersanstitre.com/fr/about.html", "image": "https://ateliersanstitre.com/brand_assets/about-hero.jpg"}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": "https://ateliersanstitre.com/fr/"}, {"@type": "ListItem", "position": 2, "name": "À propos", "item": "https://ateliersanstitre.com/fr/about.html"}]}, {"@type": ["Organization", "LocalBusiness"], "@id": "https://ateliersanstitre.com/#org", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com", "logo": "https://ateliersanstitre.com/brand_assets/logo.png", "telephone": "+96178902628", "email": "hello@ateliersanstitre.com", "address": {"@type": "PostalAddress", "addressLocality": "Beirut", "addressCountry": "LB"}}, {"@type": "WebSite", "@id": "https://ateliersanstitre.com/#website", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}]}',
),
'contact.html': dict(
    en_url=f"{BASE}/contact.html", fr_url=f"{BASE}/fr/contact.html", en_canon=f"{BASE}/contact.html", fr_canon=f"{BASE}/fr/contact.html",
    en_title="Contact · Atelier Sans Titre, Beirut",
    fr_title="Contact · Atelier Sans Titre, Beyrouth",
    en_desc="Write to Atelier Sans Titre: weddings, private events, brand events and fashion shows. Email, WhatsApp or phone, from Beirut.",
    fr_desc="Écrivez à Atelier Sans Titre : mariages, événements privés, événements de marque et défilés. E-mail, WhatsApp ou téléphone, depuis Beyrouth.",
    en_toggle_href="fr/contact.html", fr_toggle_href="../contact.html",
    fr_map={**NAV, **FOOT,
        'enq-date':'Date','enq-place':'Lieu','enq-guests':'Invités','enq-budget':'Budget global','enq-b0':'Choisir','enq-b1':'Moins de 25 000 $','enq-b2':'De 25 000 à 75 000 $','enq-b3':'75 000 $ et plus','enq-name':'Nom','enq-email':'Email','enq-send':'Envoyer','enq-wa':'Envoyer sur WhatsApp',
        'contact-lead':"Parlez-nous de votre événement. Une date, un lieu, le nombre d'invités. Nous répondrons par un espace.",
        'location-h1':'Écrivez-nous.',
        "contact-kicker":"Contact",
        "contact-h1":"Scénographie et production d'événements, Beyrouth",
        'contact-city-label':'Adresse',
        'contact-beirut-body':'Atelier Sans Titre<br>Beyrouth, Liban',
        'contact-services':'<a href="private.html">Privé</a><br><a href="brands.html">Marques</a>'},
    literals=[('title="Atelier Sans Titre, Beirut, Lebanon"', 'title="Atelier Sans Titre, Beyrouth, Liban"')],
    group_desc=None,
    json_en='{"@context": "https://schema.org", "@graph": [{"@type": "ContactPage", "name": "Contact · Atelier Sans Titre, Beirut", "url": "https://ateliersanstitre.com/contact.html", "isPartOf": {"@type": "WebSite", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}, "about": {"@id": "https://ateliersanstitre.com/#org"}}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://ateliersanstitre.com/"}, {"@type": "ListItem", "position": 2, "name": "Contact", "item": "https://ateliersanstitre.com/contact.html"}]}, {"@type": ["Organization", "LocalBusiness"], "@id": "https://ateliersanstitre.com/#org", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com", "logo": "https://ateliersanstitre.com/brand_assets/logo.png", "telephone": "+96178902628", "email": "hello@ateliersanstitre.com", "address": {"@type": "PostalAddress", "addressLocality": "Beirut", "addressCountry": "LB"}}, {"@type": "WebSite", "@id": "https://ateliersanstitre.com/#website", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}]}',
    json_fr='{"@context": "https://schema.org", "@graph": [{"@type": "ContactPage", "name": "Contact · Atelier Sans Titre, Beyrouth", "url": "https://ateliersanstitre.com/fr/contact.html", "inLanguage": "fr", "isPartOf": {"@type": "WebSite", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}, "about": {"@id": "https://ateliersanstitre.com/#org"}}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": "https://ateliersanstitre.com/fr/"}, {"@type": "ListItem", "position": 2, "name": "Contact", "item": "https://ateliersanstitre.com/fr/contact.html"}]}, {"@type": ["Organization", "LocalBusiness"], "@id": "https://ateliersanstitre.com/#org", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com", "logo": "https://ateliersanstitre.com/brand_assets/logo.png", "telephone": "+96178902628", "email": "hello@ateliersanstitre.com", "address": {"@type": "PostalAddress", "addressLocality": "Beirut", "addressCountry": "LB"}}, {"@type": "WebSite", "@id": "https://ateliersanstitre.com/#website", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}]}',
),
'weddings-in-lebanon.html': dict(
    en_url=f"{BASE}/weddings-in-lebanon.html", fr_url=f"{BASE}/fr/weddings-in-lebanon.html", en_canon=f"{BASE}/weddings-in-lebanon.html", fr_canon=f"{BASE}/fr/weddings-in-lebanon.html",
    en_title='Wedding Venues in Lebanon, by Place · Atelier Sans Titre',
    fr_title='Lieux de mariage au Liban, lieu par lieu · Atelier Sans Titre',
    en_desc='Beirut terraces, stone houses in the Chouf, gardens in Batroun, vineyards in the Bekaa. How we design a wedding for each kind of place in Lebanon.',
    fr_desc='Terrasses à Beyrouth, maisons de pierre dans le Chouf, jardins à Batroun, vignobles dans la Bekaa. Comment nous concevons un mariage pour chaque lieu au Liban.',
    en_toggle_href="fr/weddings-in-lebanon.html", fr_toggle_href="../weddings-in-lebanon.html",
    fr_map={**NAV, **FOOT,
        'vg-kicker':'Privé · Mariages',
        'vg-h1':'<strong>Les mariages au Liban</strong>, lieu par lieu.',
        'vg-intro':'Le lieu où vous vous mariez décide de l\'essentiel du projet. Une maison de pierre dans le Chouf ne demande pas les mêmes tables, la même lumière ni le même horaire qu\'une terrasse au-dessus de Beyrouth. Voici comment nous lisons chaque type de lieu au Liban, et ce que nous concevons pour lui. Atelier Sans Titre conçoit des mariages à Beyrouth : nous concevons, organisons et produisons des <a href="weddings.html">mariages</a> partout au Liban.',
        'vg-link':'Mariages',
        'vg-beirut-h':'Beyrouth : terrasses, galeries, salles de bal',
        'vg-beirut-b':"Beyrouth offre la hauteur et la ville la nuit. Les terrasses et les toits fonctionnent de juin à septembre, après le coucher du soleil, quand la chaleur retombe. Nous concevons d'abord pour la vue : les tables lui font face, et la lumière reste basse pour que la ville reste visible.<br><br>Les galeries et les anciennes maisons de ville conviennent aux dîners plus intimes. Les pièces portent déjà beaucoup, alors nous ajoutons moins et éclairons davantage.<br><br>Une salle de bal est une boîte vide. Là, le projet construit la pièce à partir de rien : l'entrée, un plafond, une échelle pour les tables.",
        'vg-mount-h':'Mont-Liban et Chouf : maisons de pierre et jardins',
        'vg-mount-b':"La montagne reste plus fraîche que la côte en juillet et en août. La pierre tient bien la lumière : nous éclairons les murs et les arbres, et gardons la lumière basse sur les tables.<br><br>L'accès compte ici. Les routes sont étroites et le stationnement rare, alors l'arrivée fait partie du projet : où les invités laissent la voiture, comment ils entrent, ce qu'ils voient en premier.",
        'vg-coast-h':'Batroun et la côte : jardins et mer',
        'vg-coast-b':"Au nord de Beyrouth, la mer est la toile de fond, le vent et l'air salin sont les conditions. Nous lestons tout ce qui tient debout, choisissons des fleurs qui résistent à la chaleur, et réglons la cérémonie sur le coucher du soleil.<br><br>En juillet et en août, les soirées sur la côte sont chaudes et humides. Début juin et septembre sont plus cléments pour les invités, et pour les fleurs.",
        'vg-bekaa-h':'La Bekaa : vignobles et domaines',
        'vg-bekaa-b':'De longues journées, des nuits fraîches, et aucune lumière de ville. Tout ce que vous voyez après la tombée de la nuit, nous l\'apportons : la lumière sur la table, le long des allées, dans les vignes.<br><br>Les invités font un long trajet pour un mariage dans les vignes, alors le transport et l\'horaire font partie du plan. Une longue table entre les rangs convient au lieu. Notre étude de concept <a href="the-long-table.html">The Long Table</a> en montre l\'idée.',
        'vg-home-h':'À la maison : un jardin, la maison de famille, le village',
        'vg-home-b':"Beaucoup de familles se marient encore à la maison. Nous traitons une maison comme un lieu de réception : nous la relevons, la dessinons, et prévoyons ce qu'un hôtel fournirait normalement. L'électricité, l'accès à la cuisine, les toilettes, le stationnement, et un plan couvert si le temps tourne.",
        'vg-abroad-h':"Si vous vivez à l'étranger",
        'vg-abroad-b':"Nous visitons les lieux pour vous, à l'heure où vous les utiliserez, et vous envoyons dessins et photographies. Vous choisissez depuis chez vous. Vous nous rencontrez en personne à votre arrivée.",
        'vg-notsure-h':'Pas encore de lieu',
        'vg-notsure-b':"Donnez-nous la date, le nombre approximatif d'invités, et ce que vous imaginez. Nous vous proposerons des lieux qui conviennent, puis nous les visiterons avec vous.",
        'cta-title':'Parlez-nous de votre événement.',
        'cta-body':"Réservations ouvertes pour 2027. Une date, un lieu, le nombre d'invités. Nous répondrons par un espace.",
        'cta-link':'Écrivez-nous',
    },
    literals=[('href="https://wa.me/96178902628?text=Hello%20Atelier%20Sans%20Titre.%20We%20are%20planning%20a%20wedding.%0ADate%3A%0APlace%3A%0AGuests%3A"', 'href="https://wa.me/96178902628?text=Bonjour%20Atelier%20Sans%20Titre.%20Nous%20pr%C3%A9parons%20un%20mariage.%0ADate%20%3A%0ALieu%20%3A%0AInvit%C3%A9s%20%3A"'), ('href="mailto:hello@ateliersanstitre.com?subject=Wedding%20enquiry&amp;body=Hello%20Atelier%20Sans%20Titre.%20We%20are%20planning%20a%20wedding.%0ADate%3A%0APlace%3A%0AGuests%3A"', 'href="mailto:hello@ateliersanstitre.com?subject=Demande%20%3A%20mariage&amp;body=Bonjour%20Atelier%20Sans%20Titre.%20Nous%20pr%C3%A9parons%20un%20mariage.%0ADate%20%3A%0ALieu%20%3A%0AInvit%C3%A9s%20%3A"')],
    group_desc=None,
    json_en='{"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "@id": "https://ateliersanstitre.com/weddings-in-lebanon.html#page", "name": "Wedding Venues in Lebanon, by Place · Atelier Sans Titre", "url": "https://ateliersanstitre.com/weddings-in-lebanon.html", "inLanguage": "en", "description": "Beirut terraces, stone houses in the Chouf, gardens in Batroun, vineyards in the Bekaa. How we design a wedding for each kind of place in Lebanon.", "isPartOf": {"@id": "https://ateliersanstitre.com/#website"}, "about": {"@id": "https://ateliersanstitre.com/weddings.html#service"}, "publisher": {"@id": "https://ateliersanstitre.com/#org"}, "contentLocation": [{"@type": "Place", "name": "Beirut"}, {"@type": "Place", "name": "Mount Lebanon"}, {"@type": "Place", "name": "Chouf"}, {"@type": "Place", "name": "Batroun"}, {"@type": "Place", "name": "Bekaa"}]}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": "https://ateliersanstitre.com/"}, {"@type": "ListItem", "position": 2, "name": "Private", "item": "https://ateliersanstitre.com/private.html"}, {"@type": "ListItem", "position": 3, "name": "Weddings", "item": "https://ateliersanstitre.com/weddings.html"}, {"@type": "ListItem", "position": 4, "name": "Weddings in Lebanon", "item": "https://ateliersanstitre.com/weddings-in-lebanon.html"}]}, {"@type": ["Organization", "LocalBusiness"], "@id": "https://ateliersanstitre.com/#org", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com", "logo": "https://ateliersanstitre.com/brand_assets/logo.png", "telephone": "+96178902628", "email": "hello@ateliersanstitre.com", "address": {"@type": "PostalAddress", "addressLocality": "Beirut", "addressCountry": "LB"}}, {"@type": "WebSite", "@id": "https://ateliersanstitre.com/#website", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}]}',
    json_fr='{"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "@id": "https://ateliersanstitre.com/fr/weddings-in-lebanon.html#page", "name": "Lieux de mariage au Liban, lieu par lieu · Atelier Sans Titre", "url": "https://ateliersanstitre.com/fr/weddings-in-lebanon.html", "inLanguage": "fr", "description": "Terrasses à Beyrouth, maisons de pierre dans le Chouf, jardins à Batroun, vignobles dans la Bekaa. Comment nous concevons un mariage pour chaque lieu au Liban.", "isPartOf": {"@id": "https://ateliersanstitre.com/#website"}, "about": {"@id": "https://ateliersanstitre.com/weddings.html#service"}, "publisher": {"@id": "https://ateliersanstitre.com/#org"}, "contentLocation": [{"@type": "Place", "name": "Beyrouth"}, {"@type": "Place", "name": "Mont-Liban"}, {"@type": "Place", "name": "Chouf"}, {"@type": "Place", "name": "Batroun"}, {"@type": "Place", "name": "Bekaa"}]}, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": "https://ateliersanstitre.com/fr/"}, {"@type": "ListItem", "position": 2, "name": "Privé", "item": "https://ateliersanstitre.com/fr/private.html"}, {"@type": "ListItem", "position": 3, "name": "Mariages", "item": "https://ateliersanstitre.com/fr/weddings.html"}, {"@type": "ListItem", "position": 4, "name": "Mariages au Liban", "item": "https://ateliersanstitre.com/fr/weddings-in-lebanon.html"}]}, {"@type": ["Organization", "LocalBusiness"], "@id": "https://ateliersanstitre.com/#org", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com", "logo": "https://ateliersanstitre.com/brand_assets/logo.png", "telephone": "+96178902628", "email": "hello@ateliersanstitre.com", "address": {"@type": "PostalAddress", "addressLocality": "Beirut", "addressCountry": "LB"}}, {"@type": "WebSite", "@id": "https://ateliersanstitre.com/#website", "name": "Atelier Sans Titre", "url": "https://ateliersanstitre.com"}]}',
),
}

for fname, cfg in PAGES.items():
    src = os.path.join(ROOT, fname)
    en = open(src, encoding="utf-8").read()
    assert en_toggle(cfg["en_toggle_href"]) in en, (
        f"{fname}: EN nav-toggle not found — has the English page diverged from the expected structure?")
    fr = en
    fr = fr.replace('<html lang="en">', '<html lang="fr">')
    if cfg.get("json_en"):
        assert cfg["json_en"] in fr, f"{fname}: JSON-LD changed in English page — update json_en/json_fr in CATALOG."
        fr = fr.replace(cfg["json_en"], cfg["json_fr"])
    fr = fr.replace(cfg["en_title"], cfg["fr_title"])
    fr = fr.replace(cfg["en_desc"], cfg["fr_desc"])
    if cfg.get("en_desc2"):
        fr = fr.replace(cfg["en_desc2"], cfg["fr_desc2"])
    fr = fr.replace(f'<link rel="canonical" href="{cfg["en_canon"]}">',
                    f'<link rel="canonical" href="{cfg["fr_canon"]}">')
    fr = fr.replace(f'<meta property="og:url" content="{cfg["en_url"]}">',
                    f'<meta property="og:url" content="{cfg["fr_url"]}">')
    fr = fr.replace(en_toggle(cfg["en_toggle_href"]), fr_toggle(cfg["fr_toggle_href"]))
    fr = translate(fr, cfg["fr_map"], cfg["literals"], cfg.get("group_desc"))
    for en_alt, fr_alt in ALT.items():
        fr = fr.replace(en_alt, fr_alt)
    fr = fr.replace('<meta property="og:locale" content="en_US">\n  <meta property="og:locale:alternate" content="fr_FR">', '<meta property="og:locale" content="fr_FR">\n  <meta property="og:locale:alternate" content="en_US">')
    for en_link, fr_link in PREFILL:
        fr = fr.replace(en_link, fr_link)
        assert en_link not in fr
    fr = fr_paths(fr)
    open(os.path.join(FRDIR, fname), "w", encoding="utf-8").write(fr)
    print(f"✓ fr/{fname}")

# ── pages with no catalog entry: their French text stays, the analytics script follows the English page ──
ANALYTICS = re.compile(r"<script>\s*\(function \(\) \{\s*var GA_ID = .*?</script>", re.S)
for fname in sorted(os.listdir(FRDIR)):
    src = os.path.join(ROOT, fname)
    if fname in PAGES or not fname.endswith(".html") or not os.path.exists(src):
        continue
    block = ANALYTICS.search(open(src, encoding="utf-8").read())
    if not block:
        continue
    path = os.path.join(FRDIR, fname)
    fr = open(path, encoding="utf-8").read()
    fr, n = ANALYTICS.subn(lambda m: block.group(0), fr)
    assert n == 1, f"fr/{fname}: analytics script not found"
    open(path, "w", encoding="utf-8").write(fr)
    print(f"✓ fr/{fname} (analytics script)")

print("French pages regenerated. Remember to keep sitemap.xml in sync if you add/remove pages.")
