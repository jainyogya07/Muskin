"""python dining.py dining OUTDIR [--quick|--mid]   the room behind the last fight: everything warm, clean and laid for eight. One chair is empty.
x -3.6..3.6, y 0 (double door to the hall) .. 7.5 (the door out), ceiling 3.45. Table along y, 2.15..5.65; the empty chair at its south end, his plate holds only the key.
Groups: 0 chandelier, 1 candles (table, cake, brackets, mantel), 2 fire, 3 white light behind the door out, 4 moon through the arched window, 5 lightning.
Nodes: door_exit (not there while the room is baked, so group 3 can come in), door_hl_l/r, chair_me (slides back by itself), door_key, cycle, panes, cloth, mirror, flames in meta."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit, room as RM
from room import *
import house as H, props as P, props_hall as PH, props_bedroom as PB, smalls as SM, furnish as FU, paintings as PT, lux as X, joinery as J, story as ST, food as FD, cloth as CL, loop4 as L4
from landing import panel
from cinema import swag
from scan import Set, gain, tint
kit.TILE.update(silver_c=1., chrome_c=1., enamel_r=1., tyre=1., wall_w=1., food=1., brass_p=1., leather_t=1., black=1., bulb0=1., pnt_r=1., paint_w=1.6, cloth_w=.8)
RM.ALB.update(silver_c=.6, chrome_c=.5, enamel_r=.08, tyre=.02, wall_w=.5, food=.25, brass_p=.35, leather_t=.10, black=.02, bulb0=.6, crystal=.6, glass=.05, s_dine=.12, mirror=.2, pnt_r=.05, cloth_w=.5)
PW = "paint_w"; X0, X1, Y1, ZC = -3.6, 3.6, 7.5, 3.45; TY, TL, TW, TZ = 3.90, 3.50, 1.16, .768; A = lambda *q: np.array(q, float); fl = lambda g, c: g.chart(c, lambda V: V[:, :2])
def dine(): return Set("s_dine", dict(chair=("B07MQD2113", 1500, dict(tone=tint((.060, .005, .007), .92, .75))), rug=("B079KLHJWR", 1700, dict(tone=gain(.40, 1.25))), side=("B07FK1HLZ4", 1200, dict(tone=gain(.95, .9))), tall=("plant.floor-tall", 700, dict(solid=True)), console=("B07M6PK8SV", 760, dict(tone=gain(.55, 1.0)))), 4096)


def china(w=1.06, h=2.44, d=.36, seed=0):
    """glazed cabinet for the good plates: cupboard below, three shelves behind glass. wall frame, X centred, back at Z = 0. returns (wood, glass, things in smalls)"""
    hb = .88; t = .024; g = [rbox(w, .07, d, .004, PW, "x").mv(0, .035, d / 2), rbox(w, hb - .07, d - .01, .004, PW, "x").mv(0, .07 + (hb - .07) / 2, (d - .01) / 2), rbox(w + .05, .035, d + .035, .010, PW, "x").mv(0, hb + .0175, (d + .035) / 2)]; hw = w / 2
    for s in (-1, 1): g += [raised_panel(min(s * .03, s * (hw - .05)), .15, max(s * .03, s * (hw - .05)), hb - .07, PW, d - .009), lathe([[0, 0], [.008, 0], [.006, .010], [.014, .020], [.012, .030], [0, .034]], 12, "brass").mv(s * .055, .60, d - .008)]
    z0, z1 = hb + .035, h - .10; du = d - .07; g += [rbox(t, z1 - z0, du, .003, PW, "y").mv(s * (hw - .02 - t / 2), (z0 + z1) / 2, du / 2) for s in (-1, 1)] + [quad([-hw + .02, z0, .006], [hw - .02, z0, .006], [hw - .02, z1, .006], [-hw + .02, z1, .006], PW, 4, 6)]; sh = [z0 + .01] + [z0 + (z1 - z0) * k for k in (.30, .56, .80)]; g += [rbox(w - .09, .018, du - .03, .004, PW, "x").mv(0, y, (du - .03) / 2 + .004) for y in sh]
    co = np.array([[0, 0], [.012, .004], [.016, .020], [.034, .034], [.044, .052], [.050, .072], [.050, .095], [0, .100]]); g += [rbox(w - .036, .10, du + .004, .003, PW, "x").mv(0, h - .05, du / 2), sweep(co, [[hw - .02, z1, 0], [hw - .02, z1, du], [0, z1, du], [-hw + .02, z1, du], [-hw + .02, z1, 0]][::-1], PW, up=(0, 1, 0))]; gl = []
    for s in (-1, 1):                                                                            # two glass doors with bars
        a, b = (0.002, hw - .022) if s > 0 else (-hw + .022, -.002); f = .040; zf = du + .010; g += [rbox(f, z1 - z0 - .006, .020, .003, PW, "y").mv(x, (z0 + z1) / 2, zf) for x in (a + f / 2, b - f / 2)] + [rbox(b - a - 2 * f, f, .020, .003, PW, "x").mv((a + b) / 2, y, zf) for y in (z0 + f / 2 + .003, z1 - f / 2 - .003)]; ys = np.linspace(z0 + f, z1 - f, 5); g += [rbox(.012, z1 - z0 - 2 * f, .014, .002, PW, "y").mv((a + b) / 2, (z0 + z1) / 2, zf)] + [rbox(b - a - 2 * f, .012, .014, .002, PW, "x").mv((a + b) / 2, y, zf) for y in ys[1:-1]]
        gl.append(quad([a + f, z0 + f, zf], [b - f, z0 + f, zf], [b - f, z1 - f, zf], [a + f, z1 - f, zf], "glass", 1, 1)); g.append(lathe([[0, 0], [.007, 0], [.005, .008], [.012, .016], [.010, .024], [0, .027]], 12, "brass").mv(s * .022, (z0 + z1) / 2 - .1, zf + .010))
    sm = []; up_ = lambda q, x, y, z: q.rot("x", -90).mv(x, y, z)                                 # things that stand: z up -> Y up
    for i, y in enumerate(sh):
        y = y + .009; xs = np.linspace(-hw + .17, hw - .17, 4)
        if i in (0, 2): sm += [SM.plate(.105 if i else .125, ("porc_b", "porc_r")[(i // 2 + seed) % 2], 20).rot("x", -8).mv(x, y + .118 - .012 * (i > 0), .075) for x in xs]; sm += [up_(q, x, y, .20) for x, q in zip(xs + .11, (SM.cup("porc_b"), SM.cup("porc_b"), SM.cup("porc_b")))]
        elif i == 1: sm += [up_(FD.jug(.21), -.26, y, .14), up_(SM.plates(5, "porc_b", 20), .02, y, .14), up_(FD.dish(.10, .07, "silver"), .29, y, .14)]
        else: sm += [up_(g_, x, y, .13) for x, g_ in zip((-.30, -.12, .10, .30), (SM.jar(.13, .045, "porc_b"), FD.glass_water(), FD.dish(.085, .06, "porc_r"), SM.jar(.15, .045, "porc_w")))]
    return merge(g), merge(gl), FD.clean(merge(sm))


def napkin(): return merge([rbox(.085, .180, .0045, .002, "silk_red", "y").mv(0, 0, .0023), rbox(.080, .172, .0040, .002, "silk_red", "y").rot("z", 1.5).mv(.002, .002, .0064), rbox(.0865, .028, .0020, .0008, "silk_gold", "x").mv(0, -.052, .0092)])


def make(name):
    R = Room(name, 2048); v = R.vert; r = np.random.default_rng(12); SB = dine(); SB.build(); sm, tb, col, FL = [], [], [], []; b_ = lambda x0, y0, x1, y1, z1=3., z0=-.2, **q: dict(b=[round(float(e), 3) for e in (x0, y0, x1, y1)], z=[round(float(z0), 3), round(float(z1), 3)], **q); at = lambda Wl, x, y, z=0.: Wl(Geo([[x, y, z]], [[0, 0, 0]], [[0, 0]])).V[0]
    W_, E_, S_, N_ = Wall([X0, 0, 0], [0, 1, 0], [1, 0, 0]), Wall([X1, Y1, 0], [0, -1, 0], [-1, 0, 0]), Wall([X1, 0, 0], [-1, 0, 0], [0, 1, 0]), Wall([X0, Y1, 0], [1, 0, 0], [0, -1, 0]); e = lambda y: Y1 - y; LX = X1 - X0
    def flame(p, grp=1, w=0.): p = np.array(p, float); FL.append([round(float(q), 3) for q in p] + [grp]); w and R.light("point", p + [0, 0, .015], w, grp, r=.035)
    # ---- floor, ceiling, walls
    R.lmap(fl(quad([X0, 0, 0], [X1, 0, 0], [X1, Y1, 0], [X0, Y1, 0], "parquet", 7, 7), 0)); d = SB.dims("rug"); R.lmap(fl(SB.flat("rug", 5.0, 3.25, .010).rot("z", 90).mv(0, TY, 0), 1), "rug"); R.lmap(fl(quad([X0, Y1, ZC], [X1, Y1, ZC], [X1, 0, ZC], [X0, 0, ZC], "cp_white", 6, 6), 2))
    ww = (TY - .85, TY + .85, .60, 2.02); DX = (3.6 - .53, 3.6 + .53, 2.30); DH = (3.6 - .76, 3.6 + .76, 2.32); FP = e(TY); wp = "wp_dining"
    R.lmap(W_(J.wall_arch(Y1, .0, ZC, ww[0], ww[1], ww[2], ww[3], wp).chart(10, lambda V: V[:, :2]))); H.field(R, E_, 20, Y1, .88, ZC, [], wp); H.field(R, S_, 30, LX, .88, ZC, [(*DH[:2], 0, DH[2])], wp); H.field(R, N_, 40, LX, .88, ZC, [(*DX[:2], 0, DX[2])], wp)
    pw = lambda Wl, a, b, k, h=.98: b - a > .05 and v(fine(Wl(panel(b - a, h, PW, seed=k).mv(a, 0, 0)), .22), "panels"); pw(W_, 0, ww[0] - .14, 1); pw(W_, ww[1] + .14, Y1, 2); pw(W_, ww[0] - .14, ww[1] + .14, 3, .565); pw(E_, 0, FP - 1.0, 4); pw(E_, FP + 1.0, Y1, 5); pw(S_, 0, DH[0] - .14, 6); pw(S_, DH[1] + .14, LX, 7); pw(N_, 0, DX[0] - .14, 8); pw(N_, DX[1] + .14, LX, 9)
    pth = np.concatenate([np.linspace(a, b, 9)[:-1] for a, b in (([X0, 0, ZC], [X0, Y1, ZC]), ([X0, Y1, ZC], [X1, Y1, ZC]), ([X1, Y1, ZC], [X1, 0, ZC]), ([X1, 0, ZC], [X0, 0, ZC]))]); v(sweep(CORNICE * [.80, .62], pth, PW, up=(0, 0, 1), closed=True), "cornice"); v(sweep(np.array([[0, -.022], [.010, -.018], [.016, -.004], [.026, .004], [.020, .020], [0, .024]]), np.concatenate([np.linspace(a, b, 7)[:-1] for a, b in (([X0, 0, 2.86], [X0, Y1, 2.86]), ([X0, Y1, 2.86], [X1, Y1, 2.86]), ([X1, Y1, 2.86], [X1, 0, 2.86]), ([X1, 0, 2.86], [X0, 0, 2.86]))]), PW, up=(0, 0, 1), closed=True), "cornice")
    c = [[-1.95, 1.55], [-1.95, Y1 - 1.25], [1.95, Y1 - 1.25], [1.95, 1.55]]; p = np.concatenate([np.linspace(c[k], c[(k + 1) % 4], 8)[:-1] for k in range(4)]); pr = np.array([[-.045, 0], [-.045, -.010], [-.030, -.020], [-.014, -.014], [0, -.026], [.014, -.014], [.030, -.020], [.045, -.010], [.045, 0]]); v(sweep(pr, np.c_[p, np.full(len(p), ZC)], PW, up=(0, 0, 1), closed=True), "cornice"); v(PH.carve("rose", 1.10, 1.10, .050, 30, 30, "carve_white", base=.002, skirt=.008).rot("x", 180).mv(0, TY, ZC - .002), "cornice")
    # ---- window with the night behind it
    wd, gl, _ = J.arched_window(*ww, (4, 5), deep=.30, mat=PW); v(fine(W_(wd), .35), "window"); v(W_(gl), "panes"); zt = 3.02
    for s in (-1, 1): v(W_(X.curtain(.62, zt - .02, 6, .052, 50 + s, "silk_gold").mv(TY + (.92 if s > 0 else -.92 - .62), .012, .13)), "curtains"); v(W_(lathe([[0, 0], [.026, .008], [.036, .030], [.026, .052], [.010, .064], [0, .070]], 14, "gilt").rot("y", 90 * s).mv(TY + s * 1.62, zt, .13)), "curtains")
    v(W_(tube([[TY - 1.62, zt, .13], [TY + 1.62, zt, .13]], .017, 10, "gilt")), "curtains")
    for i in range(3): g = swag(1.06, .50, 20 + i); g.M[g.M == "velvet_r"] = "silk_gold"; v(W_(g.mv(TY - 1.58 + i * 1.05, zt + .02, .16)), "curtains")
    v(SM.radiator(15, .50).rot("z", 90).mv(X0 + .13, TY, 0), "smalls"); col.append(b_(X0, TY - .55, X0 + .24, TY + .55, .55)); sm += [g.rot("z", a).mv(X0 + .10, y, ww[2] + .001) for g, y, a in ((SM.blocks(), TY - .52, 20), (SM.photo(.10, .14, 5, "gilt"), TY + .55, 80))]
    # ---- fireplace, mirror
    s_, i_, g_ = J.chimney(1.90, 1.28, (1.02, .90), .24, "marble_top", "carve_white", .40, seed=5); q = lambda g: E_(g.mv(FP, 0, 0)); v(fine(q(s_), .16), "chimney"); v(fine(q(i_), .2), "chimney"); v(q(g_), "chimney"); gm = FU.gilt_mirror(1.36, 1.22, 1, 8); [v(E_(g.mv(FP, 2.02, .012)), n) for n, g in gm.items()]; R.light("area", at(E_, FP, .36, -.02), 24, 2, dir=[-1, 0, .10], size=(.62, .34)); R.light("point", at(E_, FP, .30, -.16), 6, 2, r=.10); FL.append([*[round(float(k), 3) for k in at(E_, FP, .24, -.14)], 2])
    col.append(b_(X1 - .30, TY - 1.0, X1, TY + 1.0, 1.4)); mz = 1.285; hear = quad([X1 - .72, TY - .95, .012], [X1 - .02, TY - .95, .012], [X1 - .02, TY + .95, .012], [X1 - .72, TY + .95, .012], "marble_black", 3, 8); v(hear, "chimney"); v(tube([[X1 - .02, TY - .95, .012], [X1 - .72, TY - .95, .012], [X1 - .72, TY + .95, .012], [X1 - .02, TY + .95, .012]], .014, 8, "brass"), "chimney")
    for s in (-1, 1): g, f = SM.candelabra(2, .30, "silver"); y = TY + s * .74; tb.append(g.mv(X1 - .15, y, mz)); [flame([X1 - .15 + a, y + b, mz + c], 1, 1.2 if k == 0 else 0) for k, (a, b, c) in enumerate(f)]
    vz = PH.vase(.24); v(fine(vz, .1).mv(X1 - .16, TY + .36, mz), "vases"); v(P.bouquet(5, False).mv(X1 - .16, TY + .36, mz + .23), "flowers"); sm += [g.rot("z", a).mv(X1 - k, y, mz) for g, k, y, a in ((SM.photo(.13, .17, 1, "gilt"), .14, TY - .42, -84), (SM.photo(.10, .13, 4, "silver"), .16, TY - .18, -100), (SM.alarm_clock(), .15, TY + .08, -90))]; v(SM.fire_tools().rot("z", -90).mv(X1 - .26, TY - 1.16, 0), "smalls"); v(SM.log_basket().rot("z", 10).mv(X1 - .34, TY + 1.32, 0), "smalls"); col += [dict(c=[X1 - .26, TY - 1.16, .14], z=[0, .8]), dict(c=[X1 - .34, TY + 1.32, .24], z=[0, .6])]
    # ---- the door out: dark, heavy, a lock as big as a hand; white light behind it
    v(fine(N_(merge([P.casing(*DX, PW), P.reveal(*DX, .30, PW, sill=True)])), .25), "frames"); v(N_(PH.carve("crest", .86, .30, .040, 30, 12, "carve_gold", base=.002, skirt=.006).mv(3.6, DX[2] + .40, .012)), "frames"); w, h = 1.06 - .006, DX[2] - .010
    lf = [P.door_leaf(w, h, [(.13, .20, w - .13, .84), (.13, 1.20, w / 2 - .05, h - .14), (w / 2 + .05, 1.20, w - .13, h - .14)], .062, "ebony", handle="none" if False else "right", hz=1.02)] + [rbox(.13, .235, .007, .003, "brass", "y").mv(w - .085, 1.045, .0345), lathe([[.0125, .0], [.0125, .0012], [0, .0012]], 18, "black").mv(w - .085, .985, .0382), rbox(.011, .034, .001, .0003, "black", "y").mv(w - .085, .966, .0389)] + [lathe([[.007, 0], [.006, .003], [0, .004]], 8, "brass").mv(w - .085 + a, 1.045 + b, .038) for a in (-.05, .05) for b in (-.10, .10)]
    v(fine(N_(merge(lf).mv(DX[0] + .003, .006, -.045)), .25), "door_exit", at(N_, DX[0] + .003, .006, -.045)); R.alt["door_exit"] = 7; R.light("area", [0, Y1 + 1.25, 1.35], 260, 3, dir=[0, -1, -.05], size=(1.5, 2.3))
    # ---- double door to the hall
    v(fine(S_(merge([P.casing(*DH, PW), P.reveal(*DH, .22, PW, sill=True)])), .3), "frames"); w, h = (DH[1] - DH[0]) / 2 - .003, DH[2] - .008
    for s, t in ((1, "l"), (-1, "r")): g = P.door_leaf(w, h, P.two_panel(w, h), .048, PW, handle="right"); g = g if s > 0 else g.sc(-1, 1, 1); x = DH[0] + .001 if s > 0 else DH[1] - .001; v(fine(S_(g.mv(x, .005, -.03)), .16), f"door_hl_{t}", at(S_, x, .005, -.03))
    # ---- table
    v(J.table(TL - .07, TW - .07, TZ - .020, "mahog").rot("z", 90).mv(0, TY, 0), "table"); v(CL.shell("tablecloth", "cloth_w", .0016).mv(0, TY, 0), "cloth"); col.append(b_(-TW / 2 - .03, TY - TL / 2 - .03, TW / 2 + .03, TY + TL / 2 + .03, .8, id="table")); T_ = lambda g, x, y, a=0, z=0.: tb.append(g.rot("z", a).mv(x, y, TZ + z))
    seats = [(-1, 2.95), (-1, 3.90), (-1, 4.85), (1, 2.95), (1, 3.90), (1, 4.85)]; cut = SM.cutlery(); gob = X.goblet(); cry = []
    def place(x, y, a, k, food=True):
        ca, sa = np.cos(np.radians(a)), np.sin(np.radians(a)); q = lambda g, u, w, z=0., t=0.: T_(g.rot("z", t), 0, 0, a, z) if False else tb.append(g.rot("z", t).mv(u, w, 0).rot("z", a).mv(x, y, TZ + z)); q(FD.thali(k) if food else FD.plate(.150), 0, 0); q(cut["fork"].copy(), -.180, -.01); q(cut["knife"].copy(), .180, -.01); q(cut["spoon"].copy(), .208, -.01); q(napkin(), -.262, -.005, .0, 3 * (k % 3 - 1)); q(FD.glass_water(), .185, .150); cry.append(gob.copy().mv(.115, .190, 0).rot("z", a).mv(x, y, TZ))
    for k, (s, y) in enumerate(seats): place(s * .395, y, -90 if s < 0 else 90, k)
    place(0, 5.44, 180, 6); place(0, 2.36, 0, 7, False); v(ST.door_key().rot("z", 62).mv(.012, 2.355, TZ + .0125), "door_key", [.012, 2.355, TZ + .0125])
    ck, fc = FD.birthday(); v(FD.clean(ck).mv(0, 2.915, TZ), "cake", [0, 2.915, TZ]); [flame([a, 2.915 + b, TZ + c], 1, .7 if k in (1, 5) else 0) for k, (a, b, c) in enumerate(fc)]
    for y in (3.44, 4.70): g, f = SM.candelabra(4, .42, "silver"); T_(g, 0, y); [flame([a, y + b, TZ + c], 1, 2.8 if k == 0 else 0) for k, (a, b, c) in enumerate(f)]
    for f, x, y, a in ((FD.SHEET["rice"], 0, 3.79, 90), (FD.SHEET["handi"], .0, 4.17, 200), (FD.SHEET["basket"], 0, 4.44, 30), (FD.SHEET["laddoos"], 0, 5.05, 20), (FD.SHEET["samosa"], -.40, 3.42, 0), (FD.SHEET["salad"], .41, 3.42, 40), (FD.SHEET["paneer"], -.41, 4.37, 0), (FD.SHEET["kheer"], .42, 4.36, 0), (FD.jug, .20, 2.64, 200), (FD.SHEET["papads"], -.21, 2.62, 0)): T_(f(), x, y, a)
    # ---- chairs
    d = SB.dims("chair"); ch = fine(SB.geo("chair", n=3800), .16); off = TW / 2 + .33
    for k, (s, y) in enumerate(seats): v(ch.copy().rot("z", (90 if s < 0 else -90) + r.uniform(-4, 4)).mv(s * (off + r.uniform(0, .05)), y, .010), "chairs"); col.append(dict(c=[round(s * (off + .02), 3), y, .29], z=[0, .95]))
    v(ch.copy().rot("z", 0).mv(0, 5.65 + .335, .010), "chairs"); v(ch.copy().rot("z", 180).mv(0, 2.15 - .335, .010), "chair_me", [0, 1.815, .010]); col += [dict(c=[0, 5.985, .29], z=[0, .95]), dict(c=[0, 1.815, .29], z=[0, .95], id="chair")]
    # ---- the good plates, the cycle, presents
    for k, x in enumerate((-2.93, 2.93)): a, b, c = china(seed=k); v(fine(N_(a.mv(x - X0, 0, 0)), .30), "china"); v(N_(b.mv(x - X0, 0, 0)), "china_glass"); v(N_(c.mv(x - X0, 0, 0)), "china"); col.append(b_(x - .55, Y1 - .40, x + .55, Y1, 2.5))
    g = merge(list(ST.cycle().values())); cx, cy_ = -2.12, 3.22; v(g.rot("y", -6).rot("z", -158).mv(cx, cy_, .0), "cycle", [cx, cy_, 0]); col.append(dict(s=[cx - .20, cy_ + .42, cx + .20, cy_ - .42], t=.24, z=[0, .8], id="cycle"))
    for w, d_, h, m, rb, x, y, a in ((.42, .32, .24, "silk_red", "silk_gold", 1.46, 7.02, 8), (.30, .30, .30, "silk_blue", "silk_gold", 1.98, 7.12, -14), (.26, .20, .12, "silk_gold", "silk_red", 1.44, 7.02, 24), (.34, .24, .16, "silk_green", "silk_red", 1.72, 6.70, 30)): v(ST.gift(w, d_, h, m, rb, int(x * 10) % 3).rot("z", a).mv(x, y, .24 if (w, m) == (.26, "silk_gold") else 0), "gifts")
    col.append(b_(1.18, 6.50, 2.20, 7.40, .5)); v(merge([ST.bunting([X0 + .10, Y1 - .10, 3.00], [-.02, Y1 - .10, 3.08], .20, 9, 1), ST.bunting([.02, Y1 - .10, 3.08], [X1 - .10, Y1 - .10, 3.00], .20, 9, 2)]), "bunting")
    # ---- side board on the south wall, clock, plants, rocking chair by the fire
    d = SB.dims("side"); sx = -2.30; v(fine(SB.geo("side", n=4200), .2).rot("z", 180).mv(sx, .03 + d[1] / 2, 0), "side"); col.append(b_(sx - d[0] / 2, 0, sx + d[0] / 2, .06 + d[1], 1.1)); sz = d[2]; sy = .03 + d[1] / 2
    for g, x, y, a in ((FD.SHEET["laddoos"](), sx - .52, sy, 10), (SM.fruit_bowl(3), sx + .02, sy - .02, 0), (FD.jug(.26), sx + .40, sy, 140), (SM.plates(6, "porc_b", 24), sx + .64, sy - .02, 0), (X.bottle(0) if False else SM.bottle(1), sx - .24, sy - .08, 0), (SM.bread(), sx - .22, sy + .10, 30)): g = g.rot("z", a).mv(x, y, sz); tb.append(g)
    cry += [gob.copy().mv(sx + .22 + .09 * (k % 2), sy - .13 + .09 * (k // 2), sz) for k in range(4)]; v(fine(S_(PT.framed("oysters", 1.30, 1, .03, seed=4).mv(X1 - sx, 1.98, .012)), .3), "pictures"); PB.put(R, FU.longcase("mahog", (2, 15)), 2.45, .16, 0, 180); col.append(b_(2.17, 0, 2.73, .32, 2.4))
    d = SB.dims("tall"); pl = lambda s: merge([SB.geo("tall", prim=0, n=1500), SB.geo("tall", prim=1)]).sc(s)
    for x, y, s, a in ((-3.22, .42, 1.0, 20), (3.20, .44, 1.02, 200)): v(pl(s).rot("z", a).mv(x, y, 0), "plants"); col.append(dict(c=[x, y, .24], z=[0, 1.2]))
    ro = less(L4.rocker(), 9500); v(ro.rot("z", 118).mv(2.52, 5.62, 0), "rocker", [2.52, 5.62, 0]); col.append(dict(c=[2.52, 5.62, .36], z=[0, 1.])); v(L4.ball().mv(2.16, 5.30, .052), "rocker", [2.52, 5.62, 0])
    d = SB.dims("console"); cy = 1.42; v(fine(SB.geo("console", n=2200), .2).rot("z", 90).mv(X0 + .02 + d[1] / 2, cy, 0), "side"); col.append(b_(X0, cy - d[0] / 2, X0 + .04 + d[1], cy + d[0] / 2, .9)); v(SM.gramophone().rot("z", 70).mv(X0 + .22, cy - .22, d[2]), "smalls"); sm += [SM.stack(3, 9).rot("z", 60).mv(X0 + .22, cy + .34, d[2]), SM.photo(.12, .16, 2, "gilt").rot("z", 100).mv(X0 + .14, cy + .16, d[2])]
    for Wl, x, z, key, w, st in ((W_, 1.42, 1.98, "champagne", .74, 1), (W_, 6.28, 1.92, "grapes", .72, 1), (E_, e(1.38), 1.90, "ship", 1.02, 0), (E_, e(6.42), 1.92, "eagle", .60, 2)): v(fine(Wl(PT.framed(key, w, st, .032, seed=int(x * 7)).mv(x, z, .012)), .3), "pictures")
    sm += [SM.ball_toy().mv(-2.12, 5.22, 0), SM.drum().rot("z", 20).mv(-2.62, 5.62, 0), SM.spinning_top().rot("x", 62).mv(-1.96, 5.62, .035), SM.blocks().rot("z", 40).mv(-2.30, 5.94, 0)] + [ST.party_hat(seed=k).rot("z", 50 * k).mv(x, y, z) for k, x, y, z in ((0, sx - .70, sy + .06, sz),)]
    # ---- lamps
    for k, (Wl, x) in enumerate(((W_, 2.44 - .10), (W_, 5.36 + .10), (E_, e(TY - 1.34)), (E_, e(TY + 1.34)), (S_, DH[0] - .42), (S_, DH[1] + .42), (N_, DX[0] - .40), (N_, DX[1] + .40))): v(Wl(PH.sconce(k).mv(x, 1.78, .004)), "sconces"); flame(at(Wl, x, 1.78 + .233, .154), 1, 2.6)
    br, cr, _ = X.crystal_chandelier(.50, 3, .95, .30, seed=6, bulb="bulb0"); v(br.mv(0, TY, ZC - .05), "chandelier", [0, TY, ZC]); v(cr.mv(0, TY, ZC - .05), "crystals", [0, TY, ZC]); [R.light("point", [.30 * np.cos(a), TY + .30 * np.sin(a), ZC - .92], 8.5, 0, r=.10) for a in np.arange(5) * 1.2566]
    R.light("area", [X0 - 2.2, TY + 1.2, 3.6], 170, 4, dir=[1, -.45, -.85], size=(1.6, 1.6)); R.light("area", [X0 - 1.5, TY, 1.7], 420, 5, dir=[1, 0, -.12], size=(2.6, 2.2))
    v(merge(cry), "crystal_ware"); v(FD.clean(merge(tb)), "dinner"); v(FD.clean(merge([g for g in sm if g is not None])), "smalls")
    # ---- dark outside, walls to bump into
    R.block += [quad([X0 - .02, 0, 0], [X0 - .02, ww[0], 0], [X0 - .02, ww[0], ZC], [X0 - .02, 0, ZC], "black"), quad([X0 - .02, ww[1], 0], [X0 - .02, Y1, 0], [X0 - .02, Y1, ZC], [X0 - .02, ww[1], ZC], "black"), quad([X0 - .4, -.32, -.1], [X1 + .4, -.32, -.1], [X1 + .4, -.32, ZC + .2], [X0 - .4, -.32, ZC + .2], "black"), quad([X1 + .5, -.3, -.1], [X1 + .5, Y1, -.1], [X1 + .5, Y1, ZC], [X1 + .5, -.3, ZC], "black"), quad([X0 - .1, -.3, ZC + .02], [X1 + .5, -.3, ZC + .02], [X1 + .5, Y1 + .4, ZC + .02], [X0 - .1, Y1 + .4, ZC + .02], "black"), quad([X0, Y1 + .02, 0], [-.55, Y1 + .02, 0], [-.55, Y1 + .02, ZC], [X0, Y1 + .02, ZC], "black"), quad([.55, Y1 + .02, 0], [X1 + .5, Y1 + .02, 0], [X1 + .5, Y1 + .02, ZC], [.55, Y1 + .02, ZC], "black"), quad([-.55, Y1 + .02, DX[2] + .02], [.55, Y1 + .02, DX[2] + .02], [.55, Y1 + .02, ZC], [-.55, Y1 + .02, ZC], "black")]
    col += [b_(X0 - .3, 0, X0, Y1, 4), b_(X1, 0, X1 + .3, Y1, 4), b_(X0, -.3, -.76, 0, 4), b_(-.76, -.3, .76, -.03, 4, id="hall"), b_(.76, -.3, X1, 0, 4), b_(X0, Y1, -.53, Y1 + .3, 4), b_(-.53, Y1 + .03, .53, Y1 + .3, 4, id="exit"), b_(.53, Y1, X1, Y1 + .3, 4)]
    R.meta.update(col=col, floor=[dict(b=[X0, 0, X1, Y1], z=0, m="wood"), dict(b=[-1.62, TY - 2.5, 1.62, TY + 2.5], z=.010, m="carpet")], flames=FL,
        pt=dict(start=[0, .55, 0, 0], chair=[0, 1.815, 0, 0], key=[.012, 2.355, TZ + .012, 0], cake=[0, 2.915, TZ, 0], exit=[0, Y1, 0, 0], lock=[.53 - .085 - .003, Y1 - .02, .98, 0], hall=[0, 0, 0, 180], window=[X0, TY, 1.35, 270], mirror=[X1, TY, 2.02, 90], cycle=[cx, cy_, 0, 158], fire=[X1, TY, .3, 90], maa=[-off, 2.95, 0, 90], papa=[0, 5.985, 0, 180], dadi=[off, 2.95, 0, 270], c1=[-off, 3.90, 0, 90], c2=[-off, 4.85, 0, 90], c3=[off, 3.90, 0, 270], c4=[off, 4.85, 0, 270], rocker=[2.52, 5.62, 0, 118]),
        window=[ww[0], ww[1], ww[2], ww[3]], eye=[0, 1.2, 1.7], box=[X0, 0, 0, X1, Y1, ZC], colors=[[1, .72, .42], [1, .56, .22], [1, .42, .14], [1.0, .97, .92], [.42, .58, .95], [.72, .82, 1.0]], levels=[1, 1, 1, 0, .8, 0],
        probe_at=[[a, b, h] for a in (-2.8, -1.45, 1.45, 2.8) for b in (.8, 2.4, 3.9, 5.4, 6.8) for h in (.5, 1.5)] + [[0, b, h] for b in (1.0, 1.8, 6.6) for h in (.5, 1.5)] + [[0, b, 1.6] for b in (2.9, 4.6)])
    return R


if __name__ == "__main__": H.main(make)
