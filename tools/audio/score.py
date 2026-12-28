#!/usr/bin/env python
"""Music of "2:15 AM". Most of the time there is none: only a very low hum (score_low). Heartbeat tempo: 54 bpm, fights 108.
One tune, a lullaby in D (Bhairavi: S r g m P d n). It is heard for the first time in the fight of Loop 4, when he can win.
Every loop of one tempo has the same length, so the layers can be faded in and out over each other."""
from lib import *
from scipy.signal import oaconvolve

SCALE = dict(S=0, r=1, g=3, m=5, P=7, d=8, n=10)
D3 = 146.832
LULL = "S1.5 g.5 m2 P3 d1 P1 m1 g1.5 m.5 r3 S1 S1.5 g.5 m2 P2 n1 d1 P1 m.5 g.5 r2 S4"
HOPE = "P1.5 n.5 S'2 r'1 S'3 n1 d1 P1.5 d.5 P4 m1.5 P.5 d2 P1 m1 g2 r2 g1 r1 S4"
ROOTS = [0, 0, 0, 1, 0, 3, 10, 0, 3, 5, 3, 0, 5, 8, 1, 0]
TRI = {0: (0, 3, 7), 1: (1, 5, 8), 3: (3, 7, 10), 5: (5, 8, 12), 8: (8, 12, 15), 10: (10, 13, 17)}


def notes(s, t0=0.0):
    o = []; t = t0
    for w in s.split():
        k = 1 if w[1] != "'" else 2; ln = float(w[k:]); o.append((t, ln, SCALE[w[0]] + (12 if k == 2 else 0))); t += ln
    return o


hz = lambda st, oct=0: D3 * 2 ** (st / 12 + oct)


def saw(f, dur, r, vib=.0035, rate=5.4, soft=1.0, drift=.0015):
    """one bowed string: band limited saw, vibrato that comes in late, slow drift"""
    n = N(dur); t = np.arange(n) / SR; K = max(3, int(min(60, 15000 / f))); k = np.arange(1, K + 1); a = k ** -(1.0 * soft); x = np.linspace(0, 1, 4097); tab = (np.sin(2 * np.pi * x[:, None] * k + .3 * r.standard_normal(K)) * a).sum(1)
    v = vib * np.clip((t - .18) / .5, 0, 1) * np.sin(2 * np.pi * rate * r.uniform(.93, 1.07) * t + r.uniform(0, 6)); q = f * np.exp(r.normal(0, .0016) + v + drift * wander(dur, r, 1.3)[:n]); ph = np.cumsum(q) / SR + r.random(); return np.interp(ph % 1.0, x, tab)


VIOLA = [(60, -20), (180, -4), (290, 3), (450, 1), (700, -3), (1000, 2), (1600, -2), (2800, 2), (4200, -7), (7000, -20), (12000, -40)]
CELLO = [(40, -10), (90, 1), (180, 3), (300, 0), (600, -3), (1100, -1), (2000, -6), (3200, -9), (6000, -26), (12000, -46)]


def bowed(f, dur, r, n=5, at=.12, rel=.25, tone=VIOLA, spread=.6, vib=.0035, noise_=-30, bend=None):
    d = dur + rel; L = []
    for i in range(n):
        x = saw(f, d, r, vib) * env([(0, 0), (at * r.uniform(.8, 1.3), 1), (dur, .86), (d, 0)], d, "cos"); L.append(pan(x, spread * (2 * (i + .5) / n - 1)))
    y = sum(L) / n ** .5; hiss = noise(d, r, -2, 1500, 6500) * env([(0, 0), (.03, 1), (.2, .5), (dur, .4), (d, 0)], d); y = y + pan(hiss, 0) * db(noise_) * 4; return np.stack([eq(y[:, c], tone) for c in (0, 1)], 1)


def piano(f, dur, r, v=.6):
    """old upright with felt: stiff strings, two or three per note a little apart, knock of the hammer"""
    n = N(dur); t = np.arange(n) / SR; B = 3.2e-4 * (f / 150) ** .6; K = int(min(26, 7000 / f)); o = np.zeros((n, 2))
    for k in range(1, K + 1):
        fk = k * f * np.sqrt(1 + B * k * k); a = np.exp(-k * (1.15 - .75 * v)) * abs(np.sin(np.pi * k * .118)) + .0002; T6 = 7.5 * (150 / f) ** .45 / (1 + .16 * k)
        for j in (-1, 1): d = 2 ** (j * r.uniform(.6, 1.7) / 1200); s = np.sin(2 * np.pi * fk * d * t + r.uniform(0, .5)); e = .75 * np.exp(-6.9 * t / (T6 * .45)) + .25 * np.exp(-6.9 * t / (T6 * 1.4)); o += pan(s * e * a, j * .35 + .15)
    kn = lp(noise(.05, r, -3), 700) * decay(.05, .03); o[: len(kn)] += kn[:, None] * .10 * v; return o * np.clip(t / .003, 0, 1)[:, None] * env([(0, 1), (dur - .3, 1), (dur, 0)], dur, 0)[:n, None]


_ir = {}


def hall_(x, n, wet=-9, t60=2.6, bright=3800):
    """big dark room, and everything that hangs over the end of the loop comes back at the start"""
    k = (t60, bright)
    if k not in _ir: r = rng("score ir", int(t60 * 10)); h = diffuse(t60 * 1.15, r, [(30, -10), (120, 0), (500, 0), (2000, -5), (bright, -14), (9000, -40)]); t = np.arange(len(h)) / SR; h = h * (np.exp(-6.9 * t / t60) * np.clip(t / .018, 0, 1))[:, None]; _ir[k] = h / np.sqrt((h ** 2).sum(0))
    if x.ndim == 1: x = pan(x, 0)
    w = np.stack([oaconvolve(x[:, c], _ir[k][:, c]) for c in (0, 1)], 1); m = max(len(w), len(x)); return foldloop(fit(x, m) + fit(w, m) * db(wet), n)


def put(buf, x, t, g=0.0):
    i = N(t) if t > 0 else 0; x = pan(x, 0) if x.ndim == 1 else x; m = min(len(x), len(buf) - i); buf[i:i + m] += x[:m] * db(g)


def drum(r, f=62, v=1.0, t60=.55, slap=.4):
    """big skin drum: the pitch falls after the hit, wooden shell, stick"""
    d = t60 * 1.6 + .1; t = T(d); q = f * (1 + .55 * v * np.exp(-t / .022) + .10 * np.exp(-t / .12)); ph = 2 * np.pi * np.cumsum(q) / SR; x = np.sin(ph) * decay(d, t60, .002) + .42 * np.sin(1.593 * ph + 1) * decay(d, t60 * .42) + .22 * np.sin(2.136 * ph) * decay(d, t60 * .30) + .12 * np.sin(2.65 * ph + 2) * decay(d, t60 * .22); s = bp(noise(.09, r), 700, 3800) * decay(.09, .035) * slap * v * 3; return sat(mix((x, 0, 0), (s, 0, -8)) * (.5 + .5 * v), 1.2)


def ring(r, f=310, v=1.0):
    """thin side of the drum: a clear short tone"""
    d = .34; x = sum(np.sin(2 * np.pi * f * m * T(d) + r.uniform(0, 6)) * decay(d, q) * g for m, q, g in ((1, .26, 1), (2.01, .20, .7), (3.02, .13, .45), (4.05, .08, .22))); return mix((x * .6, 0, 0), (hp(noise(.03, r), 1800) * decay(.03, .012) * 1.4, 0, -6)) * v


def low(n, r):
    """the house hums: D1, a beating fifth, air. Repeats without a seam"""
    d = n / SR; t = np.arange(n) / SR; w = lambda f: round(f * d) / d; y = np.zeros((n, 2))
    for f, g, p in ((36.708, 0, 0), (36.92, -3, .3), (73.416, -7, -.4), (73.75, -10, .5), (55.06, -13, 0), (110.2, -21, -.6), (146.8, -27, .6), (155.6, -33, -.3)): y += pan(np.sin(2 * np.pi * w(f) * t + r.uniform(0, 6)) * db(g + 4 * wander(d, r, .16, loop=True)[:n]), p)
    return y + diffuse(d, r, [(20, -10), (60, -6), (140, -14), (400, -30), (1500, -46), (8000, -80)], loop=True)[:n] * .5


BAR = 60 / 108 * 4
L16 = 16 * BAR


@sound("score_low", level=-41, cat="music", near=1, far=99, loop=True, kbps=64)
def _(r, i): return loopable(low(N(L16), r), circular=True)


@sound("score_near", level=-31, cat="music", near=1, far=99, loop=True, kbps=80)
def _(r, i):
    """he is close: a cluster of thin high strings that slides, bowed iron, and a heartbeat under it"""
    n = N(L16); b = np.zeros((n + N(6), 2))
    for k, (a, st) in enumerate(((0, 13), (0, 14.35), (4.6, 12.4), (9.2, 15.1), (13.8, 13.7), (18.4, 12.0), (23.0, 14.6), (27.6, 13.2))):
        d = 7.4; x = saw(hz(st, 1), d, r, .006, 6.3, 1.5) * env([(0, 0), (d * .5, 1), (d, 0)], d, "cos") * (1 + .35 * np.sin(2 * np.pi * 11 * T(d))); put(b, pan(eq(x, [(200, -30), (900, -6), (2500, 0), (5000, -8), (9000, -30)]), r.uniform(-.8, .8)), a % L16, -15)
    for a in np.arange(0, L16 - .1, L16 / 4): put(b, pan(squeal_(r), r.uniform(-.6, .6)), a + r.uniform(1, 5), -21)
    for h in range(32): put(b, drum(r, 47, .55, .30, .05), h * L16 / 32, -4 - 2 * (h % 4 > 1)); put(b, drum(r, 58, .35, .20, .04), h * L16 / 32 + .26, -9)
    return loopable(hall_(b, n, -5, 3.4, 5200), circular=True)


def squeal_(r):
    """a bow drawn over a rusted iron rod"""
    d = r.uniform(3, 4.2); f = r.uniform(420, 640); t = T(d); q = 1 + .012 * wander(d, r, 2); ph = 2 * np.pi * np.cumsum(f * q) / SR; x = sum(np.sin(m * ph + r.uniform(0, 6)) * g * (.6 + .4 * wander(d, r, 9)) for m, g in ((1, 1), (2.76, .5), (5.4, .22))); return x * hump(d, .55, 2)


@sound("score_fight_a", level=-24, cat="music", near=1, far=99, loop=True, kbps=112)
def _(r, i):
    """drums: his heartbeat has become the beat"""
    n = N(L16); b = np.zeros((n + N(6), 2)); e = BAR / 8
    P1 = "x..x..x.", "x..x.x..", "x..x..x.", "x.xx.xx."; P2 = ".oo.oo.o", ".o.ooo.o", ".oo.oo.o", ".oo.o.oo"
    for q in range(16):
        k = q % 4; t0 = q * BAR; fill = q in (7, 15)
        for j in range(8):
            u = t0 + j * e + r.normal(0, .004)
            if P1[k][j] == "x": put(b, drum(r, 58 if j == 0 else 66, 1.0 if j == 0 else .78, .52 if j == 0 else .38, .5), max(u, 0), -1 if j == 0 else -4)
            if P2[k][j] == "o" and q >= 2: put(b, pan(ring(r, 305 * r.uniform(.985, 1.015), r.uniform(.55, 1) * (1.0 if j in (2, 5) else .7)), .35), max(u, 0), -11)
            if fill and j >= 4:
                for z in (0, .5): put(b, pan(drum(r, 78 + 9 * j, .7, .22, .8), -.5 + .14 * j), u + z * e, -7 + j * .5)
        if q % 4 == 0: put(b, drum(r, 41, 1.0, 1.25, .25), t0, 2); put(b, pan(plate("iron", .8, .5, .006, r, edges="free", hold=3).vary(r).hit(.25), -.4), t0, -17)
        put(b, bp(noise(e * 2, r), 90, 420) * hump(e * 2, .9, 3), t0 + 6 * e, -22)
    lo = low(n, r); return loopable(hall_(b, n, -12, 1.9, 4200) + lo * db(-10), circular=True)


@sound("score_fight_b", level=-26, cat="music", near=1, far=99, loop=True, kbps=112)
def _(r, i):
    """low strings that push, a horn-like swell every four bars"""
    n = N(L16); b = np.zeros((n + N(6), 2)); e = BAR / 8; PAT = (0, 0, 2, 0, 0, 1, 0, 2); ACC = (1, .5, .65, .9, .5, .65, .95, .6)
    for q in range(16):
        c = TRI[ROOTS[q]]; base = c[0] if c[0] <= 5 else c[0] - 12
        for j in range(8): st = base + (c[PAT[j]] - c[0]); put(b, bowed(hz(st, -1), e * .62, r, 4, .018, .10, CELLO, .5, 0, -22) * ACC[j], q * BAR + j * e, -6)
        put(b, bowed(hz(base, -2), BAR * .96, r, 3, .10, .2, CELLO, .2, .001, -40), q * BAR, -9)
        for st in c[1:]: put(b, bowed(hz(st, 0), BAR * .98, r, 4, .5, .5, VIOLA, .9, .003, -34), q * BAR, -17)
    for q in (2, 6, 10, 14):
        d = BAR * 2; f = hz(TRI[ROOTS[q]][0] - (12 if ROOTS[q] > 5 else 0), -1); x = sum(saw(f * m, d, r, .001, soft=1.1) for m in (1, 1.003, .5)); u = np.linspace(0, 1, len(x)); x = lp(x, 260) * (1 - u) ** .5 + lp(x, 1500) * u ** 1.5; put(b, sat(x * hump(d, .82, 2) * .4, 1.6), q * BAR, -9)
    return loopable(hall_(b, n, -10, 2.2, 4200), circular=True)


@sound("score_fight_c", level=-22, cat="music", near=1, far=99, loop=True, kbps=128)
def _(r, i):
    """the tune: violins, the same an octave lower, women far behind them"""
    n = N(L16); b = np.zeros((n + N(6), 2)); q = BAR / 4
    for t, ln, st in notes(LULL + " " + HOPE):
        d = ln * q * .97; put(b, bowed(hz(st, 1), d, r, 7, .09, .22, VIOLA, .7, .0042, -30), t * q, -5); put(b, bowed(hz(st, 0), d, r, 5, .10, .22, CELLO, .4, .0035, -34), t * q, -7)
        if t >= 32: put(b, bowed(hz(st, 2), d, r, 4, .12, .25, VIOLA, .9, .0045, -30), t * q, -15)
        v = sum(saw(hz(st, 1) * k, d + .5, r, .007, 5.1, 1.15) for k in (1, 1.004, .996)); v = formants(v, [860, 1330, 2850, 3900], [110, 130, 190, 260], [0, -5, -17, -24], -30) * env([(0, 0), (.22, 1), (d, .9), (d + .5, 0)], d + .5, "cos"); put(b, unit(v), t * q, -17)
    return loopable(hall_(b, n, -7, 2.8, 4600), circular=True)


@sound("score_title", level=-29, cat="music", near=1, far=99, loop=True, kbps=96)
def _(r, i):
    """the lullaby on an old piano, very slowly, then a long time nothing"""
    q = 60 / 54; L = 64 * q; n = N(L); b = np.zeros((n + N(9), 2)); BASS = ((0, 0), (4, 7), (8, 0), (12, 1), (16, 0), (20, 3), (24, -2), (28, 0))
    for t, ln, st in notes(LULL): put(b, piano(hz(st, 1), min(ln * q + 3.2, 7.5), r, .34 + .10 * r.random()), t * q + r.uniform(0, .035), -3)
    for t, st in BASS: put(b, piano(hz(st, -1), 6.5, r, .30), t * q + r.uniform(0, .03), -8); put(b, piano(hz(TRI[ROOTS[t // 4]][1] % 12, 0), 5, r, .22), t * q + q * 1.02, -13)
    for t, ln, st in ((36, 2, 7), (38, 4, 8), (48, 1.5, 0), (49.5, .5, 3), (50, 4, 6.55)): put(b, piano(hz(st, 1), 7, r, .26), t * q, -8)      # it remembers the start of the tune once more, and the last note is wrong
    for a in (30, 44, 56): x = bowed(hz(12.0, 1), 9, r, 3, 4.0, 4.5, VIOLA, .8, .002, -36); put(b, x, a * q, -27)
    return loopable(hall_(b, n, -6, 3.6, 4200) + np.tile(low(n, r), 1) * db(-13), circular=True)


if __name__ == "__main__": main("score")
