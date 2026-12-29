"""python sunroom.py sunroom OUTDIR [--quick|--mid]   the glasshouse upstairs, early morning, rain on the panes. 3.2 x 4.4 m, 4.4 m high, terracotta floor, iron and glass, plants that somebody waters.
x -1.6..1.6, y 0 (house wall) .. 4.4, z 0. Groups: 0 morning sky through the glass, 1 low sun behind cloud, 2 one lamp in the house behind the door."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit
from room import *
import nature as N, house as H, props as P
kit.TILE.update(terracotta=1.2, bigleaf=1.0, plaster_w=1.0)
W, L, DADO, EAVE, TOP = 1.6, 4.4, .52, 2.75, 4.15; A = lambda *q: np.array(q, float); mm = np.linalg.norm; _pt = kit._pt


def roof(t):
    """section of the vault: t -1..1 -> x, z"""
    a = np.pi / 2 * t; return W * np.sin(a) if False else W * np.sign(t) * np.abs(np.sin(np.abs(a))) ** .92, EAVE + (TOP - EAVE) * np.cos(a) ** .85


def leaf(l, w, bend, fold=.25, nv=11, nu=5, curl=.0, seed=0, split=False):
    """one big leaf, base at the origin, grows along +y, bends down. uv 0..1"""
    r = np.random.default_rng(seed); v = np.linspace(0, 1, nv); u = np.linspace(-1, 1, nu); ww = w * np.sin(np.pi * np.clip(v, .0, 1) ** .72) ** .8 * (1 - .15 * v); ww[0] = w * .06; an = np.cumsum(np.r_[0, np.full(nv - 1, bend / (nv - 1))]) * (.4 + 1.2 * v); y = np.r_[0, np.cumsum(np.cos(np.radians(an[1:])))] * l / (nv - 1); z = np.r_[0, np.cumsum(-np.sin(np.radians(an[1:])))] * l / (nv - 1)
    V = np.stack([np.stack([u * ww[i], np.full(nu, y[i]) - .0 * u, z[i] + fold * np.abs(u) * ww[i] + curl * np.sin(i * 1.9 + u * 2 + seed) * w * np.abs(u)], -1) for i in range(nv)]); V[..., 2] += .02 * w * r.normal(size=V.shape[:2]); return Geo(V, grid_faces(nv, nu), np.stack([np.repeat(u[None] * .5 + .5, nv, 0), np.repeat(v[:, None], nu, 1)], -1), "bigleaf", 180)


def pot(r, h, seed=0):
    g = lathe([[0, 0], [r * .70, 0], [r * .74, .01], [r * .95, h * .82], [r * 1.04, h * .83], [r * 1.07, h * .86], [r * 1.07, h * .98], [r * 1.03, h], [r * .93, h], [r * .90, h * .88], [0, h * .87]], 28, "terracotta"); s = g.copy(); s.keep((s.V[s.F][:, :, 2].min(1) > h * .865) & (mm(s.V[s.F][:, :, :2], axis=2).max(1) < r * .93)); g.keep(~((g.V[g.F][:, :, 2].min(1) > h * .865) & (mm(g.V[g.F][:, :, :2], axis=2).max(1) < r * .93))); return merge([g, s.mat("ground")])


def crown(n, l, w, up, bend, stalk, seed, rs=(.7, 1.15), z0=0.0, mat="stem"):
    """leaves on stalks out of one point"""
    r = np.random.default_rng(seed); out = []
    for i in range(n):
        a = i * 2.39996 + r.normal(0, .25); k = r.uniform(*rs); e = np.radians(up * (1 - .55 * i / n) + r.normal(0, 6)); s = stalk * k * (.6 + .5 * i / n); d = A(np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)); mid = d * s * .55 + A(0, 0, .06 * s); tip = d * s + A(0, 0, -.02 * s); out.append(tube(catmull([[0, 0, z0], mid + [0, 0, z0], tip + [0, 0, z0]], 4), np.linspace(.0075, .0040, 9) * (l / .4) ** .5, 6, mat)); g = leaf(l * k, w * k, bend + r.normal(0, 10), seed=seed * 50 + i, curl=.10).rot("x", np.degrees(e) - 8).rot("z", np.degrees(a) - 90).mv(*(tip + [0, 0, z0])); out.append(g)
    return merge(out)


def fern(n, l, seed, z0=0.0):
    r = np.random.default_rng(seed); out = []
    for i in range(n):
        a = i * 2.39996 + r.normal(0, .3); k = r.uniform(.7, 1.1) * l; e = np.radians(r.uniform(35, 75)); t = np.linspace(0, 1, 16); an = e - t * np.radians(95 + r.normal(0, 12)); x = np.r_[0, np.cumsum(np.cos(an[1:]))] * k / 15; z = np.r_[0, np.cumsum(np.sin(an[1:]))] * k / 15; pts = np.stack([x * np.cos(a), x * np.sin(a), z + z0], 1); out.append(tube(pts, np.linspace(.0035, .0012, 16), 4, "stem", caps=False)); sd = A(-np.sin(a), np.cos(a), 0); V = []; F = []; U = []
        for j in range(2, 16):
            w = .115 * k / .6 * np.sin(np.pi * (j - .6) / 15.4) ** .7; tg = pts[j] - pts[j - 1]; tg /= mm(tg)
            for s in (-1, 1): b = len(V); p = pts[j]; q = p + sd * s * w + tg * w * .35 - [0, 0, w * .22]; V += [p - tg * .010, p + tg * .012, q + tg * .006, q - tg * .004]; U += [[.45, .3], [.55, .3], [.55, .8], [.45, .8]]; F += [[b, b + 1, b + 2], [b, b + 2, b + 3]]
        out.append(Geo(V, F, U, "leaf_cut", 180))
    return merge(out)


def make(name):
    R = Room(name, 1024); rn = np.random.default_rng(5); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n)
    f = quad([-W, 0, 0], [W, 0, 0], [W, L, 0], [-W, L, 0], "terracotta", 8, 10); R.lmap(f.chart(0, lambda V: V[:, :2]))
    # ---- low wall of white brick with a stone sill, all round but the south; the house wall with an old white door
    Ws = dict(w=Wall([-W, 0, 0], [0, 1, 0], [1, 0, 0]), n=Wall([-W, L, 0], [1, 0, 0], [0, -1, 0]), e=Wall([W, L, 0], [0, -1, 0], [-1, 0, 0]))
    for i, (k, ln) in enumerate((("w", L), ("n", 2 * W), ("e", L))): R.lmap(Ws[k](quad([0, 0, 0], [ln, 0, 0], [ln, DADO, 0], [0, DADO, 0], "limestone", 6, 2)).chart(1 + i, lambda V, i=i: np.stack([V[:, 1] if i != 1 else V[:, 0], V[:, 2]], 1))); v(fine(Ws[k](sweep([(-.10, -.05), (.045, -.05), (.055, -.04), (.055, -.008), (.045, 0), (-.10, 0)], [[0, DADO + .05, 0], [ln, DADO + .05, 0]], "limestone", up=(0, 1, 0))), .3), "sill")
    S = Wall([W, 0, 0], [-1, 0, 0], [0, 1, 0]); dx0, dx1, dh = 1.95, 2.85, 2.12; ts = np.linspace(-1, 1, 25); top = [roof(t) for t in ts]
    # the house wall follows the vault: columns of quads, with a hole for the door
    xs = np.unique(np.r_[np.linspace(0, 2 * W, 17), dx0, dx1]); ht = lambda x: np.interp(abs(x - W), [abs(q[0]) for q in top[12:]], [q[1] for q in top[12:]]); gs = []
    for a, b in zip(xs, xs[1:]):
        z0 = dh if dx0 - 1e-6 <= a and b <= dx1 + 1e-6 else 0
        for q in range(8): t0, t1 = q / 8, (q + 1) / 8; za = lambda x, t: z0 + (ht(x) - z0) * t; V = A([a, za(a, t0), 0], [b, za(b, t0), 0], [b, za(b, t1), 0], [a, za(a, t1), 0]) if False else np.array([[a, za(a, t0), 0], [b, za(b, t0), 0], [b, za(b, t1), 0], [a, za(a, t1), 0]]); gs.append(Geo(V, [[0, 1, 2], [0, 2, 3]], V[:, :2] / 2.2, "plaster", 60))
    R.lmap(S(merge(gs)).chart(5, lambda V: V[:, [0, 2]])); v(S(P.casing(dx0, dx1, dh, "plaster_w"))); dl = P.door_leaf(dx1 - dx0 - .006, dh - .01, P.two_panel(dx1 - dx0, dh), mat="plaster_w", handle="right"); v(S(fine(dl, .2).mv(dx0 + .003, .006, -.03)), "door", S(Geo([[dx0, 0, -.03]], [[0, 0, 0]], [[0, 0]])).V[0]); v(S(quad([dx0 - .02, 0, -.12], [dx1 + .02, 0, -.12], [dx1 + .02, dh + .02, -.12], [dx0 - .02, dh + .02, -.12], "black")))
    v(fine(S(sweep([(0, .10), (.010, .10), (.016, .09), (.016, 0)], [[0, 0, 0], [dx0 - .15, 0, 0]], "plaster_w", up=(0, 1, 0))), .3))
    # ---- iron: posts, arches, purlins, glazing bars; the glass stands behind them
    ir = []; ys = np.linspace(0, L, 6); wall_x = np.linspace(-W, W, 6)
    for y in ys: ir.append(tube([[(-W + .012), y, DADO], [(-W + .012), y, EAVE]], .019, 8, "iron")); ir.append(tube([[W - .012, y, DADO], [W - .012, y, EAVE]], .019, 8, "iron")); ir.append(tube([[x * .993, y, z] for x, z in top], .017, 8, "iron", caps=False))
    for y0, y1 in zip(ys, ys[1:]):
        m = (y0 + y1) / 2; ir += [tube([[s * (W - .006), m, DADO], [s * (W - .006), m, EAVE]], .0075, 6, "iron") for s in (-1, 1)] + [tube([[x * .997, m, z] for x, z in top], .0075, 6, "iron", caps=False)]
    for z in (DADO + .06, 1.42, 2.10, EAVE): ir += [tube([[s * (W - .008), 0, z], [s * (W - .008), L, z]], .012 if z != EAVE else .026, 8, "iron") for s in (-1, 1)]; ir.append(tube([[-W, L - .008, z], [W, L - .008, z]], .012 if z != EAVE else .024, 8, "iron"))
    for t in (-.62, -.30, 0, .30, .62): x, z = roof(t); ir.append(tube([[x * .995, 0, z], [x * .995, L, z]], .011 if t else .022, 8, "iron"))
    for x in wall_x[1:-1]: ir.append(tube([[x, L - .010, DADO], [x, L - .010, ht(x + W)]], .012, 6, "iron"))
    for x in (wall_x[1:] + wall_x[:-1]) / 2: ir.append(tube([[x, L - .006, DADO], [x, L - .006, ht(x + W)]], .0065, 5, "iron"))
    for s in (-1, 1):                                                                       # scrolls in the corners of the gable
        for q in (.16, .30): a = np.linspace(0, 1.5 * np.pi, 20); ir.append(tube(np.stack([s * (W - .18 - q * .8) + q * .42 * (1 - a / 7) * np.cos(a) * s, np.full(20, L - .03), EAVE - .16 - q * .4 + q * .42 * (1 - a / 7) * np.sin(a)], 1), .0055, 5, "iron", caps=False))
    v(fine(merge(ir), .5).mat("metal_white"), "iron")
    gl = [quad([s * (W + .004), 0, DADO], [s * (W + .004), L, DADO], [s * (W + .004), L, EAVE], [s * (W + .004), 0, EAVE], "glass", 1, 1) for s in (-1, 1)] + [quad([-W, L + .004, DADO], [W, L + .004, DADO], [W, L + .004, EAVE], [-W, L + .004, EAVE], "glass", 1, 1)]
    gb = [Geo([[0, L + .004, EAVE]] + [[x, L + .004, z] for x, z in top], [[0, i + 1, i + 2] for i in range(24)], [[0, EAVE]] + [[x, z] for x, z in top], "glass", 60)]; V = np.array([[[x * 1.003, y, z + .004] for x, z in top] for y in (0, L)]); ro = Geo(V, grid_faces(2, 25), np.stack([np.repeat(A(0, L)[:, None], 25, 1), np.repeat(_pt(np.array(top))[None], 2, 0)], -1), "glass", 80); v(merge(gl + gb), "glass_wall"); v(ro, "glass_roof")
    # ---- the iron bed: white, thin mattress, a sheet, a quilt pushed down; somebody has laid him here
    bx, by, bl, bw = -.62, 1.06, 1.92, .82; bz = .47; be = []
    for sy, hh in ((-1, 1.02), (1, .74)):
        y = by + sy * bl / 2; be += [tube([[bx + s * bw / 2, y, 0], [bx + s * bw / 2, y, hh - .10]], .014, 9, "iron") for s in (-1, 1)]; a = np.linspace(0, np.pi, 21); be.append(tube(np.stack([bx - bw / 2 * np.cos(a), np.full(21, y), hh - .10 + .16 * np.sin(a) ** .8], 1), .014, 9, "iron", caps=False)); be.append(tube([[bx - bw / 2, y, bz - .02], [bx + bw / 2, y, bz - .02]], .011, 7, "iron")); be.append(tube([[bx - bw / 2, y, hh - .12], [bx + bw / 2, y, hh - .12]], .008, 6, "iron"))
        for x in np.linspace(bx - bw / 2 + .10, bx + bw / 2 - .10, 5): be.append(tube([[x, y, bz], [x, y, hh - .10 + .15 * np.sin(np.arccos(np.clip(-(x - bx) / (bw / 2), -1, 1))) ** .8]], .006, 6, "iron")); be.append(lathe([[0, -.012], [.012, -.006], [.012, .006], [0, .012]], 8, "brass").mv(x, y, hh - .12))
        be += [lathe([[.012, 0], [.020, .012], [.020, .026], [.010, .038], [0, .040]], 12, "brass").mv(bx + s * bw / 2, y, hh - .10) for s in (-1, 1)]
    be += [rbox(.028, bl, .035, .004, "iron", "y").mv(bx + s * (bw / 2 - .01), by, bz - .04) for s in (-1, 1)]; v(fine(merge(be), .3).mat("metal_white"), "bed")
    x, y = np.meshgrid(np.linspace(-1, 1, 34), np.linspace(-1, 1, 70), indexing="ij"); e = np.clip(1 - np.maximum(np.abs(x) ** 10, np.abs(y) ** 16), 0, 1) ** .5; body = np.exp(-(x / .34) ** 2) * np.clip(1 - ((y + .05) / .85) ** 4, 0, 1); m = Geo(np.stack([bx + x * bw * .485 * (1 + .0 * y), by + y * bl * .488, bz - .02 + .13 * e - .020 * body + .006 * N.fbm2(x * 4, y * 8, 3, 1, 4)], -1), grid_faces(34, 70), np.stack([x * .4, y * .96], -1), "linen", 75); v(m, "sheet")
    drop = lambda s_: (s_ > 1) * (s_ - 1); u, w = np.meshgrid(np.linspace(-1.55, 1.75, 56), np.linspace(0, 1, 44), indexing="ij"); over = np.maximum(np.abs(u) - 1, 0); xx = np.clip(u, -1.09, 1.09) + np.sign(u) * over * .05; zz = bz + .125 - over * .41 * (1 + .12 * np.sin(w * 17 + 2 * np.sign(u))); fold = .012 * N.fbm2(u * 2.2, w * 7, 9, 1.0, 4) + .014 * np.sin(w * 38 + 2.5 * N.fbm2(u, w * 3, 4, 1, 2)) * np.exp(-(w / .18) ** 2) + .022 * np.exp(-((w - .03) / .04) ** 2); out_ = np.sign(u) * np.minimum(over, .4) * .05 * (1 + np.sin(w * 15 + 1.3)) ; q = Geo(np.stack([bx + (xx * bw * .5) + out_, by + .02 + w * bl * .435 + .025 * np.sin(u * 2.3) * (1 - w), zz + fold * (over < .02) + .012], -1), grid_faces(56, 44), np.stack([u * .45, w * 1.0], -1), "sheet", 80); q = q if (np.cross(q.V[q.F[:, 1]] - q.V[q.F[:, 0]], q.V[q.F[:, 2]] - q.V[q.F[:, 0]])[:, 2].sum() > 0) else q.flip(); v(merge([q, q.copy().flip().mv(0, 0, -.004)]), "quilt")
    a, b = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(-1, 1, 21), indexing="ij"); e = np.clip((1 - np.abs(a) ** 3) * (1 - np.abs(b) ** 3), 0, 1) ** .42; dent = np.exp(-(a / .38) ** 2 - (b / .5) ** 2); p_ = [Geo(np.stack([bx + a * .33 * (1 - .06 * b ** 2), by - bl / 2 + .24 + b * .185 * (1 - .06 * a ** 2), bz + .125 + s * .058 * e + (.050 if s > 0 else .03) - (.050 * dent if s > 0 else 0) + .004 * N.fbm2(a * 3, b * 3, 6, 1, 3) * (s > 0)], -1), grid_faces(25, 21), np.stack([a * .33, b * .19], -1), "linen", 75) for s in (1, -1)]; v(merge([p_[0] if np.cross(p_[0].V[p_[0].F[0, 1]] - p_[0].V[p_[0].F[0, 0]], p_[0].V[p_[0].F[0, 2]] - p_[0].V[p_[0].F[0, 0]])[2] > 0 else p_[0].flip(), p_[1]]), "sheet")
    # ---- small table with tea that is still warm, a watering can, a low chair of iron
    tx, ty = .16, .62; tb = [lathe([[0, .600], [.23, .600], [.236, .606], [.236, .614], [.23, .620], [0, .620]], 32, "marble"), lathe([[.17, 0], [.17, .014], [.03, .035], [.018, .08], [.014, .30], [.022, .33], [.014, .36], [.014, .56], [.06, .600]], 20, "iron").mat("metal_white")]; v(fine(merge(tb), .16).mv(tx, ty, 0), "table"); cup = lathe([[0, 0], [.022, 0], [.024, .006], [.034, .030], [.040, .058], [.0415, .062], [.0385, .060], [.032, .030], [.020, .010], [0, .008]], 24, "porcelain"); sc = lathe([[0, 0], [.03, 0], [.034, .004], [.066, .012], [.070, .015], [.064, .014], [.030, .007], [0, .006]], 28, "porcelain"); hd_ = tube(catmull([[.036, 0, .048], [.056, 0, .050], [.060, 0, .030], [.032, 0, .018]], 5), .0032, 6, "porcelain"); tea = lathe([[0, .050], [.0375, .050]], 20, "tea"); v(merge([merge([cup, hd_, tea]).mv(0, 0, .006), sc]).rot("z", 40).mv(tx - .05, ty + .04, .620), "cup")
    can = [lathe([[0, 0], [.095, 0], [.100, .006], [.100, .19], [.094, .20], [.07, .205]], 24, "metal_red"), tube(catmull([[.09, 0, .05], [.20, 0, .12], [.30, 0, .27]], 5), np.linspace(.019, .012, 11), 9, "metal_red"), lathe([[.012, 0], [.034, .03], [.034, .036], [0, .042]], 14, "metal_red").rot("y", 48).mv(.30, 0, .27), tube(catmull([[-.095, 0, .16], [-.17, 0, .19], [-.16, 0, .06], [-.095, 0, .04]], 5), .007, 7, "metal_red")]; v(merge(can).rot("z", 205).mv(1.05, .55, 0), "can")
    # ---- plants
    pl = lambda x, y, r, h, g, sd=0: (v(pot(r, h, sd).mv(x, y, 0), "pots"), v(g.mv(x, y, h * .87), "plants"))
    tr = lambda h, sd, n=1: merge([tube(catmull([[0, 0, 0], [.03 * np.sin(sd + k), .03 * np.cos(sd + k), h * .5], [.05 * np.sin(sd * 2 + k * 2), .05 * np.cos(sd + k), h]], 5), np.linspace(.030, .018, 11), 8, "stem") for k in range(n)])
    pl(1.12, 3.78, .25, .40, merge([tr(.9, 2), crown(11, .72, .155, 78, 88, .34, 3, z0=.88)])); pl(-1.12, 3.82, .23, .36, merge([tr(.65, 5), crown(10, .60, .14, 74, 80, .32, 8, z0=.63)])); pl(.12, 4.02, .19, .28, crown(13, .34, .125, 72, 60, .42, 21)); pl(1.24, 2.72, .18, .26, crown(14, .28, .10, 70, 55, .36, 33)); pl(-1.34, 2.72, .15, .22, fern(24, .52, 4)); pl(1.28, 1.78, .16, .24, fern(26, .56, 9)); pl(.72, 3.55, .13, .18, fern(20, .40, 15)); pl(1.30, 1.10, .13, .20, crown(11, .20, .075, 66, 50, .26, 44))
    for i, (x, y) in enumerate(((-1.46, .62), (-1.46, 1.40), (-1.46, 2.10), (1.46, 2.2), (-.55, 4.27), (.62, 4.27))): r_ = .062 + .012 * (i % 3); v(pot(r_, .11 + .02 * (i % 2), i).mv(x, y, DADO + .05), "pots"); v((crown(8 + i, .10 + .02 * (i % 3), .038, 68, 45, .10, 60 + i) if i % 2 else fern(12, .20, 70 + i)).mv(x, y, DADO + .05 + .10), "plants")
    pl(-.62, 3.92, .17, .24, crown(15, .30, .11, 74, 58, .46, 91)); pl(1.34, 3.22, .15, .20, crown(12, .36, .10, 76, 70, .52, 97)); pl(-1.38, 3.28, .16, .22, merge([tr(.42, 9), crown(12, .40, .10, 76, 78, .30, 101, z0=.40)])); pl(.62, 3.98, .15, .20, merge([tr(1.15, 12), crown(12, .58, .12, 78, 92, .30, 107, z0=1.13)])); pl(1.36, 2.24, .12, .17, fern(20, .44, 111)); pl(.36, 3.62, .11, .15, crown(9, .20, .07, 66, 50, .22, 113))
    for i, (x, y, z) in enumerate(((-.95, 2.35, 2.62), (.92, 2.95, 2.50), (-.2, 3.72, 2.95))):                                              # hanging baskets: ferns that come down
        g = lathe([[0, -.13], [.07, -.12], [.13, -.05], [.145, .02], [.135, .02], [0, -.01]], 20, "terracotta"); v(g.mv(x, y, z), "pots"); v(merge([tube([[x + .135 * np.cos(a), y + .135 * np.sin(a), z + .02], [x, y, z + .42]], .0016, 4, "iron", caps=False) for a in (0, 2.09, 4.19)] + [tube([[x, y, z + .42], [x, y, ht(x + W) - .02]], .002, 4, "iron", caps=False)]), "iron"); v(merge([fern(34, .62, 120 + i), crown(9, .16, .05, 40, 60, .22, 130 + i)]).mv(x, y, z), "plants")
    # a creeper that has gone up the iron and hangs from the ridge; flowers on it: white
    def creep(path, sd, dens=26, hang=0):
        p = catmull(path, 8); v(tube(p, np.linspace(.0065, .0025, len(p)), 5, "stem"), "plants"); r = np.random.default_rng(sd); s = np.r_[0, np.cumsum(mm(np.diff(p, axis=0), axis=1))]; out = []
        for q in np.arange(.08, s[-1], 1 / dens): c = np.array([np.interp(q, s, p[:, k]) for k in range(3)]); l = r.uniform(.045, .085); out.append(leaf(l, l * .42, 40, nv=5, nu=3, seed=int(q * 97) + sd).rot("x", r.uniform(-50, 30)).rot("z", r.uniform(0, 360)).mv(*(c + r.normal(0, .012, 3))))
        v(merge(out), "plants"); return p, s
    creep([[-1.50, 3.05, .60], [-1.55, 3.08, 1.5], [-1.53, 3.02, 2.6], [-1.30, 2.92, 3.35], [-.80, 2.75, 3.92], [-.30, 2.62, 4.06], [.10, 2.5, 3.98], [.22, 2.45, 3.55]], 5); creep([[-1.50, 3.1, .60], [-1.54, 3.5, 1.3], [-1.52, 3.9, 2.2], [-1.35, 4.3, 2.9], [-.7, 4.33, 3.2]], 8); creep([[1.50, 3.3, .60], [1.55, 3.4, 1.6], [1.53, 3.5, 2.7], [1.15, 3.4, 3.5], [.55, 3.2, 3.98], [.40, 3.1, 3.6]], 12); creep([[-.35, 1.5, 4.08], [-.32, 1.5, 3.75], [-.36, 1.52, 3.35]], 17, 30); creep([[.50, 1.9, 4.02], [.52, 1.88, 3.6], [.48, 1.9, 3.15]], 23, 30)
    fl = []
    for i, (x, y, z) in enumerate(((-1.44, 3.06, 1.86), (-1.2, 2.88, 3.42), (-.62, 2.70, 3.93), (.20, 2.44, 3.60), (-1.42, 3.95, 2.35), (1.44, 3.46, 2.3), (.42, 3.1, 3.66), (-.36, 1.52, 3.38), (.48, 1.9, 3.2))):
        r = np.random.default_rng(i); fl.append(merge([leaf(.055, .021, 55, nv=5, nu=3, seed=i * 9 + k).mat("petal_w").rot("x", 28).rot("z", k * 72 + r.uniform(0, 9)) for k in range(5)] + [lathe([[0, 0], [.006, .002], [.005, .010], [0, .012]], 7, "stem")]).rot("x", r.uniform(20, 80)).rot("z", r.uniform(0, 360)).mv(x, y, z))
    v(merge(fl), "flowers")
    for i in range(16): x, y = rn.uniform(-1.4, 1.4), rn.uniform(1.6, 4.2); l = rn.uniform(.04, .09); v(leaf(l, l * .4, 25, nv=5, nu=3, seed=i).rot("z", rn.uniform(0, 360)).mv(x, y, .006), "plants")
    # ---- light: the sky does everything
    R.light("world", None, 1.0, 0); R.light("sun", [0, 0, 30], 2.2, 1, dir=[-.55, -.62, -.56], angle=.35); R.light("area", [.0, -.05, 1.2], 12, 2, dir=[0, 1, -.1], size=(.8, 1.6))
    R.block += [quad([-9, -.4, -3], [9, -.4, -3], [9, -.4, 7], [-9, -.4, 7], "limestone")]
    b_ = lambda x0, y0, x1, y1, z1=3, **k: dict(b=[x0, y0, x1, y1], z=[0, z1], **k)
    R.meta.update(col=[b_(-W - .3, -.3, W + .3, .02), b_(-W - .3, L - .10, W + .3, L + .3), b_(-W - .3, 0, -W + .10, L), b_(W - .10, 0, W + .3, L), b_(bx - bw / 2, .08, bx + bw / 2, by + bl / 2 + .02, .7, id="bed"), dict(c=[tx, ty, .24], z=[0, .7]), dict(c=[1.12, 3.78, .30], z=[0, 1]), dict(c=[-1.12, 3.82, .28], z=[0, 1]), dict(c=[.12, 4.02, .24], z=[0, 1]), dict(c=[1.24, 2.72, .22], z=[0, 1]), dict(c=[-1.34, 2.72, .2], z=[0, 1]), dict(c=[1.28, 1.78, .2], z=[0, 1]), dict(c=[.72, 3.55, .17], z=[0, 1])],
                  floor=[dict(b=[-W, 0, W, L], z=0, m="stone")], pt=dict(lie=[bx, by - bl / 2 + .26, bz + .30, 0], sit=[bx + .10, by - .12, 1.12, 20], stand=[.42, 1.55, 0, 10], door=[W - (dx0 + dx1) / 2, .5, 0, 180], chest=[bx, by - .42, bz + .30, 0]), eye=[0, 1.8, 1.5], box=[-W, 0, 0, W, L, TOP], levels=[1, .5, 0], probe_at=[[a, b, h] for a in (-.7, .6) for b in (.7, 2.2, 3.4) for h in (.6, 1.5, 2.6)])
    return R


if __name__ == "__main__":
    import dressing as DM
    H.main(lambda n: DM.sunroom(make(n)))
