import sys, time; sys.path.insert(0, "/home/user/Muskin/tools/art"); import dollhouse as D, mini as MI, numpy as np
gs = [g for n in D.ROOMS for g in D.cached(n, None)["p"]]; k = np.cumsum([0] + [len(g.V) for g in gs]); P = np.concatenate([g.V for g in gs]); F = np.concatenate([g.F + a for g, a in zip(gs, k)])
holes = [(X - w * D.ROOMS[n][3] / 2, Z, X + w * D.ROOMS[n][3] / 2, Z + h * D.ROOMS[n][3]) for n, (w, h) in D.OPEN.items() for X, Z in [D.ROOMS[n][4]]]
eyes = [(x, y, z) for y in (-6, -10, -18, -34) for x in (-20, -11, -5, 0, 5, 11, 20) for z in (.5, 4, 7.5, 12, 22, 34)]; t = time.time(); ok = MI.seen(P, F, holes, eyes[:2]); print(time.time() - t); t = time.time(); ok = MI.seen(P, F, holes, eyes); print(len(eyes), "eyes", time.time() - t, "of", len(F), "seen", ok.sum())
