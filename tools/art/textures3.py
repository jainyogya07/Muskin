"""python textures3.py OUT [names]: brick, peel (order in which wallpaper comes off), handprint and chalkcard (RGBA cards for decals)"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from texlib import *
import textures as T
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/s/544605272764/scratchpad/tex"; T.OUT = OUT


def brick(): T.tiles("brick", 8, 24, True, ((0, "#1d1411"), (.35, "#38241d"), (.7, "#4d3228"), (1, "#665247")), ((0, "#2a1711"), (1, "#7d5a48")), 71, .9, bevel=.10, gw=.045, grout="#5c564a")


def peel():
    """tile 2.4 m, seams every 0.533 m (4.5 strips would not tile: 4 strips of .6). grey 0 comes off first"""
    u, v = uv(); x = u * 4; sx = np.abs(x - np.round(x)); rn = np.random.default_rng(5)
    warp = noise(31, 2, 60, 1.7) * .035; long_ = n01(33, 1, 90, 1.5, sx=.35, sy=1.6 if False else 1.0); tall = n01(37, 1, 5, 1.0)
    seam = np.clip((sx + warp) / .5, 0, 1); ends = np.minimum(v, 1 - v); ends = np.clip(ends * 2.6 + warp * 1.5, 0, 1)
    f = .52 * seam ** .8 + .30 * n01(34, 1, 40, 1.7) + .18 * ends + .30 * (tall - .5); f += (n01(35, 30, 900, 1.0) - .5) * .07 + (n01(36, 100, 1024, .6, sx=.2) - .5) * .05
    r = np.argsort(np.argsort(f.ravel())).reshape(N, N) / (N * N); r = nd.gaussian_filter(r, .8, mode="wrap")                                        # equal area for every step
    Image.fromarray((np.stack([r] * 3, -1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/peel_a.png")


def rgba(name, c, a): Image.fromarray((np.stack([np.clip(a, 0, 1)] * 3, -1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_a.png")   # only the cover is stored; the colour is in base.json


def handprint():
    """six hands of a small child, 3 x 2 cells"""
    S = 2; W, H = 1024 * S, 1024 * S // 3 * 2; im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); rn = np.random.default_rng(8); cell = W // 3
    for k in range(6):
        ox, oy = (k % 3 + .5) * cell, (k // 3 + .62) * cell; m = -1 if k % 2 else 1; r = np.radians(rn.normal(0, 14)); u = cell / 2.9
        def p(x, y): x *= m; return (ox + (x * np.cos(r) - y * np.sin(r)) * u, oy - (x * np.sin(r) + y * np.cos(r)) * u)
        def blob(x, y, w, h, a=0):
            t = np.linspace(0, 2 * np.pi, 30); ca, sa = np.cos(a), np.sin(a); d.polygon([p(x + w * np.cos(q) * ca - h * np.sin(q) * sa, y + w * np.cos(q) * sa + h * np.sin(q) * ca) for q in t], fill=255)
        blob(.13, -.10, .24, .31, -.3); blob(-.17, -.05, .20, .33, .15); blob(0, .12, .35, .16)
        for i, (x, y, a, l) in enumerate(((-.27, .34, .28, .85), (-.09, .42, .08, 1.0), (.10, .41, -.08, .95), (.27, .31, -.30, .78))):
            for j, q in enumerate((.02, .20, .37)):
                if rn.random() > .08: blob(x - np.sin(a) * q * l * 1.05, y + np.cos(a) * q * l * 1.05, .072 - .006 * j, .082 * l, a)
        blob(.44, .02, .07, .11, -.9); blob(.55, .13, .07, .085, -.8)
        if k in (2, 4):
            for i in range(5): x = -.3 + i * .15; d.line([p(x, -.2), p(x + rn.normal(0, .05), -1.0 + rn.random() * .3)], fill=130, width=int(.10 * u))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(3 * S)), np.float32) / 255; h, w = a.shape; n = np.clip(noise(41, 20, 900, .9)[:h, :w] * .5 + .75, 0, 1); lines = np.clip(noise(42, 90, 700, .5)[:h, :w] * .45 + .8, 0, 1); a = nd.zoom(a * n * lines, 1 / S, order=1)
    c = np.ones(a.shape + (3,)) * [.70, .93, .95]; rgba("handprint", c, a * .95)


def chalkcard():
    """drawings of a five year old, 4 x 2 cells of 512: 0 man with a frame for a head, 1 house with a clock, 2 three children (the smallest crossed out), 3 swings, 4 tally, 5 'Shhh', 6 '2:15', 7 'do baar pe chup'"""
    W, H = 2048, 1024; im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); rn = np.random.default_rng(12)
    def L(c, pts, w=9, close=False):
        p = np.array(pts, float); p = np.r_[p, p[:1]] if close else p; q = []
        for a, b in zip(p[:-1], p[1:]): n = max(3, int(np.hypot(*(b - a)) * 26)); q += [a + (b - a) * t for t in np.linspace(0, 1, n)[: -1]]
        q = np.array(q + [p[-1]]); q += nd.gaussian_filter1d(rn.normal(0, 1, q.shape), 5, axis=0) * .022; o = np.array([(c % 4) * 512, (c // 4) * 512]); q = q * 460 + 26 + o
        for r in (0, 1): d.line([tuple(x + rn.normal(0, 1.4, 2)) for x in q], fill=235 if r else 170, width=w - 3 * r, joint="curve")
    def ring(c, x, y, r, n=18, k=1.0): L(c, [[x + r * np.cos(t), y + r * k * np.sin(t)] for t in np.linspace(.3, 2 * np.pi + .45, n)])
    # 0
    L(0, [[.28, .06], [.74, .03], [.76, .36], [.27, .38]], 10, True); L(0, [[.33, .10], [.69, .08], [.70, .32], [.32, .33]], 7, True)
    for x, y in ((.42, .16), (.55, .15), (.64, .22), (.44, .27), (.56, .27)): ring(0, x, y, .035, 9); L(0, [[x - .012, y - .008], [x - .010, y - .004]], 6); L(0, [[x + .012, y - .008], [x + .014, y - .004]], 6)
    L(0, [[.5, .38], [.5, .70]]); L(0, [[.5, .45], [.16, .58], [.07, .74]]); L(0, [[.5, .45], [.84, .55], [.95, .72]]); L(0, [[.5, .70], [.36, .97], [.29, .98]]); L(0, [[.5, .70], [.62, .97], [.70, .97]])
    for a, b in ((.07, .74), (.95, .72)):
        for k in (-.05, 0, .05): L(0, [[a, b], [a + k, b + .10]], 6)
    # 1
    L(1, [[.12, .95], [.13, .42], [.88, .40], [.87, .95]], 9, True); L(1, [[.06, .44], [.50, .08], [.95, .42]]); ring(1, .5, .30, .085); L(1, [[.5, .30], [.545, .275]], 6); L(1, [[.5, .30], [.56, .30]], 6); L(1, [[.42, .95], [.42, .68], [.58, .67], [.59, .95]])
    for x in (.24, .72): L(1, [[x, .52], [x + .11, .52], [x + .11, .64], [x, .64]], 7, True); L(1, [[x + .055, .52], [x + .055, .64]], 5)
    # 2
    for x, s in ((.18, 1.0), (.50, .82), (.80, .60)):
        b = .94; ring(2, x, b - .62 * s, .085 * s, 12); L(2, [[x, b - .53 * s], [x, b - .25 * s]]); L(2, [[x - .13 * s, b - .36 * s], [x, b - .44 * s], [x + .13 * s, b - .36 * s]]); L(2, [[x - .10 * s, b], [x, b - .25 * s], [x + .10 * s, b]])
        L(2, [[x - .03 * s, b - .60 * s], [x, b - .575 * s], [x + .035 * s, b - .60 * s]], 5)
    for k in range(3): L(2, [[.64 + .03 * k, .50 + .02 * k], [.97 - .02 * k, .97]], 11); L(2, [[.97, .48 + .03 * k], [.63 + .02 * k, .96]], 11)
    # 3
    L(3, [[.04, .95], [.10, .15], [.92, .13], [.97, .95]], 10)
    for i, x in enumerate((.22, .41, .60, .79)):
        k = (.0, .03, -.02, .13)[i]; L(3, [[x - .05, .15], [x - .05 + k, .72 - abs(k)]], 6); L(3, [[x + .05, .15], [x + .05 + k, .72 - abs(k) * 1.4]], 6); L(3, [[x - .07 + k, .72 - abs(k)], [x + .07 + k, .72 - abs(k) * 1.4]], 9)
    # 4
    for r in range(3):
        for g in range(4 if r < 2 else 2):
            x0, y0 = .05 + g * .24, .10 + r * .30
            for k in range(4): L(4, [[x0 + k * .04, y0], [x0 + k * .04 + rn.normal(0, .008), y0 + .19]], 8)
            if not (r == 2 and g == 1): L(4, [[x0 - .025, y0 + .15], [x0 + .15, y0 + .04]], 8)
    G = {"S": [[[.9, .15], [.5, 0], [.1, .2], [.45, .48], [.9, .72], [.5, 1], [.05, .85]]], "h": [[[.15, 0], [.15, 1]], [[.15, .62], [.5, .45], [.8, .6], [.8, 1]]], "2": [[[.1, .2], [.5, 0], [.85, .25], [.1, 1], [.95, .97]]], ":": [[[.4, .3], [.45, .34]], [[.4, .75], [.45, .79]]], "1": [[[.25, .2], [.55, 0], [.55, 1]]], "5": [[[.9, 0], [.2, .02], [.15, .42], [.6, .38], [.9, .68], [.55, 1], [.1, .9]]],
         "d": [[[.8, 0], [.8, 1]], [[.8, .6], [.45, .45], [.1, .75], [.45, 1], [.8, .85]]], "o": [[[.5, .45], [.12, .7], [.5, 1], [.88, .7], [.5, .45]]], "b": [[[.2, 0], [.2, 1]], [[.2, .6], [.55, .45], [.9, .75], [.55, 1], [.2, .88]]], "a": [[[.8, .5], [.4, .45], [.1, .75], [.45, 1], [.8, .8]], [[.8, .48], [.82, 1]]], "r": [[[.2, .45], [.2, 1]], [[.2, .65], [.5, .45], [.8, .55]]], "p": [[[.2, .45], [.2, 1.4]], [[.2, .55], [.6, .45], [.9, .7], [.55, .98], [.2, .9]]], "e": [[[.1, .72], [.88, .68], [.5, .45], [.1, .72], [.5, 1], [.9, .9]]], "c": [[[.85, .55], [.45, .45], [.1, .72], [.45, 1], [.88, .9]]], "u": [[[.15, .45], [.15, .85], [.5, 1], [.8, .8]], [[.8, .45], [.82, 1]]]}
    def text(c, t, x, y, k, w=10):
        for q in t:
            if q != " ":
                for s in G[q]: L(c, [[x + a * k * .62, y + b * k + (rn.random() - .5) * .02] for a, b in s], w)
            x += k * (.80 if q != " " else .45)
    text(5, "Shhh", .04, .30, .33, 13); text(6, "2:15", .06, .28, .31, 14); text(7, "do baar", .03, .12, .17); text(7, "pe chup", .06, .52, .17)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.0)), np.float32) / 255; g = noise(51, 60, 1024, .35)[:H, :W]; a *= np.clip(g * .55 + .62, 0, 1) * np.clip(noise(52, 2, 40, 1.3)[:H, :W] * .16 + .85, .3, 1); rgba("chalkcard", np.ones(a.shape + (3,)) * [.80, .79, .74], a)


JOBS = dict(brick=brick, peel=peel, handprint=handprint, chalkcard=chalkcard)
if __name__ == "__main__":
    for n in sys.argv[2:] or JOBS: JOBS[n](); print(n, flush=True)
