import sys, time; sys.path.insert(0, "/home/user/Muskin/tools/art"); import os; os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np, importlib, mini
t = time.time(); m, n, dress, err = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); box = [float(x) for x in sys.argv[5].split(",")]
M = importlib.import_module(m); R = M.make(n) if hasattr(M, "make") else M.bedroom(n[-1])
if dress != "-": import dressing as DM; R = getattr(DM, dress)(R)
print("built", round(time.time() - t, 1)); P = mini.pieces(R, box); print("pieces", len(P), "tris", sum(g.tris for g in P)); t = time.time(); Q = mini.shrink(P, err); print("mini", len(Q), "tris", sum(g.tris for g in Q), round(time.time() - t, 1)); T = {}
for g in Q: T[g.M[0]] = T.get(g.M[0], 0) + g.tris
print(sorted(T.items(), key=lambda q: -q[1])[:16]); print({k: [round(float(x), 2) for x in l["pos"]] + [l["kind"], round(float(l["power"]), 1), l["group"]] for k, l in enumerate(R.lights) if l.get("pos") is not None})
