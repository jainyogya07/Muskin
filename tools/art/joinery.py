"""Joinery for the big rooms: bookcases full of old books, stairs with a runner, iron balustrades, chimney pieces, long tables, light coffers, roof lights.
Room coordinates x east, y north, z up; things for a wall are made on a Wall (X along it, Y up, Z out)."""
import json, os
import numpy as np
from kit import *
import props as P, props_hall as PH, smalls as SM, furnish as FU

SP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "books.json")))["spines"]; RN = np.random.default_rng
PRINT = [(1792 / 2048 + .002, 1 - (1290 + 378 * j + 366) / 2048, .998, 1 - (1290 + 378 * j + 2) / 2048) for j in (0, 1)]; PAGES = (1792 / 2048 + .002, .752, .998, .998); BOARD = lambda i: ((1792 + 128 * (i % 2)) / 2048 + .003, 1 - (512 + 128 * (i % 12 // 2 + 1)) / 2048 + .003, (1920 + 128 * (i % 2)) / 2048 - .003, 1 - (512 + 128 * (i % 12 // 2)) / 2048 - .003)


class Q4:
    """many quads quickly; a -> b is u, a -> d is v, front side = (b - a) x (d - a)"""
    def __init__(s): s.P, s.U = [], []
    def add(s, a, b, c, d, r): s.P.append((a, b, c, d)); u0, v0, u1, v1 = r; s.U.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
    def geo(s, mat, crease=30):
        n = len(s.P); f = np.arange(n * 4).reshape(-1, 4); return Geo(np.array(s.P, np.float32).reshape(-1, 3), np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]), np.array(s.U, np.float32).reshape(-1, 2), mat, crease)


def _book(q, T, t, h, d, sp, bd, lod, sides):
    """one standing book: front (spine) at y=0, back at y=d, x 0..t, z 0..h. T: point -> place"""
    u0, v0, u1, v1 = sp; p = lambda x, y, z: T(np.array([x, y, z]))
    if lod == 0:                                                                              # rounded back
        e, k = .24 * t, .20 * t; um, un = u0 + (u1 - u0) * .24, u0 + (u1 - u0) * .76
        q.add(p(0, k, 0), p(e, 0, 0), p(e, 0, h), p(0, k, h), (u0, v0, um, v1)); q.add(p(e, 0, 0), p(t - e, 0, 0), p(t - e, 0, h), p(e, 0, h), (um, v0, un, v1)); q.add(p(t - e, 0, 0), p(t, k, 0), p(t, k, h), p(t - e, 0, h), (un, v0, u1, v1)); f = k
    else: q.add(p(0, 0, 0), p(t, 0, 0), p(t, 0, h), p(0, 0, h), sp); f = 0
    m = .004; q.add(p(m, f + .002, h - .003), p(t - m, f + .002, h - .003), p(t - m, d, h - .003), p(m, d, h - .003), PAGES)
    if sides & 1: q.add(p(0, d, 0), p(0, f, 0), p(0, f, h), p(0, d, h), bd)
    if sides & 2: q.add(p(t, f, 0), p(t, d, 0), p(t, d, h), p(t, f, h), bd)


def row(L_, hmax=.30, d=.17, seed=0, lod=0, fill=1.0, lean=.10):
    """a shelf of books: x 0..L_, stands on z=0, spines look towards -y (front at y=0). sets of equal volumes, gaps, leaning ones"""
    r = RN(seed); q = Q4(); x = .004; B = []
    while x < L_ - .02:
        i = int(r.integers(len(SP))); n = int(r.choice([1, 1, 1, 2, 3, 4, 6], p=[.36, .15, .1, .14, .12, .08, .05])); h = float(np.clip(r.normal(.235, .032), .165, hmax - .02)); k = r.uniform(.86, 1.12)
        if r.random() > fill: x += r.uniform(.05, .30) * (1.4 - fill); continue
        for j in range(n):
            t = SP[i][4] * h / .24 * k; 
            if x + t > L_ - .004: x = L_; break
            B.append([x, t, h * r.uniform(.995, 1.005), d * r.uniform(.86, 1.02), i, 0., r.uniform(0, .007)]); x += t + .0006
        else:
            if r.random() < lean and x < L_ - .16:                                              # a gap, and one that leans on its neighbour
                i = int(r.integers(len(SP))); h2 = min(float(np.clip(r.normal(.225, .03), .16, hmax - .03)), h + .02); t = SP[i][4] * h2 / .24; a = r.uniform(.12, .30); x += h2 * np.sin(a); B.append([x, t, h2, d * .92, i, a, .004]); x += t * np.cos(a) + r.uniform(.004, .05)
    for n, (x, t, h, dp, i, a, o) in enumerate(B):
        near = lambda m: 0 <= m < len(B) and B[m][5] == 0 and a == 0 and B[m][2] > h - .004 and abs(B[m][6] - o) < .004 and (abs(B[m][0] + B[m][1] - x) < .003 if m < n else abs(x + t - B[m][0]) < .003); c, s = np.cos(a), np.sin(a)
        _book(q, lambda v, x=x, c=c, s=s, o=o: np.array([x + v[0] * c - v[2] * s, v[1] + o, v[0] * s + v[2] * c]), t, h, dp, SP[i][:4], BOARD(i), lod, (0 if near(n - 1) else 1) | (0 if near(n + 1) else 2))
    return q.geo("books") if B else None


def lying(q, x, y, z, yaw, r, tilt=0.):
    """one closed book flat on something, 5 faces"""
    i = int(r.integers(len(SP))); h = float(r.uniform(.17, .28)); t = SP[i][4] * h / .24; d = h * r.uniform(.64, .76); u0, v0, u1, v1 = SP[i][:4]; ca, sa = np.cos(yaw), np.sin(yaw); ct, st = np.cos(tilt), np.sin(tilt)
    def p(a, b, c): a -= d / 2; b -= h / 2; a, c = a * ct - c * st, a * st + c * ct; return np.array([x + a * ca - b * sa, y + a * sa + b * ca, z + c + abs(st) * d / 2])
    q.add(p(0, 0, t), p(d, 0, t), p(d, h, t), p(0, h, t), BOARD(i)); q.add(p(0, h, 0), p(0, h, t), p(0, 0, t), p(0, 0, 0), (u0, v0, u1, v1)) if False else None
    P_, U = q.P, q.U; P_.append((p(0, h, 0), p(0, 0, 0), p(0, 0, t), p(0, h, t))); U.append(((u0, v0), (u0, v1), (u1, v1), (u1, v0))); m = .004                  # spine lies along b
    q.add(p(m, 0 + m, 0), p(d - m, m, 0), p(d - m, m, t - .002), p(m, m, t - .002), PAGES); q.add(p(d - m, m, 0), p(d - m, h - m, 0), p(d - m, h - m, t - .002), p(d - m, m, t - .002), PAGES); q.add(p(d - m, h - m, 0), p(m, h - m, 0), p(m, h - m, t - .002), p(d - m, h - m, t - .002), PAGES); return t


def pile(n, seed=0):
    """books on top of each other, origin on the floor"""
    r = RN(seed); q = Q4(); z = 0.
    for i in range(n): z += lying(q, r.normal(0, .010), r.normal(0, .010), z, r.normal(0, .16) + (np.pi if r.random() < .3 else 0) + (np.pi / 2 if r.random() < .12 else 0), r) + .0008
    return q.geo("books")


def spread(q, x, y, z, yaw, r, face=True):
    """a book that fell open: face down like a tent (covers up) or on its back (pages up)"""
    i = int(r.integers(len(SP))); h = float(r.uniform(.18, .28)); w = h * .70; ca, sa = np.cos(yaw), np.sin(yaw); a = r.uniform(.10, .34); p = lambda u, b, c: np.array([x + u * ca - (b - h / 2) * sa, y + u * sa + (b - h / 2) * ca, z + c]); s, c = np.sin(a), np.cos(a); bd = BOARD(i) if face else PAGES; t = SP[i][4] * h / .24 / 2; u0, v0, u1, v1 = SP[i][:4]
    if face:
        top = w * s + .010; q.add(p(-w * c, 0, .004), p(-t, 0, top), p(-t, h, top), p(-w * c, h, .004), bd); q.add(p(t, 0, top), p(w * c, 0, .004), p(w * c, h, .004), p(t, h, top), bd); q.P.append((p(-t, 0, top), p(t, 0, top), p(t, h, top), p(-t, h, top))); q.U.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
        for b, sg in ((0.004, 1), (h - .004, -1)): e = [p(-w * c, b, .002), p(w * c, b, .002), p(t, b, top - .003), p(-t, b, top - .003)]; e = e if sg > 0 else [e[1], e[0], e[3], e[2]]; q.add(*e, PAGES)
    else:
        n = 4; X = np.linspace(0, w, n + 1); Z = .012 + .030 * np.sin(np.linspace(0, np.pi, n + 1)) ** .7 * (1 - .4 * X / w)
        for sg in (1, -1):
            for j in range(n):
                A = [p(sg * X[j], .004, Z[j]), p(sg * X[j + 1], .004, Z[j + 1]), p(sg * X[j + 1], h - .004, Z[j + 1]), p(sg * X[j], h - .004, Z[j])]; u0_, v0_, u1_, v1_ = PRINT[(i + (sg > 0)) % 2]; k0, k1 = u0_ + (u1_ - u0_) * X[j] / w, u0_ + (u1_ - u0_) * X[j + 1] / w
                if sg > 0: q.add(*A, (k0, v0_, k1, v1_))
                else: q.add(A[1], A[0], A[3], A[2], (u0_ + u1_ - k1, v0_, u0_ + u1_ - k0, v1_))
            A = [p(sg * w * 1.03, 0, .004), p(sg * w * 1.03, h, .004), p(0, h, .004), p(0, 0, .004)]; q.add(*(A if sg < 0 else [A[3], A[2], A[1], A[0]]), bd) if False else None


# ---- cases -------------------------------------------------------------------------------------------------------------------------------------------------
_PIL = np.array([[-.070, 0], [-.070, .016], [-.060, .026], [-.050, .026], [-.042, .016], [-.018, .016], [-.010, .008], [.010, .008], [.018, .016], [.042, .016], [.050, .026], [.060, .026], [.070, .016], [.070, 0]])


def post(z0, z1, mat="mahog", cap=True, w=.14):
    """fluted strip in front of the edge between two bays, X centre, front +Z, carved capital"""
    k = w / .14; n = max(1, int((z1 - z0) / .5)); g = [sweep(_PIL * [-k, 1], np.c_[np.zeros(n + 1), np.linspace(z0, z1, n + 1), np.zeros(n + 1)], mat, up=(0, 0, 1))]
    if cap: g += [PH.carve("cap", w + .02, .15, .030, 9, 9, "carve_mahog", base=.012, skirt=.014).mv(0, z1 - .085, .012), rbox(w + .012, .10, .034, .008, mat, "y").mv(0, z0 + .05, .017)]
    return merge(g)


def bookcase(xs, zs, d=.32, seed=0, base=None, mat="mahog", top=.26, lod=0, full=.96, ends=(True, True), posts=True, lean=.10, crown=True, nodoor=(), gaps=None):
    """bays between the x values of xs, shelves at the heights zs (last one = underside of the frieze). base = (height, depth): cupboards below. On a wall: X, Y up, Z out.
    returns (wood, books)"""
    r = RN(seed); g, b = [], []; z0, z1 = zs[0], zs[-1]; x0, x1 = xs[0], xs[-1]; th = .028
    for i, (a, c) in enumerate(zip(xs, xs[1:])):
        a_, c_ = a + .012, c - .012; g += [quad([a_, z0, .004], [c_, z0, .004], [c_, z1, .004], [a_, z1, .004], mat, 2, 2 * len(zs), off=(i * .37, 0)), quad([a_, z0, d], [a_, z0, .004], [a_, z1, .004], [a_, z1, d], mat, 1, 2 * len(zs)).flip(), quad([c_, z0, .004], [c_, z0, d], [c_, z1, d], [c_, z1, .004], mat, 1, 2 * len(zs)).flip()]
        for j, z in enumerate(zs):
            if j < len(zs) - 1:
                g += [quad([a_, z, d], [c_, z, d], [c_, z, .004], [a_, z, .004], mat, 3, 1, off=(j * .31, i * .2)), sweep(np.array([[0, -th], [.007, -th], [.011, -th + .006], [.007, -.010], [.011, -.005], [.009, 0], [0, 0]]), [[a_, z, d], [(a_ + c_) / 2, z, d], [c_, z, d]], mat, up=(0, 1, 0))]
                h = zs[j + 1] - z - .035; W = c_ - a_ - .02; cut = [(0, W)]
                if gaps is not None and r.random() < .20: w = r.uniform(.22, .36); q = r.uniform(0, W - w); q = 0 if q < .12 else W - w if q > W - w - .12 else q; cut = [k for k in ((0, q), (q + w, W)) if k[1] - k[0] > .1]; gaps.append((a_ + .01 + q + w / 2, z, w, h))    # room for a thing between the books
                for q0, q1 in cut:
                    bk = row(q1 - q0, min(h, .36), d - .10, int(r.integers(1 << 30)), lod, full, lean)
                    if bk is not None: b.append(bk.rot("x", -90).mv(a_ + .01 + q0, z, d - .035))
            if j > 0: g.append(quad([a_, z - th, .004], [c_, z - th, .004], [c_, z - th, d], [a_, z - th, d], mat, 3, 1))
    if posts:
        for i, x in enumerate(xs): q = post(z0, z1 + .02, mat).mv(x, 0, d); g.append(q)
    else: g += [quad([x - .012, z0, d + .002], [x + .012, z0, d + .002], [x + .012, z1, d + .002], [x - .012, z1, d + .002], mat, 1, 6) for x in xs]
    for x, e, s in ((x0, ends[0], -1), (x1, ends[1], 1)):
        if e: q = quad([x, z0, 0], [x, z0, d], [x, z1 + top, d], [x, z1 + top, 0], mat, 1, 8); g.append(q if s < 0 else q.flip())
    fr = [[x, z1, d] for x in np.linspace(x0, x1, max(2, int((x1 - x0) / .5) + 1))]
    if crown:                                                                                 # frieze with a moulding on top
        g += [quad([x0, z1 - th, d + .004], [x1, z1 - th, d + .004], [x1, z1 + top - .10, d + .004], [x0, z1 + top - .10, d + .004], mat, max(1, int((x1 - x0) / .4)), 1), sweep(np.array([[.004, top - .13], [.016, top - .125], [.020, top - .112], [.032, top - .098], [.040, top - .070], [.062, top - .046], [.088, top - .030], [.094, top - .022], [.094, top], [0, top]]), fr, mat, up=(0, 1, 0))]
        t = quad([x0, z1 + top, .0], [x1, z1 + top, .0], [x1, z1 + top, d], [x0, z1 + top, d], mat, max(1, int((x1 - x0) / .5)), 1); g.append(t.flip())
    if base:
        H, D = base; g += [quad([x0, H, D], [x1, H, D], [x1, H, 0], [x0, H, 0], mat, max(2, int((x1 - x0) / .4)), 2), sweep(np.array([[-.02, -.036], [.010, -.036], [.014, -.030], [.014, -.022], [.024, -.014], [.024, -.004], [.020, 0], [-.02, 0]]), [[x, H, D] for x, _, _ in fr], mat, up=(0, 1, 0)), sweep(SKIRT[:, :] * [1, .5] + [0, 0], [[x, 0, D] for x, _, _ in fr], mat, up=(0, 1, 0))]
        for i, (a, c) in enumerate(zip(xs, xs[1:])):
            m = (a + c) / 2; q0, q1 = .12, H - .036; g += [flat_(a, q0, a + .08, q1, D, mat), flat_(c - .08, q0, c, q1, D, mat), flat_(a + .08, q1 - .06, c - .08, q1, D, mat, True), flat_(a + .08, q0, c - .08, q0 + .05, D, mat, True), flat_(m - .006, q0 + .05, m + .006, q1 - .06, D - .006, mat)]
            if i in nodoor:                                                                    # these two doors are nodes of their own (cup_door); a dark box behind them
                u0, u1, y0, y1 = a + .08, c - .08, q0 + .05, q1 - .06; g += [quad([u0, y0, .03], [u1, y0, .03], [u1, y1, .03], [u0, y1, .03], mat, 2, 1), quad([u0, y0, D - .02], [u0, y0, .03], [u0, y1, .03], [u0, y1, D - .02], mat, 1, 1).flip(), quad([u1, y0, .03], [u1, y0, D - .02], [u1, y1, D - .02], [u1, y1, .03], mat, 1, 1).flip(), quad([u0, y0, D - .02], [u1, y0, D - .02], [u1, y0, .03], [u0, y0, .03], mat, 2, 1), quad([u0, y1, .03], [u1, y1, .03], [u1, y1, D - .02], [u0, y1, D - .02], mat, 2, 1)]; g = [e for e in g if e is not None]; continue
            for u0, u1, k in ((a + .083, m - .003, 1), (m + .003, c - .083, -1)):
                w = u1 - u0; y0, y1 = q0 + .053, q1 - .063; s = .062; g += [flat_(u0, y0, u0 + s, y1, D + .006, mat), flat_(u1 - s, y0, u1, y1, D + .006, mat), flat_(u0 + s, y0, u1 - s, y0 + s, D + .006, mat, True), flat_(u0 + s, y1 - s, u1 - s, y1, D + .006, mat, True), raised_panel(u0 + s, y0 + s, u1 - s, y1 - s, mat, D + .006, off=(i * .3, k * .2)), lathe([[.006, 0], [.005, .010], [.012, .018], [.014, .026], [.009, .032], [0, .034]], 10, "brass").mv(u1 - .030 if k > 0 else u0 + .030, (y0 + y1) / 2 + .10, D + .006)]
        for x, e, s in ((x0, ends[0], -1), (x1, ends[1], 1)):
            if e: q = quad([x, 0, 0], [x, 0, D], [x, H, D], [x, H, 0], mat, 1, 2); g.append(q if s < 0 else q.flip())
    return merge(g), (merge(b) if b else None)


def cup_door(w, h, mat="mahog", knob=1, th=.022):
    """leaf of a base cupboard: hinge edge at X=0, Y 0..h, front +Z at 0; knob at the far side. knob=-1: hinge on the right (X runs to -w)"""
    s = .062; g = [flat_(0, 0, s, h, 0, mat), flat_(w - s, 0, w, h, 0, mat), flat_(s, 0, w - s, s, 0, mat, True), flat_(s, h - s, w - s, h, 0, mat, True), raised_panel(s, s, w - s, h - s, mat, 0, off=(.2, .4)), quad([w, 0, -th], [0, 0, -th], [0, h, -th], [w, h, -th], mat), lathe([[.006, 0], [.005, .010], [.012, .018], [.014, .026], [.009, .032], [0, .034]], 10, "brass").mv(w - .030, h / 2 + .10, 0)]
    for a, b in (((0, 0), (w, 0)), ((w, 0), (w, h)), ((w, h), (0, h)), ((0, h), (0, 0))): g.append(quad([*a, -th], [*b, -th], [*b, 0], [*a, 0], mat))
    g = merge(g)
    if knob < 0: g.V[:, 0] *= -1; g.F = np.asarray(g.F)[:, ::-1]
    return g


def wheel(R_=.80, n=12, chain=1.6, seed=0, mat="iron"):
    """iron wheel with candles on four chains; origin on the ceiling. returns (geometry, flames)"""
    r = RN(seed); a = np.linspace(0, 2 * np.pi, 49); ring = lambda q, z: np.c_[q * np.cos(a), q * np.sin(a), np.full(49, z)]; z0 = -chain; band = np.array([[-.007, -.035], [.007, -.035], [.010, -.028], [.010, .028], [.007, .035], [-.007, .035]]); g = [sweep(band, ring(R_, z0)[:-1], mat, up=(0, 0, 1), closed=True, close_prof=True), sweep(band * [1, .6], ring(R_ * .42, z0)[:-1:2], mat, up=(0, 0, 1), closed=True, close_prof=True)]; fl = []
    for k in range(4): c, s = np.cos(k * np.pi / 4), np.sin(k * np.pi / 4); g.append(tube([[-R_ * c, -R_ * s, z0], [R_ * c, R_ * s, z0]], .010, 6, mat, caps=False))
    g += [lathe([[0, -.10], [.022, -.085], [.034, -.055], [.022, -.025], [.050, -.012], [.050, .012], [.022, .028], [.018, .12], [.030, .14], [0, .16]], 14, mat).mv(0, 0, z0), lathe([[.085, 0], [.085, -.012], [.055, -.034], [.022, -.050], [0, -.055]], 16, mat).flip()]
    for k in range(4):
        c, s = np.cos(k * np.pi / 2 + np.pi / 4), np.sin(k * np.pi / 2 + np.pi / 4); p, q = np.array([R_ * c, R_ * s, z0 + .03]), np.array([.02 * c, .02 * s, z0 + chain * .62]); m = int(np.linalg.norm(q - p) / .060); d = (q - p) / np.linalg.norm(q - p); e = np.cross(d, [0, 0, 1.]); e /= np.linalg.norm(e); f = np.cross(d, e); t = np.linspace(0, 2 * np.pi, 7)[:-1]
        for i in range(m): o = p + (q - p) * (i + .5) / m; v = e if i % 2 else f; g.append(tube(np.outer(np.cos(t), d) * .038 + np.outer(np.sin(t), v) * .014 + o, .0038, 3, mat, closed=True, caps=False))
    for i in range(int(chain * .38 / .06)): o = z0 + chain * .62 + .03 + i * .06; t = np.linspace(0, 2 * np.pi, 7); v = np.stack([.014 * np.sin(t), 0 * t, .038 * np.cos(t)], -1); v = v if i % 2 else v[:, [1, 0, 2]]; g.append(tube(v + [0, 0, o], .0038, 4, mat, caps=False))
    for k in range(n):
        t = 2 * np.pi * k / n; x, y = R_ * np.cos(t), R_ * np.sin(t); h = r.uniform(.09, .16); g += [lathe([[.006, 0], [.014, .012], [.048, .024], [.052, .034], [.046, .033], [.018, .028], [.018, .052], [0, .052]], 12, mat).mv(x, y, z0 + .030), PH.candle(h, .0145, seed * 31 + k, 7).mv(x, y, z0 + .080)]; fl.append([x, y, z0 + .080 + h + .020])
        q = t + np.pi / n; c, s = np.cos(q), np.sin(q); g.append(tube([[R_ * c, R_ * s, z0 - .03], [R_ * c * 1.04, R_ * s * 1.04, z0 - .075], [R_ * c * 1.0, R_ * s * 1.0, z0 - .105], [R_ * c * .97, R_ * s * .97, z0 - .08]], .0055, 5, mat))
    return merge(g), fl


def shelf_lamp(seed=0):
    """brass swan neck lamp with a small shade over a bookcase. Wall frame: foot at the origin, light at (0, .075, .30)"""
    return merge([lathe([[.030, 0], [.030, .006], [.018, .012], [.010, .016], [.008, .020]], 14, "brass"), tube(catmull([[0, 0, .018], [0, .02, .10], [0, .10, .20], [0, .125, .28], [0, .10, .30]], 5), .0062, 7, "brass"), lathe([[.012, .118], [.022, .112], [.040, .080], [.052, .062], [.050, .061], [.038, .078], [.020, .108], [0, .110]], 16, "brass").rot("x", -90).mv(0, 0, .30), lathe([[0, .066], [.012, .070], [.016, .084], [.010, .100], [0, .102]], 10, "bulb0").rot("x", -90).mv(0, 0, .30)])


def stringer(n, run, rise, z0=0., mat="mahog", foot=0., sheet=True):
    """closed side of a flight on a Wall: X along the run, Y up, Z out"""
    g = [];
    for i in range(n - 1 if sheet else 0): a, b, t = i * run, (i + 1) * run, z0 + (i + 1) * rise; g.append(quad([a, foot, 0], [b, foot, 0], [b, t, 0], [a, t, 0], mat, 1, max(1, int((t - foot) / .35))))
    p = [[-.02, z0 + rise * .55 - .10, 0], [(n - 1) * run, z0 + rise * (n - .45) - .10, 0]]; q = [[a, b, 0] for a, b in zip(np.linspace(p[0][0], p[1][0], 8), np.linspace(p[0][1], p[1][1], 8))]
    g.append(sweep(np.array([[0, -.115], [.014, -.110], [.018, -.095], [.018, .070], [.028, .080], [.030, .095], [.020, .105], [0, .108]]), q, mat, up=(0, 1, 0))); return merge(g)


def flat_(x0, y0, x1, y1, z, mat, wide=False):
    q = quad([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], mat); q.UV = (q.V[:, [1, 0]] if wide else q.V[:, :2]) / TILE.get(mat, 1.) + [x0 * 1.7 % 1, y0 * 2.3 % 1]; return q


# ---- stairs, rails -------------------------------------------------------------------------------------------------------------------------------------------
def flight(n, w, run, rise, mat="oak_dark", runner=0.0, z0=0., nose=.022, riser=None, deep=0.):
    """n risers going up towards +y, first riser at y=0, x -w/2..w/2; the last tread is the landing's edge (not made). runner = width of the carpet"""
    g, c, br = [], [], []; h = w / 2; riser = riser or mat
    for i in range(n):
        y, z = i * run, z0 + i * rise; g.append(quad([-h, y, z], [h, y, z], [h, y, z + rise - .03], [-h, y, z + rise - .03], riser, 6, 1, off=(i * .27, 0)))
        if i < n - 1:
            t = run + nose; g += [quad([-h, y - nose, z + rise], [h, y - nose, z + rise], [h, y + run, z + rise], [-h, y + run, z + rise], mat, 8, 2, off=(i * .41, 0)), sweep(np.array([[0, -.030], [.004, -.030], [.010, -.022], [.010, -.008], [.004, 0], [0, 0]]) + [nose - .010, 0], [[x, y, z + rise] for x in np.linspace(-h, h, 7)], mat, up=(0, 0, 1))]
        else: g.append(sweep(np.array([[0, -.030], [.004, -.030], [.010, -.022], [.010, -.008], [.004, 0], [-.04, 0]]) + [nose - .010, 0], [[x, y, z + rise] for x in np.linspace(-h, h, 7)], mat, up=(0, 0, 1)))
    if runner:
        path = []
        for i in range(n):
            y, z = i * run, z0 + i * rise; path += [(y - .006, z + .004), (y - .006, z + rise - .034), (y - nose - .007, z + rise - .020), (y - nose - .004, z + rise + .006)]
            if i < n - 1: path.append((y + run - .006, z + rise + .006)); br.append(tube([[-runner / 2 - .03, y + run - .012, z + rise + .016], [runner / 2 + .03, y + run - .012, z + rise + .016]], .006, 7, "brass"))
        q = np.array(path); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; X = np.linspace(-runner / 2, runner / 2, 7); V = np.stack([np.stack([np.full(len(q), x), q[:, 0], q[:, 1]], -1) for x in X], 0); U = np.stack([np.stack([np.full(len(q), (x / runner + .5)), s / 1.5], -1) for x in X], 0); c.append(Geo(V, grid_faces(7, len(q)), U, "runner", 50).flip())
    return merge(g), c[0] if c else None, merge(br) if br else None


def front_up(g):
    """turn single sheets so that they face up or towards -y"""
    return g


def _scroll(n=15, turns=1.05):
    """Euler spiral: an S with two rolled ends, unit height, centred"""
    t = np.linspace(-1, 1, 241); th = np.pi * 2 * turns * t * np.abs(t) ** .9; p = np.cumsum(np.stack([np.cos(th), np.sin(th)], -1), 0) / 241; i = np.unique(np.round((np.sign(np.linspace(-1, 1, n)) * np.abs(np.linspace(-1, 1, n)) ** .72 + 1) * 120).astype(int)); p = p[i]; p -= (p.max(0) + p.min(0)) / 2
    e = p[len(p) * 3 // 4:].mean(0) - p[:len(p) // 4].mean(0); a = np.arctan2(e[0], e[1]); c, s = np.cos(a), np.sin(a); p = p @ np.array([[c, s], [-s, c]]); p -= (p.max(0) + p.min(0)) / 2; return p / np.ptp(p[:, 1])


def balustrade(path, h=.98, mat="iron", rail="mahog", step=.62, foot=True):
    """wrought iron between a wooden hand rail and a bar on the floor, follows a line in space: two scrolls back to back in every field"""
    p = np.asarray(path, float); g, w = [], []; up = np.array([0, 0, 1.]); sc = _scroll(); sw_ = np.ptp(sc[:, 0])
    for a, b in zip(p, p[1:]):
        L_ = np.linalg.norm((b - a)[:2]); n = max(1, int(round(L_ / step))); at = lambda t, z: a + (b - a) * t + up * z; q = L_ / n; lo, hi = .06, h - .10
        for z, r in ((lo, .008), (hi, .007)): g.append(tube([at(t, z) for t in np.linspace(0, 1, 2 + int(L_ / .8))], r, 4, mat, caps=False))
        for i in range(n + 1): t = i / n; g.append(tube([at(t, 0), at(t, h * .5), at(t, h - .02)], .0085, 5, mat, caps=False)); g.append(lathe([[.0085, 0], [.020, .010], [.020, .020], [.0085, .030]], 7, mat).mv(*at(t, h * .5 - .015)))
        for i in range(n):
            c = (i + .5) / n; hh = hi - lo - .02; k = min(hh, .42 * q / sw_ * 1.0) if sw_ * hh > .42 * q else hh; X = sc[:, 0] * min(hh, .42 * q / sw_); Z = sc[:, 1] * hh
            for m in (1, -1): g.append(tube([at(c + m * (x + .235 * q) / L_, (lo + hi) / 2 + z) for x, z in zip(X, Z)], .0056, 4, mat, caps=False))
            g.append(lathe([[0, 0], [.014, .005], [.020, .018], [.014, .031], [0, .036]], 7, "gilt").mv(*at(c, (lo + hi) / 2 - .018)))
        w.append(sweep(np.array([[-.030, 0], [-.034, .012], [-.030, .030], [-.016, .045], [.016, .045], [.030, .030], [.034, .012], [.030, 0]])[::-1], [at(t, h - .03) for t in np.linspace(0, 1, 2 + int(L_ / .5))], rail, up=(0, 0, 1), caps=True))
    return merge(g), merge(w)


def newel(h=1.25, mat="mahog", ball=True):
    """square post with a turned top"""
    g = [rbox(.13, .13, h * .82, .010, mat, "z").mv(0, 0, h * .41), rbox(.16, .16, .16, .012, mat, "z").mv(0, 0, .08), rbox(.155, .155, .03, .008, mat, "x").mv(0, 0, h * .82 + .015)]
    g += [PH.carve("cap", .10, .30, .012, 8, 12, "carve_mahog", base=.002, skirt=.004).rot("x", 90).mv(0, -.065, h * .52).rot("z", 90 * k) for k in range(4)]
    if ball: a = np.linspace(-np.pi / 2, np.pi / 2, 9); g.append(lathe(np.r_[[[.055, 0], [.060, .012], [.030, .024], [.026, .036]], np.stack([.066 * np.cos(a[1:]), .036 + .066 + .066 * np.sin(a[1:])], -1)], 16, mat).mv(0, 0, h * .82 + .03))
    return merge(g)


def iron_column(h, r=.055, gold=True):
    """cast iron column, gilt leaf capital"""
    return merge([lathe([[r * 2.1, 0], [r * 2.1, .05], [r * 1.8, .06], [r * 1.9, .09], [r * 1.35, .12], [r * 1.35, .55], [r * 1.5, .57], [r * 1.5, .60], [r * 1.1, .63], [r, .9], [r * .86, h * .75], [r * .84, h - .42], [r * 1.15, h - .40], [r * 1.15, h - .37], [r * .84, h - .35]], 14, "iron"), lathe([[r * .84, h - .35], [r * 1.0, h - .30], [r * 1.7, h - .16], [r * 2.3, h - .09], [r * 2.0, h - .085]], 14, "gilt" if gold else "iron"), rbox(r * 5, r * 5, .085, .010, "iron", "x").mv(0, 0, h - .0425)] + [PH.carve("plate", .085, .22, .022, 5, 8, "carve_gold", base=.002, skirt=.004).rot("x", 78).mv(0, -r * 1.25, h - .22).rot("z", 60 * k) for k in range(6 if gold else 0)])


def coffer(x0, x1, y0, y1, z, nx, ny, mat="mahog", field=None, bw=.18, bd=.22, boss=True):
    """light coffered ceiling (about 260 triangles a field): beams, a moulding round every field, paper or boards, a gilt boss. returns list of Geo"""
    g = []; dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; zb = z - bd; prof = np.array([[0, 0], [.012, .006], [.018, .030], [.034, .040], [.050, .085], [.066, .095], [.070, .130], [.092, bd - .02], [.096, bd]])
    for i in range(nx):
        for j in range(ny):
            a, b, c, d = x0 + i * dx + bw / 2, x0 + (i + 1) * dx - bw / 2, y0 + j * dy + bw / 2, y0 + (j + 1) * dy - bw / 2; p = np.array([[a, c, zb], [b, c, zb], [b, d, zb], [a, d, zb]]); p2 = np.concatenate([np.linspace(p[k], p[(k + 1) % 4], 4)[:-1] for k in range(4)]); g.append(sweep(prof * [-1, 1], p2, mat, up=(0, 0, 1), closed=True).flip()); e = .094; q = quad([b - e, c + e, z], [a + e, c + e, z], [a + e, d - e, z], [b - e, d - e, z], field or mat, 3, 3, off=(i * .37, j * .71))
            if field: q.UV = (q.V[:, :2] * [-1, 1]) / TILE[field]
            g.append(q)
            if boss: g.append(lathe([[.17, 0], [.165, .012], [.13, .016], [.115, .010], [.09, .014], [.05, .034], [.018, .060], [0, .064]], 18, "gilt").rot("x", 180).mv((a + b) / 2, (c + d) / 2, z - .001))
    for i in range(nx + 1):
        x = x0 + i * dx; w = bw if 0 < i < nx else bw / 2; xc = x + (0 if 0 < i < nx else (bw / 4 if i == 0 else -bw / 4)); g.append(quad([xc + w / 2, y0, zb], [xc - w / 2, y0, zb], [xc - w / 2, y1, zb], [xc + w / 2, y1, zb], mat, 1, max(1, int((y1 - y0) / .5)), off=(i * .3, 0)))
    for j in range(ny + 1):
        y = y0 + j * dy; w = bw if 0 < j < ny else bw / 2; yc = y + (0 if 0 < j < ny else (bw / 4 if j == 0 else -bw / 4))
        for i in range(nx): xa, xb = x0 + i * dx + bw / 2, x0 + (i + 1) * dx - bw / 2; q = quad([xa, yc - w / 2, zb], [xa, yc + w / 2, zb], [xb, yc + w / 2, zb], [xb, yc - w / 2, zb], mat, 1, max(1, int((xb - xa) / .5)), off=(0, j * .3)); g.append(q)
    return g


def chimney(w=1.90, h=1.30, op=(1.06, .92), d=.24, mat="marble_top", carved="carve_white", deep=.42, fire=True, seed=0):
    """chimney piece with a grate: X centre on the wall, stands on Y=0, front +Z. op = opening (width, height). returns (stone, inside, iron and logs)"""
    ow, oh = op; hw = w / 2; jw = hw - ow / 2; s = [];
    for k in (-1, 1):
        c = k * (ow / 2 + jw / 2); s += [rbox(jw - .02, oh + .02, d - .04, .010, mat, "y").mv(c, (oh + .02) / 2, (d - .04) / 2), rbox(jw + .03, .16, d + .01, .012, mat, "x").mv(c, .08, (d + .01) / 2), PH.carve("plate", jw * .62, oh * .56, .030, 12, 22, carved, base=.004, skirt=.006).mv(c, oh * .52, d - .042), rbox(jw + .02, .04, d - .005, .010, mat, "x").mv(c, oh - .02, (d - .005) / 2)]
    s += [rbox(w - .04, h - oh - .09, d - .03, .010, mat, "x").mv(0, oh + (h - oh - .09) / 2, (d - .03) / 2), PH.carve("rin", w * .80, (h - oh - .09) * .78, .034, 60, 14, carved, base=.004, skirt=.006).mv(0, oh + (h - oh - .09) / 2, d - .032)]
    top = np.array([[-.02, 0], [.010, .004], [.020, .018], [.040, .030], [.060, .038], [.066, .048], [.066, .076], [.058, .086], [-.02, .090]]); p = [[hw, h - .09, 0], [hw, h - .09, d], [hw * .5, h - .09, d], [0, h - .09, d], [-hw * .5, h - .09, d], [-hw, h - .09, d], [-hw, h - .09, 0]]; s += [sweep(top, p[::-1], mat, up=(0, 1, 0)), quad([-hw - .05, h, d + .05], [hw + .05, h, d + .05], [hw + .05, h, 0], [-hw - .05, h, 0], mat, 6, 1)]
    x0, x1, xi0, xi1 = -ow / 2, ow / 2, -ow / 2 + .14, ow / 2 - .14; I = "bricks"; i_ = [quad([xi0, 0, -deep], [xi1, 0, -deep], [xi1, oh + .2, -deep], [xi0, oh + .2, -deep], I, 3, 4), quad([x0, 0, .02], [xi0, 0, -deep], [xi0, oh + .2, -deep], [x0, oh + .2, .02], I, 2, 4), quad([xi1, 0, -deep], [x1, 0, .02], [x1, oh + .2, .02], [xi1, oh + .2, -deep], I, 2, 4), quad([x0, .003, d], [x1, .003, d], [xi1, .003, -deep], [xi0, .003, -deep], "slab", 3, 3), quad([x0, oh + .2, .02], [x1, oh + .2, .02], [xi1, oh + .2, -deep], [xi0, oh + .2, -deep], "black", 1, 1).flip(), quad([x0, oh, .02], [x1, oh, .02], [x1, oh + .2, .02], [x0, oh + .2, .02], "black", 1, 1).flip()]
    for k in (-1, 1): q = quad([k * ow / 2, 0, .02], [k * ow / 2, 0, d - .04], [k * ow / 2, oh, d - .04], [k * ow / 2, oh, .02], mat, 1, 3); i_.append(q if k < 0 else q.flip())
    i_.append(quad([x0, oh, .02], [x0, oh, d - .04], [x1, oh, d - .04], [x1, oh, .02], mat, 1, 3)); g = []; r = RN(seed); gw = ow * .62
    for x in np.linspace(-gw / 2, gw / 2, 11): g.append(tube([[x, .10, -.02], [x, .16, -.01], [x, .27, .0]], .006, 6, "iron"))
    g += [tube([[-gw / 2 - .02, y, z], [gw / 2 + .02, y, z]], .009, 7, "iron") for y, z in ((.10, -.02), (.27, 0), (.19, -.006))]; g += [tube([[x, .10, z] for z in (-.02, -.30)], .008, 6, "iron") for x in np.linspace(-gw / 2, gw / 2, 9)]
    for k in (-1, 1): g.append(lathe([[.035, 0], [.040, .02], [.016, .04], [.012, .12], [.026, .16], [.012, .20], [.012, .34], [.030, .39], [.034, .42], [.026, .45], [0, .465]], 14, "brass").rot("x", -90).mv(k * (gw / 2 + .07), 0, .07))
    if fire: g += [SM.log(.38 + .05 * i, .040 + .006 * (i % 2), seed + i).rot("z", r.uniform(-25, 25) + 0).rot("x", -90).mv(r.uniform(-.05, .05), .15 + .055 * (i // 2), -.10 - .09 * (i % 2)) for i in range(5)]
    return merge(s), merge(i_), merge(g)


def table(L_, W, H=.76, mat="mahog", legs=2, th=.045, leaf=0):
    """long table, long side along x. legs = pairs of turned legs"""
    prof = np.array([[-.02, 0], [0, 0], [.008, .004], [.012, .014], [.020, .022], [.022, .032], [.018, .042], [0, .045], [-.02, .045]]); a, b = L_ / 2 - .022, W / 2 - .022; c = [[-a, -b, H - th], [a, -b, H - th], [a, b, H - th], [-a, b, H - th]]; p = np.concatenate([np.linspace(c[k], c[(k + 1) % 4], 2 + int(np.linalg.norm(np.subtract(c[(k + 1) % 4], c[k])) / .35))[:-1] for k in range(4)])
    g = [sweep(prof, p, mat, up=(0, 0, 1), closed=True), quad([-a, -b, H], [a, -b, H], [a, b, H], [-a, b, H], mat, max(2, int(L_ / .25)), max(2, int(W / .25)))]; g[-1].UV = g[-1].UV[:, ::-1].copy(); e = .12
    for s in (-1, 1): g += [rbox(L_ - 2 * e, .024, .11, .004, mat, "x").mv(0, s * (W / 2 - e), H - th - .055), rbox(.024, W - 2 * e, .11, .004, mat, "y").mv(s * (L_ / 2 - e), 0, H - th - .055)]
    for x in np.linspace(-L_ / 2 + e, L_ / 2 - e, legs):
        for s in (-1, 1): h = H - th; g.append(lathe([[.030, 0], [.036, .012], [.040, .040], [.030, .070], [.020, .085], [.032, .110], [.044, .20], [.050, .34], [.044, .46], [.026, .52], [.046, .545], [.046, .56], [.026, .58], [.034, .60], [.052, .62], [.052, h]] if h > .64 else [[.03, 0], [.05, h]], 18, mat).mv(x, s * (W / 2 - e), 0))
    return merge(g)


def ladder(h=3.0, w=.42, mat="oak_h", lean=.13):
    """library ladder: foot at the origin with brass wheels, top hooks reach a rail at height h - .08, leans towards +y"""
    g = []
    for s in (-1, 1): g += [tube([[s * w / 2, 0, .05], [s * w / 2, h * lean, h]], .021, 9, mat), lathe([[.006, 0], [.042, .004], [.045, .012], [.045, .022], [.042, .030], [.006, .034]], 16, "brass").rot("y", 90).mv(s * w / 2 - .017, 0, .045), tube(catmull([[s * w / 2, h * lean - .01, h - .10], [s * w / 2, h * lean + .05, h - .02], [s * w / 2, h * lean + .10, h - .03], [s * w / 2, h * lean + .11, h - .08]], 5), .009, 7, "brass")]
    for z in np.arange(.32, h - .1, .285): y = z * lean; g.append(rbox(w - .02, .075, .024, .005, mat, "x").rot("x", 0).mv(0, y, z)); g.append(tube([[-w / 2, y - .02, z], [w / 2, y - .02, z]], .012, 6, mat))
    return merge(g)


def roof_light(x0, x1, y0, y1, z, up=.62, n=(3, 6), mat="paintwood", iron="iron"):
    """opening in the ceiling with a glazed roof: panelled well, iron bars, glass. returns (well, bars, glass)"""
    g = [sweep(np.array([[0, 0], [.03, .004], [.05, .02], [.055, .05], [.03, .07], [.0, .08]]), [[x0, y0, z], [x0, y1, z], [x1, y1, z], [x1, y0, z]], mat, up=(0, 0, 1), closed=True)]
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))): q = quad([*b, z], [*a, z], [*a, z + up], [*b, z + up], mat, max(2, int(np.hypot(b[0] - a[0], b[1] - a[1]) / .6)), 1); g.append(q)
    rg = .55; cx = (x0 + x1) / 2; bars, glass = [], []
    for y in np.linspace(y0, y1, n[1] + 1): bars.append(tube([[x0, y, z + up], [cx, y, z + up + rg], [x1, y, z + up]], .016, 6, iron))
    for t in np.linspace(0, 1, n[0] + 1):
        for s in (-1, 1): x = cx + s * (1 - t) * (x1 - x0) / 2; bars.append(tube([[x, y0, z + up + rg * t], [x, y1, z + up + rg * t]], .016 if t in (0., 1.) else .011, 6, iron))
    for s, xa in ((-1, x0), (1, x1)): q = quad([xa, y0, z + up + .01], [cx, y0, z + up + rg + .01], [cx, y1, z + up + rg + .01], [xa, y1, z + up + .01], "glass", 1, 6); glass.append(q if s > 0 else q.flip())
    for y, s in ((y0, 1), (y1, -1)): q = Geo([[x0, y, z + up], [x1, y, z + up], [cx, y, z + up + rg]], [[0, 1, 2]], [[0, 0], [1, 0], [.5, 1]], mat); g.append(q if s < 0 else q.flip())
    return merge(g), merge(bars), merge(glass)


def arched_window(x0, x1, z0, spring, n=(4, 7), t=.05, mat="paintwood", deep=.30, casing=True, board=True):
    """tall window with a round head on a wall: X, Y up, Z out; glass at Z = -deep. returns (wood, glass, opening outline)"""
    c, r = (x0 + x1) / 2, (x1 - x0) / 2; arc = lambda rr, k=18: [[c + rr * np.cos(a), spring + rr * np.sin(a)] for a in np.linspace(0, np.pi, k + 1)]; out = [[x1, z0]] + arc(r) + [[x0, z0]]; g = []; P3 = lambda q, z: np.c_[np.array(q), np.full(len(q), z)]
    g.append(sweep(np.array([[0, -deep], [0, -deep * .5], [0, 0]]) * [1, 1], P3(out, 0), mat, up=(0, 0, 1)))                                                      # reveal
    if casing: g.append(sweep(CASING * [1, 1], P3(out, 0), mat, up=(0, 0, 1)))
    if board: g += [rbox(x1 - x0 + .30, .035, deep + .08, .008, mat, "x").mv(c, z0 - .0175, -deep / 2 + .04 + .02)]
    zf = -deep + .02; fr = [[x1 - t / 2, z0]] + arc(r - t / 2) + [[x0 + t / 2, z0]]; g += [tube(P3(fr, zf), t / 2, 6, mat), tube([[x0, z0 + t / 2, zf], [x1, z0 + t / 2, zf]], t / 2, 6, mat), tube([[x0, spring, zf], [x1, spring, zf]], t / 2, 6, mat)]
    for i in range(1, n[0]): x = x0 + (x1 - x0) * i / n[0]; g.append(tube([[x, z0, zf], [x, spring, zf]], .022 if i * 2 == n[0] else .013, 6, mat))
    for j in range(1, n[1]): z = z0 + (spring - z0) * j / n[1]; g.append(tube([[x0, z, zf], [x1, z, zf]], .013, 6, mat))
    for a in np.linspace(0, np.pi, 2 * n[0] - 1)[1:-1]: g.append(tube([[c + r * .34 * np.cos(a), spring + r * .34 * np.sin(a), zf], [c + (r - .01) * np.cos(a), spring + (r - .01) * np.sin(a), zf]], .012, 6, mat))
    g.append(tube(P3(arc(r * .34), zf), .014, 6, mat)); gl = [quad([x0, z0, zf - .01], [x1, z0, zf - .01], [x1, spring, zf - .01], [x0, spring, zf - .01], "glass", 4, 6)]; a = np.linspace(0, np.pi, 19); V = np.r_[[[c, spring, zf - .01]], np.c_[c + r * np.cos(a), spring + r * np.sin(a), np.full(19, zf - .01)]]; gl.append(Geo(V, [[0, i, i + 1] for i in range(1, 19)], V[:, :2], "glass")); return merge(g), merge(gl), out[:-1][::-1] if False else out


def wall_arch(L, z0, z1, x0, x1, b, spring, mat, uvt=None):
    """wall field X 0..L, z0..z1 with one opening that has a round head (foot at b)"""
    c, r = (x0 + x1) / 2, (x1 - x0) / 2; n = 18; T = uvt or TILE.get(mat.split("+")[0], 1.); gs = []
    for xa, xb, ya, yb in ((0, x0, z0, z1), (x1, L, z0, z1), (x0, x1, z0, b)):
        if xb - xa > 1e-3 and yb - ya > 1e-3: gs.append(quad([xa, ya, 0], [xb, ya, 0], [xb, yb, 0], [xa, yb, 0], mat, max(1, int((xb - xa) / 1.)), max(1, int((yb - ya) / 1.))))
    a = np.linspace(np.pi, 0, n + 1); lo = np.c_[c + r * np.cos(a), spring + r * np.sin(a)]; V = np.r_[np.c_[lo, np.zeros(n + 1)], np.c_[lo[:, 0], np.full(n + 1, z1), np.zeros(n + 1)]]; F = [];
    for i in range(n): F += [[i, i + 1, n + 2 + i], [i, n + 2 + i, n + 1 + i]]
    gs.append(Geo(V, F, V[:, :2], mat)); g = merge(gs); g.UV = g.V[:, :2] / T; return g
