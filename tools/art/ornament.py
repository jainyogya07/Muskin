"""Carved ornament: acanthus leaves, scrolls, beads, stamped into a height map.
Everything Victorian in the house (frames, doors, damask, carpet) comes from here."""
import numpy as np
from scipy.spatial import cKDTree


def bez(p, n=80):
    p = np.asarray(p, np.float32)
    t = np.linspace(0, 1, n)[:, None]
    while len(p) > 1 and p.ndim == 2:
        p = p[:-1, None] * (1 - t) + p[1:, None] * t if p.ndim == 2 else p
        break
    for _ in range(len(p) - 1):
        p = p[:-1] * (1 - t) + p[1:] * t
    return p[0]


def arc(c, r0, r1, a0, a1, n=120):
    t = np.linspace(0, 1, n)
    r = r0 + (r1 - r0) * t ** 0.8
    a = a0 + (a1 - a0) * t
    return np.stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)], -1)


def smoothstep(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Relief:
    """height field in px space; wrapx repeats horizontally, wrapy vertically"""

    def __init__(s, w, h, wrapx=False, wrapy=False):
        s.w, s.h, s.wx, s.wy = w, h, wrapx, wrapy
        s.H = np.zeros((h, w), np.float32)
        s.M = np.zeros((h, w), np.float32)   # flat silhouette mask

    def _put(s, pts, wmax, fn):
        pts = np.asarray(pts, np.float32)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        n = max(8, int(d[-1] / 1.5))
        q = np.linspace(0, d[-1], n)
        P = np.stack([np.interp(q, d, pts[:, 0]), np.interp(q, d, pts[:, 1])], -1)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        x0, y0 = np.floor(P.min(0) - wmax - 2).astype(int)
        x1, y1 = np.ceil(P.max(0) + wmax + 2).astype(int)
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
        dd, i = cKDTree(P).query(np.stack([X, Y], -1).reshape(-1, 2) + 0.5, distance_upper_bound=wmax + 2)
        ok = np.isfinite(dd)
        i = np.where(ok, i, 0)
        px = np.stack([X, Y], -1).reshape(-1, 2) + 0.5 - P[i]
        side = T[i, 0] * px[:, 1] - T[i, 1] * px[:, 0]
        h, m = fn(i / (n - 1), np.where(ok, dd, 1e6), np.sign(side), d[-1])
        h = np.where(ok, h, 0).reshape(X.shape); m = np.where(ok, m, 0).reshape(X.shape)
        yy, xx = Y, X
        keep = np.ones(X.shape, bool)
        if s.wx: xx = np.mod(X, s.w)
        else: keep &= (X >= 0) & (X < s.w)
        if s.wy: yy = np.mod(Y, s.h)
        else: keep &= (Y >= 0) & (Y < s.h)
        np.maximum.at(s.H, (yy[keep], xx[keep]), h[keep].astype(np.float32))
        np.maximum.at(s.M, (yy[keep], xx[keep]), m[keep].astype(np.float32))

    def stem(s, pts, w0, w1, h=1.0, groove=0.0):
        def f(t, d, sd, L):
            w = w0 + (w1 - w0) * t
            x = np.clip(d / w, 0, 1)
            z = np.sqrt(1 - x**2) * h * (w / max(w0, w1)) ** 0.6
            if groove: z *= 1 - groove * np.exp(-((x - 0.0) / 0.22) ** 2)
            return z, smoothstep(w - d, 0, 1.5)
        s._put(pts, max(w0, w1), f)

    def leaf(s, pts, w, h=1.0, lobes=5, curl=0.35, asym=0.0):
        """acanthus leaf: lobed edge, midrib, fanned veins, tip curls up"""
        def f(t, d, sd, L):
            body = np.sin(np.pi * np.clip(t * .97 + .02, 0, 1) ** 0.72) ** 0.62
            ph = t * lobes - np.clip(d / w, 0, 1.2) * 0.80
            lob = np.abs(np.sin(np.pi * ph))
            edge = 0.60 + 0.40 * lob ** 0.55                       # round lobes
            edge = np.where(t > 1 - .8 / lobes, np.maximum(edge, .86), edge)
            ww = np.maximum(w * body * (1 + asym * sd) * edge, 0.01)
            x = d / ww
            ins = x < 1
            dome = np.sqrt(np.clip(1 - x**2, 0, 1))
            rib = np.exp(-(d / (0.085 * w)) ** 2) * 0.22 * (1 - t)
            fan = lob ** 0.7 * np.clip(x * 1.6, 0, 1)              # grooves between lobes
            fine = .06 * np.cos(ph * np.pi * 6) * np.clip(x * 1.5, 0, 1) * (1 - x)
            z = dome * (0.46 + 0.30 * fan + curl * smoothstep(t, 0.55, 1)) + rib + .16 * fan * x + fine
            return np.where(ins, np.clip(z, 0.05, 2) * h, 0), smoothstep(ww - d, 0, 1.5)
        s._put(pts, w * (1 + abs(asym)), f)

    def bead(s, x, y, r, h=1.0, sx=1.0, sy=1.0):
        s_ = max(sx, sy) * r
        X, Y = np.meshgrid(np.arange(int(x - s_ - 2), int(x + s_ + 3)), np.arange(int(y - s_ - 2), int(y + s_ + 3)))
        d = np.hypot((X + .5 - x) / sx, (Y + .5 - y) / sy) / r
        z = np.sqrt(np.clip(1 - d**2, 0, 1)) * h
        keep = np.ones(X.shape, bool); xx, yy = X, Y
        if s.wx: xx = np.mod(X, s.w)
        else: keep &= (X >= 0) & (X < s.w)
        if s.wy: yy = np.mod(Y, s.h)
        else: keep &= (Y >= 0) & (Y < s.h)
        np.maximum.at(s.H, (yy[keep], xx[keep]), z[keep].astype(np.float32))
        np.maximum.at(s.M, (yy[keep], xx[keep]), (d[keep] < 1).astype(np.float32))

    def rosette(s, x, y, r, n=8, h=1.0, rot=0.0):
        for k in range(n):
            a = rot + k * 2 * np.pi / n
            p = [(x + np.cos(a) * r * q, y + np.sin(a) * r * q) for q in (0.18, 0.5, 0.8, 1.0)]
            s.leaf(p, r * 0.36 * 6 / n * 1.25, h * 0.85, lobes=1.6, curl=.5)
        s.bead(x, y, r * 0.24, h * 1.15)
        for k in range(8):
            a = k * np.pi / 4
            s.bead(x + np.cos(a) * r * .32, y + np.sin(a) * r * .32, r * 0.06, h * 1.0)

    def scroll(s, cx, cy, r, a0, turns, d, w, h=1.0, leaves=6, lw=None, ros=True):
        """spiral volute with leaves breaking off the outside"""
        p = arc((cx, cy), r, r * 0.16, a0, a0 + d * turns * 2 * np.pi, 220)
        s.stem(p, w, w * .35, h, groove=.35)
        lw = lw or r * 0.30
        for k in range(leaves):
            t = 0.04 + 0.72 * k / max(1, leaves - 1)
            i = int(t * 219); b = p[i]
            tan = p[min(i + 2, 219)] - p[max(i - 2, 0)]; a = np.arctan2(tan[1], tan[0]) - d * 0.35
            L = r * (0.75 - 0.45 * t)
            q = [b, b + L * .45 * np.array([np.cos(a), np.sin(a)]), b + L * np.array([np.cos(a - d * .55), np.sin(a - d * .55)]), b + L * 1.15 * np.array([np.cos(a - d * 1.25), np.sin(a - d * 1.25)])]
            s.leaf(bez(q), lw * (1 - .5 * t), h * .9, lobes=4)
        if ros: s.rosette(cx, cy, r * .30, 7, h * 1.1)


def rinceau(w=2048, h=512, reps=4, seed=0):
    """running vine, tiles horizontally"""
    R = Relief(w, h, wrapx=True)
    P = w / reps
    A = h * .20
    for k in range(reps):
        x0, s_ = k * P, 1 if k % 2 == 0 else -1
        c = (x0 + P / 2, h / 2 + s_ * h * .035)
        R.stem(bez([(x0 - P * .04, h / 2 + s_ * h * .30), (x0 + P * .10, h / 2 - s_ * h * .16), (x0 + P * .30, h / 2 - s_ * h * .46), (x0 + P * .55, h / 2 - s_ * h * .40)]), h * .030, h * .026, .85, .3)
        R.scroll(c[0], c[1], h * .33, -np.pi / 2 * s_ - .6 * s_, 1.35, s_, h * .030, 1.0, leaves=7, lw=h * .105)
        for q, L, W, dd in ((.02, .34, .075, 1), (.10, .30, .07, -1), (.94, .32, .075, -1), (.80, .22, .06, 1)):
            x = x0 + P * q; y = h / 2 + s_ * h * (.26 if q < .5 else .28) * (1 if q > .5 else .6)
            a = (-.4 if dd > 0 else 1.0) * s_
            L_ = h * L
            R.leaf(bez([(x, y), (x + L_ * .5 * np.cos(a), y + L_ * .5 * np.sin(a)), (x + L_ * np.cos(a + .6 * dd * s_), y + L_ * np.sin(a + .6 * dd * s_))]), h * W, .85, lobes=4)
        for j in range(3):
            R.bead(x0 + P * (.02 + j * .035), h / 2 - s_ * h * (.20 + j * .07), h * (.022 - j * .003), .9)
    return R


def cartouche(n=1024):
    """corner ornament. corner of the frame is at (0,0) side, symmetrical about the diagonal"""
    R = Relief(n, n)
    def both(fn):
        fn(lambda p: np.asarray(p, float) * n)
        fn(lambda p: np.asarray(p, float)[..., ::-1] * n)
    def f(m):
        R.leaf(bez(m([(.30, .30), (.52, .26), (.74, .14), (.98, .20)])), n * .085, 1.0, 7)
        R.leaf(bez(m([(.26, .26), (.46, .16), (.60, .06), (.80, .05)])), n * .06, .85, 6)
        R.leaf(bez(m([(.34, .36), (.50, .40), (.62, .34), (.72, .30)])), n * .05, .9, 5)
        c = m((.44, .20)); 
    both(f)
    R.scroll(n * .52, n * .23, n * .115, 2.6, 1.3, -1, n * .016, 1.15, 5, n * .045)
    R.scroll(n * .23, n * .52, n * .115, np.pi / 2 - 2.6, 1.3, 1, n * .016, 1.15, 5, n * .045)
    for k, a in enumerate(np.linspace(-.62, .62, 7)):
        b = np.array([.24, .24]) * n; dr = np.array([np.cos(np.pi / 4 + np.pi + a * 1.7), np.sin(np.pi / 4 + np.pi + a * 1.7)])
        R.leaf([b, b + dr * n * .12, b + dr * n * (.25 - .03 * abs(k - 3))], n * .042, 1.15, 2.2, .6)
    R.rosette(n * .25, n * .25, n * .085, 8, 1.35)
    return R


def damask(w=1024, h=1536):
    """ogee damask, half drop. leafy bands around a pomegranate"""
    R = Relief(w, h, True, True)
    U = w / 2.0
    for ox, oy in ((w / 2, h / 2), (0, 0)):
        def P(l, sg):
            return [(ox + sg * x * U, oy + y * U) for x, y in l]
        ys = np.linspace(-1.5, 1.5, 400)
        xs = 0.5 + 0.5 * np.sign(np.cos(np.pi * ys / 1.5)) * np.abs(np.cos(np.pi * ys / 1.5)) ** 0.80
        for sg in (1, -1):
            b = np.stack([ox + sg * xs * U, oy + ys * U], -1)
            for off in (-.024, .024):
                nrm = np.gradient(b, axis=0); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
                R.stem(b + np.stack([-nrm[:, 1], nrm[:, 0]], -1) * off * U, U * .0095, U * .0095, .75)
            if sg == 1:
                tan = np.gradient(b, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
                for k in range(18):
                    i = int((k + .5) / 18 * 399); p = b[i]; t = tan[i]; n_ = np.array([-t[1], t[0]]) * (1 if k % 2 else -1)
                    L = U * .20
                    R.leaf(bez([p, p + t * L * .35 + n_ * L * .45, p + t * L * .95 + n_ * L * .55, p + t * L * 1.15 + n_ * L * .20]), U * .050, .95, 4)
                    R.bead(*(p - n_ * U * .055), U * .016, .9)
            # crown and side leaves: broad, curling
            for q, W, lb in (([(.03, -.18), (.04, -.80), (.46, -.92), (.50, -.50)], .115, 7), ([(.06, -.12), (.26, -.52), (.78, -.40), (.70, -.02)], .105, 7),
                         ([(.08, .06), (.42, -.12), (.74, .16), (.52, .40)], .092, 6), ([(.05, .18), (.28, .22), (.48, .50), (.27, .68)], .080, 5),
                         ([(.02, .40), (.16, .52), (.30, .82), (.10, .94)], .058, 5)):
                R.leaf(bez(P(q, sg)), U * W, 1.0, lb)
            R.scroll(ox + sg * U * .17, oy - U * .98, U * .085, np.pi / 2, 1.1, -sg, U * .014, .9, 3, U * .035, ros=False)
            for q in range(4):
                R.bead(ox + sg * U * (.10 + q * .05), oy + U * (1.10 - q * .04), U * (.018 - q * .002), 1)
        R.leaf([(ox, oy - U * .22), (ox, oy - U * .55), (ox, oy - U * 1.12)], U * .135, 1.1, 7)
        # pomegranate with scales
        R.stem([(ox + np.cos(a) * .165 * U, oy + np.sin(a) * .205 * U) for a in np.linspace(0, 2 * np.pi, 90)], U * .020, U * .020, 1.0)
        for r_ in range(8):
            for c_ in range(-3, 4):
                x, y = c_ * .050 + (.025 if r_ % 2 else 0), -.155 + r_ * .042
                if (x / .145) ** 2 + (y / .185) ** 2 < 1:
                    R.bead(ox + x * U, oy + y * U, U * .024, 1.05, 1, .85)
        R.leaf([(ox, oy + U * .22), (ox, oy + U * .55), (ox, oy + U * 1.02)], U * .085, 1.0, 7)
        R.rosette(ox, oy + U * 1.18, U * .070, 6, 1)
    return R


def tracery_panel(w, h):
    """carved door / headboard panel: symmetrical scrolls growing from a vase"""
    R = Relief(w, h)
    cx = w / 2; S = w / 2
    rows = max(1, int(round(h / w / .9)))
    H = h / rows
    for r in range(rows):
        y0 = h - r * H
        R.leaf([(cx, y0 - H * .02), (cx, y0 - H * .5), (cx, y0 - H * .98)], S * .16, 1.1, 8)
        for sg in (1, -1):
            R.scroll(cx + sg * S * .52, y0 - H * .36, S * .33, np.pi / 2 + sg * 1.1, 1.35, -sg, S * .035, 1.0, 7, S * .11)
            R.scroll(cx + sg * S * .50, y0 - H * .78, S * .21, np.pi / 2 + sg * 1.3, 1.25, sg, S * .028, .95, 5, S * .08)
            R.leaf(bez([(cx + sg * S * .08, y0 - H * .08), (cx + sg * S * .45, y0 - H * .02), (cx + sg * S * .75, y0 - H * .10), (cx + sg * S * .92, y0 - H * .02)]), S * .09, .95, 6)
            R.leaf(bez([(cx + sg * S * .06, y0 - H * .55), (cx + sg * S * .22, y0 - H * .66), (cx + sg * S * .16, y0 - H * .92), (cx + sg * S * .34, y0 - H * .97)]), S * .07, .95, 5)
    return R
