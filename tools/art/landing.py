"""python landing.py landing OUTDIR [--quick|--mid]   the great stair behind the iron arch of the hallway and the upper hall: marble flights round a well, a tall arched window on the half landing,
a screen of white columns, a long corridor under a coffered ceiling with the doors of the suite (north), the kitchen (south), the cinema (west) and three guests (east).
Same frame as the hallway: x east, y north; foot of the stairs at x -2.70, half landing z 2.625, upper floor z 5.25, ceiling z 8.85.
Groups: 0 candle brackets, 1 chandelier, lantern and lamps, 2 cinema sign and the lamps of the suite door, 3 inside the fuse box, 4 moon in window and skylight, 5 lightning.
Nodes: door_su_l/r, door_ki_l/r, door_ci_l/r, door_g0..2 (guests 2, 1, 5), stair_cup, fuse_door, fuse_heart, wardrobe (can fall and be dragged), table, flowers_dead, ceil_ok | ceil_broken + rubble, panes, pendulum."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit, room as RM
from room import *
import house as H, props as P, props_hall as PH, props_bedroom as PB, smalls as SM, furnish as FU, paintings as PT, lux as X, joinery as J, story as ST, playground as PG
from scan import Set, gain, tint
kit.TILE.update(paint_l=1.6, paint_w=1.6, tile_oct=1.2, marble=1.5, brass_p=1.0, lacquer=1.0, drape=.9, leather_t=1.0, black=1.0, quilt_r=.5, enamel_g=1.0, oak_floor=2.0)
RM.ALB.update(paint_l=.16, brass_p=.35, lacquer=.02, drape=.06, black=.02, bulb0=.6, bulb1=.6, bulb2=.6, glass=.05, s_land=.12, s_land_leaf=.06, runner=.07, quilt_r=.03, enamel_g=.12)
A = lambda *q: np.array(q, float); fl = lambda g, c: g.chart(c, lambda V: V[:, :2])
XW, XA, XB, XP, XE = -8.90, -6.62, -2.70, -2.20, 1.90; YS, Y1, Y2, YN = 3.70, 5.70, 7.10, 9.10; YA, YB = .60, 12.60; ZM, ZT, HC = 2.625, 5.25, 8.85; RUN, RISE, NR = .28, .175, 15; SL = RISE / RUN
XC = -.40; CY = (5.80, 7.00); XL = -2.40; ZL = 7.78                                          # middle of the upper hall; the two columns; hall side and underside of the beam they carry
W0, WY, WSIL, WSPR, WR = 5.10, 7.70, 3.175, 6.90, 1.30                                       # great window
PW, PL = "paint_w", "paint_l"
def land(): return Set("s_land", dict(settee=("B07DBHGZP8", 1300, dict(tone=tint((.020, .030, .052), .85, .40))), armoire=("B07K89Y3MD", 760), console=("B07MBFDJWL", 820), jar=("B0824FBQF3", 460), spool=("B07DBG2663", 900), bench=("B07MF1SRM6", 820), chand=("B07DTLWMPR", 700), tray=("B07B8NV9TK", 360), vase=("decor.vase-tall", 420), pot=("decor.vase-ceramic", 420), plant=("plant.floor-02", 900, dict(solid=True, tones={0: tint((.020, .024, .022), .85, .30)})), tall=("plant.floor-tall", 820, dict(solid=True, tones={0: tint((.110, .100, .085), .8, .5)}))), 4096)


def panel(L, h=.98, mat=PL, slope=0., seed=0, w=.60, lo=0., d=.022, skirt=True):
    """raised panelling on a Wall, X 0..L; slope shears it along a stair (then lo < 0 hides the steps)"""
    n = max(1, int(round(L / w))); m = max(2, int(L / .30)); xs = np.linspace(0, L, n + 1); b = .30 if h > .7 else .14; t = h - .15; sk = (.24 * (.75 if h > .7 else .4) - .006) if skirt else lo; of = (seed * .31, 0); ok = [(a + .055, c - .055) for a, c in zip(xs, xs[1:]) if c - a > .22]; e = [0] + [q for o in ok for q in o] + [L]
    g = [quad([0, y0, d], [L, y0, d], [L, y1, d], [0, y1, d], mat, m, 1, off=of) for y0, y1 in ((sk, b), (t, h - .05))] + [quad([a, b, d], [c, b, d], [c, t, d], [a, t, d], mat, 1, 3, off=of) for a, c in zip(e[::2], e[1::2]) if c - a > 1e-3]           # rails and stiles only: nothing hides behind the raised fields, so no dark smudges
    if lo < sk: g.append(quad([0, lo, d], [L, lo, d], [L, sk, d], [0, sk, d], mat, m, 1, off=of))
    if skirt: g.append(sweep(SKIRT * [1, .75 if h > .7 else .4] + [d - .004, 0], [[x, 0, 0] for x in np.linspace(0, L, m)], mat, up=(0, 1, 0)))
    g.append(sweep(DADO + [d - .004, h], [[x, 0, 0] for x in np.linspace(0, L, m)], mat, up=(0, 1, 0)))
    g += [raised_panel(a, b, c, t, mat, d + .001) for a, c in ok]
    g = merge(g); g.V[:, 1] += slope * g.V[:, 0]; return g


def boards(w, h, rects, mat=None, cuts=()):
    """a boarded wall 0..w with openings for raised panels and doors: a sheet that ran on behind them would show through as dark patches. h may be a function of x (steps; then their edges in cuts)"""
    H_ = h if callable(h) else lambda x: h; xs = sorted({0., float(w), *map(float, cuts), *[float(r[i]) for r in rects for i in (0, 2)]}); q = []
    for a, b in zip(xs, xs[1:]):
        if b - a < 1e-4: continue
        m = (a + b) / 2; t = float(H_(m)); ys = sorted({0., t, *[float(r[i]) for r in rects for i in (1, 3) if r[i] < t]})
        for c, d in zip(ys, ys[1:]):
            if d - c > 1e-4 and not any(r[0] < m < r[2] and r[1] < (c + d) / 2 < r[3] for r in rects): q.append(quad([a, c, 0], [b, c, 0], [b, d, 0], [a, d, 0], mat or PW, 1, 1))
    g = merge(q); g.UV = (g.V[:, :2] / TILE[mat or PW]).astype(np.float32); return g


def field(pts, mat="wp_landing", nu=4, nv=4):
    """wallpaper on a Wall between four corners, pattern runs on over the whole wall"""
    g = quad(*[[x, y, 0] for x, y in pts], mat, nu, nv); g.UV = g.V[:, :2] / TILE[mat]; return g


def column(h, r=.105):
    """white shaft with entasis on a moulded base, a bell of acanthus leaves, square abacus"""
    t = np.linspace(0, 1, 8); s = r * (1 - .16 * t ** 1.8); g = [rbox(r * 2.9, r * 2.9, .045, .004, PW, "x").mv(0, 0, .0225), lathe(np.r_[[[r * 1.42, .045], [r * 1.46, .058], [r * 1.42, .075], [r * 1.16, .084], [r * 1.12, .096], [r * 1.26, .106], [r * 1.24, .122], [r * 1.05, .130]], np.stack([s, .14 + (h - .46) * t], -1), [[r * .98, h - .31], [r * .98, h - .295], [r * .84, h - .285], [r * .86, h - .20], [r * 1.02, h - .10], [r * 1.30, h - .055], [0, h - .05]]], 30, PW), rbox(r * 2.7, r * 2.7, .055, .006, PW, "x").mv(0, 0, h - .0275)]
    g += [PH.carve("plate", .070, k, .020, 6, 10, "carve_white", base=.002, skirt=.004).rot("x", 90 - a).mv(0, -r * .86, z).rot("z", 45 * i + o) for k, a, z, o in ((.12, -14, h - .285, 0), (.17, -20, h - .225, 22.5)) for i in range(8)]; return merge(g)


def quilt_leaf(w, h, s):
    """cinema door: red leather, buttoned in diamonds, brass strips, a round window. hinge X = 0, back of the leather Z = 0; s = 1 opens on the right"""
    a = .135; nx, ny = int(w / .026), int(h / .026); X_, Y_ = np.meshgrid(np.linspace(.03, w - .03, nx), np.linspace(.03, h - .03, ny), indexing="ij"); u, v = X_ / a, Y_ / a * .62; p, q = (u + v) % 1 - .5, (u - v) % 1 - .5; b = (1 - np.abs(p * 2) ** 3.5) * (1 - np.abs(q * 2) ** 3.5); e = np.minimum(np.minimum(X_ - .03, w - .03 - X_), np.minimum(Y_ - .03, h - .03 - Y_)); k = np.clip(e / .035, 0, 1); cx, cy, r = w * .5, 1.58, .150; dc = np.hypot(X_ - cx, Y_ - cy); Z = (.006 + .030 * np.sqrt(b.clip(0))) * np.sqrt(k) * np.clip((dc - r) / .03, 0, 1) ** .5
    q = Geo(np.stack([X_, Y_, Z + .004], -1), grid_faces(nx, ny), np.stack([X_, Y_], -1) / .5, "quilt_r", 70); g = [q, rbox(w, h, .045, .004, "ebony", "y").mv(w / 2, h / 2, -.0225)]
    for x0, x1, y0, y1 in ((0, w, 0, .030), (0, w, h - .030, h), (0, .030, .03, h - .03), (w - .030, w, .03, h - .03)): g.append(rbox(x1 - x0, y1 - y0, .010, .002, "brass", "x").mv((x0 + x1) / 2, (y0 + y1) / 2, .005))
    t = np.linspace(0, 2 * np.pi, 33); g += [lathe([[r - .030, .004], [r - .028, .030], [r - .014, .044], [r + .006, .040], [r + .012, .026], [r + .012, .004]], 32, "brass").mv(cx, cy, 0), Geo(np.r_[[[cx, cy, .012]], np.c_[cx + (r - .026) * np.cos(t), cy + (r - .026) * np.sin(t), np.full(33, .012)]], [[0, i, i + 1] for i in range(1, 33)], np.zeros((34, 2)), "lacquer")]
    x = w - .085 if s > 0 else .085; g += [tube(catmull([[x, .92, .02], [x, .92, .075], [x, 1.00, .085], [x, 1.18, .085], [x, 1.26, .075], [x, 1.26, .02]], 5), .013, 9, "brass"), rbox(w - .10, .20, .006, .002, "brass", "x").mv(w / 2, .145, .042), *[lathe([[0, 0], [.022, 0], [.020, .006], [0, .008]], 10, "brass").mv(x, y, .030) for y in (.92, 1.26)]]
    return merge(g)


def port_leaf(w, h, s):
    """swing door of the kitchen: white enamel worn at the hand, brass plates, a round window"""
    g = [P.leaf_panels(w, h, .045, [(.12, .30, w - .12, .92)], "enamel_g"), rbox(w, h, .043, .003, "enamel_g", "y").mv(w / 2, h / 2, -.002)]; cx, cy, r = w / 2, 1.52, .165; t = np.linspace(0, 2 * np.pi, 33)
    g += [lathe([[r - .026, .0225], [r - .024, .040], [r - .010, .050], [r + .010, .046], [r + .018, .032], [r + .018, .0225]], 32, "brass").mv(cx, cy, 0), Geo(np.r_[[[cx, cy, .030]], np.c_[cx + (r - .022) * np.cos(t), cy + (r - .022) * np.sin(t), np.full(33, .030)]], [[0, i, i + 1] for i in range(1, 33)], np.zeros((34, 2)), "lacquer"), rbox(w - .06, .22, .004, .001, "brass", "x").mv(w / 2, .13, .0245), rbox(.085, .30, .004, .001, "brass", "y").mv(w - .075 if s > 0 else .075, 1.12, .0245)]
    return merge(g)


def broken(x0, x1, y0, y1, z, seed=5):
    """the same field of the ceiling after something came through: torn plaster round a black hole, laths, dust. -> (up there, on the floor)"""
    r = np.random.default_rng(seed); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; n = 40; a = np.arange(n) * 2 * np.pi / n; hw, hh = (x1 - x0) / 2, (y1 - y0) / 2; q = np.minimum(hw / np.maximum(np.abs(np.cos(a)), 1e-6), hh / np.maximum(np.abs(np.sin(a)), 1e-6)); O = np.c_[cx + q * np.cos(a), cy + q * np.sin(a)]; k = .38 + .10 * np.sin(a * 2 + 1) + .07 * np.sin(a * 5 + 2) + r.normal(0, .028, n); I = np.c_[cx + k * np.cos(a), cy + k * 1.12 * np.sin(a)]
    V = np.r_[np.c_[O, np.full(n, z)], np.c_[I, np.full(n, z - .012 * r.random(n))]]; F = [f for i in range(n) for f in ([i, i + n, (i + 1) % n], [(i + 1) % n, i + n, (i + 1) % n + n])]; g = Geo(V, F, V[:, :2] * [-1, 1] / TILE["cp_white"], "cp_white"); m = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]])[2]; g = g if m < 0 else g.flip()
    e = np.r_[np.c_[I, V[n:, 2]], np.c_[I + (I - [cx, cy]) * .03, np.full(n, z + .035)]]; ed = Geo(e, [f for i in range(n) for f in ([i, (i + 1) % n, i + n], [(i + 1) % n, (i + 1) % n + n, i + n])], np.c_[np.tile(a * .4, 2), np.repeat([0, .03], n)], "plaster"); out = [g, ed, quad([x1 + .2, y0 - .2, z + .55], [x0 - .2, y0 - .2, z + .55], [x0 - .2, y1 + .2, z + .55], [x1 + .2, y1 + .2, z + .55], "black")]
    for i, x in enumerate(np.linspace(cx - .46, cx + .46, 17)):
        for s in (-1, 1): l = max(.05, .52 - r.uniform(.03, .24) - .25 * (1 - abs(x - cx) / .5)); c = rbox(.034, l, .008, .001, "lath", "y").mv(0, -l / 2, 0).rot("x", s * r.uniform(-4, 16)); out.append(c.mv(x, cy + .56, z + .042) if s > 0 else c.rot("z", 180).mv(x, cy - .56, z + .042))
    for t in (cy - .34, cy + .40): out.append(rbox(1.5, .055, .11, .004, "wood_dark", "x").mv(cx, t, z + .11))
    f = [PH.crumbs(np.c_[r.normal(cx, .42, 260), r.normal(cy, .42, 260)], seed, (.006, .055))]
    for i in range(22): p = np.c_[np.cos(np.arange(5) * 1.257 + r.normal(0, .2, 5)), np.sin(np.arange(5) * 1.257 + r.normal(0, .2, 5))] * r.uniform(.05, .17) * [1, r.uniform(.6, 1)]; t = .016; V = np.r_[np.c_[p, np.full(5, t)], np.c_[p, np.zeros(5)]]; F = [[0, 1, 2], [0, 2, 3], [0, 3, 4]] + [w for j in range(5) for w in ([j, j + 5, (j + 1) % 5], [(j + 1) % 5, j + 5, (j + 1) % 5 + 5])]; f.append(Geo(V, F, V[:, :2] / TILE["cp_white"], "cp_white" if i % 2 else "plaster", 20).rot("x", r.uniform(-9, 9)).rot("y", r.uniform(-9, 9)).rot("z", r.uniform(0, 360)).mv(r.normal(cx, .38), r.normal(cy, .38), .012 + .012 * (i % 3)))
    f += [rbox(.034, r.uniform(.15, .5), .008, .001, "lath", "y").rot("z", r.uniform(0, 360)).mv(r.normal(cx, .4), r.normal(cy, .4), .012 + .010 * (i % 4)) for i in range(16)]; return merge(out), merge(f)


def make(name):
    R = Room(name, 2048); v = R.vert; r = np.random.default_rng(3); SB = land(); SB.build(); sm = []; col = []; FL = []; ui = SB.geo
    b_ = lambda x0, y0, x1, y1, z1=3., z0=0, **q: dict(b=[round(float(e), 3) for e in (x0, y0, x1, y1)], z=[round(float(z0), 3), round(float(z1), 3)], **q); up = lambda x0, y0, x1, y1, h=2.6, **q: b_(x0, y0, x1, y1, ZT + h, ZT - .1, **q); at = lambda Wl, x, y, z=0.: Wl(Geo([[x, y, z]], [[0, 0, 0]], [[0, 0]])).V[0]
    Wl, Nl, Sl, El = Wall([XW, YS, 0], [0, 1, 0], [1, 0, 0]), Wall([XW, YN, 0], [1, 0, 0], [0, -1, 0]), Wall([XP, YS, 0], [-1, 0, 0], [0, 1, 0]), Wall([XP, YN, 0], [0, -1, 0], [-1, 0, 0])
    Wu, Eu, Nu, Su = Wall([XB, YA, ZT], [0, 1, 0], [1, 0, 0]), Wall([XE, YB, ZT], [0, -1, 0], [-1, 0, 0]), Wall([XB, YB, ZT], [1, 0, 0], [0, -1, 0]), Wall([XE, YA, ZT], [-1, 0, 0], [0, 1, 0]); LX, LY, H3 = XE - XB, YB - YA, HC - ZT; ln = lambda x: SL * (XB - x) + RISE   # nosing line of the first flight
    # ---- floors
    R.lmap(fl(quad([XB, YA, ZT], [XE, YA, ZT], [XE, YB, ZT], [XB, YB, ZT], "oak_floor", 6, 14), 0)); R.lmap(fl(quad([XW, YS, ZM], [XA, YS, ZM], [XA, YN, ZM], [XW, YN, ZM], "tile_oct", 4, 7), 1)); R.lmap(fl(quad([XA, Y1, 0], [XP, Y1, 0], [XP, YN, 0], [XA, YN, 0], "marble_floor", 6, 5), 2))
    n = 41; w = .75; ys = np.linspace(YA + .30, YB - .42, n); c = Geo(np.stack([np.stack([np.full(n, x), ys, np.full(n, ZT + .008)], -1) for x in np.linspace(XC - w, XC + w, 5)]), grid_faces(5, n), np.stack([np.stack([np.full(n, x), ys / 1.5], -1) for x in np.linspace(0, 1, 5)]), "runner", 50); v(c, "runner"); v(merge([quad([XC - w, a, ZT + .001], [XC + w, a, ZT + .001], [XC + w, a, ZT + .008], [XC - w, a, ZT + .008], "runner", 6, 1) for a in (ys[0],)]), "runner")
    # ---- flights
    s1, c1, b1 = J.flight(NR, 2.0, RUN, RISE, "marble", 1.3); s2, c2, b2 = J.flight(NR, 2.0, RUN, RISE, "marble", 1.3, z0=ZM); t1 = lambda g: g.rot("z", 90).mv(XB, 8.1, 0); t2 = lambda g: g.rot("z", -90).mv(XA, 4.7, 0); v(fine(merge([t1(s1), t2(s2)]), .30), "steps"); v(merge([t1(c1), t2(c2)]), "steps"); v(merge([t1(b1), t2(b2)]), "steps")
    F1 = Wall([XB, Y2, 0], [-1, 0, 0], [0, -1, 0]); F2 = Wall([XA, Y1, 0], [1, 0, 0], [0, 1, 0]); v(fine(F1(J.stringer(NR + 1, RUN, RISE, 0., PW)).flip(), .4)); v(fine(F2(J.stringer(NR + 1, RUN, RISE, ZM, PW, sheet=False)).flip(), .4))
    U2 = Wall([XP, Y1, 0], [-1, 0, 0], [0, 1, 0]); rc = []                          # under the second flight: boards and panels, a small door
    pn = []
    for k in range(5):
        a, b = .12 + k * .84, .12 + k * .84 + .74; top = ZM + SL * (XP - b - XA) - .10; y0 = .34
        if k == 1: continue
        while y0 < top - .30: y1 = min(top, y0 + 1.05); y1 = top if top - y1 < .45 else y1; rc.append((a, y0, b, y1)); y0 = y1 + .10
    a, b = 1.00, 1.66; top = ZM + SL * (XP - b - XA) - .10; rc.append((a - .04, 2.10, b + .04, top)); pn += [raised_panel(*r, PW, .0) for r in rc] + [boards(XP - XA, lambda q: ZT - .3 if q < XP - XA - NR * RUN else ZM + (np.floor((XP - XA - q) / RUN) + 1) * RISE, rc + [(a, 0, b, 1.92)], cuts=[XP - XA - k * RUN for k in range(NR + 1)]), sweep(CASING * [.45, .7], [[b, 0, 0], [b, 1.92, 0], [a, 1.92, 0], [a, 0, 0]], PW, up=(0, 0, 1)).flip()]; v(fine(U2(merge(pn)), .4)); v(U2(sweep(SKIRT, [[0, 0, 0], [a - .07, 0, 0]], PW, up=(0, 1, 0)))); v(U2(sweep(SKIRT, [[b + .07, 0, 0], [2.4, 0, 0], [XP - XA, 0, 0]], PW, up=(0, 1, 0))))
    lf = P.door_leaf(b - a - .006, 1.912, [(.09, .20, b - a - .096, .86), (.09, 1.00, b - a - .096, 1.80)], .03, PW, handle="right", hz=.98); v(fine(U2(lf.mv(a + .003, .004, .004)), .3), "stair_cup", at(U2, a + .003, .004, .004))
    dq = .62; x0_, x1_ = a - .10, b + .10; q = [quad([x0_, 0, -dq], [x1_, 0, -dq], [x1_, 2.02, -dq], [x0_, 2.02, -dq], "plaster_o", 4, 6), quad([x0_, 0, -.012], [x0_, 0, -dq], [x0_, 2.02, -dq], [x0_, 2.02, -.012], "plaster_o", 3, 6), quad([x1_, 0, -dq], [x1_, 0, -.012], [x1_, 2.02, -.012], [x1_, 2.02, -dq], "plaster_o", 3, 6), quad([a, 0, 0], [b, 0, 0], [b, 0, -.012], [a, 0, -.012], "planks_d", 2, 1), quad([x0_, 0, -.012], [x1_, 0, -.012], [x1_, 0, -dq], [x0_, 0, -dq], "planks_d", 4, 3), quad([x0_, 2.02, -dq], [x1_, 2.02, -dq], [x1_, 2.02, -.012], [x0_, 2.02, -.012], "planks_d", 4, 3)]                # the broom cupboard
    q += [quad([x0_, 0, -.012], [x0_, 2.02, -.012], [a, 2.02, -.012], [a, 0, -.012], "plaster_o", 4, 1), quad([b, 0, -.012], [b, 2.02, -.012], [x1_, 2.02, -.012], [x1_, 0, -.012], "plaster_o", 4, 1), quad([a, 1.92, -.012], [a, 2.02, -.012], [b, 2.02, -.012], [b, 1.92, -.012], "plaster_o", 1, 2)]; v(U2(merge(q)))
    v(U2(merge([rbox(x1_ - x0_ - .01, .024, .26, .004, "oak_dark").mv((x0_ + x1_) / 2, 1.50, -dq + .14), *[SM.jar(.12 + .03 * (k % 2), .042, ("porc_w", "en_c", "porc_b", "en_g")[k]).rot("x", -90).mv(x0_ + .14 + .13 * k, 1.512, -dq + .13) for k in range(4)], SM.broom().rot("x", -90).rot("x", -6).rot("z", 5).mv(x0_ + .20, .0, -.30), SM.bucket("en_w").rot("x", -90).mv(x1_ - .24, .0, -.34), PG.teddy().sc(.8).rot("x", -90).rot("y", -20).mv(x0_ + .46, .0, -dq + .17)])), "cupthings")
    U1 = Wall([XA, Y1, 0], [0, 1, 0], [1, 0, 0]); v(fine(U1(merge([boards(1.4, ZM, r1 := [(.08, .34, .66, 1.30), (.74, .34, 1.32, 1.30), (.08, 1.40, .66, 2.36), (.74, 1.40, 1.32, 2.36)]), *[raised_panel(*r, PW, .0) for r in r1], sweep(SKIRT, [[0, 0, 0], [1.4, 0, 0]], PW, up=(0, 1, 0)), sweep(DADO * [1.4, 1.4] + [0, ZM - .02], [[0, 0, 0], [.7, 0, 0], [1.4, 0, 0]], PW, up=(0, 1, 0))])), .4))
    # ---- walls of the well
    q0 = ZM + .92; R.lmap(Nl(field([[0, q0], [XA - XW, q0], [XA - XW, HC], [0, HC]], nu=2, nv=6).chart(3, lambda V: V[:, :2]))); R.lmap(Nl(field([[XA - XW, q0], [XB - XW, ln(XB) + .92], [XB - XW, HC], [XA - XW, HC]], nu=4, nv=8).chart(4, lambda V: V[:, :2]))); R.lmap(Nl(field([[XB - XW, 0], [XP - XW, 0], [XP - XW, 4.95], [XB - XW, 4.95]], nu=1, nv=5).chart(5, lambda V: V[:, :2])))
    R.lmap(Sl(field([[XP - XB, ZT + .92], [XP - XA, q0], [XP - XA, HC], [XP - XB, HC]], nu=4, nv=6).chart(6, lambda V: V[:, :2]))); R.lmap(Sl(field([[XP - XA, q0], [XP - XW, q0], [XP - XW, HC], [XP - XA, HC]], nu=2, nv=6).chart(7, lambda V: V[:, :2])))
    g = J.wall_arch(YN - YS, ZM, HC, W0 - YS, WY - YS, WSIL, WSPR, "wp_landing"); R.lmap(Wl(g.chart(8, lambda V: V[:, :2]))); g = J.wall_arch(YN - Y1, 0, 4.95, .34, 1.64, 0, 2.30, "wp_landing"); R.lmap(El(g.chart(9, lambda V: V[:, :2])))
    v(fine(Nl(panel(XA - XW).mv(0, ZM, 0)), .35), "panels"); v(fine(Nl(panel(XB - XA, slope=-SL, lo=-.20, skirt=False).mv(XA - XW, ZM, 0)), .35), "panels"); v(fine(Sl(panel(XB - XA, slope=-SL, lo=-.20, skirt=False).mv(XP - XB, ZT, 0)), .35), "panels"); v(fine(Sl(panel(XA - XW).mv(XP - XA, ZM, 0)), .35), "panels")
    v(fine(Wl(merge([panel(W0 - YS - .14).mv(0, ZM, 0), panel(YN - WY - .14).mv(WY - YS + .14, ZM, 0), panel(WY - W0 + .28, .50).mv(W0 - YS - .14, ZM, 0)])), .35), "panels"); v(fine(El(merge([panel(YN - Y1 - 1.78, seed=2).mv(1.78, 0, 0), panel(.20).mv(0, 0, 0)])), .35), "panels"); v(Nl(panel(XP - XB).mv(XB - XW, 0, 0)), "panels")
    ar = [[1.64, 0, 0], [1.64, 1.2, 0], [1.64, 2.30, 0]] + [[.99 + .65 * np.cos(t), 2.30 + .65 * np.sin(t), 0] for t in np.linspace(.2, np.pi - .2, 13)] + [[.34, 2.30, 0], [.34, 1.2, 0], [.34, 0, 0]]; v(fine(El(sweep(CASING, ar, PW, up=(0, 0, 1)).flip()), .4))
    wd, gl, _ = J.arched_window(W0 - YS, WY - YS, WSIL, WSPR, (4, 6), .05, PW, .30); v(fine(Wl(wd), .35), "window"); v(Wl(gl), "panes")
    # ---- ceiling of the well with its glass roof
    sx0, sx1, sy0, sy1 = -7.9, -3.9, 4.9, 7.9
    for i, (a, b, c, d) in enumerate(((XW, YS, sx0, YN), (sx1, YS, XB, YN), (sx0, YS, sx1, sy0), (sx0, sy1, sx1, YN))): R.lmap(quad([c, b, HC], [a, b, HC], [a, d, HC], [c, d, HC], "cp_white", 3, 3).chart(10 + i, lambda V: V[:, :2]))
    wl, bars, gg = J.roof_light(sx0, sx1, sy0, sy1, HC, .62, (3, 5), PW, "iron"); v(fine(wl, .4), "roof"); v(bars, "roof"); v(gg, "panes")
    pth = lambda p, m=.6: np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(np.subtract(b, a)) / m) + 1))[:-1] for a, b in zip(p, p[1:] + p[:1])])
    v(sweep(CORNICE, pth([[XB, YS, HC], [XW, YS, HC], [XW, YN, HC], [XB, YN, HC]]), PW, up=(0, 0, 1), closed=True), "cornice"); fh = HC - .18; v(sweep(CORNICE * [.85, .75], pth([[XB, YA, fh], [XB, YS, fh], [XL, YS, fh], [XL, YN, fh], [XB, YN, fh], [XB, YB, fh], [XE, YB, fh], [XE, YA, fh]]), PW, up=(0, 0, 1), closed=True), "cornice")
    # ---- screen of columns
    mid = (CY[0] + CY[1]) / 2; ra = .50; L_ = YN - YS
    for Wq, m0 in ((Wall([XB, YN, 0], [0, -1, 0], [-1, 0, 0]), YN - mid), (Wall([XL, YS, 0], [0, 1, 0], [1, 0, 0]), mid - YS)):
        v(fine(Wq(J.wall_arch(L_, ZL, HC, m0 - ra, m0 + ra, ZL, ZL, PW)), .4), "screen"); p = [[0, ZL, 0], [m0 - ra, ZL, 0]] + [[m0 + ra * np.cos(t), ZL + ra * np.sin(t), 0] for t in np.linspace(np.pi, 0, 15)] + [[m0 + ra, ZL, 0], [L_, ZL, 0]]; p = [q for i, q in enumerate(p) if i == 0 or np.linalg.norm(np.subtract(q, p[i - 1])) > .01]; v(Wq(sweep(np.array([[0, 0], [.012, 0], [.016, .012], [.012, .030], [.020, .036], [.024, .050], [.014, .060], [0, .062]]), p, PW, up=(0, 0, 1))), "screen")
    t = np.linspace(np.pi, 0, 15); q = [[YS, ZL], [mid - ra, ZL]] + [[mid + ra * np.cos(a), ZL + ra * np.sin(a)] for a in t] + [[mid + ra, ZL], [YN, ZL]]; q = np.array([w_ for i, w_ in enumerate(q) if i == 0 or np.linalg.norm(np.subtract(w_, q[i - 1])) > .001]); V = np.concatenate([np.c_[np.full(len(q), XB), q], np.c_[np.full(len(q), XL), q]]); n = len(q); F = [f for i in range(n - 1) for f in ([i, i + n, i + 1], [i + 1, i + n, i + n + 1])]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; g = Geo(V, F, np.c_[np.tile(s, 2), np.repeat([0, .3], n)] / 1.6, PW, 30); g = g if np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]])[2] < 0 else g.flip(); v(fine(g, .4), "screen")
    v(merge([quad([XB, YS, ZL], [XL, YS, ZL], [XL, YS, HC], [XB, YS, HC], PW, 1, 3), quad([XL, YN, ZL], [XB, YN, ZL], [XB, YN, HC], [XL, YN, HC], PW, 1, 3)]), "screen")
    cx = (XB + XL) / 2; cl = fine(column(ZL - ZT - 1.0), .22)
    for y in CY: v(cl.copy().mv(cx, y, ZT + 1.0), "screen"); pd = [rbox(.30, .30, .84, .004, PW, "z").mv(0, 0, .50), rbox(.35, .35, .13, .008, PW, "x").mv(0, 0, .065), rbox(.35, .35, .055, .010, PW, "x").mv(0, 0, .9725), rbox(.325, .325, .03, .008, PW, "x").mv(0, 0, .93)] + [raised_panel(-.10, .20, .10, .84, PW, .1505).rot("x", 90).rot("z", 90 * k) for k in range(4)]; v(fine(merge(pd), .25).mv(cx, y, ZT), "screen"); col.append(up(cx - .19, y - .19, cx + .19, y + .19))
    for y0, y1 in ((YS, YS + .16), (YN - .16, YN)): v(fine(merge([rbox(.30, .16, ZL - ZT, .004, PW, "z").mv(cx, (y0 + y1) / 2, ZT + (ZL - ZT) / 2), rbox(.34, .20, .20, .008, PW, "x").mv(cx, (y0 + y1) / 2, ZT + .10), rbox(.36, .22, .06, .012, PW, "x").mv(cx, (y0 + y1) / 2, ZL - .05), rbox(.33, .19, .035, .008, PW, "x").mv(cx, (y0 + y1) / 2, ZL - .19)]), .3), "screen"); col.append(up(cx - .17, y0, cx + .17, y1))
    # ---- edge of the upper floor, underside, rails
    E1 = [[XB, y, 4.95] for y in np.linspace(YN, Y1, 8)]; v(sweep(np.array([[-.02, -.012], [.010, -.012], [.018, 0], [.018, .020], [.006, .034], [.006, .200], [.016, .212], [.030, .232], [.040, .262], [.040, .290], [.034, .300], [-.05, .300]]), E1, PW, up=(0, 0, 1)), "edge"); v(quad([XP, Y1, 4.95], [XB, Y1, 4.95], [XB, YN, 4.95], [XP, YN, 4.95], PW, 1, 6), "edge")
    rl = lambda p, **k: ST.rail_line(p, mat=PW, rail="mahog", **k); g, h = [], []; dz = -.07
    for p, k in (([[XB + .02, Y2, RISE + dz], [XA + .07, Y2, ln(XA + .07) + dz]], dict(h=1.03)), ([[XA + .06, Y1, ZM + RISE + dz + .03], [XB - .02, Y1, ZT + dz]], dict(h=1.03)), ([[XA, Y1 + .06, ZM], [XA, Y2 - .06, ZM]], {}), ([[cx, CY[0] + .17, ZT], [cx, CY[1] - .17, ZT]], {}), ([[cx, CY[1] + .17, ZT], [cx, YN - .16, ZT]], {})): a, b = rl(p, **k); g.append(a); h.append(b)
    v(merge(g), "rails"); v(fine(merge(h), .3), "rails"); nw = fine(J.newel(1.30, "mahog"), .25)
    for x, y, z in ((XB + .09, Y2, 0), (XA, Y2, ZM), (XA, Y1, ZM)): v(nw.copy().mv(x, y, z), "rails")
    # ---- upper hall: paper, panelling, ceiling
    D = dict(su=(-XB + XC - .90, -XB + XC + .90, 2.75), ki=(XE - XC - .80, XE - XC + .80, 2.20), ci=(10.90 - YA - .80, 10.90 - YA + .80, 2.35)); GD = [(2.25, 0), (7.00, 1), (10.30, 2)]; gx = [(YB - y - .45, YB - y + .45, 2.15) for y, _ in GD]; hw = H3
    def upper(Wq, cid, L, ops, seed, x0=0.):
        H.field(R, Wq, cid, L, .90, hw, [(a, b, 0, c) for a, b, c in ops], "wp_landing"); e = [x0] + [k for a, b, _ in sorted(ops) for k in (a - .14, b + .14)] + [L]
        for a, b in zip(e[::2], e[1::2]):
            if b - a > .05: v(fine(Wq(panel(b - a, seed=seed).mv(a, 0, 0)), .35), "panels")
    upper(Eu, 20, LY, gx, 1); upper(Nu, 21, LX, [D["su"]], 2); upper(Su, 22, LX, [D["ki"]], 3); upper(Wu, 23, YS - YA, [], 4); upper(Wall([XB, YN, ZT], [0, 1, 0], [1, 0, 0]), 24, YB - YN, [(D["ci"][0] - (YN - YA), D["ci"][1] - (YN - YA), D["ci"][2])], 5)
    cg = merge(J.coffer(XB, XE, YA, YB, HC, 3, 7, PW, "cp_white", .16, .18)); dx, dy = LX / 3, LY / 7; fx0, fx1, fy0, fy1 = XB + dx + .08 + .094, XB + 2 * dx - .08 - .094, YA + 6 * dy + .08 + .094, YB - .04 - .094 - .04; c = cg.V[cg.F].mean(1); k = (c[:, 0] > fx0) & (c[:, 0] < fx1) & (c[:, 1] > fy0) & (c[:, 2] > HC - .07); o = cg.copy(); o.keep(k); cg.keep(~k); v(cg, "ceiling"); bb = o.V[np.unique(o.F)]; v(o, "ceil_ok"); up_, dn = broken(bb[:, 0].min(), bb[:, 0].max(), bb[:, 1].min(), bb[:, 1].max(), HC); v(up_, "ceil_broken"); v(dn.mv(0, 0, ZT + .008), "rubble"); R.alt.update(ceil_ok=0, ceil_broken=1, rubble=1)
    # ---- doors
    v(fine(Nu(merge([P.casing(*D["su"], "ebony"), P.reveal(*D["su"], .26, "ebony", sill=True)])), .3), "frames"); v(fine(Su(merge([P.casing(*D["ki"], PW), P.reveal(*D["ki"], .22, PW, sill=True)])), .3), "frames"); v(fine(Wu(merge([P.casing(*D["ci"], "ebony"), P.reveal(*D["ci"], .26, "ebony", sill=True)])), .3), "frames")
    cr = PH.carve("crest", .92, .34, .040, 30, 12, "carve_gold", base=.002, skirt=.006); v(Nu(cr.mv((D["su"][0] + D["su"][1]) / 2, 2.75 + .46, .012)), "frames"); half = lambda s, w, h, f: f(w, h, s)
    def pair(Wq, d, nm, f, z=-.03):
        a, b, h = d; w = (b - a) / 2 - .003
        for s, t in ((1, "l"), (-1, "r")): g = f(w, h - .008, 1); g = g if s > 0 else g.sc(-1, 1, 1); x = a + .001 if s > 0 else b - .001; v(fine(Wq(g.mv(x, .005, z)), .3), f"door_{nm}_{t}", at(Wq, x, .005, z))
    pair(Nu, D["su"], "su", lambda w, h, s: merge([P.door_leaf(w, h, [(.13, .22, w - .13, .92), (.13, 1.10, w - .13, 1.98), (.13, 2.12, w - .13, h - .14)], .055, "ebony", handle="right"), *[PH.carve("rose", .16, .16, .016, 10, 10, "carve_gold", base=.001, skirt=.003).mv(w / 2, y, .029) for y in (.57, 1.54, 2.36)]])); pair(Su, D["ki"], "ki", port_leaf); pair(Wu, D["ci"], "ci", quilt_leaf, -.05)
    for i, ((y, k), d) in enumerate(zip(GD, gx)):
        v(fine(Eu(merge([P.casing(*d, "mahog"), P.reveal(d[0], d[1], d[2], .06, "mahog")])), .3), "frames"); lf = P.door_leaf(.894, 2.142, P.two_panel(.894, 2.142), .045, "mahog", handle="right"); g = [lf, ST.plaque(f"no{k}", .085).mv(.447, 1.60, .0235)]
        g += [ST.hanger("hang0" if i != 1 else "hang1", .095, (4, -3, 6)[i]).mv(.894 - .065, 1.05, .062)]; v(fine(Eu(merge(g).mv(d[0] + .003, .004, -.028)), .3), f"door_g{i}", at(Eu, d[0] + .003, .004, -.028))
    # ---- cinema: lit sign, posters, ropes
    yc = 10.90 - YA; v(Wu(ST.lit_sign("cinema", 1.10).mv(yc, 2.35 + .50, .02)), "sign"); R.light("area", at(Wu, yc, 2.35 + .50, .16), 7, 2, dir=[1, 0, -.35], size=(1.0, .18)); v(fine(Wu(ST.poster(0, .92, seed=1).mv(9.50 - YA + .02, 1.62, .004)), .3), "posters"); v(fine(Nu(ST.poster(1, 1.02).mv(.62, 1.64, .004)), .3), "posters")
    for y, s in ((9.98, -1), (11.82, 1)): v(ST.stanchion().mv(-1.86, y, ZT), "posters"); v(ST.rope([-1.86, y, ZT + .86], [XB + .03, y, ZT + .90], .13), "posters"); v(Wu(lathe([[0, 0], [.030, 0], [.028, .008], [.012, .014], [.012, .030], [0, .032]], 14, "brass").mv(y - YA, .90, 0)), "posters"); col.append(dict(s=[-1.86, y, XB, y], t=.10, z=[ZT, ZT + 1.]))
    # ---- fuse box
    fx, fy = YB - 4.65, 1.12; f = ST.fuse_box(); M_ = lambda g: Eu(g.mv(fx, fy, 0)); v(M_(merge([f["box"], f["guts"]])), "fuse"); v(M_(f["veins"]), "fuse"); v(M_(f["heart"]), "fuse_heart", at(Eu, fx, fy + .408, .088)); v(Eu(f["door"].mv(fx - .29, fy, .170)), "fuse_door", at(Eu, fx - .29, fy, .170)); R.alt["fuse_door"] = 1; R.light("point", at(Eu, fx, fy + .52, .30), .8, 3, r=.05)
    ps = [[[fx - .16, fy + .84, .05], [fx - .16, 3.10, .05]], [[fx - .02, fy + .84, .05], [fx - .02, 3.10, .05]], [[fx + .14, fy + .84, .05], [fx + .14, 2.55, .05], [fx + .75, 2.55, .05], [fx + .75, 3.10, .05]], [[fx + .05, fy, .05], [fx + .05, .02, .05]]]; v(Eu(merge([SM.pipe_run(p, .017, "iron") for p in ps])), "fuse")
    # ---- lamps
    def bracket(Wq, x, y, seed, grp, e=8.): v(Wq(PH.sconce(seed).mv(x, y, .004)), "sconces"); p = at(Wq, x, y + .233, .154); FL.append([round(float(q), 3) for q in p] + [grp]); R.light("point", p + [0, 0, .02], e, grp, r=.05)
    for k, (Wq, x, y) in enumerate(((Nl, 4.24, 3.05), (Sl, XP + 4.66, 5.72), (Nl, .95, ZM + 1.78), (Sl, XP + 7.95, ZM + 1.78), (El, 2.70, 1.95), (Eu, YB - 1.16, 1.78), (Eu, YB - 3.40, 1.78), (Eu, YB - 7.84, 1.78), (Eu, YB - 9.46, 1.78), (Eu, YB - 11.55, 1.78), (Wu, .62, 1.78), (Su, .52, 1.78))): bracket(Wq, x, y, k, 0)
    for x in (D["su"][0] - .34, D["su"][1] + .34): bracket(Nu, x, 1.86, 30 + int(x), 2, 9.)
    d = SB.dims("chand"); s = 1.0 / d[2]; v(fine(SB.geo("chand", n=7000).sc(s), .16).mv(XC, 6.60, HC - .19 - 1.0), "chandelier", [XC, 6.6, HC - .19]); [R.light("point", [XC + .30 * np.cos(a), 6.60 + .30 * np.sin(a), HC - .19 - .72], 13, 1, r=.08) for a in np.arange(5) * 1.2566 + .3]
    mt, gs, bu = ST.lantern(.90, .23, 3.15); [v(g.mv(-5.9, mid, 10.0), "lantern", [-5.9, mid, 10.0]) for g in (mt, bu, gs)]; R.light("point", [-5.9, mid, 10.0 - 3.15 - .48], 42, 1, r=.09)
    # ---- half landing: curtains, plants, a tall clock
    cu = [X.curtain(.92, 5.62, 7, .058, 60 + s, "drape").mv((W0 - YS - .10 - .92) if s < 0 else (WY - YS + .10), ZM + .012, .11) for s in (-1, 1)]; v(Wl(merge(cu)), "curtains"); rd = [tube([[x, 8.31, .11] for x in np.linspace(.32, 5.08, 7)], .019, 10, "brass")] + [lathe([[0, 0], [.034, .010], [.044, .034], [.034, .058], [.014, .072], [.019, .085]], 14, "brass").rot("y", 90 * s_).mv(x, 8.31, .11) for x, s_ in ((.24, 1), (5.16, -1))] + [rbox(.022, .05, .11, .004, "brass").mv(x, 8.31, .055) for x in (.36, 2.70, 5.04)]; v(Wl(merge(rd)), "curtains")
    pl = lambda k, s: merge([SB.geo(k, prim=0, n=1500), SB.geo(k, prim=1)]).sc(s)
    for k, x, y, z, s, a in (("tall", -8.42, 4.22, ZM, 1.0, 30), ("tall", -8.42, 8.56, ZM, 1.05, 200), ("plant", -6.10, 6.10, 0, .95, 80), ("plant", -2.46, 6.42, 0, .85, 140)): v(pl(k, s).rot("z", a).mv(x, y, z), "plants"); col.append(dict(c=[x, y, .24], z=[z, z + 1.1]))
    PB.put(R, FU.longcase("mahog"), -7.20, YS + .16, ZM, 180); col.append(b_(-7.48, YS, -6.92, YS + .32, ZM + 2.3, ZM))
    sp = fine(SB.geo("spool", n=3600), .2); v(sp.copy().rot("z", 200).mv(-7.35, 8.50, ZM), "chairs"); col.append(dict(c=[-7.35, 8.50, .30], z=[ZM, ZM + .8])); v(sp.copy().rot("z", 118).mv(-4.95, 6.38, 0), "chairs")                      # one chair alone at the bottom of the well, its back to the stairs
    # ---- the upper hall
    y = 5.70; d = SB.dims("console"); v(fine(SB.geo("console", n=3600), .2).rot("z", -90).mv(XE - .02 - d[1] / 2, y, ZT), "console"); cz = ZT + d[2]; xk = XE - .02 - d[1] / 2; col.append(up(XE - .06 - d[1], y - d[0] / 2, XE, y + d[0] / 2, .9)); jr = fine(SB.geo("jar", n=2000), .16); dj = SB.dims("jar"); [v(jr.copy().sc(1.12).rot("z", 40 * s).mv(xk, y + s * .42, cz), "console") for s in (-1, 1)]; [R.light("point", [xk - .02, y + s * .42, cz + dj[2] * 1.12 * .80], 7, 1, r=.07) for s in (-1, 1)]
    mi = FU.gilt_mirror(.66, .98); [v(Eu(g.mv(YB - y, 1.06, .012)), k) for k, g in mi.items()]; sm += [g.rot("z", a).mv(x_, y_, cz) for g, x_, y_, a in ((SM.photo(.11, .15, 3, "gilt"), xk - .02, y - .10, -80), (SM.letters(3), xk - .06, y + .14, 60), (SM.stack(2, 7), xk + .02, y + .15, 30), (SM.alarm_clock(), xk - .02, y - .22, -100))]
    y = 8.65; d = SB.dims("settee"); v(fine(SB.geo("settee", n=5200), .24).rot("z", -90).mv(XE - .03 - d[1] / 2, y, ZT), "settee"); col.append(up(XE - .05 - d[1], y - d[0] / 2, XE, y + d[0] / 2, .9)); v(Eu(PT.framed("sea", .92, 1, .028, seed=31).mv(YB - y, 1.92, .012)), "pictures")
    y = 2.35; d = SB.dims("bench"); v(fine(SB.geo("bench", n=2400), .2).rot("z", 90).mv(XB + .03 + d[1] / 2, y, ZT), "settee"); col.append(up(XB, y - d[0] / 2, XB + .05 + d[1], y + d[0] / 2, .7)); v(Wu(PT.framed("coach", .98, 2, .028, seed=32).mv(y - YA, 1.80, .012)), "pictures")
    y = 11.60; d = SB.dims("armoire"); v(fine(SB.geo("armoire", n=3000), .2).rot("z", -90).mv(XE - .02 - d[1] / 2, y - .02, ZT), "console"); col.append(up(XE - .05 - d[1], y - d[0] / 2 - .02, XE, y + d[0] / 2, 1.1)); v(fine(PH.vase(.30), .1).mv(XE - .02 - d[1] / 2, y + .02, ZT + d[2]), "console"); v(P.bouquet(12, True).mv(XE - .02 - d[1] / 2, y + .02, ZT + d[2] + .29), "console")
    # stairs: pictures step by step
    for Wq, x, z, key, w, st in ((Nl, XA - XW + .95, ZM - .95 * SL + 2.10, "interior", .62, 0), (Nl, XA - XW + 2.95, ZM - 2.95 * SL + 2.10, "lane", .80, 2), (Nl, 5.0, 5.75, "storm", 1.35, 1), (Sl, XP - XB + .95, ZT - .95 * SL + 1.95, "wood", .66, 1), (Sl, XP - XB + 2.95, ZT - 2.95 * SL + 2.02, "horseman", .84, 0)): v(Wq(PT.framed(key, w, st, .032, seed=int(x * 10)).mv(x, z, .012)), "pictures")
    # the wardrobe that will fall; the table for the doll's house; what the guests left at their doors
    wx, wy = 1.22, YB - .30; al = FU.almirah(.90, .50, 2.26); v(merge([g.copy() for g in al.values()]).mv(wx - .02, wy, ZT), "wardrobe", [wx - .02, wy, ZT]); R.alt["wardrobe"] = 1; ty = 8.75; v(fine(J.table(1.10, .72, .76), .2).mv(XC, ty, ZT), "table", [XC, ty, ZT]); col.append(up(XC - .56, ty - .37, XC + .56, ty + .37, .8, id="table")); pt_ = fine(SB.geo("pot", n=1500), .12); dp = SB.dims("pot"); v(pt_.mv(XC, ty, ZT + .76), "table", [XC, ty, ZT]); v(P.bouquet(9, True).mv(XC, ty, ZT + .76 + dp[2] * .96), "flowers_dead")
    import suite as SU
    for y, x, k, sd in ((2.08, 1.34, "ox", 3), (6.86, 1.36, "pump", 5), (10.10, 1.30, "child", 8), (10.42, 1.36, "brown", 9)): v(SU.pair(k, sd).rot("z", -90 + 8 * np.sin(sd)).mv(x, y, ZT + .002), "shoes") if hasattr(SU, "pair") else None
    tz = SB.dims("tray"); v(fine(SB.geo("tray", n=900), .15).rot("z", -84).mv(1.42, 2.62, ZT), "shoes"); zz = ZT + .014
    sm += [g.rot("z", a).mv(x, y, z) for g, x, y, z, a in ((SM.plate(), 1.40, 2.56, zz, 0), (SM.cup(), 1.50, 2.74, zz, 40), (SM.bread(), 1.40, 2.56, zz + .018, 30), (SM.apple(), 1.32, 2.72, zz, 0), (SM.newspaper(), 1.42, 7.34, ZT + .002, -78), (SM.letters(2), 1.52, 10.66, ZT + .002, 20), (SM.top_hat(), XB + .28, 2.62, ZT + SB.dims("bench")[2] - .01, 30), (SM.cane(), XB + .16, 3.02, ZT, 0), (SM.alarm_clock(), XE - .16, 11.42, ZT + SB.dims("armoire")[2], -80), (SM.photo(.12, .16, 6), XE - .14, 11.72, ZT + SB.dims("armoire")[2], -100), (SM.boots(), 1.60, 1.46, ZT, -90))]
    for k, x, y, a, z in ((0, -2.30, 12.42, 4, 0), (1, -2.02, 12.16, -14, 0), (3, -1.72, 12.40, 70, 0)): v(ST.suitcase(.62 - .08 * (k == 3), .42 - .05 * (k == 3), .19, k).rot("z", a).mv(x, y, ZT + z), "luggage"); col.append(dict(c=[x, y, .22], z=[ZT, ZT + .5]))
    v(ST.trunk().rot("z", 90).mv(XB + .32, 1.12, ZT), "luggage"); col.append(up(XB, .64, XB + .60, 1.60, .6))
    cxx, cyy = 1.20, 1.02; v(fine(ST.bell_cart(), .3).rot("z", 8).mv(cxx, cyy, ZT), "cart"); col.append(up(cxx - .55, cyy - .34, cxx + .55, cyy + .34, 1.9)); v(merge([ST.suitcase(.58, .40, .18, 2).mv(-.18, .05, .262), ST.suitcase(.44, .32, .16, 1).rot("z", 90).mv(.33, 0, .262)]).rot("z", 8).mv(cxx, cyy, ZT), "cart")
    for k, (o, m, sd) in enumerate(((-.20, "coat", 3), (.02, "velvet_g", 5), (.22, "coat", 8))): v(less(FU.coat(.46, .98, m, sd), 1700).rot("z", 90 + 6 * k).mv(o, 0, 1.80).rot("z", 8).mv(cxx, cyy, ZT), "cart")
    # ---- webs and dust
    wb = [PH.web(np.array(p, float), a, b, k) for p, a, b, k in (([XW + .02, YN - .02, HC - .47], [.75, 0, 0], [0, 0, -.8], "corner"), ([XE - .02, YA + .02, HC - .55], [0, .7, 0], [0, 0, -.7], "corner"), ([XA + .02, Y1 + .02, 2.6], [.5, 0, 0], [0, .5, -.3], "corner"), ([XE - .02, YB - .02, HC - .56], [-.6, 0, 0], [0, 0, -.7], "corner"))]; v(merge(wb), "webs")
    # ---- light from outside, what must stay dark
    R.light("area", [XW - 1.0, mid, 6.3], 300, 4, dir=[1, 0, -.42], size=(2.6, 3.8)); R.light("area", [-5.9, mid, HC + 1.75], 120, 4, dir=[.12, 0, -1], size=(3.6, 2.7)); R.light("area", [XW - .9, mid + .7, 5.8], 560, 5, dir=[1, -.22, -.24], size=(2.6, 3.8)); R.light("area", [-5.4, mid, HC + 1.75], 260, 5, dir=[0, 0, -1], size=(3.4, 2.6))
    bk = [quad([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], "black") for x0, y0, x1, y1, z in ((XB - .02, YA - .4, XE + .4, YB + .4, HC + .03), (XW - .1, YS - .1, sx0, YN + .1, HC + .03), (sx1, YS - .1, XB, YN + .1, HC + .03), (sx0, YS - .1, sx1, sy0, HC + .03), (sx0, sy1, sx1, YN + .1, HC + .03), (XB, YA - .4, XE + .4, YB + .4, ZT - .02), (XW - .1, YS - .1, XP + .1, YN + .1, -.03))]
    bk += [quad([*a, z0], [*b, z0], [*b, z1], [*a, z1], "black") for a, b, z0, z1 in (((XE + .10, YA - .4), (XE + .10, YB + .4), ZT - .1, HC + .1), ((XB - .4, YB + .28), (XE + .4, YB + .28), ZT - .1, HC + .1), ((XB - .4, YA - .24), (XE + .4, YA - .24), ZT - .1, HC + .1), ((XB - .28, YN), (XB - .28, YB + .4), ZT - .1, HC + .1), ((XB - .06, YA - .4), (XB - .06, YS), ZT - .1, HC + .1), ((XP + .32, YS), (XP + .32, YN + .1), -.1, ZT))]; R.block += bk
    # ---- what the game needs
    sm = [g for g in sm if g is not None]; v(merge(sm), "smalls"); s_ = lambda a, b, z0, z1, t=.08: dict(s=[round(float(q), 3) for q in (*a, *b)], t=t, z=[round(z0, 3), round(z1, 3)])
    col += [b_(XW - .3, YS, XW, YN, HC, ZM - .3), b_(XW, YS - .3, XB, YS, HC, 0), b_(XW, YN, XP, YN + .3, HC, 0), b_(XP, YN - .34, XP + .3, YN, ZT - .4), b_(XP, Y1, XP + .3, YN - 1.64, ZT - .4), b_(XA, Y1 - .1, XP, Y1, ZM - .1), b_(XB - .3, YA, XB, YS, HC, ZT - .1), b_(XB - .3, YN, XB, 10.10, HC, ZT - .1), b_(XB - .3, 10.10, XB - .02, 11.70, HC, ZT - .1, id="cinema"), b_(XB - .3, 11.70, XB, YB, HC, ZT - .1), b_(XE, YA, XE + .3, YB, HC, ZT - .1), b_(XB, YB, XC - .90, YB + .3, HC, ZT - .1), b_(XC - .9, YB + .02, XC + .9, YB + .3, HC, ZT - .1, id="suite"), b_(XC + .90, YB, XE, YB + .3, HC, ZT - .1), b_(XB, YA - .3, XC - .8, YA, HC, ZT - .1), b_(XC - .8, YA - .3, XC + .8, YA - .02, HC, ZT - .1, id="kitchen"), b_(XC + .8, YA - .3, XE, YA, HC, ZT - .1)]
    col += [s_((XP, Y2), (XB, Y2), 0, 2.4), *[s_((XB - k * RUN * 2, Y2), (XB - (k + 1) * RUN * 2, Y2), k * RISE * 2 - .3, (k + 1) * RISE * 2 + 1.0) for k in range(7)], s_((XA, Y1), (XA, Y2), ZM - .3, ZM + 1.1), *[s_((XA + k * RUN * 2, Y1), (XA + (k + 1) * RUN * 2, Y1), ZM + k * RISE * 2 - .3, ZM + (k + 1) * RISE * 2 + 1.0) for k in range(7)], s_((cx, CY[0]), (cx, YN), ZT - .1, ZT + 1.1), up(wx - .47, YB - .56, wx + .45, YB, 2.3, id="wardrobe")]
    R.meta.update(col=col, floor=[dict(b=[XB, YA, XE, YB], z=ZT, m="wood"), dict(b=[XC - .75, YA + .3, XC + .75, YB - .4], z=ZT + .008, m="carpet"), dict(b=[XW, YS, XA, YN], z=ZM, m="tile"), dict(b=[XA - .02, Y2, XB + .15, YN], z0=ZM, z1=0, ax="x", m="carpet"), dict(b=[XA - .15, YS, XB + .02, Y1], z0=ZM, z1=ZT, ax="x", m="carpet"), dict(b=[XB, Y1, XP + .4, YN], z=0, m="marble"), dict(b=[XA, Y1, XB, Y2], z=0, m="marble")],
        pt=dict(start=[XP + .1, 8.11, 0, 270], foot=[XB, 8.1, 0, 270], landing=[-7.7, 6.4, ZM, 270], window=[XW + .02, 6.4, WSIL, 90], top=[XB, 4.7, ZT, 90], fuse=[XE, 4.65, ZT + 1.55, 270], heart=[*[round(float(q), 3) for q in at(Eu, fx, fy + .408, .088)], 270], suite=[XC, YB, ZT, 180], kitchen=[XC, YA, ZT, 0], cinema=[XB, 10.90, ZT, 90], table=[XC, ty, ZT + .76, 0], finger=[XC, (bb[:, 1].min() + bb[:, 1].max()) / 2, HC, 0], wardrobe=[wx - .02, wy, ZT, 0], g0=[XE, 2.25, ZT, 270], g1=[XE, 7.0, ZT, 270], g2=[XE, 10.3, ZT, 270], pit=[-4.95, 6.38, 0, 0], lantern=[-5.9, mid, 10.0 - 3.15, 0], mirror=[XE, 5.7, ZT + 1.5, 270], cup=[XP - 1.33, Y1, 0, 0]),
        flames=FL, eye=[XC, 6.4, ZT + 1.62], box=[XW, YA, 0, XE, YB, HC], colors=[[1, .60, .27], [1, .64, .34], [1, .50, .20], [.40, .72, 1.0], [.40, .54, .95], [.78, .86, 1]], levels=[1, 1, 1, .3, .7, 0],
        probe_at=[[a, b, ZT + h] for a in (-1.6, .8) for b in (1.6, 3.6, 5.6, 7.6, 9.6, 11.6) for h in (.5, 1.6)] + [[-7.8, b, ZM + h] for b in (4.6, 6.4, 8.2) for h in (.5, 1.6)] + [[x, 8.1, ln(x) + h] for x in (-3.6, -5.2) for h in (.6, 1.6)] + [[x, 4.7, ZM + SL * (x - XA) + h] for x in (-3.6, -5.2) for h in (.6, 1.6)] + [[-2.45, 8.1, 1.2], [-4.6, 6.4, 1.0], [-4.6, 6.4, 5.5]])
    return R


if __name__ == "__main__": H.main(make)
