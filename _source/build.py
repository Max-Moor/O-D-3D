"""Génère le site O&D (design futuriste) avec la même arborescence d'URL que od3d.be.
Usage : python3 build.py [--prod]   (--prod = indexable, sans bandeau maquette)"""
import json, re, sys, shutil, html, pathlib, urllib.parse
ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "dist"
STATIC = ROOT / "static" if (ROOT / "static").exists() else ROOT.parent / "static"
import hashlib as _hl
ASSET_V = _hl.md5(((STATIC / "css/od3d.css").read_bytes() + (STATIC / "js/od3d.js").read_bytes())).hexdigest()[:8]
PROD = "--prod" in sys.argv
BASE = "/" if PROD else "/O-D-3D/"
SITE = "https://www.od3d.be"
E = html.escape

P = json.load(open(ROOT / "content/pages.json", encoding="utf-8"))
P = [p for p in P if p["path"] not in ("donate", "donation-thank-you-page")]
for _p in P:  # libellé FR de la page Eupen (le titre d'origine était en allemand)
    if _p["path"] == "a-propos/impression-3d-eupen": _p["title"] = "Impression 3D à Eupen | O&D Impression 3D"
BY = {p["path"]: p for p in P}
MEDIA = json.load(open(ROOT / "content/media.json", encoding="utf-8"))
IMG = MEDIA["img"]; LOGOS = MEDIA["logos"]
def pic(depth, path, alt, cls="", lazy=True):
    if path not in IMG: return ""
    base, (w, h) = IMG[path]; pre = "../" * depth
    return (f'<picture class="{cls}"><source srcset="{pre}{base}.webp" type="image/webp"><img src="{pre}{base}.png" alt="{E(alt)}" width="{w}" height="{h}"'
            + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + '></picture>')

MACHINES = ["supermaker-sls1518", "supermaker-sls3540-pro", "bambu-lab-h2c", "bambu-lab-x1c", "modix-big-meter", "prusa-core-one",
            "intamsys-funmat-ht", "anycubic-photon-m7-max", "snowx-snowpod", "tooldance-x1-cnc", "xtool-f1", "scanner-3devok-mt"]
def kids(prefix): return [p for p in P if p["path"].startswith(prefix + "/")]
SERVICES = kids("services")
MACH = [BY["machines-materiaux/" + m] for m in MACHINES if "machines-materiaux/" + m in BY]
MATS = [p for p in kids("machines-materiaux") if p not in MACH]
COMP = kids("comparateur-materiaux")
ZONES = kids("a-propos")
REAL = kids("réalisations")
POSTS = [p for p in P if p.get("blog")]
SECTORS = []

def label(p):
    if p.get("label"): return p["label"]
    t = p["title"].split(" | ")[0]
    t = re.sub(r"^(Impression 3D|Filament)\s+", "", t) if p["path"].startswith("machines-materiaux/") else t
    return t.split(" – ")[0].split(" : ")[0].strip()

# ---------------------------------------------------------------- utilitaires
def rel(depth, path):
    pre = "../" * depth
    return (pre or "./") if path in ("", "/") else pre + path.strip("/") + "/"
ICON = {
 "home": '<path d="M3 11l9-7 9 7v9H4z"/><path d="M10 20v-6h4v6"/>',
 "serv": '<rect x="3" y="3" width="7" height="7"/><rect x="14" y="3" width="7" height="7"/><rect x="3" y="14" width="7" height="7"/><rect x="14" y="14" width="7" height="7"/>',
 "mach": '<path d="M4 20h16M6 20V8h12v12M9 8V4h6v4"/><path d="M12 12v4"/>',
 "comp": '<path d="M12 3v18M5 7h14M5 7l-3 7h6zM19 7l-3 7h6z"/>',
 "real": '<path d="M12 2l3 7h7l-5.5 4.5L18 21l-6-4-6 4 1.5-7.5L2 9h7z"/>',
 "about": '<circle cx="12" cy="10" r="3"/><path d="M12 21s-7-6.5-7-11a7 7 0 0114 0c0 4.5-7 11-7 11z"/>',
 "blog": '<path d="M4 4h16v16H4z"/><path d="M8 9h8M8 13h8M8 17h5"/>',
 "mail": '<path d="M3 5h18v14H3z"/><path d="M3 6l9 7 9-7"/>',
}
RAIL = [("services", "Services", ""), ("secteurs", "Secteurs", ""), ("machines-materiaux", "Machines", ""), ("comparateur-materiaux", "Comparatifs", ""),
        ("réalisations", "Réalisations", ""), ("a-propos", "À propos", ""), ("actualites", "Blog", ""), ("contact", "Contact", "")]

def section_of(path):
    first = path.split("/")[0]
    return "actualites" if first == "post" else first

SEO = json.load(open(ROOT / "content/seo.json", encoding="utf-8"))
def head(p, depth, title, desc, extra_ld=()):
    o = SEO.get(p)
    if o:
        title = o[0] or title; desc = o[1] or desc
    url = SITE + "/" + (p.strip("/") + ("/" if p else "")) if False else SITE + ("/" + urllib.parse.quote(p) if p else "/")
    ld = [{"@context": "https://schema.org", "@type": "LocalBusiness", "@id": SITE + "/#od3d", "name": "O&D Impression 3D", "url": SITE + "/",
           "logo": SITE + "/static/img/icon-512.png", "image": SITE + "/static/img/og-image.jpg", "foundingDate": "2021",
           "telephone": "+32 471 68 66 53", "email": "o.d3dindustrie@gmail.com", "hasMap": "https://share.google/9VKVb3GRIVtUuPpTp",
           "description": "Atelier de fabrication à Welkenraedt (Liège) : impression 3D SLS, FDM et SLA, usinage CNC, scan 3D et modélisation. Prototypes, pièces techniques et petites séries.",
           "founder": [{"@type": "Person", "name": "Owen Schimmenti", "jobTitle": "Co-fondateur"}, {"@type": "Person", "name": "Donovan Waucomont", "jobTitle": "Co-fondateur"}],
           "areaServed": [{"@type": "AdministrativeArea", "name": "Province de Liège"}] + [{"@type": "City", "name": c} for c in ("Liège", "Verviers", "Eupen", "Spa", "Huy", "Seraing", "Welkenraedt")] + [{"@type": "Country", "name": "Belgique"}],
           "knowsAbout": ["Impression 3D", "Frittage laser sélectif (SLS)", "Dépôt de fil fondu (FDM)", "Stéréolithographie (SLA)", "Impression 3D métal (SLM)", "Inox 316L", "Usinage CNC", "Scan 3D", "Rétro-conception", "Modélisation 3D", "Gravure laser", "Prototypage rapide", "Production en petite série", "Nylon PA12", "PA11", "TPU", "PEEK", "PEKK", "ULTEM", "ASA", "Aluminium", "Laiton"],
           "address": {"@type": "PostalAddress", "streetAddress": "Rue Trois Bourdons 52E", "postalCode": "4840", "addressLocality": "Welkenraedt", "addressRegion": "Liège", "addressCountry": "BE"}}]
    if p:
        parts = p.split("/"); items = [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"}]
        for i in range(len(parts)):
            sub = "/".join(parts[:i + 1]); pp = BY.get(sub)
            items.append({"@type": "ListItem", "position": i + 2, "name": label(pp) if pp else parts[i], "item": SITE + "/" + urllib.parse.quote(sub)})
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items})
    ld += list(extra_ld)
    pre = "../" * depth
    robots = "index, follow" if PROD else "noindex, nofollow"
    return f'''<!DOCTYPE html>
<html lang="fr" class="no-js" data-theme="light">
<head>
<meta charset="utf-8">
<script>try{{(function(h,a){{a=JSON.parse(localStorage.getItem("odA11y")||"{{}}");for(var k in a)if(a[k])h.classList.add("a11y-"+k+(a[k]>1?a[k]:""))}})(document.documentElement)}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark light">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="O&amp;D Impression 3D">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/static/img/og-image.jpg"><meta property="og:locale" content="fr_BE">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#F1F3F4">
<link rel="icon" href="{pre}static/img/favicon-32.png" sizes="32x32"><link rel="apple-touch-icon" href="{pre}static/img/apple-touch-icon.png">
<link rel="preload" href="{pre}static/fonts/archivo-latin-wdth-normal.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="{pre}static/fonts/ibm-plex-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{pre}static/css/od3d.css?v={ASSET_V}">
{chr(10).join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + '</script>' for x in ld)}
</head>
<body>
<a class="skip" href="#main">Aller au contenu</a>
'''

def chrome(p, depth):
    cur = section_of(p)
    rail = "".join(f'<a href="{rel(depth, h)}"{" aria-current=\"page\"" if cur == h else ""}>{t}</a>' for h, t, i in RAIL)
    def col(t, hub, items):
        lis = "".join(f'<li><a href="{rel(depth, x["path"])}">{E(label(x))}</a></li>' for x in items)
        return f'<div><h2 class="h4"><a href="{rel(depth, hub)}">{t} →</a></h2><ul>{lis}</ul></div>'
    over = f'''<div class="overlay" id="menu"><div class="cols">
{col("Services", "services", SERVICES)}
<div>{col("Machines", "machines-materiaux", MACH)[5:-6]}{col("Comparatifs", "comparateur-materiaux", COMP)[5:-6]}</div>
{col("Matériaux", "machines-materiaux", MATS)}
<div>{col("Secteurs", "secteurs", SECTORS)[5:-6]}{col("Réalisations", "réalisations", REAL)[5:-6]}</div>
<div>{col("À propos & zones", "a-propos", ZONES)[5:-6]}<h2 class="h4"><a href="{rel(depth,"technologies-materiaux-impression-3d")}">Guide matériaux →</a></h2><h2 class="h4"><a href="{rel(depth,"quiz-technologie-impression-3d")}">Quiz technologie →</a></h2><h2 class="h4"><a href="{rel(depth,"devis-instantane")}">Devis instantané →</a></h2></div>
<div><h2 class="h4"><a href="{rel(depth,"actualites")}">Blog →</a></h2><h2 class="h4"><a href="{rel(depth,"faq")}">FAQ →</a></h2><h2 class="h4"><a href="{rel(depth,"commander")}">Commander chez O&amp;D →</a></h2><h2 class="h4"><a href="{rel(depth,"guide-conception-impression-3d")}">Guide de conception →</a></h2><h2 class="h4"><a href="{rel(depth,"envoyer-vos-fichiers-3d")}">Envoyer vos fichiers →</a></h2><h2 class="h4"><a href="{rel(depth,"glossaire-impression-3d")}">Glossaire →</a></h2><h2 class="h4"><a href="{rel(depth,"contact")}">Contact →</a></h2></div>
</div></div>'''
    pre = "../" * depth
    mock = "" if PROD else '<div class="mock">Maquette · non officielle</div>'
    return f'''<header class="top"><a class="brand" href="{rel(depth, "")}" aria-label="Accueil O&amp;D Impression 3D"><img src="{pre}static/img/logo-od.png" alt="O&amp;D" width="56" height="30"><span>Impression 3D</span></a>
<nav class="mainnav" aria-label="Navigation principale">{rail}</nav>
<div class="top-actions"><button class="a11y-btn" type="button" aria-label="Options d'accessibilité" aria-expanded="false" aria-controls="a11y"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><circle cx="12" cy="4.2" r="2.2" fill="currentColor"/><path d="M4 8.2l8 1.6 8-1.6M12 9.8v5.2M12 15l-3.6 6.2M12 15l3.6 6.2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>Accessibilité</span></button><a class="btn btn-p" href="{rel(depth, "devis-instantane")}">Devis instantané <span class="a">→</span></a><button class="menu-btn" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="menu"><i></i><span>Menu</span></button></div></header>
{over}{mock}
<main id="main">
'''

FTOP = {
    "s": ["services/impression-3d-fdm", "services/impression-3d-sls", "services/impression-3d-resine", "services/usinage-cnc", "services/scan-3d"],
    "m": ["machines-materiaux/bambu-lab-x1c", "machines-materiaux/bambu-lab-h2c", "machines-materiaux/prusa-core-one", "machines-materiaux/anycubic-photon-m7-max", "machines-materiaux/supermaker-sls3540-pro"],
    "c": ["comparateur-materiaux/fdm-sls-resine", "comparateur-materiaux/pla-petg", "comparateur-materiaux/abs-asa", "comparateur-materiaux/pa12cf-pa12gf", "comparateur-materiaux/peek-pekk-ultem"],
    "t": ["machines-materiaux/pla", "machines-materiaux/petg", "machines-materiaux/abs", "machines-materiaux/asa", "machines-materiaux/tpu"],
    "z": ["a-propos/impression-3d-ville-liege", "a-propos/impression-3d-belgique", "a-propos/impression-3d-verviers", "a-propos/impression-3d-eupen", "a-propos/impression-3d-aix-la-chapelle"],
}

def footer(depth):
    pre = "../" * depth
    def ul(items): return "".join(f'<li><a href="{rel(depth, x["path"])}">{E(label(x))}</a></li>' for x in items)
    def fcol(t, items, top=(), n=5, hub=None):
        # titre cliquable vers la page de la catégorie, n liens courants visibles, le reste masqué derrière un petit « + »
        first = [x for k in top for x in items if x["path"] == k] or list(items[:n])
        rest = [x for x in items if x not in first]
        head = f'<a href="{rel(depth, hub)}">{t}</a>' if hub else t
        more = (f'<ul class="flist-more" hidden>{ul(rest)}</ul><button type="button" class="fplus" aria-expanded="false" '
                f'aria-label="Afficher toutes les pages" title="Afficher toutes les pages">+</button>') if rest else ""
        return f'<details class="fcol" open><summary><h2 class="h4">{head}</h2></summary>{"<ul>" + ul(first) + "</ul>" if first else ""}{more}</details>'
    return f'''</main>
<footer class="foot"><div class="wrap">
<div class="big"><div><img src="{pre}static/img/logo-od-large.png" alt="O&amp;D Impression 3D" width="180" height="97" loading="lazy"><p style="margin-top:1rem">Fabrication additive et usinage pour l'industrie. Rue Trois Bourdons 52E, 4840 Welkenraedt, Belgique. Depuis 2021.</p>
<ul class="fcontact"><li><a href="tel:+32471686653">0471 68 66 53</a></li><li><a href="mailto:o.d3dindustrie@gmail.com">o.d3dindustrie@gmail.com</a></li><li>Visites uniquement sur rendez-vous</li></ul>
<p><a class="btn btn-g fbtn" href="{rel(depth, "contact")}">Nous contacter <span class="a">→</span></a></p></div>
<div class="map"><div>{fcol("Services", SERVICES, FTOP["s"], hub="services")}{fcol("Secteurs", SECTORS, hub="secteurs")}</div><div>{fcol("Machines", MACH, FTOP["m"], hub="machines-materiaux")}{fcol("Comparatifs", COMP, FTOP["c"], hub="comparateur-materiaux")}</div>
<div>{fcol("Matériaux", MATS, FTOP["t"], hub="technologies-materiaux-impression-3d")}</div><div>{fcol("Réalisations", REAL, n=0, hub="réalisations")}{fcol("Zones desservies", ZONES, FTOP["z"], hub="a-propos/impression-3d-belgique")}</div></div></div>
<div class="base"><span>© <span data-year>2026</span> O&amp;D Impression 3D</span><span><a href="{rel(depth,"mentions-légales")}">Mentions légales</a> · <a href="{rel(depth,"politique-de-confidentialité")}">Confidentialité</a> · <a href="{rel(depth,"politique-de-cookies")}">Cookies</a> · <a href="{rel(depth,"faq")}">FAQ</a></span></div>
</div></footer>
<div class="dock"><a class="btn btn-p" href="{rel(depth, "devis-instantane")}">Devis instantané <span class="a">→</span></a></div>
<script src="{pre}static/js/od3d.js?v={ASSET_V}" defer></script>
</body></html>
'''

def crumbs(p, depth):
    parts = p.split("/"); out = [f'<a href="{rel(depth, "")}">Accueil</a>']
    for i in range(len(parts)):
        sub = "/".join(parts[:i + 1]); pp = BY.get(sub)
        name = "Blog" if sub == "post" else (label(pp) if pp else parts[i])
        href = rel(depth, "actualites" if sub == "post" else sub)
        out.append(f'<a href="{href}">{E(name)}</a>' if i < len(parts) - 1 else f'<span>{E(name)}</span>')
    return '<nav class="crumbs" aria-label="Fil d\'Ariane">' + " <i>/</i> ".join(out) + "</nav>"

def cta(depth, title="Une pièce à fabriquer ?", text="Envoyez votre fichier 3D ou décrivez votre besoin : devis instantané avec fichier, devis personnalisé sous 24 h."):
    return f'''<section style="padding-top:20px"><div class="wrap"><div class="panel hot cta rv"><div><div class="hud eyebrow">Prochaine étape</div><h2>{title}</h2><p class="lead" style="margin:0">{text}</p></div>
<div class="cta-row" style="flex-direction:column"><a class="btn btn-p" href="{rel(depth,"devis-instantane")}">Devis instantané <span class="a">→</span></a><a class="btn btn-g" href="{rel(depth,"contact")}">Demande personnalisée <span class="a">→</span></a></div></div></div></section>'''

QUIZ_OPTS = [("visual", "Prototype visuel"), ("functional-test", "Prototype fonctionnel"), ("final-series", "Pièces en série"), ("replacement", "Pièce de remplacement")]
def quiz_band(depth, title="Pas sûr que ce soit la bonne matière ?", text="Quelques questions sur votre pièce, et le quiz vous recommande la technologie et la matière les plus adaptées."):
    q = rel(depth, "quiz-technologie-impression-3d")
    opts = "".join(f'<a class="qb-opt" href="{q}?usage={k}">{E(v)}</a>' for k, v in QUIZ_OPTS)
    return (f'<section class="tight qb-sec"><div class="wrap"><div class="qband rv">'
            f'<div class="qb-top"><div><div class="qb-eb">Quiz matière · 2 minutes · gratuit</div><h2>{title}</h2><p>{text}</p></div>'
            f'<a class="btn btn-p qb-go" href="{q}">Lancer le quiz <span class="a">→</span></a></div>'
            f'<div class="qb-row"><span class="qb-k">Ou commencez directement :</span><div class="qb-opts">{opts}</div></div>'
            f'</div></div></section>')

def quiz_btn(depth):
    return f'<a class="btn btn-g" href="{rel(depth, "quiz-technologie-impression-3d")}">Quiz : la bonne matière ? <span class="a">→</span></a>'

# ---------------------------------------------------------------- rendu générique
DROP = re.compile(r"^(-+wix-+|Autres articles|Plus de détails|Lire plus|En savoir plus|O&D Impression 3D ·.*|O&D 3D|Contactez-nous|Demander un devis|Lancer mon projet|Voir .*)$", re.I)
CTA_SEC = re.compile(r"(parlons-en|un projet \?|passez à l'action|demandez votre devis|prêt à|contactez-nous)", re.I)
LABEL = re.compile(r"^(Matériaux disponibles|Avantages( & limites)?|Limites|Inconvénients|Points forts|Points faibles|Idéal pour|À éviter|Applications?|Cas d'usage.*|Usages?|Points clés|Atouts?)$", re.I)
NEG = re.compile(r"^(Limites|Inconvénients|Points faibles|À éviter)$", re.I)

def is_item(t): return len(t) < 75 and not t.endswith((".", ":", "?")) or (len(t) < 75 and t.count(" ") < 9)

ORPHAN = re.compile(r"^(Styles nécessaires.*|STYLES NÉCESSAIRES.*|Besoin d.aide pour choisir.*|BESOIN D.AIDE POUR CHOISIR.*|\d{1,2}|0\d|GROUPE\s*\d.*|STEP\s*\d.*|HEADER|FOOTER|SPECS|SELECTOR|HERO|RÉALISATION\s*\d+|/\w+|\d+ — [A-ZÉ0-9 ]+|LIGNE|Structure HTML.*|ESPACE DESTINÉ.*|.*injectés par JS.*|VS|CTA|POPULAR COMBOS|Choisissez vos deux matériaux|Comparaisons populaires|PROS / CONS|cube|gear|bolt|layers|```.*|.*id=\"[a-z0-9]+\".*)$", re.I)
KVTAIL = re.compile(r"^(.{1,40}?) (Matériaux?|Quantité|Client|Format|Secteur|Méthode|Dimensions|Délai|Durée|Technologie|Finition|Pièces)$")
TEXTFIX = [("FDM vs SLS vs Résine", "FDM vs SLS vs SLA"), ("O&D Impression 3D a Baelen", "O&D Impression 3D à Welkenraedt"), ("à Baelen", "à Welkenraedt"), (" a Baelen", " à Welkenraedt"), ("Usinage CNC — Makera Carvera", "Usinage CNC"), ("Notre Makera Carvera permet d'usiner plastiques techniques, bois et matériaux composites avec une précision mécanique inégalée.", "Notre ToolDance X1 usine l'aluminium, le laiton, le cuivre, le bronze, le titane et des plastiques techniques comme le POM et l'Ertalon."), ("Notre Makera Carvera permet", "Notre ToolDance X1 permet"), ("Makera Carvera", "fraiseuse CNC"), ("Carvera", "fraiseuse CNC")]
def _fix(v):
    if isinstance(v, str):
        for a, b in TEXTFIX: v = v.replace(a, b)
    elif isinstance(v, list): v = [_fix(x) for x in v]
    return v
BRAND_TAIL = re.compile(r"(?:\s*(?:[^.!?]*\b(?:O&D|O&amp;D)\b[^.!?]*[.!?]?))+\s*$")
def clean_desc(s):
    """Retire la phrase finale « …O&D Impression 3D à Liège. » répétée sur chaque carte."""
    s = (s or "").strip()
    c = BRAND_TAIL.sub("", s).strip()
    return c if len(c) >= 40 else s
def short(s, n=150):
    s = clean_desc(s)
    if len(s) <= n: return s
    c = s[:n].rsplit(" ", 1)[0].rstrip(" ,;:—-")
    return c + "…"

# listes « à plat » héritées de Wix (services, machines, villes) : transformées en vrais liens
FLATMAP = [
 ("Impression 3D industrielle", "services/impression-3d-industrielle-belgique"), ("Prototypage rapide", "services/prototypage-rapide"),
 ("Petite série", "services/production-petite-serie"), ("Fabrication additive", "services/fabrication-additive"),
 ("Scan 3D", "services/scan-3d"), ("Rétroconception", "services/retroconception-reverse-engineering"),
 ("Grand format (1m³)", "services/impression-3d-grand-format"), ("Grand format 1m³", "services/impression-3d-grand-format"), ("Grand format", "services/impression-3d-grand-format"),
 ("Impression résine", "services/impression-3d-resine"), ("Résine SLA", "services/impression-3d-resine"),
 ("Impression SLS", "services/impression-3d-sls"), ("SLS frittage", "services/impression-3d-sls"),
 ("Modélisation 3D", "services/modelisation-3d"), ("Comparateur matériaux", "comparateur-materiaux"), ("Comparer les matériaux", "comparateur-materiaux"),
 ("Bambu Lab X1C", "machines-materiaux/bambu-lab-x1c"), ("Bambu Lab H2C", "machines-materiaux/bambu-lab-h2c"), ("Prusa Core One", "machines-materiaux/prusa-core-one"),
 ("Modix Big Meter (1m³)", "machines-materiaux/modix-big-meter"), ("SuperMaker SLS 1518", "machines-materiaux/supermaker-sls1518"),
 ("SuperMaker SLS 3540 Pro", "machines-materiaux/supermaker-sls3540-pro"), ("Anycubic Photon M7 Max", "machines-materiaux/anycubic-photon-m7-max"),
 ("INTAMSYS Funmat HT", "machines-materiaux/intamsys-funmat-ht"),
 ("Impression 3D Liège", "a-propos/impression-3d-ville-liege"), ("Impression 3D Liege", "a-propos/impression-3d-ville-liege"),
 ("Impression 3D Verviers", "a-propos/impression-3d-verviers"), ("Impression 3D Belgique", "a-propos/impression-3d-belgique"),
 ("Impression 3D Eupen", "a-propos/impression-3d-eupen"), ("Impression 3D Seraing", "a-propos/impression-3d-seraing"),
 ("Impression 3D Spa", "a-propos/impression-3d-spa"), ("Impression 3D Huy", "a-propos/impression-3d-huy"),
]
FLATLAB = {"Impression 3D Liege": "Impression 3D Liège", "Grand format 1m³": "Grand format (1m³)"}
def flat_links(v):
    s = v.replace("→", " ").strip(); out = []
    while s:
        s = s.lstrip()
        if not s: break
        for lab, href in sorted(FLATMAP, key=lambda x: -len(x[0])):
            if s.startswith(lab):
                out.append((FLATLAB.get(lab, lab), href)); s = s[len(lab):]; break
        else: return None
    return out if len(out) >= 3 else None
ZONEMAP = re.compile(r"^Welkenraedt .*~\d+ min.*Zone de service$")
def normalize(blocks, page_h1=None):
    conv = []
    blocks = [{k: _fix(x) for k, x in b.items()} for b in blocks]
    for b in blocks:
        if b["t"] == "txt" and KVTAIL.match(b["v"]):
            v, k = KVTAIL.match(b["v"]).groups(); conv.append({"t": "kv", "k": k, "v": v})
        else: conv.append(b)
    blocks = [dict(b, v=re.sub(r"^/[a-z]+\s+", "", b["v"])) if isinstance(b.get("v"), str) else b for b in conv]
    # étiquettes en double (« Conception » à côté de « … : CONCEPTION »)
    keep = []
    for i, b in enumerate(blocks):
        if b["t"] == "txt" and len(b["v"]) < 30:
            near = [x.get("v", "") for x in blocks[max(0, i - 3):i + 4] if x is not b and isinstance(x.get("v"), str)]
            if any(b["v"].casefold() != n.casefold() and b["v"].casefold() in n.casefold() and len(n) < 40 for n in near): continue
        keep.append(b)
    blocks = [b for b in keep if not (b["t"] in ("txt", "p", "h2", "h3") and isinstance(b.get("v"), str) and ORPHAN.match(b["v"]))]
    out = []
    for b in blocks:
        v = b.get("v")
        if b["t"] == "link": continue
        if b["t"] in ("txt", "p") and isinstance(v, str):
            if ZONEMAP.match(v): continue
            fl = flat_links(v)
            if fl: out.append({"t": "links", "v": fl}); continue
        if b["t"] == "kv" and b["k"] == b["v"]: continue
        if isinstance(v, str) and DROP.match(v): continue
        if b["t"] in ("txt", "p") and v and v.startswith("© "): continue
        out.append(dict(b))
    return out

def build_model(p):
    blocks = normalize(p["native"] + p["embed"])
    title = None; eyebrow = None; lead = None; stats = []; i = 0
    # hero
    toks = {w.lower() for w in re.findall(r"[\wÀ-ÿ]{3,}", label(p) + " " + p["path"].replace("-", " "))}
    for j, b in enumerate(blocks[:14]):
        if b["t"] == "h1":
            if toks & {w.lower() for w in re.findall(r"[\wÀ-ÿ]{3,}", b["v"])}:
                title = b["v"]; i = j + 1
                if j and blocks[j - 1]["t"] == "txt": eyebrow = blocks[j - 1]["v"]
            break
    if not title:
        title = label(p)
    while i < len(blocks) and blocks[i]["t"] in ("p", "txt") and not lead:
        if len(blocks[i]["v"]) > 60: lead = blocks[i]["v"]
        i += 1
    rest = blocks[i:] if lead or title else blocks
    # stats : kv avant le premier h2
    k = 0
    while k < len(rest) and rest[k]["t"] in ("kv", "txt") and len(stats) < 8:
        if rest[k]["t"] == "kv" and len(rest[k]["k"]) < 22: stats.append((rest[k]["k"], rest[k]["v"]))
        elif rest[k]["t"] == "txt" and k + 1 < len(rest) and rest[k + 1]["t"] in ("h2", "h1"): break
        elif rest[k]["t"] == "txt" and len(rest[k]["v"]) < 25 and stats is not None and k + 1 < len(rest) and rest[k+1]["t"] == "txt" and len(rest[k+1]["v"]) < 25:
            stats.append((rest[k]["v"], rest[k + 1]["v"])); k += 1
        else: break
        k += 1
    rest = rest[k:]
    # sections
    secs = []; cur = {"eyebrow": None, "title": None, "items": []}
    def flush():
        if cur["title"] or cur["items"]: secs.append(dict(cur))
    for j, b in enumerate(rest):
        t = b["t"]
        if t in ("h1", "h2"):
            if b["v"] == title or b["v"] in ("​",): continue
            flush()
            eb = None
            if cur["items"] and cur["items"][-1]["t"] == "txt" and len(cur["items"][-1]["v"]) < 40:
                eb = cur["items"].pop()["v"]
                if secs and secs[-1] is not None and not cur["items"]: pass
            cur = {"eyebrow": eb, "title": b["v"], "items": []}
            if secs and secs[-1]["items"] and secs[-1]["items"][-1]["t"] == "txt" and len(secs[-1]["items"][-1]["v"]) < 40 and not eb:
                cur["eyebrow"] = secs[-1]["items"].pop()["v"]
        else:
            cur["items"].append(b)
    flush()
    return {"title": title, "eyebrow": eyebrow, "lead": lead, "stats": stats, "sections": [s for s in secs if not (s["title"] and CTA_SEC.search(s["title"]))]}

PCT = re.compile(r"^\d{1,3}\s?%$")
def _istxt(x, short=60): return x["t"] == "txt" and len(x["v"]) <= short
def try_bars(items, i):
    n = len(items); j = i; title = None
    def pair(k): return k + 1 < n and _istxt(items[k]) and not PCT.match(items[k]["v"]) and _istxt(items[k + 1]) and PCT.match(items[k + 1]["v"])
    if not pair(j):
        if _istxt(items[j]) and pair(j + 1): title = items[j]["v"]; j += 1
        else: return None, i
    rows = []
    while pair(j): rows.append((items[j]["v"], int(re.sub(r"\D", "", items[j + 1]["v"])))); j += 2
    if len(rows) < 3: return None, i
    summ = ""
    if j < n and items[j]["t"] == "p": summ = f'<p style="margin-top:1rem">{E(items[j]["v"])}</p>'; j += 1
    bars = "".join(f'<div class="bar"><span>{E(a)}</span><i><b style="width:{v}%"></b></i><em>{v}%</em></div>' for a, v in rows)
    return f'<div class="panel rv bars">{f"<h3>{E(title)}</h3>" if title else ""}{bars}{summ}</div>', j

def try_tcards(items, i):
    """txt (nom) + p (description) + txt court (étiquette) répétés -> cartes"""
    n = len(items); cards = []; j = i
    while j + 1 < n and _istxt(items[j], 45) and not PCT.match(items[j]["v"]) and items[j + 1]["t"] == "p" and len(items[j + 1]["v"]) > 40:
        tag = None
        if j + 2 < n and _istxt(items[j + 2], 24) and not (j + 3 < n and items[j + 3]["t"] == "p"): tag = items[j + 2]["v"]; k = j + 3
        elif j + 2 < n and _istxt(items[j + 2], 24) and j + 3 < n and items[j + 3]["t"] == "p" and j + 4 < n and _istxt(items[j + 4], 24): tag = items[j + 2]["v"]; k = j + 3
        else: k = j + 2
        cards.append((items[j]["v"], items[j + 1]["v"], tag)); j = k
    if len(cards) < 2: return None, i
    h = "".join(f'<article class="panel spot card rv">{f'<span class="k">{E(tg)}</span>' if tg else ""}<h3>{E(a)}</h3><p>{E(b)}</p></article>' for a, b, tg in cards)
    return f'<div class="grid {"g3" if len(cards) >= 3 else "g2"}">{h}</div>', j

def render_items(items):
    out = []; i = 0; n = len(items)
    while i < n:
        b = items[i]; t = b["t"]
        if t == "txt":
            group = []
            while i < n:
                h_, j = try_bars(items, i)
                if not h_: break
                group.append(h_); i = j
            if group:
                out.append(f'<div class="grid {"g3" if len(group) >= 3 else "g2" if len(group) == 2 else ""}">' + "".join(group) + "</div>"); continue
            h_, j = try_tcards(items, i)
            if h_: out.append(h_); i = j; continue
        if t in ("h3", "h4") or (t == "txt" and i + 1 < n and items[i + 1]["t"] in ("h3",) and len(b["v"]) < 45):
            cards = []
            while i < n and (items[i]["t"] in ("h3", "h4") or (items[i]["t"] == "txt" and i + 1 < n and items[i + 1]["t"] == "h3" and len(items[i]["v"]) < 45)):
                kick = None
                if items[i]["t"] == "txt": kick = items[i]["v"]; i += 1
                c = {"k": kick, "h": items[i]["v"], "body": [], "chips": [], "list": [], "kv": []}; i += 1
                while i < n and items[i]["t"] in ("p", "txt", "ul", "kv", "links") and not (items[i]["t"] == "txt" and i + 1 < n and items[i + 1]["t"] == "h3" and len(items[i]["v"]) < 45):
                    x = items[i]
                    if x["t"] == "links": c.setdefault("links", []).extend(x["v"])
                    elif x["t"] == "ul": c["list"] += x["v"]
                    elif x["t"] == "kv": c["kv"].append((x["k"], x["v"]))
                    elif x["v"].startswith("✓"): c["chips"] += [s.strip() for s in x["v"].lstrip("✓ ").split("·")]
                    elif x["t"] == "txt" and c["body"] and len(x["v"]) < 70: c["chips"].append(x["v"])
                    else: c["body"].append(x["v"])
                    i += 1
                cards.append(c)
            cls = "g3" if len(cards) >= 3 and len(cards) != 4 else "g2" if len(cards) != 4 else "g4"
            h = []
            for ix, c in enumerate(cards, 1):
                body = "".join(f"<p>{E(x)}</p>" for x in c["body"])
                lst = ('<ul class="list" style="margin-top:.8rem">' + "".join(f"<li>{E(x)}</li>" for x in c["list"]) + "</ul>") if c["list"] else ""
                kv = ('<table class="specs" style="margin-top:.6rem">' + "".join(f"<tr><th>{E(a)}</th><td>{E(b)}</td></tr>" for a, b in c["kv"]) + "</table>") if c["kv"] else ""
                chips = ('<div class="chips">' + "".join((f'<span class="chip tech">{E(x)}</span>' if x.startswith("→") else f'<span class="chip">{E(x)}</span>') for x in c["chips"] if x) + "</div>") if c["chips"] else ""
                lk = ('<div class="chips">' + "".join(f'<a class="chip chip-link" href="~/{u}/">{E(t_)}</a>' for t_, u in c.get("links", [])) + "</div>") if c.get("links") else ""
                h.append(f'<article class="panel spot card rv">{f'<span class="k">{E(c["k"])}</span>' if c["k"] else ""}<h3>{E(c["h"])}</h3>{body}{lst}{kv}{chips}{lk}</article>')
            out.append(f'<div class="grid {cls}">' + "".join(h) + "</div>")
            continue
        if t == "links":
            out.append('<div class="chips rv" style="margin-top:1rem">' + "".join(f'<a class="chip chip-link" href="~/{u}/">{E(t_)}</a>' for t_, u in b["v"]) + "</div>"); i += 1; continue
        if t == "kv":
            rows = []
            while i < n and items[i]["t"] == "kv": rows.append((items[i]["k"], items[i]["v"])); i += 1
            out.append('<div class="panel rv tscroll"><table class="specs">' + "".join(f"<tr><th>{E(a)}</th><td>{E(b)}</td></tr>" for a, b in rows) + "</table></div>")
            continue
        if t == "faq":
            qs = []
            while i < n and items[i]["t"] == "faq": qs.append(items[i]); i += 1
            out.append('<div class="faq rv">' + "".join(f"<details><summary>{E(q['q'])}</summary><p>{E(q['a'])}</p></details>" for q in qs) + "</div>")
            continue
        if t == "table":
            rows = b["v"]; hd = rows[0]; body = [r for r in rows[1:] if any(str(c).strip() for c in r[1:])]
            out.append('<div class="panel rv tscroll"><table class="specs wide"><thead><tr>' + "".join(f"<th>{E(c)}</th>" for c in hd) + "</tr></thead><tbody>" +
                       "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
            i += 1; continue
        if t == "ul":
            out.append('<ul class="list two rv">' + "".join(f"<li>{E(x)}</li>" for x in b["v"]) + "</ul>"); i += 1; continue
        if t in ("txt", "p"):
            run = []
            while i < n and items[i]["t"] in ("txt", "p"):
                if items[i]["t"] == "txt" and i + 1 < n and items[i + 1]["t"] == "h3" and len(items[i]["v"]) < 45 and run: break
                if run and items[i]["t"] == "txt" and (try_tcards(items, i)[0] or try_bars(items, i)[0]): break
                run.append(items[i]["v"]); i += 1
            # découpe en sous-listes étiquetées / listes / paragraphes
            groups = []; buf = []; lab = None
            def push():
                if buf or lab: groups.append((lab, list(buf)))
            for x in run:
                if LABEL.match(x):
                    push(); lab = x; buf = []
                else: buf.append(x)
            push()
            labeled = [g for g in groups if g[0]]
            if labeled:
                cols = []
                for lab_, items_ in groups:
                    if not lab_:
                        out.append("".join(f"<p>{E(x)}</p>" for x in items_)); continue
                    if not items_: continue
                    cls = "list neg" if NEG.match(lab_) else "list"
                    cols.append(f'<div class="panel rv"><div class="hud" style="margin-bottom:1rem">{E(lab_)}</div><ul class="{cls}">' + "".join(f"<li>{E(x)}</li>" for x in items_) + "</ul></div>")
                if cols: out.append(f'<div class="grid {"g2" if len(cols) > 1 else ""}">' + "".join(cols) + "</div>")
                continue
            if len(run) <= 4 and all(len(x) < 40 for x in run) and not any(x.endswith(".") for x in run):
                out.append('<div class="chips rv" style="margin:0">' + "".join(f'<span class="chip">{E(x)}</span>' for x in run) + "</div>"); continue
            longs = [x for x in run if len(x) > 80]
            if longs and len(run) > len(longs):
                html_ = []; k = 0
                while k < len(run):
                    x = run[k]
                    if x.endswith("?") and len(x) < 160 and k + 1 < len(run) and len(run[k + 1]) > 60 and not run[k + 1].endswith("?"):
                        qa = []
                        while k + 1 < len(run) and run[k].endswith("?") and len(run[k + 1]) > 60 and not run[k + 1].endswith("?"):
                            qa.append((run[k], run[k + 1])); k += 2
                        html_.append('<div class="faq">' + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in qa) + "</div>"); continue
                    if len(x) > 80 or (len(x) > 40 and x.endswith((".", "!", "?"))):
                        html_.append(f"<p>{E(x)}</p>"); k += 1; continue
                    seg = []
                    while k < len(run) and not (len(run[k]) > 80 or (len(run[k]) > 40 and run[k].endswith((".", "!", "?")))): seg.append(run[k]); k += 1
                    nxt_long = k < len(run)
                    if len(seg) == 1:
                        if nxt_long: html_.append(f'<div class="stars">{E(seg[0])}</div>' if set(seg[0]) <= set("★☆ ") else f'<h3 style="margin-top:.6rem">{E(seg[0])}</h3>')
                        continue
                    lab = None
                    NAME = re.compile(r"^[A-ZÉÈ][a-zéèëï\-]+ [A-ZÉÈ\-]{2,}$")
                    names = [ix for ix, y in enumerate(seg) if NAME.match(y)]
                    if names:
                        head_ = seg[:names[0]]; team = []
                        for a, ix in enumerate(names):
                            end = names[a + 1] if a + 1 < len(names) else len(seg)
                            team.append((seg[ix], seg[ix + 1:min(end, ix + 2)]))
                        extra = seg[names[-1] + 2:]
                        html_.append("".join(f'<div class="hud" style="margin:.6rem 0">{E(h)}</div>' for h in head_) + '<div class="grid g2" style="margin-bottom:1rem">' +
                                     "".join(f'<div class="panel team">{team_photo(1, nm)}<div><span class="k hud">Fondateur</span><h3>{E(nm)}</h3>' + "".join(f"<p>{E(r)}</p>" for r in roles) + "</div></div>" for nm, roles in team) + "</div>" + "".join(f'<h3 style="margin-top:1.2rem">{E(x)}</h3>' for x in extra))
                        continue
                    if re.search(r"(disponibles|typiques|:)$", seg[0], re.I) or seg[0].endswith(":"): lab = seg.pop(0)
                    elif nxt_long and len(seg) == 2: html_.append(f'<h3 style="margin-top:.6rem">{E(seg[-1])}</h3>'); seg = seg[:-1]
                    if seg: html_.append((f'<div class="hud" style="margin:.4rem 0 .6rem">{E(lab)}</div>' if lab else "") + '<div class="chips" style="margin:0 0 .8rem">' + "".join(f'<span class="chip">{E(y)}</span>' for y in seg) + "</div>")
                out.append('<div class="intro rv">' + "".join(html_) + "</div>"); continue
            short = [x for x in run if is_item(x)]
            if len(run) >= 3 and len(short) == len(run):
                out.append('<ul class="list two rv">' + "".join(f"<li>{E(x)}</li>" for x in run) + "</ul>")
            else:
                out.append('<div class="intro rv">' + "".join(f"<p>{E(x)}</p>" for x in run) + "</div>")
            continue
        i += 1
    return "\n".join(out)

def faq_ld(p):
    qs = [b for b in p["native"] + p["embed"] if b["t"] == "faq"]
    if not qs: return []
    return [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q["q"], "acceptedAnswer": {"@type": "Answer", "text": q["a"]}} for q in qs]}]

def render_sections(m, start=1):
    h = []
    for ix, s in enumerate(m["sections"], start):
        body = render_items(s["items"])
        if not s["title"] and not body.strip(): continue
        head_ = ""
        if s["title"]:
            head_ = (f'<div class="sec-no">{E(s["eyebrow"])}</div>' if s["eyebrow"] else "") + f'<h2 class="rv{" long" if len(s["title"]) > 60 else ""}">{E(s["title"])}</h2>'
        h.append(f'<section><div class="wrap">{head_}<div class="flow">{body}</div></div></section>')
    return "\n".join(h)

def page_hero(p, depth, m, after=""):
    stats = ""
    if m["stats"]:
        stats = '<div class="stats">' + "".join(f'<div class="stat"><b>{E(a)}</b><span>{E(b)}</span></div>' for a, b in m["stats"][:4]) + "</div>"
    eb = f'<div class="hud eyebrow">{E(m["eyebrow"])}</div>' if m["eyebrow"] else ""
    lead = f'<p class="lead">{E(m["lead"])}</p>' if m["lead"] else (f'<p class="lead">{E(p["desc"])}</p>' if p.get("desc") else "")
    img = pic(depth, p["path"], m["title"], "pimg", lazy=False)
    if img:
        return (f'<section class="phero has-img"><div class="wrap">{crumbs(p["path"], depth)}<div class="split"><div>{eb}<h1>{E(m["title"])}</h1>{lead}{stats}{after}</div>'
                f'<div class="pvis">{img}</div></div></div></section>')
    return f'<section class="phero"><div class="wrap">{crumbs(p["path"], depth)}{eb}<h1>{E(m["title"])}</h1>{lead}{stats}{after}</div></section>'

def hub_grid(depth, items, kind):
    cards = []
    for ix, x in enumerate(items, 1):
        d = x.get("desc", "")
        th = pic(depth, x["path"], label(x), "thumb")
        cards.append(f'<a class="panel spot lcard rv{" with-img" if th else ""}" href="{rel(depth, x["path"])}">{th}<span class="k">{kind}</span><h3>{E(label(x))}</h3><p>{E(short(d, 150))}</p><span class="go">Ouvrir la fiche →</span></a>')
    return '<div class="grid g3">' + "".join(cards) + "</div>"

def dedash(h):
    """Remplace les tirets longs ' \u2014 ' par ' : ' (titres courts) ou une virgule (phrases)."""
    def r(m):
        left = m.group(1)
        short = len(left) <= 42 and "," not in left and ":" not in left
        return left + (" : " if short else ", ")
    parts = re.split(r'(<script.*?</script>|<style.*?</style>)', h, flags=re.S)
    return "".join(p if p.startswith(("<script", "<style")) else re.sub(r'([^<>"]*?) \u2014 ', r, p) for p in parts)


_RUN = re.compile(r'(?:<a class="[^"]*\blcard\b[^"]*"[^>]*>(?:(?!</a>).)*?</a>)+', re.S)
def _strip_k(m):
    run = m.group(0); ks = set(re.findall(r'<span class="k">([^<]*)</span>', run))
    return re.sub(r'<span class="k">[^<]*</span>', "", run) if len(ks) == 1 else run
def declutter(h):
    """Retire les petits sur-titres décoratifs : sur-titres de section (avec ligne), « Prochaine étape »,
    et l'étiquette de type des cartes quand toutes les cartes d'une rangée ont la même."""
    h = re.sub(r'<div class="sec-no">(?:(?!</div>).)*</div>', "", h, flags=re.S)
    h = re.sub(r'<div class="hud eyebrow">Prochaine étape</div>', "", h)
    return _RUN.sub(_strip_k, h)

def write(path, html_):
    d = OUT / path if path else OUT
    html_ = declutter(html_)
    if path.startswith("réalisations/"): html_ = html_.replace("<body>", '<body class="pg-real">', 1)
    if not path and "<body>" in html_:
        html_ = html_.replace("<body>", "<body><script>" + (ROOT / "intro_snippet.js").read_text(encoding="utf-8").strip() + "</script>", 1)
    d.mkdir(parents=True, exist_ok=True)
    html_ = html_.replace('href="~/', 'href="' + ("../" * (len(path.split("/")) if path else 0) or "./"))
    if "Nos techniciens vous conseillent</h2>" in html_:
        up = "../" * (len(path.split("/")) if path else 0)
        html_ = re.sub(r"(Nos techniciens vous conseillent</h2>[\s\S]*?</p>)", lambda m: m.group(1) +
                       f'<p style="margin-top:1.4rem;display:flex;gap:.8rem;flex-wrap:wrap"><a class="btn btn-p" href="{up}contact/">Demander conseil <span class="a">→</span></a><a class="btn btn-g" href="{up}comparateur-materiaux/">Comparateur interactif <span class="a">→</span></a></p>', html_, count=1)
    html_ = html_.replace('a-propos/ou/"', 'a-propos/impression-3d-ville-liege/"') if path != "a-propos/ou" else html_
    (d / "index.html").write_text(dedash(html_), encoding="utf-8")

def depth_of(path): return len(path.split("/")) if path else 0

# ---------------------------------------------------------------- pages
HUBS = {"services": (SERVICES, "Service"), "machines-materiaux": (None, None), "comparateur-materiaux": (COMP, "Comparatif"),
        "réalisations": (REAL, "Projet"), "a-propos": (ZONES, "Zone")}

def gen_generic(p):
    d = depth_of(p["path"]); m = build_model(p)
    if p["path"] == "réalisations" and m["stats"]: m["stats"][0] = (str(len(REAL)), m["stats"][0][1])
    hub = ""
    if p["path"] == "machines-materiaux":
        hub = (f'<section><div class="wrap"><div class="sec-no">Parc machines</div><h2 class="rv">Nos machines</h2>{hub_grid(d, MACH, "Machine")}</div></section>'
               f'<section><div class="wrap"><div class="sec-no">Bibliothèque</div><h2 class="rv">Nos matériaux</h2>{hub_grid(d, MATS, "Matériau")}</div></section>')
    elif p["path"] in HUBS:
        items, kind = HUBS[p["path"]]
        hub = f'<section><div class="wrap"><h2 class="rv">{"Nos villes et zones" if p["path"]=="a-propos" else "Toutes les fiches"}</h2>{hub_grid(d, items, kind)}</div></section>'
    # liens vers pages sœurs (maillage interne)
    sib = ""
    parent = p["path"].rsplit("/", 1)[0] if "/" in p["path"] else None
    if parent and parent != "post":
        pool = MACH if p in MACH else MATS if p in MATS else kids(parent)
        others = [x for x in pool if x["path"] != p["path"]][:6]
        if others:
            sib = f'<section style="padding-top:30px"><div class="wrap"><div class="sec-no">À voir aussi</div>{hub_grid(d, others, "Fiche")}</div></section>'
    body = page_hero(p, d, m) + hub + render_sections(m) + (events_section(d) if p["path"] == "a-propos" else "") + sib + (related_posts_block(d, p["path"]) if p["path"].startswith("services/") else "") + (quiz_band(d, "Encore un doute entre deux matières ?") if p["path"].startswith("comparateur-materiaux/") or p["path"] in ("technologies-materiaux-impression-3d", "filaments", "comparatif-matériaux-3d") else "") + cta(d)
    write(p["path"], head(p["path"], d, p["title"], p["desc"], faq_ld(p)) + chrome(p["path"], d) + body + footer(d))

def figure(depth, c, caption="", more="", lazy=True, cls="photo-fig"):
    pre = "../" * depth
    img = (f'<picture><source srcset="{pre}{c["src"]}.webp" type="image/webp"><img src="{pre}{c["src"]}.jpg" alt="{E(c["alt"])}" width="{c["w"]}" height="{c["h"]}"'
           + (' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"') + '></picture>')
    cap = f'<figcaption><span>{E(caption)}</span>{more}</figcaption>' if caption or more else ""
    return f'<figure class="{cls}">{img}{cap}</figure>'
def _ptext(x): return " ".join(" ".join(b["v"]) if isinstance(b.get("v"), list) else str(b.get("v", "")) for b in x["native"])
def _ws(s): return re.sub(r"\s+", " ", s).strip()
def strip_excerpts(p, blocks):
    """Retire, en fin d'article, les extraits tronqués d'autres articles importés par le widget « articles récents » de Wix."""
    others = [_ws(_ptext(x)) for x in POSTS if x is not p]
    while blocks and blocks[-1]["t"] in ("p", "txt"):
        v = _ws(blocks[-1]["v"])
        if 60 <= len(v) <= 240 and v[-1] not in ".!?:»)…" and any(v[:70] in o for o in others): blocks.pop(); continue
        break
    return blocks

# maillage interne : articles <-> pages de service, selon les sujets réellement traités dans l'article
SVC_KW = {
 "services/impression-3d-sls": ["SLS", "frittage"], "services/impression-3d-fdm": ["FDM", "filament"],
 "services/impression-3d-resine": ["résine", "SLA", "stéréolithographie"], "services/impression-3d-metal": ["métal", "SLM"],
 "services/usinage-cnc": ["CNC", "usinage CNC"], "services/scan-3d": ["scan 3D", "scanner", "numérisation"],
 "services/retroconception-reverse-engineering": ["rétroconception", "reverse engineering", "pièce cassée", "reproduction"],
 "services/modelisation-3d": ["modélisation", "CAO"], "services/prototypage-rapide": ["prototype", "prototypage"],
 "services/production-petite-serie": ["petite série", "petites séries"], "services/impression-3d-grand-format": ["grand format", "grande dimension"],
 "services/impression-3d-industrielle-belgique": ["industrie", "industriel"],
}
def _kw_score(text, title, kws):
    n = 0
    for k in kws:
        pat = re.compile(r"(?<![\w-])" + re.escape(k) + r"(?![\w-])", 0 if k.isupper() else re.I)
        n += len(pat.findall(text)) + 3 * len(pat.findall(title))
    return n
_REL = {}
def _rel_scores():
    if not _REL:
        for x in POSTS:
            txt = _ptext(x)
            _REL[x["path"]] = {sv: _kw_score(txt, x["title"], kw) for sv, kw in SVC_KW.items() if sv in BY}
    return _REL
def services_for_post(p, n=4):
    sc = _rel_scores().get(p["path"], {})
    return [BY[sv] for sv, v in sorted(sc.items(), key=lambda kv: -kv[1]) if v >= 2][:n]
def posts_for_service(path, n=3):
    rows = [(v.get(path, 0), x) for x in POSTS for v in [_rel_scores()[x["path"]]]]
    return [x for v, x in sorted(rows, key=lambda r: (-r[0], r[1].get("date", "")), reverse=False) if v >= 2][:n]
def related_posts_block(d, path):
    ps = posts_for_service(path)
    if not ps: return ""
    return ('<section style="padding-top:10px"><div class="wrap"><div class="sec-no">À lire sur ce sujet</div><div class="grid g3">' + "".join(
        f'<a class="panel spot lcard rv" href="{rel(d, x["path"])}"><span class="k">Article</span><h3>{E(x["title"].split(" | ")[0])}</h3><span class="go">Lire →</span></a>' for x in ps) + '</div></div></section>')
def gen_post(p):
    d = depth_of(p["path"]); m = build_model(p)
    date = p.get("date", "")[:10]
    content = []
    for b in strip_excerpts(p, normalize(p["native"])):
        t = b["t"]
        if t in ("h1",) and b["v"] == m["title"]: continue
        if t in ("h1", "h2"): content.append(f"<h2>{E(b['v'])}</h2>")
        elif t in ("h3", "h4"): content.append(f"<h3>{E(b['v'])}</h3>")
        elif t == "ul": content.append("<ul>" + "".join(f"<li>{E(x)}</li>" for x in b["v"]) + "</ul>")
        elif t in ("p", "txt"): content.append(f"<p>{E(b['v'])}</p>")
        elif t == "faq": content.append(f"<h3>{E(b['q'])}</h3><p>{E(b['a'])}</p>")
    ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": m["title"], "datePublished": p.get("date", ""), "author": {"@type": "Organization", "name": "O&D Impression 3D"}, "publisher": {"@id": SITE + "/#od3d"}}]
    title = p["title"].split(" | ")[0]
    cov = next((rp for rp, (src, *_x) in NEW_REAL.items() if src == p["path"]), None)
    covimg = (f'<div class="post-cover">{rimg(d, REALIMG[cov][0][0], REALIMG[cov][0][1], title, lazy=False)}</div><p><a class="btn btn-g" href="{rel(d, cov)}">Voir la réalisation en photos <span class="a">→</span></a></p>') if cov and REALIMG.get(cov) else ""
    if p.get("cover"): covimg = figure(d, p["cover"], lazy=False)
    hero = f'<section class="phero"><div class="wrap">{crumbs(p["path"], d)}<div class="post-meta">Article · {date}</div><h1 style="text-transform:none;font-size:clamp(2rem,4.6vw,3.6rem)">{E(title)}</h1><p class="lead">{E(p["desc"])}</p>{covimg}</div></section>'
    if not any(c.startswith("<h2>") for c in content): content = [("<h2>" + c[4:-5] + "</h2>") if c.startswith("<h3>") else c for c in content]
    more = [x for x in sorted(POSTS, key=lambda x: x.get("date", ""), reverse=True) if x is not p][:3]
    rel_ = ('<section style="padding-top:10px"><div class="wrap"><div class="sec-no">À lire aussi</div><div class="grid g3">' + "".join(
        f'<a class="panel spot lcard rv" href="{rel(d, x["path"])}"><span class="k">{x.get("date","")[:10] or "Article"}</span><h3>{E(x["title"].split(" | ")[0])}</h3><p>{E(short(x["desc"], 120))}</p><span class="go">Lire →</span></a>' for x in more) +
        f'</div><p style="margin-top:1.4rem"><a class="btn btn-g" href="{rel(d, "actualites")}">Tous les articles <span class="a">→</span></a></p></div></section>')
    svs = services_for_post(p)
    svc_ = ('<section style="padding-top:0"><div class="wrap"><div class="sec-no">Nos services liés</div><div class="chips">' + "".join(f'<a class="chip chip-link" href="{rel(d, x["path"])}">{E(label(x))}</a>' for x in svs) + '</div></div></section>') if svs else ""
    body = hero + f'<section><div class="wrap"><article class="prose">{"".join(content)}</article></div></section>' + svc_ + rel_ + cta(d)
    write(p["path"], head(p["path"], d, p["title"], p["desc"], ld) + chrome(p["path"], d) + body + footer(d))

def gen_blog_index():
    p = BY["actualites"]; d = 1
    cards = "".join(f'<a class="panel spot lcard rv" href="{rel(d, x["path"])}"><span class="k">{x.get("date","")[:10] or "Article"}</span><h3>{E(x["title"].split(" | ")[0])}</h3><p>{E(short(x["desc"], 140))}</p><span class="go">Lire →</span></a>'
                    for x in sorted(POSTS, key=lambda x: x.get("date", ""), reverse=True))
    m = {"title": "Actualités & blog", "eyebrow": "Journal de l'atelier", "lead": p["desc"], "stats": []}
    body = page_hero(p, d, m) + f'<section><div class="wrap"><div class="grid g3">{cards}</div></div></section>' + cta(d)
    write("actualites", head("actualites", d, p["title"], p["desc"]) + chrome("actualites", d) + body + footer(d))

HIVE = [["BEMAC", "Ville de Verviers", "PJK Precision Mechanics", "4M Engineering"], ["Gühring", "Walibi Belgium", "Ville de Spa"],
        ["Commune de Welkenraedt", "Joris Ide", "Solucalc", "CHC Groupe Santé"]]
def hive():
    L = {l[0]: l for l in LOGOS}
    alt = {"CHC Groupe Santé": "CHC Mont Légia", "Commune de Welkenraedt": "Welkenraedt"}
    rows = "".join('<div class="hive-row">' + "".join(
        f'<div class="hex"><img src="{L[n][1][:-4]}.webp" alt="{E(alt.get(n, n))}" width="{L[n][2][0]}" height="{L[n][2][1]}" loading="lazy"></div>' for n in r if n in L) + "</div>" for r in HIVE)
    return f'<div class="hive rv" id="hive">{rows}</div>'

def cloud(shape, obj, proc, color="#00C1EA", extra="Glisser pour tourner", cls="", tilt=None):
    return (f'<div class="scan {cls}" {f' style="--c:{color}"' if color != "ink" else ""}><canvas data-shape="{shape}" data-color="{color}"{f' data-tilt="{tilt}"' if tilt is not None else ""} role="img" aria-label="{E(obj)} : modèle 3D à faire pivoter"></canvas>'
            f'<p class="cap"><b>{E(obj)}</b><span>Glisser pour faire pivoter</span></p></div>')

def _fv(rel_):
    return _hl.md5((STATIC.parent / rel_).read_bytes()).hexdigest()[:8]

def v3d(src, title, engine=False, poster=None, link=None, depth=0):
    """Visionneuse 3D chargée à la demande (three.js) ; moteur : boutons vue en coupe + marche/arrêt."""
    pst = f'<img class="v3d-poster" src="/{poster}.webp" alt="" loading="lazy" decoding="async">' if poster else ""
    btns = ('<div class="v3d-btns"><button type="button" class="v3d-cut" hidden aria-pressed="false"><span class="a">Voir l\'intérieur</span><span class="b">Vue extérieure</span></button>'
            '<button type="button" class="v3d-run" hidden aria-pressed="true"><span class="a">Démarrer le moteur</span><span class="b">Arrêter le moteur</span></button></div>') if engine else ""
    lk = f'<a class="v3d-link" href="{rel(depth, link)}">Voir le projet →</a>' if link else ""
    return (f'<div class="v3d" data-src="/{src}?v={_fv(src)}" data-viewer="/static/js/vendor/od3d-viewer.js?v={_fv("static/js/vendor/od3d-viewer.js")}" role="img" aria-label="{E(title)}"><div class="v3d-stage">{pst}</div>'
            f'<div class="v3d-bar"><p class="cap"><b>{E(title)}</b><span>Glisser pour faire pivoter</span></p>{btns}{lk}</div></div>')

ECO_C = {"sls": "#00A6CC", "fdm": "#F07328", "resine": "#35A874", "metal": "#B9853A", "cnc": "#8795A1"}
def mat_ring(d):
    """Bibliothèque de matières : filtre par technologie + grille de fiches (tous les liens restent accessibles)."""
    cards = []
    for x in MATS:
        s = x["path"].split("/")[-1]; tk = None
        for k, t in TECH.items():
            if s in t["mats"]: tk = k
        if not tk: continue
        im = pic(d, x["path"], "", "mc-pic")
        if im: im = f'<span class="mc-img">{im}</span>'
        else:
            sym = CNC_MATS[s][7] if s in CNC_MATS else label(x).split()[0]
            im = f'<span class="mc-img sym"><b>{E(sym)}</b></span>'
        tg = HUBDATA.get(s, {}).get("tag") or (CNC_MATS[s][1] if s in CNC_MATS else "")
        cards.append(f'<a class="mcard" data-t="{tk}" style="--eco:{ECO_C[tk]}" href="{rel(d, x["path"])}">{im}<span class="mc-t">{E(TECH[tk]["name"])}</span><b>{E(label(x))}</b><span class="mc-g">{E(tg)}</span></a>')
    chips = '<button type="button" class="on" data-f="all">Toutes</button>' + "".join(f'<button type="button" data-f="{k}">{E(t["name"])}</button>' for k, t in TECH.items() if t["mats"])
    groups = []
    for k, t in TECH.items():
        cs = [c for c in cards if f'data-t="{k}"' in c]
        if not cs: continue
        groups.append(f'<div class="mgroup" data-t="{k}" style="--eco:{ECO_C[k]}"><div class="mg-head"><b>{E(t["name"])}</b><span>{E(t["long"])}</span><em>{len(cs)} matière{"s" if len(cs) > 1 else ""}</em><a href="{rel(d, t["url"])}">Écosystème {E(t["name"])} →</a></div><div class="mgrid">{"".join(cs)}</div></div>')
    return (f'<div class="mring" id="mring"><div class="mr-filters" role="group" aria-label="Filtrer par technologie">{chips}</div>'
            + "".join(groups) + '</div>')

def brief_facts():
    mnames = ", ".join(label(m) for m in MACH)
    return [
     ("Qui sommes-nous ?", "O&D Impression 3D est un atelier de fabrication belge fondé en 2021 par Owen Schimmenti et Donovan Waucomont."),
     ("Où se trouve notre atelier ?", "Rue Trois Bourdons 52E, 4840 Welkenraedt, en province de Liège. Nous travaillons pour Liège, Verviers, Eupen, Spa, Huy, Seraing et toute la Belgique."),
     ("Que fabriquons-nous ?", "Impression 3D SLS, FDM, SLA et métal (SLM), usinage CNC, scan 3D, modélisation 3D et gravure laser : prototypes, pièces techniques, pièces de remplacement et petites séries."),
     ("Avec quelles machines travaillons-nous ?", f"{len(MACH)} machines dans notre atelier : {mnames}."),
     ("Quelles matières utilisons-nous ?", f"{len(MATS)} matières documentées : nylon PA12 et PA11, TPU, PLA, PETG, ABS, ASA, PEEK, PEKK, ULTEM, inox 316L en impression 3D métal, aluminium, laiton, cuivre, bronze, titane et plastiques techniques."),
     ("Comment obtenir un devis ?", "Devis instantané en ligne à partir d'un fichier 3D (STL, STEP, 3MF), ou devis personnalisé sous 24 h."),
     ("Pour qui travaillons-nous ?", "Entreprises, collectivités et créateurs : par exemple Walibi, Infrabel, la Ville de Spa ou Lx Cars."),
     ("Comment nous contacter ?", "Par téléphone au 0471 68 66 53, par e-mail à o.d3dindustrie@gmail.com ou via le formulaire de contact."),
    ]
def brief_section(d):
    f = brief_facts()
    body = '<div class="brief">' + "".join(f'<div class="bf"><h3>{E(q)}</h3><p>{E(a)}</p></div>' for q, a in f) + "</div>"
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in f]}
    return ('<section id="en-bref"><div class="wrap"><div class="sec-head"><div><div class="sec-no">En bref</div><h2>O&amp;D Impression 3D en 8 réponses</h2></div>'
            '<p class="lead">Les informations essentielles sur notre atelier, en un coup d\'œil.</p></div>' + body + '</div></section>'
            '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>')


# avis Google réels (repris du site Wix, initiales uniquement) — note et nombre d'avis à tenir à jour
GPLACE = "ChIJ7ReL9RePwEcRx-Sx6hBoSUs"
REVIEWS = [
 ("JL", "septembre 2025", "Superbe impression 3D, service qualité au top du top ! Je retournerais les yeux fermés !"),
 ("CW", "février 2025", "Bouddha d'1 mètre imprimé en une seule pièce. Service très rapide, équipe au top."),
 ("EB", "février 2025", "Très sympathiques, très à l'écoute. Prototype offert avant production. Vivement recommandé !!"),
 ("SB", "janvier 2025", "Impression parfaitement lisse, super conseil filament, délai très court, prix correct, équipe sympa."),
 ("VA", "avril 2024", "Fabrication industrielle de très bonne qualité, réactivité appréciable, livraisons ponctuelles."),
 ("DS", "décembre 2024", "Super sérieux, souriant, dynamique et ponctuel. J'espère que ça deviendra une grande entreprise !"),
]
def reviews_section():
    cards = "".join(f'<figure class="panel rv rev"><div class="stars" aria-label="5 étoiles sur 5">★★★★★</div><blockquote>« {E(t)} »</blockquote>'
                    f'<figcaption><span class="ini">{E(a)}</span><span>Avis Google · {E(dt)}</span></figcaption></figure>' for a, dt, t in REVIEWS)
    return (f'<section id="avis"><div class="wrap"><div class="sec-head"><div><div class="sec-no">Avis clients</div><h2>Ce que disent nos clients</h2></div>'
            f'<p class="lead"><strong class="rev-score">4,9/5</strong> sur Google, 35 avis</p></div><div class="grid g3">{cards}</div>'
            f'<div class="cta-row" style="margin-top:1.8rem"><a class="btn btn-p" href="https://search.google.com/local/writereview?placeid={GPLACE}" target="_blank" rel="noopener">Laisser un avis <span class="a">→</span></a>'
            f'<a class="btn btn-g" href="https://www.google.com/maps/place/?q=place_id:{GPLACE}" target="_blank" rel="noopener">Voir tous les avis sur Google <span class="a">→</span></a></div>'
            f'<p class="form-note" style="margin-top:1rem">Sélection d’avis publiés par nos clients sur Google, reproduits sans modification de fond. Tous les avis, y compris les critiques, restent visibles sur notre fiche Google.</p></div></section>')
def reviews_mini(d):
    cards = "".join(f'<figure class="panel rev"><div class="stars" aria-label="5 étoiles sur 5">★★★★★</div><blockquote>« {E(t)} »</blockquote><figcaption><span class="ini">{E(a)}</span><span>Avis Google · {E(dt)}</span></figcaption></figure>' for a, dt, t in REVIEWS[:3])
    return (f'<section id="avis" style="padding-top:40px"><div class="wrap"><div class="sec-head"><div><div class="sec-no">Avis clients</div><h2>Ils nous ont fait confiance</h2></div>'
            f'<p class="lead"><strong class="rev-score">4,9/5</strong> sur Google, 35 avis · <a class="ulink" href="https://www.google.com/maps/place/?q=place_id:{GPLACE}" target="_blank" rel="noopener">Voir tous les avis <span class="a">→</span></a></p></div><div class="grid g3">{cards}</div></div></section>')
def gen_home():
    p = BY[""] if "" in BY else {"path": "", "title": "O&D Impression 3D", "desc": ""}
    d = 0
    tech = [("SLS", "services/impression-3d-sls", "Frittage laser", "Pièces fonctionnelles robustes en nylon, sans supports. Formes complexes et séries."),
            ("FDM", "services/impression-3d-fdm", "Dépôt de filament", "Prototypes, outillages, grandes pièces et multicolore. Du PLA au PEEK et à l'ULTEM."),
            ("SLA", "services/impression-3d-resine", "Stéréolithographie", "Très haute définition, surfaces lisses, petits détails : maquettes et pièces d'aspect."),
            ("SLM", "services/impression-3d-metal", "Impression 3D métal", "Pièces en inox 316L par fusion laser : formes complexes en métal plein, impossibles à usiner."),
            ("CNC", "services/usinage-cnc", "Fraisage", "Pièces usinées précises dans la masse : aluminium, laiton, bronze, titane, plastiques techniques."),
            ("Scan 3D", "services/scan-3d", "Numérisation", "Rétro-conception, reproduction de pièces introuvables, contrôle de forme."),
            ("Laser", "machines-materiaux/xtool-f1", "Gravure laser", "Personnalisation, marquage, numérotation, découpe et signalétique.")]
    tcards = "".join(f'<a class="panel spot lcard tcard rv" href="{rel(d, u)}"><span class="k">{k}</span><h3 class="tcode">{c}</h3><p>{E(t)}</p><span class="go">Explorer →</span></a>' for c, u, k, t in tech)
    reals = "".join(f'<a class="panel spot lcard rv" href="{rel(d, x["path"])}"><span class="k">Projet · {i:02d}</span><h3>{E(label(x))}</h3><p>{E(short(x["desc"], 130))}</p><span class="go">Voir le projet →</span></a>' for i, x in enumerate(REAL, 1))
    tools = "".join(f'<a class="panel spot lcard rv" href="{rel(d, u)}"><span class="k">Outil</span><h3>{t}</h3><p>{s}</p><span class="go">Ouvrir →</span></a>' for u, t, s in [
        ("quiz-technologie-impression-3d", "Quiz : quelle technologie ?", "Quelques questions pour savoir quel procédé convient à votre pièce."),
        ("devis-instantane", "Devis instantané", "Déposez votre STL, choisissez la matière : estimation immédiate."),
        ("comparateur-materiaux", "Comparateur de matériaux", "PLA vs PETG, PEEK vs PEKK vs Ultem, FDM vs SLS vs SLA…"),
        ("technologies-materiaux-impression-3d", "Guide matériaux & technologies", "Le guide complet pour choisir procédé et matière.")])
    def htile(code, url, kind, mimg):
        im = pic(0, mimg, code, "ht-img") or ""
        return f'<a class="htile" href="{url}/"><span class="ht-code">{code}</span><span class="ht-kind">{kind}</span>{im}</a>'
    tiles = (htile("SLS", "services/impression-3d-sls", "Impression 3D nylon", "machines-materiaux/supermaker-sls3540-pro")
             + htile("FDM", "services/impression-3d-fdm", "Impression 3D filament", "machines-materiaux/bambu-lab-h2c")
             + htile("SLA", "services/impression-3d-resine", "Impression 3D résine", "machines-materiaux/anycubic-photon-m7-max")
             + htile("SLM", "services/impression-3d-metal", "Impression 3D métal", "machines-materiaux/snowx-snowpod")
             + htile("CNC", "services/usinage-cnc", "Usinage CNC", "machines-materiaux/tooldance-x1-cnc"))
    hero = f'''<section class="hero hv" data-vid><video class="hv-bg" id="atelierVid" muted loop playsinline preload="none" poster="static/video/atelier-od3d-poster.webp" aria-label="Vidéo de l'atelier O&amp;D Impression 3D"><source src="static/video/atelier-od3d-mobile.mp4" type="video/mp4" media="(max-width: 700px)"><source src="static/video/atelier-od3d.mp4" type="video/mp4"></video><div class="hv-shade"></div>
<div class="wrap"><div class="hv-txt"><div class="hud eyebrow">Atelier de fabrication · Welkenraedt, Belgique</div>
<h1><span class="ln">Impression 3D</span><span class="ln">&amp; usinage CNC</span></h1>
<p class="lead">Prototypes, pièces techniques et petites séries, de la pièce unique à la production. Impression 3D <strong>SLS, FDM, SLA et métal</strong>, <strong>fraisage CNC</strong>, scan 3D et modélisation : tout est fait dans notre atelier. Devis sous 24 h.</p>
<div class="cta-row"><a class="btn btn-p" href="devis-instantane/">Devis instantané <span class="a">→</span></a><a class="btn btn-g" href="contact/">Envoyer un fichier</a></div><div class="hero-meta"><a class="hero-rating" href="#avis"><span class="st" aria-hidden="true">★★★★★</span> 4,9/5 · 35 avis Google</a><span class="hero-promise">Devis personnalisé sous 24 h · NDA sur demande</span></div></div>
<div class="htiles">{tiles}</div>

</div></section>'''
    secs = f'''
<section><div class="wrap"><div class="sec-head"><div><div class="sec-no">Technologies</div><h2>Nos procédés de fabrication</h2></div><p class="lead">Le procédé se choisit selon votre cahier des charges : résistance, précision, état de surface, quantité, budget.</p></div><div class="tech-lay"><div class="grid g2">{tcards}</div><div class="tech-scan">{v3d("static/models/moteur-bristol.bin", "Moteur Bristol · 44 pièces modélisées", engine=True, poster="static/img/real/moteur-bristol/1", link="réalisations/moteur-bristol-modelisation-3d")}</div></div></div></section>
<section><div class="wrap"><div class="sec-head"><div><div class="sec-no">Votre secteur</div><h2>Des solutions pour votre métier</h2></div><p><a class="btn btn-g" href="secteurs/">Tous les secteurs <span class="a">→</span></a></p></div>{hub_grid(d, SECTORS[:9], "Secteur")}</div></section>
<section><div class="wrap"><div class="sec-head"><div><div class="sec-no">Parc machines</div><h2>Les machines de l'atelier</h2></div><p><a class="btn btn-g" href="machines-materiaux/">Tout le parc <span class="a">→</span></a></p></div>{hub_grid(d, MACH[:6], "Machine")}</div></section>
<section class="dark"><div class="wrap"><div class="sec-no">Références</div><h2>Ils nous ont confié leurs projets</h2>{hive()}</div></section>
<section><div class="wrap"><div class="sec-head"><div><div class="sec-no">Bibliothèque</div><h2>Matériaux, du PLA au PEEK</h2></div><p class="lead">{len(MATS)} fiches matériaux détaillées : propriétés, avantages, limites et machines compatibles.</p></div>{mat_ring(d)}<p style="margin-top:1.4rem"><a class="btn btn-g" href="machines-materiaux/">Toute la bibliothèque <span class="a">→</span></a></p></div></section>
<section><div class="wrap"><div class="sec-head"><div><div class="sec-no">Méthode</div><h2>Du fichier à la pièce</h2></div></div>
<div class="steps"><div class="panel rv n"><h3>Envoyez</h3><p>Fichier STEP, STL ou 3MF, plan, croquis… ou la pièce à scanner.</p></div><div class="panel rv n"><h3>Analyse &amp; devis</h3><p>Instantané avec fichier 3D, personnalisé sous 24 h.</p></div><div class="panel rv n"><h3>Fabrication</h3><p>Procédé et matière choisis selon vos contraintes.</p></div><div class="panel rv n"><h3>Livraison</h3><p>Envoi ou retrait à l'atelier de Welkenraedt.</p></div></div></div></section>
<section><div class="wrap"><div class="sec-head"><div><div class="sec-no">Réalisations</div><h2>Nos réalisations</h2></div><p><a class="btn btn-g" href="réalisations/">Tous les projets <span class="a">→</span></a></p></div>{hub_grid(d, REAL[:6], "Projet")}</div></section>
{reviews_section()}
{events_section(d)}
{brief_section(d)}
<section><div class="wrap"><div class="sec-head"><div><div class="sec-no">Outils</div><h2>Préparer votre projet</h2></div></div><div class="grid g4">{tools}</div></div></section>
'''
    m = build_model(p) if p.get("native") is not None else None
    write("", head("", d, "Impression 3D industrielle en Belgique – Liège | O&D", "Service d'impression 3D à la demande : SLS, FDM, SLA et usinage CNC à Welkenraedt, près de Liège. Prototypes, pièces techniques et petites séries. Devis sous 24 h.").replace("</head>", '<link rel="preload" as="image" href="static/video/atelier-od3d-poster.webp" fetchpriority="high"></head>', 1) + chrome("", d) + hero + secs + cta(d) + footer(d))

def gen_app(path, title, desc, h1, lead, src, height=1100):
    d = depth_of(path); p = {"path": path, "desc": desc}
    BY.setdefault(path, {"path": path, "title": title, "desc": desc, "native": [], "embed": []})
    m = {"title": h1, "eyebrow": "Outil interactif", "lead": lead, "stats": []}
    if src == "quiz.html":
        css = (STATIC / "apps" / "quiz_inline.css").read_text(encoding="utf-8").replace("border-radius: 18px;", "border-radius: 0;")
        js = (STATIC / "apps" / "quiz_inline.js").read_text(encoding="utf-8")
        body = (page_hero(p, d, m) + f'<section style="padding-top:30px"><div class="wrap"><style>{css}</style><div id="quizApp"><div class="qz-wrapper" id="quizRoot"></div></div>'
                f'<script>{js}</script></div></section>' + cta(d))
        write(path, head(path, d, title, desc) + chrome(path, d) + body + footer(d)); return
    if src == "devis.html":
        css = (STATIC / "apps" / "devis_inline.css").read_text(encoding="utf-8")
        js = (STATIC / "apps" / "devis_inline.js").read_text(encoding="utf-8")
        data = (ROOT / "content" / "devis_tarifs.json").read_text(encoding="utf-8")
        data = json.dumps(json.loads(data), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        body = (page_hero(p, d, m) + f'<section style="padding-top:30px"><div class="wrap"><style>{css}</style><div id="dq" class="dq"><noscript><p>Activez JavaScript pour utiliser le devis instantané, ou envoyez votre fichier via la page contact.</p></noscript></div>'
                f'<script>window.DQ_DATA={data};</script><script>{js}</script></div></section>' + cta(d))
        write(path, head(path, d, title, desc) + chrome(path, d) + body + footer(d)); return
    body = page_hero(p, d, m) + f'<section style="padding-top:40px"><div class="wrap"><iframe class="app" style="min-height:{height}px" src="{"../" * d}static/apps/{src}" title="{E(h1)}" loading="lazy"></iframe></div></section>' + cta(d)
    write(path, head(path, d, title, desc) + chrome(path, d) + body + footer(d))

FAQ = json.load(open(ROOT / "content/faq.json", encoding="utf-8"))
FIX = [("Baelen (4837)", "Welkenraedt (4840)")]
def fx(t):
    for a, b in FIX: t = t.replace(a, b)
    return t
def gen_faq():
    p = BY["faq"]; d = 1
    tabs = "".join(f'<a class="chip" href="#cat{i}">{E(c["c"])}</a>' for i, c in enumerate(FAQ))
    secs = "".join(f'<section id="cat{i}" style="padding:50px 0 10px"><div class="wrap"><div class="sec-no">{len(c["i"])} questions</div><h2 class="rv">{E(c["c"])}</h2>'
                   + '<div class="faq rv">' + "".join(f"<details><summary>{E(q)}</summary><p>{E(fx(a))}</p></details>" for q, a in c["i"]) + "</div></div></section>" for i, c in enumerate(FAQ))
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": fx(a)}} for c in FAQ for q, a in c["i"]]}]
    m = {"title": "Questions fréquentes", "eyebrow": "Foire aux questions", "lead": "Services, matériaux, prix, délais, fichiers : les réponses aux questions qu'on nous pose le plus souvent.", "stats": []}
    body = page_hero(p, d, m, f'<div class="chips" style="margin-top:1.6rem">{tabs}</div>') + secs + cta(d)
    write("faq", head("faq", d, p["title"], p["desc"], ld) + chrome("faq", d) + body + footer(d))

def gen_contact():
    p = BY["contact"]; d = 1; m = build_model(p)
    form = f'''<section style="padding-top:50px"><div class="wrap" style="display:grid;gap:40px">
<form class="panel form" name="devis" method="POST" action="{"/api/devis" if PROD else "../merci/"}" enctype="multipart/form-data">
<p class="sr" aria-hidden="true"><label>Ne pas remplir <input name="bot" tabindex="-1" autocomplete="off"></label></p>
<div class="field full"><label>Technologie envisagée</label><div class="opts">{"".join(f'<label><input type="checkbox" name="techno" value="{t}"><span>{t}</span></label>' for t in ["SLS","FDM","SLA","SLM","CNC","Scan 3D","Gravure laser","Je ne sais pas"])}</div></div>
<div class="field"><label for="n">Nom *</label><input id="n" name="nom" required autocomplete="family-name"></div>
<div class="field"><label for="pn">Prénom</label><input id="pn" name="prenom" autocomplete="given-name"></div>
<div class="field"><label for="e">E-mail *</label><input id="e" type="email" name="email" required autocomplete="email"></div>
<div class="field"><label for="t">Téléphone *</label><input id="t" type="tel" name="tel" required autocomplete="tel" pattern="[0-9+ ./()-]{{8,}}"></div>
<div class="field"><label for="s">Société</label><input id="s" name="societe" autocomplete="organization"></div>
<div class="field"><label for="ad">Adresse</label><input id="ad" name="adresse" autocomplete="street-address"></div>
<div class="field"><label for="cp">Code postal</label><input id="cp" name="cp" autocomplete="postal-code" inputmode="numeric"></div>
<div class="field"><label for="vi">Ville</label><input id="vi" name="ville" autocomplete="address-level2"></div>
<div class="field"><label for="q">Quantité</label><input id="q" name="quantite" inputmode="numeric"></div>
<div class="field"><label for="dl">Délai</label><select id="dl" name="delai"><option value="">Choisir…</option><option>Urgent</option><option>2 semaines</option><option>1 mois</option><option>Flexible</option></select></div>
<div class="field full"><label for="m">Votre demande concerne *</label><textarea id="m" name="message" required placeholder="Usage, contraintes (température, efforts, chimie), matière, dimensions…"></textarea></div>
<div class="field"><label for="f">Pièce jointe (fichier 3D ou plan)</label><input id="f" type="file" name="fichier" accept=".step,.stp,.stl,.3mf,.obj,.zip,.pdf,.jpg,.jpeg,.png" aria-describedby="f-note"></div>
<div class="field"><label for="f2">Pièce jointe 2</label><input id="f2" type="file" name="fichier2" accept=".step,.stp,.stl,.3mf,.obj,.zip,.pdf,.jpg,.jpeg,.png" aria-describedby="f-note"></div>
<div class="field full"><p class="form-note" id="f-note">15 Mo maximum par fichier. Si votre fichier .STL est volumineux, compressez-le en .ZIP avant de l'envoyer (clic droit sur le fichier → Compresser). Si le fichier vient d'un site de modèles 3D, il est sûrement déjà au format .ZIP.</p><p class="form-note form-err" id="f-err" hidden>Ce fichier dépasse 15 Mo : compressez-le en .ZIP ou envoyez-le par e-mail à o.d3dindustrie@gmail.com.</p></div>
<div class="field full"><button class="btn btn-p" type="submit">Envoyer ma demande <span class="a">→</span></button><p class="form-note">Vos données servent uniquement à traiter votre demande. Voir notre <a href="{rel(d, "politique-de-confidentialité")}">politique de confidentialité</a>.</p></div></form>
</div></section>'''
    info = ('<section style="padding:40px 0 0"><div class="wrap"><div class="grid g4">'
            '<div class="panel rv"><span class="k hud">Atelier</span><p style="color:var(--t)">Rue Trois Bourdons 52E<br>4840 Welkenraedt, Belgique</p><p style="margin-top:.5rem"><a class="ulink" href="https://www.google.com/maps/search/?api=1&amp;query=Rue+Trois+Bourdons+52E+4840+Welkenraedt" target="_blank" rel="noopener">Itinéraire <span class="a">→</span></a></p></div>'
            '<div class="panel rv"><span class="k hud">Téléphone</span><p><a class="ulink" style="color:var(--t)" href="tel:+32471686653">0471 68 66 53</a></p></div>'
            '<div class="panel rv"><span class="k hud">E-mail</span><p><a class="ulink" style="color:var(--t)" href="mailto:o.d3dindustrie@gmail.com">o.d3dindustrie@gmail.com</a></p></div>'
            '<div class="panel rv"><span class="k hud">Horaires</span><p style="color:var(--t)">Uniquement sur rendez-vous</p></div>'
            '</div></div></section>')
    pjk = BY.get("post/piece-de-reglage-imprimee-en-3d-pour-machines-de-mesure")
    showcase = (f'<section style="padding:40px 0 0"><div class="wrap">' + figure(d, pjk["cover"], "Notre pièce de réglage chez un fabricant de mécanique de précision : imprimée en 3D, elle sert à régler ses machines de mesure équipées d’un palpeur Renishaw, sans immobiliser une vraie pièce de production.",
                f' <a class="ulink" href="{rel(d, pjk["path"])}">Lire l’histoire de cette pièce →</a>', cls="photo-fig wide") + '</div></section>') if pjk and pjk.get("cover") else ""
    body = page_hero(p, d, m) + info + showcase + form + reviews_mini(d)
    write("contact", head("contact", d, p["title"], p["desc"]) + chrome("contact", d) + body + footer(d))

def gen_simple(path, title, h1, text):
    d = depth_of(path)
    body = f'<section class="phero" style="min-height:60vh"><div class="wrap"><div class="hud eyebrow">{E(title)}</div><h1>{h1}</h1><p class="lead">{text}</p><div class="cta-row"><a class="btn btn-p" href="{rel(d,"")}">Accueil <span class="a">→</span></a></div></div></section>'
    return head(path, d, title + " | O&D Impression 3D", text) + chrome(path, d) + body + footer(d)

exec(open(ROOT / "eco.py", encoding="utf-8").read())
exec(open(ROOT / "real.py", encoding="utf-8").read())
exec(open(ROOT / "comp.py", encoding="utf-8").read())
exec(open(ROOT / "about.py", encoding="utf-8").read())
exec(open(ROOT / "b2b.py", encoding="utf-8").read())
exec(open(ROOT / "b2b2.py", encoding="utf-8").read())
ECO_URLS = {t["url"]: k for k, t in TECH.items()}

# ---------------------------------------------------------------- build
if OUT.exists(): shutil.rmtree(OUT)
OUT.mkdir()
shutil.copytree(STATIC, OUT / "static")
gen_home()
for p in P:
    if p["path"] in ("", "contact", "actualites", "quiz-technologie-impression-3d", "faq"): continue
    sl = p["path"].split("/")[-1]
    if p.get("gen"): p["gen"](p)
    elif p.get("blog"): gen_post(p)
    elif p["path"] in ECO_URLS: gen_eco(ECO_URLS[p["path"]])
    elif p["path"] == "machines-materiaux": gen_parc()
    elif p["path"] == "comparateur-materiaux": gen_comp(p)
    elif p["path"] == "a-propos": gen_about()
    elif p["path"] == LIEGE_MAIN: gen_liege()
    elif p["path"] == LIEGE_OLD: pass
    elif p["path"].startswith("réalisations/"): gen_real(p)
    elif p["path"].startswith("machines-materiaux/") and sl in ALLM: gen_machine(p)
    elif p["path"].startswith("machines-materiaux/") and sl in ALLT: gen_material(p)
    else: gen_generic(p)
gen_contact(); gen_blog_index(); gen_faq()
gen_app("quiz-technologie-impression-3d", BY["quiz-technologie-impression-3d"]["title"], BY["quiz-technologie-impression-3d"]["desc"],
        "Quelle technologie pour votre pièce ?", "Répondez à quelques questions : le quiz vous recommande le procédé le plus adapté (FDM, SLS, résine ou CNC).", "quiz.html", 1000)
gen_app("devis-instantane", "Devis instantané impression 3D | O&D Impression 3D", "Déposez votre fichier STL, choisissez la matière et la quantité : estimation immédiate du prix de votre impression 3D.",
        "Devis instantané", "Déposez votre fichier 3D, choisissez la matière et la quantité : vous voyez tout de suite une fourchette de prix pour chaque matière. Votre demande arrive ensuite directement à l'atelier.", "devis.html", 760)
(OUT / "merci").mkdir(exist_ok=True)
def gen_merci():
    d = 1
    ok = '<div class="ty-ok" aria-hidden="true"><svg width="30" height="30" viewBox="0 0 24 24" fill="none"><path d="M5 12.5l4.5 4.5L19 7.5" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg></div>'
    steps = "".join(f'<li><span class="ty-when">{w}</span><div><h3>{a}</h3><p>{t}</p></div></li>' for w, a, t in [
        ("Maintenant", "Votre demande est chez nous", "Elle est arrivée directement dans la boîte de l'atelier, avec votre fichier si vous en avez joint un."),
        ("Sous 24 h", "Nous étudions votre projet", "Un technicien de l'atelier analyse la pièce, l'usage et les contraintes, puis vous répond avec une recommandation et un devis détaillé."),
        ("Après votre accord", "Nous fabriquons votre pièce", "La production démarre dans notre atelier de Welkenraedt, et nous vous tenons au courant jusqu'à la livraison.")])
    rows = "".join(f'<div class="ty-row" data-ty-row="{k}" hidden><dt>{lbl}</dt><dd data-ty="{k}"></dd></div>' for k, lbl in [
        ("societe", "Société"), ("techno", "Technologie"), ("quantite", "Quantité"), ("delai", "Délai"), ("fichier", "Fichier joint"), ("message", "Votre message")])
    more = "".join(f'<a class="panel spot lcard rv" href="{rel(d, u)}"><span class="k">{k}</span><h3>{t}</h3><p>{s}</p><span class="go">{g} →</span></a>' for u, k, t, s, g in [
        ("réalisations", "Projets", "Nos réalisations", "Des pièces réelles sorties de l'atelier, du prototype à la série.", "Voir les projets"),
        ("technologies-materiaux-impression-3d", "Guide", "Guide des matériaux", "Comparez les matières pendant que nous préparons votre devis.", "Lire le guide"),
        ("machines-materiaux", "Atelier", "Le parc machines", "SLS, FDM, résine, métal et CNC : les machines qui fabriqueront votre pièce.", "Découvrir")])
    js = """<script>(function(){var x;try{x=JSON.parse(sessionStorage.getItem('od3d-demande')||'null')}catch(e){}if(!x)return;
var n=(x.nom||'').trim().split(/\\s+/)[0];if(n){n=n.charAt(0).toUpperCase()+n.slice(1);document.querySelector('[data-ty-n]').textContent=n;document.querySelector('.ty-g').hidden=true;document.querySelector('.ty-p').hidden=false;}
if(x.email){var m=document.querySelector('[data-ty-mail]');m.textContent=x.email;document.querySelector('.ty-mail').hidden=false;}
var any=false;['societe','techno','quantite','delai','fichier','message'].forEach(function(k){var v=(x[k]||'').trim();if(!v)return;any=true;document.querySelector('[data-ty="'+k+'"]').textContent=v;document.querySelector('[data-ty-row="'+k+'"]').hidden=false;});
if(any)document.querySelector('.ty-recap').hidden=false;})();</script>"""
    body = (f'<section class="ty"><div class="wrap"><div class="ty-grid"><div class="ty-main">{ok}<div class="hud eyebrow">Demande envoyée</div>'
            f'<h1 class="ty-h"><span class="ty-g">Merci, votre projet est entre de bonnes mains.</span><span class="ty-p" hidden>Merci <span class="ty-n" data-ty-n></span>,<br>votre projet est entre de bonnes mains.</span></h1>'
            f'<p class="lead">Nous avons bien reçu votre demande. Un membre de notre équipe la lit personnellement et revient vers vous au plus vite, au plus tard sous 24 h.</p>'
            f'<p class="ty-mail" hidden>Notre réponse arrivera à l\'adresse <b data-ty-mail></b>. Pensez à vérifier vos courriers indésirables.</p>'
            f'<ol class="ty-tl">{steps}</ol></div>'
            f'<aside class="ty-side"><div class="ty-recap panel" hidden><div class="hud">Récapitulatif de votre demande</div><dl>{rows}</dl></div>'
            f'<div class="ty-call panel hot"><div class="hud eyebrow">Projet urgent ?</div><p>Appelez-nous directement, on décroche à l\'atelier.</p><a class="btn btn-p" href="tel:+32471686653">0471 68 66 53 <span class="a">→</span></a><a class="ty-em" href="mailto:o.d3dindustrie@gmail.com">o.d3dindustrie@gmail.com</a></div>'
            f'<p class="ty-sign">L\'équipe O&amp;D Impression 3D<br><span>Atelier de Welkenraedt</span></p></aside></div>'
            f'<div class="ty-more-h hud">En attendant notre réponse</div><div class="ty-more">{more}</div>'
            f'<div class="cta-row" style="margin-top:2rem"><a class="btn btn-g" href="{rel(d, "")}">Retour à l\'accueil <span class="a">→</span></a></div></div></section>' + js)
    return head("merci", d, "Demande envoyée | O&D Impression 3D", "Votre demande est bien arrivée : réponse technique sous 24 h.") + chrome("merci", d) + body + footer(d)
(OUT / "merci/index.html").write_text(gen_merci(), encoding="utf-8")
def gen_404():
    L = {
     "fr": ("Page introuvable", "Cette page n'existe pas.", "Elle a été déplacée ou supprimée. Voici les pages les plus utiles :", "", ["Services", "Machines & matières", "Quiz matière", "Devis instantané", "Contact"], ["services", "machines-materiaux", "quiz-technologie-impression-3d", "devis-instantane", "contact"], "Retour à l'accueil"),
     "en": ("Page not found", "This page does not exist.", "It has been moved or deleted. Here are the most useful pages:", "en/", ["Services", "Machines & materials", "Material quiz", "Instant quote", "Contact"], ["services", "machines-materials", "3d-printing-technology-quiz", "instant-quote", "contact"], "Back to home"),
     "nl": ("Pagina niet gevonden", "Deze pagina bestaat niet.", "Ze werd verplaatst of verwijderd. Dit zijn de nuttigste pagina’s:", "nl/", ["Diensten", "Machines & materialen", "Materiaalquiz", "Directe offerte", "Contact"], ["diensten", "machines-materialen", "quiz-3d-printtechnologie", "directe-offerte", "contact"], "Terug naar home"),
     "de": ("Seite nicht gefunden", "Diese Seite existiert nicht.", "Sie wurde verschoben oder gelöscht. Hier die wichtigsten Seiten:", "de/", ["Leistungen", "Maschinen & Werkstoffe", "Werkstoff-Quiz", "Sofortangebot", "Kontakt"], ["leistungen", "maschinen-werkstoffe", "quiz-3d-drucktechnologie", "sofortangebot", "kontakt"], "Zur Startseite"),
    }
    blocks = ""
    for lg, (ey, h1, txt, pre, labs, slugs, home) in L.items():
        links = "".join(f'<a class="chip chip-link" href="/{pre}{sl}">{E(lb)}</a>' for lb, sl in zip(labs, slugs))
        blocks += f'<div class="e404" data-l="{lg}"{"" if lg == "fr" else " hidden"}><div class="hud eyebrow">{E(ey)}</div><h1>{E(h1)}</h1><p class="lead">{E(txt)}</p><div class="chips" style="margin:1.4rem 0 1.8rem">{links}</div><div class="cta-row"><a class="btn btn-p" href="/{pre}">{E(home)} <span class="a">→</span></a></div></div>'
    js = "<script>(function(){var m=location.pathname.match(/^\\/(en|nl|de)(\\/|$)/);if(!m)return;var l=m[1];document.documentElement.lang=l;document.querySelectorAll('.e404').forEach(function(e){e.hidden=e.getAttribute('data-l')!==l});var t={en:'Page not found',nl:'Pagina niet gevonden',de:'Seite nicht gefunden'}[l];document.title=t+' | O&D Impression 3D';})();</script>"
    body = f'<section class="phero" style="min-height:60vh"><div class="wrap">{blocks}</div></section>' + js
    return head("", 0, "Page introuvable | O&D Impression 3D", "Cette page n'existe pas.") + chrome("", 0) + body + footer(0)
(OUT / "404.html").write_text(gen_404().replace("<head>", f'<head>\n<base href="{BASE}">').replace('href="./static', 'href="' + BASE + 'static').replace('src="./static', 'src="' + BASE + 'static').replace('href="./"', 'href="' + BASE + '"'), encoding="utf-8")
_p404 = OUT / "404.html"; _p404.write_text(re.sub(r"<title>.*?</title>", "<title>Page introuvable | O&amp;D Impression 3D</title>", _p404.read_text(encoding="utf-8"), count=1), encoding="utf-8")
# sitemap / robots
urls = [""] + [p["path"] for p in P if p["path"] and p["path"] != LIEGE_OLD] + ["devis-instantane"]
seen = []
for u in urls:
    if u not in seen: seen.append(u)
(OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "\n".join(f"  <url><loc>{SITE}/{urllib.parse.quote(u)}</loc></url>" for u in seen) + "\n</urlset>\n", encoding="utf-8")
(OUT / "robots.txt").write_text(("User-agent: *\nAllow: /\n\nSitemap: " + SITE + "/sitemap.xml\n") if PROD else "User-agent: *\nDisallow: /\n", encoding="utf-8")
(OUT / ".nojekyll").write_text("")
print("pages:", len(list(OUT.rglob("index.html"))))
b2b_save()
import subprocess; subprocess.run([sys.executable, str(ROOT / "i18n.py")], check=True)
subprocess.run([sys.executable, str(ROOT / "geo.py")] + (["--prod"] if PROD else []), check=True)
if PROD: subprocess.run([sys.executable, str(ROOT / "cfprod.py")], check=True)
