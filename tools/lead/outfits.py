import sys; sys.path.insert(0, "/home/user/Muskin/tools/art")
import mh, numpy as np
b = mh.Body(1., 35., height=.6)
for n in sys.argv[1:]:
    d = b.wear(n); l = mh.loose(d["F"], len(d["V"])); print(n, len(d["F"]), d["tex"].keys(), d.get("name"))
    for p in range(l.max() + 1):
        F = d["F"][l == p]; V = d["V"][np.unique(F)]; print("   ", p, len(F), V.min(0).round(2), V.max(0).round(2))
