# Production Cloudflare Pages : garde exactement les URL du site Wix (sans barre finale).
# /services/impression-3d-sls/index.html  ->  /services/impression-3d-sls.html  (servie à /services/impression-3d-sls)
# Les liens relatifs sont réécrits en liens absolus, les redirections 301 sont mises à jour.
import re, posixpath, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "dist"
CANON = re.compile(r'<link rel="canonical" href="https?://[^/"]+(/[^"]*)"')
SKIP = ("http:", "https:", "//", "mailto:", "tel:", "#", "data:", "javascript:", "{", "'")

pages = {}                       # ancien chemin "/a/b/" -> nouveau "/a/b"
for f in OUT.rglob("index.html"):
    rel = f.relative_to(OUT).as_posix()
    if rel == "index.html" or rel.startswith("static/"):
        continue
    t = f.read_text(encoding="utf-8")
    if 'http-equiv="refresh"' in t:
        continue
    m = CANON.search(t)
    if not m:
        continue
    canon = urllib.parse.unquote(m.group(1))
    old = "/" + rel[:-len("index.html")]
    if canon.endswith("/") or canon.rstrip("/") != old.rstrip("/"):
        continue
    pages[old] = old.rstrip("/")

def fix_url(v, base):
    if not v or v.startswith(SKIP):
        return v
    path, sep, tail = re.match(r"([^?#]*)([?#]?)(.*)", v).groups()
    if not path:
        return v
    absp = path if path.startswith("/") else posixpath.normpath(posixpath.join(base, path))
    if path.endswith("/") and not absp.endswith("/"):
        absp += "/"
    key = urllib.parse.unquote(absp)
    if key.endswith("/index.html"):
        key = key[:-len("index.html")]
    if key in pages:
        absp = urllib.parse.quote(pages[key])
    elif not absp.startswith("/"):
        absp = "/" + absp
    return absp + sep + tail

ATTR = re.compile(r'\b(href|src|poster|action|data-href|data-src)="([^"]*)"')
SRCSET = re.compile(r'\bsrcset="([^"]*)"')
SCRIPT = re.compile(r'(<script(?![^>]*application/ld\+json)[^>]*>)(.*?)(</script>)', re.S)
JSSTR = re.compile(r'''(["'])(\.\.?/[^"']*)\1''')

moved = 0
for f in list(OUT.rglob("*.html")):
    rel = f.relative_to(OUT).as_posix()
    if rel.startswith("static/"):
        continue
    base = "/" + posixpath.dirname(rel) + "/" if "/" in rel else "/"
    t = f.read_text(encoding="utf-8")
    t = ATTR.sub(lambda m: f'{m.group(1)}="{fix_url(m.group(2), base)}"', t)
    t = SRCSET.sub(lambda m: 'srcset="' + ", ".join(
        " ".join([fix_url(p.strip().split(" ")[0], base)] + p.strip().split(" ")[1:]) for p in m.group(1).split(",")) + '"', t)
    t = SCRIPT.sub(lambda m: m.group(1) + JSSTR.sub(lambda s: s.group(1) + fix_url(s.group(2), base) + s.group(1), m.group(2)) + m.group(3), t)
    key = "/" + rel[:-len("index.html")] if rel.endswith("index.html") else None
    if key in pages:
        f.unlink()
        (OUT / (pages[key].lstrip("/") + ".html")).write_text(t, encoding="utf-8")
        try:
            f.parent.rmdir()
        except OSError:
            pass
        moved += 1
    else:
        f.write_text(t, encoding="utf-8")

# redirections : cibles sans barre finale + ancienne forme avec barre -> forme sans barre
rf = OUT / "_redirects"
if rf.exists():
    lines, seen = [], set()
    for line in rf.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            lines.append(line); continue
        s, d, code = line.split()
        d = pages.get(urllib.parse.unquote(d), d)
        if urllib.parse.unquote(s) in pages:     # une vraie page : jamais redirigée
            continue
        if s not in seen:
            seen.add(s); lines.append(f"{s} {d} {code}")
    for old, new in sorted(pages.items()):
        for s in dict.fromkeys((old, urllib.parse.quote(old))):
            if s not in seen:
                seen.add(s); lines.append(f"{s} {urllib.parse.quote(new)} 301")
    rf.write_text("\n".join(lines) + "\n", encoding="utf-8")
    n = sum(1 for l in lines if l and not l.startswith("#"))
    print(f"cfprod: {moved} pages en URL sans barre · _redirects {n} lignes (limite 2000)")

# images : sert la version WebP (bien plus légère) quand elle existe à côté du PNG/JPG
IMG = re.compile(r'(\b(?:src|data-full|srcset)="[^"]*?)(/static/img/[^"\s,]+?)\.(png|jpe?g)')
def webp(m):
    w = OUT / (m.group(2).lstrip("/") + ".webp")
    return m.group(1) + m.group(2) + (".webp" if w.exists() else "." + m.group(3))
nw = 0
for f in OUT.rglob("*.html"):
    if f.relative_to(OUT).as_posix().startswith("static/"):
        continue
    t = f.read_text(encoding="utf-8"); t2 = IMG.sub(webp, t)
    if t2 != t:
        f.write_text(t2, encoding="utf-8"); nw += 1
print(f"cfprod: WebP servi sur {nw} pages")
