#!/usr/bin/env python
"""Third loop: the music box that gets every fifth note wrong, the merry-go-round that walks, the pram, hedges that move, a car roof.  python tools/audio/jhoola.py [ids] [--sheet x.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
CA = dict(near=4, far=70)
# own tune, three quarter time, D minor. Four right, the fifth is wrong (cents)
TUNE = [(74, 0), (77, 0), (81, 0), (86, 0), (85, 62), (82, 0), (81, 0), (77, 0), (76, 0), (74, -70), (79, 0), (82, 0), (86, 0), (84, 0), (81, 58), (77, 0), (76, 0), (73, 0), (76, 0), (74, -64)]
BASS = [50, 57, 58, 55, 45, 50]


def tine(m, r, cents=0, t60=1.9, soft=0.0):
    f = 440 * 2 ** ((m - 69 + cents / 100) / 12); t = T(t60 * 1.15); x = sum(g * np.sin(2 * np.pi * f * k * t + r.uniform(0, 6)) * 10 ** (-3 * t / (t60 * d)) for k, g, d in ((1, 1, 1), (2.003, .22, .7), (3.01, .10, .5), (5.42, .16, .16), (8.9, .07, .07))); return mix((x, 0, 0), (bp(noise(.02, r), 1800, 7000) * decay(.02, .012), 0, -20 - soft))


def box(r, step=.43, reps=1, wow=.010):
    L = []; n = len(TUNE); D = n * step * reps
    for q in range(n * reps):
        m, c = TUNE[q % n]; t = q * step + (r.uniform(-.012, .012) if q % 5 != 4 else .045); L.append((tine(m, r, c + r.normal(0, 4)), max(t, 0), -2.5 * r.uniform() - (2 if q % 3 else 0)))
        if q % 5 == 4: L.append((tine(m + 1, r, c - 40), t + .02, -9))                      # two teeth at once
        if q % 3 == 0: L.append((tine(BASS[(q // 3) % 6], r, 0, 2.4), max(t, 0), -7))
    x = mix(*L, dur=D + 2.4); g = mix((noise(D + 2.4, r, -1, 200, 5000), 0, -40), (dust(D + 2.4, 26, r), 0, -34)); x = mix((unit(x), 0, 0), (g, 0, 0)); k = N(D); x = np.r_[x[:k]][:k] + np.r_[x[k:], np.zeros(max(0, 2 * k - len(x)))][:k]
    return x


def horn(x, r): return tilt(speaker(unit(x), "radio", r=r), 0)


@sound("mbox", level=-25, near=5, far=75, loop=True, kbps=80)
def _(r, i):
    x = box(r, reps=1); d = len(x) / SR; h = horn(x, r); return circ(lambda z: mix((unit(z), 0, 0), (inroom(unit(z), "outside", -4), 0, -7), dur=len(z) / SR)[:len(z)], h) if False else fit(h, len(x))


@sound("mbox_stop", level=-25, near=5, far=75)
def _(r, i):
    x = box(r); x = x[:N(3.4)]; n = N(3.2); sp = np.clip(1 - (np.arange(n) / n) ** 1.5, 0, 1) ** .7; p = np.cumsum(sp); y = np.interp(p, np.arange(len(x)), x) * (sp > .02); return mix((horn(fade(y, .002, .1), r), 0, 0), (plate("iron", .3, .2, .004, r, (.2, .3), 20, 6000, 60, "free").hit(.3), 2.75, -16))


@sound("mbox_bare", level=-34, near=2, far=30)
def _(r, i): return lp(mix(*[(tine(m, r, c, 2.6, 6), q * .62, -3 * r.uniform()) for q, (m, c) in enumerate(TUNE[:5])]), 6000)


def big(r, lx=1.6, ly=1.1, h=.006, hold=9): return plate("iron", lx, ly, h, r, (r.uniform(.1, .4), r.uniform(.1, .4)), hold, 6000, 170, "free")
def clank(r): return bar("iron", r.uniform(.5, 1.6), r.uniform(.014, .03), r, r.uniform(.05, .3), 7, 9000)
def boom(r, f=38, t=.5): t_ = T(t * 2.2); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t_ / .03))) / SR) * decay(t * 2.2, t)


@sound("ca_step", 4, level=-17, near=5, far=80)
def _(r, i): return mix((boom(r, 36 + 3 * i, .55), 0, 0), (squelch(.5, r, .8, 200, 1500), .01, -9), (big(r).hit(3.0), .0, -9), (clank(r).hit(.8), .05, -12), (clank(r).hit(.6), .17 + .05 * r.uniform(), -16), (scatter(.7, env([(0, 90), (.7, 6)], .7), "links", r, 1.8) if False else scatter(.7, env([(0, 60), (.7, 5)], .7), "gravel", r, 1.8), .03, -16), (squeal(.7, [(0, 260 + 40 * i), (.35, 340), (.7, 230)], big(r, .8, .5, .004), r, .03, hump(.7, .4), .3), .16, -13))


@sound("ca_groan", 4, level=-24, near=4, far=60)
def _(r, i):
    d = (1.9, 1.4, 2.4, 1.1)[i]; b = big(r, 1.3, .7, .004, 14) + clank(r); return mix((squeal(d, [(0, 150 + 40 * i), (d * .4, 230 + 30 * i), (d, 120)], b, r, .04, hump(d, .45), .55, .2), 0, 0), (creak(d, 26 + 30 * hump(d, .5), b, r, .45), 0, -5), dur=d + .6)


@sound("ca_rise", level=-14, near=6, far=90, hot=6, kbps=112)
def _(r, i):
    d = 5.2; b = big(r, 2.2, 1.6, .008, 16) + clank(r) + clank(r); g = noise(d, r, -4, 24, 160) * env([(0, .2), (.8, 1), (2.6, .8), (d, 0)], d); L = [(unit(g), 0, 0), (squeal(3.4, [(0, 92), (.8, 170), (1.9, 260), (3.4, 110)], b, r, .05, hump(3.4, .5, 1.0), .5, .2), .5, -5), (squeal(2.2, [(0, 420), (1.0, 640), (2.2, 330)], clank(r), r, .05, hump(2.2, .5), .6, .2), 1.4, -12), (tear(2.4, .7, r, "cloth") if False else squelch(2.4, r, 1.0, 120, 1300), .3, -8), (scatter(3.6, env([(0, 20), (.6, 260), (2, 120), (3.6, 4)], 3.6), "gravel", r, 1.6), .3, -10), (rustle(2.6, hump(2.6, .3), r, "wool"), .2, -14)]
    for t in (.55, 1.05, 1.7, 2.3, 2.9, 3.35): L += [(clank(r).hit(1.0), t + r.uniform(0, .1), -9), (boom(r, 40, .3), t, -8)]
    return mix(*L, (boom(r, 32, .8), 3.7, 0), (big(r, 2.2, 1.6).hit(4), 3.7, -7), dur=6.2)


@sound("ca_heads", level=-20, near=3, far=60, cat="scare", hot=5)
def _(r, i):  # wooden necks, all at one time and none exactly
    L = [];
    for k in range(9): t = .02 + .05 * r.uniform(); b = bar("oak", r.uniform(.25, .5), .04, r, .2, 30, 5000) if False else body("floorboard", r); L += [(creak(.34, 30 + 60 * r.uniform(), b, r, .5), t, -3 - 5 * r.uniform()), (b.vary(r).hit(.7), t + .34 + .03 * r.uniform(), -2 - 5 * r.uniform())]
    return mix(*L, (boom(r, 45, .25), .4, -5), (squeal(.4, [(0, 700), (.4, 1100)], clank(r), r, .03, hump(.4, .7), .4), .02, -14))


@sound("ca_arm", 2, level=-19, near=3, far=50)
def _(r, i): d = 1.0; return mix((sweep(noise(d, r, -2, 60, 6000), [(0, 200), (.45, 2200), (d, 200)], 1.2, "lp") * hump(d, .45, 2), 0, 0), (squeal(.8, [(0, 240), (.4, 420), (.8, 200)], big(r, .8, .5), r, .04, hump(.8, .5), .5), .05, -7), (clank(r).hit(.7), .42, -9), (scatter(.8, env([(0, 10), (.4, 160), (.8, 6)], .8), "gravel", r), .1, -18), dur=1.3)


@sound("ca_slam", 2, level=-13, near=4, far=70, cat="scare", hot=6)
def _(r, i): return mix((boom(r, 34, .7), 0, 0), (big(r, 1.2, .8, .008).hit(2), 0, -5), (splash(.8, r, 1.0), .01, -6), (scatter(.8, env([(0, 300), (.8, 6)], .8), "gravel", r, 1.6), .01, -9), (clank(r).hit(.6), .08, -10))


@sound("stone_grind", 1, level=-20, near=2.5, far=30)
def _(r, i):  # one block pushes up under the other: sand between them, the weight under it
    d = 1.5; e = np.interp(T(d), [0, .08, 1.15, 1.35, d], [0, 1, .8, .1, 0]); w = .6 + .4 * wander(d, r, 9)
    return mix((noise(d, r, -4, 35, 420) * e * w, 0, 0), (scatter(d, env([(0, 40), (.1, 520), (1.1, 420), (d, 5)], d), "gravel", r, 1.1), 0, -7), (bp(noise(d, r, 0, 300, 5000), 900, 2600) * e * w ** 2, 0, -13), (boom(r, 42, .3), 1.22, -5))


@sound("hedge_move", 3, level=-22, near=3, far=40)
def _(r, i):
    d = 1.7; a = env([(0, 0), (.15, 1), (1.1, .7), (d, 0)], d); return mix((rustle(d, a * 1.0, r, "wool"), 0, -3), (shaped(d, r, [(80, -26), (400, -14), (1800, -2), (5200, 0), (11000, -12)]) * a * (.55 + .45 * wander(d, r, 22)), 0, 0), (noise(d, r, -4, 30, 180) * a, 0, -3), (creak(d, 20 + 40 * a, body("floorboard", r), r, .5), 0, -13), (squelch(d, r, .8, 150, 1200), .05, -11))


@sound("hedge_burst", level=-10, near=3, far=60, cat="scare", hot=7, kbps=112)
def _(r, i):
    d = 1.5; a = env([(0, 1), (.15, .8), (d, 0)], d, -2); br = [(body("floorboard", r).tune(r.uniform(1.2, 2.6)).damp(.12).hit(.15), r.uniform(0, .28), -4 - 8 * r.uniform()) for _ in range(14)]
    return mix((shaped(d, r, [(60, -10), (400, -4), (2500, 0), (7000, -1), (14000, -10)]) * a, 0, 0), (boom(r, 42, .5), 0, 1), (squeal(1.0, [(0, 300), (.2, 720), (1.0, 240)], big(r), r, .05, hump(1.0, .2), .5, .2), .0, -4), (big(r).hit(2), .02, -5), *br, dur=2.2)


@sound("cycle_drop", level=-19, near=2, far=40)
def _(r, i):
    fr = bar("steel", .5, .022, r, .15, 14, 9000) + bar("steel", .36, .02, r, .1, 14, 9000); bl = Body(np.array([2110, 2140, 5230, 9100]), np.array([1.7, 1.5, .8, .4]), [0, -3, -9, -15]); L = [(fr.hit(.7), 0, 0), (squelch(.3, r, .8), 0, -6), (fr.vary(r).hit(.6), .21, -5), (bl.hit(.15), .015, -5), (bl.vary(r, .002).hit(.15), .23, -11), (boom(r, 60, .16), 0, -4)]; t, g = .5, .05
    while t < 3.4: L.append((bar("steel", .06, .003, r, .1, 60, 12000).hit(.12), t, -19 - 2.5 * t)); t += g; g *= 1.045      # the free wheel runs down
    return mix(*L, (bl.hit(.3), 3.6, -19), dur=5.4)


@sound("pram_squeak", 4, level=-27, near=1.5, far=26)
def _(r, i):  # choo … choo
    d = (.42, .36, .46, .38)[i]; f = (1480, 1560, 1420, 1510)[i]; b = Body(np.array([f, f * 2.02, f * 3.1, f * 4.4]), np.array([.05, .04, .03, .02]), [0, -7, -13, -20]) + body("hinge", r); return mix((squeal(d, [(0, f * .72), (d * .35, f), (d, f * .82)], b, r, .02, hump(d, .4), .25, .07), 0, 0), (creak(d, 60, body("hinge", r), r, .3), 0, -13))


@sound("pram_roll", level=-36, near=1.5, far=18, loop=True, kbps=64)
def _(r, i): d = 4.0; return loopable(mix((noise(d, r, -3, 50, 900) * (.7 + .3 * wander(d, r, 6)), 0, 0), (scatter(d, 16, "gravel", r), 0, -17)), .3)


@sound("jhunjhuna", 3, level=-33, near=2, far=30)
def _(r, i): return through(mix(*[(scatter(.16, env([(0, 40), (.05, 420), (.16, 10)], .16), "gravel", r, 1.4), t, -3 * r.uniform()) for t in ((0, .22, .40, .62), (0, .19), (0, .24, .47))[i]], dur=1.0), "door")


@sound("tiny_grip", level=-20, near=.6, far=8, cat="scare")
def _(r, i): return mix((squelch(.28, r, .3, 250, 1600), 0, 0), (rustle(.30, hump(.3, .2), r), 0, -8), (body("latch", r).tune(.6).damp(.05).hit(.2), .02, -20), (boom(r, 70, .10), .01, -6))


@sound("roof_tear", level=-12, near=1.5, far=50, cat="scare", hot=6, kbps=112)
def _(r, i):
    d = 2.6; b = body("sheet", r) + big(r, 1.4, 1.2, .001, 10); L = [(body("sheet", r).hit(2), 0, 0), (boom(r, 45, .4), 0, 0)]
    for t in np.sort(r.uniform(.25, 2.3, 22)): L.append((body("sheet", r).vary(r).damp(.25).hit(.12), t, -5 - 8 * r.uniform()))
    return mix(*L, (squeal(2.1, [(0, 380), (.7, 900), (1.4, 1250), (2.1, 500)], b, r, .06, hump(2.1, .55, .9), .6, .2), .25, -3), (shaped(2.2, r, [(200, -12), (1500, -2), (6000, 0), (14000, -10)]) * hump(2.2, .5) * (.4 + .6 * np.abs(wander(2.2, r, 40))), .2, -5), (scatter(1.8, env([(0, 10), (.9, 90), (1.8, 8)], 1.8), "glass", r), .6, -12), dur=3.0)


@sound("windshield", level=-10, near=1.5, far=50, cat="scare", hot=7, kbps=112)
def _(r, i): return mix((boom(r, 50, .4), 0, 0), (body("window", r).hit(1.2), 0, -4), (scatter(1.8, env([(0, 900), (.2, 300), (1.8, 6)], 1.8), "glass", r, 1.5), .005, -1), (body("sheet", r).hit(1.5), .0, -4), (scatter(1.2, env([(0, 200), (1.2, 4)], 1.2), "glass", r, 2.2), .5, -9), dur=2.6)


@sound("mud_fall", 2, level=-20, near=1, far=20)
def _(r, i): return mix((boom(r, 55, .22), 0, 0), (squelch(.7, r, 1.0, 150, 1800), 0, -2), (splash(.6, r, .7), .02, -6), (rustle(.5, hump(.5, .2), r, "leather"), 0, -10))


@sound("brolly_open", level=-25, near=1, far=20)
def _(r, i): b = bar("steel", .5, .004, r, .1, 14, 12000); return mix((rustle(.35, hump(.35, .4), r, "leather"), 0, -2), (b.hit(.2), .30, -10), (bar("steel", .3, .004, r, .2, 14, 12000).hit(.2), .36, -13), (body("latch", r).hit(.2), .34, -6), (lp(noise(.12, r), 700) * decay(.12, .09), .31, 0), (creak(.6, 30, b, r, .5), .5, -16))


@sound("rain_brolly", level=-29, near=1, far=10, cat="amb", loop=True, kbps=80)
def _(r, i):
    d = 6.0; b = Body(np.array([310, 540, 870, 1400, 2300]), np.array([.035, .03, .022, .016, .01]), [0, -1, -3, -6, -10]); im = dust(d, 120, r, loop=True); return loopable(mix((b.ring(im)[:N(d)], 0, 0), (shaped(d, r, [(200, -18), (900, -8), (3000, -6), (9000, -14)], loop=True), 0, -14)), circular=False)


if __name__ == "__main__": main("jhoola")
