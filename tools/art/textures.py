"""python textures.py OUT [name…]  — builds the tileable library in parallel."""
import sys, os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from multiprocessing import Pool
from texlib import *

OUT = sys.argv[1]


def wood_grain(seed, rings=26, stretch=16):
    """long grain along V"""
    u, v = uv()
    w = noise(seed, 1, 60, 1.9, 1, 9) * 0.03
    g = np.sin((u + w) * 2 * np.pi * rings) * 0.5 + 0.5
    fib = n01(seed + 1, 30, 1024, 0.7, 1, stretch * 2)
    pore = smooth(n01(seed + 2, 90, 1024, 0.35, 1, 26), 0.62, 0.86)
    return g, fib, pore


def wallpaper(kind="green"):
    u, v = uv()
    # ogee damask: 4 columns x 3 rows, half drop
    cols, rows = 4, 3
    def cell(ou, ov):
        x = (np.mod(u * cols + ou, 1) - 0.5) / cols * rows * 0.95
        y = np.mod(v * rows + ov, 1) - 0.5
        return np.abs(x) , y
    m = np.zeros((N, N), np.float32)
    for ou, ov in ((0, 0), (0.5, 0.5)):
        x, y = cell(ou, ov)
        r = np.hypot(x, y * 0.8)
        a = np.arctan2(x, -y)
        # petals
        pet = 0.20 + 0.055 * np.cos(a * 9) + 0.05 * np.cos(a * 2)
        m = np.maximum(m, smooth(pet - r, 0, 0.006) * (1 - smooth(np.abs(np.sin(a * 4.5)) * 0.03 + 0.004 - np.abs(r - 0.13) * 0.25, 0, 0.004)))
        m = np.maximum(m, smooth(0.045 - np.hypot(x, y * 0.7), 0, 0.005))
        # scroll leaves
        for sy, sc, tw in ((-0.28, 1, 0.9), (0.27, 1.0, -0.8), (0.40, 0.6, 1.2), (-0.41, 0.6, -1.1)):
            xx, yy = x - 0.085 * sc, y - sy
            c, s = np.cos(tw), np.sin(tw)
            px, py = (xx * c + yy * s) / sc, (-xx * s + yy * c) / sc
            leaf = 0.045 * np.sqrt(np.clip(1 - (py / 0.13) ** 2, 0, 1)) * (1 + 0.25 * np.sin(py * 95)) - np.abs(px + 1.8 * py**2)
            vein = smooth(np.abs(px + 1.8 * py**2) - 0.003, 0, 0.003)
            m = np.maximum(m, smooth(leaf, 0, 0.004) * vein)
        og = np.abs(x - (0.18 + 0.14 * np.cos(y * 2 * np.pi)))
        m = np.maximum(m, smooth(0.0085 + 0.004 * np.cos(y * 60) - og, 0, 0.004))
    fib = n01(11, 60, 1024, 0.5)
    stain = smooth(n01(12, 1, 24, 1.9), 0.5, 0.78)
    drip = smooth(n01(13, 2, 200, 1.4, 1, 14), 0.56, 0.86)
    wear = smooth(n01(14, 6, 700, 1.15), 0.60, 0.78)
    seam = smooth(0.0022 - np.abs(np.mod(u * 2, 1) - 0.0), 0, 0.0012) + smooth(0.0022 - np.abs(np.mod(u * 2, 1) - 1.0), 0, 0.0012)
    if kind == "green":
        base, gold, dirt = ramp(fib, (0, "#22312b"), (1, "#30443a")), ramp(fib, (0, "#7a693f"), (1, "#a08c58")), col("#2a2115")
    else:
        base, gold, dirt = ramp(fib, (0, "#4b2320"), (1, "#5d2f29")), ramp(fib, (0, "#8a6c42"), (1, "#a98b5a")), col("#1d1310")
    mm = m * (1 - wear * 0.75)
    a = mix(base, gold, mm * 0.62)
    a = mix(a, a * 0.55 + dirt * 0.25, stain * 0.55)
    a = mix(a, dirt, drip * 0.28)
    a = mix(a, a * 0.5, np.clip(seam, 0, 1) * 0.7)
    h = m * 0.5 + fib * 0.22 + noise(15, 2, 30, 1.6) * 0.10 - np.clip(seam, 0, 1) * 0.7
    save(OUT, "wall_" + kind, a, h, 0.72 - mm * 0.28 + stain * 0.12, 2.2)


def nursery():
    u, v = uv()
    fib = n01(21, 60, 1024, 0.5)
    a = ramp(fib, (0, "#a9b3ae"), (1, "#c2c9bf"))
    stripe = smooth(np.abs(np.mod(u * 8, 1) - 0.5), 0.23, 0.25)
    a = mix(a, col("#8fa5ad"), stripe * 0.35)
    def ell(x, y, cx, cy, rx, ry, rot=0):
        c, s = np.cos(rot), np.sin(rot)
        px, py = (x - cx) * c + (y - cy) * s, -(x - cx) * s + (y - cy) * c
        return 1 - np.hypot(px / rx, py / ry)
    for i in range(4):
        for j in range(4):
            x = np.mod(u * 4 - i + (0.5 if j % 2 else 0) + 2, 4) - 0.5
            y = np.mod(v * 4 - j + 2, 4) - 0.5
            if (i + j) % 2 == 0:
                f = -1 if j % 2 else 1
                xx = x * f
                body = np.maximum.reduce([ell(xx, y, 0, 0, .2, .145), ell(xx, y, .2, -.05, .105, .1)])
                for lx in (-.12, -.04, .06, .13):
                    body = np.maximum(body, np.minimum((0.032 - np.abs(xx - lx)) * 8, (0.115 - np.abs(y - .13)) * 8))
                tr = np.minimum((0.026 - np.abs(xx - .30 - 0.05 * np.sin((y - .02) * 16))) * 10, (0.12 - np.abs(y - .05)) * 8)
                body = np.maximum(body, tr)
                ear = ell(xx, y, .13, -.05, .07, .085)
                a = mix(a, col("#6f7f8b"), smooth(body, 0, 0.06))
                a = mix(a, col("#8d8f98"), smooth(ear, 0, 0.08))
                a = mix(a, col("#2b2f33"), smooth(ell(xx, y, .235, -.075, .012, .012), 0, .3))
            else:
                r, th = np.hypot(x, y), np.arctan2(y, x)
                star = 0.085 / np.cos(np.mod(th + np.pi / 10 + np.pi / 2, 2 * np.pi / 5) - np.pi / 5) * 0.62 * (1 + .55 * np.abs(np.cos(th * 2.5 + np.pi / 4 + np.pi / 2 * 0))) - r
                a = mix(a, col("#b59a58"), smooth(star, 0, 0.01))
    st = smooth(n01(22, 1, 30, 1.8), 0.45, 0.8)
    a = mix(a, col("#6d5a3c") * a * 1.5, st * 0.75)
    a = mix(a, col("#23221c"), smooth(n01(23, 8, 500, 1.2), 0.66, 0.85) * 0.75)
    save(OUT, "wall_nursery", a, fib * 0.3 + noise(24, 2, 40, 1.5) * 0.12, 0.85, 1.8)


def herringbone():
    # plank 1x6 units, period 12 units => tile 1.44 m with 12 cm planks
    n = 12
    u, v = uv()
    X, Y = u * n, v * n
    L = 6
    a_ = np.floor(X).astype(int); b_ = np.floor(Y).astype(int)
    d = np.mod(a_ - b_, 2 * L)
    horiz = d < L
    # horizontal plank: starts where (x-y) mod 2L == 0
    s = np.where(horiz, d, 0)
    x0 = a_ - s
    t = np.where(~horiz, 2 * L - 1 - d, 0)
    y0 = b_ - t
    lx = np.where(horiz, X - x0, Y - y0)          # along
    ly = np.where(horiz, Y - b_, X - a_)          # across
    pid = np.where(horiz, np.mod(x0, n) * 31 + np.mod(b_, n) * 977 + 5, np.mod(a_, n) * 53 + np.mod(y0, n) * 1571 + 9)
    r = np.random.default_rng(3); tab = r.random((40000, 4)).astype(np.float32)
    R = tab[pid % 40000]
    e = np.minimum(np.minimum(lx, L - lx), np.minimum(ly, 1 - ly))
    gap = 1 - smooth(e, 0.012, 0.045)
    # grain sampled per plank from a big vertical-grain sheet
    g, fib, pore = wood_grain(31, 40)
    iu = ((ly / n + R[..., 0]) * N).astype(int) % N
    iv = ((lx / n + R[..., 1]) * N).astype(int) % N
    G, F, P = g[iv, iu], fib[iv, iu], pore[iv, iu]
    tone = R[..., 2]
    c = ramp(np.clip(G * 0.45 + F * 0.4 + tone * 0.35 - 0.1, 0, 1), (0, "#2a170c"), (0.5, "#4f2f18"), (1, "#7b5230"))
    c = c * (0.72 + 0.5 * R[..., 3:4])
    c = mix(c, col("#120a06"), P * 0.6)
    c = mix(c, col("#0b0705"), gap * 0.9)
    scr = smooth(n01(34, 3, 900, 1.0, 1, 5), 0.66, 0.78) * 0.5 + smooth(n01(35, 3, 900, 1.0, 6, 1), 0.68, 0.8) * 0.5
    dust = smooth(n01(36, 1, 200, 1.5), 0.45, 0.8)
    c = mix(c, col("#6d6152"), dust * 0.13 + scr * 0.12)
    h = (1 - gap) * 1.0 + F * 0.10 - P * 0.12 + (tone - .5) * 0.22 + (ly - .5) * (R[..., 1] - .5) * .35
    save(OUT, "parquet", c, h, 0.27 + dust * 0.26 + scr * 0.22 + F * 0.10 + gap * 0.4, 3.2, aoamt=.5)


def wood(name, dark, mid, light, seed, rough=0.42, raw=False):
    g, f, p = wood_grain(seed, 18)
    t = np.clip(g * 0.4 + f * 0.55, 0, 1)
    c = ramp(t, (0, dark), (0.5, mid), (1, light))
    c = mix(c, col(dark) * 0.45, p * 0.7)
    dust = smooth(n01(seed + 5, 1, 300, 1.4), 0.5, 0.8)
    scr = smooth(n01(seed + 6, 4, 1000, 0.9, 1, 7), 0.68, 0.8)
    c = mix(c, col("#7a6b58"), scr * 0.22 + dust * 0.08)
    h = f * 0.35 - p * 0.4 - scr * 0.2 + g * 0.15
    save(OUT, name, c, h * (2.2 if raw else 1), rough + dust * 0.2 + scr * 0.2, 2.6)


def plaster():
    f = n01(41, 40, 1024, 0.6); b = n01(42, 1, 60, 1.6)
    d, _, _ = voronoi(43, 60, warp=(noise(44, 2, 200, 1.6) * 0.012, noise(45, 2, 200, 1.6) * 0.012))
    crack = (1 - smooth(d[..., 1] - d[..., 0], 0.0006, 0.0026)) * smooth(n01(46, 1, 6, 1.5), 0.52, 0.66)
    st = smooth(n01(47, 1, 16, 1.7), 0.52, 0.8)
    ring = np.exp(-((n01(47, 1, 16, 1.7) - 0.56) / 0.012) ** 2)
    c = ramp(f * 0.5 + b * 0.5, (0, "#8b8577"), (1, "#b3ac9b"))
    c = mix(c, c * col("#a58457") * 1.25, st * 0.6)
    c = mix(c, col("#5b4527"), ring * 0.45)
    c = mix(c, col("#26211a"), crack * 0.9)
    save(OUT, "plaster", c, f * 0.2 + b * 0.5 - crack * 1.0, 0.92, 2.4)


def marble(name, base, vein, seed, rough):
    w1, w2 = noise(seed, 1, 300, 1.7), noise(seed + 1, 1, 300, 1.7)
    v = np.zeros((N, N), np.float32)
    for i, (n_, w) in enumerate(((9, .006), (26, .0032), (90, .0016))):
        d, _, _ = voronoi(seed + 2 + i, n_, warp=(w1 * 0.035, w2 * 0.035))
        k = smooth(n01(seed + 8 + i, 1, 10, 1.4), 0.4, 0.62)
        v = np.maximum(v, np.exp(-((d[..., 1] - d[..., 0]) / w) ** 2) * k * (1 - i * 0.25))
        v = np.maximum(v, np.exp(-((d[..., 1] - d[..., 0]) / (w * 8)) ** 2) * k * 0.28)
    cl = n01(seed + 20, 1, 200, 1.6)
    c = mix(ramp(cl, (0, base[0]), (1, base[1])), col(vein), np.clip(v, 0, 1) * 0.85)
    scr = smooth(n01(seed + 21, 5, 1000, 0.9), 0.64, 0.8); dirt = smooth(n01(seed + 22, 1, 120, 1.5), .5, .8)
    c = mix(c, c * 0.72, dirt * .5)
    save(OUT, name, c, -scr * 0.15 + cl * 0.05, rough + scr * 0.22 + dirt * 0.2, 1.2)


def carpet():
    """runner, 1.3 m wide (U) x 2.6 m (V)"""
    u, v = uv()
    x = np.abs(u - 0.5) * 2; V = v * 2
    red, navy, cream, gold = col("#4d1512"), col("#161a28"), col("#a7946d"), col("#7d5a28")
    c = np.broadcast_to(red, (N, N, 3)).copy()
    y4 = np.abs(np.mod(V * 2, 1) - 0.5) * 2
    dia = x * 1.35 + y4
    for th, cc in ((0.98, navy), (0.92, gold), (0.88, red * 1.15), (0.62, cream), (0.57, navy), (0.34, red), (0.2, gold), (0.13, cream)):
        c = np.where((dia < th)[..., None], cc, c)
    th = np.arctan2(np.mod(V * 2, 1) - 0.5, (u - 0.5) * 1.35)
    ro = np.hypot(np.mod(V * 2, 1) - 0.5, (u - .5) * 1.35)
    pet = ro < 0.16 + 0.04 * np.cos(th * 8)
    c = np.where((pet & (np.mod(th * 8 / np.pi, 2) > .35))[..., None], cream * .9, c)
    lat = (np.abs(np.sin(u * 34 * np.pi) * np.sin(v * 68 * np.pi)) > 0.93) & (dia > 1.0)
    c = np.where(lat[..., None], gold, c)
    for lo, hi, cc in ((0.72, 0.74, cream), (0.74, 0.93, navy), (0.93, 0.95, cream), (0.95, 1.1, red * .8)):
        c = np.where(((x > lo) & (x <= hi))[..., None], cc, c)
    b = (x > 0.76) & (x < 0.91)
    bm = np.sin(V * 2 * np.pi * 12) * 0.075 + 0.835
    c = np.where((b & (np.abs(x - bm) < 0.014))[..., None], gold, c)
    fl = np.hypot((x - 0.835) * 0.65, (np.mod(V * 12, 1) - .5) / 12) < 0.022
    c = np.where((b & fl)[..., None], cream, c)
    px, py = np.sin(u * np.pi * 420), np.sin(v * np.pi * 760)
    kn = px * py
    f = n01(51, 80, 1024, 0.3)
    wear = smooth(0.62 - x + noise(52, 1, 200, 1.4) * 0.07, 0.0, 0.5)
    c = c * (0.62 + 0.5 * f[..., None] + kn[..., None] * 0.10)
    c = mix(c, col("#5e4c38"), wear * 0.42)
    c = mix(c, col("#120c08"), smooth(n01(53, 1, 40, 1.6), 0.58, 0.85) * 0.6)
    save(OUT, "carpet", c, kn * 0.25 + f * 0.8 - wear * 0.3, 0.97, 2.4)


def tiles(name, nx, ny, brick, colsA, colsB, seed, rough, checker=False, bevel=0.05, gw=0.012, grout="#4a4238"):
    u, v = uv()
    Y = v * ny; j = np.floor(Y).astype(int)
    X = u * nx + (0.5 * (j % 2) if brick else 0); i = np.floor(X).astype(int)
    fx, fy = X - i, Y - j; i = np.mod(i, nx)
    asp = (1 / nx) / (1 / ny)
    e = np.minimum(np.minimum(fx, 1 - fx) * asp, np.minimum(fy, 1 - fy))
    wob = noise(seed + 9, 20, 300, 1.2) * 0.003
    g = 1 - smooth(e + wob, gw, gw + 0.012)
    r = np.random.default_rng(seed); T = r.random((nx * ny, 4))[(j % ny) * nx + i].astype(np.float32)
    f = n01(seed + 1, 3, 600, 1.2)
    c = ramp(f * 0.6 + T[..., 0] * 0.4, *colsA)
    if checker:
        c = np.where((((i + j) % 2) == 0)[..., None], c, ramp(f * 0.6 + T[..., 0] * 0.4, *colsB))
    cr, _, _ = voronoi(seed + 2, 1400, warp=(noise(seed + 3, 4, 400, 1.3) * 0.004,) * 2)
    craze = (1 - smooth(cr[..., 1] - cr[..., 0], 0.0002, 0.0009)) * (T[..., 1] > 0.55) * 0.55
    chip = smooth(n01(seed + 4, 12, 600, 1.1), 0.7, 0.76) * (e < 0.10)
    grime = smooth(n01(seed + 5, 1, 160, 1.5), 0.48, 0.8)
    c = mix(c, col("#3b3022"), craze * 0.5 + grime * 0.22 + smooth(0.07 - e, 0, .06) * 0.28)
    c = mix(c, col("#87796a"), chip * 0.8)
    c = mix(c, col(grout) * (0.6 + 0.7 * f[..., None]), g)
    tilt = (fx - .5) * (T[..., 2] - .5) * .5 + (fy - .5) * (T[..., 3] - .5) * .5
    h = smooth(e, gw, gw + bevel) * 1.0 + tilt - chip * 0.4 - craze * 0.03 + f * 0.05
    save(OUT, name, c, h, rough + grime * 0.25 + g * 0.6 + chip * 0.4, 5.0, aoamt=.45)


def lath():
    """broken plaster over wood lath, hidden corridor"""
    u, v = uv()
    n_ = 26
    y = v * n_; j = np.floor(y).astype(int); fy = y - j
    r = np.random.default_rng(61); T = r.random((n_, 3)).astype(np.float32)[j % n_]
    g, f, p = wood_grain(62, 14)
    G, F, P = g.T, f.T, p.T
    gap = smooth(np.abs(fy - 0.5), 0.36, 0.42)
    wc = ramp(np.clip(F * .6 + G * .25 + T[..., 0] * .3 - .1, 0, 1), (0, "#2b2016"), (.5, "#55422d"), (1, "#7d6749"))
    wc = mix(wc, col("#0a0705"), gap * 0.95)
    wh = (1 - gap) * 0.9 + F * 0.12 + T[..., 1] * 0.15
    m0 = n01(63, 1, 400, 1.45)
    pl = smooth(m0, 0.50, 0.515)
    nd_ = blur(pl, 5)
    pf = n01(64, 10, 1024, 0.9)
    d, _, _ = voronoi(65, 90, warp=(noise(66, 2, 200, 1.5) * .012, noise(67, 2, 200, 1.5) * .012))
    cr = 1 - smooth(d[..., 1] - d[..., 0], 0.0005, 0.0024)
    pc = mix(ramp(pf, (0, "#6d6656"), (1, "#9a917d")), col("#2a241b"), cr * .8)
    pc = mix(pc, col("#5a4326"), smooth(n01(68, 1, 20, 1.6), .5, .8) * .5)
    c = mix(wc, pc, pl) * (0.65 + 0.35 * np.where(pl > .5, 1, 1 - nd_ * .7))[..., None]
    h = mix(wh, 2.0 + pf * 0.25 - cr * .5, pl)
    save(OUT, "lath", c, h, 0.93, 5.0, aoamt=.35)


def slate():
    u, v = uv(); nx, ny = 10, 14
    Y = v * ny; j = np.floor(Y).astype(int); X = u * nx + .5 * (j % 2); i = np.floor(X).astype(int)
    fx, fy = X - i, Y - j; i %= nx
    r = np.random.default_rng(71); T = r.random((nx * ny, 4)).astype(np.float32)[(j % ny) * nx + i]
    f = n01(72, 4, 1000, 1.1); e = np.minimum(fx, 1 - fx)
    lower = 1 - smooth(1 - fy + noise(73, 10, 200, 1.1) * .02, 0.0, 0.05)
    c = ramp(f * .5 + T[..., 0] * .5, (0, "#1b1f25"), (.6, "#2e343c"), (1, "#474c50"))
    c = mix(c, col("#3a4428"), smooth(n01(74, 2, 500, 1.2), .56, .74) * .55)
    gap = 1 - smooth(e, .012, .03)
    c = c * (1 - .8 * np.maximum(gap, lower))[..., None]
    h = fy * 1.2 + T[..., 1] * .5 + f * .35 - gap * .8
    save(OUT, "slate", c, h, .38 + f * .3, 5.0, aoamt=.35)


def ground():
    f = n01(81, 3, 1024, 1.05); big = n01(82, 1, 12, 1.6)
    d, i, _ = voronoi(83, 2600, warp=(noise(84, 8, 300, 1.2) * .002,) * 2)
    r = np.random.default_rng(85); peb = smooth(.0075 - d[..., 0], 0, .004) * (r.random(2600)[i[..., 0]] > .82)
    gr = smooth(n01(86, 60, 1024, .25, 1, 4) * .6 + n01(87, 2, 60, 1.2) * .7, .60, .78)
    pud = smooth(.47 - big + noise(88, 4, 200, 1.4) * .02, 0, .05)
    c = ramp(f, (0, "#17110b"), (.6, "#33281b"), (1, "#4c3e2b"))
    c = mix(c, ramp(f, (0, "#141a0c"), (1, "#37411f")), gr * .85)
    c = mix(c, ramp(f, (0, "#4a453d"), (1, "#77706a")), peb)
    c = mix(c, col("#0d0b08"), pud * .8)
    h = mix(f * .8 + gr * .5 + peb * .6, 0.12, pud)
    save(OUT, "ground", c, h, mix(.62 + .2 * f, .05, pud), 7.0, aoamt=.5)


def asphalt():
    d, i, _ = voronoi(91, 30000, k=2)
    r = np.random.default_rng(92); t = r.random(30000).astype(np.float32)[i[..., 0]]
    f = n01(93, 2, 400, 1.3)
    st = smooth(.0045 - d[..., 0], 0, .0022)
    c = ramp(t * st * .8 + f * .2, (0, "#0d0d0f"), (.6, "#25262a"), (1, "#4a4a4c"))
    pud = smooth(n01(94, 1, 20, 1.6), .54, .60)
    c = mix(c, c * .45, pud)
    save(OUT, "asphalt", c, mix(st * .7 + f * .3, .25, pud * .9), mix(.55, .06, pud), 3.0)


def ashlar():
    tiles("ashlar", 3, 6, True, ((0, "#4d4a45"), (1, "#7e786d")), None, 101, .8, bevel=.04, gw=.014, grout="#2a2824")


def leaves():
    d = np.full((N, N), -9, np.float32); idc = np.zeros((N, N), np.float32); shade = np.zeros((N, N), np.float32); nzx = np.zeros((N, N), np.float32)
    r = np.random.default_rng(111); u, v = np.meshgrid(np.arange(-46, 46), np.arange(-46, 46))
    for k in range(5200):
        cx, cy = r.integers(0, N, 2); a = r.uniform(0, 6.28); L = r.uniform(24, 44); z = k / 5200
        px = (u * np.cos(a) + v * np.sin(a)) / L; py = (-u * np.sin(a) + v * np.cos(a)) / (L * .5)
        ins = (np.abs(py) < np.sqrt(np.clip(1 - px**2, 0, 1)) * (1 - .3 * px))
        ys, xs = np.nonzero(ins); Y, X = (ys - 46 + cy) % N, (xs - 46 + cx) % N
        q = z * 3 + (1 - np.abs(py[ys, xs])) * .10 - np.exp(-(py[ys, xs] / .06) ** 2) * .08
        d[Y, X] = q; idc[Y, X] = r.random(); shade[Y, X] = np.exp(-(py[ys, xs] / .07) ** 2)
    h = d - d.min(); f = n01(112, 5, 900, 1.0)
    c = ramp(idc * .7 + f * .3, (0, "#0c1409"), (.6, "#1d2c14"), (.93, "#33421c"), (1, "#5b4a22"))
    c = mix(c, c * 1.7, shade * .35) * (0.25 + .75 * smooth(h, 0, 11))[..., None]
    save(OUT, "leaves", c, h * .6, .42 + f * .3, 3.5, aoamt=.12)


def bark():
    d, _, _ = voronoi(121, 420, warp=(noise(122, 2, 200, 1.4) * .02, noise(123, 1, 60, 1.5, 1, 1) * .10))
    f = n01(124, 6, 1000, 1.0, 1, 3); e = d[..., 1] - d[..., 0]
    h = smooth(e, 0, .018) + f * .5
    c = ramp(np.clip(h * .7, 0, 1), (0, "#0c0907"), (.5, "#2d241b"), (1, "#54473a"))
    c = mix(c, col("#3a4a2a"), smooth(n01(125, 2, 300, 1.2), .6, .8) * .35)
    save(OUT, "bark", c, h, .8, 7.0, aoamt=.35)


def painted_metal(name, paint, seed, amt=.55, rough=.4):
    f = n01(seed, 4, 1024, 1.0); m0 = n01(seed + 1, 1, 700, 1.35)
    ch = smooth(m0, amt, amt + .015); ru = smooth(m0, amt - .06, amt + .02)
    rc = ramp(f, (0, "#241008"), (.5, "#5a2a12"), (1, "#8a4a1e"))
    p = ramp(f * .4 + n01(seed + 2, 1, 60, 1.5) * .6, (0, paint[0]), (1, paint[1]))
    p = mix(p, col("#5b2f14"), smooth(n01(seed + 3, 1, 300, 1.4, 1, 10), .58, .85) * .5)
    p = mix(p, p * .5 + rc * .3, ru * .6)
    c = mix(p, rc, ch)
    save(OUT, name, c, (1 - ch) * .7 + f * (.08 + .6 * ch), mix(rough + f * .12, .92, ch), 3.4)


def fabric(name, a, b, seed, freq=300, rough=.95, st=1.6, fold=.0):
    u, v = uv()
    w = np.maximum(np.sin(u * np.pi * 2 * freq) * np.sign(np.sin(v * np.pi * freq * 2)), np.sin(v * np.pi * 2 * freq + 1.2) * .8)
    f = n01(seed, 30, 1024, .6); b_ = n01(seed + 1, 1, 60, 1.6)
    c = ramp(np.clip(f * .5 + b_ * .4 + w * .10, 0, 1), (0, a), (1, b))
    c = mix(c, col("#3a2c1c") * c * 2.2, smooth(n01(seed + 2, 1, 60, 1.6), .55, .85) * .55)
    save(OUT, name, c, w * .3 + f * .4 + noise(seed + 3, 2, 14, 1.4) * fold, rough, st, size=1024)


def brass():
    f = n01(131, 5, 1024, .8); scr = smooth(n01(132, 4, 1024, .8, 1, 8), .66, .8); t = smooth(n01(133, 1, 200, 1.4), .45, .78)
    c = mix(ramp(f, (0, "#8a6a30"), (1, "#c09a4e")), ramp(f, (0, "#2a2114"), (1, "#4a4530")), t * .8)
    save(OUT, "brass", c, f * .1 - scr * .12 - t * .05, .26 + t * .4 + scr * .1, 1.6, metal=1 - t * .35, size=1024)


def leather():
    d, i, _ = voronoi(141, 9000, warp=(noise(142, 4, 300, 1.2) * .003,) * 2)
    e = smooth(d[..., 1] - d[..., 0], 0, .0035); f = n01(143, 1, 200, 1.4)
    d2, _, _ = voronoi(144, 60, warp=(noise(145, 2, 200, 1.4) * .02,) * 2)
    cr = (1 - smooth(d2[..., 1] - d2[..., 0], .0004, .003)) * smooth(f, .5, .7)
    c = mix(ramp(f * .7 + e * .3, (0, "#1a100b"), (1, "#3b2418")), col("#6d5238"), cr * .7)
    save(OUT, "leather", c, e * .6 - cr * .8, .42 + cr * .4 + f * .12, 2.6, size=1024)


JOBS = {
    "wall_green": wallpaper, "wall_red": lambda: wallpaper("red"), "wall_nursery": nursery, "parquet": herringbone,
    "wood_dark": lambda: wood("wood_dark", "#1a0d07", "#38200f", "#5a3820", 201, .36),
    "wood_raw": lambda: wood("wood_raw", "#2b2119", "#574633", "#80694c", 221, .85, True),
    "plaster": plaster, "marble": lambda: marble("marble", ("#9c968c", "#c9c3b7"), "#3f3b38", 301, .16),
    "marble_black": lambda: marble("marble_black", ("#0b0b0d", "#19191c"), "#8d8574", 331, .14),
    "carpet": carpet,
    "floor_tile": lambda: tiles("floor_tile", 4, 4, False, ((0, "#a29c8e"), (1, "#c9c4b4")), ((0, "#1c1d1f"), (1, "#2f3032")), 401, .2, True, gw=.008),
    "metro": lambda: tiles("metro", 6, 12, True, ((0, "#a5a89f"), (1, "#c9cbc0")), None, 421, .14, bevel=.09, gw=.02),
    "lath": lath, "slate": slate, "ground": ground, "asphalt": asphalt, "ashlar": ashlar, "leaves": leaves, "bark": bark,
    "metal_red": lambda: painted_metal("metal_red", ("#5a1511", "#7d221a"), 501),
    "metal_white": lambda: painted_metal("metal_white", ("#99998f", "#c0bfb2"), 521, .70, .24),
    "metal_car": lambda: painted_metal("metal_car", ("#39444a", "#4d5a60"), 541, .72, .22),
    "linen": lambda: fabric("linen", "#8f8672", "#b9b09a", 601), "suit": lambda: fabric("suit", "#0f1012", "#232428", 611, 340),
    "coat": lambda: fabric("coat", "#14110e", "#322a21", 621, 180, st=2.4), "velvet": lambda: fabric("velvet", "#2a0a0c", "#4d1216", 631, 480, .8),
    "brass": brass, "leather": leather,
}


def run(n):
    JOBS[n]()
    return n


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[2:] or list(JOBS)
    with Pool(4) as p:
        for n in p.imap_unordered(run, names, chunksize=1):
            print(n, flush=True)
