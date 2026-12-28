#!/usr/bin/env python
"""Muskin and the house: footsteps, breath, heart, doors, props, wood, wallpaper, intercom, room beds. Owner: agent I2.
Run: tools/slot python tools/audio/house.py [ids or patterns] [--sheet picture.png] [--check]
Levels are LUFS in the game at distance `near` (see lib.save)."""
from lib import *

ME = dict(near=1, far=8)          # sounds of the player himself


# ------------------------------------------------------------------ small parts
def thump(r, f=75.0, t60=.09, ms=9.0):
    """Weight landing."""
    return Body(np.array([1, 1.42, 1.97, 2.75]) * f * r.uniform(.94, 1.06, 4), t60 * np.array([1, .85, .7, .5]), [0, -2, -6, -11]).hit(ms)


def splat(r, dur=.03, lo=900, hi=8000, slope=-2.0):
    """Water film pressed away."""
    return unit(noise(dur, r, slope, lo, hi) * decay(dur, dur * .85, .0009) * db(3 * wander(dur, r, 260)))


def taps(r, b, dur, k, ms=(.25, .6)):
    """k small edges landing one after another on the body b."""
    return scatter(dur, k / dur, [b.vary(r).hit(r.uniform(*ms)) for _ in range(6)], r, .8)


def crinkle(dur, speed, r, stiff=.5):
    """Paper in the hand: buckling snaps, sliding hiss."""
    n = N(dur)
    v = np.clip(ctl(speed, n), 0, None)
    P = []
    for _ in range(20):
        d = r.uniform(.004, .02)
        c = np.exp(r.uniform(np.log(1100), np.log(5200))) * (.8 + .5 * stiff)
        P.append(unit(shaped(d, r, [(c * .15, -34), (c * .5, -9), (c, 0), (c * 2.2, -6), (c * 6, -26)]) * decay(d, d * .9, .0004)))
    return hp(mix((scatter(dur, 46 * v, P, r, 1.5), 0, 0), (scatter(dur, (220 + 260 * stiff) * v, "paper", r, 2.4), 0, -7),
                    (noise(dur, r, -2, 1800, 9000) * v ** 1.3 * db(4 * wander(dur, r, 30)), 0, -14)), 380, 2)


def swallow(r):
    return unit(lp(mix((smack(r, .8), 0, -8), (squelch(.1, r, .5, 170, 850), .05, 0), (smack(r, .6), .19, -11)), 2600))


def tock(r, low=False):
    """One beat of a pendulum clock: three tiny touches of the escapement inside a wooden case."""
    k = .92 if low else 1.0
    case = plate("oak", .36, .28, .009, r, (.3, .4), 55, 5000) + cavity(.32, .26, .13, .07, 14, r)
    case = case.tune(k).tone([(100, -8), (400, 0), (1500, -3), (5000, -14)])
    w = (plate("brass", .05, .05, .002, r, (.1, .3), 160, 14000, edges="free") + bar("steel", .04, .004, r, .2, 160)).tune(k)
    L = []
    for t, g in ((0, -3), (r.uniform(.004, .006), 0), (r.uniform(.011, .015), -7)):
        L += [(case.vary(r).hit(.35), t, g), (w.vary(r).hit(.07), t, g - 1)]
    return unit(mix(*L))


# ------------------------------------------------------------------ footsteps: Muskin's soaked boots
def boot(r, b, heel=1.5, toe=2.1, edge=-6, low=(74, -10), roll=-23, wet=-11, sq=-12, peel=-21, gap=(.074, .106), more=()):
    g = r.uniform(*gap)
    a, c = b.vary(r), b.vary(r).tune(r.uniform(1.02, 1.1))
    s = scrape(g + .02, hump(g + .02, .45), b, r, 1500, 2600)
    k = r.uniform(-1.2, 1.2)
    return mix((a.hit(heel), 0, 0), (taps(r, b, .011, 7), .0005, edge), (thump(r, low[0]), 0, low[1]), (splat(r, .028), .0015, wet),
               (s, .012, roll),
               (c.hit(toe), g, -3.5 + k), (taps(r, b, .024, 9, (.35, .9)), g + .001, edge - 2 + k), (thump(r, low[0] * 1.35, .06, 7), g, low[1] - 3), (splat(r, .042, 700, 7000), g + .003, wet - 1),
               (squelch(r.uniform(.09, .14), r), g * .5, sq + r.uniform(-2, 2)),
               (mix((squelch(.045, r, .4, 900, 3600), 0, 0), (splat(r, .02, 1500), .02, -5)), g + r.uniform(.15, .2), peel + r.uniform(-2, 2)), *more)


@sound("st_marble", 6, level=-29, **ME)
def _(r, i):
    return boot(r, body("marble", r) + Body([210, 330, 520], [.035, .03, .024], [0, 1, -1]))


@sound("st_carpet", 5, level=-33, **ME)
def _(r, i):
    pad = Body(np.array([88, 135, 205, 310, 460]) * r.uniform(.94, 1.06, 5), [.05, .042, .034, .026, .018], [0, 0, -4, -9, -15])
    g = r.uniform(.085, .118)
    pile = lambda d: shaped(d, r, [(120, -16), (300, -4), (900, 0), (2500, -9), (6000, -24), (14000, -44)]) * hump(d, .22, 1.7) * db(4 * wander(d, r, 90))
    return mix((pad.hit(7), 0, 0), (unit(pile(.05)), 0, -12), (thump(r, 60, .07, 12), 0, -4), (rustle(g + .1, hump(g + .1, .4), r, "wool", 60), .01, -24),
               (pad.vary(r).tune(1.15).hit(9), g, -4 + r.uniform(-1, 1)), (unit(pile(.07)), g, -13), (scatter(.1, 260, "leaf", r, 2.6), g + .12, -36),
               (lp(squelch(.13, r, .7, 260, 1500), 2600), g * .6, -14), (lp(squelch(.06, r, .4, 500, 2200), 3000), g + .16, -25))


@sound("st_wood", 6, level=-29, **ME)
def _(r, i):
    b = body("floorboard", r)
    more = ()
    if i in (1, 4):                                                       # two of the six boards speak
        more = ((creak(.24, [(0, 30), (.1, 95), (.24, 40)], b + body("beam", r).tone([(100, -9), (5000, -9)]), r, .3, .4, 0, .5, hump(.24, .4)), .09, -21),)
    return boot(r, b, 1.5, 2.0, -7, (84, -9), -23, -17, -15, -23, (.07, .1), more)


@sound("st_stone", 5, level=-29, **ME)
def _(r, i):
    g = .09
    grit = scatter(.16, env([(0, 900), (.05, 260), (.09, 700), (.16, 40)], .16, 0), "sand", r, 2.2)
    return boot(r, body("stone", r), 1.6, 2.2, -7, (66, -10), -20, -8, -14, -20, (.078, .108),
                ((grit, .002, -15), (scatter(.2, 26, "water", r, 1.6), .06, -22)))


@sound("st_gravel", 6, level=-28, **ME)
def _(r, i):
    g = r.uniform(.1, .135)
    d = g + .34
    e = env([(0, .2), (.012, 1), (.06, .35), (g, .3), (g + .015, .8), (g + .08, .2), (g + .2, .03), (d, 0)], d, 1.5)
    big = scatter(d, 1100 * e, "gravel", r, 2.0)
    small = scatter(d, 3200 * e, "sand", r, 2.0)
    grind = scrape(d, e, None, r, 700, 2300, .9)
    roll = scatter(.3, env([(0, 46), (.3, 5)], .3), "gravel", r, 1.6)
    return mix((big, 0, 0), (small, 0, -7), (eq(grind, [(100, -14), (350, 0), (1600, 0), (5000, -14)]), 0, -5), (thump(r, 78, .07, 13), 0, -5), (thump(r, 102, .05, 11), g, -9),
               (squelch(.1, r, .6), g * .6, -19), (roll, g + .12, -15))


@sound("st_grass", 5, level=-33, **ME)
def _(r, i):
    g = r.uniform(.1, .13)
    d = g + .34
    e = env([(0, 0), (.05, .55), (.075, 1), (.13, .4), (.07 + g, .75), (.17 + g, .25), (d, 0)], d, "cos")        # first the foot goes through the wet blades
    blades = scatter(d, 900 * e, "leaf", r, 2.6)
    swish = shaped(d, r, [(300, -26), (900, -8), (2600, 0), (6000, -5), (14000, -24)]) * e ** 1.4 * db(4 * wander(d, r, 38))
    return mix((blades, 0, 0), (unit(swish), 0, -10), (thump(r, 62, .07, 15), .07, -2), (thump(r, 80, .05, 13), .07 + g, -7),
               (squelch(.13, r, .8, 280, 1700), .09, -8), (squelch(.08, r, .6, 500, 2600), .12 + g, -13), (scatter(.2, 22, "water", r, 1.5), .1 + g, -21))


@sound("st_dirt", 5, level=-31, **ME)
def _(r, i):
    g = r.uniform(.095, .125)
    mud = scatter(g + .1, env([(0, 520), (.05, 160), (g, 420), (g + .1, 20)], g + .1), "dirt", r, 1.7)
    suck = squelch(.1, r, .9, 240, 1500)
    return mix((thump(r, 66, .075, 12), 0, 0), (mud, 0, -7), (squelch(.12, r, .8, 210, 1250), .012, -4), (splat(r, .05, 350, 4200, -4), .002, -10),
               (thump(r, 88, .055, 11), g, -5), (squelch(.1, r, .7, 300, 1700), g + .01, -8), (suck, g + r.uniform(.14, .19), -11), (scatter(.16, 60, "sand", r, 2), g + .03, -27))


# the unseen walker: dry empty leather shoes, slow and elegant, no weight in them
def shoe(r, marble=True, soft=0.0):
    g = r.uniform(.118, .15)
    heel = Body(np.array([690, 1130, 1720, 2480, 3560, 4900]) * r.uniform(.95, 1.05, 6), [.026, .02, .016, .012, .009, .007], [0, -1, -3, -6, -10, -15])   # stacked leather block with nails
    hollow = Body(np.array([306, 640, 930, 1540]) * r.uniform(.96, 1.04, 4), [.055, .036, .03, .02], [0, -5, -4, -10])                                # air in an empty shoe
    sole = Body(np.array([240, 410, 690, 1050, 1600, 2300]) * r.uniform(.94, 1.06, 6), [.024, .021, .018, .014, .01, .008], [-9, -5, 0, -1, -4, -8])
    m = body("marble", r)
    bend = creak(.13, [(0, 60), (.06, 150), (.13, 80)], Body([420, 880, 1500, 2600], [.012, .01, .008, .006], [0, 0, -4, -9]), r, .35, .3, 0, .4, hump(.13))
    return mix((heel.hit(.42), 0, 0 - soft), (m.hit(.4), 0, -3 - soft), (hollow.hit(1.2), .0006, -17), (taps(r, m, .005, 4, (.08, .2)), .0004, -7 - soft), (thump(r, 96, .05, 6), 0, -26),
               (scrape(g, hump(g, .7, 2), sole, r, 900, 3200, .7), .02, -33),
               (sole.hit(1.0), g, -8), (m.vary(r).hit(.9), g, -11), (hollow.vary(r).hit(2.0), g + .001, -23), (taps(r, sole, .012, 5, (.2, .6)), g + .002, -14), (bend, g + .05, -30))


@sound("shoe_marble", 6, level=-26, near=1.5, far=24)
def _(r, i):
    return shoe(r)


@sound("salt_crunch", 4, level=-27, near=1.5, far=18)
def _(r, i):
    g = r.uniform(.11, .14)
    d = g + .22
    e = env([(0, .3), (.012, 1), (.07, .22), (g, .12), (g + .02, .8), (g + .1, .14), (d, 0)], d, 1.5)
    crush_ = scatter(d, 2600 * e, "salt", r, 2.0)
    pack = scrape(d, e, Body([900, 1700, 2900, 4600], [.005, .004, .003, .002], [0, 1, 0, -4]), r, 1700, 5200, .9)             # grains rubbing under load
    return mix((crush_, 0, 0), (pack, 0, -6), (lp(shoe(r, soft=2), 2600), 0, -7), (scatter(.2, env([(0, 90), (.2, 8)], .2), "salt", r, 1.6), g + .08, -12))


@sound("salt_pour", 1, level=-33, near=1, far=9)
def _(r, i):
    d = 2.1
    e = env([(0, 0), (.12, .5), (.5, 1), (1.1, .7), (1.5, .35), (2.1, 0)], d, "cos") * (1 + .5 * wander(d, r, 7))
    fall = scatter(d, 950 * np.clip(e, 0, None), "salt", r, 2.4)
    hand = scatter(1.2, env([(0, 40), (.2, 160), (.8, 90), (1.2, 0)], 1.2), "crumb", r, 2.0)
    bounce = scatter(d, 60 * np.clip(e, 0, None), [x * decay(len(x) / SR, .02) for x in pool("salt", r)], r, 1.0)
    return mix((fall, .1, 0), (bounce, .16, -5), (hand, 0, -9), (noise(d, r, 0, 4000, 12000) * np.clip(e, 0, None) ** 1.2, .1, -22), (rustle(1.2, hump(1.2, .3), r, "cotton", 9), 0, -27))


# ------------------------------------------------------------------ Muskin's clothes and body
@sound("cloth", 4, level=-37, **ME)
def _(r, i):
    d = (.55, .8, .45, .95)[i]
    v = [hump(d, .4), hump(d, .25) + .7 * np.roll(hump(d, .5), N(.22)) * (T(d) > .22), hump(d, .3, 2.2), .6 * hump(d, .5) * (1 + .6 * wander(d, r, 6))][i]
    return mix((rustle(d, v, r, "jacket"), 0, 0), (rustle(d, v, r, "cotton", 14), .01, -5), (scatter(d, 5 * v, "metal", r, 1.2), 0, -40))


@sound("squeeze", 3, level=-31, **ME)
def _(r, i):
    d = (1.5, 1.8, 1.3)[i]
    v = sum(hump(d, p, 7) * g for p, g in (((.2, .8), (.62, 1)), ((.15, .6), (.45, 1), (.8, .7)), ((.35, 1), (.75, .6)))[i])
    wall = (plate("plaster", .9, .6, .02, r, (.2, .3), 90, 6000) + body("panel", r)).tone([(80, -12), (300, 0), (1500, -3), (6000, -14)])
    L = [(scrape(d, v, wall, r, 1600, 3600, .8), 0, 0), (rustle(d, v, r, "jacket"), 0, 1), (rustle(d, v, r, "canvas", 10), .02, -5),
         (scatter(d, 26 * v, "plaster", r, 1.8), .05, -12), (creak(d, 34 * v, body("panel", r), r, .5, .3, 0, .6, v), 0, -15)]
    for _ in range(3):                                                    # zip and buttons touch the wood
        t = r.uniform(.15, .8) * d
        L.append((body("latch", r).damp(.03).hit(.2), t, -19 - 5 * r.uniform()))
    return mix(*L)


@sound("crouch", 2, level=-36, **ME)
def _(r, i):
    d = (.62, .5)[i]
    v = hump(d, .35)
    lea = Body([310, 720, 1300, 2300], [.02, .014, .01, .007], [0, 0, -4, -10])
    L = [(rustle(d, v, r, "jacket"), 0, 0), (rustle(d, v, r, "cotton", 16), .03, -2), (creak(.34, [(0, 18), (.15, 70), (.34, 24)], lea, r, .4, .4, 0, .5, hump(.34, .5)), .12, -11), (thump(r, 85, .05, 14), .3, -13)]
    if i == 0:
        L.append((Body([900, 1900, 3100], [.008, .006, .004], [0, -3, -8]).hit(.4), .21, -13))                      # a knee clicks
    return mix(*L)


# ------------------------------------------------------------------ breath
def still(P, r, g=-52):
    """The nearly silent air around the head, so a loop is never digital zero."""
    return (noise(P, r, -4, 60, 7000, loop=True) * 4, 0, g)


@sound("br_calm", level=-39, loop=True, kbps=64, **ME)
def _(r, i):
    P, t, L = 20.0, .35, []
    while t < P - 4.3:
        a, b = r.uniform(1.45, 1.75), r.uniform(1.9, 2.3)
        L += [(breath(a, r, "in", .2, .06, wet=.12, rasp=.05), t, r.uniform(-3, -1)), (breath(b, r, "out", .16, .3, wet=.12, rasp=.04), t + a + r.uniform(.12, .28), r.uniform(-2, 0))]
        t += (P - .35) / 4 + r.uniform(-.1, .1)
    return loopable(foldloop(mix(*L, still(P, r)), N(P)), circular=True)


@sound("br_scared", level=-31, loop=True, kbps=64, **ME)
def _(r, i):
    P, t, L, k = 17.0, .3, [], 0
    while t < P - 1.7:
        k += 1
        a, b = r.uniform(.5, .68), r.uniform(.55, .85)
        if k == 6:                                                        # holds it, listens, swallows, lets go
            L += [(breath(.42, r, "in", .7, .9, shake=.3, wet=.5), t, 0), (swallow(r), t + .95, -13), (breath(1.15, r, "out", .45, .85, shake=.9, rasp=.2, wet=.4), t + 1.5, -1)]
            t += 3.0
            continue
        e = r.uniform(.42, .62)
        L += [(breath(a, r, "in", e, r.uniform(.7, 1), shake=.55, wet=.45, rasp=.12), t, r.uniform(-3, 0)),
              (breath(b, r, "out", e - .05, r.uniform(.75, 1), shake=.85, wet=.3, rasp=.18), t + a + r.uniform(.02, .09), r.uniform(-4, -1))]
        t += a + b + r.uniform(.13, .32)
    return loopable(foldloop(mix(*L, still(P, r)), N(P)), circular=True)


@sound("br_winded", 2, level=-26, **ME)
def _(r, i):
    t, L = 0.0, []
    for k in range((6, 5)[i]):
        a, b = r.uniform(.2, .26) * (1 + .05 * k), r.uniform(.24, .31) * (1 + .07 * k)
        e = .97 - .06 * k
        L += [(breath(a, r, "in", e, 1, wet=.5, rasp=.35, peak=.5, close=.5), t, -1.5 - .5 * k), (breath(b, r, "out", e, 1, wet=.3, rasp=.42, close=.8), t + a * .93, -.6 * k)]
        t += a + b + .02 * k
    return mix(*L, (rustle(t, .35 + .3 * wander(t, r, 4), r, "jacket", 9), 0, -28))


@sound("br_hold", level=-31, **ME)
def _(r, i):
    shut = Body([190, 330, 610, 1400], [.03, .024, .016, .01], [0, 0, -5, -12]).hit(4)              # throat closes
    return mix((smack(r), 0, -16), (breath(.44, r, "in", .62, .85, shake=.3, wet=0, peak=.55), .012, 0), (shut, .445, -17), (still(.5, r)[0], .3, -46), (rustle(.3, hump(.3), r, "cotton", 12), .42, -30))


@sound("br_out", 2, level=-28, **ME)
def _(r, i):
    pop = Body([170, 420, 900, 1700], [.03, .02, .014, .01], [0, 0, -3, -8]).hit(3)
    if i == 0:
        return mix((pop, 0, -14), (breath(1.65, r, "out", .5, .95, shake=.35, wet=.3, rasp=.15, close=.6, peak=.13), .004, 0))
    return mix((pop, 0, -14), (breath(.62, r, "out", .62, 1, shake=.4, wet=0, close=.6, peak=.15), .004, 0), (breath(1.2, r, "out", .36, .8, shake=.6, wet=.4, close=.4, peak=.22), .6, -4))


@sound("br_gasp", 3, level=-23, **ME)
def _(r, i):
    shut = Body([220, 390, 720, 1500], [.026, .02, .014, .01], [0, 0, -4, -9]).hit(3)
    if i == 2:
        return mix((smack(r), 0, -15), (breath(.17, r, "in", .9, 1, wet=0, peak=.45), .006, -4), (breath(.42, r, "in", 1, 1, wet=0, rasp=.2, peak=.4), .2, 0), (shut, .61, -18))
    d = (.4, .52)[i]
    return mix((smack(r), 0, -15), (breath(d, r, "in", 1, 1, shake=(0, .3)[i], wet=0, rasp=.15 + .15 * i, peak=.36), .008, 0), (shut, d - .005, -17))


@sound("heart", level=-16, near=1, far=4, cat="sfx", kbps=64, hot=5)
def _(r, i):
    def beat(f, ms, k):
        lo = Body(np.array([1, 1.55, 2.2]) * f, np.array([.17, .13, .1]) * k, [0, -1, -5]).hit(ms)
        mid = Body(np.array([3.1, 4.3, 5.9, 7.6]) * f, np.array([.07, .055, .042, .03]) * k, [0, -2, -5, -9]).hit(ms * .5)      # what a phone speaker can still play
        return mix((lo, 0, 0), (mid, .003, -1), (unit(noise(.05, r, -5, 110, 700) * hump(.05, .3)), 0, -13))
    lub = mix((beat(43, 17, 1), 0, 0), (beat(49, 14, .8), .026, -4))      # two valves, a moment apart
    dub = mix((beat(57, 11, .72), 0, 0), (beat(65, 9, .6), .021, -5))
    rush = shaped(.62, r, [(50, -20), (110, 0), (260, -3), (600, -20)]) * env([(0, 0), (.08, 1), (.28, .3), (.36, .8), (.62, 0)], .62, "cos")
    return hp(sat(mix((lub, .004, 0), (dub, .312, -4), (rush, 0, -15)), 2.3, .12), 28, 2)


@sound("ear_ring", level=-33, near=1, far=4, kbps=64)
def _(r, i):
    d = 5.6
    y = np.zeros(N(d))
    for f, g, w in ((5190, 0, 9), (6240, -4, 14), (7430, -9, 22), (4020, -13, 11)):                                     # each is a narrow band that breathes, not a tone
        ph = 2 * np.pi * np.cumsum(f * (1 - .004 * T(d) / d) + w * wander(d, r, 23)) / SR
        y += db(g + 3 * wander(d, r, 1.3) + 2 * wander(d, r, 17)) * np.sin(ph) * np.exp(-T(d) / (2.1 - .12 * g))
    hiss = noise(d, r, 0, 3500, 9500) * np.exp(-T(d) / 1.1)
    press = noise(d, r, -7, 28, 170) * np.exp(-T(d) / .55)
    return fade(mix((unit(y), 0, 0), (hiss, 0, -11), (press * 3, 0, -4)), .05, 1.3)


# ------------------------------------------------------------------ doors
def old_door(r):
    """Bedroom door moving on a dry hinge: wood panel plus iron."""
    return (body("door", r) + body("hinge", r).tone([(200, -10), (12000, -10)])).tone([(60, -20), (180, -8), (500, 0), (1900, 0), (4000, -6), (10000, -20)])


@sound("door_creak", 3, level=-25, near=1.5, far=20)
def _(r, i):
    b = old_door(r)
    if i == 0:                                                            # one long opening
        v = [(0, 7), (.3, 24), (.75, 62), (1.2, 128), (1.45, 150), (1.75, 74), (2.0, 22), (2.2, 5)]
        x = creak(2.2, v, b, r, .22, .6, .12, .26, env([(0, .5), (.4, .7), (1.3, 1), (1.9, .8), (2.2, .4)], 2.2, 0))
        x = mix((x, 0, 0), (body("door", r).vary(r).hit(.9), 1.62, -17))
    elif i == 1:                                                          # sticks, then gives
        a = creak(.75, [(0, 10), (.35, 58), (.6, 88), (.75, 30)], b, r, .3, .5, .2, .3, env([(0, .5), (.5, .9), (.75, .5)], .75, 0))
        c = creak(1.3, [(0, 40), (.15, 96), (.6, 205), (.85, 176), (1.1, 70), (1.3, 14)], b.vary(r), r, .16, .75, .1, .22, env([(0, .7), (.6, 1), (1.3, .5)], 1.3, 0))
        x = mix((a, 0, -4), (b.vary(r).hit(.4), .84, -10), (b.vary(r).hit(.35), .93, -7), (c, .98, 0))
    else:                                                                 # sings high in the middle
        v = [(0, 16), (.25, 70), (.55, 210), (1.0, 318), (1.3, 262), (1.6, 120), (1.85, 34), (2.0, 9)]
        x = creak(2.0, v, b, r, .1, .8, .08, .2, env([(0, .5), (.5, .8), (1.0, 1), (1.6, .7), (2, .5)], 2.0, 0))
        x = mix((x, 0, 0), (squeal(.8, [(0, 640), (.4, 930), (.8, 760)], body("hinge", r), r, .02, hump(.8), .5), .62, -17))
    d = len(x) / SR
    return mix((x, 0, 0), (noise(d, r, -5, 60, 700) * hump(d, .5), 0, -31))


@sound("door_shut", 2, level=-21, near=1.5, far=26)
def _(r, i):
    hard = i
    leaf = plate("oak", 2.05, .86, .04, r, (.5, .93), 30, 7000, edges="free")
    frame = Body(np.array([56, 81, 118, 163]) * r.uniform(.96, 1.04, 4), [.3, .25, .19, .14], [0, 1, 0, -2])
    la = body("latch", r)
    t = .2 - .06 * hard
    L = [(noise(t + .05, r, -5, 50, 900) * hump(t + .05, .85, 2), 0, -14 + 4 * hard), (creak(t, [(0, 30), (t, 85)], old_door(r), r, .3, .4), 0, -24),
         (la.hit(.18), t - .021, -13), (scrape(.018, 1, la, r, 3000, 6000), t - .019, -17),
         (leaf.hit(2.2 - .7 * hard), t, 0), (frame.hit(9), t, -8 + 2 * hard), (taps(r, leaf, .014, 7, (.3, .8)), t, -3), (noise(.09, r, -3, 90, 2400) * decay(.09, .07), t, -5),
         (la.vary(r).hit(.12), t + .009, -6)]
    for k in range(3 + hard):
        L.append((la.vary(r).damp(.05).hit(.2), t + .035 + .03 * k * r.uniform(.8, 1.3), -15 - 4 * k))
        L.append((leaf.vary(r).hit(2), t + .05 + .034 * k, -17 - 4 * k))
    return mix(*L)


@sound("door_main_open", level=-21, near=3, far=40)
def _(r, i):
    big, iron, bolt = body("door_big", r), body("hinge", r), body("bolt", r)
    g1 = (big + iron.tune(.55).tone([(100, -5), (9000, -5)])).tone([(40, -20), (110, -7), (400, 0), (1600, 1), (3500, -7), (9000, -24)])
    g2 = g1.vary(r).tune(1.12)
    v1 = [(0, 4), (.4, 13), (1.1, 34), (1.7, 61), (2.3, 52), (2.9, 27), (3.3, 9), (3.5, 3)]
    v2 = [(0, 3), (.7, 9), (1.4, 27), (2.0, 83), (2.4, 70), (2.8, 22), (3.2, 6)]
    a = creak(3.5, v1, g1, r, .3, .6, .2, .8, env([(0, .6), (1.7, 1), (3.5, .5)], 3.5, 0))
    c = creak(3.2, v2, g2, r, .28, .6, .1, .55, env([(0, .4), (2.0, 1), (3.2, .4)], 3.2, 0))
    air = sweep(noise(4.3, r, -3, 60, 3000), env([(0, 180), (.6, 420), (1.8, 760), (4.3, 260)], 4.3, "cos"), 1.1, "bp") * env([(0, 0), (.38, .1), (.55, 1), (1.4, .75), (2.4, .85), (4.3, 0)], 4.3, "cos") * db(4 * wander(4.3, r, 3))
    whistle = sweep(noise(3, r, 0), 455 + 60 * wander(3, r, 1.6), 22, "bp") * hump(3, .4, 1.3)
    seal = noise(.7, r, -7, 24, 120) * hump(.7, .22, 1.6)
    L = [(bolt.hit(.35), 0, -7), (big.hit(3), .002, -10), (scrape(.16, hump(.16), bolt, r, 1300, 3600), .012, -17), (bolt.vary(r).hit(.25), .17, -4), (big.vary(r).hit(2.4), .173, -8),
         (seal * 3, .3, -3), (thump(r, 47, .25, 16), .33, -5), (a, .42, 0), (c, .6, -5), (unit(air), 0, -9), (unit(whistle), .9, -26), (taps(r, iron, 2.6, 7, (.2, .5)), .7, -21)]
    for t in (1.25, 2.05, 2.62):                                          # old oak gives
        L.append((big.vary(r).hit(r.uniform(.5, 1.1)), t + r.uniform(-.1, .1), -9 - 3 * r.uniform()))
    L += [(thump(r, 52, .3, 15), 3.88, -8), (big.vary(r).hit(5), 3.88, -11), (creak(.35, [(0, 14), (.35, 3)], g1, r, .4, .4, 0, .8), 3.96, -14)]
    return mix(*L, dur=4.4)


@sound("door_main_shut", level=-15, near=3, far=60, hot=6)
def _(r, i):
    big = plate("oak", 2.7, .95, .065, r, (.5, .92), 16, 7000, 220, "free")
    bolt, iron = body("bolt", r), body("hinge", r)
    house = Body(np.array([31, 43, 58, 79, 104]) * r.uniform(.97, 1.03, 5), [.7, .55, .42, .3, .22], [-2, 0, 0, -3, -6])
    t = .42
    rush = sweep(noise(t + .1, r, -3, 50, 3000), env([(0, 160), (t, 900)], t + .1), .9, "bp") * env([(0, 0), (t - .02, 1), (t + .1, 0)], t + .1, -2)
    L = [(unit(rush), 0, -9), (creak(t, [(0, 20), (t, 66)], big + iron, r, .3, .5), 0, -20)]
    for dt, g in ((0, 0), (.052, -2.5)):                                  # two leaves, one after the other
        L += [(big.vary(r).hit(1.7), t + dt, g), (house.vary(r).hit(13), t + dt, g - 4), (taps(r, big, .02, 9, (.3, 1.0)), t + dt, g - 3), (noise(.16, r, -3, 60, 2600) * decay(.16, .12), t + dt, g - 1),
              (bolt.vary(r).hit(.3), t + dt + .006, g - 6), (iron.vary(r).hit(.2), t + dt + .013, g - 9)]
    for k in range(6):
        L.append(((bolt if k % 2 else iron).vary(r).hit(.25), t + .1 + .055 * k * r.uniform(.8, 1.25), -13 - 3.4 * k))
    L += [(bolt.vary(r).hit(.22), t + .47, -10), (big.vary(r).hit(2.2), t + .473, -13), (scatter(1.0, env([(0, 60), (1, 3)], 1), "plaster", r, 2), t + .15, -28)]
    return mix(*L)


@sound("door_lock", 2, level=-24, near=1.5, far=22)
def _(r, i):
    leaf, la = plate("oak", 2.05, .86, .04, r, (.45, .95), 45, 6000, edges="free"), body("latch", r)
    bolt = body("bolt", r).damp(.09)
    t, L = .13, [(creak(.11, [(0, 70), (.11, 140)], la, r, .3, .4), 0, -19), (la.hit(.15), .105, -9)]
    for k in range((4, 6)[i]):                                            # pull, push, pull: the bolt knocks in its plate
        g = -abs(r.normal(0, 1.6)) - (2.5 if k % 2 else 0) - .6 * k
        L += [(bolt.vary(r).hit(.22), t, g - 1), (la.vary(r).hit(.12), t + .002, g - 5), (leaf.vary(r).hit(3.2), t + .003, g - 1), (thump(r, 92, .07, 6), t + .003, g - 5), (la.vary(r).damp(.03).hit(.2), t + r.uniform(.018, .035), g - 13)]
        t += r.uniform(.075, .1) if i else r.uniform(.1, .145)
    return mix(*L, (la.vary(r).hit(.14), t + .06, -11))


@sound("handle", 2, level=-31, near=1, far=12)
def _(r, i):
    la, wood = body("latch", r), body("door", r).damp(.08)
    d = (.24, .16)[i]
    sp = Body([1450, 2350, 3900, 5600], [.05, .04, .025, .015], [0, -2, -6, -12])
    return mix((la.hit(.3), 0, -13), (creak(d, [(0, 60), (d * .6, 170), (d, 90)], la + sp.tone([(1000, -9), (3000, -9), (6000, -18)]), r, .3, .5, 0, .22, hump(d, .5, .8)), .01, -15),
               (la.vary(r).hit(.14), d, 0), (wood.hit(1.1), d + .001, -7), (sp.hit(.1), d + .002, -15),
               (la.vary(r).tune(.94).hit(.16), d + (.24, .15)[i], -3), (wood.vary(r).hit(1.3), d + (.241, .151)[i], -8), (la.vary(r).damp(.02).hit(.2), d + (.262, .171)[i], -13))


def slide(d, v, b, r):
    """Heavy wood on a wooden runner: grinding, rumble, judder."""
    return mix((scrape(d, v, b, r, 1700, 3400, .8), 0, 0), (creak(d, 30 * np.asarray(v) + 4, b, r, .45, .4, 0, .6, v), 0, -4), (noise(d, r, -5, 45, 260) * v * db(4 * wander(d, r, 9)), 0, -7))


@sound("panel_open", level=-25, near=1.5, far=20)
def _(r, i):
    p = plate("oak", 2.0, .8, .03, r, (.5, .1), 40, 6000, edges="free")
    p = (p + cavity(.74, 1.9, .5, .16, 14, r).tone([(50, -8), (3000, -8)])).tone([(50, -8), (150, 0), (900, 0), (3000, -9), (9000, -24)])
    sink, d = scrape(.42, hump(.42, .45), p, r, 1100, 1700, .7), 1.85
    v = env([(0, 0), (.16, .8), (.7, 1), (1.3, .75), (1.7, .55), (d, 0)], d, "cos")
    dust_ = scatter(2.9, env([(0, 0), (.4, 170), (.9, 70), (2.2, 55), (2.9, 4)], 2.9, 0), "plaster", r, 2.4)
    sand = noise(2.9, r, -1, 2200, 9500) * env([(0, 0), (.42, 1), (.8, .3), (2.3, .3), (2.9, 0)], 2.9, "cos")
    return mix((body("latch", r).damp(.04).hit(.2), 0, -12), (p.hit(1.4), .004, -9), (sink, .03, -4), (p.vary(r).hit(2.6), .46, 0), (thump(r, 63, .16, 12), .46, -6), (unit(sand), 0, -29),
               (slide(d, v, p, r), .66, -3), (p.vary(r).hit(2), 2.5, -3), (thump(r, 71, .12, 10), 2.5, -10), (dust_, 0, -17))


@sound("panel_shut", level=-26, near=1.5, far=20)
def _(r, i):
    p = plate("oak", 2.0, .8, .03, r, (.5, .1), 40, 6000, edges="free").tone([(50, -8), (150, 0), (900, 0), (3000, -9), (9000, -24)])
    d = 1.15
    v = env([(0, 0), (.12, .9), (.7, 1), (1.0, .8), (d, 0)], d, "cos")
    return mix((p.hit(2), 0, -11), (slide(d, v, p, r), .02, -3), (p.vary(r).hit(2.1), 1.15, -1), (thump(r, 68, .13, 10), 1.15, -8), (scrape(.3, hump(.3), p, r, 1100, 1700, .7), 1.27, -8),
               (p.vary(r).hit(2.2), 1.58, -3), (body("latch", r).damp(.05).hit(.15), 1.587, -9), (scatter(1.0, env([(0, 70), (1, 3)], 1), "plaster", r, 2.4), 1.1, -23))


@sound("gate_iron", 2, level=-24, near=2, far=34)
def _(r, i):
    ga, hi = body("gate", r), body("hinge", r)
    b = (ga.tone([(80, -9), (12000, -9)]) + hi).tone([(60, -18), (250, -4), (700, 0), (3500, 0), (9000, -12)])
    d = (2.3, 1.7)[i]
    f = [[(0, 330), (.4, 470), (1.1, 655), (1.6, 560), (2.3, 390)], [(0, 520), (.5, 720), (1.1, 600), (1.7, 690)]][i]
    L = [(squeal(d, f, b, r, .035, env([(0, .2), (.3, .9), (d * .6, 1), (d, .1)], d, "cos"), .45, .13), .05, -4),
         (creak(d, [(0, 14), (d * .5, 74), (d, 20)], b.vary(r), r, .35, .5, .2, .4, hump(d, .5, .7)), 0, -1), (scrape(d, hump(d, .5, .8), hi, r, 1500, 4500, .9), 0, -15)]
    if i == 1:                                                            # falls shut
        for k, (t, g) in enumerate(((0, 0), (.085, -7), (.14, -11), (.18, -15))):
            L += [(ga.vary(r).hit(.18), d + .08 + t, g + 2), (body("bolt", r).hit(.15), d + .083 + t, g - 2), (thump(r, 96, .1, 5), d + .08 + t, g - 8)]
    else:
        L += [(ga.vary(r).hit(.5), .0, -13), (ga.vary(r).hit(.7), d + .02, -12), (taps(r, ga, .3, 4, (.2, .5)), d + .04, -19)]
    return mix(*L)


# ------------------------------------------------------------------ furniture and small things
@sound("drawer", 2, level=-28, near=1, far=14)
def _(r, i):
    b, L = body("drawer", r), []
    d = (.55, .38)[i]
    v = hump(d, (.4, .3)[i], .9)
    L += [(b.hit(1.2), 0, -7 - 3 * i), (scrape(d, v, b, r, 1700, 3000, .6), .01, 0), (creak(d, 46 * v + 6, b, r, .4, .4, 0, .5, v), .01, -8), (noise(d, r, -4, 60, 400) * v, 0, -12)]
    things = [body("key", r).damp(.06), bar("pine", .17, .008, r, .1, 60), Body([420, 900, 1700], [.02, .014, .01], [0, -3, -8])]                       # a key, a pencil, a box shift inside
    for k in range(6):
        L.append((things[k % 3].vary(r).hit(r.uniform(.2, .8)), r.uniform(.25, 1) * d + .02, -15 - 7 * r.uniform()))
    L += [(b.vary(r).hit(1.5), d + .01, -3 + 3 * i), (thump(r, 104, .07, 6), d + .01, -9 + 5 * i)]
    return mix(*L, *(((things[1].hit(.4), d + .05, -17), (b.vary(r).hit(1.1), d + .045, -12)) if i else ()))


@sound("chair_drag", 2, level=-26, near=1.5, far=24)
def _(r, i):
    b = (body("chair", r) + body("marble", r).tone([(100, -9), (9000, -9)])).tone([(80, -8), (250, 0), (2500, 0), (8000, -13)])
    def drag(d, lo, hi_, f):
        v = hump(d, .45, .7)
        return mix((creak(d, lo + (hi_ - lo) * v, b, r, .22, .6, .15, .38, .4 + .6 * v), 0, 0), (squeal(d, f, b, r, .03, v, .6, .2), 0, -11), (scrape(d, v, b, r, 1500, 3400, .8), 0, -7), (noise(d, r, -5, 45, 300) * v, 0, -7))
    if i == 0:
        return mix((b.hit(1.2), 0, -10), (drag(.95, 26, 74, [(0, 410), (.95, 505)]), .01, 0), (b.vary(r).hit(1.6), .98, -7), (thump(r, 90, .08, 7), .98, -10))
    return mix((drag(.38, 34, 82, [(0, 450), (.38, 540)]), 0, -2), (drag(.52, 30, 66, [(0, 390), (.52, 470)]), .47, 0), (b.vary(r).hit(1.3), 1.0, -8), (b.vary(r).hit(1.5), 1.07, -11))


@sound("paper", 3, level=-34, near=1, far=8)
def _(r, i):
    if i == 0:
        d = .7
        return mix((crinkle(d, hump(d, .35), r), 0, 0), (Body([260, 420, 700], [.03, .02, .015]).hit(3), .05, -18))
    if i == 1:                                                            # two folds open
        v = lambda d, p: hump(d, p, 2.4)
        return mix((crinkle(.45, v(.45, .3), r, .7), 0, -2), (crinkle(.5, v(.5, .25), r, .7), .4, 0), (unit(noise(.05, r, -2, 500, 5000) * decay(.05, .03)), .52, -8))
    d = .55
    return mix((crinkle(d, hump(d, .5), r, .4), 0, 0), (rustle(d, hump(d, .6), r, "silk", 12), 0, -11), (unit(noise(.06, r, -4, 200, 3000) * decay(.06, .04)), .4, -9))


@sound("card_flip", level=-30, near=1, far=10)
def _(r, i):
    tr = body("tray", r).damp(.35)
    card = Body([780, 1500, 2600, 4100], [.012, .009, .006, .004], [0, 0, -3, -8])
    return mix((tr.hit(.4), 0, -17), (card.hit(.3), 0, -15), (unit(noise(.13, r, -4, 160, 2200) * hump(.13, .6, 2)), .04, -17), (card.hit(.35), .175, -2), (unit(noise(.02, r, -1, 1200, 9000) * decay(.02, .012)), .175, -4),
               (tr.vary(r).hit(.7), .176, -8), (card.vary(r).hit(.4), .215, -11), (tr.vary(r).hit(.5), .216, -18), (card.vary(r).hit(.5), .243, -17))


@sound("notes_money", level=-32, near=1, far=9)
def _(r, i):
    tr = body("tray", r).damp(.22).tone([(100, 0), (900, 0), (3000, -8), (12000, -20)])
    d = .85
    v = hump(d, .28, 2) + .7 * np.roll(hump(d, .3, 3), N(.3)) * (T(d) > .3)
    return mix((crinkle(d, v, r, .25), 0, -1), (rustle(d, v, r, "cotton", 24), 0, -7), (tr.hit(4), .5, -12), (tr.vary(r).hit(2.6), .57, -16), (tr.vary(r).hit(1.2), .71, -20),
               (unit(noise(.16, r, -1, 2500, 10000) * hump(.16, .4)), .55, -21))


@sound("plate", 2, level=-29, near=1, far=16)
def _(r, i):
    tr, wood = body("tray", r), body("floorboard", r).tune(1.3)
    if i == 0:                                                            # touched and pushed a little
        return mix((tr.hit(.22), 0, 0), (wood.hit(1), .001, -12), (scrape(.22, hump(.22), tr.damp(.4), r, 900, 4200, .8), .03, -17), (tr.vary(r).hit(.35), .24, -8), (wood.vary(r).hit(1), .241, -13))
    t, L, dt = 0.0, [], .105
    for k in range(13):                                                   # put down crooked: the rim chatters until it lies still
        L += [(tr.vary(r).damp(.5 - .03 * k).hit(.18 + .02 * k), t, -1.5 * k - 2 * r.uniform()), (wood.vary(r).hit(.8), t, -14 - 1.3 * k)]
        t += dt * r.uniform(.92, 1.08)
        dt *= .83
    return mix(*L)


@sound("key_pick", level=-30, near=1, far=10)
def _(r, i):
    k = body("key", r)
    L = [(scrape(.2, hump(.2), k.damp(.05), r, 700, 9000, .9), .02, -19), (thump(r, 170, .03, 5), 0, -15)]
    for t, g in ((0, -4), (.035, -9), (.09, -6), (.135, 0), (.16, -8), (.21, -5), (.27, -10), (.315, -7), (.39, -14)):
        L.append((k.vary(r, .02, 6).damp(.2 if t < .3 else .05).hit(r.uniform(.05, .13)), t + r.uniform(-.008, .008) if t else 0, g + r.uniform(-2, 1)))
    return mix(*L, (rustle(.3, hump(.3), r, "cotton", 12), .28, -24))


@sound("bag", 2, level=-31, near=1, far=10)
def _(r, i):
    if i == 0:                                                            # zip, then the flap
        d = .55
        f = [(0, 90), (.12, 260), (.4, 420), (d, 150)]
        z = Body([1250, 2100, 3300, 4700, 6900], [.009, .007, .005, .004, .003], [-3, 0, 0, -3, -8]) + Body([240, 430, 760], [.02, .016, .012], [-15, -13, -12])
        zip_ = creak(d, f, z, r, .12, .3, .25, .09, env([(0, .5), (.4, 1), (d, .6)], d, 0), -20)
        return mix((body("latch", r).damp(.02).hit(.15), 0, -13), (zip_, .02, 0), (body("latch", r).damp(.02).hit(.15), d + .03, -9), (rustle(.7, hump(.7, .4), r, "canvas"), .42, -3), (rustle(1.1, .4, r, "jacket", 8), 0, -17))
    d = 1.15
    v = np.clip(hump(d, .4, .8) * (1 + .8 * wander(d, r, 7)), 0, None)
    L = [(rustle(d, v, r, "canvas"), 0, 0), (rustle(d, v, r, "jacket", 16), .02, -7), (crinkle(d, .5 * v, r), .1, -15)]
    for k in range(5):
        L.append((Body([190, 330, 610, 1100], [.03, .024, .016, .01], [0, 0, -4, -9]).vary(r).hit(r.uniform(2, 5)), r.uniform(.1, .95), -12 - 5 * r.uniform()))
    return mix(*L, (body("key", r).damp(.04).hit(.12), .62, -21))


@sound("biscuit_bite", level=-28, **ME)
def _(r, i):
    jaw = Body([140, 230, 380, 620], [.03, .025, .018, .012], [0, 1, -2, -7])
    def crunch(d, k, shut):
        x = mix((scatter(d, env([(0, k), (d * .4, k * .5), (d, 10)], d), "crumb", r, 1.5), 0, 0), (scatter(d, env([(0, 90), (d, 10)], d), [jaw.vary(r).hit(r.uniform(1, 3)) for _ in range(5)], r, 1.2), 0, -10))
        return lp(x, 2700, 2) if shut else x
    snap = Body([950, 1700, 2900, 4600, 6800], [.009, .007, .005, .004, .003], [0, 1, 0, -3, -7])
    return mix((smack(r), 0, -20), (snap.hit(.12), .05, 0), (jaw.hit(1.4), .05, -10), (crunch(.11, 900, False), .05, -1), (snap.vary(r).hit(.15), .078, -6),
               (crunch(.13, 420, True), .39, -2), (crunch(.12, 300, True), .72, -5), (smack(r), .83, -17))


@sound("spit", level=-30, **ME)
def _(r, i):
    puff = shaped(.17, r, [(60, -6), (160, 0), (500, -5), (1400, -4), (3500, -2), (7000, -8), (14000, -26)]) * decay(.17, .15, .004) * db(4 * wander(.17, r, 60))
    lips = Body([210, 520, 1150, 2400], [.02, .014, .01, .007], [0, 0, -3, -8]).hit(1.6)
    wet = [(drop(r, .25 + .3 * r.uniform(), "stone"), .1 + .05 * k + r.uniform(0, .03), -17 - 3 * r.uniform()) for k in range(4)]
    return mix((smack(r), 0, -12), (squelch(.06, r, .4, 700, 2600), .02, -15), (lips, .095, -4), (unit(puff), .096, 0), (scatter(.09, 170, "water", r, 1.4), .1, -14), *[(a, b + .12, c) for a, b, c in wet])


@sound("lamp_click", level=-34, near=1, far=12)
def _(r, i):
    bak = plate("plastic", .045, .03, .005, r, (.2, .3), 150, 12000, edges="free") + bar("brass", .03, .004, r, .2, 140)
    foot = plate("oak", .4, .38, .02, r, (.4, .5), 70, 4000)
    return mix((bak.hit(.16), 0, -7), (foot.hit(1), 0, -13), (bak.vary(r).tune(1.1).hit(.08), .041, 0), (foot.vary(r).hit(.8), .0415, -9), (Body([1180, 2710, 4320], [.07, .05, .03], [0, -3, -8]).hit(.1), .042, -17),
               (bak.vary(r).damp(.01).hit(.12), .052, -9), (body("tumbler", r).tune(.8).damp(.12).hit(.2), .043, -25))


@sound("torch_click", 2, level=-34, **ME)
def _(r, i):
    tube = plate("steel", .15, .1, .0014, r, (.1, .3), 110, 13000, edges="free").tune((1, .93)[i])
    rub = Body([260, 520, 980], [.014, .01, .007], [0, -2, -7])
    return mix((rub.hit(2.5), 0, -9), (tube.hit(.1), .024 - .006 * i, 0), (rub.vary(r).hit(1), .0245 - .006 * i, -12), (tube.vary(r).damp(.02).hit(.08), .031 - .006 * i, -7), (tube.vary(r).hit(.14), (.115, .085)[i], -10), (rub.vary(r).hit(1.6), (.116, .086)[i], -12))


@sound("watch_alarm", level=-33, near=1, far=10, loop=True, kbps=80)
def _(r, i):
    P, n = 6.0, N(6.0)
    e = np.zeros(n)
    for s in range(6):
        for b in (0, .125):
            a, k = N(s + .2 + b), N(.0625)
            e[a:a + k] = 1
    ring = sg.lfilter([1 - np.exp(-1 / (.0011 * SR))], [1, -np.exp(-1 / (.0011 * SR))], e)       # the little disc needs a moment to start and stop
    t = np.arange(n) / SR
    f = 4096 + 3 * np.sin(2 * np.pi * t / P)
    ph = 2 * np.pi * np.cumsum(f) / SR
    pie = ring * (np.sin(ph) + .16 * np.sin(2 * ph + 1) + .3 * np.sin(3 * ph + 2)) * db(1.2 * wander(P, r, 2, loop=True))
    case = scatter(P, 0, "metal", r) if False else circ(lambda x: reson(x, [610, 1240, 2050, 2900], [.012, .01, .008, .006], [0, 2, 0, -2]), np.diff(np.append(e, 0)) + ring * noise(P, r, 0, 500, 3500, loop=True) * .35)   # case and strap buzz along
    cl = .5 + .5 * wander(P, r, .5, loop=True)
    x = circ(lambda y: through(y, "blanket"), pie) + unit(case) * db(-15)
    x = circ(lambda y, c: sweep(y, 2600 + 2600 * c, .6), x, cl)
    y = foldloop(inroom(np.concatenate([x, np.zeros(N(.5))]), "bedroom", -7), n)
    bed = foldloop(rustle(P - 1, .25 + .5 * np.clip(wander(P - 1, r, 1.2), 0, 1), r, "blanket", 7), n)
    return loopable(mix((unit(y) * db(1.0 * wander(P, r, 9, loop=True)), 0, 0), (bed, 0, -15), (noise(P, r, -5, 60, 4000, loop=True), 0, -26)), circular=True)


@sound("clock_tick", 2, level=-36, near=1.5, far=12)
def _(r, i):
    return tock(rng("clock"), bool(i))


@sound("candle_out", 3, level=-40, near=1, far=9)
def _(r, i):
    d = (.75, .6, .9)[i]
    fl = 15 + 7 * wander(d, r, 5)
    e = env([(0, .2), (.06, 1), (.16, .55), (.26, .12), (d, 0)], d, 1.5)
    flame = shaped(d, r, [(35, -6), (80, 0), (220, -4), (600, -14), (2000, -30), (8000, -52)]) * e * (.55 + .45 * np.sin(2 * np.pi * np.cumsum(fl) / SR))
    puff = shaped(d, r, [(200, -18), (700, -5), (1800, 0), (5000, -5), (12000, -20)]) * env([(0, 0), (.05, .8), (.09, 1), (.2, .1), (d, 0)], d, 2)
    wick = noise(d, r, 0, 3500, 11000) * env([(0, 0), (.15, 1), (.3, .45), (d, 0)], d, "cos") * db(4 * wander(d, r, 40))
    return mix((unit(flame), 0, 0), (unit(puff), 0, -9), (unit(wick), .02, -23), (scatter(d * .7, env([(0, 4), (.15, 34), (d * .7, 5)], d * .7), "ember", r, 1.6), .03, -13))


@sound("candle_bed", level=-46, near=.6, far=6, loop=True, kbps=64)
def _(r, i):
    P = 8.0
    flame = shaped(P, r, [(30, -4), (70, 0), (200, -5), (600, -15), (2000, -29), (8000, -46)], loop=True) * db(5 * wander(P, r, 4, loop=True)) * (1 + .5 * wander(P, r, 13, loop=True))
    return loopable(mix((flame, 0, 0), (noise(P, r, -1, 1500, 9000, loop=True) * db(4 * wander(P, r, 6, loop=True)), 0, -31), (scatter(P, 1.6 + 1.4 * wander(P, r, .6, loop=True), "ember", r, 1.4, loop=True), 0, -13)), circular=True)


# ------------------------------------------------------------------ the house itself
@sound("wood_creak", 5, level=-35, near=4, far=45)
def _(r, i):
    b = (body("beam", r) + body("panel", r).tone([(100, -3), (7000, -3)])).damp(.13).vary(r, .01, 2).tone([(50, -20), (130, -8), (350, 0), (1300, 1), (3000, -5), (7000, -22)])
    if i == 0:
        x = creak(1.9, [(0, 2), (.4, 7), (1.0, 19), (1.5, 9), (1.9, 2)], b, r, .5, .4, 0, 1.0, env([(0, .5), (1, 1), (1.9, .3)], 1.9, 0))
    elif i == 1:                                                          # tock ... tock-crrk
        x = mix((b.hit(1.6), 0, -3), (b.vary(r).hit(1.3), .62, -6), (creak(.6, [(0, 12), (.3, 46), (.6, 8)], b, r, .4, .4, 0, .9, hump(.6, .4)), .74, 0))
    elif i == 2:
        x = creak(2.4, [(0, 5), (.6, 24), (1.1, 38), (1.4, 12), (1.8, 30), (2.4, 3)], b, r, .35, .6, .2, .8, env([(0, .3), (.9, 1), (1.4, .4), (1.8, .8), (2.4, .2)], 2.4, 0))
    elif i == 3:                                                          # one deep crack and what it wakes
        x = mix((b.hit(2.2), 0, 0), (thump(r, 71, .2, 9), 0, -2), (b.vary(r).hit(1.1), .09, -8), (creak(.9, [(0, 9), (.9, 2)], b, r, .5, .3, 0, 1.1), .16, -11))
    else:
        x = creak(1.4, [(0, 30), (.35, 62), (.8, 41), (1.4, 6)], b, r, .25, .7, .1, .7, env([(0, .2), (.4, 1), (1.4, .2)], 1.4, 0))
    x = far(unit(x), 22)
    return inroom(x, "hall", wet=-9, dry=-2)


@sound("floor_creak", 4, level=-28, near=1, far=20)
def _(r, i):
    b = (body("floorboard", r) + body("beam", r).tone([(100, -8), (5000, -8)])).tone([(60, -30), (150, -17), (350, -3), (700, 0), (1800, 0), (5000, -11), (9000, -24)])
    v, d = [([(0, 22), (.18, 84), (.4, 118), (.62, 30), (.75, 8)], .75), ([(0, 60), (.12, 146), (.3, 92), (.5, 20)], .5), ([(0, 14), (.4, 46), (.7, 104), (.95, 60), (1.1, 10)], 1.1), ([(0, 34), (.1, 66), (.2, 0), (.34, 0), (.36, 70), (.6, 128), (.85, 16)], .85)][i]
    return mix((creak(d, v, b, r, .26, .6, .15, .42, hump(d, .45, .6) + .1), .02, 0), (thump(r, 82, .09, 13), 0, -15), (b.vary(r).hit(.8), .012, -11), (b.vary(r).hit(1.2), d + .03, -14))


@sound("paper_peel", 4, level=-31, near=1.5, far=16)
def _(r, i):
    d = (2.4, 1.9, 2.9, 2.1)[i]
    w = np.clip(.42 + .55 * wander(d, r, (2.2, 3.4, 1.6, 2.6)[i]), .03, 1) * env([(0, .2), (.3, .8), (d - .35, 1), (d, .1)], d, "cos")
    back = Body(np.array([340, 620, 1050, 1700, 2600]) * r.uniform(.94, 1.06, 5), [.014, .011, .008, .006, .004], [0, 1, 0, -4, -8])
    x = mix((tear(d, w, r, "wallpaper"), 0, 0), (creak(d, 24 + 130 * w, back, r, .45, .5, 0, .2, w), 0, -11),                      # old glue letting go in small steps
            (scatter(d, 170 * w, "paper", r, 2.0), 0, -2), (crinkle(d, .5 * w ** 1.3, r, .4), 0, -8), (scatter(d + .3, np.append(24 * w, np.full(N(.3), 9)), "plaster", r, 2.2), .15, -13), (shaped(d, r, [(200, -12), (600, 0), (2500, -6), (8000, -22)]) * w ** 1.5, 0, -17))
    if i in (1, 3):                                                       # the strip falls over
        x = mix(x, (crinkle(.4, hump(.4, .3, 2), r, .3), d - .1, -5), (unit(noise(.2, r, -5, 70, 900) * hump(.2, .4, 2)), d + .02, -11))
    return x


@sound("blanket", 2, level=-34, near=1, far=8)
def _(r, i):
    d = (1.0, 1.4)[i]
    v = [hump(d, .4), hump(d, .25, 2) + .6 * np.roll(hump(d, .3, 2), N(.55)) * (T(d) > .55)][i]
    return mix((rustle(d, v, r, "blanket"), 0, 0), (rustle(d, v, r, "cotton", 14), 0, -7), (unit(noise(.4, r, -6, 35, 500) * hump(.4, .4, 2)), .15 + .1 * i, -9 + 3 * i))


@sound("bed_creak", 2, level=-31, near=1, far=14)
def _(r, i):
    b = body("bed", r).tone([(70, -6), (200, 0), (1500, 0), (5000, -14)])
    spring = pluck(r.uniform(96, 118), 1.0, r, .3, .6, .23, .5)
    if i == 0:
        x = creak(1.0, [(0, 16), (.3, 58), (.6, 40), (1.0, 8)], b, r, .32, .5, .15, .6, hump(1.0, .4, .7))
    else:
        x = mix((creak(.5, [(0, 30), (.25, 88), (.5, 20)], b, r, .25, .6, 0, .45, hump(.5, .5, .7)), 0, 0), (creak(.6, [(0, 12), (.3, 40), (.6, 6)], b.vary(r), r, .4, .5, 0, .7, hump(.6, .4, .7)), .55, -4))
    return mix((x, 0, 0), (thump(r, 58, .14, 18), .02, -7), (spring, .05, -22), (spring * -.6, .3, -24), (rustle(.9, hump(.9, .3), r, "blanket", 12), 0, -11))


# ------------------------------------------------------------------ intercom
def line(P, r, loop=False, hum=1.0):
    """Old two wire line: mains hum with its buzz, hiss that comes and goes, crackle. Before the loudspeaker."""
    t = np.arange(N(P)) / SR
    y = sum(a * np.sin(2 * np.pi * 50 * k * t + p) for k, a, p in ((1, .5, 0), (2, 1, .4), (3, .3, 2), (4, .42, 1), (6, .3, .2), (7, .16, 2.2), (8, .2, 1.1), (10, .17, .5), (12, .12, 2.9), (14, .1, .1), (18, .08, 1.9), (22, .05, .8), (26, .04, 2)))
    n = noise(P, r, -2, 250, 5000, loop=loop) * db(4 * wander(P, r, .8, loop=loop) + 2 * wander(P, r, 7, loop=loop))
    c = dust(P, np.clip(9 + 60 * wander(P, r, 1.4, loop=loop), .7, 90), r, 3.0, loop)
    c = lp(c, 6000, 1) if not loop else circ(lambda x: lp(x, 6000, 1), c)
    return (y * .22 * hum + n * .5) * db(1.5 * wander(P, r, 1.7, loop=loop)) + c * 2.6


@sound("intercom_bed", level=-38, near=.8, far=9, loop=True, kbps=64)
def _(r, i):
    P = 8.0
    return loopable(circ(lambda x: speaker(x, "intercom", 1.6), line(P, r, True)), circular=True)


@sound("intercom_on", level=-30, near=1, far=12)
def _(r, i):
    d = .95
    e = env([(0, 0), (.05, 0), (.056, 1.5), (.12, .9), (.3, 1.05), (d - .25, 1), (d, 0)], d, "cos")
    sw = plate("plastic", .06, .05, .004, r, (.2, .3), 130, 10000, edges="free") + body("latch", r).tone([(100, -8), (12000, -8)])
    pop = Body([380, 640, 1180, 2100], [.018, .012, .008, .006], [2, 0, -2, -6]).hit(.4)
    x = speaker(line(d, r) * e + dust(d, env([(0, 0), (.05, 0), (.06, 420), (.2, 60), (d, 14)], d, 0), r, 2.2) * 2.4 * (e > 0), "intercom", 2.0)
    return mix((sw.hit(.15), 0, -5), (sw.vary(r).hit(.1), .034, -3), (pop, .052, -2), (x, 0, -9))


@sound("intercom_off", level=-31, near=1, far=12)
def _(r, i):
    d = .42
    e = env([(0, 1), (.05, 1), (.056, 0), (d, 0)], d, 0)
    sw = plate("plastic", .06, .05, .004, r, (.2, .3), 130, 10000, edges="free") + body("latch", r).tone([(100, -8), (12000, -8)])
    pop = Body([310, 560, 1040, 1900], [.03, .018, .01, .006], [2, 0, -3, -8]).hit(.6)
    x = speaker(line(d, r) * e, "intercom", 2.0) * env([(0, 1), (.056, 1), (.09, 0), (d, 0)], d, 0)
    return mix((x, 0, -11), (pop, .05, 0), (sw.hit(.12), .04, -4), (sw.vary(r).hit(.16), .13, -8), (scatter(.2, 30, "ember", r, 1.8), .06, -22))


# ------------------------------------------------------------------ room beds (24 s loops, stereo)
P24 = 24.0


def gusts(r, rate=.22, lo=-16.0, hi=0.0):
    return db(wander(P24, r, rate, lo, hi, loop=True) + 1.5 * wander(P24, r, 2.4, loop=True))


def whistle(r, f0, f1, q, level, place, rate=.35):
    """Wind finding a crack: a narrow band that slides and swells."""
    c = np.exp(wander(P24, r, rate, np.log(f0), np.log(f1), loop=True))
    x = circ(lambda a, b: sweep(a, b, q, "bp"), noise(P24, r, -1, 60, 9000, loop=True), c)
    return pan(unit(x * level) * .5, place + .15 * wander(P24, r, .3, loop=True))


@sound("bed_hall", level=-32, cat="amb", near=1, far=60, loop=True, kbps=64)
def _(r, i):
    air = diffuse(P24, r, [(20, -14), (45, -6), (90, -3), (180, -5), (400, -10), (1000, -18), (2500, -29), (6000, -44), (14000, -66)], loop=True) * db(1.3 * wander(P24, r, .3, loop=True))[:, None]
    deep = diffuse(P24, r, [(36, -60), (40, -3), (42, -60), (52, -60), (55, 0), (58, -60), (78, -60), (82, -5), (86, -60), (106, -60), (110, -9), (114, -60), (15000, -90)], loop=True)      # the big rooms hum
    y = air + deep * db(-6) + whistle(r, 280, 470, 5, gusts(r), -.45) * db(-13) + whistle(r, 420, 700, 7, gusts(r, .3), .4) * db(-19)
    L = []
    for k in range(24):                                                   # a clock two rooms away
        L.append((tock(rng("far clock", k % 2), bool(k % 2)) * (1 + .06 * r.standard_normal()), k * 1.0 + .3, 0))
    c = far(lp(mix(*L), 1700, 1), 26)
    c = foldloop(inroom(pan(c, .35), "hall", wet=2, dry=-9), N(P24))
    return loopable(mix((y, 0, 0), (c * (.25 / rms(c)), 0, -21)), circular=True)


@sound("bed_bedroom", level=-34, cat="amb", near=1, far=60, loop=True, kbps=64)
def _(r, i):
    air = diffuse(P24, r, [(20, -18), (55, -6), (90, -3), (180, -4), (400, -11), (1000, -20), (2500, -31), (6000, -46), (14000, -68)], loop=True) * db(1.0 * wander(P24, r, .25, loop=True))[:, None]
    out = diffuse(P24, r, [(30, -10), (110, 0), (260, -6), (600, -20), (2000, -44), (14000, -80)], loop=True) * gusts(r, .3, -10, 0)[:, None]          # weather behind the wall
    y = air + out * db(-5) + whistle(r, 560, 940, 11, gusts(r, .28, -24, 0), .5) * db(-20)
    L = []
    for t in (4.7, 5.05, 13.4, 19.2):                                     # the loose pane touches its frame
        L.append((pan(far(body("pane", r).damp(.08).hit(1.4), 12), .55), t, -r.uniform(0, 6)))
    return loopable(mix((y, 0, 0), (foldloop(mix(*L), N(P24)), 0, -26)), circular=True)


@sound("bed_corridor", level=-33, cat="amb", near=1, far=60, loop=True, kbps=64)
def _(r, i):
    g = gusts(r, .35, -13, 0)
    air = diffuse(P24, r, [(25, -20), (60, -9), (110, -4), (170, -8), (215, -7), (232, 0), (250, -7), (330, -10), (445, -11), (464, -5), (485, -11), (900, -18), (2500, -31), (6000, -47), (14000, -68)], loop=True, width=.8)
    y = air * (g ** .5)[:, None]
    for f0, f1, q, d, p in ((150, 230, 6, -9, -.2), (330, 540, 12, -13, .6), (640, 980, 15, -17, -.7), (1080, 1500, 18, -22, .25), (1900, 2600, 18, -29, -.35)):
        y = y + whistle(r, f0, f1, q, g * gusts(r, .45, -9, 0), p, .5) * db(d)
    wood, L = body("panel", r).tone([(100, -20), (600, -5), (1500, 0), (4000, -4), (9000, -20)]), []
    for t0, k, p in ((3.1, 4, -.6), (3.9, 3, -.55), (10.2, 5, .7), (17.0, 3, -.15), (17.5, 5, -.2), (21.6, 4, .65)):       # something small with nails, further along
        t = t0
        for _ in range(k):
            d = r.uniform(.05, .11)
            L.append((pan(scrape(d, hump(d, .3, 1.2), wood, r, 420, 6500, .9), p), t, -r.uniform(0, 7)))
            t += d + r.uniform(.03, .08)
    s = foldloop(inroom(far(mix(*L), 14), "corridor", wet=0, dry=-6), N(P24))
    dust_ = pan(scatter(P24, np.clip(1.2 + 2.5 * wander(P24, r, .4, loop=True), 0, None), "plaster", r, 2.4, loop=True), .3)
    return loopable(mix((y, 0, 0), (s / max(pk(s), 1e-9), 0, -17), (dust_, 0, -27)), circular=True)


@sound("bed_empty", level=-45, cat="amb", near=1, far=60, loop=True, kbps=64)
def _(r, i):
    air = diffuse(P24, r, [(20, -16), (50, -7), (120, -5), (300, -9), (800, -15), (2000, -20), (5000, -25), (9000, -34), (15000, -54)], loop=True)
    return loopable(air * db(1.2 * wander(P24, r, .16, loop=True))[:, None], circular=True)


if __name__ == "__main__":
    main("house")
