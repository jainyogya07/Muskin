"""python library.py library OUTDIR [--quick|--mid]   the library behind the locked door of the hallway: two storeys of old books, a gallery all round, an imperial staircase under a great window.
x -5.5..5.5, y 0 (double door) .. 15, 7.6 m high; south of the door a short vestibule. Gallery floor z 3.75. One bay of the west wall is a door: behind it a stone door leads down to the chapel.
Groups: 0 reading lamps and the small lamps over the cases, 1 two iron wheels with candles, 2 fire, 3 candle brackets on the gallery, 4 moon in the great window, 5 lightning.
Nodes: books_full (as found) | books_left + books_heap (after 2:15), secret_case + secret_books, stone_door, cup_N (doors of the base cupboards), door_in_l/r, almirah_l/r of two wardrobes, globe, pendulum."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit, room as RM
from room import *
import house as H, props as P, props_hall as PH, props_bedroom as PB, smalls as SM, furnish as FU, paintings as PT, lux as X, joinery as J
from house import CORNICE
from scan import Set, gain, tint
kit.TILE.update(cp_gold_d=1.4, brass_p=1.0, lacquer=1.0, drape=.9, leather_t=1.0, books=1.0, black=1.0)
RM.ALB.update(cp_gold_d=.10, brass_p=.35, lacquer=.02, drape=.06, leather_t=.10, black=.02, books=.075, bulb0=.6, glass=.05, s_lib=.12, runner=.07)
A = lambda *q: np.array(q, float); fl = lambda g, c: g.chart(c, lambda V: V[:, :2])
X0, X1, Y1, HT = -5.5, 5.5, 15.0, 7.6; BZ, BU, GX, GY = 3.75, 3.55, 4.05, 1.45            # gallery floor, underside, inner edges
LY, LZ, SY, RX = 12.9, 1.85, 13.4, 1.3                                                       # half landing: front edge, height; side flights start at x = RX and lie at y > SY
FY = 6.6                                                                                     # fireplace, east wall
LOW = [.82, 1.34, 1.80, 2.22, 2.62, 3.02]; UP = [3.87, 4.34, 4.78, 5.20, 5.60, 5.97]; BASE = (.82, .55); CD = .34
def lib(): return Set("s_lib", dict(wing=("B07DBGPV4C", 1300), chest=("B07MJJWXFG", 1500, dict(tone=tint((.060, .016, .012), .85, .42))), chair=("B07MQD2113", 760, dict(tone=tint((.040, .030, .016), .9, .22))), banker=("B07MHMSDJL", 420), round=("B07M6PKM7Q", 700), floorl=("B07DBDY58B", 460, dict(solid=True)), rug1=("B079KLHJWR", 1500, dict(tone=gain(.62, .95))), rug2=("B075ZDXBR4", 1100, dict(tone=gain(.40, 1.0))), ped=("B07DBB7FVL", 520), stag=("B07B8PXMTK", 620, dict(tone=tint((.115, .070, .038), .95, .16))), clock=("B07B8NZMZF", 640), clock2=("B07B8PXTVL", 420), bask=("B07HSMVFKY", 480), demi=("B07M6PK8SV", 620), ivy=("plant.floor-tall", 820, dict(solid=True, tones={0: tint((.020, .024, .022), .82, .42)}))), 4096)


def slab_edge(R, p):
    """front of the gallery: mouldings in mahogany with a gilt line"""
    pr = np.array([[-.10, -.030], [.004, -.030], [.012, -.022], [.012, -.010], [.004, .004], [.004, .120], [.012, .130], [.030, .142], [.050, .165], [.058, .185], [.058, .200], [-.10, .200]]); q = np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(np.subtract(b, a)) / .5) + 1))[:-1] for a, b in zip(p, p[1:])] + [np.array(p[-1:])])
    R.vert(sweep(pr, [[x, y, BU] for x, y in q], "mahog", up=(0, 0, 1))); R.vert(sweep(np.array([[.004, .052], [.012, .056], [.012, .070], [.004, .074]]), [[x, y, BU] for x, y in q], "gilt", up=(0, 0, 1)))


def odd(seed, w, h):
    """something that stands between the books"""
    r = np.random.default_rng(seed); k = int(r.integers(12)); f = (lambda: SM.photo(.12, .16, seed % 8, ("silver", "gilt")[seed % 2]), lambda: SM.alarm_clock(), lambda: SM.jar(.20, .055, "porc_b"), lambda: SM.candle_stub(.07), lambda: SM.music_box(), lambda: SM.stack(3, seed), lambda: SM.photo(.15, .20, seed % 8, "gilt"), lambda: SM.spinning_top(), lambda: SM.top_hat(), lambda: SM.drum(), lambda: SM.blocks(seed), lambda: merge([SM.inkwell(), SM.letters(seed).mv(.09, 0, 0)]))[k]
    g = f().rot("z", r.uniform(-25, 25)); z = np.ptp(g.V[:, 2]); return g if z < h else g.sc(h * .92 / z)


def heaps(seed=3):
    """everything on the floor: books in drifts along the cases, on the stairs, open and shut"""
    r = np.random.default_rng(seed); q = J.Q4(); H_ = {}
    def z0(x, y):
        if y < 10.2 or abs(x) > 1.2: return .004
        return min(10, int((y - 10.2) / .30) + 1) * .185 + .010 if y < LY else LZ + .008
    spots = [(-1, y, 270) for y in np.linspace(1.4, 12.4, 8)] + [(1, y, 270) for y in (1.4, 2.9, 4.4, 9.2, 10.6, 12.2)] + [(0, x, 250) for x in (-3.8, -2.4, 2.4, 3.8)]
    for side, t, n in spots:
        for i in range(n // 2):
            d = abs(r.normal(0, .50 if i % 3 else .95)); a = t + r.normal(0, .50); x, y = (side * (4.90 - d), a) if side else (a, .60 + d); y = float(np.clip(y, .62, 13.2)); x = float(np.clip(x, -4.88, 4.88))
            if abs(x) < 1.25 and y > 10.1: continue
            if x > 4.0 and 5.3 < y < 7.9: continue
            c = (round(x / .22), round(y / .22)); h = H_.get(c, 0.0); f = r.random()
            if f < .30 and h < .10: J.spread(q, x, y, z0(x, y) + h, r.uniform(0, 6.28), r, r.random() < .55); H_[c] = h + .035
            else: H_[c] = h + J.lying(q, x, y, z0(x, y) + h, r.uniform(0, 6.28), r, r.normal(0, .10) if h > 0 else 0) * .8
    for i in range(70):                                                                         # some reached the middle and the steps
        x, y = r.uniform(-1.05, 1.05) if i % 3 == 0 else r.uniform(-3.9, 3.9), r.uniform(10.3, 14.6) if i % 3 == 0 else r.uniform(1.8, 9.9)
        if -3.3 < x < -1.9 and 3.8 < y < 6.6 or 1.5 < x < 4.2 and 4.6 < y < 8.6: continue
        J.spread(q, x, y, z0(x, y), r.uniform(0, 6.28), r, r.random() < .5) if r.random() < .5 else J.lying(q, x, y, z0(x, y), r.uniform(0, 6.28), r)
    for side in (-1, 1):                                                                        # the gallery
        for i in range(120): d = abs(r.normal(0, .28)); J.lying(q, side * (5.10 - d), r.uniform(.6, 14.4), BZ + .006 + .02 * (i % 3), r.uniform(0, 6.28), r, r.normal(0, .05))
    return q.geo("books")


def make(name):
    R = Room(name, 2048); v = R.vert; rn = np.random.default_rng(6); W_, E_, S_, N_ = Wall([X0, 0, 0], [0, 1, 0], [1, 0, 0]), Wall([X1, Y1, 0], [0, -1, 0], [-1, 0, 0]), Wall([X1, 0, 0], [-1, 0, 0], [0, 1, 0]), Wall([X0, Y1, 0], [1, 0, 0], [0, -1, 0]); SB = lib(); SB.build(); sm = []
    b_ = lambda x0, y0, x1, y1, z1=3., z0=0, **q: dict(b=[round(float(e), 3) for e in (x0, y0, x1, y1)], z=[z0, z1], **q); col = []; dw, dh = .80, 2.72; fh = HT - .24; e = lambda y: Y1 - y; FL = []
    # ---- shell
    R.lmap(fl(quad([X0, 0, 0], [X1, 0, 0], [X1, SY, 0], [X0, SY, 0], "parquet", 10, 12), 0)); [v(g) for g in J.coffer(X0, X1, 0, Y1, HT, 4, 6, "mahog", "cp_gold_d", .20, .24)]
    wx = (X0 * 0 + 5.5 - 1.6, 5.5 + 1.6); wb, ws = 2.78, 5.40; R.lmap(N_(J.wall_arch(X1 - X0, 0, fh, *wx, wb, ws, "wp_library").chart(1, lambda V: V[:, :2])))
    for i, (Wl, ln) in enumerate(((W_, Y1), (E_, Y1), (S_, X1 - X0))): g = quad([0, 6.1, .0], [ln, 6.1, .0], [ln, fh, .0], [0, fh, .0], "wp_library", int(ln), 1); R.lmap(Wl(g.chart(2 + i, lambda V: V[:, :2])))
    for Wl, ln in ((W_, Y1), (E_, Y1), (S_, 11), (N_, 11)): n = int(ln / .5); v(Wl(sweep(CORNICE, [[q, fh, 0] for q in np.linspace(0, ln, n + 1)], "mahog", up=(0, 1, 0))))
    # ---- vestibule and the double door
    v(fine(S_(P.casing(5.5 - dw, 5.5 + dw, dh, "mahog")), .3)); v(fine(S_(P.reveal(5.5 - dw, 5.5 + dw, dh, .30, "mahog", sill=True)), .3)); vx, vy, vz, vb = 1.15, -2.5, 2.95, -.30
    for q in (quad([-vx, vy, 0], [vx, vy, 0], [vx, vb, 0], [-vx, vb, 0], "oak_floor", 3, 4), quad([-vx, vy, 0], [-vx, vb, 0], [-vx, vb, vz], [-vx, vy, vz], "wp_library", 4, 4), quad([vx, vb, 0], [vx, vy, 0], [vx, vy, vz], [vx, vb, vz], "wp_library", 4, 4), quad([vx, vy, 0], [-vx, vy, 0], [-vx, vy, vz], [vx, vy, vz], "wp_library", 3, 4), quad([-vx, vy, vz], [-vx, vb, vz], [vx, vb, vz], [vx, vy, vz], "mahog", 3, 4), quad([-vx, vb, 0], [-dw, vb, 0], [-dw, vb, vz], [-vx, vb, vz], "wp_library", 1, 4), quad([dw, vb, 0], [vx, vb, 0], [vx, vb, vz], [dw, vb, vz], "wp_library", 1, 4), quad([-dw, vb, dh], [dw, vb, dh], [dw, vb, vz], [-dw, vb, vz], "wp_library", 2, 1)): v(fine(q, .4), "vestibule")
    for a, b, n in ((A(-vx, vy, 0), A(-vx, vb, 0), 1), (A(vx, vb, 0), A(vx, vy, 0), -1)):
        ln = np.linalg.norm(b - a); Wl = Wall(a, (b - a) / ln, [n, 0, 0]); g = [quad([0, 0, .012], [ln, 0, .012], [ln, 1.05, .012], [0, 1.05, .012], "mahog", 4, 3), sweep(SKIRT * [1, .8], [[0, 0, .012], [ln, 0, .012]], "mahog", up=(0, 1, 0)), sweep(DADO + [0, 1.05], [[0, 0, .0], [ln, 0, .0]], "mahog", up=(0, 1, 0))] + [raised_panel(k * ln / 3 + .07, .28, (k + 1) * ln / 3 - .07, .92, "mahog", .013) for k in range(3)]; v(fine(Wl(merge(g)), .3), "vestibule")
    ds = 1.10; q = [quad([5.5 - ds, 0, .02], [5.5 - dw - .13, 0, .02], [5.5 - dw - .13, 3.55, .02], [5.5 - ds, 3.55, .02], "mahog", 1, 8), quad([5.5 + dw + .13, 0, .02], [5.5 + ds, 0, .02], [5.5 + ds, 3.55, .02], [5.5 + dw + .13, 3.55, .02], "mahog", 1, 8), quad([5.5 - dw - .13, dh + .12, .02], [5.5 + dw + .13, dh + .12, .02], [5.5 + dw + .13, 3.55, .02], [5.5 - dw - .13, 3.55, .02], "mahog", 4, 2), raised_panel(5.5 - .86, dh + .20, 5.5 + .86, 3.46, "mahog", .021)]; v(fine(S_(merge(q)), .3))
    for s, nm in ((-1, "door_in_l"), (1, "door_in_r")): lw, lh = dw - .003, dh - .008; lay = [(.12, .24, lw - .12, .98), (.12, 1.18, lw - .12, 2.00), (.12, 2.14, lw - .12, lh - .15)]; g = P.door_leaf(lw, lh, lay, .05, "mahog", handle="right", off=(s * .3 + .6, .2)).mv(0, .006, 0); g = g if s < 0 else g.sc(-1, 1, 1); v(fine(Wall([s * dw, -.10, 0], [1, 0, 0], [0, 1, 0])(g).flip(), .3), nm, [s * dw, -.10, 0])
    # ---- the cases
    def case(Wl, xs, zs, d, seed, base=None, top=.45, lod=0, ends=(False, False), nodoor=(), node="static", books="books", **k):
        gp = []; w, b = J.bookcase(list(xs), zs, d, seed, base, "mahog", top, lod, ends=ends, nodoor=nodoor, gaps=gp, **k); [sm.append(Wl(less(odd(int(rn.integers(1 << 30)), gw, gh), 420 if not lod else 240).rot("x", -90).mv(gx, gz, d * .52))) for gx, gz, gw, gh in gp]; v(fine(Wl(w), .8), node); v(Wl(b), books + "_full"); w2, l = J.bookcase(list(xs), zs, d, seed + 500, base, "mahog", top, lod, full=.10, ends=ends, lean=.5, **k); l is not None and v(Wl(l), books + "_left"); w2 = None
    wy = np.linspace(.55, 13.3, 9); SEC = 5; cups = {0: 0, 1: 1, 3: 2, 4: 3}
    case(W_, wy[:SEC + 1], LOW, CD, 11, BASE, nodoor=(1, 2, 4)); case(W_, wy[SEC + 1:], LOW, CD, 12, BASE, nodoor=(0,)); ea = np.linspace(e(5.22), e(.55), 4); eb = np.linspace(e(13.3), e(7.98), 5); case(E_, eb, LOW, CD, 13, BASE, nodoor=(1, 3), ends=(False, True)); case(E_, ea, LOW, CD, 14, BASE, nodoor=(0, 2), ends=(True, False))
    case(S_, np.linspace(0, 4.40, 4), LOW, CD, 15, BASE, ends=(False, True), nodoor=(1,)); case(S_, np.linspace(6.60, 11.0, 4), LOW, CD, 16, BASE, ends=(True, False), nodoor=(1,)); n = 0
    for Wl, xs, ids in ((W_, wy, (1, 2, 4, 6)), (E_, eb, (1, 3)), (E_, ea, (0, 2)), (S_, np.linspace(0, 4.40, 4), (1,)), (S_, np.linspace(6.60, 11.0, 4), (1,))):
        for i in ids:
            a, c = xs[i], xs[i + 1]; m = (a + c) / 2; y0, y1 = .173, BASE[0] - .099
            for x, k in ((a + .083, 1), (c - .083, -1)): o = Wl(Geo([[x, y0, BASE[1] + .006]], [[0, 0, 0]], [[0, 0]])).V[0]; v(Wl(J.cup_door(m - .003 - a - .083, y1 - y0, "mahog", k).mv(x, y0, BASE[1] + .006)), f"cup_{n}", o); n += 1
    ncup = n; uy = np.linspace(.36, 14.98, 10); case(W_, uy, UP, .30, 21, None, .32, 1); case(E_, np.linspace(.02, 14.64, 10), UP, .30, 22, None, .32, 1); case(S_, np.linspace(.36, 10.64, 8), UP, .30, 23, None, .32, 1)
    for Wl, ln in ((W_, Y1), (E_, Y1), (S_, 11)): n = int(ln / .7); v(Wl(sweep(np.array([[0, .12], [.316, .12], [.320, .10], [.320, .012], [.326, 0]])[::-1], [[q, BZ, 0] for q in np.linspace(0, ln, n + 1)], "mahog", up=(0, 1, 0))))
    # ---- the bay that is a door, and what it hides
    a, c = wy[SEC], wy[SEC + 1]; w, b = J.bookcase([a, c], LOW, CD, 31, BASE, "mahog", .45); hg = [X0 + BASE[1], a + .01, 0]; back = quad([c, 0, -.004], [a, 0, -.004], [a, 3.5, -.004], [c, 3.5, -.004], "mahog", 3, 6); v(fine(W_(merge([w, back])), .8), "secret_case", hg); v(W_(b), "secret_books", hg)
    nd = -1.05; st = []; m = (a + c) / 2; ox0, ox1, ob, osp = m - .52, m + .52, .0, 1.62; st += [quad([a, 0, 0], [c, 0, 0], [c, 0, nd], [a, 0, nd], "slab", 3, 2), quad([a, 0, nd], [a, 0, 0], [a, 2.75, 0], [a, 2.75, nd], "ashlar", 3, 5), quad([c, 0, 0], [c, 0, nd], [c, 2.75, nd], [c, 2.75, 0], "ashlar", 3, 5), quad([a, 2.75, 0], [c, 2.75, 0], [c, 2.75, nd], [a, 2.75, nd], "ashlar", 3, 2)]; st[0] = st[0].mv(0, .004, 0); wa = J.wall_arch(c - a, 0, 2.75, ox0 - a, ox1 - a, 0, osp, "ashlar").mv(a, 0, nd); st.append(wa)
    arc = [[ox1, 0], [ox1, .8]] + [[m + .52 * np.cos(t), osp + .52 * np.sin(t)] for t in np.linspace(0, np.pi, 15)] + [[ox0, .8], [ox0, 0]]; st.append(sweep(np.array([[-.02, -.30], [-.02, .02], [.0, .055], [.03, .062], [.055, .050], [.075, .058], [.115, .058], [.125, .03], [.125, 0]]), [[x, y, nd] for x, y in arc], "stonecut", up=(0, 0, 1))); v(fine(W_(merge(st)), .35), "stone_arch")
    k = [[m + .515 * np.cos(t), osp + .515 * np.sin(t)] for t in np.linspace(0, np.pi, 15)]; pl = np.array([[ox0 + .005, .006], [ox1 - .005, .006]] + k); V = np.c_[pl, np.full(len(pl), nd - .12)]; c0 = np.array([[m, 1.0, nd - .12]]); V = np.r_[c0, V]; n_ = len(pl); sd = [Geo(V, [[0, i, i % n_ + 1] for i in range(1, n_ + 1)], V[:, :2] / 1.6, "stonecut", 30)]; sd[0].F = np.array([[0, i, i % n_ + 1] for i in range(1, n_ + 1)])
    sd += [J.PH.carve("rose", .54, .54, .045, 26, 26, "stone_c" if False else "carve_white", base=.004, skirt=.01).mv(m, 1.42, nd - .118), tube([[m + .085 * np.cos(t), .98 + .085 * np.sin(t), nd - .080] for t in np.linspace(0, 2 * np.pi, 21)], .011, 8, "iron", caps=False), lathe([[.05, 0], [.05, .012], [.03, .024], [0, .03]], 14, "iron").mv(m, 1.065, nd - .118)]; so = W_(Geo([[ox0, 0, nd - .12]], [[0, 0, 0]], [[0, 0]])).V[0]; v(fine(W_(merge(sd)), .2), "stone_door", so); v(W_(quad([ox0 - .1, 0, nd - .32], [ox1 + .1, 0, nd - .32], [ox1 + .1, 2.3, nd - .32], [ox0 - .1, 2.3, nd - .32], "black")), "stone_arch")
    # ---- fireplace: a panelled breast, chimney piece, mirror
    fx = e(FY); bw = 1.36; dz = .30; br = [quad([fx - bw, 0, dz], [fx + bw, 0, dz], [fx + bw, 3.55, dz], [fx - bw, 3.55, dz], "mahog", 6, 8), quad([fx - bw, 0, 0], [fx - bw, 0, dz], [fx - bw, 3.55, dz], [fx - bw, 3.55, 0], "mahog", 1, 8), quad([fx + bw, 0, dz], [fx + bw, 0, 0], [fx + bw, 3.55, 0], [fx + bw, 3.55, dz], "mahog", 1, 8)]; ow, oh = 1.10, .94
    br[0].keep(~((np.abs(br[0].V[br[0].F].mean(1)[:, 0] - fx) < ow / 2 + .02) & (br[0].V[br[0].F].mean(1)[:, 1] < oh))); br = [H_ for H_ in (quad([fx - bw, 0, dz], [fx - ow / 2, 0, dz], [fx - ow / 2, 3.55, dz], [fx - bw, 3.55, dz], "mahog", 2, 9), quad([fx + ow / 2, 0, dz], [fx + bw, 0, dz], [fx + bw, 3.55, dz], [fx + ow / 2, 3.55, dz], "mahog", 2, 9), quad([fx - ow / 2, oh, dz], [fx + ow / 2, oh, dz], [fx + ow / 2, 3.55, dz], [fx - ow / 2, 3.55, dz], "mahog", 3, 6), br[1], br[2])]
    br += [raised_panel(fx + s * 1.17 - .13, .30, fx + s * 1.17 + .13, 1.30, "mahog", dz + .001) for s in (-1, 1)] + [raised_panel(fx + s * 1.17 - .13, 1.46, fx + s * 1.17 + .13, 3.0, "mahog", dz + .001) for s in (-1, 1)] + [sweep(CORNICE * [.6, .6], [[q, 3.55, dz] for q in np.linspace(fx - bw, fx + bw, 6)], "mahog", up=(0, 1, 0))]; v(fine(E_(merge(br)), .4))
    s_, i_, g_ = J.chimney(2.06, 1.32, (ow, oh), .22, "marble_black", "carve_white", .38, seed=3); T_ = lambda g: E_(g.mv(fx, 0, dz)); v(fine(T_(s_), .25), "chimney"); v(fine(T_(i_), .2), "chimney"); v(T_(g_), "chimney"); gm = FU.gilt_mirror(1.42, 1.26, 1, 5); [v(E_(g.mv(fx, 2.20, dz + .012)), f"over{'' if n == 'mirror' else '_glass'}") for n, g in gm.items()]
    hearth = quad([fx - 1.05, .006, dz + .75], [fx + 1.05, .006, dz + .75], [fx + 1.05, .006, dz + .2], [fx - 1.05, .006, dz + .2], "marble_black", 6, 2); v(E_(hearth)); v(E_(PB.sweep(np.array([[0, 0], [.012, 0], [.012, .010], [0, .010]]), [[fx - 1.05, 0, dz + .2], [fx - 1.05, 0, dz + .75], [fx + 1.05, 0, dz + .75], [fx + 1.05, 0, dz + .2]], "brass", up=(0, 1, 0)) if hasattr(PB, "sweep") else hearth))
    # ---- gallery: slab, edge, columns, railing
    for q in (quad([X0, 0, BZ], [-GX, 0, BZ], [-GX, Y1, BZ], [X0, Y1, BZ], "oak_floor", 4, 30), quad([GX, 0, BZ], [X1, 0, BZ], [X1, Y1, BZ], [GX, Y1, BZ], "oak_floor", 4, 30), quad([-GX, 0, BZ], [GX, 0, BZ], [GX, GY, BZ], [-GX, GY, BZ], "oak_floor", 18, 4)): v(q)
    for q in (quad([-GX, 0, BU], [X0, 0, BU], [X0, SY, BU], [-GX, SY, BU], "mahog", 3, 24), quad([X1, 0, BU], [GX, 0, BU], [GX, SY, BU], [X1, SY, BU], "mahog", 3, 24), quad([GX, 0, BU], [-GX, 0, BU], [-GX, GY, BU], [GX, GY, BU], "mahog", 16, 3)): v(q)
    slab_edge(R, [[-GX, SY + .02], [-GX, GY], [GX, GY], [GX, SY + .02]]); cy = [1.52, 4.45, 7.38, 10.32, 13.25]; ic = J.iron_column(BU, .052); ic.M[ic.M == "iron"] = "steel_b"
    for s in (-1, 1):
        for y in cy: v(ic.copy().rot("z", 45 * 0).mv(s * (GX + .06), y, 0)); col.append(dict(c=[round(s * (GX + .06), 3), y, .10], z=[0, BU]))
        for y in cy: v(sweep(np.array([[-.07, 0], [-.07, -.05], [-.05, -.07], [.05, -.07], [.07, -.05], [.07, 0]]), [[s * GX, y, BU], [s * (X1 - .3), y, BU]], "mahog", up=(0, 0, 1)))
    for x in (-1.36, 1.36): v(ic.copy().mv(x, GY + .06, 0)); col.append(dict(c=[x, GY + .06, .10], z=[0, BU]))
    rx = GX - .035; ry = GY + .035; g, w = J.balustrade([[-rx, SY + .06, BZ], [-rx, ry, BZ], [rx, ry, BZ], [rx, SY + .06, BZ]]); v(g, "rail"); v(w, "rail"); nw = J.newel(1.10, ball=False)
    for x, y in ((-rx, ry), (rx, ry)): v(nw.copy().mv(x, y, BZ), "rail")
    # ---- stairs
    g, c, b = J.flight(10, 2.4, .30, .185, "oak_dark", 1.45, riser="mahog"); [v(fine(q.mv(0, 10.2, 0), .4), "stairs") for q in (g, c, b)]; v(quad([-RX, LY, LZ], [RX, LY, LZ], [RX, Y1, LZ], [-RX, Y1, LZ], "oak_dark", 8, 7), "stairs"); rq = quad([-.725, LY - .02, LZ + .006], [.725, LY - .02, LZ + .006], [.725, Y1 - .25, LZ + .006], [-.725, Y1 - .25, LZ + .006], "runner", 5, 6); rq.UV = np.stack([rq.V[:, 0] / 1.45 + .5, rq.V[:, 1] / 1.5], -1); v(rq, "stairs")
    for s in (-1, 1):
        g, c, b = J.flight(10, Y1 - SY, .30, .19, "oak_dark", .95, z0=LZ, riser="mahog"); [v(fine(q.rot("z", -90 * s).mv(s * RX, (SY + Y1) / 2, 0), .4), "stairs") for q in (g, c, b)]
        Ws = Wall([s * 1.2, 10.2, 0], [0, 1, 0], [s, 0, 0]); q = J.stringer(10, .30, .185); q = q if s > 0 else q; g = Ws(q); g = g if s < 0 else g.flip(); v(fine(g, .5), "stairs"); q = quad([0, 0, 0], [SY - LY, 0, 0], [SY - LY, LZ, 0], [0, LZ, 0], "mahog", 1, 4); g = Wall([s * RX, LY, 0], [0, 1, 0], [s, 0, 0])(q); v(g if s < 0 else g.flip(), "stairs"); q = quad([0, 0, 0], [RX - 1.2, 0, 0], [RX - 1.2, LZ, 0], [0, LZ, 0], "mahog", 1, 4); v((lambda g: g)(Wall([1.2, LY, 0], [1, 0, 0], [0, -1, 0])(q) if s > 0 else Wall([-RX, LY, 0], [1, 0, 0], [0, -1, 0])(q)), "stairs")
        Wp = Wall([s * RX, SY, 0], [s, 0, 0], [0, -1, 0]); q = merge([J.stringer(10, .30, .19, LZ), quad([2.7, 0, 0], [4.2, 0, 0], [4.2, BU, 0], [2.7, BU, 0], "mahog", 3, 8), *[raised_panel(.14 + k * .82, .30, .84 + k * .82, 1.62, "mahog", .001) for k in range(5)], sweep(SKIRT * [1, .8], [[k, 0, .0] for k in np.linspace(0, 4.2, 9)], "mahog", up=(0, 1, 0)), sweep(DADO + [0, 1.80], [[k, 0, 0] for k in np.linspace(0, 4.2, 9)], "mahog", up=(0, 1, 0))]); g = Wp(q); v(fine(g if s > 0 else g.flip(), .5), "stairs")
        for p in ([[s * 1.13, 10.32, .185], [s * 1.13, 12.93, LZ]], [[s * 1.23, 13.0, LZ], [s * 1.23, SY + .07, LZ]], [[s * 1.36, SY + .07, LZ + .19], [s * rx, SY + .07, BZ]]): g, w = J.balustrade(p); v(g, "rail"); v(w, "rail")
        for x, y, z, k in ((1.13, 10.20, 0, True), (1.18, 12.96, LZ, False), (1.24, SY + .07, LZ, False), (rx, SY + .07, BZ, False)): v(J.newel(1.24 if k else 1.12, ball=k).mv(s * x, y, z), "rail")
        Wn = Wall([s * RX, Y1, 0], [s, 0, 0], [0, -1, 0]); q = [[a, LZ + .19 + a / .30 * .19, 0] for a in np.linspace(0, 2.7, 9)]; q = merge([sweep(np.array([[0, -.10], [.016, -.10], [.016, .17], [.008, .19], [0, .19]]), q, "mahog", up=(0, 1, 0)), sweep(DADO + [0, .92], q, "mahog", up=(0, 1, 0))]); g = Wn(q); v(g if s > 0 else g.flip(), "stairs")
    for i, (x, y, z) in enumerate(((-1.13, 10.20, 1.24), (1.13, 10.20, 1.24))): pass
    # ---- the great window
    wd, gl, _ = J.arched_window(*wx, wb, ws, (4, 6), deep=.34, mat="mahog"); v(fine(N_(wd), .4), "window"); v(N_(gl), "panes"); zt = 7.17; v(N_(merge([tube([[5.5 - 2.75, zt, .13], [5.5 + 2.75, zt, .13]], .020, 10, "brass"), *[lathe([[0, 0], [.03, .012], [.042, .04], [.03, .07], [0, .085]], 14, "brass").rot("y", s * 90).mv(5.5 + s * 2.75, zt, .13) for s in (-1, 1)]])), "curtains")
    for s in (-1, 1): v(N_(X.curtain(.92, zt - 2.62, 7, .060, 40 + s, "drape").mv(5.5 + (1.72 if s > 0 else -1.72 - .92), 2.62, .10)), "curtains")
    # ---- rails for the ladders, two ladders
    for Wl, ln, ys in ((W_, 13.2, None), (E_, None, None)):
        for a, c in ([(.70, 13.2)] if Wl is W_ else [(e(13.2), e(8.1)), (e(5.1), e(.7))]): v(Wl(merge([tube([[a, 2.96, CD + .062], [c, 2.96, CD + .062]], .011, 8, "brass")] + [tube([[x, 2.96, CD + .062], [x, 2.96, CD + .01]], .008, 6, "brass") for x in np.linspace(a + .1, c - .1, max(3, int((c - a) / 1.6)))])))
    ld = J.ladder(3.05); v(ld.copy().rot("z", 90).mv(X0 + CD + .062 + .505, 3.70, 0), "ladder_w"); v(ld.copy().rot("z", -90).mv(X1 - CD - .062 - .505, 10.6, 0), "ladder_e"); col += [b_(X0, 3.46, X0 + 1.0, 3.94), b_(X1 - 1.0, 10.36, X1, 10.84)]
    # ---- carpets
    q = quad([-.75, .35, .010], [.75, .35, .010], [.75, 10.16, .010], [-.75, 10.16, .010], "runner", 4, 20); q.UV = np.stack([q.V[:, 0] / 1.5 + .5, q.V[:, 1] / 1.5], -1); R.lmap(fl(q, 6), "carpet"); R.lmap(fl(SB.flat("rug1", 2.45, 3.12, .008).mv(2.95, FY, 0), 7), "carpet") if False else R.lmap(fl(SB.flat("rug1", 3.12, 2.45, .008).rot("z", 90).mv(2.95, FY, 0), 7), "carpet"); R.lmap(fl(SB.flat("rug2", 2.0, 2.9, .009).mv(-2.62, 5.2, 0), 8), "carpet")
    # ---- reading table
    tx, ty, tz = -2.62, 5.2, .77; v(fine(J.table(2.5, 1.12, tz), .2).rot("z", 90).mv(tx, ty, 0), "table"); col.append(b_(tx - .58, ty - 1.28, tx + .58, ty + 1.28, .8)); ch = fine(SB.geo("chair", n=3200), .2)
    for x, y, a in ((-3.42, 4.62, 88), (-3.38, 5.86, 97), (-1.72, 4.70, -96), (-1.62, 5.98, -62)): v(ch.copy().rot("z", a).mv(x, y, .009), "chairs"); col.append(dict(c=[x, y, .28], z=[0, .95]))
    bl = fine(SB.geo("banker", n=1500), .1)
    for y, a in ((4.42, 90), (5.98, 90)): v(bl.copy().rot("z", a).mv(tx, y, tz), "lamps")
    for g, x, y, a in ((SM.open_book(seed=2), -2.92, 4.72, -84), (SM.open_book(seed=5), -2.30, 5.72, 100), (SM.stack(5, 41), -2.40, 4.14, 20), (SM.stack(3, 42), -2.85, 6.28, 70), (SM.inkwell(), -2.60, 5.16, 0), (SM.paper(n="letter", seed=3), -2.88, 5.30, 95), (SM.paper(n="letter", seed=4), -2.34, 5.10, -70), (SM.letters(4), -2.40, 4.98, 25), (SM.candle_stub(.07), -2.64, 4.86, 0), (SM.cup(), -2.26, 5.40, 60), (SM.pocket_watch(), -2.72, 5.50, 30), (SM.photo(.13, .17, 4), -2.52, 6.32, -30), (SM.ashtray(), -2.98, 5.62, 0)): sm.append(g.rot("z", a).mv(x, y, tz))
    # ---- by the fire
    w = fine(SB.geo("wing", n=5200), .2)
    for x, y, a in ((3.42, 5.14, 128), (3.42, 8.06, 52)): v(w.copy().rot("z", a).mv(x, y, .009), "wing"); col.append(dict(c=[x, y, .44], z=[0, 1.1]))
    v(fine(SB.geo("chest", n=7000), .22).rot("z", 90).mv(1.98, FY, .009), "sofa"); col.append(b_(1.56, FY - .92, 2.40, FY + .92, .8)); v(fine(SB.geo("round", n=2600), .16).mv(3.20, FY, .009), "sofa"); col.append(dict(c=[3.20, FY, .52], z=[0, .5])); rz = SB.dims("round")[2] + .009
    for g, x, y, a in ((SM.open_book(seed=8), 3.02, FY - .16, 75), (SM.stack(3, 44), 3.42, FY + .20, 10), (SM.cup(), 3.08, FY + .22, 100), (SM.candelabra(3)[0], 3.34, FY - .22, 20)): sm.append(g.rot("z", a).mv(x, y, rz))
    lx, ly = 3.92, 8.62; v(fine(SB.geo("floorl", n=1800), .15).rot("z", 40).mv(lx, ly, 0), "lamps"); col.append(dict(c=[lx, ly, .15], z=[0, 1.5])); sm += [SM.fire_tools().rot("z", 90).mv(X1 - dz - .32, FY + 1.18, .006), SM.log_basket().mv(X1 - dz - .36, FY - 1.20, .006), SM.coal_scuttle().rot("z", 200).mv(X1 - dz - .62, FY - .86, .006)]
    mz = 1.32; sm += [E_(g.rot("x", -90).mv(fx + x, mz, dz + .14)) for g, x in ((SM.candelabra(3)[0], -.82), (SM.candelabra(3)[0], .82), (SM.alarm_clock(), .0), (SM.photo(.13, .17, 1), -.42), (SM.photo(.11, .15, 7, "gilt"), .36), (SM.jar(.18, .05, "porc_b"), .58), (SM.candle_stub(.09), -.62))]
    # ---- along the back wall: two wardrobes, a tall clock, a stag; clocks that all say 2:15
    al = FU.almirah(.95, .52, 2.28)
    for k, (x, nm) in enumerate(((-3.35, "a"),)):
        q = PB.Parts({n + "_" + nm: g.copy() for n, g in al.items()}, {n + "_" + nm: o for n, o in getattr(al, "o", {}).items()}) if hasattr(PB, "Parts") else al; PB.put(R, q, x, SY - .035 - .26, 0, 0); col.append(b_(x - .52, SY - .60, x + .52, SY, 2.4))
    PB.put(R, FU.longcase(), 4.72, SY - .04 - .15, 0, 0); col.append(b_(4.45, SY - .34, 5.0, SY, 2.3)); v(fine(SB.geo("ped", n=1500), .2).mv(-4.72, SY - .30, 0)); pz = SB.dims("ped")[2]; col.append(dict(c=[-4.72, SY - .30, .22], z=[0, 1.2])); sm.append(SM.globe().mv(-4.72, SY - .30, pz))
    sd = SB.dims("stag"); k = .62 / sd[2]; v(fine(SB.geo("stag", n=3000).sc(k), .12).rot("z", 180).mv(0, .03 + sd[1] * k / 2, 2.90), "stag", [0, .04, 3.12]); ck = SB.dims("clock"); q = fine(SB.geo("clock", n=2600), .14); v(q.mv(0, Y1 * 0 + SY - .02, 0).mv(2.02, -.0, .62) if False else q.copy().rot("z", 180).mv(0, 0, 0).mv(0, .30 + ck[1] / 2 + .02, 0).mv(-3.4, 0, 6.14 - .0), "clocks")
    # ---- small things: stacks on the floor, on the steps, on the gallery; plants, baskets, maps
    for k, (x, y, z, n, a) in enumerate(((-1.02, 9.62, 0, 7, 20), (-1.34, 9.40, 0, 4, 70), (1.42, 9.72, 0, 9, -15), (4.42, 9.1, 0, 6, 30), (-4.40, 1.35, 0, 8, 10), (-4.18, 1.70, 0, 4, 60), (4.30, 1.42, 0, 5, 100), (-1.0, 10.35, .185, 3, 15), (1.02, 11.25, .74, 4, 80), (-.98, 13.9, LZ, 6, 40), (1.02, 14.2, LZ, 4, 10), (-4.4, 5.2, BZ, 6, 30), (-4.42, 9.8, BZ, 4, 0), (4.42, 3.2, BZ, 7, 10), (4.4, 12.2, BZ, 5, 50), (2.4, .62, BZ, 5, 20), (-2.2, .95, BZ, 3, 60), (4.0, 7.9, .008, 5, 40))): v(J.pile(n + 2, 60 + k).rot("z", a).mv(x, y, z), "piles"); col.append(dict(c=[x, y, .16], z=[z, z + .30]))
    iv = lambda s: merge([SB.geo("ivy", prim=0, n=1500), SB.geo("ivy", prim=1)]).sc(s)
    for x, y, s, a in ((-4.50, 12.3, 1.0, 20), (1.66, 10.35, .85, 90)): v(iv(s).rot("z", a).mv(x, y, 0), "plants"); col.append(dict(c=[x, y, .24], z=[0, 1.2]))
    v(fine(SB.geo("bask", n=2600), .2).sc(.75).mv(-1.72, 10.10, 0)); col.append(dict(c=[-1.72, 10.10, .24], z=[0, .5])); r = np.random.default_rng(9)
    sm += [SM.T([[-1.72 + r.normal(0, .04), 10.10 + r.normal(0, .04), .04], [-1.72 + r.normal(0, .09), 10.10 + r.normal(0, .09), .50 + r.uniform(0, .2)]], r.uniform(.012, .020), 10, "paper_o") for _ in range(7)]
    for k, x in enumerate((-2.05, -2.62)): sm.append(N_(SM.photo(.13, .17, k).mv(0, 0, 0)).mv(0, 0, 50) if False else SM.photo(.13, .17, k + 2).rot("z", 15 - 30 * k).mv(x + .25, 13.1, 0) if False else SM.playing(k).mv(-2.35 + .3 * k, 5.62, tz))
    # ---- pictures over the stairs, lamps
    v(N_(PT.framed("winter", 1.05, 1, seed=11).mv(5.5 - 3.55, 5.15, .012))); v(N_(PT.framed("castle", 1.05, 2, seed=12).mv(5.5 + 3.55, 5.15, .012))); lamps = []
    for Wl, xs in ((W_, (wy[1], wy[3], wy[5], wy[7])), (E_, (eb[1], eb[3], ea[1])), (S_, (2.93, 8.07))):
        for x in xs: v(Wl(J.shelf_lamp().mv(x, LOW[-1] + .16, CD + .004)), "lamps"); p = Wl(Geo([[x, LOW[-1] + .16 + .055, CD + .36]], [[0, 0, 0]], [[0, 0]])).V[0]; lamps.append(p); R.light("point", p, 4.2, 0, r=.05)
    for k, (Wl, x) in enumerate(((W_, uy[2]), (W_, uy[5]), (W_, uy[8]), (E_, e(uy[2])), (E_, e(uy[5])), (E_, e(uy[8])), (S_, 3.3), (S_, 7.7))): v(Wl(PH.sconce(k).mv(x, 5.30, .330)), "sconces"); p = Wl(Geo([[x, 5.30 + .233, .330 + .150]], [[0, 0, 0]], [[0, 0]])).V[0]; FL.append([round(float(q), 3) for q in p] + [3]); R.light("point", p + [0, 0, .02], 9, 3, r=.05)
    for k, y in enumerate((4.3, 8.7)):
        g, f = J.wheel(.86, 12, 2.2, 5 + k); v(g.mv(0, y, HT - .24), "wheel"); FL += [[round(x, 3), round(y + b, 3), round(HT - .24 + c, 3), 1] for x, b, c in f]
        for i in range(4): t = i * np.pi / 2 + .4; R.light("point", [.86 * np.cos(t), y + .86 * np.sin(t), HT - .24 - 2.2 + .30], 19, 1, r=.06)
    bz = SB.dims("banker"); [R.light("point", [tx, y, tz + bz[2] * .72], 9, 0, r=.05) for y in (4.42, 5.98)]; fz = SB.dims("floorl"); R.light("point", [lx - .22, ly - .20, fz[2] - .16], 9, 0, r=.05)
    for y in (-.25, .25): R.light("area", [X1 - dz - .02, FY + y, .32], 10, 2, dir=[-1, 0, .10], size=(.40, .34))
    R.light("point", [X1 - dz - .02 - .18, FY, .62], 4, 2, r=.10)
    R.light("area", [0, Y1 + 1.0, 5.6], 560, 4, dir=[0, -1, -.52], size=(3.0, 3.6)); R.light("area", [.9, Y1 + .9, 5.2], 560, 5, dir=[-.28, -1, -.30], size=(2.6, 3.8)); R.light("point", [0, vy + 1.1, 2.3], 7, 3, r=.06)
    R.block += [quad([X0 - 2, vy - .5, HT + .05], [X1 + .6, vy - .5, HT + .05], [X1 + .6, Y1 + .4, HT + .05], [X0 - 2, Y1 + .4, HT + .05], "black"), quad([X0 - .01, 0, 0], [X0 - .01, a, 0], [X0 - .01, a, HT], [X0 - .01, 0, HT], "black"), quad([X1 + .01, 0, 0], [X1 + .01, Y1, 0], [X1 + .01, Y1, HT], [X1 + .01, 0, HT], "black"), quad([X0, -.02, 2.9], [X1, -.02, 2.9], [X1, -.02, HT], [X0, -.02, HT], "black")]
    # ---- what the game needs
    sm = [g for g in sm if g is not None]; v(merge(sm), "smalls"); R.alt.update(books_full=0, books_left=1, books_heap=1, secret_books=0); v(heaps(), "books_heap"); ex = CD + .03
    sa, sc = wy[SEC], wy[SEC + 1]; base = BASE[1]
    col += [b_(X0 - .3, 0, X0 + base, sa), b_(X0 - .3, sc, X0 + base, SY), b_(X0 - .1, sa, X0 + base, sc, id="secret"), b_(X1 - base, 0, X1 + .3, 5.24), b_(X1 - base, 7.96, X1 + .3, SY), b_(X1 - dz - .24, 5.24, X1 + .3, 7.96, 1.4), b_(X1 - dz, 5.24, X1 + .3, 7.96), b_(X0, -.3, -1.10, base), b_(1.10, -.3, X1, base), b_(-1.10, -.3, -dw, .03), b_(dw, -.3, 1.10, .03),
            b_(-vx - .3, vy, -vx + .02, vb), b_(vx - .02, vy, vx + .3, vb), b_(-vx, vy - .3, vx, vy + .02), b_(X0, SY, -RX, SY + .12, 1.9), b_(RX, SY, X1, SY + .12, 1.9), b_(X0 - .3, 0, X0 + ex, Y1, HT, BZ - .1), b_(X1 - ex, 0, X1 + .3, Y1, HT, BZ - .1), b_(X0, -.3, X1, ex, HT, BZ - .1), b_(X0, Y1 - .03, X1, Y1 + .3, HT, 0)]
    for s in (-1, 1): r2 = lambda a, b, z0, z1, t=.08: dict(s=[round(float(q), 3) for q in (*a, *b)], t=t, z=[z0, z1]); col += [r2((s * 1.13, 10.2), (s * 1.13, 12.95), 0, 2.9), r2((s * 1.22, 12.95), (s * 1.22, SY + .07), 0, LZ + 1.1), r2((s * 1.24, SY + .07), (s * rx, SY + .07), LZ - .2, BZ + 1.1), r2((s * rx, SY + .07), (s * rx, ry), BZ - .1, BZ + 1.1)]
    col.append(dict(s=[-rx, ry, rx, ry], t=.08, z=[BZ - .1, BZ + 1.1]))
    R.meta.update(col=col, floor=[dict(b=[X0, 0, X1, SY], z=0, m="wood"), dict(b=[-.75, .35, .75, 10.16], z=.01, m="carpet"), dict(b=[-vx, vy, vx, 0], z=0, m="wood"), dict(b=[-1.2, 10.2 - .15, 1.2, LY + .02], z0=0, z1=LZ, ax="y", m="carpet"), dict(b=[-RX, LY, RX, Y1], z=LZ, m="carpet"), dict(b=[RX - .1, SY, GX, Y1], z0=LZ, z1=BZ, ax="x", m="carpet"), dict(b=[-GX, SY, -RX + .1, Y1], z0=BZ, z1=LZ, ax="x", m="carpet"), dict(b=[X0, 0, -GX, Y1], z=BZ, m="wood"), dict(b=[GX, 0, X1, Y1], z=BZ, m="wood"), dict(b=[-GX, 0, GX, GY], z=BZ, m="wood"), dict(b=[X0 - 1.05, sa, X0, sc], z=0, m="stone")],
        pt=dict(start=[0, -1.7, 0, 0], door=[0, 0, 0, 0], foot=[0, 9.7, 0, 0], landing=[0, 14.0, LZ, 180], window=[0, Y1 - .34, wb, 180], fire=[X1 - dz, FY, .3, 270], table=[tx, ty, tz, 0], secret=[X0 + base, (sa + sc) / 2, 0, 90], stone=[X0 - 1.05, (sa + sc) / 2, 0, 90], lean=[-rx, 5.4, BZ, 90], pram=[0, 14.2, LZ, 180], stag=[0, .02, 3.3, 0], mirror=[X1 - dz - .03, FY, 2.2, 270], cups=[ncup]),
        flames=FL, lamps=[[round(float(q), 3) for q in p] for p in lamps], eye=[0, 6.0, 1.7], box=[X0, vy, 0, X1, Y1, HT], colors=[[1, .60, .27], [1, .56, .24], [1, .42, .14], [1, .56, .24], [.40, .54, .95], [.78, .86, 1]], levels=[1, 1, 1, 1, .7, 0],
        probe_at=[[a, b, h] for a in (-3.2, -1.1, 1.1, 3.2) for b in (1.6, 4.0, 6.4, 8.8) for h in (.6, 1.7, 3.0)] + [[a, 10.9, h] for a in (-3.2, 3.2) for h in (.6, 1.7)] + [[a, 11.4, 1.9] for a in (-.6, .6)] + [[a, 14.0, 3.1] for a in (-.7, .7)] + [[s * 4.8, b, BZ + h] for s in (-1, 1) for b in (1.5, 5, 8.5, 12) for h in (.6, 1.6)] + [[a, .8, BZ + 1.2] for a in (-2.2, 0, 2.2)] + [[0, -1.3, 1.2]])
    return R


if __name__ == "__main__": H.main(make)
