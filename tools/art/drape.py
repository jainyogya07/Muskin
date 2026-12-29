"""Cloth on a body: position based, small steps. It touches itself and the body (a signed distance on a grid). Used for the sari of the old woman"""
import numpy as np, time
from numba import njit
from scipy.spatial import cKDTree
mm = np.linalg.norm


def vnormals(V, F):
    t = V[F]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n = np.zeros_like(V); [np.add.at(n, F[:, i], f) for i in range(3)]; return n / np.maximum(mm(n, axis=1, keepdims=True), 1e-12)


def field(V, F, cell=.012, pad=.08):
    """signed distance to a surface, outside is +"""
    lo = V.min(0) - pad; n = np.ceil((V.max(0) + pad - lo) / cell).astype(int) + 1; t = V[F]; N = vnormals(V, F)[F]; ar = mm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; k = np.clip(np.ceil(ar / (cell * .45) ** 2), 1, 400).astype(int); i = np.repeat(np.arange(len(F)), k); r = np.random.default_rng(1); a, b = np.sqrt(r.random(len(i))), r.random(len(i)); w = np.stack([1 - a, a * (1 - b), a * b], 1); P = (t[i] * w[..., None]).sum(1); Q = (N[i] * w[..., None]).sum(1)
    G = np.stack(np.meshgrid(*[lo[q] + np.arange(n[q]) * cell for q in range(3)], indexing="ij"), -1).reshape(-1, 3); d, j = cKDTree(P).query(G, k=5, workers=-1); s = np.sign((((G[:, None] - P[j]) * Q[j]).sum(-1) / (d + 1e-4)).sum(1)); return lo, cell, (d[:, 0] * s).reshape(n).astype(np.float32)


def grid(nu, nv, du, dv, closeu=False, k0=0, shear=2e-5, bend=6e-4):
    """edges of a piece of cloth nu x nv: (i, j, rest length, softness)"""
    I = lambda i, j: k0 + j * nu + (i % nu if closeu else i); E = []; mu = nu if closeu else nu - 1
    for j in range(nv):
        for i in range(mu): E.append((I(i, j), I(i + 1, j), du, 0.))
    for j in range(nv - 1):
        for i in range(nu): E.append((I(i, j), I(i, j + 1), dv, 0.))
    for j in range(nv - 1):
        for i in range(mu): E += [(I(i, j), I(i + 1, j + 1), np.hypot(du, dv), shear), (I(i + 1, j), I(i, j + 1), np.hypot(du, dv), shear)]
    for j in range(nv):
        for i in range(nu if closeu else nu - 2): E.append((I(i, j), I(i + 2, j), 2 * du, bend))
    for j in range(nv - 2):
        for i in range(nu): E.append((I(i, j), I(i, j + 2), 2 * dv, bend))
    return E


@njit(cache=True, fastmath=True)
def near(P, n, cell, cap, lo, D, skip):
    hd = np.full(D[0] * D[1] * D[2], -1, np.int32); nx = np.full(n, -1, np.int32); out = np.full((n, cap), -1, np.int32); c = np.zeros(n, np.int32); g = np.zeros((n, 3), np.int64)
    for i in range(n):
        for k in range(3): g[i, k] = min(max(int((P[i, k] - lo[k]) / cell), 0), D[k] - 1)
        h = (g[i, 0] * D[1] + g[i, 1]) * D[2] + g[i, 2]; nx[i] = hd[h]; hd[h] = i
    for i in range(n):
        for a in range(max(g[i, 0] - 1, 0), min(g[i, 0] + 2, D[0])):
            for b in range(max(g[i, 1] - 1, 0), min(g[i, 1] + 2, D[1])):
                for e in range(max(g[i, 2] - 1, 0), min(g[i, 2] + 2, D[2])):
                    j = hd[(a * D[1] + b) * D[2] + e]
                    while j >= 0:
                        if j > i and c[i] < cap and not (skip[i, 0] == skip[j, 0] and abs(skip[i, 1] - skip[j, 1]) < 2 and abs(skip[i, 2] - skip[j, 2]) < 2):
                            d = P[i] - P[j]
                            if d[0] * d[0] + d[1] * d[1] + d[2] * d[2] < cell * cell: out[i, c[i]] = j; c[i] += 1
                        j = nx[j]
    return out, c


@njit(cache=True, fastmath=True)
def frame(P, V, w, T, pk, EI, ER, EA, sub, h, damp, grav, th, nb, nc, lo, cell, D, skin, fric, its):
    """one picture: T = where the pinned points want to be, pk = how strongly (0..1)"""
    n = len(P); X = np.empty((n, 3)); nx, ny, nz = D.shape; g = np.exp(-damp * h)
    for s in range(sub):
        for q in range(n):
            for k in range(3): X[q, k] = P[q, k]
            if w[q] > 0:
                V[q, 2] -= grav * h
                for k in range(3): V[q, k] *= g; P[q, k] += V[q, k] * h
            if pk[q] > 0:
                for k in range(3): P[q, k] += (T[q, k] - P[q, k]) * pk[q]
        for it in range(its):
            for e in range(len(EI)):
                i, j = EI[e, 0], EI[e, 1]; a = EA[e] / (h * h)
                if it > 0 and a > 0: continue
                d0, d1, d2 = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1], P[i, 2] - P[j, 2]; l = np.sqrt(d0 * d0 + d1 * d1 + d2 * d2) + 1e-12; ww = w[i] + w[j]
                if ww == 0: continue
                k = (l - ER[e]) / l / (ww + a); u, v = w[i] * k, w[j] * k; P[i, 0] -= d0 * u; P[i, 1] -= d1 * u; P[i, 2] -= d2 * u; P[j, 0] += d0 * v; P[j, 1] += d1 * v; P[j, 2] += d2 * v
        for i in range(n):
            for c in range(nc[i]):
                j = nb[i, c]; d0, d1, d2 = P[i, 0] - P[j, 0], P[i, 1] - P[j, 1], P[i, 2] - P[j, 2]; l2 = d0 * d0 + d1 * d1 + d2 * d2
                if l2 < th * th and l2 > 1e-14:
                    l = np.sqrt(l2); ww = w[i] + w[j]
                    if ww == 0: continue
                    k = (th - l) / l * .6 / ww; d0 *= k; d1 *= k; d2 *= k; P[i, 0] += d0 * w[i]; P[i, 1] += d1 * w[i]; P[i, 2] += d2 * w[i]; P[j, 0] -= d0 * w[j]; P[j, 1] -= d1 * w[j]; P[j, 2] -= d2 * w[j]
        for q in range(n):
            if w[q] == 0: continue
            f0, f1, f2 = (P[q, 0] - lo[0]) / cell, (P[q, 1] - lo[1]) / cell, (P[q, 2] - lo[2]) / cell; a, b, c = int(f0), int(f1), int(f2)
            if 0 < a < nx - 2 and 0 < b < ny - 2 and 0 < c < nz - 2:
                u, v, t = f0 - a, f1 - b, f2 - c; d = 0.; G0 = 0.; G1 = 0.; G2 = 0.
                for i in range(2):
                    for j in range(2):
                        for k in range(2):
                            m = (u if i else 1 - u) * (v if j else 1 - v) * (t if k else 1 - t); x, y, z = a + i, b + j, c + k; d += m * D[x, y, z]; G0 += m * (D[x + 1, y, z] - D[x - 1, y, z]); G1 += m * (D[x, y + 1, z] - D[x, y - 1, z]); G2 += m * (D[x, y, z + 1] - D[x, y, z - 1])
                if d < skin:
                    l = np.sqrt(G0 * G0 + G1 * G1 + G2 * G2) + 1e-9; pen = min(skin - d, .02); G0 /= l; G1 /= l; G2 /= l; P[q, 0] += G0 * pen; P[q, 1] += G1 * pen; P[q, 2] += G2 * pen
                    t0, t1, t2 = P[q, 0] - X[q, 0], P[q, 1] - X[q, 1], P[q, 2] - X[q, 2]; m = t0 * G0 + t1 * G1 + t2 * G2; t0 -= m * G0; t1 -= m * G1; t2 -= m * G2; l = np.sqrt(t0 * t0 + t1 * t1 + t2 * t2) + 1e-12; k = min(1., fric * pen / l + .02); P[q, 0] -= t0 * k; P[q, 1] -= t1 * k; P[q, 2] -= t2 * k
            if P[q, 2] < .006:
                pen = .006 - P[q, 2]; P[q, 2] = .006; t0, t1 = P[q, 0] - X[q, 0], P[q, 1] - X[q, 1]; l = np.sqrt(t0 * t0 + t1 * t1) + 1e-12; k = min(1., .6 * pen / l + .05); P[q, 0] -= t0 * k; P[q, 1] -= t1 * k
        for q in range(n):
            for k in range(3): V[q, k] = (P[q, k] - X[q, k]) / h
            l = np.sqrt(V[q, 0] ** 2 + V[q, 1] ** 2 + V[q, 2] ** 2)
            if l > 5.:
                for k in range(3): V[q, k] *= 5. / l


def drape(P, E, skip, F, sec, pins=None, w=None, th=.012, skin=.008, fric=.5, damp=2., settle=1.2, hz=60, sub=10, its=2, grav=9.81, say=True):
    """P start, E edges, skip = (piece, i, j) of every point, F = field(...). pins(t) -> (index, points, strength). Returns the places at the end"""
    P = np.asarray(P, float).copy(); V = np.zeros_like(P); w = np.ones(len(P)) if w is None else w; EI = np.array([e[:2] for e in E], np.int64); ER = np.array([e[2] for e in E]); EA = np.array([e[3] for e in E]); lo, cell, D = F; h = 1 / hz / sub; t0 = time.time(); gl = np.minimum(lo, P.min(0) - .3); c = th * 1.9; dm = np.minimum(np.ceil((np.maximum(lo + np.array(D.shape) * cell, P.max(0) + .3) - gl) / c).astype(np.int64) + 1, 400)
    for f in range(int(sec * hz)):
        t = f / hz; T = P.copy(); pk = np.zeros(len(P))
        for i, p, k in (pins(t) if pins else ()): T[i] = p; pk[i] = k
        nb, nc = near(P, len(P), c, 48, gl, dm, skip); frame(P, V, w, T, pk, EI, ER, EA, sub, h, damp if t < sec - settle else damp + 14 * (t - sec + settle) / settle, grav, th, nb, nc, lo, cell, D, skin, fric, its)
        if say and f % 60 == 59: print(f"  cloth {t:.1f} s, speed {mm(V, axis=1).mean():.3f}, took {time.time() - t0:.0f} s", flush=True)
    return P
