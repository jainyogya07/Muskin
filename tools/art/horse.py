"""python tools/art/horse.py OUTDIR [--quick]   a carved fairground horse that has got off its pole: 1.9 m from nose to tail, 1.9 m at the ears -> horse.glb (skinned, 27 bones)
Looks along +y, its own left is -x, hooves on z = 0. COLOR_0: r = number of the paint (/16, the actor has the palette), g = extra wear, b = 0, a = ambient occlusion.
still(pose) gives the same horse as dead wood in a pose, for the ride and for the deck of the big Carousel: [(Geo, paint number)]"""
import sys, os, time, pickle
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
import room as RM
from story import smin, ball, cone, pipe, surf
from playground import cut

A = lambda *q: np.array(q, float); mm = np.linalg.norm; RN = np.random.default_rng; unit = lambda q: np.asarray(q, float) / (mm(q) + 1e-12)
BARE, COAT, HOOF, MANE, CLOTH, CLOTH2, SADDLE, GOLD, RED, TOOTH, BLACK, EYE, WHITE, GEM = range(14)
smax = lambda a, b, k: -smin(-a, -b, k)
S_ = lambda G: np.stack([np.abs(G[..., 0]), G[..., 1], G[..., 2]], -1)
QUICK = "--quick" in sys.argv

# ---- bones: name, parent, head, tail, reach of its flesh -----------------------------------------------------------------------------------------------------
BN = [("root", None, (0, 0, 0), (0, 0, .1), 0), ("body", "root", (0, 0, 1.06), (0, .14, 1.06), .23), ("chest", "body", (0, .16, 1.08), (0, .46, 1.08), .22), ("neck1", "chest", (0, .42, 1.16), (0, .58, 1.40), .17), ("neck2", "neck1", (0, .58, 1.40), (0, .73, 1.70), .12), ("head", "neck2", (0, .76, 1.775), (0, 1.15, 1.49), .095), ("jaw", "head", (0, .845, 1.655), (0, 1.10, 1.385), .05),
      ("hip", "body", (0, -.16, 1.10), (0, -.56, 1.10), .22), ("tail1", "hip", (0, -.645, 1.17), (0, -.90, 1.13), .07), ("tail2", "tail1", (0, -.90, 1.13), (0, -.98, .80), .09), ("tail3", "tail2", (0, -.98, .80), (0, -1.12, .40), .08)]
for s, x in (("L", -1), ("R", 1)):
    BN += [(f"fS{s}", "chest", (x * .10, .31, 1.16), (x * .130, .36, .82), .12), (f"fA{s}", f"fS{s}", (x * .130, .36, .80), (x * .135, .40, .47), .058), (f"fB{s}", f"fA{s}", (x * .135, .40, .47), (x * .135, .385, .195), .036), (f"fC{s}", f"fB{s}", (x * .135, .385, .195), (x * .135, .445, .0), .045)]
    BN += [(f"hT{s}", "hip", (x * .115, -.42, 1.04), (x * .145, -.34, .80), .15), (f"hA{s}", f"hT{s}", (x * .145, -.34, .80), (x * .140, -.60, .53), .075), (f"hB{s}", f"hA{s}", (x * .140, -.60, .53), (x * .140, -.565, .20), .040), (f"hC{s}", f"hB{s}", (x * .140, -.565, .20), (x * .140, -.505, .0), .045)]
NAMES = [b[0] for b in BN]; BI = {n: i for i, n in enumerate(NAMES)}; PAR = [-1 if b[1] is None else NAMES.index(b[1]) for b in BN]; HEAD = np.array([b[2] for b in BN], float); TAIL = np.array([b[3] for b in BN], float); REACH = np.array([b[4] for b in BN])


def weigh(P, only=None):
    """flesh follows the nearest bones; a leg never pulls at the other side"""
    P = np.asarray(P, float); D = np.full((len(P), len(BN)), 1e3)
    for i, (n, *_r) in enumerate(BN):
        if REACH[i] == 0 or (only and n not in only): continue
        d = cone(P, HEAD[i], TAIL[i], 0, 0) / REACH[i]
        if n[-1] in "LR" and n[0] in "fh" and n not in ("hip", "head"): d = d + np.clip(.05 - P[:, 0] * (1 if n[-1] == "R" else -1), 0, 1) * 9 + (np.clip(P[:, 2] - 1.02, 0, 1) * 7 if n[1] in "ST" else 0)
        if n == "jaw": d = d + 50
        if n.startswith("tail"): d = d + np.clip(P[:, 1] + .66, 0, 1) * 60
        D[:, i] = d
    k = D - D.min(1, keepdims=True); w = np.exp(-(k * 3.1) ** 1.5); t = np.argsort(-w, 1)[:, :4]; v = np.take_along_axis(w, t, 1); v[v < .03] = 0; v /= v.sum(1, keepdims=True); return t, v


# ---- the carving --------------------------------------------------------------------------------------------------------------------------------------------
NECK = catmull([[0, .36, 1.10], [0, .53, 1.34], [0, .655, 1.57], [0, .745, 1.735]], 4); NR = np.interp(np.linspace(0, 1, len(NECK)), [0, .33, .66, 1], [.225, .168, .128, .108])
def barrel(G):
    s = S_(G); d = ball(G, (0, .0, 1.035), .232, (.86, 2.0, 1.0)); d = smin(d, ball(G, (0, .37, 1.03), .232, (.84, .98, 1.08)), .08); d = smin(d, ball(s, (.095, .335, 1.02), .155, (.66, .95, 1.42)), .05); d = smin(d, ball(G, (0, -.42, 1.085), .232, (.90, 1.14, 1.0)), .08); d = smin(d, ball(s, (.092, -.435, .985), .178, (.66, 1.10, 1.32)), .05); d = smin(d, pipe(G, [[0, .30, 1.245], [0, .10, 1.235]], .052), .07)
    return d
def neck(G): q = G * A(1 / .66, 1, 1); return pipe(q, NECK, NR) * .74
def skull(G):
    s = S_(G); q = G * A(1 / .76, 1, 1); d = cone(q, (0, .785, 1.775), (0, 1.10, 1.525), .100, .060) * .8; d = smin(d, ball(G, (0, .835, 1.792), .083, (.86, 1.1, .9)), .03); d = smin(d, ball(s, (.040, .858, 1.662), .104, (.50, 1.06, 1.06)), .024); d = smin(d, ball(G, (0, .985, 1.625), .084, (.66, 1.25, .95)), .03); d = smin(d, ball(G, (0, 1.135, 1.507), .071, (.92, 1, 1)), .03); d = smin(d, ball(G, (0, 1.188, 1.476), .043, (1.12, 1, .85)), .022); d = smin(d, ball(s, (.038, 1.160, 1.525), .032, (.9, 1.15, 1)), .012)
    d = smin(d, pipe(s, [[.052, .855, 1.790], [.074, .900, 1.790], [.066, .955, 1.752]], [.010, .0135, .008]), .012); d = smin(d, pipe(s, [[.060, .93, 1.685], [.050, 1.02, 1.60], [.045, 1.10, 1.545]], [.012, .012, .008]), .016)      # brow, bone of the cheek
    d = smax(d, -ball(s, (.080, .905, 1.750), .031, (.7, 1.25, 1)), .008); d = smax(d, -ball(s, (.054, 1.182, 1.527), .0195, (.9, 1.25, .85)), .006)
    ear = smax(cone(s, (.042, .762, 1.850), (.062, .775, 1.985), .031, .004), -cone(s, (.050, .800, 1.870), (.064, .795, 1.965), .021, .002), .004); d = smin(d, ear, .010)
    # everything under the line of the mouth is the business of the jaw
    k = (G[..., 2] - 1.600) + (G[..., 1] - .955) * .82; m = np.where(G[..., 1] > .93, -k, -1.); d = smax(d, m, .008); return smax(d, -pipe(G, [[0, .955, 1.590], [0, 1.155, 1.435]], [.024, .030]), .006)
def legs(G):
    s = S_(G); r = A(1, 1, 1)
    d = cone(s, (.125, .335, .90), (.133, .40, .47), .098, .040); d = smin(d, ball(s, (.135, .402, .47), .046, (1, 1.05, 1.15)), .02); d = smin(d, cone(s, (.135, .400, .45), (.135, .385, .20), .031, .028), .02); d = smin(d, ball(s, (.135, .378, .195), .040), .015); d = smin(d, cone(s, (.135, .385, .19), (.135, .428, .085), .029, .036), .012)
    h = cone(s, (.128, -.37, .92), (.142, -.40, .74), .140, .092); h = smin(h, cone(s, (.143, -.37, .78), (.140, -.60, .54), .088, .040), .04); h = smin(h, ball(s, (.140, -.630, .565), .037, (.9, .9, 1.4)), .025); h = smin(h, cone(s, (.140, -.60, .52), (.140, -.565, .20), .036, .030), .02); h = smin(h, ball(s, (.140, -.572, .195), .041), .015); h = smin(h, cone(s, (.140, -.565, .19), (.140, -.522, .085), .030, .037), .012)
    for y in (.436, -.514): q = s - A(.137, y, 0); hoof = np.maximum(mm(q[..., :2] - np.stack([0 * q[..., 2], .026 - .30 * q[..., 2]], -1), axis=-1) - (.066 - .22 * q[..., 2]), np.maximum(-q[..., 2] + .002, q[..., 2] - .088)); d, h = (np.minimum(d, hoof), h) if y > 0 else (d, np.minimum(h, hoof))
    return np.minimum(d, h)


HOLE = A(.20, -.045, 1.02)
def flesh(G):
    """the horse without its jaw; a hole in the right flank: it is hollow"""
    d = smin(barrel(G), neck(G), .075); d = smin(d, skull(G), .028); d = smin(d, legs(G), .045); s = S_(G)
    for p, r_ in (([[.185, .225, 1.20], [.200, .215, 1.05], [.185, .235, .90]], .010), ([[.175, .47, 1.12], [.150, .52, 1.00], [.135, .46, .88]], .009), ([[.19, -.235, 1.18], [.205, -.265, 1.03], [.185, -.245, .88]], .010), ([[.150, -.56, 1.05], [.165, -.53, .90], [.150, -.47, .78]], .009), ([[.075, .60, 1.52], [.095, .53, 1.36], [.125, .46, 1.22]], .008)): d = smax(d, -pipe(s, p, r_), .020)      # lines of the gouge
    b = barrel(G); w = .020 * np.sin(G[..., 1] * 57 + 1) + .016 * np.sin(G[..., 2] * 71 + G[..., 1] * 23) + .010 * np.sin(G[..., 1] * 150 + G[..., 2] * 40); tun = ball(G, HOLE, .150, (1.2, 1.18, .86)) + w; return np.maximum(d, -np.maximum(b + .020, np.minimum(tun, ball(G, (0, 0, 1.03), .30, (.7, 1.6, .75)))) if False else np.maximum(d, -np.minimum(np.maximum(tun, -G[..., 0] + .02), np.maximum(b + .021, ball(G, (0, -.02, 1.03), .30, (1, 1.25, .8))))))
def mandible(G):
    q = G * A(1 / .80, 1, 1); d = cone(q, (0, .865, 1.605), (0, 1.095, 1.395), .054, .034) * .85; d = smin(d, ball(G, (0, 1.105, 1.390), .037, (1.05, 1, .85)), .015); d = smin(d, ball(S_(G), (.034, .872, 1.640), .040, (.6, 1, 1.15)), .02); d = smax(d, -pipe(G, [[0, .90, 1.625], [0, 1.135, 1.418]], [.025, .029]), .006); return smax(d, (G[..., 2] - 1.588) + (G[..., 1] - .955) * .86, .006)


PART = []                                                                                     # Geo, paint, only these bones (None = by distance), extra wear
def add(g, c, on=None, wear=0.): PART.append((merge(g) if isinstance(g, (list, tuple)) else g, c, [on] if isinstance(on, str) else on, wear))
def lock(P, r, lob=5, dep=.22, flat=.72, tw=1.2, n=5, seg=15):
    """a carved lock of hair: a groove between every strand, thin at its end"""
    P = catmull(np.asarray(P, float), n); L = np.linspace(0, 1, len(P)); r = np.interp(L, np.linspace(0, 1, len(r)), r); T = np.gradient(P, axis=0); T /= mm(T, axis=1)[:, None]; u = np.cross(T[0], [0, 0, 1.]); u = u if mm(u) > .1 else A(1, 0, 0); u /= mm(u); f = np.linspace(0, 2 * np.pi, seg + 1); V = []
    for i in range(len(P)): u = u - T[i] * (u @ T[i]); u /= mm(u); w = np.cross(T[i], u); a = f + tw * L[i]; k = 1 + dep * np.abs(np.sin(a * lob / 2)) - dep; V.append(P[i] + r[i] * k[:, None] * (np.cos(a)[:, None] * u + flat * np.sin(a)[:, None] * w))
    V = np.array(V); s = np.r_[0, np.cumsum(mm(np.diff(P, axis=0), axis=1))]; g = Geo(V, grid_faces(len(P), seg + 1), np.stack([np.tile(f / 6.283 * .3, (len(P), 1)), np.repeat(s[:, None], seg + 1, 1)], -1), "wood_raw", 50); q = g.V[g.F]; o = np.repeat(P[:-1], seg, 0); o = np.r_[o, o] if len(o) * 2 == len(g.F) else np.zeros((len(g.F), 3)); return g if ((q.mean(1) - o) * np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])).sum() > 0 else g.flip()
def onto(f, o, d, far=.6):
    """the point of the skin that the ray from o along d leaves through"""
    d = unit(d); t = np.linspace(0, far, 160); v = f(o + t[:, None] * d); k = np.where(v > 0)[0]; k = k[0] if len(k) else 159; return o + d * (t[k] if k == 0 else np.interp(0, [v[k - 1], v[k]], [t[k - 1], t[k]]))
def belt(f, pts, w, th, mat="wood_raw", closed=False, n=3, wn=(0, 1, 0)):
    """a strap through points that already lie on the skin; its width runs along wn"""
    P = catmull(np.asarray(pts, float), n, closed); e = 2e-3; N_ = np.stack([f(P + e * np.eye(3)[i]) - f(P - e * np.eye(3)[i]) for i in range(3)], -1); N_ /= mm(N_, axis=1)[:, None]; T = np.gradient(P, axis=0); T /= mm(T, axis=1)[:, None]; W = np.cross(N_, T); W /= mm(W, axis=1)[:, None]; pr = [(-.5, -.5), (-.5, .7), (-.36, 1.), (.36, 1.), (.5, .7), (.5, -.5)]; V = np.stack([P + W * a * w + N_ * b * th for a, b in pr], 1); L = np.r_[0, np.cumsum(mm(np.diff(P, axis=0), axis=1))]; g = Geo(V, grid_faces(len(P), len(pr)), np.stack([np.repeat(L[:, None], len(pr), 1), np.tile(np.linspace(0, .06, len(pr)), (len(P), 1))], -1), mat, 50); q = g.V[g.F]; k = np.repeat(np.arange(len(P) - 1), len(pr) - 1); k = np.r_[k, k]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * N_[k]).sum() > 0 else g.flip(); return g, P, N_
def boss(p, n, r=.016, gem=True):
    z = unit(n); x = unit(np.cross([0, .3, 1.], z)); M = np.stack([x, np.cross(z, x), z]); f = lambda g: (setattr(g, "V", g.V @ M + p), g)[1]; add(f(lathe([[0, 0], [r, 0], [r * 1.08, r * .25], [r * .86, r * .52], [r * .62, r * .46], [r * .5, r * .6], [0, r * .6]], 12, "wood_raw")), GOLD)
    if gem: add(f(lathe([[r * .52, r * .5], [r * .42, r * .82], [r * .2, r * 1.0], [0, r * 1.04]], 8, "wood_raw")), GEM)


def build():
    t0 = time.time(); h = .017 if QUICK else .0088; b = surf(flesh, (-.30, -.76, -.02), (.30, 1.27, 2.02), h, "wood_raw", 9000 if QUICK else 13000, 55); b = cut(b, lambda c: c[:, 2] - .088, "hoof"); print("body", len(b.F), f"{time.time() - t0:.1f}s", flush=True); add(b, COAT)
    j = surf(mandible, (-.08, .80, 1.33), (.08, 1.18, 1.70), .0042 if not QUICK else .008, "wood_raw", 1500, 55); add(j, COAT, "jaw")
    # mouth: tongue, gums, teeth. Too many of them
    add(loft_([[0, .93, 1.600], [0, 1.00, 1.545], [0, 1.07, 1.480], [0, 1.125, 1.425], [.006, 1.165, 1.375]], [.020, .024, .024, .019, .006], [.010, .010, .009, .007, .003], 9), RED, "jaw")
    for up_, bone in ((1, "head"), (0, "jaw")):
        t = np.linspace(-1, 1, 21); d = unit([0, .77, -.635]); e = A(0, 1.187, 1.440) if up_ else A(0, 1.128, 1.398); w, l = (.041, .150) if up_ else (.034, .140); a = np.abs(t); P = np.stack([np.sign(t) * w * np.minimum(1, (1 - (1 - np.minimum(a / .42, 1)) ** 2) ** .5 if False else np.sin(np.minimum(a / .42, 1) * np.pi / 2)), 0 * t, 0 * t], 1) + e - d[None] * (np.maximum(a - .30, 0) / .70 * l + .012 * (1 - np.cos(np.minimum(a / .42, 1) * np.pi / 2)))[:, None]; dn = unit([0, .10, -1]) if up_ else unit([0, .30, 1]); r = RN(3 + up_)
        add(tube(P - dn * .004, .0085, 7, "wood_raw"), RED, bone)
        for i, p in enumerate(P):
            if r.random() < .10: continue
            k = r.uniform(.8, 1.25) * (1.15 if abs(t[i]) < .5 else .85); T_ = unit(P[min(i + 1, 20)] - P[max(i - 1, 0)]); g = rbox(.0072, .0066, .026 * k, .0016, "wood_raw"); z = unit(dn + T_ * r.normal(0, .10)); y = unit(np.cross(z, T_)); x = np.cross(y, z); g.V = g.V @ np.stack([x, y, z]) + p + dn * .010 * k; add(g, TOOTH, bone)
    # eyes of glass that has gone dim
    for s in (-1, 1): add(ball_g((s * .0665, .903, 1.747), .0275), EYE, "head"); add(tube([[s * .076 + s * .004 * np.cos(a), .903 + .030 * np.cos(a), 1.747 + .023 * np.sin(a) + .004 * np.cos(a)] for a in np.linspace(0, 2 * np.pi, 15)], .0048, 6, "wood_raw", caps=False), COAT, "head")
    # hair
    crest = catmull([[0, .735, 1.862], [0, .640, 1.755], [0, .530, 1.590], [0, .425, 1.435], [0, .325, 1.315], [0, .215, 1.280]], 6); r = RN(12); n = 30
    for i in range(n):
        q = i / (n - 1); p = crest[int(q * (len(crest) - 1))]; s = -1 if i % 3 else 1; L = (.19 + .16 * np.sin(q * np.pi) + .03 * r.random()) * (1 if s < 0 else .8); k = .62 + .38 * np.sin(np.pi * min(q + .15, 1)); o = r.uniform(-.02, .02); add(lock([p + A(0, .02, -.03), p + A(s * .030, -.015, .024), p + A(s * .078, -.06 + o, -.02 - .12 * L), p + A(s * (.098 + .02 * r.random()), -.10 + o, -.45 * L), p + A(s * (.105 + .03 * r.random()), -.155 + o, -.80 * L), p + A(s * (.140 + .03 * r.random()), -.22 + 2 * o, -.92 * L)], [.020 * k, .032 * k, .034 * k, .030 * k, .020 * k, .002], seg=8, n=3), MANE, "+" + ("neck2" if q < .35 else "neck1" if q < .8 else "chest"))
    for i in range(6): s = (-1) ** i; a = i / 5; p = A(s * .010 * i, .765 + .01 * i, 1.875); add(lock([p + A(0, -.03, -.01), p + A(s * .008, .035, .020), p + A(s * .022, .10, -.025), p + A(s * .034, .145 + .02 * a, -.085 - .02 * a), p + A(s * .046, .150, -.135 - .02 * a)], [.014, .022, .021, .015, .002], seg=9, n=4), MANE, "head")
    tp = catmull([[0, -.62, 1.165], [0, -.76, 1.215], [0, -.90, 1.13], [0, -.965, .92], [0, -1.00, .70], [0, -1.09, .50], [0, -1.22, .42]], 4); env = np.interp(np.linspace(0, 1, len(tp)), [0, .15, .4, .7, 1], [.020, .042, .066, .060, .015])
    for i in range(10): a = i * 2 * np.pi / 9 + .3; k = 1 if i < 9 else 0; ph = np.linspace(0, 1.6, len(tp)); e = 1 - .22 * ((i * 5) % 4) / 4; m = int(len(tp) * e); add(lock(np.stack([tp[:, 0] + k * env * np.cos(a + ph), tp[:, 1] + k * env * .8 * np.sin(a + ph), tp[:, 2] + k * env * .5 * np.sin(a + ph)], 1)[:m][::2], [.022, .032, .036, .028, .016, .002], seg=10, n=3), MANE, "tail")
    # cloth, saddle
    y0 = lambda c: np.abs(c[..., 1] - .0); sc = lambda c, k, a: a * np.abs(np.sin(c[..., 1] * k)); hs = .012 if QUICK else .0078; far = lambda G: -np.minimum(np.maximum(ball(G, HOLE, .150, (1.2, 1.18, .86)) + .012 * np.sin(G[..., 1] * 57 + 1) - .010, -G[..., 0] + .02), 1.)
    add(surf(lambda G: np.maximum.reduce([barrel(G) - .013, -barrel(G) - .006, y0(G) - .205, .905 + sc(G, 38, .035) - G[..., 2], far(G)]), (-.28, -.23, .86), (.28, .23, 1.34), hs, "wood_raw", 1900, 50), CLOTH); add(surf(lambda G: np.maximum.reduce([barrel(G) - .022, -barrel(G) + .006, y0(G) - .160, 1.005 + sc(G, 52, .025) - G[..., 2], far(G)]), (-.28, -.19, .95), (.28, .19, 1.35), hs, "wood_raw", 1500, 50), CLOTH2)
    sad = lambda G: np.maximum(smin(smin(smin(ball(G, (0, 0, 1.285), .135, (.98, 1.18, .36)), ball(G, (0, -.150, 1.345), .125, (1.08, .30, .70)), .03), ball(G, (0, .150, 1.330), .080, (.85, .42, .90)), .025), np.maximum.reduce([barrel(G) - .032, y0(G) - .115, 1.075 - G[..., 2]]), .012), -pipe(G, [[0, .02, 1.2], [0, .02, 1.5]], .026)); add(surf(lambda G: np.maximum(sad(G), 1.05 - G[..., 2]), (-.28, -.24, 1.03), (.28, .22, 1.46), hs, "wood_raw", 2300, 55), SADDLE, "body")
    t = np.linspace(.10, np.pi - .10, 13); add(tube(np.stack([.134 * np.cos(t), -.158 + 0 * t, 1.332 + .094 * np.sin(t)], 1), .0085, 7, "wood_raw"), GOLD, "body")
    for s in (-1, 1): sp = [onto(sad, A(0, .02, z), (s, 0, 0)) + A(s * .006, 0, 0) for z in (1.18, 1.12, 1.07)] + [A(s * .258, .03, .98), A(s * .262, .035, .90)]; add(sweep(np.array([(-.012, -.003), (.012, -.003), (.012, .003), (-.012, .003)]), catmull(sp, 3), "wood_raw", up=(s, 0, 0), close_prof=True, caps=True), BLACK, "body"); add(tube(catmull([[s * .262, .035, .900], [s * .262, .075, .870], [s * .264, .078, .815], [s * .264, -.008, .815], [s * .262, -.005, .870], [s * .262, .035, .900]], 4), .0055, 6, "iron", caps=False), BARE, "body")
    # straps with bosses
    f = lambda G: np.minimum(barrel(G), smin(barrel(G), neck(G), .075)); ring = lambda o, ex, ey, a: [onto(f, A(*o), np.cos(q) * A(*ex) + np.sin(q) * A(*ey)) for q in a]
    g, P, N_ = belt(f, ring((0, .10, 1.05), (1, 0, 0), (0, 0, 1), np.linspace(np.pi + .25, 2 * np.pi - .25, 13)), .034, .009); add(g, BLACK)
    sd = lambda y, z, s: onto(f, A(0, y, z), (s, 0, 0)); g, P, N_ = belt(f, [sd(.185, 1.125, 1), sd(.25, 1.118, 1)] + ring((0, .30, 1.10), (1, -.10, .02), (0, 1, -.10), np.linspace(.12, np.pi - .12, 21)) + [sd(.25, 1.118, -1), sd(.185, 1.125, -1)], .040, .010); add(g, CLOTH2); [boss(P[i] + N_[i] * .009, N_[i], .017 + .010 * (i == len(P) // 2)) for i in np.linspace(8, len(P) - 9, 9).astype(int)]
    for i in np.linspace(12, len(P) - 13, 8).astype(int): add(lathe([[0, -.062], [.010, -.058], [.012, -.030], [.007, -.012], [.004, 0], [0, 0]], 7, "wood_raw").mv(*(P[i] + N_[i] * .014 - A(0, 0, .016))), GOLD)
    g, P, N_ = belt(f, [sd(-.185, 1.17, 1), sd(-.26, 1.165, 1)] + ring((0, -.30, 1.12), (1, .10, .08), (0, -1, .04), np.linspace(.12, np.pi - .12, 21)) + [sd(-.26, 1.165, -1), sd(-.185, 1.17, -1)], .032, .009); add(g, CLOTH2); [boss(P[i] + N_[i] * .008, N_[i], .013) for i in np.linspace(9, len(P) - 10, 6).astype(int)]
    fh = lambda G: np.minimum(skull(G), neck(G) + .02)
    d = unit([0, .77, -.635]); up_ = unit(np.cross([1, 0, 0], d)); up_ = up_ if up_[2] > 0 else -up_; rg = lambda q, a: [onto(skull, A(0, .80, 1.755) + d * q, np.cos(b) * A(1, 0, 0) + np.sin(b) * up_, .3) for b in a]
    g, P, N_ = belt(skull, rg(.30, np.linspace(-.45, np.pi + .45, 17)), .016, .006); add(g, BLACK, "head"); [boss(P[i], N_[i], .012, False) for i in (6, len(P) - 7)]
    for s in (-1, 1): c = [onto(skull, A(0, .80, 1.755) + d * q, A(s, 0, 0) + up_ * u, .3) for q, u in ((.31, -.25), (.24, -.10), (.17, -.25), (.10, -.10), (.02, .25), (-.03, .55))]; g, P, N_ = belt(skull, c, .015, .006); add(g, BLACK, "head"); boss(P[7] + N_[7] * .004, N_[7], .017)
    # the pole it hung on, torn at both ends
    zz = np.linspace(.60, 1.86, 62); ph = np.linspace(0, 2 * np.pi, 13); r_ = .0205 + .0036 * np.abs(np.sin(ph[None] * 1.5 + zz[:, None] * 23)); bend = np.maximum(zz - 1.62, 0)[:, None] ** 2; e = np.where((np.arange(62) == 61) | (np.arange(62) == 0), 1, 0)[:, None] * .03 * np.sin(ph[None] * 3 + 1); g = Geo(np.stack([r_ * np.cos(ph) + bend * 1.6, .02 + r_ * np.sin(ph) - bend * 1.1, zz[:, None] + e], -1), grid_faces(62, 13), np.stack([np.tile(ph / 6.283 * .15, (62, 1)), np.tile(zz[:, None], (1, 13))], -1), "iron", 60); q = g.V[g.F]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, :2] * (q.mean(1)[:, :2] - [0, .02])).sum() > 0 else g.flip(); add(g, GOLD, "body", .1)
    # what is inside it: ribs of iron, a spring, wire
    for y in (-.17, -.08, .10): add(tube(catmull([[.0, y, .85], [.12, y, .90], [.165, y, 1.03], [.11, y, 1.18], [0, y, 1.22]], 4), .007, 6, "iron"), BARE, "body")
    t = np.linspace(0, 1, 64); add(tube(np.stack([.07 + .032 * np.cos(t * 36), -.13 + .24 * t, 1.03 + .032 * np.sin(t * 36)], 1), .0045, 5, "iron"), BARE, "body")
    r = RN(9); [add(tube(catmull([[.10, r.uniform(-.14, .08), r.uniform(.95, 1.1)], [.20, r.uniform(-.14, .08), r.uniform(.95, 1.08)], [.265, r.uniform(-.16, .10), r.uniform(.86, 1.05)], [.285, r.uniform(-.16, .10), r.uniform(.76, .95)]], 4), .0026, 4, "iron"), BARE, "body") for _ in range(7)]
    # splints where a leg was broken and mended
    for s, b_, y, z in ((1, "fBR", .392, .33), (-1, "hBL", -.582, .36)):
        for a in range(4): q = a * np.pi / 2 + .6; add(tube([[s * .137 + .040 * np.cos(q), y + .040 * np.sin(q), z - .13], [s * .137 + .041 * np.cos(q), y + .041 * np.sin(q), z + .15]], .0075, 6, "iron"), BARE, b_)
        for k in range(5): t = np.linspace(0, 6.283 * 2.2, 19); add(tube(np.stack([s * .137 + .048 * np.cos(t), y + .048 * np.sin(t), z - .10 + .05 * k + .014 * t / 13], 1), .0026, 4, "iron"), BARE, b_)
    print("parts", len(PART), sum(len(p[0].F) for p in PART), "tris", f"{time.time() - t0:.1f}s", flush=True)


def loft_(P, a, b, seg=10):
    from carousel import loft
    return loft(P, a, b, seg)
def ball_g(c, r): a = np.linspace(-np.pi / 2, np.pi / 2, 9); return lathe(np.stack([r * np.cos(a), r * np.sin(a)], 1), 14, "wood_raw").mv(*c)


def soup():
    """all parts welded: dict P, N, UV, C (paint), W (wear), J (bones), K (weights), F, M (iron or wood)"""
    out = []; NM = {"hoof": HOOF}
    for g, c, on, wear in PART:
        for m in dict.fromkeys(g.M.tolist()):
            q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(g.M == m); t = q.V[q.F]; q.keep(mm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9); N = corner_normals(q.V, q.F, q.crease).reshape(-1, 3); f = q.F.ravel(); X = np.concatenate([np.round(q.V[f] * 4e4), np.round(N * 200), np.round(q.UV[f] * 8192)], 1).astype(np.int64); k = np.ascontiguousarray(X).view(np.dtype((np.void, X.dtype.itemsize * X.shape[1]))).ravel(); _, i, inv = np.unique(k, return_index=True, return_inverse=True); P = q.V[f][i].astype(float)
            if on is None: J, K = weigh(P)
            elif isinstance(on, list) and on[0] == "tail": J, K = weigh(P, ("tail1", "tail2", "tail3", "hip"))
            elif isinstance(on, list) and on[0][0] == "+": J, K = weigh(P[P[:, 2].argmax()][None], ("neck1", "neck2", "chest", "head")); J, K = np.repeat(J, len(P), 0), np.repeat(K, len(P), 0)
            else: J = np.zeros((len(P), 4), int) + BI[on[0]]; K = np.tile(A(1, 0, 0, 0), (len(P), 1))
            out.append(dict(P=P, N=N[i], UV=q.UV[f][i], C=np.full(len(P), NM.get(m, c)), W=np.full(len(P), wear), J=J, K=K, F=inv.reshape(-1, 3), M="iron" if m in ("iron",) else "wood_raw"))
    return out


# ---- poses ---------------------------------------------------------------------------------------------------------------------------------------------------
def R3(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z); return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1.]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def pose_mats(pose, lift=0.):
    """pose: {bone: (x, y, z) degrees about its own head}; x > 0 lifts what lies in front (+y)"""
    M = np.zeros((len(BN), 4, 4))
    for i, n in enumerate(NAMES): L = np.eye(4); L[:3, :3] = R3(*pose.get(n, (0, 0, 0))); L[:3, 3] = HEAD[i] - (HEAD[PAR[i]] if PAR[i] >= 0 else 0) + (A(0, 0, lift) if n == "body" else 0); M[i] = L if PAR[i] < 0 else M[PAR[i]] @ L
    T = np.tile(np.eye(4), (len(BN), 1, 1)); T[:, :3, 3] = -HEAD; return M @ T
JUMP = dict(body=(7, 0, 0), chest=(4, 0, 0), neck1=(3, 0, 0), neck2=(-8, 0, 0), head=(-14, 0, 0), jaw=(-7, 0, 0), hip=(3, 0, 0), fSL=(24, 0, 0), fAL=(34, 0, 0), fBL=(-108, 0, 0), fCL=(-34, 0, 0), fSR=(12, 0, 0), fAR=(22, 0, 0), fBR=(-88, 0, 0), fCR=(-30, 0, 0), hTL=(-20, 0, 0), hAL=(-26, 0, 0), hBL=(24, 0, 0), hCL=(-30, 0, 0), hTR=(4, 0, 0), hAR=(-34, 0, 0), hBR=(38, 0, 0), hCR=(-36, 0, 0), tail1=(12, 0, 0), tail2=(16, 0, 0))
def bend(P, N, J, K, M): Q = np.einsum("nk,nkij->nij", K, M[J]); return np.einsum("nij,nj->ni", Q[:, :3, :3], P) + Q[:, :3, 3], np.einsum("nij,nj->ni", Q[:, :3, :3], N)
def still(pose=JUMP, tris=None, drop=()):
    """[(Geo with its normals, paint number, material)], pole left out. For places and for the deck"""
    c = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache", "horse.pkl"); S = pickle.load(open(c, "rb")); M = pose_mats(pose); tot = sum(len(s["F"]) for s in S); out = []
    for s in S:
        if s["C"][0] in drop or (s["M"] == "iron" and s["C"][0] == GOLD): continue
        P, N = bend(s["P"], s["N"], s["J"], s["K"], M); u, i, inv = np.unique(np.round(P * 2e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); g = Geo(P[i], inv.ravel()[s["F"]], s["UV"][i], s["M"], 55); t = tris * len(s["F"]) / tot if tris else 1e9; g = less(g, int(max(t, 60))) if len(g.F) > max(t, 60) * 1.15 else g; out.append((g, int(s["C"][0]), s["M"]))
    return out


Y = lambda a: np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).astype(np.float32)
def main():
    out = sys.argv[1]; t0 = time.time(); build(); S = soup(); from carousel import ao
    n = np.cumsum([0] + [len(s["P"]) for s in S]); P = np.concatenate([s["P"] for s in S]); N = np.concatenate([s["N"] for s in S]); F = np.concatenate([s["F"] + k for s, k in zip(S, n)]); O = np.clip(ao(P + N * 1e-4, F, 12 if QUICK else 64), 0, 1) ** .9; pr = {}
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache"), exist_ok=True); pickle.dump([{k: (v.astype(np.float32) if isinstance(v, np.ndarray) and v.dtype.kind == "f" else v) for k, v in s.items()} for s in S], open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cache", "horse.pkl"), "wb"))
    for s, k in zip(S, n):
        w = np.round(s["K"] * 255).astype(int); w[:, 0] += 255 - w.sum(1); m = len(s["P"]); pr.setdefault(s["M"], []).append((dict(POSITION=Y(s["P"]), NORMAL=Y(s["N"]), TEXCOORD_0=np.stack([s["UV"][:, 0], 1 - s["UV"][:, 1]], -1).astype(np.float32), JOINTS_0=s["J"].astype(np.uint8), WEIGHTS_0=w.astype(np.uint8), COLOR_0=np.stack([s["C"] * 16, (s["W"] * 255).astype(int), 0 * s["C"], (O[k:k + m] * 255 + .5).astype(int)], 1).astype(np.uint8)), s["F"]))
    prims = []
    for m, l in pr.items(): c = np.cumsum([0] + [len(a["POSITION"]) for a, _ in l]); prims.append(dict(node="horse_mesh", mat=m, attr={k: np.concatenate([a[k] for a, _ in l]) for k in l[0][0]}, idx=np.concatenate([f + q for (_, f), q in zip(l, c)])))
    PY = Y(HEAD); loc = np.array([PY[i] - (PY[p] if p >= 0 else 0) for i, p in enumerate(PAR)]); ibm = np.tile(np.eye(4).ravel(), (len(PY), 1)); ibm[:, 12:15] = -PY; os.makedirs(out, exist_ok=True)
    RM.write_glb(f"{out}/horse.glb", prims, dict(name="horse", joints={k: [round(float(x), 4) for x in p] for k, p in zip(NAMES, HEAD)}, parents=PAR), skins=dict(names=NAMES, parents=PAR, local=loc, ibm=ibm)); print({k["mat"]: len(k["idx"]) for k in prims}, "total", sum(len(k["idx"]) for k in prims), "bones", len(BN), f"{time.time() - t0:.0f}s")


if __name__ == "__main__": main()
