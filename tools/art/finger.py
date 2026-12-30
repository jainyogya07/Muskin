"""python finger.py OUTDIR [tex]   the finger that comes through the ceiling of the landing: his own right index finger, 36 times as large -> finger.glb (skinned: hand > f1 > f2 > f3), textures finger_a/_n/_r (2048 x 4096).
Frame of the model: the tip is the origin, the hand is above it (+z), the nail looks to -y, the pad to +y (three.js: forward). Metres of the game.
The shape is cut from the hand of human.py by rays from its middle line; nail, folds, creases, knuckle skin, ridges of the finger tip and hairs are made here, in millimetres of a real finger."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import human as H, room as RM
from kit import *
from human import smooth, noise3
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
TEX = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); K = 36.; mm = np.linalg.norm; nrm = lambda v: v / np.maximum(mm(v, axis=-1, keepdims=True), 1e-12)
SM = 84.; TW, TH = 2048, 4096                                                # length along the finger that gets its own surface (mm), size of the picture
NZ, NW, NL = 9.0, 5.55, 6.9                                                  # nail: middle (mm above the tip), half width and half length seen from its front


def frame(h):
    """joints and axes of the index finger -> function hand space (m) -> model space (mm)"""
    b = H.base(); J = h.J; tip = h.raw[b["J"]["finger2-3.R____tail"]].mean(0); P = [J["indexR1"], J["indexR2"], J["indexR3"], tip]; a = nrm(P[3] - P[0]); ax = nrm(J["midR1"] - J["handR"]); lt = J["indexR1"] - J["pinkyR1"]; dn = np.cross(ax, lt); dn = nrm(dn * np.sign(dn[2])); dn = nrm(dn - (dn @ a) * a); x = np.cross(-dn, -a); R = np.stack([x, -dn, -a])
    return R, tip, P


class Shape:
    """the skin without its details: point(s, th) for s mm from the tip, th = 0 at the nail side, + to x"""
    def __init__(S, h):
        from mathutils.bvhtree import BVHTree
        R, tip, P = frame(h); to = lambda v: (np.asarray(v) - tip) @ R.T * 1e3; hd = H.subdivide(H.part(h, "handR"), 2); V = to(hd.V); S.J = [to(p) for p in P]; iw = hd.W[:, [H.BI[f"indexR{i}"] for i in (1, 2, 3)]].sum(1); F = hd.F; F = F[(iw[F].max(1) > .12) & (V[F][:, :, 2].mean(1) < 96)]; S.T = BVHTree.FromPolygons(V.tolist(), F.tolist()); S.to, S.R = to, R
        # middle line: start with the joints, then move every station to the middle of its section
        q = np.array([S.J[3], S.J[2], S.J[1], S.J[0], S.J[0] + (S.J[0] - S.J[1]) * .55]); z = np.linspace(4., 98., 60); c = np.stack([np.interp(z, q[:, 2], q[:, k]) for k in (0, 1)] + [z], 1)
        for _ in range(3):
            t = nrm(np.gradient(c, axis=0)); e = []
            for p, d in zip(c, t):
                u = nrm(np.cross(d, [0, -1., 0])); w = np.cross(d, u); r = [S.hit(p, u * np.cos(f) + w * np.sin(f), 14.) for f in np.arange(24) * np.pi / 12]; r = np.minimum(r, np.median(r) * 1.35); g = np.array([p + (u * np.cos(f) + w * np.sin(f)) * q_ for f, q_ in zip(np.arange(24) * np.pi / 12, r)]); e.append((g.min(0) + g.max(0)) / 2)
            c[:, :2] = nd.gaussian_filter1d(np.array(e)[:, :2], 3., axis=0, mode="nearest")
        S.c = c; S.t = nrm(np.gradient(c, axis=0)); S.s = np.r_[0, np.cumsum(mm(np.diff(c, axis=0), axis=1))]
        # radius table: 260 stations x 180 directions; the first R0 mm bend over the tip
        S.R0 = 9.4; S.gs = np.r_[np.linspace(0, S.R0, 60)[:-1], np.linspace(S.R0, SM + 4, 200)]; S.gt = np.linspace(-np.pi, np.pi, 181); o, d = S.ray(np.repeat(S.gs, 181), np.tile(S.gt, len(S.gs))); r = np.array([S.hit(a, b, 9.) for a, b in zip(o, d)]).reshape(len(S.gs), 181)
        r[:, -1] = r[:, 0]; r[0] = r[0].mean(); med = nd.median_filter(np.pad(r[:, :-1], ((0, 0), (8, 9)), mode="wrap"), 7, mode="nearest")[:, 8:-8]; r = np.where(np.abs(r - med) > .8, med, r); S.r = nd.gaussian_filter(r, (1.6, 1.8), mode=("nearest", "wrap"))

    def hit(S, p, d, miss): q = S.T.ray_cast(p.tolist(), d.tolist(), 30.); return q[3] if q[0] is not None else miss

    def ray(S, s, th):
        s, th = np.asarray(s, float), np.asarray(th, float); a = np.clip(s / S.R0, 0, 1) ** .92 * np.pi / 2; z = np.interp(np.maximum(s, S.R0) - S.R0 + 5.4, S.s, np.arange(len(S.s))); at = lambda A: np.stack([np.interp(z, np.arange(len(A)), A[:, k]) for k in range(3)], 1); o, t = at(S.c), nrm(at(S.t)); u = nrm(np.array([0, -1., 0]) - t * (t @ np.array([0, -1., 0]))[:, None]); w = np.cross(t, u); w = w * np.sign(w[:, :1] + 1e-9)
        return o, -t * np.cos(a)[:, None] + (u * np.cos(th)[:, None] + w * np.sin(th)[:, None]) * np.sin(a)[:, None]

    def point(S, s, th, e=0.):
        th = (np.asarray(th, float) + np.pi) % (2 * np.pi) - np.pi; o, d = S.ray(s, th); i = np.interp(s, S.gs, np.arange(len(S.gs))); j = (th + np.pi) / (2 * np.pi) * 180; r = nd.map_coordinates(S.r, [i, j], order=1, mode="nearest"); return o + d * (r + e)[:, None]


def nail_sd(x, z):
    """mm to the outline of the nail, - inside; square at the free edge, round at the root"""
    k = np.clip((z - NZ) / NL, -1, 1); w = NW * (1 - .10 * np.clip(-k, 0, 1) ** 2 - .05 * np.clip(k, 0, 1)); r = np.where(z > NZ, 3.9, 1.5); qx, qz = np.abs(x) - w + r, np.abs(z - NZ) - NL + r + np.where(z > NZ, .0, .035 * x * x); return np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - r


def ridges(ppm=40, seed=4):
    """the print: a whorl on the last limb, lines across on the others. X = -15..15 mm across, Y = 0..SM mm from the tip -> height -1..1"""
    r = np.random.default_rng(seed); W, HH = int(31 * ppm), int((SM + 1) * ppm); x, y = np.meshgrid((np.arange(W) + .5) / ppm - 15.5, (np.arange(HH) + .5) / ppm); z = x - 1j * y; O = 0
    for p, s in (((.15, 12.1), 1), ((-.25, 14.6), 1), ((-8.6, 22.5), -1), ((9.2, 21.6), -1)): O = O + .5 * s * np.angle((z - (p[0] - 1j * p[1])) * np.exp(-.5j * np.pi)) + (.25 * np.pi * s)
    far = smooth(y, 23, 30); n = nd.gaussian_filter(r.normal(0, 1, (HH, W)), 5 * ppm); n /= n.std(); tilt = .10 * n + .16 * np.sin(y / 11.) * np.tanh(x / 6); O = np.angle(np.exp(2j * O) * (1 - far) + np.exp(2j * tilt) * far) / 2 + .05 * n * (1 - far)
    f = np.fft.rfft2; N = 20; per = .50; fy, fx = np.fft.fftfreq(HH, 1 / ppm)[:, None], np.fft.rfftfreq(W, 1 / ppm)[None]; bank = [];
    for k in range(N): a = np.pi * k / N + np.pi / 2; g = lambda s: np.exp(-(((fx - s * np.cos(a) / per) * np.cos(a) + (fy + s * np.sin(a) / per) * -np.sin(a)) ** 2) / (2 * .42 ** 2) - ((fx - s * np.cos(a) / per) * np.sin(a) + (fy + s * np.sin(a) / per) * np.cos(a)) ** 2 / (2 * .26 ** 2)); bank.append((g(1) + g(-1)).astype(np.float32))
    o = (O % np.pi) / np.pi * N; i0 = np.floor(o).astype(int) % N; w1 = (o - np.floor(o)).astype(np.float32); u = r.normal(0, 1, (HH, W)).astype(np.float32)
    for it in range(7):
        F = f(u); v = np.zeros_like(u)
        for k in range(N): q = np.fft.irfft2(F * bank[k], (HH, W)).astype(np.float32); v += q * (np.where(i0 == k, 1 - w1, 0) + np.where((i0 + 1) % N == k, w1, 0))
        u = np.tanh(v / v.std() * (1.1 if it < 6 else 1.5))
    # sweat holes in a row on every ridge, thin white lines that cross them, a few places where the skin is worn
    top = (u > .90) & (u == nd.maximum_filter(u, 9)); q = np.zeros_like(u); yy, xx = np.nonzero(top); k = r.permutation(len(yy)); used = np.zeros(u.shape, bool); m = int(.62 * ppm)
    for i in k[:9000]:
        a, b = yy[i], xx[i]
        if not used[max(0, a - m // 2):a + m // 2, max(0, b - m // 2):b + m // 2].any(): used[a, b] = True; q[a, b] = r.uniform(.6, 1.2)
    u = u - nd.gaussian_filter(q, 2.6) * 34 * 1.1
    from PIL import ImageDraw
    im = Image.new("F", (W, HH), 0.); d = ImageDraw.Draw(im)
    for _ in range(46): a = r.uniform(0, W); b = r.uniform(3 * ppm, HH); an = r.normal(1.35, .35) * r.choice([-1, 1]); l = r.uniform(1.5, 6) * ppm; p = [(a, b)]; [p.append((p[-1][0] + np.cos(an) * l / 8 + r.normal(0, 2), p[-1][1] + np.sin(an) * l / 8 + r.normal(0, 2))) for _ in range(8)]; d.line(p, fill=float(r.uniform(.5, 1.)), width=int(r.integers(3, 6)))
    cut = nd.gaussian_filter(np.asarray(im, np.float32), 1.4); return u, np.clip(cut, 0, 1)


def plates(X, s, cell, seed, ax=1.5):
    """lines between small plates of skin, 0..1 on the line; the plates are wider than long"""
    r = np.random.default_rng(seed); nx, ny = int(64 / (cell * ax)), int((SM + 2) / cell); gx, gy = np.meshgrid(np.arange(nx), np.arange(ny)); q = np.stack([((gx + .5 * (gy % 2) + r.uniform(-.42, .42, gx.shape)) * cell * ax - 32).ravel() / ax, ((gy + r.uniform(-.42, .42, gx.shape)) * cell - 1).ravel()], 1); d = cKDTree(q).query(np.stack([X / ax, s], 1), 2, workers=2)[0]; e = (d[:, 1] - d[:, 0]) / cell; return np.exp(-(e / .16) ** 2)


def tilde(S, s, th):
    """places: X across the front of the finger (mm, 0 = middle of the pad), ds / ps: nail side, pad side 0..1"""
    d = np.cos(th); rr = np.interp(s, [0, 3, 6, S.R0, 14, 30, 60, SM], [0, 3.6, 6.1, 7.6, 8.4, 8.7, 9.2, 9.8]); pa = (th % (2 * np.pi)) - np.pi; return rr * pa, d


def relief(S, P, s, th, sj, fine=None):
    """height of the skin over the smooth shape, mm. fine: also what only the picture can hold (ridges, small lines); returns height and the layers for the colours"""
    th = (np.asarray(th, float) + np.pi) % (2 * np.pi) - np.pi; X, d = tilde(S, s, th); x, z = P[:, 0], P[:, 2]; ds = smooth(d, -.10, .55); ps = smooth(-d, -.12, .42); n = lambda f, k: noise3(P, f, k); j3, j2 = sj; a = {}
    sd = np.where(d > -.05, nail_sd(x, z), 9.); a["sd"] = sd; root = smooth(z, NZ - .4 * NL, NZ + .5 * NL)
    h = -1.05 * smooth(-sd, -.05, .80) * smooth(z, NZ - NL - .3, NZ - NL + 3.2) + np.exp(-((sd - .80) / .70) ** 2) * (.26 + .10 * root) * smooth(z, NZ - NL + .5, NZ - NL + 7.) * ds; h += -.12 * np.exp(-((sd - 2.1) / .5) ** 2) * ds * smooth(z, 4, 8)                       # bed, fold and the little valley behind it
    wob = .55 * n(6, 3) + .25 * n(2.2, 4); fold = 0
    for of, dep, wd in ((0., .36, 1.05), (.1, .26, .34), (1.9, .18, .36)): fold = fold + dep * np.exp(-((s - j3 - 1.2 - of + .020 * X * X * .3 + wob * .6) / wd) ** 2)                                  # palm side: one line at the last joint, two at the middle one, one at the web
    for of, dep, wd in ((-1.5, .34, 1.0), (-1.4, .26, .34), (1.7, .36, 1.05), (1.6, .28, .36), (4.6, .16, .4)): fold = fold + dep * np.exp(-((s - j2 - of + .018 * X * X * .3 + wob * .7) / wd) ** 2)
    for of, dep, wd in ((0., .7, .7), (2.6, .25, .5)): fold = fold + dep * np.exp(-((s - 77.5 - of + .02 * X * X * .3 + wob) / wd) ** 2)
    fold = fold * ps * smooth(-np.abs(X), -13.5, -9.5); a["fold"] = fold; h -= fold; h += ps * (.22 * np.exp(-((s - j3 + 2.6) / 1.7) ** 2) + .24 * np.exp(-((s - j2 + 4.4) / 2.) ** 2) + .20 * np.exp(-((s - j2 - 5.) / 2.2) ** 2))
    t = th * 9.; kn = 0                                                                                                                                                           # nail side: skin over the two joints, bent lines that open to both sides
    for k, (of, dep) in enumerate(((-6.4, .10), (-4.6, .20), (-3.1, .30), (-1.7, .36), (-.4, .40), (.9, .38), (2.3, .32), (3.9, .24), (5.8, .14))): kn = kn + dep * np.exp(-((s - j2 - of * (1 + .0045 * t * t) + .5 * n(3.5, 20 + k)) / (.30 + .05 * (k % 3))) ** 2) * (.75 + .35 * n(4., 30 + k))
    for k, (of, dep) in enumerate(((-2.4, .12), (-.9, .20), (.5, .22), (2.0, .14))): kn = kn + dep * np.exp(-((s - j3 + 2.4 - of * (1 + .004 * t * t) + .35 * n(3., 40 + k)) / .30) ** 2)
    kn = kn * ds * np.exp(-(t / 8.5) ** 4); a["kn"] = kn; h -= kn * 1.15; h += ds * (.55 * np.exp(-((s - j2) / 5.5) ** 2) * np.exp(-(t / 7) ** 2) + .16 * n(5, 9) * np.exp(-((s - j2) / 7) ** 2)); a["ds"], a["ps"], a["X"], a["d"] = ds, ps, X, d
    h += .05 * n(9, 1) + .03 * n(3.4, 2)
    if fine is not None:
        ri, cut = fine; W, HH = ri.shape[1], ri.shape[0]; c = [np.clip(s * 40 - .5, 0, HH - 1), np.clip((X + 15.5) * 40 - .5, 0, W - 1)]; q = nd.map_coordinates(ri, c, order=1); cu = nd.map_coordinates(cut, c, order=1); pr = smooth(-np.abs(X), -14.5, -11.) * smooth(-d, -.45, .1) * (1 - .85 * np.clip(fold * 1.6, 0, 1)) * np.where(d > .1, smooth(sd, 1.2, 2.4), 1); a["ridge"], a["pr"], a["cut"] = q, pr, cu * pr
        h += pr * (.052 * q * (1 - .75 * cu) - .05 * cu); bk = 1 - pr; Xb = th * np.interp(s, [0, 3, 6, S.R0, 14, 30, 60, SM], [0, 3.6, 6.1, 7.6, 8.4, 8.7, 9.2, 9.8]); wx, ws = .28 * n(1.7, 11) + .10 * n(.7, 12), .24 * n(1.5, 13) + .10 * n(.6, 14); net = plates(Xb + wx, s + ws, 1.05, 3, 1.55) * (.75 + .3 * n(4, 15)) + .42 * plates(Xb + wx * .7, s + ws * .7, .46, 4, 1.25); net = np.clip(net, 0, 1.3); a["net"] = net * bk; h -= bk * (.040 * net - .010 * n(.5, 13)) * smooth(sd, .0, .7)
        cu_ = np.exp(-((sd - .12) / .16) ** 2) * root; a["cuticle"] = cu_
    return h, a


def paint(S, sj):
    """the three pictures: rows go from the tip up the finger, columns round it (middle = pad)"""
    s = (np.arange(TH) + .5) / TH * SM; th = (np.arange(TW) + .5) / TW * 2 * np.pi; A_, N_, R_ = np.zeros((TH, TW, 3), np.uint8), np.zeros((TH, TW, 3), np.uint8), np.zeros((TH, TW, 3), np.uint8); rd = ridges(); Hm = np.zeros((TH, TW), np.float32); L = {k: np.zeros((TH, TW), np.float32) for k in ("sd", "fold", "kn", "ds", "ps", "ridge", "pr", "cut", "net", "cuticle", "M", "H", "ro")}; Pz = np.zeros((TH, TW, 3), np.float32); n0 = 256
    for i in range(0, TH, n0):
        ss, tt = np.meshgrid(s[i:i + n0], th, indexing="ij"); ss, tt = ss.ravel(), tt.ravel(); P = S.point(ss, tt); h, a = relief(S, P, ss, tt, sj, rd); sh = (n0, TW); Hm[i:i + n0] = h.reshape(sh); Pz[i:i + n0] = P.reshape(*sh, 3)
        for k in ("sd", "fold", "kn", "ds", "ps", "ridge", "pr", "cut", "net", "cuticle"): L[k][i:i + n0] = a[k].reshape(sh)
        n = lambda f, k: noise3(P, f, k); M0 = .95; M = M0 * (1 + .12 * n(38, 1) + .10 * n(11, 2) + .07 * n(3.4, 3)); Hb = .33 * (1 + .24 * n(26, 4) + .24 * n(8, 5) + .16 * n(2.2, 6)); pl = a["ps"]; j3, j2 = sj; M = M * (1 - .60 * pl) + .05 * pl; Hb = Hb + .20 * pl + .20 * np.exp(-(ss / 9.) ** 2) * pl + .10 * np.exp(-((ss - j3 - 1) / 3) ** 2) * pl + .10 * np.exp(-((ss - j2) / 4) ** 2) * pl
        kb = a["ds"] * (np.exp(-((ss - j2) / 7) ** 2) + .55 * np.exp(-((ss - j3 + 1.5) / 4.) ** 2)); M += M0 * .30 * kb * (1 + .5 * n(2.6, 7)); Hb += .10 * kb + .10 * np.exp(-((a["sd"] - 1.) / 1.2) ** 2) * a["ds"]; vn = np.maximum(1 - np.abs(n(17, 9) + .3 * n(6, 10)) * 9, 0) * (1 - pl) * smooth(ss, 26, 36); M += .05 * vn; Hb -= .10 * vn
        L["M"][i:i + n0], L["H"][i:i + n0], L["ro"][i:i + n0] = M.reshape(sh), Hb.reshape(sh), (.05 * n(9, 15) + .04 * n(2.4, 16)).reshape(sh)
    C = H.skin_rgb(L["M"], L["H"]); pr, q = L["pr"], np.clip(L["ridge"], -1, 1); C *= (1 - pr[..., None] * (.20 * (1 - q))[..., None] * np.array([.80, 1., 1.05])); C *= 1 + (.10 * L["cut"])[..., None]
    lay = lambda col, k: C.__imul__(1 - np.clip(k, 0, 1)[..., None]).__iadd__(np.asarray(col) * np.clip(k, 0, 1)[..., None]); r = np.random.default_rng(8); g = lambda f: (lambda v: v / v.std())(nd.gaussian_filter(r.normal(0, 1, (TH // 4, TW // 4)).astype(np.float32), f / 4, mode="wrap").repeat(4, 0).repeat(4, 1))
    dirt = np.clip(L["fold"] * 1.35 + L["kn"] * 1.0 + .12 * L["net"], 0, 1) * (.55 + .25 * g(60)); lay(C * [.50, .42, .38], np.clip(dirt, 0, .85)); lay([.042, .030, .021], np.clip((.34 * g(170) + .24 * g(45) - .06) * (1 - .70 * np.clip(q, 0, 1) * pr), 0, .75) * .72)                                                              # brown in the lines, a little of the house on the skin
    # an old cut across the middle limb, healed white and smooth
    X0 = Pz - np.array([6.8, -5.8, 41.]); u = X0 @ nrm(np.array([.30, .35, .89])); w = mm(X0 - u[..., None] * nrm(np.array([.30, .35, .89])), axis=-1); side = Pz[..., 0] > 2; sc = np.exp(-(w / (.42 + .10 * np.sin(u * 2.1))) ** 2) * smooth(-np.abs(u), -5.6, -4.) * side * (np.abs(X0 @ np.array([0, 1., 0])) < 6); lay([.56, .33, .26], sc * .72); Hm += .10 * sc - .10 * np.exp(-((w - .95) / .3) ** 2) * smooth(-np.abs(u), -5.6, -4.) * side
    # nail: pink plate, moon at its root, white free edge with a dark line under it, fine lines along it
    sd, x, z = L["sd"], Pz[..., 0], Pz[..., 2]; inn = smooth(-sd, .02, .30); k = (z - NZ) / NL; along = nd.gaussian_filter1d(nd.gaussian_filter(r.normal(0, 1, (TH, TW)).astype(np.float32), (90, 5.)), 80, axis=0); along /= along.std(); bed = np.array([.60, .335, .255]) * (1 + .05 * g(120) + .022 * along)[..., None] * (1 - .10 * smooth(np.abs(x), 3., 5.3))[..., None]; moon = smooth(-(np.hypot(x / 4.1, (z - NZ - NL - .1) / 3.6) - 1), -.02, .16); bed = bed * (1 - .62 * moon[..., None]) + np.array([.70, .58, .50]) * .62 * moon[..., None]; free = smooth(-(z - (NZ - NL + 1.55 + .030 * x * x + .10 * g(50))), -.12, .12); band = np.exp(-((z - (NZ - NL + 2.1 + .03 * x * x)) / .35) ** 2); bed *= (1 - .18 * band)[..., None]; bed = bed * (1 - free[..., None]) + np.array([.62, .55, .42]) * free[..., None]; bed = bed * (1 - (.62 * np.exp(-((z - (NZ - NL + 1.35 + .03 * x * x)) / .24) ** 2) * np.clip(.6 + .4 * g(30), 0, 1))[..., None])
    for x_, z_, w_ in ((1.6, 9.6, .34), (-2.3, 7.1, .22), (.2, 12.0, .16)): bed += (np.array([.80, .72, .66]) - bed) * (.55 * np.exp(-((x - x_) / w_) ** 2 - ((z - z_) / (w_ * 1.7)) ** 2))[..., None]
    C = C * (1 - inn[..., None]) + bed * inn[..., None]; lay([.045, .030, .020], np.exp(-((sd + .10) / .16) ** 2) * (.72 + .12 * g(24)) * (sd < 2) * (1 - .62 * smooth(z, NZ + .1 * NL, NZ + .8 * NL))); cu = np.clip(L["cuticle"] * (1.0 + .7 * g(10)), 0, 1); lay([.62, .47, .38], cu * .55); Hm += .05 * cu + inn * (.0085 * along + .003 * g(14))
    hair = np.zeros((TH, TW), np.float32); C[-40:] = [.010, .008, .006]                                                                                                            # the last rows: colour of the hairs
    lo = nd.gaussian_filter(Hm, (22, 16), mode=("nearest", "wrap")); ao = np.clip(1 - 1.15 * np.clip(lo - Hm - .02, 0, .7), .32, 1) * np.clip(1 - .35 * np.clip(nd.gaussian_filter(Hm, (60, 45), mode=("nearest", "wrap")) - Hm - .05, 0, 1), .5, 1); C *= (.45 + .55 * ao)[..., None]
    ro = .50 + L["ro"] - .10 * pr * np.clip(q, -.2, 1) - .03 * L["ps"] + .14 * dirt - .08 * L["kn"]; ro = ro * (1 - .35 * sc); ro = ro * (1 - inn) + (.235 + .025 * along + .05 * g(40)) * inn
    ro[-40:] = .5; ao[-40:] = 1; Hm[-60:] = Hm[-61:-60]
    ds = SM / TH; du = np.empty_like(Hm); e = np.roll(Pz, -1, 1) - np.roll(Pz, 1, 1); wu = np.maximum(mm(e, axis=2), .012); du = (np.roll(Hm, -1, 1) - np.roll(Hm, 1, 1)) / wu; e = np.gradient(Pz, axis=0); wv = np.maximum(mm(e, axis=2), .006); dv = np.gradient(Hm, axis=0) / wv; nx, ny = np.clip(-du, -2.2, 2.2), np.clip(dv, -2.2, 2.2); fade = smooth(s, .25, 1.1)[:, None]; nx, ny = nx * fade, ny * fade; l = np.sqrt(nx * nx + ny * ny + 1); u8 = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)
    for k, v in (("a", H.to_srgb(C)), ("n", np.stack([nx / l, ny / l, 1 / l], -1) * .5 + .5), ("r", np.stack([ao, np.clip(ro, .08, .95), 0 * ro], -1))): Image.fromarray(u8(v)).save(f"{TEX}/finger_{k}.png", compress_level=2)
    print("pictures done", flush=True)


def main():
    out = sys.argv[1]; import bpy; h = H.Human(gender=1, age=27, seed=215, expr=False); S = Shape(h); J = S.J; js = [float(np.interp(p[2], S.c[:, 2], S.s) - 5.4 + S.R0) for p in J]; print("joints (mm from the tip)", np.round(js, 1), "z", [round(float(p[2]), 1) for p in J]); sj = (js[2], js[1])
    if "tex" in sys.argv: paint(S, sj)
    # ---- skin: columns closer at the sides of the nail, rows closer at the tip and in the folds
    t = np.linspace(-np.pi, np.pi, 4001); w = 1 + 1.5 * np.exp(-((np.abs(t) - .72) / .26) ** 2) + .25 * (np.abs(t) > 2); w = np.cumsum(w); NC = 104; th = np.interp(np.linspace(0, 1, NC + 1), (w - w[0]) / (w[-1] - w[0]), t); q = np.linspace(0, SM, 4001); w = .55 + 1.9 * np.exp(-(q / 5.) ** 2) + 1.1 * np.exp(-((q - 18.5) / 3.0) ** 2) + 1.0 * np.exp(-((q - sj[0] - 1) / 2.6) ** 2) + 1.0 * np.exp(-((q - sj[1]) / 5.) ** 2) + .5 * np.exp(-((q - 78) / 2.5) ** 2); w = np.cumsum(w); NR = 150; ss = np.interp(np.linspace(0, 1, NR), (w - w[0]) / (w[-1] - w[0]), q); A, B = np.meshgrid(ss, th, indexing="ij"); a, b = A.ravel(), B.ravel(); P = S.point(a, b); e, _ = relief(S, P, a, b, sj); dive = 1.6 * smooth(a, SM - 3, SM); V = S.point(a, b, e - dive); g = Geo(V, grid_faces(NR, NC + 1), np.stack([b / (2 * np.pi) + (b < 0) * 0, 1 - a / SM], 1), "finger", 180); g.UV[:, 0] = (b / (2 * np.pi)); mid = S.ray(a, b)[0]; t3 = g.V[g.F]; cn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); g = g.flip() if (cn * (t3.mean(1) - mid[g.F].mean(1))).sum() < 0 else g; W = a.copy()
    # ---- nail: a curved plate with a thickness, its sides and root go under the skin; same picture as the skin below it
    nu, nv = 27, 30; U, Z = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing="xy"); z = NZ - NL - .55 + (2 * NL + .9) * Z; hw = NW * (1 - .10 * np.clip(-(z - NZ) / NL, 0, 1) ** 2) + .32; cut = np.sqrt(np.clip(1 - np.clip((z - NZ - NL * .35) / (NL * .75), 0, 1) ** 2.2, 0, 1)) * (1 - .30 * np.clip((NZ - NL + 1.6 - z) / 2.2, 0, 1) ** 2.4); x = hw * np.maximum(cut, .25) * np.sin(U * np.pi / 2 * .98) / np.sin(np.pi / 2 * .98); bs, bt = np.meshgrid(np.linspace(.2, 26, 300), np.linspace(-1.5, 1.5, 200), indexing="ij"); bp = S.point(bs.ravel(), bt.ravel()); T = cKDTree(bp[:, [0, 2]]); d_, k = T.query(np.stack([x.ravel(), z.ravel()], 1), 6); y0 = bp[k, 1].min(1).reshape(z.shape)
    zc = z[:, 0]; rows = []                                                                                                                                                        # a smooth sheet through the surface: y = p(z) + q(z) x²
    fit = np.array([np.polyfit(x[i][np.abs(U[i]) < .85], y0[i][np.abs(U[i]) < .85], 2) for i in range(nv)]); ok = zc > 4.4; c2, c1, c0 = (np.polyfit(zc[ok], fit[ok, k_], 1 + (k_ == 2)) for k_ in (2, 1, 0)); y = np.polyval(c2, z) + np.polyval(c1, z) * x + np.maximum(np.polyval(c0, z), .012) * 1.08 * x * x - .12 + .55 * smooth(np.abs(U), .90, 1.) + .14 * smooth(z, NZ + NL - .5, NZ + NL + .35); top = np.stack([x, y, z], -1).reshape(-1, 3); thick = .42; bot = top + [0, thick, .05]; F = grid_faces(nv, nu); ring = np.r_[np.arange(nu), np.arange(1, nv) * nu + nu - 1, (nv - 1) * nu + np.arange(nu - 2, -1, -1), np.arange(nv - 2, 0, -1) * nu]; m = len(top); side = np.concatenate([[[p, q_, p + m], [q_, q_ + m, p + m]] for p, q_ in zip(ring, np.roll(ring, -1))])
    dn = np.stack(np.meshgrid(np.linspace(0, SM * .4, 700), np.linspace(-1.9, 1.9, 500), indexing="ij"), -1).reshape(-1, 2); dp = S.point(dn[:, 0], dn[:, 1]); dd, kk = cKDTree(dp).query(top, 5); wq = 1 / (dd + .02) ** 2; uvs = (dn[kk] * wq[..., None]).sum(1) / wq.sum(1)[:, None]; uv = np.stack([uvs[:, 1] / (2 * np.pi), 1 - uvs[:, 0] / SM], 1); nl = Geo(np.r_[top, bot], np.r_[F, F[:, ::-1] + m, side], np.r_[uv, uv], "finger", 50); t3 = nl.V[nl.F[:len(F)]]; nl = nl.flip() if np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0])[:, 1].sum() > 0 else nl
    # ---- hairs: black wires on the back of the two upper limbs
    r = np.random.default_rng(12); hs = []; n = 0
    while n < 118:
        s0 = r.uniform(33, 46) if r.random() < .36 else r.uniform(56, 82); t0 = r.normal(.12, .50)
        if abs(t0) > 1.2: continue
        n += 1; p0, p1 = S.point([s0], [t0], .0)[0], S.point([s0 - .5], [t0 + .035], .0)[0]; N = nrm(p0 - S.ray([s0], [t0])[0][0]); d = nrm(nrm(p1 - p0) + N * r.uniform(.35, .75) + r.normal(0, .16, 3)); L = r.uniform(5.5, 11.5) * (1 if s0 > 50 else .72); m_ = 7; q = [p0 - N * .25]
        for i in range(m_ - 1): d = nrm(d - N * .085 + nrm(p1 - p0) * .05 + r.normal(0, .035, 3)); q.append(q[-1] + d * L / (m_ - 1))
        g_ = tube(np.array(q), list(np.interp(np.linspace(0, 1, m_), [0, .5, 1], [.050, .042, .012])), 3, "finger"); g_.UV[:] = [.5, 1 - (SM - .35) / SM]; g_.crease = 180; hs.append(g_)
    hs = merge(hs); G = merge([g, nl, hs]); print("skin", g.tris, "nail", nl.tris, "hairs", hs.tris)
    # ---- the rest of the hand, closed: only seen through the hole in the ceiling
    hd = H.own_uv(H.part(h, "handR")); hd = H.subdivide(hd, 1); VH = S.to(hd.V); iw = hd.W[:, [H.BI[f"indexR{i}"] for i in (1, 2, 3)]].sum(1); lat = nrm(S.R @ (h.J["indexR1"] - h.J["pinkyR1"])); O = {b: S.to(h.J[b]) for b in H.BONES}
    def turn(ax, deg, o): c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg)); x_, y_, z_ = ax; R = np.array([[c + x_ * x_ * (1 - c), x_ * y_ * (1 - c) - z_ * s_, x_ * z_ * (1 - c) + y_ * s_], [y_ * x_ * (1 - c) + z_ * s_, c + y_ * y_ * (1 - c), y_ * z_ * (1 - c) - x_ * s_], [z_ * x_ * (1 - c) - y_ * s_, z_ * y_ * (1 - c) + x_ * s_, c + z_ * z_ * (1 - c)]]); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = o - R @ o; return M
    M = np.tile(np.eye(4), (len(H.BONES), 1, 1)); sg = np.sign(np.cross(lat, [0, 0, -1.])[1]) or 1
    for f, an in (("mid", (84, 98, 58)), ("ring", (88, 98, 58)), ("pinky", (88, 96, 56)), ("thumb", (14, 34, 40))):
        q = np.eye(4); ax = lat * sg if f != "thumb" else nrm(np.array([lat[0] * .2, lat[1], 0]) * sg + np.array([0, 0, -.9 * np.sign(lat[0])]))
        for i, d in enumerate(an): b_ = f"{f}R{i + 1}"; q = q @ turn(ax, d, O[b_]); M[H.BI[b_]] = q
    X4 = np.einsum("vb,bij->vij", H.max4(hd.W), M); VP = np.einsum("vij,vj->vi", X4[:, :3, :3], VH) + X4[:, :3, 3]; F = hd.F; keep = ~((iw[F].min(1) > .5) & (VH[F][..., 2].max(1) < SM - 5)); keep &= ~((iw[F].min(1) > .6) & (VH[F][..., 2].mean(1) < SM - 6)); HG = Geo(VP, F[keep], hd.UV, "muskin_hand", 180); u, inv = np.unique(HG.F, return_inverse=True); HG = Geo(HG.V[u], inv.reshape(-1, 3), HG.UV[u], "muskin_hand", 180); print("hand", HG.tris)
    # ---- skeleton and file
    from framehead import geo_prims
    names = ["hand", "f1", "f2", "f3"]; pos = np.array([J[0] + [0, 0, 24.], J[0], J[1], J[2]]) * K / 1e3; par = [-1, 0, 1, 2]; y = H._y(pos); loc = np.array([y[i] - (y[p] if p >= 0 else 0) for i, p in enumerate(par)]); ibm = np.tile(np.eye(4).ravel(), (4, 1)); ibm[:, 12:15] = -y; zj = [p[2] for p in J]
    def wf(p): z_ = p[:, 2] * 1e3 / K; a = [smooth(z_, zj[i] - 5.5, zj[i] + 5.5) for i in (0, 1, 2)]; w_ = np.zeros((len(p), 4)); w_[:, 3] = 1 - a[2]; w_[:, 2] = a[2] - a[1] * 1.; w_[:, 1] = a[1] - a[0]; w_[:, 0] = a[0]; return np.clip(w_, 0, 1)
    for q in (G, HG): q.V = (q.V * K / 1e3).astype(np.float32); q.N = None
    pr = geo_prims(G, wf, "finger") + geo_prims(HG, lambda p: np.tile([1., 0, 0, 0], (len(p), 1)), "finger"); RM.write_glb(f"{out}/finger.glb", pr, dict(name="finger", joints={n: [round(float(v), 4) for v in p] for n, p in zip(names, pos)}), skins=dict(names=names, parents=par, local=loc, ibm=ibm)); print("total", sum(len(p["idx"]) for p in pr))


if __name__ == "__main__": main()
