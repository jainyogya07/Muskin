"""Second round of real surfaces: what was still painted by formula, redone from photographs (CC0: ambientCG, Poly Haven). python textures12.py NAME…
Every one keeps the size, the grain direction and the mean colour of the one it replaces, so finished bakes stay right."""
import sys, os, numpy as np
from PIL import Image
from scipy import ndimage as nd
import texlib as T, textures9 as P, textures11 as Q
from textures9 import A, E, H, M, N, OUT, img, nrm, rot, rough, save, recol, lev, lin, srgb, hexc, LUM
OLD = P.S + "/tex_old/"                                                                       # the formula versions, kept for their cracks and rust maps
D2 = lambda n: E + f"{n}_2k_jpg/{n}_"
sm = T.smooth; lum = lambda a: lin(a) @ LUM
v3 = lambda q: q[..., None]
def dark(a, k): return srgb(np.clip(lin(a) * v3(k), 0, 1))
def over(a, c, t): return srgb(np.clip(lin(a) * (1 - v3(t)) + lin(hexc(c)) * v3(t), 0, 1))
def w048(): d = A + "Wood048/Wood048_"; a, g = rot(img(d + "1K-JPG_Color.jpg"), nrm(d + "1K-JPG_NormalGL.jpg")); return a, g, rot(rough(d + "MetallicSmoothness.png"))
def fibre(seed): return T.n01(seed, 12, 1000, .8, .05, 1.)                                     # fine fibres that run up
def center(a, c):
    """same picture, its mean put exactly on c"""
    l = lin(a); return srgb(np.clip(l * (lin(hexc(c)) / l.reshape(-1, 3).mean(0)), 0, 1))


# ---- wood ----------------------------------------------------------------------------------------------------------------------------------------------
def wood_raw():
    """old board that never saw varnish: grey, split along the grain, rings of water"""
    a, g, r = w048(); q = T.n01(62, 4, 420, 1.15, .030, 1.); w = T.n01(63, 2, 30, 1.4, .5, 1.); cr = (1 - sm(q, .13, .24)) * sm(w, .30, .62); f = fibre(64); st = T.n01(65, 2, 40, 1.5); grey = sm(T.n01(66, 2, 60, 1.4, .4, 1.), .30, .72)
    c = recol(a, "#4c3f2f", .35, 1.5); c = srgb(lin(c) * (1 - v3(grey) * .55) + v3(lum(c)) * np.array([1.02, 1.0, .95]) * v3(grey) * .55); c = dark(c, (.62 + .60 * st) * (.80 + .40 * f) * (1 - .80 * cr)); save("wood_raw", center(c, "#493b2b"), g * 1.25, np.clip(.80 + .16 * (f - .5) + .12 * grey, .5, .98), o=1 - .55 * cr, h=-3.2 * cr + .9 * f, k=1.)
def oak_dark():
    """dark stained oak with an old wax skin"""
    a, g, r = w048(); f = fibre(71); w = T.n01(72, 2, 40, 1.5); c = recol(a, "#301b0e", .30, 1.05); c = dark(c, (.80 + .40 * w) * (.84 + .32 * f)); save("oak_dark", center(c, "#301b0e"), g * .55, np.clip(lev(r, .33, .47) + .14 * sm(w, .5, .8) + .06 * (f - .5), .2, .8), h=.35 * f)
def wood_dark():
    a, g, r = P.w027(); (a, g), r = rot(a, g), rot(r); f = fibre(74); w = T.n01(75, 2, 40, 1.5); c = dark(recol(a, "#321e10", .5, 1.25), (.76 + .46 * w) * (.86 + .28 * f)); save("wood_dark", center(c, "#321e10"), g * 1.3, np.clip(lev(r, .36, .52) + .10 * sm(w, .5, .8), .2, .8), h=.4 * f)
def bark():
    d = D2("bark_brown_02"); a = img(d + "diff_2k.jpg"); c = center(recol(a, "#3a3126", .8, 1.1, 260), "#352d22"); save("bark", c, nrm(d + "nor_2k.jpg"), np.clip(rough(d + "rough_2k.jpg") * .5 + .45, .5, 1), o=img(d + "ao_2k.jpg")[..., 0], k=1.15)


# ---- metal ---------------------------------------------------------------------------------------------------------------------------------------------
def brass():
    """old brass that hands keep half bright: brown film in clouds, fine scratches, a few spots"""
    d = E + "Metal035_2K-JPG/Metal035_2K_"; a = img(d + "Color.jpg"); r = rough(d + "Roughness.jpg"); b = T.n01(81, 2, 120, 1.35); f = T.n01(82, 30, 900, .9); s = sm(T.n01(83, 6, 60, 1.2), .74, .84); t = np.clip(sm(b + .22 * (f - .5), .30, .95) * .80 + s * .25 + .10 * f, 0, 1)
    c = over(recol(a, "#a2833f", .35, 1.3), "#4a3519", t * .58); save("brass", center(c, "#866b36"), nrm(d + "Normal.jpg"), np.clip(lev(r, .24, .38) + .30 * t, .1, .9), 1 - .45 * t, o=1 - .15 * t, h=.5 * t * f)
def iron():
    """wrought iron, old black paint; rust where the paint has gone, brown more than orange"""
    a = np.asarray(Image.open(OLD + "iron_a.png").convert("RGB").resize((N, N), Image.LANCZOS), np.float32) / 255; n = nrm(OLD + "iron_n.png"); r = np.asarray(Image.open(OLD + "iron_r.png").convert("RGB").resize((N, N), Image.LANCZOS), np.float32) / 255; k = sm(a[..., 0] - a[..., 2], .06, .22); f = T.n01(85, 20, 900, .8); b = T.n01(86, 3, 90, 1.3); kk = np.clip(k * sm(b, .34, .60), 0, 1)
    ru = T.ramp(np.clip(f * .7 + b * .3, 0, 1), (.25, "#1c0f0a"), (.45, "#38200f"), (.62, "#54301a"), (.8, "#6e4526")); pa = hexc("#1d1c1c") * v3(.80 + .40 * f); c = pa * (1 - v3(kk)) + ru * v3(kk); save("iron", c, n * .8, np.clip(.46 + .10 * (f - .5) + .40 * kk, .2, .98), .80 * (1 - kk), o=r[..., 0], h=.8 * kk * f)


def tin():
    """galvanised sheet that has stood in the rain: dull zinc flowers, white bloom, brown rust from the edges and seams"""
    d = A + "Metal041A/Metal041A_"; a = img(d + "1K-JPG_Color.jpg"); f = T.n01(141, 30, 900, .8); b = T.n01(142, 2, 60, 1.5); dd, i, _ = T.voronoi(143, 5200, None, 1); fl = np.random.default_rng(3).random(5200)[i[..., 0]]; ru = sm(b + .30 * (f - .5) + .10 * (T.n01(144, 1, 6, .8, .06, 1.) - .5), .60, .78); wb = sm(T.n01(145, 3, 90, 1.4) + .2 * (f - .5), .56, .72) * (1 - ru)
    c = recol(a, "#6d7071", .2, 1.1); c = dark(c, .74 + .40 * fl * (1 - ru) + .10 * f); c = over(c, "#a7a8a2", .34 * wb); rc = T.ramp(np.clip(.65 * f + .35 * b, 0, 1), (.28, "#21130c"), (.48, "#3d2415"), (.64, "#5a351f"), (.82, "#77492a")); c = c * (1 - v3(ru)) + rc * v3(ru); save("tin", c, nrm(d + "1K-JPG_NormalGL.jpg") * .6, np.clip(.40 + .12 * fl + .20 * wb + .42 * ru, .2, .98), .85 * (1 - ru) * (1 - .6 * wb), o=1 - .2 * ru, h=.7 * ru * f)
def clay():
    """flower pots: fired earth, white salt, a little green"""
    A1, C1, H1 = Q.rock("rock_05"); g = T.n01(151, 200, 1000, .5); b = T.n01(152, 2, 60, 1.5); m = T.n01(153, 8, 200, 1.2); c = hexc("#8a4a30") * v3(np.clip(A1, .6, 1.5) ** .45 * (.84 + .32 * b)); sa = sm(m * .5 + b * .5 + .1 * (g - .5), .54, .70); c = c * (1 - .42 * v3(sa)) + np.array([.62, .55, .47]) * .42 * v3(sa); mo = sm(T.n01(154, 3, 120, 1.4) + .1 * (g - .5), .62, .76); c = c * (1 - .5 * v3(mo)) + np.array([.17, .19, .08]) * .5 * v3(mo); Q.save("clay", np.clip(c, 0, 1), H1 * 5 + g * 1.0, np.clip(.82 + .10 * (g - .5), .4, 1), 0., 1.8)


# ---- ground, stone, plaster ------------------------------------------------------------------------------------------------------------------------------
def asphalt():
    """road of a wet night: real fine asphalt, mended with tar, thin cracks"""
    d = H + "clean_asphalt/clean_asphalt_"; a = img(d + "diff_1k.jpg", N, 2); g = nrm(d + "nor_gl_1k.jpg", N, 2); r = rough(d + "MetallicSmoothness.png", N, 2); f = T.n01(91, 160, 1000, .5); p = T.n01(92, 2, 60, 1.5); st = sm(f, .62, .80); n1, n2 = T.n01(93, 2, 200, 1.55), T.n01(94, 2, 20, 1.4); cr = (1 - sm(np.abs(n1 - .5), .0012, .0050)) * sm(n2, .48, .60); tar = (1 - sm(np.abs(T.n01(95, 2, 60, 1.7) - .47), .006, .010)) * sm(T.n01(96, 2, 12, 1.4), .54, .62)
    c = dark(recol(a, "#1b1c1e", .3, 1.2), (.72 + .56 * p) * (.86 + .55 * st) * (1 - .75 * cr)); c = over(c, "#0b0b0c", tar * .85); save("asphalt", center(c, "#151618"), g * 1.3, np.clip(.40 + .20 * (f - .5) + .10 * p - .22 * tar + .1 * cr, .12, .9), o=np.clip(1 - .5 * cr - .15 * (1 - st), 0, 1), h=2.2 * st * (1 - tar) - 4 * cr + 1.5 * tar)
def stones(seed, rows, lens, joint, rnd_, edge, pal, mortar, wob=6., var=.10, fill=.5, lost=.10, rock_=1.0, pick=.55, k2=.75):
    """a wall that masons built and rain wore down: courses of unequal height, every stone its own piece of a scanned rock brought to one light, lime mortar as bright as the stone; it runs over some edges and has fallen out of others -> (c, h, st, D, ID, q)"""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:N, 0:N].astype(np.float32); nz = lambda k, lo, hi, b: (lambda q: (q - q.mean()) / q.std())(T.noise(seed + k, lo, hi, b)); X, Y = (x + nz(1, 3, 60, 1.6) * wob + nz(8, 40, 400, 1.2) * wob * .22) % N, (y + nz(2, 3, 60, 1.6) * wob * .7 + nz(9, 40, 400, 1.2) * wob * .22) % N; e = np.r_[0, np.cumsum(rows)]; e = e * N / e[-1]; ri = np.clip(np.searchsorted(e, Y, "right") - 1, 0, len(rows) - 1); D = np.full((N, N), -99., np.float32); ID = np.zeros((N, N), int); U, V = np.zeros((N, N), np.float32), np.zeros((N, N), np.float32); n = 0; bl = None
    for i in range(len(rows)):
        m = ri == i; hgt = e[i + 1] - e[i]
        for _ in range(400):                                                   # no joint above a joint
            L = []
            while sum(L) < N - lens[0]: L.append(r.uniform(*lens) * (hgt / (N / len(rows))) ** .5)
            L = np.array(L) * N / sum(L); o = r.uniform(0, N); b = (np.r_[0, np.cumsum(L)[:-1]] + o) % N; d = np.abs(b[:, None] - bl[None]) if bl is not None else np.full((1, 1), 999.); d = np.minimum(d, N - d)
            if d.min() > 58: break
        bl = b; b = np.r_[0, np.cumsum(L)]; q = (X[m] - o) % N; k = np.clip(np.searchsorted(b, q, "right") - 1, 0, len(L) - 1); jw = joint * r.uniform(.7, 1.35, len(L)); hw, hh = L[k] / 2 - jw[k], hgt / 2 - jw[k]; cx, cy = q - (b[k] + b[k + 1]) / 2, Y[m] - (e[i] + e[i + 1]) / 2; tl = np.radians(r.normal(0, .35, len(L)))[k]; cx, cy = cx + cy * tl, cy - cx * tl; rr = np.minimum(rnd_ * (.4 + 1.2 * r.random(len(L)))[k], np.minimum(hw, hh) * .9); a, c = np.abs(cx) - (hw - rr), np.abs(cy) - (hh - rr); D[m] = -(np.hypot(np.maximum(a, 0), np.maximum(c, 0)) + np.minimum(np.maximum(a, c), 0) - rr); ID[m] = n + k; U[m], V[m] = cx / np.maximum(hw, 1), cy / np.maximum(hh, 1); n += len(L)
    f, m, b = T.n01(seed + 5, 200, 1000, .5), T.n01(seed + 7, 10, 200, 1.2), T.n01(seed + 6, 2, 40, 1.5); D = D + (m - .5) * 9 + (f - .5) * 3                                                                       # chipped edges
    A1, C1, H1 = Q.rock("rock_05"); A2, C2, H2 = Q.rock("sandstone_cracks"); ox, oy, w = r.integers(0, N, n), r.integers(0, N, n), r.random(n); iy, ix = (y.astype(int) + oy[ID]) % N, (x.astype(int) + ox[ID]) % N; pk = (w < pick)[ID]; lum = np.where(pk, 1 + (A1[iy, ix] - 1) * (1 if pick < 1 else .72), 1 + (A2[iy, ix] - 1) * k2); ch = np.where(pk[..., None], C1[iy, ix], C2[iy, ix]); hh = np.where(pk, nd.gaussian_filter(H1, 1.6, mode="wrap")[iy, ix] * .8, H2[iy, ix] * .8 + (lum - nd.gaussian_filter(lum, 5, mode="wrap")) * 2.2)
    cnt = np.bincount(ID.ravel(), minlength=n) + 1e-6; mean = lambda q: (np.bincount(ID.ravel(), q.ravel().astype(np.float64), n) / cnt)[ID].astype(np.float32); lum = lum / mean(lum); hh = hh - mean(hh); ch = ch / np.stack([mean(ch[..., k]) for k in range(3)], -1)
    fl = sm(T.n01(seed + 11, 3, 40, 1.4), .62 - .3 * fill, .80 - .3 * fill); lo = sm(T.n01(seed + 12, 4, 50, 1.4), .86 - lost, .92 - lost) * (1 - fl); st = sm(D, -1.5 + 9 * fl, 4.5 + 13 * fl + 2 * f)                      # fl: mortar smeared over the edge, lo: mortar gone
    P = np.array([hexc(q) for q in pal]); base = P[r.integers(0, len(P), n)] * r.uniform(1 - var, 1 + var, (n, 1)); c = base[ID] * v3(np.clip(lum, .35, 1.9) ** 1.05) * (1 + (np.clip(ch, .6, 1.5) - 1) * .5); mo = hexc(mortar) * v3((.82 + .22 * f + .30 * (m - .5) + .16 * (b - .5)) * (1 - .72 * lo)); c = c * v3(st) + mo * (1 - v3(st)); ao = np.clip(1 - .26 * np.exp(-np.maximum(D, 0) / 5) * (1 - fl) - .10 * (1 - st) - .45 * lo * (1 - st), .2, 1)
    h = st * (edge * np.clip(D / 40, 0, 1) ** .5 + 7 + 6 * r.random(n)[ID] + (r.normal(0, 1, n)[ID] * U + r.normal(0, 1, n)[ID] * V) * 3.5) + (hh * (15 * st) + (lum - 1) * 1.4 * st) * rock_ + (1 - st) * (f * 2.6 + m * 6 + 6 * fl - 9 * lo); return c * v3(.35 + .65 * ao), h, st, D, ID, dict(g=f, mid=m, big=b, ao=ao, lum=lum, r=r, n=n, x=x, y=y, fl=fl, lo=lo)
def lichen(seed, n, r0, r1):
    """round grey-white crusts, some grown together -> weight 0..1"""
    d, i, _ = T.voronoi(seed, n, None, 1); r = np.random.default_rng(seed); q = (r.uniform(0, 1, n + 0) ** 3 * (r1 - r0) + r0)[np.minimum(i[..., 0], n - 1)] / N; e = d[..., 0] + (T.n01(seed + 1, 30, 600, .9) - .5) * 5 / N; return (1 - sm(e, q * .72, q)) * (.55 + .45 * sm(T.n01(seed + 2, 80, 900, .6), .3, .7))
def limestone():
    """dressed blocks of the front of the house, 30 x 60 cm, fine joints, a hundred winters; 1.8 m"""
    c, h, s, D, ID, q = stones(21, [341.4] * 6, (600, 760), 2.6, 6, 4, ["#928a79", "#8d8677", "#978f7d", "#8a8374", "#908878", "#9a9280"], "#857d6c", wob=1.6, var=.05, fill=.25, lost=.05, rock_=.55, pick=1.01); big, mid, g = q["big"], q["mid"], q["g"]
    dk = sm(T.n01(23, 2, 26, 1.5) + .16 * (mid - .5), .50, .84); c = c * (1 - .24 * v3(dk)); gr = np.exp(-np.maximum(D, 0) / 16) * sm(mid, .40, .72); c = c * (1 - .30 * v3(gr)); po = sm(T.n01(24, 30, 300, .9), .76, .90) * sm(T.n01(25, 3, 60, 1.4), .50, .70); c = c * (1 - .20 * v3(po)); li = lichen(26, 700, 4, 30) * sm(T.n01(27, 2, 20, 1.5), .50, .68); c = c * (1 - .42 * v3(li)) + np.array([.60, .59, .52]) * .42 * v3(li)
    Q.save("limestone", center(np.clip(c, 0, 1), "#888171"), h - 5 * po + 1.0 * li, np.clip(.84 + .10 * (g - .5) + .06 * (1 - s), .4, 1), 0., 1.7, q["ao"])
def ashlar():
    """grey blocks of the garden walls and the back of the house, older than the front; 2.4 m"""
    c, h, s, D, ID, q = stones(31, [300, 372, 262, 414, 330, 370], (300, 690), 5.5, 15, 7, ["#68635a", "#625e56", "#6c675d", "#5f5b54", "#696254", "#666259", "#706857"], "#6f6a5e", var=.09, fill=.55, lost=.13); big, mid, g = q["big"], q["mid"], q["g"]
    dk = sm(T.n01(61, 2, 30, 1.5) + .14 * (mid - .5), .48, .80); c = c * (1 - .26 * v3(dk)); lw = sm(np.exp(-np.maximum(D, 0) / 34) * .55 + mid * .42 + .10 * (g - .5), .62, .80); mo = lw * sm(T.n01(33, 2, 40, 1.5), .46, .66); c = c * (1 - .62 * v3(mo)) + np.array([.165, .185, .085]) * .62 * v3(mo); li = lichen(63, 900, 4, 34) * sm(T.n01(64, 2, 20, 1.5), .42, .62); c = c * (1 - .50 * v3(li)) + np.array([.50, .50, .44]) * .50 * v3(li); yl = lichen(66, 420, 2, 13) * sm(T.n01(67, 2, 20, 1.5), .56, .70); c = c * (1 - .6 * v3(yl)) + np.array([.50, .37, .12]) * .6 * v3(yl)
    Q.save("ashlar", center(np.clip(c, 0, 1), "#5f5a51"), h + 1.2 * li + 2.4 * mo * mid, np.clip(.88 + .08 * (g - .5), .4, 1), 0., 1.9, q["ao"])
def cobble():
    """drive of granite setts, 15 cm courses, round from two hundred years of wheels, earth and moss between them; 2.6 m"""
    r = np.random.default_rng(5); rows = r.uniform(104, 128, 18); c, h, s, D, ID, q = stones(71, rows, (120, 236), 3.5, 34, 28, ["#5a5a5c", "#4c4d51", "#646260", "#55524e", "#6b6863", "#474a4e", "#5f5a55"], "#2b2720", wob=5, var=.15, fill=.0, lost=.0, rock_=.5, pick=.7); big, mid, g = q["big"], q["mid"], q["g"]
    j = 1 - s; mo = j * sm(T.n01(73, 3, 60, 1.4), .44, .62); c = c * (1 - .75 * v3(mo)) + np.array([.13, .165, .055]) * .75 * v3(mo) * v3(.6 + .7 * g); sa = j * sm(T.n01(74, 3, 80, 1.4), .56, .70); c = c * (1 - .6 * v3(sa)) + np.array([.34, .30, .24]) * .6 * v3(sa); pol = sm(D, 10, 40); c = c.mean(-1, keepdims=True) * .5 + c * .5; Q.save("cobble", center(np.clip(c, 0, 1), "#2f2f2f"), h * 1.15 + 5 * mo * mid, np.clip(.80 - .24 * pol + .10 * (g - .5), .3, 1), 0., 2.0, q["ao"])
def stonecut():
    """one smooth piece: columns, sills, balusters"""
    A1, C1, H1 = Q.rock("rock_05"); g = T.n01(41, 200, 1000, .5); b = T.n01(42, 2, 60, 1.5); st = sm(T.n01(43, 1, 5, .8, .04, 1.) + .14 * (T.n01(45, 8, 120, 1.2) - .5), .50, .95); c = hexc("#938c7b") * v3(np.clip(A1, .5, 1.6) ** .55 * (.86 + .28 * b)) * (1 + (C1 - 1) * .22); c = c * (1 - .24 * v3(st * sm(b, .40, .70))); li = sm(b * .5 + T.n01(44, 10, 200, 1.2) * .5, .60, .72); c = c * (1 - .22 * v3(li)) + np.array([.46, .45, .36]) * .22 * v3(li)
    Q.save("stonecut", center(np.clip(c, 0, 1), "#938c7b"), H1 * 11 + g * 1.4, np.clip(.80 + .10 * (g - .5) + .05 * st, .4, 1), 0., 2.0)
def slate():
    """roof slates, 24 x 18 cm, every one split from another rock"""
    c, h, s, D, ID, q = Q.masonry(51, [146.3] * 14, (190, 235), 2.0, 3, 0, ["#2d3335", "#272d30", "#343a3b", "#23292c", "#30333a", "#3a3d3c"], "#0c0d0d", wob=1.2, deep=.45); big, mid, g = q["big"], q["mid"], q["g"]; y = q["y"]; ov = (y % 146.3) / 146.3
    mo = sm(big * .5 + mid * .5 + .16 * (ov - .5), .56, .68); c = c * (1 - .55 * v3(mo)) + np.array([.16, .18, .09]) * .55 * v3(mo); c = c * v3(.72 + .34 * sm(ov, .0, .22)); Q.save("slate", center(np.clip(c, 0, 1), "#292f31"), h + 16 * ov * s, np.clip(.50 + .16 * (g - .5) + .30 * mo, .2, 1), 0., 2.0, q["ao"])
def plaster():
    """old lime plaster: hair cracks, damp that has dried many times"""
    d = H + "plaster_grey_04/plaster_grey_04_"; a = img(d + "diff_1k.jpg"); g = nrm(d + "nor_gl_1k.jpg"); r = rough(d + "MetallicSmoothness.png") if os.path.exists(d + "MetallicSmoothness.png") else np.full((N, N), .85, np.float32); o = np.asarray(Image.open(OLD + "plaster_a.png").convert("RGB").resize((N, N), Image.LANCZOS), np.float32) / 255; u = o.mean(-1); b = nd.gaussian_filter(u, 9, mode="wrap"); cr = sm((b - u) / b, .16, .42); f = T.n01(101, 60, 1000, .8); w = T.n01(102, 2, 60, 1.6); dp = sm(w, .52, .80); ed = np.exp(-((w - .60) / .012) ** 2) * sm(T.n01(103, 3, 40, 1.4), .45, .65)
    c = recol(a, "#968c79", .5, .80, 420); c = dark(c, (1 - .22 * dp) * (.94 + .12 * f)); c = over(c, "#7a5f3a", .20 * dp + .22 * ed); c = dark(c, 1 - .78 * cr); save("plaster", center(c, "#928875"), g * .8, np.clip(.84 + .08 * (f - .5) + .06 * dp, .5, 1), o=1 - .6 * cr, h=-4 * cr + .8 * f)


# ---- cloth ---------------------------------------------------------------------------------------------------------------------------------------------
def cloth(name, c, k, tile, stain, st_c, seed, ro=.92, slub=.10):
    """plain weave, thread by thread: slubs, thin places, old stains without edges"""
    u, v = T.uv(); p = 256 * tile; wa, we = np.sin(u * np.pi * p) ** 2, np.sin(v * np.pi * p) ** 2; ch = ((np.floor(u * p) + np.floor(v * p)) % 2); t1, t2 = T.n01(seed, 2, 1000, .55, .03, 1.), T.n01(seed + 1, 2, 1000, .55, 1., .03); h = np.where(ch > .5, wa ** .5 * (.7 + .6 * t1), we ** .5 * (.7 + .6 * t2)); f = T.n01(seed + 2, 40, 900, .8); b = T.n01(seed + 3, 2, 60, 1.6); s = sm(b, .50, .86) * stain
    a = np.ones((N, N, 3), np.float32) * hexc(c); a = dark(a, (.70 + .42 * h) * (1 + slub * 2 * (t1 + t2 - 1)) * (.92 + .16 * f)); a = over(a, st_c, s * (.75 + .5 * (f - .5))); a = dark(a, .90 + .20 * T.n01(seed + 4, 3, 90, 1.3)); save(name, center(a, c), np.zeros((N, N, 2), np.float32), np.clip(ro + .06 * (f - .5), .4, 1), o=.75 + .25 * h, h=nd.gaussian_filter(h, .7, mode="wrap") * k)
def linen(): cloth("linen", "#89806c", 1.5, 1, .45, "#6b5a40", 111)
def sheet(): cloth("sheet", "#b7ab92", 1.2, 1, .50, "#93794a", 121, .86, .06)
def canvas_bag(): cloth("canvas_bag", "#453e2c", 2.2, .5, .70, "#221d15", 131, .80, .16)


# ---- what grows and rots -------------------------------------------------------------------------------------------------------------------------------
def ground(): d = E + "forrest_ground_03_2k_jpg/forrest_ground_03_"; a = img(d + "diff_2k.jpg"); save("ground", center(recol(a, "#2a2518", .7, 1.25, 260), "#211f13"), nrm(d + "nor_2k.jpg") if os.path.exists(d + "nor_2k.jpg") else nrm(d + "nor_gl_2k.jpg"), np.clip(rough(d + "rough_2k.jpg") * .5 + .30, .2, 1) if os.path.exists(d + "rough_2k.jpg") else .7, o=img(d + "ao_2k.jpg")[..., 0] if os.path.exists(d + "ao_2k.jpg") else 1, k=1.2)


ALL = "wood_raw oak_dark wood_dark bark brass iron tin clay asphalt limestone ashlar cobble stonecut slate plaster linen sheet canvas_bag ground".split()
if __name__ == "__main__":
    for n in (sys.argv[1:] or ALL): globals()[n]()
