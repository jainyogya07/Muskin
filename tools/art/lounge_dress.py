"""Furniture and small things of the big living room (baithak.py calls dress()). Scans: sheet s_lounge (scan.py, CREDITS.md); own pieces: smalls.py, furnish.py, props_hall.py, lux.py; pictures: paintings.py"""
import numpy as np
from kit import *
import props as P, props_hall as PH, props_bedroom as PB, smalls as SM, furnish as FU, paintings as PT, lux as X
from scan import Set, grime, tint, gain
from room import *

GY = 3.60                                                                                   # floor of the gallery


def scans():
    k = dict(solid=True)
    return Set("s_lounge", dict(sofa=("B07MJJWXFG", 1700, dict(tone=tint((.030, .045, .070), .55, .80))), love=("B075X4JB3K", 1500, dict(sc=1.2, tone=gain(.70, .95))), wing=("B07DBGPV4C", 1300), stool=("B07DBF3X2P", 760), ott=("B07B4L9BQ3", 800), chaise=("B07M7MMPWY", 1150), end=("B07MBFDS3B", 620), jar=("B0824FBQF3", 620), floor=("B07DBDY58B", 520, k), cart=("B07B8B3NPQ", 700), chest=("B07B4VXZZC", 900), cons=("B07DBG4PPP", 700),
        rug=("B079KLHJWR", 1500), rug2=("B075ZDXBR4", 900), leafy=("plant.floor-02", 900, dict(solid=True, tones={0: tint((.020, .024, .022), .85, .30)})), ivy=("plant.floor-tall", 900, dict(solid=True, tones={0: tint((.020, .024, .022), .80, .42)})), cactus=("plant.table", 400, k), books=("decor.books", 420, k), clock=("B07B8NZMZF", 500), tray=("B07B8NV9TK", 300)), 4096)


def pot(SB, h, seed, dead):
    """a big pot with leaves, a smaller one with ivy next to it"""
    if dead: return X.plant(h, seed, True, 300)
    two = lambda k, n: merge([SB.geo(k, prim=0, n=n), SB.geo(k, prim=1)])
    a = two("leafy", 2400).sc(1.55).rot("z", seed * 77); b = two("ivy", 2200).sc(h / 1.45).rot("z", seed * 41 + 20); a.V[:, 0] += .22; b.V[:, 0] -= .20; b.V[:, 1] -= .10; return merge([a, b]).rot("z", seed * 65)


def dress(R, W, E, S, N, b, bar, TV):
    """returns (colliders, extra geometry for the four 'fix' parts)"""
    SB = scans(); SB.build(); v = R.vert; gs = []; sm = []; col = []; rn = np.random.default_rng(31); box = lambda x0, y0, x1, y1, z=1.0, **k: col.append(dict(b=[x0, y0, x1, y1], z=[0, z], **k)); fl = lambda g, m=.17: fine(g, m)
    # ---- the seats round the table
    v(fine(SB.geo("sofa", n=7500), .3).sc(1.30, 1.12, 1.06).rot("z", 180).mv(7.2, 7.52, 0), "sofa"); box(6.03, 7.06, 8.37, 7.98, .80, id="sofa")
    wing = fine(SB.geo("wing", n=5000), .22)
    if not b: v(fine(SB.geo("love", n=6500), .3).rot("z", -90).mv(10.30, 9.55, 0), "sofa2"); v(wing.copy().rot("z", 68).mv(5.05, 10.25, 0), "wing1"); v(wing.copy().rot("z", 112).mv(5.0, 8.75, 0), "wing2"); box(9.76, 8.62, 10.86, 10.48, .8)
    else: v(X.sofa_sheet().rot("z", -90).mv(10.35, 9.55, 0), "sheet_sofa"); v(X.seated_sheet().rot("z", 68).mv(5.05, 10.25, 0), "sheet_man", [5.05, 10.25, 0]); v(wing.copy().rot("y", 84).mv(-.35, 0, .40).rot("z", 100).mv(5.2, 8.55, 0), "wing2"); box(9.84, 8.40, 10.90, 10.72, .8)
    col += [dict(c=[5.05, 10.25, .45], z=[0, 1.1], id="wing1"), dict(c=[5.05, 8.70, .45], z=[0, 1.1])]
    ex, ey = 4.62, 9.52; et = SB.dims("end")[2]; v(fine(SB.geo("end", n=2200), .2).sc(.86, .86, 1).mv(ex, ey, 0)); jar = fine(SB.geo("jar", n=2200), .08).sc(1.35); 
    if b: v(jar.rot("x", 90).rot("z", 40).mv(ex - .62, ey - .95, .11)); sm.append(SM.photo(.12, .16, 3).rot("x", -78).mv(ex + .05, ey, et + .012))
    else: v(jar.mv(ex - .06, ey + .02, et)); R.light("point", [ex - .06, ey + .02, et + .40], 3.4, 2, r=.05); sm += [SM.book(i=3).rot("z", 24).mv(ex + .15, ey - .12, et), SM.cup().rot("z", 60).mv(ex + .12, ey + .16, et)]
    col.append(dict(c=[ex, ey, .30], z=[0, .7])); v(fine(SB.geo("floor", n=2600), .3).rot("z", 150).mv(4.75, 11.05, 0)); 
    if not b: R.light("point", [4.95, 10.72, 1.30], 5.0, 2, r=.05)
    v(fine(SB.geo("ott", n=3600), .25).rot("z", 78 if not b else 40).mv(6.12, 11.05 if not b else 11.3, 0)); col.append(dict(c=[6.12, 11.05 if not b else 11.3, .40], z=[0, .5])); sm.append(SM.newspaper().rot("z", 60).mv(6.10, 11.0, .512) if not b else SM.newspaper().rot("z", 10).mv(5.45, 11.75, .002))
    # chaise by the windows on its own rug
    R.lmap(SB.flat("rug2", 2.1, 3.0, .009).rot("z", 90 + (6 if b else 0)).mv(9.15, 1.75, 0).chart(21, lambda V: V[:, :2])); v(fine(SB.geo("chaise", n=6500), .3).rot("z", 62).mv(9.2, 1.75, .012)); col += [dict(c=[9.55, 1.92, .42], z=[0, .8]), dict(c=[8.95, 1.62, .40], z=[0, .5])]; sm.append(SM.open_book().rot("z", 30).mv(8.80, 1.60, .47) if not b else SM.open_book().rot("z", 70).mv(8.10, 1.20, .014))
    # ---- on the big table (centre 7.2, 9.5, top .40)
    zt = .402
    if not b: sm += [SM.stack(3, 2).rot("z", 12).mv(6.78, 9.86, zt), SM.ashtray().mv(7.58, 9.88, zt), SM.playing(3).rot("z", 40).mv(7.34, 9.76, zt)]
    else: sm += [SM.ashtray().mv(7.58, 9.88, zt), SM.candle_stub(.04).mv(6.72, 9.62, zt), SM.candle_stub(.025).mv(6.86, 9.74, zt), SM.playing(3).rot("z", 40).mv(7.34, 9.76, zt), SM.playing(5).rot("z", -30).mv(7.95, 8.62, .014)]
    # ---- bar: labelled bottles between the plain ones, shaker, ice, lemons, towels; leather stools
    e0, e1, bx, by0, by1 = bar; st = fine(SB.geo("stool", n=2600), .2).sc(.98, .98, .98)
    for i, y in enumerate(np.linspace(by0 + .45, by1 - .45, 4)): g = st.copy().rot("z", 90 + rn.uniform(-16, 16)); g = g.rot("x", 90).mv(0, 0, .22) if b and i == 1 else g; v(g.mv(bx - .74, y, 0), "bar"); box(bx - .98, y - .24, bx - .50, y + .24, .8)
    zb = 1.111; sm += [SM.bottle(1, .31).mv(bx + .16, by0 + .30, zb), SM.bottle(2, .28).mv(bx + .05, by0 + .20, zb), SM.fruit_bowl(4).mv(bx + .04, by1 - .52, zb)] if not b else [SM.bottle(1, .31).rot("x", 90).rot("z", 30).mv(bx - .05, by0 + .9, zb + .037), SM.bottle(3, .28).mv(bx + .12, by0 + .24, zb), SM.candle_stub(.05).mv(bx - .1, by1 - .8, zb)]
    if not b:
        t = fl(SB.geo("tray"), .1); d = t.V.max(0) - t.V.min(0); t.sc(.44 / max(d[:2])); v(t.rot("z", 90).mv(bx + .02, (by0 + by1) / 2 + .1, zb)); zz = zb + float(t.V[:, 2].max() - t.V[:, 2].min()) * .4
        for i in range(4): gs.append(X.goblet().mv(bx - .08 + .10 * (i % 2), (by0 + by1) / 2 + .02 + .11 * (i // 2), zz))
    for q, z in enumerate((1.28, 1.74, 2.20)):                                                # own labels in the lit shelves
        for x in np.arange(e0 + .32 + .11 * q, e1 - .3, .43):
            if b and rn.random() < .5: continue
            sm.append(E(SM.bottle(int(rn.integers(4)), rn.uniform(.25, .33)).rot("x", -90).mv(x, z + .013, .262)))
    # gold cart
    v(fine(SB.geo("cart", n=4200), .3).rot("z", -90 if not b else -62).mv(11.62, 7.55, 0)); box(11.32, 7.12, 11.92, 7.98, .8); ct = SB.dims("cart")[2]
    if not b: sm += [SM.bottle(0, .30).mv(11.60, 7.36, ct * .985), SM.bottle(3, .27).mv(11.72, 7.46, ct * .985)]; gs += [X.goblet().mv(11.56, 7.62 + .1 * i, ct * .985) for i in range(3)]
    # ---- under the gallery: pictures on the panels, chest with the gramophone, console with the globe
    pic = lambda k, w, st, y, z, tilt=0, s=0: v(W(PT.framed(k, w, st, seed=s).rot("z", tilt).mv(y, z, .030)))
    pic("oysters", .92, 1, 5.95, 1.82, 0, 1); pic("ship", 1.02, 0, 7.72, 1.86, -4 if b else 0, 2); pic("eagle", .62, 2, 9.45, 1.84, 0, 3); pic("moon", .98, 1, 11.05, 1.84, 6 if b else 0, 4)
    if not b:
        for y in (5.95, 7.72, 9.45, 11.05): gs += [W(tube(catmull([[y, 2.50, .03], [y, 2.56, .10], [y, 2.52, .19]], 5), .006, 6, "brass_p")), W(X.box(y - .14, y + .14, 2.49, 2.515, .175, .205, "brass_p", .004, "x")), W(X.box(y - .125, y + .125, 2.484, 2.490, .182, .198, "led", .001, "x"))]; R.light("area", W(Geo([[y, 2.47, .20]], [[0, 0, 0]], [[0, 0]])).V[0], 2.6, 2, dir=[-.45, 0, -1], size=(.03, .24), extra=1)
    cd = SB.dims("chest"); v(fine(SB.geo("chest", n=3200), .35).rot("z", 90).mv(X_(cd[1]), 7.72, 0)); box(2.2, 7.18, 2.2 + cd[1] + .04, 8.26, 1.0); sm += [SM.gramophone().rot("z", 90).mv(2.46, 7.55, cd[2]), SM.stack(2, 7).rot("z", 80).mv(2.44, 8.06, cd[2])]
    cd = SB.dims("cons"); v(fine(SB.geo("cons", n=2600), .35).rot("z", 90).mv(X_(cd[1]), 11.05, 0)); box(2.2, 10.44, 2.2 + cd[1] + .04, 11.66, .85); sm += [SM.globe().mv(2.42, 10.72, cd[2]), SM.letters(4).rot("z", 100).mv(2.40, 11.12, cd[2])]; bk = SB.geo("books", n=2600); v(fine(bk.rot("z", 90), .3).mv(2.40, 11.38, cd[2]))
    v(wing.copy().rot("z", 78).mv(2.72, 5.95, 0) if not b else wing.copy().rot("z", 130).mv(2.85, 5.75, 0)); col.append(dict(c=[2.74, 5.92, .42], z=[0, 1.1])); v(SB.geo("cactus", n=2200).mv(4.62 + .10, 9.52 - .20, et) if not b else SB.geo("cactus", n=2200).rot("x", 95).mv(2.42, 8.9, .09))
    sm += [W(SM.switch(3).mv(2.02, 1.42, .031)), W(SM.switch(2).mv(3.98, 1.42, .031)), W(SM.socket().mv(5.0, .30, .031)), W(SM.socket().mv(8.60, .30, .031)), W(SM.vent(.5, .3).mv(9.45, 2.72, .031)), E(SM.socket().mv(13. - 2.0, .30, .001)), S(SM.socket().mv(9.75, .32, .001))]
    # ---- gallery: pictures, chairs, books, a runner
    for i, (y, k, w) in enumerate(((1.6, "castle", 1.05), (4.2, "winter", 1.0), (6.9, "wood", .80), (9.6, "storm", 1.05))): pic(k, w, (0, 1, 2, 1)[i], y, 5.35, (3, -5, 0, 7)[i] if b else 0, 10 + i)
    for y, a in ((2.9, 90), (8.25, 90)): v(wing.copy().rot("z", a + (0 if not b else 30)).mv(2.72, y, GY))
    # ---- the picture over the seats, plants
    y_ = 13.0 - 9.6; v(E(PT.framed("mill", 2.05, 0, step=.03, seed=77).rot("z", 5 if b else 0).mv(y_, 2.62, .012)))
    for i, (x, y, h) in enumerate(((11.45, 12.1, 2.35), (2.95, 12.2, 2.1), (11.5, 1.0, 2.35))): v(pot(SB, h if not b else h + .3, i, b).mv(x, y, 0), "plants"); col.append(dict(c=[x, y, .34], z=[0, 1.6]))
    if b: aged(R, W, E, S, N, SB, sm, box, rn)
    v(merge(sm))
    if b: grime("s_lounge"); grime("smalls")
    return col, gs


def X_(d): return 2.2 + .035 + d / 2


def aged(R, W, E, S, N, SB, sm, box, rn):
    """what the years did: paper off the gallery wall, books and glass on the floor, webs"""
    v = R.vert; q = []
    for i, (y0, y1, z0, z1, k) in enumerate(((.55, 1.0, 4.4, 6.2, "f"), (2.75, 3.05, 4.6, 6.3, "l"), (5.35, 5.95, 4.3, 6.1, "f"), (8.05, 8.35, 4.2, 6.4, "l"), (11.0, 11.7, 4.4, 6.2, "f"))):
        PH.PAPER[0] = "wp_lounge_old"; o = PH.flap(y0, y1, z0, z1, 90 + i, 0, rho=.06 + .02 * rn.random(), keep=.6 + .3 * rn.random()) if k == "f" else PH.lift((y0 + y1) / 2, z0, z1, .20, 1 if i % 2 else -1, 90 + i, 0); [v(W(g)) for g in o]
    PH.PAPER[0] = "wp_hall_old"
    p = np.r_[np.c_[rn.uniform(2.4, 12.0, 260), rn.uniform(.2, 12.6, 260)]]; v(PH.crumbs(p, 8)); p = np.c_[rn.normal(9.9, .35, 50), rn.normal(4.9, .8, 50)]; v(PH.crumbs(p, 9, (.004, .016), "bottle_g"))
    for i in range(9): sm.append(SM.book(i=i).rot("x", rn.uniform(-6, 6)).rot("z", rn.uniform(0, 360)).mv(rn.uniform(2.6, 3.9), rn.uniform(8.6, 12.0), .002))
    sm += [SM.paper(.2, .27, "letter", i, .03).rot("z", rn.uniform(0, 360)).mv(rn.uniform(5.6, 9.6), rn.uniform(5.0, 6.4), .001) for i in range(6)] + [SM.bottle(2, .30).rot("x", 90).rot("z", 65).mv(9.55, 6.95, .038), SM.bottle(0, .30).rot("x", 90).rot("z", 15).mv(8.9, 5.7, .038), SM.candle_stub(.04).mv(6.0, 12.1, 0), SM.candle_stub(.02).mv(6.14, 12.22, 0), SM.mouse_trap().rot("z", 20).mv(2.40, 9.9, 0)]
    c = [7.2, 7.35, 6.8]; w = []
    for a, b_, k in ((( -.9, 0, -.9), (.9, .2, -1.2), "strands"), ((0, -.9, -1.0), (.1, .9, -1.3), "strands")): p0 = np.array(c) + a; w.append(PH.web(p0, np.array(b_) - a, [0, 0, -.55], "drape"))
    for x0, y0, dx, dy, z in ((2.22, .04, 1.2, 0, 6.45), (2.22, .04, 0, 1.3, 6.45), (12.18, .04, -1.2, 0, 6.45), (12.18, 12.96, 0, -1.3, 6.45), (2.22, 12.96, 1.1, 0, 3.2), (2.22, 12.96, 0, -1.1, 3.2), (4.30, 5.10, 0, .9, 3.22), (4.30, 8.95, 0, -.9, 3.22), (11.9, 6.9, 0, .8, 2.4)): w.append(PH.web([x0, y0, z], [dx, dy, 0], [0, 0, -1.0]))
    v(merge(w), "webs")
