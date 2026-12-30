"""story.py (ST): things that belong to the story or stand in more than one new room. Metres, z up, front towards -y, foot on z = 0 unless said otherwise.
heart, fuse_box, hanger, poster, sign, plaque, stanchion, rope, suitcase, trunk, bell_cart, lantern, baluster, rail_line"""
import json, os
import numpy as np
from kit import *
import kit, room as RM, props as P, props_hall as PH, smalls as SM, furnish as FU, joinery as J
kit.TILE.update(vein=1.0, vein_r=1.0, fat=1.0, hide_t=.5, hide_k=.5, hide_r=.5, hide_g=.5, meat=.16, signs=1.0, brass_p=1.0, leather_t=1.0, leather_r=1.0, porcelain=1.0, steel_b=1.0)
RM.ALB.update(meat=.06, meat_c=.05, vein=.02, vein_r=.03, fat=.30, hide_t=.10, hide_k=.02, hide_r=.03, hide_g=.03, signs=.16, signs_lit=.16, brass_p=.35, leather_t=.10, leather_r=.03, porcelain=.6, steel_b=.35, lantern_g=.05)
HERE = os.path.dirname(os.path.abspath(__file__)); SG = json.load(open(HERE + "/signs.json")); RN = np.random.default_rng; A = lambda *q: np.array(q, float)


# ---- soft shapes from distance fields ------------------------------------------------------------------------------------------------------------------------
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ball(G, c, r, sc=(1, 1, 1)): q = (G - np.array(c)) / np.array(sc); return (np.linalg.norm(q, axis=-1) - r) * min(sc)
def cone(G, a, b, ra, rb):
    """round cone between two points"""
    a, b = np.array(a, float), np.array(b, float); ab = b - a; t = np.clip(((G - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(G - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
def pipe(G, path, r):
    p = np.asarray(path, float); r = np.broadcast_to(r, (len(p),)); d = np.full(G.shape[:-1], 9.)
    for i in range(len(p) - 1): d = np.minimum(d, cone(G, p[i], p[i + 1], r[i], r[i + 1]))
    return d
def surf(f, lo, hi, h, mat, n=None, crease=80):
    """skin of a distance field: f(G) with G (...,3); uv from three sides"""
    from skimage.measure import marching_cubes
    ax = [np.arange(lo[i], hi[i] + h, h) for i in range(3)]; G = np.stack(np.meshgrid(*ax, indexing="ij"), -1); V, F, _, _ = marching_cubes(f(G).astype(np.float32), 0.0, spacing=(h, h, h)); V = V + np.array(lo); e = V[F]; c = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); g0 = f(e.mean(1) + c / (np.linalg.norm(c, axis=1)[:, None] + 1e-12) * h * .5); F = F if np.median(g0) > 0 else F[:, ::-1]
    e = V[F]; c = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); d = np.abs(c).argmax(1); out = []
    for a, (i, j) in enumerate(((1, 2), (0, 2), (0, 1))):
        k = np.where(d == a)[0]
        if len(k): u, inv = np.unique(F[k].ravel(), return_inverse=True); out.append(Geo(V[u], inv.reshape(-1, 3), V[u][:, [i, j]] / TILE.get(mat, 1.) + a * .37, mat, crease))
    g = merge(out); return less(g, n) if n and len(g.F) > n else g


def heart(n=6500, mat="meat"):
    """a heart the size of a fist, 16 cm with its pipes, about the origin; cut pipes above, vessels and fat lie on the muscle"""
    r = RN(4); wob = [(r.normal(size=3) * 46, r.uniform(0, 6)) for _ in range(5)]
    arch = catmull([[.004, .002, .036], [.000, .002, .070], [.010, .005, .094], [.030, .012, .100], [.046, .020, .084], [.050, .024, .060]], 5); pul = catmull([[.006, -.020, .034], [.014, -.022, .058], [.030, -.016, .072], [.052, -.008, .074]], 5); svc = [[-.032, .004, .040], [-.031, .004, .098]]
    def body(G):
        d = cone(G, (.006, .002, .008), (.020, -.010, -.050), .048, .0255); d = smin(d, cone(G, (-.022, -.012, .010), (.002, -.016, -.040), .037, .022), .022); d = smin(d, ball(G, (.030, .008, .036), .025, (1.1, 1, .85)), .014); d = smin(d, ball(G, (-.034, -.002, .032), .027, (.95, 1, 1.1)), .014)
        return d - .0013 * sum(np.sin(G @ k + p) for k, p in wob) / 5
    def f(G):
        d = body(G); d = smin(d, pipe(G, arch, .0128), .008); d = smin(d, pipe(G, pul, np.linspace(.0128, .0098, len(pul))), .008); d = smin(d, pipe(G, svc, .0100), .008)
        for x, y, h in ((.008, .005, .122), (.020, .009, .126), (.032, .013, .120)): d = smin(d, pipe(G, [[x, y, .096], [x + .002, y, h]], .0052), .004)
        d = np.maximum(d, G[..., 2] - .114); d = np.maximum(d, -pipe(G, [[svc[0][0], svc[0][1], .080], [svc[1][0], svc[1][1], .13]], .0072))
        for x, y in ((.010, .005), (.022, .009), (.034, .013)): d = np.maximum(d, -pipe(G, [[x, y, .106], [x, y, .13]], .0032))
        return np.maximum(d, -pipe(G, [[.046, -.010, .0738], [.07, -.003, .0745]], .0070))
    g = [surf(f, (-.072, -.062, -.088), (.076, .056, .122), .0021, mat, n)]
    def on(p, off=0.):                                                                          # pull a point onto the muscle
        p = np.asarray(p, float).copy()
        for _ in range(14):
            q = p[None] + np.r_[np.zeros((1, 3)), np.eye(3) * 1e-3, -np.eye(3) * 1e-3]; v = f(q); n_ = np.array([v[1] - v[4], v[2] - v[5], v[3] - v[6]]); n_ /= np.linalg.norm(n_) + 1e-9; p -= n_ * (v[0] - off) * .8
        return p
    def vessel(q, r0, r1, seed, m="vein"):
        t = catmull(q, 7); k = RN(seed); t = np.array([on(p + k.normal(0, .0007, 3)) for p in t]); return tube(t, np.linspace(r0, r1, len(t)), 6, m, caps=False)
    main = [[.012, -.050, .030], [.013, -.052, .010], [.015, -.050, -.012], [.018, -.046, -.034], [.024, -.036, -.056]]
    for k, (q, a, b) in enumerate(((main, .0027, .0012), ([main[1], [.028, -.050, .000], [.044, -.036, -.014], [.050, -.018, -.026]], .0019, .0007), ([main[2], [.030, -.044, -.024], [.040, -.030, -.040]], .0016, .0006), ([main[3], [.032, -.034, -.044], [.036, -.022, -.054]], .0013, .0005), ([main[2], [.002, -.050, -.018], [-.010, -.044, -.024], [-.016, -.036, -.032]], .0015, .0005), ([[-.012, -.044, .030], [-.034, -.036, .016], [-.046, -.022, .000], [-.044, -.010, -.016]], .0024, .0010), ([[-.040, -.030, .008], [-.028, -.044, -.004], [-.014, -.048, -.012]], .0015, .0005), ([[-.046, -.022, .000], [-.034, -.036, -.014], [-.020, -.040, -.030]], .0014, .0005), ([main[1], [-.004, -.054, .008], [-.018, -.050, .006]], .0013, .0005), ([[.048, -.030, .022], [.056, -.014, .004], [.054, -.002, -.018]], .0017, .0006))): g.append(vessel(q, a, b, k, "vein" if k % 3 else "vein_r"))
    r = RN(9)
    for i in range(46):                                                                         # fat along the grooves and round the pipes
        if i < 26: t = r.uniform(0, 3.6); a = np.array(main)[int(t)] + (np.array(main)[int(t) + 1] - np.array(main)[int(t)]) * (t % 1) + r.normal(0, .0042, 3)
        else: t = r.uniform(0, 1); a = np.array([-.046 + .098 * t, -.046 + .012 * abs(t - .5), .024 + .010 * np.sin(t * 5)]) + r.normal(0, .0040, 3)
        c = on(a); s_ = r.uniform(.0028, .0056); q = lathe(np.stack([np.cos(np.linspace(-1.57, 1.57, 6)), np.sin(np.linspace(-1.57, 1.57, 6))], -1), 9, "fat").sc(s_ * r.uniform(.8, 1.5), s_ * .38, s_ * r.uniform(.8, 1.7)); g.append(q.rot("z", np.degrees(np.arctan2(c[1], c[0])) + 90).mv(*c))
    return merge(g)


def branches(p0, a0, L_, r0, seed, n=3, mat="meat", z=.004):
    """a vein that creeps over a flat plate (x, z plane, out of it towards -y) and splits"""
    r = RN(seed); g = []; todo = [(np.array(p0, float), a0, L_, r0)]
    while todo:
        p, a, l, q = todo.pop(); pts = [p.copy()]; m = max(4, int(l / .022)); k = r.uniform(0, 6)
        for i in range(m): a += r.normal(0, .20) + .16 * np.sin(i * .9 + k); p = p + np.array([np.cos(a), np.sin(a)]) * l / m; pts.append(p.copy())
        t = catmull([[x, -z - q * .5 - .003 * abs(np.sin(i * 1.7 + k)), y] for i, (x, y) in enumerate(pts)], 2); g.append(tube(t, np.linspace(q, q * .55, len(t)) * (1 + .12 * np.sin(np.arange(len(t)) * 1.3 + k)), 6, mat, caps=False))
        if q > r0 * .30: todo += [(np.array(p), a + s * r.uniform(.35, .85), l * r.uniform(.55, .85), q * r.uniform(.50, .66)) for s in ((-1, 1) if r.random() < .75 else (r.choice([-1, 1]),))]
    return merge(g)


def fuse_box(w=.58, h=.84, d=.17, seed=0):
    """iron cabinet on a wall (wall frame: X centre, Y up from the lower edge, Z out). -> dict(box, door (hinge at X=-w/2, Z=d), guts, veins, heart (centre at (0, h*.50, .085)))"""
    b = lambda x0, x1, y0, y1, z0, z1, m, e=.003: rbox(x1 - x0, y1 - y0, z1 - z0, e, m, "y").mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); t = .012; W2 = w / 2; up = lambda g: g.rot("x", -90)
    bx = [b(-W2, W2, 0, h, 0, .006, "iron_i"), b(-W2, -W2 + t, 0, h, 0, d, "iron_i"), b(W2 - t, W2, 0, h, 0, d, "iron_i"), b(-W2, W2, 0, t, 0, d, "iron_i"), b(-W2, W2, h - t, h, 0, d, "iron_i")] + [lathe([[0, 0], [.010, 0], [.010, .004], [.006, .008], [0, .009]], 8, "steel_b").mv(x, y, .006) for x in (-W2 + .04, W2 - .04) for y in (.04, h - .04)]
    gu = [b(-W2 + .035, W2 - .035, .05, h - .05, .006, .022, "marble_black", .003)]; por = lambda x, y, l=.075: merge([lathe([[0, 0], [.016, 0], [.017, .006], [.013, .012], [.013, l - .012], [.017, l - .006], [.016, l], [0, l]], 14, "porcelain").rot("x", -90).rot("x", 0).mv(x, y, .044), b(x - .010, x + .010, y - .012, y + .004, .022, .050, "brass"), b(x - .010, x + .010, y + l - .004, y + l + .012, .022, .050, "brass")])
    for k in range(6): gu += [por(-W2 + .085 + k * (w - .17) / 5, h - .175), por(-W2 + .085 + k * (w - .17) / 5, .085)]
    for s in (-1, 1): gu += [b(s * .165 - .014, s * .165 + .014, .26, h - .24, .022, .028, "copper" if False else "brass"), tube(catmull([[s * .165, h * .5, .030], [s * .140, h * .5, .060], [s * .105, h * .5, .078], [s * .082, h * .5, .082]], 5), .008, 8, "brass"), lathe([[.020, 0], [.030, .012], [.034, .030], [.031, .032], [.026, .014], [0, .010]], 16, "brass").rot("y", -s * 90).mv(s * .074, h * .5, .085)]
    v = []; r = RN(seed + 3)
    for k in range(9): a = k * 2 * np.pi / 9 + r.uniform(-.2, .2); g = branches([.045 * np.cos(a), .055 * np.sin(a)], a, r.uniform(.10, .15), r.uniform(.0055, .0085), seed * 31 + k); g = g.rot("x", -90).rot("x", 0); V = g.V.copy(); g.V = np.stack([V[:, 0], V[:, 1] * 1.0, V[:, 2]], -1); v.append(g)
    vv = merge(v); V = vv.V; ok = (np.abs(V[:, 0]) < W2 - .03) & (np.abs(V[:, 1]) < h / 2 - .03); vv.keep(ok[vv.F].all(1)); vv = vv.mv(0, h * .5, .024)
    ht = heart().rot("x", -90 + 90).copy(); ht = ht.rot("x", -90); ht = ht.mv(0, h * .5 - .012, .088)
    dr = [b(0, w, 0, h, 0, .008, "iron_i"), b(.0, .03, 0, h, .008, .014, "iron_i"), b(w - .03, w, 0, h, .008, .014, "iron_i"), b(0, w, 0, .03, .008, .014, "iron_i"), b(0, w, h - .03, h, .008, .014, "iron_i"), card("fuses", .26).mv(w / 2, h * .66, .0095)] + [lathe([[0, 0], [.006, 0], [.006, .003], [0, .005]], 7, "steel_b").mv(x, y, .014) for x in (.015, w - .015) for y in np.linspace(.03, h - .03, 8)] + [tube([[-.004, y - .035, .004], [-.004, y + .035, .004]], .008, 8, "iron_i") for y in (.12, h - .12)] + [tube(catmull([[w - .05, h * .44, .014], [w - .05, h * .44, .040], [w - .05, h * .56, .040], [w - .05, h * .56, .014]], 5), .007, 8, "steel_b")]
    dr += [b(.10 + k * .030, .118 + k * .030, h * .16, h * .30, .0085, .0095, "black", .0004) for k in range(13)]
    return dict(box=merge(bx), door=merge(dr), guts=merge(gu), veins=vv, heart=ht)


# ---- paper, glass, enamel -----------------------------------------------------------------------------------------------------------------------------------
def card(n, w, h=None, mat="signs", nu=1, nv=1):
    """flat picture from the sheet of signs, centred, faces +Z (wall frame); height from the picture's own shape"""
    u0, v0, u1, v1 = SG[n]; h = h or w * (v1 - v0) / (u1 - u0); g = quad([-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0], mat, nu, nv); g.UV = np.stack([u0 + (u1 - u0) * (g.V[:, 0] / w + .5), v0 + (v1 - v0) * (g.V[:, 1] / h + .5)], -1); return g
def sign_h(n, w): u0, v0, u1, v1 = SG[n]; return w * (v1 - v0) / (u1 - u0)


def plaque(n, w=.075):
    """brass number on a door; back at Z = 0"""
    h = sign_h(n, w); return merge([rbox(w, h, .004, .0015, "brass", "x", open_="+z").mv(0, 0, .002), card(n, w - .003, h - .003).mv(0, 0, .0041)] + [lathe([[0, 0], [.0028, 0], [.002, .0014], [0, .0016]], 6, "brass_p").mv(s * (w / 2 - .007), t * (h / 2 - .007), .0042) for s in (-1, 1) for t in (-1, 1)])


def hanger(n="hang0", w=.095, swing=0.):
    """card on a door knob: origin = the knob (hole), hangs down along -Y, faces +Z"""
    u0, v0, u1, v1 = SG[n]; h = sign_h(n, w); yc = h - .045; r0 = .030; m = 28; t = np.linspace(0, 2 * np.pi, m + 1)[:-1]; c, s = np.cos(t), np.sin(t); q = np.minimum(np.where(np.abs(c) > 1e-6, w / 2 / np.maximum(np.abs(c), 1e-6), 9), np.where(np.abs(s) > 1e-6, .045 / np.maximum(np.abs(s), 1e-6), 9)); V = np.r_[np.c_[r0 * c, r0 * s], np.c_[q * c, q * s]]; F = [f for i in range(m) for f in ([i, i + m, (i + 1) % m + m], [i, (i + 1) % m + m, (i + 1) % m])]; B = np.array([[-w / 2, -.045], [w / 2, -.045], [w / 2, -yc], [-w / 2, -yc]]); V = np.r_[V, B]; o = 2 * m; F += [[o, o + 3, o + 2], [o, o + 2, o + 1]]; U = np.stack([u0 + (u1 - u0) * (V[:, 0] / w + .5), v0 + (v1 - v0) * (V[:, 1] + yc) / h], -1); g = Geo(np.c_[V, np.zeros(len(V))], F, U, "signs"); return merge([g.copy().mv(0, 0, .0006), g.flip()]).rot("z", swing)


def poster(i, h=1.02, frame="ebony", seed=0):
    """film poster in a glazed show case on a wall, centred; gilt slip, brass lock"""
    w = h * 480 / 720; e = .055; g = [card(f"poster{i}", w, h, nu=4, nv=6).mv(0, 0, .014)]; p = [[-w / 2, -h / 2, .0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0]]; pr = np.array([[0, 0], [0, .016], [.006, .020], [.012, .034], [.030, .040], [.044, .034], [.052, .020], [e, .016], [e, 0]])
    f = sweep(pr, np.concatenate([np.linspace(p[k], p[(k + 1) % 4], 5)[:-1] for k in range(4)]), frame, up=(0, 0, 1), closed=True); f2 = sweep(np.array([[-.010, .013], [-.010, .018], [-.004, .021], [.0, .018]]), p, "gilt", up=(0, 0, 1), closed=True); return merge(g + [f, f2, lathe([[0, 0], [.008, 0], [.007, .003], [0, .004]], 10, "brass_p").mv(w / 2 + .028, 0, .040)])


def lit_sign(n="cinema", w=1.05, d=.10, mat="signs_lit"):
    """glass sign with light behind it in a brass box, centred on the wall frame"""
    h = sign_h(n, w); b = lambda x, y, z, m, e=.004: rbox(x, y, z, e, m, "x"); return merge([card(n, w, h, mat, 6, 2).mv(0, 0, d), b(w + .05, .022, d + .014, "brass").mv(0, h / 2 + .010, d / 2), b(w + .05, .022, d + .014, "brass").mv(0, -h / 2 - .010, d / 2), b(.022, h, d + .014, "brass").mv(-w / 2 - .012, 0, d / 2), b(.022, h, d + .014, "brass").mv(w / 2 + .012, 0, d / 2)])


# ---- things in corridors ------------------------------------------------------------------------------------------------------------------------------------
def stanchion(h=.96): return merge([lathe([[0, 0], [.150, 0], [.152, .010], [.140, .020], [.060, .034], [.030, .050], [.020, .080]], 28, "brass"), lathe([[.020, .08], [.017, .12], [.017, h - .16], [.024, h - .15], [.028, h - .13], [.024, h - .11], [.018, h - .10], [.018, h - .07], [.030, h - .06], [.038, h - .035], [.030, h - .010], [0, h]], 18, "brass")])
def rope(a, b, sag=.20, r=.017, mat="velvet_r"):
    """velvet rope between two hooks, brass ends"""
    a, b = A(*a), A(*b); t = np.linspace(0, 1, 17); p = a + (b - a) * t[:, None] - np.array([0, 0, 1.]) * (4 * sag * t * (1 - t))[:, None]; e = lambda o, d: lathe([[0, 0], [.012, .002], [.022, .010], [.024, .050], [.019, .056], [0, .058]], 12, "brass"); g = [tube(p[1:-1], r, 9, mat, caps=False)]
    for o, q in ((p[0], p[2]), (p[-1], p[-3])): d = (q - o) / np.linalg.norm(q - o); c = e(o, d); z = d; x = np.cross([0, 1, .3], z); x /= np.linalg.norm(x); y = np.cross(z, x); c.V = (c.V @ np.stack([x, y, z])) + o; g.append(c)
    return merge(g)


def suitcase(w=.62, h=.42, d=.19, k=0):
    """old leather case standing on its long side: handle up, straps, brass corners and locks"""
    m = ("hide_t", "hide_k", "hide_g", "hide_r")[k % 4]; o_ = "hide_k" if m != "hide_k" else "hide_t"; X = SM.X; B = lambda x, y, z, e, m_: rbox(x, y, z, e, m_, "x"); g = [B(w, d * .60, h, .018, m).mv(0, -d * .20, h / 2), B(w, d * .39, h, .018, m).mv(0, d * .305, h / 2)]
    for s in (-1, 1):
        g += [B(.038, d + .008, h + .008, .010, o_).mv(s * w * .30, 0, h / 2), X(.052, .010, .040, .003, "brass", .2).mv(s * w * .30, -d / 2 - .008, h * .72)]
        g += [X(.050, .030, .050, .012, "brass_d", .2).mv(s * (w / 2 - .020), t * (d / 2 - .010), z) for t in (-1, 1) for z in (.022, h - .022)]
    g += [tube(catmull([[-.075, 0, h], [-.070, 0, h + .030], [-.03, 0, h + .044], [.03, 0, h + .044], [.070, 0, h + .030], [.075, 0, h]], 4), .009, 8, "hide_k"), X(.030, .012, .030, .003, "brass", .2).mv(-.0, -d * .06, h - .004)]
    if k % 2: g.append(SM.card(.09, .06, "photos", (0, .5, .5, 1)).rot("x", 90).rot("y", 8).mv(w * .06, -d / 2 - .0025, h * .42))
    return merge(g)


def trunk(w=.92, d=.52, h=.56):
    """steamer trunk: slats, iron corners, domed lid"""
    X = SM.X; g = [rbox(w, d, h * .70, .010, "hide_k", "x").mv(0, 0, h * .35)]; t = np.linspace(0, np.pi, 9); q = np.stack([-d / 2 * np.cos(t), h * .70 + h * .30 * np.sin(t) ** .8], -1); V = np.stack([np.stack([np.full(9, x), q[:, 0], q[:, 1]], -1) for x in np.linspace(-w / 2, w / 2, 7)]); lid = Geo(V, grid_faces(7, 9), np.stack([V[..., 0], np.repeat(t[None] * d / 2, 7, 0)], -1) / .5, "hide_k", 40); g += [lid] + [Geo(np.c_[np.full(9, s * w / 2), q], [[0, i, i + 1] if s > 0 else [0, i + 1, i] for i in range(1, 8)], q / .5, "hide_k") for s in (-1, 1)]
    for x in np.linspace(-w / 2 + .03, w / 2 - .03, 5): g += [X(.045, .012, h * .68, .003, "oak", .5).mv(x, s * (d / 2 + .004), h * .35) for s in (-1, 1)]; g.append(SM.T([[x, a, b + .004] for a, b in q], .016, 6, "oak"))
    g += [X(w + .02, .016, .035, .004, "iron", .4, "x").mv(0, s * (d / 2 + .010), z) for s in (-1, 1) for z in (.02, h * .69)] + [X(.10, .020, .10, .004, "brass", .3).mv(0, -d / 2 - .014, h * .66)] + [tube(catmull([[s * (w / 2 + .004), -.07, h * .42], [s * (w / 2 + .035), -.05, h * .40], [s * (w / 2 + .035), .05, h * .40], [s * (w / 2 + .004), .07, h * .42]], 5), .010, 8, "hide_t") for s in (-1, 1)]; return merge(g)


def bell_cart(L_=1.05, W=.60, H=1.86):
    """hotel luggage cart: brass hoops, red carpet deck, a rail for coats"""
    g = [rbox(L_, W, .05, .015, "velvet_r", "x").mv(0, 0, .235), rbox(L_ + .03, W + .03, .045, .010, "brass", "x").mv(0, 0, .195)]
    for x in (-L_ / 2 + .05, L_ / 2 - .05): g.append(tube(catmull([[x, -W / 2 + .03, .20], [x, -W / 2 + .03, H * .55], [x * .97, -W / 2 + .05, H * .80], [x * .80, -W * .22, H * .96], [x * .72, 0, H], [x * .80, W * .22, H * .96], [x * .97, W / 2 - .05, H * .80], [x, W / 2 - .03, H * .55], [x, W / 2 - .03, .20]], 6), .016, 9, "brass"))
    g += [tube([[-L_ * .34, 0, H], [L_ * .34, 0, H]], .016, 9, "brass"), lathe([[0, 0], [.020, .004], [.030, .022], [.020, .042], [0, .048]], 14, "brass").mv(-L_ * .34, 0, H + .012), lathe([[0, 0], [.020, .004], [.030, .022], [.020, .042], [0, .048]], 14, "brass").mv(L_ * .34, 0, H + .012)]
    for x in (-L_ / 2 + .10, L_ / 2 - .10):
        for y in (-W / 2 + .07, W / 2 - .07): g += [lathe([[.020, 0], [.078, .002], [.084, .010], [.084, .026], [.078, .034], [.020, .036]], 20, "rubber").rot("x", 90).mv(x, y + .018, .084), rbox(.03, .06, .09, .004, "iron").mv(x, y, .135)]
    return merge(g)


def lantern(h=.86, r=.21, chain=1.4, n=6, mat="brass"):
    """hanging lantern with six panes; origin on the ceiling. -> (metal, glass, bulbs), light at (0, 0, -chain - h*.5)"""
    z1 = -chain; z0 = z1 - h; a = np.arange(n) * 2 * np.pi / n; p = lambda q, z: np.c_[q * np.cos(a), q * np.sin(a), np.full(n, z)]; a_, b_, c_ = p(r, z1 - .20), p(r * .62, z0 + .08), p(r * .34, z1 - .05); g = [lathe([[.075, 0], [.075, -.014], [.050, -.032], [.018, -.045], [0, -.048]], 16, mat).flip()]; gl = []; t = np.linspace(0, 2 * np.pi, 9)
    for i in range(int((chain - .04) / .05)): o = -.05 - i * .05; v = np.stack([.012 * np.cos(t), 0 * t, .031 * np.sin(t)], -1); g.append(tube((v if i % 2 else v[:, [1, 0, 2]]) + [0, 0, o], .0034, 4, mat, caps=False))
    for i in range(n): j = (i + 1) % n; g += [tube([a_[i], b_[i]], .0085, 6, mat), tube([a_[i], c_[i]], .0075, 6, mat), tube([a_[i], a_[j]], .0095, 6, mat), tube([b_[i], b_[j]], .0085, 6, mat), tube([c_[i], c_[j]], .0075, 6, mat), lathe([[0, 0], [.012, .006], [.014, .022], [.005, .040], [0, .058]], 8, mat).mv(*(a_[i] + [0, 0, .004]))]; gl += [Geo([a_[i], b_[i], b_[j], a_[j]], [[0, 1, 2], [0, 2, 3]], [[0, 1], [0, 0], [1, 0], [1, 1]], "glass"), Geo([a_[i], a_[j], c_[j], c_[i]], [[0, 1, 2], [0, 2, 3]], [[0, 0], [1, 0], [1, 1], [0, 1]], "glass")]
    g += [lathe([[r * .34, z1 - .05], [r * .20, z1 - .02], [.022, z1], [.014, z1 + .03], [0, z1 + .035]], 12, mat), lathe([[0, z0], [.012, z0 + .01], [.022, z0 + .035], [.012, z0 + .06], [r * .62, z0 + .08], [0, z0 + .085]], 12, mat)]; bu = []
    for k in range(3): t_ = k * 2.094 + .3; x, y = .062 * np.cos(t_), .062 * np.sin(t_); g += [tube(catmull([[0, 0, z0 + .10], [x * .6, y * .6, z0 + .12], [x, y, z0 + .19]], 4), .006, 6, mat), lathe([[0, 0], [.020, .003], [.022, .010], [.012, .014], [.012, .10], [0, .10]], 10, "porcelain").mv(x, y, z0 + .19)]; bu.append(lathe([[.008, 0], [.017, .020], [.014, .042], [.004, .070], [0, .074]], 10, "bulb1").mv(x, y, z0 + .29))
    return merge(g), merge(gl), merge(bu)


def baluster(h=.88, mat="paint_l", n=8): return lathe([[.017, 0], [.017, .10], [.0095, .112], [.022, .235], [.0195, .30], [.009, .52], [.0145, .545], [.0095, .572], [.0125, h - .16], [.017, h - .13], [.017, h]], n, mat)
HAND = np.array([[-.024, 0], [-.032, .010], [-.034, .024], [-.026, .042], [-.010, .052], [.010, .052], [.026, .042], [.034, .024], [.032, .010], [.024, 0]])[::-1]


def rail_line(path, h=.98, step=.14, mat="paint_l", rail="ebony", foot=True, first=.5):
    """turned balusters under a hand rail along a line in space (stairs or level). foot: a low plinth on level runs"""
    p = np.asarray(path, float); g, w = [], []; up = np.array([0, 0, 1.])
    for a, b in zip(p, p[1:]):
        L_ = np.linalg.norm((b - a)[:2]); n = max(1, int(round(L_ / step))); lv = abs(b[2] - a[2]) < .01; bl = baluster(h - .052 - (.04 if foot and lv else 0), mat)
        for i in range(n): q = a + (b - a) * (i + first) / n; g.append(bl.copy().mv(q[0], q[1], q[2] + (.04 if foot and lv else 0)))
        if foot and lv: d = (b - a) / L_; e = np.cross(d, up); m = max(2, int(L_ / .5) + 1); g.append(sweep(np.array([[-.045, 0], [-.045, .034], [-.036, .042], [.036, .042], [.045, .034], [.045, 0]])[::-1], [a + (b - a) * t for t in np.linspace(0, 1, m)], mat, up=(0, 0, 1), caps=True))
        w.append(sweep(HAND, [a + (b - a) * t + up * (h - .052) for t in np.linspace(0, 1, 2 + int(L_ / .4))], rail, up=(0, 0, 1), caps=True))
    return merge(g), merge(w)


# ---- the cinema ---------------------------------------------------------------------------------------------------------------------------------------------
kit.TILE.update(film=1.0, film_pack=1.0, enamel_b=1.0, opal=1.0, amber=1.0, chrome=1.0, lens=1.0, steel_b=1.0)
RM.ALB.update(film=.10, film_pack=.02, enamel_b=.03, opal=.8, amber=.2, chrome=.4, bulb3w=.6)
def b0(x0, x1, y0, y1, z0, z1, m, e=.003, g="x", o=""): return rbox(x1 - x0, y1 - y0, z1 - z0, e, m, g, open_=o).mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
def ribbon(path, row=0, w=.035, u0=0., mat="film", flat=(0, 1, 0)):
    """a strip of film along a path (frames run along u, 16 to one width of the sheet; one frame is 19 mm); flat = direction across the strip"""
    p = np.asarray(path, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.broadcast_to(np.array(flat, float), p.shape); V = np.stack([p - q * w / 2, p + q * w / 2], 1); n = len(p); U = np.stack([np.stack([u0 + s / (16 * .019 * 1.75)] * 2, 1), np.broadcast_to([1 - (row + .97) / 4, 1 - (row + .03) / 4], (n, 2))], -1); return Geo(V, grid_faces(n, 2), U, mat, 60)


def reel(r=.19, full=.85, w=.042, seed=0, mat="steel_b"):
    """film reel round the x axis, centre at the origin: two pressed flanges with openings, the wound film between them"""
    n = 5; g = []; a = np.linspace(0, 2 * np.pi, 41); hub = r * .26
    for s in (-1, 1):
        x = s * w / 2
        for ra, rb in ((r * .86, r), (r * .20, r * .36)): V = np.stack([np.stack([np.full(41, x), q * np.cos(a), q * np.sin(a)], -1) for q in (ra, rb)]); f = grid_faces(2, 41); g.append(Geo(V, f if s < 0 else f[:, ::-1], V.reshape(-1, 3)[:, 1:], mat, 40))
        for k in range(n): t = k * 2 * np.pi / n + seed; e, o = np.array([0, np.cos(t), np.sin(t)]), np.array([0, -np.sin(t), np.cos(t)]); V = np.array([[x, 0, 0] + e * r * .34 - o * r * .10, [x, 0, 0] + e * r * .34 + o * r * .10, [x, 0, 0] + e * r * .88 + o * r * .15, [x, 0, 0] + e * r * .88 - o * r * .15]); f = [[0, 1, 2], [0, 2, 3]]; g.append(Geo(V, f if s > 0 else [q[::-1] for q in f], V[:, 1:], mat))
        g.append(tube(np.stack([np.full(41, x), r * np.cos(a), r * np.sin(a)], -1)[:-1], .0032, 5, mat, closed=True))
    R_ = hub + (r * .90 - hub) * full; g += [lathe([[hub, -w / 2 + .003], [R_, -w / 2 + .003], [R_, w / 2 - .003], [hub, w / 2 - .003]], 40, "film_pack").rot("y", 90), lathe([[0, -w / 2 - .006], [.016, -w / 2 - .006], [hub, -w / 2 + .001], [hub, w / 2 - .001], [.016, w / 2 + .006], [0, w / 2 + .006]], 20, mat).rot("y", 90)]
    return merge(g)


def can(r=.15, h=.038, m="steel_b", lid=True): return lathe([[r, 0], [r, h * .45], [r + .003, h * .47], [r + .003, h - .002], [r, h], [r * .80, h - .001], [r * .78, h - .004], [0, h - .004]] if lid else [[0, .003], [r - .004, .003], [r - .004, h], [r, h], [r, .0]], 22, m)
def cans(n=5, seed=0):
    r = RN(seed); g = []; z = 0
    for i in range(n): q = r.choice([.13, .15, .19], p=[.3, .5, .2]) if i else .19; h = r.uniform(.034, .042); c = can(q, h, ("steel_b", "iron", "steel_b", "brass")[int(r.integers(4))]).rot("z", r.uniform(0, 360)).mv(r.normal(0, .010), r.normal(0, .010), z); g += [c]; z += h; g.append(SM.card(.075, .035, "labels", None).mv(0, 0, z - .0035).rot("z", r.uniform(-60, 60))) if i == n - 1 else None
    return merge([q for q in g if q is not None])


def scissors(open_=16.):
    """long cutting scissors lying flat, tips to +y. two halves"""
    g = []
    for s in (-1, 1): bl = Geo([[0, 0, .002], [.011, .004, .002], [.0035, .150, .002], [0, .152, .002], [0, 0, .0038], [.011, .004, .0034], [.0035, .150, .0028], [0, .152, .0028]], [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [1, 2, 6], [1, 6, 5], [0, 4, 7], [0, 7, 3]], np.zeros((8, 2)), "chrome", 20); a = np.linspace(0, 2 * np.pi, 17)[:-1]; ring = tube(np.stack([.026 + .020 * np.cos(a), -.098 + .031 * np.sin(a), np.full(16, .004)], -1), .0046, 6, "enamel_b", closed=True); sh = tube(catmull([[.004, .004, .003], [.004, -.030, .0035], [.014, -.066, .004]], 4), .0050, 6, "chrome"); h = merge([bl, ring, sh]); h = h if s > 0 else h.sc(-1, 1, 1).mv(0, 0, .0022); g.append(h.rot("z", s * -open_ / 2))
    return merge(g + [lathe([[0, 0], [.0055, 0], [.005, .003], [0, .004]], 10, "brass").mv(0, 0, .005)])


def splicer():
    """small cast bed with two clamps: here the film is cut and glued"""
    g = [b0(-.11, .11, -.045, .045, 0, .016, "iron_i", .004), b0(-.10, .10, -.020, .020, .016, .022, "chrome", .002)]
    for x, a in ((-.062, 0), (.062, -52)): c = merge([b0(-.036, .036, -.022, .060, .0, .007, "chrome", .002), lathe([[0, 0], [.007, 0], [.008, .010], [.005, .018], [0, .020]], 10, "enamel_b").mv(0, .050, .007)]); g += [c.mv(0, .040, 0).rot("x", -a).mv(0, -.040, .024).mv(x, 0, 0), tube([[x - .030, -.044, .022], [x + .030, -.044, .022]], .005, 8, "steel_b")]
    g += [b0(-.004, .004, -.05, .05, .022, .040, "chrome", .001), lathe([[0, 0], [.016, 0], [.016, .030], [.010, .036], [.010, .046], [0, .046]], 12, "glass_b" if False else "enamel_b").mv(.150, .010, 0)]; return merge(g)


def rewinder(r=.17, full=.6, seed=0, crank=True):
    """bench rewinder: cast foot, post, reel, crank. axle along x at z .26"""
    g = [lathe([[0, 0], [.050, 0], [.052, .006], [.030, .016], [.016, .034], [.013, .050], [.012, .245], [.020, .250], [.020, .275], [0, .280]], 18, "iron_i"), tube([[-.06, 0, .262], [.075, 0, .262]], .008, 8, "chrome")]
    if crank: g += [b0(-.066, -.056, -.010, .010, .180, .262, "chrome", .002), lathe([[0, 0], [.008, .002], [.010, .020], [.007, .042], [0, .044]], 10, "mahog").rot("y", -90).mv(-.064, 0, .188)]
    return merge(g), reel(r, full, seed=seed).mv(.052, 0, .262)


def light_box(w=.34, d=.24):
    return merge([b0(-w / 2, w / 2, -d / 2, d / 2, 0, .070, "iron_i", .006), b0(-w / 2 + .025, w / 2 - .025, -d / 2 + .025, d / 2 - .025, .066, .0735, "opal", .002)] + [lathe([[0, 0], [.007, 0], [.006, .010], [0, .012]], 9, "brass").rot("x", 90).mv(x, -d / 2, .035) for x in (-.05, .05)])


def trim_bin(seed=0, n=15):
    """canvas bin on wheels with a frame of pins above; strips of cut film hang from it"""
    r = RN(seed); w, d, h = .62, .42, .58; g = [tube([[x, y, .06], [x, y, 1.46]], .011, 7, "iron_i") for x in (-w / 2, w / 2) for y in (0,)] + [tube([[-w / 2, 0, 1.46], [w / 2, 0, 1.46]], .011, 7, "iron_i"), tube([[-w / 2, 0, 1.38], [w / 2, 0, 1.38]], .008, 6, "iron_i")]
    p = [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]]; t = np.linspace(0, 1, 6)
    for a, b in zip(p, p[1:] + p[:1]): a, b = np.array(a), np.array(b); q = quad([*(a * .92), .08], [*(b * .92), .08], [*b, h], [*a, h], "canvas_d", 5, 5); q.V += (np.outer(np.sin(q.V[:, 2] * 7 + a[0] * 9) * .012, np.r_[[b[1] - a[1], a[0] - b[0]] / np.linalg.norm(b - a), 0])).astype(np.float32); q.crease = 80; g += [q, q.copy().flip()]; g.append(tube([[*a, h], [*b, h]], .010, 6, "iron_i"))
    g += [lathe([[0, 0], [.026, .002], [.028, .010], [.026, .018], [0, .020]], 12, "rubber").rot("x", 90).mv(x, y + .01, .028) for x in (-w / 2 + .03, w / 2 - .03) for y in (-d / 2 + .04, d / 2 - .04)]; f = []
    for i in range(n):
        x = -w / 2 + .05 + (w - .10) * i / (n - 1); l = r.uniform(.55, 1.25); z = np.linspace(1.375, 1.375 - l, 12); k = r.uniform(0, 6); pt = np.stack([x + .012 * np.sin(z * 5 + k), .010 + .030 * (1.375 - z) / l * np.sin(z * 4 + k) + r.normal(0, .02) * (1.375 - z), z], -1); a = r.uniform(-.9, .9); q = ribbon(pt, int(r.integers(4)), u0=r.uniform(0, 1), flat=(np.cos(a), np.sin(a), 0)); f.append(q); g.append(lathe([[0, 0], [.0022, 0], [0, .020]], 5, "chrome").rot("x", 90).mv(x, .008, 1.38))
    for i in range(9): t = np.linspace(0, 1, 14); o = r.uniform(0, 6.28); pt = np.stack([.18 * np.cos(t * r.uniform(5, 9) + o) * (.6 + .4 * t), .12 * np.sin(t * r.uniform(5, 9) + o), .30 + .05 * i * .5 + .10 * np.sin(t * 7 + o)], -1); f.append(ribbon(pt, int(r.integers(4)), flat=(0, .5, .86)))
    return merge(g), merge(f)


def projector(h=1.36):
    """old 35 mm projector on a cast pedestal, throws towards +y; the beam leaves at z = h. nodes: proj, proj_lens (turns), reel_a (above), reel_b (below), proj_film, proj_lamp (amber window)"""
    g = [b0(-.085, .085, -.14, .14, h - .17, h + .19, "enamel_b", .010, "y"), b0(-.093, .093, -.148, .148, h - .185, h - .165, "brass", .003, "y"), b0(-.093, .093, -.148, .148, h + .185, h + .200, "brass", .003, "y"), b0(.085, .094, -.105, .105, h - .13, h + .15, "iron_i", .006, "y")]
    g += [lathe([[.24, 0], [.25, .012], [.235, .030], [.10, .060], [.070, .10], [.058, .20], [.052, .60], [.062, .78], [.085, .80], [.085, .83], [.055, .85], [.050, h - .30], [.075, h - .28], [.075, h - .25], [0, h - .25]], 26, "iron_i"), b0(-.07, .07, -.40, .17, h - .235, h - .185, "iron_i", .008, "y")]
    for a in (30, 150, 270): g.append(rbox(.07, .28, .040, .012, "iron_i", "y").mv(0, .22, .020).rot("z", a))
    g += [tube([[0, 0, .82], [0, .16, 1.00], [0, .15, h - .22]], .013, 8, "iron_i"), lathe([[0, 0], [.060, 0], [.062, .008], [.056, .012], [0, .012]], 22, "brass").rot("y", 90).mv(.062, 0, .70), tube([[.080, 0, .70], [.082, .045, .70]], .005, 6, "brass")]
    y0, y1 = -.60, -.17; g += [b0(-.135, .135, y0, y1, h - .185, h + .22, "iron_i", .014, "y"), b0(-.150, .150, y0 - .01, y1 + .01, h + .22, h + .242, "iron_i", .006, "y")] + [b0(.134, .140, y0 + .05, y1 - .05, h - .13 + k * .036, h - .113 + k * .036, "enamel_b", .002, "y") for k in range(4)] + [b0(-.140, -.134, y0 + .05, y1 - .05, h - .13 + k * .036, h - .113 + k * .036, "enamel_b", .002, "y") for k in range(4)]
    g += [lathe([[.050, 0], [.050, .20], [.074, .205], [.074, .26], [.050, .30], [.060, .31], [.060, .34], [0, .38]], 18, "iron_i").mv(0, (y0 + y1) / 2, h + .24), tube([[0, y1, h], [0, -.13, h]], .046, 16, "brass"), b0(.138, .150, y0 + .10, y0 + .22, h + .05, h + .15, "brass", .003, "y"), b0(-.150, -.138, y0 + .10, y0 + .22, h + .05, h + .15, "brass", .003, "y"), rbox(.12, .004, .032, .001, "brass").mv(0, -.606, h + .10)]; am = [b0(.149, .152, y0 + .112, y0 + .208, h + .062, h + .138, "amber", .001, "y"), b0(-.152, -.149, y0 + .112, y0 + .208, h + .062, h + .138, "amber", .001, "y")]
    za, zb = h + .52, h - .42; g += [tube(catmull([[.0, -.06, h + .19], [0, -.09, h + .30], [0, -.05, h + .44], [0, .0, za]], 5), .016, 8, "iron_i"), tube([[-.05, 0, za], [.06, 0, za]], .009, 8, "chrome"), tube(catmull([[.0, .10, h - .18], [.0, .16, h - .26], [.0, .18, h - .36], [0, .17, zb]], 5), .015, 8, "iron_i"), tube([[-.05, .17, zb], [.06, .17, zb]], .009, 8, "chrome")]
    for z, r in ((h + .12, .024), (h - .10, .024), (h + .02, .016)): g += [lathe([[0, -.012], [r * .7, -.012], [r, -.008], [r, .008], [r * .7, .012], [0, .012]], 16, "chrome").rot("y", 90).mv(.112, .055, z)]
    g += [lathe([[0, 0], [.030, .002], [.034, .010], [.030, .018], [0, .022]], 18, "enamel_b").rot("y", 90).mv(.094, -.07, h + .10), lathe([[0, 0], [.020, .002], [.022, .010], [0, .014]], 14, "brass").rot("y", 90).mv(.094, -.07, h), b0(-.112, -.094, -.010, .010, h - .06, h + .06, "chrome", .003, "y"), lathe([[0, 0], [.010, .002], [.013, .024], [.008, .052], [0, .054]], 10, "mahog").rot("y", -90).mv(-.108, 0, h - .05), rbox(.085, .003, .040, .001, "brass").mv(0, .149, h + .15)]
    le = merge([lathe([[.030, -.04], [.036, 0], [.036, .05], [.044, .055], [.044, .085], [.040, .09], [.040, .19], [.047, .195], [.047, .225], [.040, .23], [.036, .225], [.034, .10], [0, .10]], 28, "brass"), lathe([[.034, .055], [.047, .057], [.047, .067], [.034, .069]], 28, "enamel_b")]).rot("x", -90); gl = lathe([[.034, .205], [.024, .216], [.012, .221], [0, .222]], 20, "lens").rot("x", -90)
    x = .034; fi = ribbon(catmull([[x, .05 + .10, za - .10], [x, .085, h + .30], [x, .078, h + .15], [x, .045, h + .13], [x, .11, h + .06], [x, .112, h], [x, .11, h - .06], [x, .04, h - .09], [x, .078, h - .125], [x, .09, h - .22], [x, .06, zb + .12]], 6), 0, flat=(1, 0, 0)).mv(.078, 0, 0)
    q = lambda k, y, z, r, f, s: reel(r, f, seed=s).mv(.112, y, z); return dict(proj=merge(g), proj_lens=le.mv(0, .14, h), proj_glass=gl.mv(0, .14, h), proj_lamp=merge(am), reel_a=q(0, .0, za, .20, .55, .3), reel_b=q(1, .17, zb, .19, .35, .9), proj_film=merge([fi, fi.copy().flip()]))
PROJ = dict(proj_lens=(0, .14, 1.36), proj_glass=(0, .14, 1.36), reel_a=(.112, 0, 1.88), reel_b=(.112, .17, .94))


# ---- the first bicycle, the key of the front door ------------------------------------------------------------------------------------------------------
CYC = dict(cyc_wheel_f=[0, .37, .203], cyc_wheel_r=[0, -.36, .203], cyc_crank=[0, -.04, .215], cyc_steer=[0, .2485, .495])


def bow(w=.16, b=.034, mat="silk_gold", seed=0):
    """a tied ribbon: two loops, two tails; knot at the origin, ribbon faces -y"""
    r = RN(seed); g = []
    def strip(p, up, m=mat):
        p = np.array(p, float); up = np.array(up, float); up = up / np.linalg.norm(up, axis=1)[:, None]; n = len(p); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; V = np.stack([p - up * b / 2, p + up * b / 2], 1); q = Geo(V, grid_faces(n, 2), np.stack([np.repeat(l[:, None], 2, 1), np.repeat([[0, b]], n, 0)], -1) / TILE.get(m, 1.), m, 70); return merge([q, q.copy().mv(0, .0006, 0).flip()])
    for s in (-1, 1):
        t = np.linspace(0, 1, 17); x = s * w * .52 * np.sin(np.pi * t) ** .8; z = .30 * w * np.sin(2 * np.pi * t) * (1 - .25 * t) + .06 * w * np.sin(np.pi * t); y = -.012 - .10 * w * np.sin(np.pi * t); up = np.stack([.25 * s * np.cos(2 * np.pi * t) * 0, np.ones(17), .35 * np.cos(np.pi * t)], -1); g.append(strip(np.stack([x, y, z], -1), up))
        t = np.linspace(0, 1, 9); x = s * w * (.10 + .30 * t + .05 * np.sin(5 * t)); z = -w * .95 * t; y = -.012 - .02 * np.sin(6 * t + s); g.append(strip(np.stack([x, y, z], -1), np.stack([np.full(9, .9), .5 * np.sin(4 * t + s), .3 * s * np.ones(9)], -1)))
    g.append(rbox(b * .62, .020, b * .85, .006, mat, "x").mv(0, -.016, .002)); return merge(g)


def wheel_(R=.203, t=.020, mat="tyre"):
    """bicycle wheel round the x axis, centre at the origin"""
    a = np.radians(np.arange(0, 361, 30)); rc = R - t; g = [lathe(np.c_[rc + t * np.cos(a), t * np.sin(a)], 44, mat).rot("y", 90)]; c = g[0].V[g[0].F].mean(1); q = np.hypot(c[:, 1], c[:, 2]); g[0].M[(np.abs(c[:, 0]) > t * .55) & (q < rc + t * .55) & (q > rc - t * .60)] = "wall_w"
    g.append(lathe([[rc - .012, -.013], [rc - .012, .013], [rc - .020, .0135], [rc - .030, .007], [rc - .032, 0], [rc - .030, -.007], [rc - .020, -.0135], [rc - .012, -.013]], 44, "chrome_c").rot("y", 90)); h = [[0, -.052], [.0045, -.050], [.0045, -.030], [.020, -.027], [.020, -.024], [.0105, -.018], [.0095, 0], [.0105, .018], [.020, .024], [.020, .027], [.0045, .030], [.0045, .050], [0, .052]]; g.append(lathe(h, 14, "chrome_c").rot("y", 90))
    for i in range(24): s = 1 if i % 2 else -1; b = i / 24 * 2 * np.pi; e = b + (.55 if i // 2 % 2 else -.55); g.append(tube([[s * .0255, .0175 * np.cos(e), .0175 * np.sin(e)], [0, (rc - .031) * np.cos(b), (rc - .031) * np.sin(b)]], .0009, 3, "chrome_c", caps=False))
    g.append(tube([[0, 0, -(rc - .030)], [0, 0, -(rc - .058)]], .0024, 5, "chrome_c")); return merge(g)


def cycle(ribbon=True):
    """child's first bicycle, 16 inch, red. Front towards +y, upright, origin on the floor between the wheels; side stand for a lean of 6 degrees to -x. returns parts; origins in CYC"""
    A3 = lambda *q: np.array(q, float); R = .203; HF, HR, BB = CYC["cyc_wheel_f"], CYC["cyc_wheel_r"], CYC["cyc_crank"]; E = "enamel_r"; f = []; yz = lambda p, x=0.: [[x, a, b] for a, b in p]; t_ = lambda p, r, m=E, s=11, c=True: tube(p, r, s, m, caps=c)
    f += [t_([[0, .238, .560], [0, .266, .432]], .0165), t_(catmull(yz([(.258, .462), (.17, .330), (.07, .245), (-.04, .215)]), 6), .0140), t_(catmull(yz([(.240, .532), (.13, .492), (.0, .455), (-.122, .438)]), 6), .0125), t_([BB, [0, -.128, .470]], .0135), t_([[-.032, -.04, .215], [.032, -.04, .215]], .020, E, 14), lathe([[.0175, 0], [.0195, .004], [.0195, .012], [.0165, .016]], 14, "chrome_c").rot("x", 12.3).mv(0, .2355, .556), lathe([[.0165, 0], [.0195, .004], [.0195, .012], [.0175, .016]], 14, "chrome_c").rot("x", 12.3).mv(0, .2690, .4215)]
    for s in (-1, 1):
        f += [t_(catmull([[s * .014, -.05, .213], [s * .036, -.13, .208], [s * .048, -.25, .205], [s * .050, HR[1], HR[2]]], 4), .0085, E, 8), t_(catmull([[s * .012, -.125, .448], [s * .038, -.17, .400], [s * .050, -.28, .285], [s * .050, HR[1], HR[2]]], 4), .0070, E, 8), rbox(.006, .034, .030, .004, "chrome_c").mv(s * .051, HR[1], HR[2]), lathe([[0, 0], [.0075, 0], [.0075, .008], [.004, .012], [0, .012]], 6, "chrome_c").rot("y", 90 * s).mv(s * .053, HR[1], HR[2])]
        for y in (-.27, -.40): f.append(tube([[s * .052, HR[1], HR[2] + .004], [s * .040, y - .02 * (y < -.3), .452]], .0032, 5, "chrome_c", caps=False))
    f += [tube(catmull([[s * .040, -.145, .455], [s * .042, -.25, .455], [s * .040, -.385, .455], [0, -.415, .455]] if s < 0 else [[0, -.415, .455], [.040, -.385, .455], [.042, -.25, .455], [.040, -.145, .455]], 4), .0042, 6, "chrome_c") for s in (-1, 1)] + [tube([[-.040, y, .455], [.040, y, .455]], .0032, 5, "chrome_c") for y in (-.17, -.23, -.29, -.35)]
    # saddle
    f += [t_([[0, -.126, .455], [0, -.147, .528]], .0110, "chrome_c", 10)]; n = 15; v = np.linspace(0, 1, n); m = 13; u = np.linspace(-1, 1, m); W = .016 + .062 * np.clip((v - .30) / .55, 0, 1) ** 1.2 - .012 * np.clip((v - .90) / .1, 0, 1) ** 2; Vv, U_ = np.meshgrid(v, u, indexing="ij"); Y_ = -.035 - .215 * Vv; Z_ = .560 + .012 * np.cos(np.pi * Vv * 1.5) * (1 - Vv) + .016 * Vv ** 2 - (.022 + .012 * (1 - Vv)) * np.abs(U_) ** 3.2; X_s = np.stack([W[:, None] * U_, Y_ - .012 * (1 - np.abs(U_) ** 2) * Vv ** 6, Z_], -1); sd = Geo(X_s, grid_faces(n, m), np.stack([X_s[..., 0], X_s[..., 1]], -1), "leather_t", 80); f += [sd, sd.copy().mv(0, 0, -.004).flip(), tube(np.concatenate([X_s[:, 0], X_s[-1, 1:-1], X_s[::-1, -1]]), .0032, 6, "leather_t", caps=False)]
    for s in (-1, 1): t = np.linspace(0, 4.5 * 2 * np.pi, 46); f.append(tube(np.stack([s * .040 + .0115 * np.cos(t), -.212 + .0115 * np.sin(t), .515 + .040 * t / t[-1]], -1), .0021, 5, "chrome_c")); f.append(tube(catmull([[s * .040, -.212, .515], [s * .022, -.165, .520], [s * .012, -.10, .535], [s * .006, -.05, .553]], 4), .0034, 6, "chrome_c"))
    # mudguards, lamp, reflector
    def guard(c, a0, a1, m=E, r=R + .013):
        a = np.radians(np.linspace(a0, a1, 23)); p = np.stack([0 * a, c[1] + r * np.cos(a), c[2] + r * np.sin(a)], -1); q = np.radians(np.linspace(-80, 80, 9)); pr = np.c_[.030 * np.sin(q) / np.sin(np.radians(80)), .016 * (np.cos(q) - 1)]; V = np.stack([np.stack([np.full(9, 0) + pr[:, 0], c[1] + (r + pr[:, 1]) * np.cos(b), c[2] + (r + pr[:, 1]) * np.sin(b)], -1) for b in a]); g = Geo(V, grid_faces(23, 9), np.stack([np.repeat(a[:, None] * r, 9, 1), np.repeat(pr[None, :, 0], 23, 0)], -1), m, 70); g = g if (np.cross(g.V[g.F][:, 1] - g.V[g.F][:, 0], g.V[g.F][:, 2] - g.V[g.F][:, 0]) * (g.V[g.F].mean(1) - c)).sum() > 0 else g.flip(); e = [tube(V[:, k], .0022, 5, m, caps=False) for k in (0, -1)]; return merge([g, g.copy().sc(1, 1, 1).mv(0, 0, 0).flip()] + e), V
    g, V = guard(HR, 18, 196); f.append(g); f.append(rbox(.060, .003, .045, .001, "wall_w").rot("x", -14).mv(0, HR[1] - (R + .012) * np.cos(np.radians(12)), HR[2] - .012)); f.append(lathe([[.013, 0], [.013, .005], [.008, .009], [0, .010]], 14, "pnt_r").rot("x", 90).mv(0, HR[1] - R - .016, HR[2] + .040)); f += [tube([[s * .052, HR[1], HR[2]], [s * .029, HR[1] + (R + .010) * np.cos(np.radians(b)), HR[2] + (R + .010) * np.sin(np.radians(b))]], .0016, 4, "chrome_c", caps=False) for s in (-1, 1) for b in (158, 190)]
    # chain, guard, stand
    k = lambda c, r, a: [c[1] + r * np.cos(a), c[2] + r * np.sin(a)]; aa = np.radians(np.linspace(-84, 84, 13)); bb_ = np.radians(np.linspace(96, 264, 11)); o = [k(BB, .062, x) for x in aa] + [k(HR, .034, x) for x in bb_]; c = np.array(o); mid = c.mean(0); g = []
    for x, sg in ((.047, 1), (.040, -1)): V = np.r_[[[x + .002 * sg, *mid]], np.c_[np.full(len(c), x + .002 * sg), mid + (c - mid) * .94], np.c_[np.full(len(c), x), c]]; n = len(c); F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [q for i in range(n) for j in ((i + 1) % n,) for q in ([1 + i, 1 + n + i, 1 + n + j], [1 + i, 1 + n + j, 1 + j])]; h = Geo(V, F, V[:, 1:], E, 40); e = h.V[h.F]; nx = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0])[:, 0].sum(); g.append(h if nx * sg > 0 else h.flip())
    c = np.r_[c, c[:1]]; g.append(tube(np.c_[np.full(len(c), .0435), c], .0042, 6, E, closed=True, caps=False)); g.append(tube(np.c_[np.full(len(c), .0492), mid + (c - mid) * .84], .0010, 4, "wall_w", closed=True, caps=False)); f += g; f.append(tube(catmull([[-.030, -.075, .205], [-.055, -.082, .185], [-.125, -.095, .030], [-.142, -.098, .0155]], 4), .0062, 8, "chrome_c")); f.append(rbox(.028, .050, .006, .002, "chrome_c").mv(-.022, -.078, .205))
    # what turns with the handlebar
    st = [t_([[0, .268, .426], [0, .2715, .404]], .0150), rbox(.104, .030, .020, .007, E, "x").mv(0, .2725, .404), t_([[0, .238, .570], [0, .2295, .610]], .0105, "chrome_c", 10), rbox(.026, .050, .026, .007, "chrome_c").mv(0, .236, .620)]
    for s in (-1, 1): st.append(t_(catmull([[s * .044, .2725, .404], [s * .046, .300, .330], [s * .048, .345, .250], [s * .050, HF[1], HF[2]]], 5), [.0110] * 5 + [.0095] * 5 + [.0085] * 6, E, 9)); st.append(lathe([[0, 0], [.0075, 0], [.0075, .008], [.004, .012], [0, .012]], 6, "chrome_c").rot("y", 90 * s).mv(s * .053, HF[1], HF[2]))
    hb = catmull([[-.235, .085, .668], [-.170, .118, .674], [-.105, .180, .682], [-.050, .232, .640], [0, .246, .622], [.050, .232, .640], [.105, .180, .682], [.170, .118, .674], [.235, .085, .668]], 5); st.append(t_(hb, .0088, "chrome_c", 9)); g, V = guard(HF, 12, 168); st.append(g); st += [tube([[s * .052, HF[1], HF[2]], [s * .029, HF[1] + (R + .010) * np.cos(np.radians(b)), HF[2] + (R + .010) * np.sin(np.radians(b))]], .0016, 4, "chrome_c", caps=False) for s in (-1, 1) for b in (22, 158)]
    for s in (-1, 1):
        a, b = A3(s * .240, .0825, .6675), A3(s * .150, .131, .676); d = b - a; st.append(tube([a, a + d * .06, a + d * .5, a + d * .94, b], [.0150, .0135, .0142, .0135, .0160], 12, "wall_w")); r = RN(5 + s)
        for i in range(6): p = catmull([a, a + [s * .030, -.012 + .008 * i, -.012], a + [s * (.040 + .010 * r.random()), -.030 + .016 * i, -.085], a + [s * (.034 + .02 * r.random()), -.034 + .019 * i, -.17 - .04 * r.random()]], 4); w = np.array([.0, .0028, 0]); V = np.stack([p - w, p + w], 1); q = Geo(V, grid_faces(len(p), 2), V[..., :2].reshape(-1, 2) / .5, ("silk_gold", "silk_red", "wall_w")[i % 3], 70); st += [q, q.copy().flip()]
        st.append(tube(catmull([[s * .150, .150, .682], [s * .170, .155, .672], [s * .205, .120, .650]], 4), .0036, 6, "chrome_c"))
    st += [lathe([[.026, 0], [.0265, .004], [.024, .016], [.015, .025], [.004, .028], [0, .0285]], 22, "chrome_c").rot("x", 14).mv(.085, .200, .694), tube([[.085, .2, .682], [.085, .203, .696]], .006, 7, "chrome_c"), lathe([[0, -.052], [.010, -.050], [.026, -.030], [.031, -.004], [.031, .002], [.028, .004]], 22, "chrome_c").rot("x", -90).mv(0, .318, .545), lathe([[.028, .0], [.018, .009], [0, .012]], 18, "lens").rot("x", -90).mv(0, .318, .545), rbox(.012, .060, .006, .002, "chrome_c").rot("x", 0).mv(0, .285, .520)]
    if ribbon: st.append(bow(.17, .036).rot("z", 180).mv(0, .262, .655))
    cr = [lathe([[.0, -.060], [.007, -.060], [.007, .060], [0, .060]], 10, "chrome_c").rot("y", 90), lathe([[.040, 0], [.052, 0], [.0535, .0015], [.052, .003], [.040, .003], [.040, 0]], 30, "chrome_c").rot("y", 90).mv(.030, 0, 0)] + [rbox(.003, .008, .040, .001, "chrome_c").mv(.0315, 0, .024).rot("x", 72 * i) for i in range(5)]
    for s in (-1, 1): a = A3(s * .058, 0, 0); b = a + A3(0, .055 * s, -.082 * s); cr += [tube([a, b], [.0078, .0062], 8, "chrome_c"), tube([b, b + [s * .092, 0, 0]], .0042, 6, "chrome_c"), rbox(.078, .058, .017, .005, "tyre", "x").mv(b[0] + s * .050, b[1], b[2])] + [rbox(.080, .010, .0195, .003, "chrome_c", "x").mv(b[0] + s * .050, b[1] + q, b[2]) for q in (-.018, .018)]
    w = wheel_(); return dict(cyc_frame=merge(f), cyc_steer=merge(st), cyc_wheel_f=w.copy().mv(*HF), cyc_wheel_r=w.mv(*HR), cyc_crank=merge(cr).mv(*BB))


def door_key(L=.150, mat="brass_p"):
    """the key of the front door, lying flat: bow at -y, bit at +y, 15 cm"""
    k = L / .150; g = []; ring = lambda x, y, r, w=.0032: tube(np.stack([x + r * np.cos(t), y + r * np.sin(t), 0 * t + .0005 * np.sign(x)], -1), w, 14, mat, caps=False); t = np.linspace(0, 2 * np.pi * 33 / 32, 34)
    g += [ring(0, -.0505, .0135), ring(-.0135, -.0335, .0118), ring(.0135, -.0335, .0118), ring(0, -.0395, .0052, .0022)] + [lathe([[0, 0], [.0042, .0012], [.0046, .004], [.0028, .007], [0, .0085]], 18, mat).rot("x", 90).mv(x, y, 0) for x, y in ((0, -.0640),)] + [SM.ball(.0040, 0, 20).mv(x, y, 0) for x, y in ((-.0262, -.0335), (.0262, -.0335))]
    g.append(lathe([[0, -.024], [.0048, -.023], [.0088, -.019], [.0092, -.016], [.0060, -.013], [.0050, -.008], [.0078, -.005], [.0078, -.002], [.0052, .001], [.0046, .006], [.0044, .050], [.0056, .052], [.0056, .055], [.0044, .057], [.0044, .083], [.0036, .086], [0, .087]], 30, mat).rot("x", -90))
    g += [rbox(x1 - x0, y1 - y0 + .0004, .0050, .0006, mat, "x").mv((x0 + x1) / 2, (y0 + y1) / 2, 0) for x0, x1, y0, y1 in ((.002, .021, .058, .0625), (.002, .014, .0625, .0660), (.002, .024, .0660, .0725), (.002, .017, .0725, .0745), (.002, .024, .0745, .0772), (.002, .009, .0772, .0800), (.012, .024, .0772, .0800))]
    g = merge(g); g.M[:] = mat; return g.sc(k)


# ---- birthday ------------------------------------------------------------------------------------------------------------------------------------------
def party_hat(h=.17, r=.062, seed=0):
    """paper cone with stripes, a pompom and an elastic"""
    n = 24; a = np.linspace(0, 2 * np.pi, n + 1); g = []; col = (("pnt_r", "pnt_y"), ("pnt_b", "card"), ("pnt_y", "pnt_b"))[seed % 3]
    for i in range(n): b = a[i:i + 2]; k = [0, .5, 1.]; V = [[r * (1 - t) * np.cos(x), r * (1 - t) * np.sin(x), h * t] for t in k[:2] for x in b] + [[0, 0, h]]; q = Geo(V, [[0, 1, 3], [0, 3, 2], [2, 3, 4]], np.array(V)[:, [0, 2]], "smalls", 70); c = col[(i // 3) % 2]; g += [SM.sw(q, c), SM.sw(q.copy().flip(), "paper")]
    rn = RN(seed); p = [tube([[0, 0, h], np.array([0, 0, h]) + (lambda d: d / np.linalg.norm(d) * .020)(rn.normal(size=3) + [0, 0, .35])], [.0022, .0008], 3, "smalls", caps=False) for _ in range(46)]; g += [SM.sw(q, "card") for q in p]; return merge(g)


def gift(w, d, h, m="silk_red", ribbon="silk_gold", seed=0):
    """wrapped box with ribbon and bow, stands on the floor"""
    g = [rbox(w, d, h, .003, m, "x").mv(0, 0, h / 2), rbox(.032, d + .003, h + .002, .001, ribbon, "z").mv(0, 0, h / 2), rbox(w + .003, .032, h + .002, .001, ribbon, "z").mv(0, 0, h / 2), bow(min(w, d) * .62, .030, ribbon, seed).rot("x", -90).rot("z", 20 * seed).mv(0, 0, h + .012)]; return merge(g)


def bunting(a, b, sag=.25, n=13, seed=0):
    """string of cloth flags from a to b"""
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, 2 * n + 1); p = a + (b - a) * t[:, None] - [0, 0, 1] * (4 * sag * t * (1 - t))[:, None]; g = [tube(p, .0022, 4, "wall_w", caps=False)]; up = np.array([0, 0, 1.]); nn = np.cross(b - a, up); nn /= np.linalg.norm(nn); rn = RN(seed)
    for i in range(n):
        q0, q1 = p[2 * i], p[2 * i + 1]; q0, q1 = q0 + (q1 - q0) * .1, q1 + (p[2 * i + 2] - q1) * .72; h = .27; tip = (q0 + q1) / 2 - up * h + nn * rn.normal(0, .02); m = ("silk_red", "silk_gold", "silk_blue", "silk_green")[i % 4]; k = 5; V, U = [], []
        for j in range(k): s = j / (k - 1); l, r_ = q0 + (tip - q0) * s, q1 + (tip - q1) * s; V += [l, (l + r_) / 2 + nn * .014 * np.sin(s * 3 + i) * (1 - s), r_]; U += [[0, -s * h], [.09 * (1 - s) + .0, -s * h], [.18 * (1 - s), -s * h]]
        f = Geo(V, grid_faces(k, 3), np.array(U) / TILE.get(m, 1.), m, 60); g += [f, f.copy().mv(*(nn * -.0006)).flip()]
    return merge(g)
