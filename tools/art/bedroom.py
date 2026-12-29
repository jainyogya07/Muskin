"""python bedroom.py bedroom_a|bedroom_b OUTDIR [--quick|--mid]   Muskin's room G2: x -7.33..-3.17, y 0..4.4, z 0..3.4. a = clean, lamp lit. b = wallpaper comes off, a nursery under it."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from scipy import ndimage as nd
from kit import *
from room import *
import props as P, props_bedroom as B, props_hall as PH, house as H, smalls as SM, furnish as FU, lux as LX, paintings as PT, cloth
from scan import Set, grime, tint, lum
from windows import bed_window

TILE.update(sheet=.8, plaster=2.2, bedprops=1.0, bedwin=1.0)
X0, X1, L, Z = -7.33, -3.17, 4.4, 3.4


def fbm(shape, lo, hi, seed, ridge=False):
    r = np.random.default_rng(seed); o = np.zeros(shape); s = hi; a = 1.0
    while s >= lo: n = nd.gaussian_filter(r.normal(size=shape), s, mode="nearest"); n /= n.std() + 1e-9; o += a * (1 - np.abs(n) if ridge else n); a *= .55; s /= 2
    return o / max(1e-9, np.abs(o).max())


def label(g, ax, reg, sgn=1, px=400.0, turn=False):
    """faces of g that look along +ax get a picture from the bedprops sheet. reg = x0,y0,x1,y1 of a 400 px preview"""
    i = "xyz".index(ax); a, b = [k for k in range(3) if k != i]; e = g.V[g.F]; n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; m = n[:, i] * sgn > .8; f = g.F[m]; V = g.V[f].reshape(-1, 3); lo, hi = V.min(0), V.max(0); u, v = (V[:, a] - lo[a]) / (hi[a] - lo[a]), (V[:, b] - lo[b]) / (hi[b] - lo[b])
    if turn: u, v = v, 1 - u
    x0, y0, x1, y1 = np.array(reg) / px; t = Geo(V, np.arange(len(V)).reshape(-1, 3), np.stack([x0 + (x1 - x0) * u, 1 - (y1 - (y1 - y0) * v)], -1), "bedprops"); r = g.copy(); r.keep(~m); return merge([r, t])


def sheet3(V, uv, mat, th, up, crease=70):
    """cloth with a back side: V (nu,nv,3), up = direction the front looks to at the middle"""
    a, b = V.shape[:2]; n = np.cross(np.gradient(V, axis=0), np.gradient(V, axis=1)); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; g = Geo(V, grid_faces(a, b), uv, mat, crease); f = g.V[g.F]; fn = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]); s = np.sign((n.reshape(-1, 3)[g.F[:, 0]] * fn).sum(1).sum()); w = up if up is not None else 1
    if up is not None and (n.reshape(-1, 3) @ np.array(up, float)).mean() < 0: n = -n; s = -s
    if s < 0: g.flip()
    return merge([g, Geo(V - n * th, grid_faces(a, b), uv, mat, crease) if s < 0 else Geo(V - n * th, grid_faces(a, b), uv, mat, crease).flip()])


def slippers():
    gs = []
    for x, y, a, sx in ((-.075, 0, 6, 1), (.085, .035, -11, -1)):
        t = np.linspace(0, 2 * np.pi, 33); ox = np.cos(t) * (.043 + .006 * np.sin(t)); oy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8 * .133; top = np.stack([ox, oy, np.full(33, .018)], -1); bot = np.stack([ox * .94, oy * .97, np.zeros(33)], -1)
        sd = Geo(np.stack([bot, top], 1), grid_faces(33, 2), np.stack([np.repeat(t[:, None] * .05, 2, 1), np.repeat([[0, .02]], 33, 0)], -1) / .7, "leather", 40); f = sd.V[sd.F]; sd = sd if (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])[:, :2] * f.mean(1)[:, :2]).sum() > 0 else sd.flip(); g = [sd, Geo(np.r_[[[0, 0, .015]], top], np.stack([np.zeros(32, int), np.arange(1, 33), np.arange(2, 34)], -1), np.r_[[[0, 0]], top[:, :2]] / .7, "linen")]
        a_, b_ = np.meshgrid(np.linspace(0, np.pi, 15), np.linspace(0, 1, 9), indexing="ij"); yy = -.010 + .140 * b_ ** .85; r = np.sqrt(np.clip(1 - (yy / .142) ** 2, 0, 1)); hgt = .056 * np.sqrt(np.clip(1 - ((b_ - .05) / 1.0) ** 2, 0, 1)) + .004; g.append(sheet3(np.stack([np.cos(a_) * (.050 * r + .002), yy, .014 + np.sin(a_) * hgt], -1), np.stack([a_ * .05, yy], -1) / .7, "leather", .003, (0, 0, 1)))
        gs.append(merge(g).rot("z", a).mv(x, y, 0))
    return merge(gs)


def curls(R, wl, spots, seed):
    """strips of wallpaper that hang off the wall: paper outside, pale back inside"""
    rn = np.random.default_rng(seed); gs = []
    for x, y1, w, l in spots:
        n, m = 26, 7; t = np.linspace(0, 1, n); rr = .035 + .03 * rn.random(); turns = 1.1 + rn.random() * 1.2; th = np.clip((t - .25) / .75, 0, 1) ** 1.5 * turns * np.pi; ds = l / (n - 1); py = [0.0]; pz = [.004]
        for q in th[1:]: py.append(py[-1] - ds * np.cos(q)); pz.append(pz[-1] + ds * np.sin(q) * (.8 if q < np.pi else 1) + .0012)
        py, pz = np.array(py), np.maximum(np.array(pz), .003); u = np.linspace(-.5, .5, m); jag = nd.gaussian_filter1d(rn.normal(0, 1, (n, 2)), 1.2, axis=0) * .05; wd = w * (1 - .45 * t ** 2)
        A = np.stack([x + wd[:, None] * u + (jag[:, :1] * (u < 0) + jag[:, 1:] * (u > 0)) * w * np.abs(u) * 2 + .03 * t[:, None] ** 2 * (rn.random() - .5), y1 + np.repeat(py[:, None], m, 1), np.repeat(pz[:, None], m, 1) + .012 * (u ** 2) * t[:, None]], -1); uv = np.stack([A[..., 0], np.repeat((y1 - t * l)[:, None], m, 1)], -1) / TILE["wp_bed"]
        g = Geo(A, grid_faces(n, m), uv, "wp_bed_old", 80); gs += [g.flip() if False else g, Geo(A - [0, 0, .0008], grid_faces(n, m), uv, "paper", 80).flip()]
    return wl(merge(gs))


def navy(a):
    """the chest is blue: blue becomes black wood, its gold rings stay"""
    k = np.clip((a[..., 2:] - a[..., :1] * .95) / (a.max(-1, keepdims=True) + 1e-4) * 6, 0, 1); return a * (1 - k) + lum(a) * k * np.array([1.25, .92, .66], np.float32) * 1.15


def scans():
    return Set("s_bed", dict(bed=("B075QDXFV5", 2048, dict(sc=.92)), stand=("B07DBB7FVP", 900), lamp=("B07DBCN4C2", 600, dict(sc=.85)), bench=("B07DBHPK22", 1024, dict(tone=tint((.40, .235, .075), .88, 1.25))), chest=("B07B4VXZZC", 1400, dict(tone=navy)), chair=("B07DBHCKHY", 1200), rug=("B079KLHJWR", 1800),
                             art1=("B073P15RLT", 512), art2=("B073NZGLGM", 512), art3=("B075YLQTNP", 512), art4=("B073NZT5JX", 512), jewel=("B07B8PXQ49", 400)), 4096)


def stand(SB):
    """nightstand of the scan with a real top drawer: node drawer slides to -y, dark box behind it"""
    f = lambda lo, hi: lo[0] > -.166 and hi[0] < .166 and hi[1] < -.12 and lo[2] > .485 and hi[2] < .645
    g = SB.geo("stand", drop=f); d = SB.geo("stand", only=f); y0, y1, z0, z1, w = -.150, .12, .492, .640, .158; q = lambda *p: quad(*p, "walnut", 1, 1)
    inn = [q([-w, y0, z0], [w, y0, z0], [w, y1, z0], [-w, y1, z0]), q([-w, y1, z0], [w, y1, z0], [w, y1, z1], [-w, y1, z1]), q([-w, y0, z0], [-w, y1, z0], [-w, y1, z1], [-w, y0, z1]), q([w, y1, z0], [w, y0, z0], [w, y0, z1], [w, y1, z1]), q([w, y0, z1], [-w, y0, z1], [-w, y1, z1], [w, y1, z1])]
    bx = [quad([-w + .01, -.14, z0 + .012], [w - .01, -.14, z0 + .012], [w - .01, .10, z0 + .012], [-w + .01, .10, z0 + .012], "oak_h", 1, 1)] + [B.box(x - .004, x + .004, -.14, .10, z0 + .004, z1 - .035, "oak_h", .001, "y") for x in (-w + .012, w - .012)] + [B.box(-w + .012, w - .012, .096, .104, z0 + .004, z1 - .035, "oak_h", .001, "x")]
    return merge([g] + inn), merge([d] + bx)


def lampset(SB):
    """foot of the scan, own shade that light shines through"""
    b = SB.geo("lamp", drop=lambda lo, hi: hi[0] - lo[0] > .25 and lo[2] > .34); s = lathe([[.162, .354], [.1625, .357], [.1385, .592], [.138, .595]], 44, "shade"); i = lathe([[.1375, .595], [.137, .590], [.1605, .358], [.162, .354]], 44, "shade")
    return b, merge([s, i, lathe([[0, .40], [.014, .405], [.030, .440], [.028, .470], [0, .492]], 14, "bulb")])


def bedroom(state):
    b = state == "b"; R = Room("bedroom_" + state, 2048); rn = np.random.default_rng(17); paper = "wp_bed_old+wall_nursery" if b else "wp_bed"; wh = .92; WD, PL = "oak_dark", "plaster"; SB = scans(); SB.build(); s_ = B.box
    N, E = Wall([X0, L, 0], [1, 0, 0], [0, -1, 0]), Wall([X1, L, 0], [0, -1, 0], [-1, 0, 0]); S, W = Wall([X1, 0, 0], [-1, 0, 0], [0, 1, 0]), Wall([X0, 0, 0], [0, 1, 0], [1, 0, 0]); D = X1 - X0
    door = (1.15, 2.15, 0, 2.2); win = (1.47, 2.93, .55, 2.85); pan = (3.2, 3.95, 0, 2.0); k = .155; top = Z - .30
    H.field(R, N, 0, D, wh, top, [], paper); H.field(R, E, 1, L, wh, top, [door], paper, off=.4); H.field(R, S, 2, D, wh, top, [win], paper, off=.9); H.field(R, W, 3, L, wh, top, [pan], paper, off=.2)
    H.field(R, W, 3, L, wh, 2.0, [(0, pan[0] + .002, 0, 9), (pan[1] - .002, L, 0, 9)], paper, "panel_w", off=.2)
    R.vert(W(quad([pan[0] - .03, 0, -.012], [pan[1] + .03, 0, -.012], [pan[1] + .03, 2.03, -.012], [pan[0] - .03, 2.03, -.012], WD, 1, 3)), "panel_w")                                        # rebate of the hidden door
    w = lambda Wl, c, a, e, node="static", h=wh: H.wainscot(R, Wl, c, a, e, node, h=h, seed=c * 5, ends=(False, False))
    w(N, 0, 0, D); w(E, 1, 0, door[0] - k); w(E, 1, door[1] + k, L); w(S, 2, 0, win[0] - k); w(S, 2, win[1] + k, D); w(W, 3, 0, pan[0]); w(W, 3, pan[0] + .002, pan[1] - .002, "panel_w"); w(W, 3, pan[1], L)
    g = quad([win[0] - k, .235, .03], [win[1] + k, .235, .03], [win[1] + k, .42, .03], [win[0] - k, .42, .03], WD); g.UV = g.V[:, [1, 0]] / 1.2; R.lmap(S(merge([g, sweep(SKIRT + [.026, 0], [[win[0] - k, 0, 0], [win[1] + k, 0, 0]], WD, up=(0, 1, 0))]).chart(2, lambda V: V[:, :2])))
    # plaster cornice, picture rail with a gold bead, ceiling: moulded frame, paper in the field, rose, a small crystal chandelier that nobody lit
    for Wl, ln in ((N, D), (E, L), (S, D), (W, L)):
        n = max(3, int(ln / .3)); ln_ = lambda y, z=0.0: [[q, y, z] for q in np.linspace(0, ln, n + 1)]; R.vert(Wl(quad([0, top - .03, -.003], [ln, top - .03, -.003], [ln, Z, -.003], [0, Z, -.003], PL, 10, 1))); R.vert(Wl(sweep(CORNICE * .74, ln_(Z), PL, up=(0, 1, 0)))); R.vert(Wl(sweep(RAIL * .8, ln_(top - .02), WD, up=(0, 1, 0))))
        t = np.linspace(-np.pi / 2, np.pi / 2, 6); R.vert(Wl(sweep(np.c_[.004 + .009 * np.cos(t), .009 * np.sin(t)], ln_(top - .052), "gilt", up=(0, 1, 0)))); R.vert(Wl(sweep(np.c_[.030 + .006 * np.cos(t), .006 * np.sin(t)], ln_(wh + .012), "gilt", up=(0, 1, 0)))) if False else None
    m, fd, bd = FU.ceiling(X0, 0, X1, L, Z, "cp_white", PL, .46); R.vert(m); R.lmap(merge([fd] + bd).chart(5, lambda V: V[:, :2])); cx, cy = -5.25, 2.2
    ro = [lathe([[.30, 0], [.285, .014], [.25, .020], [.225, .012], [.19, .016], [.16, .030], [.13, .034], [.09, .022], [.06, .045], [.03, .060], [0, .062]], 48, PL).rot("x", 180).mv(cx, cy, Z)] + [PH.carve("rose", .13, .13, .020, 10, 10, "carve_white", skirt=.004).rot("x", 180).mv(cx + .205 * np.cos(i * np.pi / 6), cy + .205 * np.sin(i * np.pi / 6), Z - .010) for i in range(12)]; R.vert(merge(ro))
    br, cr, _ = LX.crystal_chandelier(R=.27, tiers=2, drop=.52, chain=.36, broken=.35 if b else 0.0, bulb="ivory"); R.vert(br.mv(cx, cy, Z - .05)); R.vert(cr.mv(cx, cy, Z - .05), "crystals")
    # floor, door passage
    fl = "parquet_old" if b else "parquet"; c45 = np.array([[1, 1], [-1, 1]]) / 2 ** .5; f = quad([X0, 0, 0], [X1, 0, 0], [X1, L, 0], [X0, L, 0], fl, 5, 5); f.UV = f.V[:, :2] @ c45 / TILE[fl]; R.lmap(f.chart(4, lambda V: V[:, :2]))
    f = quad([X1, 2.25, 0], [-1.90, 2.25, 0], [-1.90, 3.25, 0], [X1, 3.25, 0], fl, 2, 2); f.UV = f.V[:, :2] @ c45 / TILE[fl]; R.lmap(f.chart(6, lambda V: V[:, :2])); R.vert(E(P.casing(*door[:2], 2.2)))
    pq = [quad([-1.90, 2.25, 0], [X1, 2.25, 0], [X1, 2.25, 2.2], [-1.90, 2.25, 2.2], WD, 8, 9), quad([X1, 3.25, 0], [-1.90, 3.25, 0], [-1.90, 3.25, 2.2], [X1, 3.25, 2.2], WD, 8, 9), quad([X1, 2.25, 2.2], [X1, 3.25, 2.2], [-1.90, 3.25, 2.2], [-1.90, 2.25, 2.2], WD, 6, 8)]     # lining of the passage: 1.27 m of wall
    for g, want in zip(pq, ([0, 1, 0], [0, -1, 0], [0, 0, -1])): t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]).sum(0); R.vert(g if n @ np.array(want) > 0 else g.flip())
    hw = Wall([-1.9, 0, 0], [0, 1, 0], [1, 0, 0]); dl = PH.leaf(.994, 2.19, P.two_panel(1.0, 2.2), off=(.9, .1), mat="oak_dark" if b else "mahog").mv(0, 0, .0225); dl.keep(dl.V[dl.F][:, :, 2].mean(1) < .010); R.vert(hw(fine(dl, .22).mv(2.253, .006, -.0315)), "door_in", hw(Geo([[2.253, .006, -.030]], [[0, 0, 0]], [[0, 0]])).V[0])
    # window, radiator under it
    bw = bed_window(); O = [2.2, .55, 0]
    for n in ("frame", "sill", "rod", "tieback"): R.vert(S(bw[n].copy().mv(*O)), "window")
    R.vert(S(bw["glass"].copy().mv(*O)), "win_glass"); R.vert(S(bw["curtain_l"].copy().mv(*O)), "curtain_l"); R.vert(S(bw["curtain_r"].copy().mv(*O)), "curtain_r"); R.vert(SM.radiator(13, .46).rot("z", 180).mv(-5.37, .125, 0))
    # bed: scan, linen from the cloth solver. The bed of loop 2 is 6 cm shorter
    sh = .06 if b else 0.0; q1 = 1 - sh / 2.1; bx, by = X0 + .045 + 1.079 * q1, 1.735; at = lambda g: g.sc(1, q1, 1).rot("z", 90).mv(bx, by, 0); R.vert(at(SB.geo("bed", drop=cloth.PIL)), "bed")
    lin = {"bedding": lambda: cloth.bags("pillows_made", ["sheet_w"] * 4 + ["velvet_cut"]), "quilt": lambda: merge([cloth.shell("duvet_made", "silk_green", .010, (.36, .36), .012, "silk_gold", .004), cloth.shell("throw", "knit", .010, rim=.2)]),
           "bedding_slept": lambda: merge([cloth.shell("sheet_slept", "sheet_w", .004), cloth.bags("pillows_slept", ["sheet_w"])]), "quilt_slept": lambda: cloth.shell("duvet_slept", "silk_green", .010, (.36, .36), .012, "silk_gold", .004)}
    for n, f in lin.items():
        sl = n.endswith("_slept")
        if not b or sl: R.vert(at(f()), n); R.alt[n] = 0 if b else int(sl)
    # two nightstands, the northern one has everything he needs
    s1, s2, zt = (X0 + .225, 2.985), (X0 + .225, .425), .681; st, dr = stand(SB); lb, ls = lampset(SB); lx, ly = X0 + .200, s1[1] + .085; l2 = (X0 + .200, s2[1] - .060)
    for i, q in enumerate((s1, s2)): R.vert(st.copy().rot("z", 90).mv(*q, 0)); R.vert(dr.copy().rot("z", 90).mv(*q, 0), "drawer" if i == 0 else "static", [*q, 0] if i == 0 else None)
    R.vert(lb.copy().rot("z", 20).mv(lx, ly, zt), "lamp"); R.vert(ls.copy().mv(lx, ly, zt), "lamp"); R.vert(lb.copy().rot("z", 75).mv(*l2, zt)); R.vert(ls.copy().mv(*l2, zt))
    bi = B.biscuits(); pk = label(label(bi["packet"], "z", (231, 72, 331, 112)), "y", (231, 112, 331, 135), -1); px, py, pz = s1[0] + .105, s1[1] + .035, zt; R.vert(pk.rot("z", 82).mv(px, py, pz), "packet", [px, py, pz])
    for n, (ox, oy, a) in dict(biscuit=(-.010, -.125, 20), biscuit_bitten=(-.062, -.085, -30)).items(): o = bi.origin[n]; R.vert(label(bi[n], "z", (336, 148, 384, 187)).mv(-o[0], -o[1], 0).rot("z", a).mv(px + ox, py + oy, pz), n, [px + ox, py + oy, pz])
    p0 = B.bedside(); mb = p0["matchbox"]; mb = label(label(mb.mat("paper"), "z", (334, 72, 397, 112)), "y", (334, 112, 397, 128), -1); mb.mv(-.0465, .102, -.625); R.vert(mb.rot("z", 115).mv(s1[0] + .135, s1[1] - .185, zt), "matchbox"); R.vert(p0["candle_stub"].mv(-.14, .10, -.625 + zt).mv(s1[0] + .06, s1[1] - .185, 0), "candle_stub"); B.put(R, B.glass_water(), s1[0] - .075, s1[1] - .135, zt, 0, merge_into="glass_water")
    en = B.envelopes(); R.vert(merge(list(en.values())).sc(.86).rot("z", 90).mv(s1[0] + .02, s1[1], .507), "envelopes", [s1[0], s1[1], .507])
    sm = [SM.stack(3, 5).rot("z", 80).mv(s2[0] + .045, s2[1] + .115, zt), SM.alarm_clock().rot("z", 70).mv(s2[0] + .115, s2[1] - .085, zt)]
    # black chest with gold rings, over it a gilt mirror
    cw = Wall([X1 - .050 - .231, .76, 0], [0, -1, 0], [-1, 0, 0]); on = lambda g, x, y, a=0: cw(g.rot("z", a).rot("x", -90).mv(x, .987, y)); R.vert(cw(fine(SB.geo("chest"), .16).rot("x", -90)), "dresser"); gm = FU.gilt_mirror(.60, .92, 0, 3); [R.vert(E(g.copy().mv(L - .76, 1.80, .012)), n) for n, g in gm.items()]       # frame of the chest: X along the wall, Z into the room
    sm += [on(SM.brushes(), -.06, .03, 8), on(SM.photo(.13, .17, 2), .36, -.06, -14), on(SM.ashtray(), .20, .10)] + [on(SM.perfume(i), x, y, 40 * i) for i, (x, y) in enumerate(((-.20, -.08), (-.27, -.02), (-.13, -.11)))]; cd, _ = SM.candelabra(); sm.append(on(cd, -.40, -.04, 12)); R.vert(on(SB.geo("jewel").sc(1.5), .23, -.06, 20))
    # wardrobe, bench, chair with the wet jacket, bag, slippers, rug
    al = FU.almirah(.93, .52, 2.28); ax, ay = X1 - .045 - .26, 3.868; B.put(R, al, ax, ay, 0, -90); R.vert(fine(SB.geo("bench"), .16).rot("z", 90).mv(-4.80, by, 0)); sm += [SM.newspaper().rot("z", 97).mv(-4.80, by + .24, .468), SM.open_book(seed=3).rot("z", 70).mv(-4.79, by - .22, .468)]
    j = less(cloth.garment("jacket_chair", "jacket_wet", .005, 2.2), 13000); ch = SB.geo("chair"); [R.vert(q.rot("z", 9).mv(-5.75, 3.96, 0), n) for q, n in ((ch, "chair"), (j, "jacket"))]; B.put(R, B.bag(), -4.95, 4.12, 0, -14); R.vert(slippers().rot("z", 80).mv(-6.35, 3.05, 0), "slippers")
    rg = SB.geo("rug").rot("z", 90); q = rg.V[rg.F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); rg.keep(n[:, 2] > .25 * np.linalg.norm(n, axis=1)); R.lmap(rg.mv(-4.75, 2.05, .001).chart(7, lambda V: V[:, :2]))
    # walls: landscape over the bed, four small pictures, bell, switch, sockets, vent
    R.vert(W(PT.framed("mill", 1.0, 1, seed=5).mv(by, 2.36, .012)))
    for key, x, y in (("art1", 2.985, 1.72), ("art2", s2[1], 1.72)): R.vert(fine(SB.geo(key), .05).sc(.95).rot("z", 90).mv(X0 + .010, x, y - .18))
    for key, x, y in (("art3", .42, 1.70), ("art4", .86, 1.76)): R.vert(fine(SB.geo(key), .05).mv(X0 + x, L - .012, y - .2))
    sm += [E(SM.switch(2).mv(2.45, 1.22, .001)), N(SM.socket().mv(1.72, .30, .031)), W(SM.socket().mv(.14, .30, .031)), W(SM.bell_pull(.75).mv(2.800, 1.93, .002)), E(SM.vent(.34, .20).mv(3.65, 2.80, .001)), SM.top_hat().rot("z", 30).mv(-3.52, 3.62, 2.150)]
    ic = B.intercom(); pl = label(ic["intercom"], "z", (0, 70, 125, 270)); ic["intercom"] = pl; B.hang(R, N, ic, 3.13, 1.55); ck = B.clock(); ck.pop("clock_glass"); ck["hand_h"].rot("z", -67.5); ck["hand_m"].rot("z", -90); B.hang(R, N, ck, 2.35, 2.02)
    if b:
        gs = [curls(R, Wl, sp, i) for i, (Wl, sp) in enumerate(((N, [(.52, 2.9, .16, .9), (1.07, 2.6, .13, .6), (1.62, 3.0, .2, 1.1)]), (E, [(.55, 2.9, .2, 1.0), (2.9, 2.6, .14, .7), (3.6, 3.0, .17, 1.1)]), (W, [(.12, 2.9, .18, .8), (.75, 3.0, .15, .9), (2.62, 2.8, .2, 1.0)]), (S, [(.12, 2.95, .16, .9), (3.7, 2.8, .17, .8)])))]; R.vert(merge(gs), "curls")
        fl = []
        for i in range(22): x, y = (rn.uniform(X0 + .3, X1 - .7), rn.choice([rn.uniform(3.9, 4.3), rn.uniform(.1, .5)])) if i % 2 else (rn.choice([rn.uniform(X1 - .45, X1 - .1), rn.uniform(X0 + .1, X0 + .3)]), rn.uniform(.2, 3.3)); q = curls(R, lambda g: g, [(0, 0, rn.uniform(.03, .09), rn.uniform(.08, .22))], 50 + i); fl.append(q.rot("x", 0).rot("z", rn.uniform(0, 360)).mv(x, y, .004))
        R.vert(merge(fl), "curls"); pts = np.r_[np.c_[rn.uniform(X0 + .1, X1 - .1, 60), rn.choice([rn.uniform(.06, .5), rn.uniform(3.7, 4.34)], 60) + rn.normal(0, .12, 60)], np.c_[rn.normal(cx, .35, 50), rn.normal(cy, .35, 50)]]; pts = pts[(pts[:, 0] > X0 + .06) & (pts[:, 0] < X1 - .06) & (pts[:, 1] > .06) & (pts[:, 1] < L - .06)]; R.vert(PH.crumbs(pts, 3))
        wb = [PH.web([X0 + .01, L - .01, Z - .12], [.75, 0, 0], [0, 0, -.7]), PH.web([X1 - .01, L - .01, Z - .12], [0, -.7, 0], [0, 0, -.8]), PH.web([X0 + .01, .01, Z - .12], [0, .8, 0], [0, 0, -.6]), PH.web([X1 - .02, .02, 2.3], [-.45, 0, 0], [0, .0, -.5]), PH.web([ax - .25, ay - .44, 2.28], [0, -.35, .0], [0, 0, -.6]), PH.web([cx - .25, cy, Z - .30], [.5, 0, 0], [0, 0, -.45], "drape")]; R.vert(merge(wb), "webs"); sm += [SM.blocks(2).mv(-3.50, 1.05, 0), SM.ball_toy(.08).mv(-3.62, 1.45, 0), SM.mouse_trap().rot("z", 40).mv(-6.95, .10, 0) if False else SM.mouse_trap().rot("z", 40).mv(-4.55, .30, 0)]
    R.vert(merge(sm))
    # light: in each shade one lamp (cones up and down) and six just outside (cloth lets light through)
    lz = zt + .45
    for i, (x, y) in enumerate(((lx, ly), l2)):
        R.light("point", [x, y, lz + .02], (24, 15)[i], 0, r=.035)
        for q in range(6): a = q * np.pi / 3 + .3; R.light("point", [max(x + .20 * np.cos(a), X0 + .05), y + .20 * np.sin(a), lz], (2.3, 1.5)[i], 0, r=.07, extra=1)
    R.light("area", [-5.37, -1.5, 2.6], 420, 1, dir=[0, 1, -.42], size=(1.8, 2.0)); R.light("area", [-1.1, 2.75, 1.5], 13, 2, dir=[-1, 0, -.10], size=(1.4, 2.0)); R.light("point", [-5.0, 2.1, 2.2], 8.0, 3, r=.5)
    R.block.append(quad([-1.8, 2.0, -.2], [-1.8, 3.5, -.2], [-1.8, 3.5, 2.6], [-1.8, 2.0, 2.6], "black"))
    ren = {"s_bed": "s_bed_old", "smalls": "smalls_old", "sheet_w": "sheet", "mahog": "oak_dark"} if b else {"oak_dark": "mahog", "plaster": "plaster_n", "paint_old": "paintwood"}
    for d in (R.L, R.V):
        for l in d.values():
            for g in l:
                for x, y in ren.items(): g.M[g.M == x] = y
    if b: grime("s_bed"); grime("smalls")
    bxs = lambda x0, y0, x1, y1, z1=3.4, **q: dict(b=[x0, y0, x1, y1], z=[0, z1], **q)
    col = [bxs(X0 - .4, L, X1 + .4, L + .3), bxs(X0 - .4, -.3, X1 + .4, 0), bxs(X0 - .3, -.3, X0, pan[0]), bxs(X0 - .3, *[pan[0]], X0, pan[1], id="panel_w"), bxs(X0 - .3, pan[1], X0, L + .3), bxs(X1, -.3, -1.9, 2.25), bxs(X1, 3.25, -1.9, L + .3),
           bxs(-7.33, .70, -5.10 - sh, 2.77, .75, id="bed"), bxs(X0, 2.76, X0 + .41, 3.21, .68, id="bedside"), bxs(X0, .19, X0 + .41, .66, .68), bxs(-3.69, .22, X1, 1.30, 1.0, id="dresser"), bxs(-6.03, 3.66, -5.45, 4.25, .75, id="chair"), dict(c=[-4.95, 4.12, .16], z=[0, .45]), bxs(ax - .30, 3.40, X1, L, 2.3, id="almirah"), bxs(-5.02, by - .53, -4.58, by + .53, .47), bxs(-5.95, 0, -4.79, .21, .48)]
    R.meta.update(box=[X0, 0, 0, X1, L, Z], col=col, floor=[dict(b=[X0, 0, X1, L], z=0, m="wood"), dict(b=[X1, 2.25, -1.9, 3.25], z=0, m="wood"), dict(b=[-5.97, .49, -3.53, 3.61], z=.012, m="carpet")], lamp=[lx, ly, lz], clock=[X0 + 2.35, L, 2.02],
                  pt=dict(door=[-3.6, 2.75, 0, 270], bed_side=[-5.6, 3.10, 0, 200], lie=[-6.80, 1.42, .93, 90], sit=[-6.0, 2.62, 1.14, 20], window=[-4.62, .98, 0, 215], intercom=[-4.2, 3.95, 0, 0], panel=[-6.75, 3.6, 0, 270], drawer=[s1[0], s1[1], .6, 270], bag=[-4.95, 4.12, .3, 0], win=[-5.37, 0, 1.6, 180], packet=[px, py, pz, 0]))
    return R


if __name__ == "__main__": H.main(lambda n: bedroom(n[-1]))
