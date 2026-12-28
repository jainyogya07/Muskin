"""python road.py highway|highway_loop OUTDIR [--quick]   the wet two-lane road. highway: in front of the house. highway_loop: 60 m that repeat in x, forest on both sides, for the drive.
House frame; road middle y = -30.3, level z = -1.2. Groups as in outside.py"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import nature as N, outside as O, house as H, corridor as C, facade as FA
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


def terrain(x0, x1, ys, step, per, mat, keep):
    xs = np.linspace(x0, x1, int((x1 - x0) / step) + 1); X, Y = np.meshgrid(xs, ys, indexing="ij"); V = np.stack([X, Y, height(X, Y, per)], -1); g = Geo(V, grid_faces(len(xs), len(ys)), np.stack([X, Y], -1) / TILE.get(mat.split("+")[0], 2.0), mat, 80); q = g.V[g.F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); g = g if n[:, 2].sum() > 0 else g.flip(); c = q.mean(1); g.keep(keep(c[:, 0], c[:, 1])); return g


def make(name):
    per = name == "highway_loop"; R = Room(name, 512); rn = np.random.default_rng(8 if per else 5); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n); x0, x1 = (-30, 30) if per else (-58, 58); north = -13.0 if per else -24.35; south = -50.0
    road = np.r_[YM - HW - .15, np.linspace(YM - HW, YM + HW, 9), YM + HW + .15]; v(terrain(x0, x1, road, 1.0, per, "asphalt", lambda x, y: x > -999), "road")
    a = np.r_[south, np.linspace(-46, YM - HW - 4.5, 5), np.linspace(YM - HW - 3.6, YM - HW - .15, 8)]; b = np.r_[YM + HW + .15, np.linspace(YM + HW + .6, north, 5 if not per else 9)]; v(terrain(x0, x1, a, 1.0, per, "leaves+ground", lambda x, y: x > -999), "side"); v(terrain(x0, x1, b, 1.0, per, "ground" if not per else "leaves+ground", lambda x, y: x > -999), "side")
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
    # forest: trunks near the road, dark cards behind
    trunks, lf, cd = [], [], []
    for side in ((-1, 1) if per else (-1,)):
        n = 15 if per else 20
        for i in range(n):
            x = x0 + (i + .5) / n * (x1 - x0) + rn.uniform(-1.2, 1.2); d = HW + rn.uniform(4.3, 9.5); y = YM + side * d; x = np.clip(x, x0 + 1.2, x1 - 1.2); z = float(height(np.array([x]), np.array([y]), per)[0]); h = rn.uniform(8, 13); r = rn.uniform(.14, .27); P = np.array([[x + rn.normal(0, .12) * k, y + rn.normal(0, .12) * k, z - .1 + h * k / 4] for k in range(5)]); trunks.append(N.limb(catmull(P, 2), r * np.linspace(1.15, .35, 9), 9, i, rough=.12, flare=.4)); m = 9; tz = z + h * rn.uniform(.45, 1.0, m); an = rn.uniform(0, 6.28, m); rr = rn.uniform(.3, 1.6, m); D = np.stack([np.cos(an), np.sin(an), 0 * an + .2], 1); Q = np.stack([x + rr * np.cos(an), y + rr * np.sin(an), tz], 1); Q[:, 0] = np.clip(Q[:, 0], x0, x1); lf.append(N.leaves_at(Q, D, i, (1.1, 1.9), 2))
        for lay, (dd, m, hh) in enumerate(((10.0, 13, (7, 11)), (13.5, 11, (10, 15)), (17.5, 9, (12, 17)))):
            x = x0 + (np.arange(m) + .5) / m * (x1 - x0) + rn.uniform(-1, 1, m) * .3 * (x1 - x0) / m; y = YM + side * (HW + dd + rn.uniform(-1, 1, m)); s_ = rn.uniform(*hh, m); w = (x1 - x0) / m * .78; z = height(x, y, per) - .4; cd.append(N.cards(np.c_[x, y, z], np.stack([np.full(m, w), rn.uniform(-.5, .5, m), 0 * x], 1) * -side, np.stack([0 * s_, 0 * s_, s_], 1), rn.integers(0, 4, m), 2, 2, "treecard"))
    v(merge(trunks), "trees"); v(merge(lf), "leaf"); v(merge(cd), "far")
    m = 2600 if per else 2600; p = np.stack([rn.uniform(x0 + .3, x1 - .3, m), YM + rn.choice([-1, 1] if per else [-1], m) * (HW + .35 + np.abs(rn.normal(0, 2.2, m)))], 1); v(N.tufts(np.c_[p, height(p[:, 0], p[:, 1], per) - .02], 3, (.20, .50), two=False), "grass")
    if not per:
        q = np.stack([rn.uniform(-56, 56, 700), rn.uniform(-26.3, -25.1, 700)], 1); q = q[np.abs(q[:, 0]) > 5.6]; q = q[~((np.abs(q[:, 0] + 6.8) < .4))]; v(N.tufts(np.c_[q, height(q[:, 0], q[:, 1], per) - .02], 6, (.16, .42), two=False), "grass")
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
