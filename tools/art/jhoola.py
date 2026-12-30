"""python tools/art/jhoola.py OUTDIR [names...]   things of loop 3 -> jhoola.glb (static nodes, metres, z up, garden things stand on z = 0):
pram (+ wheel_0..3, blanket, band), tiny (a cold little hand, second pose in _GRIP), brolly (broken umbrella), cycle, hedge_a/b (maze wall, 2.6 m), hedge_post, arch (tunnel of leaves), kid + kid_head (boy on a swing seat).
COLOR_0 = tint (sqrt) + baked occlusion in alpha."""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import room as RM, nature as N, flora as FL
from kit import *
from carousel import ao, weld2, Y, ball, chain, loft
mm = np.linalg.norm; A = lambda *q: np.array(q, float); rnd = np.random.default_rng; CURL = float(os.environ.get("CURL", 1))
PART = {}                                                                                 # node -> [(geo, tint, extra attributes)]
PIV = {}


def cut(g, f):
    """keeps the part where f (one number per vertex) < 0; the edge runs smoothly through the triangles"""
    V, U, F, f = list(g.V), list(g.UV), [], np.asarray(f, float); E = {}
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: t = f[k[0]] / (f[k[0]] - f[k[1]]); E[k] = len(V); V.append(g.V[k[0]] * (1 - t) + g.V[k[1]] * t); U.append(g.UV[k[0]] * (1 - t) + g.UV[k[1]] * t)
        return E[k]
    for t in g.F:
        i = [q for q in range(3) if f[t[q]] < 0]
        if len(i) == 3: F.append(list(t))
        elif len(i) == 1: a, b, c = t[i[0]], t[(i[0] + 1) % 3], t[(i[0] + 2) % 3]; F.append([a, mid(a, b), mid(a, c)])
        elif len(i) == 2: k = ({0, 1, 2} - set(i)).pop(); c, a, b = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; p, q = mid(a, c), mid(b, c); F += [[a, b, q], [a, q, p]]
    return Geo(np.array(V), F, np.array(U), str(g.M[0]), 70)


def add(node, g, tint=(1, 1, 1), piv=None):
    PART.setdefault(node, []).append((g, tint))
    if piv is not None: PIV[node] = [float(q) for q in piv]


def fixn(g, c):
    """turn the sheet so that it looks away from c"""
    t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); m = t.mean(1); return g if (n * (m - np.asarray(c))).sum() > 0 else g.flip()


# ------------------------------------------------------------------------------------------------ the pram, about 1890: carriage body, C springs, big spoked wheels. Front = +y (feet), the handle is at -y
def pram():
    r = rnd(4); L, W = .50, .245
    def hull(k, u):                                                                       # k along (-1 back .. 1 front), u across (0 left rim, .5 keel, 1 right rim)
        a = np.pi * (u - .5) * 1.0; w = W * (1 - np.abs(k) ** 5 * .30) * (1 - .10 * np.maximum(k, 0)); top = .845 + .10 * np.abs(k) ** 2.4 + .02 * k; bot = .535 + .10 * np.abs(k) ** 3; s = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .62; c = np.abs(np.cos(a)) ** .80; y = k * L * (1 + .10 * (1 - c))
        return np.stack([w * s * (1 + .06 * (1 - c)), y, top - (top - bot) * c], -1)
    k = np.linspace(-1, 1, 41); u = np.linspace(0, 1, 31); K, U = np.meshgrid(k, u, indexing="ij"); V = hull(K, U); uv = np.stack([U * .9, K * .5], -1); c = A(0, 0, .78)
    add("pram", fixn(Geo(V, grid_faces(41, 31), uv, "lacquer", 60), c)); Vi = V.copy(); Vi[..., 0] *= .93; Vi[..., 1] *= .955; Vi[..., 2] += .020; add("pram", fixn(Geo(Vi, grid_faces(41, 31), uv, "linen", 60), c).flip(), (.55, .47, .36))
    for e, sg in ((0, -1), (-1, 1)): q = V[e]; m = np.r_[q, [(q[0] + q[-1]) / 2 - [0, 0, .004]]]; add("pram", fixn(Geo(m, [[i, i + 1, 31] for i in range(30)], m[:, [0, 2]], "lacquer", 40), c)); q2 = Vi[e]; m = np.r_[q2, [(q2[0] + q2[-1]) / 2 - [0, 0, .004]]]; add("pram", fixn(Geo(m, [[i, i + 1, 31] for i in range(30)], m[:, [0, 2]], "linen", 40), c).flip(), (.55, .47, .36))
    rim = np.r_[V[:, 0], V[-1, 1:-1], V[::-1, -1], V[0, ::-1][1:-1]] if False else np.r_[V[:, 0], V[::-1, -1]]; add("pram", tube(np.r_[rim, rim[:1]], .011, 8, "leather", caps=False)); add("pram", tube(np.r_[rim, rim[:1]] - [0, 0, .030], .0045, 6, "brass", caps=False), (.7, .6, .45))
    for z_, s_ in ((.42, 1.0), (.58, .8)):                                                # two thin painted lines on the side
        for sd in (0, 1): q = hull(k, np.full(41, .5 + (.5 - z_ * .5 * .55) * (1 if sd else -1))); q[:, 0] += .003 * (1 if sd else -1); add("pram", tube(q, .0016, 4, "brass", caps=False), (.8, .7, .5))
    # hood: five steam-bent bows and the torn leather between them; it opens to the front
    pv = A(0, -.10, .86); an = np.radians([-4, 32, 68, 102, 128]); hw = W * 1.04; R_ = .43
    def bow(a, t):                                                                        # t 0..1 across
        f = np.pi * t; x = -hw * np.sign(np.cos(f)) * np.abs(np.cos(f)) ** .55; h = R_ * np.sin(f) ** .55; return np.stack([x, pv[1] - h * np.cos(a), pv[2] + h * np.sin(a)], -1)
    t = np.linspace(0, 1, 33)
    for a in an: add("pram", tube(bow(np.full(33, a), t) * [.985, 1, 1], .0065, 6, "wood_raw", caps=False), (.6, .5, .4))
    ns = 9; S = []
    for i in range(4):
        for j in range(ns): q = j / ns; S.append((an[i] * (1 - q) + an[i + 1] * q, .055 * np.sin(np.pi * q) ** .8))
    S.append((an[-1], 0)); HV = []
    for a, sg in S: b = bow(np.full(33, a), t); d = b - pv; d[:, 0] = 0; HV.append(b - d * (sg * np.sin(np.pi * t) ** .3)[:, None])
    HV = np.array(HV); nn = HV.shape[0]; TT = np.stack(np.meshgrid(np.linspace(0, 1, nn), t, indexing="ij"), -1).reshape(-1, 2); g = fixn(Geo(HV, grid_faces(nn, 33), np.stack([np.repeat(np.linspace(0, 1.1, nn)[:, None], 33, 1), np.repeat(t[None], nn, 0)], -1), "leather", 60), pv); hole = N.fbm2(TT[:, 0] * 9, TT[:, 1] * 6, 12, 1.0, 5) + .75 * np.exp(-((TT[:, 0] - .62) / .10) ** 2 - ((TT[:, 1] - .62) / .13) ** 2) + .6 * np.exp(-((TT[:, 0] - .30) / .08) ** 2 - ((TT[:, 1] - .28) / .08) ** 2); g = cut(g, hole - .52); b = g.copy().flip(); b.V = b.V + (pv - b.V) * .012; add("pram", g, (.75, .72, .70)); add("pram", b, (.35, .30, .26))
    for i in range(16):                                                                   # strips of leather hanging in the holes and from the front bow
        q = r.random(); a = an[-1] if i % 2 else an[2] + .3 * r.normal(); p = bow(np.array([a]), np.array([.15 + .7 * q]))[0]; l = r.uniform(.03, .10); w = r.uniform(.006, .02); z = np.linspace(0, 1, 5); P = np.stack([np.stack([p[0] + s_ * w * (1 - z ** 2), p[1] + .01 * np.sin(z * 4 + i), p[2] - l * z], -1) for s_ in (-1, 1)]); s_ = Geo(P, grid_faces(2, 5), P[..., [0, 2]], "leather", 60); add("pram", merge([s_, s_.copy().flip().mv(0, .0008, 0)]), (.6, .55, .5))
    for s in (-1, 1): add("pram", lathe([[0, 0], [.017, 0], [.017, .006], [.010, .010], [0, .012]], 14, "brass").rot("y", 90 * s).mv(s * hw * .99, pv[1], pv[2])); add("pram", tube(catmull([A(s * hw * 1.02, -.10, .86), A(s * hw * 1.03, -.02, 1.02), A(s * hw * 1.01, .10, 1.13)], 6), .0055, 6, "iron"))
    # handle: two arms and a porcelain bar
    for s in (-1, 1): add("pram", tube(catmull([A(s * .20, -.38, .80), A(s * .215, -.56, .87), A(s * .215, -.70, .99), A(s * .215, -.80, 1.055)], 7), np.linspace(.0125, .0095, 22), 9, "iron")); add("pram", ball(A(s * .235, -.80, 1.055), .016, "brass", 10))
    add("pram", tube([[-.205, -.80, 1.055], [-.07, -.80, 1.057], [.07, -.80, 1.057], [.205, -.80, 1.055]], [.0125, .0165, .0165, .0125], 14, "porcelain"), (.82, .78, .68))
    # C springs, axles, straps
    for sy, rr in ((-1, .30), (1, .255)):
        ay = sy * .335; add("pram", tube([[-.315, ay, rr], [.315, ay, rr]], .010, 9, "iron"))
        for s in (-1, 1):
            a = np.linspace(-.5 * np.pi, .92 * np.pi, 22); c0 = A(s * .205, ay + sy * .055, .50); P = np.stack([np.full(22, c0[0]), c0[1] + sy * .118 * np.cos(a), c0[2] + .118 * np.sin(a)], -1); Q = np.concatenate([P + [0, 0, 0], ]); g = tube(Q, .0085, 7, "iron"); add("pram", g); add("pram", tube([A(s * .205, ay + sy * .055, .382), A(s * .205, ay, rr)], .009, 7, "iron")); p1 = P[-1]; add("pram", rbox(.024, .006, .10, .002, "leather").mv(p1[0], p1[1], p1[2] + .045 + .02))
    for s in (-1, 1): add("pram", tube(catmull([[s * .205, -.335, .33], [s * .195, 0, .40], [s * .205, .335, .29]], 7), .009, 7, "iron"))
    for i, (sx, sy, rr) in enumerate(((-1, -1, .30), (1, -1, .30), (-1, 1, .255), (1, 1, .255))):
        gs = []; q = np.linspace(0, 2 * np.pi, 49); gs.append(tube([[0, rr * np.cos(a) * .985, rr * np.sin(a) * .985] for a in q], .0115, 8, "rubber", caps=False)); gs.append(tube([[0, (rr - .012) * np.cos(a), (rr - .012) * np.sin(a)] for a in q], .0075, 6, "iron", caps=False)); gs.append(lathe([[0, -.030], [.020, -.030], [.024, -.015], [.024, .015], [.020, .030], [0, .036]], 16, "iron").rot("y", 90))
        for j in range(16): a = j * np.pi / 8; o = .016 * (1 if j % 2 else -1); gs += [] if (i == 1 and j in (3, 4)) else [tube([[o, .02 * np.cos(a), .02 * np.sin(a)], [0, (rr - .012) * np.cos(a), (rr - .012) * np.sin(a)]], .0024, 5, "iron", caps=False)]
        g = merge(gs)
        if i == 1: g = g.rot("z", 9).rot("y", 7)                                          # the crooked one
        p = A(sx * .325, sy * .335, rr); add(f"wheel_{i}", g.mv(*p), piv=p)
    # mattress, pillow, the sheet that will move
    x, y = np.meshgrid(np.linspace(-1, 1, 33), np.linspace(-1, 1, 57), indexing="ij"); e = 1 - np.clip(np.maximum(np.abs(x), np.abs(y)), 0, 1) ** 6
    P = np.stack([x * W * .84 * (1 - .10 * np.abs(y) ** 4), -.015 + y * L * .86, .70 + .05 * e + .010 * N.fbm2(x * 3, y * 5, 3, 1., 3)], -1); add("pram", fixn(Geo(P, grid_faces(33, 57), np.stack([x, y], -1) * .4, "linen", 70), (0, 0, .4)), (.78, .74, .66))
    fx, fy = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 53), indexing="ij"); wr = .013 * N.fbm2(fx * 2.2 + fy * 1.1, fy * 3.4, 8, 1.1, 4) + .010 * np.sin(fx * 7 + 3 * N.fbm2(fx, fy, 2, 1.2, 3)) * np.exp(-((fy + .9) / .3) ** 2); bump = .040 * np.exp(-((fx + .1) / .42) ** 2 - ((fy - .05) / .45) ** 2); P = np.stack([fx * W * .90 * (1 - .10 * np.abs(fy) ** 4), .105 + fy * .335, .775 + bump + wr + .035 * np.clip((np.abs(fx) - .82) / .18, 0, 1) ** 1.5], -1); g = fixn(Geo(P, grid_faces(41, 53), np.stack([fx * .25, fy * .4], -1), "linen", 80), (0, 0, .4)); add("blanket", g, (.90, .88, .82))
    pl = lathe([[0, -.04], [.085, -.036], [.105, 0], [.085, .036], [0, .045]], 24, "linen").sc(1.35, .78, .8).mv(0, -.30, .795); add("pram", pl, (.84, .80, .72))
    # hospital band, no name on it
    b = np.linspace(0, 2 * np.pi, 41); prof = [(0, -.0055), (.0006, -.0055), (.0006, .0055), (0, .0055), (0, -.0055)]; V = np.array([[[(.0135 + o) * np.cos(a), (.0135 + o) * np.sin(a) * .82, z] for o, z in prof] for a in b]); g = fixn(Geo(V, grid_faces(41, 5), np.stack([np.repeat(b[:, None], 5, 1), V[..., 2] * 100], -1), "paper", 40), (0, 0, 0)); add("band", merge([g, rbox(.020, .0012, .012, .0004, "paper").mv(0, -.0125, 0)]).mv(0, 0, .0055), (.95, .96, .97))


def tiny():
    """a hand one year old. Rest = open and reaching, _GRIP moves it round a finger of 1.7 cm"""
    import human as H
    h = H.Human(gender=1, age=1.4, weight=.75, seed=9, expr=False); m = H.subdivide(H.part(h, "handR"), 1); J = h.J; fg = ("index", "mid", "ring", "pinky"); w = J["handR"]; dr = J["midR1"] - w; dr /= mm(dr)
    names = [b for b in H.BONES if b.endswith("R") or b[-2:-1] == "R"]; f = H.BONES
    ax_ = {}
    def pose(k, th):                                                                      # fingers bend about the axis across the palm
        M = {}; side = J["indexR1"] - J["pinkyR1"]; side /= mm(side)
        def rv(axis, deg): a = np.radians(deg); x, y, z = axis; c, s = np.cos(a), np.sin(a); return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
        for b in H.BONES:
            p = H.PARENT[b]; o = J[b]; R = np.eye(3)
            for i, n in enumerate(fg):
                if b[:-1] == n + "R" and b[-1] in "123": R = rv(side, k * [62, 74, 48][int(b[-1]) - 1] * (1 + .05 * i) - (14 if k < .5 else 0) * (b[-1] == "1"))
            if b[:-1] == "thumbR": R = rv(dr, -th * [30, 26, 24][int(b[-1]) - 1]) @ rv(side, th * [10, 22, 34][int(b[-1]) - 1])
            Lm = np.eye(4); Lm[:3, :3] = R; Lm[:3, 3] = o - R @ o; M[b] = Lm if p is None else M[p] @ Lm
        B = np.stack([M[b][:3] for b in H.BONES]); Q = np.einsum("vb,bij->vij", H.max4(m.W), B); return np.einsum("vij,vj->vi", Q[:, :, :3], m.V) + Q[:, :, 3]
    a, b = pose(.10, .1), pose(1.0, 1.0)
    pal = H.normals(a, m.F, m.weld); nn = np.cross(J["pinkyR1"] - J["indexR1"], dr); nn /= mm(nn); zc = nn; yc = dr; xc = np.cross(yc, zc); Rm = np.stack([xc, yc, zc]); k = .150 / mm(J["midR3"] - J["handR"]) * .62                                            # wrist at 0, fingers along +y
    T = lambda V: (V - w) @ Rm.T * k; a, b = T(a), T(b); print("tiny hand", np.ptp(a, 0).round(3), "tris", len(m.F)); PART["tiny"] = ("skin", a, m.F, H.normals(a, m.F, m.weld), m.UV, b - a)


def brolly():
    """an old black umbrella, open, two ribs broken; origin = the crook, the shaft goes up +z"""
    r = rnd(8); n = 8; R_ = .64; H_ = .92; g = []
    add("brolly", tube([[0, 0, .02], [0, 0, H_ + .06]], .0058, 9, "iron")); a = np.linspace(0, 1.08 * np.pi, 18); add("brolly", tube(np.r_[[[0, 0, .16]], np.stack([.042 - .042 * np.cos(a), 0 * a, .02 - .042 * np.sin(a)], 1)], .0105, 10, "wood_raw"), (.45, .28, .16)); add("brolly", lathe([[0, 0], [.013, 0], [.016, .03], [.008, .05]], 12, "iron").mv(0, 0, H_ - .05))
    def rib(i, q):                                                                        # q 0..1 from the top to the tip
        f = i * 2 * np.pi / n; rr = R_ * np.sin(q * 1.32) / np.sin(1.32); z = H_ + .02 - .30 * (1 - np.cos(q * 1.32)) / (1 - np.cos(1.32)); bk = {2: .55, 5: .62}.get(i % n)
        if bk is not None and q > bk: k = (q - bk); s = 1 if i % n == 2 else -1; z = z + (k * .9 if s > 0 else -k * .55); rr = rr - k * (.42 if s > 0 else .30)
        return A(rr * np.cos(f), rr * np.sin(f), z)
    qs = np.linspace(0, 1, 19)
    for i in range(n): add("brolly", tube([rib(i, q) - [0, 0, .004] for q in qs], .0026, 5, "iron")); m = rib(i, .50); add("brolly", tube([[0, 0, H_ - .36 + .05], m], .0024, 5, "iron")) if i not in (2,) else None; add("brolly", ball(rib(i, 1.0), .006, "iron", 6))
    ns = 13; seg = []
    for i in range(n):
        t = np.linspace(0, 1, ns); V = np.array([[rib(i, q) * (1 - s) + rib(i + 1, q) * s - A(0, 0, .055 * q * np.sin(np.pi * s)) - (rib(i, q) + rib(i + 1, q)) * A(.5, .5, 0) * .10 * q * q * np.sin(np.pi * s) for s in t] for q in qs]); Q, S_ = np.meshgrid(qs, t, indexing="ij"); G_ = Geo(V, grid_faces(19, ns), np.stack([Q, (i + S_) / 2], -1), "coat", 180); q_, s_ = Q.ravel(), S_.ravel(); ho = np.where(q_ > .30, N.fbm2(q_ * 9 + i * 5, s_ * 6, 5, 1, 5) - .72, -1); rag = .05 * N.fbm2(q_ * 14, s_ * 12, 9, 1, 3); lost = np.maximum(ho, (q_ - .45 - .25 * s_ + rag) if i == 2 else np.minimum(q_ - .66, .6 - s_) + rag if i == 5 else ho); G_ = cut(G_, lost); seg.append(G_)
    g = fixn(merge(seg), (0, 0, H_ - .5)); b = g.copy().flip().mv(0, 0, -.0016); add("brolly", merge([g, b]), (.22, .22, .25))
    for i in range(9): f = 2 * 2 * np.pi / n + r.uniform(0, .8); q = r.uniform(.45, .9); p = rib(2, q) * (1 - i / 9) + rib(3, q) * i / 9; l = r.uniform(.05, .16); w = r.uniform(.01, .03); z = np.linspace(0, 1, 5); P = np.stack([np.stack([p[0] + s * w * (1 - z ** 2), p[1] + .02 * np.sin(z * 3 + i), p[2] - .03 - l * z], -1) for s in (-1, 1)]); s_ = Geo(P, grid_faces(2, 5), P[..., [0, 2]], "coat", 60); add("brolly", merge([s_, s_.copy().flip().mv(0, .001, 0)]), (.2, .2, .23))


def hedges():
    for k, sd in (("a", 3), ("b", 11)): b, l = FL.boxhedge([(-1.30, 0), (1.30, 0)], 2.66, .90, sd, -.08, 40, .44, .10); add("hedge_" + k, b, (.86, .90, .82)); add("hedge_" + k, l)
    an = np.linspace(0, 2 * np.pi, 19); zz = np.array([-.10, .25, .8, 1.4, 1.95, 2.35, 2.58, 2.66]); rr = np.array([.50, .52, .505, .485, .46, .41, .29, .02]); q = np.array([[[np.cos(a), np.sin(a), 0] for a in an]] * 8); rn_ = (rr[:, None] * (1 + .10 * N.fbm2(np.cos(an)[None] * 1.7 + zz[:, None] * .9, np.sin(an)[None] * 1.7 + zz[:, None] * 1.3, 5, 1.2, 3)))[..., None]; V = q * rn_ + np.stack([0 * zz, 0 * zz, zz], -1)[:, None]; g = fixn(Geo(V, grid_faces(8, 19), np.stack([np.repeat(an[None] * .5, 8, 0), np.repeat(zz[:, None], 19, 1)], -1) / 1.1, "hedge", 80), (0, 0, 1.2)); add("hedge_post", g, (.86, .90, .82))
    up = (q + np.array([0, 0, 1.])[None, None] * np.clip((zz - 2.0) / .5, 0, 3)[:, None, None]); up /= mm(up, axis=2)[..., None]; add("hedge_post", FL.skin(np.repeat(V.reshape(-1, 3), 3, 0) + rnd(9).normal(0, .07, (V.size, 3)), np.repeat(up.reshape(-1, 3), 3, 0), 9.6, 46, 13, (.28, .46)))
    # a tunnel cut through a very thick hedge: x = along, 3.6 m, opening 1.46 x 2.15
    r = rnd(2); xs = np.linspace(-1.8, 1.8, 13); a = np.linspace(0, 1, 23)
    def ring(q): return np.array([(-.76, -.1), (-.77, .8), (-.76, 1.45), (-.62, 1.88), (-.32, 2.14), (0, 2.22), (.32, 2.14), (.62, 1.88), (.76, 1.45), (.77, .8), (.76, -.1)]) if q else np.array([(-1.75, -.1), (-1.80, 1.0), (-1.76, 2.2), (-1.55, 2.66), (-.8, 2.82), (0, 2.90), (.8, 2.82), (1.55, 2.66), (1.76, 2.2), (1.80, 1.0), (1.75, -.1)])
    for q in (1, 0):
        p = catmull(np.c_[ring(q), np.zeros(11)], 2)[:, :2]; V = np.stack([np.c_[np.full(len(p), x), p] for x in xs]); d = p - [0, 1.1]; d = d / mm(d, axis=1)[:, None] * (-1 if q else 1); b = N.fbm2(V[..., 0] * 1.3 + V[..., 2], V[..., 1] * 1.5 + V[..., 2], 7 + q, 1.6, 3) * (.05 if q else .10); V[..., 1] += d[None, :, 0] * b; V[..., 2] += d[None, :, 1] * b; g = Geo(V, grid_faces(13, len(p)), np.stack([V[..., 0], V[..., 1] + V[..., 2]], -1) / 1.1, "hedge", 80); g = fixn(g, (0, 0, 1.0)); g = g.flip() if q else g; add("arch", g, (.72, .76, .68) if q else (.86, .90, .82))
        NN = np.broadcast_to(np.concatenate([np.zeros((len(p), 1)), d], 1)[None], V.shape).reshape(-1, 3); area = 3.6 * _len(p); add("arch", FL.skin(np.repeat(V.reshape(-1, 3), 3, 0) + r.normal(0, .09, (V.size, 3)), np.repeat(NN, 3, 0), area, 40 if q else 26, 4 + q, (.20, .36) if q else (.30, .50)))
    for sg in (-1, 1):
        i, o = (catmull(np.c_[ring(q), np.zeros(11)], 2)[:, :2] for q in (1, 0)); t = np.linspace(0, 1, 5)[:, None, None]; V2 = i[None] * (1 - t) + o[None] * t; V = np.concatenate([np.full((5, len(i), 1), sg * 1.8) + .07 * N.fbm2(V2[..., :1] * 2, V2[..., 1:] * 2, 9 + sg, 1.5, 3) * sg, V2], -1); g = Geo(V, grid_faces(5, len(i)), V[..., 1:] / 1.1, "hedge", 80); add("arch", fixn(g, (0, 0, 1)), (.80, .84, .76)); add("arch", FL.skin(np.repeat(V.reshape(-1, 3), 3, 0) + r.normal(0, .08, (V.size, 3)), np.tile([[sg, 0, .1]], (V.size, 1)), 6.2, 44, 14 + sg, (.26, .44)))


_len = lambda p: float(mm(np.diff(p, axis=0), axis=1).sum())


def cycle():
    sys.argv = sys.argv[:1] + sys.argv[1:]; from yard import cycle as c
    g = c(); v = rnd(3); add("cycle", g, (1, 1, 1))                                       # seat top at (-.12, 0, .568)


def kid():
    """seven years old, red jacket with a hood, one lace open. He sits on the seat of a swing: origin = middle of the seat's top, he looks to +y; the chains are at x = -.23 / .23"""
    import human as H, guest as GU
    from scipy.optimize import minimize
    from scipy.spatial import cKDTree
    h = H.Human(gender=1, age=7, seed=215, weight=.42, expr=False); J = h.J; bd = h.pick("body"); r0 = H.rot; H.rot = lambda d: d if np.shape(d) == (3, 3) else r0(d)
    base = dict(hipsx=0); P0 = {"thighL": (76, 0, 5), "thighR": (72, 0, -4), "shinL": (-58, 0, 0), "shinR": (-74, 0, 0), "footL": (-24, 0, 6), "footR": (-10, 0, -8), "spine1": (6, 0, 0), "spine2": (8, 0, 0), "chest": (8, 0, 0), "neck": (4, 0, 0), "head": (8, 0, 0), "hips": (-6, 0, 0)}
    def pj(p, b): M = H.bone_mats(J, p); return M[H.BI[b]] @ np.r_[J[b], 1]
    seat = lambda p: (pj(p, "thighL") + pj(p, "thighR")) / 2 + A(0, .05, -.075)
    def rv(axis, deg): a = np.radians(deg); x, y, z = axis / mm(axis); c, q = np.cos(a), np.sin(a); return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * q, x * z * (1 - c) + y * q], [y * x * (1 - c) + z * q, c + y * y * (1 - c), y * z * (1 - c) - x * q], [z * x * (1 - c) - y * q, z * y * (1 - c) + x * q, c + z * z * (1 - c)]])
    def solve(s):
        """the fist round the chain: the line pinky -> index runs up the chain"""
        sg = -1 if s == "L" else 1; pm = np.cross(J["index" + s + "1"] - J["hand" + s], J["pinky" + s + "1"] - J["hand" + s]) * -sg; pm /= mm(pm); gp = (J["index" + s + "1"] + J["pinky" + s + "1"]) / 2 + pm * .018; o = seat(P0)
        def cost(x):
            p = {**P0, "arm" + s: tuple(x[:3] * 60), "fore" + s: (x[3] * 60, 0, x[4] * 60), "hand" + s: tuple(x[5:8] * 40)}; M = H.bone_mats(J, p); at = lambda b, q: M[H.BI[b]] @ np.r_[q, 1] - o; g = at("hand" + s, gp); side = at("hand" + s, J["index" + s + "1"]) - at("hand" + s, J["pinky" + s + "1"]); side /= mm(side); e = at("fore" + s, J["fore" + s]); w = at("hand" + s, J["hand" + s])
            return 80 * mm(g - A(sg * .235, .045, .42)) ** 2 + .30 * mm(side - A(0, 0, 1)) ** 2 + 5 * max(0, .20 - sg * e[0]) ** 2 + 6 * max(0, e[2] - .24) ** 2 + 3 * max(0, sg * w[0] - .235) ** 2 + 4 * max(0, -.10 - e[1]) ** 2 + .003 * (np.array(x[:5]) ** 2).sum() + .010 * (np.array(x[5:]) ** 2).sum()
        best = min((minimize(cost, np.r_[x0, 0, 0, 0], method="Nelder-Mead", options=dict(maxiter=6000, maxfev=6000, xatol=1e-3, adaptive=True)) for x0 in (np.zeros(5), A(1, -sg * .8, 0, .5, 0), A(.5, sg * .8, 0, -1, 0), A(-.5, 0, sg, 1, sg * .5), A(1, 0, 0, 1.4, 0), A(.6, 0, -sg, 1.4, 0))), key=lambda q: q.fun); print("  arm", s, round(best.fun, 4), best.x.round(2)); x = best.x; return {"arm" + s: tuple(x[:3] * 60), "fore" + s: (x[3] * 60, 0, x[4] * 60), "hand" + s: tuple(x[5:8] * 40)}
    P = {**P0, **solve("L"), **solve("R")}
    for s in "LR":
        sg = -1 if s == "L" else 1; side = J["index" + s + "1"] - J["pinky" + s + "1"]; dr = J["mid" + s + "1"] - J["hand" + s]
        for f in ("index", "mid", "ring", "pinky"):
            for i, d in ((1, 66), (2, 82), (3, 44)): P[f + s + str(i)] = rv(side, d * sg * CURL)
        for i, d in ((1, 14), (2, 26), (3, 30)): P["thumb" + s + str(i)] = rv(side, d * sg * CURL)
    o = seat(P); W = bd.W; arm = W[:, [H.BI[b] for b in H.BONES if b[:3] == "arm" or b[:3] == "fore"[:3]]].sum(1); hand = W[:, [H.BI[b] for b in H.BONES if b[:3] in ("han", "thu", "ind", "mid", "rin", "pin")]].sum(1); hd = W[:, [H.BI[b] for b in ("head", "jaw", "eyeL", "eyeR")]].sum(1); nk = W[:, H.BI["neck"]]; z = bd.V[:, 2]; thigh = W[:, [H.BI["thighL"], H.BI["thighR"]]].sum(1); shin = W[:, [H.BI["shinL"], H.BI["shinR"]]].sum(1); foot = W[:, [H.BI[b] for b in H.BONES if b[:3] in ("foo", "toe")]].sum(1)
    hipz = J["thighL"][2]; F = bd.F; No = H.normals(bd.V, F, bd.weld); r = rnd(5)
    def cloth(mask, off, mat, tint, w, sc=.5, smooth=4, fine_=False, soft=0, sm=None):
        """the body itself, blown up and wrinkled, becomes the garment"""
        f = F[mask[F].all(1)]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); wl = np.unique(bd.weld[u], return_inverse=True)[1].ravel(); m = wl.max() + 1; V = np.zeros((m, 3)); n = np.zeros((m, 3)); V[wl] = bd.V[u]; n[wl] = No[u]; Ww = np.zeros((m, bd.W.shape[1])); Ww[wl] = bd.W[u]
        if mat == "coat": tl = [H.BI["thighL"], H.BI["thighR"]]; Ww[:, H.BI["hips"]] += Ww[:, tl].sum(1); Ww[:, tl] = 0      # the hem hangs, it does not follow the legs
        q = wl[f]; e = np.r_[q[:, :2], q[:, 1:], q[:, [2, 0]]]
        for _ in range(smooth): s = np.zeros((m, 3)); c = np.zeros(m); np.add.at(s, e[:, 0], n[e[:, 1]]); np.add.at(s, e[:, 1], n[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1); n = .4 * n + .6 * s / np.maximum(c, 1)[:, None]
        for _ in range(smooth): s = np.zeros((m, 3)); c = np.zeros(m); np.add.at(s, e[:, 0], V[e[:, 1]]); np.add.at(s, e[:, 1], V[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1); V = .5 * V + .5 * s / np.maximum(c, 1)[:, None]
        for _ in range(soft): s = np.zeros((m, 3)); c = np.zeros(m); np.add.at(s, e[:, 0], V[e[:, 1]]); np.add.at(s, e[:, 1], V[e[:, 0]]); np.add.at(c, e[:, 0], 1); np.add.at(c, e[:, 1], 1); V = V + (.6 * sm(V))[:, None] * (s / np.maximum(c, 1)[:, None] - V)
        n /= mm(n, axis=1)[:, None] + 1e-9; oo = off(V) if callable(off) else off; V = V + n * (np.asarray(oo) + w * N.fbm2(V[:, 0] * 14 + V[:, 1] * 9, V[:, 2] * 20 + V[:, 0] * 6, 3, 1., 3))[..., None]; mk = H.Mesh(V, q, np.stack([V[:, 0] + V[:, 1], V[:, 2]], 1) / sc, Ww, J=J); mk = H.subdivide(mk, 1) if fine_ else mk; Vp = H.posed(mk, P) - o; g = Geo(Vp, mk.F, mk.UV, mat, 80); add("kid", g, tint); return g
    ja = (hd < .3) & (nk < .85) & (hand < .5) & (thigh < .75) & (z > hipz - .055); wz = z > J["neck"][2] + .035; cloth(ja & ~wz, lambda V: .024 + .022 * np.clip((hipz + .16 - V[:, 2]) / .16, 0, 1) + .004 * (np.abs(V[:, 0]) < .13), "coat", (.62, .045, .035), .012, .30, soft=60, sm=lambda V: np.clip((.150 - np.abs(V[:, 0])) / .04, 0, 1) * np.clip((J['chest'][2] + .10 - V[:, 2]) / .10, 0, 1))
    pa = (z < hipz + .17) & (z > J["footL"][2] + .045) & (hand < .1) & (arm < .1) & (foot < .4); cloth(pa, .014, "suit", (.28, .30, .36), .007, .30, soft=60, sm=lambda V: np.clip((V[:, 2] - hipz + .10) / .08, 0, 1)); cloth((z < J['footL'][2] + .13) & (z > J['footL'][2] - .01) & (hand < .1), .004, "linen", (.75, .74, .70), .002, .30, smooth=1)
    sk = F[((hand > .35) | (nk > .25)) [F].any(1) & (hd < .6)[F].all(1)]; V = H.posed(bd, P) - o; add("kid", Geo(V, sk, bd.UV * .5, "kidskin", 80))
    # hood lying on the shoulders
    t = np.linspace(-2.25, 2.25, 31); s_ = np.linspace(0, 1, 9); nk0 = J["neck"] + A(0, -.012, .010); HV = np.array([[nk0 + A((.070 + .050 * np.sin(np.pi * q ** .8)) * np.sin(a), -(.062 + (.052 + .030 * np.cos(a)) * np.sin(np.pi * q ** .8)) * np.cos(a), .030 - .085 * q * (1 + .35 * max(np.cos(a), 0)) + .030 * np.sin(np.pi * q)) + r.normal(0, .0012, 3) for q in s_] for a in t]); M = H.bone_mats(J, P)[H.BI["chest"]]; g = fixn(Geo(HV @ M[:, :3].T + M[:, 3] - o, grid_faces(31, 9), np.stack([np.repeat(t[:, None], 9, 1) * .3, np.repeat(s_[None], 31, 0) * .5], -1), "coat", 80), M @ np.r_[nk0 + A(0, 0, -.03), 1] - o); add("kid", merge([g, g.copy().flip().mv(0, 0, -.004)]), (.55, .04, .03))
    # shoes: the left lace is open
    for s in "LR":
        M = H.bone_mats(J, P)[H.BI["foot" + s]]; f_, to = J["foot" + s], J["toe" + s]; dr = (to - f_) * [1, 1, 0]; L = mm(dr); dr /= L; sd = A(dr[1], -dr[0], 0); y = np.linspace(-.045, L + .062, 16); u = (y - y[0]) / (y[-1] - y[0]); wd = .030 * np.interp(u, [0, .06, .2, .45, .68, .88, 1], [.55, .88, .95, .92, 1.10, .92, .30]); hg = np.interp(u, [0, .05, .22, .34, .5, .7, .9, 1], [.052, .066, .070, .066, .052, .040, .034, .022]); fa = np.linspace(-.12 * np.pi, 1.12 * np.pi, 13); b0 = f_ * [1, 1, 0] - A(0, 0, .004)
        V = np.array([b0 + dr * yy + sd * (np.sign(np.cos(fa)) * np.abs(np.cos(fa)) ** .8 * w1)[:, None] + A(0, 0, 1) * (.013 + np.maximum(np.sin(fa), -.3) * (h1 - .013))[:, None] for yy, w1, h1 in zip(y, wd, hg)]); T = lambda q: q @ M[:, :3].T + M[:, 3] - o; c = T((b0 + dr * L * .4 + A(0, 0, .03))[None])[0]; add("kid", fixn(Geo(T(V), grid_faces(16, 13), np.stack([np.repeat(y[:, None], 13, 1), np.repeat(fa[None] * .05, 16, 0)], -1) / .5, "rubber", 60), c), (.75, .75, .72)); ol = np.r_[np.stack([wd + .004, y], 1), np.stack([-wd - .004, y], 1)[::-1]]; so = np.array([b0 + sd * x + dr * yy for x, yy in ol]); n = len(so); Vv = np.r_[so + [0, 0, .016], so]; add("kid", fixn(Geo(T(Vv), [[i, (i + 1) % n, n + i] for i in range(n)] + [[(i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [[n, n + i, n + i + 1] for i in range(1, n - 1)], Vv[:, :2], "rubber", 30), c), (.9, .9, .88)); lc = b0 + dr * (L * .45) + A(0, 0, .060)
        for q in range(3): add("kid", tube(T(np.array([lc + dr * (.018 * q) + sd * .016 - A(0, 0, .004 + .004 * q), lc + dr * (.018 * q + .006) + A(0, 0, .004 - .005 * q), lc + dr * (.018 * q) - sd * .016 - A(0, 0, .004 + .004 * q)])), .0018, 5, "linen"))
        if s == "L":
            q0 = T(lc[None])[0]
            for sg in (-1, 1): add("kid", tube(catmull([q0, q0 + A(sg * .022, .010, .006), q0 + A(sg * .036, .012, -.040), q0 + A(sg * .038, .006, -.11 - .02 * sg)], 5), .0018, 5, "linen"))
    # head: its own node so that it can turn. Short black hair
    he = H.part(h, "head"); hb = he.pick("body"); Vh = H.posed(hb, P) - o; piv = pj(P, "head") - o; add("kid_head", Geo(Vh, hb.F, hb.UV * .5, "kidskin", 80), piv=piv); ey = he.pick("eyeL", "eyeR"); add("kid_head", Geo(H.posed(ey, P) - o, ey.F, ey.UV, "black", 80))
    m, Vc, Uc = GU.hair_cap(he, {}); m.V = Vc; m.UV = Uc; m.expr = {}; m = H.decimate(m, 2600, keep=lambda q: np.zeros(len(q.V))); Uc = m.UV; d = m; Vq = H.posed(d, P) - o; nh = H.normals(Vq, m.F, m.weld); add("kid_head", Geo(Vq + nh * .004, m.F, Uc, "kidhair", 80)); print("  kid", {k: round(float(v), 2) for k, v in zip("xyz", pj(P, "head") - o)})


def main():
    out = sys.argv[1]; want = sys.argv[2:] or ["pram", "tiny", "brolly", "hedges", "cycle", "kid"]; prims = []; os.makedirs(out, exist_ok=True)
    for n in want: globals()[n]()
    # occlusion: every thing for itself (they are moved far apart), a thing and its moving pieces together
    grp = lambda n: "pram" if n in ("blanket", "band") or n.startswith("wheel") else n.split("_")[0] if n.startswith("kid") else n
    W = []; off = {}
    for n, l in PART.items():
        if isinstance(l, tuple): continue
        for g, tint in l:
            for m in dict.fromkeys(g.M.tolist()): q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(g.M == m); c = np.tile(np.array(tint, float), (len(q.V), 1)); q.L[:] = 0; W.append((n, m, weld2(q, c, None) if q.N is None else dict(P=q.V.astype(float), N=q.N.astype(float), UV=q.UV, C=c, E=None, F=q.F.copy())))
    res = {}
    for gk in dict.fromkeys(grp(n) for n, *_ in W):
        S = [(i, w) for i, (n, m, w) in enumerate(W) if grp(n) == gk]; P = np.concatenate([w["P"] + (np.array([0, 9., 0]) if W[i][0] == "band" else 0) for i, w in S]); k = np.cumsum([0] + [len(w["P"]) for _, w in S]); F = np.concatenate([w["F"] + a for (_, w), a in zip(S, k)]); lift = 0 if gk not in ("kid", "brolly") else 2.0; O = np.clip(ao(P + [0, 0, lift] + np.concatenate([w["N"] for _, w in S]) * 1e-4, F, 40), 0, 1) ** .9; print(gk, len(F), "tris", flush=True)
        for (i, w), a in zip(S, k): res[i] = O[a:a + len(w["P"])]
    M = {}
    for i, (n, m, w) in enumerate(W): p = np.array(PIV.get(n, [0, 0, 0])); M.setdefault((n, m), []).append((dict(POSITION=Y(w["P"] - p), NORMAL=Y(w["N"]), TEXCOORD_0=np.stack([w["UV"][:, 0], 1 - w["UV"][:, 1]], -1), COLOR_0=(np.c_[np.sqrt(np.clip(w["C"], 0, 1)), res[i]] * 255 + .5).astype(np.uint8)), w["F"]))
    for (n, m), l in M.items(): k = np.cumsum([0] + [len(a["POSITION"]) for a, _ in l]); prims.append(dict(node=n, mat=m, attr={q: np.concatenate([a[q] for a, _ in l]) for q in l[0][0]}, idx=np.concatenate([f + a for (_, f), a in zip(l, k)])))
    if "tiny" in PART: m, V, F, Nn, UV, D = PART["tiny"]; prims.append(dict(node="tiny", mat="kidskin", attr=dict(POSITION=Y(V), NORMAL=Y(Nn), TEXCOORD_0=np.stack([UV[:, 0], 1 - UV[:, 1]], -1), COLOR_0=np.full((len(V), 4), 255, np.uint8), _GRIP=Y(D * 8)), idx=F))
    RM.write_glb(f"{out}/jhoola.glb", prims, dict(name="jhoola", piv={k: [round(v[0], 4), round(v[2], 4), round(-v[1], 4)] for k, v in PIV.items()})); print({p["node"] + ":" + p["mat"]: len(p["idx"]) for p in prims})


if __name__ == "__main__": main()
