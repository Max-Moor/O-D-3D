"""Convertit un STL en nuage de points compact pour la visionneuse de l'accueil.
Sortie binaire : uint32 N, puis N × (int16 x, int16 y, int16 z), puis N × uint8 drapeau (1 = pièce intérieure).
Axes de sortie : x horizontal, y vertical (vers le bas), z profondeur ; coordonnées normalisées ×10000."""
import sys, struct, numpy as np, scipy.sparse as sp, scipy.sparse.csgraph as cg
src, dst, total = sys.argv[1], sys.argv[2], int(sys.argv[3])
mode = sys.argv[4] if len(sys.argv) > 4 else "plain"
b = open(src, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
a = np.frombuffer(b, dtype=np.uint8, count=n * 50, offset=84).reshape(n, 50)
v = np.frombuffer(a[:, 12:48].tobytes(), dtype="<f4").reshape(n, 3, 3).astype(np.float64)
area = 0.5 * np.linalg.norm(np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]), axis=1)
flag_t = np.zeros(n, dtype=np.uint8)
if mode == "bristol":
    q = np.round(v.reshape(-1, 3) * 1000).astype(np.int64)
    u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(n, 3)
    g = sp.coo_matrix((np.ones(2 * n), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), shape=(len(u), len(u)))
    nc, lab = cg.connected_components(g, directed=False); tl = lab[inv[:, 0]]
    comps = []
    for c in range(nc):
        m = tl == c; p = v[m].reshape(-1, 3); comps.append((area[m].sum(), c, p.min(0), p.max(0)))
    comps.sort(key=lambda r: -r[0])
    shells = {comps[i][1] for i in (0, 1, 3)}          # cylindre à ailettes, bloc moteur, carter d'huile
    lo, hi = np.array([-35, -33, -26.5]), np.array([21.5, 33, 102.5])
    for ar, c, mn, mx in comps:
        if c in shells: continue
        if (mn >= lo).all() and (mx <= hi).all(): flag_t[tl == c] = 1   # pièces logées dans le moteur
# échantillonnage proportionnel à la surface, avec un minimum pour les petites pièces intérieures
w = area.copy(); w[flag_t == 1] *= 2.2
cnt = np.random.default_rng(7).multinomial(total, w / w.sum())
idx = np.repeat(np.arange(n), cnt)
r = np.random.default_rng(3); r1 = np.sqrt(r.random(len(idx))); r2 = r.random(len(idx))
t = v[idx]; pts = t[:, 0] * (1 - r1)[:, None] + t[:, 1] * (r1 * (1 - r2))[:, None] + t[:, 2] * (r1 * r2)[:, None]
fl = flag_t[idx]
c = (pts.min(0) + pts.max(0)) / 2; pts -= c
up = 2 if (np.ptp(pts[:, 2]) >= np.ptp(pts[:, 1]) * 0.6 and mode == "bristol") else 2
# sortie : x, y = -z (vertical vers le bas), z = y (profondeur)
out = np.stack([pts[:, 0], -pts[:, 2], pts[:, 1]], 1)
out /= np.abs(out).max() / 1.05
qv = np.round(out * 10000).astype("<i2")
open(dst, "wb").write(struct.pack("<I", len(qv)) + qv.tobytes() + fl.astype(np.uint8).tobytes())
print(dst, len(qv), "pts", int(fl.sum()), "intérieurs", round(len(qv) * 7 / 1024), "ko")
