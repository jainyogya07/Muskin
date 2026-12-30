"""python cinema.py cinema OUTDIR [--quick|--mid]   the private picture house: forty red velvet seats on a sloping floor under a painted night sky, a gold frame round the screen, the projector standing in the room behind the last row.
x -4..4, y 0 (red leather door) .. 11 (screen). Back platform z .62, the floor falls from y 1.95 to 7.55 to z 0, stage z .50. The yard door (east wall, y 8.35..9.25) is bricked up until the film says otherwise.
Groups: 0 glass fans on the walls, 1 bowls on the ceiling, 2 work light at the cutting table, lamp house, signs, 3 footlights, 4 light that comes back from the screen, 5 the yard through the open door.
Nodes: screen, door_in_l/r, brickup | door_yard, seat_x (the cushion that folds down by itself), proj, proj_lens, proj_glass, proj_lamp, reel_a, reel_b, proj_film, cut_* (table things the hand can take), cam (the eye in the corner)."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
import kit, room as RM
from room import *
import house as H, props as P, props_hall as PH, smalls as SM, furnish as FU, paintings as PT, lux as X, joinery as J, story as ST
from landing import panel, quilt_leaf
from scan import Set, gain, tint
kit.TILE.update(sky_b=1.6, brass_p=1.0, lacquer=1.0, leather_t=1.0, black=1.0, quilt_r=.5, velvet_d=.35, brick_c=1.2, film_lit=1.0, shade=1.0, shade0=1.0, canvas_c=1.0, canvas_d=.8, brick=1.8, bricks=1.3)
RM.ALB.update(sky_b=.01, brass_p=.35, lacquer=.02, black=.02, bulb0=.6, bulb1=.6, glass=.05, s_cine=.10, runner=.07, quilt_r=.03, shade0=.5, canvas_c=.35, canvas_d=.14, screen_w=.7, velvet_d=.02, brick_c=.09, wp_cinema=.10, film_lit=.1)
A = lambda *q: np.array(q, float); fl = lambda g, c: g.chart(c, lambda V: V[:, :2])
X0, X1, Y1, ZB, YA, YE, ZS, YS = -4.0, 4.0, 11.0, .62, 1.95, 7.55, .50, 9.95; SPR, CRN = 3.55, 4.65; RV = (X1 * X1 + (CRN - SPR) ** 2) / (2 * (CRN - SPR)); zv = lambda x: SPR + np.sqrt(RV * RV - np.asarray(x, float) ** 2) - (RV - (CRN - SPR)); SL = ZB / (YE - YA); zf = lambda y: float(np.clip(ZB - SL * (y - YA), 0, ZB))
SW, SH, SZ = 4.30, 2.70, 1.12; ROW = [7.15, 6.20, 5.25, 4.30, 3.35]; PIT = .58; BX = .62                                # screen; rows A (front) to E; seat width; the aisle's edge
def cine(): return Set("s_cine", dict(stool=("B07DBF3X2P", 760), rack=("B07B78G1D1", 900), lamp=("B07DBDY58B", 480, dict(solid=True)), chair=("B07DBHCKHY", 1200, dict(tone=gain(.55, 1.0))), bowl=("B07DBJX741", 460), fan=("B07XMV34PX", 760, dict(tone=gain(.8, .8))), side=("B07DBB7FVL", 520), ped=("B07DBB7NBH", 820, dict(tone=gain(.42, .9)))), 4096)


def seat_side(end=0):
    """cast iron frame between two seats (plane x = 0), front towards +y; end = -1 / 1: carved plate and gilt on the side of the aisle"""
    bar = lambda p, w=.020, t=.013: sweep(np.array([[-t, -w], [t, -w], [t, w], [-t, w]]), p, "iron_i", up=(1, 0, 0), close_prof=True, caps=True); g = [bar(catmull([[0, -.19, 0], [0, -.175, .20], [0, -.17, .42], [0, -.215, .66], [0, -.270, .86]], 3)), bar(catmull([[0, .19, 0], [0, .130, .16], [0, .135, .32], [0, .200, .48], [0, .205, .59]], 3)), bar([[0, -.17, .40], [0, .165, .40]], .014), bar([[0, -.185, .12], [0, .150, .12]], .012)]
    q = J._scroll(11, .9) * [.62, .24]; g.append(tube([[0, a - .015, .26 + b] for a, b in q], .0075, 5, "iron_i", caps=False)); g += [rbox(.055, .10, .012, .003, "iron_i").mv(0, y, .006) for y in (-.19, .19)] + [rbox(.052, .43, .030, .010, "mahog", "y").mv(0, .010, .605)]
    if end: s = PH.carve("plate", .20, .40, .016, 6, 10, "carve_gold", base=.003, skirt=.006).rot("x", 90).rot("z", 90 * end).mv(end * .016, 0, .28); g += [s, rbox(.016, .34, .52, .004, "iron_i", "z").mv(end * .008, -.005, .30)]
    return merge(g)


def seat_back(n=0):
    """fluted velvet back in a frame of ebony, brass number behind"""
    m, k = 29, 6; u = np.linspace(-1, 1, m); v = np.linspace(0, 1, k); U, V_ = np.meshgrid(u, v, indexing="ij"); bow = lambda U: -.028 * (1 - U * U); zz = .36 + .54 * V_; y0 = -.165 - .100 * V_ ** 1.3; e = (1 - np.abs(U) ** 8) * (1 - np.abs(2 * V_ - 1) ** 6); d = .040 * e ** .5 + .026 * np.abs(np.cos(U * 3.5 * np.pi)) ** .7 * e; P_ = np.stack([U * .262, y0 + bow(U) + d, zz], -1); f = Geo(P_, grid_faces(m, k)[:, ::-1], np.stack([U * .262, zz], -1) / .35, "velvet_d", 85)
    U2, V2 = np.meshgrid(np.linspace(-1, 1, 6), np.linspace(0, 1, 4), indexing="ij"); z2 = .34 + .58 * V2; b = Geo(np.stack([U2 * .270, -.172 - .100 * V2 ** 1.3 + bow(U2), z2], -1), grid_faces(6, 4), np.stack([z2, U2 * .27], -1) / 1.2, "ebony", 60); t = np.linspace(-1, 1, 7); rim = tube(np.stack([t * .272, -.268 + bow(t) + .008, np.full(7, .905) + .016 * (1 - t * t)], -1), .019, 7, "ebony"); g = [f, b, rim]
    if n: g += [ST.card(f"seat{n}", .042).rot("x", 90).mv(0, -.3015, .845)]
    return merge(g)


def cushion(): return merge([rbox(.500, .400, .085, .030, "velvet_d", "x").mv(0, .195, 0), rbox(.47, .36, .02, .004, "ebony", "x").mv(0, .19, -.048)])          # hinge at the origin, lies flat
def fanlight(seed=0):
    """wall light: a fan of ribbed glass over a brass cup, light inside. wall frame, back at Z = 0"""
    n, m = 25, 6; a = np.radians(np.linspace(-72, 72, n)); r = np.linspace(.03, .29, m); A_, R_ = np.meshgrid(a, r, indexing="ij"); k = (R_ - .03) / .26; z = .035 + .075 * np.sin(np.pi * (.18 + .70 * k)) + .010 * np.abs(np.cos(A_ * 7.5)) * k; g = [Geo(np.stack([R_ * np.sin(A_), R_ * np.cos(A_) * (1 + .03 * np.cos(A_ * 15) * k), z], -1), grid_faces(n, m)[:, ::-1], np.stack([(A_ / a[-1] + 1) / 2, k], -1), "shade0", 70)]
    g += [lathe([[0, -.085], [.012, -.080], [.018, -.060], [.040, -.030], [.062, .010], [.064, .022], [.050, .024], [0, .020]], 16, "brass").rot("x", -90).sc(1, 1, .9).mv(0, 0, .055), rbox(.11, .17, .018, .005, "brass", "y").mv(0, -.005, .009)]; g = merge(g); return g


def swag(w, h, seed=0):
    """a festoon of red velvet between two points of its upper edge (X 0..w, hangs to -h), gold fringe below"""
    n, m = 17, 11; u, v = np.linspace(0, 1, n), np.linspace(0, 1, m); U, V_ = np.meshgrid(u, v, indexing="ij"); d = 4 * U * (1 - U); Y = -h * V_ * (.42 + .58 * d ** .8); Z = .03 + .10 * d * np.sin(np.pi * V_ * .9) + .022 * np.sin(V_ * 4.5 * 2 * np.pi) * d ** .5 * (1 - V_ * .3); g = [Geo(np.stack([U * w, Y, Z], -1), grid_faces(n, m)[:, ::-1], np.stack([U * w, Y], -1) / .7, "velvet_r", 75)]
    e = np.stack([U[:, -1] * w, Y[:, -1], Z[:, -1]], -1); g += [tube(e, .009, 5, "gilt", caps=False), Geo(np.concatenate([e + [0, 0, .002], e - [0, .055, -.002]]), [f for i in range(n - 1) for f in ([i, i + n, i + 1], [i + 1, i + n, i + n + 1])], np.concatenate([np.c_[u * w / .16, np.ones(n) * .33], np.c_[u * w / .16, np.ones(n) * .02]]), "gilt", 60)]; return merge(g)


def star(r, n=5): a = np.arange(2 * n) * np.pi / n + np.pi / 2; q = np.where(np.arange(2 * n) % 2 == 0, r, r * .42); V = np.r_[[[0, 0, r * .22]], np.c_[q * np.cos(a), q * np.sin(a), np.zeros(2 * n)]]; return Geo(V, [[0, i + 1, (i + 1) % (2 * n) + 1] for i in range(2 * n)], V[:, :2], "gilt", 10)
def bricks_(w, h, seed=2):
    """opening walled up in a hurry: every brick by itself, mortar squeezed out"""
    r = np.random.default_rng(seed); g = [quad([0, 0, -.012], [w, 0, -.012], [w, h, -.012], [0, h, -.012], "plaster_d", 4, 8)]; y = 0; j = 0
    while y < h - .02:
        hh = min(.068, h - y - .006); x = -(.12 if j % 2 else 0) - r.uniform(0, .03)
        while x < w: a, b = max(0, x), min(w, x + .222); (b - a > .03) and g.append(rbox(b - a, hh, .05, .005, "brick_c", "x", open_="-z").rot("z", r.normal(0, .5)).mv((a + b) / 2, y + hh / 2, r.normal(-.012, .007)).uvs(1, (r.random(), r.random()))); x += .234
        y += .078; j += 1
    return merge(g)


def make(name):
    R = Room(name, 2048); v = R.vert; r = np.random.default_rng(7); SB = cine(); SB.build(); sm = []; col = []; b_ = lambda x0, y0, x1, y1, z1=3., z0=-.2, **q: dict(b=[round(float(e), 3) for e in (x0, y0, x1, y1)], z=[round(float(z0), 3), round(float(z1), 3)], **q); at = lambda Wl, x, y, z=0.: Wl(Geo([[x, y, z]], [[0, 0, 0]], [[0, 0]])).V[0]
    W_, E_, S_, N_ = Wall([X0, 0, 0], [0, 1, 0], [1, 0, 0]), Wall([X1, Y1, 0], [0, -1, 0], [-1, 0, 0]), Wall([X1, 0, 0], [-1, 0, 0], [0, 1, 0]), Wall([X0, Y1, 0], [1, 0, 0], [0, -1, 0]); e = lambda y: Y1 - y
    # ---- floor, stage
    f = lambda y0, z0, y1, z1, k, n: R.lmap(quad([X0, y0, z0], [X1, y0, z0], [X1, y1, z1], [X0, y1, z1], "oak_floor", 8, n).chart(k, lambda V: V[:, :2])); f(0, ZB, YA, ZB, 0, 3); f(YA, ZB, YE, 0, 1, 7); f(YE, 0, YS + .3, 0, 2, 3)
    cv = lambda x: YS - .34 * (1 - (np.asarray(x) / X1) ** 2); xs = np.linspace(X0, X1, 25); V = np.concatenate([np.c_[xs, cv(xs), np.full(25, ZS)], np.c_[xs, np.full(25, Y1), np.full(25, ZS)]]); R.lmap(Geo(V, [q for i in range(24) for q in ([i, i + 1, i + 26], [i, i + 26, i + 25])], V[:, [1, 0]] / 2.0, "oak_floor").chart(3, lambda V: V[:, :2])); V = np.concatenate([np.c_[xs, cv(xs), np.zeros(25)], np.c_[xs, cv(xs), np.full(25, ZS - .05)]]); v(Geo(V, [q for i in range(24) for q in ([i, i + 1, i + 26], [i, i + 26, i + 25])], np.c_[np.tile(xs, 2), V[:, 2]] / 1.2, "mahog", 40), "stage")
    P_ = np.c_[xs, cv(xs), np.full(25, ZS)]; v(sweep(np.array([[-.03, -.055], [.008, -.055], [.016, -.044], [.016, -.020], [.030, -.012], [.034, .000], [.028, .010], [0, .012], [-.03, .002]]), P_, "mahog", up=(0, 0, 1)), "stage"); v(sweep(np.array([[.004, 0], [.022, .004], [.024, .060], [.010, .075], [.004, .080]]), np.c_[xs, cv(xs), np.zeros(25)], "mahog", up=(0, 0, 1)), "stage")
    for k in range(9): x = -3.2 + k * .8; th = np.arctan2(.68 * x / X1 ** 2, 1); g = merge([raised_panel(-.33, .13, .33, .39, "mahog", .002)]); v(fine(g.rot("x", 90).rot("z", np.degrees(th)).mv(x, float(cv(x)), 0), .3), "stage")
    for k in range(9): x = -3.0 + k * .75; g = merge([lathe([[.075, 0], [.080, .018], [.066, .050], [.030, .078], [0, .086]][::-1], 14, "brass").rot("x", 90).mv(0, .02, .0), lathe([[.008, 0], [.017, .018], [.012, .042], [0, .050]], 10, "bulb3w").mv(0, .012, .012)]); g.keep(g.V[g.F][:, :, 2].min(1) > -.012); v(g.mv(x, float(cv(x)) + .075, ZS + .006), "foot"); R.light("point", [x, float(cv(x)) + .22, ZS + .10], 3.4, 3, r=.05)
    for s in (-1, 1): v(fine(merge([rbox(.80, .30, .165, .006, "mahog", "x").mv(0, -.15, .0825), rbox(.80, .30 + .0, .165 * 2, .006, "mahog", "x").mv(0, .15, .165)]), .3).mv(s * 3.30, float(cv(3.3)) - .28, 0), "stage"); col.append(b_(s * 3.3 - .42, float(cv(3.3)) - .6, s * 3.3 + .42, 9.9, .1) if False else None)
    n = 41; ys = np.linspace(YA + .10, YE + 1.1, n); zz = np.array([zf(y) for y in ys]) + .008; g = Geo(np.stack([np.stack([np.full(n, x), ys, zz], -1) for x in np.linspace(-.52, .52, 5)]), grid_faces(5, n), np.stack([np.stack([np.full(n, x), ys / 1.04], -1) for x in np.linspace(0, 1, 5)]), "runner", 50); v(g, "runner")
    # ---- walls, vault with a painted sky
    dy, dh = 8.80, 2.10; YD = (e(dy) - .45, e(dy) + .45, dh); DX = -2.40; BD = (X1 - DX - .80, X1 - DX + .80)
    H.field(R, W_, 10, Y1, .9, SPR + .02, [], "wp_cinema"); H.field(R, E_, 20, Y1, .9, SPR + .02, [(YD[0], YD[1], 0, dh)], "wp_cinema"); H.field(R, S_, 30, 8.0, ZB + .9, SPR, [(BD[0], BD[1], 0, ZB + 2.35)], "wp_cinema"); H.field(R, N_, 40, 8.0, ZS, SPR, [], "wp_cinema")
    for Wl, k, m in ((S_, 50, "wp_cinema"), (N_, 51, "wp_cinema")): t = np.linspace(0, 8, 25); z = zv(t - 4); V = np.concatenate([np.c_[t, np.full(25, SPR), np.zeros(25)], np.c_[t, z, np.zeros(25)]]); g = Geo(V, [q for i in range(24) for q in ([i, i + 1, i + 26], [i, i + 26, i + 25])], V[:, :2] / TILE[m], m); R.lmap(Wl(g.chart(k, lambda V: V[:, :2])))
    t = np.linspace(-4, 4, 29); yy = np.linspace(0, Y1, 23); V = np.stack([np.stack([np.full(23, x), yy, np.full(23, float(zv(x)))], -1) for x in t]); s = np.r_[0, np.cumsum(np.hypot(np.diff(t), np.diff(zv(t))))]; g = Geo(V, grid_faces(29, 23)[:, ::-1], np.stack([np.repeat(s[:, None], 23, 1), np.repeat(yy[None], 29, 0)], -1) / 1.6, "sky_b", 80); v(g, "sky")
    st = []; rs = np.random.default_rng(21)
    def put_star(x, y, q): nx = x / RV; g = star(q).rot("z", rs.uniform(0, 72)).flip() if False else star(q).rot("z", rs.uniform(0, 72)).rot("x", 180); st.append(g.rot("y", np.degrees(np.arcsin(nx)) if False else float(np.degrees(np.arcsin(-nx) * -1))).mv(x, y, float(zv(x)) - .012))
    for _ in range(260):
        x, y = rs.uniform(-3.7, 3.7), rs.uniform(.3, 10.5)
        if not (-1.9 < x < 1.9 and 4.2 < y < 6.4): put_star(x, y, rs.choice([.016, .024, .034, .05], p=[.45, .30, .18, .07]))
        elif rs.random() < .25: put_star(x, y, .013)
    dig = {"2": [(0, 3.6), (.45, 4.4), (1.3, 4.5), (1.8, 3.9), (1.6, 2.9), (.8, 1.6), (0, .1), (1.9, .1)], "1": [(0, 3.6), (.7, 4.5), (.7, .1)], "5": [(1.8, 4.5), (.3, 4.5), (.1, 2.7), (1.0, 2.95), (1.8, 2.2), (1.7, .9), (.9, .1), (0, .5)]}; ox = -1.60
    for c in "2:15":                                                                            # whoever looks up long enough reads the time (feet towards the screen)
        if c == ":": ps_ = [(.1, 1.3), (.1, 3.2)]
        else: q = np.array(dig[c], float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t_ = np.linspace(0, l[-1], int(l[-1] / .62) + 1); ps_ = np.c_[np.interp(t_, l, q[:, 0]), np.interp(t_, l, q[:, 1])]
        for a, b in ps_: put_star(ox + a * .36, 6.15 - b * .36, .042 + .014 * rs.random())
        ox += {"2": 1.0, ":": .42, "1": .62, "5": 1.0}[c]
    v(merge(st), "stars")
    for y in (.05, 2.2, 4.4, 6.6, 8.8, Y1 - .05):                                               # ribs of the vault
        p = [[x, y, float(zv(x))] for x in np.linspace(-3.98, 3.98, 25)]; v(sweep(np.array([[-.11, 0], [-.11, -.035], [-.085, -.050], [-.075, -.075], [.075, -.075], [.085, -.050], [.11, -.035], [.11, 0]]), p, "mahog", up=(0, 0, 1)), "ribs"); v(sweep(np.array([[-.035, -.075], [-.028, -.088], [.028, -.088], [.035, -.075]]), p, "gilt", up=(0, 0, 1)), "ribs")
    for Wl in (W_, E_): v(Wl(sweep(CORNICE * [.8, .55], [[q, SPR + .03, 0] for q in np.linspace(0, Y1, 21)], "mahog", up=(0, 1, 0))), "ribs"); v(Wl(sweep(np.array([[.0, -.275], [.018, -.270], [.018, -.255], [0, -.250]]), [[q, SPR + .03, 0] for q in np.linspace(0, Y1, 13)], "gilt", up=(0, 1, 0))), "ribs")
    pw = lambda Wl, a, b, z0, slope=0., k=0, **q: v(fine(Wl(panel(b - a, 1.02, "mahog", slope, k, lo=-.05 if slope else 0., **q).mv(a, z0, 0)), .3), "panels"); pw(W_, 0, YA, ZB, 0, 1); pw(W_, YA, YE, ZB, -SL, 2); pw(W_, YE, YS, 0, 0, 3); pw(E_, e(YA), Y1, ZB, 0, 4); pw(E_, e(YE), e(YA), 0, SL, 5); pw(E_, YD[1] + .14, e(YE), 0, 0, 6); pw(E_, e(YS), YD[0] - .14, 0, 0, 7); [v(fine(Wl(panel(Y1 - YS + .06, .52, "mahog", 0, 6).mv(a, ZS, 0)), .3), "panels") for Wl, a in ((W_, YS - .06), (E_, 0))]; pw(S_, 0, BD[0] - .14, ZB, 0, 8); pw(S_, BD[1] + .14, 8.0, ZB, 0, 9)
    for y in (2.2, 4.4, 6.6):
        for Wl, q in ((W_, y), (E_, e(y))): v(fine(Wl(PH.pilaster(zf(y), SPR - .24, .27, .085, "mahog").mv(q, 0, 0)), .4), "pilasters"); col.append(b_(X0, y - .15, X0 + .10, y + .15) if Wl is W_ else b_(X1 - .10, y - .15, X1, y + .15))
    # ---- screen, gold frame, curtains
    sx = lambda g: N_(g.mv(4.0, SZ + SH / 2, 0)); q = quad([-SW / 2, -SH / 2, .10], [SW / 2, -SH / 2, .10], [SW / 2, SH / 2, .10], [-SW / 2, SH / 2, .10], "screen_w", 10, 7); q.UV = q.V[:, :2] / [SW, SH] + .5; v(sx(q), "screen"); k = 2.35; v(sx(PH.frame(SW / k, SH / k, 1, step=.05, seed=4).sc(k).mv(0, 0, .035)), "frame"); v(sx(quad([-SW / 2 - .1, -SH / 2 - .1, .030], [SW / 2 + .1, -SH / 2 - .1, .030], [SW / 2 + .1, SH / 2 + .1, .030], [-SW / 2 - .1, SH / 2 + .1, .030], "black")), "frame")
    for s_ in (-1, 1): v(N_(X.curtain(1.28, 2.98, 9, .070, 70 + s_, "velvet_r").mv(4 + (2.62 if s_ > 0 else -2.62 - 1.28), ZS + .010, .36)), "curtains"); v(N_(tube([[4 + s_ * 2.50, ZS + 3.00, .36], [4 + s_ * 3.98, ZS + 3.00, .36]], .018, 9, "brass")), "curtains")
    n = 7; xs = np.linspace(-3.85, 3.85, n + 1)
    for i, (a, b) in enumerate(zip(xs, xs[1:])): za, zb = float(zv(a)) - .10, float(zv(b)) - .10; g = swag(np.hypot(b - a, zb - za) + .02, .56, i).rot("z", np.degrees(np.arctan2(zb - za, b - a))).mv(4 + a, za, .50); v(N_(g), "curtains")
    for a in xs: g = merge([lathe([[0, 0], [.050, .004], [.055, .02], [.035, .045], [0, .05]], 12, "gilt").rot("x", 0), lathe([[.012, 0], [.030, -.03], [.034, -.06], [.040, -.18], [0, -.18]][::-1], 10, "gilt").rot("x", -90).mv(0, -.05, .04)]); v(N_(g.mv(4 + a, float(zv(a)) - .13, .60)), "curtains")
    # ---- seats
    side, e1, e2 = seat_side(), seat_side(1), seat_side(-1); cs = cushion(); ch = [seat_back(k + 1) for k in range(8)]; dn = {(0, 2), (2, 1), (3, 5), (4, 6)}; g = {q: [] for q in ("seats_l", "seats_r")}
    for i, y in enumerate(ROW):
        z = zf(y)
        for s_, nm in ((-1, "seats_l"), (1, "seats_r")):
            for j in range(5): x = s_ * (BX + j * PIT); f = (e1 if s_ < 0 else e2) if j == 0 else (e2 if s_ < 0 else e1) if j == 4 else side; g[nm].append(f.copy().mv(x, y, z))
            g[nm].append(ST.plaque(f"row{'ABCDE'[i]}", .07).rot("x", 90).rot("z", 90 if s_ < 0 else -90).mv(s_ * (BX - .036), y + .02, z + .50))
            for j in range(4):
                k = (j if s_ > 0 else 3 - j) + (4 if s_ > 0 else 0); x = s_ * (BX + (j + .5) * PIT); g[nm].append(ch[k].copy().mv(x, y, z)); down = (i, k) in dn
                if (i, k) == (2, 4): v(cs.copy().rot("x", 66).mv(x, y - .125, z + .455), "seat_x", [x, y - .125, z + .455]); continue
                g[nm].append(cs.copy().rot("x", 66 + r.normal(0, 1.5) if not down else 2).mv(x, y - .125, z + .455))
        col += [b_(BX - .06, y - .32, BX + 4 * PIT + .04, y + .24, z + .95, z - .1), b_(-BX - 4 * PIT - .04, y - .32, -BX + .06, y + .24, z + .95, z - .1)]
    for nm, q in g.items(): v(fine(merge(q), .30), nm)
    # ---- parapet behind the last row
    for s_ in (-1, 1): x0, x1 = (BX, BX + 4 * PIT) if s_ > 0 else (-BX - 4 * PIT, -BX); yb = 2.28; q = merge([Wall([x1, yb + .05, 0], [-1, 0, 0], [0, 1, 0])(panel(x1 - x0, 1.0, "mahog", 0, 3).mv(0, ZB - .06, 0)), Wall([x0, yb - .05, 0], [1, 0, 0], [0, -1, 0])(panel(x1 - x0, 1.0, "mahog", 0, 4).mv(0, ZB - .06, 0)), rbox(x1 - x0 + .06, .20, .045, .012, "mahog", "x").mv((x0 + x1) / 2, yb, ZB + .965)] + [rbox(.05, .14, 1.0, .006, "mahog", "z").mv(x, yb, ZB + .44) for x in (x0 + .015, x1 - .015)]); v(fine(q, .3), "parapet"); col.append(b_(x0 - .02, yb - .10, x1 + .02, yb + .10, ZB + 1.0)); v(tube([[x0, yb, ZB + 1.10], [x1, yb, ZB + 1.10]], .016, 9, "brass"), "parapet"); [v(tube([[x, yb, ZB + .98], [x, yb, ZB + 1.10]], .011, 7, "brass"), "parapet") for x in np.linspace(x0 + .1, x1 - .1, 4)]
    # ---- red leather door, yard door
    sf = lambda g: S_(g.mv(0, ZB, 0)); v(fine(sf(merge([P.casing(BD[0], BD[1], 2.35, "mahog"), P.reveal(BD[0], BD[1], 2.35, .26, "mahog", sill=True)])), .3), "frames"); w = .80 - .003
    for s_, t in ((1, "l"), (-1, "r")): g = quilt_leaf(w, 2.342, 1); g = g if s_ > 0 else g.sc(-1, 1, 1); x = BD[0] + .001 if s_ > 0 else BD[1] - .001; v(fine(sf(g.mv(x, .005, -.05)), .3), f"door_in_{t}", at(S_, x, ZB + .005, -.05))
    v(fine(E_(merge([P.casing(YD[0], YD[1], dh, "mahog"), P.reveal(YD[0], YD[1], dh, .30, "mahog")])), .3), "frames"); v(E_(bricks_(.90, dh).mv(YD[0], 0, -.10)), "brickup"); lf = P.door_leaf(.894, dh - .008, P.two_panel(.894, dh - .008), .05, "oak_dark", handle="left"); hx = YD[1] - .003; lf.V[:, 0] -= .894; v(fine(E_(lf.mv(hx, .004, -.06)), .3), "door_yard", at(E_, hx, .004, -.06)); R.alt.update(brickup=1, door_yard=2); v(E_(ST.plaque("exit", .46).sc(1, 1, 2).mv(e(dy), dh + .44, .004)), "frames")
    v(quad([X1 + .30, dy + .7, -.02], [X1 + .30, dy - .7, -.02], [X1 + 1.6, dy - .7, -.02], [X1 + 1.6, dy + .7, -.02], "mud", 3, 3).flip(), "door_yard"); g = E_(quad([YD[0], .002, 0], [YD[1], .002, 0], [YD[1], .002, -.32], [YD[0], .002, -.32], "slab", 2, 1)); v(g, "frames")
    # ---- projector in the middle of the platform, the cutting table
    px, py = 0., 1.32; pj = ST.projector()
    for n_, g in pj.items(): o = ST.PROJ.get(n_); v(fine(g, .2).mv(px, py, ZB), n_, None if o is None else [px + o[0], py + o[1], ZB + o[2]])
    col.append(dict(c=[px, py - .12, .30], z=[ZB, ZB + 2.])); v(fine(ST.card("way", .20).rot("x", 90).mv(px, py - .6115, ZB + 1.30), .1), "table")
    tx, ty, tz = 2.10, .46, ZB + .80; v(fine(J.table(1.90, .66, .80, "oak_dark"), .25).mv(tx, ty, ZB), "table"); col.append(b_(tx - .96, .04, tx + .96, ty + .35, tz, ZB - .1)); [v(g.mv(tx + .18, ty, tz), "cut_box") for g in (ST.light_box(),)]; R.light("area", [tx + .18, ty, tz + .085], 5.5, 2, dir=[0, 0, 1], size=(.28, .18)); v(ST.splicer().rot("z", 6).mv(tx - .30, ty - .02, tz), "table")
    for x, k, nm, f in ((tx - .78, 1, "a", .72), (tx + .74, 5, "b", .40)): a, b = ST.rewinder(.17, f, k); a = a if x < tx else a.rot("z", 180); b = b if x < tx else b.rot("z", 180); v(a.mv(x, ty, tz), "table"); v(b.mv(x, ty, tz), f"cut_reel_{nm}", [x + (.052 if x < tx else -.052), ty, tz + .262])
    pth = catmull([[tx - .726, ty + .11, tz + .30], [tx - .62, ty + .06, tz + .20], [tx - .45, ty, tz + .032], [tx - .30, ty, tz + .030], [tx - .10, ty, tz + .050], [tx + .05, ty, tz + .078], [tx + .30, ty, tz + .078], [tx + .46, ty, tz + .05], [tx + .60, ty + .05, tz + .16], [tx + .688, ty + .10, tz + .27]], 5); q = ST.ribbon(pth, 0, u0=.1); c_ = q.V[q.F].mean(1); q.M[(c_[:, 0] > tx + .03) & (c_[:, 0] < tx + .33)] = "film_lit"; v(q, "cut_film"); v(ST.scissors(20).rot("z", -62).mv(tx - .02, ty - .20, tz + .001), "cut_scissors", [tx - .02, ty - .20, tz]); c = [g.mv(3.52, 1.55, ZB) for g in ST.trim_bin(3)]; [v(g, "bin") for g in c]; col.append(b_(3.18, 1.30, 3.86, 1.80, ZB + 1.4))
    d = SB.dims("lamp"); v(fine(SB.geo("lamp", n=1800), .15).rot("z", 200).mv(3.28, .40, ZB), "lamps"); col.append(dict(c=[3.28, .40, .14], z=[ZB, ZB + 1.4])); R.light("point", [3.10, .52, ZB + d[2] - .12], 9, 2, r=.06); d = SB.dims("rack"); rx = -.76; v(fine(SB.geo("rack", n=3600), .25).mv(rx, .03 + d[1] / 2, ZB), "rack"); col.append(b_(rx - d[0] / 2, 0, rx + d[0] / 2, .05 + d[1], ZB + 1.7))
    for k, (x, z, n_) in enumerate(((-.38, .16, 5), (0, .16, 7), (.36, .16, 4), (-.34, .50, 6), (.06, .50, 3), (.40, .50, 6), (-.42, .885, 4), (.34, .885, 5), (-.36, 1.285, 5), (.04, 1.285, 2), (.38, 1.285, 6), (.10, 1.645, 3))): v(ST.cans(n_, 20 + k).sc(.86, .86, 1).mv(rx + x, .30 + (.06 if z > 1.2 else 0), ZB + z), "cans")
    st_ = SB.dims("stool"); v(fine(SB.geo("stool", n=2400), .2).rot("z", 24).mv(1.45, 1.12, ZB), "stool"); col.append(dict(c=[1.45, 1.12, .20], z=[ZB, ZB + .8])); d = SB.dims("fan"); v(fine(SB.geo("fan", n=3600), .25).rot("z", 150).mv(-3.62, .42, ZB), "stool"); col.append(dict(c=[-3.62, .42, .20], z=[ZB, ZB + 1.3]))
    for x, y, z, n_, sd in ((3.72, .30, 0, 7, 3), (3.50, .72, 0, 4, 8), (tx + .55, ty + .02, -.0, 9, 5), (tx - .55, ty, 0, 6, 6)): v(ST.cans(n_, sd).mv(x, y, ZB + z), "cans")
    v(ST.cans(3, 11).mv(tx + .46, ty + .20, tz), "cans"); rr = [ST.reel(.17, .8, seed=k).rot("y", 90 - 8).rot("z", 40 * k).mv(x, y, z) for k, (x, y, z) in enumerate(((.36, .22, ZB + .035), (.66, .30, ZB + .035)))]; v(merge(rr), "cans"); lean_ = ST.reel(.19, .5, seed=2).rot("z", 90).rot("x", 14).mv(.92, .12, ZB + .19); v(lean_, "cans")
    for k in range(7): t = np.linspace(0, 1, 26); o = r.uniform(0, 6.28); q = np.stack([1.0 + r.uniform(-.5, 1.4) + .20 * np.cos(t * r.uniform(6, 11) + o) * (.5 + t), 1.05 + r.uniform(-.15, .35) + .17 * np.sin(t * r.uniform(6, 11) + o), ZB + .018 + .012 * np.sin(t * 9 + o)], -1); v(ST.ribbon(q, k % 4, u0=r.random(), flat=(.55, .25, .80) if k % 2 else (.3, -.4, .86)), "cut_film_floor")
    # ---- lights
    for Wl, q in ((W_, 3.3), (W_, 5.5), (W_, 7.7), (E_, e(3.3)), (E_, e(5.5)), (E_, e(7.55)), (S_, X1 - .30)): y = 2.18 + (zf(q if Wl is W_ else e(q)) if Wl is not S_ else ZB); v(Wl(fanlight().sc(.95).mv(q, y, .002)), "sconces"); p = at(Wl, q, y + .13, .16); R.light("point", p, 7.5, 0, r=.07); R.light("point", at(Wl, q, y + .30, .12), 3.5, 0, r=.05)
    d = SB.dims("bowl")
    for y in (3.3, 7.7): v(fine(SB.geo("bowl", n=2200), .15).mv(0, y, CRN - .005 - d[2]), "bowls"); R.light("point", [0, y, CRN - d[2] - .10], 26, 1, r=.10)
    R.light("area", [0, Y1 - .30, SZ + SH / 2], 95, 4, dir=[0, -1, -.06], size=(SW * .9, SH * .9)); R.light("area", [X1 + 1.5, dy, 1.75], 60, 5, dir=[-1, 0, -.25], size=(1.1, 1.7)); R.light("point", [.20, py - .39, ZB + 1.50], .8, 2, r=.04)
    # ---- posters, board, the eye
    for Wl, x, y, k in ((W_, 1.02, ZB + 1.68, 2), (E_, e(1.02), ZB + 1.68, 3)): v(fine(Wl(ST.poster(k, 1.02).mv(x, y, .004)), .3), "posters")
    v(fine(S_(merge([ST.card("price", .52).mv(0, 0, .016), rbox(.58, ST.sign_h("price", .52) + .06, .014, .004, "ebony", "x").mv(0, 0, .007)]).mv(X1 - .62, ZB + 1.62, .004)), .3), "posters"); v(fine(W_(PT.framed("moon", .92, 1, .04, seed=3).mv(9.3 - .55, 2.0, .012)), .3), "posters")
    cm = [rbox(.10, .16, .11, .012, "enamel_b", "y").mv(0, 0, 0), lathe([[.030, 0], [.036, .010], [.036, .060], [.042, .064], [.042, .078], [.034, .080], [.030, .070], [0, .050]], 22, "brass").rot("x", 90).mv(0, -.08, 0), lathe([[.030, .066], [.018, .076], [0, .080]], 16, "lens").rot("x", 90).mv(0, -.08, 0)]; cx, cy, cz = 3.66, .36, 3.04; v(merge(cm).sc(1.5).rot("x", 22).rot("z", 180 + 32).mv(cx, cy, cz), "cam", [cx, cy, cz]); v(merge([tube([[cx, cy, cz + .05], [cx, cy, cz + .20], [cx + .20, cy - .20, cz + .30]], .010, 7, "brass"), tube(catmull([[cx, cy, cz + .1], [cx + .16, cy - .06, cz + .02], [X1 - .02, cy + .1, cz - .2], [X1 - .02, .10, cz - 1.0]], 5), .005, 5, "rubber")]), "posters")
    # ---- front of the house: two armchairs, a gramophone, small things left behind
    ar = fine(SB.geo("chair", n=4200), .2); v(ar.copy().rot("z", 160).mv(-2.95, 8.45, 0), "loge"); v(ar.copy().rot("z", 196).mv(-1.75, 8.62, 0), "loge"); col += [dict(c=[-2.95, 8.45, .30], z=[0, .8]), dict(c=[-1.75, 8.62, .30], z=[0, .8])]; d = SB.dims("side"); v(fine(SB.geo("side", n=1500), .2).mv(-2.34, 8.72, 0), "loge"); col.append(dict(c=[-2.34, 8.72, .22], z=[0, .8]))
    sm += [SM.bottle(1).mv(-2.40, 8.78, d[2]), SM.glass_().mv(0, 0, 0) if hasattr(SM, "glass_") else SM.ashtray().mv(-2.26, 8.64, d[2]), SM.playing(2).rot("z", 20).mv(-2.42, 8.60, d[2])]; d = SB.dims("ped"); v(fine(SB.geo("ped", n=3000), .25).rot("z", 90).mv(X0 + .03 + d[1] / 2, 9.12 - .25, 0) if False else fine(SB.geo("ped", n=3000), .25).rot("z", -90).mv(X1 - .03 - d[1] / 2, 7.02, 0), "loge"); col.append(b_(X1 - .05 - d[1], 7.02 - d[0] / 2, X1, 7.02 + d[0] / 2, .9)); v(SM.gramophone().rot("z", -110).mv(X1 - .28, 7.18, d[2]), "loge"); sm += [SM.stack(3, 5).rot("z", 80).mv(X1 - .26, 6.70, d[2]), SM.candle_stub(.08).mv(X1 - .20, 6.52, d[2])]
    sp = lambda i, k: ((-1 if k < 4 else 1) * (BX + ((3 - k if k < 4 else k - 4) + .5) * PIT), ROW[i], zf(ROW[i]))
    for (i, k), f in (((0, 2), SM.top_hat), ((2, 1), None), ((3, 5), lambda: SM.newspaper()), ((4, 6), lambda: SM.playing(4))): x, y, z = sp(i, k); sm.append((f() if f else ST.card("programme", .15).mv(0, 0, .004)).rot("z", r.uniform(-30, 30)).mv(x, y + .06, z + .455 + .046))
    for i in range(26): x, y = (r.uniform(-3.7, 3.7), r.uniform(2.6, 9.3)); q = ST.card("ticket" if i % 3 else "programme", .062 if i % 3 else .13).rot("x", r.normal(0, 2)).rot("z", r.uniform(0, 360)); sm.append(q.mv(x, y, zf(y) + .006 + .004 * (i % 2)).rot("x", 0))
    for i, k, f, dx, dy_ in ((1, 6, lambda: SM.bottle(0), .1, .30), (3, 2, lambda: SM.bottle(2, .24), -.1, .28), (2, 7, lambda: SM.ball_toy(), 0, .30), (4, 3, lambda: SM.bottle(3, .26), .05, .26), (0, 5, lambda: SM.jar(.10, .04, "card"), .1, .3)): x, y, z = sp(i, k); sm.append(f().mv(x + dx, y + dy_, z + .002))
    import suite as SU
    x, y, z = sp(1, 1); v(SU.shoe("child", 1, 4).rot("z", 150).mv(x + .1, y + .34, z), "smalls_"); sm += [SM.bucket("pnt_r").mv(-3.72, 1.62, ZB), SM.bucket("pnt_r").mv(-3.42, 1.70, ZB), SM.cane().rot("y", 4).mv(-BX - .05, ROW[2] + .27, zf(ROW[2]))]
    v(merge([PH.web(np.array(p, float), a, b, "corner") for p, a, b in (([X0 + .02, .02, SPR - .25], [.8, 0, 0], [0, 0, -.7]), ([X1 - .02, Y1 - .02, 3.4], [-.6, 0, 0], [0, 0, -.8]))]), "webs")
    # ---- dark outside
    bk = [quad([X0 - .02, 0, 0], [X0 - .02, Y1, 0], [X0 - .02, Y1, SPR], [X0 - .02, 0, SPR], "black"), quad([X0 - .4, -.30, -.1], [X1 + .4, -.30, -.1], [X1 + .4, -.30, CRN + .2], [X0 - .4, -.30, CRN + .2], "black"), quad([X0 - .4, Y1 + .02, -.1], [X1 + .4, Y1 + .02, -.1], [X1 + .4, Y1 + .02, CRN + .2], [X0 - .4, Y1 + .02, CRN + .2], "black"), quad([X0 - .1, -.3, CRN + .1], [X1 + .1, -.3, CRN + .1], [X1 + .1, Y1, CRN + .1], [X0 - .1, Y1, CRN + .1], "black")] + [quad([X1 + .02, a, z0], [X1 + .02, b, z0], [X1 + .02, b, z1], [X1 + .02, a, z1], "black") for a, b, z0, z1 in ((-.3, dy - .47, -.1, CRN), (dy + .47, Y1, -.1, CRN), (dy - .47, dy + .47, dh + .02, CRN))]; R.block += bk
    sm = [g for g in sm if g is not None]; v(merge(sm), "smalls"); col = [c for c in col if c]
    col += [b_(X0 - .3, 0, X0, Y1, 5), b_(X1, 0, X1 + .3, dy - .45, 5), b_(X1, dy + .45, X1 + .3, Y1, 5), b_(X1 + .05, dy - .45, X1 + .3, dy + .45, 5, id="yard"), b_(X0, -.3, DX - .80, 0, 5), b_(DX - .80, -.3, DX + .80, -.02, 5, id="door"), b_(DX + .80, -.3, X1, 0, 5), b_(X0, 9.72, X1, 10.9, ZS, -.1)]
    R.meta.update(col=col, floor=[dict(b=[X0, 0, X1, YA], z=ZB, m="wood"), dict(b=[X0, YA, X1, YE], z0=ZB, z1=0, ax="y", m="wood"), dict(b=[X0, YE, X1, YS], z=0, m="wood"), dict(b=[-.52, YA + .1, .52, YE], z0=ZB + .008, z1=.008, ax="y", m="carpet")],
        pt=dict(start=[DX, .55, ZB, 0], door=[DX, 0, ZB, 0], screen=[0, Y1 - .10, SZ + SH / 2, 180], yard=[X1, dy, 0, 270], proj=[px, py, ZB, 0], lens=[px, py + .37, ZB + 1.36, 180], table=[tx, ty, tz, 0], lightbox=[tx + .18, ty, tz + .078, 0], splicer=[tx - .30, ty - .02, tz, 0], cam=[cx, cy, cz, 212], seat_x=[*sp(2, 4), 0], behind=[0, 8.1, 0, 0], front=[0, 8.55, 0, 0]),
        screen=[SW, SH], flames=[], eye=[0, 5.2, 1.75], box=[X0, 0, 0, X1, Y1, CRN], colors=[[1, .60, .28], [1, .66, .36], [1, .74, .46], [1, .55, .24], [.86, .92, 1.0], [.40, .56, .95]], levels=[1, .7, 1, .8, .8, 0],
        probe_at=[[a, b, zf(b) + h] for a in (-3.4, 0, 3.4) for b in (1.2, 3.2, 5.2, 7.2, 8.9) for h in (.5, 1.6)] + [[a, b, zf(b) + 1.2] for a in (-1.8, 1.8) for b in ROW])
    return R


if __name__ == "__main__": H.main(make)
