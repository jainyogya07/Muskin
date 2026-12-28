"""python textures2.py OUT [name…]  second library: carved trim, damask, oak, marble floor, runner, cobble, iron."""
import sys, os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from multiprocessing import Pool
import texlib
from texlib import *
import ornament as orn

OUT = sys.argv[1]


def fit(a, h=N, w=N):
    return np.asarray(Image.fromarray(a.astype(np.float32)).resize((w, h), Image.LANCZOS))


def oak(seed, boards, vfreq=1.0, ring=95.0, long_=1.0):
    """plain-sawn oak: distance from a wandering pith gives cathedral arches. returns tone, late wood, pores, board id"""
    u, v = uv()
    b = np.floor(u * boards).astype(int); fu = u * boards - b
    r = np.random.default_rng(seed); R = r.random((boards, 8)).astype(np.float32)[b % boards]
    width = 1.0 / boards
    wob = noise(seed + 1, 1, 14, 1.9, 1.0, 2.2) * .010 + noise(seed + 2, 8, 160, 1.7, 1, 9) * .0022
    x = (fu - (.15 + .7 * R[..., 0])) * width * 1.25 + wob
    z = .055 + .05 * R[..., 1] + (.050 + .05 * R[..., 2]) * np.sin(2 * np.pi * (v * vfreq + R[..., 3])) + .018 * np.sin(2 * np.pi * (v * vfreq * 2 + R[..., 4]))
    rho = np.sqrt(x * x + np.maximum(z, .006) ** 2 * .55) + R[..., 5]
    ph = rho * ring
    t = np.mod(ph, 1.0)
    late = smooth(t, .35, .92) * (1 - smooth(t, .95, 1.0))
    fib = n01(seed + 3, 24, 1024, .65, 1, 42)
    pores = smooth(n01(seed + 4, 60, 1024, .25, 1, 22), .60, .80) * (1 - late * .75)
    fleck = smooth(n01(seed + 5, 18, 400, .8, 1.6, 1), .74, .86)
    return dict(b=b, fu=fu, R=R, late=late, fib=fib, pores=pores, fleck=fleck, width=width)


def wood_dark():
    o = oak(701, 3, 1.0, 62.0)
    t = np.clip(.18 + o["late"] * .42 + o["fib"] * .40 + (o["R"][..., 6] - .5) * .18, 0, 1)
    c = ramp(t, (0, "#4a2a15"), (.35, "#3a1f0f"), (.7, "#28150a"), (1, "#190c05"))
    c = mix(c, col("#0c0603"), o["pores"] * .72)
    c = mix(c, col("#5a3a20"), o["fleck"] * .25)
    dust = smooth(n01(706, 1, 200, 1.45), .52, .84)
    scr = smooth(n01(707, 5, 1000, .85, 1, 9), .70, .82) + .6 * smooth(n01(708, 6, 900, .8, 5, 1), .74, .84)
    c = mix(c, col("#6b543c"), np.clip(scr, 0, 1) * .20 + dust * .06)
    seam = 1 - smooth(np.minimum(o["fu"], 1 - o["fu"]) * o["width"], .0004, .0016)
    c = mix(c, col("#0a0502"), seam * .8)
    h = -o["pores"] * .55 - o["late"] * .10 + o["fib"] * .16 - np.clip(scr, 0, 1) * .16 - seam * 1.1
    save(OUT, "oak_dark", c, h, .25 + dust * .26 + np.clip(scr, 0, 1) * .20 + o["pores"] * .20 + o["fib"] * .08, 2.6, aoamt=.35)


def wood_floor():
    """2.0 x 2.0 m, 12 boards, staggered joints"""
    n = 12
    o = oak(721, n, 1.0, 46.0)
    u, v = uv()
    st = np.random.default_rng(5).random(n)[o["b"] % n]
    e = np.abs(np.mod(v + st, 1.0) - .5); joint = 1 - smooth(.5 - e, .0008, .0026)
    e2 = np.abs(np.mod(v + st + .47, 1.0) - .5); joint = np.maximum(joint, 1 - smooth(.5 - e2, .0008, .0026))
    half = (np.mod(v + st, 1.0) < .47).astype(np.float32)
    seam = 1 - smooth(np.minimum(o["fu"], 1 - o["fu"]) * o["width"], .0006, .0024)
    gap = np.maximum(seam, joint)
    tone = np.mod(o["R"][..., 6] + half * .37, 1)
    t = np.clip(.10 + o["late"] * .38 + o["fib"] * .42 + (tone - .5) * .34, 0, 1)
    c = ramp(t, (0, "#7d5835"), (.4, "#5f3f23"), (.75, "#452b16"), (1, "#2c190c"))
    c = mix(c, col("#140b05"), o["pores"] * .62)
    walk = smooth(n01(726, 1, 40, 1.5), .42, .72)
    scr = np.clip(smooth(n01(727, 4, 1000, .85, 1, 6), .68, .80) + smooth(n01(728, 4, 1000, .85, 6, 1.4), .72, .84), 0, 1)
    c = mix(c, c * 1.35 + col("#1a130c") * .4, walk * .35)
    c = mix(c, col("#93795a"), scr * .20)
    for q in (.012, .988):
        d = np.hypot((np.mod(o["fu"] * 2, 1) - .5) * o["width"] / 2, np.mod(v + st + .47 * 0 + q, 1.0) - .5 + .5 * 0)
    nail = np.zeros_like(u)
    for off in (0.0, .47):
        vv = np.mod(v + st + off + .5, 1.0) - .5
        for s_ in (-1, 1):
            for fx in (.22, .78):
                nail = np.maximum(nail, 1 - smooth(np.hypot((o["fu"] - fx) * o["width"], vv - s_ * .009), .0012, .0020))
    c = mix(c, col("#15110e"), nail * .9)
    c = mix(c, col("#0a0603"), gap * .93)
    grime = np.clip(blur(gap, 7) * 2.4, 0, 1)
    c = mix(c, col("#1e140c"), grime * .35)
    cup = (np.abs(o["fu"] - .5) * 2) ** 3 * .30
    h = -gap * 1.7 - o["pores"] * .30 + o["fib"] * .12 + cup + (tone - .5) * .5 - nail * .5 - scr * .10
    save(OUT, "oak_floor", c, h, .30 + walk * .16 + scr * .16 + gap * .4 + o["pores"] * .14, 3.4, aoamt=.4)


def damask(kind):
    R = orn.damask()
    H = fit(np.tile(R.H, (2, 3))[: 3072, : 3072]); M = fit(np.tile(R.M, (2, 3)))
    fib = n01(11, 60, 1024, .45); lin = np.sin(uv()[1] * 2 * np.pi * 512) * .5 + .5
    u, v = uv()
    seam = 1 - smooth(np.minimum(np.mod(u * 3, 1), 1 - np.mod(u * 3, 1)) / 3, .0003, .0013)
    seam *= (np.floor(u * 3 + .5) % 3 != 9)
    wear = smooth(n01(14, 5, 800, 1.15), .60, .76); fade = n01(12, 1, 24, 1.8); fox = smooth(n01(15, 14, 300, 1.1), .72, .82)
    base, fig, dirt = {"teal": (("#1c2c2b", "#2a3d3a"), ("#6e6a4e", "#94895f"), "#1b1710"),
                       "red": (("#451413", "#5d1f1b"), ("#8c6330", "#b48a4a"), "#1d0f0b"),
                       "cream": (("#8d8468", "#a39878"), ("#6c6a4c", "#7e7a58"), "#4c3a22")}[kind]
    a = mix(ramp(fib, (0, base[0]), (1, base[1])), ramp(fib * .5 + H * .4, (0, fig[0]), (1, fig[1])), M * (.70 - wear * .5))
    a = a * (.93 + .07 * lin[..., None]) * (.82 + .34 * fade[..., None])
    a = mix(a, col(dirt), fox * .35 + wear * .10)
    a = mix(a, a * .35, np.clip(seam, 0, 1) * .8)
    h = np.minimum(H, 1.0) * .85 + fib * .22 + lin * .06 - np.clip(seam, 0, 1) * 1.2 - wear * .15
    save(OUT, "damask_" + kind, a, h, .70 - M * .24 * (1 - wear) + fox * .1, 2.0, aoamt=.35)


def gild(H, seed):
    """gold leaf over red bole over gesso; black dirt in the hollows"""
    h_, w_ = H.shape
    def nz(s, lo, hi, be, *k):
        return n01(s, lo, hi, be, *k)[:h_, :w_]
    f = nz(seed, 5, 1024, .9); hollow = smooth(blur(H, 9) - H, .0, .18)
    hi = smooth(H - blur(H, 14), .05, .32)
    rub = hi * smooth(nz(seed + 1, 6, 500, 1.1), .44, .62)
    crack = smooth(nz(seed + 2, 40, 1024, .5), .70, .80) * .7
    c = ramp(f, (0, "#8d6424"), (.5, "#b68838"), (1, "#d5ab59"))
    c = mix(c, col("#6b2c17"), rub * .70)
    c = mix(c, col("#c9bda2"), rub * smooth(f, .62, .74) * .8)
    dirt = np.clip(hollow * 1.25 + (H < .04) * .45 + smooth(nz(seed + 3, 1, 90, 1.5), .5, .8) * .35, 0, 1)
    c = mix(c, col("#120b05"), dirt * .86)
    c = mix(c, col("#2a1a0c"), crack * .6)
    m = np.clip(1 - rub * .85 - dirt * .75 - crack * .4, 0, 1)
    r = .30 + f * .12 + dirt * .45 + rub * .3 + crack * .2
    return c, H * 1.0 + f * .03 - crack * .05, r, m


def saverect(name, c, h, r, m, strength, aoamt=.7):
    """non square: same packing as texlib.save"""
    n = normal(h, strength); o = ao(h, aoamt)
    c = np.clip(c, 0, 1) * (.5 + .5 * o[..., None])
    Image.fromarray((c * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_a.png", compress_level=1)
    Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_n.png", compress_level=1)
    Image.fromarray((np.stack([o, np.clip(r, .04, 1), np.clip(m, 0, 1)], -1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_r.png", compress_level=1)


def trim_gold():
    R = orn.rinceau(2048, 512, 4)
    for x in range(0, 2048, 32):       # bead rows top and bottom
        R.bead(x + 16, 22, 12, .55); R.bead(x + 16, 490, 12, .55)
    np.save(f"{OUT}/trim_h.npy", R.H.astype(np.float16))
    c, h, r, m = gild(R.H, 801)
    saverect("trim_gold", c, h * 1.0, r, m, 13.0)
    # carved oak version for doors, bed, coffers
    o = oak(811, 2, 1.0, 40.)
    f = o["fib"][:512]
    H = R.H; hollow = smooth(blur(H, 9) - H, 0, .2)
    c = ramp(np.clip(f * .6 + o["late"][:512] * .25, 0, 1), (0, "#4b2b16"), (1, "#23120a"))
    c = mix(c, col("#0a0502"), np.clip(hollow * .95 + (H < .04) * .3, 0, .92)); c = mix(c, col("#7a5a38"), smooth(H - blur(H, 14), .1, .4) * .35)
    saverect("trim_oak", c, H + f * .04, .34 + hollow * .4 + f * .1, H * 0, 13.0)


def cartouche():
    R = orn.cartouche(1024); np.save(f"{OUT}/cart_h.npy", R.H.astype(np.float16)); np.save(f"{OUT}/cart_m.npy", R.M.astype(np.float16))
    c, h, r, m = gild(R.H, 821); saverect("cart_gold", c, h, r, m, 13.0)


def panel_oak():
    R = orn.tracery_panel(1024, 2048); np.save(f"{OUT}/panel_h.npy", R.H.astype(np.float16))
    o = oak(831, 1, 1.0, 40.); f = o["fib"][:, :1024]; H = R.H
    hollow = smooth(blur(H, 9) - H, 0, .2)
    c = ramp(np.clip(f * .6 + o["late"][:, :1024] * .25, 0, 1), (0, "#4b2b16"), (1, "#23120a"))
    c = mix(c, col("#0a0502"), np.clip(hollow * .95, 0, .92)); c = mix(c, col("#7a5a38"), smooth(H - blur(H, 14), .1, .4) * .35)
    saverect("panel_oak", c, H + f * .04, .32 + hollow * .4 + f * .1, H * 0, 13.0)


def marble_floor():
    """4x4 tiles, 1.8 m"""
    n = 4; u, v = uv(); i, j = np.floor(u * n).astype(int), np.floor(v * n).astype(int); fx, fy = u * n - i, v * n - j
    A = np.asarray(Image.open(f"{OUT}/marble_a.png"), np.float32) / 255; B = np.asarray(Image.open(f"{OUT}/marble_black_a.png"), np.float32) / 255
    r = np.random.default_rng(841); out = np.zeros((N, N, 3), np.float32); T = r.random((n, n, 6)).astype(np.float32)
    for a in range(n):
        for b in range(n):
            s = slice(b * 512, b * 512 + 512), slice(a * 512, a * 512 + 512); src = A if (a + b) % 2 == 0 else B
            x, y = r.integers(0, 1536, 2); p = src[y:y + 512, x:x + 512]; p = np.rot90(p, r.integers(4)); p = p[:, ::-1] if r.random() > .5 else p
            out[s] = p * ((.86 + .22 * T[a, b, 0]) if (a + b) % 2 == 0 else (.9 + .7 * T[a, b, 0]))
    t = T[i, j]
    e = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)); chipn = n01(842, 10, 700, 1.0)
    g = 1 - smooth(e - (chipn > .76) * .004, .0022, .0060)
    chip = smooth(chipn, .80, .84) * (e < .035)
    walk = smooth(n01(843, 1, 90, 1.5), .45, .78); scr = smooth(n01(844, 4, 1024, .8, 1.5, 1), .68, .80); smear = n01(845, 3, 300, 1.2, 3, 1)
    c = mix(out, out * .80 + col("#5b4a34") * .10, walk * .55)
    c = mix(c, col("#6f6350"), chip * .55 + scr * .05); c = mix(c, col("#1b1611"), g * .92)
    c = mix(c, c * .72 + col("#20170e") * .15, smooth(.05 - e, 0, .05) * .7)
    h = -g * 1.3 - chip * .5 + (fx - .5) * (t[..., 2] - .5) * .55 + (fy - .5) * (t[..., 3] - .5) * .55 - scr * .03
    save(OUT, "marble_floor", c, h, .09 + walk * .16 + scr * .14 + smear * .08 + g * .6 + chip * .3, 3.0, aoamt=.35)


def runner():
    """1.6 m wide (U) x 3.2 m (V), Persian: guard bands, rinceau border, medallion field"""
    u, v = uv(); x = np.abs(u - .5) * 2
    red, navy, cream, gold, brick = col("#5a1512"), col("#141a2b"), col("#b39c72"), col("#8a6128"), col("#7c2a1c")
    D = orn.damask(768, 1152); f1 = fit(np.tile(D.M, (2, 1)), N, int(N * .62)); H1 = fit(np.tile(D.H, (2, 1)), N, int(N * .62))
    B = orn.rinceau(2048, 256, 6); bm = fit(B.M.T, N, 256)
    f = np.zeros((N, N), np.float32); fh = np.zeros((N, N), np.float32); a = (N - f1.shape[1]) // 2; f[:, a:a + f1.shape[1]] = f1; fh[:, a:a + f1.shape[1]] = H1
    bd = np.zeros((N, N), np.float32); lo = int(N * .050); w_ = int(N * .115); q = fit(bm, N, w_); bd[:, lo:lo + w_] = q; bd[:, N - lo - w_:N - lo] = q[:, ::-1]
    c = np.broadcast_to(red, (N, N, 3)).copy()
    c = mix(c, mix(cream, gold, smooth(fh, .3, .9)), (f > .5) * .92)
    for lo_, hi_, cc in ((.655, .672, cream), (.672, .900, navy), (.900, .917, cream), (.917, .945, brick), (.945, .962, navy), (.962, 1.1, brick * .55)):
        c = np.where(((x > lo_) & (x <= hi_))[..., None], cc, c)
    c = np.where(((bd > .5) & (x > .672) & (x < .9))[..., None], mix(cream, gold, .35), c)
    dots = (np.hypot((x - .931) / .018, (np.mod(v * 48, 1) - .5) / .62) < 1); c = np.where(dots[..., None], cream, c)
    kx, ky = np.sin(u * np.pi * 2 * 340), np.sin(v * np.pi * 2 * 512); kn = kx * ky; f0 = n01(51, 70, 1024, .3); ab = n01(55, 1, 700, .9, 1, .12)
    wear = smooth(.60 - x + noise(52, 1, 200, 1.4) * .08, 0, .55); bald = smooth(n01(56, 3, 700, 1.1), .60, .74) * wear
    c = c * (.60 + .42 * f0[..., None] + kn[..., None] * .10) * (.80 + .42 * ab[..., None])
    c = mix(c, c * .75 + col("#5e4c38") * .30, wear * .50); c = mix(c, col("#6b5b45") * (.7 + .4 * f0[..., None]), bald * .62)
    c = mix(c, col("#120c08"), smooth(n01(53, 1, 40, 1.6), .60, .86) * .5)
    save(OUT, "runner", c, kn * .35 + f0 * .9 - bald * .5 + (f > .5) * .12, .96, 2.8, aoamt=.35)


def cobble():
    d, i, _ = voronoi(861, 420, k=2, warp=(noise(862, 3, 200, 1.4) * .003,) * 2)
    r = np.random.default_rng(863); T = r.random((420, 3)).astype(np.float32)[i[..., 0]]
    e = d[..., 1] - d[..., 0]; g = 1 - smooth(e, .003, .012); f = n01(864, 5, 1024, 1.0)
    h = smooth(e, .002, .030) ** .6 * 1.6 + T[..., 0] * .35 + f * .22
    c = ramp(np.clip(f * .5 + T[..., 1] * .5, 0, 1), (0, "#26262a"), (.6, "#46464a"), (1, "#6a6761")); c = mix(c, col("#0f0c08"), g * .85)
    moss = smooth(n01(865, 2, 300, 1.2), .60, .78) * g; c = mix(c, col("#26331a"), moss * .8)
    save(OUT, "cobble", c, h, .30 + f * .16 + g * .25, 6.0, aoamt=.45)


def limestone():
    """exterior walls: 3 x 6 courses, 1.8 m; pale, streaked"""
    nx, ny = 3, 6; u, v = uv(); Y = v * ny; j = np.floor(Y).astype(int); X = u * nx + .5 * (j % 2); i = np.floor(X).astype(int); fx, fy = X - i, Y - j; i %= nx
    T = np.random.default_rng(871).random((nx * ny, 4)).astype(np.float32)[(j % ny) * nx + i]
    e = np.minimum(np.minimum(fx, 1 - fx) * 2, np.minimum(fy, 1 - fy)); f = n01(872, 4, 1024, .95); pit = smooth(n01(873, 12, 700, .95), .74, .84)
    g = 1 - smooth(e + noise(874, 20, 300, 1.2) * .003, .010, .026)
    c = ramp(np.clip(f * .5 + T[..., 0] * .5, 0, 1), (0, "#8d8675"), (.6, "#aaa28e"), (1, "#c0b9a5"))
    drip = smooth(n01(875, 1, 300, 1.35, 1, 10), .54, .86); c = mix(c, col("#3b3a32"), drip * .55); c = mix(c, col("#4f4a3e"), pit * .5 + g * .75)
    h = smooth(e, .012, .06) * .9 + T[..., 1] * .2 + f * .28 - pit * .5
    save(OUT, "limestone", c, h, .78 + f * .12, 4.5, aoamt=.35)


def stonecut():
    """plain cut stone without joints: columns, mouldings, balusters, steps; 1.6 m"""
    f = n01(1872, 4, 1024, .95); g = n01(1876, 2, 260, 1.4); pit = smooth(n01(1873, 14, 800, .9), .76, .88); vein = 1 - smooth(np.abs(n01(1877, 3, 400, 1.3) - .5), 0, .012)
    c = ramp(np.clip(f * .55 + g * .45, 0, 1), (0, "#8a8372"), (.55, "#a69e8b"), (1, "#bdb6a3")); drip = smooth(n01(1875, 1, 300, 1.35, 1, 10), .56, .90); c = mix(c, col("#3f3e36"), drip * .45); c = mix(c, col("#4c4a38"), smooth(g * .6 + f * .4, .62, .82) * .30); c = mix(c, col("#544f42"), pit * .55 + vein * .18)
    save(OUT, "stonecut", c, f * .30 - pit * .45 - vein * .15 + g * .1, .74 + f * .14, 3.2, aoamt=.3, size=1024)


def iron():
    f = n01(881, 6, 1024, .9); m0 = n01(882, 1, 700, 1.3); ru = smooth(m0, .56, .70); pit = smooth(n01(883, 30, 900, .6), .68, .80)
    c = mix(ramp(f, (0, "#101012"), (1, "#26262a")), ramp(f, (0, "#2a1409"), (.6, "#5c2e14"), (1, "#7e4a22")), ru)
    save(OUT, "iron", c, f * .35 - pit * .4 + ru * f * .8, .46 + ru * .42 + f * .1, 3.0, metal=np.clip(1 - ru * 1.1, 0, 1), size=1024)


def skin_noise():
    """tileable micro relief for all skin: pores and fine cross-hatched lines"""
    d, _, _ = voronoi(891, 9000, k=2, warp=(noise(892, 6, 300, 1.1) * .0016,) * 2)
    e = smooth(d[..., 1] - d[..., 0], 0, .0040); pore = 1 - smooth(d[..., 0], .0006, .0022)
    pick = smooth(n01(893, 20, 300, .8), .5, .6)
    l1 = n01(894, 60, 900, .5, 1, 5); h = e * .7 - pore * .8 * pick + l1 * .25
    c = np.repeat((.5 + (h - h.mean()) * .28)[..., None], 3, -1)
    save(OUT, "skin", c, h, .5 + (h - h.mean()) * .2, 1.8, size=1024, aoamt=.2)


JOBS = dict(oak_dark=wood_dark, oak_floor=wood_floor, damask_teal=lambda: damask("teal"), damask_red=lambda: damask("red"), damask_cream=lambda: damask("cream"),
            trim_gold=trim_gold, cart=cartouche, panel=panel_oak, marble_floor=marble_floor, runner=runner, cobble=cobble, limestone=limestone, stonecut=stonecut, iron=iron, skin=skin_noise)


def run(n):
    JOBS[n](); return n


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with Pool(4) as p:
        for n in p.imap_unordered(run, sys.argv[2:] or list(JOBS), chunksize=1):
            print(n, flush=True)
