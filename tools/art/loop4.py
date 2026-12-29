"""python loop4.py OUTDIR [names…]   the things of the fourth loop -> loop4.glb. No baked light, they move.
vine + bloom (a dead creeper that came in through the window, and one blue flower on it), rocker (the old woman's chair), ball, sweater, needle, frame_l (gilded mirror in the living room), frame_s (the big one in the studio), carkey, kalava"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit, room as RM, human as H, props as P, nature as N
from weapons import static
kit.TILE.update(knit_red=.115, trim_gold=1, cart_gold=1); A = lambda *q: np.array(q, float); mm = np.linalg.norm; rnd = np.random.default_rng


def leafy(l, w, bend, mat, seed=0, curl=.0, nv=8, nu=5, fold=.18):
    """a small leaf from the origin along +y; dead ones curl"""
    r = rnd(seed); v = np.linspace(0, 1, nv); u = np.linspace(-1, 1, nu); ww = w * np.sin(np.pi * v ** .78) ** .85; ww[0] = w * .10; ww[-1] = 0; an = np.radians(np.r_[0, np.cumsum(np.full(nv - 1, bend / (nv - 1)))]); y = np.r_[0, np.cumsum(np.cos(an[1:]))] * l / (nv - 1); z = np.r_[0, np.cumsum(-np.sin(an[1:]))] * l / (nv - 1); c = curl * np.sin(v * 2.4)[:, None] * 2.4 * u[None]
    X = np.where(np.abs(c) > 1e-4, np.sin(c) / np.where(np.abs(c) > 1e-4, c, 1), 1) * u[None] * ww[:, None]; Z = np.where(np.abs(c) > 1e-4, (1 - np.cos(c)) / np.where(np.abs(c) > 1e-4, c, 1), 0) * u[None] * ww[:, None]; V = np.stack([X, np.repeat(y[:, None], nu, 1), z[:, None] + Z + fold * np.abs(u)[None] * ww[:, None] + r.normal(0, .02 * w, (nv, nu))], -1); return Geo(V, grid_faces(nv, nu), np.stack([np.repeat(u[None] * .5 + .5, nv, 0), np.repeat(v[:, None], nu, 1)], -1), mat, 180)


def vine():
    """origin: the lower right corner of the window opening, inside. It comes over the sill, climbs along the frame and hangs over the curtain rod's end. x along the wall, y into the room"""
    r = rnd(9); g = []; P0 = catmull([[-.02, -.10, .02], [.02, -.02, .05], [.05, .035, .16], [.02, .05, .36], [.07, .045, .58], [.03, .05, .80], [.075, .055, 1.00], [.05, .07, 1.17], [-.03, .10, 1.28], [-.12, .125, 1.31]], 9); n = len(P0); rad_ = np.interp(np.linspace(0, 1, n), [0, .2, .7, 1], [.0075, .0062, .0042, .0022]) * (1 + .16 * r.normal(size=n)); g.append(tube(P0, rad_, 7, "stem_dead"))
    P1 = catmull([[-.10, -.10, .01], [-.05, .01, .035], [.01, .045, .20], [.075, .03, .42], [.015, .032, .66], [.055, .035, .86], [.015, .045, 1.04]], 8); g.append(tube(P1, np.interp(np.linspace(0, 1, len(P1)), [0, 1], [.0052, .0016]), 6, "stem_dead"))                      # a second one winds round the first
    tw = [catmull([P0[k], P0[k] + d * .5 + [0, .012, .012], P0[k] + d], 4) for k, d in ((22, A(-.13, .05, .04)), (34, A(.10, .035, .07)), (47, A(-.15, .06, -.03)), (58, A(.09, .05, .05)), (66, A(-.10, .06, .06)))]
    for q in tw: g.append(tube(q, np.linspace(.0026, .0010, len(q)), 5, "stem_dead"))
    for k in range(7):                                                                          # tendrils: small dry springs
        b = P0[r.integers(14, n - 8)]; a = np.linspace(0, r.uniform(9, 15), 26); d = r.normal(size=3) * [1, .4, 1]; d[1] = abs(d[1]); d /= mm(d); s = np.cross(d, [0, 0, 1.]); s /= mm(s) + 1e-9; w = np.cross(d, s); e = .011 * (1 - a / 22); g.append(tube([b + d * (.012 + .055 * t / a[-1]) + e[i] * (np.cos(t) - 1) * s + e[i] * np.sin(t) * w for i, t in enumerate(a)], np.linspace(.0010, .0005, 26), 4, "stem_dead", caps=False))
    for k in range(17):                                                                         # leaves that have been dead for a long time
        c = P0[int(r.integers(12, n - 3))] if k < 11 else tw[k % 5][-1]; l = r.uniform(.028, .055); g.append(leafy(l, l * .36, r.uniform(20, 90), "leaf_dry", k, r.uniform(.5, 1.3)).rot("x", r.uniform(-75, -20)).rot("z", r.uniform(-70, 70)).mv(*(c + r.normal(0, .003, 3))))
    sh = catmull([P0[-1], P0[-1] + [-.05, .015, -.004], P0[-1] + [-.10, .030, -.035], P0[-1] + [-.125, .046, -.085]], 7); g.append(tube(sh, np.linspace(.0021, .0017, len(sh)), 6, "stem_live"))        # and here it is green
    for k, (t, a, l) in enumerate(((5, 60, .030), (9, -70, .036), (13, 50, .040), (13, -60, .034), (17, 75, .026))): g.append(leafy(l, l * .33, 26, "leaf_live", 40 + k, .15).rot("x", -18).rot("z", a).mv(*sh[t]))
    return merge(g), sh[-1], sh[-1] - sh[-3]


def bloom():
    """butterfly pea. Origin = where the stalk holds it, looks to +y, the big petal hangs down (as they do)"""
    nu, nv = 27, 15; u = np.linspace(-1, 1, nu); v = np.linspace(0, 1, nv); U, V_ = np.meshgrid(u, v, indexing="ij"); R = .027 * (1 + .045 * np.sin(U * 9 + 1) * V_ ** 3); w = np.sin(np.pi * np.clip(V_ * .93 + .02, 0, 1) ** .62) ** .70 * .82; x = R * U * w * 1.02; z = -.046 * V_ + .003 * np.abs(U) ** 2 * V_; edge = V_ ** 2 * .5 + np.abs(U) ** 3 * .5; y = .011 + .017 * np.sin(np.pi * .55 * V_) - .010 * V_ ** 3 + .0042 * np.sin(U * 11 + V_ * 5) * edge ** 1.6 - .004 * (1 - np.abs(U) ** 1.5) * (1 - V_) - .0018 * np.exp(-(U / .05) ** 2) * V_
    big = Geo(np.stack([x, y, z], -1), grid_faces(nu, nv), np.stack([U * .5 + .5, V_], -1), "aparajita", 180); g = [big]
    for s in (-1, 1): q = leafy(.017, .0062, 60, "aparajita", 3 + s, .7, 7, 5); q.UV = q.UV * [.3, .3] + [.35, .62]; g.append(q.rot("x", -78).rot("z", 14 * s).mv(s * .0032, .017, -.004))
    keel = lathe([[0, 0], [.0026, .003], [.0030, .007], [.0014, .011], [0, .012]], 8, "stem_live").rot("x", -100).mv(0, .012, -.004); g.append(keel); g.append(lathe([[0, -.002], [.0032, 0], [.0044, .005], [.0052, .010], [.0046, .010], [0, .004]], 10, "stem_live").rot("x", -82)); g += [leafy(.011, .0028, 24, "stem_live", 9 + k, .3, 5, 3).rot("x", -30).rot("y", k * 72).mv(0, .003, 0) for k in range(5)]; g.append(tube(catmull([[0, .001, 0], [0, -.006, .006], [0, -.007, .017]], 4), .0011, 5, "stem_live")); return merge(g)


def spin(pr, a, b, mat="oak_dark", seg=12, m=None):
    """turned wood between two points. pr: [[radius, 0..1]…]"""
    a, b = A(*a), A(*b); d = b - a; L = mm(d); g = lathe([[0, 0]] + [[r_, t * L] for r_, t in pr] + [[0, L]], seg, mat, uvs=1.2); z = d / L; x = np.cross([0, 1, 0], z); x = x / mm(x) if mm(x) > 1e-4 else A(1, 0, 0); y = np.cross(z, x); g.V = (g.V @ np.stack([x, y, z]).astype(np.float32)) + a.astype(np.float32); return g


def rocker():
    """an old rocking chair with a high back of spindles. Looks to +y. Origin: on the floor, under the middle of the runners"""
    g = []; RR = 1.05; run = lambda y: RR - np.sqrt(RR * RR - y * y); vs = [[.006, 0], [.012, .03], [.0165, .10], [.012, .16], [.018, .22], [.0205, .34], [.017, .52], [.0215, .66], [.013, .76], [.018, .81], [.018, .88], [.012, .97], [.006, 1]]
    for s in (-1, 1):
        x = s * .245; y = np.linspace(-.50, .43, 28); z = run(y) + .016; pth = np.stack([np.full(28, x + s * .012 * 0), y, z], 1); h_ = np.interp(y, [-.5, -.42, .36, .43], [.010, .017, .017, .008]); V = [];
        for i in range(28): V.append([[x + a_ * .013, y[i], z[i] + b_ * h_[i]] for a_, b_ in ((-1, -.8), (-.7, -1), (.7, -1), (1, -.8), (1, .7), (.6, 1), (-.6, 1), (-1, .7), (-1, -.8))])
        V = np.array(V); t = np.r_[0, np.cumsum(mm(np.diff(pth, axis=0), axis=1))]; g.append(Geo(V, grid_faces(28, 9), np.stack([np.repeat(np.linspace(0, .1, 9)[None], 28, 0), np.repeat(t[:, None], 9, 1)], -1) / 1.2, "oak_dark", 40).flip()); e = Geo(V[-1], [[0, k, k + 1] for k in range(1, 7)], V[-1][:, :2], "oak_dark", 20); g += [e, Geo(V[0], [[0, k + 1, k] for k in range(1, 7)], V[0][:, :2], "oak_dark", 20)]; g.append(lathe([[0, 0], [.012, .002], [.017, .012], [.012, .022], [0, .025]], 12, "oak_dark").rot("x", -90).mv(x, .418, run(.42) + .017))
        f, bk = A(s * .222, .215, .415), A(s * .200, -.200, .405); g += [spin(vs, [x, .245, run(.245) + .028], f), spin(vs, [x, -.250, run(.25) + .028], bk)]
        g.append(spin([[.007, 0], [.010, .08], [.0125, .5], [.010, .92], [.007, 1]], [x * .97, .235, .20], [x * .95, -.235, .20], seg=9))
        pu = [[.008, 0], [.013, .05], [.0175, .13], [.012, .19], [.0175, .27], [.0150, .60], [.0185, .74], [.012, .80], [.016, .85], [.014, .95], [.008, 1]]; top = A(s * .232, -.355, 1.075); g.append(spin(pu, [s * .206, -.195, .43], top)); g.append(lathe([[0, -.004], [.010, 0], [.0185, .016], [.012, .032], [.007, .036], [.013, .046], [.008, .058], [0, .062]], 14, "oak_dark").rot("x", 14).mv(*top))
        # arm: a flat board that curls at the end, worn pale by hands
        ay = np.linspace(-.262, .245, 22); az = .665 + .012 * np.sin((ay + .26) * 6) - .030 * np.clip((ay - .17) / .075, 0, 1) ** 2; ax = s * (.232 + .020 * np.clip((ay + .26) / .5, 0, 1)); aw = np.interp(ay, [-.262, -.1, .15, .22, .245], [.016, .022, .033, .035, .022]); V = np.array([[[ax[i] + a_ * aw[i], ay[i], az[i] + b_ * .0105] for a_, b_ in ((-1, -.4), (-.85, -1), (.85, -1), (1, -.4), (1, .4), (.80, 1), (-.80, 1), (-1, .4), (-1, -.4))] for i in range(22)]); q = Geo(V, grid_faces(22, 9), np.stack([np.repeat(np.linspace(0, .1, 9)[None], 22, 0), np.repeat(ay[:, None], 9, 1)], -1) / 1.2, "oak_dark", 40).flip(); g += [q, Geo(V[-1], [[0, k, k + 1] for k in range(1, 7)], V[-1][:, :2], "oak_dark", 20)]
        g += [spin([[.007, 0], [.012, .12], [.0165, .35], [.011, .55], [.0145, .75], [.009, 1]], [s * .222, .175, .44], [s * .246, .195, .660], seg=10), spin([[.006, 0], [.010, .4], [.007, 1]], [s * .212, -.02, .44], [s * .238, -.02, .665], seg=8), spin([[.006, 0], [.010, .4], [.007, 1]], [s * .214, .08, .44], [s * .242, .085, .665], seg=8)]
    g += [spin([[.007, 0], [.011, .1], [.015, .5], [.011, .9], [.007, 1]], [-.236, .236, .235], [.236, .236, .235], seg=10), spin([[.006, 0], [.012, .5], [.006, 1]], [-.236, -.228, .20], [.236, -.228, .20], seg=9), spin([[.006, 0], [.012, .5], [.006, 1]], [-.236, .02, .20], [.236, .02, .20], seg=9)]
    # seat: a board with a hollow, and on it a thin cushion in faded cloth
    n = 25; a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing="ij"); W_ = np.interp(b, [-1, 1], [.225, .262]); xx, yy = a * W_, b * .232; zz = .432 - .013 * np.clip(1 - a ** 2, 0, 1) * np.clip(1 - (b * .9 + .2) ** 2, 0, 1); g.append(Geo(np.stack([xx, yy, zz], -1), grid_faces(n, n), np.stack([xx, yy], -1) / 1.2, "oak_dark", 60)); o = [[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]; ed = np.array([[A(p[0] * (.225 if p[1] < 0 else .262), p[1] * .232, z) for z in (.402, .432)] for p in o]); k = Geo(ed, grid_faces(5, 2), np.stack([np.repeat(np.arange(5)[:, None] * .4, 2, 1), np.repeat([[0, .03]], 5, 0)], -1), "oak_dark", 20); g.append(k); g.append(Geo([[p[0] * (.225 if p[1] < 0 else .262), p[1] * .232, .402] for p in o[:4]], [[0, 2, 1], [0, 3, 2]], np.array(o[:4]) * .2, "oak_dark", 20))
    e = np.clip((1 - np.abs(a) ** 5) * (1 - np.abs(b) ** 5), 0, 1) ** .42; dent = np.exp(-((np.abs(a) - .34) / .34) ** 2 - ((b + .1) / .6) ** 2) * .013; q = lambda s_: Geo(np.stack([xx * .93, yy * .92, .436 + (.004 + .036 * e - dent * e + .0016 * N.fbm2(a * 4, b * 4, 3, 1, 3) if s_ > 0 else 0 * e)], -1), grid_faces(n, n), np.stack([xx, yy], -1) / .5, "seatcloth", 80); g += [q(1), tube([[p[0] * .93 * (.225 if p[1] < 0 else .262), p[1] * .213, .441] for p in o], .0042, 6, "seatcloth", caps=False)]
    # back: rails and spindles, a carved crest with a flower
    c0, c1 = A(0, -.198, .47), A(0, -.348, 1.035); bw = lambda t: .205 + .024 * t
    for t, r_ in ((.0, .012), ): g.append(spin([[.008, 0], [r_ * 1.2, .5], [.008, 1]], [-bw(t), *(c0 + (c1 - c0) * t)[1:]], [bw(t), *(c0 + (c1 - c0) * t)[1:]], seg=10))
    for k in range(7): x = (k - 3) * .056; g.append(spin([[.0045, 0], [.006, .06], [.0098, .22], [.006, .34], [.0075, .52], [.0055, .70], [.0085, .86], [.0045, 1]], [x, *(c0 + [0, -.018 * (1 - (k - 3) ** 2 / 12), .0])[1:]], [x * 1.12, *(c1 + [0, -.020 * (1 - (k - 3) ** 2 / 12), -.055])[1:]], seg=9))
    nx, ny = 61, 19; a, b = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, ny), indexing="ij"); hh = .098 + .060 * np.exp(-(a / .42) ** 2) - .022 * np.abs(a) ** 3; X = a * .232; Z = 1.000 + b * hh; cv = -.020 * (1 - a ** 2); ro = np.hypot(X / 1.0, Z - 1.078); th_ = np.arctan2(Z - 1.078, X); ros = np.clip(1 - ro / .046, 0, 1) * (.6 + .4 * np.cos(th_ * 8)) * (ro > .010) + np.exp(-(ro / .008) ** 2); sc = np.exp(-((np.abs(X) - .115 - .03 * np.sin((Z - 1.06) * 60)) / .010) ** 2) * (np.abs(a) < .86) * .8 + np.exp(-((np.abs(X) - .165 + .02 * np.cos((Z - 1.03) * 70)) / .008) ** 2) * .6; rim = np.clip(np.minimum(np.minimum(b, 1 - b) / .10, (1 - np.abs(a)) / .05), 0, 1) ** .5; rel = .010 * rim + .0075 * (ros + sc) * rim
    for s_ in (1, -1): V = np.stack([X, -.350 - .245 * (Z - 1.035) + cv + s_ * (rel if s_ > 0 else .010 * rim), Z], -1); q = Geo(V, grid_faces(nx, ny), np.stack([Z, X], -1) / 1.2, "oak_dark", 70); g.append(q if s_ < 0 else q.flip())
    return merge(g)


def ball(r=.052, seed=3):
    """a ball of wool, wound: great circles that lie on each other"""
    q = rnd(seed); g = [lathe([[r * .955 * np.cos(t), r * .955 * np.sin(t)] for t in np.linspace(-np.pi / 2, np.pi / 2, 13)], 20, "wool_r")]
    for b in range(8):
        ax = q.normal(size=3); ax /= mm(ax); u = np.cross(ax, [0, 0, 1.]); u /= mm(u); w = np.cross(ax, u)
        for k in range(8):
            o = (k - 3.5) * .0062 + q.normal(0, .0006); rr = np.sqrt(max(r * r - o * o, 1e-6)) + .0006 * b * .5; t = np.linspace(0, 2 * np.pi, 25) + q.random() * 6; p = ax * o + rr * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * w) + ax * (.0011 * np.sin(t * 2 + k))[:, None]; g.append(tube(p, .0030, 4, "wool_r", caps=False))
    return merge(g).mv(0, 0, r)


def sweater():
    """for somebody very small: the back is ready, one sleeve too, the other still hangs on the needle. Lies flat, z up, 24 cm wide"""
    n = 41; m = 47; a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m), indexing="ij"); r = rnd(4)
    def panel(x0, x1, y0, y1, z, rot=0, piv=(0, 0), th=.006, nx=22, ny=24, seed=0, hem=True):
        out = []
        for s in (1, -1):
            u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing="ij"); x = x0(v) + (x1(v) - x0(v)) * u; y = y0 + (y1 - y0) * v; e = np.clip(np.minimum(np.minimum(u, 1 - u) * nx / 2.6, np.minimum(v, 1 - v) * ny / 2.6), 0, 1) ** .5; rib = .0011 * np.sin(x * 2 * np.pi / .0082) * (v < .16) * hem; zz = z + (s * (th * .5 + rib + .0016 * N.fbm2(u * 4, v * 4, seed + 1, 1, 3)) * e if s > 0 else 0) + .0045 * N.fbm2(x * 9, y * 9, seed + 5, 1, 2) * e; q = Geo(np.stack([x, y, zz], -1), grid_faces(nx, ny), np.stack([x, y], -1) / kit.TILE["knit_red"], "knit_red", 80); q.V[:, :2] -= piv; q.rot("z", rot); q.V[:, :2] += piv; out.append(q if s > 0 else q.flip())
        return merge(out)
    neck = lambda v: 0
    g = [panel(lambda v: -.092 - .004 * v, lambda v: .092 + .004 * v, 0, .172, .006, nx=34, ny=34, seed=1), panel(lambda v: -.096 + .018 * np.clip(v * 1.3 - .3, 0, 1), lambda v: -.030 - .010 * np.sin(v * 1.5), .166, .205, .006, nx=14, ny=10, seed=2, hem=False), panel(lambda v: .030 + .010 * np.sin(v * 1.5), lambda v: .096 - .018 * np.clip(v * 1.3 - .3, 0, 1), .166, .205, .006, nx=14, ny=10, seed=3, hem=False)]
    g.append(tube(catmull([[-.036, .204, .010], [-.030, .178, .011], [0, .164, .012], [.030, .178, .011], [.036, .204, .010]], 6), .0038, 7, "knit_red"))
    g.append(panel(lambda v: -.026 - .010 * v, lambda v: .026 + .010 * v, 0, .135, .009, rot=-38, piv=(0, .135), nx=16, ny=26, seed=7).mv(-.098, .058, 0))                                                     # the finished sleeve
    g.append(panel(lambda v: -.036 + 0 * v, lambda v: .036 + 0 * v, 0, .052, .009, rot=142, piv=(0, 0), nx=16, ny=12, seed=8, hem=False).mv(.093, .186, 0))                                                           # the other: five rows long
    e = A(.093, .186) + (np.array([[np.cos(np.radians(142)), -np.sin(np.radians(142))], [np.sin(np.radians(142)), np.cos(np.radians(142))]]) @ np.array([np.linspace(-.036, .036, 13), np.full(13, .054)])).T
    for p in e: t = np.linspace(0, 2 * np.pi, 9); g.append(tube(np.stack([p[0] + .0036 * np.cos(t) * .6, p[1] + .0036 * np.cos(t) * .8, .0125 + .0042 * np.sin(t)], 1), .0013, 4, "wool_r", caps=False))
    d = A(np.cos(np.radians(142)), np.sin(np.radians(142)), 0); c = A(*e.mean(0), .0125); g.append(merge([needle().rot("y", 90)]).rot("z", 142).mv(*(c - d * .20))); return merge(g)


def needle(L=.34):
    """steel, with a small black head. Along +z from the head"""
    return merge([lathe([[0, 0], [.0022, .001], [.0022, L - .018], [.0010, L - .004], [0, L]], 8, "needle"), lathe([[0, -.004], [.0042, -.002], [.0050, .002], [.0040, .006], [0, .007]], 10, "lacquer")])


def frame_l(w=.74, h=1.16):
    """a gilded mirror over nothing, rococo, tarnished. XY plane, faces +z, middle at the origin"""
    g = [P.picture_frame(w, h, 1, .020, 7)]; c = .30; q = relief(c, c * .62, P.H("cart_h"), .020, 34, 24, "cart_gold", base=.040, mask=P.H("cart_m")); a, b = q.copy(), q.copy(); a.V[:, 0] *= -1; a.F = a.F[:, ::-1]; g += [k.mv((1 if i else -1) * c * .47, h / 2 + .085 + c * .31 - .04, 0) for i, k in enumerate((a, b))]; g.append(quad([-w / 2 - .05, -h / 2 - .05, .006], [w / 2 + .05, -h / 2 - .05, .006], [w / 2 + .05, h / 2 + .05, .006], [-w / 2 - .05, h / 2 + .05, .006], "black").flip()); return merge(g)


def frame_s(w=1.50, h=2.34):
    """the big mirror of the studio: it stands on two lion feet. Origin: on the floor, under the middle; faces +z of the plate = here XY plane as before, y up"""
    g = [P.picture_frame(w, h, 2, .024, 3).mv(0, h / 2 + .20, 0)]; c = .62; q = relief(c, c * .62, P.H("cart_h"), .034, 46, 32, "cart_gold", base=.060, mask=P.H("cart_m")); a, b = q.copy(), q.copy(); a.V[:, 0] *= -1; a.F = a.F[:, ::-1]; g += [k.mv((1 if i else -1) * c * .47, h + .20 + .135 + c * .31 - .07, 0) for i, k in enumerate((a, b))]
    for s in (-1, 1): g.append(rbox(.20, .075, .30, .014, "trim_gold", "x").mv(s * (w / 2 + .02), .0375, .03)); g.append(lathe([[0, 0], [.050, .004], [.060, .024], [.048, .046], [0, .052]], 18, "trim_gold").rot("x", -90).mv(s * (w / 2 + .02), .075 - .0, .10))
    g.append(rbox(w + .34, h + .34, .036, .004, "oak_dark", "y").mv(0, h / 2 + .20, -.020)); return merge(g)


def carkey():
    """old car key on a ring with a worn leather tag. Lies flat in XY, the ring at the origin"""
    n = 40; t = np.linspace(0, 2 * np.pi, n + 1); g = [tube(np.stack([.0135 * np.cos(t), .0135 * np.sin(t), .0022 + 0 * t], 1), .0010, 6, "steel_k", caps=False)]
    bow = [[.012 * np.cos(a) * 1.05, -.028 + .0115 * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 25)[:-1]]; top = np.array([[x, y, .0038] for x, y in bow]); bot = top - [0, 0, .0024]; c = len(top); g.append(Geo(np.r_[top, [[0, -.028, .0040]], bot, [[0, -.028, .0012]]], [[i, (i + 1) % c, c] for i in range(c)] + [[c + 1 + (i + 1) % c, c + 1 + i, 2 * c + 1] for i in range(c)] + [[i, c + 1 + i, c + 1 + (i + 1) % c] for i in range(c)] + [[i, c + 1 + (i + 1) % c, (i + 1) % c] for i in range(c)], np.r_[top, top[:1], bot, bot[:1]][:, :2] / .05, "steel_k", 30))
    y0, y1 = -.038, -.074; bl = rbox(.0075, y0 - y1, .0021, .0005, "steel_k", "y").mv(0, (y0 + y1) / 2, .0026); g.append(bl); q = rnd(2); g += [rbox(.0026, .0034, .0020, .0004, "steel_k").mv(-.0036 - .0010 * q.random(), y, .0026) for y in np.linspace(-.044, -.071, 7)]; g.append(rbox(.0010, .032, .0024, .0002, "lacquer").mv(.0012, -.055, .0027))
    a, b = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 13), indexing="ij"); w = .0115 * np.interp(b, [0, .15, .75, 1], [.5, 1, 1.05, .55]); f = [Geo(np.stack([a * w, .013 + b * .056, z + s * .0012 * np.clip(1 - np.maximum(np.abs(a) ** 6, np.abs(2 * b - 1) ** 10), 0, 1) ** .5 + .0010 * np.sin(b * 4)], -1), grid_faces(9, 13), np.stack([a * w, b * .056], -1) / .12, "tag", 60) for s, z in ((1, .0030), (-1, .0018))]; g += [f[0], f[1].flip(), tube(np.stack([.0036 * np.cos(t[::4]), .019 + .0036 * np.sin(t[::4]), .0040 + 0 * t[::4]], 1), .0008, 5, "steel_k", caps=False)]; return merge(g)


def kalava():
    """red thread, three times round a wrist, a knot with two ends. Ring in the XY plane, radius 1 = the wrist (scaled in the game)"""
    g = [];
    for k in range(3): t = np.linspace(0, 2 * np.pi, 41); g.append(tube(np.stack([(1.03 + .012 * np.sin(t * 3 + k)) * np.cos(t), (1.03 + .012 * np.sin(t * 3 + k)) * np.sin(t), (k - 1) * .092 + .030 * np.sin(t + k * 2)], 1), .052, 6, "wool_r", caps=False))
    g += [lathe([[0, -.09], [.10, -.03], [.11, .04], [0, .10]], 9, "wool_r").rot("y", 90).mv(1.08, 0, 0)] + [tube(catmull([[1.10, 0, 0], [1.22, s * .12, .10], [1.24, s * .30, .02], [1.20, s * .42, -.16]], 5), np.linspace(.042, .034, 16), 5, "wool_r") for s in (-1, 1)]; return merge(g)


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); v, tip, d = vine(); L = dict(vine=v, bloom=bloom(), rocker=rocker(), ball=ball(), sweater=sweater(), needle=needle(), frame_l=frame_l(), frame_s=frame_s(), carkey=carkey(), kalava=kalava()); want = sys.argv[2:] or list(L); pr = []
    for n in want: print(n, L[n].tris, L[n].V.min(0).round(3), L[n].V.max(0).round(3)); pr += static(L[n], n)
    RM.write_glb(out + "/loop4.glb", pr, dict(name="loop4", tip=[float(tip[0]), float(tip[2]), float(-tip[1])], mirror=dict(l=[.74, 1.16], s=[1.50, 2.34, .20])))


if __name__ == "__main__": main()
