#!/usr/bin/env python
"""Loop 4: wool that pulls, nails that give, a big old mirror and the man in it, a man made of glass, a rocking chair with nobody in it, needles, scissors.
python tools/audio/loop4.py [ids] [--sheet x.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
ME = dict(near=1, far=8)


def boom(r, f=38, t=.5): t_ = T(t * 2.2); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t_ / .03))) / SR) * decay(t * 2.2, t)
def big(r, t=26): return plate("glass", 2.3, 1.5, .006, r, (r.uniform(.25, .4), r.uniform(.3, .45)), t, 9000, 260)      # the pane of the mirror: held by its frame, so it rings short and low
def piece(r): return plate("glass", r.uniform(.06, .16), r.uniform(.05, .12), .004, r, (.2, .3), 12, 16000, 40, "free")
def tinkle(d, dens, r, al=1.8, k=16): P = [unit(piece(r).hit(r.uniform(.03, .07))) * r.uniform(.4, 1) for _ in range(k)]; return mix((unit(scatter(d, dens, P, r, al)), 0, 0), (unit(scatter(d, [(t, v * 2.2) for t, v in dens], "glass", r, al)), 0, -5))
def palm_(r, f=120): return mix((unit(boom(r, f, .06)), 0, 0), (smack(r, .8), .001, -8), (noise(.05, r, -1, 500, 4500) * decay(.05, .03), 0, -9))
def cluster(d, r, f0, n=9, up=.0, vib=.006, dark=3200): return lp(unit(sum(np.sin(2 * np.pi * np.cumsum(f0 * 2 ** (k * .083 + r.uniform(-.02, .02)) * (1 + up * np.linspace(0, 1, N(d)) + vib * wander(d, r, 6)[:N(d)])) / SR + r.uniform(0, 6.28)) * (.5 + .5 * np.abs(wander(d, r, 11)[:N(d)])) for k in range(n))), dark)
def wet(d, r, f, wob=.004): return unit(sum(np.sin(2 * np.pi * np.cumsum(q * f * (1 + wob * wander(d, r, 2.2)[:N(d)])) / SR) * a for q, a in ((1, 1), (2.76, .16), (1.003, .7), (5.4, .03))))       # a wet finger on the rim


# ------------------------------------------------------------------ the sheet and the wool
@sound("mir_string", level=-22, near=2, far=26)
def _(r, i):  # it goes taut like a string, then it runs over wood
    b = bar("oak", .8, .03, r, .2, 18, 5000); return mix((pluck(92, 1.1, r, .35, .8, .09), 0, 0), (pluck(138, .9, r, .3, .5, .2), .012, -7), (creak(.9, [(0, 60), (.3, 150), (.9, 40)], b, r, .4, .4, 0, .3, hump(.9, .3)), .05, -5), (rustle(1.0, hump(1.0, .35), r, "wool"), .02, -9), dur=1.4)


@sound("mir_nail", 4, level=-18, near=2.2, far=34)
def _(r, i):  # a rusty nail out of old wood
    f = (520, 610, 470, 690)[i]; b = body("beam", r); return mix((squeal(.20, [(0, f), (.20, f * 1.5)], b, r, .04, hump(.20, .75), .2, .12), 0, -3), (b.hit(.3), .185, 0), (bar("steel", .09, .004, r, .3, 20, 13000).hit(.05), .19, -7), (scatter(.35, [(0, 200), (.35, 5)], "wood", r), .18, -9), (bar("steel", .09, .004, r, .2, 26, 13000).hit(.05), .55 + .1 * r.uniform(), -14), (bar("steel", .09, .004, r, .4, 26, 13000).hit(.04), .66 + .1 * r.uniform(), -19), dur=1.1)


@sound("mir_drag", level=-26, near=1.6, far=20)
def _(r, i): v = hump(1.5, .3, 1.2); return mix((unit(rustle(1.5, v, r, "canvas")), 0, 0), (unit(shaped(1.5, r, [(120, -8), (500, 0), (2600, -8), (9000, -22)]) * v), 0, -3), (scatter(1.4, [(0, 40), (1.4, 5)], "wood", r), 0, -16), dur=1.7)


# ------------------------------------------------------------------ the glass, while it is still whole
@sound("mir_axe", level=-27, near=2.4, far=26)
def _(r, i):  # an axe falls on boards, but the boards are not in this room
    b = body("floorboard", r); s = bar("steel", .24, .012, r, .2, 16, 9000); x = mix((unit(b.hit(1.1)), 0, 0), (unit(s.hit(.1)), .004, -5), (unit(b.vary(r).hit(.8)), .13, -5), (unit(s.vary(r).hit(.1)), .135, -9), (unit(b.vary(r).hit(.7)), .29, -12), dur=1.2); return lp(inroom(unit(x), "hall", 2.0, -4), 1500)


@sound("mir_touch", 3, level=-31, near=1.2, far=12)
def _(r, i): g = big(r, 14); return mix((unit(palm_(r, 90)), 0, -3), (unit(lp(g.hit(5), 900)), .002, -6), (squeal(.35, [(0, 640 + 90 * i), (.35, 420)], body("pane", r), r, .05, hump(.35, .4), .5, .1), .12, -13), dur=.8)


@sound("mir_breath", level=-28, near=1, far=10)
def _(r, i): x = mix((breath(.8, r, "in", .35, .8, .2, .3, .2), 0, -7), (breath(1.7, r, "out", .5, 1, .25, .4, .3), .85, 0), dur=2.7); return mix((lp(unit(x), 1700), 0, 0), (big(r, 12).ring(unit(x)), 0, -9), dur=2.7)


@sound("mir_slam", level=-11, near=4, far=60, cat="scare", hot=12, kbps=112)
def _(r, i):  # both hands from the inside
    g = big(r); return mix((unit(boom(r, 46, .75)), 0, 0), (unit(palm_(r, 150)), 0, -3), (unit(palm_(r, 165)), .008, -4), (unit(g.hit(.9)), 0, -1), (unit(g.vary(r).hit(.2)), .003, -5), (tinkle(.9, [(0, 420), (.12, 130), (.9, 4)], r), .006, -8), (cluster(1.8, r, 610, 11, .10) * env([(0, 0), (.012, 1), (.35, .55), (1.8, 0)], 1.8), .004, -8), (cluster(1.8, r, 61, 5, -.06, .01, 700) * env([(0, 0), (.02, 1), (1.8, 0)], 1.8), 0, -5), dur=2.4)


@sound("mir_slam2", level=-13, near=4, far=60, cat="scare", hot=10, kbps=112)
def _(r, i):
    g = big(r); return mix((unit(boom(r, 41, .9)), 0, 0), (unit(palm_(r, 130)), 0, -3), (unit(g.hit(.7)), 0, -2), (unit(body("window", r).hit(.1)), .003, -4), (tinkle(1.5, [(0, 700), (.2, 260), (1.5, 6)], r), .006, -4), (scatter(.5, [(0, 300), (.5, 10)], [unit(body("pane", r).damp(.06).hit(.03)) for _ in range(8)], r, 1.2), .01, -3), (cluster(1.3, r, 640, 9, .15) * env([(0, 0), (.01, 1), (1.3, 0)], 1.3), 0, -11), dur=2.5)


@sound("mir_run", level=-20, near=2, far=30)
def _(r, i):  # one crack walks through the pane, slowly, as if somebody drew it
    P = [unit(body("pane", r).vary(r).damp(.05).hit(.03)) for _ in range(10)]; a = env([(0, .2), (.4, .7), (1.5, 1), (1.62, 0)], 1.8)
    return mix((scatter(1.7, [(0, 14), (.5, 32), (1.5, 74), (1.6, 0)], P, r, 1.1), 0, 0), (squeal(1.6, [(0, 1500), (.7, 2300), (1.6, 3400)], body("pane", r), r, .06, hump(1.6, .75), .55, .03), 0, -10), (scatter(1.7, [(0, 50), (1.6, 240), (1.7, 0)], "glass", r, 2.4), 0, -11), (unit(big(r, 30).hit(.2)), 1.56, -8), (unit(noise(1.8, r, -5, 40, 300) * a), 0, -14), dur=2.4)


@sound("mir_grab", level=-11, near=3, far=50, cat="scare", hot=10, kbps=112)
def _(r, i): return mix((unit(body("window", r).hit(.15)), 0, -1), (unit(boom(r, 52, .5)), 0, 0), (tinkle(1.2, [(0, 900), (.12, 300), (1.2, 5)], r), .003, -2), (unit(rustle(.3, hump(.3, .2), r, "jacket")), .02, -5), (unit(palm_(r, 190)), .13, -2), (unit(squelch(.3, r, .5, 200, 1500)), .15, -10), (cluster(1.5, r, 520, 11, .22) * env([(0, 0), (.01, 1), (.5, .5), (1.5, 0)], 1.5), 0, -7), (unit(breath(.5, r, "in", .95, 1, .1, .1, .4)), .02, -9), dur=2.0)


@sound("mir_burst", level=-9, near=4, far=80, cat="scare", hot=14, kbps=128)
def _(r, i):  # three square metres of old glass come into the room
    g = big(r); return mix((unit(boom(r, 36, 1.2)), 0, 0), (unit(g.hit(.5)), 0, -2), (unit(body("window", r).hit(.1)), .004, -1), (tinkle(4.6, [(0, 1100), (.25, 620), (.9, 260), (1.8, 90), (4.6, 2)], r, 1.6, 24), .004, 0), (scatter(3.2, [(0, 0), (.35, 90), (.9, 60), (3.2, 1)], [unit(body("tumbler", r).vary(r).hit(.05)) for _ in range(12)], r), .1, -5), (unit(shaped(1.2, r, [(200, 0), (1200, -4), (8000, -12)]) * env([(0, 1), (1.2, 0)], 1.2, 5)), 0, -9), (cluster(2.2, r, 660, 13, .06) * env([(0, 0), (.01, 1), (.6, .45), (2.2, 0)], 2.2), 0, -12), dur=5.0)


# ------------------------------------------------------------------ a man made of it
@sound("mir_step", 6, level=-26, near=1.6, far=24)
def _(r, i): return mix((unit(body("floorboard", r).hit(1.6)), 0, 0), (scatter(.30, [(0, 420), (.08, 260), (.30, 10)], "glass", r, 1.7), .004, -3), (unit(piece(r).hit(.05)), .02 + .08 * r.uniform(), -14), (scrape(.16, hump(.16, .3), body("pane", r), r, 2600, 7000, .8), .02, -12), dur=.6)


@sound("mir_hit", 5, level=-16, near=1.6, far=30, hot=6.5)
def _(r, i): p = plate("glass", .34, .26, .012, r, (r.uniform(.2, .4), r.uniform(.2, .4)), 13, 9000, 60); return mix((unit(boom(r, 92 + 6 * i, .10)), 0, 0), (unit(p.hit(.25)), .001, -2), (scatter(.22, [(0, 380), (.22, 20)], [unit(p.vary(r).damp(.05).hit(.03)) for _ in range(6)], r, 1.2), .003, -6), (tinkle(.5, [(0, 160), (.5, 4)], r), .02, -11), (unit(palm_(r, 180)), 0, -6), dur=.9)


@sound("mir_heal", 3, level=-30, near=1.4, far=16)
def _(r, i): x = mix((tinkle(1.0, [(0, 160), (.3, 60), (1.0, 4)], r), 0, 0), (unit(piece(r).hit(.05)), 0, -5), (wet(1.0, r, 1180 + 160 * i) * decay(1.0, 1.0), 0, -12), dur=1.1); return fade(x[::-1], .02, .012)


@sound("mir_ring", level=-33, near=1.4, far=20, loop=True, kbps=80)
def _(r, i):  # when he stands still: glass that has been touched and does not want to stop
    D = 8; a = lambda c: db(9 * wander(D, r, c, loop=True) - 6); x = sum(circ(lambda t_: t_, wet(D + .6, r, f, .003))[:N(D)] * a(.35) * g for f, g in ((311.1, 1), (329.6, .55), (466.2, .45), (622.3, .2))) if False else sum(np.sin(2 * np.pi * np.round(f * D) * np.arange(N(D)) / N(D) + 1.4 * wander(D, r, .5, loop=True)) * a(.35) * g for f, g in ((311.1, 1), (329.6, .55), (466.2, .45), (622.3, .20), (155.5, .5)))
    return loopable(mix((unit(x), 0, 0), (unit(shaped(D, r, [(900, -10), (2600, 0), (6000, -9)], loop=True) * db(9 * wander(D, r, .8, loop=True))), 0, -25)), circular=True)


@sound("mir_rain", level=-15, near=2.5, far=50, kbps=128, hot=4.5)
def _(r, i):  # he comes apart from the fingers upwards. It is not a noise, it is nearly music
    D = 7.2; S_ = [311.1, 369.9, 466.2, 554.4, 622.3, 739.9, 932.3, 1108.7, 1244.5, 1480, 1864.7]; P = [unit(Body(np.array([1, 2.76, 5.4, 8.9]) * f * r.uniform(.997, 1.003), np.array([.5, .3, .16, .08]) * r.uniform(.5, 1.2), [0, -7, -14, -22]).hit(.08)) for f in S_ for _ in range(2)]
    return mix((unit(scatter(D, [(0, 5), (.8, 16), (2.0, 60), (3.0, 100), (3.8, 40), (7.2, 1)], P, r, 1.3)), 0, 0), (tinkle(D, [(0, 6), (1.0, 60), (2.2, 420), (3.2, 700), (4.0, 260), (5.2, 40), (7.2, 1)], r, 1.7, 24), 0, -2), (unit(shaped(D, r, [(1500, -6), (5000, 0), (11000, -6)]) * env([(0, 0), (2.4, .7), (3.2, 1), (4.6, .12), (7.2, 0)], D)), 0, -15), (unit(boom(r, 44, .7)), 3.05, -9), dur=D + .8)


@sound("mir_flick", 3, level=-27, near=1.5, far=20)
def _(r, i): return mix((unit(piece(r).hit(.04)), 0, 0), (unit(piece(r).hit(.04)), .05 + .06 * r.uniform(), -6), (unit(body("floorboard", r).hit(.25)), .002, -9), (scatter(.4, [(0, 50), (.4, 3)], "glass", r), .01, -9), dur=.7)


# ------------------------------------------------------------------ Dadi
def rail(r): return bar("oak", 1.1, .045, r, r.uniform(.12, .3), 20, 4200)
@sound("da_rock", 4, level=-25, near=1.8, far=26)
def _(r, i):  # one way of a rocking chair: the joint first, then the runner over two boards
    b = rail(r); up = i % 2; c = creak(.62, [(0, 16), (.22, 52 + 12 * i), (.62, 11)] if up else [(0, 11), (.36, 44), (.62, 18)], b, r, .45, .5, .2, .3, hump(.62, .45)); return mix((unit(c), 0, 0), (unit(body("floorboard", r).hit(2.2)), .20 + .05 * r.uniform(), -9), (unit(body("floorboard", r).vary(r).hit(1.9)), .43, -13), (unit(shaped(.7, r, [(60, 0), (220, -6), (900, -20)]) * hump(.7, .5)), 0, -13), dur=.95)


@sound("da_needle", 7, level=-31, near=1.3, far=16)
def _(r, i): s = bar("steel", .30, .0035, r, r.uniform(.1, .4), 18, 14000); q = bar("steel", .30, .0035, r, r.uniform(.1, .4), 18, 14000); return mix((unit(s.hit(.05)), 0, 0), (unit(q.hit(.05)), .003, -3), (unit(q.vary(r).hit(.05)), .07 + .05 * r.uniform(), -7), (unit(rustle(.12, hump(.12, .4), r, "wool")), .02, -13), dur=.4)


@sound("da_knit", level=-24, near=1.2, far=16, loop=True, kbps=80)
def _(r, i):  # much too fast for two hands
    D = 4.0; P = [unit(bar("steel", r.uniform(.2, .34), .0035, r, r.uniform(.1, .4), 14, 14000).hit(.05)) for _ in range(12)]; return loopable(mix((unit(scatter(D, 21, P, r, .9, loop=True)), 0, 0), (unit(circ(lambda x: x, shaped(D, r, [(700, -6), (2200, 0), (7000, -12)], loop=True) * (.5 + .5 * wander(D, r, 13, loop=True)))), 0, -17)), circular=True)


@sound("da_wool", 3, level=-31, near=1.4, far=16)
def _(r, i): d = .55 + .1 * i; v = hump(d, .3); return mix((unit(tear(d, v * .8, r, "cloth")), 0, -5), (unit(rustle(d, v, r, "wool")), 0, 0), (pluck(70 + 8 * i, .5, r, .2, .3, .1), 0, -9), dur=d + .25)


@sound("da_tug", 4, level=-24, near=1, far=10)
def _(r, i):  # needle in, wool through the cloth of his own jacket
    d = .5; return mix((unit(Body([2600, 4100], [.02, .012]).hit(.08)), 0, -9), (unit(tear(d, hump(d, .35), r, "cloth")), .03, 0), (unit(rustle(d, hump(d, .4), r, "jacket")), .02, -3), (unit(pluck(118 + 11 * i, .35, r, .25, .2, .1)), .40, -7), dur=.8)


@sound("da_snip", 2, level=-22, near=1, far=14)
def _(r, i): s = [bar("steel", .12, .006, r, a, 9, 15000) for a in (.2, .35)]; return mix((scrape(.13, hump(.13, .8), s[0], r, 3400, 9000, .3), 0, -5), (unit(s[0].hit(.05)), .13, 0), (unit(s[1].hit(.05)), .132, -2), (unit(tear(.05, .8, r, "cloth")), .12, -11), dur=.55)


@sound("da_breath", 2, level=-30, near=1, far=8)
def _(r, i): return mix((breath(1.1, r, "in", .30, .8, .5, .4, .8, size=1.1), 0, -2), (breath(1.3, r, "out", .28, .7, .6, .5, .9, size=1.1), 1.3, 0), (unit(Body([410, 980, 2100], [.02, .015, .01]).hit(.4)), 1.18, -16), dur=2.8)


@sound("da_seen", level=-11, near=3, far=50, cat="scare", hot=10.5, kbps=112)
def _(r, i):  # what one hears when one looks back after all
    b = bar("steel", .30, .0035, r, .2, 10, 14000); L = [(unit(b.vary(r).hit(.04)), .012 * k, -6 - .25 * k) for k in range(26)]; return mix((unit(boom(r, 44, .9)), 0, -1), (cluster(2.4, r, 740, 14, -.10, .02, 5200) * env([(0, 0), (.008, 1), (.5, .7), (2.4, 0)], 2.4), 0, 0), (cluster(2.4, r, 92, 6, .05, .02, 900) * env([(0, 0), (.02, 1), (2.4, 0)], 2.4), 0, -3), *L, (unit(breath(.9, r, "in", 1, 1, .2, .1, .9, size=1.15)), 0, -7), (unit(tear(.4, env([(0, 1), (.4, 0)], .4), r, "cloth")), .02, -9), dur=3.0)


@sound("da_knot", level=-26, near=1, far=10)
def _(r, i): return mix((unit(rustle(.5, hump(.5, .5), r, "wool")), 0, 0), (unit(tear(.3, hump(.3, .5) * .6, r, "cloth")), .12, -8), (unit(pluck(96, .4, r, .2, .25, .1)), .46, -4), (unit(rustle(.3, hump(.3, .2), r, "wool")), .5, -8), dur=1.0)


# ------------------------------------------------------------------ the drawer, the flower, the locked door
@sound("um_slam", level=-12, near=2.5, far=40, cat="scare", hot=12)
def _(r, i): d = body("drawer", r); return mix((unit(d.hit(1.2)), 0, 0), (unit(body("door", r).hit(2)), .001, -3), (unit(boom(r, 58, .4)), 0, -1), (unit(d.vary(r).hit(.9)), .06, -7), (scatter(.4, [(0, 160), (.4, 6)], "wood", r), .004, -9), (unit(body("window", r).hit(.8)), .01, -14), (cluster(1.2, r, 560, 8, .10) * env([(0, 0), (.01, 1), (1.2, 0)], 1.2), 0, -10), dur=1.7)


@sound("um_bloom", level=-32, near=1.2, far=12)
def _(r, i): d = 2.2; return mix((unit(scatter(d, [(0, 60), (1.2, 26), (2.2, 3)], "leaf", r, 2.2)), 0, 0), (unit(rustle(d, hump(d, .4) * .5, r, "cotton")), 0, -7), (wet(d, r, 932, .002) * hump(d, .6), .2, -13), (wet(d, r, 1397, .002) * hump(d, .7), .4, -18), dur=2.8)


@sound("kh_blink", 2, level=-30, near=1, far=8)
def _(r, i): return mix((unit(lp(squelch(.16, r, .9, 500, 3600), 6000)), 0, 0), (unit(bubble(900 + 200 * i, r)), .05, -12), dur=.4)


@sound("kh_turn", level=-29, near=1.4, far=22, loop=True, kbps=80)
def _(r, i):  # a big old key that turns in the air, and nobody holds it
    D = 6.0; s = Body(np.array([1, 2.7, 5.2, 8.4]) * 640, np.array([1.6, .9, .5, .3]), [0, -6, -12, -18]); x = np.zeros(N(D))
    for t, g in ((.0, 0), (1.5, -5), (3.0, -2), (4.5, -6)):
        y = unit(s.vary(r).hit(.3)); j = (int((t + r.uniform(0, .1)) * SR) + np.arange(len(y))) % len(x); np.add.at(x, j, y * db(g))
    w = shaped(D, r, [(150, -6), (500, 0), (1800, -12)], loop=True) * (.5 + .5 * np.sin(2 * np.pi * np.arange(N(D)) / N(D) * 4)) ** 3; return loopable(inroom(mix((unit(x), 0, 0), (unit(w), 0, -9)), "hall", .5, -8)[:N(D)], circular=True)


if __name__ == "__main__":
    main("loop4")
