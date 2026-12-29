"""python yard.py yard OUTDIR [--quick|--mid]   behind the house, loop 2: out of the plank door in the west wing, the stump with the axe, one swing, a child's cycle, round the corner to the back door.
Groups: 0 back door lamp, 1 one faint window, 2 moon and sky, 3 lightning. House frame; garden level z = -1.2"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import nature as N, outside as O, windows as WN, props as P, corridor as C
G = O.GARDEN; X0, X1, Y0, Y1 = -31.0, 4.0, 4.0, 25.0; DOOR = 10.65; STUMP = (-24.6, 12.3)
PATH = np.array([(-20.2, 10.65), (-22.5, 11.4), (-23.6, 13.2), (-22.8, 16.2), (-20.0, 18.4), (-14.5, 19.2), (-8.0, 18.9), (-2.5, 18.8), (0, 18.4)])


def dist(x, y, p=PATH):
    d = np.full(np.shape(x), 1e9)
    for a, b in zip(p, p[1:]): ab = b - a; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - ab[0] * t, y - a[1] - ab[1] * t))
    return d


def ground(x, y): d = dist(x, y); return G + .10 * N.fbm2(x, y, 3, .22, 3) * np.clip(d / 2.5, .15, 1) - .05 * np.exp(-(d / .8) ** 2) + .16 * np.exp(-((x - STUMP[0]) ** 2 + (y - STUMP[1]) ** 2) / .9) * (np.hypot(x - STUMP[0], y - STUMP[1]) > .30)


def cycle():
    """a small child's bicycle, once red"""
    gs = []; t = np.linspace(0, 2 * np.pi, 25)
    for cx in (-.36, .36):
        gs.append(tube([[cx + .185 * np.cos(a), 0, .20 + .185 * np.sin(a)] for a in t], .016, 7, "rubber", caps=False)); gs.append(tube([[cx + .168 * np.cos(a), 0, .20 + .168 * np.sin(a)] for a in t], .007, 5, "iron", caps=False)); gs.append(tube([[cx, -.035, .20], [cx, .035, .20]], .014, 7, "iron"))
        for a in np.linspace(0, np.pi, 8)[:-1]: gs.append(tube([[cx + .166 * np.cos(a), .008, .20 + .166 * np.sin(a)], [cx - .166 * np.cos(a), -.008, .20 - .166 * np.sin(a)]], .0016, 3, "iron", caps=False))
    for p, r in (([[-.36, .03, .20], [-.10, .015, .45]], .009), ([[-.36, -.03, .20], [-.10, -.015, .45]], .009), ([[-.36, .03, .20], [-.02, .02, .19]], .009), ([[-.36, -.03, .20], [-.02, -.02, .19]], .009), ([[-.02, 0, .17], [-.11, 0, .53]], .013), ([[-.02, 0, .18], [.10, 0, .26], [.24, 0, .47]], .015), ([[.36, .035, .20], [.30, .03, .38], [.255, 0, .44]], .010), ([[.36, -.035, .20], [.30, -.03, .38], [.255, 0, .44]], .010), ([[.265, 0, .40], [.225, 0, .60]], .013)): gs.append(tube(catmull(p, 3) if len(p) > 2 else p, r, 8, "metal_red"))
    gs.append(tube(catmull([[.16, -.21, .625], [.20, -.17, .625], [.225, -.05, .60], [.225, .05, .60], [.20, .17, .625], [.16, .21, .625]], 4), .009, 7, "iron")); [gs.append(tube([[.185, s * .19, .625], [.125, s * .225, .625]], .014, 8, "rubber")) for s in (-1, 1)]; gs.append(rbox(.20, .12, .035, .015, "leather").mv(-.12, 0, .55)); gs.append(tube([[-.02, -.06, .17], [-.02, .06, .17]], .010, 7, "iron"))
    for s in (-1, 1): gs.append(tube([[-.02, s * .05, .17], [-.02 + s * .07, s * .055, .17 - s * .03]], .007, 6, "iron")); gs.append(rbox(.05, .06, .016, .004, "rubber").mv(-.02 + s * .07, s * .09, .17 - s * .03)); gs.append(tube([[-.36, s * .03, .20], [-.40, s * .13, .055]], .007, 6, "iron")); gs.append(lathe([[0, 0], [.045, 0], [.045, .018], [0, .018]], 12, "rubber").rot("x", 90).mv(-.40, s * .14, .05))
    return merge(gs)


def make(name):
    R = Room(name, 1024); rn = np.random.default_rng(11); v = lambda g, n="static", o=None: R.vert(g, n, o) if o is not None else R.vert(g, n)
    # ---- ground: litter over mud, slabs along the old way
    v(N.terrain(X0 - 9, X1 + 6, Y0 - 5, Y1 + 9, .62, ground, "leaves+ground", hole=lambda x, y: (x > -17.9) & (y < 15.7)), "ground")
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(PATH, axis=0).T))]; sl = []
    for q in np.arange(.4, s[-1] - .4, .74):
        if rn.random() < .16: continue
        x, y = (np.interp(q, s, PATH[:, k]) for k in (0, 1)); x += rn.normal(0, .12); y += rn.normal(0, .12); a = np.sort(rn.uniform(0, 6.28, 7) * .25 + np.arange(7) / 7 * 6.28 * .9); rr = rn.uniform(.27, .40, 7); o = np.stack([rr * np.cos(a), rr * np.sin(a)], 1); z = float(ground(np.array([x]), np.array([y]))[0]) + .028; tl = rn.normal(0, .035, 2); lv = [(1.0, -.08), (1.0, -.006), (.955, 0)]; V = np.array([[(p[0] * k, p[1] * k, h + p @ tl) for p in np.r_[o, o[:1]]] for k, h in lv]); g = Geo(V, grid_faces(3, 8), np.stack([V[..., 0], V[..., 1] + V[..., 2]], -1) / 2, "flag", 40); t = Geo(np.r_[V[-1, :-1], [[0, 0, .003]]], [[i, (i + 1) % 7, 7] for i in range(7)], np.r_[V[-1, :-1, :2], [[0, 0]]] / 2 + rn.random(2), "flag", 40); f = g.V[g.F]; cn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); g = g if (cn * (f.mean(1) * [1, 1, 0])).sum() > 0 else g.flip(); sl.append(merge([g, t]).mv(x, y, z))
    v(merge(sl))
    # ---- house: west wing outside wall and the long north wall
    W = Wall([-18, 15.8, G], [0, -1, 0], [-1, 0, 0]); Nw = Wall([O.CENTRE[1] - 2.6, 15.8, G], [-1, 0, 0], [0, 1, 0]); H_ = O.EAVES - G; dx = 15.8 - DOOR; dw, dh = .98, 2.02
    wh = []; wn = []
    for i, (x, sill, k, w, h) in enumerate(((2.1, 2.4, "rect", 1.1, 2.0), (9.6, 2.4, "rect", 1.1, 2.0), (2.1, 7.4, "rect", 1.1, 2.0), (5.8, 7.4, "rect", 1.1, 2.0), (9.6, 7.4, "rect", 1.1, 2.0))): wh.append((x, sill, k, w, h, i))
    for i, (x, sill, k, w, h) in enumerate([(x, 2.3, "rect", 1.1, 2.0) for x in (8.4, 13.2, 16.6, 20.4)] + [(x, 7.4, "rect", 1.1, 2.0) for x in (2.0, 5.0, 8.4, 13.2, 16.6, 20.4)]): wn.append((x, sill, k, w, h, 10 + i))
    dn = 5.0                                                                                # back door centre in the north wall's own x (= house x 0)
    for wall, L, lst, extra in ((W, 15.8 + 1.6, wh, [np.array([[dx - dw / 2, 1.2], [dx + dw / 2, 1.2], [dx + dw / 2, 1.2 + dh], [dx - dw / 2, 1.2 + dh]])]), (Nw, 23.0, wn, [np.array([[dn - .80, 1.2], [dn + .80, 1.2], [dn + .80, 3.8], [dn - .80, 3.8]])])):
        holes = [WN.opening(k, w, h) + [x, z] for x, z, k, w, h, i in lst] + extra; v(wall(fine(WN.wall_with_holes(0, L, .55, H_, holes, "ashlar"), .95)), "wall"); v(wall(sweep([(.0, .55), (.055, .55), (.075, .50), (.075, -.35)], [[0, 0, 0], [L, 0, 0]], "limestone", up=(0, 1, 0)) if False else Geo([[0, -.4, .08], [L, -.4, .08], [L, .5, .08], [0, .5, .08], [0, .56, 0], [L, .56, 0]], [[0, 1, 2], [0, 2, 3], [3, 2, 5], [3, 5, 4]], [[0, 0], [L / 2.4, 0], [L / 2.4, .4], [0, .4], [0, .44], [L / 2.4, .44]], "limestone")).copy() if False else fine(wall(Geo([[0, -.4, .08], [L, -.4, .08], [L, .5, .08], [0, .5, .08], [0, .56, 0], [L, .56, 0]], [[0, 1, 2], [0, 2, 3], [3, 2, 5], [3, 5, 4]], [[0, 0], [L / 2.4, 0], [L / 2.4, .4], [0, .4], [0, .44], [L / 2.4, .44]], "limestone")), .95), "wall")
        band = sweep([(0, -.10), (.05, -.08), (.07, -.02), (.07, .06), (.04, .10), (0, .12)], [[0, 0, 0], [L, 0, 0]], "limestone", up=(0, 0, 1)); f = band.V.copy(); V = np.stack([f[:, 0], f[:, 2], np.abs(f[:, 1])], 1); b2 = WN.front(Geo(V, band.F, band.UV, "limestone"))
        for y in (6.55, H_ - .25): v(wall(fine(b2.copy().mv(0, y, 0), .95)), "wall")
        for x, z, k, w, h, i in lst: p = WN.window(k, w, h, i, 1); v(wall(p["frame"].mv(x, z, 0))); v(wall(p["glass"].mv(x, z, 0)), "glass"); v(wall(WN.surround(k, w, h, i, 1).mv(x, z, 0))); bk = p["glow"].mv(x, z, 0); v(wall(bk if i == 16 else bk.mat("black")), "glow" if i == 16 else "static")
    # corner stones, downpipe spouting water, cellar vent, ivy
    for k, y in enumerate(np.arange(-.2, H_ - .5, .46)): a = .52 if k % 2 else .32; v(rbox(.84 - a, a, .44, .014, "limestone").mv(-18 + (.84 - a) / 2 - .035, 15.8 - a / 2 + .035, G + y + .23), "wall")
    pp = [[-18.12, 14.9, 9.0], [-18.12, 14.9, 3.0], [-18.12, 14.9, -.85], [-18.18, 14.9, -.98], [-18.36, 14.9, -1.05]]; v(tube(pp, .055, 10, "iron")); [v(lathe([[.058, 0], [.074, .01], [.074, .06], [.058, .07]], 12, "iron").mv(-18.12, 14.9, z)) for z in (.2, 2.4, 4.6, 6.8)]; v(rbox(.30, .34, .30, .02, "iron").mv(-18.16, 14.9, 9.1))
    v(W(rbox(.62, .34, .05, .01, "limestone").mv(9.4, .75, .0))); [v(W(tube([[x, .62, .035], [x, .90, .035]], .009, 6, "iron"))) for x in np.linspace(9.16, 9.64, 6)]
    clear = lambda x, y: (np.abs(x - dx) > 1.25) | (y > 4.2); v(merge([N.ivy(W, 6.3, 15.0, .2, 9.6, 5, 3.0, mask=clear), N.ivy(W, .1, 1.3, .2, 7.0, 8, 3.0), N.ivy(Nw, 14.6, 22.6, .2, 9.6, 6, 2.6), N.ivy(Nw, .2, 3.0, .2, 6.5, 7, 2.6)]), "ivy")
    # ---- the plank door he comes out of, seven worn steps
    D = Wall([-18, DOOR + dw / 2, 0], [0, -1, 0], [-1, 0, 0]); v(D(P.reveal(0, dw, dh, .25, "limestone"))); v(D(Geo([[-.02, 0, -.26], [dw + .02, 0, -.26], [dw + .02, dh + .02, -.26], [-.02, dh + .02, -.26]], [[0, 1, 2], [0, 2, 3]], [[0, 0], [1, 0], [1, 1], [0, 1]], "black")))
    for a, b, c, d in ((-.16, 0, 0, dh + .18), (dw, dw + .16, 0, dh + .18), (0, dw, dh, dh + .18)): v(D(rbox(b - a, d - c, .10, .012, "limestone").mv((a + b) / 2, (c + d) / 2, .02)))
    d = C.plank_door(dw - .012, dh - .02); hp = [-18.02, DOOR + dw / 2 - .006, .01]; g = D(d.mv(.006, .01, -.03)); v(g, "door_out", hp)
    for i in range(7): z = -i * G / -7; w = 1.55 + .02 * i; q = rbox(.33, w, .172 + .02, .018, "limestone"); q.V[:, 2] -= .012 * np.exp(-(q.V[:, 1] / .35) ** 2) * (q.V[:, 2] > 0); v(fine(q, .4).mv(-18.02 - .30 * (i + .5), DOOR + rn.normal(0, .008), -(i + 1) * 1.2 / 7 + .085 - .01 + .172 * 0))
    for sg in (-1, 1): v(rbox(2.2, .24, .9, .03, "limestone").mv(-19.05, DOOR + sg * .92, -1.0)); v(rbox(2.3, .32, .09, .02, "limestone").mv(-19.05, DOOR + sg * .92, -.52))
    # ---- back door with stone porch and a lamp in a cage
    B = Wall([.80, 15.8, 0], [-1, 0, 0], [0, 1, 0]); v(B(P.reveal(0, 1.6, 2.6, .25, "limestone"))); leaf = P.door_leaf(1.56, 2.56, [(.14, .22, 1.42, .92), (.14, 1.10, .74, 2.40), (.82, 1.10, 1.42, 2.40)], .05); v(B(leaf.mv(.02, .01, -.20)), "door_back_out", [.78, 15.6, .01])
    v(fine(rbox(3.0, 1.9, .18, .03, "limestone"), .5).mv(0, 16.75, -.09)); [v(fine(rbox(2.4 + .5 * i, .36, 1.25 - .2 * (i + 1), .02, "limestone"), .5).mv(0, 17.86 + .32 * i, -(i + 1) * .2 - (1.25 - .2 * (i + 1)) / 2 + .0)) for i in range(5)]; v(rbox(1.62, .34, .08, .012, "limestone").mv(0, 15.68, -.045)); v(rbox(3.0, 1.9, 1.05, .02, "ashlar").mv(0, 16.75, -.72))
    for x in (-1.32, 1.32): v(lathe([[.17, 0], [.17, .12], [.125, .17], [.115, .3], [.11, 2.5], [.13, 2.56], [.17, 2.62], [.17, 2.74]], 18, "limestone").mv(x, 17.45, 0))
    v(rbox(3.2, 1.95, .16, .03, "limestone").mv(0, 16.72, 2.84)); v(sweep([(-.99, .0), (-1.06, .05), (-.95, .10)], [[-1.7, 16.7, 2.92], [1.7, 16.7, 2.92]], "limestone") if False else rbox(3.4, 2.1, .07, .02, "slate").mv(0, 16.74, 2.95))
    lp = np.array([0, 16.9, 2.42]); v(merge([tube([[0, 16.9, 2.78], [0, 16.9, 2.60]], .008, 6, "iron"), lathe([[.02, .17], [.075, .13], [.08, .12], [.0, .12]], 14, "iron").mv(*lp), *[tube([lp + [.062 * np.cos(a), .062 * np.sin(a), .12], lp + [.070 * np.cos(a), .070 * np.sin(a), .0], lp + [.03 * np.cos(a), .03 * np.sin(a), -.11]], .0035, 5, "iron") for a in np.linspace(0, 6.283, 7)[:-1]], tube([lp + [.07 * np.cos(a), .07 * np.sin(a), 0] for a in np.linspace(0, 6.283, 17)], .003, 4, "iron", caps=False)])); v(lathe([[0, -.05], [.024, -.035], [.032, 0], [.022, .04], [.012, .07]], 14, "bulb").mv(*lp), "bulb")
    # ---- just inside: the kitchen passage. One bulb is on, a row of hooks, a shelf; the far door is shut
    KX, KY0, KY1, KH = 1.45, 11.9, 15.56, 2.75
    def panel(a, b, c, d, m, t): e1 = np.linalg.norm(np.subtract(b, a)); e2 = np.linalg.norm(np.subtract(d, a)); return fine(Geo([a, b, c, d], [[0, 1, 2], [0, 2, 3]], [[0, 0], [e1 / t, 0], [e1 / t, e2 / t], [0, e2 / t]], m), .42)
    for sg in (-1, 1):
        a, b = ([KX, KY1, 0], [KX, KY0, 0]) if sg > 0 else ([-KX, KY0, 0], [-KX, KY1, 0]); up = lambda q, z: [q[0], q[1], z]; v(panel(up(a, 1.15), up(b, 1.15), up(b, KH), up(a, KH), "plaster", 2.2), "inside"); v(panel(a, b, up(b, 1.15), up(a, 1.15), "wood_raw", 1.0), "inside"); v(rbox(.03, KY1 - KY0, .07, .008, "wood_raw", "y").mv(sg * (KX - .015), (KY0 + KY1) / 2, 1.16), "inside")
    v(panel([-KX, KY0, 0], [KX, KY0, 0], [KX, KY1, 0], [-KX, KY1, 0], "marble_floor", 1.8), "inside"); v(panel([-KX, KY1, KH], [KX, KY1, KH], [KX, KY0, KH], [-KX, KY0, KH], "plaster", 2.2), "inside"); v(panel([KX, KY0, 0], [-KX, KY0, 0], [-KX, KY0, KH], [KX, KY0, KH], "plaster", 2.2), "inside")
    v(panel([-KX, KY1, 0], [-.80, KY1, 0], [-.80, KY1, KH], [-KX, KY1, KH], "plaster", 2.2), "inside"); v(panel([.80, KY1, 0], [KX, KY1, 0], [KX, KY1, KH], [.80, KY1, KH], "plaster", 2.2), "inside"); v(panel([-.80, KY1, 2.60], [.80, KY1, 2.60], [.80, KY1, KH], [-.80, KY1, KH], "plaster", 2.2), "inside")
    I = Wall([-.46, KY0, 0], [1, 0, 0], [0, 1, 0]); v(I(P.door_leaf(.92, 2.08, [(.12, .20, .80, .90), (.12, 1.06, .80, 1.94)], .045, "paint_old").mv(0, .01, .03)), "inside"); [v(rbox(a, .06, c, .008, "oak_dark").mv(x, KY0 + .03, z), "inside") for a, c, x, z in ((.11, 2.20, -.53, 1.10), (.11, 2.20, .53, 1.10), (1.17, .12, 0, 2.18))]
    v(rbox(.03, 1.5, .11, .008, "oak_dark", "y").mv(KX - .02, 13.6, 1.72), "inside")
    for k in range(6): y = 13.0 + .24 * k; v(tube(catmull([[KX - .04, y, 1.72], [KX - .09, y, 1.70], [KX - .11, y, 1.73], [KX - .115, y, 1.76]], 3), .006, 6, "iron"), "inside")
    v(rbox(.22, 1.3, .03, .006, "wood_raw", "y").mv(-KX + .12, 13.7, 1.62), "inside"); rj = np.random.default_rng(4)
    for k in range(6): r = rj.uniform(.035, .055); h = rj.uniform(.10, .19); v(lathe([[0, 0], [r, 0], [r * 1.04, h * .15], [r, h * .8], [r * .7, h], [r * .74, h + .012], [0, h + .014]], 14, "porcelain" if k % 3 else "iron").mv(-KX + .12, 13.2 + .2 * k, 1.636), "inside")
    v(tube([[0, 13.7, KH], [0, 13.7, 2.20]], .005, 6, "iron"), "inside"); v(lathe([[.02, .09], [.10, .03], [.15, -.03], [.15, -.035], [.095, .022], [0, .085]], 18, "iron").mv(0, 13.7, 2.15), "inside"); v(lathe([[0, -.055], [.026, -.035], [.032, 0], [.020, .04], [.012, .07]], 14, "bulb").mv(0, 13.7, 2.11), "bulb_in")
    # ---- the stump, chips, and what is left of the tree
    sx, sy = STUMP; sz = float(G + .04); st = N.stump(.42, .60); v(st["bark"].rot("z", 20).mv(sx, sy, sz), "stump"); v(st["top"].rot("z", 20).mv(sx, sy, sz), "stump"); ch = []
    for i in range(70): a = rn.uniform(0, 6.28); r = .5 + abs(rn.normal(0, .45)); s_ = rn.uniform(.03, .10); x, y = sx + r * np.cos(a), sy + r * np.sin(a); ch.append(rbox(s_, s_ * rn.uniform(.3, .6), .010, .003, "wood_raw").rot("x", rn.uniform(-25, 25)).rot("y", rn.uniform(-25, 25)).rot("z", rn.uniform(0, 360)).mv(x, y, float(ground(np.array([x]), np.array([y]))[0]) + .012))
    v(merge(ch))
    def log(p, q, r, seed): p, q = np.array(p, float), np.array(q, float); t = np.linspace(0, 1, 9)[:, None]; L_ = p + (q - p) * t; L_[:, 2] += .02 * np.sin(t[:, 0] * 7 + seed); g = N.limb(L_, np.full(9, r) * np.linspace(1.04, .94, 9), 18, seed, rough=.12); out = [g]; d = (q - p) / np.linalg.norm(q - p); u = np.cross(d, [0, 0, 1.]); u /= np.linalg.norm(u); w = np.cross(u, d); return out, d, u, w
    for p, q, r, sd in (([-27.2, 9.0, G + .30], [-23.9, 7.9, G + .28], .31, 3), ([-27.0, 8.2, G + .24], [-25.7, 6.9, G + .20], .22, 8), ([-26.3, 10.6, G + .20], [-25.6, 10.0, G + .2], .20, 5)):
        gs, d, u, w = log(p, q, r, sd); a = np.linspace(0, 6.283, 19)
        for e, sg in ((np.array(p, float), -1), (np.array(q, float), 1)): rim = np.array([e + (u * np.cos(b) + w * np.sin(b)) * r * .99 for b in a[:-1]]); V = np.r_[rim, [e + d * sg * .01]]; uv = np.r_[np.stack([np.cos(a[:-1]), np.sin(a[:-1])], 1) * .40 + .5, [[.52, .49]]]; f = Geo(V, [[i, (i + 1) % 18, 18] for i in range(18)], uv, "stumptop", 30); t = f.V[f.F[0]]; f = f if np.cross(t[1] - t[0], t[2] - t[0]) @ d * sg > 0 else f.flip(); gs.append(f)
        v(merge(gs))
    # ---- swing, cycle, washing line with one small shirt, wheelbarrow of leaves is left out: less is lonelier
    sw = np.array([-27.4, 15.6]); fr = []; hh = 2.35
    for s_ in (-1, 1):
        for q in (-1, 1): fr.append(tube([[sw[0] + q * .72, sw[1] + s_ * 1.02, G - .1], [sw[0] + q * .03, sw[1] + s_ * .86, G + hh]], .024, 10, "iron"))
        fr.append(tube([[sw[0] - .42, sw[1] + s_ * .955, G + .95], [sw[0] + .42, sw[1] + s_ * .955, G + .95]], .014, 8, "iron"))
    fr.append(tube([[sw[0], sw[1] - 1.05, G + hh], [sw[0], sw[1] + 1.05, G + hh]], .030, 12, "iron")); v(merge(fr)); ss = []
    for q in (-.20, .20): ss.append(tube([[0, q, 0], [0, q, -.06]], .012, 6, "iron")); ss += [tube([[(.010 if k % 2 else 0) * np.cos(a), q + (0 if k % 2 else .010) * np.cos(a), -.075 - .034 * k + .021 * np.sin(a)] for a in np.linspace(0, 6.283, 8)], .0032, 4, "iron", caps=False) for k in range(52)]
    ss.append(rbox(.20, .50, .032, .010, "wood_raw", "y").mv(0, 0, -1.86)); v(merge(ss).mv(sw[0], sw[1], G + hh - .03), "swing_y", [sw[0], sw[1], G + hh - .03])
    v(cycle().rot("x", 82).rot("z", 35).mv(-21.6, 14.6, G + .07)); po = [(-20.6, 21.6), (-14.6, 22.2)]
    for x, y in po: v(C.beam([x, y, G - .2], [x + .04, y, G + 2.15], .085, .085, int(abs(x)))); v(C.beam([x - .02, y - .42, G + 2.02], [x + .02, y + .42, G + 2.02], .06, .05, 3))
    t = np.linspace(0, 1, 15); li = lambda o: np.stack([po[0][0] + (po[1][0] - po[0][0]) * t, po[0][1] + o + (po[1][1] - po[0][1]) * t, G + 2.05 - .30 * 4 * t * (1 - t)], 1); v(merge([tube(li(o), .003, 4, "iron", caps=False) for o in (-.36, .36)]))
    u, w = np.meshgrid(np.linspace(-.5, .5, 25), np.linspace(0, 1, 17), indexing="ij"); wid = np.where(w < .22, .62, .34) ; X = u * wid; Z = -w * .46 - .03 * (np.abs(u) > .33) * (w < .22); Y = .02 * np.sin(u * 14 + w * 3) * (.3 + w) + .015 * np.sin(w * 9 + u * 5); sh = Geo(np.stack([X, Y, Z], -1), grid_faces(25, 17), np.stack([X, Z], -1) / .6, "linen", 180); q = sh.copy().flip(); q.V[:, 1] -= .002; v(merge([sh, q]).rot("z", 6), "shirt") if False else v(merge([sh, q]).rot("z", 6).mv(-18.4, 21.45, G + 1.77), "shirt", [-18.4, 21.45, G + 1.77])
    # ---- wall round the yard, trees, hedge, far things in the fog
    def ring(a, b, h, seed):
        a, b = np.array(a, float), np.array(b, float); L_ = np.linalg.norm(b - a); n = max(2, int(L_ / .8)); t = np.linspace(0, 1, n + 1); c = a + (b - a) * t[:, None]; dv = (b - a) / L_; nn = np.array([-dv[1], dv[0]]); top = h + .10 * N.fbm2(t * L_, t * 0 + seed, seed, .4, 2); zv = np.array([0, .25, .5, .75, 1.]); f = np.stack([np.c_[np.repeat(c[i][None], 5, 0) + nn * .16, G - .3 + zv * (top[i] + .3)] for i in range(n + 1)]); f[..., :2] += (nn * (.03 * N.fbm2(f[..., 0] + f[..., 1], f[..., 2], seed, 1.1, 3))[..., None]); g = Geo(f, grid_faces(n + 1, 5), np.stack([np.repeat((t * L_)[:, None], 5, 1), f[..., 2]], -1) / 2.4, "ashlar", 60); t3 = g.V[g.F]; cn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); g = g if cn[:, :2].sum(0) @ nn > 0 else g.flip(); cp = np.stack([np.stack([np.r_[c[i] + nn * o, G + top[i] + z] for o, z in ((.14, -.02), (.24, -.02), (.24, .06), (0, .13), (-.24, .06))]) for i in range(n + 1)]); k = Geo(cp, grid_faces(n + 1, 5), np.stack([np.repeat((t * L_)[:, None], 5, 1), np.repeat([[0, .1, .18, .43, .7]], n + 1, 0)], -1) / 2.4, "limestone", 40); t3 = k.V[k.F]; k = k if np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0])[:, 2].sum() > 0 else k.flip(); v(merge([g, k]), "wall"); return Wall([*b, G], [*(-dv), 0], [*nn, 0]), L_
    for a, b, h, sd in (((X1, Y1), (X0, Y1), 2.7, 2), ((X0, Y1), (X0, Y0), 2.7, 5), ((X0, Y0), (-18, Y0), 2.7, 9), ((X1, 15.8), (X1, Y1), 2.7, 12)): w_, L_ = ring(a, b, h, sd); v(N.ivy(w_, .4, L_ - .4, .3, 2.75, sd + 20, 1.5, (.8, 1.3), off=.22), "ivy")
    lf = []
    for sd, x, y, h, r, leafy in ((3, -28.9, 21.6, 12, .36, 1), (8, -20.8, 5.6, 11, .30, 0), (14, -9.6, 23.4, 12, .34, 1), (21, 1.6, 23.2, 10, .28, 0)):
        g, tp, d = N.tree(sd, h, r, 4, broken=.10 if leafy else .30, seg=11); v(g.mv(x, y, G - .02), "trees")
        if leafy and len(tp): k = np.random.default_rng(sd).permutation(len(tp))[:170]; lf.append(N.leaves_at(tp[k] + [x, y, G], d[k], sd, (.8, 1.35), 2))
    v(merge(lf), "leaf"); hg, hl = N.hedge([(-30.2, 18.6), (-26.4, 20.4), (-24.6, 24.2)], 1.7, .9, 4, 13, G); h2, l2 = N.hedge([(-12.4, 21.3), (-3.2, 21.4)], 1.2, .8, 6, 13, G); v(merge([hg, h2]), "hedge"); v(merge([hl, l2]), "leaf")
    # grass: thick away from the path, none on stone
    p = np.stack([rn.uniform(X0 + .4, X1 - .3, 9000), rn.uniform(Y0 + .4, Y1 - .4, 9000)], 1); d = dist(p[:, 0], p[:, 1]); near = np.exp(-(d / 5.0) ** 2); ok = (d > .42 + .3 * N.fbm2(p[:, 0], p[:, 1], 5, .8, 2)) & (N.fbm2(p[:, 0], p[:, 1], 8, .35, 3) + .55 * near > rn.uniform(-.2, .75, len(p))) & ~((p[:, 0] > -18.25) & (p[:, 1] < 16.0)) & (np.hypot(p[:, 0] - sx, p[:, 1] - sy) > .52) & ~((p[:, 0] > -20.6) & (np.abs(p[:, 1] - DOOR) < 1.1)) & ~((np.abs(p[:, 0]) < 1.9) & (p[:, 1] < 19.4)); p = p[ok]; gr = [np.c_[p, ground(p[:, 0], p[:, 1])]]
    a = rn.uniform(0, 6.28, 34); gr.append(np.c_[sx + .53 * np.cos(a), sy + .53 * np.sin(a), np.full(34, G + .05)]); q = np.r_[np.stack([np.full(60, -18.22), rn.uniform(4.2, 15.6, 60)], 1), np.stack([rn.uniform(-17.8, 3, 90), np.full(90, 16.0)], 1)]; q = q[~((np.abs(q[:, 1] - DOOR) < 1.2) & (q[:, 0] < -18)) & ~(np.abs(q[:, 0]) < 1.7)]; gr.append(np.c_[q, ground(q[:, 0], q[:, 1])]); gr = np.concatenate(gr); print("  tufts", len(gr)); v(N.tufts(gr, 5, (.20, .52)), "grass")
    far = []; k = 26; a = np.linspace(-.2, 3.6, k); c = np.array([-12, 8.]); R0 = rn.uniform(27, 34, k); pos = np.stack([c[0] + R0 * np.cos(a), c[1] + R0 * np.sin(a)], 1); s_ = rn.uniform(9, 14, k); tg = np.stack([-np.sin(a), np.cos(a), 0 * a], 1); v(N.cards(np.c_[pos, np.full(k, G - .3)], tg * (s_ * .55)[:, None], np.stack([0 * s_, 0 * s_, s_], 1), rn.integers(0, 4, k), 2, 2, "treecard"), "far")
    cr = np.array([-37.5, 27.5]); v(merge([lathe([[3.6, 3.0], [3.7, 3.3], [3.5, 3.45], [1.2, 5.2], [.25, 6.2], [.10, 6.9], [0, 7.3]], 16, "iron").mv(cr[0], cr[1], G), lathe([[.35, 0], [.35, 3.4]], 10, "iron").mv(cr[0], cr[1], G)]), "far_carousel")
    # ---- light and data
    R.light("point", [0, 16.9, 2.40], 34, 0, r=.04); x_, z_ = wn[6][0], wn[6][1]; gp = Nw(Geo([[x_, z_ + 1.0, .15]], [[0, 0, 0]], [[0, 0]])).V[0]; R.light("area", gp.tolist(), 40, 1, dir=[0, 1, -.15], size=(1.1, 2.0)); R.light("world", None, .20, 2); R.light("sun", [0, 0, 60], .30, 2, dir=[-.42, -.50, -.75], angle=.12); R.light("sun", [0, 0, 60], 2.4, 3, dir=[.45, -.55, -.70], angle=.35); R.light("world", None, .55, 3)
    R.light("point", [0, 13.7, 2.07], 30, 4, r=.04); R.block += [O.box(-17.7, -1.6, -1.4, 15.5, G, O.EAVES), O.box(1.6, 7.6, -1.4, 15.5, G, O.EAVES), O.box(-1.7, 1.7, -1.4, 11.7, G, O.EAVES), O.box(-1.7, 1.7, 11.6, 15.5, 2.9, O.EAVES)]
    b_ = lambda x0, y0, x1, y1, z0=G - 1, z1=4., **k: dict(b=[round(float(q), 3) for q in (x0, y0, x1, y1)], z=[z0, z1], **k)
    R.meta.update(col=[b_(-18.05, -2, 8, DOOR - .49, ), b_(-18.05, DOOR + .49, -.80, 15.85) if False else b_(-18.05, DOOR + .49, -1.45, 15.85), b_(-1.6, 15.5, -.78, 15.85), b_(.78, 15.5, 1.6, 15.85), b_(1.45, 11, 8, 15.85), b_(-1.5, 11, 1.5, 11.92), b_(-17.9, DOOR - .6, -17.6, DOOR + .6, id="door_out"), b_(-20.2, DOOR - 1.05, -18, DOOR - .78, G - 1, .8), b_(-20.2, DOOR + .78, -18, DOOR + 1.05, G - 1, .8), b_(X0 - .5, Y0 - .5, X0 + .25, Y1 + .5), b_(X0 - .5, Y1 - .25, X1 + .5, Y1 + .5), b_(X1 - .25, 15.8, X1 + .5, Y1 + .5), b_(X0 - .5, Y0 - .5, -18, Y0 + .25), b_(-.85, 15.55, .85, 15.85, id="door_back_out"), dict(c=[sx, sy, .46], z=[G - 1, .2], id="stump"), dict(s=[-27.2, 9.0, -23.9, 7.9], t=.6, z=[G - 1, .0]), dict(s=[-27.0, 8.2, -25.7, 6.9], t=.45, z=[G - 1, .0]), dict(s=[-30.2, 18.6, -26.4, 20.4], t=1.0, z=[G - 1, 1.]), dict(s=[-26.4, 20.4, -24.6, 24.2], t=1.0, z=[G - 1, 1.]), dict(s=[-12.4, 21.3, -3.2, 21.4], t=.95, z=[G - 1, .6]), b_(-28.3, 14.4, -26.5, 16.8, G - 1, 1.2, id="swing"), *[dict(c=[x, y, r * 1.5], z=[G - 1, 3.]) for x, y, r in ((-28.9, 21.6, .36), (-20.8, 5.6, .30), (-9.6, 23.4, .34), (1.6, 23.2, .28))], *[dict(c=[x, 17.45, .2], z=[G - 1, 3.]) for x in (-1.32, 1.32)], b_(-1.55, 15.8, -1.4, 17.7, G - 1, .5), b_(1.4, 15.8, 1.55, 17.7, G - 1, .5)],
        floor=[dict(b=[X0, Y0, X1, Y1], z=G, m="grass"), dict(b=[-23.2, 10.0, -20.1, 11.6], z=G, m="stone"), dict(b=[-20.12, DOOR - .78, -18.02, DOOR + .78], z0=G, z1=0., ax="x", m="stone"), dict(b=[-18.3, DOOR - .5, -17.6, DOOR + .5], z=0., m="stone"), dict(b=[-1.5, 15.7, 1.5, 17.7], z=0., m="stone"), dict(b=[-1.5, 11.9, 1.5, 15.7], z=0., m="marble"), dict(b=[-1.9, 17.68, 1.9, 19.3], z0=0., z1=G, ax="y", m="stone")],
        pt=dict(out=[-18.5, DOOR, 0, 270], stump=[sx + .95, sy - .15, G, 280], axe=[sx + .03, sy - .02, sz + .60, 0], swing=[sw[0], sw[1], G + .5, 0], back_door=[0, 16.6, 0, 180], inside=[0, 14.6, 0, 180], bulb_in=[0, 13.7, 2.1, 0], shirt=[-18.4, 21.45, G + 1.6, 0], corner=[-20.0, 18.4, G, 90]), eye=[-21.5, 14.5, .6], cap=[1, 1, 1, .15, 1], levels=[1, 1, 1, 0, 0], probe_at=[[x, y, G + h] for x, y in ((-22.5, 11.2), (-24.2, 13.3), (-22.5, 16.5), (-19, 18.6), (-14, 19), (-8, 19), (-2.5, 18.9), (0, 18)) for h in (.4, 1.6)] + [[0, 16.8, 1.4], [0, 14.6, 1.4], [0, 13, 1.5], [-18.6, 10.65, 1.4]])
    return R


if __name__ == "__main__":
    import house as H
    H.main(make)
