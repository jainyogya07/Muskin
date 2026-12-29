"""What people leave standing about: the last layer of the kitchen, the hidden corridor, the studio, the suite and the glass room. Every function takes a finished Room (geometry, no bake yet) and adds to it.
Scans: sheets s_home and s_art (scan.py, CREDITS.md); own pieces: smalls.py, furnish.py, props_hall.py; pictures: paintings.py"""
import numpy as np
from kit import *
import props as P, props_hall as PH, smalls as SM, furnish as FU, paintings as PT, lux as X, cloth
from scan import Set, grime, tint, gain
from room import *
import room as RM

RM.ALB.update(plaster_d=.40, enamel_s=.07, paint_g=.31, s_home=.22, s_art=.18)

pots = lambda q=.42: dict(solid=True, tones={0: tint((.020, .024, .022), .82, q)})
def home(): return Set("s_home", dict(cart=("B07M7NSYD3", 800), can1=("B07ML7J5D2", 300), can2=("B07M6PK8QN", 300), bowls=("B084HTYYHQ", 300), wine=("B07HSMVFJX", 420), pan1=("B07BLB6644", 420), pan2=("B07BL7H8N5", 420), bask=("B07HSMVFKY", 700), lant=("B07HSPJ11F", 520), chair=("B07M6PKM8K", 640), fan=("B07XMV34PX", 420), cactus=("plant.table", 420, dict(solid=True)),
                                    leafy=("plant.floor-02", 900, pots(.30)), ivy=("plant.floor-tall", 900, pots()), birdh=("B07HPMBN4B", 300, dict(tone=gain(.55, .8))), planter=("planter.box-long", 760), run=("B079KTVCTR", 800), bench=("bench.painted", 820), ladder=("B07HSGP5PS", 340)), 4096)
def art(): return Set("s_art", dict(armch=("chair.arm-classic", 900, dict(tone=gain(.62, .8))), bust=("B07B8PXMTK", 520), vasec=("decor.vase-ceramic", 340), vaseb=("decor.vase-brass", 420), vaset=("decor.vase-tall", 300), mir=("B071V8DQTL", 700), arch=("B073WGSN2Q", 760), books=("decor.books", 480), wing=("B07DBFFS2N", 1200), cons=("B07MBFDJWL", 700), clock=("B07B8PXTVL", 560), cand1=("B075HX7JB2", 300), cand2=("B075HR7LD2", 300), stool=("B07M7MMPWY", 10), ott=("B07DBHPK22", 760), ped=("B07DBB7FVL", 620), dres=("B07FK1HLZ4", 1000, dict(tone=gain(.55, .9)))), 4096)


class Dress:
    """collects: v() vertex lit piece, sm() small things (one material), box()/cyl() colliders; free() warns when something stands there already"""
    def __init__(s, R): s.R, s.S, s.col = R, [], R.meta["col"]
    def v(s, g, n="static", o=None): s.R.vert(g, n, o) if o is not None else s.R.vert(g, n)
    def sm(s, *g): s.S += g
    def box(s, x0, y0, x1, y1, z=1., **k): s.col.append(dict(b=[round(float(q), 3) for q in (x0, y0, x1, y1)], z=[0, z], **k))
    def cyl(s, x, y, r, z=1.): s.col.append(dict(c=[round(float(x), 3), round(float(y), 3), r], z=[0, z]))
    def done(s): s.v(merge(s.S))
    def check(s):
        """pieces of this layer that cut into something of the room"""
        return


def recolour(R, old, new, where=lambda c, n: True):
    """another paint or paper on finished pieces. where(centres of the triangles, node name) -> True or a mask. Papers keep their real size"""
    top = new.split("+")[0]; k = TILE[old] / TILE[top] if old in TILE and top in TILE else 1
    for d in (R.L, R.V):
        for n, l in d.items():
            for g in l:
                M = np.asarray(g.M, dtype=object); has = np.array([str(m).split("+")[0] == old for m in M]) if len(M) else np.zeros(0, bool)
                if not has.any(): continue
                w = where(g.V[g.F].mean(1), n); has &= w if not isinstance(w, bool) else np.full(len(M), w)
                if not has.any(): continue
                M[has] = [new + ("+" + str(m).split("+")[1] if "+" in str(m) else "") for m in M[has]]; g.M = M
                if k != 1: q = np.unique(g.F[has]); g.UV[q] = g.UV[q] * k


def garlic(n=11, l=.42, seed=0):
    """a plait of garlic, hangs from the origin"""
    r = np.random.default_rng(seed); g = [SM.T(catmull([[0, 0, 0], [.004, -.006, -l * .5], [0, -.004, -l]], 6), .006, 7, "paper_o")]
    for i in range(n): a = i * 2.4; z = -.05 - i * (l - .06) / n; q = r.uniform(.017, .022); g.append(SM.L([[0, -q * .9], [q * .5, -q * .8], [q, -q * .1], [q * .8, q * .7], [q * .28, q * 1.4], [q * .16, q * 2.0], [0, q * 2.05]], 11, "paper").rot("x", 28).rot("z", np.degrees(a)).mv(.020 * np.cos(a), .020 * np.sin(a) - .004, z))
    return merge(g)


def spoons(): g = [SM.jar(.16, .052, "porc_b")]; r = np.random.default_rng(3); g += [merge([SM.T([[0, 0, .05], [r.uniform(-.05, .05), r.uniform(-.05, .05), .30]], .0055, 7, "oak"), SM.ball(.020, 0, 10, "oak", 1.2).sc(1, .45, 1).mv(0, 0, 0)]) for _ in range(0)]; return merge(g + [SM.T([[r.uniform(-.02, .02), r.uniform(-.02, .02), .04], [a, b, .29]], .0055, 7, m) for a, b, m in ((.05, .02, "oak"), (-.04, .04, "oak"), (.01, -.05, "steel"), (-.05, -.02, "ebony"))] + [SM.ball(.021, 0, 12, m).sc(1, .42, 1.25).rot("z", k * 50).mv(a * 1.06, b * 1.06, .305) for k, (a, b, m) in enumerate(((.05, .02, "oak"), (-.04, .04, "oak"), (.01, -.05, "steel"), (-.05, -.02, "ebony")))])


# ---- the kitchen upstairs -----------------------------------------------------------------------------------------------------------------------------
def kitchen(R):
    D = Dress(R); v, sm = D.v, D.sm; SB = home(); SB.build(); S = Wall([3.2, 0, 0], [-1, 0, 0], [0, 1, 0]); W = Wall([-3.2, 0, 0], [0, 1, 0], [1, 0, 0]); r = np.random.default_rng(4); z = .901
    for l in R.lights: l["power"] *= {0: .72, 1: .75}.get(l["group"], 1)
    # cupboards in bottle green, walls above the tiles in warm grey, blue silk on the landing
    recolour(R, "enamel", "enamel_s", lambda c, n: (c[:, 0] < 3.14) & ("fridge" not in n)); recolour(R, "paint_w", "paint_g", lambda c, n: c[:, 2] < 3.36); recolour(R, "damask_teal", "wp_landing")
    # east counter: bread by the window, scale, canisters, bottles; cactus on the sills
    sm(SM.board().rot("z", 80).mv(2.84, 4.36, z), SM.bread().rot("z", 84).mv(2.88, 4.40, z + .022), SM.knife().rot("z", 60).mv(2.76, 4.16, z), SM.cheese().rot("z", 30).mv(2.98, 4.10, z), SM.scale().rot("z", -90).mv(2.90, 2.34, z), SM.rolling_pin().rot("z", 74).mv(2.78, 4.78, z), spoons().mv(3.05, 4.86, z), SM.bottle(1, .29).mv(3.07, 2.68, z), SM.bottle(0, .25).mv(3.09, 2.56, z), SM.napkin().mv(2.80, 2.08, z))
    v(SB.geo("can1", n=1800).mv(3.00, 1.42, z)); v(SB.geo("can2", n=1800).mv(3.00, 1.22, z)); v(SB.geo("can1", n=1800).sc(.82).rot("z", 70).mv(3.00, 1.045, z))
    for y in (1.58, 4.30): v(fine(SB.geo("cactus", n=2000), .1).sc(.72).rot("z", y * 90).mv(3.262, y, 1.127))
    # west counter: steel pot, oil and vinegar, wine rack, radio
    v(fine(SB.geo("pan2", n=2600), .1).rot("z", 40).mv(-2.90, 1.18, z)); v(fine(SB.geo("wine", n=3400), .14).rot("z", 90).mv(-3.02, 5.86, z)); sm(SM.bottle(2, .30).mv(-3.02, 1.66, z), SM.bottle(1, .27).mv(-2.93, 1.75, z), SM.bottle(3, .24).mv(-3.05, 1.82, z), SM.jar(.12, .042, "porc_b").mv(-2.86, 1.94, z), SM.board().rot("z", 90).mv(-2.86, .84, z), *[SM.apple("apple").rot("z", k * 80).mv(-2.86 + .05 * np.cos(k * 2.1), .82 + .07 * np.sin(k * 2.1), z + .022) for k in range(4)], SM.pear().mv(-2.92, .98, z), SM.candle_stub(.06).mv(-2.80, 4.66, z))
    v(fine(SB.geo("bowls", n=2600), .1).sc(.8).rot("z", 90).mv(-2.86, 5.52, z))
    # beside the door: white trolley with pans, sack crate with apples, baskets, broom and bucket; bells for the rooms over the door
    c = fine(SB.geo("cart", n=5200), .22); cz = float(c.V[:, 2].max()); v(c.rot("z", 180).mv(-1.72, .33, 0)); D.box(-2.12, 0, -1.32, .63, .95); v(fine(SB.geo("pan1", n=2600), .1).rot("z", -30).mv(-1.60, .32, cz - .012)); sm(SM.plates(5, "porc_b").mv(-1.92, .30, cz - .012), SM.crate().rot("z", 90).mv(-2.37, .30, 0), *[SM.apple("apple" if k % 3 else "pear").rot("x", r.uniform(-40, 40)).rot("z", k * 50).mv(-2.37 + r.uniform(-.10, .10), .30 + r.uniform(-.17, .17), .10 + .055 * (k // 9) + r.uniform(0, .02)) for k in range(20)]); D.box(-2.56, 0, -2.18, .58, .3)
    sm(S(SM.bell_board(8, 1.5).mv(5.18, 2.52, .002)), S(SM.switch(2).mv(4.32, 1.34, .001)), S(SM.socket().mv(5.70, 1.16, .001)), W(SM.socket().mv(1.32, 1.14, .001)), SM.broom().rot("x", -7).rot("z", 20).mv(-1.12, .20, 0), SM.bucket().mv(-1.16, .30, 0)); D.box(-1.32, 0, -.98, .44, .3)
    v(fine(SB.geo("bask", n=4200), .2).sc(.72).rot("z", 180).mv(.90, .20, 0)); D.box(.62, 0, 1.20, .36, .35)
    for x, s in ((-2.98, 1), (2.96, 2)): sm(garlic(11, .42, s).mv(-3.12, 4.52 + .09 * s, 1.43)) if s == 1 else None
    # a runner before the range, a mat before the sink
    R.lmap(SB.flat("run", 2.05, .62, .006).rot("z", 90).mv(-1.98, 3.30, 0).chart(50, lambda V: V[:, :2])); v(FU.door_mat(.80, .46).rot("z", 90).mv(2.30, 3.30, 0))
    # paper on the larder door: the list for the week, a drawing
    N = Wall([0, 6.8, 0], [1, 0, 0], [0, -1, 0]); sm(N(SM.paper(.17, .23, "letter", 2, .006).rot("z", 2).mv(-1.92, 1.60, .590)), N(SM.paper(.15, .20, "news", 5, .006).rot("z", -4).mv(-1.72, 1.55, .590)))
    # landing: pictures over the stairs
    LE = Wall([3.2, -.14, 0], [0, -1, 0], [-1, 0, 0]); LS = Wall([3.2, -3.05, 0], [-1, 0, 0], [0, 1, 0]); v(LE(PT.framed("rocks", .66, 1, seed=3).mv(.92, 1.72, .002))); v(LS(PT.framed("lane", .50, 2, seed=5).mv(4.62, 2.05, .002))); v(LS(PT.framed("interior", .60, 1, seed=6).mv(3.62, 2.42, .002)))
    D.done(); return R


# ---- inside the walls ------------------------------------------------------------------------------------------------------------------------------------
def corridor(R):
    D = Dress(R); v, sm = D.v, D.sm; SB = home(); SB.build(); r = np.random.default_rng(9); H_ = 2.4
    BW = Wall([-2.91, 3.9, 0], [0, 1, 0], [1, 0, 0]); BE = Wall([-2.17, 11.2, 0], [0, -1, 0], [-1, 0, 0]); AN = Wall([-10.9, 11.2, 0], [1, 0, 0], [0, -1, 0]); AS = Wall([-2.91, 10.1, 0], [-1, 0, 0], [0, 1, 0])
    # old lead pipes and cloth covered wire run through everything
    sm(SM.pipe_run([[-2.862, 4.0, 2.20], [-2.862, 9.98, 2.20], [-2.862, 11.12, 2.20]], .021), SM.pipe_run([[-2.866, 4.0, 2.12], [-2.866, 10.2, 2.12]], .011, "copper"), SM.pipe_run([[-3.0, 11.14, 2.16], [-10.75, 11.14, 2.13]], .021), SM.pipe_run([[-9.72, 11.145, 2.13], [-9.72, 11.145, .02]], .017), SM.pipe_run([[-3.2, 11.15, .20], [-6.0, 11.15, .16]], .026), SM.pipe_run([[-2.862, 8.5, 2.2], [-2.862, 8.5, .02]], .015))
    wire = lambda *p: SM.T(catmull(p, 7), .0036, 5, "ebony", caps=False); v(merge([wire([-2.88, 4.2, 2.28], [-2.87, 5.4, 2.20], [-2.88, 6.6, 2.29], [-2.87, 7.9, 2.18], [-2.88, 9.2, 2.29], [-2.7, 10.5, 2.26], [-4.1, 10.66, 2.24], [-5.4, 10.64, 2.30], [-6.6, 10.65, 2.385]), wire([-6.6, 10.65, 2.385], [-7.6, 10.70, 2.22], [-8.8, 10.66, 2.30], [-10.2, 10.70, 2.22], [-10.85, 10.62, 2.05])]))
    # things on the ledge and on the floor, close to the wall so that nobody trips over them
    for i, x in enumerate((.42, .60, 1.02, 1.62, 2.35, 2.52, 3.30, 3.78)): sm(AS((SM.bottle(i, r.uniform(.17, .26)) if i % 3 else SM.jar(.12, .036, "porc_b" if i else "porc_g")).rot("x", -90).rot("y", 0).mv(x, 1.268, .046)))
    c = SM.crate(); sm(c.copy().mv(-4.95, 10.31, 0), *[SM.bottle(k, .26).rot("x", r.uniform(-9, 9)).mv(-5.12 + .085 * k, 10.31 + .05 * (-1) ** k, .02) for k in range(5)], SM.newspaper().rot("z", 12).mv(-5.75, 10.28, .001), SM.stack(4, 5).rot("z", 70).mv(-5.45, 10.24, 0), SM.bucket().mv(-9.55, 10.98, 0), SM.candle_stub(.05).mv(-9.62, 10.24, 0), SM.candle_stub(.03).mv(-9.52, 10.20, 0), SM.candle_stub(.035).mv(-2.80, 7.62, 0), SM.mouse_trap().rot("z", 90).mv(-2.84, 6.2, 0), SM.ball_toy(.075).mv(-7.0, 10.24, .075), SM.blocks(3).rot("z", 20).mv(-6.45, 11.02, 0), SM.spinning_top().rot("x", 62).mv(-6.18, 11.05, .03)); D.box(-5.22, 10.1, -4.68, 10.50, .3)
    v(fine(SB.geo("lant", n=3600), .14).sc(.85).rot("z", 200).mv(-7.72, 11.02, 0)); v(SB.geo("birdh", n=900).rot("z", 170).mv(-10.55, 10.28, 0))
    # newspapers pasted between the studs, a few bricks that fell out, letters
    for x, y, a in ((1.05, 1.35, -3), (1.42, 1.18, 4), (2.55, 1.52, 2), (5.12, 1.30, -5)): sm(BW(SM.card(.30, .40, "news").rot("z", a).mv(x, y, .036)))
    b = [fine(rbox(.21, .10, .065, .006, "brick", "x"), .12).rot("x", r.uniform(-8, 8)).rot("z", r.uniform(0, 180)).mv(x, y, .034) for x, y in ((-2.80, 5.05), (-2.78, 5.35), (-2.82, 9.05), (-4.35, 11.06), (-4.60, 11.02), (-7.55, 10.20), (-10.1, 11.04), (-10.32, 10.95))]; v(merge(b)); sm(*[SM.paper(.14, .20, "letter", i, .02).rot("z", r.uniform(0, 360)).mv(x, y, .003) for i, (x, y) in enumerate(((-2.6, 6.9), (-2.45, 7.1), (-6.9, 10.5), (-8.7, 10.6), (-8.0, 10.42)))])
    w = []                                                                              # webs: they were busier than the children
    for y in (4.2, 6.05, 7.15, 8.8): w.append(PH.web([-2.89, y, 2.36], [.68, .05, 0], [0, 0, -.42 - .2 * r.random()], "drape", .06))
    for x in (-3.6, -5.1, -7.9, -9.3, -10.4): w.append(PH.web([x, 10.12, 2.36], [.08, 1.05, 0], [0, 0, -.45 - .25 * r.random()], "drape", .08))
    w += [PH.web([-2.88, 3.94, 2.3], [.6, 0, 0], [0, 0, -.9]), PH.web([-2.19, 11.16, 2.3], [-.6, 0, 0], [0, 0, -.8]), PH.web([-10.86, 11.16, 2.3], [.7, 0, 0], [0, 0, -.9]), PH.web([-10.86, 10.14, 2.3], [0, .9, 0], [0, 0, -.7]), PH.web([-8.45, 10.9, .92], [.35, .1, 0], [0, 0, -.5])]; v(merge(w), "webs"); p = np.r_[np.c_[-2.91 + np.abs(r.normal(0, .12, 90)), r.uniform(4, 11, 90)], np.c_[r.uniform(-10.8, -3, 130), 11.18 - np.abs(r.normal(0, .14, 130))]]; v(PH.crumbs(p, 12)); D.done(); return R


# ---- where he paints -------------------------------------------------------------------------------------------------------------------------------------
def studio(R):
    D = Dress(R); v, sm = D.v, D.sm; SB = art(); SB.build(); r = np.random.default_rng(14); We = Wall([-2.62, 15.6, 0], [0, -1, 0], [-1, 0, 0]); Ws = Wall([-2.62, 9.6, 0], [-1, 0, 0], [0, 1, 0]); Ww = Wall([-9.3, 9.6, 0], [0, 1, 0], [1, 0, 0]); sill = .948
    recolour(R, "plaster_br", "plaster_d+brick"); recolour(R, "paint_w", "paint_g"); R.meta["peel"] = .40          # plaster that comes off the brick in big sheets, never the same twice
    # on the window sill: still life, bottles of turpentine, a cactus nobody waters
    y = 15.49
    for g, x in ((SB.geo("vasec", n=1600), -8.35), (SB.geo("vaseb", n=2200).sc(.62), -8.10), (SB.geo("vaset", n=600).sc(.7), -4.10)): v(g.mv(x, y, sill))
    sm(SM.pear().mv(-7.88, y - .02, sill), SM.apple().mv(-7.79, y + .01, sill), SM.orange().mv(-7.70, y - .02, sill), SM.bottle(2, .26).mv(-7.20, y, sill), SM.bottle(0, .22).mv(-7.09, y + .02, sill), SM.jar(.13, .04, "porc_w").mv(-6.95, y, sill), SM.candle_stub(.05).mv(-5.30, y, sill), SM.candle_stub(.03).mv(-5.18, y - .02, sill), SM.stack(3, 9).rot("z", 85).mv(-4.80, y, sill), SM.cup("porc_w").mv(-3.72, y, sill), SM.brushes().mv(-3.52, y, sill))
    # stag on a black column, armchair with a coat thrown over, dresser with plaster and jars
    h = SB.dims("ped")[2]; v(fine(SB.geo("ped", n=2600), .2).mv(-2.98, 13.62, 0)); v(SB.geo("bust", n=5000).rot("z", -70).mv(-2.98, 13.62, h)); D.cyl(-2.98, 13.62, .26, 1.1)
    v(fine(SB.geo("armch", n=6500), .22).rot("z", 62).mv(-8.72, 11.12, 0)); D.cyl(-8.72, 11.12, .44, 1.0); sm(SM.newspaper().rot("z", 30).mv(-8.62, 11.15, .47))
    # floor: buckets, rags, crumpled sketches, books, a crate of bottles
    sm(SM.bucket().mv(-3.10, 14.28, 0), SM.bucket("steel").rot("x", 90).rot("z", 40).mv(-8.92, 13.35, .135), SM.crate().rot("z", 86).mv(-9.02, 14.75, 0), *[SM.bottle(k, .24 + .03 * (k % 3)).mv(-9.02 + .07 * (-1) ** k, 14.60 + .08 * k, .02) for k in range(5)], SM.stack(5, 12).rot("z", 12).mv(-3.02, 11.75, 0), SM.stack(3, 13).rot("z", 50).mv(-6.90, 9.84, 0), SM.open_book().rot("z", 200).mv(-5.10, 11.6, .002), SM.candle_stub(.04).mv(-3.25, 11.62, 0)); D.box(-9.25, 14.48, -8.80, 15.02, .3)
    b = []
    for i in range(13):
        q = np.random.default_rng(100 + i); u, w_ = np.meshgrid(np.linspace(0, 2 * np.pi, 13), np.linspace(0, np.pi, 8), indexing="ij"); d = np.stack([np.cos(u) * np.sin(w_), np.sin(u) * np.sin(w_), np.cos(w_)], -1); rr = .034 * (1 + .28 * np.sin(d @ q.normal(size=3) * 5) + .20 * np.sin(d @ q.normal(size=3) * 9)); x, yy = r.choice([-7.9, -6.6, -5.0, -3.6]) + r.normal(0, .45), 14.9 + r.normal(0, .25) if i % 2 else 10.1 + r.normal(0, .2); b.append(Geo(d * rr[..., None], grid_faces(13, 8), np.stack([u / 9 + .1, w_ / 5 + .1], -1), "paper", 40).flip().mv(float(np.clip(x, -9.0, -2.9)), float(np.clip(yy, 9.75, 15.3)), .030))
    v(merge(b), "papers"); sm(*[SM.paper(.21, .28, "letter", i, .03).rot("z", r.uniform(0, 360)).mv(r.uniform(-8.4, -3.2), r.choice([r.uniform(9.9, 11.2), r.uniform(13.8, 15.2)]), .003) for i in range(7)])
    # walls: switch, clock that stands at 2:15, an old mirror, a shelf with plaster
    sm(We(SM.switch(1).mv(2.36, 1.32, .001)), We(SM.hooks(3, .5).mv(2.02 - .15, 1.62, .002)), Ws(SM.socket().mv(4.9, .32, .001))); v(We(SB.geo("mir", n=2400).rot("x", -90).mv(0, 0, 0).rot("z", 4)).mv(0, 0, 0)) if False else None
    w = [PH.web([-9.28, 9.62, 3.85], [1.2, 0, 0], [0, 0, -1.1]), PH.web([-9.28, 9.62, 3.85], [0, 1.2, 0], [0, 0, -1.0]), PH.web([-2.64, 9.62, 3.85], [-1.1, 0, 0], [0, 0, -1.2]), PH.web([-9.28, 15.55, 2.22], [0, -1.1, .55], [0, 0, -.9]), PH.web([-2.64, 15.55, 2.22], [0, -1.2, .6], [0, 0, -1.0]), PH.web([-8.4, 12.75, 3.75], [1.4, 0, 0], [0, 0, -.5], "drape"), PH.web([-5.2, 12.75, 3.72], [1.6, 0, 0], [0, 0, -.6], "drape"), PH.web([-7.9, 14.3, 1.8], [.45, .15, 0], [0, 0, -.5])]; v(merge(w), "webs"); D.done(); return R


# ---- the throne ------------------------------------------------------------------------------------------------------------------------------------------
def suite(R):
    D = Dress(R); v, sm = D.v, D.sm; SB = art(); SB.build(); r = np.random.default_rng(15); N = Wall([-5, 12.5, 0], [1, 0, 0], [0, -1, 0]); S = Wall([5, 0, 0], [-1, 0, 0], [0, 1, 0]); E = Wall([5, 12.5, 0], [0, -1, 0], [-1, 0, 0]); W = Wall([-5, 0, 0], [0, 1, 0], [1, 0, 0])
    # beside the chair: Night and her daughter Sleep, and the rider without a head
    recolour(R, "damask_red", "wp_suite"); recolour(R, "damask_cream", "silk_gold"); recolour(R, "damask_teal", "wp_landing")
    v(N(PT.framed("sleep", 1.70, 0, step=.024, seed=1).mv(2.02, 3.10, .012))); v(N(PT.framed("horseman", 1.62, 1, seed=2).rot("z", -2).mv(7.98, 3.06, .012))); v(W(PT.framed("storm", 1.05, 1, seed=3).rot("z", 3).mv(5.20, 2.70, .012)))
    v(S(PT.framed("moon", .95, 2, seed=4).mv(1.15, 2.65, .012))); v(S(PT.framed("twilight", .95, 2, seed=5).rot("z", -3).mv(8.85, 2.65, .012)))
    # two black chairs that wait on both sides of the door, a console with candles that burnt down
    w = fine(SB.geo("wing", n=6000), .22)
    for x, a in ((-3.45, 160), (3.45, 200)): v(w.copy().rot("z", a).mv(x, .72, 0)); D.cyl(x, .72, .44, 1.1)
    cd = SB.dims("cons"); v(fine(SB.geo("cons", n=4200), .3).rot("z", -90).mv(5 - .03 - cd[1] / 2, 1.95, 0)); D.box(5 - cd[1] - .05, 1.30, 5, 2.60, .8); z = cd[2]
    for k, (y, h) in enumerate(((1.55, .10), (1.68, .06), (1.82, .13))): sm(SM.candle_stub(h).mv(4.72 + .04 * (k % 2), y, z))
    v(SB.geo("cand1", n=1500).mv(4.74, 2.28, z)); sm(SM.pocket_watch().rot("z", 40).mv(4.62, 2.02, z), SM.photo(.13, .17, 6).rot("z", -70).mv(4.80, 2.46, z), SM.letters(9).rot("z", 80).mv(4.70, 2.06, z)); m = SB.geo("arch", n=3000); md = SB.dims("arch"); v(fine(m, .3).rot("z", -90).mv(5 - .03 - md[1] / 2, 1.95, 1.32))
    # on the dais: a pile of watches and glasses, empty cups; round the luggage: hats, a birdcage, an umbrella
    dz = .48; sm(*[SM.pocket_watch().rot("x", r.uniform(-20, 20)).rot("z", r.uniform(0, 360)).mv(1.02 + r.normal(0, .07), 11.05 + r.normal(0, .07), dz + .004 + .008 * k) for k in range(7)], SM.candelabra(3)[0].mv(-1.62, 10.75, dz), SM.stack(5, 20).rot("z", 30).mv(1.55, 11.55, dz), SM.stack(4, 21).rot("z", -20).mv(-1.65, 11.60, dz), SM.top_hat().rot("z", 30).mv(-4.44, 5.19, .525), SM.bird_cage().rot("z", 15).mv(-4.10, 6.02, 0), SM.cane().rot("x", -8).mv(-4.62, 4.45, 0)); D.cyl(-4.10, 6.02, .20, .6); v(PH.umbrella(1).rot("x", 80).rot("z", 40).mv(-3.75, 4.35, .08))
    sm(S(SM.switch(2).mv(3.72, 1.36, .034)), E(SM.vent(.5, .3).mv(10.6, .35, .034)))
    ws = [PH.web([x, y, 5.2], [dx, dy, 0], [0, 0, -1.4]) for x, y, dx, dy in ((-4.95, .06, 1.5, 0), (4.95, .06, -1.5, 0), (-4.95, 12.44, 1.4, 0), (4.95, 12.44, 0, -1.5), (-4.95, 12.44, 0, -1.3))] + [PH.web([-4.2, y, 5.25], [2.6, .3, 0], [0, 0, -1.0], "drape", .1) for y in (3.4, 9.2)] + [PH.web([.62, 11.85, 2.9], [.9, .3, .2], [0, 0, -.9], "strands")]; v(merge(ws), "webs"); p = np.c_[r.uniform(-4.8, 4.8, 160), r.uniform(.3, 8.6, 160)]; v(PH.crumbs(p[np.abs(p[:, 0]) > .9], 15)); D.done(); return R


# ---- the glass room of the grandmother -------------------------------------------------------------------------------------------------------------------
def sunroom(R):
    D = Dress(R); v, sm = D.v, D.sm; SB = home(); SB.build(); two = lambda k, n: merge([SB.geo(k, prim=0, n=n), SB.geo(k, prim=1)])
    # real leaves between the painted ones
    for k, x, y, s, a in (("leafy", 1.05, 3.10, 1.0, 40), ("leafy", -1.02, 3.42, .92, 200), ("ivy", .62, 3.98, 1.02, 90), ("ivy", 1.28, 2.24, .70, 10), ("leafy", -.40, 3.98, .72, 300)): v(two(k, 2000).sc(s).rot("z", a).mv(x, y, 0), "plants"); D.cyl(x, y, .22 * s + .02, .9)
    v(fine(SB.geo("cactus", n=2200), .1).mv(1.48, 1.18, .57)); v(fine(SB.geo("cactus", n=2200), .1).sc(.8).rot("z", 120).mv(1.48, .82, .57)); v(SB.geo("birdh", n=900).rot("z", 120).mv(-1.42, 3.62, .57))
    v(fine(SB.geo("bask", n=3400), .2).sc(.62).rot("z", -100).mv(1.36, .62, 0)); D.cyl(1.36, .62, .20, .4)
    # her things: glasses case, prayer book, pills, wool; his shoes under the bed
    sm(SM.book(.11, .15, .028, 5).rot("z", 20).mv(.24, .72, .621), SM.pills().mv(.06, .74, .621), SM.photo(.09, .12, 2, "silver").rot("z", 150).mv(.18, .48, .621), SM.boots().rot("z", 85).mv(-.05, 1.92, 0)); v(FU.door_mat(.62, .40).rot("z", 90).mv(.42, 1.10, 0)); D.done(); return R
