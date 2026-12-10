"""Convertit content/devis_tarifs.xlsx (fichier rempli par l'équipe) en content/devis_tarifs.json pour le devis instantané.
Usage : python3 tools/tarifs.py"""
import json, pathlib
from openpyxl import load_workbook
ROOT = pathlib.Path(__file__).resolve().parent.parent
wb = load_workbook(ROOT / "content/devis_tarifs.xlsx", data_only=True)
P = {r[0]: r[1] for r in wb["Paramètres"].iter_rows(min_row=2, values_only=True) if r[0]}
g = lambda k, d=0: P.get(k) if P.get(k) not in (None, "") else d
params = {"marge": g("Marge appliquée"), "frais": g("Frais de lancement par commande"), "min": g("Prix minimum par commande"),
          "fourchette": g("Largeur de la fourchette affichée", .15), "tva": g("Taux de TVA", .21), "htva": str(g("Prix affichés en", "HTVA")).upper() != "TVAC",
          "qmax": int(g("Quantité max. en devis automatique", 100)), "infill": g("Remplissage FDM par défaut", .2), "supports": g("Coef. supports / pertes FDM", 1.2),
          "delai": int(g("Délai standard", 5)), "express": g("Option express : supplément", 0),
          "hFDM": g("Manipulation par pièce FDM", 0), "hSLS": g("Manipulation par pièce SLS", 0), "hSLA": g("Manipulation par pièce résine", 0)}
mach = []
for r in wb["Machines"].iter_rows(min_row=2, values_only=True):
    if not r[1]: continue
    mach.append({"t": r[0], "n": r[1], "nb": r[2] or 1, "x": r[3] or 0, "y": r[4] or 0, "z": r[5] or 0, "h": r[6] or 0, "f": r[7] or 0, "v": r[8] or 1, "cm3": (r[11] if len(r) > 11 else None) or 0, "vz": (r[12] if len(r) > 12 else None) or 0})
def machines_for(t, txt):
    if "Funmat" in (txt or ""): return ["INTAMSYS Funmat HT"]
    if t == "FDM": return ["Bambu Lab H2C", "Bambu Lab X1C", "Prusa Core One", "Modix Big Meter"]
    return [m["n"] for m in mach if m["t"] == t]
NAMES = {"Résine (type à préciser)": "Résine standard ou Tough (ABS-like)", "Nylon PA12 série": "Nylon PA12 (série)"}

# catégorie, propriétés, couleurs et usage de chaque matière (pour les filtres du devis instantané)
INFO = {
 "PLA": ("std", ["details"], "Prototypes visuels, maquettes et pièces d'aspect"),
 "PETG": ("std", ["chocs", "chimique"], "Pièces fonctionnelles du quotidien et boîtiers"),
 "ABS": ("std", ["chaleur", "chocs"], "Boîtiers et pièces techniques résistantes"),
 "ASA": ("std", ["ext", "chaleur", "chocs"], "Pièces d'extérieur exposées au soleil et à la pluie"),
 "TPU": ("flex", ["flexible", "chocs"], "Joints, amortisseurs et mors doux"),
 "PA12-CF (fibre de carbone)": ("tech", ["renforce", "chaleur"], "Gabarits, supports et pièces mécaniques rigides"),
 "PA12-GF (fibre de verre)": ("tech", ["renforce", "chaleur"], "Pièces structurelles rigides et stables"),
 "Polypropylène (PP)": ("tech", ["chimique"], "Pièces légères résistantes aux produits chimiques"),
 "PPS-CF": ("hp", ["chaleur", "chimique", "renforce", "ignifuge"], "Pièces techniques en environnement chaud ou chimique"),
 "PA11 Rilsan (filament)": ("tech", ["chocs", "chimique"], "Pièces résistantes aux chocs et à la fatigue"),
 "PEEK": ("hp", ["chaleur", "chimique", "ignifuge"], "Pièces haute température pour l'industrie"),
 "PEKK": ("hp", ["chaleur", "chimique", "ignifuge"], "Alternative au PEEK, très résistante à la chaleur"),
 "ULTEM PEI 9085": ("hp", ["chaleur", "ignifuge"], "Pièces ignifugées pour l'aéronautique et le ferroviaire"),
 "Nylon PA12 gris": ("nylon", ["chocs", "chimique"], "Pièces fonctionnelles aux formes complexes"),
 "Nylon PA12 (série)": ("nylon", ["chocs", "chimique"], "Petites et moyennes séries de pièces fonctionnelles"),
 "Ultrasint PA11": ("nylon", ["chocs"], "Clips et pièces soumises aux chocs"),
 "Ultrasint PA11 CF": ("nylon", ["renforce"], "Pièces rigides et légères"),
 "Ultrasint PA11 ESD": ("nylon", ["esd"], "Pièces pour l'électronique, sans décharge statique"),
 "PA12 chargé verre": ("nylon", ["renforce", "chaleur"], "Pièces rigides et stables à la chaleur"),
 "PA2210 FR": ("nylon", ["ignifuge"], "Pièces ignifugées et boîtiers électriques"),
 "PA12 grade alimentaire": ("nylon", ["alimentaire"], "Pièces en contact avec les aliments"),
 "Ultrasint TPU 88A": ("flex", ["flexible"], "Pièces souples aux formes complexes"),
 "Résine standard ou Tough (ABS-like)": ("resine", ["details"], "Maquettes, figurines et pièces lisses très détaillées"),
 "Inox 316L": ("metal", ["chaleur", "chimique"], "Petites pièces en métal aux formes complexes"),
 "Aluminium": ("metal", [], "Pièces légères et précises"),
 "Laiton": ("metal", [], "Pièces techniques et décoratives, raccords"),
 "Cuivre": ("metal", ["conducteur"], "Pièces conductrices"),
 "Bronze": ("metal", ["frottement"], "Bagues et pièces de frottement"),
 "Titane": ("metal", ["chaleur", "chimique"], "Pièces légères et très résistantes"),
 "POM": ("tech", ["frottement"], "Engrenages, bagues et pièces de glissement"),
 "Ertalon": ("tech", ["frottement"], "Pièces d'usure, galets et engrenages"),
}
# couleurs brutes disponibles à l'achat (codes affichés en pastilles sur le devis instantané)
CL = {
 "PLA": "noir blanc gris argent rouge bleu vert jaune orange violet rose marron beige or cuivre bronze ivoire pastel fluo translucide",
 "PETG": "noir blanc gris argent rouge bleu vert jaune orange violet rose marron or translucide pastel fluo",
 "ABS": "noir blanc gris argent rouge bleu vert jaune orange violet rose marron beige ivoire or",
 "ASA": "noir blanc gris anthracite rouge bleu vert jaune orange marron sable ivoire argent",
 "TPU": "noir blanc gris rouge bleu vert jaune orange violet rose marron translucide fluo",
 "Polypropylène (PP)": "naturel noir blanc gris anthracite graphite bleu vert rouge orange jaune rosepastel lilas marron",
 "PA11 Rilsan (filament)": "naturel noir", "PA12-CF (fibre de carbone)": "noir",
 "PA12-GF (fibre de verre)": "noir naturel rouge orange jaune vertclair blanc", "PPS-CF": "noir anthrmet",
 "PEEK": "naturel noir gris", "PEKK": "naturel noir", "ULTEM PEI 9085": "ambre noir grisclair",
 "Nylon PA12 gris": "gris", "Nylon PA12 (série)": "blanc", "Ultrasint PA11": "blanc blanccasse", "Ultrasint PA11 CF": "noir",
 "Ultrasint PA11 ESD": "noir", "PA12 chargé verre": "blanc gris", "PA2210 FR": "blanc", "PA12 grade alimentaire": "bleu", "Ultrasint TPU 88A": "blanc",
 "Résine standard ou Tough (ABS-like)": "blanc noir gris translucide peau bleu rouge vert jaune orange violet rose turquoise marron",
 "Inox 316L": "acier", "Aluminium": "alu", "Laiton": "laiton", "Cuivre": "cuivrem", "Bronze": "bronzem", "Titane": "titane",
 "POM": "blanc noir bleu rouge jaune vert gris", "Ertalon": "ivoire noir bleu vert brunroux gris"}
GRP = {"noir": "noir", "blanc": "blanc", "blanccasse": "blanc", "gris": "gris", "grisclair": "gris", "anthracite": "gris", "graphite": "gris",
       "naturel": "naturel", "beige": "naturel", "sable": "naturel", "ivoire": "naturel", "peau": "naturel", "ambre": "naturel", "translucide": "translucide",
       "rouge": "rouge", "bleu": "bleu", "turquoise": "bleu", "vert": "vert", "vertclair": "vert", "jaune": "jaune", "orange": "orange", "violet": "violet", "lilas": "violet",
       "rose": "rose", "rosepastel": "rose", "marron": "marron", "brunroux": "marron", "pastel": "special", "fluo": "special",
       "argent": "metal", "or": "metal", "cuivre": "metal", "bronze": "metal", "anthrmet": "metal", "acier": "metal", "alu": "metal", "laiton": "metal", "cuivrem": "metal", "bronzem": "metal", "titane": "metal"}
import re as _re
def colors(c):
    c = (c or "").lower(); out = []
    for k, rx in (("noir", r"noir"), ("blanc", r"blanc"), ("gris", r"gris"), ("naturel", r"naturel|beige"), ("translucide", r"translucide"), ("couleurs", r"couleurs|ambre"), ("brut", r"brut|acier")):
        if _re.search(rx, c): out.append(k)
    return out
mats = []
for r in wb["Matières"].iter_rows(min_row=2, values_only=True):
    if not r[1] or str(r[1]).startswith("EXEMPLE"): continue
    show = (r[3] or "").strip()
    if show == "Non": continue
    mats.append({"t": r[0], "n": NAMES.get(r[1], r[1]), "m": machines_for(r[0], r[2]), "auto": show == "Oui", "kg": r[4] or 0, "d": r[5] or 1,
                 "p": r[7] or 0, "k": r[8] or 1, "c": r[9] or "", "j": int(r[10] or 0)})
    _i = INFO.get(mats[-1]["n"], ("tech", [], ""))
    _cl = CL.get(mats[-1]["n"], "").split()
    mats[-1].update({"cat": _i[0], "pr": _i[1], "u": _i[2], "cl": _cl, "co": list(dict.fromkeys(GRP[x] for x in _cl))})
rem = sorted([(int(r[0]), r[1] or 0) for r in wb["Remises quantité"].iter_rows(min_row=2, values_only=True) if r[0]], reverse=True)
out = {"params": params, "machines": mach, "mats": mats, "remises": rem}
(ROOT / "content/devis_tarifs.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(mats), "matières,", len(mach), "machines")
