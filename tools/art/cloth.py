"""Cloth that really fell: duvets, pillows, throws, curtains, table cloths, dust sheets and coats are dropped on the furniture by a small solver (XPBD) and kept in a cache.
python cloth.py NAME…   (again = delete $CLOTH/NAME.npz).  In a room: get("duvet_made") -> dict(V, F, UV, S) in the frame of the furniture it fell on. UV in metres on the flat cloth, S: number of the piece * 2 + (1 = under side)"""
import os, sys, numpy as np, time
from numba import njit
from scipy import ndimage as nd
CACHE = os.environ.get("CLOTH", "/tmp/claude-0/s/544605272764/scratchpad/cloth/"); JOBS = {}


def job(f): JOBS[f.__name__] = f; return f
def get(name):
    f = CACHE + name + ".npz"
    if not os.path.exists(f): import subprocess; subprocess.run([sys.executable, os.path.abspath(__file__), name], check=True)
    d = np.load(f); return {k: d[k] for k in d.files}


# ---- what it falls on: one distance field for everything ------------------------------------------------------------------------------------------------
class Field:
    def __init__(s, lo, hi, h=.02): s.o = np.array(lo, float); s.h = h; n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1; s.G = np.stack(np.meshgrid(*[s.o[i] + h * np.arange(n[i]) for i in range(3)], indexing="ij"), -1); s.d = np.full(tuple(n), 9., np.float64); s.d = np.minimum(s.d, s.G[..., 2])   # the floor
    def box(s, a, b, r=.02, yaw=0, at=(0, 0)): a, b = np.array(a, float), np.array(b, float); q = s.G - ((a + b) / 2) if not yaw else (s.G - [at[0], at[1], 0]) @ rotm("z", yaw) - ((a + b) / 2); q = np.abs(q) - (b - a) / 2 + r; s.d = np.minimum(s.d, np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r); return s
    def rod(s, a, b, r): a, b = np.array(a, float), np.array(b, float); p = s.G - a; t = np.clip((p @ (b - a)) / ((b - a) @ (b - a)), 0, 1); s.d = np.minimum(s.d, np.linalg.norm(p - t[..., None] * (b - a), axis=-1) - r); return s
    def disc(s, c, R, z0, z1, r=.01): q = np.stack([np.hypot(s.G[..., 0] - c[0], s.G[..., 1] - c[1]) - R + r, np.abs(s.G[..., 2] - (z0 + z1) / 2) - (z1 - z0) / 2 + r], -1); s.d = np.minimum(s.d, np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r); return s
    def geo(s, g, step=.010, seed=1):
        """a model: dense points on it, their normals say what is inside"""
        from scipy.spatial import cKDTree
        T = g.V[g.F].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(n, axis=1) / 2; k = A > 1e-9; T, n, A = T[k], n[k], A[k]; n /= np.linalg.norm(n, axis=1)[:, None]; m = np.maximum(1, np.ceil(A / step ** 2).astype(int)); i = np.repeat(np.arange(len(T)), m); rn = np.random.default_rng(seed); u, v = rn.random((2, len(i))); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = T[i, 0] + u[:, None] * (T[i, 1] - T[i, 0]) + v[:, None] * (T[i, 2] - T[i, 0])
        lo, hi = P.min(0) - .08, P.max(0) + .08; k = ((s.G > lo) & (s.G < hi)).all(-1); q = s.G[k]; d, j = cKDTree(P).query(q, k=5, distance_upper_bound=.3, workers=2); ok = np.isfinite(d[:, 0]); sg = np.full(len(q), 1.); jj = np.minimum(j, len(P) - 1); sg = np.sign((((q[:, None] - P[jj]) * n[i][jj]).sum(-1) * np.isfinite(d) / np.maximum(d, 1e-4)).sum(1) + 1e-9); dd = np.where(ok, d[:, 0], .3) * sg; w = s.d[k]; s.d[k] = np.minimum(w, dd); return s


@njit(cache=True, fastmath=True)
def _field(D, o, h, x, y, z):
    a, b, c = (x - o[0]) / h, (y - o[1]) / h, (z - o[2]) / h; nx, ny, nz = D.shape
    if not (0 <= a < nx - 1 and 0 <= b < ny - 1 and 0 <= c < nz - 1): return z if z < 9 else 9., 0., 0., 1.
    i, j, k = int(a), int(b), int(c); u, v, w = a - i, b - j, c - k
    c00 = D[i, j, k] * (1 - u) + D[i + 1, j, k] * u; c10 = D[i, j + 1, k] * (1 - u) + D[i + 1, j + 1, k] * u; c01 = D[i, j, k + 1] * (1 - u) + D[i + 1, j, k + 1] * u; c11 = D[i, j + 1, k + 1] * (1 - u) + D[i + 1, j + 1, k + 1] * u
    d = (c00 * (1 - v) + c10 * v) * (1 - w) + (c01 * (1 - v) + c11 * v) * w; gz = (c01 * (1 - v) + c11 * v) - (c00 * (1 - v) + c10 * v); gy = (c10 - c00) * (1 - w) + (c11 - c01) * w
    gx = ((D[i + 1, j, k] - D[i, j, k]) * (1 - v) + (D[i + 1, j + 1, k] - D[i, j + 1, k]) * v) * (1 - w) + ((D[i + 1, j, k + 1] - D[i, j, k + 1]) * (1 - v) + (D[i + 1, j + 1, k + 1] - D[i, j + 1, k + 1]) * v) * w
    l = (gx * gx + gy * gy + gz * gz) ** .5 + 1e-9; return d, gx / l, gy / l, gz / l


@njit(cache=True)
def _pairs(X, r, R0, piece, near, cap):
    """corners closer than r that are not neighbours on the flat cloth"""
    n = len(X); H = 1 << 17; head = np.full(H, -1, np.int64); nxt = np.empty(n, np.int64); key = lambda a, b, c: ((a * 92837111) ^ (b * 689287499) ^ (c * 283923481)) & (H - 1); q = np.floor(X / r).astype(np.int64); out = np.empty((cap, 2), np.int64); m = 0
    for i in range(n):
        for a in range(-1, 2):
            for b in range(-1, 2):
                for c in range(-1, 2):
                    j = head[key(q[i, 0] + a, q[i, 1] + b, q[i, 2] + c)]
                    while j >= 0:
                        if q[j, 0] == q[i, 0] + a and q[j, 1] == q[i, 1] + b and q[j, 2] == q[i, 2] + c:
                            d = (X[i, 0] - X[j, 0]) ** 2 + (X[i, 1] - X[j, 1]) ** 2 + (X[i, 2] - X[j, 2]) ** 2
                            if d < r * r and (piece[i] != piece[j] or (R0[i, 0] - R0[j, 0]) ** 2 + (R0[i, 1] - R0[j, 1]) ** 2 > near * near) and m < cap: out[m, 0] = i; out[m, 1] = j; m += 1
                        j = nxt[j]
        k = key(q[i, 0], q[i, 1], q[i, 2]); nxt[i] = head[k]; head[k] = i
    return out[:m]


@njit(cache=True, fastmath=True)
def _step(X, V, W, I, J, L, C, T, D, o, h, sub, dt, g, damp, th, fr, pairs, sd, T_goal, pin, vol, wind, vmax):
    """one frame: sub small steps. T: faces (for the air inside), vol: per piece (first face, last face, wanted volume)"""
    n = len(X); s = dt / sub; P = np.empty_like(X); G = np.zeros_like(X); m = len(I)
    for q in range(sub):
        for i in range(n):
            P[i] = X[i]
            if W[i] == 0: continue
            V[i, 2] -= g * s
            for c in range(3): V[i, c] += wind[c] * s; V[i, c] *= max(0., 1 - damp * s)
            v = (V[i, 0] ** 2 + V[i, 1] ** 2 + V[i, 2] ** 2) ** .5
            if v > vmax: V[i] *= vmax / v
            X[i] += V[i] * s
        if pin.any():
            for i in range(n):
                if pin[i] > 0: X[i] += (T_goal[i] - X[i]) * pin[i]
        for kk in range(m):
            k = kk if q % 2 == 0 else m - 1 - kk; i, j = I[k], J[k]; w = W[i] + W[j]
            if w == 0: continue
            dx, dy, dz = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1], X[i, 2] - X[j, 2]; l = (dx * dx + dy * dy + dz * dz) ** .5 + 1e-12; c = -(l - L[k]) / (w + C[k] / (s * s)) / l; a, b = W[i] * c, W[j] * c
            X[i, 0] += a * dx; X[i, 1] += a * dy; X[i, 2] += a * dz; X[j, 0] -= b * dx; X[j, 1] -= b * dy; X[j, 2] -= b * dz
        for p in range(len(vol)):
            a0, a1 = int(vol[p, 0]), int(vol[p, 1]); v = 0.
            for f in range(a0, a1): i, j, k = T[f]; G[i] = 0; G[j] = 0; G[k] = 0
            for f in range(a0, a1):
                i, j, k = T[f]; A, B, E = X[i], X[j], X[k]; cx, cy, cz = B[1] * E[2] - B[2] * E[1], B[2] * E[0] - B[0] * E[2], B[0] * E[1] - B[1] * E[0]; v += (A[0] * cx + A[1] * cy + A[2] * cz) / 6
                G[i, 0] += cx / 6; G[i, 1] += cy / 6; G[i, 2] += cz / 6; G[j, 0] += (E[1] * A[2] - E[2] * A[1]) / 6; G[j, 1] += (E[2] * A[0] - E[0] * A[2]) / 6; G[j, 2] += (E[0] * A[1] - E[1] * A[0]) / 6; G[k, 0] += (A[1] * B[2] - A[2] * B[1]) / 6; G[k, 1] += (A[2] * B[0] - A[0] * B[2]) / 6; G[k, 2] += (A[0] * B[1] - A[1] * B[0]) / 6
            z = 0.
            for f in range(a0, a1):
                for c in range(3): i = T[f, c]; z += (G[i, 0] ** 2 + G[i, 1] ** 2 + G[i, 2] ** 2) * W[i] / 6
            lam = -(v - vol[p, 2]) / (z + vol[p, 3] / (s * s) + 1e-12); done = np.zeros(n, np.uint8)
            for f in range(a0, a1):
                for c in range(3):
                    i = T[f, c]
                    if not done[i]: done[i] = 1; X[i] += lam * W[i] * G[i]
        for p in range(len(pairs)):
            i, j = pairs[p]; dx, dy, dz = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1], X[i, 2] - X[j, 2]; l = (dx * dx + dy * dy + dz * dz) ** .5 + 1e-12
            if l < sd:
                w = W[i] + W[j]
                if w == 0: continue
                c = (sd - l) / l / w * .8
                X[i, 0] += W[i] * c * dx; X[i, 1] += W[i] * c * dy; X[i, 2] += W[i] * c * dz; X[j, 0] -= W[j] * c * dx; X[j, 1] -= W[j] * c * dy; X[j, 2] -= W[j] * c * dz
                for a in range(3): e = ((X[i, a] - P[i, a]) - (X[j, a] - P[j, a])) * .5 * .25; X[i, a] -= e * W[i] / w * 2; X[j, a] += e * W[j] / w * 2
        for i in range(n):
            if W[i] == 0: continue
            d, nx, ny, nz = _field(D, o, h, X[i, 0], X[i, 1], X[i, 2])
            if d < th:
                e = min(th - d, .02); X[i, 0] += e * nx; X[i, 1] += e * ny; X[i, 2] += e * nz; ax, ay, az = X[i, 0] - P[i, 0], X[i, 1] - P[i, 1], X[i, 2] - P[i, 2]; t = ax * nx + ay * ny + az * nz; X[i, 0] -= (ax - t * nx) * fr; X[i, 1] -= (ay - t * ny) * fr; X[i, 2] -= (az - t * nz) * fr
        for i in range(n):
            for c in range(3): V[i, c] = (X[i, c] - P[i, c]) / s


class Cloth:
    """grid cloths and pillows in one solver. add…(), then run(). k: stretch, shear, bend = compliances (bigger = softer)"""
    def __init__(s, field, th=.006): s.f, s.th = field, th; s.X, s.R, s.F, s.S, s.P, s.c, s.vol, s.W, s.n = [], [], [], [], [], [], [], [], 0; s.T = []; s.nt = 0

    def _con(s, X, R, a, b, c, rest=None): k = a != b; a, b = a[k], b[k]; s.c.append(np.stack([a + s.n, b + s.n, np.linalg.norm(R[a] - R[b], axis=1) if rest is None else rest[k], np.full(len(a), c)], 1))

    def _lattice(s, X, R, m, stretch, shear, bend):
        f = lambda A, B, c: s._con(X, R, A.ravel(), B.ravel(), c); f(m[1:], m[:-1], stretch); f(m[:, 1:], m[:, :-1], stretch); f(m[1:, 1:], m[:-1, :-1], shear); f(m[1:, :-1], m[:-1, 1:], shear); f(m[2:], m[:-2], bend); f(m[:, 2:], m[:, :-2], bend); f(m[4:], m[:-4], bend * 6); f(m[:, 4:], m[:, :-4], bend * 6)

    def _put(s, X, R, F, S, w): s.X.append(X); s.R.append(R); s.F.append(F + s.n); s.S.append(S); s.W.append(w); s.P.append(np.full(len(X), len(s.P))); s.n += len(X)

    def sheet(s, X, R, stretch=1e-8, shear=2e-6, bend=2e-5, w=None):
        """X: start (nu, nv, 3), R: flat (nu, nv, 3)"""
        nu, nv = X.shape[:2]; m = np.arange(nu * nv).reshape(nu, nv); X, R = X.reshape(-1, 3).astype(float), R.reshape(-1, 3).astype(float); s._lattice(X, R, m, stretch, shear, bend); s._put(X, R, grid(nu, nv), np.full((nu - 1) * (nv - 1), 2 * len(s.P)), np.ones(len(X)) if w is None else w.ravel().astype(float)); return s

    def mesh(s, V, Q, stretch=1e-8, shear=2e-6, bend=3e-5):
        """any garment of quads: its shape at the start is its cut. bend: across every edge from one quad to the next"""
        V = np.asarray(V, float); e = np.concatenate([Q[:, [0, 1]], Q[:, [1, 2]], Q[:, [2, 3]], Q[:, [3, 0]]]); q = np.tile(np.arange(len(Q)), 4); k = np.sort(e, 1); u, i, inv, ct = np.unique(k, axis=0, return_index=True, return_inverse=True, return_counts=True); s._con(V, V, u[:, 0], u[:, 1], stretch); s._con(V, V, np.r_[Q[:, 0], Q[:, 1]], np.r_[Q[:, 2], Q[:, 3]], shear)
        o = np.argsort(inv.ravel(), kind="stable"); st = np.r_[0, np.cumsum(ct)[:-1]][ct == 2]; a, b = o[st], o[st + 1]; mid = lambda n: Q[q[n], (n // len(Q) + 2) % 4]; nx = lambda n: Q[q[n], (n // len(Q) + 3) % 4]; s._con(V, V, mid(a), nx(b), bend); s._con(V, V, nx(a), mid(b), bend); s._put(V, V, Q, np.full(len(Q), 2 * len(s.P)), np.ones(len(V))); return s

    def pillow(s, w, l, n, vol, M, at, stretch=2e-8, shear=1e-6, bend=6e-5, air=0.):
        X, F, UV, S, m, t = bag(w, l, n, max(6, int(n * l / w)), .02); R = np.c_[UV, np.zeros(len(UV))]
        for q in (t, m): s._lattice(X, R, q, stretch, shear, bend)
        a = np.concatenate([t[1, 1:-1], t[-2, 1:-1], t[1:-1, 1], t[1:-1, -2]]); b = np.concatenate([m[1, 1:-1], m[-2, 1:-1], m[1:-1, 1], m[1:-1, -2]]); s._con(X, R, a, b, bend * 3, np.full(len(a), w / n * 1.5)); T = tri(F) + s.n; s.vol.append([s.nt, s.nt + len(T), vol, air]); s.T.append(T); s.nt += len(T); s._put(X @ np.asarray(M).T + at, R, F, S + 2 * len(s.P), np.ones(len(X))); return s

    def run(s, frames, sub=16, damp=1.5, fr=.35, sd=None, g=9.81, pin=None, goal=None, wind=(0, 0, 0), name="", grow=0, vmax=3., each=None, settle=10):
        X = np.concatenate(s.X).copy(); R = np.concatenate(s.R); V = np.zeros_like(X); W = np.concatenate(s.W); c = np.concatenate(s.c); I, J, L, C = c[:, 0].astype(np.int64), c[:, 1].astype(np.int64), c[:, 2].copy(), c[:, 3].copy(); P = np.concatenate(s.P); T = np.concatenate(s.T) if s.T else np.zeros((0, 3), np.int64); vol = np.array(s.vol, float) if s.vol else np.zeros((0, 4)); sp = float(np.median(c[: len(s.X[0]), 2])); sd = sp * .80 if sd is None else sd; near = sd * 1.45; pin = np.zeros(len(X)) if pin is None else np.asarray(pin, float).ravel(); t0 = time.time(); o = np.random.default_rng(0).permutation(len(I)); I, J, L, C = I[o], J[o], L[o], C[o]; goal = X.copy() if goal is None else goal
        for f in range(frames):
            pr = _pairs(X, sd * 1.7, R, P, near, 4000000) if sd > 0 else np.zeros((0, 2), np.int64); v = vol.copy()
            if len(v) and grow: v[:, 2] *= min(1, .35 + .65 * f / grow)
            G = goal(f) if callable(goal) else goal; _step(X, V, W, I, J, L, C, T, s.f.d, s.f.o, s.f.h, sub, 1 / 60, g, damp if f < frames - settle else 12., s.th, fr, pr, sd, G, pin, v, np.array(wind, float), vmax)
            if each: each(f, X, V)
        print(f"    {name} {len(X)} corners, {frames} frames {time.time() - t0:.0f}s  speed left {np.abs(V).mean():.3f}  z {X[:, 2].min():.2f}..{X[:, 2].max():.2f}", flush=True); return X, np.concatenate(s.F), R[:, :2], np.concatenate(s.S)


def grid(nu, nv): i = np.arange((nu - 1) * (nv - 1)); a = i // (nv - 1) * nv + i % (nv - 1); return np.stack([a, a + nv, a + nv + 1, a + 1], -1)
def tri(Q): return np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
def flat(w, l, nu, nv): x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nu), np.linspace(-l / 2, l / 2, nv), indexing="ij"); return np.stack([x, y, 0 * x], -1)
def rotm(ax, a): a = np.radians(a); c, s = np.cos(a), np.sin(a); return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
def fz(shape, q, sd): n = nd.gaussian_filter(np.random.default_rng(sd).normal(size=shape), q); return n / n.std()


def bag(w, l, nu, nv, th=.01):
    """two layers joined at the rim (pillow). flat, middle at the origin. UV: metres, S: 1 = under side"""
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, nu), np.linspace(-l / 2, l / 2, nv), indexing="ij"); n = nu * nv; e = np.minimum(np.minimum(x + w / 2, w / 2 - x), np.minimum(y + l / 2, l / 2 - y)); r = (e < 1e-6).ravel(); z = th / 2 * np.clip(e / .05, 0, 1) ** .5; a = np.stack([x, y, z], -1).reshape(-1, 3); b = np.stack([x, y, -z], -1).reshape(-1, 3); m = np.where(r, np.arange(n), 0); m[~r] = n + np.arange((~r).sum()); Q = grid(nu, nv); V = np.r_[a, b[~r]]; F = np.r_[Q, m[Q][:, ::-1]]
    return V, F, np.r_[a[:, :2], b[~r][:, :2]], np.r_[np.zeros(len(Q), int), np.ones(len(Q), int)], m.reshape(nu, nv), np.arange(n).reshape(nu, nv)


def smooth(V, F, n=6, k=.5):
    """takes the jitter of the solver out, keeps folds and size (Taubin)"""
    from scipy.sparse import coo_matrix
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); e = np.r_[e, e[:, ::-1]]; A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V), len(V))).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel()[:, None]; V = V.astype(float)
    for _ in range(n): V = V + k * (A @ V / d - V); V = V - (k + .03) * (A @ V / d - V)
    return V


def keep(name, V, F, UV, S=None, sm=6): V = smooth(V, F, sm); os.makedirs(CACHE, exist_ok=True); F = np.asarray(F); np.savez(CACHE + name + ".npz", V=np.asarray(V, np.float32), F=F.astype(np.int32), UV=np.asarray(UV, np.float32), S=np.zeros(len(F), np.int32) if S is None else np.asarray(S, np.int32)); print("  cloth", name, len(F), "quads", flush=True)


# ---- from the solver to a model ------------------------------------------------------------------------------------------------------------------------
def shell(name, mat, th=.012, box=None, puff=.0, under=None, cord=0., rim=.16, up=.35, piece=None):
    """a sheet from the cache as a Geo with two sides. th: thickness in metres. box: (a, b) = stitched like a comforter in fields of a x b metres, puff: how high they stand out.
    the under side is only built near the edge and where it can be seen (folded over). under: its material. cord: radius of a piping round the edge"""
    from kit import Geo, TILE, merge, tube
    d = get(name); V, F, U = d["V"].astype(float), d["F"], d["UV"].astype(float); a, b, c, e = (V[F[:, i]] for i in range(4)); n = np.cross(c - a, e - b); N = np.zeros_like(V); [np.add.at(N, F[:, i], n) for i in range(4)]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    lo, hi = U.min(0), U.max(0); q = np.minimum(U - lo, hi - U).min(1); p = np.ones(len(V)) if not box else (np.abs(np.sin(np.pi * (U[:, 0] - lo[0]) / ((hi[0] - lo[0]) / round((hi[0] - lo[0]) / box[0])))) * np.abs(np.sin(np.pi * (U[:, 1] - lo[1]) / ((hi[1] - lo[1]) / round((hi[1] - lo[1]) / box[1]))))) ** .42
    w = np.clip(q / .02, 0, 1) ** .5; top = V + N * ((th * .5 + puff * p) * w + .0015)[:, None]; bot = V - N * ((th * .5 + puff * .25 * p) * w + .0015)[:, None]; T = TILE.get(mat, 1.); t = tri(F); g = [Geo(top, t, U / T, mat, 80)]; m2 = under or mat
    fn = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12); k = (q[F].min(1) < rim) | (fn[:, 2] < up); B = Geo(bot, tri(F[k])[:, ::-1], U / TILE.get(m2, 1.), m2, 80); g.append(B)
    x = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); s = np.sort(x, 1); _, i, ct = np.unique(s[:, 0].astype(np.int64) * len(V) + s[:, 1], return_index=True, return_counts=True); r = x[i[ct == 1]]; m = len(r); W = np.stack([top[r[:, 0]], bot[r[:, 0]], bot[r[:, 1]], top[r[:, 1]]], 1).reshape(-1, 3); uw = np.stack([U[r[:, 0]], U[r[:, 0]] + .004, U[r[:, 1]] + .004, U[r[:, 1]]], 1).reshape(-1, 2) / T; f = np.arange(m)[:, None] * 4; g.append(Geo(W, np.r_[f + [0, 1, 2], f + [0, 2, 3]], uw, mat, 80))
    if cord:
        nx = dict(r.tolist()); l = [int(r[0, 0])]
        while nx[l[-1]] != l[0]: l.append(nx[l[-1]])
        g.append(tube(V[l][::1], cord, 6, mat, closed=True, caps=False))
    return merge(g)


def bags(name, mats):
    """pillows from the cache, one material each"""
    from kit import Geo, TILE, merge
    d = get(name); p = d["S"] // 2; g = []
    for i in range(p.max() + 1): m = mats[i % len(mats)]; f = d["F"][p == i]; u, j = np.unique(f, return_inverse=True); g.append(Geo(d["V"][u], tri(j.reshape(-1, 4)), d["UV"][u] / TILE.get(m, 1.) + i * .37, m, 80))
    return merge(g)


def garment(name, mat, th=.005, size=1.0, inside=None):
    """clothes from the cache: outside, lining, UV of the garment sheet times size"""
    from kit import Geo, merge
    d = get(name); V, F, U = d["V"].astype(float), d["F"], d["UV"].astype(float) * size; a, b, c, e = (V[F[:, i]] for i in range(4)); n = np.cross(c - a, e - b); N = np.zeros_like(V); w = np.round(V, 5); _, inv = np.unique(w, axis=0, return_inverse=True); inv = inv.ravel(); M = np.zeros((inv.max() + 1, 3)); [np.add.at(M, inv[F[:, i]], n) for i in range(4)]; N = M[inv]; N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12
    return merge([Geo(V + N * th / 2, tri(F), U, mat, 75), Geo(V - N * th / 2, tri(F)[:, ::-1], U, inside or mat, 75)])


def lay(B, name, depth=.05, step=.008, up=0.):
    """makes a finished cloth part of what the next one falls on"""
    from kit import Geo
    d = get(name); V, F = d["V"].astype(float), tri(d["F"]); V = V + [0, 0, up]; closed = d["S"].max() % 2 == 1; return B.geo(Geo(V, F, V[:, :2]) if closed else Geo(np.r_[V, V - [0, 0, depth]], np.r_[F, F[:, ::-1] + len(V)], np.zeros((2 * len(V), 2))), step=step)



# ---- the bed of the scan (B075QDXFV5 at .92): mattress top z .635, x +-.93, head board front y .87 -------------------------------------------------------
PIL = lambda lo, hi: lo[2] > .59 and hi[2] < .78 and hi[1] < .84                    # the pillows of the scan
def bed_field():
    f = CACHE + "bed_field.npz"; B = Field([-1.7, -1.8, -.04], [1.7, 1.25, 1.75])
    if os.path.exists(f): B.d = np.load(f)["d"]; return B
    from scan import Set
    B.geo(Set("tmp", dict(bed=("B075QDXFV5", 64, dict(sc=.92)))).geo("bed", drop=PIL)); B.box([-.90, -.97, .10], [.90, .93, .60]); os.makedirs(CACHE, exist_ok=True); np.savez_compressed(f, d=B.d); return B


def pillows(name, L, frames=110):
    """L: (w, l, x, y, z, tilt, yaw, volume, n)"""
    c = Cloth(bed_field(), .004); [c.pillow(q[0], q[1], q[8], q[7], rotm("z", q[6]) @ rotm("x", q[5]), [q[2], q[3], q[4]]) for q in L]; keep(name, *c.run(frames, grow=25, sd=.017, fr=.6, damp=4, name=name, settle=30), sm=10)


@job
def pillows_made():
    """two big ones against the head board, two in front of them, a small velvet one"""
    pillows("pillows_made", [(.66, .62, -.46, .70, .99, 70, 2, .0235, 30), (.66, .62, .46, .70, .99, 70, -3, .0235, 30), (.72, .46, -.45, .47, .90, 58, 4, .0175, 32), (.72, .46, .44, .47, .90, 58, -5, .0175, 32), (.42, .40, .02, .24, .86, 52, 6, .0072, 22)])


@job
def pillows_slept(): pillows("pillows_slept", [(.72, .50, -.36, .60, .74, 12, -9, .0165, 32), (.66, .62, .50, .70, .97, 62, 7, .0220, 30), (.72, .46, .46, .26, .80, 22, 28, .0165, 32)])


def surf(name, start, rest, frames, field=None, th=.006, k={}, sm=8, **q): c = Cloth(field or bed_field(), th); c.sheet(start, rest, **k); keep(name, *c.run(frames, name=name, **q), sm=sm)


@job
def duvet_made(nu=106, nv=86):
    """silk comforter, turned back at the pillows"""
    R = flat(2.62, 2.10, nu, nv); y = R[..., 1] + 1.05 - 1.42; y1 = .22; r = .035; over = y > y1; a = np.clip((y - y1) / r, 0, np.pi); Y = np.where(over, y1 + r * np.sin(a) - np.clip(y - y1 - np.pi * r, 0, None), y); Z = .70 + np.where(over, r * (1 - np.cos(a)), 0) + .004 * fz((nu, nv), 5, 1); surf("duvet_made", np.stack([R[..., 0] + .02, Y, Z], -1), R, 150, th=.016, k=dict(bend=1e-6, shear=6e-7))


@job
def duvet_slept(nu=106, nv=86):
    """thrown off: heaped up over the foot and the far side"""
    f = lambda q, sd: fz((nu, nv), q, sd); R = flat(2.62, 2.10, nu, nv); u, v = R[..., 0] / 2.62 + .5, R[..., 1] / 2.10 + .5; x = -1.18 + 1.95 * u - .30 * v * u; y = -1.22 + 1.34 * v - .55 * v * u ** 2 + .05 * f(9, 1); z = .80 + .09 * np.sin(v * 24 + 3 * u + f(12, 2)) + .06 * np.sin(u * 19 + 2 * v + f(10, 3)) + .01 * f(5, 4); B = lay(lay(bed_field(), "sheet_slept"), "pillows_slept"); surf("duvet_slept", np.stack([x, y, z + .02], -1), R, 170, B, th=.026, k=dict(bend=1e-6, shear=6e-7))


@job
def sheet_slept(nu=100, nv=106):
    """bed sheet, creased by a bad night, pulled out at one side"""
    f = lambda q, sd: fz((nu, nv), q, sd); R = flat(2.24, 2.06, nu, nv); x = R[..., 0] * .93 + .05; y = R[..., 1] * .935 - .02; z = .672 + .010 * f(4, 5) + .012 * np.sin(R[..., 0] * 21 + R[..., 1] * 9 + f(9, 6)); surf("sheet_slept", np.stack([x, y, z], -1), R, 90, th=.004, fr=.6, k=dict(bend=3e-4, shear=2e-6))


@job
def throw(nu=100, nv=56):
    """knitted blanket across the foot of the bed, one end down to the floor"""
    R = flat(2.35, 1.10, nu, nv); c, s_ = np.cos(np.radians(-7)), np.sin(np.radians(-7)); x, y = R[..., 0] * c - R[..., 1] * s_, R[..., 0] * s_ + R[..., 1] * c; z = .79 + .010 * np.sin(R[..., 1] * 26 + 2 * R[..., 0]); surf("throw", np.stack([x + .30, y - .62, z], -1), R, 130, lay(bed_field(), "duvet_made", up=.018), th=.012, fr=.5, k=dict(bend=8e-6, shear=2e-6))


def split(V, Q, UV):
    """every quad into four (Catmull-Clark positions: round, no kinks)"""
    n = len(V); e = np.concatenate([Q[:, [k, (k + 1) % 4]] for k in range(4)]); s_ = np.sort(e, 1); u, inv, ct = np.unique(s_, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel(); fc = V[Q].mean(1); m = len(Q); own = np.tile(np.arange(m), 4); sm = np.zeros((len(u), 3)); np.add.at(sm, inv, fc[own]); mid = V[u].mean(1); ed = np.where((ct == 2)[:, None], (V[u].sum(1) + sm) / 4, mid)
    val = np.zeros(n); F_ = np.zeros((n, 3)); R_ = np.zeros((n, 3)); vf = np.zeros(n); np.add.at(vf, Q.ravel(), 1); np.add.at(F_, Q.ravel(), np.repeat(fc, 4, 0)); np.add.at(val, u.ravel(), 1); np.add.at(R_, u.ravel(), np.repeat(mid, 2, 0)); P = (F_ / vf[:, None] + 2 * R_ / val[:, None] + (val[:, None] - 3) * V) / val[:, None]; bd = ct == 1; ob = np.zeros(n, bool); ob[u[bd].ravel()] = 1; Rb = np.zeros((n, 3)); cb = np.zeros(n); np.add.at(Rb, u[bd].ravel(), np.repeat(mid[bd], 2, 0)); np.add.at(cb, u[bd].ravel(), 1); P[ob] = np.where((cb[ob] == 2)[:, None], Rb[ob] / 4 + V[ob] / 2, V[ob])
    E = inv.reshape(4, m).T + n; c = np.arange(m) + n + len(u); X = np.r_[P, ed, fc]; W = np.r_[UV, UV[u].mean(1), UV[Q].mean(1)]; return X, np.concatenate([np.stack([Q[:, k], E[:, k], c, E[:, (k + 3) % 4]], 1) for k in range(4)]), W


@job
def tablecloth(nu=60, nv=128):
    """white cloth over the long table of the dining room: top 3.50 x 1.16 at z .76, falls 36 cm"""
    B = Field([-1.25, -2.45, -.04], [1.25, 2.45, 1.05]); B.box([-.58, -1.75, .70], [.58, 1.75, .76], .012); R = flat(1.16 + .74, 3.50 + .74, nu, nv); surf("tablecloth", R + [.006, -.004, .772], R, 170, B, th=.003, fr=.7, k=dict(bend=5e-6, shear=1.2e-6), sm=6)


@job
def jacket_chair():
    """his jacket over the back of the bedroom chair (B07DBHCKHY: top rail z .75, y .17 to .30, x +-.29): it falls from above until the shoulders sit on it"""
    import mh
    from scan import Set
    b = mh.Body(1., 30., height=.62); d = b.wear("outfit_toigo_suit_with_dinner_jacket"); l = mh.loose(d["F"], len(d["V"])); p = np.argmax(np.bincount(l)); F = d["F"][l == p]; u, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 4); V = d["V"][u].astype(float); j = mh.tris(d, l == p); UV = np.zeros((len(u), 2)); UV[np.searchsorted(u, j["src"])] = j["UV"]
    c = V.mean(0); V = (V - [c[0], 0, 0]) * [1.10, 1.12, 1.0]; V += [.01, .262, .80 - V[:, 2].max() + .17]; V, F, UV = split(V, F, UV); B = Field([-.95, -.75, -.04], [.95, .95, 1.75], .015); B.geo(Set("tmpc", dict(chair=("B07DBHCKHY", 64))).geo("chair")); C = Cloth(B, .008); C.mesh(V, F, bend=3e-6, shear=1e-6); X, Q, _, S = C.run(330, name="jacket_chair", damp=3., fr=.8, sd=.0045, vmax=1.6, settle=60); keep("jacket_chair", X, Q, UV, S, sm=5)


def _arm(V):
    """top edge of the sleeves along |x| (a kimono sleeve hangs down from it)"""
    e = np.abs(V[:, 0]); x = np.linspace(.2, e.max() - .01, 12); return x, np.array([V[np.abs(e - q) < .03][:, 2].max() - .02 for q in x])


def hung(name, outfit, piece, long=1., wide=1., frames=300, height=.6, male=1., sleeve=1., short=1.):
    """a coat on a wall hook, held by the loop inside its collar (the origin; the wall is the plane y = +.055). long: how far it is stretched below the waist"""
    import mh
    from kit import rbox, merge, tube
    b = mh.Body(male, 32., height=height); d = b.wear(outfit); l = mh.loose(d["F"], len(d["V"])); F = d["F"][l == piece]; u, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 4); V = d["V"][u].astype(float); j = mh.tris(d, l == piece); UV = np.zeros((len(u), 2)); UV[np.searchsorted(u, j["src"])] = j["UV"]
    top = V[:, 2].max(); waist = top - .46; low = V[:, 2] < waist; V[low, 2] = waist + (V[low, 2] - waist) * long; V[:, 0] *= wide; k = np.clip((waist - V[:, 2]) / .5, 0, 1); V[:, :2] *= 1 + .10 * k[:, None]
    if sleeve < 1: q = np.clip((np.abs(V[:, 0]) - .20) / .1, 0, 1) * (V[:, 2] > top - .75); e = np.abs(V[:, 0]); mid = np.interp(e, *_arm(V)); V[:, 2] = mid + (V[:, 2] - mid) * (1 + q * (sleeve - 1))
    if short < 1: V[:, 2] = top + (V[:, 2] - top) * short
    n = np.where((np.abs(V[:, 0]) < .045) & (V[:, 1] > np.percentile(V[np.abs(V[:, 0]) < .045][:, 1], 55)))[0]; n = n[np.argsort(-V[n, 2])[:6]]; V -= V[n].mean(0); V, F, UV = split(V, F, UV); H = np.array([0, 0, 1.70]); q = np.linalg.norm(V, axis=1); c = q < max(.030, np.sort(q)[14]); V += H
    B = Field([-.72, -.62, -.02], [.72, .14, 2.12], .013); B.geo(merge([rbox(1.3, .05, 1.9, .002, "iron").mv(0, .055 + .025, 1.10), tube([[0, .06, 0], [0, -.012, -.004], [0, -.034, .014]], .008, 8, "iron").mv(*H)])); C = Cloth(B, .005); C.mesh(V, F, bend=6e-6, shear=1.2e-6)
    pin = np.where(c, .8, 0.); G = V.copy(); G[c] = (V[c] - H) * .5 + H + [0, .010, .006]
    X, Q, _, S = C.run(frames, name=name, damp=2.2, fr=.45, sd=.0042, vmax=1.8, settle=70, pin=pin, goal=G); keep(name, X - H, Q, UV, S, sm=4)


@job
def coat_long(): hung("coat_long", "outfit_mindfront_kimono", 0, 1.0, .92, height=.42, sleeve=.45, short=.80)
@job
def coat_short(): hung("coat_short", "outfit_toigo_suit_with_dinner_jacket", 15, 1.12, 1.0, height=.5)
@job
def robe(): hung("robe", "outfit_mindfront_kimono", 0, 1.0, 1.0, height=.35)


if __name__ == "__main__":
    for n in sys.argv[1:]: t = time.time(); JOBS[n](); print(f"  {n} {time.time() - t:.0f}s", flush=True)
