# Post-traitement multilingue : génère /en/, /de/, /nl/ à partir des pages FR de dist/
# Dictionnaires : i18n/<lang>.json  { "texte FR": "traduction" }
# Une page n'est publiée dans une langue que si >= SEUIL de son texte est traduit.
import json, re, posixpath, html, pathlib, sys, urllib.parse, collections

ROOT = pathlib.Path(__file__).parent
D = ROOT / "dist"
SITE = "https://www.od3d.be/"
LANGS = {"en": ("English", "en_GB"), "de": ("Deutsch", "de_BE"), "nl": ("Nederlands", "nl_BE")}
ALL = [("fr", "FR", "Français")] + [(l, l.upper(), n) for l, (n, _) in LANGS.items()]
SEUIL = 0.97
HAS_LETTER = re.compile(r"[A-Za-zÀ-ÿ]")
SCRIPT = re.compile(r"(<(script|style)\b[\s\S]*?</\2>)")
TEXT = re.compile(r">([^<>]+)<")
ATTR = re.compile(r'\b(alt|placeholder|aria-label|title|data-label)="([^"]*)"')
META = re.compile(r'(<meta (?:name="description"|property="og:(?:title|description)") content=")([^"]*)(")')

def key(s): return " ".join(html.unescape(s).split())

def strings(t):
    t = SCRIPT.sub("", t)
    out = [key(s) for s in TEXT.findall(t)] + [key(v) for _, v in ATTR.findall(t)] + [key(m[1]) for m in META.findall(t)]
    return [s for s in out if len(s) > 1 and HAS_LETTER.search(s)]

def pages():
    for f in sorted(D.rglob("index.html")):
        rel = f.parent.relative_to(D).as_posix()
        rel = "" if rel == "." else rel
        if rel.split("/")[0] in LANGS: continue
        yield rel, f

def load(lang):
    p = ROOT / "i18n" / f"{lang}.json"
    return {key(k): v for k, v in json.load(open(p, encoding="utf-8")).items()} if p.exists() else {}

def tr_text(s, dic):
    k = key(s)
    if not k or not HAS_LETTER.search(k) or k not in dic: return s
    lead = s[:len(s) - len(s.lstrip())]; trail = s[len(s.rstrip()):]
    return lead + html.escape(dic[k], quote=False) + trail

RICH = re.compile(r"(<(p|h1|h2|h3|li|span|a)\b[^>]*>)((?:[^<]|<(?:strong|b|em|i|br|span)\b[^>]*>|</(?:strong|b|em|i|span)>)*?)(</\2>)")
def translate(t, dic):
    t = RICH.sub(lambda m: m.group(1) + dic["§" + key(m.group(3))] + m.group(4) if ("§" + key(m.group(3))) in dic else m.group(0), t)
    pieces = re.split(r"(<(?:script|style)\b[\s\S]*?</(?:script|style)>)", t)
    for i in range(0, len(pieces), 2):
        seg = pieces[i]
        seg = TEXT.sub(lambda m: ">" + tr_text(m.group(1), dic) + "<", seg)
        seg = ATTR.sub(lambda m: f'{m.group(1)}="{html.escape(dic.get(key(m.group(2)), html.unescape(m.group(2))))}"', seg)
        seg = META.sub(lambda m: m.group(1) + html.escape(dic.get(key(m.group(2)), html.unescape(m.group(2)))) + m.group(3), seg)
        pieces[i] = seg
    return "".join(pieces)

def load_js(lang):
    p = ROOT / "i18n" / f"js_{lang}.json"
    m = json.load(open(p, encoding="utf-8")) if p.exists() else {}
    return sorted(m.items(), key=lambda kv: -len(kv[0]))

VERDICT = {
    "en": "verdict=wa===wb?'Tie: '+wa+' criteri'+(wa>1?'a':'on')+' each':(wa>wb?e(ka):e(kb))+' wins on '+Math.max(wa,wb)+' of '+n+' criteria';",
    "nl": "verdict=wa===wb?'Gelijkspel: elk '+wa+' criteri'+(wa>1?'a':'um'):(wa>wb?e(ka):e(kb))+' wint op '+Math.max(wa,wb)+' van de '+n+' criteria';",
    "de": "verdict=wa===wb?'Gleichstand: je '+wa+' Kriteri'+(wa>1?'en':'um'):(wa>wb?e(ka):e(kb))+' gewinnt bei '+Math.max(wa,wb)+' von '+n+' Kriterien';",
}
def tr_js(code, jm, lang, priv):
    """Traduit les fragments FR d'un script inline (quiz, comparateur, calculateur)."""
    for fr, tr in jm:
        if len(fr) >= 18:
            code = code.replace(fr, tr)
        else:
            for a, b in (('"', '"'), ("'", "'"), ("`", "`"), (">", "<"), ('">', "'")):
                code = code.replace(a + fr + b, a + tr + b)
    code = re.sub(r"verdict=wa===wb\?[^;]*;", lambda m: VERDICT[lang], code)
    if "Usages · " in dict(jm):
        code = code.replace('">Usages · \'', '">' + dict(jm)["Usages · "] + "'")
    code = code.replace("</strong> : ${", "</strong>: ${")
    code = code.replace('href="/politique-de-confidentialité"', f'href="{priv}"')
    return code

def ld_dic(lang, dic=None):
    """Dictionnaire pour les textes JSON-LD : fragments JS + entrées riches (§) sans balises + dictionnaire."""
    dic = load(lang) if dic is None else dic
    d = dict(JS[lang])
    strip = lambda x: html.unescape(re.sub(r"<[^>]+>", "", x))
    for k, v in dic.items():
        if k.startswith("§"): d[key(strip(k[1:]))] = " ".join(strip(v).split())
    d.update(dic)
    return d

def ld_get(d, s):
    k = key(s)
    for c in (k, k.replace(" — ", ", "), k.replace(" — ", " : "), k.replace(" — ", ". ")):
        if c in d: return d[c]
    return s

def tr_ld(code, dic, lang, fix_url):
    """Traduit les valeurs texte d'un bloc JSON-LD et localise les URL du site."""
    try: data = json.loads(code)
    except Exception: return code
    def walk(o):
        if isinstance(o, dict): return {k: (v if k in ("@context", "@type", "@id") else walk(v)) for k, v in o.items()}
        if isinstance(o, list): return [walk(x) for x in o]
        if isinstance(o, str):
            if o.startswith(SITE): return fix_url(o)
            return ld_get(dic, o)
        return o
    return json.dumps(walk(data), ensure_ascii=False)

def load_slugs(lang):
    p = ROOT / "i18n" / f"slugs_{lang}.json"
    return json.load(open(p, encoding="utf-8")) if p.exists() else {}
SLUGS = {l: load_slugs(l) for l in LANGS}
JS = {l: load_js(l) for l in LANGS}
def tr_rel(lang, rel):
    """Chemin de la page dans la langue (sans préfixe), ex. machines-materiaux/pla -> machines-materials/pla"""
    return rel if lang == "fr" else SLUGS[lang].get(rel, rel)
def out_dir(lang, rel):
    return rel if lang == "fr" else (lang + ("/" + tr_rel(lang, rel) if rel else ""))
def rel_link(target, cur, is_dir=True):
    r = posixpath.relpath("/" + target if target else "/", "/" + cur if cur else "/")
    r = "" if r == "." else r
    return urllib.parse.quote(r) + ("/" if is_dir and r else ("./" if is_dir else ""))
def url_of(lang, rel):
    return SITE + (f"{lang}/" if lang != "fr" else "") + urllib.parse.quote(tr_rel(lang, rel))

def main():
    dics = {l: load(l) for l in LANGS}
    src = {rel: f.read_text(encoding="utf-8") for rel, f in pages()}
    done = collections.defaultdict(set)
    for l, dic in dics.items():
        for rel, t in src.items():
            ss = strings(t); tot = sum(map(len, ss)) or 1
            ok = sum(len(s) for s in ss if s in dic)
            if ok / tot >= SEUIL: done[l].add(rel)
    avail = lambda rel: [l for l in LANGS if rel in done[l]]

    def switcher(cur, rel, depth):
        here = out_dir(cur, rel)
        items = []
        for l, code, name in ALL:
            if l == "fr": tgt = rel
            elif rel in done[l]: tgt = out_dir(l, rel)
            elif "" in done[l]: tgt = l
            else: tgt = rel
            href = rel_link(tgt, here)
            cls = ' aria-current="true"' if l == cur else ""
            items.append(f'<a href="{href}" hreflang="{l}" lang="{l}"{cls}><b>{code}</b> {name}</a>')
        return (f'<details class="lang-sw"><summary aria-label="{cur.upper()} · Langue / Language"><span>{cur.upper()}</span></summary>'
                f'<div class="lang-pop">{"".join(items)}</div></details>')

    def alternates(rel):
        ls = ["fr"] + avail(rel)
        if len(ls) == 1: return ""
        h = "".join(f'<link rel="alternate" hreflang="{l}" href="{url_of(l, rel)}">' for l in ls)
        return h + f'<link rel="alternate" hreflang="x-default" href="{url_of("fr", rel)}">'

    def inject(t, cur, rel, depth):
        t = t.replace('<div class="top-actions">', '<div class="top-actions">' + switcher(cur, rel, depth), 1)
        t = t.replace("</head>", alternates(rel) + "</head>", 1)
        return t

    # FR : on ajoute le sélecteur + hreflang
    for rel, t in src.items():
        depth = len(rel.split("/")) if rel else 0
        (D / rel / "index.html").write_text(inject(t, "fr", rel, depth), encoding="utf-8")

    # Langues
    for l, dic in dics.items():
        LDD = ld_dic(l, dic)
        for rel in done[l]:
            t = src[rel]
            depth_fr = len(rel.split("/")) if rel else 0
            base = pathlib.PurePosixPath("/" + rel + "/") if rel else pathlib.PurePosixPath("/")

            here = out_dir(l, rel)
            def fix(m):
                attr, u = m.group(1), m.group(2)
                if re.match(r"(https?:|mailto:|tel:|data:|javascript:|#)", u) or u.startswith("/") or "'+" in u or "${" in u: return m.group(0)
                parts = u.split()
                p = parts[0]; path, _, frag = p.partition("#")
                path, q, query = path.partition("?")
                tgt = urllib.parse.unquote(path)
                full = (pathlib.PurePosixPath(str(base)) / tgt).as_posix()
                full = posixpath.normpath(full).lstrip("/")
                full = "" if full == "." else full
                is_page = (D / full / "index.html").exists() if full else True
                if is_page and (not path or path.endswith("/") or path in ("..", ".")):
                    target = out_dir(l, full) if full in done[l] else full
                    newp = rel_link(target, here)
                else:
                    newp = rel_link(full, here, is_dir=False)
                newp = (newp or "./") + (q + query if q else "") + ("#" + frag if frag else "")
                parts[0] = newp
                return f'{attr}="{" ".join(parts)}"'

            stash = []  # corps des scripts : traités une seule fois, par fixjs
            def keep(m):
                stash.append(m.group(2)); return m.group(1) + f"\x00{len(stash) - 1}\x00</script>"
            t2 = re.sub(r"(<script\b[^>]*>)([\s\S]*?)</script>", keep, t)
            out = re.sub(r'\b(href|src|data-full|poster)="([^"]*)"', fix, t2)
            def fixjs(m):  # chemins relatifs dans les données JSON des scripts (ex. comparateur)
                u = m.group(1); path, _, frag = u.partition("#"); path, q, query = path.partition("?")
                full = posixpath.normpath((pathlib.PurePosixPath(str(base)) / urllib.parse.unquote(path)).as_posix()).lstrip("/")
                full = "" if full == "." else full
                if (D / full / "index.html").exists() if full else True:
                    target = out_dir(l, full) if full in done[l] else full
                    return '"' + rel_link(target, here) + (q + query if q else '') + ('#' + frag if frag else '') + '"'
                return '"' + rel_link(full, here, is_dir=False) + (q + query if q else '') + '"'
            out = re.sub(r"\x00(\d+)\x00", lambda sm: re.sub(r'"((?:\.\./)+[^"\s<>]*)"', fixjs, stash[int(sm.group(1))]), out)
            def fixset(m):
                outp = []
                for x in m.group(1).split(","):
                    x = x.strip(); bits = x.split()
                    if bits and not re.match(r"(https?:|data:|/)", bits[0]):
                        full = posixpath.normpath((pathlib.PurePosixPath(str(base)) / urllib.parse.unquote(bits[0])).as_posix()).lstrip("/")
                        bits[0] = rel_link(full, here, is_dir=False)
                    outp.append(" ".join(bits))
                return 'srcset="' + ", ".join(outp) + '"'
            out = re.sub(r'\bsrcset="([^"]*)"', fixset, out)
            out = translate(out, dic)
            jm = JS[l]
            priv = "/" + out_dir(l, "politique-de-confidentialité")
            def fix_url(u):
                r = urllib.parse.unquote(u[len(SITE):]).split("#")[0].split("?")[0].strip("/")
                return url_of(l, r) + ("/" if u.endswith("/") and r else "") if r in done[l] else (SITE + l + "/" if r == "" and "" in done[l] else u)
            def scr(m):
                tag, body = m.group(1), m.group(2)
                if "ld+json" in tag: body = tr_ld(body, LDD, l, fix_url)
                elif "src=" not in tag:
                    body = tr_js(body, jm, l, priv)
                    body = re.sub(r'href="(?:\.\./)+(?:contact|' + re.escape(out_dir(l, "contact").split("/")[-1]) + r')/?"', f'href="/{out_dir(l, "contact")}"', body)
                return tag + body + "</script>"
            out = re.sub(r"(<script\b[^>]*>)([\s\S]*?)</script>", scr, out)
            out = out.replace('static/apps/devis.html"', f'static/apps/devis.{l}.html"')
            out = out.replace('<html lang="fr"', f'<html lang="{l}"', 1)
            out = out.replace('content="fr_BE"', f'content="{LANGS[l][1]}"')
            out = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + url_of(l, rel), out, count=1)
            out = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + url_of(l, rel), out, count=1)
            out = inject(out, l, rel, depth_fr + 1)
            dst = D / out_dir(l, rel) / "index.html"
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(out, encoding="utf-8")

    # calculateur instantané (iframe) : une copie par langue
    dv = D / "static" / "apps" / "devis.html"
    if dv.exists():
        t = dv.read_text(encoding="utf-8")
        for l, dic in dics.items():
            out = re.sub(r"(<script\b[^>]*>)([\s\S]*?)</script>", lambda m: m.group(1) + (tr_js(m.group(2), JS[l], l, "/" + out_dir(l, "contact")) if "src=" not in m.group(1) else m.group(2)) + "</script>", t)
            out = translate(out, dic).replace('<html lang="fr"', f'<html lang="{l}"', 1)
            (dv.parent / f"devis.{l}.html").write_text(out, encoding="utf-8")

    # sitemap
    sm = D / "sitemap.xml"
    if sm.exists():
        extra = "".join(f"<url><loc>{url_of(l, rel)}</loc></url>" for l in LANGS for rel in sorted(done[l]))
        sm.write_text(sm.read_text(encoding="utf-8").replace("</urlset>", extra + "</urlset>"), encoding="utf-8")

    for l in LANGS: print(l, len(done[l]), "pages /", len(src))

if __name__ == "__main__":
    if "--missing" in sys.argv:
        # liste les chaînes manquantes pour des pages données : python3 i18n.py --missing en page1 page2 ...
        l = sys.argv[2]; dic = load(l); want = sys.argv[3:]
        seen = []
        for rel, f in pages():
            if want and rel not in want: continue
            for s in strings(f.read_text(encoding="utf-8")):
                if s not in dic and s not in seen: seen.append(s)
        print(json.dumps(seen, ensure_ascii=False, indent=0))
    else:
        main()
