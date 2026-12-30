import sys; sys.path.insert(0, "/home/user/Muskin/tools/art"); import os; os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np, importlib
M = importlib.import_module(sys.argv[1]); R = M.make(sys.argv[2]) if hasattr(M, "make") else getattr(M, sys.argv[3])(*eval(sys.argv[4]))
for d in (R.L, R.V):
    for n, l in d.items(): V = np.concatenate([g.V for g in l]); print(n, len(l), sum(g.tris for g in l), V.min(0).round(2), V.max(0).round(2), "alt", R.alt.get(n), R.origin.get(n))
