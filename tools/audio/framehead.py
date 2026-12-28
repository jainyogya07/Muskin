#!/usr/bin/env python
"""The Frame-head, the fight and the guests: every attack has its own warning sound.  python tools/audio/framehead.py [ids] [--sheet x.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
ME = dict(near=1, far=8)
VOW = dict(a=(820, 1250, 2750, 3700, 4600), o=(520, 900, 2600, 3500, 4500), e=(560, 1850, 2650, 3600, 4600), h=(700, 1400, 2700, 3600, 4700))
#          pitch size rough
PEOPLE = [(330, 1.0, .5), (620, 1.16, .3), (260, .96, .8), (740, 1.18, .35), (390, 1.02, .5), (480, 1.12, .9), (690, 1.15, .4), (230, .94, .95), (360, 1.0, .5), (560, 1.13, .6), (980, 1.42, .2), (860, 1.36, .25), (300, .97, .7)]


def throat(dur, f0, r, size=1.0, rough=.5, vow="a", amp=1.0, air=-14, wob=.02):
    """a voice: pulses of the vocal cords through a mouth. rough = torn (sub harmonics, noise)"""
    n = N(dur); f = ctl(f0, n) * (1 + wob * wander(dur, r, 6) + .012 * wander(dur, r, 40) + rough * .035 * wander(dur, r, 90)); ph = np.cumsum(f) / SR; p = ph % 1; src = np.where(p < .55, np.sin(np.pi * p / .55) ** 2, 0); src = np.diff(np.r_[0, src]) * 30; sub = 1 + rough * .55 * np.sin(np.pi * ph) + rough * .3 * np.sin(2 * np.pi * ph / 3 + 1); src = src * sub; src = src + noise(dur, r, -1, 500, 9000)[:n] * db(air) * 5 * (.4 + .6 * (p < .5)) * (1 + rough)
    F = VOW[vow]; y = formants(sat(unit(src), 1 + 2 * rough), [q * size * (1 + .03 * wander(dur, r, 3)) for q in F], [110, 130, 190, 260, 340], [0, -3, -6, -9, -14], -30); return unit(y * ctl(amp, n))


def crowd(dur, f, r, stagger=.12, vow="a", gain=0.0, amp=None, **k): return mix(*[(throat(dur - .2, [(t, v * a[0]) for t, v in f], r, a[1], a[2], ("a", "h", "e", "a")[i % 4] if vow == "mix" else vow, amp if amp is not None else hump(dur - .2, .3, .5), **k), r.uniform(0, stagger), -5 * r.uniform()) for i, a in enumerate(PEOPLE)], dur=dur)


def nail(dur, r, f=2600): v = hump(dur, r.uniform(.3, .6), .8) * (.6 + .4 * wander(dur, r, 9)); b = body("pane", r); return mix((squeal(dur, [(0, f * .8), (dur * .4, f), (dur, f * .7)], b, r, .05, v, .35, .03), 0, 0), (creak(dur, v * 210 + 30, b, r, .5, .3, 0, .3, v), 0, -5), (scrape(dur, v, b, r, 3200, 8000, .5), 0, -12))


@sound("fh_nails", level=-33, near=2.2, far=22, loop=True, kbps=64)
def _(r, i):
    b = body("pane", r); L = [(nail(r.uniform(.35, 1.1), r, r.uniform(1700, 3900)), r.uniform(0, 8.2), -9 * r.uniform()) for _ in range(13)] + [(b.vary(r).hit(.08), t, -12 - 10 * r.uniform()) for t in np.sort(r.uniform(0, 9, 34))]
    return loopable(fit(through(mix(*L, dur=9.6), "hand") * 2, N(9.6)))


@sound("fh_nail_one", 4, level=-30, near=1.6, far=20)
def _(r, i): return nail((.5, .8, .35, .65)[i], r, (2600, 3300, 2100, 2900)[i])


@sound("fh_breath", level=-33, near=2, far=14, loop=True, kbps=64)
def _(r, i):
    L = []
    for k in range(13):
        t = r.uniform(-2, 1); per = r.uniform(3.6, 5.6)
        while t < 11.5:
            for w, d, o in (("in", per * .4, 0), ("out", per * .5, per * .43)):
                if t + o > 0 and t + o + d < 12: L.append((breath(d, r, w, r.uniform(.2, .45), .9, .15, .3, .4, size=PEOPLE[k][1]), t + o, -8 * r.uniform()))
            t += per
    return loopable(fit(through(mix(*L, dur=12.2), "hand"), N(12.2)))


@sound("fh_inhale", level=-19, near=3, far=40, cat="scare")
def _(r, i): return fade(mix(*[(breath(1.15 - .1 * r.uniform(), r, "in", .95, 1, .1, .1, .4, peak=.85, size=a[1]), .1 * r.uniform(), -4 * r.uniform()) for a in PEOPLE], (crowd(1.2, [(0, .55), (1.1, .8)], r, .05, "h", amp=env([(0, 0), (1.1, .9)], 1.0), air=2), 0, -13), dur=1.2), .01, .012)


@sound("fh_scream", 2, level=-11, near=4, far=60, cat="scare", kbps=112)
def _(r, i):
    d = 2.6; x = crowd(d, [[(0, .8), (.12, 1.25), (.8, 1.35), (1.7, 1.15), (2.4, .7)], [(0, 1), (.1, 1.4), (1.2, 1.2), (2.4, .75)]][i], r, .05, "mix", amp=env([(0, 0), (.03, 1), (1.6, .9), (2.4, 0)], 2.4)); g = body("window", r)
    return mix((sat(x, 2.4), 0, 0), (g.ring(x), 0, -9), (through(x, "panel"), .012, -5), (scatter(1.4, env([(0, 120), (1.4, 5)], 1.4), "glass", r, 2.4), .05, -17), (noise(d, r, -6, 28, 90) * env([(0, 1), (d, 0)], d), 0, -6))


@sound("fh_step", 5, level=-20, near=2.2, far=34)
def _(r, i): return mix((body("marble", r).hit(2.6), 0, -3), (thump(r, 58 + 4 * i, .16, 12), 0, 0), (scatter(.22, env([(0, 260), (.22, 10)], .22), "glass", r, 1.8), .012, -7), (scrape(.18, hump(.18, .3), body("pane", r), r, 2600, 7000, .8), .03, -13), (rustle(.4, hump(.4, .3), r, "wool"), 0, -16), (body("tumbler", r).hit(.1), .06 + .03 * r.uniform(), -22))


@sound("fh_jerk", 4, level=-20, near=2, far=30)
def _(r, i):
    L = []
    for k in range(3): t = .043 * k + .006 * r.uniform(); L += [(body("frame", r).hit(.5), t, -3 * k), (scatter(.03, 300, "bone", r, 1.2), t, -2), (body("floorboard", r).hit(.7), t, -10)]
    return mix(*L, (rustle(.25, hump(.25), r, "wool"), 0, -10), (scatter(.1, 90, "glass", r), .1, -20))


@sound("fh_coat", 4, level=-31, near=1.5, far=14)
def _(r, i): d = .7 + .1 * i; return mix((rustle(d, hump(d, .4), r, "wool"), 0, 0), (taps(r, body("frame", r), d * .8, 6, (.08, .3)), .05, -12), (rustle(d, hump(d, .5), r, "canvas"), .03, -10))


def goo(d, r, up=1):
    v = hump(d, .6 if up > 0 else .3, .7); return mix((squelch(d, r, .9, 220, 2000), 0, 0), (creak(d, v * 60 + 9, body("frame", r), r, .5, .5, .1, .4, v), 0, -9), (rustle(d, v, r, "canvas"), 0, -5), (noise(d, r, -5, 40, 260) * v, 0, -4))


@sound("fh_enter", level=-20, near=2.5, far=34)
def _(r, i): return fade(goo(1.4, r), .01, .15)


@sound("fh_exit", level=-17, near=3, far=40)
def _(r, i): return mix((goo(.75, r, -1)[::-1].copy(), 0, 0), (rustle(.4, hump(.4, .2), r, "canvas"), .55, -2), (thump(r, 52, .2, 14), .72, 0), (scatter(.5, env([(0, 200), (.5, 5)], .5), "plaster", r), .6, -14))


@sound("fh_eyes", level=-24, near=3, far=34)
def _(r, i): return mix((smack(r, .9), 0, 0), (smack(r, .7), .07, -3), (scatter(.35, env([(0, 90), (.35, 4)], .35), "paper", r, 1.4), .02, -7), (body("pane", r).hit(.05), .1, -16), (nail(.4, r, 3600), .12, -12))


@sound("fh_flash", level=-20, near=3, far=40)
def _(r, i):
    d = .8; n = N(d); x = sum(np.sin(2 * np.pi * np.cumsum(ctl([(0, f), (d, f * 1.5)], n)) / SR + r.uniform(0, 6)) * g for f, g in ((1180, 1), (1187, .8), (2375, .5), (3560, .4), (5210, .25))); return fade(mix((x * env([(0, 0), (.7, 1), (d, 1)], d), 0, 0), (breath(d, r, "in", .8, 1, peak=.9), 0, -8)), .02, .01)


@sound("fh_lean", level=-20, near=3, far=34)
def _(r, i): d = .9; v = env([(0, .1), (.6, 1), (d, .4)], d); return mix((creak(d, v * 34 + 6, body("beam", r), r, .4, .5, .1, .4, v), 0, 0), (rustle(d, v, r, "leather"), 0, -6), (taps(r, body("frame", r), d, 13, (.1, .4)), 0, -6), *[(smack(r, .6), .15 + .6 * r.uniform(), -10) for _ in range(9)])


chainL = lambda r: [body("link", r).vary(r).hit(.06) * r.uniform(.5, 1) for _ in range(22)]
def rattle(d, dens, r, a=1.3): return scatter(d, dens, chainL(r), r, a, tail=.3)


@sound("chain_drag", level=-29, near=1.6, far=18, loop=True, kbps=64)
def _(r, i): d = 6.4; return loopable(fit(mix((rattle(d, 26 + 20 * wander(d, r, 1), r), 0, 0), (scrape(d, .35 + .2 * wander(d, r, 2), body("bolt", r), r, 900, 4200, .8), 0, -12)), N(d)))


@sound("chain_spin", level=-20, near=2.4, far=34)
def _(r, i):
    d = 1.15; n = N(d); t = np.arange(n) / SR; ph = np.cumsum(ctl([(0, 1.7), (d, 3.4)], n)) / SR; p = (.5 + .5 * np.cos(2 * np.pi * ph)) ** 4; return mix((sweep(noise(d, r, -1, 100, 9000)[:n], 260 + 1500 * p, 2.2, "lp") * (.12 + p), 0, 0), (rattle(d, 40 + 60 * p, r)[:n] * (.3 + .7 * p), 0, -8))


@sound("hook_throw", 2, level=-18, near=2.5, far=40)
def _(r, i): d = .5; v = env([(0, .2), (.08, 1), (d, .3)], d); return mix((sweep(noise(d, r, -1, 100, 12000), 400 + 3200 * v, 1.2) * v, 0, 0), (rattle(d, 150 * v + 20, r), 0, -3), (squeal(.3, [(0, 900), (.3, 1400)], body("link", r), r), 0, -22))


@sound("hook_wall", 2, level=-14, near=3, far=50)
def _(r, i): return mix((body("plaster", r).hit(1.4), 0, 0), (body("bolt", r).hit(.2), 0, -2), (thump(r, 80, .16, 9), 0, 0), (scatter(.8, env([(0, 500), (.8, 5)], .8), "plaster", r, 2), .01, -7), (rattle(.6, env([(0, 200), (.6, 10)], .6), r), .05, -9), (body("beam", r).hit(1.5), 0, -9))


@sound("hook_pull", level=-20, near=2.5, far=34)
def _(r, i): d = .7; v = hump(d, .4); return mix((rattle(d, 90 * v + 10, r), 0, 0), (creak(d, 40 * v + 12, body("beam", r), r, .4, .5, .1, .4, v), 0, -4), (squeal(d, [(0, 500), (d, 760)], body("bolt", r), r, .02, v), 0, -13))


@sound("chain_cut", 2, level=-14, near=3, far=50)
def _(r, i): return mix((body("bolt", r).hit(.08), 0, 0), (body("link", r).hit(.05), .001, -2), (body("gate", r).hit(.1), 0, -9), (scatter(.5, env([(0, 260), (.5, 4)], .5), "metal", r, 2.2), .01, -9), (rattle(.9, env([(0, 160), (.9, 3)], .9), r), .06, -5), (thump(r, 110, .08, 6), 0, -5))


@sound("glass_crack", 3, level=-16, near=2.5, far=40)
def _(r, i): p = body("pane", r); return mix((p.hit(.06), 0, 0), (scatter(.18, env([(0, 340), (.18, 20)], .18), [p.vary(r).damp(.05).hit(.03) for _ in range(8)], r, 1.2), .003, -2), (scatter(.5, env([(0, 60), (.5, 2)], .5), "glass", r), .05, -10))


@sound("glass_break", 3, level=-13, near=3, far=50)
def _(r, i): return mix((body("window", r).hit(.2), 0, 0), (thump(r, 130, .07, 5), 0, -5), (scatter(1.4, env([(0, 700), (.15, 330), (.6, 90), (1.4, 5)], 1.4), "glass", r, 1.7), .005, 0), (scatter(.9, env([(0, 10), (.3, 160), (.9, 5)], .9), [body("tumbler", r).vary(r).hit(.05) for _ in range(12)], r, 1.6), .15, -5))


@sound("frame_crack", 3, level=-15, near=2.5, far=40)
def _(r, i): return mix((body("frame", r).hit(.3), 0, 0), (body("floorboard", r).hit(.25), .002, -3), (scatter(.35, env([(0, 420), (.35, 15)], .35), "wood", r, 1.5), 0, -2), (creak(.4, 70, body("frame", r), r, .7, .3, 0, .4, hump(.4, .2)), .04, -5), (scatter(.5, env([(0, 200), (.5, 4)], .5), "plaster", r), .05, -10))


@sound("frame_shatter", level=-10, near=4, far=70, cat="scare", kbps=112)
def _(r, i):
    L = [(body("window", r).hit(.2), 0, 0), (body("door_big", r).hit(1), 0, -1), (thump(r, 44, .5, 14), 0, 2)]
    for t in (0, .09, .2, .38, .62): L += [(body("frame", r).hit(.4), t, -2 - 3 * t), (body("floorboard", r).vary(r).hit(.3), t + .01, -5), (scatter(.4, env([(0, 500), (.4, 10)], .4), "wood", r), t, -5)]
    return mix(*L, (scatter(3.4, env([(0, 900), (.3, 420), (1.2, 160), (3.4, 4)], 3.4), "glass", r, 1.8), .01, 0), (scatter(3, env([(0, 0), (.5, 60), (1.5, 26), (3, 1)], 3), [body("tumbler", r).vary(r).hit(.05) for _ in range(14)], r), .1, -5), (taps(r, body("frame", r), 1.2, 7, (.3, 1)), .7, -6))


@sound("faces_fall", level=-22, near=3, far=40, kbps=80)
def _(r, i): return mix(*[(breath(1.5 + r.uniform(0, .8), r, "out", .4, 1, .1, .2, .1, size=PEOPLE[k][1]), .5 * k + .2 * r.uniform(), -3 - 3 * r.uniform()) for k in range(10)], (scatter(6, env([(0, 220), (6, 10)], 6), "sand", r), 0, -18))


@sound("canvas_rip", 2, level=-14, near=2.5, far=40)
def _(r, i): d = (.5, .35)[i]; return mix((tear(d, env([(0, .5), (.1, 1), (d, .4)], d), r, "cloth"), 0, 0), (rustle(d, hump(d), r, "canvas"), 0, -4), (thump(r, 90, .1, 7), 0, -6))


@sound("hand_slap", 2, level=-15, near=2, far=24)
def _(r, i): return mix((smack(r, 1), 0, -5), (thump(r, 170, .05, 4), 0, 0), (noise(.05, r, -1, 700, 6000) * decay(.05, .04), 0, -3), (rustle(.25, hump(.25, .1), r, "jacket"), .01, -10))


# ------------------------------------------------------------------ axe and fists
def swish(d, r, lo, hi, w=1.3): v = hump(d, .5, 1.4); return sweep(noise(d, r, -.5, 120, 12000), lo + hi * v, w) * v


@sound("axe_swing", 4, level=-24, **ME)
def _(r, i): return mix((swish(.32, r, 200, 1500), 0, 0), (rustle(.35, hump(.35), r, "jacket"), 0, -8))


@sound("axe_heavy", 2, level=-21, **ME)
def _(r, i): return mix((swish(.5, r, 120, 1000, 1.6), 0, 0), (rustle(.5, hump(.5), r, "jacket"), 0, -8))


@sound("axe_wood", 3, level=-15, near=2, far=40)
def _(r, i): return mix((body("beam", r).hit(.6), 0, 0), (body("frame", r).hit(.3), 0, -2), (body("bolt", r).damp(.06).hit(.12), 0, -8), (scatter(.3, env([(0, 500), (.3, 10)], .3), "wood", r), .002, -4), (thump(r, 92, .09, 8), 0, -2))


@sound("axe_stone", 2, level=-16, near=2, far=40)
def _(r, i): return mix((body("stone", r).hit(.15), 0, 0), (body("bolt", r).hit(.07), 0, 0), (scatter(.25, env([(0, 200), (.25, 5)], .25), "metal", r, 2), .003, -12), (scatter(.4, env([(0, 160), (.4, 5)], .4), "gravel", r), .01, -9))


@sound("axe_flesh", 3, level=-15, near=1.6, far=26)
def _(r, i): return mix((thump(r, 78 + 6 * i, .13, 9), 0, 0), (rustle(.22, hump(.22, .08), r, "wool"), 0, -5), (body("frame", r).hit(.5), .003, -9), (smack(r, .6), .004, -10), (scatter(.2, 90, "glass", r), .02, -16))


@sound("punch_swing", 3, level=-30, **ME)
def _(r, i): return mix((swish(.2, r, 260, 1500), 0, 0), (rustle(.22, hump(.22), r, "jacket"), 0, -4))


@sound("punch_hit", 4, level=-17, near=1.5, far=24)
def _(r, i): return mix((thump(r, 105 + 8 * i, .08, 6), 0, 0), (noise(.05, r, -1.5, 400, 4500) * decay(.05, .035), 0, -4), (rustle(.18, hump(.18, .08), r, "wool"), 0, -8), (body("frame", r).hit(.9), .002, -14))


@sound("block", 3, level=-17, near=1, far=20)
def _(r, i): return mix((body("beam", r).hit(.8), 0, -1), (body("bolt", r).damp(.08).hit(.12), 0, -4), (thump(r, 120, .07, 6), 0, 0), (rattle(.2, 60, r), .01, -14))


@sound("parry", 2, level=-13, near=1.5, far=34)
def _(r, i): return mix((body("gate", r).hit(.06), 0, -4), (body("tumbler", r).hit(.05), 0, 0), (body("tray", r).damp(.5).hit(.06), .001, -1), (body("bolt", r).hit(.1), 0, -2), (scatter(.35, env([(0, 200), (.35, 5)], .35), "metal", r, 2), .003, -8), (thump(r, 70, .16, 9), 0, -3))


@sound("shove", 2, level=-20, near=1, far=18)
def _(r, i): return mix((thump(r, 88, .12, 11), .05, 0), (rustle(.35, hump(.35, .3), r, "jacket"), 0, -4), (rustle(.35, hump(.35, .3), r, "wool"), .04, -5))


@sound("body_wall", 2, level=-15, near=2, far=34)
def _(r, i): return mix((body("panel", r).hit(3), 0, 0), (thump(r, 60, .2, 14), 0, 0), (taps(r, body("frame", r), .4, 5, (.2, .7)), .05, -7), (scatter(.5, env([(0, 200), (.5, 4)], .5), "plaster", r), .03, -12))


@sound("hurt_body", 3, level=-15, **ME)
def _(r, i): return mix((thump(r, 64, .18, 13), 0, 0), (rustle(.25, hump(.25, .1), r, "jacket"), 0, -8), (noise(.08, r, -3, 200, 2500) * decay(.08, .06), 0, -6))


# ------------------------------------------------------------------ the guests
@sound("gu_step", 4, level=-26, near=1.6, far=22)
def _(r, i): return mix((body("marble", r).hit(1.8), 0, 0), (thump(r, 82, .09, 9), 0, -2), (creak(.22, 40, body("chair", r), r, .5, .5, 0, .4, hump(.22)), .02, -8))


@sound("gu_joint", 4, level=-26, near=1.5, far=20)
def _(r, i): d = .4 + .15 * i; return mix((creak(d, [(0, 12), (d, 40)], body("chair", r), r, .5, .5, .1, .4, hump(d)), 0, 0), (scatter(.06, 200, "bone", r), d * .6, -8))


@sound("gu_sit", level=-20, near=2, far=26)
def _(r, i): return mix((body("chair", r).hit(2.4), .0, 0), (thump(r, 74, .15, 12), 0, 0), (creak(.8, [(0, 60), (.8, 12)], body("chair", r), r, .5, .5, .1, .4, hump(.8, .2)), .03, -6), (breath(1.5, r, "out", .4, .7, 0, .1, .1), .35, -8))


@sound("ui_soft", level=-36, near=1, far=5, cat="ui")
def _(r, i): return mix((body("pane", r).damp(.05).hit(.4), 0, 0), (thump(r, 210, .03, 3), 0, -4))


@sound("ui_use", level=-34, near=1, far=5, cat="ui")
def _(r, i): return mix((body("latch", r).damp(.03).hit(.15), 0, 0), (thump(r, 150, .04, 4), 0, -4))


def taps(r, b, dur, n, ms): return mix(*[(b.vary(r).hit(r.uniform(*ms)), t, -9 * r.uniform()) for t in np.sort(r.uniform(0, dur, n))], dur=dur + .4)
def thump(r, f, t60, ms): n = N(t60 * 2.2); t = np.arange(n) / SR; return unit(np.sin(2 * np.pi * (f * t + f * .35 * .02 * (1 - np.exp(-t / .02)))) * np.exp(-6.9 * t / t60) * np.minimum(t / (ms / 4000), 1) + .15 * noise(n / SR, r, -4, 40, 600)[:n] * np.exp(-6.9 * t / (t60 * .5)))


if __name__ == "__main__": main("framehead")
