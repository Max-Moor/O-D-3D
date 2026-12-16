"""Moteur Bristol animé -> binaire indexé pour la visionneuse du site, à partir du STL complet (qualité d'origine, allégé).
Les pièces mobiles (vilebrequin+volant, bielle, piston) sont reconnues en comparant chaque corps du STL au découpage du
portfolio de Donovan (moteur.txt). Format 'OD3B' : 6 float32 bornes | 4 × (uint32 nb sommets, uint32 nb indices) |
pour chaque partie : sommets uint16 ×3 (quantifiés), [bourrage], indices uint16 (si < 65 536 sommets) ou uint32, chaque bloc aligné sur 4 octets."""
import sys, struct, base64, numpy as np, scipy.sparse as sp, scipy.sparse.csgraph as cg, fast_simplification as fs
from scipy.spatial import cKDTree
stl, ref, dst = sys.argv[1], sys.argv[2], sys.argv[3]
TARGET = [110000, 14000, 2000, 7000]
b = open(stl, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
t = np.frombuffer(np.frombuffer(b, np.uint8, n * 50, 84).reshape(n, 50)[:, 12:48].tobytes(), "<f4").reshape(n, 3, 3).astype(np.float64)
q = np.round(t.reshape(-1, 3) * 1000).astype(np.int64); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(n, 3); V = u / 1000
g = sp.coo_matrix((np.ones(2 * n), (np.r_[inv[:, 0], inv[:, 1]], np.r_[inv[:, 1], inv[:, 2]])), shape=(len(u), len(u)))
nc, lab = cg.connected_components(g, directed=False); tl = lab[inv[:, 0]]
d = base64.b64decode(open(ref).read().strip()); h = np.frombuffer(d[:24], "<f4"); cnt = np.frombuffer(d[24:40], "<u4"); off = 40; R = []
for k in range(4):
    m = int(cnt[k]) * 3; qq = np.frombuffer(d[off:off + m * 2], "<u2").reshape(-1, 3); off += m * 2; R.append(cKDTree(h[:3] + qq / 65535 * (h[3:] - h[:3])))
part = np.zeros(nc, int)
for c in range(nc):
    vs = V[np.unique(inv[tl == c])]; s = vs[::max(1, len(vs) // 200)]
    sc = np.array([np.median(tr.query(s)[0]) for tr in R]); k = int(np.argmin(sc))
    mn, mx = vs.min(0), vs.max(0)
    if abs(mn[0] + 4) < .2 and abs(mx[0] - 4) < .2 and mn[2] > 9 and mx[2] < 21 and mx[1] - mn[1] < 11: k = 2   # coussinet de bielle
    elif sc[k] > 1.0: k = 0
    part[c] = k
out_parts = []
for k in range(4):
    F = inv[part[tl] == k]; vid, F2 = np.unique(F, return_inverse=True); P = V[vid]; F2 = F2.reshape(-1, 3)
    if len(F2) > TARGET[k]: P, F2 = fs.simplify(P.astype(np.float32), F2.astype(np.int32), target_reduction=1 - TARGET[k] / len(F2), agg=4)
    out_parts.append((np.asarray(P, np.float64), np.asarray(F2, np.uint32)))
allp = np.vstack([p for p, _ in out_parts]); lo, hi = allp.min(0), allp.max(0)
buf = [b"OD3B", np.concatenate([lo, hi]).astype("<f4").tobytes()]
buf.append(np.array([x for p, f in out_parts for x in (len(p), f.size)], "<u4").tobytes())
for p, f in out_parts:
    vb = np.round((p - lo) / (hi - lo) * 65535).astype("<u2").tobytes()
    ib = f.astype("<u2" if len(p) < 65536 else "<u4").tobytes()
    buf.append(vb + (b"\0\0" if len(vb) % 4 else b"")); buf.append(ib + (b"\0\0" if len(ib) % 4 else b""))
open(dst, "wb").write(b"".join(buf))
print(dst, [len(f) for _, f in out_parts], "triangles", round(sum(len(x) for x in buf) / 1024), "ko")
