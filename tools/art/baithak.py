"""python baithak.py baithak_a|baithak_b OUTDIR [--quick|--mid]   the big living room behind the double door of the hallway: 10 x 13 m, two storeys high.
a: arrival and loop 1, everything new and lit. b: loop 2 on: dead lights, dust sheets, broken slats. House frame. Groups: 0 cove and spots, 1 chandelier, 2 lamps, 3 TV, 4 windows, 5 fire"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import props as P, props_bedroom as B, house as H, lux as X, room as RM
RM.ALB.update(plaster_w=.62, brass_p=.35, lacquer=.02, crystal=.6, led=.6, bulb0=.6, bulb1=.6, bulb2=.6, drape=.10, boucle=.45, leather_t=.10, steel_b=.03, ivory=.5, tea=.08, bottle_g=.05, bottle_a=.08, bottle_c=.3, tv_screen=.01, gasflame=.1)
TILE.update(plaster_w=2.0, marble_black=2.6)
X0, X1, L, Z, GX, GZ = 2.2, 12.2, 13.0, 6.8, 4.5, 3.25                                      # room, gallery edge, gallery underside
TV = (7.2, 13.0 - .115, 2.02, 2.30, 1.294)                                                  # centre x, plane y, centre z, w, h
fl = lambda g, c: g.chart(c, lambda V: V[:, :2])


def slats(R, W, a, b, h0, h1, gaps=(), pitch=.068, w=.040, d=.028, mat="wood_dark", broken=0.0, seed=0, z=0.0):
    """upright oak slats on a black wall"""
    n = int((b - a) / pitch); gs = []; rn = np.random.default_rng(seed); q = quad([a, h0, .002 + z], [b, h0, .002 + z], [b, h1, .002 + z], [a, h1, .002 + z], "black", max(1, int((b - a) / .5)), 8); R.vert(W(q)); k = max(3, int((h1 - h0) / .42))
    for i in range(n):
        x = a + (i + .5) * (b - a) / n; lo, hi = h0, h1
        if any(g0 < x < g1 for g0, g1 in gaps): continue
        if rn.random() < broken:
            if rn.random() < .5: continue
            lo = h0 + rn.uniform(.2, .8) * (h1 - h0) if rn.random() < .5 else lo; hi = hi if lo > h0 else h0 + rn.uniform(.3, .9) * (h1 - h0)
        y = np.linspace(lo, hi, k + 1); p = np.array([[-w / 2, 0], [-w / 2, d - .004], [-w / 2 + .004, d], [w / 2 - .004, d], [w / 2, d - .004], [w / 2, 0]]); V = np.stack([np.stack([np.full(k + 1, x + u), y, np.full(k + 1, v + z)], -1) for u, v in p], 0); o = rn.random(2) * 3
        gs.append(Geo(V, grid_faces(6, k + 1), np.stack([np.repeat(np.array([[0], [.024], [.028], [.064], [.068], [.092]]), k + 1, 1) + o[0], np.repeat(y[None], 6, 0) + o[1]], -1), mat, 40))
    return W(merge(gs))


def window(w, h, sill=.08):
    """steel and glass, three lights, one transom. Wall frame"""
    gs = []; t = .055; bx = lambda x0, x1, y0, y1, d=.09, m="steel_b": rbox(x1 - x0, y1 - y0, d, .004, m, "y").mv((x0 + x1) / 2, (y0 + y1) / 2, -d / 2 - .06)
    gs += [bx(0, t, 0, h), bx(w - t, w, 0, h), bx(0, w, 0, t), bx(0, w, h - t, h), bx(0, w, h * .70 - t / 2, h * .70 + t / 2)] + [bx(w * k / 3 - t / 2, w * k / 3 + t / 2, 0, h) for k in (1, 2)]
    gs += [quad([0, 0, -.30], [0, 0, 0], [0, h, 0], [0, h, -.30], "plaster_w", 1, 10), quad([w, 0, 0], [w, 0, -.30], [w, h, -.30], [w, h, 0], "plaster_w", 1, 10), quad([0, h, 0], [w, h, 0], [w, h, -.30], [0, h, -.30], "plaster_w", 8, 1), rbox(w, .035, .42, .006, "marble_black", "x").mv(w / 2, -.012, -.10)]
    return fine(merge(gs), .9), quad([t, t, -.10], [w - t, t, -.10], [w - t, h - t, -.10], [t, h - t, -.10], "glass", 6, 10)


def baithak(state):
    b = state == "b"; R = Room("baithak_" + state, 2048); rn = np.random.default_rng(11); D = X1 - X0; gs = []
    N, S = Wall([X0, L, 0], [1, 0, 0], [0, -1, 0]), Wall([X1, 0, 0], [-1, 0, 0], [0, 1, 0]); W, E = Wall([X0, 0, 0], [0, 1, 0], [1, 0, 0]), Wall([X1, L, 0], [0, -1, 0], [-1, 0, 0])
    door = (2.3, 3.7, 0, 2.4); PW = "plaster+lath" if b else "plaster_w"
    # ---- shell
    R.lmap(fl(quad([X0, 0, 0], [X1, 0, 0], [X1, L, 0], [X0, L, 0], "marble", 10, 13), 0))
    for i in range(1, 7): x = X0 + i * D / 7; R.vert(fine(rbox(.008, L, .003, .0008, "brass_p", "y").mv(x, L / 2, .0012), .7))
    for j in range(1, 9): y = j * L / 9; R.vert(fine(rbox(D, .008, .003, .0008, "brass_p", "x").mv(X0 + D / 2, y, .0012), .7))
    wn = [(D - 9.55, D - 6.95), (D - 6.45, D - 3.85), (D - 3.35, D - .75)]; wn = [(X1 - x1, X1 - x0) for x0, x1 in ((4.95, 7.15), (7.40, 9.60), (9.85, 12.05))]; WH = 5.35
    H.field(R, S, 1, D, 0, Z, [(q0, q1, .08, WH) for q0, q1 in wn], PW)
    H.field(R, W, 2, L, GZ + .35, Z, [], "damask_red" if b else "damask_cream"); H.field(R, W, 2, L, 2.95, GZ, [], "oak_dark")
    k = .155
    for a, c, sd in ((0, door[0] - k, 1), (door[1] + k, L, 2)): H.wainscot(R, W, 2, a, c, h=2.95, seed=sd, ends=(False, False))
    H.field(R, W, 2, L, 2.4, 2.95, [(0, door[0] - k, 0, 9), (door[1] + k, L, 0, 9)], "oak_dark")
    H.field(R, E, 3, L, 0, Z, [], PW); c_ = TV[0] - X0; H.field(R, N, 4, D, 0, Z, [(c_ - 1.30, c_ + 1.30, .34, .80)], PW)
    # ---- north: black marble chimney breast with the TV, slats on both sides
    s0, s1 = TV[0] - X0 - 2.25, TV[0] - X0 + 2.25; dp = .11; fz = (.34, .80, 1.30); R.lmap(N(merge([quad([s0, 0, dp], [s1, 0, dp], [s1, fz[0], dp], [s0, fz[0], dp], "marble_black", 6, 1), quad([s0, fz[1], dp], [s1, fz[1], dp], [s1, Z - .5, dp], [s0, Z - .5, dp], "marble_black", 6, 8)] + [quad([x0, fz[0], dp], [x1, fz[0], dp], [x1, fz[1], dp], [x0, fz[1], dp], "marble_black") for x0, x1 in ((s0, (s0 + s1) / 2 - fz[2]), ((s0 + s1) / 2 + fz[2], s1))]).chart(5, lambda V: V[:, :2])))
    c = (s0 + s1) / 2; gs += [N(quad([s0, 0, 0], [s0, 0, dp], [s0, Z - .5, dp], [s0, Z - .5, 0], "marble_black", 1, 12)), N(quad([s1, 0, dp], [s1, 0, 0], [s1, Z - .5, 0], [s1, Z - .5, dp], "marble_black", 1, 12))]
    for s in (-1, 1): gs.append(N(rbox(.012, Z - .5, .016, .003, "led" if not b else "ledoff", "y").mv(c + s * 2.275, (Z - .5) / 2, .03)))
    # fire slot: 2.6 m wide, black inside, pebbles and a burner
    q0, q1 = c - fz[2], c + fz[2]; dd = -.24; gs += [N(g) for g in (quad([q0, fz[0], dp], [q1, fz[0], dp], [q1, fz[0], dd], [q0, fz[0], dd], "black", 12, 2), quad([q0, fz[1], dd], [q1, fz[1], dd], [q1, fz[1], dp], [q0, fz[1], dp], "black", 12, 2), quad([q0, fz[0], dd], [q1, fz[0], dd], [q1, fz[1], dd], [q0, fz[1], dd], "black", 12, 2), quad([q0, fz[0], dd], [q0, fz[0], dp], [q0, fz[1], dp], [q0, fz[1], dd], "black", 2, 2), quad([q1, fz[0], dp], [q1, fz[0], dd], [q1, fz[1], dd], [q1, fz[1], dp], "black", 2, 2))]
    fr = np.array([[q0, fz[0]], [q1, fz[0]], [q1, fz[1]], [q0, fz[1]]]); 
    for i in range(4): a_, b_ = fr[i], fr[(i + 1) % 4]; m = (a_ + b_) / 2; l = np.abs(b_ - a_).max(); gs.append(N(fine(rbox(l + .05 if i % 2 == 0 else .025, .025 if i % 2 == 0 else l + .0, .020, .003, "brass_p", "x" if i % 2 == 0 else "y").mv(m[0], m[1], dp + .008), .3)))
    for i in range(110): r = rn.uniform(.020, .040); g = lathe([[0, -.6], [.7, -.45], [1, 0], [.7, .45], [0, .6]], 6, "pebble").sc(r).rot("z", rn.uniform(0, 90)).rot("x", rn.uniform(-20, 20)).rot("y", rn.uniform(-20, 20)); gs.append(N(g.mv(rn.uniform(q0 + .04, q1 - .04), fz[0] + .018 + rn.uniform(0, .02), rn.uniform(dd + .05, dp - .06))))
    br = .16 if b else 0; R.vert(slats(R, N, .02, s0 - .06, .10, Z - .5, broken=br, seed=1), "slats_n"); R.vert(slats(R, N, s1 + .06, D - .02, .10, Z - .5, broken=br, seed=2), "slats_n"); R.lmap(N(merge([quad([x0, 0, .032], [x1, 0, .032], [x1, .10, .032], [x0, .10, .032], "wood_dark") for x0, x1 in ((0, s0), (s1, D))]).chart(4, lambda V: V[:, :2])))
    # TV: gilded frame, dark glass, sound bar, socket low on the right
    tx, tz = TV[0] - X0, TV[2]; fw = P.picture_frame(TV[3], TV[4], 1, step=.034, seed=5); o = N(Geo([[tx, tz, dp + .02]], [[0, 0, 0]], [[0, 0]])).V[0]; R.vert(N(fw.mv(tx, tz, dp + .012)), "tv_frame", o); w2, h2 = TV[3] / 2 + .012, TV[4] / 2 + .012
    sc = quad([tx - w2, tz - h2, dp + .028], [tx + w2, tz - h2, dp + .028], [tx + w2, tz + h2, dp + .028], [tx - w2, tz + h2, dp + .028], "tv_screen", 24, 14); sc.UV = np.stack([(sc.V[:, 0] - tx) / (2 * w2) + .5, (sc.V[:, 1] - tz) / (2 * h2) + .5], -1); R.vert(N(sc), "tv_screen", o); gs.append(N(fine(rbox(2 * w2 + .05, 2 * h2 + .05, .02, .004, "plastic").mv(tx, tz, dp + .010), .5)))
    gs.append(N(X.puff(1.25, .075, .085, .03, "plastic", 5, .1).mv(tx, 1.13, dp + .055))); px = s1 + .42; gs += [N(rbox(.15, .09, .012, .004, "porcelain").mv(px, .34, .040)), N(rbox(.055, .055, .006, .002, "plastic").mv(px - .032, .34, .048))]
    pl = merge([rbox(.050, .050, .040, .010, "plastic").mv(px - .032, .34, .072)]); R.vert(N(pl), "plug", N(Geo([[px - .032, .34, .052]], [[0, 0, 0]], [[0, 0]])).V[0]); cb = tube(catmull([[px - .032, .33, .09], [px - .04, .20, .12], [px - .20, .035, .14], [s1 - .10, .015, .19], [s1 - .5, .012, .17], [s1 - .62, .06, dp + .02], [s1 - .62, .5, dp + .008]], 9), .0055, 6, "plastic", caps=False); gs.append(N(cb))
    pass
    # ---- south: three steel windows, drapes
    for i, (q0_, q1_) in enumerate(wn): fr_, gl = window(q1_ - q0_, WH - .08); R.vert(S(fr_.mv(q0_, .08, 0)), "windows"); R.vert(S(gl.mv(q0_, .08, 0)), "win_glass")
    rod = tube([[.10, WH + .20, .16], [D - 2.4, WH + .20, .16]], .018, 10, "brass_p"); gs.append(S(rod))
    for i, x in enumerate((.06, 2.30, 4.75, 7.12)): R.vert(S(X.curtain(.52 if i in (0, 3) else .34, WH + .17, 6 if i in (0, 3) else 4, seed=i, torn=(.0, .32, .1, .5)[i] if b else 0).mv(x + (.0 if i else .0), .015, .09)), "drapes")
    # ---- east: bar in front of a lit shelf wall
    by0, by1 = 3.0, 6.6; e0, e1 = L - by1 - .35, L - by0 + .35; R.lmap(E(quad([e0, 0, .06], [e1, 0, .06], [e1, 3.1, .06], [e0, 3.1, .06], "marble_black", 5, 4).chart(6, lambda V: V[:, :2]))); gs += [E(quad([e0, 0, 0], [e0, 0, .06], [e0, 3.1, .06], [e0, 3.1, 0], "marble_black", 1, 5)), E(quad([e1, 0, .06], [e1, 0, 0], [e1, 3.1, 0], [e1, 3.1, .06], "marble_black", 1, 5)), E(quad([e0, 3.1, .06], [e1, 3.1, .06], [e1, 3.1, 0], [e0, 3.1, 0], "marble_black", 5, 1))]
    n = 0
    for z in (1.28, 1.74, 2.20, 2.66):
        gs.append(E(fine(rbox(e1 - e0 - .3, .025, .24, .004, "wood_dark", "x").mv((e0 + e1) / 2, z, .18), .25))); gs.append(E(fine(rbox(e1 - e0 - .36, .008, .010, .002, "led" if not b else "ledoff", "x").mv((e0 + e1) / 2, z - .020, .075), .4)))
        if z > 2.5: continue
        x = e0 + .25
        while x < e1 - .25:
            if b and rn.random() < .45: x += .1; continue
            if rn.random() < .72: g = X.bottle(n, rn.uniform(.26, .34)); x += .105
            else: g = X.goblet(); x += .092
            n += 1; gs.append(E(g.rot("x", -90).mv(x, z + .013, .18 + rn.uniform(-.03, .03))))
    gs.append(E(fine(rbox(e1 - e0 - .2, .92, .50, .01, "wood_dark", "x").mv((e0 + e1) / 2, .46, .32), .3))); gs.append(E(fine(rbox(e1 - e0 - .16, .035, .54, .008, "marble_black", "x").mv((e0 + e1) / 2, .94, .33), .3)))
    bx = 10.75; fr1 = Wall([bx - .30, by1, 0], [0, -1, 0], [-1, 0, 0]); BL = by1 - by0; R.vert(slats(R, fr1, .0, BL, .10, 1.03, seed=5, broken=br * .6), "bar"); gs += [fine(X.box(bx - .30, bx + .30, by0, by1, .0, 1.04, "wood_dark", .004, "y"), .3), fine(X.box(bx - .42, bx + .36, by0 - .06, by1 + .06, 1.05, 1.11, "marble", .010, "y"), .22), fine(X.box(bx - .345, bx - .33, by0 + .05, by1 - .05, 1.030, 1.042, "led" if not b else "ledoff", .002, "y"), .4)]
    for i, y in enumerate(np.linspace(by0 + .45, by1 - .45, 4)): g = X.stool().rot("z", -90 + rn.uniform(-12, 12)); g = g.rot("x", 90).mv(0, 0, .2) if b and i == 1 else g; R.vert(g.mv(bx - .78, y, 0), "bar")
    for i, y in enumerate((by0 + .6, by0 + 1.8, by0 + 3.0)): z = 2.05 + .16 * (i % 2); gs += [tube([[bx, y, z + .10], [bx, y, Z - .02]], .003, 5, "plastic", caps=False), lathe([[0, 0], [.018, 0], [.02, .05], [0, .06]], 12, "brass_p").mv(bx, y, z + .07)]; R.vert(lathe([[0, -.09], [.03, -.082], [.056, -.05], [.062, -.015], [.045, .03], [.02, .068], [0, .07]], 18, "bulb2").mv(bx, y, z), "bulbs2")
    prof = np.array([[0, 0], [.004, .012], [.016, .018], [.026, .012], [.032, .020], [.044, .016], [.050, 0]])
    for a_, b_, h0_, h1_ in ((.35, 1.95, .35, 5.9), (2.15, 4.65, .35, 1.15), (2.15, 4.65, 3.95, 5.9), (4.95 + .9, 9.9 + .45, 3.45, 5.9), (10.6, 12.6, .35, 5.9)):
        pt_ = np.array([[a_, h0_], [b_, h0_], [b_, h1_], [a_, h1_]]); pt_ = np.concatenate([np.linspace(pt_[i], pt_[(i + 1) % 4], max(2, int(np.abs(pt_[(i + 1) % 4] - pt_[i]).max() / .5)) + 1)[:-1] for i in range(4)]); m_ = sweep(prof, np.c_[pt_, np.zeros(len(pt_))], "plaster_w", up=(0, 0, 1), closed=True); gs.append(E(X.tufted_check(m_, np.array([(a_ + b_) / 2, (h0_ + h1_) / 2, -5.]))))
    for y_ in (1.15, 11.6):                                                                    # long brass wall lamps in the two tall panels
        gs += [E(rbox(.09, 1.10, .018, .006, "brass_p", "y").mv(y_, 2.35, .012)), E(lathe([[0, 0], [.022, 0], [.022, .92], [0, .92]], 14, "led" if not b else "ledoff").mv(0, 0, 0).rot("x", -90).mv(y_, 1.89, .062)), E(lathe([[0, 0], [.03, 0], [.03, .02], [0, .02]], 14, "brass_p").rot("x", -90).mv(y_, 1.87, .062)), E(lathe([[0, 0], [.03, 0], [.03, .02], [0, .02]], 14, "brass_p").rot("x", -90).mv(y_, 2.81, .062))]
        if not b: R.light("point", E(Geo([[y_, 2.35, .12]], [[0, 0, 0]], [[0, 0]])).V[0], 9, 0, r=.05)
    # ---- west: gallery on marble columns, glass and brass railing
    R.lmap(fl(quad([X0, 0, GZ + .0], [X0, L, GZ], [GX, L, GZ], [GX, 0, GZ], "plaster_w", 8, 3), 7)); R.lmap(quad([GX, 0, GZ], [GX, L, GZ], [GX, L, GZ + .36], [GX, 0, GZ + .36], "marble_black", 12, 1).chart(8, lambda V: V[:, 1:])); R.lmap(fl(quad([X0, 0, GZ + .35], [GX, 0, GZ + .35], [GX, L, GZ + .35], [X0, L, GZ + .35], "oak_floor", 3, 8), 9))
    gs.append(fine(X.box(GX - .02, GX + .025, 0, L, GZ + .335, GZ + .37, "brass_p", .004, "y"), .5)); gs.append(tube([[GX - .06, y, GZ + 1.40] for y in np.linspace(.02, L - .02, 30)], .024, 10, "brass_p")); 
    for y in np.linspace(.4, L - .4, 13): gs.append(lathe([[0, 0], [.03, 0], [.03, .012], [.013, .02], [.013, 1.02], [.02, 1.03], [.02, 1.05], [0, 1.05]], 10, "brass_p").mv(GX - .06, y, GZ + .35))
    R.vert(quad([GX - .06, .1, GZ + .45], [GX - .06, L - .1, GZ + .45], [GX - .06, L - .1, GZ + 1.32], [GX - .06, .1, GZ + 1.32], "glass", 24, 2), "rail_glass")
    for y in (1.25, 5.1, 8.95, 12.4):
        sh = [[0, 0], [.21, 0], [.21, .06], [.19, .075], [.195, .10], [.175, .12], [.165, .14], *[[.160 - .018 * t, .14 + t * (GZ - .30)] for t in np.linspace(0, 1, 8)], [.155, GZ - .15], [.16, GZ - .13], [.185, GZ - .10], [.20, GZ - .06], [.21, GZ - .05], [.21, GZ]]; g = lathe(sh, 36, "marble"); g.UV = np.stack([np.arctan2(g.V[:, 1], g.V[:, 0]) * .16 / 1.5 + y, g.V[:, 2] / 1.5], -1); gs.append(g.mv(GX - .22, y, 0)); gs += [lathe([[.176, .125], [.182, .132], [.176, .140]], 36, "brass_p").mv(GX - .22, y, 0), lathe([[.150, GZ - .165], [.166, GZ - .155], [.150, GZ - .145]], 36, "brass_p").mv(GX - .22, y, 0)]
    for y in (1.6, 4.2, 6.9, 9.6): fr_ = P.picture_frame(.95, 1.25, 1, step=.09, seed=int(y * 10)); gs.append(W(fr_.mv(y, 5.35, .01))); q = quad([y - .48, 5.35 - .63, .016], [y + .48, 5.35 - .63, .016], [y + .48, 5.35 + .63, .016], [y - .48, 5.35 + .63, .016], "art_gold", 4, 5); q.UV = np.stack([(q.V[:, 0] - y) / 1.3 + y * .37, (q.V[:, 1] - 5.35) / 1.3 + .5], -1); gs.append(W(q))
    # door casing (the leaves belong to the hall; here is their inner face)
    R.vert(W(P.casing(door[0], door[1], 2.4))); hw = Wall([1.9, 6., 0], [0, -1, 0], [-1, 0, 0]); w = 1.4
    for s in (0, 1):                                                                           # hinges on the far sides, they swing in here
        o_ = [6. - door[1] + .002 if s == 0 else 6. - door[0] - .002, .006, -.2765]; lf = P.door_leaf(w / 2 - .003, 2.39, P.two_panel(w / 2, 2.4), handle="right", off=(s * .4 + .7, .2)); lf = lf if s == 0 else lf.sc(-1, 1, 1); lf.keep(lf.V[lf.F][:, :, 2].mean(1) < .010); R.vert(hw(fine(lf, .25).mv(*o_)), f"door_in_{'lr'[s]}", hw(Geo([o_], [[0, 0, 0]], [[0, 0]])).V[0])
    # ---- ceiling: a tray with a hidden light strip
    c0, c1, d0, d1 = GX + .55, X1 - .8, 1.2, L - 1.1; zt = Z - .30; R.lmap(fl(merge([quad([x1, y0, zt], [x0, y0, zt], [x0, y1, zt], [x1, y1, zt], PW, max(1, int((x1 - x0) / 1.2)), max(1, int((y1 - y0) / 1.2))) for x0, x1, y0, y1 in ((X0, X1, 0, d0), (X0, X1, d1, L), (X0, c0, d0, d1), (c1, X1, d0, d1))]), 10)); R.lmap(fl(quad([c1 + .25, d0 - .25, Z], [c0 - .25, d0 - .25, Z], [c0 - .25, d1 + .25, Z], [c1 + .25, d1 + .25, Z], PW, 6, 9), 11))
    r0, r1, s0_, s1_ = c0 - .25, c1 + .25, d0 - .25, d1 + .25; R.vert(merge([quad([r0, s0_, zt], [r1, s0_, zt], [r1, s0_, Z], [r0, s0_, Z], "plaster_w", 12, 1).flip(), quad([r1, s1_, zt], [r0, s1_, zt], [r0, s1_, Z], [r1, s1_, Z], "plaster_w", 12, 1).flip(), quad([r1, s0_, zt], [r1, s1_, zt], [r1, s1_, Z], [r1, s0_, Z], "plaster_w", 16, 1).flip(), quad([r0, s1_, zt], [r0, s0_, zt], [r0, s0_, Z], [r0, s1_, Z], "plaster_w", 16, 1).flip()]), "fix_up")   # outer side of the tray
    lip = np.array([[c0, d0], [c1, d0], [c1, d1], [c0, d1]]); pth = np.concatenate([np.linspace(lip[i], lip[(i + 1) % 4], 12)[:-1] for i in range(4)]); g = sweep(np.array([[0, 0], [0, -.03], [-.05, -.03], [-.05, .0], [-.04, .07], [.0, .08], [0, .0]]), np.c_[pth, np.full(len(pth), zt)], "plaster_w", up=(0, 0, 1), closed=True); gs += [g, g.copy().flip()]
    for x, y in [(x, y) for x in (c0 - .3, c1 + .4) for y in np.linspace(1.6, L - 1.6, 6)] + [(x, y) for x in (6.4, 8.0, 9.6) for y in (.6, L - .55)] + [(3.35, y) for y in (3.0, 6.9, 10.8)]: z = GZ if x < GX and (x, y) in [(3.35, q) for q in (3.0, 6.9, 10.8)] else zt; gs += [lathe([[.052, 0], [.058, -.004], [.046, -.008], [.040, .0]], 20, "brass_p").mv(x, y, z), lathe([[.040, -.003], [0, -.003]], 14, "led" if not b else "ledoff").mv(x, y, z)]
    # ---- chandelier
    cx, cy = 7.2, 7.35; m1, cr, pt = X.crystal_chandelier(.95, 3, 1.75, .62, broken=.35 if b else 0, seed=2); org = [cx, cy, Z]
    for g, nn in ((m1, "chandelier"), (cr, "crystals")): g = g.rot("x", 5).rot("y", -7) if b else g; R.vert(g.mv(*org), nn, org)
    # ---- the seats
    rug = quad([-2.7, -2.0, .012], [2.7, -2.0, .012], [2.7, 2.0, .012], [-2.7, 2.0, .012], "rug_m", 18, 14); rug.UV = np.stack([rug.V[:, 0] / 5.4 + .5, rug.V[:, 1] / 4 + .5], -1); R.lmap(fl(rug.rot("z", 0 if not b else 3).mv(7.2, 9.35, 0), 12)); ed = [[-2.7, -2], [2.7, -2], [2.7, 2], [-2.7, 2], [-2.7, -2]]; ed = np.concatenate([np.linspace(ed[i], ed[i + 1], 14)[:-1] for i in range(4)] + [np.array([[-2.7, -2.]])]); gs.append(tube(np.c_[ed, np.full(len(ed), .006)], .008, 6, "rug_m", caps=False).rot("z", 0 if not b else 3).mv(7.2, 9.35, 0))
    R.vert(X.sofa(3.3, 1.06, 3, seed=1).rot("z", 180).mv(7.2, 7.55, 0), "sofa")
    if not b:
        R.vert(X.sofa(2.3, 1.02, 2, seed=9).rot("z", -90).mv(10.35, 9.55, 0), "sofa2"); R.vert(X.wingchair(seed=5).rot("z", 68).mv(5.05, 10.25, 0), "wing1"); R.vert(X.wingchair(seed=6).rot("z", 112).mv(5.0, 8.75, 0), "wing2")
    else:
        R.vert(X.sofa_sheet().rot("z", -90).mv(10.35, 9.55, 0), "sheet_sofa"); R.vert(X.seated_sheet().rot("z", 68).mv(5.05, 10.25, 0), "sheet_man", [5.05, 10.25, 0]); R.vert(X.wingchair(seed=6).rot("y", 84).mv(-.35, 0, .40).rot("z", 100).mv(5.2, 8.55, 0), "wing2")
    R.vert(X.oval_table().mv(7.2, 9.5, 0), "table"); tray, cup = X.teaset(); R.vert(tray.rot("z", 20).mv(7.45, 9.50, .40), "teaset"); R.vert(cup.mv(7.02, 9.30, .408), "cup", [7.02, 9.30, .40]); R.vert(X.remote().rot("z", 24).mv(7.24, 9.17, .400), "remote", [7.24, 9.17, .40])
    if not b: R.vert(P.vase(.26).mv(6.62, 9.58, .40), "table"); R.vert(P.bouquet(seed=8).mv(6.62, 9.58, .658), "table"); R.vert(merge([rbox(.30, .22, .035, .003, "leather_t").rot("z", 8).mv(6.80, 9.86, .418), rbox(.27, .20, .028, .003, "linen").rot("z", -4).mv(6.80, 9.86, .450)]), "table")
    # console behind the sofa with two lamps
    gs += [fine(X.box(5.75, 8.65, 6.62, 6.96, .74, .79, "marble_black", .008, "x"), .25)] + [X.box(x - .02, x + .02, y - .02, y + .02, 0, .74, "brass_p", .003) for x in (5.82, 8.58) for y in (6.68, 6.90)] + [X.box(5.82, 8.58, 6.78, 6.80, .10, .12, "brass_p", .003, "x")]; lp = []
    for i, x in enumerate((6.05, 8.35)):
        l = B.lamp(); g = merge([l["lamp"].sc(1.35)]); s_ = l["shade"].sc(1.35); 
        if b and i: g = g.rot("y", 90).mv(0, 0, .10); s_ = s_.rot("y", 90).mv(0, 0, .10)
        R.vert(g.mv(x, 6.79, .79), "lamps"); R.vert(s_.mv(x, 6.79, .79), "lamps_shade"); lp.append([x, 6.79, .79 + .46])
    # piano by the windows
    bd, st, lid, hg, kw, kb = X.piano(); a = -62; px_, py_ = 6.15, 2.35; tr = lambda g: g.rot("z", a).mv(px_, py_, 0); R.vert(tr(bd), "piano"); org = tr(Geo([hg], [[0, 0, 0]], [[0, 0]])).V[0]
    for i in range(4): o_ = tr(Geo([[0, -.42, .835]], [[0, 0, 0]], [[0, 0]])).V[0]; R.vert(tr(merge(kw[i::4])), f"keys{i}", o_)
    R.vert(tr(kb), "piano")
    if not b: lid.V = lid.V - np.array(hg, np.float32); lid.rot("y", -36).mv(*hg); R.vert(tr(lid), "piano"); R.vert(tr(st), "piano")
    else: R.vert(tr(lid), "piano")
    # art on the east wall, plants
    f_ = P.picture_frame(2.2, 2.2, 0, step=.10, seed=77); y_ = L - 9.6; gs.append(E(f_.mv(y_ , 2.55, .012))); q = quad([y_ - 1.11, 1.44, .02], [y_ + 1.11, 1.44, .02], [y_ + 1.11, 3.66, .02], [y_ - 1.11, 3.66, .02], "art_gold", 8, 8); q.UV = (q.V[:, :2] - [y_ - 1.11, 1.44]) / 2.22; gs.append(E(q))
    for i, (x, y, h) in enumerate(((11.45, 12.1, 2.9), (2.95, 12.2, 2.3), (11.5, 1.0, 2.6))): R.vert(X.plant(h, i, b, 300).mv(x, y, 0), "plants")
    if b:
        cs = [];                                                                          # what fell down
        for i in range(70): a_ = rn.uniform(0, 6.28); r = abs(rn.normal(0, .8)); s_ = rn.uniform(.008, .017); cs.append(lathe([[0, -1.1 * s_], [s_, 0], [.6 * s_, .55 * s_], [0, .8 * s_]], 5, "crystal").rot("x", rn.uniform(0, 180)).mv(cx + .4 + r * np.cos(a_), cy + 1.0 + r * np.sin(a_), .02 + (.012 if y > 7.35 else 0)))
        for i in range(9): x, y = rn.choice([rn.uniform(2.6, 4.6), rn.uniform(9.8, 11.8)]), rn.uniform(11.6, 12.7); cs.append(rbox(.040, rn.uniform(.5, 1.9), .026, .003, "wood_dark", "y").rot("z", rn.uniform(0, 180)).mv(x, y, .016 + .02 * i % .05))
        for i in range(160): cs.append(rbox(*rn.uniform(.006, .035, 3), .001, "plaster").rot("z", rn.uniform(0, 90)).mv(rn.uniform(X0 + .1, X1 - .1), rn.choice([rn.uniform(.1, 1.2), rn.uniform(11.8, 12.9), rn.uniform(4, 6.4)]), .008))
        R.vert(merge(cs), "crumbs")
    g = merge(gs); m = g.V[g.F].mean(1)                                                        # four parts, so that what is behind the player is not drawn
    zone = np.where(m[:, 2] > GZ - .02, 3, np.where(m[:, 1] > L - .6, 0, np.where(m[:, 0] > 10, 1, 2)))
    for i, nn in enumerate(("fix_n", "fix_e", "fix_w", "fix_up")): q = g.copy(); q.keep(zone == i); R.vert(q, nn)
    # ---- light
    for x0, x1, y0, y1 in ((c0 - .1, c1 + .1, d0 - .12, d0 - .02), (c0 - .1, c1 + .1, d1 + .02, d1 + .12), (c0 - .12, c0 - .02, d0, d1), (c1 + .02, c1 + .12, d0, d1)): R.light("area", [(x0 + x1) / 2, (y0 + y1) / 2, zt + .10], 26 * max(x1 - x0, y1 - y0) / 7, 0, dir=[0, 0, 1], size=((x1 - x0), (y1 - y0)), extra=1)
    for x, y in [(x, y) for x in (c0 - .3, c1 + .4) for y in np.linspace(1.6, L - 1.6, 6)][::2] + [(8.0, L - .55), (6.4, L - .55), (8.0, .6)]: R.light("area", [x, y, zt - .015], 7.5, 0, dir=[0, 0, -1], size=(.09, .09))
    for y in (3.0, 6.9, 10.8): R.light("area", [3.35, y, GZ - .015], 4.0, 0, dir=[0, 0, -1], size=(.09, .09))
    for z in (1.28, 1.74, 2.20): R.light("area", [X1 - .10, (by0 + by1) / 2, z + .43], 3.2, 0, dir=[-.25, 0, -1], size=(.05, by1 - by0 + .2), extra=1)
    R.light("area", [bx - .345, (by0 + by1) / 2, 1.02], 3.0, 0, dir=[-.5, 0, -1], size=(.03, by1 - by0), extra=1)
    for s in (-1, 1): R.light("area", [TV[0] + s * 2.29, L - .05, Z / 2 - .2], 7, 0, dir=[s * 1, -.25, 0], size=(.03, Z - 1), extra=1)
    for i in range(5): a_ = i * 2 * np.pi / 5; R.light("point", [cx + .62 * np.cos(a_), cy + .62 * np.sin(a_), Z - 1.42], 46, 1, r=.06)
    for l in lp: R.light("point", l, 11, 2, r=.05); [R.light("point", [l[0] + .24 * np.cos(q), l[1] + .24 * np.sin(q), l[2] + .02], 1.4, 2, r=.08, extra=1) for q in (.5, 2.6, 4.7)]
    for i, y in enumerate((by0 + .6, by0 + 1.8, by0 + 3.0)): R.light("point", [bx, y, 2.05 + .16 * (i % 2) - .14], 6.5, 2, r=.05)
    R.light("area", [TV[0], TV[1] - .06, TV[2]], 95, 3, dir=[0, -1, 0], size=(TV[3], TV[4]))
    for q0_, q1_ in wn: R.light("area", [X1 - (q0_ + q1_) / 2, -1.1, 3.6], 330, 4, dir=[0, 1, -.35], size=(q1_ - q0_, 4.4))
    for x in (-.85, 0, .85): R.light("area", [TV[0] + x, L - dp + .02, .56], 17, 5, dir=[0, -1, .12], size=(.8, .34))
    # ---- what the game needs
    bs = lambda x0, y0, x1, y1, z1=Z, z0=0, **q: dict(b=[x0, y0, x1, y1], z=[z0, z1], **q)
    col = [bs(X0 - .3, -.4, X0, door[0]), bs(X0 - .3, door[1], X0, L + .4), bs(X0 - .3, L - .12, X1 + .3, L + .4), bs(X0 - .3, -.4, X1 + .3, .02), bs(X1 - .02, -.4, X1 + .3, L + .4), bs(X1 - .62, L - e1, X1, L - e0, 1.0), bs(bx - .42, by0 - .06, bx + .36, by1 + .06, 1.1, id="bar"), bs(5.52, 7.0, 8.88, 8.08, .80, id="sofa"), bs(5.75, 6.60, 8.65, 6.98, .8), dict(c=[7.2, 9.5, .60], z=[0, .4], id="table"), dict(c=[6.72, 9.5, .54], z=[0, .4]), dict(c=[7.68, 9.5, .54], z=[0, .4]),
           bs(9.84, 8.40, 10.90, 10.72, .8), dict(c=[5.05, 10.25, .45], z=[0, 1.1], id="wing1"), dict(c=[5.05, 8.70, .45], z=[0, 1.1])] + [dict(c=[GX - .22, y, .21], z=[0, GZ]) for y in (1.25, 5.1, 8.95, 12.4)] + [dict(c=[x, y, .28], z=[0, 1.6]) for x, y in ((11.45, 12.1), (2.95, 12.2), (11.5, 1.0))]
    ca, sa = np.cos(np.radians(a)), np.sin(np.radians(a)); R_ = lambda x, y: [px_ + x * ca - y * sa, py_ + x * sa + y * ca]
    for x, y, r in ((-.35, -.2, .5), (.35, -.2, .5), (-.3, .45, .52), (.15, .4, .5), (-.35, 1.0, .5), (0, -1.12, .30)): col.append(dict(c=[*[round(float(q), 3) for q in R_(x, y)], r], z=[0, 1.0]))
    col += [bs(bx - 1.0, y - .22, bx - .56, y + .22, .8) for y in np.linspace(by0 + .45, by1 - .45, 4)]
    K = R_(0, -.42); R.meta.update(box=[X0, 0, 0, X1, L, Z], col=col, floor=[dict(b=[X0, 0, X1, L], z=0, m="marble"), dict(b=[4.5, 7.35, 9.9, 11.35], z=.012, m="carpet"), dict(b=[1.85, door[0], X0, door[1]], z=0, m="wood")], bulbs=[[round(float(q), 3) for q in p + np.array([cx, cy, Z])] for p in pt], tv=[TV[0], TV[1], TV[2], TV[3], TV[4]], fire=[TV[0], L - .02, fz[0], fz[2] * 2, fz[1] - fz[0]],
                  pt=dict(door=[2.7, 3.0, 0, 90], tv=[TV[0], TV[1], TV[2], 180], tv_front=[TV[0], 11.3, 0, 0], plug=[X0 + px - .03, L - .05, .34, 0], sofa=[7.2, 8.0, .50, 0], sit=[7.2, 7.72, 1.16, 0], remote=[7.24, 9.17, .42, 0], cup=[7.02, 9.30, .45, 0], piano=[*K, .85, 0], piano_front=[*R_(0, -1.0), 0, float(-a)], window=[7.2, .9, 0, 180], bar=[bx - 1.4, 4.8, 0, 90], sheet=[5.05, 10.25, 1.2, 0]),
                  colors=[[1, .62, .33], [1, .66, .36], [1, .52, .22], [.50, .70, 1.0], [.60, .76, 1.0], [1, .34, .07]])
    return R


if __name__ == "__main__": H.main(lambda n: baithak(n[-1]))
