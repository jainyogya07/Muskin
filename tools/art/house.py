"""python house.py ROOM OUTDIR [--quick]   ROOM: hall_a hall_b bedroom corridor
Measurements from '01 Ghar ka architecture'. Hall frame: x -1.9..1.9 (west..east), y 0 = south inner wall (main door), y grows north."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from kit import _pt
from room import *
import props as P, props_hall as PH, furnish as FU, smalls as SM, lux
from hall_dress import dress

WAIN, HH = 1.40, 5.2


def field(R, W, cid, L, z0, z1, ops, mat, node="static", d=0.0, off=0.0):
    """flat wall area minus openings, continuous uv"""
    xs = sorted({0, L, *[o[0] for o in ops], *[o[1] for o in ops]}); 
    for a, b in zip(xs[:-1], xs[1:]):
        if b - a < 1e-4: continue
        cut = sorted([(max(z0, o[2]), min(z1, o[3])) for o in ops if o[0] < (a + b) / 2 < o[1] and o[3] > z0 and o[2] < z1]); z = z0; seg = []
        for q0, q1 in cut:
            if q0 > z: seg.append((z, q0))
            z = max(z, q1)
        if z < z1: seg.append((z, z1))
        for s0, s1 in seg:
            g = quad([a, s0, d], [b, s0, d], [b, s1, d], [a, s1, d], mat, max(1, int((b - a) / 1.2)), max(1, int((s1 - s0) / 1.2))); g.UV = (g.V[:, :2] + [off, 0]) / TILE[mat.split("+")[0]]; g.chart(cid, lambda V: V[:, :2]); R.lmap(W(g), node)


def wainscot(R, W, cid, a, b, node="static", h=WAIN, mat="oak_dark", seed=0, ends=(True, True)):
    """raised panels between x=a and x=b, 3 cm proud of the wall"""
    if b - a < .06: return
    gs = []; d = .030; L = b - a; n = max(1, int(round(L / .62))) if L > .30 else 0; st = .085; rn = np.random.default_rng(int(a * 1000) + seed)
    def flat(x0, y0, x1, y1, wide):
        g = quad([x0, y0, d], [x1, y0, d], [x1, y1, d], [x0, y1, d], mat); o = rn.random(2) * 3; g.UV = (g.V[:, [1, 0]] if wide else g.V[:, :2]) / TILE[mat] + o; return g
    zb, zt = .335, h - .150
    gs += [flat(a, .235, b, zb, True), flat(a, zt, b, h - .070, True)]
    if n:
        pw = (L - st) / n
        for i in range(n + 1): gs.append(flat(a + i * pw, zb, a + i * pw + st, zt, False))
        for i in range(n): gs.append(raised_panel(a + i * pw + st, zb, a + (i + 1) * pw, zt, mat, d, off=rn.random(2) * 3))
    else: gs.append(flat(a, zb, b, zt, False))
    gs.append(sweep(SKIRT + [d - .004, 0], [[a, 0, 0], [b, 0, 0]], mat, up=(0, 1, 0))); gs.append(sweep(DADO + [d - .004, h], [[a, 0, 0], [b, 0, 0]], mat, up=(0, 1, 0)))
    for x, s, e in ((a, -1, ends[0]), (b, 1, ends[1])):
        if e: q = quad([x, 0, 0], [x, 0, d], [x, h, d], [x, h, 0], mat); gs.append(q if s < 0 else q.flip())
    R.lmap(W(merge(gs).chart(cid, lambda V: V[:, :2])), node); R.vert(W(quad([a - .06, 0, -.004], [b + .06, 0, -.004], [b + .06, h + .03, -.004], [a - .06, h + .03, -.004], mat)), node)   # behind it: no daylight through the joints


def coffers(R, x0, x1, y0, y1, z, nx, ny, mat="oak_dark", field=None):
    """beams with moulded edges, recessed boards, carved boss in each field. field = paper between the beams: then the bosses are gold and a gilt bead runs round every field"""
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; bw, bd = .20, .24
    prof = np.array([[0, 0], [.012, .004], [.018, .020], [.030, .030], [.034, .060], [.050, .085], [.066, .095], [.070, .110], [.070, bd - .03], [.085, bd - .018], [.095, bd]])
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = x0 + i * dx + bw / 2, x0 + (i + 1) * dx - bw / 2, y0 + j * dy + bw / 2, y0 + (j + 1) * dy - bw / 2; zb = z - bd
            p = np.array([[a, c, zb], [b, c, zb], [b, d, zb], [a, d, zb]]); p2 = np.concatenate([np.linspace(p[k], p[(k + 1) % 4], 5)[:-1] for k in range(4)])
            pr = prof * [-1, 1]; g = sweep(pr, p2, mat, up=(0, 0, 1), closed=True).flip(); R.vert(g)
            e = .095; q = quad([b - e, c + e, z], [a + e, c + e, z], [a + e, d - e, z], [b - e, d - e, z], mat, 3, 3, off=(i * .37, j * .71))
            if field:
                q.M[:] = field; q.UV = (q.V[:, :2] * [-1, 1]) / TILE[field]; R.vert(q); t = np.linspace(0, np.pi, 5); bd_ = np.array([[a + .036, c + .036, zb + .034], [b - .036, c + .036, zb + .034], [b - .036, d - .036, zb + .034], [a + .036, d - .036, zb + .034]]); g = sweep(np.c_[.007 * np.cos(t), -.007 * np.sin(t)], np.concatenate([np.linspace(bd_[k], bd_[(k + 1) % 4], 5)[:-1] for k in range(4)]), "gilt", up=(0, 0, 1), closed=True); k = g.V[g.F]; g = g if np.cross(k[:, 1] - k[:, 0], k[:, 2] - k[:, 0]).sum(0)[2] < 0 else g.flip(); R.vert(g)
                R.vert(merge([lathe([[.225, 0], [.220, .008], [.205, .012], [.19, .008], [.165, .010], [.15, .018], [.14, .018], [.13, .010]], 32, "gilt"), PH.carve("rose", .30, .30, .045, 20, 20, "carve_gold", base=.004, skirt=.01)]).rot("x", 180).mv((a + b) / 2, (c + d) / 2, z - .002)); continue
            R.vert(q)
            for k in range(4): R.vert(relief(.17, .17, P.H("cart_h"), .030, 10, 10, "cart_oak", mask=P.H("cart_m")).rot("z", 90 * k).mv(*(np.array([[.085, -.085, 0], [.085, .085, 0], [-.085, .085, 0], [-.085, -.085, 0]])[(k + 2) % 4])).rot("x", 180).mv((a + b) / 2, (c + d) / 2, z - .002))
    zb = z - bd
    for i in range(nx + 1):
        x = x0 + i * dx; w = bw if 0 < i < nx else bw / 2; xc = x + (0 if 0 < i < nx else (bw / 4 if i == 0 else -bw / 4))
        for j in range(ny): ya, yb = y0 + j * dy, y0 + (j + 1) * dy; g = quad([xc + w / 2, ya, zb], [xc - w / 2, ya, zb], [xc - w / 2, yb, zb], [xc + w / 2, yb, zb], mat, 1, 4, off=(i * .3, 0)); R.vert(g)
    for j in range(ny + 1):
        y = y0 + j * dy; w = bw if 0 < j < ny else bw / 2; yc = y + (0 if 0 < j < ny else (bw / 4 if j == 0 else -bw / 4))
        for i in range(nx): xa, xb = x0 + i * dx + bw / 2, x0 + (i + 1) * dx - bw / 2; g = quad([xa, yc - w / 2, zb], [xa, yc + w / 2, zb], [xb, yc + w / 2, zb], [xb, yc - w / 2, zb], mat, 1, 3, off=(0, j * .3)); R.vert(g)


def arch_pts(x0, x1, spring, rise, n=16):
    c, r = (x0 + x1) / 2, (x1 - x0) / 2; return np.array([[c + r * np.cos(t), spring + rise * np.sin(t)] for t in np.linspace(0, np.pi, n + 1)])


def hall(state, L):
    R = Room("hall_" + state, 2048); B = state == "b"
    W = Wall([-1.9, 0, 0], [0, 1, 0], [1, 0, 0]); E = Wall([1.9, L, 0], [0, -1, 0], [-1, 0, 0]); S = Wall([1.9, 0, 0], [-1, 0, 0], [0, 1, 0]); N = Wall([-1.9, L, 0], [1, 0, 0], [0, -1, 0])
    e = lambda y: L - y
    # openings in wall coordinates: x0,x1,z0,z1
    door = dict(bed=(2.25, 3.25, 0, 2.2), lib=(5.72, 6.92, 0, 2.3), stairs=(7.46, 8.76, 0, 2.95), cloak=(12.1, 13.1, 0, 2.2)); big = (9.80, 11.04, .34, 2.64)
    wo = [door["bed"], door["lib"], door["stairs"], door["cloak"]]; pn = (4.05, 4.85, 0, 2.0)
    eo = [(e(3.70), e(2.30), 0, 2.4), (e(11.0), e(9.8), 0, 2.2)]
    top = "wp_hall_old" if B else "wp_hall"; paper = top + "+plaster" if B else top
    field(R, W, 0, L, WAIN, HH - .44, wo + ([pn, big] if B else []), paper); field(R, E, 1, L, WAIN, HH - .44, eo, paper, off=.7)
    if B: field(R, W, 0, L, WAIN, 2.0, [(0, pn[0], 0, 9), (pn[1], L, 0, 9)], paper, "panel_n")
    main, back = (.95, 2.85, 0, 3.2), (1.1, 2.7, 0, 3.45)
    field(R, S, 2, 3.8, WAIN, HH - .44, [main], paper, off=.3); field(R, N, 3, 3.8, WAIN, HH - .44, [back], paper, off=.9)
    def run(Wl, cid, spans, node="static"):
        for i, (a, b) in enumerate(spans): wainscot(R, Wl, cid, a, b, node, seed=cid * 7 + i)
    k = .155
    run(W, 0, [(0, 2.25 - k), (3.25 + k, 4.05), (4.85, 5.72 - k), (6.92 + k, 7.46 - k), (8.76 + k, 9.60 if B else 9.6), (11.24, 12.1 - k), (13.1 + k, L)]); wainscot(R, W, 0, 4.05, 4.85, "panel_n" if B else "static")
    run(E, 1, [(0, e(11.0) - k), (e(9.8) + k, e(3.7) - k), (e(2.3) + k, L)]); run(S, 2, [(0, .95 - k), (2.85 + k, 3.8)]); run(N, 3, [(0, 1.1 - k), (2.7 + k, 3.8)])
    # below the big frame: low dado
    g = quad([9.6, 0, .02], [11.24, 0, .02], [11.24, .34, .02], [9.6, .34, .02], "oak_dark"); g.UV = g.V[:, [1, 0]] / 1.2; R.lmap(W(merge([g, sweep(SKIRT + [.016, 0], [[9.6, 0, 0], [11.24, 0, 0]], "oak_dark", up=(0, 1, 0))]).chart(0, lambda V: V[:, :2]))); R.vert(W(quad([9.54, 0, -.004], [11.30, 0, -.004], [11.30, .345, -.004], [9.54, .345, -.004], "oak_dark"))); R.vert(W(quad([9.6, .34, .021], [11.24, .34, .021], [11.24, .34, -.03], [9.6, .34, -.03], "oak_dark")))   # its ledge and what is behind it
    if not B:
        g = quad([9.6, .34, .0], [11.24, .34, 0], [11.24, WAIN, 0], [9.6, WAIN, 0], paper); g.UV = g.V[:, :2] / TILE[top]; R.lmap(W(g.chart(0, lambda V: V[:, :2])))
    else:
        for x0, x1 in ((9.6, 9.80), (11.04, 11.24)): g = quad([x0, .34, 0], [x1, .34, 0], [x1, WAIN, 0], [x0, WAIN, 0], paper); g.UV = g.V[:, :2] / TILE[top]; R.lmap(W(g.chart(0, lambda V: V[:, :2])))
    # cornice + picture rail
    for Wl, cid, ln in ((W, 0, L), (E, 1, L), (S, 2, 3.8), (N, 3, 3.8)):
        c = sweep(CORNICE * [1, 1], [[-.0 + .0, HH - .0, 0], [ln, HH, 0]], "oak_dark", up=(0, 1, 0)); n = max(2, int(ln / .5)); c = sweep(CORNICE, [[q, HH, 0] for q in np.linspace(0, ln, n + 1)], "oak_dark", up=(0, 1, 0)); R.vert(Wl(c))
        t = quad([0, HH - .40, .031], [ln, HH - .40, .031], [ln, HH - .30, .031], [0, HH - .30, .031], "trim_oak", n, 1); t.UV = np.stack([t.V[:, 0] / .40, (t.V[:, 1] - HH + .40) / .10], -1); R.vert(Wl(t))
    # floor
    g = quad([-1.9, 0, 0], [1.9, 0, 0], [1.9, L, 0], [-1.9, L, 0], "marble_floor", 4, 14).chart(4, lambda V: V[:, :2]); R.lmap(g)
    # runner with worn, slightly wavy pile
    y0, y1 = .62, L - .62; nx, ny = 12, int((y1 - y0) / .16); X, Y = np.meshgrid(np.linspace(-.8, .8, nx + 1), np.linspace(y0, y1, ny + 1), indexing="ij"); rn = np.random.default_rng(4)
    wob = sum(a * np.sin(X * fx + Y * fy + p) for a, fx, fy, p in zip((.0022, .0016, .0012), (1.7, 3.1, 5.3), (1.3, 2.7, 4.9), rn.random(3) * 6)); Z = .010 + wob; Z[0] = Z[-1] = .003; Z[:, 0] = Z[:, -1] = .003
    g = Geo(np.stack([X + .006 * np.sin(Y * 1.1), Y, Z], -1), grid_faces(nx + 1, ny + 1), np.stack([(X + .8) / 1.6, Y / 3.2], -1), "runner", 80).chart(5, lambda V: V[:, :2] + [0, 0]); R.lmap(g)
    for yy, s in ((y0, -1), (y1, 1)):
        q = []
        for i in range(90): x = -.79 + 1.58 * i / 89; q.append(quad([x - .006, yy, .005], [x + .004, yy, .005], [x + .004 + rn.normal() * .010, yy + s * (.05 + .02 * rn.random()), .0015], [x - .004 + rn.normal() * .008, yy + s * .055, .0015], "linen") if s > 0 else quad([x + .004, yy, .005], [x - .006, yy, .005], [x - .004 + rn.normal() * .010, yy + s * (.05 + .02 * rn.random()), .0015], [x + .004 + rn.normal() * .008, yy + s * .055, .0015], "linen"))
        R.vert(merge(q))
    coffers(R, -1.9 + .10, 1.9 - .10, 0 + .10, L - .10, HH, 2, 7 if L < 15 else 8, field="cp_gold")
    # pilasters
    pil = [(W, .14), (W, 3.72), (W, 9.34), (W, 11.56), (W, L - .14), (E, e(.14)), (E, e(4.02)), (E, e(9.46)), (E, e(11.34)), (E, e(L - .14))]
    if B: pil += [(W, 13.66), (E, e(14.30))]
    for Wl, x in pil: R.vert(Wl(PH.pilaster(0, HH - .40).mv(x, 0, 0)))
    # doors that stay shut here
    def shut(Wl, x0, x1, h, two=False, st=0):
        R.vert(Wl(PH.casing(x0, x1, h))); R.vert(Wl(P.reveal(x0, x1, h, .16, back=True, sill=True))); w = (x1 - x0)
        if two:
            for s in (0, 1): R.vert(Wl(PH.leaf(w / 2 - .002, h - .008, P.two_panel(w / 2, h), both=False, right=s == 0, off=(s * .4 + st, .2)).mv(x0 + s * (w / 2 + .002), .006, -.0775)))
        else: R.vert(Wl(PH.leaf(w - .004, h - .008, P.two_panel(w, h), both=False, off=(st, .3)).mv(x0 + .002, .006, -.0775)))
    shut(W, *door["lib"][:2], 2.3, False, .5); shut(W, *door["cloak"][:2], 2.2, False, 1.1); shut(E, e(11.0), e(9.8), 2.2, False, 1.7)
    # double door of the big living room: both leaves swing in there, hinges on the far sides
    a, b = e(3.7), e(2.3); R.vert(E(PH.casing(a, b, 2.4))); R.vert(E(P.reveal(a, b, 2.4, .30))); q = quad([1.885, 2.3, .002], [2.2, 2.3, .002], [2.2, 3.7, .002], [1.885, 3.7, .002], "oak_dark", 2, 5); q.UV = q.V[:, [1, 0]] / 1.2; R.vert(q)
    for s in (0, 1): o = [a + .002 if s == 0 else b - .002, .006, -.275]; lf = PH.leaf(.697, 2.39, P.two_panel(.70, 2.4), off=(s * .4 + .7, .2)).mv(0, 0, .0225); lf = lf if s == 0 else lf.sc(-1, 1, 1); R.vert(E(lf.mv(*o)), f"door_lounge_{'lr'[s]}", E(Geo([o], [[0, 0, 0]], [[0, 0]])).V[0])
    # bedroom doorway: leaf is dynamic, swings into the hall, hinge on the south side
    R.vert(W(PH.casing(2.25, 3.25, 2.2))); R.vert(W(P.reveal(2.25, 3.25, 2.2, .27))); R.vert(W(quad([2.25, .002, .015], [3.25, .002, .015], [3.25, .002, -.055], [2.25, .002, -.055], "oak_dark")))
    R.vert(W(PH.leaf(.994, 2.19, P.two_panel(1.0, 2.2), off=(.9, .1)).mv(2.253, .006, -.0075)), "door_bed", W(Geo([[2.253, .006, -.030]], [[0, 0, 0]], [[0, 0]])).V[0])
    # main door: double, arched head, iron strap hinges
    R.vert(S(PH.casing(.95, 2.85, 3.2)))
    R.vert(S(P.reveal(.95, 2.85, 3.2, .22, sill=True)))
    for s in (0, 1): lf = main_leaf(.947, 3.19, s); o = [.952 if s == 0 else 2.848, .006, -.08]; R.vert(S(lf.mv(*o)), f"door_main_{'lr'[s]}", S(Geo([o], [[0, 0, 0]], [[0, 0]])).V[0])
    # back door: glazed panel, fan light over it
    R.vert(N(PH.casing(1.1, 2.7, 3.45))); R.vert(N(P.reveal(1.1, 2.7, 3.45, .22, sill=True))); lf, gl = back_leaf(1.594, 2.59); o = [1.103, .006, -.08]; R.vert(N(lf.mv(*o)), "door_back", N(Geo([o], [[0, 0, 0]], [[0, 0]])).V[0]); R.vert(N(gl.mv(*o)), "door_back_glass", N(Geo([o], [[0, 0, 0]], [[0, 0]])).V[0])
    fan, fg = fanlight(1.1, 2.7, 2.60, 3.45); R.vert(N(fan.mv(0, 0, -.08))); R.vert(N(fg.mv(0, 0, -.08)), "fan_glass")
    # stairs arch: iron gate, first steps going up into the dark
    a, b = door["stairs"][:2]; ap = arch_pts(a, b, 2.30, .65); pth = np.r_[[[b, 0]], ap, [[a, 0]]]; R.vert(W(sweep(CASING, np.c_[pth, np.zeros(len(pth))], "oak_dark", up=(0, 0, 1)).flip()))
    V = []; 
    for (x0, y0_), (x1, y1_) in zip(ap[:-1], ap[1:]): q = quad([x0, y0_, 0], [x1, y1_, 0], [x1, 2.95, 0], [x0, 2.95, 0], paper); q.UV = q.V[:, :2] / TILE[top]; V.append(q.flip().chart(0, lambda V: V[:, :2]))
    R.lmap(W(merge(V)))
    inn = np.r_[[[b, 0]], ap, [[a, 0]]]; T = np.stack([np.c_[inn, np.zeros(len(inn))], np.c_[inn, np.full(len(inn), -.30)]], 1); R.vert(W(Geo(T, grid_faces(len(inn), 2), np.stack([np.repeat(_pt(inn)[:, None], 2, 1), np.repeat([[0, .3]], len(inn), 0)], -1) / 1.2, "oak_dark", 50)))
    stairs(R, W, a, b); gate = iron_gate(b - a - .02, 2.30, .65); R.vert(W(gate.mv(a + .01, 0, -.12)), "gate", W(Geo([[a + .01, 0, -.12]], [[0, 0, 0]], [[0, 0]])).V[0])
    # big empty frame (hiding place) and portraits
    ports = portraits(R, W, E, e, B, L)
    # sconces: 8 candles in 4 zones
    sc = [(W, 1.42, 0), (E, e(1.84), 0), (W, 5.21, 1), (E, e(5.46), 1), (W, 9.08, 2), (E, e(8.30) if not B else e(11.72), 2 if not B else 2), (W, 11.74 if not B else 15.30, 3), (E, e(11.70) if not B else e(14.62), 3)]
    fl = []
    for i, (Wl, x, z) in enumerate(sc):
        R.vert(Wl(PH.sconce(i, .55 if B else 0.0).mv(x, 1.86, .0))); f = Wl(Geo([[x, 1.86 + .076 + .135 + .022, .150]], [[0, 0, 0]], [[0, 0]])).V[0]; fl.append([float(q) for q in f] + [z]); R.light("point", f + [0, 0, .01], 9.0, z, r=.016)
    ty = 1.05; col2 = dress(R, W, E, S, N, e, L, B, ty)
    for y, (za, zb) in ((3.55, (0, 1)), (10.45, (2, 3))):                                       # the two crystal chandeliers: lit in the first night, half their glass on the floor later
        m, cr, pt = lux.crystal_chandelier(.58, 3, 1.15, .42, seed=int(y * 10), broken=.42 if B else 0.0, bulb="ivory" if B else "bulb0"); R.vert(m.mv(0, y, HH - .25)); R.vert(cr.mv(0, y, HH - .25), "crystals")
        for i in range(0 if B else 4): a_ = i * np.pi / 2 + .78; R.light("point", [.36 * np.cos(a_), y + .36 * np.sin(a_), HH - .25 - .92], 13, za if i in (2, 3) else zb, r=.05)
    # moon and lightning through the back door glass, light spilling down the stairs, soft fill
    R.light("area", [0, L + 1.6, 3.0], 260, 4, dir=[0, -1, -.42], size=(2.2, 2.6)); R.light("point", [-4.2, 8.1, 4.3], 60, 2, r=.25); R.light("area", [2.09, 3.0, 1.25], 12, 5, dir=[-1, 0, -.12], size=(1.30, 2.3))   # 5: what comes out of the living room when its door is open
    R.meta.update(L=L, flames=fl, portraits=ports, big=[-1.9, 10.42, .34, 1.24, 2.30], doors=dict(bed=[-1.9, 2.25, 3.25]))
    # what the game needs: reflection box, colliders, floors, named points [x, y, z, yaw]
    w = lambda y0, y1, **k: dict(b=[-2.17, y0, -1.9, y1], z=[k.pop("z0", 0), 5.2], **k); s0, s1 = 7.46, 8.76
    col = [w(-.4, 2.25), w(2.25, 3.25, id="door_bed"), w(3.25, 4.05), w(4.05, 4.85, id="panel"), w(4.85, s0), w(s0, s1, id="gate"), w(s1, 9.80), w(9.80, 11.04, id="bigframe"), w(11.04, L + .4), dict(b=[1.9, -.4, 2.2, 2.3], z=[0, 5.2]), dict(b=[1.9, 3.7, 2.2, L + .4], z=[0, 5.2]), dict(b=[1.9, 2.3, 2.2, 3.7], z=[0, 5.2], id="door_lounge"),
           dict(b=[-2.3, -.4, -.95, 0], z=[0, 5.2]), dict(b=[.95, -.4, 2.3, 0], z=[0, 5.2]), dict(b=[-.95, -.4, .95, 0], z=[0, 5.2], id="door_main"), dict(b=[-2.3, L, -.8, L + .4], z=[0, 5.2]), dict(b=[.8, L, 2.3, L + .4], z=[0, 5.2]), dict(b=[-.8, L, .8, L + .4], z=[0, 5.2], id="door_back"),
           dict(b=[1.40, .50, 1.9, 1.60], z=[0, .85], id="table"), dict(c=[1.68, .27, .16], z=[0, .8])] + col2
    ren = {"smalls": "smalls_old", "s_hall": "s_hall_old", "mahog": "oak_dark", "carve_mahog": "carve_oak"} if B else {"oak_dark": "mahog", "carve_oak": "carve_mahog"}
    for d in (R.L, R.V):
        for l in d.values():
            for g in l:
                for x, y in ren.items(): g.M[g.M == x] = y
    R.meta.update(box=[-1.9, 0, 0, 1.9, L, HH], col=col, levels=[1, 1, 1, 1, 1, 0], colors=[None] * 5 + [[1, .62, .33]] if B else [[1, .58, .27]] * 4 + [None, [1, .62, .33]], floor=[dict(b=[-1.9, 0, 1.9, L], z=0, m="marble"), dict(b=[-.8, .62, .8, L - .62], z=.012, m="carpet"), dict(b=[-2.4, 2.25, -1.9, 3.25], z=0, m="wood"), dict(b=[-2.4, 4.05, -1.9, 4.85], z=0, m="wood"), dict(b=[-.95, -.6, .95, 0], z=0, m="stone")],
                  pt=dict(main=[0, 1.0, 0, 0], bed_in=[-1.45, 2.75, 0, 90], back_in=[0, L - 1.1, 0, 180], plate=[1.66, ty + .10, .86, 90], table=[1.35, ty, 0, 90], gate=[-1.45, 8.11, 0, 270], panel=[-1.4, 4.45, 0, 270], big=[-1.35, 10.42, 0, 270], big_eye=[-1.9, 10.42, 1.55, 90], back_door=[0, L, 1.1, 0], main_door=[0, 0, 1.1, 180]))
    return R


def main_leaf(w, h, side):
    """arched top carved in relief on a square leaf, three iron strap hinges, ring handle"""
    s = .13; f = P.leaf_panels(w, h, .07, [(s, .26, w - s, .95), (s, 1.10, w - s, 2.05), (s, 2.20, w - s, h - .14)], off=(side * .37, .2)); b = f.copy(); b.V[:, 0] = w - b.V[:, 0]; b.V[:, 2] *= -1; e = rbox(w, h, .066, .004, "oak_dark", "y").mv(w / 2, h / 2, 0); e.keep(np.abs(e.V[e.F][:, :, 2].mean(1)) < .026); gs = [f, b, e]
    for y in (.50, 1.60, 2.70):
        t = np.linspace(0, 1, 22); hw = .030 - .014 * t; hw = np.where(t > .86, .010 + .034 * np.sin(np.clip((t - .86) / .14, 0, 1) * np.pi).clip(0) ** .7, hw); L_ = w * .78
        for sz in (1, -1):
            V = np.stack([np.stack([t * L_, y + k * hw, np.full(22, sz * (.035 + d))], -1) for k, d in ((-1, 0), (-.8, .006), (.8, .006), (1, 0))], 1); g = Geo(V, grid_faces(22, 4), np.stack([V[..., 0], V[..., 1]], -1) / .6, "iron", 30); gs.append(g if sz > 0 else g.flip())
            for q in (.06, .25, .45, .65, .82): gs.append(lathe([[0, 0], [.011, 0], [.010, .004], [.005, .008], [0, .009]], 9, "iron").sc(1, 1, sz).mv(q * L_, y, sz * .041) if False else lathe([[.011, 0], [.010, .004], [.005, .008], [0, .009]], 9, "iron").rot("x", 0 if sz > 0 else 180).mv(q * L_, y, sz * .041))
    hx = w - .10
    for sz in (1, -1):
        gs.append(lathe([[.040, 0], [.040, .006], [.030, .012], [.016, .016], [0, .018]], 20, "iron").rot("x", 0 if sz > 0 else 180).mv(hx, 1.08, sz * .035)); gs.append(tube([[hx + .052 * np.sin(t), 1.02 + .052 * np.cos(t), sz * (.052 + .006 * np.cos(t))] for t in np.linspace(0, 2 * np.pi, 25)], .0065, 7, "iron", caps=False))
    g = merge(gs)
    if side: g.V[:, 0] *= -1; g.F = g.F[:, ::-1]
    return g


def back_leaf(w, h):
    """lower carved panel, upper leaded glass"""
    s = .14; op = (s, 1.05, w - s, h - .14); f = P.leaf_panels(w, h, .05, [(s, .24, w - s, .88)]); 
    gs = []
    lay = [(s, .24, w - s, .88), op]; f = P.leaf_panels(w, h, .05, lay); c = f.V[f.F].mean(1); keep = ~((c[:, 1] > op[1] + .001) & (c[:, 1] < op[3] - .001) & (c[:, 0] > op[0] + .001) & (c[:, 0] < op[2] - .001)); f.keep(keep); b = f.copy(); b.V[:, 0] = w - b.V[:, 0]; b.V[:, 2] *= -1; gs += [f, b]
    e = [rbox(w, .05, .048, .002, "oak_dark", "x").mv(w / 2, .025, 0), rbox(w, .04, .048, .002, "oak_dark", "x").mv(w / 2, h - .02, 0), rbox(.03, h, .048, .002, "oak_dark", "y").mv(.015, h / 2, 0), rbox(.03, h, .048, .002, "oak_dark", "y").mv(w - .015, h / 2, 0)]; gs += e
    for sz in (1, -1):
        r = sweep(RAIL * [.9, .9] + [0, 0], P.frame_path(op[2] - op[0], op[3] - op[1]) + [w / 2, (op[1] + op[3]) / 2, 0], "oak_dark", up=(0, 0, 1), closed=True) if False else sweep(np.array([[0, .026], [-.006, .032], [-.014, .030], [-.020, .018], [-.026, .012], [-.026, -.0]]), P.frame_path(op[2] - op[0], op[3] - op[1]) + [w / 2, (op[1] + op[3]) / 2, 0], "oak_dark", up=(0, 0, 1), closed=True)
        if sz < 0: r = r.copy(); r.V[:, 0] = w - r.V[:, 0]; r.V[:, 2] *= -1
        gs.append(r)
    x0, y0, x1, y1 = op; nx, ny = 5, 5                                               # diamond leading
    for i in range(-ny, nx + ny + 1):
        for sg in (1, -1):
            a = np.array([x0 + (x1 - x0) * i / nx, y0]); d = np.array([sg * (x1 - x0) / nx, (y1 - y0) / ny]); t = np.linspace(0, ny, 200); q = a + d * t[:, None]; m = (q[:, 0] > x0) & (q[:, 0] < x1)
            if m.sum() > 4: q = q[m]; gs.append(tube([[*q[0], 0], [*q[-1], 0]], .0042, 5, "iron", caps=False))
    gs.append(P.lever().mv(w - .07, 1.0, .025)); gs.append(P.lever().rot("y", 180).mv(w - .07, 1.0, -.025))
    return merge(gs), quad([x0, y0, .001], [x1, y0, .001], [x1, y1, .001], [x0, y1, .001], "glass", 4, 6)


def fanlight(x0, x1, y0, y1):
    c = (x0 + x1) / 2; r = (x1 - x0) / 2 - .04; gs = [rbox(x1 - x0, .06, .08, .004, "oak_dark", "x").mv(c, y0 + .03, 0)]; y = y0 + .06; k = (y1 - y - .05) / r
    ring = lambda q: [[c + r * q * np.cos(t), y + r * q * k * np.sin(t), 0] for t in np.linspace(0, np.pi, 25)]
    gs += [tube(ring(1.0), .020, 6, "oak_dark"), tube(ring(.42), .010, 6, "oak_dark")] + [tube([[c + r * .42 * np.cos(t), y + r * .42 * k * np.sin(t), 0], [c + r * np.cos(t), y + r * k * np.sin(t), 0]], .009, 6, "oak_dark") for t in np.linspace(0, np.pi, 8)[1:-1]]
    p = np.array(ring(1.0)); o = np.array([[x1 if q[0] > c else x0, q[1], 0] if False else [np.clip(c + (q[0] - c) * 3, x0, x1), min(y1, y + (q[1] - y) * 3) , 0] for q in p]); V = np.stack([p, o], 1)
    sp = Geo(V, grid_faces(25, 2), V[..., :2] / 1.2, "oak_dark").flip(); gs.append(sp); gs.append(sp.copy().flip().mv(0, 0, -.01))
    f = np.stack([np.zeros(24, int), np.arange(1, 25), np.arange(2, 26)], -1); return merge(gs), Geo(np.r_[[[c, y, 0]], p], f, np.r_[[[c, y]], p[:, :2]], "glass")


def iron_gate(w, spring, rise):
    gs = []; top = lambda x: spring + rise * np.sqrt(max(0, 1 - ((x - w / 2) / (w / 2)) ** 2)) - .03; n = 9
    for i in range(n):
        x = .03 + (w - .06) * i / (n - 1); h = top(x) if 0 < i < n - 1 else spring; gs.append(tube([[x, .03, 0], [x, h, 0]], .0085, 7, "iron")); gs.append(lathe([[0, 0], [.018, .010], [.020, .025], [.008, .045], [.010, .06], [0, .13]], 8, "iron").rot("x", -90).mv(x, min(h, 1.86), 0))
        for y in (.9,): gs.append(lathe([[.009, -.03], [.019, -.01], [.019, .01], [.009, .03]], 9, "iron").rot("x", -90).mv(x, y, 0))
    for y in (.12, 1.02, 1.80): gs.append(rbox(w, .032, .012, .002, "iron", "x").mv(w / 2, y, 0))
    gs.append(tube([[w / 2 + (w / 2 - .01) * np.cos(t), spring + (rise - .02) * np.sin(t), 0] for t in np.linspace(0, np.pi, 25)], .012, 7, "iron"))
    for i in range(n - 1):                                                         # scrolls in the lock rail
        x = .03 + (w - .06) * (i + .5) / (n - 1)
        for s in (1, -1): gs.append(tube([[x + s * .030 * (1 - t / 9) * np.cos(t), 1.12 + .55 * (s > 0) + .034 * (1 - t / 9) * np.sin(t), 0] for t in np.linspace(0, 7, 20)], .0042, 5, "iron"))
    gs.append(rbox(.09, .13, .035, .004, "iron").mv(w - .07, 1.02, 0)); return merge(gs)


def stairs(R, W, a, b):
    """stub seen through the gate: marble flight going west and up"""
    wd = b - a; depth = -.30
    for i in range(14):
        z = i * .175; d0 = depth - .5 - i * .28
        t = rbox(wd + .8, .035, .31, .008, "marble", "x").mv((a + b) / 2, z + .175 - .0175, d0 - .14); r = rbox(wd + .8, .150, .02, .002, "marble", "x").mv((a + b) / 2, z + .07, d0 - .02); R.vert(W(t)); R.vert(W(r))
    x0, x1 = a - .4, b + .4; D = depth - 4.6
    for x, s in ((x0, 1), (x1, -1)): q = quad([x, 0, D], [x, 0, depth], [x, 5, depth], [x, 5, D], "oak_dark", 6, 5); R.vert(W(q if s > 0 else q.flip()))
    R.vert(W(quad([a, .002, .015], [b, .002, .015], [b, .002, depth - .02], [a, .002, depth - .02], "marble", 4, 1))); R.vert(W(quad([x0, 0, D], [x1, 0, D], [x1, 5, D], [x0, 5, D], "plaster", 3, 5))); R.vert(W(quad([x0, 0, depth], [x1, 0, depth], [x1, 0, D], [x0, 0, D], "marble", 2, 5)))
    R.vert(W(quad([x0, 5, D], [x1, 5, D], [x1, 5, depth], [x0, 5, depth], "plaster", 2, 4)))
    for x in (x0 + .12, x1 - .12):
        for i in range(12): R.vert(W(lathe([[.030, 0], [.030, .03], [.012, .05], [.022, .12], [.030, .22], [.016, .38], [.011, .5], [.016, .62], [.026, .66], [.026, .72]], 9, "oak_dark").rot("x", -90).mv(x, .175 + i * .175, depth - .5 - i * .28 - .14)))
        R.vert(W(tube([[x, .175 + .75, depth - .55], [x, .175 * 13 + .75, depth - .5 - 12 * .28 - .14]], .032, 9, "oak_dark")))


SIZES = {"L": (.74, .96), "M": (.62, .80), "S": (.48, .60), "W": (.80, .60)}


def portraits(R, W, E, e, B, L):
    """canvas nodes 'pic_XX' are drawn by the game (they melt, open their eyes, break); frames are 'frm_XX'"""
    li = [(E, e(1.05), 2.42, "M", 0), (E, e(4.78), 2.36, "L", 1), (E, e(6.32), 2.34, "L", 2), (E, e(7.62) if B else e(7.42), 2.40, "M", 0), (E, e(8.80) if B else e(9.02), 2.36, "M" if B else "S", 1), (W, 2.75, 3.52, "S", 3), (W, 4.45, 3.02, "M", 0), (W, 6.32, 3.56, "S", 1), (W, 12.60, 3.48, "S", 3), (E, e(10.4), 3.42, "S", 0), (E, e(12.72), 2.36, "L", 2)]
    li += [(W, 14.50, 2.36, "L", 2), (E, e(13.62) , 2.4, "S", 3), (E, e(15.9), 2.38, "L", 1)] if B else [(W, 13.72, 2.36, "S", 2), (E, e(13.72), 2.36, "S", 1)]
    out = []
    for i, (Wl, x, z, s, st) in enumerate(li):
        w, h = SIZES[s]; tilt = [0, .6, -.5, .9, -1.1, .3, -.4, .7, -.8, .2, 1.2, -.3, .5, -.6][i % 14] * (2.2 if B else .5); f = PH.frame(w, h, st, seed=i).rot("z", tilt); c = quad([-w / 2, -h / 2, .022], [w / 2, -h / 2, .022], [w / 2, h / 2, .022], [-w / 2, h / 2, .022], "canvas", 4, 5); c.UV = np.stack([c.V[:, 0] / w + .5, c.V[:, 1] / h + .5], -1); c.rot("z", tilt)
        lean = 1.6 if z < 3 else 5.0; o = Wl(Geo([[x, z, .01]], [[0, 0, 0]], [[0, 0]])).V[0]; fw = PH.STY[st]["W"]; g = merge([f]).rot("x", lean); c = c.rot("x", lean); up = np.sin(np.radians(lean)) * (h / 2 + fw)
        R.vert(Wl(g.mv(x, z, .004 + up)), f"frm_{i:02d}", o); R.vert(Wl(c.mv(x, z, .004 + up)), f"pic_{i:02d}", o); out.append(dict(i=i, pos=[float(q) for q in o], n=[float(q) for q in Wl.n], w=w, h=h, size=s))
    w, h = 1.24, 2.30; g = PH.frame(w, h, 2, step=.018, seed=77, cart=18); o = [10.42, .34 + h / 2, 0]; R.vert(W(g.mv(o[0], o[1], .0)), "frm_big", W(Geo([o], [[0, 0, 0]], [[0, 0]])).V[0])
    c = quad([-w / 2, -h / 2, .012], [w / 2, -h / 2, .012], [w / 2, h / 2, .012], [-w / 2, h / 2, .012], "canvas", 5, 9); c.UV = np.stack([c.V[:, 0] / w + .5, c.V[:, 1] / h + .5], -1); R.vert(W(c.mv(*o)), "pic_big", W(Geo([o], [[0, 0, 0]], [[0, 0]])).V[0])
    return out


def main(make):
    """shared command line: python <file>.py ROOM OUTDIR [--quick|--mid]"""
    name, out = sys.argv[1:3]; t = time.time(); R = make(name)
    print(name, "built", round(time.time() - t, 1), "tris", sum(g.tris for d in (R.L, R.V) for l in d.values() for g in l), flush=True); from turn import turn; turn(R)
    bake(R, quick="--quick" in sys.argv, mid="--mid" in sys.argv); export(R, out)


if __name__ == "__main__":
    main(lambda n: hall(n[-1], 17.4 if n[-1] == "b" else 14.4))
