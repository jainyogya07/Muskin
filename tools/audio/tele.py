#!/usr/bin/env python
"""The living room, the television, the one with the furnace and the Owner's porcelain face.
Run: python tools/audio/tele.py [ids or patterns] [--sheet picture.png] [--check]"""
from lib import *
import score as SC

TVK = dict(near=1.6, far=26)


def hum(dur, r, f=50.0, k=9, slope=1.1):
    """mains hum: whole number of periods, so it can loop"""
    n = N(dur); t = np.arange(n) / SR; w = np.round(f * dur) / dur; return unit(sum(np.sin(2 * np.pi * w * 2 * j * t + r.uniform(0, 6)) * j ** -slope * r.uniform(.6, 1.2) for j in range(1, k)))


def spark(r, k=6, dur=.12):
    return scatter(dur, k / dur, [unit(noise(.006, r, 0, 1800, 14000) * decay(.006, .005, .0002)) for _ in range(5)], r, 1.4)


def whoomp(dur, r, top=1800, peak=.12):
    """gas that catches fire: air pushed away, then flames"""
    x = sweep(noise(dur, r, -4, 26, top), env([(0, 90), (peak * dur, 760), (dur, 150)], dur), .8, "lp"); return unit(x * env([(0, 0), (peak * dur * .5, .5), (peak * dur, 1), (dur * .5, .35), (dur, 0)], dur, -2))


def flames(dur, r, big=1.0, loop=False):
    """fire that breathes: low turbulence, tongues, crackle"""
    n = N(dur); sl = db(5 * wander(dur, r, 2.6, loop=loop)[:n]); fa = db(4 * wander(dur, r, 9, loop=loop)[:n]); lo = noise(dur, r, -5, 28, 210, loop=loop)[:n] * sl; mi = noise(dur, r, -3, 180, 1500, loop=loop)[:n] * fa * sl
    P = [unit(noise(d, r, -1, 700, 9000) * decay(d, d * .8, .0003)) for d in r.uniform(.004, .022, 9)] + [body("beam", r).damp(.05).hit(.3) for _ in range(3)]
    return mix((unit(lo), 0, -3 + 3 * big), (unit(mi), 0, -7), (unit(noise(dur, r, -1, 1400, 7000, loop=loop)[:n] * fa), 0, -26), (scatter(dur, 11 * big, P, r, 2.0, loop=loop), 0, -9), dur=dur)


# ------------------------------------------------------------------ television
@sound("tv_on", level=-27, **TVK)
def _(r, i):
    rel = plate("steel", .03, .02, .001, r, (.2, .3), 140); t = 1.1; whine = np.sin(2 * np.pi * np.cumsum(env([(0, 5200), (.10, 9400), (.3, 11200), (t, 11600)], t)) / SR) * env([(0, 0), (.02, 1), (.3, .3), (t, 0)], t)
    return mix((rel.hit(.1), 0, -2), (rel.vary(r).hit(.12), .03, -7), (hum(.7, r) * env([(0, 1), (.7, 0)], .7, -2), .03, -3), (unit(whine), .03, -27), (unit(noise(.9, r, -1, 300, 7000) * env([(0, 0), (.05, 1), (.2, .5), (.9, 0)], .9)), .18, -12), (spark(r, 9, .3), .05, -14))


@sound("tv_off", level=-27, **TVK)
def _(r, i):
    rel = plate("steel", .03, .02, .001, r, (.2, .3), 140); t = .9; z = np.sin(2 * np.pi * np.cumsum(env([(0, 7800), (.12, 2400), (.5, 420), (t, 90)], t)) / SR) * env([(0, 1), (.2, .6), (t, 0)], t)
    return mix((rel.hit(.1), 0, 0), (unit(noise(.12, r, -1, 300, 8000) * decay(.12, .1)), 0, -6), (unit(z), .01, -15), (spark(r, 14, .8), .06, -16), (plate("plastic", .8, .5, .004, r, (.3, .3), 40, 6000).hit(.6), .42, -20))


@sound("tv_static", level=-33, loop=True, kbps=80, **TVK)
def _(r, i):
    d = 6.0; n = N(d); x = noise(d, r, -.4, 240, 9500, loop=True)[:n] * db(3.5 * wander(d, r, 7, loop=True)[:n]); return loopable(mix((speaker(x, "radio"), 0, 0), (hum(d, r), 0, -9), (scatter(d, 5, [spark(r, 4, .05) for _ in range(6)], r, 2, loop=True), 0, -14), dur=d), .3)


@sound("tv_glitch", 4, level=-26, **TVK)
def _(r, i):
    L = []; t = 0
    for k in range(r.integers(3, 7)):
        d = r.uniform(.02, .11); x = noise(d, r, r.uniform(-2, .5), r.uniform(200, 900), r.uniform(3000, 10000)) if r.random() < .6 else np.sign(np.sin(2 * np.pi * r.uniform(60, 900) * np.arange(N(d)) / SR)) * .5; L.append((fade(unit(x), .001, .004), t, -r.uniform(0, 9))); t += d + r.uniform(0, .05)
    return crush(speaker(mix(*L), "radio"), 9, 2)


@sound("tv_push", 3, level=-21, near=2, far=30)
def _(r, i):  # something presses through the glass from the other side
    d = 1.15; g = body("window", r).damp(.7).tune(.55 + .1 * i); b = creak(d, env([(0, 14), (.5, 70 + 25 * i), (d, 22)], d), g, r, .35, .5, .2, .3, hump(d, .55)); s = unit(sweep(noise(d, r, 0, 200, 9000), env([(0, 500), (.55, 3800), (d, 700)], d), 2.2, "bp") * hump(d, .55)); return mix((b, 0, 0), (squelch(d * .8, r, .7, 160, 1500), .1, -7), (s, 0, -6), (thump_(r), .52, -3), (hum(d, r) * hump(d, .5), 0, -10))


def thump_(r, f=58, t=.22): return Body(np.array([1, 1.42, 1.97, 2.75]) * f * r.uniform(.94, 1.06, 4), t * np.array([1, .85, .7, .5]), [0, -2, -6, -11]).hit(11)


@sound("tv_song", level=-31, loop=True, kbps=80, **TVK)
def _(r, i):  # the lullaby on a music box, out of a small speaker
    b = 60 / 54; n = N(16 * b); o = np.zeros(n + N(3)); M = SC.notes(SC.LULL)
    for t, ln, st in M:
        if t >= 16: break
        f = SC.hz(st, 2); d = 2.2; q = np.arange(N(d)) / SR; x = sum(np.sin(2 * np.pi * f * k * q) * a * np.exp(-q * dd) for k, a, dd in ((1, 1, 2.4), (2.76, .35, 5), (5.4, .16, 9))); x[:N(.004)] += body("latch", r).hit(.05)[:N(.004)] * .1; k = N(t * b); o[k:k + len(x)] += x * r.uniform(.8, 1)
    y = warp(foldloop(o, n), 1 + .006 * np.sin(2 * np.pi * np.arange(n) / n * 5)); y = fit(y, n); return loopable(mix((speaker(y, "radio"), 0, 0), (noise(n / SR, r, -1, 400, 6000, loop=True)[:n], 0, -30), dur=n / SR), .25)


@sound("tv_scream", 2, level=-13, near=3, far=50, cat="scare", kbps=112)
def _(r, i):
    x = load(f"fh_scream_{i + 1}"); x = x.mean(1) if x.ndim == 2 else x; y = speaker(x, "horn" if i else "radio", 5); y = crush(y, 7, 3); k = np.ones(len(y)); [k.__setitem__(slice(N(a), N(a + r.uniform(.02, .06))), r.uniform(.1, .5)) for a in r.uniform(.3, len(y) / SR - .2, 9)]; return mix((y * k, 0, 0), (unit(noise(len(y) / SR, r, -.5, 500, 9000)[:len(y)] * env([(0, 1), (.4, .4), (len(y) / SR, .2)], len(y) / SR)), 0, -11))


@sound("remote_click", 2, level=-33, near=1, far=9)
def _(r, i):
    b = plate("plastic", .16, .045, .002, r, (.2, .3), 120, 9000); return mix((b.hit(.5), 0, 0), (b.vary(r).hit(.35), .055, -7), (noise(.02, r, -2, 900, 5000) * decay(.02, .015), 0, -10))


@sound("plug_pull", level=-23, near=1.4, far=18)
def _(r, i):
    b = plate("plastic", .09, .09, .004, r, (.2, .2), 60, 8000) + body("plaster", r).damp(.06); s = scrape(.34, hump(.34, .7), b, r, 1500, 4500); return mix((creak(.4, [(0, 22), (.3, 70), (.4, 30)], b, r, .4, .4), 0, -8), (s, .05, -9), (b.hit(.6), .40, 0), (spark(r, 16, .22), .39, -3), (hum(.4, r) * env([(0, .6), (.38, 1), (.4, 0)], .4, 0), 0, -14), (b.vary(r).hit(1), .47, -9), (body("marble", r).hit(.7), .72, -13), (body("marble", r).hit(.6), .80, -19))


# ------------------------------------------------------------------ the room
@sound("crystal", 4, level=-33, near=2, far=26)
def _(r, i):
    B = [bar("glass", s, .008, r, .15, 3, 15000) for s in r.uniform(.055, .115, 7)]; return mix(*[(B[r.integers(7)].vary(r).hit(r.uniform(.05, .2)), t, -r.uniform(0, 14)) for t in np.sort(r.exponential(.35, 9 + 3 * i))])


def key(f, d, r, v=.55): x = SC.piano(f, d, r, v); return x.mean(1)


@sound("piano_lori", level=-24, near=2.4, far=34, kbps=96)
def _(r, i):  # four notes that everybody knows, and a fifth that does not belong
    b = 1.02; L = [(0, 1.5, 0, 0), (1.5, .5, 3, -2), (2, 2, 5, 0), (4, 2.6, 7, -1), (6.4, 5, 6, 1), (6.42, 5, -11, -2)]; return mix(*[(key(SC.hz(st, 1), ln * b + 1.6, r, .5), t * b, g) for t, ln, st, g in L])


@sound("piano_key", 3, level=-27, near=2.4, far=34)
def _(r, i): return key(SC.hz([-12, -9, -11][i], 0), 3.4, r, .45)


@sound("piano_slam", level=-13, near=3, far=50, cat="scare", hot=6, kbps=112)
def _(r, i):  # all ten fingers of somebody who is not there
    L = [(key(SC.hz(st, -1), 4.2, r, .95), r.uniform(0, .02), -r.uniform(0, 4)) for st in (0, 1, 2, 5, 6, 11, 13, 18, 24, 25)]; return mix(*L, (body("door_big", r).hit(3), 0, -5), (thump_(r, 44, .4), 0, -2))


@sound("fire_gas_on", level=-25, near=2, far=28)
def _(r, i): return mix((spark(r, 5, .4), 0, -7), (whoomp(1.6, r, 1500, .16), .42, 0), (unit(flames(1.8, r, .5) * env([(0, 0), (.6, 1), (1.8, 0)], 1.8)), .7, -8))


@sound("fire_bed", level=-34, near=2, far=22, loop=True, kbps=64)
def _(r, i): return loopable(flames(9, r, .45, True), .4)


@sound("sheet_fall", 2, level=-25, near=1.5, far=22)
def _(r, i): d = 1.0 + .3 * i; return mix((rustle(d, env([(0, .2), (.12, 1.6), (.5, .7), (d, 0)], d), r), 0, 0), (unit(noise(d, r, -3, 70, 1200) * hump(d, .25)), 0, -7), (rustle(.5, hump(.5), r), d - .25, -9))


@sound("doors_burst", level=-13, near=4, far=60, cat="scare", hot=6, kbps=112)
def _(r, i):
    big = plate("oak", 2.4, .7, .05, r, (.5, .9), 14, 8000, 220, "free"); wall = body("plaster", r); ir = body("hinge", r); return mix((whoomp(1.8, r, 2600, .06), 0, -2), (big.hit(1.6), .02, 0), (big.vary(r).hit(2), .05, -3), (wall.hit(4), .24, -2), (big.vary(r).hit(1.2), .25, -1), (big.vary(r).hit(1.4), .31, -4), (creak(1.3, env([(0, 220), (.4, 90), (1.3, 8)], 1.3), big + ir, r, .3, .4), .3, -13), (scatter(1.3, env([(0, 90), (1.3, 4)], 1.3), "plaster", r, 2), .25, -17), (thump_(r, 38, .5), .02, -2))


# ------------------------------------------------------------------ the furnace
FU = dict(near=2.2, far=34)


@sound("fu_fire", level=-29, loop=True, kbps=80, **FU)
def _(r, i):  # fire in an iron box, and thirteen people humming in it
    d = 8.0; n = N(d); box = plate("iron", .5, .4, .008, r, (.3, .3), 12, 5000, 90); f = flames(d, r, 1.2, True); v = 0
    for k in range(5): f0 = np.round(r.uniform(82, 160) * d) / d; t = np.arange(n) / SR; v = v + formants(_saw(f0, t) * db(5 * wander(d, r, .8, loop=True)[:n]), [430, 860, 2400], [90, 120, 200], [0, -6, -18])
    return loopable(mix((f, 0, 0), (unit(box.ring(f)[:n]), 0, -7), (unit(v), 0, -13), dur=d), .35)


def _saw(f, t): return 2 * ((f * t) % 1) - 1


@sound("fu_step", 4, level=-19, near=2.2, far=44)
def _(r, i):
    ir = plate("iron", .34, .13, .014, r, (.3, .2), 22, 7000, 60, "free"); m = body("marble", r); return mix((ir.hit(.5), 0, -2), (m.hit(2.4), 0, 0), (thump_(r, 44, .26), 0, 0), (ir.vary(r).hit(.4), .11, -6), (thump_(r, 60, .14), .115, -6), (unit(noise(.5, r, 0, 2500, 11000) * decay(.5, .42, .02)), .02, -17), (scatter(.4, 40, "plaster", r, 2), .03, -22))


@sound("fu_latch", 2, level=-22, **FU)
def _(r, i): b = body("bolt", r); p = plate("iron", .5, .4, .01, r, (.1, .4), 10, 6000, 90, "free"); return mix((scrape(.35, hump(.35), b, r, 1200, 3600), 0, -12), (b.hit(.2), .34, -2), (p.hit(.5), .345, 0), (b.vary(r).hit(.25), .47, -9), (p.vary(r).hit(.4), .52, -11))


@sound("fu_door", 2, level=-20, **FU)
def _(r, i):
    p = plate("iron", .5, .4, .01, r, (.1, .4), 12, 6000, 90, "free") + body("hinge", r); d = 1.3; return mix((creak(d, [(0, 9), (.3, 44), (.8, 130 + 50 * i), (d, 24)], p, r, .28, .6, .15, .3, env([(0, .5), (.7, 1), (d, .3)], d, 0)), 0, 0), (squeal(.7, [(0, 420), (.4, 690), (.7, 500)], p, r, .02, hump(.7)), .35, -12), (unit(flames(1.6, r, 1) * env([(0, 0), (.5, 1), (1.6, .3)], 1.6)), .3, -8))


@sound("fu_whistle", level=-20, near=2.6, far=48)
def _(r, i):  # the warning before the steam: a kettle as big as a man
    d = 1.9; f = env([(0, 620), (.6, 1180), (1.3, 1760), (d, 1840)], d); t = np.cumsum(f * (1 + .006 * wander(d, r, 9))) / SR; x = (np.sin(2 * np.pi * t) + .5 * np.sin(2 * np.pi * t * 1.496) + .25 * np.sin(4 * np.pi * t)) * env([(0, 0), (.5, .25), (1.4, 1), (d, .8)], d); return mix((unit(x), 0, 0), (unit(sweep(noise(d, r, 0, 500, 12000), f * 1.02, 9, "bp") * env([(0, .2), (d, 1)], d)), 0, -4), (unit(noise(d, r, 0, 2500, 14000) * env([(0, .05), (d, 1)], d, 2)), 0, -12))


@sound("fu_steam", 2, level=-14, near=3, far=50, hot=5, kbps=112)
def _(r, i):
    d = 2.3; return mix((unit(noise(d, r, -.4, 260, 14000) * env([(0, 0), (.03, 1), (.9, .7), (d, 0)], d, -1) * db(3 * wander(d, r, 22))), 0, 0), (whoomp(1.2, r, 900, .05), 0, -3), (plate("iron", .9, .4, .006, r, (.2, .2), 7, 6000).ring(noise(.5, r, -1, 80, 5000) * decay(.5, .4)), 0, -8), (load("crowd_whisper")[:N(1.8)] if False else noise(.1, r) * 0, 0, -60))


@sound("fu_roar", 2, level=-13, near=3.4, far=60, cat="scare", hot=5, kbps=112)
def _(r, i):  # thirteen burnt throats and one flue
    d = 2.4; n = N(d); t = np.arange(n) / SR; v = 0
    for k in range(9):
        f = r.uniform(74, 210) * env([(0, .8), (.35, 1.25), (1.6, 1.05), (d, .6)], d) * (1 + .03 * wander(d, r, 14)); ph = np.cumsum(f) / SR; s = (2 * (ph % 1) - 1) * db(6 * wander(d, r, 30)); v = v + formants(s, [r.uniform(560, 860), r.uniform(1100, 1700), 2700, 3600], [120, 150, 240, 300], [0, -4, -9, -16])
    e = env([(0, 0), (.12, .8), (.5, 1), (1.6, .8), (d, 0)], d); return mix((sat(unit(v) * e, 3), 0, 0), (unit(flames(d, r, 1.5) * e), 0, -3), (plate("iron", .5, .4, .01, r, (.3, .3), 9, 4000, 90).ring(unit(v) * e)[:n], 0, -7), (whoomp(1.8, r, 2200, .1), 0, -3))


@sound("fu_burst", level=-13, near=4, far=60, cat="scare", hot=6, kbps=112)
def _(r, i):
    g = body("window", r); return mix((whoomp(2.6, r, 3600, .05), 0, 0), (g.hit(.5), 0, -5), (thump_(r, 36, .6), 0, 0), (scatter(1.6, env([(0, 60), (1.6, 3)], 1.6), [body("tumbler", r).tune(r.uniform(.8, 1.8)).damp(.25).hit(.1) for _ in range(6)], r, 2), .05, -11), (unit(flames(3, r, 1.4) * env([(0, 0), (.3, 1), (3, 0)], 3)), .1, -4))


@sound("fu_die", level=-22, **FU)
def _(r, i): d = 3.2; return mix((unit(flames(d, r, 1.1) * env([(0, 1), (.4, .5), (d, 0)], d, -2)), 0, -2), (unit(noise(d, r, -.5, 900, 12000) * env([(0, 0), (.1, .8), (1.2, .25), (d, 0)], d)), .05, -8), *[(plate("iron", .4, .3, .008, r, (.3, .2), 16, 6000, 60, "free").vary(r).hit(.3), t, -10 - 2 * k) for k, t in enumerate(np.sort(r.uniform(.5, 3, 6)))])


# ------------------------------------------------------------------ the Owner
def china(r, s=1.0): return plate("porcelain", .22 * s, .16 * s, .005, r, (.3, .3), 16, 9000, 70, "free") + cavity(.18, .22, .16, .10, 14, r)


@sound("own_knock", 3, level=-21, near=1.4, far=24)
def _(r, i):  # somebody knocks. From inside the face
    b = china(r); T = [(0, .34, .62), (0, .22, .75, .92), (0, .5)][i]; return mix(*[(mix((b.vary(r).hit(1.1), 0, 0), (thump_(r, 120, .07), 0, -8)), t, -abs(r.normal(0, 1.5))) for t in T])


@sound("own_open", level=-19, near=1.6, far=30, kbps=112)
def _(r, i):
    b = china(r) + body("hinge", r); d = 2.6; k = body("latch", r); return mix((k.hit(.12), 0, -5), (k.vary(r).hit(.15), .10, -8), (creak(d, [(0, 10), (.5, 40), (1.4, 130), (2.1, 190), (d, 18)], b, r, .25, .6, .12, .25, env([(0, .5), (1.4, 1), (d, .4)], d, 0)), .15, 0), (squeal(1.1, [(0, 900), (.6, 1420), (1.1, 1050)], body("hinge", r), r, .015, hump(1.1)), 1.1, -14), (unit(sweep(noise(d, r, -2, 90, 5000), env([(0, 200), (1.6, 900), (d, 380)], d), 1.6, "bp") * hump(d, .7)), .2, -7))


@sound("own_keys", 2, level=-27, near=1.4, far=24)
def _(r, i): return mix(*[(body("key", r).tune(r.uniform(.72, 1.1)).hit(r.uniform(.08, .2)), t, -r.uniform(0, 10)) for t in np.sort(r.uniform(0, .5 + .3 * i, 9))])


@sound("own_rush", level=-11, near=3, far=60, cat="scare", hot=6, kbps=128)
def _(r, i):  # bare feet that run down the corridor behind the face, nearer than possible, and a breath
    d = 1.55; L = []; t = 0; g = -22.0; st = body("marble", r)
    while t < 1.30: L.append((mix((st.vary(r).hit(3), 0, 0), (unit(noise(.05, r, -1, 500, 5000) * decay(.05, .04)), 0, -7), (thump_(r, 70, .12), 0, -3)), t, g)); t += .16 - .05 * t; g += 2.3
    n = N(d); ph = np.cumsum(env([(0, 90), (1.2, 330), (d, 720)], d)) / SR; v = formants((2 * (ph % 1) - 1) * db(5 * wander(d, r, 34)), [720, 1350, 2800], [110, 140, 240], [0, -3, -9]); x = mix(*L, (unit(v) * env([(0, 0), (.6, .06), (1.25, .6), (1.45, 1), (d, .9)], d), 0, 0), (unit(noise(d, r, -1, 200, 9000) * env([(0, 0), (1.45, 1), (d, .8)], d, 3)), 0, -6), dur=d); return mix((x, 0, 0), (whoomp(.9, r, 3000, .03), 1.45, 0), (china(r, 1.4).hit(.4), 1.45, -4), (body("door_big", r).hit(1.5), 1.46, -3))


if __name__ == "__main__": main("tele")
