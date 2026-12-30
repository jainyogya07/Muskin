"""python grounds.py grounds OUTDIR [--quick|--mid]   everything on the ground in front of the house: gate, wall, cobbled drive with a dead fountain, hedges, the four swings, old trees.
Groups as in outside.py. House frame, garden z = -1.2"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import nature as N, outside as O, windows as WN, house as H, facade as FA, flora as FL, garden as GD, playground as PG
G = O.GARDEN; X0, X1, Y0, Y1 = -34.0, 34.0, -25.2, -1.0; C = np.array([0, -11.6]); SW = np.array([-12.5, -17.0]); GY = -24.7
WALK = np.array([(-2.9, -21.8), (-5.6, -20.6), (-8.4, -19.6), (-10.6, -19.2), (-12.0, -19.1), (-11.2, -15.0), (-9.6, -13.2), (-7.4, -12.4)])
bx = FA.bx


def seg(x, y, p):
    d = np.full(np.shape(x), 1e9)
    for a, b in zip(p, p[1:]): ab = b - a; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - ab[0] * t, y - a[1] - ab[1] * t))
    return d


def drive(x, y):
    """signed distance to the cobbles (negative = on the drive)"""
    r = np.hypot(x - C[0], y - C[1]); a = np.maximum(np.abs(x) - 3.0, np.maximum(GY - 3 - y, y - C[1])); b = r - 7.0; c = np.maximum(np.abs(x) - 5.0, np.maximum(C[1] - y, y + 5.0)); return np.maximum(np.minimum(np.minimum(a, b), c), 2.6 - r)


def ground(x, y):
    d = np.maximum(drive(x, y), 0); w = seg(x, y, WALK); far = np.clip(d / 3, 0, 1); z = G + .13 * N.fbm2(x, y, 3, .16, 3) * far + .035 * np.clip(d / .5, 0, 1) - .05 * np.exp(-(w / .7) ** 2) * far
    s = np.hypot((x - SW[0]) / 2.6, (y - SW[1]) / 1.2); z -= .06 * np.exp(-s ** 4); return z


def cob(x, y): r = np.hypot(x - C[0], y - C[1]); return G + .018 * N.fbm2(x, y, 9, .7, 3) + .05 * np.clip(1 - (np.abs(x) / 3.0) ** 2, 0, 1) * (r > 7) - .03 * np.exp(-((np.abs(x) - .95) / .22) ** 2) * (r > 6.5)


def kerb(path, closed=False, rn=None):
    """stones set side by side"""
    p = np.asarray(path, float); p = np.r_[p, p[:1]] if closed else p; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = int(s[-1] / .92); gs = []; b = rbox(.90, .20, .30, .025, "stonecut", "x")
    for i in range(n): q = (i + .5) / n * s[-1]; x, y = (np.interp(q, s, p[:, k]) for k in (0, 1)); x2, y2 = (np.interp(q + .05, s, p[:, k]) for k in (0, 1)); x1, y1 = (np.interp(q - .05, s, p[:, k]) for k in (0, 1)); gs.append(b.copy().rot("x", rn.normal(0, 2)).rot("z", np.degrees(np.arctan2(y2 - y1, x2 - x1)) + rn.normal(0, .8)).mv(x, y, G + .005 + rn.normal(0, .012)))
    return merge(gs)


def scroll(x, y, r, turns=1.6, sg=1, r0=.012):
    a = np.linspace(0, turns * 2 * np.pi, int(24 * turns)); q = r * (1 - a / a[-1] * .82); return tube(np.stack([x + sg * (q * np.cos(a) - r), 0 * a, y + q * np.sin(a)], 1), r0, 7, "iron", caps=False)


def gate_leaf(w=4.9, h=2.9):
    """one wing of the wrought iron gate; hinge at x = 0"""
    gs = [rbox(.07, .07, h, .008, "iron").mv(.035, 0, h / 2), rbox(.06, .06, h - .1, .008, "iron").mv(w - .03, 0, h / 2)]
    for z in (.16, .95, 1.10, h - .42): gs.append(rbox(w, .045, .05, .006, "iron", "x").mv(w / 2, 0, z))
    x = np.arange(.20, w - .1, .152)
    for i, q in enumerate(x):
        t = h - .42 + .30 * np.sin(q / w * np.pi / 2) + .12; gs.append(tube([[q, 0, .16], [q, 0, t]], .0095, 5, "iron")); gs.append(lathe([[0, 0], [.022, .03], [.008, .07], [.026, .12], [0, .21]], 5, "iron").mv(q, 0, t))
        if i % 2 == 0 and q + .16 < w: gs.append(tube([[q + .076, 0, .16], [q + .076, 0, .88]], .008, 5, "iron")); gs.append(lathe([[0, 0], [.018, .03], [0, .11]], 5, "iron").mv(q + .076, 0, .88))
    top = np.linspace(0, 1, 13); gs.append(tube(np.stack([.04 + top * (w - .06), 0 * top, h - .30 + .42 * np.sin(top * np.pi / 2)], 1), .022, 7, "iron"))
    for cx in np.linspace(.62, w - .62, 5): [gs.append(scroll(cx, z, .20, 1.5, sg)) for sg in (-1, 1) for z in (1.62, 2.02)]
    return merge(gs)


SEATS = (-2.58, -.86, .86, 2.58)
TR = ((3, -21.5, -20.6, "oak", 0, 1.10, .1), (8, -17.9, -21.3, "dead", 10., .30, 0), (14, 17.0, -19.0, "oak", 1, 1.12, .2), (21, 25.5, -6.0, "pine", 1, 1.2, 0), (26, -27.0, -5.2, "oak", 1, 1.05, .1), (33, 10.8, -23.0, "dead", 11., .32, 0))


def make(name):
    R = Room(name, 1024); rn = np.random.default_rng(21); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n)
    gz = lambda x, y: float(ground(np.array([x]), np.array([y]))[0])
    # ---- lawn with a hole where the drive is; the drive itself of cobbles, both on fine grids
    sx, sy = SW; way = lambda x, y: seg(x, y, WALK) + .20 * N.fbm2(x, y, 41, .9, 2)
    def trail(x, y):
        t = 1.15 - way(x, y) / .50
        for q in SEATS: t = np.maximum(t, 1.35 - np.hypot((x - sx - q) / .62, (y - sy) / 1.15) - .25 * N.fbm2(x, y, 43, 1.1, 2))
        return np.clip(np.maximum(t, 1.2 - np.hypot(x + 17.5, y + 15.5) / .8), 0, 1)
    def leafy(x, y): e = np.minimum.reduce([x - X0, X1 - x, y - GY]); t = np.maximum(.75 - e / 2.4, np.maximum.reduce([1.05 - np.hypot(x - q[1], y - q[2]) / 4.4 for q in TR])); t = np.maximum(t, 1.1 - np.abs(y + 2.2) / .8); return t + .75 * N.fbm2(x, y, 47, .30, 3)
    g = N.terrain(X0 - 3, X1 + 3, GY + .02, 1.3, .56, ground, "wild", hole=lambda x, y: (drive(x, y) < -.42) | ((np.abs(x) < 7.3) & (y > -.35))); GD.soil(R, "ground", g, trail, leafy, lambda x, y: .25 + .75 * N.fbm2(x, y, 49, .25, 2)); v(g, "ground"); v(N.terrain(-8.5, 8.5, GY - 3.0, -3.2, .42, cob, "cobble", hole=lambda x, y: drive(x, y) > .34), "drive")
    yy = lambda a, b, n=40: np.linspace(a, b, n); t0 = np.arccos(3.0 / 7.0)
    for s in (-1, 1):
        a = np.linspace(-np.pi / 2 + (np.pi / 2 - t0), np.arccos(5.0 / 7.0), 40); ar = np.stack([s * 7.12 * np.cos(a), C[1] + 7.12 * np.sin(a)], 1); v(kerb(np.stack([np.full(40, s * 3.12), yy(GY - .2, C[1] - 7 * np.sin(t0))], 1), rn=rn), "kerb"); v(kerb(ar, rn=rn), "kerb")
    a = np.linspace(0, 2 * np.pi, 49)[:-1]; v(kerb(np.stack([2.55 * np.cos(a), C[1] + 2.55 * np.sin(a)], 1), True, rn), "kerb")
    # dead fountain
    f = [lathe([[2.30, 0], [2.30, .10], [2.18, .14], [2.12, .42], [2.26, .48], [2.28, .60], [2.20, .64], [1.98, .64], [1.96, .30], [0, .28]], 40, "stonecut"), lathe([[.62, .28], [.62, .40], [.34, .48], [.22, .62], [.20, .95], [.30, 1.10], [.95, 1.30], [1.02, 1.40], [.98, 1.42], [.85, 1.36], [.20, 1.30], [.16, 1.45], [.13, 1.75], [.22, 1.86], [.46, 1.98], [.50, 2.04], [.44, 2.04], [.10, 1.98], [.08, 2.2], [0, 2.24]], 24, "stonecut")]; v(fine(merge(f), .5).mv(*C, G), "fountain"); k = N.fbm2(np.arange(200), np.arange(200) * 0, 2)
    v(Geo([[1.94 * np.cos(q), 1.94 * np.sin(q), 0] for q in a] + [[0, 0, 0]], [[i, (i + 1) % 48, 48] for i in range(48)], [[1.94 * np.cos(q) / .9, 1.94 * np.sin(q) / .9] for q in a] + [[0, 0]], "litter").mv(*C, G + .40), "fountain")
    # ---- boundary wall, piers with lamps, the gate
    def wall(a, b, h, sd):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(2, int(L / 1.1)); t = np.linspace(0, 1, n + 1); c = a + (b - a) * t[:, None]; dv = (b - a) / L; nn = np.array([-dv[1], dv[0]]); top = h + .03 * N.fbm2(t * L, t * 0 + sd, sd, .3, 2); gs = []
        for sg in (1, -1): f = np.stack([np.c_[np.repeat((c[i] + sg * nn * .20)[None], 4, 0), G - .4 + np.array([0, .33, .66, 1]) * (top[i] + .4)] for i in range(n + 1)]); g = Geo(f, grid_faces(n + 1, 4), np.stack([np.repeat((t * L)[:, None], 4, 1), f[..., 2]], -1) / 2.4, "ashlar", 60); q = g.V[g.F]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, :2].sum(0) @ nn) * sg > 0 else g.flip(); gs.append(g)
        pr = [(.28, -.02), (.28, .06), (0, .15), (-.28, .06), (-.28, -.02)]; cp = np.stack([np.stack([np.r_[c[i] + nn * o, G + top[i] + z] for o, z in pr]) for i in range(n + 1)]); g = Geo(cp, grid_faces(n + 1, 5), np.stack([np.repeat((t * L)[:, None], 5, 1), np.repeat([[0, .08, .4, .7, .8]], n + 1, 0)], -1) / 1.6, "stonecut", 40); q = g.V[g.F]; g = g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else g.flip(); gs.append(g); v(merge(gs), "bwall")
        w_ = Wall([*b, G], [*(-dv), 0], [*nn, 0]); l_, st_ = GD.creeper(w_, .3, L - .3, .0, h + .05, sd + 30, 16., (.18, .38), None, .62, 6, .22); v(l_, "ivy"); v(st_, "ivy")
    wall((-21.4, GY), (X0, GY), 2.35, 3); wall((X1, GY), (21.4, GY), 2.35, 4); wall((-5.95, GY), (-21, GY), .74, 5) if False else None
    for s in (-1, 1):                                                        # low wall with an iron railing on it: the house and the swings can be seen from the road
        x0, x1 = 6.0, 21.0; v(fine(bx(*sorted((s * x0, s * x1)), GY - .19, GY + .19, G - .3, G + .62, "ashlar"), 1.0), "bwall"); v(fine(bx(*sorted((s * x0, s * x1)), GY - .25, GY + .25, G + .62, G + .74, "stonecut", .03), 1.0), "bwall"); fr = [tube([[s * x0, GY, G + z], [s * x1, GY, G + z]], .020, 5, "iron", caps=False) for z in (.86, 1.92)]
        for q in np.arange(x0 + .1, x1, .155): lean = rn.normal(0, .010); up = 2.14 + .05 * (rn.random() < .5); miss = rn.random() < .03; fr += [] if miss else [tube([[s * q, GY, G + .74], [s * q + lean, GY, G + up]], .0095, 4, "iron", caps=False), lathe([[.0, 0], [.022, .03], [.008, .06], [.022, .10], [0, .18]], 4, "iron").mv(s * q + lean, GY, G + up)]
        v(merge(fr), "fence")
        for q in ((13.4, 17.3, 21.2) if s < 0 else (11.0, 16.0, 21.2)): v(merge([fine(rbox(.52, .52, 2.1, .03, "ashlar"), .9).mv(s * q, GY, G + 1.0), rbox(.64, .64, .12, .03, "stonecut").mv(s * q, GY, G + 2.08), lathe([[.20, 0], [.24, .08], [.20, .20], [.10, .28], [0, .31]], 14, "stonecut").mv(s * q, GY, G + 2.14)]), "bwall")
    wall((X0, GY), (X0, 0), 2.35, 7); wall((X1, 0), (X1, GY), 2.35, 11)
    for s in (-1, 1):
        x = s * 5.55; v(merge([fine(rbox(.84, .84, 2.7, .03, "ashlar"), .9).mv(x, GY, G + 1.35), rbox(1.02, 1.02, .34, .03, "stonecut").mv(x, GY, G + .17), rbox(1.02, 1.02, .10, .02, "stonecut").mv(x, GY, G + 2.52), rbox(1.12, 1.12, .12, .03, "stonecut").mv(x, GY, G + 2.76)]), "piers"); v(lathe([[0, 0], [.16, 0], [.16, .05], [.08, .10], [.10, .18], [.24, .34], [.27, .46], [.30, .50], [.26, .52], [.08, .60], [0, .72]], 16, "stonecut").mv(x, GY + .0, G + 2.82) if s < 0 else lathe([[0, 0], [.16, 0], [.16, .05], [.08, .10], [.10, .18], [.20, .28], [0, .30]], 16, "stonecut").mv(x, GY, G + 2.82), "piers")
        a_, b_, c_ = FA.lantern(); q = lambda g: g.sc(1.35).mv(s * 5.55, GY - .72, 1.70); v(q(a_), "iron"); v(q(b_), "glass"); v(q(c_), "lamps")
    gl = gate_leaf(); hg = lambda s: [s * 5.08, GY, G + .06]; v(gl.copy().mv(*hg(-1)), "gate_l", hg(-1)); g2 = gl.copy(); g2.V[:, 0] *= -1; g2 = g2.flip(); v(g2.mv(*hg(1)), "gate_r", hg(1))
    lb = merge([rbox(.09, .09, 1.15, .01, "wood_raw").mv(0, 0, .57), rbox(.24, .40, .26, .02, "metal_red").mv(0, 0, 1.26), rbox(.27, .43, .03, .01, "metal_red").mv(0, 0, 1.40), rbox(.005, .22, .025, .001, "black").mv(-.122, 0, 1.30)]).rot("y", -9).rot("z", 78); v(lb.mv(-6.8, GY - 1.0, G - .05))
    # ---- hedges along the drive, cones, a few loose bushes
    hs = []; hl = []
    def hd(p, h=1.0, w=.8, sd=0, dens=34): a_, b_ = FL.boxhedge(p, h, w, sd + 3, G - .02, dens); hs.append(a_); hl.append(b_)
    for s in (-1, 1):
        hd([(s * 4.35, -23.6), (s * 4.35, -18.6)], .95, .8, 2 + s, 46) if s > 0 else [hs.append(a_.mv(-4.45, -23.35, G)) or hl.append(b_.mv(-4.45, -23.35, G)) for a_, b_ in [FL.topiary("cone", 1.5, .62, 77, 70)]]; hd([(s * 9.0, -9.6), (s * 8.75, -7.2), (s * 7.6, -5.4)], .85, .75, 7 + s, 40); hd([(s * 9.8, -4.2), (s * 17.6, -4.2)], .8, .8, 9 + s)
        for x, y, h in ((5.9, -17.2, 2.7), (9.6, -11.2, 2.4), (8.0, -4.35, 2.2)):
            if s < 0 and y < -16: x = 5.4; y = -16.4
            a_, b_ = FL.topiary("cone", h, .74, abs(int(x * 10)) + s + 1, 64); hs.append(a_.mv(s * x, y, G)); hl.append(b_.mv(s * x, y, G))
        for i, x in enumerate((10.0, 13.2, 16.4)): b_, l_ = FL.bush(1, 60 + i + 5 * (s > 0), .62 + .16 * rn.random()); q_ = (s * x + rn.normal(0, .3), -2.5 + rn.normal(0, .15)); hs.append(b_.mv(*q_, G - .04)); hl.append(l_.mv(*q_, G - .04))
    hd([(6.8, -20.6), (13.0, -20.2), (13.4, -14.6)], .9, .8, 31); hd([(16.5, -9.5), (24.5, -9.2)], .9, .8, 33, 26); hd([(-25.2, -22.0), (-25.0, -12.0)], 1.25, .9, 35, 26); hd([(-20.5, -8.8), (-28.5, -9.4)], .9, .8, 37, 26); v(merge(hs), "hedge")
    # ---- the four swings, slide, ball
    q_, xs = PG.swingset(4); assert np.allclose(xs, SEATS); v(fine(q_["frame"].mv(sx, sy, G), .8), "swingframe"); [v(q_[f"swing_{i}"].mv(sx, sy, G), f"swing_{i}", [sx + x, sy, G + PG.O["swing_z"]]) for i, x in enumerate(xs)]                         # the fourth has a red seat
    X, Y = -22.6, -15.5; sl = PG.slide().rot("z", 90).mv(X, Y, gz(X, Y)); v(fine(sl, .8), "slide", [X, Y, gz(X, Y)]); PATHS = 1
    a = np.linspace(0, np.pi, 13); v(lathe(np.stack([.115 * np.sin(a), -.115 * np.cos(a)], 1), 20, "metal_red").rot("x", 40).mv(-9.6, -16.4, gz(-9.6, -16.4) + .085), "ball")
    # ---- flat stones from the drive past the swings
    s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(WALK, axis=0).T))]; fl = []
    for q in np.arange(.3, s_[-1], .78):
        if rn.random() < .1: continue
        x, y = (np.interp(q, s_, WALK[:, k]) for k in (0, 1)); x += rn.normal(0, .08); y += rn.normal(0, .08); a = np.sort(rn.uniform(0, 1.4, 7) + np.arange(7) / 7 * 5.6); rr = rn.uniform(.29, .40, 7); o = np.stack([rr * np.cos(a), rr * np.sin(a)], 1); z = gz(x, y) + .035; lv = [(1.0, -.09), (1.0, -.006), (.955, 0)]; V = np.array([[(p[0] * k, p[1] * k, h) for p in np.r_[o, o[:1]]] for k, h in lv]); g = Geo(V, grid_faces(3, 8), np.stack([V[..., 0], V[..., 1] + V[..., 2]], -1) / 1.6, "flagst", 40); t_ = Geo(np.r_[V[-1, :-1], [[0, 0, .003]]], [[i, (i + 1) % 7, 7] for i in range(7)], np.r_[V[-1, :-1, :2], [[0, 0]]] / 1.6 + rn.random(2), "flagst", 40); f = g.V[g.F]; cn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); g = g if (cn * (f.mean(1) * [1, 1, 0])).sum() > 0 else g.flip(); fl.append(merge([g, t_]).rot("x", rn.normal(0, 3)).mv(x, y, z))
    v(merge(fl), "flags")
    # ---- trees: they frame the house from the car and from the gate
    lf, tr = [], []
    for sd, x, y, k, a_, b_, th in TR: t_, l_ = FL.dead(sd, a_, b_) if k == "dead" else getattr(FL, k)(a_, sd, b_, th); tr.append(t_.mv(x, y, G - .04)); lf.append(l_.mv(x, y, G - .04))
    v(merge(tr), "trees"); v(merge(lf), "leaf"); v(merge(hl), "hleaf"); q = np.r_[np.c_[rn.uniform(-58, -37, 12), rn.uniform(-16, 20, 12)], np.c_[rn.uniform(37, 58, 12), rn.uniform(-16, 20, 12)], np.c_[rn.uniform(-34, -22, 3), rn.uniform(18, 28, 3)], np.c_[rn.uniform(22, 34, 3), rn.uniform(18, 28, 3)]]; b_, l_ = GD.grove(q.tolist(), 9, G - .2); v(b_, "far"); v(l_, "far")
    # ---- what stands about in an old garden
    def put(g, x, y, yaw=0., dz=0., n="things"): v(g.rot("z", yaw).mv(x, y, gz(x, y) + dz), n)
    ar = GD.rose_arch(1.62, 2.4, .62, 3); [put(g_, -4.75, -21.02, 66., 0, n_) for g_, n_ in zip(ar, ("things", "things", "leaf"))]
    for x, y, yw in ((9.0, -14.0, 104.), (-8.1, -16.9, -124.)): put(fine(GD.stone_bench(), .35), x, y, yw)
    put(fine(GD.sundial(), .35), 15.6, -12.9, 20); put(fine(GD.bird_bath(), .35), 10.2, -17.4, 0)
    for i, (x, y) in enumerate(((3.62, -5.9), (-3.62, -5.9)) if False else ((8.3, -19.0), (14.6, -14.0))): put(fine(GD.urn(.86, "stonecut", i), .35), x, y, 40 * i)
    for x, y in ((-7.2, -20.9), (-8.6, -12.0), (12.0, -11.2)): p_, b_ = GD.lantern_post(2.7, "fbulb_d"); put(p_, x, y, 17, 0, "iron"); put(b_, x, y, 17, 0, "iron")
    put(GD.leaf_heap(1.05, .38, 3), -15.6, -11.4, 20, .01); put(GD.tool("rake").rot("x", 87), -14.4, -11.9, 70, .05); put(GD.wheelbarrow(), 19.6, -11.8, 40); put(GD.pots(4), 12.2, -2.9, 0); put(GD.watering_can(), 11.0, -3.1, 100); put(PG.bucket("pl_y"), -15.4, -15.7, 0) if False else None
    for k, x, y, s_, yaw in ((1, -19.4, -20.0, .7, 40), (0, -28.0, -20.4, .8, 100), (2, 19.0, -21.6, .7, 10), (1, 29.0, -12.0, .8, 200)): put(FL.stone(k, 1, s_, yaw), x, y, 0, -.08)
    # ---- grass: along the ways, round the swings, against walls
    p = np.stack([rn.uniform(X0 + .5, X1 - .5, 16000), rn.uniform(GY + .5, -1.7, 16000)], 1); x, y = p.T; dw = seg(x, y, WALK); dr = drive(x, y); near = np.exp(-(np.minimum(dw, np.maximum(dr, 0)) / 4.5) ** 2); ok = (dr > .30) & (dw > .46 + .25 * N.fbm2(x, y, 5, .8, 2)) & (N.fbm2(x, y, 8, .30, 3) + .50 * near - .12 > rn.uniform(-.2, .75, len(p))) & (np.hypot((x - sx) / 3.4, (y - sy) / 1.0) > .9); p = p[ok]; q = np.c_[rn.uniform(-17.8, 17.8, 170), np.where(True, -1.85, 0) + rn.normal(0, .06, 170)]; q = q[np.abs(q[:, 0]) > 9.3]; p = np.r_[p, q]; ob = ((-22.6, -15.5, 1.0), (-19.4, -15.5, .8), (9.0, -14.0, .8), (-8.1, -16.9, .8), (15.6, -12.9, .5), (10.2, -17.4, .5), (-15.6, -11.4, 1.0)); p = p[np.all([np.hypot(p[:, 0] - a_, p[:, 1] - b_) > r_ for a_, b_, r_ in ob], 0)]; p = p[:3900] if len(p) > 3900 else p; print("  tufts", len(p)); m_ = FL.meadow(p, ground(p[:, 0], p[:, 1]), 5, .22, .42, .025); c = m_.V[m_.F].mean(1); [v(m_.copy().keep(j_), n_) for n_, j_ in (("grass", c[:, 0] < -3), ("grass_e", c[:, 0] >= -3))]
    al = lambda P: P[:, 0].astype(float) + P[:, 1].astype(float); R.dirtf["bwall"] = lambda P, n_, m: (lambda z: np.clip(.85 * np.exp(-np.maximum(z - .05, 0) / .35) + .55 * np.clip((z - 1.0) / 1.4, 0, 1) ** 1.5 + .28 * N.fbm2(al(P), z, 97, .5, 2) + .08, 0, 1))(P[:, 2].astype(float) - G)
    for n_ in ("things", "fountain", "kerb", "piers"): GD.weather(R, n_, G, .45)
    GD.beyond(R, G - .28, -76, 76, -23, 44, lambda x, y: (np.abs(x) < 35.5) & (y < 14), node="far")
    # ---- light and data
    O.lights(R); R.light("world", None, .45, 3); O.blockers(R, skip=("ground", "trees"))
    b_ = lambda x0, y0, x1, y1, z0=G - 1, z1=4., **k: dict(b=[round(float(q), 3) for q in (x0, y0, x1, y1)], z=[z0, z1], **k); hz = lambda a, b, t=.95: dict(s=[*a, *b], t=t, z=[G - 1, 0.2])
    col = [b_(X0, GY - .3, -5.1, GY + .25), b_(5.1, GY - .3, X1, GY + .25), b_(X0 - .3, GY, X0 + .3, 0), b_(X1 - .3, GY, X1 + .3, 0), b_(X0, -1.6, -5.6, 1), b_(5.6, -1.6, X1, 1), dict(c=[*C, 2.35], z=[G - 1, 0]), b_(-5.1, GY - 4.2, 5.1, GY - 3.6, id="gate_back"), b_(-5.4, GY - 4, -5.1, GY), b_(5.1, GY - 4, 5.4, GY)]
    for s in (-1, 1): col += [hz((s * 9.0, -9.6), (s * 8.75, -7.2)), hz((s * 8.75, -7.2), (s * 7.6, -5.4)), hz((s * 9.8, -4.2), (s * 17.6, -4.2)), dict(c=[s * 9.6, -11.2, .6], z=[G - 1, 2]), dict(c=[s * 8.0, -4.35, .6], z=[G - 1, 2])]
    col += [hz((4.35, -23.6), (4.35, -18.6)), dict(c=[-4.45, -23.35, .55], z=[G - 1, 2]), dict(c=[5.9, -17.2, .6], z=[G - 1, 2]), dict(c=[-5.4, -16.4, .6], z=[G - 1, 2]), hz((6.8, -20.6), (13, -20.2)), hz((13, -20.2), (13.4, -14.6)), hz((16.5, -9.5), (24.5, -9.2)), hz((-25.2, -22.0), (-25.0, -12.0)), hz((-20.5, -8.8), (-28.5, -9.4))] + [dict(c=[x, y, r * 1.5], z=[G - 1, 3.]) for x, y, r in ((-21.5, -20.6, .42), (-17.9, -21.3, .30), (17., -19., .40), (25.5, -6., .30), (-27., -5.2, .38), (10.8, -23., .32))] + [dict(s=[sx + q, sy - .95, sx + q, sy + .95], t=.12, z=[G - 1, 2]) for q in (-3.7, 0, 3.7)] + [b_(-24.6, -15.95, -17.8, -15.05, G - 1, 1.2), dict(c=[-4.75 + .81 * .407, -21.02 + .81 * .914, .20], z=[G - 1, 2]), dict(c=[-4.75 - .81 * .407, -21.02 - .81 * .914, .20], z=[G - 1, 2]), dict(c=[9.0, -14.0, .55], z=[G - 1, 0]), dict(c=[-8.1, -16.9, .55], z=[G - 1, 0]), dict(c=[15.6, -12.9, .34], z=[G - 1, 0]), dict(c=[10.2, -17.4, .34], z=[G - 1, 0]), dict(c=[8.3, -19.0, .36], z=[G - 1, 0]), dict(c=[14.6, -14.0, .36], z=[G - 1, 0]), dict(c=[19.6, -11.8, .55], z=[G - 1, 0])] + [dict(c=[x, y, .18], z=[G - 1, 2]) for x, y in ((-7.2, -20.9), (-8.6, -12.0), (12.0, -11.2))]
    R.meta.update(col=col, floor=[dict(b=[X0, GY - .2, X1, -.8], z=G, m="grass"), dict(b=[-3.1, GY - 4, 3.1, -5.2], z=G, m="stone"), dict(b=[-6.6, -16.8, 6.6, -6.0], z=G, m="stone"), dict(b=[-5.1, GY - 4, 5.1, GY], z=G, m="gravel")], pt=dict(gate=[0, GY - 1.6, G, 0], start=[-1.6, GY - 2.2, G, 0], swing=[sx + 2.62, sy, G + .5, 0], swing_walk=[-10.4, -19.2, G, 0], steps=[0, -6.4, G, 0], fountain=[0, -14.8, G, 0]), eye=[-1.0, -17.5, .6], cap=[1, 1, 1, .15], levels=[1, 1, 1, 0], probe_at=[[a, b, G + h] for a, b in ((0, -26), (-1.5, -22), (-5.6, -20.5), (-9.9, -19.2), (-11.4, -15), (-7.4, -12.4), (0, -20), (0, -16), (-5, -9), (5, -9), (0, -6.6), (8, -14)) for h in (.4, 1.6)])
    return R


_pt = lambda p: np.r_[0, np.cumsum(np.hypot(*np.diff(np.asarray(p), axis=0).T))]
if __name__ == "__main__": H.main(make)
