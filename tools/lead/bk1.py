import sys; sys.path.insert(0, "/home/user/Muskin/tools/art"); import library as LB, numpy as np, facade as FA
from collections import Counter
R = LB.make("library")
for n in ("books_full", "books_left", "books_heap", "secret_books"): print(n, R.alt.get(n), len(R.V.get(n, [])), [(g.tris, set(g.M.tolist())) for g in R.V.get(n, [])][:4])
g = R.V["books_full"][0]; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
for g in R.V["books_full"][:3]:
    n, l = cc(coo_matrix((np.ones(len(g.F) * 2), (np.r_[g.F[:, 0], g.F[:, 0]], np.r_[g.F[:, 1], g.F[:, 2]])), (len(g.V),) * 2), directed=False); print("comps", n, "tris", g.tris, "tris each", g.tris / n)
print([k for k, v in R.alt.items()])
F = FA.make("facade"); C = Counter()
for d in (F.L, F.V):
    for n, l in d.items():
        for g in l:
            for m, c in Counter(g.M.tolist()).items(): C[m, n] += c
print(sorted(C.items(), key=lambda q: -q[1])[:40])
