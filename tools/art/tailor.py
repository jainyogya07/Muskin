"""Clothes for people.py. A piece of a MakeHuman outfit (CC0, see wear.py) is cut fine, made wider or longer, and falls on the posed body as real cloth (drape.py).
    T = Tailor(h, pose); T.put(cut(h, "shirt"), ease=1.04, pin=...); ...   every piece that is worn becomes part of the body for the next one
    lo, maps = T.sheet(...)   one low mesh and one sheet for everything: folds, seams, weave, dirt
All lengths in metres, z up, looks to +y; X = places in the pose, V = places at rest."""
import os, sys, numpy as np
import human as H, wear as WR, drape as D
from dadi import posing, lbs
from scipy import ndimage as nd, sparse as sp
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
mm = np.linalg.norm; ARM = [i for i, b in enumerate(H.BONES) if b[:3] in ("arm", "for", "han", "thu", "ind", "mid", "rin", "pin")]
# which part of which outfit: k-th largest piece
CUT = dict(tee=("outfit_male_casualsuit04", 1), jeans=("outfit_male_casualsuit04", 0), shirt=("outfit_male_casualsuit03", 0), trousers=("outfit_male_casualsuit03", 1), jacket=("outfit_male_casualsuit05", 0), ftee=("outfit_female_casualsuit02", 0), shorts=("outfit_female_casualsuit02", 1), longtee=("outfit_male_casualsuit02", 1))


class Cloth:
    """V rest places, F triangles, M flat pattern in metres (split along the seams), W weights, weld: same number = same place"""
    def __init__(s, V, F, M, W, weld, kind="cotton", U=None): s.V, s.F, s.M, s.W, s.kind = np.asarray(V, float), np.asarray(F, np.int64), np.asarray(M, float), np.asarray(W, float), kind; s.U = s.M.copy() if U is None else np.asarray(U, float); s.weld = np.unique(weld, return_inverse=True)[1].ravel(); s.X = None
    @property
    def one(s): return np.unique(s.weld, return_index=True)[1]
    @property
    def fw(s): return s.weld[s.F]
    def sub(s, f):
        u, i = np.unique(s.F[f], return_inverse=True); c = Cloth(s.V[u], i.reshape(-1, 3), s.M[u], s.W[u], s.weld[u], s.kind, s.U[u]); c.X = None if s.X is None else s.X[u]; return c
    def finer(s, n=1):
        for _ in range(n):
            F = s.F; e = np.sort(np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]], 1); q, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.ravel() + len(s.V); k = len(F); a, b, c = inv[:k], inv[k:2 * k], inv[2 * k:]; av = lambda v: np.r_[v, (v[q[:, 0]] + v[q[:, 1]]) / 2]
            w = np.sort(s.weld[q], 1); w = np.r_[np.c_[s.weld, s.weld], w]; w = np.unique(w, axis=0, return_inverse=True)[1].ravel(); F = np.r_[np.c_[F[:, 0], a, c], np.c_[a, F[:, 1], b], np.c_[c, b, F[:, 2]], np.c_[a, b, c]]; s = Cloth(av(s.V), F, av(s.M), av(s.W), w, s.kind, av(s.U))
        return s
    def rim(s):
        """edges that belong to one triangle only: the hems"""
        f = s.fw; e = np.sort(np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]], 1); u, k = np.unique(e, axis=0, return_counts=True); return u[k == 1]


def islands(F, n): return connected_components(sp.coo_matrix((np.ones(3 * len(F)), (F.ravel(), np.roll(F, 1, 1).ravel())), shape=(n, n)), False)[1]
def join(*cs):
    """one cloth of several; what lies at the same place is sewn together"""
    n = np.cumsum([0] + [len(c.V) for c in cs]); V = np.concatenate([c.V for c in cs]); w = np.unique(np.round(V / 2e-5), axis=0, return_inverse=True)[1].ravel(); return Cloth(V, np.concatenate([c.F + k for c, k in zip(cs, n)]), np.concatenate([c.M for c in cs]), np.concatenate([c.W for c in cs]), w, cs[0].kind, np.concatenate([c.U for c in cs]))


def metric(V, F, UV):
    """uv islands -> flat pieces in metres, up is up"""
    M = np.zeros_like(UV); l = islands(F, len(V)); lf = l[F[:, 0]]
    for i in np.unique(lf):
        k = np.flatnonzero(l == i); f = F[lf == i]; t = V[f]; q = UV[f]; a3 = mm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum(); d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; a2 = np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum(); u = (UV[k] - UV[k].mean(0)) * np.sqrt(a3 / max(a2, 1e-12)); g = np.linalg.lstsq(np.c_[u, np.ones(len(k))], V[k, 2], rcond=None)[0][:2]; g /= max(mm(g), 1e-9); M[k] = np.stack([u @ [g[1], -g[0]], u @ g], 1)
    return M


def cut(h, name, kind="cotton", part=None):
    """a piece of an outfit on this body"""
    o, k = CUT[name] if part is None else (name, part); t = WR.soup(WR.wear(h, o)); V, F, w = t["V"], t["F"], t["weld"]; l = connected_components(sp.coo_matrix((np.ones(3 * len(F)), (w[F].ravel(), np.roll(w[F], 1, 1).ravel())), shape=(w.max() + 1,) * 2), False)[1][w[F[:, 0]]]; ar = np.bincount(l, mm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)); f = l == np.argsort(-ar)[k]; c = Cloth(V, F, t["UV"], t["w"], w, kind, t["UV"]).sub(f); c.M = metric(c.V, c.F, c.M); c.tex = t["tex"]; return c


def slice_(c, s, soft=.12):
    """keep what lies on the positive side of s (a number per split place), cut cleanly along s = 0. Corners that nearly touch the line are moved onto it"""
    s = np.asarray(s, float).copy(); F = c.F; d = np.abs(s); e = np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]]; x = (s[e[:, 0]] * s[e[:, 1]] < 0); k = d[e[x][:, 0]] / (d[e[x][:, 0]] + d[e[x][:, 1]]); ids = np.r_[e[x][k < soft, 0], e[x][k > 1 - soft, 1]]; w0 = np.unique(c.weld[ids]); s[np.isin(c.weld, w0)] = 0.
    p = s > 0; z = s == 0; n = np.where(p, 1, np.where(z, 0, -1))[F]; full = (n >= 0).all(1) & (n > 0).any(1); mix = (n > 0).any(1) & (n < 0).any(1); at = dict(V=c.V, M=c.M, W=c.W, U=c.U); N0 = len(c.V); key = {}; add = []; T = [F[full]]; new = []
    def mid(a, b):
        q = (min(a, b), max(a, b))
        if q not in key: key[q] = N0 + len(add); add.append((q[0], q[1], s[q[0]] / (s[q[0]] - s[q[1]])))
        return key[q]
    for f in F[mix]:
        v = [int(i) for i in f]; out = []
        for i in range(3):
            a, b = v[i], v[(i + 1) % 3]
            if s[a] >= 0: out.append(a)
            if s[a] * s[b] < 0: out.append(mid(a, b))
        new += [[out[0], out[i], out[i + 1]] for i in range(1, len(out) - 1)]
    if not add: r = Cloth(c.V, T[0], c.M, c.W, c.weld, c.kind, c.U)
    else:
        q = np.array(add); a, b, t = q[:, 0].astype(int), q[:, 1].astype(int), q[:, 2:3]; at = {k: np.r_[v, v[a] * (1 - t) + v[b] * t] for k, v in at.items()}; w = np.sort(np.stack([c.weld[a], c.weld[b]], 1), 1); w = np.unique(np.r_[np.c_[c.weld, c.weld], w + [0, 0]], axis=0, return_inverse=True)[1].ravel(); r = Cloth(at["V"], np.r_[T[0], np.array(new)], at["M"], at["W"], w, c.kind, at["U"])
    r.tex = getattr(c, "tex", None); f = r.V[r.F]; return r.sub(mm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) > 1e-10)
def shear(c, z, above=True): return slice_(c, (c.V[:, 2] - z) * (1 if above else -1))
def bare(c, bones, k=.5):
    """take off what moves with these bones: sleeves, legs"""
    return slice_(c, k - c.W[:, [H.BI[b] for b in bones]].sum(1))


def loops(c):
    """the rims as rings of places (numbers of c.weld) in order, longest first; places"""
    e = c.rim(); P = np.zeros((c.weld.max() + 1, 3)); P[c.weld] = c.V; nb = {}; out = []
    for a, b in e.tolist(): nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    left = set(nb)
    while left:
        a = min(left); o = [a]; left.discard(a)
        while True:
            q = [x for x in nb[o[-1]] if x in left]
            if not q: break
            o.append(q[0]); left.discard(q[0])
        out.append(np.array(o))
    return sorted(out, key=lambda o: -mm(np.diff(P[o], axis=0), axis=1).sum()), P


def ring(c, pick):
    """one closed rim, seen from above against the clock, starting behind. pick: smallest value of f(places) wins"""
    l, P = loops(c); o = min((q for q in l if len(q) > 6), key=lambda q: pick(P[q])); R = P[o]; ctr = R.mean(0); a = np.unwrap(np.arctan2(R[:, 0] - ctr[0], R[:, 1] - ctr[1])); o = o[::-1] if a[-1] < a[0] else o; i = np.argmin(P[o][:, 1]); return np.r_[o[i:], o[:i]], P


def strip_cloth(V, M, kind="cotton", W=None, closed=False):
    """a grid of places (rows, columns, 3) as cloth"""
    if closed: V = np.concatenate([V, V[:, :1]], 1)
    nv, nu = V.shape[:2]; g = np.arange(nv * nu).reshape(nv, nu); F = np.r_[np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:]], -1).reshape(-1, 3), np.stack([g[:-1, :-1], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 3)]; v = V.reshape(-1, 3); w = np.unique(np.round(v / 2e-5), axis=0, return_inverse=True)[1].ravel(); return Cloth(v, F, M.reshape(-1, 2), np.zeros((len(v), len(H.BONES))) if W is None else W(v), w, kind)


def facing(c, ref):
    """triangles turned so that they look away from ref(places)"""
    t = c.V[c.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); m = t.mean(1); c.F = c.F if (n * (m - ref(m))).sum() > 0 else c.F[:, ::-1]; return c


def flap(c, L, wide=1.4, W=None, tilt=0., pick=lambda P: P[:, 2].mean(), rows=None, gather=0.):
    """a skirt sewn to the lowest rim of c: L metres long, `wide` times its circumference at the hem; gather: extra cloth right from the waist"""
    o, P = ring(c, pick); R = P[o]; ctr = R.mean(0); nu = len(o); seg = mm(np.diff(np.r_[R, R[:1]], axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]; C = s[-1]; nv = rows or max(4, int(round(L / (C / nu)))); t = np.linspace(0, 1, nv + 1)[:, None, None]; d = R - ctr; d[:, 2] = 0; r = mm(d, axis=1)[:, None]; d /= r; grow = (wide - 1) * r.mean(); V = R[None] + d[None] * grow * t; V[..., 2] = R[None, :, 2] * (1 - t[..., 0]) + (R[:, 2].mean() - L + tilt * d[None, :, 1]) * t[..., 0]; V = np.concatenate([V, V[:, :1]], 1); k = 1 + gather + (wide - 1 - gather) * t[..., 0]; M = np.stack([(s / C - .5)[None] * C * k, np.broadcast_to(-t[..., 0] * L, (nv + 1, nu + 1))], -1); q = facing(strip_cloth(V, M, c.kind, W), lambda m: m * [0, 0, 1] + ctr * [1, 1, 0])
    f = c.V[c.F]; n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); q.F = q.F if (n * ((f.mean(1) - ctr) * [1, 1, 0])).sum() > 0 else q.F[:, ::-1]; return q


def sleeve(c, s, L, grow=0., W=None):
    """longer sleeves: sewn to the rim of the short ones. s: 'L' or 'R'"""
    sg = -1 if s == "L" else 1; o, P = ring(c, lambda Q: -sg * Q[:, 0].mean()); R = P[o]; ctr = R.mean(0); n = np.linalg.svd(R - ctr, full_matrices=False)[2][2]; n = n if n[0] * sg > 0 else -n; seg = mm(np.diff(np.r_[R, R[:1]], axis=0), axis=1); u = np.r_[0, np.cumsum(seg)]; nv = max(3, int(round(L / seg.mean()))); t = np.linspace(0, 1, nv + 1)[:, None, None]; d = R - ctr; d /= mm(d, axis=1)[:, None]; V = R[None] + n * L * t + d[None] * grow * t; V = np.concatenate([V, V[:, :1]], 1); M = np.stack([np.broadcast_to(u[None], V.shape[:2]), np.broadcast_to(-t[..., 0] * L, V.shape[:2])], -1); q = strip_cloth(V, M, c.kind, W); ax = lambda m: ctr + np.outer((m - ctr) @ n, n); f = c.V[c.F]; near_ = mm(f.mean(1) - ctr, axis=1) < .09; nn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[near_]; m = f.mean(1)[near_]; q = facing(q, ax); q.F = q.F if (nn * (m - ax(m))).sum() > 0 else q.F[:, ::-1]; return q


def relief(look, shapes, stitch=.0030):
    """pockets, plackets, yokes: sewn on in the picture instead of in the mesh. shapes = (x0, x1, z0, z1, front +1 or back -1, thickness)"""
    def f(p):
        C, h, r = look(p)
        for x0, x1, z0, z1, side, th in shapes:
            on = p.N[:, 1] * side > .05; x, z = p.V[:, 0], p.V[:, 2]; dx, dz = np.maximum(x0 - x, x - x1), np.maximum(z0 - z, z - z1); d = np.where((dx > 0) & (dz > 0), np.hypot(dx, dz), np.maximum(dx, dz)); h = h + on * th * step(-d, -.0006, .0010); C = C * (1 - .42 * on * np.exp(-((d - .0004) / .0010) ** 2))[:, None]; st = on * np.exp(-((d + stitch) / .0006) ** 2) * step(np.sin((x + z) * 2 * np.pi / .0040), -.2, .4); C = C * (1 - .30 * st)[:, None]; h = h - .00018 * on * np.exp(-((d + stitch) / .0011) ** 2)
        return C, h, r
    return f


def collar(c, stand=.022, fall=.055, tip=.030, open_=.05, W=None, rows=7, pick=lambda P: -P[:, 2].mean()):
    """sewn to the neck: goes up, turns over and lies on the shoulders; open in front with two points"""
    o, P = ring(c, pick); R = P[o]; ctr = R.mean(0); d = R - ctr; d[:, 2] = 0; d /= mm(d, axis=1)[:, None]; seg = mm(np.diff(np.r_[R, R[:1]], axis=0), axis=1); s = np.r_[0, np.cumsum(seg)]; C = s[-1]; f = np.argmax(R[:, 1]); a = (s[:-1] - s[f] + C / 2) % C - C / 2; k = np.argsort(a); a, R, d = a[k], R[k], d[k]; m = np.abs(a) > open_ * .5; m = np.r_[np.flatnonzero(a > open_ * .5), np.flatnonzero(a < -open_ * .5)]; a, R, d = a[m], R[m], d[m]; a = np.where(a < 0, a + C, a); n = len(a); e = np.minimum(a - a[0], a[-1] - a) ; pt = np.exp(-(e / .035) ** 2); st = stand * (1 - .55 * np.exp(-(e / .05) ** 2)); fl = fall + tip * pt
    prof = [R - d * .001, R + [0, 0, 1] * (st * .5)[:, None], R + d * .002 + [0, 0, 1] * st[:, None], R + d * .008 + [0, 0, 1] * (st * 1.02)[:, None]] + [R + d * (.010 + fl * q)[:, None] + np.array([0, 0, 1.]) * (st * (1 - q) + .004 - .35 * fl * q)[:, None] for q in np.linspace(.12, 1, rows)]; V = np.array(prof); v = np.r_[0, np.cumsum(mm(np.diff(V, axis=0), axis=2).mean(1))]; return strip_cloth(V, np.stack([np.broadcast_to(a, V.shape[:2]), np.broadcast_to(-v[:, None], V.shape[:2])], -1), c.kind, W)


def evened(A, W, it):
    for _ in range(it): W = .5 * W + .5 * (A @ W)
    return W


class Tailor:
    def __init__(s, h, pose="dStand", hide=None, cell=.010):
        s.h, s.J = h, h.J; s.M = posing(h.J, pose); b = h.pick("body"); s.body = b; s.W = H.max4(b.W); s.VB = lbs(s.M, s.W, b.V); s.cell = cell; s.solid = [(s.VB, b.F)]; s.worn = []; s.tree = cKDTree(b.V); s._f = None
    def skin(s, q, k=6, bones=None):
        """weights of the body under some places (at rest)"""
        d, i = s.tree.query(q, k); W = (s.W[i] * (1 / (d + .01) ** 2)[..., None]).sum(1)
        if bones is not None: ok = np.zeros(len(H.BONES)); ok[[H.BI[b] for b in bones]] = 1; W = W * ok + 1e-7 * ok
        return W / W.sum(1, keepdims=True)
    def field(s):
        if s._f is None: n = np.cumsum([0] + [len(v) for v, _ in s.solid]); s._f = D.field(np.concatenate([v for v, _ in s.solid]), np.concatenate([f + k for (_, f), k in zip(s.solid, n)]), s.cell, .10)
        return s._f
    def put(s, c, ease=1.03, sec=1.6, pin=None, grav=5., sub=14, bend=1.2e-4, skin=.0045, th=.0045, fric=.45, gap=.003, even=2, soft=8, start=None, damp=2.0, sew=None, target=None):
        """ease: number, or f(middle of the edge, its direction) -> factor of its length. pin(V) -> strength 0..1 for every place. sew: pairs of places (welded numbers) and their distance: buttons, laces"""
        k = c.one; V = c.V[k]; W = H.max4(c.W[k]); W = W / W.sum(1, keepdims=True); f = c.fw; n = len(V); e = np.unique(np.sort(np.r_[f[:, :2], f[:, 1:], f[:, [2, 0]]], 1), axis=0); A = sp.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(n, n)); A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; W = evened(A, W, soft); N = H.normals(V, f); X = lbs(s.M, W, V + N * gap) if start is None else start(lbs(s.M, W, V + N * gap), V)
        d = V[e[:, 1]] - V[e[:, 0]]; L = mm(d, axis=1); ez = ease((V[e[:, 0]] + V[e[:, 1]]) / 2, d / L[:, None]) if callable(ease) else np.full(len(e), ease); E = np.c_[e, L * ez, np.zeros(len(e))]
        # bending: the two far corners of every pair of triangles
        he = np.r_[f[:, [0, 1, 2]], f[:, [1, 2, 0]], f[:, [2, 0, 1]]]; key = np.sort(he[:, :2], 1); o = np.lexsort((key[:, 1], key[:, 0])); key, he = key[o], he[o]; p = np.flatnonzero((key[1:] == key[:-1]).all(1)); a, b, q, r = V[he[p, 0]], V[he[p, 1]], V[he[p, 2]], V[he[p + 1, 2]]; ab = (b - a) / mm(b - a, axis=1)[:, None]; x = lambda z: ((z - a) * ab).sum(1); y = lambda z: mm((z - a) - x(z)[:, None] * ab, axis=1); fl = np.hypot(x(q) - x(r), y(q) + y(r)); m3 = mm(q - r, axis=1); B = np.c_[he[p, 2], he[p + 1, 2], (fl * .6 + m3 * .4) * (ez.mean()), np.full(len(p), bend)]
        rng = np.random.default_rng(4); E = np.r_[E[rng.permutation(len(E))], B[rng.permutation(len(B))]]; E = E if sew is None else np.r_[E, np.c_[np.asarray(sew, float), np.zeros(len(sew))], E[:0]]; pk = np.zeros(n) if pin is None else np.clip(pin(V), 0, 1); i = np.flatnonzero(pk > 0); tgt = lbs(s.M, W, V if target is None else target(V))[i]; sk = np.stack([np.arange(n), 0 * np.arange(n), 0 * np.arange(n)], 1)
        X = D.drape(X, E, sk, s.field(), sec, (lambda t: [(i, tgt, pk[i])]) if len(i) else None, None, th=th, skin=skin, fric=fric, damp=damp, settle=.5, sub=sub, grav=grav, say=False)
        for _ in range(even): X = X + .5 * (A @ X - X); X = X - .53 * (A @ X - X)
        c.X = X[c.weld]; c.V = lbs(s.M, W, X, True)[c.weld]; c.W = W[c.weld]; c.A = A; s.worn.append(c); s.solid.append((X, f)); s._f = None; return c


def laid(s_, c, off=0.):
    """put on without falling: shoes, belts, bands"""
    c.X = lbs(s_.M, H.max4(c.W), c.V); s_.worn.append(c); return c


def front(c, z0, z1, gap=.0, half=.09):
    """an open front: pairs of places left and right of the opening at the same height, for `sew`"""
    P = np.zeros((c.weld.max() + 1, 3)); P[c.weld] = c.V; r = np.unique(c.rim()); r = r[(np.abs(P[r, 0]) < half) & (P[r, 1] > 0) & (P[r, 2] > z0) & (P[r, 2] < z1)]; t = P[r, 0]; a, b = r[t < np.median(t)], r[t >= np.median(t)]; j = cKDTree(P[b][:, 2:]).query(P[a][:, 2:])[1]; i = cKDTree(P[a][:, 2:]).query(P[b][:, 2:])[1]; return np.r_[np.c_[a, b[j], np.full(len(a), gap)], np.c_[a[i], b, np.full(len(b), gap)]]


# ------------------------------------------------------------------ the sheet
def pack(sz, W=1., H_=1., pad=.004):
    """rectangles (w, h) into W x H: biggest common scale, -> scale, places, turned"""
    sz = np.asarray(sz, float); o = np.argsort(-np.maximum(sz[:, 0], sz[:, 1]))
    def fit(k):
        free = [(0., 0., W, H_)]; pos = np.zeros((len(sz), 2)); rot = np.zeros(len(sz), bool)
        for i in o:
            best = None
            for r in (False, True):
                w, h = (sz[i][::-1] if r else sz[i]) * k + 2 * pad
                for x, y, X, Y in free:
                    if X - x >= w - 1e-9 and Y - y >= h - 1e-9:
                        q = (min(X - x - w, Y - y - h), max(X - x - w, Y - y - h)); best = (q, x, y, w, h, r) if best is None or q < best[0] else best
            if best is None: return None
            _, x, y, w, h, r = best; pos[i] = x + pad, y + pad; rot[i] = r; n = []
            for a, b, X, Y in free:
                if x >= X - 1e-9 or x + w <= a + 1e-9 or y >= Y - 1e-9 or y + h <= b + 1e-9: n.append((a, b, X, Y)); continue
                n += [q for q in ((a, b, x, Y), (x + w, b, X, Y), (a, b, X, y), (a, y + h, X, Y)) if q[2] - q[0] > 2 * pad and q[3] - q[1] > 2 * pad]
            free = [q for i_, q in enumerate(n) if not any(j != i_ and p[0] <= q[0] and p[1] <= q[1] and p[2] >= q[2] and p[3] >= q[3] and (p != q or j < i_) for j, p in enumerate(n))]
        return pos, rot
    lo, hi = 0., 2 * np.sqrt(W * H_ / (sz[:, 0] * sz[:, 1]).sum()); res = None
    for _ in range(22):
        k = (lo + hi) / 2; r = fit(k)
        if r is None: hi = k
        else: lo, res = k, (k, *r)
    return res


try:
    from numba import njit
except ImportError: njit = lambda **k: (lambda f: f)
@njit(cache=True)
def _ras(x, y, F, S, R, T, B):
    for f in range(len(F)):
        a, b, c = F[f]; X0, X1, X2, Y0, Y1, Y2 = x[a], x[b], x[c], y[a], y[b], y[c]; D = (X1 - X0) * (Y2 - Y0) - (X2 - X0) * (Y1 - Y0)
        if abs(D) < 1e-12: continue
        for j in range(max(0, int(min(Y0, Y1, Y2)) - 1), min(R, int(max(Y0, Y1, Y2)) + 3)):
            for i in range(max(0, int(min(X0, X1, X2)) - 1), min(S, int(max(X0, X1, X2)) + 3)):
                u = ((i - X0) * (Y2 - Y0) - (X2 - X0) * (j - Y0)) / D; v = ((X1 - X0) * (j - Y0) - (i - X0) * (Y1 - Y0)) / D
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: T[j, i] = f; B[j, i, 0] = u; B[j, i, 1] = v
def raster(F, UV, S, R=None):
    """for every texel: triangle and barycentric place (nearest covered one where there is none), and the distance to the piece in texels (+ outside, - inside)"""
    R = R or S; T = np.full((R, S), -1, np.int32); B = np.zeros((R, S, 2), np.float32); _ras(UV[:, 0] * S - .5, (1 - UV[:, 1]) * R - .5, np.asarray(F, np.int64), S, R, T, B); m = T >= 0; d, (iy, ix) = nd.distance_transform_edt(~m, return_indices=True); q = B[iy, ix]; return T[iy, ix], np.concatenate([1 - q.sum(-1, keepdims=True), q], -1), d - nd.distance_transform_edt(m)


def frames(V, F, UV, N, f, b):
    """per texel: normal and the two directions three.js builds from the derivatives of place and uv (scaled like there)"""
    t = V[F]; q = UV[F]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; d1, d2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; D = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; D = np.where(np.abs(D) < 1e-14, 1e-14, D)[:, None]; Pu = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / D; Pv = (e2 * d1[:, :1] - e1 * d2[:, :1]) / D; n = (N[F[f]] * b[..., None]).sum(-2); n /= np.maximum(mm(n, axis=-1, keepdims=True), 1e-9); pu, pv = Pu[f], Pv[f]
    gu, gv = np.cross(pv, n), np.cross(n, pu); s = np.sign((gu * pu).sum(-1, keepdims=True)); gu, gv = gu * s, gv * s; k = 1 / np.maximum(np.maximum(mm(gu, axis=-1), mm(gv, axis=-1)), 1e-12)[..., None]; return n, gu * k, gv * k, pu, pv


class Look:
    """what a recipe may ask about its texels"""
    def __init__(s, **k): s.__dict__.update(k)
    def n(s, size, seed=0): return H.noise3(s.V * 1000, size, seed)
    def f(s, sx, sy, seed=0): p = np.stack([s.M[:, 0] / sx, s.M[:, 1] / sy, np.full(len(s.M), seed * 3.7)], 1); return H.noise3(p, 1., seed)


def srgb(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def step(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)


def common(p, C, h, r, seam=1., hem=.017, thread=None, dirt=0., wear=.25):
    """what all sewn cloth has: seams, double hems, dust in the folds, thinner colour on the edges"""
    d = p.seam; w = np.exp(-(d / .0011) ** 2); C = C * (1 - .55 * seam * w)[:, None]; h = h - seam * .0009 * w + seam * .00035 * np.exp(-((d - .0035) / .0022) ** 2); st = step(np.sin((p.M[:, 0] + p.M[:, 1]) * 2 * np.pi / .0042), -.2, .5) * np.exp(-((d - .0058) / .0006) ** 2) * seam
    e = p.hem; band = step(-e, -hem - .0006, -hem + .0006); h = h + .0005 * band; st2 = step(np.sin((p.M[:, 0] + p.M[:, 1]) * 2 * np.pi / .0042), -.2, .5) * np.exp(-((e - hem + .0022) / .0006) ** 2) if hem else 0 * d; t = np.clip(st + st2, 0, 1); th = C * .62 if thread is None else np.asarray(thread); C = C * (1 - .8 * t[:, None]) + th * .8 * t[:, None]; h = h - .00025 * np.exp(-((e - hem) / .0009) ** 2) * (hem > 0) + .00012 * t
    k = np.clip(1.15 - 1.35 * p.ao, 0, 1); C = C * (1 - .42 * k)[:, None]; C = C * (1 + wear * .22 * step(p.cv, .15, 1.))[:, None]
    if dirt: q = step(.5 * p.n(60, 3) + .4 * p.n(17, 5) + .25 * p.n(4, 6) + .5 * (1 - p.ao), .75 - .8 * dirt, 1.1 - .6 * dirt) * dirt; C = C * (1 - .7 * q[:, None]) + np.array([.055, .040, .026]) * .7 * q[:, None]; r = r + .06 * q
    return C, h, r


def cotton(col, weave=.5, rough=.86, slub=.05, **k):
    def f(p): C = np.asarray(col)[None] * (1 + slub * p.f(.0016, .06, 1) + slub * p.f(.06, .0016, 2) + .04 * p.n(90, 4))[:, None]; h = weave * .00006 * (p.f(.0011, .03, 5) + p.f(.03, .0011, 6)); return common(p, C, h, np.full(len(p.V), rough), **k)
    return f


def check(a, b, c=None, pitch=.028, wide=.45, thin=.09, rough=.85, **k):
    """woven check: ground a, bands b, thin over-line c"""
    def f(p):
        x, y = p.M[:, 0], p.M[:, 1]; bd = lambda q, w, o=0.: (np.abs((q / pitch + o) % 1 - .5) < w / 2).astype(float); tw = .5 + .5 * np.sign(np.sin((x + y) * 2 * np.pi / .0022)); u, v = bd(x, wide), bd(y, wide); C = np.asarray(a)[None] * np.ones((len(x), 1)); C = C + (np.asarray(b) - C) * (.5 * u + .5 * v)[:, None]
        if c is not None: C = C + (np.asarray(c) - C) * (.75 * np.maximum(bd(x, thin, .5) * (.6 + .4 * tw), bd(y, thin, .5) * (1 - .4 * tw)))[:, None]
        C = C * (1 + .05 * p.f(.0016, .05, 1) + .05 * p.f(.05, .0016, 2))[:, None]; return common(p, C, .00004 * (p.f(.0011, .03, 5) + p.f(.03, .0011, 6)), np.full(len(x), rough), **k)
    return f


def stripes(a, b, pitch=.012, wide=.2, rough=.84, **k):
    def f(p): x = p.M[:, 0]; u = (np.abs((x / pitch) % 1 - .5) < wide / 2).astype(float)[:, None]; C = np.asarray(a) * (1 - u) + np.asarray(b) * u; C = C * (1 + .05 * p.f(.0016, .05, 1) + .05 * p.f(.05, .0016, 2))[:, None]; return common(p, C, .00004 * p.f(.0011, .03, 5), np.full(len(x), rough), **k)
    return f


def twill(col, col2=None, rough=.9, **k):
    """wool or denim: fine slanting lines, two tones"""
    def f(p): x, y = p.M[:, 0], p.M[:, 1]; s = np.sin((x * .8 + y) * 2 * np.pi / .0021); g = p.f(.0018, .0018, 3); C = np.asarray(col)[None] * (1 + .10 * g + .08 * s + .07 * p.n(70, 2))[:, None]; C = C if col2 is None else C + (np.asarray(col2) - C) * np.clip(.18 + .18 * s + .22 * g, 0, 1)[:, None]; return common(p, C, .00005 * s + .00004 * g, np.full(len(x), rough), **k)
    return f


def knit(col, col2=None, sx=.0062, sy=.0050, rough=.95, rib=.05, deep=.0011, worn=.0, **k):
    """hand-knitted: rows of V, ribs at the hems"""
    def f(p):
        x, y = p.M[:, 0] / sx, p.M[:, 1] / sy; c = np.floor(x); a = np.abs(x - c - .5) * 2; q = y - a * 1.05; r = np.floor(q); f_ = q - r; s = step(f_, 0, .32) * step(1 - f_, 0, .32) * (.25 + .75 * step(a, .0, .25)) * (1 - .55 * a ** 4); rb = step(-p.hem, -rib - .002, -rib + .002) * (np.sin(x * np.pi) ** 2 if True else 0); s = s * (1 - .75 * rb * (np.floor(c / 2) * 2 == c)); fz = p.f(.0006, .0030, 7); C = np.asarray(col)[None] * (.28 + .85 * s + .12 * fz * s)[:, None] * (1 + .10 * p.n(45, 4) + .08 * H.noise3(np.stack([c, r, 0 * c], 1), 1., 9))[:, None]
        if worn: w = step(.6 * p.n(38, 11) + .4 * p.n(9, 12), .35, .9) * worn; g = C.mean(1, keepdims=True); C = C * (1 - .5 * w[:, None]) + (g * 1.7 + .02) * .5 * w[:, None]; pill = step(H.noise3(p.V * 1000, 3.2, 13), .55, .75) * worn; s = s + .5 * pill
        return common(p, C, deep * s + .00005 * fz, np.full(len(x), rough), seam=.7, hem=0, **k)
    return f


def photo(gain=1., tint=(1., 1., 1.), gamma=1., rough=.45, mono=1., lift=0., file=None, **k):
    """the picture that came with the piece, recoloured: its light and dark on our colour"""
    from PIL import Image; from functools import lru_cache
    def f(p):
        im = np.asarray(Image.open(file or p.cloth.tex["diffuse"]).convert("RGB").resize((1024, 1024), Image.LANCZOS), np.float32) / 255; im = np.where(im < .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4); c = np.stack([nd.map_coordinates(im[..., i], [(1 - p.U[:, 1]) * 1024 - .5, p.U[:, 0] * 1024 - .5], order=1, mode="nearest") for i in range(3)], 1); g = (c @ [.2126, .7152, .0722])[:, None]; C = (c * (1 - mono) + g * mono) ** gamma * gain * np.asarray(tint) + lift; return common(p, C, .0004 * np.clip(g[:, 0] / max(g.mean(), 1e-3), 0, 2) * .3, rough + .06 * p.n(20, 3), seam=.3, hem=0, wear=.1, **k)
    return f


def leather(col, rough=.42, grain=.00012, **k):
    def f(p): g = 1 - np.abs(p.n(2.2, 3)) - np.abs(p.n(4.5, 5)); C = np.asarray(col)[None] * (1 + .12 * g + .14 * p.n(30, 6))[:, None]; return common(p, C, grain * g, rough + .10 * p.n(18, 8) - .04 * g, hem=0, **k)
    return f


def sheet(cs, looks, size=2048, tris=6000, share=None, palette={}, spp=24, height=None, bodies=(), aok=.75, extra=None):
    """cs: cloths that have fallen (X, V). looks: recipe per cloth. -> low Mesh (rest places, uv of the sheet, weights), (albedo, normal, orm), uv of every palette colour"""
    R = height or size; asp = R / size; n = np.cumsum([0] + [len(c.V) for c in cs]); V = np.concatenate([c.V for c in cs]); X = np.concatenate([c.X for c in cs]); F = np.concatenate([c.F + k for c, k in zip(cs, n)]); M = np.concatenate([c.M for c in cs]); W = np.concatenate([c.W for c in cs]); Uo = np.concatenate([c.U for c in cs]); wd = np.concatenate([c.weld + k for c, k in zip(cs, n)]); wd = np.unique(wd, return_inverse=True)[1].ravel(); who = np.repeat(np.arange(len(cs)), np.diff(n))
    l = islands(F, len(V)); ids = np.unique(l); lo = np.array([M[l == i].min(0) for i in ids]); hi = np.array([M[l == i].max(0) for i in ids]); wt = np.array([(share or [1.] * len(cs))[who[np.argmax(l == i)]] for i in ids]); strip = .030 if palette else 0.; k, pos, rot = pack((hi - lo) * wt[:, None], 1., asp - strip, 6 / size); UV = np.zeros_like(M)
    for i, a, w_, p, r in zip(ids, lo, wt, pos, rot): m = l == i; q = (M[m] - a) * k * w_; q = np.stack([q[:, 1], (hi[ids == i][0, 0] - a[0]) * k * w_ - q[:, 0]], 1) if r else q; UV[m] = q + p + [0, strip]
    UV[:, 1] /= asp; N = H.normals(V, F, wd); d = np.full(len(V), 9.)
    for i, c in enumerate(cs):
        r_ = c.rim()
        if not len(r_): continue
        N_ = c.weld.max() + 2; key = set((np.sort(r_, 1) @ [N_, 1]).tolist()); he = np.r_[c.F[:, :2], c.F[:, 1:], c.F[:, [2, 0]]]; he = he[np.isin(np.sort(c.weld[he], 1) @ [N_, 1], list(key))]; li = l[n[i]:n[i + 1]]; Z = np.c_[c.M, li * 50.]; a, b_ = Z[he[:, 0]], Z[he[:, 1]]; q = np.concatenate([a + (b_ - a) * s for s in (0, .25, .5, .75, 1)]); d[n[i]:n[i + 1]] = np.minimum(cKDTree(q).query(Z)[0], 9.)
    # light: how much of the sky every place of the cloth sees, as it hangs
    import carousel as K; b = [np.zeros((0, 3))] + [v for v, _ in bodies]; nb = np.cumsum([len(X)] + [len(v) for v, _ in bodies]); wx = np.zeros((wd.max() + 1, 3)); wx[wd] = X; nw = len(wx); bf = [f + nw + o - len(X) for (_, f), o in zip(bodies, nb)]; os.environ.setdefault("THREADS", "4"); ao = K.ao(np.concatenate([wx] + b), np.concatenate([wd[F]] + bf), spp)[:nw] ** aok; nn = np.zeros(nw); e = np.unique(np.sort(np.r_[wd[F][:, :2], wd[F][:, 1:]], 1), axis=0); A = sp.csr_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), shape=(nw, nw)); A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A; ao = ao + .5 * (A @ ao - ao)
    vw = np.zeros((nw, 3)); vw[wd] = V; Nw = np.zeros((nw, 3)); Nw[wd] = N; q = vw.copy(); 
    for _ in range(6): q = .5 * q + .5 * (A @ q)
    cv = np.clip(((vw - q) * Nw).sum(1) / .0016, -1, 1)
    # the low mesh: folds that are big enough to change the outline stay, the rest goes into the picture
    from collections import defaultdict; m = H.Mesh(V, F, UV, W, weld=wd, G=np.zeros(len(F), int), gnames=("cloth",), J=None, info=dict(age=30, gender=1)); parts = []; at = np.array([mm(np.cross(c.V[c.F][:, 1] - c.V[c.F][:, 0], c.V[c.F][:, 2] - c.V[c.F][:, 0]), axis=1).sum() / 2 for c in cs]) * np.array(share or [1.] * len(cs))
    low = H.decimate(m, tris, keep=lambda q: np.zeros(len(q.V))) if tris < len(F) else m; Nl = low.N
    f, b, dist = raster(F, UV, size, R); fl, bl, _ = raster(low.F, low.UV, size, R); at_ = lambda q: (q[F[f]] * b[..., None]).sum(-2) if q.ndim > 1 else (q[F[f]] * b).sum(-1); nh, _, _, pu, pv = frames(V, F, UV, N, f, b); nl, gu, gv, _, _ = frames(low.V, low.F, low.UV, Nl, fl, bl)
    C = np.zeros((R, size, 3), np.float32); hg = np.zeros((R, size), np.float32); rg = np.zeros((R, size), np.float32); w0 = who[F[:, 0]][f]; tx = 1 / (k * size); sd = np.clip(-dist, 0, 1e9) * tx
    for i, (c, look) in enumerate(zip(cs, looks)):
        g = w0 == i
        if not g.any(): continue
        ff, bb = f[g], b[g]; t = lambda q: (q[F[ff]] * bb[..., None]).sum(-2) if q.ndim > 1 else (q[F[ff]] * bb).sum(-1); p = Look(V=t(V), X=t(X), M=t(M), U=t(Uo), cloth=c, W=None, ao=t(ao[wd]), cv=t(cv[wd]), hem=t(d), seam=sd[g] / wt[l[F[ff[0], 0]] == ids][0], N=nh[g], tx=tx); a, h_, r_ = look(p); C[g] = a; hg[g] = h_; rg[g] = r_
    hx = np.zeros_like(hg); hy = np.zeros_like(hg); same = lambda a, b_: (w0[a] == w0[b_]); hx[:, 1:-1] = (hg[:, 2:] - hg[:, :-2]) * .5 * size; hy[1:-1] = (hg[:-2] - hg[2:]) * .5 * R; lim = 4 * np.median(np.abs(hx[hx != 0])) * 40 if (hx != 0).any() else 1.
    g3 = hx[..., None] * pu / np.maximum((pu * pu).sum(-1, keepdims=True), 1e-9) + hy[..., None] * pv / np.maximum((pv * pv).sum(-1, keepdims=True), 1e-9); L = mm(g3, axis=-1, keepdims=True); g3 *= np.minimum(1, 1.2 / np.maximum(L, 1e-9)); nh = nh - g3; nh /= mm(nh, axis=-1, keepdims=True)
    z = (nh * nl).sum(-1); a11, a12, a22 = (gu * gu).sum(-1), (gu * gv).sum(-1), (gv * gv).sum(-1); b1, b2 = (nh * gu).sum(-1), (nh * gv).sum(-1); D_ = np.maximum(a11 * a22 - a12 * a12, 1e-6); x, y = (b1 * a22 - b2 * a12) / D_, (b2 * a11 - b1 * a12) / D_; z = np.maximum(z, .12); q = np.stack([x, y, z], -1); q /= mm(q, axis=-1, keepdims=True)
    far = np.clip((dist - 20) / 24, 0, 1)[..., None]; inn = dist <= 0; C = C * (1 - far) + C[inn].mean(0) * far; q = q * (1 - far) + np.array([0, 0, 1.]) * far; rg = rg * (1 - far[..., 0]) + rg[inn].mean() * far[..., 0]; u8 = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8); A_ = u8(H.to_srgb(np.clip(C, 0, 1))); O = u8(np.stack([np.clip(.15 + .85 * at_(ao[wd]), 0, 1), np.clip(rg, .05, 1), 0 * rg], -1)); Nn = u8(q * .5 + .5); pal = {}
    if palette:
        s = int(strip * size); w_ = size // max(len(palette), 1)
        for i, (nm, (col, ro, me)) in enumerate(palette.items()): x0 = i * w_; A_[R - s + 2:, x0:x0 + w_] = u8(H.to_srgb(np.asarray(col, float))); O[R - s + 2:, x0:x0 + w_] = u8(np.array([1., ro, me])); Nn[R - s + 2:, x0:x0 + w_] = (128, 128, 255); pal[nm] = ((x0 + w_ / 2) / size, (s * .45) / R)
    print(f"  cloth sheet: {len(F)} -> {low.tris} triangles, {tx * 1000:.2f} mm per texel", flush=True); return low, (A_, Nn, O), pal
