"""Furniture and small things of the entrance hall. dress() is called by house.hall(); it returns the colliders of what it put there.
Scans: sheet s_hall (see scan.py and CREDITS.md). Own pieces: furnish.py, smalls.py, props_hall.py"""
import numpy as np
from kit import *
import props as P, props_hall as PH, furnish as FU, smalls as SM, props_bedroom as PB, lux, cloth
from scan import Set, grime, tint, gain
from room import *


def scans(): return Set("s_hall", dict(bench=("B073G7BVBP", 1100, dict(tone=tint((.050, .011, .012), .85, .55))), console=("B07MFXNYB2", 1100), chair=("B07DBFFG4Q", 1500, dict(sc=.88, tone=gain(.62, .82))), ped=("B07DBB7FVL", 900, dict(sc=.86)), demi=("B07M6PK8SV", 1200, dict(tone=gain(.42, .85))), lamp=("B07MHMSDJL", 640), bust=("B07B8PXMTK", 1000), torch=("B07DBCN3KB", 900)), 4096)


def dress(R, W, E, S, N, e, L, B, ty):
    SB = scans(); SB.build(); sm = []; col = []; X0, X1 = -1.9, 1.9; v = R.vert; rn = np.random.default_rng(23); box = lambda x0, y0, x1, y1, z=1.0, **k: col.append(dict(b=[x0, y0, x1, y1], z=[0, z], **k)); fl = lambda g, m=.16: fine(g, m)
    # table with the silver plate, umbrella stand (the game knows where they are)
    v(PH.table(dust=B).rot("z", -90).mv(X1 - .245, ty, 0)); v(PH.plate().mv(1.66, ty + .10, .82), "plate", [1.66, ty + .10, .82]); v(PH.vase().mv(1.70, ty - .34, .82)); v(P.bouquet(dead=B).mv(1.70, ty - .34, 1.118)); sm.append(SM.letters(3).rot("z", 74).mv(1.70, ty + .40, .821))
    v(PH.stand().mv(1.68, .27, 0))
    for i, (ax, ay, t) in enumerate(((.03, .02, 9), (-.04, -.03, -8), (.0, .05, 12))[: 2 if B else 1]): v(PH.umbrella(i).rot("x", t).rot("z", 70 * i + 20).mv(1.68 + ax, .27 + ay, .02))
    v(FU.door_mat().mv(0, .325, 0))
    # tall clock, it is always 2:15; hooks with coats. Later: one coat, one hat over it
    PB.put(R, FU.longcase(), X0 + .19, .60, 0, 90); box(X0, .34, X0 + .34, .86, 2.4, id="clock"); sm.append(W(SM.hooks(4, .80).mv(1.48, 1.605, .002)))
    hung = lambda n, m, y, a, k: less(cloth.garment(n, m, .005, 2.2), k).rot("z", 90 + a).mv(X0 + .062, y, 1.585)
    if B: v(hung("robe", "coat", 1.58, 0, 6500), "coat_hook"); sm.append(SM.top_hat().rot("y", 5).mv(X0 + .120, 1.58, 1.640))
    else: v(merge([hung("coat_long", "coat", 1.18, 3, 5500), hung("coat_short", "suit", 1.58, -4, 4500)])); sm += [SM.top_hat().rot("x", -78).rot("z", 90).mv(X0 + .035, 1.79, 1.66), SM.cane().rot("x", 0).rot("y", -4.5).mv(X0 + .150, 1.93, 0)]
    sm.append(SM.boots().rot("z", 96).mv(X0 + .22, 1.40, 0)); box(X0, 1.0, X0 + .24, 1.9, 1.7)
    sm += [S(SM.barometer().mv(.42, 1.80, .002)), S(FU.key_board(left=1 if B else 99).mv(3.40, 1.76, .002)), S(SM.switch(2).mv(.70, 1.53, .001)), W(SM.switch(1).mv(3.50, 1.53, .001)), W(SM.socket().mv(5.02, .30, .031)), E(SM.socket().mv(e(8.52), .30, .031)), W(SM.vent(.40, .24).mv(9.04, 3.55, .001)), E(SM.vent(.40, .24).mv(e(12.0), 4.05, .001))]
    # east wall: chair, velvet bench, iron console with the telephone, chair
    ch = fl(SB.geo("chair", n=8000)); v(ch.copy().rot("z", -84).mv(1.47, 5.02, 0)); v(ch.copy().rot("z", -95).mv(1.47, 8.93, 0)); box(1.10, 4.70, X1, 5.34, 1.0); box(1.10, 8.61, X1, 9.25, 1.0); v(fl(SB.geo("bench", n=4500)).rot("z", -90).mv(1.59, 6.35, 0)); box(1.35, 5.84, X1, 6.86, .5)
    v(fl(SB.geo("console", n=7000)).rot("z", -90).mv(1.685, 7.80, 0)); box(1.52, 7.24, X1, 8.36, .85); zt = .803; lx, ly = 1.67, 8.13; v(fl(SB.geo("lamp", n=3500), .08).rot("z", -90).mv(lx, ly, zt)); sm += [SM.phone().rot("z", -82).mv(1.675, 7.62, zt), SM.ashtray().mv(1.62, 7.90, zt), SM.photo(.12, .16, 4, "gilt").rot("z", -100).mv(1.76, 7.36, zt)]
    if not B: R.light("point", [lx - .03, ly, zt + .27], 3.2, 2, r=.03)
    # stag on a black pedestal next to the library door (node stag: it can look at him)
    v(fl(SB.geo("ped", n=3200)).rot("z", 90).mv(-1.62, 5.23, 0)); h = SB.dims("ped")[2]; o = [-1.62, 5.23, h]; v(fl(SB.geo("bust"), .06).rot("z", 90 if not B else 52).mv(*o), "stag", o); box(X0, 5.02, -1.40, 5.44, 1.1)
    # far end: half round table, radiator, tree, two standing lamps
    v(fl(SB.geo("demi", n=4500)).rot("z", -90).mv(1.665, 12.72, 0)); box(1.46, 12.10, X1, 13.0 if B else 13.04, .75); zt = SB.dims("demi")[2] + .002; cd, _ = SM.candelabra(); sm += [SM.bird_cage().rot("z", 25).mv(1.68, 12.50, zt), cd.rot("z", -80).mv(1.72, 13.02, zt), SM.photo(.13, .17, 1).rot("z", -70).mv(1.66, 12.80, zt)]
    v(SM.radiator(9, .60).rot("z", -90).mv(X1 - .125, 13.62, 0)); box(X1 - .21, 13.26, X1, 13.98, .62); py = 14.30 if B else 13.72; v(lux.plant(1.95, 5, dead=B, leaves=230).mv(-1.50, py, 0)); box(-1.80, py - .28, -1.22, py + .28, 1.0)
    for i, x in enumerate((-1.50, 1.50)):
        if B and i == 0: v(fl(SB.geo("torch", n=3400)).rot("x", 84).rot("z", 172).mv(-1.42, L - 1.75, .165)); box(-1.75, L - 1.9, -1.15, L - .1, .4); continue
        v(fl(SB.geo("torch", n=3400)).mv(x, L - .36, 0)); col.append(dict(c=[x, L - .36, .17], z=[0, 1.8]))
        if not B: R.light("point", [x, L - .36, 1.88], 11, 3, r=.05)
    # velvet on a brass rod in front of the stairs
    rod = [tube([[7.03, 3.13, .115], [9.02, 3.13, .115]], .014, 10, "brass"), lathe([[0, 0], [.012, .0], [.026, .018], [.028, .034], [.016, .050], [.008, .062], [0, .064]], 14, "brass").rot("y", 90).mv(9.02, 3.13, .115), lathe([[0, 0], [.012, .0], [.026, .018], [.028, .034], [.016, .050], [.008, .062], [0, .064]], 14, "brass").rot("y", -90).mv(7.03, 3.13, .115)] + [tube(catmull([[x, 3.08, .0], [x, 3.08, .07], [x, 3.115, .115]], 5), .007, 7, "brass") for x in (7.12, 8.93)]
    v(W(merge(rod)))
    for x, sd in ((7.06, 1), (8.70, 2)):
        if B and sd == 2: continue
        g = lux.curtain(.27, 3.06, 5, .040, sd, "velvet_r", .06 if B else 0); q = g.V[:, 1]; k = np.exp(-((q - 1.22) / .42) ** 2) * .38; c = x + .135 + (.05 if x > 8 else -.05); g.V[:, 0] = c + (g.V[:, 0] + x - c) * (1 - k); g.V[:, 2] = .045 + g.V[:, 2] * (1 - k * .4) + .012; v(W(g)); a = np.linspace(0, 2 * np.pi, 21); sm.append(W(SM.T(np.stack([c + .098 * np.cos(a), 1.22 - .02 * np.cos(a), .10 + .062 * np.sin(a)], -1), .009, 7, "gilt", False)))
        for i in range(2): sm.append(W(merge([SM.L([[0, 0], [.012, -.004], [.020, -.018], [.014, -.030], [.022, -.040], [.026, -.16], [0, -.162]][::-1], 12, "gilt").rot("x", -90), SM.T([[0, 0, 0], [0, .06, 0]], .004, 5, "gilt")]).mv(c - .02 + .05 * i, 1.13 - .035 * i, .172)))
    if B: aged(R, W, E, S, N, e, L, SB, sm, box, rn)
    v(merge(sm)); 
    if B: grime("s_hall"); grime("smalls")
    return col


def aged(R, W, E, S, N, e, L, SB, sm, box, rn):
    """thirty years later: paper hanging in strips, plaster and glass on the floor, cobwebs, a chair somebody threw"""
    v = R.vert; X0, X1 = -1.9, 1.9; fp, ba = [], []
    for i, (Wl, x0, x1, z0, z1, off, k) in enumerate(((W, 4.92, 5.50, 2.55, 3.95, 0, "f"), (W, 8.90, 9.18, 2.40, 4.1, 0, "l"), (W, .34, .82, 2.75, 4.2, 0, "f"), (W, 13.30, 13.52, 1.60, 3.2, 0, "l"), (W, 15.62, 16.30, 2.2, 4.0, 0, "f"), (E, e(5.98), e(5.42), 3.05, 4.3, .7, "f"), (E, e(8.32), e(8.20), 1.7, 3.8, .7, "l"), (E, e(11.98), e(11.55), 2.3, 3.7, .7, "f"), (E, e(14.98), e(14.80), 1.6, 4.2, .7, "l"), (E, e(16.90), e(16.45), 2.4, 4.1, .7, "f"), (S, .10, .52, 2.6, 4.2, .3, "f"), (N, 3.05, 3.62, 2.3, 4.2, .9, "f"))):
        q = PH.flap(x0, x1, z0, z1, 60 + i, off, rho=.05 + .02 * rn.random(), keep=.6 + .3 * rn.random()) if k == "f" else PH.lift((x0 + x1) / 2, z0, z1, .16 + .10 * rn.random(), 1 if i % 2 else -1, 60 + i, off); [v(Wl(g)) for g in q]
    p = np.r_[np.c_[rn.uniform(-1.75, 1.75, 90), rn.uniform(.3, L - .3, 90)], np.c_[np.sign(rn.normal(size=110)) * rn.uniform(1.15, 1.80, 110), rn.uniform(.3, L - .3, 110)]]; v(PH.crumbs(p, 5)); q = np.concatenate([np.c_[rn.normal(0, .42, 60), rn.normal(y, .42, 60)] for y in (3.55, 10.45)]); g = PH.crumbs(q, 6, (.004, .013), "crystal"); g.V[:, 2] += .012; v(g, "crystals")
    ch = fine(SB.geo("chair", n=8000), .16); v(ch.rot("x", 86).mv(0, .40, .335).rot("z", -58).mv(1.28, 15.75, 0)); box(.90, 15.25, 1.75, 16.25, .7)
    c = PH.frame(.62, .80, 1, seed=91); v(c.rot("x", 68).rot("z", -90).mv(1.68, 16.75, .42)); sm += [SM.newspaper().rot("z", 28).mv(-1.25, 9.2, 0), SM.paper(.2, .27, "letter", 4, .03).rot("z", -50).mv(.98, 7.35, .001), SM.paper(.2, .27, "letter", 5, .03).rot("z", 15).mv(1.16, 7.10, .001), SM.candle_stub(.03).mv(1.05, 9.55, 0), SM.mouse_trap().rot("z", 80).mv(-1.72, 9.10, 0)]
    z = 5.2 - .42; t = 5.2 - .26; w = [PH.web([X0 + .02, .02, z], [0, 1.0, 0], [0, 0, -1.1]), PH.web([X0 + .02, .02, z], [.9, 0, 0], [0, 0, -.8]), PH.web([X1 - .02, L - .02, z], [0, -1.1, 0], [0, 0, -1.0]), PH.web([X1 - .02, L - .02, z], [-.9, 0, 0], [0, 0, -.7]), PH.web([X0 + .02, L - .02, z], [0, -.9, 0], [0, 0, -1.2]), PH.web([X0 + .10, 3.86, 4.6], [.0, .55, 0], [0, 0, -.9]), PH.web([X1 - .10, 9.33, 4.6], [0, -.60, 0], [0, 0, -.9]), PH.web([X0 + .10, 11.44, 4.55], [0, -.7, 0], [0, 0, -.8]), PH.web([X0 + .22, .34, 2.2], [0, -.32, 0], [0, 0, -.7]), PH.web([1.86, .62, .80], [0, .85, 0], [-.0, 0, -.45], "strands"), PH.web([1.50, L - .36, 1.70], [.38, 0, 0], [0, .0, -.6]), PH.web([-1.62, 5.23, 1.02], [-.26, .20, .2], [0, 0, -.4])]
    for y in (3.55, 10.45): w += [PH.web([-.5, y, 4.55], [1.0, 0, -.05], [0, 0, -.75], "drape"), PH.web([.02, y - .5, 4.45], [0, 1.0, .05], [0, 0, -.7], "drape"), PH.web([.05, y, 4.85], [.75, .1, -.55], [0, 0, -.3], "strands")]
    for y in (6.9, 13.9): w.append(PH.web([-1.75, y, t], [3.5, .2, 0], [0, 0, -.75], "drape", .12))
    v(merge(w), "webs")
