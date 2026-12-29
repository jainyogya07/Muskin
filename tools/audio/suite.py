#!/usr/bin/env python
"""Master suite: two hundred keys on threads, the spoon in the jar, a face that swallows, the room that leans, a shadow that moves.  python tools/audio/suite.py [ids] [--sheet x.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *


def keyb(r): f = r.uniform(1900, 4300); return Body(np.array([1, 1.52, 2.27, 2.96, 4.08]) * f, np.array([.50, .34, .22, .14, .08]) * r.uniform(.5, 1.15), [0, -2, -5, -8, -12])
def clink(r, v=.12): b = keyb(r); return mix((unit(b.hit(v)), 0, 0), (unit(keyb(r).hit(v)), r.uniform(.0, .012), -3), (unit(b.vary(r).hit(v * .7)), r.uniform(.05, .11), -11))
def shoe(r, f): return unit(mix((unit(body(f, r).hit(r.uniform(.6, 1.2))), 0, 0), (shaped(.05, r, [(200, -4), (900, 0), (3200, -9)]) * decay(.05, .012), 0, -9), dur=.35))


@sound("su_chime", level=-25, near=1.5, far=26, n=4)
def _(r, i):
    n = int(r.integers(7, 13)); d = 1.7; L = [(clink(r, r.uniform(.08, .2)), d * r.uniform() ** 1.8 * .8, -13 * r.uniform()) for _ in range(n)]; return inroom(mix(*L, dur=d + 1.2), "hall", .8, -10)


@sound("su_spoon", level=-25, near=1.2, far=22, n=3)
def _(r, i):
    g = Body(np.array([1, 1.63, 2.62, 3.91, 5.4]) * r.uniform(1050, 1250), np.array([.34, .22, .15, .09, .06]), [0, -3, -5, -9, -13]); s = bar("steel", .15, .002, r, .2, 30, 12000); wet = squelch(.35, r, .5, 200, 1400)
    return mix((unit(g.hit(.10)), 0, 0), (unit(s.hit(.1)), .001, -8), (unit(wet), .10, -9), (unit(g.vary(r).hit(.08)), .46, -5), (unit(s.vary(r).hit(.08)), .462, -12), dur=1.4)


@sound("su_eat", level=-21, near=1.4, far=26, hot=5)
def _(r, i):  # a small wooden door shuts on something soft, and a long corridor swallows it
    dr = body("door", r); gulp = lp(unit(mix((bubble(210, r), 0, 0), (bubble(150, r), .07, -2), (bubble(260, r), .13, -7), (squelch(.4, r, .7, 130, 700), 0, -3))), 900)
    return inroom(mix((unit(squelch(.5, r, .6, 200, 1800)), 0, -8), (unit(dr.hit(1.6)), .42, -2), (unit(keyb(r).hit(.08)), .43, -16), (gulp, .72, 0), (unit(sweep(noise(1.6, r, -4, 40, 900), [(0, 700), (1.6, 90)], .8, "lp") * env([(0, 0), (.2, 1), (1.6, 0)], 1.6)), .85, -9), dur=2.8), "hall", 1.0, -8)


@sound("su_lean", level=-19, near=3, far=60, hot=5)
def _(r, i):  # the whole house gives a little to one side
    D = 4.6; b = [body("door", r), bar("oak", 3.2, .09, r, .3, 24, 3000)]; low = unit(sum(np.sin(2 * np.pi * np.cumsum(f * (1 - .16 * np.linspace(0, 1, N(D)) ** 2)) / SR) for f in (41, 41.9, 55.5, 62.3))) * hump(D, .45)
    c = mix((creak(2.6, [(0, 9), (1.2, 21), (2.6, 7)], b[1], r, .5, amp=hump(2.6, .5)), .2, 0), (creak(1.7, [(0, 14), (.8, 33), (1.7, 10)], b[0], r, .4, amp=hump(1.7, .4)), 1.7, -4), (creak(1.2, [(0, 30), (1.2, 12)], b[0].vary(r), r, .4, amp=hump(1.2, .5)), 2.9, -8), dur=D)
    k = [clink(r, .1) for _ in range(7)]; return inroom(mix((low, 0, -9), (unit(c), 0, 0), (scatter(D, 11 * hump(D, .55), k, r, 1.4), 0, -11), (unit(shaped(D, r, [(30, 0), (90, -4), (300, -18)]) * hump(D, .5)), 0, -9), dur=D), "hall", .7, -8)


@sound("su_shade", level=-26, near=1.6, far=26, n=2)
def _(r, i):  # dry cloth over plaster, and something breathing through its teeth
    d = 2.6; w = noise(d, r, -2, 300, 7000) * db(6 * wander(d, r, 9)[: N(d)]); a = sweep(w, [(0, 900), (d * .5, 2600), (d, 700)], .5, "bp") * hump(d, .45); b = unit(shaped(d, r, [(90, -9), (240, 0), (700, -10)]) * hump(d, .55)); return inroom(mix((unit(a), 0, 0), (b, .1, -6), (unit(breath(1.6, r, "in", .5, 1)), .6, -9), dur=d + .4), "hall", 1.0, -9)


@sound("su_steps", level=-22, near=3, far=60, loop=True, kbps=96)
def _(r, i):  # everybody who stayed, in his own shoes, not quite in step
    P = 6.0; x = np.zeros(N(P)); fl = ["oak", "oak", "oak"]
    def put(y, t, g):
        j = (int(t * SR) + np.arange(len(y))) % len(x); np.add.at(x, j, y * 10 ** (g / 20))
    for q in range(26):
        per = P / int(r.integers(11, 15)); ph = r.uniform(0, per); g0 = -11 * r.uniform(); f = r.uniform(.8, 1.3); st = [shoe(r, "floorboard") for _ in range(2)]
        for k in range(int(round(P / per))): put(st[k % 2], ph + k * per + r.normal(0, .012), g0 + r.normal(0, 1.5))
    k = [clink(r, .1) for _ in range(6)]; return loopable(inroom(mix((unit(x), 0, 0), (unit(scatter(P, 9, k, r, 1.4, loop=True)), 0, -15)), "hall", .5, -9)[: N(P)], circular=True)


@sound("bed_suite", level=-36, near=1, far=50, cat="amb", loop=True, kbps=80)
def _(r, i):  # a very big quiet room: fourteen small flames, old wood, and now and then one key that touches another
    P = 16; air = shaped(P, r, [(30, -6), (70, 0), (160, -7), (600, -21), (3000, -36)], loop=True) * db(3 * wander(P, r, .25, loop=True)); fire = shaped(P, r, [(120, -8), (400, 0), (1500, -10), (6000, -20)], loop=True) * db(7 * wander(P, r, 7, loop=True) - 3)
    k = [lp(clink(r, .07), 6500) for _ in range(6)]; w = [unit(creak(.7, [(0, 12), (.7, 26)], bar("oak", 2.4, .07, r, .3, 20, 2500), r, .4, amp=hump(.7, .5))) for _ in range(2)]
    return loopable(mix((unit(air), 0, 0), (unit(fire), 0, -13), (unit(scatter(P, .55, k, r, 1.6, loop=True)), 0, -12), (unit(scatter(P, .10, w, r, 1.2, loop=True)), 0, -15)), circular=True)


if __name__ == "__main__":
    main("suite")
