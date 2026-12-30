"""python road.py highway|highway_loop OUTDIR [--quick]   the wet two-lane road. highway: in front of the house. highway_loop: 60 m that repeat in x, forest on both sides, for the drive.
House frame; road middle y = -30.3, level z = -1.2. Groups as in outside.py"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import nature as N, outside as O, house as H, corridor as C, facade as FA, flora as FL, garden as GD
import bpy
G = O.GARDEN; YM, HW = -30.3, 3.35; LP = 60.0


def wave(x, y, seed, per):
    """noise that repeats after 60 m in x when per is set"""
    if not per: return N.fbm2(x, y, seed, .2, 3)
    r = np.random.default_rng(seed); s = 0
    for k in range(1, 9): s = s + np.sin(2 * np.pi * k * (x / LP) + r.uniform(0, 6.28) + np.sin(y * r.uniform(.15, .6)) * 1.5) / (k ** .7)
    return s * .30


def height(x, y, per):
    d = np.abs(y - YM); road = G - .012 * d ** 1.6 * .5 + .010 * wave(x, y, 4, per); d2 = np.clip(d - HW - .5, 0, None); side = np.where(y < YM, 1.0, 1.0 if per else 0.0); sh = G - .06 - .42 * np.exp(-((d - HW - 1.9) / .75) ** 2) * side + np.clip(d - HW - 3.0, 0, 30) * .10 * side + .12 * wave(x, y, 6, per) * np.clip(d2, 0, 1); return np.where(d < HW + .15, road, np.where(d < HW + .6, road + (sh - road) * (d - HW - .15) / .45, sh))


def terrain(x0, x1, ys, step, per, mat):
    t = TILE.get(mat.split("+")[0], 2.0); t = LP / round(LP / t) if per else t; xs = np.linspace(x0, x1, int(round((x1 - x0) / step)) + 1); X, Y = np.meshgrid(xs, ys, indexing="ij"); g = Geo(np.stack([X, Y, height(X, Y, per)], -1), grid_faces(len(xs), len(ys)), np.stack([X, Y], -1) / t, mat, 80); q = g.V[g.F]; return g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else g.flip()


def make(name):
    per = name == "highway_loop"; R = Room(name, 512); rn = np.random.default_rng(8 if per else 5); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n); x0, x1 = (-30, 30) if per else (-58, 58); north = -13.0 if per else -24.35; south = -50.0
    road = np.r_[YM - HW - .15, np.linspace(YM - HW, YM + HW, 9), YM + HW + .15]; v(terrain(x0, x1, road, 1.0, per, "asphalt"), "road"); nz = lambda x, y, sd, f=1.: wave(x * f if not per else x, y * f, sd, per) if per else N.fbm2(x, y, sd, .45 * f, 3)
    # verge of gravel, a wet ditch, then wild grass, then what the forest has dropped
    edge = lambda y: np.abs(y - YM) - HW; tr = lambda x, y: np.clip(1.35 - (edge(y) - .10) / .85 + .55 * nz(x, y, 21) , 0, 1) * (edge(y) < 2.2); li = lambda x, y: np.clip((edge(y) - 3.6) / 2.6, 0, 1) * 1.1 + .55 * nz(x, y, 23) - .10; mu = lambda x, y: .9 * np.exp(-((edge(y) - 1.95) / .55) ** 2) + .5 * nz(x, y, 25) - .1
    o_ = np.array([.15, .45, .8, 1.2, 1.6, 2.0, 2.5, 3.1, 3.9, 5.0, 6.4, 8.2, 10.6, 13.5, 16.4])
    for sd_, far_ in ((-1, 19.7), (1, 17.3 if per else north - YM - HW)):
        q = np.r_[o_[o_ < far_ - .5], far_]; g = terrain(x0, x1, np.sort(YM + sd_ * (HW + q)), .75, per, "wild"); n_ = "side" if sd_ < 0 else "side_n"; GD.soil(R, n_, g, tr, li if per or sd_ < 0 else None, mu); v(g, n_)
    ln = []                                                                  # worn paint
    for q in np.arange(x0, x1, 6.0): f = np.linspace(q + .6, q + 3.6, 5); ln.append((f, YM - .06, YM + .06))
    for q in np.arange(x0, x1, 5.0):
        for s in (-1, 1): ln.append((np.linspace(q, q + 5, 6), YM + s * (HW - .28) - .05, YM + s * (HW - .28) + .05))
    gs = []
    for f, ya, yb in ln:
        w = .75 + .25 * np.sin(f * 7.7 + ya); m = (ya + yb) / 2; P = np.stack([np.stack([f, m + (e - m) * w, height(f, 0 * f + e, per) + .006], -1) for e in (ya, yb)], 1); g = Geo(P, grid_faces(len(f), 2), P[..., :2], "roadpaint", 80); q = g.V[g.F]; gs.append(g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else g.flip())
    v(merge(gs), "road")
    # poles with wires, sagging
    px = [x0 + 15, x0 + 45] if per else [-48, -18, 12, 42]; py = YM - HW - 2.9
    for x in px: z = float(height(np.array([x]), np.array([py]), per)[0]); v(merge([lathe([[.13, -.3], [.12, 1], [.085, 7.6], [0, 7.62]], 10, "wood_raw").mv(x, py, z), rbox(.10, 1.7, .10, .01, "wood_raw", "y").mv(x, py, z + 7.1), *[lathe([[0, 0], [.03, 0], [.035, .05], [.02, .09], [0, .10]], 8, "porcelain").mv(x, py + q, z + 7.15) for q in (-.75, 0, .75)]]), "poles")
    ex = [px[0] - 30, *px, px[-1] + 30]; t = np.linspace(0, 1, 11)
    for a_, b_ in zip(ex, ex[1:]):
        for q in (-.75, 0, .75): P = np.stack([a_ + (b_ - a_) * t, 0 * t + py + q, G + 6.95 - 4 * .75 * t * (1 - t)], 1); k = (P[:, 0] >= x0 - .01) & (P[:, 0] <= x1 + .01); v(tube(P[k], .010, 3, "black", caps=False), "poles") if k.sum() > 1 else None
    # forest: real trees near the road, pictures of them behind
    tb, lf, cd = [], [], []; hz = lambda x, y: float(height(np.array([x]), np.array([y]), per)[0])
    for side in ((-1, 1) if per else (-1,)):
        n = 9 if per else 17
        for i in range(n):
            x = x0 + (i + .5) / n * (x1 - x0) + rn.uniform(-1.8, 1.8); y = YM + side * (HW + rn.uniform(4.6, 10.5)); x = float(np.clip(x, x0 + 2.2, x1 - 2.2)); lod = 2 if per or abs(x + 8) > 24 else 1; k = rn.random()
            t_, l_ = FL.pine(lod, i * 7 + 3 + side, rn.uniform(.95, 1.35)) if k < .5 else FL.oak(lod, i * 5 + 1 + side, rn.uniform(.85, 1.2), .15); z = hz(x, y) - .06; tb.append(t_.mv(x, y, z)); lf.append(l_.mv(x, y, z))
        for i in range(13 if per else 20): x = float(np.clip(x0 + (i + rn.random()) / (13 if per else 20) * (x1 - x0), x0 + 1.2, x1 - 1.2)); y = YM + side * (HW + rn.uniform(2.9, 7.5)); t_, l_ = FL.bush(2, i + 40, rn.uniform(.8, 1.5)); z = hz(x, y) - .05; tb.append(t_.mv(x, y, z)); lf.append(l_.mv(x, y, z))
        for i in range(4 if per else 7): x = float(rn.uniform(x0 + 1, x1 - 1)); y = YM + side * (HW + rn.uniform(2.6, 6.5)); tb.append(FL.stone(i % 3, 2, rn.uniform(.4, .9), rn.uniform(0, 360)).mv(x, y, hz(x, y) - .10))
        for lay, (dd, m, hh) in enumerate(((11.5, 12, (10, 14)), (15.0, 11, (12, 17)), (19.0, 10, (14, 19)))):
            m = m if per else int(m * 1.9); x = x0 + (np.arange(m) + .5) / m * (x1 - x0) + rn.uniform(-1, 1, m) * .3 * (x1 - x0) / m; y = YM + side * (HW + dd + rn.uniform(-1, 1, m)); s_ = rn.uniform(*hh, m); z = height(x, y, per) - .3; w = s_ * .55 * rn.choice([-1, 1], m); cd.append(N.cards(np.c_[x, y, z], np.stack([w, rn.uniform(-.5, .5, m), 0 * x], 1), np.stack([0 * s_, 0 * s_, s_], 1), np.where(rn.random(m) < .05, 1, rn.choice([0, 0, 2, 2, 3, 3], m)), 2, 2, "treecard"))
        for lay, (dd, m) in enumerate(((9.6, 13), (13.2, 13), (17.4, 12))):                                         # young growth: nobody can look through a real wood
            m = m if per else int(m * 1.9); x = x0 + (np.arange(m) + .5) / m * (x1 - x0) + rn.uniform(-1, 1, m) * .3 * (x1 - x0) / m; y = YM + side * (HW + dd + rn.uniform(-.9, .9, m)); s_ = rn.uniform(5.2, 8.0, m); z = height(x, y, per) - s_ * .27; w = s_ * .62 * rn.choice([-1, 1], m); cd.append(N.cards(np.c_[x, y, z], np.stack([w, rn.uniform(-.4, .4, m), 0 * x], 1), np.stack([0 * s_, 0 * s_, s_], 1), rn.choice([0, 0, 3], m), 2, 2, "treecard"))
    v(merge(tb), "trees"); v(merge(lf), "leaf"); v(merge(cd), "far")
    m = 1300 if per else 1900; p = np.stack([rn.uniform(x0 + .3, x1 - .3, m), YM + rn.choice([-1, 1] if per else [-1], m) * (HW + .62 + np.abs(rn.normal(0, 2.4, m)))], 1); m_ = FL.meadow(p, height(p[:, 0], p[:, 1], per) - .02, 3, .45, .5, .05); v(m_, "grass")
    # white posts with a red eye that lights up in the beam
    for q in (np.arange(x0 + 7.5, x1, 15.) if per else (-41., -26., 24., 39.)):
        for side in (-1, 1) if per else (-1,): y = YM + side * (HW + .95); z = hz(q, y); v(merge([rbox(.11, .11, 1.02, .02, "paint_w").mv(0, 0, .42), rbox(.114, .114, .16, .02, "black").mv(0, 0, .70), rbox(.004, .05, .10, .001, "refl_r").mv(-.060, 0, .70), rbox(.06, .06, .05, .01, "paint_w").mv(0, 0, .95)]).rot("x", rn.normal(0, 4)).rot("y", rn.normal(0, 3)).mv(q, y, z), "poles")
    if not per:
        q = np.stack([rn.uniform(-56, 56, 620), rn.uniform(-26.5, -25.05, 620)], 1); q = q[np.abs(q[:, 0]) > 5.7]; q = q[~((np.abs(q[:, 0] + 6.8) < .4))]; v(FL.meadow(q, height(q[:, 0], q[:, 1], per) - .02, 6, .25, .5, .03), "grass")
        ks = [lathe([[0, 0], [.001, 0]], 3, "stonecut")]; W, D, Hh = .42, .20, .78; a = np.linspace(0, np.pi, 13); o = np.r_[[[W / 2, 0]], np.stack([W / 2 * np.cos(a), Hh - W / 2 + W / 2 * np.sin(a)], 1), [[-W / 2, 0]]]; f = FA.fill(o, [], "stonecut"); V = np.stack([np.c_[o, np.zeros(len(o))], np.c_[o, np.full(len(o), -D)]]); s_ = Geo(V, grid_faces(2, len(o)), V[..., :2], "stonecut", 50); s_ = s_ if True else s_; M = [f, s_, s_.copy().flip()]; top = o[(o[:, 1] > Hh - .34)]; M.append(FA.fill(np.r_[top, [[-W / 2, Hh - .34], [W / 2, Hh - .34]]] if False else top, [], "metal_red", .004))
        seg = {"2": "abged", "1": "bc", "5": "afgcd"}; sg = dict(a=(0, 1, .5, 0), d=(0, 0, .5, 0), g=(0, .5, .5, 0), b=(.25, .75, 0, .5), c=(.25, .25, 0, .5), f=(-.25, .75, 0, .5), e=(-.25, .25, 0, .5)); st = lambda ch, x: [rbox((w or .12) * .10 + .010, h_ * .13 + .016, .004, .001, "black").mv(x + cx * .10, .20 + cy * .13, .004) for k in seg[ch] for cx, cy, w, h_ in [sg[k]]]
        M += st("2", -.11) + st("1", .035) + st("5", .125) + [rbox(.014, .014, .004, .001, "black").mv(-.025, .20 + z, .004) for z in (.035, .095)]; W_ = Wall([-3.9, -26.35, G - .04], [1, 0, 0], [0, -1, 0]); v(W_(merge(M)).rot("z", 0), "kmstone")
        O.lights(R, near=(0, -30, 60)); O.blockers(R, skip=("ground",)); R.block.append(quad([-60, -24.5, G - .05], [60, -24.5, G - .05], [60, 10, G - .05], [-60, 10, G - .05], "leaves", 6, 4)); R.light("world", None, .45, 3)
    else: R.light("world", None, .22, 2); R.light("sun", [0, 0, 60], .35, 2, dir=O.MOON.tolist(), angle=.12); R.light("sun", [0, 0, 60], 3.0, 3, dir=O.STORM.tolist(), angle=.4); R.light("world", None, .5, 3)
    b_ = lambda x0, y0, x1, y1, z0=G - 1, z1=4., **k: dict(b=[round(float(q), 3) for q in (x0, y0, x1, y1)], z=[z0, z1], **k)
    if not per: R.meta.update(col=[b_(-60, -50, 60, YM - HW - .2), b_(-24, -40, -23, -24, id="road_w"), b_(18, -40, 19, -24, id="road_e"), dict(c=[-3.9, -26.45, .25], z=[G - 1, .2]), dict(c=[-6.8, -25.7, .2], z=[G - 1, .6])], floor=[dict(b=[-60, YM - HW - .3, 60, YM + HW + .2], z=G - .02, m="stone"), dict(b=[-60, YM + HW + .1, 60, -24.4], z=G - .05, m="gravel")], pt=dict(car=[-9.5, -29.3, G, 90], door_side=[-9.4, -27.6, G, 40]), eye=[-6, -28, .5], cap=[1, 1, 1, .15], levels=[1, 1, 1, 0], probe_at=[[a, b, G + h] for a, b in ((-9.5, -27.5), (-6, -27), (-2, -26.4), (0, -28), (-12, -31)) for h in (.4, 1.6)])
    else: R.meta.update(col=[], floor=[], pt={}, eye=[0, YM, .8], cap=[1, 1, 1, .15], levels=[0, 0, 1, 0], probe_at=[[a, YM, .4] for a in (-20, 0, 20)])
    return R


if __name__ == "__main__": H.main(make)
