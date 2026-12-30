import sys; sys.path.insert(0, "/home/user/Muskin/tools/art"); sys.argv = ["x"]
import bpy, numpy as np
import os
exec(open("/home/user/Muskin/tools/art/teeno.py").read().split("# ---- one skeleton")[0].replace('OUT = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else "."; RAW = os.path.dirname(os.path.abspath(OUT))', 'RAW = "/tmp/claude-0/s/544605272764/scratchpad/raw"'))
for m in ("suit", "linen", "shard", "brass", "coat"):
    q = FH.P[m]; b = FH.main(m); l = comps(q); c = q["P"][q["F"]]
    print(m, "islands", l.max() + 1)
    for i in np.argsort(-np.bincount(l))[:14]:
        k = l == i; p = c[k].reshape(-1, 3); n = b[q["F"][k][:, 0]]; u, ct = np.unique(n, return_counts=True)
        print("  ", int(k.sum()), np.round(p.min(0), 2), np.round(p.max(0), 2), dict(zip(u[np.argsort(-ct)][:4].tolist(), ct[np.argsort(-ct)][:4].tolist())))
for m in ("wood_raw", "iron", "linen"):
    q = CA.P[m]; b = CA.main(m); n = b[q["F"][:, 0]]
    print("CA", m, {k: int((n == k).sum()) for k in np.unique(n) if k.startswith("h")})
print("deck pieces near horse poles"); q = CA.cut("iron", lambda b, c: b == "deck"); l = comps(q); c = q["P"][q["F"]]
for i in np.argsort(-np.bincount(l))[:10]:
    p = c[l == i].reshape(-1, 3); print("  ", int((l == i).sum()), np.round(p.min(0), 2), np.round(p.max(0), 2))
