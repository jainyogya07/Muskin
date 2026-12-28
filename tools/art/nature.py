"""Things that grow, for every outdoor place. House frame, metres, z up. All return kit.Geo (or lists) ready for R.vert.
tree(seed,h,r) · leaves_at(points) · hedge(path,h,w) · cone(h,r) · tufts(points) · ivy(wall…) · terrain(…) · stump() · log() · puddle noise is made in the game shader."""
import numpy as np
from scipy import ndimage as nd
from kit import *
mm = np.linalg.norm
TILE.update(bark=1.2, ground=2.6, leaves=2.2, cobble=2.4, limestone=2.4, ashlar=2.4, slate=2.0, iron=1.0, wood_raw=1.0, brick=1.75, lath=1.5)


def fbm2(x, y, seed=0, f=1.0, o=4):
    """smooth noise at any place, about -1..1"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); r = np.random.default_rng(seed); L = r.uniform(-1, 1, (64, 64)); s = 0; a = 1; n = 0
    for k in range(o): q = np.stack([np.ravel(x) * f + 7.3 * k, np.ravel(y) * f + 3.1 * k]) % 64; i = np.floor(q); t = q - i; c = i + t * t * (3 - 2 * t); s = s + a * nd.map_coordinates(L, c, order=1, mode="grid-wrap"); n += a; a *= .5; f *= 2.03
    return (s / n * 1.6).reshape(np.shape(x))


def limb(P, R, seg, seed=0, mat="bark", crease=60, rough=.10, flare=0.0):
    """tapering, knotty branch along the points P with radii R; uv in metres, closed end"""
    P = np.asarray(P, float); R = np.asarray(R, float); n = len(P); T = np.gradient(P, axis=0); T /= mm(T, axis=1)[:, None] + 1e-9; u = np.cross(T[0], [0, 0, 1.] if abs(T[0][2]) < .9 else [1., 0, 0]); u /= mm(u); U = []
    for t in T: u = u - t * (u @ t); u /= mm(u) + 1e-9; U.append(u.copy())
    U = np.array(U); V_ = np.cross(T, U); a = np.linspace(0, 2 * np.pi, seg + 1); L = np.r_[0, np.cumsum(mm(np.diff(P, axis=0), axis=1))]; k = 1 + rough * fbm2(np.cos(a)[None] * 1.3 + 5 + L[:, None] * .9, np.sin(a)[None] * 1.3 + 9 + seed, seed, 1.4, 3) + flare * np.exp(-L[:, None] / .35) * (.55 + .45 * np.sin(a * 5 + seed)[None]); k[:, -1] = k[:, 0]
    V = P[:, None] + (R[:, None] * k)[..., None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * V_[:, None]); per = max(1, round(2 * np.pi * R[0] / TILE.get(mat, 1))) if R[0] > .12 else 2 * np.pi * R[0] / TILE.get(mat, 1); g = Geo(V, grid_faces(n, seg + 1), np.stack([np.repeat((a / (2 * np.pi) * per)[None], n, 0), np.repeat(L[:, None], seg + 1, 1) / TILE.get(mat, 1)], -1), mat, crease)
    t = g.V[g.F]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); i = np.minimum(np.arange(len(t)) * 0 + 0, 0); m = t.mean(1); d = m - P[np.argmin(((m[:, None] - P[None]) ** 2).sum(-1), 1)]; return g if (c * d).sum() > 0 else g.flip()


def tree(seed=0, h=11.0, r=.34, depth=4, spread=1.0, broken=.12, seg=12, up=.18):
    """-> (bark Geo, tips (n,3), tip directions). Trunk stands at the origin"""
    rn = np.random.default_rng(seed); gs = []; tips = []; dirs = []
    def grow(p, d, L, r0, lv):
        n = max(4, int(4 + 5 * (lv == 0) + 2 * (lv == 1))); P = [np.array(p, float)]; d = np.array(d, float); w = rn.normal(0, .16 + .05 * lv, 3)
        for i in range(n): w = w * .6 + rn.normal(0, .12 + .05 * lv, 3); d = d + w * .5 + np.array([0, 0, up * (.4 if lv == 0 else 1) * (1 if lv < 3 else -.6)]) * .35; d /= mm(d); P.append(P[-1] + d * L / n)
        P = np.array(P); snap = lv > 0 and rn.random() < broken; m = max(3, int(n * rn.uniform(.35, .7))) if snap else n; P = P[:m + 1]; R = r0 * np.linspace(1, .52 if lv < depth else .15, n + 1)[:m + 1]; gs.append(limb(P, R, max(4, int(seg * (.68 ** lv))), seed * 31 + len(gs), flare=.9 if lv == 0 else 0))
        if snap: # torn end: a splinter
            gs.append(limb([P[-1], P[-1] + d * r0 * 1.2, P[-1] + d * r0 * 3 + rn.normal(0, r0 * .4, 3)], [R[-1] * .98, R[-1] * .55, .004], max(4, int(seg * .68 ** lv)), 5, "wood_raw", 20, .35)); return
        if lv >= depth: tips.append(P[-1]); dirs.append(d); tips.append(P[len(P) // 2]); dirs.append(d); return
        kids = (rn.integers(4, 6) if lv == 0 else rn.integers(2, 4)); a0 = rn.uniform(0, 6.28)
        for k in range(kids):
            i = int(np.clip(round(n * (rn.uniform(.45, .95) if k else 1)), 1, m)); a = a0 + k * 2.4 + rn.normal(0, .3); u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .95 else [1., 0, 0]); u /= mm(u); v = np.cross(d, u); th = rn.uniform(.55, 1.05) * spread if k else rn.uniform(.1, .35); e = d * np.cos(th) + (u * np.cos(a) + v * np.sin(a)) * np.sin(th); grow(P[i], e, L * rn.uniform(.62, .80) * (.78 if lv == 0 else 1), R[i] * (rn.uniform(.50, .70) if k else .86), lv + 1)
    grow([0, 0, -.15], [rn.normal(0, .06), rn.normal(0, .06), 1], h * .40, r, 0); return merge(gs), np.array(tips) if tips else np.zeros((0, 3)), np.array(dirs) if dirs else np.zeros((0, 3))


def cards(C, X, Y, cells, nx, ny, mat, fold=0.0):
    """many quads at once: centre of the lower edge C, half width vector X, height vector Y, cell numbers; fold bends the middle out"""
    C, X, Y = (np.asarray(q, float) for q in (C, X, Y)); n = len(C); Nn = np.cross(2 * X, Y); Nn /= mm(Nn, axis=1)[:, None] + 1e-9; V = np.stack([C - X, C + X, C + X + Y, C - X + Y], 1); cx, cy = np.asarray(cells) % nx, np.asarray(cells) // nx; u0, v0 = cx / nx, 1 - (cy + 1) / ny; e = .004; U = np.stack([np.stack([u0 + (.5 + s * (.5 - e)) / nx, v0 + (e + t * (1 - 2 * e)) / ny], -1) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))], 1); F = np.arange(n)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])[None]; return Geo(V.reshape(-1, 3), F.reshape(-1, 3), U.reshape(-1, 2), mat, 180)


def leaves_at(P, D, seed=0, size=(.75, 1.25), per=3, jitter=.45, mat="leafcard"):
    """sprays of leaves round the twig ends"""
    rn = np.random.default_rng(seed); P = np.repeat(np.asarray(P), per, 0); D = np.repeat(np.asarray(D), per, 0); n = len(P); d = D + rn.normal(0, .65, (n, 3)); d /= mm(d, axis=1)[:, None]; x = np.cross(d, rn.normal(0, 1, (n, 3))); x /= mm(x, axis=1)[:, None]; s = rn.uniform(*size, n)[:, None]; return cards(P + rn.normal(0, jitter, (n, 3)) - d * s * .3, x * s * .5, d * s, rn.integers(0, 4, n), 2, 2, mat)


def shell(V, N, area, dens, seed, size=(.30, .48), tilt=.55, mat="leafcard", sink=.35):
    """leaf sprays all over a surface given as points with normals"""
    rn = np.random.default_rng(seed); n = int(area * dens); i = rn.integers(0, len(V), n); p, m = V[i], N[i]; d = m * rn.uniform(.35, 1, n)[:, None] + rn.normal(0, tilt, (n, 3)) + [0, 0, .25]; d /= mm(d, axis=1)[:, None]; x = np.cross(d, rn.normal(0, 1, (n, 3))); x /= mm(x, axis=1)[:, None]; s = rn.uniform(*size, n)[:, None]; return cards(p - d * s * sink, x * s * .5, d * s, rn.integers(0, 4, n), 2, 2, mat)


def hedge(path, h=1.15, w=.75, seed=0, dens=16, base=0.0, step=.35, mat="hedge", wild=.06):
    """clipped box hedge that nobody has clipped for years"""
    P = np.asarray(path, float); L = np.r_[0, np.cumsum(mm(np.diff(P, axis=0), axis=1))]; s = np.linspace(0, L[-1], max(3, int(L[-1] / step) + 1)); c = np.stack([np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])], 1); t = np.gradient(c, axis=0); t /= mm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1); pr = np.array([(-.5, 0), (-.53, .35), (-.52, .75), (-.47, .96), (-.25, 1.02), (0, 1.0), (.25, 1.02), (.47, .96), (.52, .75), (.53, .35), (.5, 0)])
    V = np.stack([np.c_[c + n * (x * w), np.full(len(c), base + z * h)] for x, z in pr], 1); K = np.array([[x, 0, z - .5] for x, z in pr]); O = np.stack([n[:, None, 0] * K[None, :, 0], n[:, None, 1] * K[None, :, 0], np.repeat(np.clip(pr[None, :, 1] - .8, 0, 1) * 3, len(c), 0)], -1); O /= mm(O, axis=2)[..., None] + 1e-6; b = fbm2(V[..., 0] + V[..., 2] * .7, V[..., 1] + V[..., 2] * .9, seed, 1.7, 3); V = V + O * (b * wild)[..., None]; V[..., 2] += (fbm2(V[..., 0], V[..., 1], seed + 5, .5, 2) * wild * 1.3) * (pr[None, :, 1] > .5)
    g = Geo(V, grid_faces(*V.shape[:2]), np.stack([np.repeat(s[:, None], len(pr), 1), np.repeat(np.r_[0, np.cumsum(mm(np.diff(pr * [w, h], axis=0), axis=1))][None], len(s), 0)], -1) / 1.1, mat, 80); t3 = g.V[g.F]; f = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); g = g if f[:, 2].sum() > 0 else g.flip()
    caps = []
    for k, sg in ((0, -1), (-1, 1)): q = V[k]; m = np.r_[q, [q.mean(0)]]; e = Geo(m, [[i, i + 1, len(q)] for i in range(len(q) - 1)], m[:, [0, 2]] + m[:, [1, 1]], mat); f = np.cross(e.V[e.F[0, 1]] - e.V[e.F[0, 0]], e.V[e.F[0, 2]] - e.V[e.F[0, 0]]); caps.append(e if f[:2] @ t[k] * sg > 0 else e.flip())
    area = L[-1] * (2 * h + w) + 2 * h * w; pts = V[:, 1:-1].reshape(-1, 3); N = O[:, 1:-1].reshape(-1, 3); ends = np.r_[V[0, 1:-1], V[-1, 1:-1]]; En = np.r_[np.tile([*(-t[0]), 0], (len(pr) - 2, 1)), np.tile([*t[-1], 0], (len(pr) - 2, 1))]; j = np.random.default_rng(seed); q = np.repeat(pts, 2, 0) + j.normal(0, step * .4, (len(pts) * 2, 3)) * [1, 1, .5]; return merge([g, *caps]), merge([shell(q, np.repeat(N, 2, 0), area, dens, seed), shell(ends, En, 2 * h * w, dens, seed + 1)])


def cone(h=2.2, r=.62, seed=0, dens=24, mat="hedge"):
    """topiary cone in need of a haircut"""
    z = np.linspace(0, 1, 9); R_ = r * np.interp(z, [0, .08, .5, .9, 1], [.8, 1, .62, .16, .02]); a = np.linspace(0, 2 * np.pi, 17); V = np.stack([np.stack([q * np.cos(a), q * np.sin(a), np.full(17, .12 + k * h)], -1) for q, k in zip(R_, z)]); d = V * [1, 1, 0]; d = d / (mm(d, axis=2)[..., None] + 1e-6); d[..., 2] = .3; b = fbm2(V[..., 0] * 2 + V[..., 2], V[..., 1] * 2 + V[..., 2], seed, 1.3, 3); b[:, -1] = b[:, 0]; V = V + d * (b * .07)[..., None]; g = Geo(V, grid_faces(9, 17), np.stack([np.repeat((a * .5)[None], 9, 0), np.repeat(z[:, None] * h, 17, 1)], -1), mat, 80); t = g.V[g.F]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g = g if (f * (t.mean(1) * [1, 1, 0])).sum() > 0 else g.flip(); w = np.repeat(np.maximum(R_, .05), 17); w /= w.sum(); i = np.random.default_rng(seed).choice(len(w), 500, p=w); return merge([g, limb([[0, 0, -.1], [0, 0, .3]], [.05, .045], 7, 1)]), shell(V.reshape(-1, 3)[i], d.reshape(-1, 3)[i], np.pi * r * h, dens, seed)


def tufts(P, seed=0, h=(.22, .55), w=1.15, cell=None, two=True):
    """grass at the points P (n,3): two crossed cards each"""
    rn = np.random.default_rng(seed); P = np.asarray(P, float); n = len(P); a = rn.uniform(0, np.pi, n); H_ = rn.uniform(*h, n)[:, None]; c = rn.integers(0, 4, n) if cell is None else rn.choice(cell, n); lean = rn.normal(0, .16, (n, 3)) * [1, 1, 0]; out = []
    for k in range(2 if two else 1): b = a + k * np.pi / 2 + rn.normal(0, .2, n); X = np.stack([np.cos(b), np.sin(b), 0 * b], 1) * H_ * w * .5; out.append(cards(P - [0, 0, .025], X, (np.array([0, 0, 1.]) + lean) * H_, c, 4, 1, "grasscard"))
    return merge(out)


def ivy(wl, x0, x1, y0, y1, seed=0, dens=2.2, size=(.7, 1.25), off=.05, mask=None):
    """hanging ivy on a wall (wl = Wall: X along, Y up, Z out)"""
    rn = np.random.default_rng(seed); n = int((x1 - x0) * (y1 - y0) * dens); x = rn.uniform(x0, x1, n); y = rn.uniform(y0, y1, n); k = fbm2(x, y * .5, seed, .45, 3) + .9 - 1.3 * (y - y0) / max(y1 - y0, .1); ok = k > .15; ok &= mask(x, y) if mask else True; x, y = x[ok], y[ok]; n = len(x); s = rn.uniform(*size, n); a = rn.normal(0, .25, n); d = np.stack([np.sin(a), np.cos(a), rn.uniform(.02, .16, n)], 1) * s[:, None]; X = np.stack([np.cos(a), -np.sin(a), rn.normal(0, .10, n)], 1) * s[:, None] * .5; return wl(cards(np.stack([x, y, off + rn.uniform(0, .07, n)], 1), X, d, rn.integers(0, 4, n), 2, 2, "ivycard"))


def terrain(x0, x1, y0, y1, step, height, mat, hole=None, uv=None):
    """ground: height(x, y) -> z; hole(x, y) -> True where there is nothing; mat = name or function(x, y) -> names"""
    nx, ny = max(1, round((x1 - x0) / step)), max(1, round((y1 - y0) / step)); X, Y = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1), indexing="ij"); Z = height(X, Y); m0 = mat if isinstance(mat, str) else "ground"; g = Geo(np.stack([X, Y, Z], -1), grid_faces(nx + 1, ny + 1), np.stack([X, Y], -1) / (uv or TILE.get(m0, 2)), m0, 180); t = g.V[g.F]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g = g if f[:, 2].sum() > 0 else g.flip(); c = g.V[g.F].mean(1)
    if not isinstance(mat, str):
        nm = mat(c[:, 0], c[:, 1]); g.M = [str(q) for q in nm] if isinstance(g.M, list) else np.asarray(nm).astype(object)
    if hole is not None: g.keep(~hole(c[:, 0], c[:, 1]))
    return g


def stump(r=.40, h=.58, seed=4, seg=54):
    """a big old tree, cut long ago. Top face with rings comes from texture set stumptop, the notch takes the blade. Returns dict(bark, top, notch)"""
    a = np.linspace(0, 2 * np.pi, seg + 1); z = np.array([-.12, 0, .05, .14, .28, .42, h - .03, h - .008, h]); k = np.array([1.75, 1.55, 1.38, 1.18, 1.05, 1.0, .985, .975, .955]); root = np.clip(np.sin(a * 5 + .7) * .6 + np.sin(a * 3 + 2) * .5, -.2, 1); V = []
    for zz, kk in zip(z, k): f = np.exp(-max(zz, 0) / .16); rad = r * (kk - .34 * f + .55 * f * root) * (1 + .035 * np.sin(a * 11 + zz * 3) * (1 if zz < h - .02 else .4) + .04 * fbm2(np.cos(a) * 2 + 4, np.sin(a) * 2 + zz * 3 + 6, seed, 1.5, 3)); rad[-1] = rad[0]; V.append(np.stack([rad * np.cos(a), rad * np.sin(a), np.full(seg + 1, zz + (.012 * np.sin(a * 2 + 1) if zz > h - .04 else 0))], -1))
    V = np.array(V); L = np.r_[0, np.cumsum(np.abs(np.diff(z)) + .02)]; g = Geo(V, grid_faces(len(z), seg + 1), np.stack([np.repeat((a / 6.283 * 2)[None], len(z), 0), np.repeat(L[:, None], seg + 1, 1) / 1.2], -1), "bark", 60); t = g.V[g.F]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g = g if (f * (t.mean(1) * [1, 1, 0])).sum() > 0 else g.flip(); rim = V[-1]
    q = np.linspace(1, 0, 9)[:, None, None]; c = np.array([.03, -.02, h - .004]); T = c + (rim[None] - c) * q; R_ = mm(T[..., :2] - c[:2], axis=-1); T[..., 2] += .006 * fbm2(T[..., 0] * 9, T[..., 1] * 9, 2, 1, 3) - .010 * np.exp(-((T[..., 0] * .5 + T[..., 1] * .86 - .02) / .010) ** 2) * (R_ < .3); T[0] = rim; U = T[..., :2] / (2 * r) * .96 + .5; top = Geo(T, grid_faces(9, seg + 1), U, "stumptop", 40); t = top.V[top.F]; f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); top = top if f[:, 2].sum() > 0 else top.flip(); return dict(bark=g, top=top)
