import sys, json; sys.path.insert(0, "/home/user/Muskin/tools/art"); import dollhouse as D, importlib, dressing as DM, numpy as np
B = json.load(open("/home/user/Muskin/src/data/mat/base.json"))
for n, (mod, fn, box, s, _, gr) in D.ROOMS.items():
    R = fn(importlib.import_module(mod), DM); T = {}
    for nd, l in list(R.V.items()) + list(R.L.items()):
        for g in l:
            for m in set(g.M.tolist()):
                b = m.split("@")[0]
                if "glow" in B.get(b, {}) or B.get(b, {}).get("kind") in ("glass", "window", "shaft", "decal") or "screen" in b or "screen" in nd: k = g.M == m; c = g.V[g.F[k]].reshape(-1, 3); T.setdefault((nd, m), []).append((int(k.sum()), c.min(0).round(1).tolist(), c.max(0).round(1).tolist()))
    print("==", n, "flames", len(R.meta.get("flames", [])), "frames", [k for k in R.meta if k not in ("col", "floor")]); 
    for k, v in T.items(): print("  ", k, len(v), sum(q[0] for q in v), v[0][1:])
