"""python facade.py facade OUTDIR [--quick|--mid]   the front of the house: two wings, centre block, portico with balcony, slate roofs. House frame, garden level z = -1.2.
Groups: 0 lamps, 1 house windows, 2 moon and sky, 3 lightning (see outside.py)"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import nature as N, outside as O, windows as WN, props as P, house as H
G, E_, UP = O.GARDEN, O.EAVES, O.UPPER; YC, YW, YL, YB = O.Y_CENTRE, O.Y_WING, O.Y_LINK, O.Y_BACK
S_ = lambda x, y, z=0: Wall([x, y, z], [1, 0, 0], [0, -1, 0])
bx = lambda x0, x1, y0, y1, z0, z1, m="stonecut", b=.012: (lambda g: fine(g, 1.15) if max(x1 - x0, y1 - y0, z1 - z0) > 1.5 else g)(rbox(x1 - x0, y1 - y0, z1 - z0, b, m)).mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)


def fill(outline, holes, mat, z=0.0):
    """flat face from an outline and holes (local x, y), looking to +z"""
    from mathutils.geometry import delaunay_2d_cdt
    from skimage.measure import points_in_poly
    pts, poly = [], []
    for o in [outline, *holes]: poly.append(list(range(len(pts), len(pts) + len(o)))); pts += [tuple(map(float, p)) for p in o]
    ed = [(p[i], p[(i + 1) % len(p)]) for p in poly for i in range(len(p))]; v, _, f, *_ = delaunay_2d_cdt(pts, ed, [], 0, 1e-5); v = np.array([list(q) for q in v]); f = np.array(f); c = v[f].mean(1); k = points_in_poly(c, np.asarray(outline, float))
    for o in holes: k &= ~points_in_poly(c, np.asarray(o, float))
    return WN.front(Geo(np.c_[v, np.full(len(v), z)], f[k], v / TILE.get(mat, 1.8), mat))


def hip(x0, x1, y0, y1, z0, ix, iy, z1, mat="slate"):
    """hipped roof with courses that overlap a little; flat lead top"""
    h = z1 - z0; L = np.hypot(min(ix, iy), h); n = max(3, int(L / .62)); gs = []
    for k in range(n):
        a, b = k / n, (k + 1) / n
        def ring(t, o): return [(x0 + ix * t - o, y0 + iy * t - o), (x1 - ix * t + o, y0 + iy * t - o), (x1 - ix * t + o, y1 - iy * t + o), (x0 + ix * t - o, y1 - iy * t + o)]
        A, B = ring(a, .035), ring(b, 0.0)
        for i in range(4):
            j = (i + 1) % 4; ax = 0 if i % 2 == 0 else 1; p = [[*A[i], z0 + h * a], [*A[j], z0 + h * a], [*B[j], z0 + h * b], [*B[i], z0 + h * b]]; sg = 1; uv = [[q[ax] * sg / 2.4, (t * L) / 2.4] for q, t in ((A[i], a), (A[j], a), (B[j], b), (B[i], b))]; gs.append(Geo(p, [[0, 1, 2], [0, 2, 3]], uv, mat, 10))
    T = ring(1, .06); gs.append(Geo([[*q, z1 + .02] for q in T], [[0, 1, 2], [0, 2, 3]], np.array(T) / 2, "iron")); gs.append(sweep([(0, -.10), (.05, -.08), (.05, .03), (0, .06), (-.05, .03)], [[*q, z1] for q in T], "iron", closed=True)); c0, c1 = ring(0, .03), ring(1, 0)
    for a, b in zip(c0, c1): gs.append(tube([[*a, z0 + .03], [*b, z1 + .03]], .075, 7, "iron", caps=False))
    return merge(gs)


def finial(h=1.4, mat="iron"): return lathe(np.array([[.16, 0], [.16, .05], [.08, .10], [.06, .22], [.13, .30], [.15, .38], [.10, .47], [.035, .54], [.05, .60], [.03, .66], [.012, .85], [0, 1.0]]) * [h * .72, h], 10, mat)


def baluster(h=.62): return lathe(np.array([[.062, 0], [.062, .07], [.040, .09], [.034, .16], [.060, .32], [.066, .42], [.050, .58], [.030, .78], [.038, .86], [.055, .90], [.060, .93], [.060, 1.0]]) * [1, h], 9, "stonecut")


def balustrade(p, q, z, h=.92, broken=(), posts=True, rn=None):
    p, q = np.array(p, float), np.array(q, float); L = np.linalg.norm(q - p); d = (q - p) / L; a = np.degrees(np.arctan2(d[1], d[0])); gs = [fine(rbox(L, .22, .10, .012, "stonecut", "x"), 1.2).mv(L / 2, 0, .05), fine(rbox(L, .24, .12, .022, "stonecut", "x"), 1.2).mv(L / 2, 0, h - .06)]; n = max(2, int(L / .235)); b = baluster(h - .22)
    for i in range(n):
        g = b.copy().mv((i + .5) * L / n, 0, .10)
        if i in broken: g.keep(g.V[g.F][:, :, 2].mean(1) < .34); 
        gs.append(g)
    if posts: gs += [rbox(.34, .34, h + .06, .02, "stonecut").mv(x, 0, (h + .06) / 2) for x in (0, L)] + [rbox(.42, .42, .07, .02, "stonecut").mv(x, 0, h + .09) for x in (0, L)]
    return merge(gs).rot("z", a).mv(*p, z)


def column(h, r=.22):
    t = np.linspace(0, 1, 9); sh = [[r * (1 - .15 * k ** 1.8), .30 + (h - .30 - .50) * k] for k in t]; gs = [lathe([[r * 1.36, 0], [r * 1.36, .10], [r * 1.30, .13], [r * 1.34, .18], [r * 1.12, .22], [r * 1.18, .27], [r, .30], *sh[1:], [r * .92, h - .49], [r * .92, h - .46], [r * .84, h - .45], [r * .86, h - .30], [r * 1.05, h - .14], [r * 1.18, h - .10]], 22, "stonecut")]; gs.append(rbox(r * 2.75, r * 2.75, .10, .02, "stonecut").mv(0, 0, h - .05)); gs.append(rbox(r * 2.9, r * 2.9, .12, .02, "stonecut").mv(0, 0, .04))
    for row, (z, l, n, o) in enumerate(((h - .44, .17, 8, 0), (h - .34, .20, 8, 22.5))):               # two rows of curled leaves
        s = np.linspace(0, 1, 6); w = np.array([.052, .060, .055, .044, .030, .008]); x = r * .86 + np.array([.0, .012, .022, .040, .070, .085]); y = np.array([0, .30, .60, .88, 1.0, .90]) * l; f = np.stack([np.stack([x + (.012 if k == 1 else 0), (k - 1) * w, y], 1) for k in range(3)], 1); g = Geo(f, grid_faces(6, 3), np.stack([np.repeat((np.arange(3) * .05)[None], 6, 0), np.repeat(y[:, None], 3, 1)], -1), "stonecut", 60)
        c = g.V[g.F]; nn = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); g = g if nn[:, 0].sum() > 0 else g.flip(); gs += [g.copy().rot("z", o + 360 / n * i).mv(0, 0, z) for i in range(n)]
    for sx in (-1, 1):
        for sy in (-1, 1): a = np.linspace(0, 9.5, 20); q = .075 * (1 - a / 13); g = tube(np.stack([q * np.cos(a), 0 * a, q * np.sin(a)], 1), .017, 5, "stonecut"); gs.append(g.rot("z", 45 * sx * sy).mv(sx * r * .98, sy * r * .98, h - .17))
    return merge(gs)


def lantern():
    gs = [tube(catmull([[0, .30, -.10], [0, .20, -.20], [0, .05, -.24], [0, 0, -.18]], 4), .014, 7, "iron"), rbox(.10, .03, .34, .01, "iron").mv(0, .31, -.08), lathe([[0, .40], [.02, .38], [.03, .33], [.14, .22], [.15, .20], [0, .20]], 6, "iron"), lathe([[0, -.18], [.05, -.17], [.09, -.12], [.10, -.10], [0, -.10]], 6, "iron")]
    for a in np.arange(6) * np.pi / 3: gs.append(tube([[.092 * np.cos(a), .092 * np.sin(a), -.11], [.138 * np.cos(a), .138 * np.sin(a), .21]], .006, 5, "iron"))
    a = np.arange(7) * np.pi / 3; V = np.array([[[r * np.cos(q), r * np.sin(q), z] for q in a] for r, z in ((.090, -.10), (.134, .20))]); return merge(gs), Geo(V, grid_faces(2, 7), np.zeros((2, 7, 2)), "glass", 5), merge([lathe([[0, -.055], [.018, -.035], [.024, 0], [.014, .05], [0, .10]], 10, "bulb").mv(0, 0, -.0), tube([[0, 0, -.10], [0, 0, -.05]], .016, 7, "wax")])


CORN = [(0, -.62), (.05, -.60), (.05, -.44), (.09, -.42), (.09, -.26), (.14, -.22), (.30, -.16), (.34, -.12), (.34, -.02), (.38, .02), (.46, .10), (.48, .16), (.48, .22), (.10, .30), (0, .30)]
STRG = [(0, -.22), (.05, -.20), (.07, -.12), (.07, .02), (.12, .08), (.12, .16), (0, .20)]
PLIN = [(.10, 0), (.10, -.10), (.13, -.14), (.13, -.22), (.10, -.26), (.10, -1.30)]


def big(g): g.UV = g.UV / 1.5; return g


def make(name):
    R = Room(name, 1024); rn = np.random.default_rng(5); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n)
    paths = [[(-7.6, YL), (-7.6, YC), (7.6, YC), (7.6, YL)], [(-18, YB), (-18, YW), (-9.2, YW), (-9.2, YL)], [(9.2, YL), (9.2, YW), (18, YW), (18, YB)], [(-9.2, YL), (-7.6, YL)], [(7.6, YL), (9.2, YL)]]
    # ---- walls with openings
    lod = lambda w: 0 if abs(w["x"]) < 6 and w["z"] < 3 or w["kind"] == "tall" else 1; dw, dh = 1.9, 4.12
    def face(x0, x1, y, wins, extra=()):
        W = S_(0, y); v(W(fine(big(WN.wall_with_holes(x0, x1, -.3, E_ - .2, [WN.opening(w["kind"], w["w"], w["h"]) + [w["x"], w["z"]] for w in wins] + list(extra))), .92 if abs(x0) > 8 else .55)), "wall")
        for k, w in enumerate(wins):
            q = WN.window(w["kind"], w["w"], w["h"], k + 3, lod(w)); m = (w["x"], w["z"], 0); fl = int(w["z"] > 5); b = "c" if abs(w["x"]) < 8 else "we"[int(w["x"] > 0)]; v(W(q["frame"].mv(*m)), "frames"); v(W(q["glass"].mv(*m)), "glass"); v(W(q["glow"].mv(*m)), f"glow_{b}{fl}"); v(W(WN.surround(w["kind"], w["w"], w["h"], k + 3, lod(w) if w["kind"] != "tall" else 0, **(dict(pediment=True) if w["kind"] == "rect" and b == "c" else {})).mv(*m)), "wall")
    W_ = O.WINDOWS; face(-7.6, 7.6, YC, [w for w in W_ if w["y"] == YC], [WN.opening("arch", dw, dh)]); [face(a, b, YW, [w for w in W_ if w["y"] == YW and a < w["x"] < b]) for a, b in ((-18, -9.2), (9.2, 18))]; [face(a, b, YL, [w for w in W_ if w["y"] == YL and a < w["x"] < b]) for a, b in ((-9.2, -7.6), (7.6, 9.2))]
    for x, y0, y1, nx in ((-18, YB, YW, -1), (18, YW, YB, 1), (-9.2, YW, YL, 1), (9.2, YL, YW, -1), (-7.6, YL, YC, -1), (7.6, YC, YL, 1)): L = abs(y1 - y0); W = Wall([x, y0, 0], [0, np.sign(y1 - y0), 0], [nx, 0, 0]); v(W(fine(big(WN.wall_with_holes(0, L, -.3, E_ - .2, [WN.opening("rect", 1.1, 2.0) + [q, z] for q in ((3.2, 7.2, 11.2, 14.8) if L > 10 else ()) for z in (1.0, 6.4)])), .95)), "wall"); [[v(W(WN.surround("rect", 1.1, 2.0, 1, 1).mv(q, z, 0)), "wall"), v(W(WN.window("rect", 1.1, 2.0, 2, 1)["frame"].mv(q, z, 0)), "frames"), v(W(WN.window("rect", 1.1, 2.0, 2, 1)["glow"].mv(q, z, 0)), f"glow_{'we'[int(x > 0)]}{int(z > 5)}")] for q in ((3.2, 7.2, 11.2, 14.8) if L > 10 else ()) for z in (1.0, 6.4)]
    # ---- mouldings all round, brackets, corner stones
    for p in paths:
        for prof, z, m in ((CORN, E_, "stonecut"), (STRG, UP - .32, "stonecut"), (PLIN, 0, "ashlar")): v(fine(sweep(prof, [[*q, z] for q in p], m), 1.4 if z else .6), "wall")
        for a, b in zip(p, p[1:]):
            a, b = np.array(a), np.array(b); L = np.linalg.norm(b - a); d = (b - a) / L; nn = np.array([d[1], -d[0]]); k = int(L / .46); ang = np.degrees(np.arctan2(d[1], d[0]))
            if L > 14 and abs(d[1]) > .5: k = int(L / .92)
            c = rbox(.13, .20, .15, .010, "stonecut").rot("z", ang); v(merge([c.copy().mv(*(a + d * (i + .5) * L / k + nn * .15), E_ - .30) for i in range(k)]), "wall")
    for cx, cy, sx, zz in ((-18, YW, 1, 1), (-9.2, YW, -1, 1), (9.2, YW, 1, 1), (18, YW, -1, 1)):
        for k, z in enumerate(np.arange(.02, E_ - .75, .43)):
            if abs(z - UP + .3) < .42: continue
            a = .62 if k % 2 else .40; x0, x1 = (cx - .035, cx + a) if sx > 0 else (cx - a, cx + .035); v(bx(x0, x1, cy - .035, cy + (.40 if k % 2 else .62), z, z + .405, "stonecut", .016), "wall")
    for x in (-6.95, -4.18, -2.42, 2.42, 4.18, 6.95):                       # flat pilasters on the centre block
        for z0, z1 in ((0, UP - .54), (UP - .10, E_ - .62)): v(bx(x - .21, x + .21, YC - .10, YC + .02, z0, z1), "wall"); v(bx(x - .27, x + .27, YC - .15, YC + .02, z0, z0 + .30), "wall"); v(bx(x - .25, x + .25, YC - .14, YC + .02, z1 - .34, z1 - .26), "wall"); v(bx(x - .30, x + .30, YC - .18, YC + .02, z1 - .12, z1), "wall"); [v(tube(np.stack([x + sg * .17 + .085 * (1 - a / 13) * np.cos(a), 0 * a + YC - .13, z1 - .19 + .085 * (1 - a / 13) * np.sin(a)], 1), .018, 5, "stonecut"), "wall") for sg in (-1, 1) for a in [np.linspace(0, 9.5, 18)]]
    # ---- door: deep stone arch, transom, lit fan
    W = S_(0, YC); v(W(WN.surround("arch", dw, dh, 3, 0)), "wall"); o = WN.opening("arch", dw, dh, 16); A = np.r_[o, o[:1]]; c = np.array([0, 2.0]); V = np.stack([np.c_[A, np.full(len(A), 0.0)], np.c_[A, np.full(len(A), -.26)], np.c_[A, np.full(len(A), -.52)]]); g = Geo(V, grid_faces(3, len(A)), np.stack([np.repeat(np.linspace(0, .3, 3)[:, None], len(A), 1), np.repeat(np.r_[0, np.cumsum(np.hypot(*np.diff(A, axis=0).T))][None] / 1.8, 3, 0)], -1), "stonecut", 40); t = g.V[g.F]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g = g if (nn[:, :2] * (c - t.mean(1)[:, :2])).sum() > 0 else g.flip(); v(W(g), "wall")
    v(W(rbox(1.94, .13, .22, .014, "oak_dark", "x").mv(0, 3.255, -.40)), "door_top"); fan, fg = H.fanlight(-.93, .93, 3.30, 4.10); v(W(fan.mv(0, 0, -.40)), "door_top"); f2 = fg.copy(); f2.UV = np.stack([f2.V[:, 0] / 1.9 + .5, (f2.V[:, 1] - 3.3) / 2.2 + .2], 1); v(W(fg.mv(0, 0, -.40).mat("glass")), "glass"); v(W(f2.mv(0, 0, -.46).mat("glow")), "glow_door")
    # ---- portico
    v(fine(bx(-5.45, 5.45, -3.05, YC, -.16, 0, "stonecut", .03), .5), "porch"); v(bx(-5.4, 5.4, -2.98, YC, G - .1, -.16, "ashlar"), "porch"); v(fine(quad([-5.0, YC, 4.30], [5.0, YC, 4.30], [5.0, -2.95, 4.30], [-5.0, -2.95, 4.30], "plaster", 14, 4), .6), "porch")
    for x in (-3.45, 0, 3.45): v(bx(x - 1.55, x + 1.55, -1.86, -1.74, 4.18, 4.31), "porch"); [v(bx(x + s * 1.55 - .06, x + s * 1.55 + .06, -2.8, YC - .1, 4.18, 4.31), "porch") for s in (-1, 1)]
    for x in (-5.0, -1.9, 1.9, 5.0): v(column(4.18).mv(x, -2.72, 0), "columns"); v(merge([bx(x - .24, x + .24, YC - .14, YC, 0, 4.18), bx(x - .30, x + .30, YC - .18, YC, 3.98, 4.10)]), "porch") if abs(x) > 3 else None
    pp = [[-5.25, YC, 0], [-5.25, -2.97, 0], [5.25, -2.97, 0], [5.25, YC, 0]]; v(fine(sweep([(-.50, 4.18), (.02, 4.18), (.02, 4.34), (.05, 4.36), (.05, 4.56), (.10, 4.60), (.10, 4.86), (.16, 4.90), (.28, 4.96), (.30, 5.06), (.36, 5.12), (.38, 5.22), (-.1, 5.26)], pp, "stonecut"), .8), "porch"); v(sweep([(-.50, 4.30), (-.50, 4.18)], pp, "stonecut"), "porch"); v(quad([-5.35, -3.1, 5.25], [5.35, -3.1, 5.25], [5.35, YC, 5.25], [-5.35, YC, 5.25], "stonecut", 8, 2), "porch")
    xs = [-5.25, -1.9, 1.9, 5.25]; [v(balustrade((a, -2.98), (b, -2.98), 5.25, broken=br), "balcony") for a, b, br in ((xs[0], xs[1], (4,)), (xs[1], xs[2], ()), (xs[2], xs[3], (8, 9)))]; v(balustrade((-5.25, YC - .05), (-5.25, -2.98), 5.25, posts=False), "balcony"); v(balustrade((5.25, -2.98), (5.25, YC - .05), 5.25, posts=False), "balcony")
    for i in range(7):                                                      # curved steps
        n = 21; q = np.linspace(-1, 1, n); w = 5.55 + .06 * i; f = lambda o: np.stack([q * w, -3.05 - .30 * o - 1.05 * np.sqrt(np.maximum(1 - (q * .985) ** 2, 0)) * min(1, .55 + .07 * o)], 1); a, b = f(i), f(i + 1); z1, z0 = -(i + .0) * 1.2 / 7, -(i + 1) * 1.2 / 7; top = np.stack([np.c_[a, np.full(n, z0 + .0)], np.c_[b + [0, .02], np.full(n, z0)], np.c_[b, np.full(n, z0 - .02)], np.c_[b + [0, .03], np.full(n, z0 - .045)], np.c_[b + [0, .03], np.full(n, z0 - .20)]]); g = Geo(top, grid_faces(5, n), np.stack([np.repeat((q * w)[None], 5, 0), np.array([0, .3, .32, .35, .5])[:, None] + .3 * i + 0 * top[..., 0]], -1) / 1.8, "stonecut", 35); t = g.V[g.F]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); v(fine(g if nn[:, 2].sum() > 0 else g.flip(), .6), "steps")
    for s in (-1, 1): v(bx(s * 5.85 - .26, s * 5.85 + .26, -5.3, -2.9, G - .1, -.35, "ashlar"), "porch"); v(bx(s * 5.85 - .32, s * 5.85 + .32, -5.38, -2.9, -.35, -.24), "porch"); v(lathe([[.0, .0], [.20, 0], [.20, .06], [.10, .10], [.12, .16], [.30, .38], [.33, .52], [.36, .56], [.33, .58], [.28, .54], [0, .5]], 16, "stonecut").mv(s * 5.85, -5.0, -.24), "porch"); pot = lathe([[0, 0], [.20, 0], [.24, .30], [.28, .34], [.28, .40], [.24, .40], [.22, .34], [0, .34]], 16, "stonecut").mv(s * 3.1, -1.25, 0); v(pot, "porch"); a_, b_ = N.cone(1.75, .36, 4 + s); v(a_.mv(s * 3.1, -1.25, .34), "hedge"); v(b_.mv(s * 3.1, -1.25, .34), "leaf")
    for x, y, z in O.PORCH_LAMPS: a_, b_, c_ = lantern(); q = lambda g: g.sc(1.35).mv(x, y, z); y0 = y; v(q(a_), "iron"); v(q(b_), "glass"); v(q(c_), "lamps")
    a_, b_, c_ = lantern(); a_.keep(a_.V[a_.F][:, :, 1].mean(1) < .1); q = lambda g: g.sc(1.8).mv(0, -1.9, 3.35); v(q(a_), "iron"); v(q(b_), "glass"); v(q(c_), "lamps"); v(tube([[0, -1.9, 4.05], [0, -1.9, 4.30]], .012, 6, "iron"), "iron")
    for x, y, z in O.STEP_LAMPS: a_, b_, c_ = lantern(); a_.keep(a_.V[a_.F][:, :, 1].mean(1) < .1); q = lambda g: g.sc(1.2).mv(x * 1.28, y, z); v(q(a_), "iron"); v(q(b_), "glass"); v(q(c_), "lamps"); v(lathe([[.10, 0], [.10, .06], [.05, .10], [.032, .16], [.030, .84], [.06, .88]], 10, "iron").mv(x * 1.28, y, G), "iron")
    # ---- roofs
    v(hip(-7.95, 7.95, YC - .35, 16.1, E_ + .26, 5.2, 5.4, 18.4), "roof"); [v(hip(a, b, YW - .35, 16.1, E_ + .26, 3.95, 4.2, 15.4), "roof") for a, b in ((-18.35, -8.85), (8.85, 18.35))]; [v(hip(a, b, YL - .3, 15.4, E_ + .22, .01, 5.6, 14.6), "roof") for a, b in ((-13.6, -4.5), (4.5, 13.6))]
    for a, b in (((-2.75, 4.4), (2.75, 4.4)), ((2.75, 4.4), (2.75, 10.7)), ((2.75, 10.7), (-2.75, 10.7)), ((-2.75, 10.7), (-2.75, 4.4))): v(balustrade(a, b, 18.4, h=.80), "crest")
    v(merge([finial(1.5).mv(x, 4.4, 19.25) for x in (-2.75, 2.75)] + [finial(1.9).mv(0, 4.4, 20.35)]), "crest"); bz = np.array([(-1.25, 0), (-1.2, .35), (-.8, .5), (-.55, .95), (-.3, 1.15), (0, 1.25), (.3, 1.15), (.55, .95), (.8, .5), (1.2, .35), (1.25, 0)]); W = S_(0, 4.28, 19.1); v(W(fill(bz, [], "stonecut")), "crest"); v(W(WN.run([(0, -.22), (0, .05), (.05, .07), (.09, .02), (.09, -.22)], bz, "stonecut")), "crest")
    for s in (-1, 1): v(merge([finial(1.5).mv(s * 13.6 + q, YW + 4, 15.45) for q in (-.6, .6)] + [finial(1.3).mv(s * x, YC - .15, E_ + .3) for x in (7.45,)]), "crest")
    # ---- gable in the middle with its scrolls and oval window
    r = np.array([(3.45, 0), (3.45, .42), (2.75, .55), (2.25, .95), (1.92, 1.55), (1.72, 2.2), (1.62, 2.75), (1.62, 3.15)]); arc = np.array([(1.62 * np.cos(a), 3.15 + 1.0 * np.sin(a)) for a in np.linspace(0, np.pi, 15)[1:-1]]); out = np.r_[r, arc, r[::-1] * [-1, 1]]; ov = WN.opening("round", .92, 1.5) + [0, 1.35]; W = S_(0, YC - .34, E_ + .26); v(W(fine(fill(out, [ov], "stonecut"), .8)), "wall"); v(W(WN.run([(0, -1.4), (0, .02), (.06, .10), (.10, .16), (.20, .18), (.24, .14), (.24, -1.4)], out, "stonecut")), "wall"); q = WN.window("round", .92, 1.5, 4, 0); m = (0, 1.35, 0); v(W(q["frame"].mv(*m)), "frames"); v(W(q["glass"].mv(*m)), "glass"); v(W(q["glow"].mv(*m)), "glow_top"); v(W(WN.surround("round", .92, 1.5, 4, 0).mv(*m)), "wall")
    for s in (-1, 1): a = np.linspace(0, 15.5, 44); q = .52 * (1 - a / 17); v(W(tube(np.stack([s * (2.55 + q * np.cos(a)), .80 + q * np.sin(a), .10 + 0 * a], 1), np.linspace(.075, .03, 44), 7, "stonecut")), "wall"); a = np.linspace(0, 11, 30); q = .30 * (1 - a / 12.5); v(W(tube(np.stack([s * (1.42 + q * np.cos(a)), 2.75 + q * np.sin(a), .10 + 0 * a], 1), np.linspace(.055, .022, 30), 6, "stonecut")), "wall")
    v(W(WN.keystone(.55, .75, .16, rn, 0, "face", .06).mv(0, 3.62, .12)), "wall")
    # dormers: one large on each wing, a small round one on each side of the gable
    for s in (-1, 1):
        W = S_(s * 13.6, YW - .30, E_ + .30); q = WN.window("dormer", 1.0, 1.5, 6, 0); K = 1.45; z = .42; sc = lambda g: g.sc(K).mv(0, z, 0); v(W(sc(q["frame"])), "frames"); v(W(sc(q["glass"])), "glass"); v(W(sc(q["glow"])), "glow_top"); v(W(sc(WN.surround("dormer", 1.0, 1.5, 6, 0))), "wall"); o = WN.opening("dormer", 1.0, 1.5) * K + [0, z]; hd = np.array([(-2.35, 0), (-2.35, .36), (-1.75, .62), (-1.25, 1.5), (-1.15, 2.5), (-.75, 3.15), (0, 3.38), (.75, 3.15), (1.15, 2.5), (1.25, 1.5), (1.75, .62), (2.35, .36), (2.35, 0)][::-1]); v(W(fill(hd, [o], "stonecut", -.012)), "wall"); v(W(WN.run([(0, -1.9), (0, .02), (.05, .06), (.10, .08), (.14, .05), (.14, -1.9)], hd, "stonecut")), "wall")
        W = S_(s * 5.45, YC - .28, E_ + .28); o = np.stack([.62 * np.cos(np.linspace(0, np.pi, 11)), .95 + .62 * np.sin(np.linspace(0, np.pi, 11))], 1); o = np.r_[[(.78, 0), (.70, .30)], o, [(-.70, .30), (-.78, 0)]]; q = WN.window("round", .70, .85, 8, 1); m = (0, .42, 0); v(W(fill(o, [WN.opening("round", .70, .85) + [0, .42]], "stonecut", -.01)), "wall"); v(W(WN.run([(0, -1.0), (0, .02), (.05, .08), (.11, .08), (.12, -1.0)], o, "stonecut")), "wall"); v(W(WN.surround("round", .70, .85, 5, 1).mv(*m)), "wall"); v(W(q["frame"].mv(*m)), "frames"); v(W(q["glow"].mv(*m)), "glow_top")
    for x, y, w, d, z1, n in ((-17.2, 4.4, 1.5, .95, 17.7, 2), (17.2, 4.4, 1.5, .95, 17.7, 2), (-8.4, 6.2, 2.9, .95, 17.4, 4), (8.6, 9.6, .95, 2.8, 17.4, 4), (4.9, 8.6, .95, .95, 18.6, 1), (-17.0, 10.8, 1.4, .95, 17.2, 2)):
        v(merge([bx(x - w / 2, x + w / 2, y - d / 2, y + d / 2, 11.0, z1 - .4), bx(x - w / 2 - .10, x + w / 2 + .10, y - d / 2 - .10, y + d / 2 + .10, z1 - .42, z1 - .18), bx(x - w / 2 - .04, x + w / 2 + .04, y - d / 2 - .04, y + d / 2 + .04, z1 - .18, z1)] + [lathe([[.15, 0], [.12, .1], [.12, .42], [.16, .46], [.16, .52], [.10, .52], [.10, .3]], 10, "iron").mv(x + ((i + .5) / n - .5) * (w if w > d else 0), y + ((i + .5) / n - .5) * (0 if w > d else d), z1) for i in range(n)]), "chimney")
    for x, y in ((-9.35, YW - .10), (9.35, YW - .10), (-17.75, YW - .10), (17.75, YW - .10)): v(tube([[x, y, E_ - .6], [x, y, 1.0], [x, y, G + .22], [x, y - .16, G + .08]], .055, 9, "iron"), "iron"); v(rbox(.28, .24, .28, .02, "iron").mv(x, y, E_ - .5), "iron")
    for x in (-13.6, 13.6): W = S_(x, YW - .12, G + .35); v(W(rbox(.90, .46, .04, .01, "iron").mv(0, .23, 0)), "iron"); [v(W(tube([[q, .02, .03], [q, .44, .03]], .010, 6, "iron")), "iron") for q in np.linspace(-.38, .38, 9)]
    import garden as GD
    clear = lambda x, y: ~np.any([(np.abs(x - q) < .70) & (((y > 1.8) & (y < 4.75)) | ((y > 7.35) & (y < 9.85))) for q in (2.2, 4.4, 6.6)], axis=0)
    for x0_, a, sd, cv in ((9.2, (6.3, 8.85, 0., 11.4), 3, .98), (-18, (-.05, 2.7, 0., 11.4), 5, 1.0), (-18, (2.2, 8.7, 0., 3.2), 7, .52), (9.2, (.2, 6.8, 0., 2.6), 9, .46)): l_, st_ = GD.creeper(S_(x0_, YW, G), *a, seed=sd, dens=34., size=(.15, .33), mask=clear, cover=cv, stems=9); v(l_, "ivy"); v(st_, "ivy")
    # ---- what the rain has drawn in a hundred years
    al = lambda P: P[:, 0].astype(float) + P[:, 1].astype(float) * .9
    def worn(P, n_, m):
        x, y, z = P.T.astype(float); f = N.fbm2(al(P), z * .45, 93, .5, 3); d = .60 * np.exp(-np.maximum(z - G - .05, 0) / .5) + .24 * f + .06; f0 = np.clip(.45 + .9 * N.fbm2(al(P), 0 * z, 95, .55, 2), 0, 1.3)
        for y0, L, k in ((UP - .42, 1.7, .60), (E_ - .28, 2.2, .66), (-.02, .9, .45)): d = np.maximum(d, np.where(z < y0 + .1, k * np.clip(1 - (y0 - z) / L, 0, 1) * f0, 0))
        for w in O.WINDOWS: d = np.maximum(d, .68 * np.exp(-((np.abs(x - w["x"]) - w["w"] / 2) / .30) ** 2) * np.clip(1 - (w["z"] - z) / 2.0, 0, 1) * (z < w["z"] + .1) * (np.abs(y - w["y"]) < .7))
        return np.clip(d, 0, .8)
    R.dirtf["wall"] = worn; low = lambda k: lambda P, n_, m: np.clip(k * (.35 + .75 * N.fbm2(al(P), P[:, 2].astype(float), 99, .9, 3)) + .45 * np.clip(-n_[:, 2], 0, 1) * k, 0, .8)
    for n_, k in (("porch", .42), ("columns", .34), ("balcony", .62), ("crest", .62)): R.dirtf[n_] = low(k)
    # ---- light, colliders
    O.lights(R); R.light("world", None, .30, 3); [R.lights[-1] for _ in ()]; O.blockers(R, skip=("facade",)); R.block.append(bx(-7.2, 7.2, .7, 15.5, .1, E_)); [R.block.append(bx(a, b, .5 if abs(a) > 9.2 or abs(b) > 9.2 else 2.2, 15.4, G, E_)) for a, b in ((-17.6, -9.6), (9.6, 17.6))]
    b_ = lambda x0, y0, x1, y1, z0=G - 1, z1=4., **k: dict(b=[round(float(q), 3) for q in (x0, y0, x1, y1)], z=[z0, z1], **k)
    R.meta.update(col=[b_(-7.6, YC, -.95, .2), b_(.95, YC, 7.6, .2), b_(-.95, -.3, .95, .1, id="door_main"), b_(-18, YW, -9.2, 3), b_(9.2, YW, 18, 3), b_(-9.3, YL, 9.3, 3) if False else b_(-9.3, YL, -7.5, 3), b_(7.5, YL, 9.3, 3), *[dict(c=[x, -2.72, .30], z=[-.5, 4]) for x in (-5.0, -1.9, 1.9, 5.0)], b_(-6.2, -5.4, -5.5, YC), b_(5.5, -5.4, 6.2, YC), *[dict(c=[s * 3.1, -1.25, .36], z=[-.5, 3]) for s in (-1, 1)], *[dict(c=[x * 1.28, y, .12], z=[G - 1, 1]) for x, y, _ in O.STEP_LAMPS]],
        walk=[[-30, -24.9, 30, -7, G]], floor=[dict(b=[-5.5, -3.2, 5.5, .1], z=0., m="marble"), dict(b=[-5.5, -5.75, 5.5, -3.2], z0=G, z1=0., ax="y", m="marble")], pt=dict(door=[0, -1.5, 0, 0], porch=[0, -2.2, 0, 0], steps=[0, -6.4, G, 0], door_leaf=[0, -.1, 1.2, 0]), eye=[0, -7, 1.2], cap=[1, 1, 1, .15], levels=[1, 1, 1, 0], probe_at=[[x, y, z] for x, y in ((0, -1.6), (0, -4), (-3.5, -1.8), (3.5, -1.8), (0, -6.5)) for z in (.5, 1.7)])
    return R


if __name__ == "__main__": H.main(make)
