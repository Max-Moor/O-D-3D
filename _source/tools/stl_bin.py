"""STL -> binaire compact à une partie (même format que moteur-bristol.bin) pour la visionneuse 3D."""
import sys, struct, numpy as np, fast_simplification as fs
src, dst, target = sys.argv[1], sys.argv[2], int(sys.argv[3])
b = open(src, "rb").read(); n = struct.unpack("<I", b[80:84])[0]
t = np.frombuffer(np.frombuffer(b, np.uint8, n * 50, 84).reshape(n, 50)[:, 12:48].tobytes(), "<f4").reshape(n, 3, 3)
k = np.round(t.reshape(-1, 3) * 200).astype(np.int64); uq, first, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
V, F = t.reshape(-1, 3)[first], inv.reshape(-1, 3)
if len(F) > target: V, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=1 - target / len(F))
p = V[F].reshape(-1, 3); lo, hi = p.min(0), p.max(0)
open(dst, "wb").write(np.concatenate([lo, hi]).astype("<f4").tobytes() + np.array([len(F), 0, 0, 0], "<u4").tobytes()
                      + np.round((p - lo) / (hi - lo) * 65535).astype("<u2").tobytes())
print(dst, len(F), "triangles")
