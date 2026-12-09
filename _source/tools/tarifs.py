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
mats = []
for r in wb["Matières"].iter_rows(min_row=2, values_only=True):
    if not r[1] or str(r[1]).startswith("EXEMPLE"): continue
    show = (r[3] or "").strip()
    if show == "Non": continue
    mats.append({"t": r[0], "n": NAMES.get(r[1], r[1]), "m": machines_for(r[0], r[2]), "auto": show == "Oui", "kg": r[4] or 0, "d": r[5] or 1,
                 "p": r[7] or 0, "k": r[8] or 1, "c": r[9] or "", "j": int(r[10] or 0)})
rem = sorted([(int(r[0]), r[1] or 0) for r in wb["Remises quantité"].iter_rows(min_row=2, values_only=True) if r[0]], reverse=True)
out = {"params": params, "machines": mach, "mats": mats, "remises": rem}
(ROOT / "content/devis_tarifs.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(mats), "matières,", len(mach), "machines")
