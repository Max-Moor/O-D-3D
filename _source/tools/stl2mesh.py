"""STL -> maillage compact (allégé) pour la visionneuse 3D du site.
Format : 'OD3M' | uint32 nv | uint32 ni | nv×3 int16 positions (normalisées ±32000) | nv uint8 classe | ni × uint16/uint32 indices.
Axes : x, y vertical (haut), z profondeur. Classes : 0 métal, 1 pièce intérieure mobile, 2 laiton, 3 volant, 4 ailettes."""
import sys, struct, numpy as np, scipy.sparse as sp, scipy.sparse.csgraph as cg, fast_simplification as fs
src, dst, target, mode = sys.argv[1], sys.argv[2], int(sys.argv[3]), (sys.argv[4] if len(sys.argv) > 4 else "plain")
b = open(src, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
a = np.frombuffer(b, dtype=np.uint8, count=n * 50, offset=84).reshape(n, 50)
tri = np.frombuffer(a[:, 12:48].tobytes(), dtype="<f4").reshape(n, 3, 3).astype(np.float64)
q = np.round(tri.reshape(-1, 3) * 1000).astype(np.int64)
u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(n, 3); V = u / 1000.0
g = sp.coo_matrix((np.ones(2 * n), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), shape=(len(u), len(u)))
nc, lab = cg.connected_components(g, directed=False); tl = lab[inv[:, 0]]
area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
comps = sorted(((area[tl == c].sum(), c) for c in range(nc)), reverse=True)
ratio = min(1.0, target / n)
P, C, I = [], [], []; off = 0
for rank, (ar, c) in enumerate(comps):
    f = inv[tl == c]; vid, f2 = np.unique(f, return_inverse=True); pts = V[vid]; f2 = f2.reshape(-1, 3)
    mn, mx = pts.min(0), pts.max(0)
    cls = 0
    if mode == "bristol":
        if rank == 0: cls = 4                                    # cylindre à ailettes
        elif rank in (1, 3): cls = 0                             # bloc moteur, carter
        elif mx[0] < -34.5: cls = 2                              # carburateur (laiton)
        elif mn[0] >= 29.5 and mx[0] <= 39.5: cls = 3            # volant moteur
        elif (mn >= [-35, -33, -26.5]).all() and (mx <= [21.5, 33, 102.5]).all(): cls = 1
    keep = max(ratio, min(1.0, 60 / len(f2)))
    if keep < 0.98 and len(f2) > 120:
        pts, f2 = fs.simplify(pts.astype(np.float32), f2.astype(np.int32), target_reduction=1 - keep)
    P.append(pts); C.append(np.full(len(pts), cls, np.uint8)); I.append(f2 + off); off += len(pts)
P = np.vstack(P); C = np.concatenate(C); I = np.vstack(I).astype(np.uint32)
P -= (P.min(0) + P.max(0)) / 2
P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1)                   # z (vertical) -> y
P = np.round(P / np.abs(P).max() * 32000).astype("<i2")
idx = I.astype("<u2") if len(P) < 65536 else I.astype("<u4")
open(dst, "wb").write(b"OD3M" + struct.pack("<II", len(P), I.size) + P.tobytes() + C.tobytes() + (b"\0" if len(P) % 2 else b"") + idx.tobytes())
print(dst, len(P), "sommets", len(I), "triangles", round((len(P) * 7 + idx.nbytes) / 1024), "ko", np.bincount(C))
