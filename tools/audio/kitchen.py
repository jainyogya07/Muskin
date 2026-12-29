#!/usr/bin/env python
"""Kitchen: an ice box from the thirties, jars, ice, swing doors, and what each jar remembers.  python tools/audio/kitchen.py [ids] [--sheet x.png]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
FR = dict(near=1.6, far=24)


def boom(r, f=38, t=.5): t_ = T(t * 2.2); return np.sin(2 * np.pi * np.cumsum(f * (1 + 1.6 * np.exp(-t_ / .03))) / SR) * decay(t * 2.2, t)
def steel(r, k=1.0): return plate("steel", 1.5, .85, .0012, r, (r.uniform(.1, .4), r.uniform(.1, .4)), 11, 5200, 150).tune(k)
def bottle(r): return Body(np.array([1, 2.31, 3.94, 5.8]) * r.uniform(1500, 2600), np.array([.22, .14, .08, .05]), [0, -5, -9, -14])
def jarglass(r): return Body(np.array([1, 1.63, 2.62, 3.91, 5.4]) * r.uniform(720, 800), np.array([.16, .12, .09, .06, .04]), [0, -3, -5, -9, -13])      # full of water, so low and short
def rack(r): return bar("steel", 1.6, .0045, r, r.uniform(.1, .4), 26, 9000)
def slosh(r, d=.5, k=.5): return lp(unit(mix(*[(bubble(r.uniform(300, 900), r), r.uniform(.02, d), -9 * r.uniform()) for _ in range(6)], (squelch(d, r, .4 * k, 160, 900), 0, -5))), 1500)
def bells(r, n, d): return mix(*[(bottle(r).hit(.15), r.uniform(0, d) ** 1.3, -3 - 9 * r.uniform()) for _ in range(n)])
def gasket(r, d=.32): return unit(shaped(d, r, [(60, -3), (130, 0), (420, -7), (1500, -13), (5000, -26)]) * env([(0, 0), (.012, 1), (.07, .35), (d, 0)], d))


@sound("fridge_hum", level=-31, near=1.6, far=26, cat="amb", loop=True, kbps=80)
def _(r, i):
    P = 10; t = np.arange(N(P)) / SR; x = sum(10 ** (g / 20) * np.sin(2 * np.pi * f * t + r.uniform(0, 6)) for f, g in ((50, -4), (100, 0), (150, -9), (200, -5), (300, -14), (400, -19), (24.5, -9), (49, -12), (73.5, -15), (600, -27)))
    x = x * (1 + .10 * np.sin(2 * np.pi * .7 * t) + .06 * wander(P, r, 2, loop=True)); ra = scatter(P, 24.5 * (.4 + .6 * np.clip(wander(P, r, .5, loop=True), 0, 1)), [steel(r).hit(.8)[:N(.08)] for _ in range(6)], r, 1.4, loop=True)
    gas = shaped(P, r, [(200, -30), (900, -8), (1800, 0), (4000, -8), (9000, -24)], loop=True) * db(4 * wander(P, r, 1.5, loop=True)); return loopable(mix((unit(x), 0, 0), (unit(ra), 0, -17), (unit(gas), 0, -31)), circular=True)


@sound("fridge_open", level=-22, near=1.4, far=26, hot=5)
def _(r, i):
    lever = bar("steel", .16, .012, r, .2, 30, 9000); d = 1.5; air = sweep(noise(d, r, -2, 120, 9000), [(0, 500), (.25, 3200), (d, 700)], .7, "lp") * env([(0, 0), (.10, 1), (.5, .5), (d, 0)], d)
    suck = unit(shaped(.22, r, [(50, -8), (180, 0), (700, -4), (2200, -12)]) * env([(0, 0), (.15, .7), (.19, 1), (.22, 0)], .22)); return mix((unit(lever.hit(.7)), 0, -6), (steel(r).hit(2.2), .015, -10), (suck, .05, -7), (gasket(r, .4), .25, 0), (unit(air), .24, -15), (creak(1.1, [(0, 26), (.5, 40), (1.1, 12)], steel(r), r, .35, amp=hump(1.1, .4)), .36, -20), (bells(r, 7, .8), .55, -20), (boom(r, 52, .2), .25, -6), dur=2.4)


@sound("fridge_shut", level=-21, near=1.4, far=26, hot=5)
def _(r, i): return mix((gasket(r, .4), 0, 0), (boom(r, 48, .25), .004, -2), (steel(r).hit(4), .004, -10), (bar("steel", .16, .012, r, .2, 30, 9000).hit(.5), .05, -9), (bells(r, 9, .5), .02, -17), dur=1.3)


@sound("fridge_bang", level=-13, near=1.4, far=40, cat="scare", hot=7)
def _(r, i): return sat(mix((boom(r, 40, .45), 0, 0), (unit(steel(r).hit(2.2)), 0, -4), (unit(steel(r, 1.4).hit(1.2)), .012, -8), (gasket(r, .3), 0, -3), (unit(bar("steel", .16, .012, r, .2, 30, 12000).hit(.3)), .018, -8), (unit(bells(r, 26, .7)), .01, -7), (unit(slosh(r, .7, 1)), .05, -11), dur=2.0), 3.2)


@sound("fridge_die", level=-21, near=1.6, far=30, hot=5)
def _(r, i):
    d = 3.0; t = T(d); f = np.interp(t, [0, .3, 1.2, 1.7], [1, .92, .35, .0]); ph = 2 * np.pi * np.cumsum(f * 24.5) / SR; x = sum(g * np.sin(ph * k) for k, g in ((1, .7), (2, 1), (4, .8), (6, .3), (8, .25))) * env([(0, .5), (.5, 1), (1.3, .9), (1.72, 0), (d, 0)], d)
    kn = [(unit(steel(r).hit(3)), .55 + .19 * k * (1 + .16 * k), -2 - 2.4 * k) for k in range(6)]; ping = [(unit(rack(r).hit(.12)), 2.1 + .55 * k + .2 * r.uniform(), -20 - 4 * k) for k in range(4)]; return mix((unit(x), 0, -2), *kn, (boom(r, 44, .4), 1.72, -1), (unit(bells(r, 8, .4)), 1.72, -12), *ping, dur=4.6)


@sound("jar_lift", 2, level=-27, near=1, far=14)
def _(r, i): g = jarglass(r); return mix((unit(g.hit(.4)), .01, 0), (unit(rack(r).hit(.35)), .012, -8), (unit(rack(r).hit(.3)), .09, -14), (unit(g.vary(r).hit(.3)), .10, -10), (slosh(r, .55, .7), .12, -11), dur=1.0)


@sound("jar_set", 2, level=-25, near=1, far=14)
def _(r, i): g = jarglass(r); return mix((unit(g.hit(.9)), 0, 0), (unit(rack(r).hit(.8)), .002, -5), (unit(rack(r).hit(.6)), .004, -8), (unit(g.vary(r).hit(.6)), .055, -7), (slosh(r, .5, .8), .02, -9), (boom(r, 90, .06), 0, -7), dur=1.0)


def icesnap(r, k=1.0): return unit(Body(np.array([1, 1.7, 2.6, 4.1, 6.0]) * 1300 * k * r.uniform(.7, 1.4), np.array([.05, .04, .03, .02, .015]), [0, -1, -3, -5, -8]).hit(.12))


@sound("ice_crack", level=-21, near=1.4, far=28, hot=8)
def _(r, i):
    d = 2.2; L = [(icesnap(r, .55), 0, 0), (boom(r, 110, .12), 0, -7)]
    for t, g in ((.10, -9), (.42, -3), (.47, -8), (.93, -5), (1.02, -10), (1.10, -7), (1.55, -12)): L.append((icesnap(r, r.uniform(.5, 1.6)), t, g))
    return sat(mix(*L, (scatter(d, env([(0, 60), (.2, 14), (.45, 70), (.6, 10), (1.0, 60), (d, 2)], d), [icesnap(r, r.uniform(1.4, 3)) for _ in range(10)], r, 2.0), 0, -13), (creak(d, 60 + 50 * hump(d, .4), body("pane", r), r, .5, amp=hump(d, .4)), 0, -18), dur=d + .3), 3.0)


@sound("ice_open", level=-23, near=1.4, far=26)
def _(r, i):
    d = 2.6; b = plate("tin", .54, .46, .0016, r, (.2, .3), 12, 6000, 90, "free"); return mix((creak(d, [(0, 60), (.5, 34), (1.4, 48), (d, 14)], b, r, .4, amp=env([(0, 1), (.3, .5), (1.4, .8), (d, 0)], d)), 0, 0), (squeal(1.2, [(0, 760), (.6, 980), (1.2, 640)], b, r, .03, hump(1.2, .5), .6), .5, -16), (scatter(1.8, env([(0, 120), (.4, 30), (1.8, 2)], 1.8), [icesnap(r, r.uniform(1.6, 3.2)) for _ in range(10)], r, 1.8), .0, -7), (unit(b.hit(1.2)), 2.35, -12), dur=d + .5)


@sound("swing_push", 2, level=-26, near=1.4, far=24)
def _(r, i):
    d = .9; w = body("door", r); sp = bar("steel", .5, .003, r, .3, 6, 7000); return mix((unit(gasket(r, .25)), 0, -3), (unit(w.hit(5)), 0, -4), (creak(d, [(0, 70), (.3, 46), (d, 20)], sp, r, .3, amp=hump(d, .25)), .03, -9), (unit(noise(d, r, -4, 40, 700) * hump(d, .3)), 0, -10), (squeal(.5, [(0, 1150 + 90 * i), (.25, 1420), (.5, 1210)], sp, r, .01, hump(.5, .4), .5), .12, -21), dur=1.2)


@sound("swing_pass", 2, level=-31, near=1.4, far=22)
def _(r, i): return mix((unit(shaped(.24, r, [(40, 0), (110, -1), (300, -9), (1200, -18)]) * hump(.24, .4)), 0, 0), (unit(body("door", r).hit(6)), .09, -9), (creak(.4, 44, bar("steel", .5, .003, r, .3, 6, 7000), r, .4, amp=hump(.4, .4)), .02, -15), dur=.5)


P20 = 20.0
@sound("bed_kitchen", level=-35, cat="amb", near=1, far=60, loop=True, kbps=64)
def _(r, i):  # a tiled white room at night: a lamp that sings a little, water in the pipes, weather far behind the glass
    air = diffuse(P20, r, [(20, -18), (55, -7), (100, -4), (200, -3), (500, -8), (1300, -15), (3000, -23), (7000, -36), (14000, -58)], loop=True) * db(1.1 * wander(P20, r, .3, loop=True))[:, None]
    t = np.arange(N(P20)) / SR; sing = sum(10 ** (g / 20) * np.sin(2 * np.pi * f * t + 1.7 * k) for k, (f, g) in enumerate(((100, -6), (300, -9), (900, -14), (4200, -22), (4205, -23)))) * (1 + .3 * wander(P20, r, .8, loop=True)); pipe = Body(np.array([210, 545, 1090, 1840]), np.array([.10, .08, .05, .03]), [0, -4, -8, -12]); L = [(far(unit(pipe.vary(r).hit(.7)), 9), a, -8 * r.uniform()) for a in (3.2, 3.9, 11.4, 12.0, 12.4, 17.8)]
    return loopable(mix((air, 0, 0), (pan(unit(sing), .1), 0, -26), (pan(foldloop(inroom(mix(*L, dur=P20), "kitchen", -4), N(P20)), -.4), 0, -27)), circular=True)


@sound("ki_ink", level=-26, near=1, far=18)
def _(r, i):  # ink that leaves paper: a wet breath backwards, and glass that sings when a finger goes round it
    d = 4.4; t = T(d); w = (noise(d, r, -2, 500, 7000) * hump(d, .75, 1.4) * db(6 * wander(d, r, 9)))[: N(d)]; g = sum(a * np.sin(2 * np.pi * np.cumsum(f * (1 + .004 * wander(d, r, 3)[: len(t)])) / SR) for f, a in ((587.3, 1), (622.3, .7), (1174, .25), (880, .4)))[: len(t)] * hump(d, .6, 1.6)[: len(t)]
    return mix((unit(lp(w, 5200)), 0, -6), (unit(g), 0, -5), (scatter(d, 14 * hump(d, .6), [unit(drop(r, .25)) for _ in range(8)], r, 1.6), 0, -9), dur=d)


@sound("ki_tunnel", level=-29, near=1.2, far=22)
def _(r, i):  # behind the smallest door: wind in a long wooden throat, and very far away the chime of an airport
    d = 9.0; w = sweep(noise(d, r, -3, 60, 2500), [(0, 240), (3, 520), (6, 300), (d, 260)], 5, "bp") * env([(0, 0), (1.5, 1), (7, .8), (d, 0)], d); low = shaped(d, r, [(30, -6), (55, 0), (110, -6), (300, -20)]) * env([(0, 0), (1, 1), (7.5, .8), (d, 0)], d)
    def bell(f, L=1.8): t = T(L); return sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .3), (3, .12))) * decay(L, L * .9, .01)
    ch = inroom(speaker(mix((bell(587.3), 0, 0), (bell(466.2), .62, 0), (bell(349.2, 2.4), 1.24, 0)), "radio", r=r), "hall", 3, -10); return mix((unit(w), 0, -3), (unit(low), 0, 0), (lp(unit(ch), 1500), 3.0, -9), dur=d)


@sound("jar_roll", level=-24, near=1.2, far=20, hot=5)
def _(r, i):  # a full jar rolls over tiles, then over wood, slower and slower, and rocks once
    D = 3.5; t = np.arange(N(D)) / SR; k = np.clip(1 - t / 3.1, 0, 1) ** 1.7; wood = np.clip((t - .75) / .12, 0, 1); g = [unit(jarglass(r).vary(r).hit(r.uniform(.08, .2))) for _ in range(5)]; w = [unit(body("floorboard", r).hit(r.uniform(.2, .5))) for _ in range(4)]
    rum = unit(shaped(D, r, [(50, -8), (140, 0), (420, -7), (1500, -15)])) * k ** .8 * (1 + .5 * np.sin(2 * np.pi * np.cumsum(5.2 * k + .2) / SR)); hiss = unit(shaped(D, r, [(700, -10), (2300, 0), (5200, -5), (9000, -16)])) * k ** 1.4 * (1 - .75 * wood)
    seams = scatter(D, 34 * k * (1 - wood) + .01, g, r, 1.1); boards = scatter(D, 9 * k * wood + .01, w, r, 1.2); rock = mix((unit(jarglass(r).hit(.15)), 3.02, -9), (unit(jarglass(r).hit(.12)), 3.22, -15), (slosh(r, .6, .6), 2.75, -8), dur=D)
    return lp(mix((rum, 0, 0), (hiss, 0, -27), (unit(lp(seams, 3800)), 0, -8), (unit(boards), 0, -5), (rock, 0, -6), dur=D + .3), 6000)


@sound("ki_scream", level=-13, near=1.8, far=50, cat="scare", hot=7)
def _(r, i):  # a man screams, a small door shuts on it, and he goes on screaming behind it, further and further down a corridor
    d = 2.6; t = np.arange(N(d)) / SR; f = 392 * np.interp(t, [0, .06, .22, .5, 1.2, 2.6], [.62, 1.0, 1.13, 1.10, 1.02, .70]) * (1 + .022 * wander(d, r, 13)[: len(t)]); ph = 2 * np.pi * np.cumsum(f) / SR; rough = 1 + .55 * np.sin(ph * .5) + .30 * np.sin(ph * .25 + 1)
    x = rough * sum(np.sin(ph * k + r.uniform(0, 6)) / k ** .55 for k in range(1, 22)) + 2.2 * noise(d, r, 0, 1200, 9000)[: len(t)]; y = sum(10 ** (g / 20) * bp(x, c * .84, c * 1.18) for c, g in ((860, 0), (1320, -2), (2750, -5), (3650, -8), (5100, -14))); y = sat(unit(y) * env([(0, 0), (.03, 1), (.6, 1), (2.0, .7), (d, 0)], d), 2.2); n = N(.66); out = np.zeros(len(y)); out[:n] = y[:n] * env([(0, 1), (.63, 1), (.66, 0)], .66)
    far_ = inroom(lp(y, 620) * np.where(np.arange(len(y)) >= n, 1, 0) * db(-6 - 11 * np.clip((t - .66) / 1.9, 0, 1)), "hall", 3, -2); shut = mix((unit(body("door", r).hit(4)), 0, 0), (boom(r, 70, .16), 0, -3), (unit(bar("steel", .12, .006, r, .2, 40, 9000).hit(.3)), .01, -10)); return mix((out, 0, 0), (shut, .645, -3), (unit(far_), 0, -9), dur=3.4)


def memory(x, wet=1): return lp(inroom(unit(x), "hall", wet, -4), 5200)                              # heard from very far inside the head


@sound("ki_mem_0", level=-26, near=1, far=16)
def _(r, i):  # a bicycle bell, twice, and a free wheel
    def ring(k): b = Body(np.array([1, 2.74, 5.1, 7.9]) * 1980 * k, np.array([1.1, .7, .4, .2]), [0, -4, -9, -15]); return mix(*[(b.hit(.12), .034 * q, -.6 * q) for q in range(9)])
    tk = [(bar("steel", .05, .002, r, .2, 60, 12000).hit(.08), 1.35 + sum(.050 * 1.035 ** z for z in range(q)), -13 - .35 * q) for q in range(26)]; return memory(mix((unit(ring(1)), 0, 0), (unit(ring(1.004)), .52, -2), *tk, dur=4.4))


@sound("ki_mem_1", level=-26, near=1, far=16)
def _(r, i):  # the brass disc in the school yard, and a yard full of children for one moment
    g = Body(np.array([1, 1.52, 2.08, 2.74, 3.41, 4.6]) * 410, np.array([2.4, 1.9, 1.4, 1.0, .7, .5]), [0, -1, -3, -5, -8, -12]); return memory(mix(*[(unit(g.vary(r).hit(.35)), t, v) for t, v in ((0, 0), (.42, -1), (.84, 0), (1.26, -2), (1.62, -1), (1.98, -3))], dur=5.0), 0)


@sound("ki_mem_2", level=-28, near=1, far=16)
def _(r, i):  # anklets that come nearer, stop, and turn round
    P = [unit(Body(np.array([1, 1.9, 2.9]) * r.uniform(3600, 6200), np.array([.12, .08, .05]), [0, -4, -8]).hit(.06)) for _ in range(14)]; L = []
    for k, t in enumerate((0, .55, 1.08, 1.60, 2.10, 3.3, 3.75)): L.append((scatter(.34, env([(0, 260), (.05, 90), (.34, 4)], .34), P, r, 1.5), t, -8 + 1.4 * min(k, 5)))
    return memory(mix(*L, dur=4.6), 0)


@sound("ki_mem_3", level=-27, near=1, far=16)
def _(r, i):  # the first cry
    def cry(d, f0):
        t = T(d); f = f0 * np.interp(t / d, [0, .12, .5, .85, 1], [.82, 1.12, 1.06, .98, .74]) * (1 + .012 * wander(d, r, 11)[: len(t)] + .006 * np.sin(2 * np.pi * 7 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; x = sum(np.sin(ph * k) / k ** .7 for k in range(1, 18)) + .25 * noise(d, r, 0, 900, 9000)[: len(t)]
        y = sum(10 ** (g / 20) * bp(x, c * .86, c * 1.16) for c, g in ((1050, 0), (2100, -4), (3500, -7), (5200, -12))); return unit(sat(y, 1.5) * env([(0, 0), (.07, 1), (d * .7, .85), (d, 0)], d))
    return memory(mix((cry(.85, 430), 0, -1), (breath(.28, r, "in", .7, 1), .88, -13), (cry(1.15, 455), 1.12, 0), (breath(.28, r, "in", .7, 1), 2.3, -14), (cry(.7, 415), 2.56, -4), dur=4.6), 0)


@sound("ki_mem_4", level=-28, near=1, far=16)
def _(r, i):  # an office at night: a typewriter, the bell at the end of the line, the carriage
    k = [unit(plate("steel", .06, .03, .0015, r, (r.uniform(.1, .4), .3), 60, 9000, 60).hit(.2)) for _ in range(6)]; L = []; t = 0
    for q in range(17): L += [(k[q % 6], t, -4 * r.uniform()), (boom(r, 150, .03), t, -8)]; t += r.choice([.11, .13, .16, .30], p=[.4, .3, .2, .1])
    b = Body(np.array([1, 2.7, 5.2]) * 2350, np.array([.9, .5, .2]), [0, -6, -12]); return memory(mix(*L, (unit(b.hit(.1)), t + .08, -3), (scatter(.42, 60, k, r, 1.2), t + .55, -8), (k[0], t + .99, -1), dur=t + 2.4), -2)


@sound("ki_mem_5", level=-27, near=1, far=16)
def _(r, i):  # a stick and two slippers on marble. The last tap does not come
    w = body("marble", r) if True else None; st = bar("oak", .85, .024, r, .02, 30, 5000); L = []
    for q, t in enumerate((0, 1.18, 2.42)): L += [(unit(st.hit(.4)), t, 0), (unit(w.hit(.6)), t, -5), (scrape(.34, hump(.34, .4), w, r, 700, 3400, .5), t + .40, -9), (scrape(.30, hump(.30, .4), w, r, 700, 3400, .5), t + .78, -11)]
    return memory(mix(*L, dur=5.2), 0)


if __name__ == "__main__":
    main("kitchen")
