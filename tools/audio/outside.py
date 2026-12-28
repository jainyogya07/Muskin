#!/usr/bin/env python
"""Weather, the car, the hospital behind the wall, the garden. Run: python tools/audio/outside.py [ids] [--sheet picture.png]"""
from lib import *

ONAT = dict(near=1.5, far=30)


def tone(f, d, a=.004, z=.02): t = T(d); return fade(np.sin(2 * np.pi * f * t) + .12 * np.sin(4 * np.pi * f * t) + .05 * np.sin(6 * np.pi * f * t), a, z)


@sound("beep", level=-36, near=3, far=60)
def _(r, i): return lp(tone(988, .16), 5200)


@sound("beep_long", level=-34, near=3, far=60)
def _(r, i): return lp(tone(988, 5.2, .004, 1.6), 5200)


@sound("thunder", 3, level=-22, near=60, far=900, cat="sfx", hot=6)
def _(r, i):
    d = (6.5, 7.5, 5.5)[i]; n = N(d); roll = np.zeros(n)
    for k in range(9 + 3 * i): t0 = abs(r.normal(0, 1)) * d * .20 + (.0 if k < 3 else .12 * k); q = shaped(1.6, r, [(20, -4), (45, 0), (90, -4), (220, -14), (700, -30), (3000, -56)]) * env([(0, 0), (.02 + .05 * r.random(), 1), (.35, .4), (1.6, 0)], 1.6); roll = mix((roll, 0, 0), (unit(q), min(t0, d - 1.7), -2 - 1.2 * k), dur=d)
    crack = shaped(.7, r, [(60, -8), (250, -3), (900, 0), (3000, -7), (9000, -22)]) * env([(0, 0), (.004, 1), (.05, .3), (.09, .7), (.2, .14), (.7, 0)], .7)
    tail = shaped(d, r, [(18, -2), (40, 0), (90, -8), (250, -24), (900, -48)]) * env([(0, 0), (.3, 1), (d * .4, .45), (d, 0)], d) * db(6 * wander(d, r, 2.5))
    return mix((unit(roll), 0, 0), (unit(crack), 0, (-6, -16, -10)[i]), (unit(tail), 0, -3), dur=d)


def rainbed(P, r, hiss=-6, near="sand", dens=700, low=-8):
    a = noise(P, r, -2.4, 700, 14000, loop=True) * db(1.8 * wander(P, r, 1.2, loop=True)); b = shaped(P, r, [(60, -20), (180, -8), (500, -2), (1500, 0), (4000, -7), (12000, -22)], loop=True) * db(1.2 * wander(P, r, .6, loop=True))
    dr = [unit(drop(r, r.uniform(.1, .5))) for _ in range(14)]; return mix((unit(a), 0, hiss), (unit(b), 0, low), (scatter(P, dens, dr, r, 2.2, loop=True), 0, -4))


@sound("rain_out", level=-31, near=1, far=80, cat="amb", loop=True, kbps=96)
def _(r, i): return loopable(rainbed(12, r), circular=True)


@sound("rain_far", level=-43, near=1, far=60, cat="amb", loop=True, kbps=64)
def _(r, i): return loopable(lp(rainbed(10, r, -9, dens=300), 1300, 3), circular=True)


@sound("rain_roof", level=-27, near=1, far=20, cat="amb", loop=True, kbps=96)
def _(r, i):
    P = 10; tin = [unit(modes(np.array([310, 620, 990, 1510, 2300]) * r.uniform(.8, 1.3), np.array([.05, .04, .03, .02, .015]), [0, -4, -7, -10, -14], .09, r)) for _ in range(16)]
    a = shaped(P, r, [(60, -14), (160, -4), (420, 0), (1100, -4), (3000, -12), (9000, -28)], loop=True) * db(2 * wander(P, r, 1, loop=True)); return loopable(mix((unit(a), 0, -3), (scatter(P, 260, tin, r, 2.0, loop=True), 0, 0), (noise(P, r, -3, 900, 9000, loop=True), 0, -22)), circular=True)


@sound("wiper", 2, level=-31, near=1, far=10)
def _(r, i):
    d = .62; e = env([(0, 0), (.05, 1), (.5, .8), (.56, 0), (d, 0)], d); rub = shaped(d, r, [(120, -8), (400, 0), (1200, -5), (4000, -16)]) * e; sq = fit(squeal(d, 640 + 60 * i, Body(np.array([600, 1240, 1900]), np.array([.02, .015, .01]), [0, -6, -10]), r), N(d)) * e
    kn = lp(unit(shaped(.09, r, [(40, 0), (90, 0), (260, -10), (900, -26)]) * decay(.09, .07)), 700); return mix((unit(rub), 0, -9), (unit(sq), 0, -30), (kn, 0, -3), (kn, .52, 0))


@sound("engine", level=-30, near=1, far=20, cat="amb", loop=True, kbps=80)
def _(r, i):
    P = 6.0; f = 27.0; t = np.arange(N(P)) / SR; k = np.round(f * P) / P; x = sum(a * np.sin(2 * np.pi * k * h * t + r.uniform(0, 6)) for h, a in ((1, .5), (2, 1), (3, .35), (4, .55), (6, .25), (8, .16), (12, .07))) * (1 + .12 * wander(P, r, 8, loop=True))
    road = shaped(P, r, [(40, -3), (110, 0), (300, -7), (900, -15), (2600, -26)], loop=True); return loopable(mix((unit(lp(x, 420)), 0, 0), (unit(road), 0, -3), (unit(noise(P, r, -3, 900, 6000, loop=True)), 0, -22)), circular=True)


@sound("engine_die", level=-28, near=1, far=20)
def _(r, i):
    d = 2.6; t = T(d); f = 54 * np.clip(1 - (t / 2.0) ** 1.4, .12, 1) * (1 + .10 * np.sin(t * 34) * (t > .5)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(a * np.sin(ph * h) for h, a in ((.5, .5), (1, 1), (1.5, .4), (2, .5), (3, .2))); e = env([(0, 1), (.5, .9), (.75, .4), (.95, .9), (1.3, .35), (1.5, .6), (2.0, .0), (d, 0)], d)
    cl = unit(Body(np.array([180, 420, 950, 1900]), np.array([.12, .08, .05, .03]), [0, -3, -6, -10]).hit(1.5)); return mix((unit(lp(x * e, 500)), 0, 0), (cl, 1.98, -8), (cl, 2.12, -15), dur=d)


@sound("crank", 2, level=-28, near=1, far=20)
def _(r, i):
    d = (1.7, 1.25)[i]; t = T(d); f = 11.5 * (1 - .22 * t / d); ph = np.cumsum(f) / SR; w = .5 + .5 * np.sin(2 * np.pi * ph); n = shaped(d, r, [(60, -4), (160, 0), (500, -5), (1500, -9), (5000, -22)]); wh = sum(np.sin(2 * np.pi * np.cumsum(h * (300 + 120 * w)) / SR) / h for h in (1, 2, 3)); return fade(mix((unit(n * w ** 2), 0, 0), (unit(lp(wh * (.4 + .6 * w), 2200)), 0, -13)), .01, .06)


@sound("phone_buzz", level=-28, near=.6, far=8)
def _(r, i):
    d = 1.5; t = T(d); on = ((t % .75) < .48) * 1.0; on = nd1(on); x = np.sign(np.sin(2 * np.pi * 158 * t)) * .5 + np.sin(2 * np.pi * 158 * t); b = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((659, .5), (880, .4), (1318, .2))) * (((t * 8).astype(int) % 2) * .8 + .2); return mix((unit(lp(x * on, 1400)), 0, 0), (unit(lp(b * on, 4200)), 0, -8))


def nd1(x): k = np.ones(400) / 400; return np.convolve(x, k, "same")


@sound("call_end", level=-32, near=.6, far=8)
def _(r, i): return lp(cat(tone(420, .18), tone(420, .18), tone(420, .18), gap=.14), 3000)


@sound("static", level=-32, near=1, far=10, cat="sfx", loop=True, kbps=64)
def _(r, i): P = 4.0; return loopable(speaker(mix((noise(P, r, 0, 300, 5000, loop=True) * db(5 * wander(P, r, 6, loop=True)), 0, 0), (dust(P, 60, r, loop=True), 0, 2)), "intercom"), circular=True)


@sound("seatbelt", level=-20, near=1, far=14, cat="scare")
def _(r, i):
    d = .55; web = shaped(.34, r, [(300, -10), (1200, -2), (3000, 0), (8000, -10)]) * env([(0, 0), (.08, .6), (.28, 1), (.34, 0)], .34); b = Body(np.array([840, 1760, 2900, 4700, 6900]), np.array([.05, .04, .03, .02, .015]), [0, -1, -3, -5, -9]); return mix((unit(web), 0, -20), (unit(b.hit(.35)), .33, 0), (unit(Body(np.array([210, 460, 900]), np.array([.07, .05, .03]), [0, -3, -7]).hit(1.2)), .333, -3), (unit(b.hit(.3)), .372, -7), dur=d)


@sound("car_door", 2, level=-22, near=2, far=40)
def _(r, i):
    b = Body(np.array([62, 104, 168, 290, 520, 1100]), np.array([.22, .18, .12, .08, .05, .03]), [0, 0, -3, -7, -12, -18]); l = Body(np.array([760, 1500, 3100]), np.array([.03, .025, .02]), [0, -4, -9]); return mix((unit(b.hit(7)), .06, 0), (unit(l.hit(.5)), .0, -12), (unit(l.hit(.4)), .10, -16), (unit(noise(.25, r, -3, 200, 3000) * decay(.25, .2)), .06, -18), dur=.7) if i == 0 else mix((unit(l.hit(.6)), 0, -4), (unit(l.hit(.5)), .07, -8), (unit(noise(.5, r, -4, 150, 1500) * env([(0, 0), (.2, 1), (.5, 0)], .5)), .1, -16), dur=.8)


@sound("swing", 3, level=-31, near=2, far=40)
def _(r, i):
    d = (1.5, 1.3, 1.6)[i]; b = Body(np.array([410, 830, 1370, 2210, 3300]) * (1 + .06 * i), np.array([.09, .08, .06, .04, .03]), [0, -2, -5, -9, -13]); return fit(creak(d, 24 + 6 * i, b, r, rough=.28), N(d)) * env([(0, 0), (.25 * d, .8), (.6 * d, 1), (d, 0)], d)


@sound("drip", 3, level=-34, near=1, far=14)
def _(r, i): return mix((unit(drop(r, .5 + .15 * i)), 0, 0), dur=.35)


@sound("wind", level=-40, near=1, far=80, cat="amb", loop=True, kbps=64)
def _(r, i): P = 12; return loopable(shaped(P, r, [(60, -14), (180, -3), (420, 0), (900, -8), (2500, -24)], loop=True) * db(9 * wander(P, r, .5, loop=True)), circular=True)


if __name__ == "__main__":
    main("outside")
