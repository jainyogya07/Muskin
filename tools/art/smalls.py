"""Small things for every room. Each function returns one Geo in material 'smalls' (sheet: smalls_tex.py), standing on z=0, front towards -y, wall things: X along the wall, Y up, Z out of the wall.
python smalls.py OUT.jpg  = contact sheet"""
import os, numpy as np
from kit import *
from smalls_tex import CELLS
A = 1 / 8; TILE["smalls"] = 1.0; RN = np.random.default_rng


def box01(n, sub=None):
    i = CELLS.index(n); x, y = i % 8, i // 8; x0, y0, x1, y1 = x * A, y * A, (x + 1) * A, (y + 1) * A
    if sub: a, b, c, d = sub; x0, x1, y0, y1 = x0 + a * A, x0 + c * A, y0 + b * A, y0 + d * A
    e = .0012; return x0 + e, 1 - y1 + e, x1 - e, 1 - y0 - e                                       # u0 v0 u1 v1, v up


def sw(g, n, size=.2, seed=0):
    """real surface on a part: its metric uv (tile 1) laid into the cell n, that is `size` metres wide. bigger parts are shrunk"""
    u0, v0, u1, v1 = box01(n); T = TILE.get(g.M[0], 1.0) if len(g.M) else 1.0; q = g.UV * T; q = q - q.min(0); e = q.max(0) + 1e-6; k = min(1., .97 * size / max(e)); q = q * k / size; r = RN(seed + len(g.V) * 7).random(2) * (1 - q.max(0)); g.UV = np.stack([u0 + (u1 - u0) * (q[:, 0] + r[0]), v0 + (v1 - v0) * (q[:, 1] + r[1])], -1).astype(np.float32); g.M[:] = "smalls"; return g


def img(g, n, sub=None):
    """0..1 uv onto a picture"""
    u0, v0, u1, v1 = box01(n, sub); q = np.clip(g.UV, 0, 1); g.UV = np.stack([u0 + (u1 - u0) * q[:, 0], v0 + (v1 - v0) * q[:, 1]], -1).astype(np.float32); g.M[:] = "smalls"; return g


def card(w, h, n, sub=None, nu=1, nv=1): g = quad([-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0], "smalls", nu, nv); g.UV = np.stack([g.V[:, 0] / w + .5, g.V[:, 1] / h + .5], -1); return img(g, n, sub)
def L(p, n=20, m="brass", size=.2, seed=0): return sw(lathe(p, n, "smalls"), m, size, seed)
def T(p, r, n=8, m="brass", caps=True, size=.2, closed=False): return sw(tube(np.asarray(p, float), r, n, "smalls", caps=caps, closed=closed), m, size)
def X(x, y, z, b=.003, m="mahog", size=.2, grain="z"): return sw(rbox(x, y, z, b, "smalls", grain), m, size)
def disc(r, z, n=24, m="brass", pic=None, sub=None): t = np.linspace(0, 2 * np.pi, n + 1); V = np.r_[[[0, 0, z]], np.stack([r * np.cos(t), r * np.sin(t), 0 * t + z], -1)]; g = Geo(V, np.stack([np.zeros(n, int), np.arange(1, n + 1), np.arange(2, n + 2)], -1), V[:, :2], "smalls"); g.UV = V[:, :2] / (2 * r) + .5 if pic else g.UV; return img(g, pic, sub) if pic else sw(g, m)
def ball(r, z=0, n=14, m="brass", k=1.0, size=.2): a = np.linspace(-np.pi / 2, np.pi / 2, max(6, n // 2 + 1)); return L(np.stack([r * np.cos(a), r * k * np.sin(a) + z], -1), n, m, size)
def arc(r, a0, a1, n=12, c=(0, 0, 0), ax="z"): t = np.radians(np.linspace(a0, a1, n)); p = np.stack([r * np.cos(t), r * np.sin(t), 0 * t], -1); p = p if ax == "z" else p[:, [0, 2, 1]] if ax == "y" else p[:, [2, 0, 1]]; return p + c


# ---- paper and books ----------------------------------------------------------------------------------------------------------------------------------
def book(w=.15, h=.22, t=.035, i=0, cover=None):
    """lying flat, spine towards -y? no: spine at -x, front cover up"""
    n, k = ("spines1", "spines2", "spines3")[i // 8 % 3], i % 8; col = ("leath_r", "leath_g", "leath_b", "leath_k")[i * 7 % 4]; g = [X(w - .004, h - .010, t - .006, .001, "pages", .12, "x").mv(.001, 0, t / 2)]
    for z in (0, t - .003): g.append(X(w, h, .003, .001, col).mv(0, 0, z + .0015))
    a = np.linspace(-np.pi / 2, np.pi / 2, 6); r = t / 2; P = np.stack([-w / 2 - .30 * r * np.cos(a), r + r * np.sin(a)], -1); V = np.stack([np.stack([P[:, 0], np.full(6, y), P[:, 1]], -1) for y in (-h / 2, h / 2)], 1); s = Geo(V, grid_faces(6, 2), np.stack([np.repeat(np.linspace(1, 0, 6)[:, None], 2, 1), np.repeat([[0., 1.]], 6, 0)], -1), "smalls", 80); g.append(img(s if _out(s, (-1, 0, 0)) else s.flip(), n, (k / 8, 0, (k + 1) / 8, 1)))
    if cover is not None: g.append(card(w * .96, h * .97, "covers", (cover % 2 * .5, cover // 2 * .5, cover % 2 * .5 + .5, cover // 2 * .5 + .5)).mv(.002, 0, t + .0004))
    return merge(g)


def _out(g, n): e = g.V[g.F]; return (np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]).sum(0) @ np.array(n, float)) > 0


def stack(n=4, seed=0, cover=0):
    r = RN(seed); z = 0; g = []
    for i in range(n): w, h, t = r.uniform(.13, .17), r.uniform(.19, .24), r.uniform(.022, .045); k = 1 - .05 * i; g.append(book(w * k, h * k, t, int(r.integers(24)), cover if i == n - 1 else None).rot("z", r.uniform(-14, 14) + 90 * (r.random() > .6)).mv(r.uniform(-.01, .01), r.uniform(-.01, .01), z)); z += t
    return merge(g)


def shelf_row(L_, h=.24, d=.17, seed=0, lean=.12, gap=.06):
    """books standing in a row along x from 0 to L_, spines at y=0 facing -y. light: 7 quads a book"""
    r = RN(seed); x = 0; g = []; V, F, U = [], [], []; n = 0
    def q(a, b, c, e, bx): nonlocal n; V.extend([a, b, c, e]); u0, v0, u1, v1 = bx; U.extend([[u0, v0], [u1, v0], [u1, v1], [u0, v1]]); F.extend([[n, n + 1, n + 2], [n, n + 2, n + 3]]); n += 4
    while x < L_ - .02:
        if r.random() < gap: x += r.uniform(.01, .09); continue
        w = min(r.uniform(.020, .052), L_ - x); H_ = h * r.uniform(.70, .97); D_ = d * r.uniform(.78, 1.); y = r.uniform(0, .016); s, k = ("spines1", "spines2", "spines3")[r.integers(3)], r.integers(8); lea = ("leath_r", "leath_g", "leath_b", "leath_k")[r.integers(4)]; b = box01(s, (k / 8, 0, (k + 1) / 8, 1)); m = (b[0] + b[2]) / 2; tl = np.tan(np.radians(r.uniform(4, 13))) * H_ if r.random() < lean * .5 else 0; Z = lambda xx, yy, z: [xx + tl * z / H_, yy, z]; xe = x + w; c = .0035
        q(Z(x, y + c, 0), Z(x + w * .5, y, 0), Z(x + w * .5, y, H_), Z(x, y + c, H_), (b[0], b[1], m, b[3])); q(Z(x + w * .5, y, 0), Z(xe, y + c, 0), Z(xe, y + c, H_), Z(x + w * .5, y, H_), (m, b[1], b[2], b[3])); l = box01(lea, (.1, .1, .9, .9)); q(Z(x, D_, 0), Z(x, y + c, 0), Z(x, y + c, H_), Z(x, D_, H_), l); q(Z(xe, y + c, 0), Z(xe, D_, 0), Z(xe, D_, H_), Z(xe, y + c, H_), l); p = box01("pages", (.1, .2, .9, .4)); q(Z(x + .002, y + c, H_ - .003), Z(xe - .002, y + c, H_ - .003), Z(xe - .002, D_, H_ - .003), Z(x + .002, D_, H_ - .003), p); x = xe + (tl if tl else 0) + .0006
    return Geo(V, F, U, "smalls", 30)


def open_book(w=.17, h=.24, seed=0):
    u = np.linspace(-1, 1, 25); z = .024 * np.abs(u) ** .45 * (1 - .55 * np.abs(u)) + .004; V = np.stack([np.stack([u * w, np.full(25, y), z], -1) for y in np.linspace(-h / 2, h / 2, 3)], 1); g = Geo(V, grid_faces(25, 3), np.stack([np.repeat((u[:, None] + 1) / 2, 3, 1), np.repeat(np.linspace(0, 1, 3)[None], 25, 0)], -1), "smalls", 80); gs = []
    for s in (0, 1): k = g.copy(); m = (k.V[k.F][:, :, 0].mean(1) > 0) == bool(s); k.keep(m); k.UV[:, 0] = np.clip(k.UV[:, 0] * 2 - s, 0, 1); gs.append(img(k, "letter" if s else "map"))
    e = [X(w * 2 + .012, h + .012, .003, .001, "leath_b").mv(0, 0, .0015)]
    for y, s in ((-h / 2, 1), (h / 2, -1)): b = Geo(np.stack([np.stack([u * w, 0 * u + y, 0 * u + .003], -1), np.stack([u * w, 0 * u + y, z], -1)], 1), grid_faces(25, 2), np.stack([np.repeat(u[:, None] * .1, 2, 1), np.repeat([[0, .02]], 25, 0)], -1), "smalls"); b = b if _out(b, (0, -s, 0)) else b.flip(); e.append(sw(b, "pages"))
    return merge(gs + e)


def paper(w=.20, h=.27, n="letter", seed=0, curl=.012):
    x, y = np.meshgrid(np.linspace(-w / 2, w / 2, 7), np.linspace(-h / 2, h / 2, 9), indexing="ij"); r = RN(seed); z = .0015 + curl * np.clip(np.abs(x / w + y / h * r.choice([-1, 1])) - .45, 0, 1) ** 1.5 * 2.6; g = Geo(np.stack([x, y, z], -1), grid_faces(7, 9), np.stack([x / w + .5, y / h + .5], -1), "smalls", 80); return img(g, n)


def newspaper(): return merge([paper(.30, .40, "news", 1, .02).mv(0, 0, .006), X(.30, .40, .006, .002, "paper_o").mv(0, 0, .003)])
def letters(seed=0): r = RN(seed); return merge([merge([X(.11, .16, .0015, .0004, "paper" if i % 2 else "paper_o"), card(.022, .026, "photos", (0, 0, .5, .5)).mv(.038, .058, .0009)]).rot("z", r.uniform(-25, 25)).mv(r.uniform(-.02, .02), r.uniform(-.02, .02), .001 + .0018 * i) for i in range(5)])
def playing(seed=0): r = RN(seed); return merge([card(.062, .09, "cards", (i % 4 * .25, i // 4 * .5, i % 4 * .25 + .25, i // 4 * .5 + .5)).rot("z", r.uniform(-60, 60)).mv(.05 * r.normal(), .05 * r.normal(), .001 + .0006 * i) for i in range(8)] + [X(.062, .09, .014, .001, "card").mv(.13, .03, .007), card(.062, .09, "cards", (.75, .5, 1, 1)).mv(.13, .03, .0143)])


# ---- desk, dressing table ------------------------------------------------------------------------------------------------------------------------------
def phone():
    """black desk telephone, dial towards -y"""
    k = [(.105, .085, 0), (.105, .085, .012), (.098, .078, .02), (.088, .066, .045), (.066, .046, .080), (.058, .040, .092)]; t = np.linspace(0, 2 * np.pi, 37); se = lambda a, b, z: np.stack([a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .55, b * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .55 + z * .12, 0 * t + z], -1); V = np.stack([se(*q) for q in k], 1); b = Geo(V, grid_faces(37, 6), np.stack([np.repeat(t[:, None] * .08, 6, 1), np.repeat(np.linspace(0, .14, 6)[None], 37, 0)], -1), "smalls", 50); g = [sw(b, "bake_k"), Geo(np.r_[[[0, .011, .092]], V[:, -1]], np.stack([np.zeros(36, int), np.arange(1, 37), np.arange(2, 38)], -1), np.zeros((38, 2)), "smalls")]; g[1].UV = g[1].V[:, :2]; g[1] = sw(g[1], "bake_k")
    d = merge([L([[.050, 0], [.050, .006], [.046, .010], [.043, .010]], 32, "brass"), disc(.043, .0095, 32, pic="dial"), L([[.016, .0095], [.016, .0125], [.014, .0135], [0, .0135]], 18, "brass")] + [T(arc(.0062, 0, 360, 10, (.030 * np.cos(np.radians(62 - i * 30)), .030 * np.sin(np.radians(62 - i * 30)), .0105)), .0009, 5, "steel", closed=False) for i in range(10)]); g.append(d.rot("x", 58).mv(0, -.071, .050))
    for x in (-.045, .045): g += [T([[x, .012, .088], [x, .012, .105], [x, .030, .118]], .006, 8, "brass"), T([[x, .012, .105], [x, -.008, .118]], .006, 8, "brass")]
    h = catmull([[-.098, .012, .118], [-.080, .012, .136], [-.03, .012, .146], [.03, .012, .146], [.080, .012, .136], [.098, .012, .118]], 6); g.append(T(h, .0105, 12, "bake_k"))
    for s in (-1, 1): g.append(L([[0, 0], [.026, .001], [.029, .006], [.028, .018], [.016, .030], [0, .032]], 20, "bake_k").rot("y", s * 14).mv(s * .103, .012, .092))
    a = np.linspace(0, 1, 90); c = catmull([[-.10, .06, .02], [-.16, .08, .008], [-.19, .02, .008], [-.15, -.06, .008], [-.105, -.02, .10]], 12); i = np.interp(a, np.linspace(0, 1, len(c)), np.arange(len(c))); P_ = np.stack([np.interp(i, np.arange(len(c)), c[:, q]) for q in range(3)], -1); w = a * 2 * np.pi * 22; g.append(T(P_ + np.stack([.005 * np.cos(w), .005 * np.sin(w), .005 * np.cos(w + 1) + .003], -1), .0016, 5, "rubber")); return merge(g)


def perfume(seed=0):
    r = RN(seed); k = seed % 4; m = ("porc_b", "lac_r", "porc_g", "ivory")[k]; h = r.uniform(.06, .09); w = r.uniform(.022, .034)
    p = {0: [[0, 0], [w * .7, 0], [w, h * .25], [w, h * .5], [w * .4, h * .8], [w * .28, h * .95]], 1: [[0, 0], [w * .6, 0], [w * .62, h * .8], [w * .25, h * .9], [w * .25, h]], 2: [[0, 0], [w * .5, 0], [w * 1.1, h * .4], [w * .3, h * .85], [w * .3, h]], 3: [[0, 0], [w * .9, 0], [w * .95, h * .1], [w * .6, h * .6], [w * .25, h * .9], [w * .25, h]]}[k]; z = p[-1][1]; g = [L(p, 20 if k != 1 else 4, m, .3), L([[w * .32, z - .004], [w * .34, z + .006], [w * .2, z + .008]], 14, "gilt"), ball(w * .42, z + .008 + w * .4, 14, "silver" if k % 2 else "gilt", 1.25)]
    if k == 3: g += [T(catmull([[w * .3, 0, z], [w * 1.2, 0, z + .01], [w * 1.9, 0, z - .02]], 5), .002, 6, "gilt"), ball(.013, 0, 12, "leath_r").mv(w * 2.1, 0, z - .032)]
    return merge(g)


def photo(w=.13, h=.17, i=0, m="silver"):
    """picture on its stand, leaning back"""
    pr = np.array([[0, 0], [-.002, .006], [.004, .012], [.012, .010], [.018, .013], [.024, .006], [.024, 0]]); a, b = w / 2 - .02, h / 2 - .02; fr = sweep(pr, [[a, -b, 0], [a, b, 0], [-a, b, 0], [-a, -b, 0]], "smalls", up=(0, 0, 1), closed=True); fr = fr if _out(Geo(fr.V, fr.F[:0], fr.UV), (0, 0, 1)) or fr.V[:, 0].max() > a + .02 else fr; g = merge([sw(fr, m), card(2 * a, 2 * b, "photos", (i % 2 * .5, i // 2 % 2 * .5, i % 2 * .5 + .5, i // 2 % 2 * .5 + .5)).mv(0, 0, .004), X(w - .006, h - .006, .004, .001, "leath_k").mv(0, 0, -.002), X(.03, h * .72, .003, .001, "leath_k").rot("x", -26).mv(0, -.012, -.032)]); return g.rot("x", 78).mv(0, 0, h / 2 * np.sin(np.radians(78)) + .001)


def brushes():
    """hair brush, comb and hand mirror, silver backs"""
    o = lambda a, b, n=26: np.stack([a * np.cos(np.linspace(0, 2 * np.pi, n)), b * np.sin(np.linspace(0, 2 * np.pi, n))], -1); g = []
    for a, b, hl, top, x, y, r in ((.045, .055, .12, "steel", -.07, 0, 8), (.030, .055, .10, "silver", .05, .01, -14)):
        q = o(a, b); V = np.stack([np.c_[q * s, np.full(len(q), z)] for s, z in ((.9, 0), (1, .003), (1, .008), (.86, .012))], 1); e = Geo(V, grid_faces(len(q), 4), np.stack([np.repeat(np.linspace(0, .3, len(q))[:, None], 4, 1), np.repeat([[0, .003, .008, .02]], len(q), 0)], -1), "smalls", 60); c = Geo(np.r_[[[0, 0, .0115]], V[:, -1]], np.stack([np.zeros(len(q) - 1, int), np.arange(1, len(q)), np.arange(2, len(q) + 1)], -1), np.r_[[[0, 0]], V[:, -1, :2]], "smalls", 60); hd = T(catmull([[0, -b, .006], [0, -b - hl * .4, .008], [0, -b - hl, .006]], 7), [.006, .007, .008, .008, .007, .006, .006, .006, .006, .007, .009, .010, .011, .010, .006][: 15], 10, "silver"); g.append(merge([sw(e, "silver"), sw(c, top), hd]).rot("z", r).mv(x, y, 0))
    g.append(merge([X(.15, .030, .004, .001, "ivory").mv(0, .010, .002)] + [X(.0018, .022, .003, .0005, "ivory").mv(-.072 + i * .0045, -.014, .002) for i in range(33)]).rot("z", 72).mv(.14, .0, 0)); return merge(g)


def jewel_box(open_=0): g = [X(.20, .14, .070, .004, "walnut").mv(0, 0, .045), X(.206, .146, .010, .003, "brass").mv(0, 0, .010), X(.206, .146, .008, .003, "brass").mv(0, 0, .078)] + [ball(.008, .006, 10).mv(x, y, 0) for x in (-.09, .09) for y in (-.06, .06)]; l = merge([X(.20, .14, .022, .008, "walnut").mv(0, -.07, .011), X(.10, .06, .003, .001, "gilt").mv(0, -.07, .0225), X(.018, .006, .024, .002, "brass").mv(0, -.143, 0)]); g += [l.rot("x", -open_).mv(0, .07, .082)]; g += [X(.19, .13, .003, .001, "leath_r").mv(0, 0, .081)] if open_ else []; return merge(g)
def ashtray(): return merge([L([[0, 0], [.055, 0], [.062, .012], [.066, .024], [.060, .026], [.052, .014], [0, .010]], 24, "porc_g"), T([[.02, .0, .022], [.075, .02, .032]], [.0055, .0055], 10, "leath_b"), T([[.066, .017, .0305], [.08, .022, .033]], [.0056, .0050], 10, "lead"), ball(.012, .012, 8, "lead", .5)])
def inkwell(): r = np.linspace(0, 1, 14); q = catmull([[.01, 0, .035], [.05, .01, .12], [.12, .03, .20]], 7); f = np.stack([q + [0, s * .016 * np.sin(np.clip((k - .25) / .75, 0, 1) * np.pi) ** .6, .004 * s] if False else q for s in (1,) for k in (0,)], 0)[0]; wd = .017 * np.sin(np.clip((np.linspace(0, 1, len(q)) - .22) / .78, 0, 1) * np.pi) ** .5; fe = Geo(np.stack([q + np.c_[0 * wd, -wd, 0 * wd], q, q + np.c_[0 * wd, wd, 0 * wd]], 1), grid_faces(len(q), 3), np.stack([np.repeat([[0, .02, .04]], len(q), 0), np.repeat(np.linspace(0, .2, len(q))[:, None], 3, 1)], -1), "smalls", 80); return merge([X(.16, .10, .012, .004, "ebony").mv(0, 0, .006), L([[0, .012], [.026, .012], [.028, .03], [.022, .044], [.014, .048], [.012, .044]], 4, "steel").rot("z", 45), L([[.015, .046], [.017, .052], [.008, .058], [0, .060]], 16, "brass"), sw(fe.copy(), "card"), sw(fe.flip().mv(0, 0, -.0006), "card"), T(q, .0012, 5, "ivory"), X(.10, .006, .003, .001, "ivory").mv(.0, -.038, .0135)])
def alarm_clock(): return merge([L([[.05, 0], [.054, .004], [.054, .044], [.05, .048], [0, .048]], 32, "brass").rot("x", 90).mv(0, .024, .066), disc(.049, 0, 32, pic="clock2").rot("x", 90).mv(0, -.0246, .066), T([[0, -.0262, .066], [-.026, -.0262, .076]], .0013, 5, "iron"), T([[0, -.0268, .066], [.0355, -.0268, .066]], .0009, 5, "iron")] + [merge([L([[.022, 0], [.021, .010], [.012, .018], [0, .021]], 18, "brass").mv(0, 0, .0), T([[0, 0, -.014], [0, 0, 0]], .003, 6)]).rot("y", s * 28).mv(s * .031, 0, .125) for s in (-1, 1)] + [T(arc(.030, 30, 150, 10, (0, 0, .122), "y"), .0025, 6), T([[-.03, 0, .022], [-.045, 0, 0]], .004, 8), T([[.03, 0, .022], [.045, 0, 0]], .004, 8), X(.006, .006, .016, .001, "iron").mv(0, 0, .152)])
def pocket_watch(): return merge([L([[0, 0], [.018, .001], [.0225, .004], [.0225, .008], [.020, .010]], 28, "gilt"), disc(.020, .0098, 28, pic="clock1"), T(arc(.006, 0, 360, 14, (0, .031, .005)), .0013, 6, "gilt"), T([[0, .022, .005], [0, .027, .005]], .0028, 8, "gilt"), T([[0, 0, .0104], [-.010, .004, .0104]], .0007, 4, "iron"), T([[0, 0, .0108], [.015, 0, .0108]], .0005, 4, "iron"), T(catmull([[0, .036, .003], [.03, .05, .002], [.06, .02, .002], [.09, .04, .002], [.12, .0, .002]], 9), .0017, 5, "gilt")])


# ---- light, metal, wall --------------------------------------------------------------------------------------------------------------------------------
def candelabra(arms=4, h=.40, m="silver"):
    """returns Geo, list of flame points"""
    g = [L([[0, 0], [.075, 0], [.078, .008], [.060, .016], [.040, .022], [.022, .040], [.014, .060], [.020, .075], [.014, .090], [.011, h * .5], [.020, h * .56], [.012, h * .62], [.010, h - .05], [.018, h - .03], [.020, h - .01], [.028, h], [.020, h + .004], [.012, h + .004]], 22, m)]; fl = [(0, 0, h + .004)]
    for i in range(arms):
        a = np.radians(360 / arms * i + 45); c, s = np.cos(a), np.sin(a); q = catmull([[0, 0, h * .60], [.05, 0, h * .54], [.11, 0, h * .66], [.125, 0, h * .84]], 8); g.append(T(np.stack([q[:, 0] * c, q[:, 0] * s, q[:, 2]], -1), np.linspace(.007, .0045, len(q)), 8, m)); g.append(L([[0, 0], [.012, .002], [.030, .012], [.031, .015], [.014, .013], [.013, .032], [.010, .032]], 16, m).mv(.125 * c, .125 * s, h * .84 - .002)); fl.append((.125 * c, .125 * s, h * .84 + .030))
    r = RN(3); out = []
    for x, y, z in fl: l = r.uniform(.07, .16); g.append(L([[.0105, 0], [.0105, l - .008], [.0115, l - .003], [.008, l], [0, l - .004]], 12, "wax").mv(x, y, z - .004)); g.append(T([[x, y, z + l - .010], [x + .001, y, z + l + .006]], .0011, 5, "iron")); out.append([x, y, z + l + .016])
    return merge(g), out


def switch(n=1): return merge([X(.075 + .045 * (n - 1), .115, .007, .003, "brass").mv(0, 0, .0035)] + [merge([L([[.011, 0], [.011, .004], [.007, .006]], 14, "brass"), T([[0, 0, .004], [0, -.007, .022]], [.0035, .0045], 8, "bake_k")]).mv((i - (n - 1) / 2) * .045, 0, .007) for i in range(n)] + [L([[.004, 0], [.003, .0015], [0, .002]], 8, "brass_d").mv(0, y, .007) for y in (-.045, .045)])
def socket(): return merge([L([[.040, 0], [.040, .008], [.034, .014], [.030, .014], [.028, .008], [0, .008]], 28, "bake_b"), L([[.0036, 0], [.0036, .0012], [0, .0012]], 8, "iron").mv(-.0095, 0, .0082), L([[.0036, 0], [.0036, .0012], [0, .0012]], 8, "iron").mv(.0095, 0, .0082), L([[.0030, 0], [.0025, .001], [0, .0012]], 8, "brass").mv(0, 0, .0082)])
def vent(w=.34, h=.20):
    """cast iron grille"""
    g = [sw(sweep(np.array([[0, .002], [.004, .008], [.016, .010], [.022, .004], [.022, 0]]), [[w / 2 - .02, -h / 2 + .02, 0], [w / 2 - .02, h / 2 - .02, 0], [-w / 2 + .02, h / 2 - .02, 0], [-w / 2 + .02, -h / 2 + .02, 0]], "smalls", closed=True), "iron"), sw(quad([-w / 2 + .02, -h / 2 + .02, .0008], [w / 2 - .02, -h / 2 + .02, .0008], [w / 2 - .02, h / 2 - .02, .0008], [-w / 2 + .02, h / 2 - .02, .0008], "smalls"), "rubber")]; a, b = w / 2 - .02, h / 2 - .02; nx, ny = int(a * 2 / .04), int(b * 2 / .04)
    for i in range(nx):
        for j in range(ny): g.append(T(arc(.0175, 0, 360, 13, (-a + (i + .5) * 2 * a / nx, -b + (j + .5) * 2 * b / ny, .005)), .0024, 4, "iron", False))
    return merge(g)


def radiator(n=9, h=.52, d=.14):
    """cast iron columns with a leaf pattern, pipes and valve. stands along x, middle at 0"""
    p = .062; g = []; t = np.linspace(0, 2 * np.pi, 25)
    for i in range(n):
        x = (i - (n - 1) / 2) * p
        for y in (-d * .30, d * .30): g.append(L([[.012, .06], [.022, .085], [.020, .12], [.0185, h / 2], [.020, h - .10], [.023, h - .06], [.014, h - .035]], 12, "iron", .5).sc(1.15, 1, 1).mv(x, y, 0))
        for z in (.075, h - .05): g.append(X(p * .86, d * .94, .045, .018, "iron", .5).mv(x, 0, z))
        if i in (0, n - 1): g += [L([[.020, 0], [.016, .012], [.014, .06]], 10, "iron").mv(x, y, 0) for y in (-d * .3, d * .3)]
    e = n * p / 2; g += [T([[-e - .10, 0, .075], [e + .06, 0, .075]], .013, 10, "iron", size=.5), T([[-e - .10, 0, .078], [-e - .10, 0, 0]], .012, 10, "copper"), merge([L([[.016, 0], [.018, .02], [.012, .05], [.010, .06]], 12, "brass"), L([[.008, .06], [.024, .064], [.026, .074], [.020, .082], [0, .084]], 16, "bake_k")]).mv(-e - .10, 0, .085)]; return merge(g)


def bell_board(n=8, w=1.5):
    """servants' bells on their springs, a name under each (wall)"""
    g = [X(w, .30, .022, .004, "mahog", .6, "x").mv(0, 0, .011), X(w + .05, .03, .035, .006, "mahog", .6, "x").mv(0, .16, .0175)]
    for i in range(n): x = (i - (n - 1) / 2) * w / n; g += [card(w / n * .86, w / n * .86 / 8 * 1.15, "bells", (0, i % 8 / 8, 1, (i % 8 + 1) / 8)).mv(x, -.105, .0226), T(catmull([[x, .11, .022], [x, .13, .06], [x + .02, .10, .085], [x + .025, .06, .085]], 6), .0022, 6, "steel"), L([[.004, .042], [.010, .038], [.016, .024], [.022, .008], [.030, 0], [.027, .0], [.014, .02], [0, .034]], 18, "brass").rot("x", -90).mv(x + .025, .018, .085), ball(.006, 0, 8, "iron").mv(x + .025, .012, .085)]
    return merge(g)


def bell_pull(l=.9): return merge([L([[.030, 0], [.030, .004], [.02, .010], [0, .012]], 20, "brass").mv(0, 0, 0), X(.045, l, .003, .001, "leath_r", .5).mv(0, -l / 2 - .02, .014), X(.050, .012, .006, .002, "brass").mv(0, -l - .02, .014)] + [T([[x, -l - .025, .014], [x * 1.2, -l - .085, .016]], .0016, 4, "gilt") for x in np.linspace(-.02, .02, 9)])
def hooks(n=4, w=.8): return merge([X(w, .09, .020, .006, "mahog", .5, "x").mv(0, 0, .010)] + [merge([T(catmull([[0, .02, .02], [0, .03, .07], [0, .065, .085]], 6), .0055, 8, "brass"), ball(.009, 0, 10).mv(0, .068, .086), T(catmull([[0, -.01, .02], [0, -.045, .045], [0, -.02, .075]], 6), .005, 8, "brass"), ball(.008, 0, 10).mv(0, -.018, .077), L([[.018, 0], [.016, .005], [0, .006]], 16).sc(.7, 1.7, 1).mv(0, 0, .02)]).mv((i - (n - 1) / 2) * w / n, 0, 0) for i in range(n)])
def barometer(): return merge([L([[.095, 0], [.095, .018], [.085, .030], [.072, .026]], 32, "mahog", .5), disc(.072, .024, 32, pic="clock1"), L([[.074, .024], [.074, .034], [.068, .034], [.068, .024]], 32), T([[0, 0, .028], [-.045, .03, .028]], .0016, 5, "iron"), X(.055, .30, .020, .008, "mahog", .5).mv(0, .22, .010), X(.018, .24, .006, .002, "ivory").mv(0, .22, .022), T([[0, .12, .027], [0, .33, .027]], .0022, 6, "steel"), L([[.03, 0], [.03, .015], [0, .02]], 20, "mahog").mv(0, .385, 0), ball(.02, .01, 14, "mahog").mv(0, -.105, 0)])


# ---- hall and fire place ---------------------------------------------------------------------------------------------------------------------------------
def top_hat(): return merge([L([[.115, .006], [.150, .010], [.152, .013], [.108, .012], [.095, .020], [.090, .08], [.097, .150], [.094, .156], [0, .158]], 36, "leath_k", .5).sc(1, 1.14, 1), L([[.0965, .016], [.0945, .045], [.093, .045]], 36, "rubber").sc(1, 1.14, 1)])
def boots():
    g = []
    for s, a in ((-1, 6), (1, -9)):
        K = [(.13, .040, .000, .018), (.09, .046, .000, .045), (.03, .044, .000, .068), (-.03, .040, .000, .085)]; t = np.linspace(0, 2 * np.pi, 21); R = []
        for z, a0, b0, cy in ((0, .044, .135, -.01), (.018, .046, .138, -.01), (.045, .044, .126, -.004), (.070, .040, .098, .020), (.095, .038, .068, .048), (.14, .040, .058, .056), (.21, .046, .060, .056), (.26, .049, .062, .054)): R.append(np.stack([a0 * np.cos(t) * (1 - .12 * (np.sin(t) < 0) * np.abs(np.sin(t))), cy + b0 * np.sin(t), 0 * t + z], -1))
        V = np.stack(R, 1); b = Geo(V, grid_faces(21, 8), np.stack([np.repeat(t[:, None] * .05, 8, 1), V[..., 2]], -1), "smalls", 60); top = Geo(np.r_[[[0, .054, .20]], V[:, -1]], np.stack([np.zeros(20, int), np.arange(1, 21), np.arange(2, 22)], -1), np.zeros((22, 2)), "smalls"); top.UV = top.V[:, :2]; so = X(.088, .272, .012, .005, "rubber", .4).mv(0, -.01, .004); g.append(merge([sw(b, "leath_k", .4), sw(top, "leath_b"), so, X(.07, .06, .02, .004, "rubber").mv(0, .085, -.004)] + [T([[-.026, -.018 + k * .0155, .078 + .017 * k + (k > 2) * .0], [.026, -.018 + k * .0155, .078 + .017 * k]], .0018, 5, "rubber") for k in range(4)]).rot("z", a).mv(s * .062, 0, .012))
    return merge(g)


def cane(h=.92): q = arc(.045, 0, 200, 12, (0, 0, h - .045), "y"); return merge([T(np.r_[[[.045, 0, 0], [.045, 0, h * .5]], q], .0085, 10, "ebony", size=.6), L([[.010, 0], [.0095, .05], [.0085, .05]], 10, "brass").mv(.045, 0, -.002), L([[.0097, 0], [.0105, .01], [.0097, .02]], 12, "silver").mv(.045, 0, h - .10)])
def fire_tools():
    g = [L([[0, 0], [.09, 0], [.092, .010], [.06, .020], [.02, .035], [.012, .05]], 22, "iron", .4), T([[0, 0, .04], [0, 0, .66]], .008, 10, "brass"), L([[.008, 0], [.016, .015], [.012, .03], [.020, .045], [.012, .065], [0, .07]], 14, "brass").mv(0, 0, .65), T([[-.09, 0, .56], [.09, 0, .56]], .005, 8, "brass"), T([[0, -.09, .56], [0, .09, .56]], .005, 8, "brass")]
    for i, (x, y) in enumerate(((-.085, 0), (.085, 0), (0, -.085), (0, .085))):
        g += [T([[x, y, .60], [x, y, .14]], .0045, 7, "iron"), L([[.004, 0], [.009, .01], [.006, .022], [.010, .034], [0, .042]], 12, "brass").mv(x, y, .60)]; g.append([X(.075, .008, .12, .003, "iron").mv(x, y, .09), T([[x, y, .14], [x, y, .05], [x + .03, y, .065]], .0055, 7, "iron"), merge([T([[x + dx, y + dy, .14], [x + dx * 2.2, y + dy * 2.2, .05]], .003, 4, "straw") for dx in (-.012, 0, .012) for dy in (-.012, 0, .012)]), merge([T([[x - .008, y, .14], [x - .012, y, .05]], .004, 6, "iron"), T([[x + .008, y, .14], [x + .012, y, .05]], .004, 6, "iron")])][i])
    return merge(g)


def coal_scuttle(): t = np.linspace(0, 2 * np.pi, 29); R = [(.10, .10, 0, 0), (.115, .125, 0, .06), (.13, .15, -.01, .16), (.135, .175, -.03, .24)]; V = np.stack([np.stack([a * np.cos(t), cy + b * np.sin(t), z + (0, 0, .03, .07)[i] * np.sin(t)], -1) for i, (a, b, cy, z) in enumerate(R)], 1); b = Geo(V, grid_faces(29, 4), np.stack([np.repeat(t[:, None] * .12, 4, 1), np.repeat([[0, .07, .17, .26]], 29, 0)], -1), "smalls", 60); i = b.copy(); i.V[:, :2] *= .965; r = RN(1); c = [ball(r.uniform(.022, .038), 0, 7, "rubber").rot("x", r.uniform(0, 90)).mv(*(r.normal(0, .045, 2)), .17 + r.uniform(0, .05)) for _ in range(26)]; return merge([sw(b, "copper", .5), sw(i.flip(), "iron", .5), T(np.r_[V[:, 3], V[:1, 3]], .005, 6, "brass", False), T(arc(.15, 0, 180, 14, (0, 0, .24), "y"), .006, 8, "brass"), L([[.11, 0], [.105, .02]], 24, "brass")] + c)
def log(l=.40, r=.045, seed=0): t = np.linspace(0, 2 * np.pi, 17); n = RN(seed); k = 1 + .10 * np.sin(t * 3 + n.random() * 6) + .05 * np.sin(t * 5); k[-1] = k[0]; V = np.stack([np.stack([np.full(17, x), r * k * np.cos(t), r * k * np.sin(t)], -1) for x in np.linspace(-l / 2, l / 2, 5)], 0); b = Geo(V, grid_faces(5, 17), np.stack([np.repeat(t[None] * .2, 5, 0), np.repeat(np.linspace(0, l, 5)[:, None], 17, 1)], -1), "smalls", 60); b = b if _out(Geo(b.V, b.F[:4], b.UV), (0, 1, 0)) else b.flip(); g = [sw(b, "oak", .5)]; [g.append(sw((lambda q: q if _out(q, (s, 0, 0)) else q.flip())(Geo(np.r_[[[s * l / 2, 0, 0]], V[0 if s < 0 else 4]], np.stack([np.zeros(16, int), np.arange(1, 17), np.arange(2, 18)], -1), np.r_[[[0, 0]], V[0][:, 1:]], "smalls")), "cork", .12)) for s in (-1, 1)]; return merge(g)
def log_basket(): r = RN(2); t = np.linspace(0, 2 * np.pi, 33); g = [L([[0, .004], [.20, .004], [.235, .10], [.25, .24], [.258, .245], [.262, .25], [.245, .25], [.232, .11], [.20, .012]], 32, "straw", .5), T(arc(.25, 0, 180, 18, (0, 0, .24), "x"), .011, 8, "straw")]; [g.append(log(.36, r.uniform(.035, .055), i).rot("y", r.uniform(-9, 9)).rot("z", r.uniform(60, 120)).mv(x, r.uniform(-.02, .02), z)) for i, (x, z) in enumerate(((-.12, .07), (0, .06), (.12, .07), (-.07, .15), (.06, .15), (0, .235), (-.13, .19), (.13, .20)))]; return merge(g)
def globe(): a = np.linspace(-np.pi / 2, np.pi / 2, 15); s = lathe(np.stack([.15 * np.cos(a), .15 * np.sin(a)], -1), 28, "smalls"); s.UV = np.stack([(np.arctan2(s.V[:, 1], s.V[:, 0]) / (2 * np.pi)) % 1, s.V[:, 2] / .30 + .5], -1); s.UV[:, 0] = np.repeat(np.linspace(0, 1, 29), 15); q = img(s, "map"); ring = arc(.162, -90, 90, 20, ax="x"); return merge([q.rot("x", 23).mv(0, 0, .33), T(ring, .005, 6, "brass", False).rot("x", 23).mv(0, 0, .33), L([[0, 0], [.10, 0], [.105, .012], [.07, .024], [.025, .04], [.018, .08], [.028, .10], [.016, .13], [.014, .17]], 24, "mahog", .4), L([[.175, 0], [.20, .002], [.20, .012], [.175, .012]], 36, "mahog", .5).mv(0, 0, .325)] + [T([[.185 * np.cos(t), .185 * np.sin(t), .325], [.07 * np.cos(t), .07 * np.sin(t), .10]], .007, 8, "mahog") for t in np.radians([45, 135, 225, 315])])
def bird_cage(): g = [L([[0, .0], [.17, 0], [.18, .012], [.175, .03], [.165, .03], [.165, .012], [0, .012]], 32, "brass_d", .4), T([[-.10, 0, .16], [.10, 0, .16]], .006, 8, "oak")]; [g.append(T(np.stack([[.165 * np.cos(a) * k, .165 * np.sin(a) * k, z] for k, z in ((1, .02), (1, .14), (1, .28), (.94, .34), (.76, .40), (.45, .44), (.06, .465))]), .0018, 4, "brass_d", False)) for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)]; g += [T(np.stack([.166 * np.cos(t := np.linspace(0, 2 * np.pi, 33)), .166 * np.sin(t), 0 * t + z], -1), .0026, 5, "brass_d", False) for z in (.10, .28)]; g += [L([[.02, .46], [.012, .48], [.016, .49], [0, .50]], 12, "brass_d"), T(arc(.022, 0, 360, 14, (0, 0, .52), "y"), .003, 6, "brass_d"), T([[-.03, 0, .33], [-.03, 0, .22], [.03, 0, .22], [.03, 0, .33]], .0016, 4, "brass_d")]; return merge(g)
def gramophone():
    t = np.linspace(0, 1, 17); q = catmull([[.0, .10, .17], [0, .15, .30], [0, .10, .44], [0, -.02, .50], [0, -.16, .50]], 6); s = np.linspace(0, 1, len(q)); r = .012 + .030 * s + .165 * s ** 5; n = 24; a = np.linspace(0, 2 * np.pi, n + 1); w = tube(q, 1.0, n, "smalls", caps=False); V = w.V.reshape(len(q), n + 1, 3); P_ = V - q[:, None]; pet = 1 + .10 * s[:, None] ** 5 * np.cos(a * 8)[None]; V = q[:, None] + P_ * (r[:, None] * pet)[..., None]; h = Geo(V, grid_faces(len(q), n + 1), np.stack([np.repeat(a[None] * .06, len(q), 0), np.repeat(s[:, None] * .5, n + 1, 1)], -1), "smalls", 70); i = h.copy(); i.V = (q[:, None] + (V - q[:, None]) * .97).reshape(-1, 3).astype(np.float32); o = _out(Geo(h.V, h.F[: n * 2], h.UV), (0, 0, 0)); e = h.V[h.F]; nn = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); c = np.repeat(np.repeat(q[:-1], n, 0), 1, 0); out = ((e.mean(1)[: len(c)] - c) * nn[: len(c)]).sum() > 0
    g = [sw(h if out else h.flip(), "brass", .6), sw(i.flip() if out else i, "lac_r", .6), X(.34, .34, .15, .008, "mahog", .5).mv(0, 0, .085), X(.37, .37, .022, .008, "mahog", .5).mv(0, 0, .012), X(.36, .36, .012, .005, "mahog", .5).mv(0, 0, .160), L([[0, .166], [.145, .166], [.147, .172], [.145, .175], [0, .175]], 40, "iron"), L([[.135, .1755], [.136, .1775], [.045, .1775], [.044, .1785], [0, .1785]], 40, "lac_k"), disc(.043, .1788, 24, pic="covers", sub=(0, .5, .5, 1)), T([[0, 0, .178], [0, 0, .188]], .003, 8, "steel"), T([[.17, .0, .09], [.215, .0, .09], [.215, 0, .04]], .005, 8, "steel"), L([[.007, 0], [.009, .03], [0, .034]], 10, "ebony").rot("y", 90).mv(.215, 0, .04), T(catmull([[0, .10, .175], [.03, .09, .215], [.07, .04, .21], [.075, -.02, .195]], 6), .007, 8, "steel"), L([[0, 0], [.022, .002], [.022, .012], [0, .014]], 20, "steel").rot("y", 80).mv(.070, -.03, .20)]; return merge(g)


# ---- kitchen and table ---------------------------------------------------------------------------------------------------------------------------------
def plate(r=.13, m="porc_b", n=32): g = L([[0, .0015], [r * .55, 0], [r * .60, .004], [r * .70, .010], [r, .020], [r * 1.0, .022], [r * .70, .0125], [r * .60, .007], [0, .0045]], n, m, .3); return g
def cup(m="porc_b", saucer=True): g = [L([[0, .004], [.020, .003], [.022, .006], [.030, .020], [.038, .048], [.040, .058], [.0385, .058], [.034, .040], [.024, .014], [0, .010]], 24, m), T(catmull([[.037, 0, .048], [.056, 0, .050], [.058, 0, .030], [.032, 0, .022]], 6), .0032, 7, m)]; return merge([q.mv(0, 0, .010) for q in g] + [plate(.07, m)] if saucer else g)
def plates(n=6, m="porc_w", seg=32): return merge([plate(.125, m, seg).rot("z", i * 40).mv(0, 0, i * .0065) for i in range(n)])
def cutlery():
    f = lambda q, w, z=.003: X(w, q, .002, .0008, "silver"); fork = merge([T([[0, -.09, .004], [0, .0, .003], [0, .035, .004]], [.0045, .003, .0035], 7, "silver")] + [T([[x, .035, .004], [x, .085, .007]], .0013, 5, "silver") for x in (-.008, -.0027, .0027, .008)] + [X(.020, .012, .002, .0008, "silver").mv(0, .036, .004)]); knife = merge([T([[0, -.10, .004], [0, -.01, .004]], [.006, .0045], 8, "silver"), X(.018, .115, .0018, .0006, "steel").mv(.001, .048, .004)]); t = np.linspace(0, 2 * np.pi, 17); sp = L([[0, 0], [.012, .0015], [.018, .006], [.0175, .0065], [.012, .003], [0, .0015]], 18, "silver").sc(1, 1.5, 1).mv(0, .055, .001); spoon = merge([T([[0, -.09, .004], [0, .01, .003], [0, .032, .004]], [.0045, .003, .003], 7, "silver"), sp]); return dict(fork=fork, knife=knife, spoon=spoon)
def setting(m="porc_b", seed=0): c = cutlery(); return merge([plate(.135, m), plate(.10, m).mv(0, 0, .012), c["fork"].copy().mv(-.175, 0, 0), c["fork"].copy().sc(.88).mv(-.21, 0, 0), c["knife"].mv(.175, 0, 0), c["spoon"].mv(.215, 0, 0), napkin().mv(0, 0, .030)])
def napkin(): V = np.array([[-.05, -.045, 0], [.05, -.045, 0], [.0, .055, .0], [0, -.005, .075]], float); g = Geo(V[[0, 1, 3, 1, 2, 3, 2, 0, 3]], np.arange(9).reshape(-1, 3), V[[0, 1, 3, 1, 2, 3, 2, 0, 3], :2], "smalls"); return sw(g, "linen")
def bread(): a = np.linspace(0, 2 * np.pi, 25); x = np.linspace(-1, 1, 17); V = np.stack([np.stack([np.full(25, .15 * u), .058 * np.cos(a) * (1 - abs(u) ** 3.5) ** .5 * (1 + .04 * np.sin(u * 14)), .030 + (.030 + .024 * (np.sin(a) > 0)) * np.sin(a) * (1 - abs(u) ** 3.5) ** .5 * (1 + .05 * np.sin(u * 16) * (np.sin(a) > .3))], -1) for u in x], 0); g = Geo(V, grid_faces(17, 25), np.stack([np.repeat(a[None] * .05, 17, 0), np.repeat(x[:, None] * .15, 25, 1)], -1), "smalls", 80); e = g.V[g.F]; n = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); g = g if (n * (e.mean(1) - [0, 0, .03])).sum() > 0 else g.flip(); return sw(g, "bread", .3)
def apple(m="apple", r=.036): p = [[.0, r * .30], [r * .30, r * .06], [r * .62, 0], [r * .92, r * .5], [r, r * 1.05], [r * .86, r * 1.55], [r * .5, r * 1.82], [r * .18, r * 1.70], [0, r * 1.45]]; return merge([L(p, 18, m), T([[0, 0, r * 1.45], [r * .12, 0, r * 2.15]], .0014, 5, "oak")])
def pear(): return merge([L([[0, .004], [.02, 0], [.036, .022], [.036, .045], [.024, .070], [.015, .090], [.007, .099], [0, .098]], 18, "pear"), T([[0, 0, .097], [.006, 0, .118]], .0014, 5, "oak")])
def orange(): return ball(.037, .037, 18, "orange", .95)
def fruit_bowl(seed=0): r = RN(seed); g = [L([[0, .006], [.06, .004], [.065, 0], [.075, .004], [.10, .03], [.150, .075], [.153, .080], [.147, .079], [.095, .038], [.05, .014], [0, .012]], 32, "porc_b", .35)]; P_ = [(0, 0, .025), (.07, 0, .035), (-.035, .062, .035), (-.035, -.062, .035), (.035, .03, .085), (-.035, .02, .085), (.0, -.04, .088)]; [g.append([apple(), orange(), pear(), apple("apple"), orange(), apple("pear"), pear()][i].rot("x", r.uniform(-25, 25)).rot("z", r.uniform(0, 360)).mv(*p)) for i, p in enumerate(P_)]; return merge(g)
def cheese(): t = np.linspace(0, np.radians(52), 8); q = np.r_[[[0, 0]], .13 * np.stack([np.cos(t), np.sin(t)], -1)]; n = len(q); V = np.concatenate([np.c_[q, 0 * q[:, 0]], np.c_[q, 0 * q[:, 0] + .07]]); F = [[0, i + 1, i] for i in range(1, n - 1)] + [[n, n + i, n + i + 1] for i in range(1, n - 1)] + [f for i in range(n) for j in ((i + 1) % n,) for f in ([i, j, n + j], [i, n + j, n + i])]; g = Geo(V[np.array(F)].reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3), (V[np.array(F)].reshape(-1, 3)[:, [0, 2]] + V[np.array(F)].reshape(-1, 3)[:, [1, 1]] * .5), "smalls", 20); return merge([sw(g, "cheese"), X(.24, .17, .014, .004, "oak", .4).mv(.06, .045, -.007)]).mv(0, 0, .014)
def cake(): return merge([L([[0, .03], [.115, .03], [.115, .11], [.108, .118], [0, .118]], 36, "cake", .4), L([[0, 0], [.05, 0], [.02, .010], [.02, .022], [.15, .026], [.152, .030], [0, .030]], 32, "porc_w", .4)] + [L([[.0032, 0], [.0032, .05], [0, .052]], 8, ("pnt_r", "pnt_y", "pnt_b", "card")[i % 4]).mv(.075 * np.cos(i * np.pi / 3.5), .075 * np.sin(i * np.pi / 3.5), .118) for i in range(7)] + [ball(.009, 0, 8, "card").mv(.108 * np.cos(i * np.pi / 12), .108 * np.sin(i * np.pi / 12), .120) for i in range(24)])
def jar(h=.16, r=.045, m="porc_w", lab=None): g = [L([[0, 0], [r * .92, 0], [r, .008], [r, h * .78], [r * .8, h * .88], [r * .78, h * .93]], 22, m, .3), L([[r * .84, h * .91], [r * .86, h * .97], [r * .5, h], [r * .16, h * 1.02], [r * .2, h * 1.07], [0, h * 1.10]], 20, m, .3)]; g += [_wrap(r * 1.01, h * .22, h * .66, lab)] if lab is not None else []; return merge(g)
def _wrap(r, z0, z1, k, a=52): t = np.radians(np.linspace(-90 - a, -90 + a, 11)); V = np.stack([np.stack([r * np.cos(t), r * np.sin(t), 0 * t + z], -1) for z in (z0, z1)], 1); g = Geo(V, grid_faces(11, 2), np.stack([np.repeat(np.linspace(0, 1, 11)[:, None], 2, 1), np.repeat([[0., 1.]], 11, 0)], -1), "smalls", 80); return img(g if _out(g, (0, -1, 0)) else g.flip(), "labels", (k % 4 * .25, k // 4 * .25, k % 4 * .25 + .25, k // 4 * .25 + .25))
def bottle(k=0, h=.30, m="bottle"): m = ("lac_k", "porc_g", "leath_b", "bake_b")[k % 4]; r = .036 + .004 * (k % 3); return merge([L([[0, .006], [r * .7, .002], [r, .004], [r * 1.02, .02], [r * 1.02, h * .58], [r * .85, h * .68], [.0145, h * .78], [.0135, h * .93], [.0165, h * .935], [.0165, h * .965], [.012, h * .97]], 20, m, .5), L([[.011, h * .965], [.011, h], [0, h]], 10, "cork"), _wrap(r * 1.035, h * .16, h * .46, (1, 3, 6, 7, 11, 0, 2, 4)[k % 8])])
def pot(r=.12, h=.13, m="copper"): return merge([L([[0, 0], [r * .96, 0], [r, .008], [r, h], [r * 1.03, h + .004], [r * .98, h + .002], [r * .97, .012], [0, .008]], 32, m, .5), T(catmull([[r, 0, h * .8], [r + .04, 0, h * .86], [r + .20, 0, h * .98]], 6), [.009] * 8 + [.007] * 5, 9, "iron"), L([[r * 1.0, h + .004], [r * .9, h + .016], [r * .3, h + .032], [.012, h + .034], [.010, h + .046], [.018, h + .056], [0, h + .062]], 30, m, .5)])
def pan(r=.13): return merge([L([[0, .004], [r * .8, 0], [r, .035], [r * 1.02, .038], [r * .98, .037], [r * .78, .008], [0, .008]], 32, "iron", .4), T([[r * .96, 0, .030], [r + .10, 0, .050], [r + .22, 0, .058]], [.008, .007, .010], 9, "iron")])
def kettle(): return merge([L([[0, 0], [.085, 0], [.105, .020], [.110, .06], [.095, .11], [.055, .135], [.050, .140], [.030, .150], [.010, .154], [.012, .165], [0, .172]], 30, "copper", .5), T(catmull([[.10, 0, .05], [.15, 0, .085], [.17, 0, .135]], 6), np.linspace(.020, .010, 13), 10, "copper"), T(arc(.075, 15, 165, 16, (0, 0, .13), "y"), .006, 8, "iron")])
def rolling_pin(): return merge([L([[0, 0], [.012, .002], [.014, .05], [.010, .062], [.026, .066], [.028, .08], [.028, .30], [.026, .314], [.010, .318], [.014, .33], [.012, .378], [0, .38]], 16, "oak", .4).rot("y", 90).mv(-.19, 0, .028)])
def board(): return X(.34, .22, .022, .006, "oak", .4, "x").mv(0, 0, .011)
def knife(): return merge([X(.022, .13, .016, .006, "ebony").mv(0, -.065, .009), X(.042, .20, .002, .0008, "steel").mv(.008, .10, .009)])
def scale():
    """kitchen balance"""
    return merge([X(.26, .10, .035, .008, "pnt_r", .4).mv(0, 0, .022), L([[.03, .04], [.018, .06], [.012, .12], [.016, .14], [0, .15]], 16, "iron"), T([[-.14, 0, .135], [0, 0, .150], [.14, 0, .135]], [.004, .007, .004], 8, "brass"), L([[0, .150], [.05, .150], [.085, .166], [.087, .169], [.05, .154], [0, .154]], 26, "brass", .4).mv(-.14, 0, 0), L([[0, .148], [.06, .148], [.062, .154], [0, .154]], 24, "brass").mv(.14, 0, 0)] + [L([[0, 0], [r, 0], [r, r * 1.6], [r * .4, r * 1.9], [r * .5, r * 2.3], [0, r * 2.4]], 14, "brass").mv(.14 + x, y, .154) for r, x, y in ((.018, -.02, .0), (.014, .02, .015), (.010, .022, -.02))])
def candle_stub(h=.05, m="brass"): return merge([L([[0, 0], [.055, 0], [.060, .010], [.056, .012], [.050, .005], [.018, .005], [.016, .028], [.013, .028]], 24, m), T(arc(.014, -100, 160, 12, (.062, 0, .008)), .0032, 6, m), L([[.0115, .010], [.0115, .02 + h], [.013, .024 + h], [.007, .027 + h], [0, .024 + h]], 12, "wax"), T([[0, 0, .02 + h], [.001, 0, .036 + h]], .0012, 5, "iron")])


# ---- nursery -------------------------------------------------------------------------------------------------------------------------------------------
def blocks(seed=0): r = RN(seed); g = []; [g.append(merge([X(.045, .045, .045, .003, ("pnt_r", "pnt_y", "pnt_b", "en_g", "oak")[i % 5])]).rot("z", r.uniform(-20, 20)).mv(*p)) for i, p in enumerate(((0, 0, .0225), (.05, .006, .0225), (-.052, .0, .0225), (.022, .002, .0675), (-.026, .004, .0675), (.0, .0, .1125), (.13, -.03, .0225), (-.14, .04, .0225)))]; return merge(g)
def ball_toy(r=.09): t = np.linspace(0, 2 * np.pi, 25); a = np.linspace(-np.pi / 2, np.pi / 2, 13); g = []; [g.append(sw(Geo(np.stack([np.stack([r * np.cos(a) * np.cos(q), r * np.cos(a) * np.sin(q), r * np.sin(a) + r], -1) for q in t[i * 4:i * 4 + 5]], 0), grid_faces(5, 13), np.zeros((65, 2)) + np.stack(np.broadcast_arrays(np.linspace(0, .08, 5)[:, None], np.linspace(0, .2, 13)[None]), -1).reshape(-1, 2), "smalls", 80), ("pnt_r", "card", "pnt_b", "pnt_y", "pnt_r", "card")[i], .25)) for i in range(6)]; return merge(g)
def spinning_top(): return L([[0, 0], [.003, .004], [.010, .018], [.045, .05], [.050, .062], [.040, .074], [.010, .080], [.006, .12], [.009, .125], [0, .13]], 24, "pnt_r", .3).rot("x", 62).mv(0, 0, .045)
def drum(): r = .10; t = np.linspace(0, 2 * np.pi, 17); g = [L([[r, .012], [r, .138]], 28, "pnt_b", .4), L([[r * 1.05, 0], [r * 1.06, .006], [r * 1.06, .016], [r, .018]], 28, "pnt_y", .4), L([[r, .132], [r * 1.06, .134], [r * 1.06, .146], [r * 1.02, .150]], 28, "pnt_y", .4), disc(r * 1.03, .1485, 28, "card"), T(arc(.0, 0, 1, 2), .001, 3, "card") if False else X(.001, .001, .001, .0002, "card")]; [g.append(T([[r * 1.03 * np.cos(t[i]), r * 1.03 * np.sin(t[i]), .016 if i % 2 else .134], [r * 1.03 * np.cos(t[i + 1]), r * 1.03 * np.sin(t[i + 1]), .134 if i % 2 else .016]], .0022, 5, "linen")) for i in range(16)]; [g.append(merge([T([[-.14, y, .155], [.10, y * .4, .155]], [.005, .004], 7, "oak"), ball(.009, 0, 8, "oak").mv(.105, y * .4, .156)])) for y in (.04, -.03)]; return merge(g)
def music_box():
    """little box, open lid, a dancer without a face"""
    return merge([X(.15, .11, .06, .004, "lac_r", .3).mv(0, 0, .032), X(.156, .116, .008, .003, "gilt", .3).mv(0, 0, .006), X(.156, .116, .006, .002, "gilt", .3).mv(0, 0, .063), merge([X(.15, .11, .014, .004, "lac_r", .3).mv(0, -.055, .007), X(.12, .085, .002, .0005, "silver", .3).mv(0, -.055, -.001)]).rot("x", -104).mv(0, .055, .066), L([[.020, .066], [.018, .072], [0, .072]], 20, "gilt"), L([[.002, .072], [.003, .092], [.022, .100], [.024, .102], [.006, .112], [.0055, .124], [.007, .130], [.003, .136], [.0065, .142], [.007, .149], [.004, .155], [0, .157]], 18, "porc_w"), T(catmull([[-.006, 0, .130], [-.020, 0, .143], [-.012, 0, .162], [.0, 0, .171], [.012, 0, .162], [.020, 0, .143], [.006, 0, .130]], 5), .0014, 5, "porc_w"), T([[.076, 0, .03], [.092, 0, .03], [.092, 0, .012]], .002, 6, "brass")])


# ---- odds and ends --------------------------------------------------------------------------------------------------------------------------------------
def bucket(m="lead"): return merge([L([[0, .006], [.10, .004], [.105, 0], [.108, .008], [.135, .24], [.140, .245], [.134, .246], [.104, .012], [0, .012]], 28, m, .5), T(arc(.137, 0, 180, 16, (0, 0, .235), "y"), .003, 6, "steel")])
def broom(): r = RN(1); return merge([T([[0, 0, .24], [0, 0, 1.35]], .011, 8, "oak", size=1.), L([[.016, .20], [.024, .22], [.014, .27]], 12, "iron")] + [T([[x * .4, y * .4, .24], [x, y, r.uniform(0, .02)]], .0035, 3, "straw", False) for x, y in zip(r.uniform(-.13, .13, 90), r.normal(0, .022, 90))])
def crate(w=.5, d=.34, h=.28): g = []; [g.append(X(w, .012, h / 3 - .012, .002, "oak", .8, "x").mv(0, s * (d / 2 - .006), (i + .5) * h / 3)) for i in range(3) for s in (-1, 1)]; [g.append(X(.012, d - .024, h / 3 - .012, .002, "oak", .8, "y").mv(s * (w / 2 - .006), 0, (i + .5) * h / 3)) for i in range(3) for s in (-1, 1)]; g += [X(.03, .03, h, .003, "oak", .8).mv(sx * (w / 2 - .028), sy * (d / 2 - .028), h / 2) for sx in (-1, 1) for sy in (-1, 1)] + [X(w - .02, d - .02, .012, .002, "oak", .8, "x").mv(0, 0, .010)]; return merge(g)
def barrel(h=.78, r=.26): z = np.linspace(0, h, 9); q = r * (1 + .20 * np.sin(z / h * np.pi)); return merge([L(np.c_[q, z], 28, "oak", 1.), disc(r * .98, h - .02, 28, "oak"), L([[r, h], [r * .96, h], [r * .96, h - .02]], 28, "oak", 1.)] + [L([[np.interp(a, z, q) + .001, a], [np.interp(a, z, q) + .004, a + .004], [np.interp(a + .034, z, q) + .004, a + .030], [np.interp(a + .034, z, q) + .001, a + .034]], 28, "iron", 1.) for a in (.03, .16, h - .194, h - .064)])
def pipe_run(P_, r=.02, m="lead", clip=.9): q = np.asarray(P_, float); g = [T(np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(np.subtract(b, a)) / .4)), endpoint=False) for a, b in zip(q[:-1], q[1:])] + [q[-1:]]), r, 10, m, size=1.)]; [g.append(ball(r * 1.35, 0, 10, m).mv(*p)) for p in q[1:-1]]; return merge(g)
def mouse_trap(): return merge([X(.05, .10, .008, .001, "oak").mv(0, 0, .004), T([[-.018, -.01, .012], [-.018, .042, .012], [.018, .042, .012], [.018, -.01, .012]], .0014, 5, "steel"), T(np.stack([np.linspace(-.018, .018, 40), .0045 * np.cos(np.linspace(0, 60, 40)) - .01, .0045 * np.sin(np.linspace(0, 60, 40)) + .012], -1), .0010, 4, "steel"), X(.014, .012, .006, .002, "cheese").mv(0, -.032, .012)])
def pills(): return merge([L([[0, 0], [.017, 0], [.018, .004], [.018, .048], [.012, .056], [.012, .062]], 18, "bake_b"), L([[.014, .060], [.014, .074], [0, .075]], 18, "card"), _wrap(.0184, .010, .044, 8)] + [L([[0, 0], [.0045, .0005], [.0045, .0030], [0, .0035]], 10, "card").mv(.035 + .012 * i, -.01 * (i % 2), 0) for i in range(3)])


SHEET = dict(stack=lambda: stack(4, 1, 0), open_book=open_book, newspaper=newspaper, letters=letters, playing=playing, phone=phone, perfume=lambda: merge([perfume(i).mv(.09 * i - .13, .03 * (i % 2), 0) for i in range(4)]), photo=lambda: merge([photo(i=0).mv(-.09, 0, 0), photo(.16, .13, 1, "gilt").rot("z", 12).mv(.10, .03, 0)]), brushes=brushes, jewel_box=lambda: jewel_box(62), ashtray=ashtray, inkwell=inkwell, alarm=alarm_clock, watch=pocket_watch, candelabra=lambda: candelabra()[0], switch=lambda: switch(2).rot("x", 90), socket=lambda: socket().rot("x", 90), vent=lambda: vent().rot("x", 90).mv(0, 0, .1), radiator=radiator, bells=lambda: bell_board().rot("x", 90).mv(0, 0, .2), bell_pull=lambda: bell_pull().rot("x", 90).mv(0, 0, 1.), hooks=lambda: hooks().rot("x", 90).mv(0, 0, .1), barometer=lambda: barometer().rot("x", 90).mv(0, 0, .13),
             top_hat=top_hat, boots=boots, cane=cane, fire_tools=fire_tools, scuttle=coal_scuttle, log_basket=log_basket, globe=globe, bird_cage=bird_cage, gramophone=gramophone, setting=setting, cup=cup, plates=plates, bread=bread, fruit=fruit_bowl, cheese=cheese, cake=cake, jars=lambda: merge([jar(lab=12).mv(-.11, 0, 0), jar(.20, .055, "en_c", 13).mv(0, 0, 0), jar(.13, .04, "porc_b").mv(.11, 0, 0)]), bottles=lambda: merge([bottle(i, .28 + .02 * (i % 3)).mv(.095 * i - .19, .02 * (i % 2), 0) for i in range(5)]), pot=pot, pan=pan, kettle=kettle, rolling=lambda: merge([board(), rolling_pin().mv(0, 0, .022), knife().rot("z", 80).mv(.0, -.16, 0)]), scale=scale, stub=candle_stub, blocks=blocks, ball=ball_toy, top=spinning_top, drum=drum, music_box=music_box, bucket=bucket, broom=broom, crate=crate, barrel=barrel, trap=mouse_trap, pills=pills, shelf=lambda: shelf_row(.9, seed=3))
