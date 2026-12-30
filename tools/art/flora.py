"""Real plants and stones for outdoors (FL). Models and pictures come from flora_tex.py and fbx_npz.py. z up, metres, root at the origin.
oak(lod, seed, thin) · pine(lod, seed) · bush(lod, seed) · stone(k, lod) · weeds(P, cells) · meadow(...) mixes them · boxhedge / topiary: clipped green with a skin of twigs"""
import os, functools
import numpy as np
from kit import *
import nature as N
D = os.environ.get("FLORA", "/tmp/claude-0/s/544605272764/scratchpad/scan/m/flora"); mm = np.linalg.norm
TILE.update(lf_oak=1., lf_pine=1., lf_bush=1., weeds=1., bk_oak=1., bk_pine=1., mrock=1.)
CELL = {0: (1.10, 1.10), 1: (1.15, 1.15), 2: (1.10, 1.10), 3: (1.0, 1.05), 4: (.52, .52), 5: (.54, .52), 6: (.56, .52), 7: (.62, .62), 8: (.50, .50), 9: (.46, .48), 10: (.46, .46), 11: (.40, .40), 12: (.50, .50), 13: (.52, .50), 14: (.50, .48), 15: (.95, .95)}
TALL, GREEN, MIXED, DRY, FLOWER, SAP = (0, 1, 2, 3), (4, 5, 6), (8, 9, 10, 7), (12, 13, 14), (11,), (15,)


@functools.lru_cache(None)
def _load(n, mats, cell=None):
    z = np.load(f"{D}/{n}.npz"); V, U, Nn, M = z["V"].reshape(-1, 3), z["UV"].reshape(-1, 2), z["N"].reshape(-1, 3), z["M"]; out = []
    if cell is not None: U = U * .5 + [.5 * (cell % 2), .5 * (1 - cell // 2)]
    for k, m in enumerate(mats):
        i = np.repeat(M == k, 3); v = np.c_[V[i], U[i], Nn[i]]; _, a, b = np.unique(np.round(v, 4), axis=0, return_index=True, return_inverse=True); g = Geo(v[a, :3], b.reshape(-1, 3), v[a, 3:5], m, 180); g.N = v[a, 5:].astype(np.float32); out.append(g)
    return out


def _bend(gs, seed, k=.018, tw=10., s=1., flip=True):
    """another tree out of the same one: mirrored, twisted, leaning, stretched"""
    r = np.random.default_rng(seed); f = -1 if flip and r.random() < .5 else 1; q = r.uniform(.92, 1.10) * s; h = r.uniform(.92, 1.10) * s; b = r.normal(0, k, 2); w = np.radians(r.uniform(-tw, tw)); a0 = r.uniform(0, 360); out = []
    for g in gs:
        g = g.copy().sc(q * f, q, h); z = g.V[:, 2] / 10; c, n = np.cos(w * z), np.sin(w * z); x, y = g.V[:, 0].copy(), g.V[:, 1].copy(); g.V = np.stack([x * c - y * n + b[0] * 10 * z * z, x * n + y * c + b[1] * 10 * z * z, g.V[:, 2]], 1).astype(np.float32); out.append(g.rot("z", a0))
    return out


def _thin(g, k, seed):
    """fewer twigs: whole cards go, the outer ones first"""
    if k <= 0: return g
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    n = len(g.V); _, w = np.unique(np.round(g.V, 3), axis=0, return_inverse=True); f = w.ravel()[g.F]; m = w.max() + 1; _, l = cc(sp.coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (m, m)), False); l = l[f[:, 0]]; r = np.random.default_rng(seed); p = r.random(m); return g.keep(p[l] > k)


def oak(lod=0, seed=0, s=1., thin=0.): b, l = _load(f"Oak-Medium_LOD{lod}", ("bk_oak", "lf_oak")); b, l = _bend([b, l], seed, s=s); return b, _thin(l, thin, seed)
def pine(lod=0, seed=0, s=1., thin=0.): b, l = _load(f"Pine-Medium_LOD{lod}", ("bk_pine", "lf_pine")); b, l = _bend([b, l], seed, .008, 30, s); return b, _thin(l, thin, seed)
def bush(lod=0, seed=0, s=1.): b, l = _load(f"Bush-Medium_LOD{lod}", ("bk_oak", "lf_bush")); return _bend([b, l], seed, .02, 60, s)
def stone(k=0, lod=0, s=1., yaw=0., tilt=0.): g = _load(("Rock-Formation-Mossy", "Rock-Mossy-01", "Rock-Mossy-02")[k] + f"_LOD{lod}", ("mrock",), k)[0].copy(); return g.sc(s).rot("y", tilt).rot("z", yaw)


def weeds(P, cells=GREEN, seed=0, size=(.8, 1.35), cards=3, segs=1, open_=.16, lean=.10, wild=1.):
    """clumps at the points P (n, 3): crossed cards that open like a flower. Cells may be a tuple (chosen by chance) or an array, one per point"""
    P = np.asarray(P, float); n = len(P); r = np.random.default_rng(seed)
    if n == 0: return Geo(np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 2)), "weeds")
    c = r.choice(cells, n) if isinstance(cells, tuple) else np.asarray(cells); wh = np.array([CELL.get(i, (0, 0)) for i in range(16)])[c]; s = r.uniform(*size, n)[:, None]; a0 = r.uniform(0, 2 * np.pi, n); tilt = np.c_[r.normal(0, lean, (n, 2)), np.ones(n)]; Vs, Us, Fs, Ns = [], [], [], []; t = np.linspace(0, 1, segs + 1); o = 0; e = .005
    for k in range(cards):
        a = a0 + np.pi * k / cards + r.normal(0, .14 * wild, n); d = np.stack([np.cos(a), np.sin(a), 0 * a], 1); m = np.stack([-np.sin(a), np.cos(a), 0 * a], 1) * r.choice([-1, 1], n)[:, None]; w = wh[:, :1] * s * r.uniform(.88, 1.12, (n, 1)); h = wh[:, 1:] * s * r.uniform(.88, 1.10, (n, 1)); out = open_ * r.uniform(.3, 1.3, (n, 1)); f = r.random(n) < .5
        u0 = (c % 4) / 4 + e; u1 = (c % 4 + 1) / 4 - e; u0, u1 = np.where(f, u1, u0), np.where(f, u0, u1); v0 = 1 - (c // 4 + 1) / 4 + .0015
        for i, q in enumerate(t):
            mid = P + m * (h * out * (q + .6 * q * q)) + tilt * h * q - [0, 0, .02]; Vs.append(np.stack([mid - d * w * .5, mid + d * w * .5], 1)); Us.append(np.stack([np.stack([u0, v0 + q * (.25 - 2 * e)], 1), np.stack([u1, v0 + q * (.25 - 2 * e)], 1)], 1)); Ns.append(np.repeat((tilt * [.6, .6, 1.] + m * .35 * q)[:, None], 2, 1))
        b = o + np.arange(n) * 2
        for i in range(segs): lo, hi = b + i * 2 * n, b + (i + 1) * 2 * n; Fs += [np.stack([lo, lo + 1, hi + 1], 1), np.stack([lo, hi + 1, hi], 1)]
        o += 2 * n * (segs + 1)
    g = Geo(np.concatenate(Vs).reshape(-1, 3), np.concatenate(Fs), np.concatenate(Us).reshape(-1, 2), "weeds", 180); q = np.concatenate(Ns).reshape(-1, 3); g.N = (q / mm(q, axis=1)[:, None]).astype(np.float32); return g


def meadow(xy, z, seed=0, wild=.5, dry=.35, tall=.06):
    """a natural mix at the places xy: clumps stand in families. wild 0..1: how high and how much; dry 0..1"""
    r = np.random.default_rng(seed); x, y = xy.T; fam = N.fbm2(x, y, seed + 3, .22, 3); dr = N.fbm2(x, y, seed + 9, .16, 2) * .5 + .5; p = r.random(len(xy)); c = np.where(p < .55, r.choice(GREEN, len(xy)), r.choice(MIXED, len(xy))); c = np.where(r.random(len(xy)) < dry * (.3 + 1.4 * dr), r.choice(DRY, len(xy)), c); c = np.where((fam > .45 - .5 * wild) & (r.random(len(xy)) < tall * 6), r.choice(TALL, len(xy)), c); c = np.where(r.random(len(xy)) < .025, 11, c); c = np.where(r.random(len(xy)) < .012 * (1 + wild), 15, c)
    P = np.c_[xy, z]; hi = np.isin(c, TALL + SAP); return merge([weeds(P[~hi], c[~hi], seed, (.55 + .3 * wild, 1.0 + .5 * wild), 3, 1), weeds(P[hi], c[hi], seed + 1, (.55, .85 + .25 * wild), 3, 2, .10)])


def skin(V, Nn, area, dens, seed, size=(.30, .52), out=.10, tilt=.45):
    """bush twigs all over a clipped surface (points with normals)"""
    r = np.random.default_rng(seed); n = int(area * dens); i = r.integers(0, len(V), n); p, m = V[i], Nn[i]; d = m * r.uniform(.5, 1, n)[:, None] + r.normal(0, tilt, (n, 3)) + [0, 0, .35]; d /= mm(d, axis=1)[:, None]; x = np.cross(d, r.normal(0, 1, (n, 3))); x /= mm(x, axis=1)[:, None]; s = r.uniform(*size, n)[:, None]; u = np.array([(.01, .54, .49, .98), (.51, .50, .99, .975), (.53, .01, .96, .48), (.015, .01, .47, .44)])[r.integers(0, 4, n)]
    P0 = p + r.normal(0, .03, (n, 3)) - d * s * (1 - out / .4) * .72; V_ = np.stack([P0 - x * s * .5, P0 + x * s * .5, P0 + x * s * .5 + d * s, P0 - x * s * .5 + d * s], 1); U = np.stack([u[:, [0, 1]], u[:, [2, 1]], u[:, [2, 3]], u[:, [0, 3]]], 1); g = Geo(V_.reshape(-1, 3), (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3), U.reshape(-1, 2), "lf_bush", 180); g.N = np.repeat((m * .8 + d * .4) / mm(m * .8 + d * .4, axis=1)[:, None], 4, 0).astype(np.float32); return g


def _body(V, seed, mat="hedge"):
    g = Geo(V, grid_faces(*V.shape[:2]), np.stack([np.repeat(np.r_[0, np.cumsum(mm(np.diff(V[:, len(V[0]) // 2], axis=0), axis=1))][:, None], V.shape[1], 1), np.repeat(np.r_[0, np.cumsum(mm(np.diff(V[len(V) // 2], axis=0), axis=1))][None], V.shape[0], 0)], -1) / 1.1, mat, 80); return g


def boxhedge(path, h=1.15, w=.75, seed=0, base=0., dens=46, step=.30, wild=.05, holes=()):
    """clipped hedge gone soft. -> (inner body, twigs)"""
    b, _ = N.hedge(path, h * .93, w * .86, seed, 1, base, step, wild=wild); q = b.V[b.F]; f = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ar = mm(f, axis=1) / 2; r = np.random.default_rng(seed + 5); n = 6000; i = r.choice(len(q), n, p=ar / ar.sum()); u = r.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); p = q[i, 0] + (q[i, 1] - q[i, 0]) * u[:, :1] + (q[i, 2] - q[i, 0]) * u[:, 1:]; m = f[i] / (2 * ar[i][:, None] + 1e-9); return b, skin(p, m, ar.sum(), dens, seed, (.26, .46))


def topiary(kind="ball", h=1.6, r=.6, seed=0, dens=60):
    """clipped figures: ball on a stem, cone, spiral, 'horse' is built in playground.py. -> (body, twigs)"""
    a = np.linspace(0, 2 * np.pi, 19); rn = np.random.default_rng(seed)
    if kind == "cone": z = np.linspace(0, 1, 12); R_ = r * np.interp(z, [0, .06, .5, .9, 1], [.80, 1, .60, .15, .02])
    else: q = np.linspace(-np.pi / 2, np.pi / 2, 12); z = (np.sin(q) * .5 + .5); R_ = r * np.maximum(np.cos(q), .02)
    zz = z * h if kind == "cone" else (h - 2 * r) + z * 2 * r; V = np.stack([np.stack([k * np.cos(a), k * np.sin(a), np.full(19, t + .06)], -1) for k, t in zip(R_, zz)]); k = 1 + .10 * N.fbm2(V[..., 0] * 3 + 9, V[..., 1] * 3 + V[..., 2] * 2.2, seed, 1, 3); k[:, -1] = k[:, 0]; V[..., :2] *= k[..., None] * .92; g = _body(V.transpose(1, 0, 2), seed); q = g.V[g.F]; f = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); g = g if (f * (q.mean(1) - [0, 0, zz.mean()])).sum() > 0 else g.flip(); q = g.V[g.F]; f = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ar = mm(f, axis=1) / 2 + 1e-9; i = rn.choice(len(q), 3000, p=ar / ar.sum()); u = rn.random((3000, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); p = q[i, 0] + (q[i, 1] - q[i, 0]) * u[:, :1] + (q[i, 2] - q[i, 0]) * u[:, 1:]; gs = [g]
    if kind == "ball" and h > 2 * r + .1: gs.append(N.limb([[0, 0, -.1], [.02, .01, h * .3], [0, 0, h - 2 * r + .1]], [.05, .042, .036], 8, seed, "bk_oak"))
    return merge(gs), skin(p, f[i] / (2 * ar[i][:, None]), ar.sum(), dens, seed, (.22, .38))


def dead(seed=0, h=9., r=.34, twigs=140):
    """a tree that died standing: own branches, real bark, bare twigs from the oak sheet"""
    g, tp, d = N.tree(seed, h, r, 4, broken=.30, seg=11); g.M[g.M == "bark"] = "bk_oak"; g.UV = g.UV * [1.0, .55]
    if not len(tp): return g, None
    rn = np.random.default_rng(seed); k = rn.permutation(len(tp))[:twigs]; n = len(k); p, q = tp[k], d[k] + rn.normal(0, .35, (len(k), 3)); q /= mm(q, axis=1)[:, None]; x = np.cross(q, rn.normal(0, 1, (n, 3))); x /= mm(x, axis=1)[:, None]; s = rn.uniform(.6, 1.2, n)[:, None]; u0, v0, u1, v1 = np.array([(1073, 14, 1345, 193), (1692, 1625, 2043, 1859)])[rn.integers(0, 2, n)].T / 2048.
    V = np.stack([p - x * s * .33, p + x * s * .33, p + x * s * .33 + q * s, p - x * s * .33 + q * s], 1); U = np.stack([np.stack([u1, 1 - v0], 1), np.stack([u1, 1 - v1], 1), np.stack([u0, 1 - v1], 1), np.stack([u0, 1 - v0], 1)], 1); t = Geo(V.reshape(-1, 3), (np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])).reshape(-1, 3), U.reshape(-1, 2), "lf_oak", 180); return g, t


def _show(f): return lambda: merge([g for g in f() if g is not None]) if isinstance(f(), tuple) or isinstance(f(), list) else f()
r_ = np.random.default_rng(3); _P = lambda n, s=.7: np.c_[r_.uniform(-s, s, (n, 2)), np.zeros(n)]
SHEET = dict(oak=_show(lambda: oak(0, 1)), oak_thin=_show(lambda: oak(0, 5, 1., .55)), pine=_show(lambda: pine(0, 2)), dead=_show(lambda: dead(3)), bush=_show(lambda: bush(0, 1)), stone0=lambda: stone(0), stone1=lambda: stone(1), stone2=lambda: stone(2), tall=lambda: weeds(_P(8), TALL, 1, segs=2), green=lambda: weeds(_P(26), GREEN, 2), mix=lambda: meadow(_P(60)[:, :2], np.zeros(60), 5, 1., .4, .10), hedge=_show(lambda: boxhedge([(-1.5, 0), (0, .1), (1.5, 0)], 1.1, .75, 3)), ball=_show(lambda: topiary("ball", 1.7, .5, 2)), cone=_show(lambda: topiary("cone", 2.2, .62, 4)))
