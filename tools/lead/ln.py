import sys; sys.path.insert(0, "/home/user/Muskin/tools/art"); import landing as LD, kitchen as KT, dressing as DR, dining as DI, numpy as np
def show(R, x0, y0, x1, y1, z0=-9):
    for d in (R.L, R.V):
        for n, l in d.items():
            for i, g in enumerate(l):
                lo, hi = g.V.min(0), g.V.max(0); c = (lo + hi) / 2
                if x0 < c[0] < x1 and y0 < c[1] < y1 and lo[2] > z0 and (hi - lo)[:2].max() < 3: print("  ", n, i, g.tris, sorted(set(g.M.tolist()))[:3], lo.round(2).tolist(), hi.round(2).tolist())
print("landing"); show(LD.make("landing"), -2.6, .5, 1.9, 2.6, 5); print("kitchen"); show(DR.kitchen(KT.make("kitchen")), -3.2, 0, 3.2, .9, -1)
