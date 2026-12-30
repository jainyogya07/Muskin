import sys, time; sys.path.insert(0, "/home/user/Muskin/tools/art"); import dollhouse as D, mini as MI, numpy as np
T = {}
def fake(R, W, say):
    for g, n, d in W:
        t = g.V[g.F]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; c = g.V.mean(0); k = n
        if n == "house":
            k = "out" if d == .62 else "board/other"
            for r, (_, _, _, s, (X, Z), _) in D.ROOMS.items():
                w, h = D.OPEN[r]
                if d == 1. and abs(c[0] - X) < w * s / 2 + .1 and Z - .15 < c[2] < Z + h * s + .15 and c[1] > -.1: k = r
        q = T.setdefault(k, [0, 0, 0, 0]); q[0] += ar.sum() * d * d; q[1] += g.tris
        if ar.mean() * d * d > .0075: q[2] += ar.sum() * d * d; q[3] += g.tris
        T.setdefault(("m", g.M[0]), [0, 0, 0, 0])[2] += ar.sum() * d * d if ar.mean() * d * d > .0075 else 0
D.pack = fake; D.make("dollhouse")
for k, v in T.items():
    if isinstance(k, str): print(k, [round(float(x), 1) for x in v])
print(sorted([(round(float(v[2])), k[1]) for k, v in T.items() if not isinstance(k, str)], reverse=True)[:24])
