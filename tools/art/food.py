"""Dinner. Materials 'food' (sheet: food_tex.py) and 'smalls'. Everything stands on z = 0. SHEET = everything"""
import numpy as np
from kit import *
import smalls as SM
from smalls import L, T, RN, sw, ball
from food_tex import CELLS
TILE["food"] = 1.0


def cel(g, n, sub=(0, 0, 1, 1)):
    """uv 0..1 into the cell n (sub: part of it, v up)"""
    i = CELLS.index(n); e = .004; q = np.clip(g.UV, 0, 1); u0, v0 = i % 4 * .25, 1 - (i // 4 + 1) * .25; a, b, c, d = sub; g.UV = np.stack([u0 + .25 * (a + (c - a) * (e + (1 - 2 * e) * q[:, 0])), v0 + .25 * (b + (d - b) * (e + (1 - 2 * e) * q[:, 1]))], -1).astype(np.float32); g.M[:] = "food"; return g


def clean(g):
    """what is silver here has been polished: own material instead of the tarnished swatch"""
    u0, v0, u1, v1 = SM.box01("silver"); q = g.UV[g.F].mean(1) if len(g.UV) == len(g.V) else g.UV.reshape(-1, 3, 2).mean(1); g.M[(g.M == "smalls") & (q[:, 0] > u0) & (q[:, 0] < u1) & (q[:, 1] > v0) & (q[:, 1] < v1)] = "silver_c"; return g


def dome(r, h, n, seg=26, m=6, bump=0., seed=0, p=2.0, k=1., oval=1., rim=0.):
    """heap or filled surface: polar grid, height h in the middle, 0 at the rim. k: how much of the cell it shows"""
    a = np.linspace(0, 2 * np.pi, seg + 1)[:-1]; q = np.linspace(0, 1, m + 1)[1:]; rn = RN(seed); f = rn.random((4, 3)); V, U = [[0, 0, h]], [[.5, .5]]
    for t in q:
        w = sum(np.sin((i + 2) * a * 1.0 + f[i, 0] * 6.3 + 3 * t * f[i, 1]) for i in range(4)) / 4 * bump * np.sin(np.pi * min(1, t * .9 + .05)); z = h * (1 - t ** p) + w * h; R_ = r * t * (1 + .10 * bump * np.sin(3 * a + f[0, 2] * 6)); V += np.c_[R_ * np.cos(a) * oval, R_ * np.sin(a), z + rim * (t == 1)].tolist(); U += np.c_[.5 + .5 * k * t * np.cos(a), .5 + .5 * k * t * np.sin(a)].tolist()
    F = [[0, 1 + i, 1 + (i + 1) % seg] for i in range(seg)] + [x for j in range(m - 1) for i in range(seg) for a0, b0 in ((1 + j * seg + i, 1 + j * seg + (i + 1) % seg),) for x in ([a0, a0 + seg, b0 + seg], [a0, b0 + seg, b0])]; return cel(Geo(V, F, U, "food", 70), n)


def dish(r, h, m="silver", foot=.5, lip=.006, n=30): return L([[0, 0], [r * foot, 0], [r * foot, .003], [r * (foot + .10), .006], [r * .86, h * .55], [r * .97, h * .92], [r + lip, h], [r + lip, h + .002], [r * .955, h * .94], [r * .84, h * .58], [r * foot, .010], [0, .009]], n, m, .4)
def filled(r, h, n, m="silver", lv=.80, bump=.25, seed=0, lathe_n=26, k=.9): return merge([dish(r, h, m, n=lathe_n), dome(r * (.80 + .17 * lv), .004, n, lathe_n, 4, bump, seed, k=k).mv(0, 0, h * lv - .002)])
def plate(r=.140, m="silver"): return L([[0, .002], [r * .62, .002], [r * .66, 0], [r * .70, .002], [r * .74, .010], [r * .97, .017], [r, .018], [r, .0205], [r * .96, .0205], [r * .73, .0135], [r * .68, .006], [0, .005]], 40, m, .4)


def roti(r=.085, seed=0, th=.0022, wave=1.):
    a = np.linspace(0, 2 * np.pi, 25)[:-1]; rn = RN(seed); f = rn.uniform(0, 6.3, 5); V, U = [[0, 0, .004]], [[.5, .5]]; rim = 1 + .018 * np.sin(3 * a + f[0]) + .012 * np.sin(7 * a + f[1])
    for t in (.35, .70, .93, 1.): z = (.0035 * np.sin(2 * a + f[2]) * t + .003 * np.sin(4 * a + f[3] + 3 * t) * t + .004 * np.sin(t * 5 + f[4]) ** 2) * wave; V += np.c_[r * t * rim * np.cos(a), r * t * rim * np.sin(a), z + th].tolist(); U += np.c_[.5 + .485 * t * np.cos(a), .5 + .485 * t * np.sin(a)].tolist()
    k = 24; F = [[0, 1 + i, 1 + (i + 1) % k] for i in range(k)] + [x for j in range(3) for i in range(k) for a0, b0 in ((1 + j * k + i, 1 + j * k + (i + 1) % k),) for x in ([a0, a0 + k, b0 + k], [a0, b0 + k, b0])]; g = Geo(V, F, U, "food", 80); e = np.array(V)[1 + 3 * k:]; n = len(e); W = np.r_[e, e - [0, 0, th * 1.6]]; s = Geo(W, [x for i in range(n) for j in ((i + 1) % n,) for x in ([i, i + n, j + n], [i, j + n, j])], np.r_[np.tile([[.03, .5]], (n, 1)), np.tile([[.05, .5]], (n, 1))], "food", 60); return cel(merge([g, s]), "roti")


def roti_fold(r=.080, seed=0):
    """folded twice, a quarter with its four layers"""
    rn = RN(seed); g = []
    for i in range(3):
        a = np.linspace(0, np.pi / 2, 9) + rn.normal(0, .03); V, U = [[0, 0, .003 + i * .0055]], [[.5, .5]]
        for t in (.5, .92, 1.): V += np.c_[r * t * np.cos(a), r * t * np.sin(a), .0035 + i * .0050 + .004 * np.sin(a * 2 + i) * t + .002 * i * t].tolist(); U += np.c_[.5 + .48 * t * np.cos(a + i * 1.7), .5 + .48 * t * np.sin(a + i * 1.7)].tolist()
        F = [[0, 1 + j, 2 + j] for j in range(8)] + [x for q in range(2) for j in range(8) for b in (1 + q * 9 + j,) for x in ([b, b + 9, b + 10], [b, b + 10, b + 1])]; t_ = Geo(V, F, U, "food", 80); e = np.array(V)[np.r_[0, 19:28, 0]]; m = len(e); W = np.r_[e, e - [0, 0, .003]]; s = Geo(W, [x for j in range(m - 1) for x in ([j, j + m, j + 1 + m], [j, j + 1 + m, j + 1])], np.tile([[.04, .5]], (2 * m, 1)), "food", 40); g += [t_, s]
    return cel(merge(g), "roti")


def orb(r, n, seg=14, k=.96, squash=1.): a = np.linspace(-np.pi / 2, np.pi / 2, 8 if seg > 11 else 7); g = lathe(np.stack([r * np.cos(a), r * squash * np.sin(a) + r * squash], -1), seg, "food"); d = g.V - [0, 0, r * squash]; d = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9); t = np.arccos(np.clip(d[:, 2], -1, 1)) / np.pi; q = np.hypot(d[:, 0], d[:, 1]) + 1e-9; g.UV = np.stack([.5 + .5 * k * t * d[:, 0] / q, .5 + .5 * k * t * d[:, 1] / q], -1).astype(np.float32); return cel(g, n)
def laddoo(r=.023, seed=0): return orb(r, "laddoo", 11, .55, .96).rot("z", seed * 77)


def laddoos(r=.023, base=4, seed=0):
    """pyramid of round sweets"""
    g = []; z = 0; d = r * 2.02
    for k in range(base, 0, -1):
        for i in range(k):
            for j in range(k): g.append(laddoo(r, seed + len(g)).mv((i - (k - 1) / 2) * d, (j - (k - 1) / 2) * d, z))
        z += d * .70
    return merge(g)


def stand(r=.14, h=.10, m="silver"): return L([[0, 0], [r * .52, 0], [r * .54, .006], [r * .40, .014], [.018, .030], [.012, h * .5], [.020, h * .58], [.012, h * .66], [.030, h - .010], [r * .95, h - .006], [r, h + .004], [r, h + .008], [r * .96, h + .001], [0, h]], 40, m, .4)


def cubes(r, z, n=9, seed=0, s=.017, m="cheese"):
    """paneer half sunk in the gravy"""
    rn = RN(seed); g = []
    for i in range(n): a, q = i * 2.4 + rn.uniform(0, .5), r * np.sqrt((i + .6) / n) * .88; w = s * rn.uniform(.85, 1.15); g.append(SM.X(w, w * rn.uniform(.8, 1.1), w * .8, .0022, m, .1).rot("x", rn.uniform(-22, 22)).rot("y", rn.uniform(-22, 22)).rot("z", rn.uniform(0, 90)).mv(q * np.cos(a), q * np.sin(a), z + s * rn.uniform(-.05, .22)))
    return merge(g)


SLICE = dict(cucumber=(0, .5, .5, 1), tomato=(.5, .5, 1, 1), lemon=(0, 0, .5, .5), onion=(.5, 0, 1, .5))
def slice_(k="cucumber", r=None, th=.004):
    r = r or dict(cucumber=.019, tomato=.027, lemon=.021, onion=.026)[k]; a = np.linspace(0, 2 * np.pi, 19)[:-1]; e = np.c_[np.cos(a), np.sin(a)]; V = np.r_[[[0, 0, th]], np.c_[e * r, np.full(18, th)], np.c_[e * r, np.zeros(18)]]; U = np.r_[[[.5, .5]], .5 + .47 * e, .5 + .497 * e]; F = [[0, 1 + i, 1 + (i + 1) % 18] for i in range(18)] + [x for i in range(18) for j in ((i + 1) % 18,) for x in ([1 + i, 19 + i, 19 + j], [1 + i, 19 + j, 1 + j])]; return cel(Geo(V, F, U, "food", 40), "slices", SLICE[k])


def salad(r=.15, seed=0):
    rn = RN(seed); g = [plate(r, "silver"), dome(r * .80, .020, "greens", 30, 5, .7, seed, 3.).mv(0, 0, .006)]
    for k, n, q, t in (("cucumber", 16, .70, 34), ("tomato", 11, .46, 30), ("onion", 5, .22, 22), ("lemon", 4, .80, 48)):
        for i in range(n): a = i / n * 2 * np.pi + rn.normal(0, .05) + (.4 if k == "lemon" else 0); g.append(slice_(k).rot("y", -t + rn.normal(0, 4)).mv(q * r, 0, .027 + .010 * (k == "tomato") + .016 * (k == "onion") + rn.uniform(0, .003)).rot("z", np.degrees(a)))
    return merge(g)


def rice(r=.13, h=.055, oval=1.45, seed=0):
    rn = RN(seed); g = [dome(r, h, "rice", 40, 8, .30, seed, 2.2, 1., oval)]
    for i in range(70): a = rn.uniform(0, 6.3); q = r * rn.uniform(.90, 1.10); g.append(tube([[-.0042, 0, 0], [0, 0, .0004], [.0042, 0, 0]], [.0007, .0011, .0006], 4, "food", caps=False).uvs(1, (0, 0)).rot("z", rn.uniform(0, 360)).mv(q * np.cos(a) * oval, q * np.sin(a), .0015 + h * max(0, 1 - (q / r) ** 2.2))); g[-1].UV = np.tile([[.31, .37]], (len(g[-1].UV), 1)); cel(g[-1], "rice")
    for i in range(16): a, q = rn.uniform(0, 6.3), r * .75 * rn.random() ** .5; g.append(SM.sw(tube(catmull([[-.010, 0, 0], [0, .003, .002], [.010, 0, 0]], 3), [.0028, .0036, .0036, .0034, .0030, .0024, .0010], 5, "smalls"), "bread").rot("z", rn.uniform(0, 360)).mv(q * np.cos(a) * oval, q * np.sin(a), h * (1 - (q / r) ** 2.2) + .002))
    return merge(g)


def samosa(s=.042, seed=0):
    """fried triangle with a pinched seam"""
    n = 9; P = np.array([[0, .95, .10], [-.90, -.55, .06], [.90, -.55, .06], [0, -.10, .98]], float) * s; g = []
    for a, b, c in ((0, 1, 3), (1, 2, 3), (2, 0, 3), (0, 2, 1)):
        V, U = [], []
        for i in range(n):
            for j in range(n - i): u, v = i / (n - 1), j / (n - 1); w = 1 - u - v; p = P[a] * w + P[b] * u + P[c] * v; nn = np.cross(P[b] - P[a], P[c] - P[a]); nn = nn / np.linalg.norm(nn); V.append(p + nn * s * .30 * (27 * u * v * w) ** .6 * (.4 if c == 1 else 1)); U.append([.1 + .8 * u, .1 + .8 * v])
        ix = lambda i, j: sum(n - q for q in range(i)) + j; F = [[ix(i, j), ix(i + 1, j), ix(i, j + 1)] for i in range(n - 1) for j in range(n - 1 - i)] + [[ix(i + 1, j), ix(i + 1, j + 1), ix(i, j + 1)] for i in range(n - 2) for j in range(n - 2 - i)]; g.append(Geo(V, F, U, "food", 50))
    r = tube(catmull([P[1], (P[1] + P[2]) / 2 + [0, -.10 * s, 0], P[2]], 4), .0032, 5, "food"); r.UV = r.UV * 0 + .5; return cel(merge(g + [r]), "fry").rot("z", seed * 61)


def papads(n=5, r=.085, seed=0):
    g = []
    for i in range(n): d = dome(r, .010, "papad", 22, 4, 1.2, seed + i, 1.2); d.V[:, 2] += .010 * np.sin(d.V[:, 0] * 60 + i) * (np.hypot(d.V[:, 0], d.V[:, 1]) / r); g.append(d.rot("y", 5 * (i % 3 - 1)).mv(.004 * (i % 2), .003 * (i % 3), .009 * i + .004)); g.append(g[-1].copy().flip())
    return merge(g)


def handi(r=.125, n="dal", m="copper", seed=0):
    """round pot with a collar and two ring handles, ladle in it"""
    h = r * 1.18; g = [L([[0, 0], [r * .45, 0], [r * .74, h * .10], [r * .97, h * .34], [r, h * .50], [r * .94, h * .68], [r * .78, h * .84], [r * .76, h * .90], [r * .88, h * .98], [r * .90, h], [r * .86, h], [r * .73, h * .90], [r * .75, h * .82], [r * .86, h * .70], [0, h * .66]], 44, m, .5), dome(r * .80, .004, n, 36, 4, .2, seed, k=.96).mv(0, 0, h * .775)]
    for s in (-1, 1): t = np.linspace(0, 2 * np.pi, 15); g.append(T(np.c_[s * (r * .98 + .022 + .020 * np.cos(t)), .030 * np.sin(t), h * .60 + .006 * np.cos(t)], .0035, 7, "brass", closed=True)); g.append(SM.X(.012, .024, .020, .003, "brass").mv(s * r * .985, 0, h * .60))
    g.append(T(catmull([[.02, .01, h * .74], [.05, .02, h * .80], [r * .74, .05, h * 1.03], [r * 1.35, .10, h * 1.62]], 7), [.0065] * 8 + [.0045] * 13 + [.006], 8, "silver")); return merge(g)


def jug(h=.24, m="silver"): r = h * .30; return merge([L([[0, 0], [r * .62, 0], [r * .64, .006], [r * .46, .014], [r * .52, .024], [r * .92, h * .26], [r, h * .40], [r * .88, h * .56], [r * .52, h * .74], [r * .48, h * .82], [r * .60, h * .96], [r * .64, h], [r * .59, h], [r * .43, h * .82], [0, h * .76]], 40, m, .4), T(catmull([[0, r * .50, h * .92], [0, r * 1.05, h * 1.00], [0, r * 1.42, h * .74], [0, r * .98, h * .46]], 8), [.006] * 6 + [.0075] * 12 + [.005] * 7, 8, m), T(catmull([[0, -r * .50, h * .93], [0, -r * .78, h * .985], [0, -r * .92, h * 1.0]], 4), [.016, .015, .014, .012, .010, .009, .007, .006, .005], 9, m)])


def rosette(r=.014, h=.013, n=6): 
    a = np.linspace(0, 2 * np.pi, n * 3 + 1)[:-1]; V = []; U = []
    for k, (q, z) in enumerate(((1., 0), (1.04, .25), (.74, .60), (.0, 1.0))): w = 1 + .20 * np.cos(a * n + k * .9); V += np.c_[r * q * w * np.cos(a), r * q * w * np.sin(a), np.full(len(a), h * z)].tolist(); U += np.c_[.3 + .1 * np.cos(a), .3 + .02 * k + .1 * np.sin(a)].tolist()
    m = len(a); return cel(Geo(V, [x for j in range(3) for i in range(m) for i2 in ((i + 1) % m,) for x in ([j * m + i, j * m + i2, (j + 1) * m + i2], [j * m + i, (j + 1) * m + i2, (j + 1) * m + i])], U, "food", 60), "icing")


def birthday(r=.135, h=.095, candles=7, seed=0):
    """white cake with his name on it and seven candles. returns (Geo, flame points)"""
    side = lathe([[r, 0], [r, h - .010], [r - .003, h - .003], [r - .010, h]], 48, "food"); side.UV = side.UV * 0 + np.c_[(np.arctan2(side.V[:, 1], side.V[:, 0]) / np.pi * 3) % 1., np.clip(side.V[:, 2] / h, 0, 1) * .5]; g = [stand(r * 1.28, .11, "silver"), cel(side, "icing").mv(0, 0, .11), dome(r - .008, .0015, "caketop", 48, 3, 0, 0, k=.98).mv(0, 0, .11 + h - .001)]; ro = rosette()
    for q, z, n in ((r + .004, .110, 24), (r - .012, .11 + h - .002, 22)):
        for i in range(n): a = i / n * 2 * np.pi; g.append(ro.copy().rot("z", i * 31).mv(q * np.cos(a), q * np.sin(a), z))
    for i in range(11): a = (i + .5) / 11 * 2 * np.pi; g.append(ball(.0088, 0, 12, "pnt_r", .95).mv((r - .012) * np.cos(a), (r - .012) * np.sin(a), .11 + h + .017))
    fl = []; rn = RN(seed)
    for i in range(candles): a = np.pi * (.08 + .84 * i / max(1, candles - 1)); x, y = r * .68 * np.cos(a), r * .68 * np.sin(a); z = .11 + h; l = .062 + rn.uniform(-.004, .004); g.append(L([[.0034, 0], [.0034, l], [0, l + .001]], 9, ("pnt_r", "pnt_y", "pnt_b", "card")[i % 4]).mv(x, y, z - .002)); g.append(T([[x, y, z + l - .004], [x + .0004, y, z + l + .005]], .0007, 4, "iron")); fl.append([x, y, z + l + .010])
    return merge(g), fl


def thali(seed=0, r=.150):
    """a served plate: rice, two bowls, folded bread, something sweet, something sour"""
    rn = RN(seed); q = lambda g, a, d, z=.006: g.mv(d * r * np.cos(np.radians(a)), d * r * np.sin(np.radians(a)), z); g = [plate(r, "silver"), q(filled(.036, .030, "dal", "silver", .82, .2, seed, 20).rot("z", seed * 40), 128, .50), q(filled(.036, .030, ("gravy", "palak")[seed % 2], "silver", .80, .2, seed + 5, 20).rot("z", seed * 70), 52, .50), q(cubes(.027, .024, 4, seed, .012), 52, .50, .004), q(dome(.044, .024, "rice", 22, 5, .4, seed, 2., .55, 1.15), -62, .40), q(roti_fold(.074, seed).rot("z", 150), -178, .10, .006), q(laddoo(.018, seed), -8, .60), q(dome(.012, .006, "pickle", 12, 3, .5, seed, k=.4), 92, .30), q(slice_("lemon", .016).rot("y", 14), -112, .60, .010), q(slice_("cucumber", .016).rot("y", 14), -128, .60, .012)]
    return merge(g)


def basket(r=.13, seed=0):
    """breads kept warm in a cloth"""
    g = [L([[0, .002], [r * .74, .002], [r * .80, 0], [r * .92, .030], [r, .055], [r * 1.02, .060], [r * .98, .060], [r * .88, .030], [r * .74, .008], [0, .006]], 36, "straw", .15)]; a = np.linspace(0, 2 * np.pi, 41)[:-1]; V = []
    for t, z in ((.55, .030), (.90, .052), (1.06, .066), (1.18, .050), (1.24, .034)): k = r * t * (1 + .06 * np.cos(4 * a) * (t > .95) + .025 * np.sin(11 * a + seed) * t); V.append(np.c_[k * np.cos(a), k * np.sin(a), z + .006 * np.sin(9 * a + t * 5) * t - .030 * np.maximum(0, np.cos(4 * a)) * (t > 1.1)])
    V = np.concatenate(V); m = len(a); c = Geo(V, [x for j in range(4) for i in range(m) for i2 in ((i + 1) % m,) for x in ([j * m + i, (j + 1) * m + i, (j + 1) * m + i2], [j * m + i, (j + 1) * m + i2, j * m + i2])], V[:, :2], "smalls", 70); c.UV = c.V[:, :2] / .8; c.M[:] = "sheet_w"; g.append(merge([c, c.copy().flip()]))
    for i in range(6): g.append(roti(.090, seed + i, wave=1 if i > 3 else .4).rot("z", i * 47).mv(.006 * np.cos(i * 2), .006 * np.sin(i * 2), .026 + i * .0062))
    return merge(g)


def glass_water(h=.13, r=.034): return L([[r * .74, .004], [r * .80, h * .1], [r, h], [r * .96, h], [r * .74, .010], [0, .009], [0, .001], [r * .70, .001]][::-1], 22, "silver", .3)


SHEET0 = dict(thali=thali, basket=basket, handi=handi, rice=lambda: merge([plate(.16, "silver").sc(1.42, 1, 1), rice().mv(0, 0, .008)]), paneer=lambda: merge([filled(.105, .060, "gravy", "silver", .82, .2, 3, 36), cubes(.080, .050, 16, 4)]), salad=salad, laddoos=lambda: merge([stand(.12, .08), laddoos().mv(0, 0, .082)]), birthday=lambda: birthday()[0], samosa=lambda: merge([plate(.12, "porc_b")] + [samosa(seed=i).mv(.055 * np.cos(i * 1.26), .055 * np.sin(i * 1.26), .008) for i in range(5)] + [samosa(seed=7).mv(0, 0, .040)]), papads=lambda: merge([plate(.12, "porc_b"), papads().mv(0, 0, .010)]), jug=jug, kheer=lambda: filled(.09, .055, "kheer", "porc_b", .84, .2, 5, 34))

SHEET = {k: (lambda f: lambda: clean(f()))(f) for k, f in SHEET0.items()}
