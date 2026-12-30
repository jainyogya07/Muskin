import sys, time; sys.path.insert(0, "/home/user/Muskin/tools/art"); import dollhouse as D, mini as MI, numpy as np
R, it = D.make("dollhouse"); a = []; 
for g, n, d in it: t = g.V[g.F]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; a.append((ar.sum() * d * d, g.tris, ar.sum() / g.tris, g.M[0], n))
A = np.array([[x[0], x[1], x[2]] for x in a])
for th in (.002, .005, .01, .02, .05, .1): k = A[:, 2] > th; print(th, "big pieces", k.sum(), "tris", int(A[k, 1].sum()), "area", A[k, 0].sum().round(), "| small tris", int(A[~k, 1].sum()), "area", A[~k, 0].sum().round())
