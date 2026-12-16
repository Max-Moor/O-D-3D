"""Moteur Bristol animé (4 parties : bâti, vilebrequin+volant, bielle, piston) -> binaire compact pour le site.
Source : moteur.txt du portfolio de Donovan (même découpage). Le bâti est allégé ; les pièces mobiles restent intactes.
Format : 6 float32 (min xyz, max xyz) | 4 uint32 (triangles par partie) | positions uint16 quantifiées (triangles non indexés)."""
import sys, base64, numpy as np, fast_simplification as fs
src, dst, target = sys.argv[1], sys.argv[2], int(sys.argv[3])
u = base64.b64decode(open(src).read().strip())
h = np.frombuffer(u[:24], "<f4"); cnt = np.frombuffer(u[24:40], "<u4"); off = 40; parts = []
for g in range(4):
    n = int(cnt[g]) * 3; q = np.frombuffer(u[off:off + n * 2], "<u2").reshape(-1, 3); off += n * 2
    parts.append((h[:3] + q / 65535 * (h[3:] - h[:3])).reshape(-1, 3, 3))
def weld(t):
    k = np.round(t.reshape(-1, 3) * 200).astype(np.int64); uq, first, inv = np.unique(k, axis=0, return_inverse=True, return_index=True)
    return t.reshape(-1, 3)[first], inv.reshape(-1, 3)
V, F = weld(parts[0]); keep = target / len(F)
v2, f2 = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=1 - keep)
parts[0] = v2[f2]
allp = np.vstack([p.reshape(-1, 3) for p in parts]); lo, hi = allp.min(0), allp.max(0)
out = [np.concatenate([lo, hi]).astype("<f4").tobytes(), np.array([len(p) for p in parts], "<u4").tobytes()]
for p in parts: out.append(np.round((p.reshape(-1, 3) - lo) / (hi - lo) * 65535).astype("<u2").tobytes())
open(dst, "wb").write(b"".join(out)); print(dst, [len(p) for p in parts], round(sum(len(x) for x in out) / 1024), "ko")
