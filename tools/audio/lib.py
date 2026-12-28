#!/usr/bin/env python
"""Shared sound synthesis for "2:15 AM". numpy + scipy, 44.1 kHz float. Owner: agent I2 (names here stay stable).

    . /tmp/claude-0/s/544605272764/scratchpad/venv/bin/activate

RULES OF THE LIBRARY
  * seconds, Hz, dB. A decay is always T60 (seconds until the ring is 60 dB down).
  * mono = array (n,), stereo = array (n, 2). Every generator returns a peak of about 1 (noise: rms 0.25),
    so you balance layers with the dB value in mix().
  * r = random generator, r = rng("my_id", variant). Same key = same sound. Never call np.random directly.
  * "curve" arguments take a number, an array (stretched over the sound) or points [(seconds, value), ...].
  * Keep files dry, the game adds the room. Use inroom() / far() only for things that are far away inside the file.
  * Physical first: a body (plate, bar, body("door")) + a force (hit, creak, scrape, scatter). Real sizes in metres
    give the right pitch and ring by themselves. Then add noise layers, small irregularities, and check with sheet().

EXAMPLE (tools/audio/myfamily.py)
    from lib import *
    @sound("latch", n=2, level=-26, near=1, far=14)          # level = loudness in the game at distance `near`, in LUFS
    def latch(r, i):
        b = body("latch", r)
        return mix(b.hit(.12), (b.vary(r).hit(.2), .021 + .004 * i, -5), (rustle(.25, hump(.25), r), 0, -24))
    if __name__ == "__main__": main("myfamily")               # writes public/a/myfamily.json + mp3 files

    tools/slot python tools/audio/myfamily.py                 # all sounds
    tools/slot python tools/audio/myfamily.py 'la*' --sheet /tmp/.../look.png     # some of them, and a picture
    Without the decorator: family("myfamily"); save("latch", [x1, x2], level=-26, near=1, far=14, cat="sfx")

INDEX
  basics     rng N T db todb pk rms unit fit ctl curve env hump decay fade mix cat pan
  noise      noise shaped diffuse(stereo) wander dust impulses
  filters    lp hp bp peq loshelf hishelf eq tilt tv sweep reson formants
  modal      modes Body plate bar cavity body   (Body: .hit .ring .ir .vary .damp .tune .tone, bodies add with +)
  string     pluck
  friction   slips creak squeal scrape tear
  grains     pool scatter
  cloth      rustle
  water      bubble drop splash squelch
  breath     breath smack
  space      room inroom far through speaker
  change     vary pitch warp sat limit crush
  loops      loopable foldloop circ
  level      loud norm
  files      family save load sheet check sound main
"""
import argparse, fcntl, fnmatch, json, subprocess, sys, time, zlib
from pathlib import Path
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy import signal as sg
from scipy.fft import irfft, next_fast_len, rfft, rfftfreq
from scipy.interpolate import CubicSpline
from scipy.ndimage import minimum_filter1d

SR = 44100
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "public" / "a"
SOUND_C = 343.0
LN60 = 6.9078  # ln(1000)


# ------------------------------------------------------------------ basics
def rng(*key):
    """Random generator from any words or numbers. rng("st_wood", 3)"""
    return np.random.default_rng(zlib.crc32("|".join(map(str, key)).encode()))


def N(t):
    """Seconds to samples."""
    return max(1, int(round(t * SR)))


def T(dur):
    """Time axis in seconds."""
    return np.arange(N(dur)) / SR


def db(d):
    """dB to gain."""
    return 10.0 ** (np.asarray(d, float) / 20)


def todb(a):
    """Gain to dB."""
    return 20 * np.log10(np.maximum(np.abs(a), 1e-12))


def pk(x):
    return float(np.max(np.abs(x))) if len(x) else 0.0


def rms(x):
    return float(np.sqrt(np.mean(np.square(x)))) if len(x) else 0.0


def unit(x, p=1.0):
    """Scale to peak p."""
    m = pk(x)
    return x * (p / m) if m > 0 else x


def fit(x, n):
    """Cut or pad with zeros to n samples."""
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros((n - len(x),) + x.shape[1:])])


def ctl(v, n):
    """Control curve of n samples from a number, an array, a function of time, or points [(seconds, value), ...]."""
    if callable(v):
        return np.asarray(v(np.arange(n) / SR), float)
    a = np.asarray(v, float)
    if a.ndim == 0:
        return np.full(n, float(a))
    if a.ndim == 2:
        return np.interp(np.arange(n) / SR, a[:, 0], a[:, 1])
    if len(a) == n:
        return a
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(a)), a)


def curve(pts, f):
    """Tone curve [(Hz, dB), ...] read at frequencies f, straight lines on a log axis."""
    p = np.asarray(pts, float)
    return np.interp(np.log2(np.maximum(f, 1.0)), np.log2(p[:, 0]), p[:, 1])


def env(pts, dur=None, bend=3.0):
    """Envelope through [(t, v), ...]. bend 0 = straight lines, 3 = fast start and slow end like real decays, "cos" = smooth."""
    p = np.asarray(pts, float)
    n = N(dur if dur is not None else p[-1, 0])
    t = np.arange(n) / SR
    i = np.clip(np.searchsorted(p[:, 0], t, "right") - 1, 0, len(p) - 2)
    u = np.clip((t - p[i, 0]) / np.maximum(p[i + 1, 0] - p[i, 0], 1e-9), 0, 1)
    if bend == "cos":
        u = .5 - .5 * np.cos(np.pi * u)
    elif bend:
        u = (1 - np.exp(-bend * u)) / (1 - np.exp(-bend))
    return p[i, 1] + (p[i + 1, 1] - p[i, 1]) * u


def hump(dur, peak=0.4, power=1.6):
    """Rises from 0 to 1 at `peak` (0..1 of the length) and falls back to 0. Good for speed and air."""
    u = np.linspace(0, 1, N(dur))
    b, a = power, power * peak / (1 - peak)
    y = u ** a * (1 - u) ** b
    return y / y.max()


def decay(dur, t60, attack=0.0008):
    """Exponential decay with a tiny attack."""
    t = T(dur)
    return np.exp(-LN60 * t / t60) * (1 - np.exp(-t / max(attack / 3, 1e-5)))


def fade(x, a=0.002, b=0.01):
    """Smooth fade in over a seconds and out over b seconds."""
    x = np.array(x, float)
    for k, end in ((N(a) if a else 0, 0), (N(b) if b else 0, 1)):
        k = min(k, len(x))
        if k > 1:
            w = .5 - .5 * np.cos(np.pi * np.arange(k) / k)
            w = w[:, None] if x.ndim == 2 else w
            if end:
                x[-k:] *= w[::-1]
            else:
                x[:k] *= w
    return x


def mix(*layers, dur=None):
    """Sum. A layer is a signal or (signal, start_seconds, gain_dB). One stereo layer makes the result stereo."""
    L = [(l if isinstance(l, tuple) else (l,)) for l in layers if l is not None]
    L = [(np.asarray(l[0], float), N(l[1]) if len(l) > 1 and l[1] > 0 else 0, db(l[2]) if len(l) > 2 else 1.0) for l in L]
    n = N(dur) if dur else max(len(x) + s for x, s, _ in L)
    st = any(x.ndim == 2 for x, _, _ in L)
    y = np.zeros((n, 2) if st else n)
    for x, s, g in L:
        x = x[:max(0, n - s)]
        y[s:s + len(x)] += (x[:, None] if st and x.ndim == 1 else x) * g
    return y


def cat(*xs, gap=0.0):
    """One after another with a gap in seconds (negative gap = overlap)."""
    t, L = 0.0, []
    for x in xs:
        L.append((x, max(t, 0), 0))
        t += len(x) / SR + gap
    return mix(*L)


def pan(x, p):
    """Mono to stereo, p -1 left .. 1 right (number or curve), equal power."""
    a = (np.clip(ctl(p, len(x)), -1, 1) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * np.sqrt(2) * .7071


def _ch(fn):
    """Let a mono function also take stereo."""
    def g(x, *a, **k):
        x = np.asarray(x, float)
        return np.stack([fn(x[:, c], *a, **k) for c in range(2)], 1) if x.ndim == 2 else fn(x, *a, **k)
    g.__name__, g.__doc__ = fn.__name__, fn.__doc__
    return g


# ------------------------------------------------------------------ noise
def _spec_noise(n, r, gain, loop):
    m = n if loop else next_fast_len(n + 4096)
    f = rfftfreq(m, 1 / SR)
    X = (r.standard_normal(len(f)) + 1j * r.standard_normal(len(f))) * gain(f)
    X[f < 12] = 0
    x = irfft(X, m)[:n]
    return x * (.25 / max(rms(x), 1e-12))


def noise(dur, r, slope=0.0, lo=None, hi=None, loop=False):
    """Coloured noise, rms 0.25. slope in dB per octave: 0 white, -3 pink, -6 brown. lo/hi = soft band edges (12 dB/oct).
    loop=True gives noise that repeats without a seam."""
    def g(f):
        f = np.maximum(f, 1.0)
        a = (f / 1000) ** (slope / 6.0206)
        if lo:
            a = a / np.sqrt(1 + (lo / f) ** 4)
        if hi:
            a = a / np.sqrt(1 + (f / hi) ** 4)
        return a
    return _spec_noise(N(dur), r, g, loop)


def shaped(dur, r, pts, loop=False):
    """Noise with a drawn spectrum [(Hz, dB), ...] (dB per Hz of bandwidth, so pink = -3 dB per octave)."""
    return _spec_noise(N(dur), r, lambda f: db(curve(pts, f)), loop)


def diffuse(dur, r, pts, loop=False, width=1.0):
    """Stereo noise with a drawn spectrum that sits around the head like real air: lows in both ears, highs apart."""
    n = N(dur)
    def side(f):
        c = np.sinc(2 * f * .18 / SOUND_C)
        return np.sqrt((1 + c) / 2), np.sqrt(np.maximum(1 - c, 0) / 2) * width
    m = _spec_noise(n, r, lambda f: db(curve(pts, f)) * side(f)[0], loop)
    s = _spec_noise(n, r, lambda f: db(curve(pts, f)) * side(f)[1], loop)
    f = np.geomspace(30, 16000, 400)                    # put back the true level ratio of the two parts
    p = db(2 * curve(pts, f)) * f
    k = np.sqrt((p * side(f)[1] ** 2).sum() / (p * side(f)[0] ** 2).sum())
    y = np.stack([m + s * k, m - s * k], 1)
    return y * (.25 / rms(y))


def wander(dur, r, rate=1.0, lo=-1.0, hi=1.0, loop=False):
    """Smooth random curve that changes about `rate` times per second, between lo and hi. For irregular level, pitch, place."""
    n = N(dur)
    k = max(4, int(np.ceil(dur * rate)) + (0 if loop else 3))
    p = np.clip(r.standard_normal(k) * .55, -1, 1)
    if loop:
        y = CubicSpline(np.arange(k + 1), np.append(p, p[0]), bc_type="periodic")(np.arange(n) * k / n)
    else:
        y = CubicSpline(np.arange(k), p)(1 + np.arange(n) / SR * rate)
    return lo + (hi - lo) * (np.clip(y, -1, 1) + 1) / 2


def impulses(t, a, n, loop=False):
    """n samples with impulses at times t (seconds, between samples is fine) and sizes a."""
    y = np.zeros(n + 2)
    p = np.asarray(t, float) * SR
    if loop:
        p = p % n
    ok = (p >= 0) & (p < n)
    p, a = p[ok], np.broadcast_to(np.asarray(a, float), np.shape(t))[ok]
    i = p.astype(int)
    np.add.at(y, i, a * (1 - (p - i)))
    np.add.at(y, i + 1, a * (p - i))
    if loop:
        y[0] += y[n]
    return y[:n]


def times(dur, density, r):
    """Random event times. density = events per second (number or curve)."""
    n = N(dur)
    c = np.cumsum(np.maximum(ctl(density, n), 0)) / SR
    k = r.poisson(c[-1]) if c[-1] > 0 else 0
    return np.sort(np.interp(r.uniform(0, c[-1], k), c, np.arange(n) / SR)) if k else np.zeros(0)


def dust(dur, density, r, alpha=2.0, loop=False):
    """Random impulses: many tiny, few big (alpha up = fewer big ones). Raw material for crackle, static, fire, tearing."""
    t = times(dur, density, r)
    return impulses(t, r.uniform(0, 1, len(t)) ** alpha * r.choice([-1, 1], len(t)), N(dur), loop)


# ------------------------------------------------------------------ filters
def _sos(x, kind, f, o):
    f = np.clip(np.asarray(f, float), 5, SR * .49)
    return sg.sosfilt(sg.butter(o, f, kind, fs=SR, output="sos"), x, axis=0)


def lp(x, f, o=2):
    """Low pass, 6*o dB per octave."""
    return _sos(x, "lowpass", f, o)


def hp(x, f, o=2):
    return _sos(x, "highpass", f, o)


def bp(x, lo, hi, o=2):
    return _sos(x, "bandpass", [lo, hi], o)


def _rbj(x, kind, f, g, q):
    A, w = 10 ** (g / 40), 2 * np.pi * min(f, SR * .48) / SR
    c, al, s = np.cos(w), np.sin(w) / (2 * q), 2 * np.sqrt(A) * np.sin(w) / (2 * q)
    if kind == "pk":
        b, a = [1 + al * A, -2 * c, 1 - al * A], [1 + al / A, -2 * c, 1 - al / A]
    else:
        k = 1 if kind == "lo" else -1
        b = [A * ((A + 1) - k * (A - 1) * c + s), 2 * k * A * ((A - 1) - k * (A + 1) * c), A * ((A + 1) - k * (A - 1) * c - s)]
        a = [(A + 1) + k * (A - 1) * c + s, -2 * k * ((A - 1) + k * (A + 1) * c), (A + 1) + k * (A - 1) * c - s]
    return sg.lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0)


def peq(x, f, g, q=1.0):
    """Bell filter, g dB at f."""
    return _rbj(x, "pk", f, g, q)


def loshelf(x, f, g, q=.7):
    return _rbj(x, "lo", f, g, q)


def hishelf(x, f, g, q=.7):
    return _rbj(x, "hi", f, g, q)


def _minphase(mag):
    n = 2 * (len(mag) - 1)
    c = irfft(np.log(np.maximum(mag, 1e-6)), n)
    c[1:n // 2] *= 2
    c[n // 2 + 1:] = 0
    return irfft(np.exp(rfft(c)), n)


@_ch
def eq(x, pts):
    """Tone curve [(Hz, dB), ...], any shape. Keeps attacks sharp (minimum phase)."""
    return sg.oaconvolve(x, _minphase(db(curve(pts, rfftfreq(8192, 1 / SR)))))[:len(x)]


def tilt(x, slope, pivot=1000.0):
    """Turn the whole spectrum by `slope` dB per octave around pivot."""
    f = np.geomspace(20, 22000, 24)
    return eq(x, np.stack([f, np.clip(slope * np.log2(f / pivot), -60, 40)], 1))


def tv(x, gain, win=1024):
    """Filter that changes in time. gain(t, f) gets t (frames, 1) and f (1, bins) and returns gains (frames, bins)."""
    x = np.asarray(x, float)
    if x.ndim == 2:
        return np.stack([tv(x[:, c], gain, win) for c in range(2)], 1)
    hop, n = win // 4, len(x)
    w = np.sqrt(.5 - .5 * np.cos(2 * np.pi * np.arange(win) / win))
    xp = np.concatenate([np.zeros(win), x, np.zeros(2 * win)])
    fr = sliding_window_view(xp, win)[::hop] * w
    t = (np.arange(len(fr)) * hop - win / 2) / SR
    Y = irfft(rfft(fr, axis=1) * gain(t[:, None], rfftfreq(win, 1 / SR)[None, :]), win, axis=1) * w
    y = np.zeros(len(xp) + win)
    for k in range(4):
        b = Y[k::4].reshape(-1)
        y[k * hop:k * hop + len(b)] += b
    return y[win:win + n] / 2


def sweep(x, f, q=.8, kind="lp"):
    """Resonant filter with a moving frequency. f = curve in Hz. kind lp, hp or bp."""
    c = ctl(f, len(x))
    q = ctl(q, len(x))
    def g(t, fr):
        i = np.clip((t[:, 0] * SR).astype(int), 0, len(c) - 1)
        s = 1j * fr / np.maximum(c[i][:, None], 5)
        d = 1 + s / q[i][:, None] + s * s
        return np.abs({"lp": 1, "hp": s * s, "bp": s / q[i][:, None]}[kind] / d)
    return tv(x, g)


def reson(x, freqs, decays, gains=0.0):
    """Send x through parallel ringing resonators. freqs Hz, decays T60 s, gains dB. Result is rms matched to x."""
    f, d, g = np.broadcast_arrays(np.atleast_1d(np.asarray(freqs, float)), decays, gains)
    y = np.zeros(len(x))
    for fk, dk, gk in zip(f, d, g):
        R, w = np.exp(-LN60 / (dk * SR)), 2 * np.pi * fk / SR
        y += db(gk) * sg.lfilter([(1 - R) * 2 * np.sin(w)], [1, -2 * R * np.cos(w), R * R], x)
    return y * (rms(x) / max(rms(y), 1e-12))


def formants(x, F, B, G, skirt=-26.0):
    """Voice-like filter that can move. F, B, G: lists with one entry per formant (Hz, bandwidth Hz, dB), each a number or a curve.
    skirt = level between the peaks."""
    n = len(x)
    F, B, G = ([ctl(v, n) for v in L] for L in (F, B, G))
    def g(t, f):
        i = np.clip((t[:, 0] * SR).astype(int), 0, n - 1)
        p = np.full((len(i), f.shape[1]), db(2 * skirt))
        for a, b, c in zip(F, B, G):
            fc, bw = a[i][:, None], b[i][:, None]
            p = p + db(2 * c[i])[:, None] / (1 + ((f - fc) / (bw / 2)) ** 2)
        return np.sqrt(p)
    return tv(x, g)


# ------------------------------------------------------------------ modal synthesis
def _signs(k):
    return np.random.default_rng(1000 + k).choice([-1.0, 1.0], k)


def modes(freqs, decays, gains=0.0, dur=None, r=None, signs=None):
    """Sum of dying sine waves: the ring of a struck object. freqs Hz, decays T60 s, gains dB. r = random phases.
    signs = +1/-1 per mode (default a fixed mixed pattern, so the modes do not pile up into one spike).
    Peak is not normalised (use unit)."""
    f, d, g = (np.array(a, float) for a in np.broadcast_arrays(np.atleast_1d(np.asarray(freqs, float)), decays, gains))
    sg_ = _signs(len(f)) if signs is None else np.broadcast_to(np.asarray(signs, float), f.shape)
    ok = (f > 15) & (f < SR * .47)
    f, d, g = f[ok], d[ok], db(g[ok]) * sg_[ok]
    if not len(f):
        return np.zeros(N(dur or .002))
    n = N(dur if dur else min(8.0, d.max() * 1.05 + .004))
    y = np.zeros(n)
    ph = r.uniform(0, 2 * np.pi, len(f)) if r is not None else np.zeros(len(f))
    for fk, dk, gk, p in zip(f, d, g, ph):
        m = min(n, N(dk * 1.25))
        t = np.arange(m) / SR
        y[:m] += gk * np.exp(-LN60 / dk * t) * np.sin(2 * np.pi * fk * t + p)
    return y


def _pulse(ms):
    """Contact force: short = hard and bright, long = soft and dull."""
    k = max(2, int(round(ms * 1e-3 * SR)) + 1)
    p = np.abs(np.sin(np.pi * np.arange(k + 1) / k)) ** 1.5
    return p / p.sum()


class Body:
    """A thing that can ring: modes f (Hz), t60 (s), g (dB).
    .hit(ms) one blow, ms = contact time: metal on metal .05-.2, wood on wood .4-1, leather heel .6-1.5, rubber 3-8, flesh 6-15
    .ring(exc) any force signal (friction, grains, another sound) put into the body"""

    def __init__(self, f, t60, g=0.0, s=None):
        self.f, self.t60, self.g = (np.array(a, float) for a in np.broadcast_arrays(np.atleast_1d(np.asarray(f, float)), t60, g))
        self.s = _signs(len(self.f)) if s is None else np.array(s, float)

    def ir(self, dur=None):
        """Impulse response. Under its lowest mode a thing hardly moves air, so there the sound falls away."""
        y = modes(self.f, self.t60, self.g, dur, signs=self.s)
        return hp(y, max(20, .55 * self.f.min()), 2)

    def hit(self, ms=1.0, dur=None):
        return unit(sg.oaconvolve(self.ir(dur), _pulse(ms)))

    def ring(self, exc, tail=None):
        """Peak 1. Length = excitation + ring (or + tail seconds)."""
        y = sg.oaconvolve(exc, self.ir())
        return unit(y[:len(exc) + N(tail)] if tail is not None else y)

    def vary(self, r, df=.004, dg=3.0):
        """The same object touched at another place: gains move by dg dB, pitches hardly."""
        k = len(self.f)
        return Body(self.f * (1 + df * r.standard_normal(k)), self.t60 * np.exp(.12 * r.standard_normal(k)), self.g + dg * r.standard_normal(k),
                    self.s * r.choice([1, 1, 1, 1, -1], k))

    def damp(self, t60):
        """Held or leaning on something: no mode rings longer than t60."""
        return Body(self.f, 1 / (1 / self.t60 + 1 / t60), self.g, self.s)

    def tune(self, k):
        """Bigger (k < 1) or smaller (k > 1) object."""
        return Body(self.f * k, self.t60 / k, self.g, self.s)

    def tone(self, pts):
        return Body(self.f, self.t60, self.g + curve(pts, self.f), self.s)

    def __add__(self, o):
        return Body(np.append(self.f, o.f), np.append(self.t60, o.t60), np.append(self.g, o.g), np.append(self.s, o.s))


#       density kg/m3, stiffness along and across Pa, inner loss factor
MAT = dict(oak=(720, 12e9, 1.5e9, .017), pine=(480, 10e9, .7e9, .015), ply=(600, 8e9, 5e9, .02), glass=(2500, 70e9, 70e9, .003),
           iron=(7700, 170e9, 170e9, .0016), steel=(7800, 200e9, 200e9, .0007), brass=(8500, 100e9, 100e9, .0012),
           silver=(10300, 80e9, 80e9, .0011), tin=(7300, 60e9, 60e9, .003), marble=(2700, 52e9, 52e9, .004), stone=(2400, 30e9, 30e9, .01),
           plaster=(1050, 3.5e9, 3.5e9, .022), plastic=(1100, 2.4e9, 2.4e9, .035), leather=(950, .15e9, .15e9, .16),
           porcelain=(2400, 70e9, 70e9, .0025), bone=(1900, 17e9, 11e9, .03), ice=(917, 9e9, 9e9, .01))


def _t60(f, eta, hold):
    return LN60 / (np.pi * f * eta + hold)


def plate(mat, lx, ly, h, r=None, at=(.23, .31), hold=20.0, fmax=9000.0, n=160, edges="held"):
    """Body of a flat piece lx x ly x h metres (door, board, pane, slab, tray). at = where it is touched (0..1, 0..1; edge = small numbers).
    edges: "held" all round (window pane, wall panel), "free" (door, tray, loose slab), "ends" only the two ends are fixed (floor board, beam, shelf).
    hold = damping from hinges, nails, mortar, hands: 5 hangs free, 20-40 mounted, 80-200 lies on something."""
    rho, ex, ey, eta = MAT[mat]
    held = np.arange(1.0, 90)
    loose = np.concatenate([[0, .8, 1.506], np.arange(2.5, 88)])            # still, twisting, then bending waves
    m = (loose if edges == "free" else held)[:, None]
    k = (held if edges == "held" else loose)[None, :]
    c = np.pi / 2 * np.sqrt(h ** 2 / (12 * .91 * rho))
    f = c * np.sqrt(ex * (m / lx) ** 4 + 2 * .8 * np.sqrt(ex * ey) * (m * k / (lx * ly)) ** 2 + ey * (k / ly) ** 4)
    def shape(q, u, fr):
        return np.where(q == 0, .6, np.abs(np.cos(np.pi * q * u) if fr else np.sin(np.pi * q * u)))
    a = shape(m, at[0], edges == "free") * shape(k, at[1], edges != "held") + .03
    a = np.where((m + k <= .8), 0, a)                                      # moving as a whole does not ring
    f, a = f.ravel(), (a * np.ones_like(f)).ravel()
    ok = (f < fmax) & (f > 18) & (a > 0)
    f, a = f[ok], a[ok]
    fc = SOUND_C ** 2 / (1.8 * np.sqrt(np.sqrt(ex * ey) / rho) * h)       # below fc a plate radiates badly
    a = a * (np.minimum(1, f / fc) ** .9 + .04)
    if len(f) > n:                                                       # keep the strongest of each small band
        o = np.argsort(f)
        f, a = f[o], a[o]
        b = np.minimum((np.arange(len(f)) * n / len(f)).astype(int), n - 1)
        i = np.array([np.flatnonzero(b == q)[np.argmax(a[b == q])] for q in range(n) if (b == q).any()])
        f, a = f[i], a[i]
    if r is not None:
        f = f * (1 + .02 * r.standard_normal(len(f)))
        a = a * np.exp(.35 * r.standard_normal(len(a)))
    return Body(f, _t60(f, eta, hold), todb(a / a.max()))


def bar(mat, length, d, r=None, at=.13, hold=6.0, fmax=14000.0, round=True):
    """Body of a rod or strip (key, bolt, gate bar, needle, chair leg). d = thickness in metres."""
    rho, e, _, eta = MAT[mat]
    k = np.arange(1, 60)
    b = np.pi * (k + .5)
    f = b ** 2 / (2 * np.pi * length ** 2) * np.sqrt(e / rho) * d / (4 if round else np.sqrt(12))
    f = f / (1 + (b * d / length) ** 2 * .35)                             # thick rods: high modes come closer
    a = np.abs(np.cos(b * at)) + .05
    f, a = np.concatenate([f, f * 1.07]), np.concatenate([a, a * .7])       # two bending directions
    ok = f < fmax
    f, a = f[ok], a[ok]
    if not len(f):
        f, a = np.array([fmax * .9]), np.array([1.0])
    if r is not None:
        f, a = f * (1 + .015 * r.standard_normal(len(f))), a * np.exp(.4 * r.standard_normal(len(a)))
    a = a * np.minimum(1, (f / 700)) ** .5
    return Body(f, _t60(f, eta, hold), todb(a / a.max()))


def cavity(lx, ly, lz, t60=.12, n=40, r=None):
    """Body of the air inside a box or room (drawer, piano, wall gap, car)."""
    i = np.array([(a, b, c) for a in range(9) for b in range(9) for c in range(9) if a + b + c])
    f = SOUND_C / 2 * np.sqrt((i[:, 0] / lx) ** 2 + (i[:, 1] / ly) ** 2 + (i[:, 2] / lz) ** 2)
    f = np.sort(f)[:n]
    g = -6 * np.log2(f / f[0]) * .6
    if r is not None:
        g = g + 3 * r.standard_normal(len(f))
    return Body(f, t60 * (f[0] / f) ** .35, g)


_BODIES = {
    # wood
    "door": lambda r, a: plate("oak", 2.05, .86, .04, r, a or (.04, .12), 26, edges="free"),
    "door_big": lambda r, a: plate("oak", 2.7, .95, .065, r, a or (.05, .1), 18, n=220, edges="free"),
    "floorboard": lambda r, a: plate("oak", .45, .18, .022, r, a or (.27, .4), 60, edges="ends") + Body([78, 99, 131, 176, 247, 352, 498, 727, 1035], [.12, .11, .1, .09, .075, .06, .045, .032, .024], [-17, -14, -12, -6, -3, -1, 0, -2, -6]),
    "beam": lambda r, a: plate("oak", 4.2, .24, .2, r, a or (.07, .2), 45, 5000, edges="ends") + plate("oak", 2.6, .3, .03, r, (.12, .2), 55, 5000, 50, "ends"),
    "panel": lambda r, a: plate("oak", 1.9, .75, .018, r, a or (.1, .1), 40, 7000, edges="free"),
    "drawer": lambda r, a: plate("pine", .5, .42, .01, r, a or (.1, .2), 55) + cavity(.42, .4, .13, .06, 12, r),
    "chair": lambda r, a: bar("oak", .46, .034, r, a[0] if a else .04, 45) + plate("oak", .44, .42, .02, r, (.1, .1), 45, 6000, edges="free"),
    "bed": lambda r, a: bar("oak", 1.9, .06, r, a[0] if a else .05, 30, 5000) + plate("pine", 1.9, .12, .02, r, (.1, .2), 40, 5000, edges="ends"),
    "frame": lambda r, a: bar("oak", .9, .05, r, .1, 40) + plate("plaster", .6, .09, .02, r, (.2, .2), 70, edges="free"),
    # stone, wall
    "marble": lambda r, a: plate("marble", .6, .6, .02, r, a or (.4, .37), 230, 11000, 120),
    "stone": lambda r, a: plate("stone", .8, .5, .06, r, a or (.3, .4), 260, 9000),
    "plaster": lambda r, a: plate("plaster", .6, .5, .02, r, a or (.3, .3), 90, 7000),
    # glass, metal
    "pane": lambda r, a: plate("glass", .62, .48, .004, r, a or (.33, .4), 30, 12000),
    "window": lambda r, a: plate("glass", 1.4, 1.1, .006, r, a or (.33, .4), 18, 10000, 220),
    "tumbler": lambda r, a: plate("glass", .11, .1, .003, r, a or (.2, .3), 14, 15000, edges="free"),
    "tray": lambda r, a: plate("silver", .32, .3, .0016, r, a or (.09, .4), 9, 13000, 170, "free"),
    "hinge": lambda r, a: bar("iron", .16, .012, r, .1, 60) + plate("iron", .3, .06, .005, r, (.1, .3), 50, 11000, edges="free"),
    "gate": lambda r, a: bar("iron", 1.9, .018, r, a[0] if a else .06, 7, 9000) + bar("iron", 1.45, .024, r, .1, 9, 9000),
    "latch": lambda r, a: (bar("brass", .07, .009, r, .13, 130) + bar("steel", .055, .008, r, .2, 130) + plate("steel", .11, .07, .003, r, (.2, .3), 130, 13000, edges="free")
                           + plate("brass", .16, .045, .003, r, (.1, .3), 120, 13000, edges="free")).tone([(300, -14), (1000, -7), (2500, 0), (6000, 0), (13000, -7)]),
    "bolt": lambda r, a: bar("iron", .34, .022, r, .08, 40) + plate("iron", .22, .12, .006, r, (.1, .2), 60, 11000, edges="free"),
    "key": lambda r, a: (bar("brass", .062, .004, r, .16, 24, 15000) + bar("brass", .047, .0032, r, .2, 30, 15000) + bar("steel", .094, .0019, r, .11, 34, 15000) + plate("brass", .024, .021, .0024, r, (.1, .2), 40, 16000, edges="free")).tone([(700, -22), (1500, -14), (3000, 0), (9000, 2), (15000, -5)]),
    "link": lambda r, a: bar("iron", .085, .007, r, .2, 28, 15000),
    "tin": lambda r, a: plate("tin", .2, .13, .0006, r, a or (.2, .3), 25, 12000, edges="free"),
    "sheet": lambda r, a: plate("steel", 1.1, .8, .001, r, a or (.1, .2), 12, 9000, 260, "free"),
}


def body(name, r=None, at=None):
    """Ready made real objects: door door_big floorboard beam panel drawer chair bed frame | marble stone plaster | pane window
    tumbler tray hinge gate latch bolt key link tin sheet. r = small differences, at = (u, v) place of the touch."""
    return _BODIES[name](r, at)


# ------------------------------------------------------------------ string
def pluck(f, dur, r, bright=.5, t60=2.5, at=.17, stiff=0.0):
    """Karplus-Strong string. bright 0 dull .. 1 hard, at = place of the pluck, stiff > 0 = piano wire or spring."""
    n = N(dur)
    P = SR / f
    p = int(P - .5)
    fr = P - p - .5                                                       # tuning delay split between loop filter and allpass
    burst = r.uniform(-1, 1, p)
    burst = sg.lfilter([bright * .9 + .1], [1, -(1 - (bright * .9 + .1))], np.tile(burst, 2))[-p:]
    burst = burst - np.roll(burst, max(1, int(p * at)))
    x = np.zeros(n)
    x[:min(p, n)] = burst[:n]
    g = 10 ** (-3 * P / SR / t60)
    c = (1 - fr) / (1 + fr)
    b = [1.0, c]                                                          # y = x + g * avg * allpass * y[-p]
    a = np.zeros(p + 3)
    a[0], a[1] = 1, c
    ap = np.convolve([.5, .5], [c, 1])
    a[p:p + 3] -= g * ap
    y = sg.lfilter(b, a, x)
    if stiff:
        for _ in range(int(stiff * 20)):
            y = sg.lfilter([-.35, 1], [1, -.35], y)
    return unit(y - y.mean())


# ------------------------------------------------------------------ friction
def slips(dur, rate, r, rough=.2, memory=.5, beat=0.0):
    """Stick and slip: a spring is pulled, sticks, lets go. rate = slips per second (curve, follows the speed of the movement).
    rough = how uneven the grip is, memory = how slowly it changes, beat = strong/weak pairs. Returns times, sizes."""
    n = N(dur)
    ph = np.cumsum(np.maximum(ctl(rate, n), 0)) / SR
    k = int(ph[-1] * 1.5) + 12
    e = sg.lfilter([np.sqrt(1 - memory ** 2)], [1, -memory], r.standard_normal(k))
    th = np.exp(rough * e)
    if beat:
        th[::2] *= 1 + beat
        th[1::2] *= 1 - beat
    th /= th.mean()
    c = np.cumsum(th)
    m = int(np.searchsorted(c, ph[-1]))
    return np.interp(c[:m], ph, np.arange(n) / SR), th[:m]


def _slipforce(dur, t, a, ms, n):
    """Force pulses at 4x rate, fast rise and slower fall, brought back to SR."""
    q = 4
    y = np.zeros(n * q + 2)
    p = t * SR * q
    i = np.clip(p.astype(int), 0, n * q - 1)
    np.add.at(y, i, a * (1 - (p - i)))
    np.add.at(y, i + 1, a * (p - i))
    k = np.arange(max(8, int(ms * 1e-3 * SR * q * 7))) / (SR * q)
    s = ms * 1e-3
    h = np.exp(-k / s) - np.exp(-k / (s * .18))
    y = sg.oaconvolve(y, h / np.abs(h).sum())[:n * q]
    y = sg.resample_poly(y, 1, q)[:n]
    return np.append(np.diff(y), 0) + .15 * y


def creak(dur, rate, b, r, rough=.2, memory=.5, beat=0.0, slip=.3, amp=1.0, hiss=-34.0):
    """Creak of wood, hinge, rope, leather: single slips ring the body b. rate 5-40 = ticking and cracking, 40-200 = classic creak,
    200-400 = groan that starts to sing. slip = ms, smaller is brighter. amp = level curve. hiss = friction noise level dB."""
    n = N(dur)
    t, s = slips(dur, rate, r, rough, memory, beat)
    if not len(t):
        return np.zeros(n)
    f = _slipforce(dur, t, s ** 1.2, slip, n) * ctl(amp, n)
    f = unit(f)
    v = ctl(rate, n)
    h = noise(dur, r, -3, 400, 7000) * (v / max(v.max(), 1e-9)) * ctl(amp, n)
    return b.ring(f + h * db(hiss) * 4)


def squeal(dur, f, b, r, wobble=.012, amp=1.0, breaks=0.0, slip=.09):
    """Metal or wet rubber singing: slip-stick locked to a pitch f (Hz curve). wobble = pitch unrest, breaks 0..1 = how often it loses grip."""
    n = N(dur)
    f = ctl(f, n) * (1 + wobble * wander(dur, r, 9) + wobble * .5 * wander(dur, r, 41))
    a = ctl(amp, n)
    if breaks:
        g = wander(dur, r, 11)
        a = a * np.clip((g + 1.15 - breaks * 1.3) * 4, 0, 1)
    return creak(dur, f, b, r, .02, .9, .06, slip, a, -26)


def scrape(dur, speed, b, r, grit=2600.0, bright=5000.0, lump=.5):
    """Something heavy dragged: thousands of small contacts, their number, force and brightness follow speed (curve 0..1).
    b = body that is dragged (or None for the bare force). grit = contacts per second, lump = unevenness of the ground 0..1."""
    n = N(dur)
    v = np.clip(ctl(speed, n), 0, None)
    v = v * (1 + lump * .8 * wander(dur, r, 13)) * (1 + lump * .5 * wander(dur, r, 47))
    v = np.clip(v, 0, None)
    x = dust(dur, grit * v, r, 2.2) * 3 + noise(dur, r, -2, 120) * v * .5
    x = sweep(x, 250 + bright * np.minimum(v, 1.5), .7) * np.sqrt(v)
    return unit(x) if b is None else b.ring(unit(x))


def tear(dur, speed, r, kind="paper"):
    """Fibres breaking one after another. kind paper, wallpaper, canvas, cloth, skin. speed = curve 0..1."""
    per, lo, hi, t60, snap = dict(paper=(900, 1100, 11000, .003, .05), wallpaper=(420, 450, 7500, .005, .09), canvas=(330, 260, 5200, .008, .16),
                                  cloth=(480, 350, 6500, .005, .12), skin=(260, 180, 3200, .009, .3))[kind]
    n = N(dur)
    v = np.clip(ctl(speed, n), 0, None) * (1 + .7 * wander(dur, r, 17))
    v = np.clip(v, 0, None)
    t, s = slips(dur, per * v, r, .75, .3)
    x = impulses(t, s ** 1.6 * r.choice([-1, 1], len(t)), n) + dust(dur, per * 5 * v, r, 3) * .5
    k = 26
    f = np.geomspace(lo, hi, k) * np.exp(.12 * r.standard_normal(k))
    b = Body(f, t60 * (lo * 3 / f) ** .3, -2.2 * np.log2(f / lo) + 3 * r.standard_normal(k))
    y = sg.oaconvolve(x, sg.oaconvolve(_pulse(snap), b.ir()))[:n + N(.02)]
    return unit(y * fit(np.sqrt(np.minimum(v, 1)) + .15, len(y)))


# ------------------------------------------------------------------ grains
#            Hz low, high, T60 ms low, high, contact ms low, high, modes per grain
_GRAIN = dict(salt=(3800, 13500, .5, 2.2, .03, .08, 4), sand=(2200, 9000, .4, 1.6, .04, .12, 4), gravel=(900, 5600, 2.5, 10, .12, .4, 5),
              glass=(2700, 14500, 22, 170, .04, .1, 5), paper=(900, 7500, .8, 3.5, .05, .2, 5), leaf=(1300, 8500, .8, 3.2, .06, .25, 4),
              dirt=(170, 1700, 3, 11, .5, 1.8, 4), plaster=(1100, 6200, 1, 5, .1, .35, 4), wood=(480, 4300, 4, 17, .15, .6, 5),
              ember=(600, 9000, .5, 4, .04, .3, 4), metal=(1800, 12000, 60, 500, .04, .12, 5), bone=(600, 3800, 2, 7, .2, .7, 4),
              crumb=(700, 6000, 1, 5, .08, .3, 5))


def pool(kind, r, k=28):
    """k different single grains of a material: salt sand gravel glass paper leaf dirt plaster wood ember metal bone crumb water."""
    out = []
    for _ in range(k):
        if kind == "water":
            f = np.exp(r.uniform(np.log(450), np.log(4200)))
            out.append(bubble(f, r) * (900 / f) ** .4)
            continue
        lo, hi, d0, d1, c0, c1, m = _GRAIN[kind]
        size = r.uniform()                                                # 0 small .. 1 big
        c = np.exp(np.log(hi) + (np.log(lo) - np.log(hi)) * size)
        f = np.minimum(c * np.exp(r.uniform(-.7, .9, m)), r.uniform(13000, 17000, m))
        b = Body(f, (d0 + (d1 - d0) * size) * 1e-3 * r.uniform(.6, 1.4, m), -4 * np.abs(np.log2(f / c)) + 2 * r.standard_normal(m))
        out.append(unit(hp(b.hit(c0 + (c1 - c0) * size), .7 * f.min(), 2)) * (.35 + .65 * size) * r.uniform(.7, 1))
    return out


def scatter(dur, density, kind, r, alpha=2.0, loop=False, tail=.06):
    """Shower of grains. kind = name for pool() or your own list of short signals. density = grains per second (curve).
    alpha up = more tiny ones. Peak 1."""
    P = pool(kind, r) if isinstance(kind, str) else kind
    n = N(dur)
    m = n if loop else n + max(N(tail), max(map(len, P)))
    t = times(dur, density, r)
    if not len(t):
        return np.zeros(m)
    a = r.uniform(0, 1, len(t)) ** alpha * r.choice([-1, 1], len(t))
    w = r.integers(0, len(P), len(t))
    y = np.zeros(m + max(map(len, P)))
    for i, g in enumerate(P):
        s = w == i
        if s.any():
            c = sg.oaconvolve(impulses(t[s], a[s], n), g)
            y[:len(c)] += c
    if loop:
        y = foldloop(y, n)
    return unit(y[:m])


# ------------------------------------------------------------------ cloth
#             low, middle, high Hz, crackle per second, length of a fold ms
_CLOTH = dict(cotton=(450, 1500, 5200, 60, 38), jacket=(900, 2900, 9500, 260, 26), wool=(180, 650, 2600, 14, 60), blanket=(140, 520, 2300, 20, 75),
              leather=(220, 900, 4200, 50, 34), silk=(1600, 4300, 12000, 40, 45), canvas=(260, 1050, 5000, 120, 30))


def rustle(dur, speed, r, kind="cotton", folds=22.0):
    """Cloth moving on cloth. kind cotton jacket wool blanket leather silk canvas. speed = curve 0..1, folds = folds per second at speed 1."""
    lo, mid, hi, cr, ms = _CLOTH[kind]
    n = N(dur)
    v = np.clip(ctl(speed, n), 0, None)
    def tone(c):
        return [(c * .12, -30), (c * .45, -9), (c, 0), (c * 2, -7), (c * 4.5, -22), (c * 10, -44)]
    P = []
    for _ in range(18):
        c = np.exp(r.uniform(np.log(lo * 1.4), np.log(hi * .55)))
        d = ms * 1e-3 * r.uniform(.5, 1.7)
        P.append(shaped(d, r, tone(c)) * hump(d, r.uniform(.2, .55), 1.4) * (mid / c) ** .35)
    base = shaped(dur, r, tone(mid)) * v ** 1.4 * db(3 * wander(dur, r, 24)) * db(3 * wander(dur, r, 6))
    y = mix((base, 0, -10), (scatter(dur, folds * 1.5 * v, P, r, 1.5), 0, 1), (scatter(dur, cr * v, "paper", r, 2.4), 0, -9))
    return unit(y)


# ------------------------------------------------------------------ water
def bubble(f, r, t60=None, rise=None):
    """One closing air bubble: the 'plip' of water. Pitch rises a little while it dies."""
    t60 = t60 or np.clip(28 / f, .006, .09) * r.uniform(.7, 1.4)
    rise = r.uniform(.05, .5) if rise is None else rise
    t = T(t60 * 1.15)
    ph = 2 * np.pi * f * (t + rise * t * t / (2 * t60))
    return np.sin(ph) * np.exp(-LN60 * t / t60) * (1 - np.exp(-t * f * 1.2))


def drop(r, size=.5, on="water"):
    """A falling drop. size 0..1. on water, stone, wood, cloth, metal."""
    f = 5200 * (.16 ** size) * r.uniform(.8, 1.25)
    tick = noise(.004, r, 0, 1500 + 3500 * (1 - size), 12000) * decay(.004, .003, .0002) * 3
    if on == "water":
        return unit(mix((tick, 0, -14), (bubble(f, r, rise=.35), r.uniform(.004, .016), 0), (bubble(f * r.uniform(1.4, 2.1), r), r.uniform(.02, .05), -9)))
    splat = noise(.03, r, -2, 900, 9000) * decay(.03, .018 + .02 * size, .0006)
    b = {"stone": body("stone", r), "wood": body("floorboard", r), "metal": body("tin", r), "cloth": Body([160, 420], [.02, .012], [0, -6])}[on]
    k = {"stone": (-2, -9), "wood": (-6, -3), "metal": (-10, 0), "cloth": (-9, -5)}[on]
    return unit(mix((tick, 0, -8 if on != "cloth" else -24), (splat, .0004, k[0]), (b.hit(.4 + .9 * size), 0, k[1])))


def splash(dur, r, size=.5):
    """Water thrown and falling back: noise that gets darker, then drops."""
    n1 = shaped(dur, r, [(150, -12), (500, -3), (1800, 0), (5000, -5), (12000, -18)]) * env([(0, 0), (.008, 1), (dur * .35, .22), (dur, 0)])
    n1 = sweep(n1, env([(0, 11000), (dur * .4, 3500), (dur, 2200)], dur), .7)
    d = scatter(dur, env([(0, 40), (.03, 420 * (.4 + size)), (dur, 8)], dur), "water", r, 1.4)
    return unit(mix((n1, 0, 0), (d, 0, -4)))


def squelch(dur, r, wet=.7, low=350.0, high=2300.0):
    """Soaked boot, mud, wet flesh: air and water pushed through a small gap, a chain of bubbles with a rising pitch."""
    n = N(dur)
    e = hump(dur, r.uniform(.25, .45), 1.3)
    k = int(8 + 26 * wet * dur / .12)
    u = np.sort(r.beta(1.6, 1.8, k))
    f = low * (high / low) ** np.clip(.15 + .75 * u + .22 * r.standard_normal(k), 0, 1)
    L = [(bubble(a, r, rise=r.uniform(.2, .8)), b * dur * .85, -10 * r.uniform() ** 1.5 * 1.6 - 3 * np.log2(a / low) * .5) for a, b in zip(f, u)]
    ns = noise(dur, r, -3, low * 1.3, high * 2.4)
    ns = sweep(ns, env([(0, low * 2), (dur, high * 1.3)], dur, 0), 1.6, "bp") * 2 * e * db(5 * wander(dur, r, 70))
    return fade(unit(mix(*L, (fit(unit(ns), n), 0, -7 - 5 * wet))), .001, .008)


# ------------------------------------------------------------------ breath
#           formants Hz                          bandwidths                 level dB
_TRACT = {
    "nose_in": ((330, 1150, 2250, 3350, 4900), (260, 420, 560, 800, 1300), (-3, -4, -3, -9, -17)),
    "nose_out": ((290, 980, 2050, 3100, 4500), (240, 380, 520, 800, 1200), (0, -5, -10, -18, -27)),
    "mouth_in": ((760, 1580, 2720, 3850, 5400), (420, 420, 520, 720, 1300), (-9, -2, 0, -5, -12)),
    "mouth_out": ((690, 1260, 2480, 3480, 4700), (340, 330, 460, 640, 1100), (-3, 0, -7, -11, -19)),
}


def smack(r, size=.5):
    """Small wet click of lips or tongue."""
    k = r.integers(1, 4)
    L = []
    for j in range(k):
        f = np.array([700, 1500, 2700, 3900, 5600]) * r.uniform(.85, 1.2)
        b = Body(f, np.array([.012, .009, .007, .005, .004]) * (.7 + size), [-7, -1, 0, -4, -10] + 3 * r.standard_normal(5))
        L.append((b.hit(r.uniform(.1, .3)), 0 if j == 0 else r.uniform(.006, .05), -r.uniform(0, 9) * j))
    return unit(mix(*L))


def breath(dur, r, kind="out", effort=.35, mouth=.7, shake=0.0, wet=.3, rasp=.1, close=.3, peak=None, size=1.0):
    """One breath, no voice in it. kind "in" or "out". effort 0 asleep .. 1 gasp or pant. mouth 0 = nose, 1 = open mouth.
    shake = shiver of fear or cold, wet = lip clicks, rasp = rough throat, close = wind on the ear (deep part),
    peak = where it is strongest 0..1, size = head size (1 man, 1.17 woman, 1.45 child, .8 monster)."""
    n = N(dur)
    a, b = _TRACT["nose_" + kind], _TRACT["mouth_" + kind]
    drift = 1 + .035 * r.standard_normal(5)
    # flow: in = grows and stops, out = quick start then runs empty
    pk_ = peak if peak is not None else (r.uniform(.5, .64) if kind == "in" else r.uniform(.2, .3))
    flow = hump(dur, pk_, 1.05 if kind == "in" else 1.35 - .4 * effort)
    if shake:
        flow = flow * (1 - shake * (.32 + .32 * np.sin(2 * np.pi * np.cumsum(7.5 + 1.8 * wander(dur, r, 3)) / SR + r.uniform(0, 6))) * (.6 + .4 * wander(dur, r, 4)))
    level = np.maximum(flow, 0) ** (1.5 + .3 * (1 - effort))
    level = level * db(1.6 * wander(dur, r, 34) + 1.5 * wander(dur, r, 9))
    if rasp:
        fr = 27 + 11 * wander(dur, r, 5)
        level = level * (1 - rasp * (.5 + .5 * np.sin(2 * np.pi * np.cumsum(fr) / SR)) * (.5 + .5 * wander(dur, r, 7)))
    src = noise(dur, r, -1.6 + 1.3 * effort, 110, 9500)
    op = env([(0, .87), (dur * .3, 1.0), (dur * .75, 1.02), (dur, .93)], dur, "cos") if kind == "in" else env([(0, 1.04), (dur * .4, 1.0), (dur, .9)], dur, "cos")
    F = [size * drift[i] * (a[0][i] + (b[0][i] - a[0][i]) * mouth) * op * (1 + .02 * wander(dur, r, 3)) for i in range(5)]
    B = [a[1][i] + (b[1][i] - a[1][i]) * mouth for i in range(5)]
    G = [a[2][i] + (b[2][i] - a[2][i]) * mouth + 1.2 * r.standard_normal() + (0, 0, 1, 2, 3)[i] * (effort - .4) * 3 for i in range(5)]
    x = formants(src, F, B, G, -19) * level
    x = mix((unit(x), 0, 0), (unit(noise(dur, r, -5, 45, 260) * level ** 1.3 * db(4 * wander(dur, r, 12))), 0, -36 + 21 * close))
    if wet and r.uniform() < wet * 1.6:
        x = mix((x, 0, 0), (smack(r, .5), dur * (r.uniform(0, .07) if kind == "in" else r.uniform(.8, .97)), -20 + 9 * wet))
    return unit(fade(fit(x, n), .004, min(.05, dur * .2)))


# ------------------------------------------------------------------ space
# size x y z (m), T60 at 125 250 500 1k 2k 4k 8k Hz, wall reflection 0..1, source, ear, diffuse level dB (energy against the reflections)
_ROOMS = dict(
    hall=((3.8, 14.4, 5.2), (1.7, 1.75, 1.6, 1.4, 1.15, .85, .5), .80, (1.3, 5.2, 1.4), (2.0, 7.4, 1.65), 3),
    bedroom=((4.16, 4.4, 3.4), (.7, .6, .5, .43, .38, .32, .22), .60, (1.2, 3.1, 1.1), (2.7, 1.6, 1.65), -2),
    corridor=((.74, 7.3, 2.4), (.75, .7, .62, .52, .42, .33, .22), .78, (.4, 2.2, 1.2), (.35, 3.9, 1.65), 0),
    stairs=((5.1, 3.4, 10.0), (2.5, 2.6, 2.4, 2.1, 1.7, 1.15, .6), .86, (1.6, 1.1, 1.5), (3.3, 2.3, 3.4), 5),
    outside=((60.0, 34.0, 40.0), (1.5, 1.4, 1.2, 1.0, .75, .45, .25), .42, (29, 6, .9), (30.5, 8, 1.65), -9),
    car=((1.42, 2.3, 1.12), (.16, .12, .085, .065, .055, .045, .035), .52, (.95, 1.3, .6), (.4, 1.0, .85), -7),
    library=((7.7, 16.2, 9.6), (2.3, 2.2, 1.9, 1.6, 1.3, .9, .5), .74, (2.5, 6, 1.4), (4.4, 9, 1.65), 4),
    chapel=((7.0, 12.0, 4.6), (3.0, 2.9, 2.6, 2.3, 1.8, 1.1, .6), .9, (2.5, 4, 1.4), (4.1, 7, 1.65), 6),
    kitchen=((5.1, 5.3, 3.2), (.9, .85, .8, .75, .7, .55, .35), .80, (1.4, 2, 1.1), (3.3, 3.4, 1.65), 1),
)
_IR = {}


def room(name, stereo=False):
    """Impulse response WITHOUT the direct sound: mirror-image reflections of the real room, then a diffuse tail. Energy 1.
    hall bedroom corridor stairs outside car | library chapel kitchen"""
    if (name, stereo) in _IR:
        return _IR[name, stereo]
    (sx, sy, sz), rt, refl, src, ear, late = _ROOMS[name]
    r = rng("room", name)
    n = N(max(rt) * 1.05 + .03)
    direct = np.linalg.norm(np.subtract(src, ear))
    order = 6 if name == "corridor" else 4
    i = np.arange(-order, order + 1)
    X, Y, Z = np.meshgrid(i, i, i, indexing="ij")
    def img(k, L, s):
        return np.where(k % 2 == 0, k * L + s, (k + 1) * L - s)
    P = np.stack([img(X, sx, src[0]), img(Y, sy, src[1]), img(Z, sz, src[2])], -1).reshape(-1, 3)
    cnt = (np.abs(X) + np.abs(Y) + np.abs(Z)).ravel()
    if name == "outside":                                                 # only the ground and the front of the house reflect
        keep = (X.ravel() == 0) & (np.isin(Y.ravel(), (0, -1))) & (np.isin(Z.ravel(), (0, -1)))
        P, cnt = P[keep], cnt[keep]
    P, cnt = P[cnt > 0], cnt[cnt > 0]
    ears = [np.add(ear, (-.09, 0, 0)), np.add(ear, (.09, 0, 0))] if stereo else [np.array(ear)]
    out = []
    amp0 = refl ** cnt * r.uniform(.75, 1.1, len(cnt)) * r.choice([1, 1, 1, -1], len(cnt))
    for e in ears:
        d = np.linalg.norm(P - e, axis=1)
        side = 1.0 if not stereo else 1 + .45 * np.sign(e[0] - ear[0]) * (P[:, 0] - ear[0]) / d
        y = np.zeros(n)
        for c in range(1, cnt.max() + 1):
            s = cnt == c
            if s.any():
                k = impulses((d[s] - direct) / SOUND_C, (amp0 * side / d)[s], n)
                y += lp(k, 15000 * .72 ** c + 700, 1)                       # each wall takes some highs
        out.append(y)
    y = np.stack(out, 1)
    e0 = np.sum(y ** 2) / y.shape[1]
    # tail: noise in octave bands, each with its own T60, soft start where the reflections get dense
    t = np.arange(n) / SR
    tm = np.clip(4 * sx * sy * sz / (2 * (sx * sy + sx * sz + sy * sz)) / SOUND_C * 2.2, .004, .06)
    on = 1 - np.exp(-(t / tm) ** 2)
    fc = np.array([125, 250, 500, 1000, 2000, 4000, 8000.])
    W = [_spec_noise(n, r, lambda f: np.ones_like(f), False) for _ in ears]
    if stereo:                                                            # lows equal in both ears, highs different
        m, s = (W[0] + W[1]) * .7071, (W[0] - W[1]) * .7071
        W = [m + hp(s, 350, 1) * .8, m - hp(s, 350, 1) * .8]
    z = np.zeros_like(y)
    for c, w in enumerate(W):
        for f, T6 in zip(fc, rt):
            lo_, hi_ = f / 1.414, min(f * 1.414, 20000)
            bnd = lp(w, hi_, 3) if f == 125 else bp(w, lo_, hi_, 2)
            z[:, c] += bnd * np.exp(-LN60 * t / T6) * on / np.sqrt(hi_ - (0 if f == 125 else lo_)) * (f / 1000) ** -.15
    z *= np.sqrt(e0 * 10 ** (late / 10) / (np.sum(z ** 2) / z.shape[1]))
    y = hp(y + z, 40, 1)
    y = fade(y / np.sqrt(np.sum(y ** 2) / y.shape[1]), 0, .03)
    _IR[name, stereo] = y if stereo else y[:, 0]
    return _IR[name, stereo]


def inroom(x, name, wet=-12.0, dry=0.0, stereo=False):
    """x heard in a room. wet, dry in dB (dry=None = only the room, for things behind a corner)."""
    h = room(name, stereo or np.ndim(x) == 2)
    if h.ndim == 2:
        x2 = x if np.ndim(x) == 2 else np.stack([x, x], 1)
        w = np.stack([sg.oaconvolve(x2[:, c], h[:, c]) for c in range(2)], 1)
    else:
        x2, w = x, sg.oaconvolve(x, h)
    return mix((w, 0, wet)) if dry is None else mix((x2, 0, dry), (w, 0, wet))


def far(x, metres):
    """Air and distance: highs go, lows thin out a little. Level is not changed."""
    f = np.array([60, 250, 1000, 2000, 4000, 8000, 16000.])
    a = -np.array([.02, .01, .03, .06, .16, .55, 1.6]) * metres * .35
    a[0] -= 2
    return eq(x, np.stack([f, np.maximum(a, -60)], 1))


_THROUGH = dict(
    blanket=[(60, 0), (300, -1), (800, -4), (1600, -9), (3000, -15), (6000, -26), (14000, -44)],
    cushion=[(60, 0), (200, -2), (600, -9), (1500, -18), (4000, -34), (14000, -60)],
    wall=[(40, -4), (90, -8), (250, -16), (600, -26), (1500, -38), (4000, -54), (14000, -72)],
    panel=[(40, -2), (120, -5), (300, -10), (900, -17), (2000, -22), (4500, -32), (14000, -52)],
    door=[(40, -3), (120, -7), (350, -13), (900, -20), (2000, -26), (5000, -33), (14000, -48)],
    window=[(40, -6), (120, -10), (350, -15), (900, -21), (2500, -27), (5000, -26), (14000, -40)],
    hand=[(60, 0), (400, 2), (900, -3), (2000, -12), (5000, -22), (14000, -34)],
    water=[(40, 2), (200, 0), (500, -9), (1200, -22), (3000, -38), (14000, -70)],
)


def through(x, what):
    """Heard through something: blanket cushion wall panel door window hand water (level drops too)."""
    return eq(x, _THROUGH[what])


def sat(x, drive=1.0, bias=0.0):
    """Soft overload. drive 1 = gentle warmth, 4 = dirty. bias adds even harmonics. Input peak about 1."""
    y = np.tanh(drive * (np.asarray(x, float) + bias)) - np.tanh(drive * bias)
    return y / np.tanh(drive)


def crush(x, bits=8, hold=1):
    """Cheap digital part: fewer bits, hold every k-th sample."""
    y = np.repeat(np.asarray(x)[::hold], hold, axis=0)[:len(x)] if hold > 1 else np.asarray(x)
    q = 2.0 ** (bits - 1)
    return np.round(y * q) / q


_SPEAKER = dict(  # low cut, high cut, cone resonances (Hz, T60, dB), drive, dirt dB
    intercom=(330, 3300, [(620, .009, 4), (1150, .007, 6), (1900, .005, 5), (2750, .004, 3)], 2.6, -40),
    phone=(300, 3400, [(1000, .003, 2), (2300, .003, 5)], 1.6, -46),
    radio=(170, 4600, [(240, .02, 5), (900, .006, 2), (2600, .004, 4)], 1.8, -44),
    horn=(420, 5200, [(560, .02, 6), (1250, .012, 7), (2400, .008, 6), (3700, .006, 4)], 3.4, -38),
    toy=(700, 5200, [(1300, .01, 7), (2900, .008, 6), (4100, .005, 3)], 3.0, -36),
)


def speaker(x, kind="intercom", drive=None, r=None):
    """Small loudspeaker: intercom phone radio horn toy. Band limit, cone resonances, overload."""
    lo, hi, res, d, dirt = _SPEAKER[kind]
    y = unit(hp(lp(np.asarray(x, float), hi, 4), lo, 3))
    y = y * .7 + unit(reson(y, [a for a, _, _ in res], [b for _, b, _ in res], [c for _, _, c in res])) * .45
    y = sat(unit(y), drive or d, .08)
    y = hp(lp(y, hi * 1.15, 4), lo * .8, 2)
    if r is not None:
        y = y + noise(len(y) / SR, r, -2, lo, hi)[:len(y)] * 4 * db(dirt)
    return unit(y)


# ------------------------------------------------------------------ change
def warp(x, speed):
    """Play x with a changing speed (curve, 1 = normal). Pitch follows, like tape."""
    v = np.maximum(ctl(speed, len(x)), .02)
    p = np.cumsum(v) - v[0]
    n = int(np.searchsorted(np.arange(len(x)) * 0 + p, len(x) - 1)) if p[-1] > len(x) - 1 else 0
    if n:
        p = p[:n]
    else:                                                                 # slower than normal: keep the last speed until the end
        p = np.append(p, np.arange(p[-1] + v[-1], len(x) - 1, v[-1]))
    y = np.asarray(x, float)
    if v.max() > 1.02:
        y = lp(y, SR * .47 / v.max(), 6)
    i = np.clip(p.astype(int), 0, len(x) - 2)
    fr = p - i
    if y.ndim == 2:
        fr = fr[:, None]
    im, i2 = np.maximum(i - 1, 0), np.minimum(i + 2, len(x) - 1)            # 4 point Hermite
    a, b, c, d = y[im], y[i], y[i + 1], y[i2]
    return b + .5 * fr * (c - a + fr * (2 * a - 5 * b + 4 * c - d + fr * (3 * (b - c) + d - a)))


def pitch(x, k):
    """Resample: k > 1 = higher and shorter."""
    return warp(x, float(k))


def vary(x, r, pitch=.025, gain=1.0, tone=.8):
    """Slightly different copy: speed +-pitch, level +-gain dB, brightness +-tone dB per octave."""
    y = warp(x, float(np.exp(pitch * np.clip(r.standard_normal(), -2, 2))))
    return tilt(y, tone * np.clip(r.standard_normal(), -1.5, 1.5)) * db(gain * np.clip(r.standard_normal(), -1.5, 1.5))


def limit(x, top=-1.0, look=.004):
    """Look-ahead limiter: no sample above top dBFS, no clipping."""
    x = np.asarray(x, float)
    a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    c = db(top)
    if a.max() <= c:
        return x
    k = N(look) | 1
    g = minimum_filter1d(np.minimum(1, c / np.maximum(a, 1e-9)), 2 * k + 1, mode="nearest")
    w = np.hanning(2 * k + 3)[1:-1]
    g = np.convolve(np.pad(g, k, mode="edge"), w / w.sum(), "valid")
    return x * (g[:, None] if x.ndim == 2 else g)


# ------------------------------------------------------------------ loops
def foldloop(x, n):
    """Everything after n samples comes back at the start (tails of events in a loop). Result has n samples."""
    x = np.asarray(x, float)
    y = fit(x[:n], n).copy()
    for s in range(n, len(x), n):
        p = x[s:s + n]
        y[:len(p)] += p
    return y


def circ(fn, x, *controls, pad=.6):
    """Run a filter that needs time (sweep, eq, inroom ...) on a circular sound without breaking its loop.
    circ(lambda x, c: sweep(x, c, 5, "bp"), x, centre_curve). Controls must have len(x) samples."""
    k = N(pad)
    e = [np.concatenate([a[-k:], a, a[:k]]) for a in (np.asarray(x, float), *controls)]
    return fn(*e)[k:k + len(x)]


def loopable(x, fade=.4, circular=False):
    """Make a loop for the engine, which crossfades the last 0.4 s into the start. The end of the result is the same sound as its start.
    circular=True: x already repeats without a seam (noise(loop=True), foldloop ...), only the overlap is added.
    Otherwise the last `fade` s of x are melted into its start first. A rhythm keeps its beat if len(x) (circular) is a whole number of beats."""
    x = np.asarray(x, float)
    k = N(fade)
    if not circular:
        w = np.sqrt(.5 - .5 * np.cos(np.pi * np.arange(k) / k))
        w = w[:, None] if x.ndim == 2 else w
        y = x[:-k].copy()
        y[:k] = y[:k] * w + x[-k:] * w[::-1]
        x = y
    return np.concatenate([x, x[:k]])


# ------------------------------------------------------------------ level
def _kweight(x):
    K = np.tan(np.pi * 1681.974450955533 / SR)
    Vh = 10 ** (3.999843853973347 / 20)
    Vb, Q = Vh ** .4996667741545416, .7071752369554196
    a0 = 1 + K / Q + K * K
    y = sg.lfilter([(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0],
                   [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0], x, axis=0)
    K, Q = np.tan(np.pi * 38.13547087602444 / SR), .5003270373238773
    a0 = 1 + K / Q + K * K
    return sg.lfilter([1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0], y, axis=0)


def loud(x, mode="auto"):
    """Loudness in LUFS (BS.1770, same as ffmpeg ebur128). auto: integrated for 3 s and longer, else the loudest 400 ms.
    mode "max" or "int" forces one."""
    x = np.asarray(x, float)
    x = x[:, None] if x.ndim == 1 else x
    b = N(.4)
    short = mode == "max" or (mode == "auto" and len(x) < 3 * SR)
    if len(x) < b or short:
        x = np.concatenate([x, np.zeros((b, x.shape[1]))])
    p = np.concatenate([[0], np.cumsum((_kweight(x) ** 2).sum(1))])
    h = N(.01) if short else N(.1)
    m = (p[b::h] - p[:-b:h][:len(p[b::h])]) / b
    L = -.691 + 10 * np.log10(np.maximum(m, 1e-12))
    if short:
        return float(L.max())
    m = m[L > -70]
    if not len(m):
        return -70.0
    g = -.691 + 10 * np.log10(m.mean()) - 10
    m = m[-.691 + 10 * np.log10(m) > g]
    return float(-.691 + 10 * np.log10(m.mean()))


def norm(x, lufs):
    """Scale to a loudness."""
    return x * db(lufs - loud(x))


# ------------------------------------------------------------------ files
_FAM = {"name": Path(sys.argv[0]).stem or "test", "dir": OUT}
_REG = {}


def family(name, outdir=None):
    """Set the manifest that save() writes: public/a/<name>.json"""
    _FAM["name"] = name
    if outdir:
        _FAM["dir"] = Path(outdir)


def _ff(args, data=None):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], input=data, capture_output=True)
    if p.returncode:
        raise RuntimeError(p.stderr.decode()[-600:])
    return p.stdout


def load(path):
    """Read an audio file (or an id of public/a) as float array."""
    p = Path(path)
    if not p.exists():
        p = _FAM["dir"] / (str(path) + ".mp3")
    ch = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=channels", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip()
    x = np.frombuffer(_ff(["-i", p, "-f", "f32le", "-ar", SR, "-"]), "<f4").astype(float)
    return x.reshape(-1, 2) if ch.startswith("2") else x


def _encode(x, path, kbps):
    ch = 2 if x.ndim == 2 else 1
    tmp = path.with_suffix(".tmp.mp3")
    _ff(["-f", "f32le", "-ar", SR, "-ac", ch, "-i", "-", "-map_metadata", "-1", "-c:a", "libmp3lame", "-b:a", f"{kbps}k", "-compression_level", "0",
         "-id3v2_version", "0", "-write_id3v1", "0", "-fflags", "+bitexact", "-flags:a", "+bitexact", tmp], x.astype("<f4").tobytes())
    tmp.replace(path)


def trim(x, floor=-58.0, pre=.003, post=.02):
    """Cut silence at both ends (floor in dB under the peak), short fades."""
    a = np.abs(x) if x.ndim == 1 else np.abs(x).max(1)
    i = np.flatnonzero(a > a.max() * db(floor))
    s, e = max(0, i[0] - N(pre)), min(len(x), i[-1] + N(post))
    return fade(x[s:e], min(pre, .002), min(.03, (e - s) / SR * .25))


def save(id, x, level=None, v=None, near=1.0, far=16.0, cat="sfx", loop=False, lufs=None, kbps=None, cut=True, hot=3.0, dc=22.0, spread=1.5, air=-70.0, quiet=False, **extra):
    """Finish one sound and write public/a/<id>.mp3 (or <id>_1.mp3 .. for a list of variants) and its manifest entry.
    level = loudness in the game at distance `near` in LUFS (06 PDF: dialogue -18, house bed -32, empty space -45, scares -10); sets v.
    v     = or give the volume yourself. near, far = metres where it starts to fall and where it is gone.
    lufs  = loudness of the file. Default: loops -23, one shots as loud as `hot` dB of limiting at -1 dBFS allows (v makes up for it).
    Variants keep their differences in level up to +-spread dB. air = very faint noise (dB under the peak) so quiet gaps are never digital zero.
    loop: pass a loopable() result, it is not trimmed. Returns the entry."""
    xs = list(x) if isinstance(x, (list, tuple)) else [x]
    ys = []
    for y in xs:
        y = np.asarray(y, float)
        assert np.isfinite(y).all(), id + ": not finite"
        if loop:                                                          # remove DC without a transient at the start
            k = N(.4)
            c = y[:-k] if len(y) > 2 * k else y
            F = rfft(c, axis=0)
            f = rfftfreq(len(c), 1 / SR)
            g = 1 / np.sqrt(1 + (dc / np.maximum(f, 1e-3)) ** 6)
            c = irfft(F * (g[:, None] if y.ndim == 2 else g), len(c), axis=0)
            y = np.concatenate([c, c[:k]]) if len(y) > 2 * k else c
        else:
            y = hp(np.concatenate([np.zeros((N(.004),) + y.shape[1:]), y]), dc, 2)
            y = trim(y) if cut else y
        ys.append(y)
    L = [loud(y) for y in ys]
    mid = float(np.median(L))
    ys = [y * db(np.clip(l - mid, -spread, spread) - (l - mid)) for y, l in zip(ys, L)]
    L = [mid + float(np.clip(l - mid, -spread, spread)) for l in L]
    if air and not loop:
        ys = [y + (lambda q: fade(q if y.ndim == 1 else np.stack([q, np.roll(q, 999)], 1), .003, .02))(noise(len(y) / SR, rng("air", id, k), -3, 150, 7000)[:len(y)] * 4 * db(air) * pk(y)) for k, y in enumerate(ys)]
    if lufs is None:
        room_ = min(-1.0 + hot - todb(pk(y)) + l for y, l in zip(ys, L))    # loudness reached with `hot` dB of limiting
        lufs = min(room_, -23.0 if loop else -14.0)
    kbps = kbps or (64 if ys[0].ndim == 2 else 80)
    d = _FAM["dir"]
    d.mkdir(parents=True, exist_ok=True)
    size, got, pkk = 0, [], []
    for i, (y, l) in enumerate(zip(ys, L)):
        p = d / (f"{id}_{i + 1}.mp3" if len(ys) > 1 else f"{id}.mp3")
        y = y * db(lufs - mid)
        top = -1.2
        for _ in range(5):                                                # the encoder overshoots a little: measure the decoded file
            _encode(limit(y, top), p, kbps)
            z = load(p)
            if pk(z) <= db(-1.0):
                break
            top -= todb(pk(z)) + 1.05
        size += p.stat().st_size
        got.append(loud(z))
        pkk.append(todb(pk(z)))
    gl = float(np.median(got))
    if v is None:
        v = float(db((level if level is not None else -26.0) - gl))
    if v > 1.001 and not quiet:
        print(f"  ! {id}: file {gl:.1f} LUFS is quieter than level {level}, v = {v:.2f} (raise hot= or give the sound more body)")
    e = {"f": id + ".mp3"}
    if len(ys) > 1:
        e["n"] = len(ys)
    if loop:
        e["loop"] = True
    e.update(v=round(float(v), 3), near=near, far=far, cat=cat, **extra)
    man = d / (_FAM["name"] + ".json")
    with open(d / ("." + _FAM["name"] + ".lock"), "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        m = json.loads(man.read_text()) if man.exists() else {}
        m[id] = e
        man.write_text("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(m[k])}" for k in sorted(m)) + "\n}\n")
    (d / ("." + _FAM["name"] + ".lock")).unlink(missing_ok=True)
    if not quiet:
        print(f"{id:16s} n{len(ys)} {'loop' if loop else '    '} {'/'.join(f'{len(y) / SR:.2f}' for y in ys)} s  file {gl:6.1f} LUFS  peak {max(pkk):5.1f}  v {v:.3f}  {size / 1000:.1f} kB", flush=True)
    return e


# ------------------------------------------------------------------ looking and measuring
_MAP = np.array([(0, 0, 4), (28, 16, 68), (79, 18, 123), (129, 37, 129), (181, 54, 122), (229, 80, 100), (251, 135, 97), (254, 194, 135), (252, 253, 191)], float)


def _spec_img(x, w, h, lo=40.0, hi=18000.0, span=72.0):
    """Picture of a sound, log frequency upwards, colour = level (span dB under the loudest point)."""
    n = 2048 if len(x) > SR * .7 else 1024
    pad = np.concatenate([np.zeros(n // 2), x, np.zeros(n)])
    hop = max(1, int((len(x)) / w))
    W = np.hanning(n)
    fr = sliding_window_view(pad, n)[::hop][:w] * W
    P = np.abs(rfft(fr, 8192 if n < 2048 else 8192, axis=1)) ** 2
    f = np.geomspace(lo, hi, h + 1) / SR * 8192
    c = np.concatenate([np.zeros((len(P), 1)), np.cumsum(P, 1)], 1)
    a, b = f[:-1], np.maximum(f[1:], f[:-1] + 1)
    def at(p):
        i = np.minimum(p.astype(int), c.shape[1] - 2)
        return c[:, i] + (c[:, i + 1] - c[:, i]) * (p - i)
    M = (at(b) - at(a)) / (b - a)
    M = 10 * np.log10(M + 1e-14) + 3 * np.log2(np.sqrt(f[:-1] * f[1:]) / f[0])[None, :] * .5
    M = np.clip((M - M.max() + span) / span, 0, 1).T[::-1]
    k = M * (len(_MAP) - 1)
    i = np.minimum(k.astype(int), len(_MAP) - 2)
    im = _MAP[i] + (_MAP[i + 1] - _MAP[i]) * (k - i)[..., None]
    if im.shape[1] < w:
        im = np.concatenate([im, np.zeros((h, w - im.shape[1], 3))], 1)
    return im.astype(np.uint8)


def sheet(path, items, cols=5, w=300, h=150, span=72.0):
    """Contact sheet: spectrogram (40 Hz to 18 kHz, log), waveform, length, loudness, peak. items = ids (all variants) or (name, array)."""
    from PIL import Image, ImageDraw, ImageFont
    L = []
    for it in ([items] if isinstance(items, str) else items):
        if isinstance(it, tuple):
            L.append(it)
            continue
        one = _FAM["dir"] / f"{it}.mp3"
        fs = [one] if one.exists() else sorted(_FAM["dir"].glob(it + "_[0-9]*.mp3"), key=lambda p: int(p.stem.rsplit("_", 1)[1]))
        L += [(p.stem, load(p)) for p in fs]
    wh, th = 44, 15
    rows = -(-len(L) // cols)
    im = Image.new("RGB", (cols * (w + 8) + 8, rows * (h + wh + th + 8) + 8), (28, 28, 32))
    d = ImageDraw.Draw(im)
    font = ImageFont.load_default(11)
    for q, (name, x) in enumerate(L):
        ox, oy = 8 + (q % cols) * (w + 8), 8 + (q // cols) * (h + wh + th + 8)
        m = x if x.ndim == 1 else x.mean(1)
        im.paste(Image.fromarray(_spec_img(m, w, h, span=span)), (ox, oy + th))
        dur = len(m) / SR
        d.text((ox, oy), f"{name}  {dur:.2f}s  {loud(x):.1f} LUFS  pk {todb(pk(x)):.1f}", fill=(235, 235, 235), font=font)
        for f, s in ((100, "100"), (1000, "1k"), (10000, "10k")):
            y = oy + th + h - np.log(f / 40) / np.log(18000 / 40) * h
            d.line((ox, y, ox + w, y), fill=(90, 90, 100))
            d.text((ox + 1, y - 12), s, fill=(170, 170, 180), font=font)
        step = next(s for s in (.02, .05, .1, .2, .5, 1, 2, 5, 10, 30) if dur / s <= 11)
        for k in range(1, int(dur / step) + 1):
            xx = ox + k * step / dur * w
            d.line((xx, oy + th + h - 5, xx, oy + th + h + 5), fill=(140, 220, 140))
        d.text((ox + w - 44, oy + th + h - 13), f"/{step:g}s", fill=(140, 220, 140), font=font)
        y0 = oy + th + h + wh // 2
        e = np.array_split(m, w)
        s = (wh / 2 - 2) / max(pk(m), 1e-9)
        for k, c in enumerate(e):
            if len(c):
                d.line((ox + k, y0 - c.max() * s, ox + k, y0 - c.min() * s), fill=(120, 180, 255))
    im.save(path)
    print("sheet", path, im.size)


def check(items=None, out=True):
    """Table with faults of finished files: peak, DC, holes of silence, attack, tone balance, loop seam. items = ids, default all of the family."""
    man = json.loads((_FAM["dir"] / (_FAM["name"] + ".json")).read_text())
    rowsx, total = [], 0
    for id in (items or man):
        e = man[id]
        for i in range(1, e.get("n", 1) + 1):
            p = _FAM["dir"] / (f"{id}_{i}.mp3" if e.get("n", 1) > 1 else id + ".mp3")
            x = load(p)
            m = x if x.ndim == 1 else x.mean(1)
            total += p.stat().st_size
            a = np.abs(m)
            low = np.convolve((a < 1e-5).astype(float), np.ones(N(.02)), "valid") >= N(.02) - .5 if len(a) > N(.03) else np.zeros(1, bool)
            P = np.abs(rfft(m * np.hanning(len(m)))) ** 2
            f = rfftfreq(len(m), 1 / SR)
            cum = np.cumsum(P)
            bad = []
            if pk(x) > db(-.99):
                bad.append("PEAK")
            if abs(x.mean()) > max(2e-3, .03 * rms(x)):
                bad.append("DC")
            if low[N(.03):-N(.05)].any() if len(low) > N(.1) else False:
                bad.append("HOLE")
            seam = ""
            if e.get("loop"):
                k = N(.4)
                A, B = x[:k], x[-k:]
                dl = todb(rms(A)) - todb(rms(B))
                co = np.sum(A * B) / np.sqrt(np.sum(A * A) * np.sum(B * B) + 1e-20)
                seam = f"seam {dl:+.1f} dB corr {co:.2f}"
                if abs(dl) > 1.5 or co < .8:
                    bad.append("SEAM")
            r = dict(name=p.stem, dur=len(m) / SR, lufs=loud(x), peak=todb(pk(x)), attack=np.argmax(a > a.max() * .7) / SR * 1000,
                     f50=float(np.interp(.5 * cum[-1], cum, f)), f95=float(np.interp(.95 * cum[-1], cum, f)), kb=p.stat().st_size / 1000, bad=" ".join(bad))
            rowsx.append(r)
            if out:
                print(f"{r['name']:18s} {r['dur']:6.2f} s {r['lufs']:6.1f} LUFS pk {r['peak']:5.1f}  attack {r['attack']:7.1f} ms  half<{r['f50']:6.0f} Hz 95%<{r['f95']:6.0f} Hz {r['kb']:6.1f} kB game {r['lufs'] + todb(e['v']):6.1f}  {seam} {r['bad']}")
    if out:
        print(f"{len(rowsx)} files, {total / 1e6:.2f} MB, faults: {sum(1 for r in rowsx if r['bad'])}")
    return rowsx


# ------------------------------------------------------------------ command line
def sound(id, n=1, **kw):
    """Decorator: @sound("id", n=variants, level=.., near=.., far=.., cat=.., loop=..)  def f(r, i): return signal"""
    def deco(fn):
        _REG[id] = (fn, n, kw)
        return fn
    return deco


def make(id, i=0):
    """The raw signal of a registered sound (variant i from 0), nothing written."""
    return _REG[id][0](rng(id, i), i)


def main(fam):
    """python family.py [ids or patterns] [--sheet out.png] [--check] [--list] [--cols 5]"""
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--sheet")
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--check", action="store_true", help="only measure what is there")
    ap.add_argument("--only-sheet", action="store_true", help="only draw what is there")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    family(fam)
    ids = [k for k in _REG if not a.ids or any(fnmatch.fnmatch(k, p) for p in a.ids)]
    if a.list:
        return print("\n".join(f"{k} n{_REG[k][1]} {_REG[k][2]}" for k in ids))
    if not a.check and not a.only_sheet:
        t0 = time.time()
        for k in ids:
            fn, n, kw = _REG[k]
            save(k, [fn(rng(k, i), i) for i in range(n)], **kw)
        man = OUT / (fam + ".json")
        m = json.loads(man.read_text())
        old = [k for k in m if k not in _REG]
        if old and not a.ids:                                             # entries that no longer exist in the code
            for k in old:
                for p in [OUT / f"{k}.mp3"] + [OUT / f"{k}_{i}.mp3" for i in range(1, m[k].get("n", 1) + 1)]:
                    p.unlink(missing_ok=True)
                del m[k]
            man.write_text("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(m[k])}" for k in sorted(m)) + "\n}\n")
        tot = sum(p.stat().st_size for k, e in m.items() for p in ([OUT / f"{k}.mp3"] if e.get("n", 1) == 1 else [OUT / f"{k}_{i}.mp3" for i in range(1, e["n"] + 1)]) if p.exists())
        print(f"{len(ids)} sounds in {time.time() - t0:.0f} s, family {fam}: {len(m)} ids, {tot / 1e6:.2f} MB")
    if a.check:
        check(ids)
    if a.sheet:
        sheet(a.sheet, ids, a.cols)
