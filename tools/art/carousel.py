"""python tools/art/carousel.py OUTDIR   the merry-go-round that stands up: 4.9 m, a deck with four horses, half a crown, a tyre full of eyes on its left shoulder, arms and legs of broken playground -> carousel.glb
Every piece hangs on one bone. COLOR_0: rgb = the enamel on it (black = bare metal or wood), a = ambient occlusion. Front is +y, its own left is -x. _EYE on the eyes: number along the spiral 0..1, local u, v."""
import sys, os, time
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
from kit import _pt
import room as RM

rnd = np.random.default_rng; A = lambda *q: np.array(q, float); mm = np.linalg.norm
RED, YEL, BLU, CRM, GRN, GLD, PNK = (.42, .035, .025), (.62, .33, .03), (.035, .13, .30), (.55, .47, .33), (.05, .20, .11), (.50, .30, .08), (.55, .16, .16)
DZ = 2.0; CZ = 3.42; SPIRE = 4.92; RD = 1.62; RC = 1.55
B = [("root", None, (0, 0, 0)), ("body", "root", (0, 0, 1.80)), ("deck", "body", (0, 0, DZ)), ("torso", "body", (0, 0, 2.1)), ("tyre", "torso", (-1.52, .42, 3.72))]
HA = [35, 125, 215, 305]; HP = [A(1.12 * np.cos(np.radians(a)), 1.12 * np.sin(np.radians(a)), DZ + .74 + .10 * (i % 2)) for i, a in enumerate(HA)]
for i in range(4): B += [(f"horse{i}", "deck", HP[i])]
for i in range(4): t = np.radians(HA[i] + 90); B += [(f"hhead{i}", f"horse{i}", HP[i] + A(np.cos(t) * .22, np.sin(t) * .22, .06))]
J = dict(armL=A(-1.18, .12, 3.18), foreL=A(-2.02, .34, 2.42), handL=A(-2.22, 1.02, 1.42), armR=A(1.28, .08, 3.30), foreR=A(2.24, .26, 2.72), handR=A(2.60, .94, 1.52),
         thighL=A(-.52, .02, 1.66), shinL=A(-1.12, .42, 1.02), footL=A(-1.02, -.02, .16), thighR=A(.52, .02, 1.66), shinR=A(1.06, .46, .98), footR=A(.98, .02, .16))
for s in "LR":
    B += [(f"arm{s}", "torso", J["arm" + s]), (f"fore{s}", f"arm{s}", J["fore" + s]), (f"hand{s}", f"fore{s}", J["hand" + s])]
FING = {}
for s in "LR":
    h = J["hand" + s]; d = h - J["fore" + s]; d /= mm(d); sg = -1 if s == "L" else 1
    for k in range(4):
        q = h + d * .16 + A((k - 1.5) * .085 * sg, .05 - .03 * abs(k - 1.5), 0); t = q + A((k - 1.5) * .05 * sg, .13, -.36 - .04 * (k in (1, 2))); FING[s, k] = (q, t); B += [(f"f{s}{k}", f"hand{s}", q), (f"g{s}{k}", f"f{s}{k}", t)]
for s in "LR": B += [(f"thigh{s}", "body", J["thigh" + s]), (f"shin{s}", f"thigh{s}", J["shin" + s]), (f"foot{s}", f"shin{s}", J["foot" + s])]
# chains that swing: where they hang, how long, on which bone
CH = [("torso", (.62, 1.38, CZ), 1.05), ("torso", (1.38, .52, CZ), .92), ("torso", (-.70, 1.28, CZ), .78), ("torso", (1.18, -.92, CZ), 1.0), ("armL", (-1.70, .26, 2.70), .82), ("armR", (1.86, .2, 2.98), .95), ("foreR", (2.40, .55, 2.20), .62), ("body", (.72, .72, 1.80), .80), ("body", (-.62, .80, 1.80), .66), ("body", (.1, -.9, 1.8), .7)]
for i, (p, q, l) in enumerate(CH): B += [(f"ch{i}", p, q), (f"cd{i}", f"ch{i}", A(*q) - A(0, 0, l * .5))]
NAMES = [b[0] for b in B]; BI = {n: i for i, n in enumerate(NAMES)}; POS = np.array([np.asarray(b[2], float) for b in B])

PART = []                                                                                     # (geo, bone, paint, eye)
def add(bone, g, col=None):
    if isinstance(g, (list, tuple)): g = merge(list(g))
    c = np.zeros((len(g.V), 3)); c[:] = col if col is not None else 0; PART.append((g, bone, c, None)); return g


def loft(P, a, b, seg=12, mat="wood_raw", up=(0, 0, 1), crease=60, sq=2.0):
    """a skin over ellipses: half widths a (sideways), b (along up). sq > 2 = squarer"""
    P = np.asarray(P, float); n = len(P); a, b = (np.broadcast_to(np.asarray(q, float), (n,)) for q in (a, b)); t = np.gradient(P, axis=0); t /= mm(t, axis=1)[:, None]; f = np.linspace(0, 2 * np.pi, seg + 1); V = []
    c, s = np.cos(f), np.sin(f); c, s = np.sign(c) * np.abs(c) ** (2 / sq), np.sign(s) * np.abs(s) ** (2 / sq)
    for i in range(n): u = np.cross(t[i], up); u = u / mm(u) if mm(u) > .05 else A(0, 1, 0); w = np.cross(u, t[i]); V.append(P[i] + a[i] * c[:, None] * u + b[i] * s[:, None] * w)
    V = np.array(V); L = _pt(P); T = TILE.get(mat, 1.0); UV = np.stack(np.broadcast_arrays((f * max(a.max(), b.max()) / T)[None], (L / T)[:, None]), -1); g = Geo(V, grid_faces(n, seg + 1), UV, mat, crease)
    m = V.mean((0, 1)); q = g.V[g.F]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); k = np.repeat(np.arange(n - 1), seg); k = np.r_[k, k] if len(k) * 2 == len(g.F) else np.zeros(len(g.F), int); return g if ((q.mean(1) - P[np.minimum(k, n - 1)]) * nn).sum() > 0 else g.flip()


def ball(c, r, mat="wood_raw", seg=12, sc=(1, 1, 1)): a = np.linspace(-np.pi / 2, np.pi / 2, seg // 2 + 2); return lathe(np.stack([r * np.cos(a), r * np.sin(a)], 1), seg, mat).sc(*sc).mv(*c)
def between(a, b, n=2): t = np.linspace(0, 1, n)[:, None]; return np.asarray(a, float) * (1 - t) + np.asarray(b, float) * t


def link(p, t, u, L=.052, r=.0085):
    """one link of chain at p, along t, lying in the plane t,u"""
    a = np.linspace(0, 2 * np.pi, 8); q = np.stack([np.cos(a) * L * .78, np.sin(a) * L * .46], 1); return tube(p + q[:, :1] * t + q[:, 1:] * u, r, 3, "iron", caps=False)


def chain(path, step=.066, r=.0085, seed=0):
    P = np.asarray(path, float); s = _pt(P); n = max(2, int(s[-1] / step)); out = []; q = np.stack([np.interp(np.linspace(0, s[-1], n), s, P[:, k]) for k in range(3)], 1); t = np.gradient(q, axis=0); t /= mm(t, axis=1)[:, None]; u = np.cross(t[0], [.3, .2, 1.0]); u /= mm(u) + 1e-9
    for i in range(n): u = u - t[i] * (u @ t[i]); u /= mm(u); w = np.cross(t[i], u); out.append(link(q[i], t[i], u if i % 2 else w, step * .80, r))
    return merge(out)


def sag(a, b, d, n=9): t = np.linspace(0, 1, n)[:, None]; return between(a, b, n) - A(0, 0, 1) * (4 * d * t * (1 - t))


def bundle(a, b, n, r0, r1, seed, bend=.10, tr=(.016, .030), cols=(None,), planks=2, up=None):
    """scrap that holds together: pipes that nearly follow a limb, planks, clamps. Returns [(geo, colour)]"""
    r = rnd(seed); a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = mm(d); d = d / L; u = np.cross(d, [0, 0, 1.0]) if abs(d[2]) < .9 else np.cross(d, [0, 1.0, 0]); u /= mm(u); w = np.cross(d, u); out = []
    for i in range(n):
        f = i / n * 6.283 + r.uniform(-.4, .4); k0, k1 = r0 * r.uniform(.45, 1.05), r1 * r.uniform(.45, 1.05); f1 = f + r.uniform(-.7, .7); e0, e1 = r.uniform(-.14, .06), r.uniform(-.05, .16); P = [a + d * (e0 * L) + k0 * (np.cos(f) * u + np.sin(f) * w), (a + b) / 2 + (k0 + k1) * .55 * (np.cos((f + f1) / 2) * u + np.sin((f + f1) / 2) * w) + r.normal(0, bend, 3) * L * .5, b + d * (e1 * L) + k1 * (np.cos(f1) * u + np.sin(f1) * w)]
        R = r.uniform(*tr); P = catmull(P, 4); out.append((tube(P, R, 8, "iron"), cols[r.integers(len(cols))])); q = P[-1]; out.append((tube([q, q + d * .012], R * .72, 7, "black_in" if False else "iron"), None))
    for i in range(planks):
        f = r.uniform(0, 6.283); c = (a + b) / 2 + d * r.uniform(-.2, .2) * L + (r0 + r1) * .55 * (np.cos(f) * u + np.sin(f) * w); g = rbox(r.uniform(.07, .10) + r0 * .28, .024, L * r.uniform(.55, .95), .004, "wood_raw", "z"); M = np.stack([np.cos(f + 1.57) * u + np.sin(f + 1.57) * w, np.cos(f) * u + np.sin(f) * w, d], 1); M[:, 0] *= np.sign(np.linalg.det(M)); g.V = (g.V @ rot_small(r, .14).T) @ M.T + c; out.append((g, cols[r.integers(len(cols))]))
    for i in range(2): t = r.uniform(.12, .88); k = (r0 * (1 - t) + r1 * t) * 1.06; c = a + d * t * L; a_ = np.linspace(0, 6.283, 15); out.append((tube([c + k * (np.cos(q) * u + np.sin(q) * w) + d * .03 * np.sin(q + i) for q in a_], .011, 5, "iron", caps=False), None))
    return out


def rot_small(r, s): x, y, z = r.normal(0, s, 3); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z); return np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
def spring(a, b, R=.045, r=.008, turns=9): t = np.linspace(0, 1, turns * 8); d = np.asarray(b, float) - a; L = mm(d); d /= L; u = np.cross(d, [.2, 1, .1]); u /= mm(u); w = np.cross(d, u); return tube([a + d * L * q + R * (np.cos(q * turns * 6.283) * u + np.sin(q * turns * 6.283) * w) for q in t], r, 4, "iron")
def put(bone, lst): [add(bone, g, c) for g, c in lst]


# ------------------------------------------------------------------ the crown and what holds it
def crown():
    r = rnd(5); n = 10; ang = lambda k: np.radians(k * 36 + 18); P = lambda k, rr=RC, z=CZ: A(rr * np.cos(ang(k)), rr * np.sin(ang(k)), z); gone = {3}; low = {4, 8}; cols = [RED, YEL, BLU, RED, BLU, RED, YEL, BLU, RED, YEL]
    for k in range(n):
        a, b = P(k), P(k + 1); m = (a + b) / 2; out = m * [1, 1, 0]; out /= mm(out); al = (b - a) / mm(b - a); W = mm(b - a)
        if k in gone: add("torso", tube(catmull([a, a + al * .2 + out * .06 + A(0, 0, -.05), a + al * .36 + out * .16 + A(0, 0, -.16)], 4), .020, 7, "iron")); continue
        nx, ny = 18, 6; t = np.linspace(0, 1, nx + 1); s = np.linspace(0, 1, ny + 1); top = .30 + .13 * np.exp(-((t - .5) / .17) ** 2) + .045 * np.cos((t - .5) * 4 * np.pi) + (.0 if k not in low else -.16 * np.abs(np.sin(t * 9 + k)) - .06 * (t > .55)); Z = -.06 + np.outer(np.ones(nx + 1), s) * (top + .06)[:, None]; bul = .035 * np.sin(s * np.pi)[None] * np.ones((nx + 1, 1)); V = a + t[:, None, None] * W * al + Z[..., None] * A(0, 0, 1) + (bul + .02)[..., None] * out
        U = np.stack([np.repeat((t * W)[:, None], ny + 1, 1), Z], -1); f = Geo(V, grid_faces(nx + 1, ny + 1), U / .9, "wood_raw", 60); q = f.V[f.F]; f = f if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) @ out).sum() > 0 else f.flip(); c = np.tile(np.array(cols[k]), (len(f.V), 1)); e = ((np.repeat(t, ny + 1) - .5) / .27) ** 2 + ((Z.ravel() - .15) / .125) ** 2; c[e < 1] = [CRM, BLU, YEL, RED][(k * 3) % 4]; c[(e >= 1) & (e < 1.35)] = GLD; PART.append((f, "torso", c, None))
        bk = f.copy().flip(); bk.V = bk.V - out * .028; add("torso", bk, None); tp = np.stack([a + t_ * W * al + A(0, 0, z_) + out * .02 for t_, z_ in zip(t, top)]); add("torso", tube(tp, .017, 6, "wood_raw"), GLD); add("torso", tube([a + out * .03 - A(0, 0, .06), b + out * .03 - A(0, 0, .06)], .020, 7, "wood_raw"), GLD)
    for k in range(n):
        if k in (3, 4) and k == 4: continue
        q = P(k, RC + .03); add("torso", lathe([[.0, -.15], [.030, -.13], [.040, -.09], [.022, -.06], [.034, -.03], [.034, .30], [.050, .33], [.050, .36], [.026, .39], [.040, .44], [.030, .49], [0, .52]], 10, "wood_raw").mv(*q), GLD)
        if k not in (3,): add("torso", tube([A(0, 0, 4.16), P(k, RC, CZ + .16)], .026, 7, "iron")); add("torso", tube([A(0, 0, CZ + .02), P(k, RC, CZ)], .022, 6, "iron"))
    # what is left of the roof, seen from below
    for k, (u0, u1) in ((0, (.25, 1)), (1, (.55, 1)), (5, (.1, 1)), (6, (.35, 1)), (7, (.15, .9)), (9, (.5, 1))):
        a, b = P(k, RC, CZ + .18), P(k + 1, RC, CZ + .18); h = A(0, 0, 4.18); nu, nv = 8, 6; r_ = rnd(k + 50); V = np.array([[h + (u0 + (u1 - u0) * i / nu) * ((a + (b - a) * j / nv) - h) - A(0, 0, .03) * np.sin(j / nv * np.pi) for j in range(nv + 1)] for i in range(nu + 1)]); V[0] += r_.normal(0, .10, (nv + 1, 1)) * ((a + b) / 2 - h) / mm((a + b) / 2 - h); g = Geo(V, grid_faces(nu + 1, nv + 1), np.stack(np.meshgrid(np.arange(nu + 1) / 6, np.arange(nv + 1) / 6, indexing="ij"), -1), "iron", 50); q = g.V[g.F]; g = g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else g.flip(); c = RED if k % 2 else CRM; add("torso", g, c); g2 = g.copy().flip(); g2.V[:, 2] -= .008; add("torso", g2, None)
    add("torso", lathe([[.0, 3.98], [.16, 4.0], [.20, 4.06], [.20, 4.14], [.13, 4.20], [.07, 4.24], [.055, 4.44], [.10, 4.46], [.11, 4.50], [.05, 4.55], [.035, 4.62], [.055, 4.68], [.04, 4.74], [.012, 4.80], [0, SPIRE]], 16, "iron"), GLD)
    for k in (0, 1, 2, 5, 6, 7, 8, 9): add("torso", chain(sag(A(0, 0, 4.48), P(k, RC, CZ + .42), .14 + .05 * (k % 3), 8), .088, .010))
    for k, d in ((0, .30), (1, .42), (6, .34), (8, .26)): add("torso", chain(sag(P(k, RC, CZ - .04), P(k + 1, RC, CZ - .04), d, 10), .080, .0095))
    add("torso", chain(sag(P(2, RC, CZ - .04), A(-.95, .62, CZ - .05), .55, 12), .080, .0095))
    # a loudspeaker horn, fallen forward
    hn = lathe([[.02, -.02], [.05, 0], [.055, .06], [.075, .14], [.13, .23], [.23, .30], [.245, .305], [.235, .295], [.13, .215], [.06, .12], [.0, .10]], 22, "iron"); add("torso", hn.rot("x", -72).rot("z", -16).mv(.66, 1.22, CZ - .20), CRM); add("torso", tube(catmull([[.66, 1.2, CZ - .2], [.62, .9, CZ - .06], [.5, .6, CZ - .02]], 4), .014, 6, "iron"))


def drum():
    """the middle: eight painted panels, two torn off, and behind them the works of a music box"""
    r = rnd(8); add("torso", tube([[0, 0, 2.02], [0, 0, 4.05]], .075, 14, "iron")); n = 8
    for k in range(n):
        a = np.radians(k * 45 + 22.5); a2 = a + np.pi / 4; R0, R1 = .46, .66; q = [A(R0 * np.cos(a), R0 * np.sin(a), 2.06), A(R0 * np.cos(a2), R0 * np.sin(a2), 2.06), A(R1 * np.cos(a2), R1 * np.sin(a2), 3.36), A(R1 * np.cos(a), R1 * np.sin(a), 3.36)]; add("torso", tube([q[0], q[3]], .022, 7, "wood_raw"), GLD)
        if k in (1, 2): z = .34 if k == 1 else .62; q[2], q[3] = q[1] + (q[2] - q[1]) * z, q[0] + (q[3] - q[0]) * (z * .7)
        g = quad(q[0], q[1], q[2], q[3], "wood_raw", 5, 8); t = g.V[g.F]; o = A(np.cos((a + a2) / 2), np.sin((a + a2) / 2), 0); g = g if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ o).sum() > 0 else g.flip(); c = np.tile(np.array([CRM, RED, BLU, CRM, RED, CRM, BLU, CRM][k]), (len(g.V), 1)); PART.append((g, "torso", c, None)); b = g.copy().flip(); b.V -= o * .02; add("torso", b)
    cyl = lathe([[0, -.21], [.105, -.21], [.11, -.20], [.11, .20], [.105, .21], [0, .21]], 26, "iron"); add("torso", cyl.rot("y", 90).mv(.02, .26, 2.92), GLD); pins = []
    for i in range(90): x = -.19 + .38 * ((i * 7) % 26) / 25; a = i * 2.399; pins.append(rbox(.006, .006, .018, .001, "iron").rot("x", -np.degrees(a)).mv(.02 + x, .26 + .116 * np.sin(a), 2.92 + .116 * np.cos(a)))
    add("torso", merge(pins), GLD); comb = [rbox(.010, .13, .004, .001, "iron").mv(-.17 + i * .0165, .43, 2.93) for i in range(24)]; add("torso", merge(comb), None)
    def gear(R, n, th=.03):
        a = np.linspace(0, 2 * np.pi, n * 4 + 1); rr = np.where((np.arange(n * 4 + 1) // 2) % 2 == 0, R, R * .88); o = np.stack([rr * np.cos(a), rr * np.sin(a)], 1); i_ = np.stack([R * .55 * np.cos(a), R * .55 * np.sin(a)], 1); V = np.concatenate([np.c_[o, 0 * a + th / 2], np.c_[i_, 0 * a + th / 2], np.c_[i_, 0 * a - th / 2], np.c_[o, 0 * a - th / 2]]).reshape(4, -1, 3); g = Geo(V, grid_faces(4, len(a), True), np.stack([V[..., 0], V[..., 1] + V[..., 2]], -1) / .6, "iron", 30); g = g.flip(); return merge([g] + [rbox(R * 1.15, R * .13, th * .7, .003, "iron").rot("z", k * 60) for k in range(3)])
    add("torso", gear(.22, 18).rot("x", 90).mv(-.10, .20, 2.62)); add("torso", gear(.13, 11).rot("x", 90).mv(.16, .24, 2.56), GLD); add("torso", gear(.30, 24).mv(0, 0, 2.36))
    put("torso", bundle([-.75, .1, 3.36], [.75, .05, 3.40], 5, .16, .16, 12, .05, planks=3, cols=(None, RED, BLU))); put("torso", bundle([-1.42, .28, 3.50], [-.5, .02, 3.34], 5, .10, .13, 13, .05, planks=1))


def deck():
    r = rnd(21); w = .148
    for i, y in enumerate(np.arange(-RD + w / 2, RD, w)):
        h = np.sqrt(max(RD ** 2 - (abs(y) + w / 2) ** 2, .02));
        for a, b in ((-h, -.06 + r.uniform(-.3, .3)), (0, h)):
            x0, x1 = (a, b - .004) if a < 0 else (b_ + .004, h); b_ = b if a < 0 else b_; bite = r.uniform(0, .16) if r.random() < .4 else 0; x0, x1 = (x0 + bite, x1) if a < 0 else (x0, x1 - bite); g = rbox(x1 - x0, w - .008, .040, .005, "wood_raw", "x").mv((x0 + x1) / 2, y, DZ - .02 + r.normal(0, .004)); add("deck", g, [None, None, GRN, CRM][r.integers(4)])
    band = lathe([[RD - .02, -.12], [RD + .012, -.12], [RD + .020, -.10], [RD + .012, -.05], [RD + .024, -.02], [RD + .024, .012], [RD - .02, .016]], 56, "iron", 318).rot("z", 98).mv(0, 0, DZ); add("deck", band, RED); add("deck", lathe([[RD - .5, -.10], [RD - .46, -.10], [RD - .46, -.045], [RD - .5, -.045]], 40, "iron").mv(0, 0, DZ))
    for k in range(12): a = k * np.pi / 6 + .1; add("deck", rbox(RD - .1, .045, .06, .005, "iron", "x").mv(RD / 2, 0, -.075).rot("z", np.degrees(a)).mv(0, 0, DZ))
    for k in range(30): a = k * .2095; add("deck", lathe([[0, 0], [.018, .003], [.022, .012], [.012, .020], [0, .022]], 8, "iron").rot("x", 90).rot("z", np.degrees(a) + 90).mv((RD + .018) * np.cos(a), (RD + .018) * np.sin(a), DZ - .075), GLD)
    # toys that never went home
    T = lambda g, c, *p, rz=0, rx=0: add("deck", (g if not isinstance(g, list) else merge(g)).rot("x", rx).rot("z", rz).mv(p[0], p[1], DZ + p[2]), c)
    duck = lambda: loft([[-.17, 0, .10], [-.14, 0, .10], [-.05, 0, .10], [.05, 0, .10], [.12, 0, .11], [.14, 0, .12]], [.01, .07, .115, .11, .06, .01], [.01, .06, .10, .10, .06, .01], 14, "wood_raw")
    T(duck(), YEL, .28, 1.12, .0, rz=60, rx=14); T(ball((.0, 0, 0), .075, "wood_raw", 14), YEL, .37, 1.22, .24); T(loft([[0, 0, 0], [.05, 0, -.005], [.09, 0, 0]], [.032, .035, .01], [.012, .012, .004], 8), RED, .42, 1.27, .23, rz=60)
    fish = lambda: loft([[-.26, 0, 0], [-.22, 0, 0], [-.12, 0, 0], [.02, 0, 0], [.16, 0, 0], [.22, 0, 0]], [.01, .025, .07, .10, .075, .01], [.02, .05, .11, .15, .11, .02], 14, "wood_raw"); T(fish(), BLU, -.62, 1.02, .16, rz=200, rx=30); T(Geo([[0, 0, 0], [-.17, .01, .15], [-.13, 0, 0], [-.17, -.01, -.14]], [[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]], [[0, 0], [1, 0], [1, 1], [0, 1]], "wood_raw"), BLU, -.41, 1.10, .16, rz=200, rx=30); [T(ball((0, 0, 0), .040, "wood_raw", 10), CRM, -.74 + .05 * k, 1.10 - .17 * k, .22) for k in (0, 1)]
    T(lathe([[0, 0], [.085, 0], [.118, .20], [.124, .20], [.09, -.004], [0, -.004]], 16, "wood_raw"), RED, -.18, 1.24, .10, rz=20, rx=72); T(ball((0, 0, .13), .13, "wood_raw", 18), PNK, .74, .84, 0); T(ball((0, 0, .095), .095, "wood_raw", 14), RED, -.05, .92, .0)
    pig = [loft([[-.20, 0, 0], [-.16, 0, 0], [0, 0, .01], [.14, 0, .02], [.21, 0, .02]], [.02, .09, .12, .09, .03], [.02, .09, .115, .085, .03], 14, "wood_raw"), lathe([[0, 0], [.04, 0], [.042, .03], [0, .034]], 10, "wood_raw").rot("y", 90).mv(.20, 0, .02)]; T(pig, PNK, -1.0, .52, .13, rz=120, rx=-24)
    # the body of a rag doll sits against the drum with its head down
    T([loft([[0, 0, 0], [0, .01, .05], [0, .01, .18], [0, 0, .26]], [.05, .08, .065, .03], [.03, .055, .05, .025], 10, "linen", up=(0, 1, 0)), ball((0, .05, .31), .065, "linen", 12)], None, .02, .56, 0); [T(loft(catmull([[s * .05, 0, .22], [s * .11, .05, .13], [s * .10, .12, .04]], 4), .018, .018, 7, "linen"), None, .02, .56, 0) for s in (-1, 1)]; [T(loft([[s * .04, .02, .03], [s * .06, .18, .03], [s * .08, .31, .035]], .026, .026, 7, "linen"), RED if s < 0 else None, .02, .56, 0) for s in (-1, 1)]


def horse(i):
    """a carved horse, one metre from nose to tail, looks along +x. (parts of the body, parts of the head)"""
    c1 = [CRM, (.035, .030, .030), (.22, .07, .035), CRM][i]; c2 = [RED, GLD, BLU, GRN][i]; mn = [(.05, .03, .02), CRM, (.03, .02, .02), (.20, .05, .03)][i]; bd, hd = [], []
    bd.append((loft([[-.41, 0, .02], [-.385, 0, .02], [-.30, 0, .01], [-.20, 0, 0], [-.06, 0, -.015], [.08, 0, -.015], [.20, 0, .0], [.29, 0, .02], [.325, 0, .03]], [.02, .075, .125, .130, .120, .122, .118, .080, .02], [.02, .10, .160, .165, .150, .155, .165, .13, .04], 18), c1))
    leg = lambda y, pts, rr: [(loft(catmull(np.array([[x, y, z] for x, z in pts]), 3), np.interp(np.linspace(0, 1, (len(pts) - 1) * 3 + 1), np.linspace(0, 1, len(rr)), rr) * .85, np.interp(np.linspace(0, 1, (len(pts) - 1) * 3 + 1), np.linspace(0, 1, len(rr)), rr), 9, up=(0, 1, 0)), c1), (loft([[pts[-1][0], y, pts[-1][1] + .02], [pts[-1][0] - .015, y, pts[-1][1] - .035], [pts[-1][0] - .022, y, pts[-1][1] - .055]], [.030, .040, .043], [.030, .042, .046], 10, up=(0, 1, 0)), (.02, .015, .012))]
    w = [0, .05, -.03, .02][i]
    bd += leg(.075, [(.20, -.06), (.33, -.16), (.44 + w, -.20), (.38, -.36)], [.085, .052, .034, .025]) + leg(-.075, [(.19, -.06), (.27, -.20), (.33, -.30 + w), (.23, -.41)], [.085, .052, .034, .025]) + leg(.080, [(-.27, -.04), (-.33, -.20), (-.44, -.30), (-.50 - w, -.45)], [.110, .062, .034, .025]) + leg(-.080, [(-.26, -.04), (-.27, -.21), (-.38, -.34), (-.40, -.50)], [.110, .062, .034, .025])
    bd.append((loft(catmull([[-.40, 0, .06], [-.50, .01, .05], [-.57, .02, -.10], [-.54, .0, -.28], [-.60, -.01, -.40]], 4), np.interp(np.linspace(0, 1, 17), [0, .3, .7, 1], [.02, .045, .040, .006]), np.interp(np.linspace(0, 1, 17), [0, .3, .7, 1], [.025, .055, .05, .006]), 9), mn))
    # saddle, blanket, straps with bosses
    t = np.linspace(-1, 1, 9); sd = np.array([[[x, .134 * np.sin(q * 1.9) * (1 + .03 * abs(x)), -.012 + .168 * np.cos(q * 1.9) + (.045 * (abs(x + .02) / .17) ** 2 if abs(q) < .5 else 0)] for q in t] for x in np.linspace(-.17, .13, 7)]); g = Geo(sd, grid_faces(7, 9), np.stack(np.meshgrid(np.arange(7) / 9, np.arange(9) / 9, indexing="ij"), -1), "wood_raw", 60); q = g.V[g.F]; g = g if ((q.mean(1) - A(-.02, 0, -.02)) * np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])).sum() > 0 else g.flip(); bd.append((g, c2)); bd.append((tube([[-.17, .134 * np.sin(q * 1.9), -.012 + .175 * np.cos(q * 1.9) + (.045 if abs(q) < .5 else 0)] for q in t], .011, 6, "wood_raw"), GLD)); bd.append((tube([[.13, .134 * np.sin(q * 1.9), -.012 + .175 * np.cos(q * 1.9) + (.03 if abs(q) < .5 else 0)] for q in t], .011, 6, "wood_raw"), GLD))
    bd.append((loft([[.255, .098 * np.cos(a), .035 + .150 * np.sin(a)] for a in np.linspace(0, 6.283, 17)], .010, .018, 5, up=(1, 0, 0)), GLD))
    # neck with its arch, head with an open mouth and too many teeth
    hd.append((loft(catmull([[.18, 0, .02], [.29, 0, .15], [.37, 0, .29], [.395, 0, .42], [.42, 0, .485]], 3), np.interp(np.linspace(0, 1, 13), [0, .3, .6, 1], [.100, .078, .058, .050]), np.interp(np.linspace(0, 1, 13), [0, .3, .6, 1], [.150, .125, .092, .075]), 14), c1))
    hd.append((loft([[.375, 0, .515], [.40, 0, .510], [.46, 0, .485], [.54, 0, .440], [.62, 0, .390], [.675, 0, .355], [.70, 0, .340]], [.02, .052, .060, .048, .040, .044, .018], [.02, .062, .074, .058, .044, .040, .015], 14, up=(.5, 0, .86)), c1)); hd.append((loft([[.43, 0, .425], [.47, 0, .392], [.54, 0, .332], [.60, 0, .280], [.625, 0, .262]], [.035, .040, .033, .034, .012], [.030, .030, .020, .020, .010], 11, up=(.5, 0, .86)), c1)); hd.append((loft([[.47, 0, .430], [.55, 0, .370], [.63, 0, .310]], [.026, .026, .022], [.040, .042, .036], 8, up=(.5, 0, .86)), (.10, .008, .008)))
    for k in range(9):
        a = (k - 4) / 4; x = .672 - .050 * a * a; hd.append((loft([[x, a * .032, .338 - .008 * a * a], [x - .004, a * .032, .322], [x - .012, a * .031, .302]], [.0048, .0056, .0028], [.006, .007, .003], 6, up=(0, 1, 0)), CRM)); hd.append((loft([[.608 - .046 * a * a, a * .026, .284], [.606 - .046 * a * a, a * .026, .300], [.606 - .046 * a * a, a * .026, .314]], [.0042, .0046, .0022], [.005, .006, .003], 6, up=(0, 1, 0)), CRM))
    for s in (-1, 1):
        hd.append((ball((.468, s * .053, .507), .021, "wood_raw", 10), (.01, .01, .01))); hd.append((tube([[.468 + .026 * np.cos(a), s * .058, .507 + .022 * np.sin(a)] for a in np.linspace(0, 6.283, 11)], .0055, 5, "wood_raw", caps=False), c1)); hd.append((loft([[.395, s * .035, .565], [.392, s * .046, .605], [.402, s * .048, .640], [.410, s * .044, .665]], [.012, .018, .013, .003], [.018, .024, .016, .003], 7, up=(1, 0, 0)), c1)); hd.append((ball((.672, s * .032, .368), .010, "wood_raw", 6), (.05, .005, .005)))
        hd.append((tube(catmull([[.655, s * .042, .345], [.56, s * .053, .425], [.465, s * .064, .455], [.41, s * .060, .47]], 4), .0065, 5, "wood_raw"), GLD)); hd.append((lathe([[0, 0], [.016, .002], [.018, .008], [0, .013]], 9, "wood_raw").rot("x", -90 * s).mv(.468, s * .062, .455), GLD))
    r = rnd(90 + i)
    for k in range(13): q = k / 12; base = A(.38 - .20 * q, 0, .555 - .37 * q); s = -1 if k % 2 else 1; hd.append((loft(catmull([base, base + A(-.055, s * .045, .035), base + A(-.075, s * .085, -.035), base + A(-.045, s * (.090 + .015 * r.random()), -.125 - .03 * r.random())], 3), np.interp(np.linspace(0, 1, 10), [0, .4, 1], [.022, .020, .004]), np.interp(np.linspace(0, 1, 10), [0, .4, 1], [.030, .028, .005]), 6), mn))
    hd.append((loft(catmull([[.395, 0, .575], [.445, .01, .575], [.485, .015, .545], [.505, .01, .505]], 3), [.02, .022, .022, .02, .018, .016, .014, .010, .006, .003], [.014] * 10, 6), mn)); return bd, hd


def tyre():
    """a lorry tyre, a plate of dark skin in it, one hundred and four eyes in a spiral. Its axis is +y"""
    c = POS[BI["tyre"]]; R, W = .97, .17; pr = np.array([(.70, -.13), (.74, -.155), (.83, -.170), (.91, -.150), (.945, -.120), (.955, -.06), (.957, 0), (.955, .06), (.945, .120), (.91, .150), (.83, .170), (.74, .155), (.70, .13), (.685, .08)]) * [R / .957, 1]; g = lathe(pr[::-1], 56, "rubber", uvs=.3); g.crease = 50; q = g.V[g.F]; ce = q.mean(1); o = ce - ce / np.maximum(mm(ce[:, :2], axis=1)[:, None], 1e-6) * [.84, .84, 0] * [1, 1, 0]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * o).sum() > 0 else g.flip(); gs = [g]
    for k in range(52):
        for s in (-1, 1): gs.append(rbox(.020, .062, .105, .005, "rubber").rot("x", s * 24).mv(R + .004, 0, s * .062).rot("z", k * 360 / 52 + (0 if s > 0 else 3.4)))
    for z in (-.171, .171): gs += [lathe([[r_, z - .004], [r_ + .006, z + (.006 if z > 0 else -.006)], [r_ + .012, z - .004]], 48, "rubber") for r_ in (.775, .86)]
    t = merge(gs).rot("x", -90).mv(*c); add("tyre", t)
    # the plate: skin drawn tight in a spiral
    nr, na = 20, 60; rr = np.linspace(0, .725, nr); a = np.linspace(0, 2 * np.pi, na + 1); X = rr[:, None] * np.cos(a); Z = rr[:, None] * np.sin(a); Y = .050 * (1 - (rr / .725) ** 2)[:, None] + .016 * np.sin(rr[:, None] * 58 - a[None] * 1.0); V = np.stack([X, Y, Z], -1); g = Geo(V, grid_faces(nr, na + 1), np.stack([X, Z], -1) / .5, "caro_skin", 70); q = g.V[g.F]; g = g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 1].sum() > 0 else g.flip(); add("tyre", g.mv(*(c + A(0, .055, 0)))); b = lathe([[0, -.02], [.70, -.02], [.70, .0]], 40, "iron").rot("x", 90).mv(*c); add("tyre", b); add("tyre", [rbox(1.40, .05, .07, .006, "iron", "x").rot("y", k * 60).mv(*(c - A(0, .05, 0))) for k in range(3)])
    # eyes: a dome each, the shader draws ball and lids on it. Sizes grow towards the rim
    n = 104; m = 7; out = []; r = .045; ang = 0.0; pos = []
    b_ = .100 / (2 * np.pi)
    for i in range(n): pos.append((r, ang)); sz = .030 + .020 * (r / .70); d = sz * 2.05; ang += d / max(np.hypot(r, b_), .03); r = .045 + b_ * ang * 1.0
    k = .665 / pos[-1][0]; rs = rnd(3)
    for i, (r, an) in enumerate(pos):
        r *= k; sz = (.027 + .021 * min(r / .66, 1)) * rs.uniform(.90, 1.10); x, z = r * np.cos(an), r * np.sin(an); y = .055 + .050 * (1 - (r / .725) ** 2) - .012; u = np.linspace(-1, 1, m + 2); uu, vv = np.meshgrid(u, u, indexing="ij"); s = np.maximum(np.abs(uu), np.abs(vv)); l = np.hypot(uu, vv) + 1e-9; px, pz = uu * s / l, vv * s / l; h = np.sqrt(np.clip(1 - (px ** 2 + pz ** 2) * .96, 0, 1)); tl = an + np.pi / 2 + rs.uniform(-.25, .25); X = px * np.cos(tl) - pz * np.sin(tl); Z = px * np.sin(tl) + pz * np.cos(tl); V = np.stack([x + X * sz * 1.18, y + h * sz * .80, z + Z * sz * 1.18], -1) + c; f = grid_faces(m + 2, m + 2); g = Geo(V, f, np.stack([px, pz], -1), "caro_eye", 180); q = g.V[g.F]; g = g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 1].sum() > 0 else g.flip(); PART.append((g, "tyre", np.zeros((len(g.V), 3)), np.stack([np.full(px.size, i / (n - 1)), px.ravel(), pz.ravel(), np.full(px.size, (tl / (2 * np.pi)) % 1)], -1)))
    for q in ((-1.42, .16, 3.34), (-1.30, .10, 3.62)): add("torso", tube([q, c + A(.0, -.12, 0)], .045, 9, "iron"))
    add("torso", spring(A(-1.1, .12, 3.40), c + A(.1, -.14, -.35), .06, .011)); add("tyre", lathe([[0, -.20], [.10, -.20], [.12, -.14], [.12, -.02], [0, -.02]], 14, "iron").rot("x", -90).mv(*c))


def limbs():
    for s in "LR":
        a, e, h = (J[k + s] for k in ("arm", "fore", "hand")); sd = 31 if s == "L" else 47; sg = -1 if s == "L" else 1; cols = (None, None, RED, BLU) if s == "L" else (None, YEL, YEL, RED)
        # upper arm: on the right side a length of slide, on the left a ladder
        put(f"arm{s}", bundle(a, e, 8, .18, .14, sd, .07, (.022, .042), cols, 3)); d = (e - a) / mm(e - a)
        if s == "R":
            pr = np.array([(-.17, .10), (-.155, .105), (-.145, .02), (-.10, 0), (.10, 0), (.145, .02), (.155, .105), (.17, .10)]); p = catmull([a - d * .16 + A(0, 0, .16), (a + e) / 2 + A(0, .02, .20), e + d * .10 + A(0, 0, .10)], 5); g = sweep(pr, p, "iron"); add("armR", g, YEL); b = g.copy().flip(); b.V[:, 2] -= .010; add("armR", b, None)
        else:
            u = np.cross(d, [0, 0, 1.0]); u /= mm(u); [add("armL", tube([a + u * k + A(0, 0, .10), e + u * k + A(0, 0, .08)], .022, 8, "iron"), BLU) for k in (-.15, .15)]; [add("armL", tube([a + d * q - u * .15 + A(0, 0, .095), a + d * q + u * .15 + A(0, 0, .095)], .015, 7, "iron"), None) for q in (.15, .38, .61, .84)]
        [add(f"arm{s}", ball(q, .16, "iron", 12)) for q in (a,)]; add(f"fore{s}", ball(e, .135, "iron", 12)); add(f"fore{s}", spring(e + A(sg * .06, .05, -.02), h + A(sg * .05, .02, .30), .040, .008))
        put(f"fore{s}", bundle(e, h, 9, .15, .105, sd + 1, .06, (.018, .036), cols, 4)); r = rnd(sd + 2); d2 = (h - e) / mm(h - e)
        for k in range(5): q = e + (h - e) * (.12 + .18 * k); g = rbox(.17 * r.uniform(.7, 1.2), .008, .22 * r.uniform(.8, 1.3), .002, "iron"); g.V = g.V @ (rot_small(r, .5)).T + q + A(sg * .07, .15, .0) * r.uniform(.8, 1.2); add(f"fore{s}", g, cols[r.integers(4)])
        add(f"hand{s}", ball(h, .085, "iron", 12)); pm = rbox(.33, .035, .24, .008, "iron"); M = np.stack([A(1, 0, 0), np.cross(d2, [1, 0, 0]) / mm(np.cross(d2, [1, 0, 0])), d2], 1); pm.V = pm.V @ M.T + h + d2 * .10 + A(0, .03, 0); add(f"hand{s}", pm, RED if s == "R" else BLU); put(f"hand{s}", bundle(h - d2 * .10, h + d2 * .24, 7, .09, .13, sd + 3, .03, (.014, .024), (None,), 1))
        for k in range(4):
            q, t = FING[s, k]; tip = t + A((k - 1.5) * .02 * sg, .02, -.42 + .03 * abs(k - 1.5)); add(f"f{s}{k}", tube(catmull([q - (t - q) * .12, (q + t) / 2 + A(0, .035, 0), t], 4), np.linspace(.038, .027, 9), 8, "iron"), [None, RED, None, YEL][k] if s == "R" else [None, BLU, None, None][k]); add(f"f{s}{k}", ball(q, .046, "iron", 8)); add(f"g{s}{k}", ball(t, .037, "iron", 8)); add(f"g{s}{k}", tube(catmull([t, t + A(0, .045, -.14), t + A(0, .035, -.28), tip], 4), np.interp(np.linspace(0, 1, 13), [0, .5, 1], [.028, .020, .003]), 7, "iron")); add(f"f{s}{k}", rbox(.055, .012, .17, .003, "iron").mv(*((q + t) / 2 + A(0, .055, 0))), None)
        # legs: pipes and boards of the swing frame, a foot of mud and iron
        a, e, f = (J[k + s] for k in ("thigh", "shin", "foot")); sd += 100; cols = (None, None, BLU, RED); add(f"thigh{s}", ball(a, .21, "iron", 12)); put(f"thigh{s}", bundle(a, e, 10, .23, .20, sd, .08, (.026, .050), cols, 4)); add(f"shin{s}", ball(e, .17, "iron", 12)); put(f"shin{s}", bundle(e, f, 11, .20, .27, sd + 1, .07, (.024, .046), cols, 6)); add(f"thigh{s}", spring(a + A(sg * .12, .10, 0), e + A(sg * .04, .12, .05), .055, .011)); add(f"shin{s}", spring(e + A(0, -.12, 0), f + A(0, -.13, .12), .05, .010))
        for k in range(4): r = rnd(sd + 9 + k); q = e + (f - e) * (.1 + .24 * k); g = rbox(.28 * r.uniform(.8, 1.2), .010, .34, .003, "iron"); g.V = g.V @ rot_small(r, .45).T + q + A(sg * .06, .20, 0); add(f"shin{s}", g, cols[r.integers(4)])
        n = 18; U, Vv = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, 1, 9), indexing="ij"); rr = (.37 + .06 * np.sin(U * 3 + sd) + .035 * np.sin(U * 7)) * (1 - Vv ** 1.6 * .72); V = np.stack([rr * np.cos(U), rr * np.sin(U) * 1.18 + .05, -.16 + Vv * .30 + .015 * np.sin(U * 5 + Vv * 9)], -1); g = Geo(V, grid_faces(n + 1, 9), np.stack([U * .3, Vv * .4], -1), "ground", 70); q = g.V[g.F]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * q.mean(1))[:, :2].sum() > 0 else g.flip(); add(f"foot{s}", g.mv(*f))
        for k in range(4): x = (k - 1.5) * .125; add(f"foot{s}", tube(catmull([f + A(x * .6, .10, .10), f + A(x, .30, .11), f + A(x * 1.25, .47, -.02), f + A(x * 1.32, .54, -.15)], 4), np.interp(np.linspace(0, 1, 13), [0, .5, 1], [.036, .028, .008]), 8, "iron"))
        add(f"foot{s}", ball(f + A(0, 0, .05), .12, "iron", 12)); put(f"foot{s}", bundle(f + A(-.2, -.25, -.06), f + A(.22, -.12, .02), 4, .05, .05, sd + 6, .05, (.012, .02), (None,), 2))
    # the pelvis: everything that came out of the ground with it
    put("body", bundle([-.70, 0, 1.68], [.70, 0, 1.70], 11, .24, .24, 201, .10, (.024, .048), (None, None, RED, BLU), 4)); put("body", bundle([0, -.55, 1.66], [0, .55, 1.70], 7, .20, .18, 202, .10, (.018, .032), (None, None, YEL), 3)); add("body", lathe([[0, 1.38], [.10, 1.40], [.16, 1.50], [.16, 1.86], [.30, 1.88], [.30, 1.93], [0, 1.93]], 18, "iron")); r = rnd(77)
    for k in range(9): a = r.uniform(0, 6.28); q = A(.45 * np.cos(a), .45 * np.sin(a), 1.62); add("body", tube(catmull([q, q * [1.3, 1.3, 1] + A(0, 0, -.16), q * [1.15, 1.15, 1] + A(r.normal(0, .08), r.normal(0, .08), -.42 - .2 * r.random())], 4), np.linspace(.020, .006, 9), 6, "wood_raw"))
    for a_, b_, d in (((-.8, .9, 1.88), (.75, .95, 1.88), .30), ((.9, .7, 1.88), (.6, -.9, 1.88), .34), ((-1.0, .55, 1.88), (-.6, -1.0, 1.88), .30)): add("body", chain(sag(a_, b_, d, 12), .085, .0100))


def dangling():
    for i, (p, q, l) in enumerate(CH):
        q = A(*q); m = q - A(0, 0, l * .5); e = q - A(0, 0, l); add(f"ch{i}", chain([q, m], .070, .0092)); add(f"cd{i}", chain([m, e], .070, .0092))
        if i == 0: add("cd0", rbox(.46, .20, .036, .006, "wood_raw", "x").mv(*(e - A(-.20, 0, .02))), RED); add("cd0", tube([e + A(0, .08, 0), e + A(0, 0, .06), e + A(0, -.08, 0)], .007, 5, "iron"))
        elif i == 5: add("cd5", lathe([[0, -.13], [.05, -.13], [.085, -.09], [.09, .02], [.06, .10], [.02, .12], [0, .12]], 12, "iron").mv(*(e - A(0, 0, .10))), None)
        elif i in (3, 7): add(f"cd{i}", tube(catmull([e, e - A(0, .0, .07), e - A(0, .06, .12), e - A(0, .10, .06)], 4), np.linspace(.013, .005, 13), 7, "iron"))


def rag(bone, top, d, w, L, col, seed):
    """a strip of the old tent: hangs from two points, torn at the bottom. UV.y = how far down (the shader moves it)"""
    r = rnd(seed); nu, nv = 6, 12; top = np.asarray(top, float); d = np.asarray(d, float); d /= mm(d); n = np.cross(d, [0, 0, 1.0]); u = np.linspace(0, 1, nu + 1); v = np.linspace(0, 1, nv + 1); end = 1 - .45 * np.abs(np.sin(u * 7 + seed)) - .12 * r.random(nu + 1); V = np.array([[top + d * (w * (a - .5) * (1 - .35 * b)) - A(0, 0, L * b * e) + n * (.05 * np.sin(a * 9 + seed + b * 2) * (.3 + b)) for b in v] for a, e in zip(u, end)]); g = Geo(V, grid_faces(nu + 1, nv + 1), np.stack([np.repeat(u[:, None] * w, nv + 1, 1), np.outer(end, v)], -1), "caro_rag", 180); c = np.tile(np.array(col), (len(g.V), 1)); c[(np.repeat(u, nv + 1) * 3).astype(int) % 2 == 1] = CRM; PART.append((g, bone, c, None))


def rags():
    for i, (b, p, d, w, L, c) in enumerate((("torso", (1.18, .98, CZ), (-.6, .8, 0), .42, .74, RED), ("torso", (-1.05, 1.12, CZ - .02), (.8, .5, 0), .36, .95, BLU), ("torso", (0, -1.52, CZ), (1, 0, 0), .60, 1.05, RED), ("torso", (-1.3, -.8, CZ), (-.5, .8, 0), .44, .8, RED), ("armR", (1.75, .20, 2.92), (.8, .15, -.4), .55, .60, RED), ("foreL", (-2.10, .62, 2.0), (-.2, .6, -.7), .40, .50, BLU), ("body", (.55, .55, 1.86), (.8, -.6, 0), .42, .62, RED), ("body", (-.75, .35, 1.86), (.3, 1, 0), .38, .55, YEL), ("shinR", (1.05, .5, .95), (1, -.2, 0), .26, .42, RED))): rag(b, p, d, w, L, c, 11 + i * 3)
    r = rnd(66)                                                                              # boards of the old booth, thrown on the deck and leaning on the middle
    for i in range(13):
        a = r.uniform(-.9, 2.4) if i < 9 else r.uniform(2.6, 5.2); q = A(np.sin(a) * .1 + .72 * np.cos(a), .72 * np.sin(a) + .12, DZ + .24); L = r.uniform(.6, 1.15); g = rbox(r.uniform(.11, .20), .022, L, .004, "wood_raw").rot("x", r.uniform(24, 62)).rot("y", r.uniform(-24, 24)).rot("z", np.degrees(a) + 90 + r.uniform(-30, 30)); g.V[:, 2] -= g.V[:, 2].min(); add("deck", g.mv(q[0], q[1], DZ + .002), [YEL, BLU, None, RED, YEL, CRM][i % 6])


def ao(P, F, spp=48):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", 2)); w = sc.world = bpy.data.worlds.new("w"); w.light_settings.distance = 1.1
    me = bpy.data.meshes.new("c"); me.from_pydata(P.tolist(), [], F.tolist()); me.update(); ob = bpy.data.objects.new("c", me); sc.collection.objects.link(ob); me.color_attributes.new("ao", "FLOAT_COLOR", "POINT"); me.color_attributes.active_color = me.color_attributes["ao"]; m = bpy.data.materials.new("m"); m.use_nodes = True; me.materials.append(m); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    gd = bpy.data.meshes.new("g"); gd.from_pydata([(-8, -8, 0), (8, -8, 0), (8, 8, 0), (-8, 8, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new("g", gd); sc.collection.objects.link(g)
    bpy.ops.object.bake(type="AO", target="VERTEX_COLORS"); a = np.empty(len(P) * 4, np.float32); me.color_attributes["ao"].data.foreach_get("color", a); return a.reshape(-1, 4)[:, 0]


def main():
    out = sys.argv[1]; t0 = time.time(); crown(); drum(); deck(); tyre(); limbs(); dangling(); rags()
    for i in range(4):
        add("deck", tube([[HP[i][0], HP[i][1], DZ], [HP[i][0], HP[i][1], CZ + .05]], .023, 10, "iron"), GLD); tw = np.linspace(0, 1, 70); add("deck", tube([[HP[i][0] + .024 * np.cos(q * 60), HP[i][1] + .024 * np.sin(q * 60), DZ + q * (CZ - DZ)] for q in tw], .0065, 4, "iron"), GLD); bd, hd = horse(i)
        for lst, b in ((bd, f"horse{i}"), (hd, f"hhead{i}")): put(b, [(g.rot("z", HA[i] + 90).mv(*HP[i]), c) for g, c in lst])
    W = []; cols = {}
    for g, b, c, ey in PART:
        # colours and eye numbers travel through the welding by position in the soup
        for m in dict.fromkeys(g.M.tolist()):
            q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(g.M == m); used = np.unique(q.F); q.L = c[:, :2].astype(np.float32); w = RM.weld_keep(q, c, ey) if hasattr(RM, "weld_keep") else weld2(q, c, ey); W.append((m, b, w))
    P = np.concatenate([w["P"] for *_, w in W]); n = np.cumsum([0] + [len(w["P"]) for *_, w in W]); F = np.concatenate([w["F"] + k for (*_, w), k in zip(W, n)]); print("built", len(F), "tris", len(P), "verts", f"{time.time() - t0:.1f}s", flush=True); O = ao(P + np.concatenate([w["N"] for *_, w in W]) * 1e-4, F); O = np.clip(O, 0, 1) ** .9; prims = {}
    for (m, b, w), k in zip(W, n):
        q = prims.setdefault(m, []); ne = len(w["P"]); col = np.c_[np.sqrt(np.clip(w["C"], 0, 1)), O[k:k + ne]]; at = dict(POSITION=Y(w["P"]), NORMAL=Y(w["N"]), TEXCOORD_0=np.stack([w["UV"][:, 0], 1 - w["UV"][:, 1]], -1), JOINTS_0=np.tile(np.array([BI[b], 0, 0, 0], np.uint8), (ne, 1)), WEIGHTS_0=np.tile(np.array([255, 0, 0, 0], np.uint8), (ne, 1)), COLOR_0=(col * 255 + .5).astype(np.uint8))
        if w["E"] is not None: at["_EYE"] = w["E"].astype(np.float32)
        q.append((at, w["F"]))
    pr = []
    for m, l in prims.items(): nn = np.cumsum([0] + [len(a["POSITION"]) for a, _ in l]); pr.append(dict(node="body_mesh", mat=m, attr={k: np.concatenate([a[k] for a, _ in l]) for k in l[0][0]}, idx=np.concatenate([f + q for (_, f), q in zip(l, nn)])))
    par = [(-1 if b[1] is None else BI[b[1]]) for b in B]; PY = Y(POS); loc = np.array([PY[i] - (PY[p] if p >= 0 else 0) for i, p in enumerate(par)]); ibm = np.tile(np.eye(4).ravel(), (len(PY), 1)); ibm[:, 12:15] = -PY; os.makedirs(out, exist_ok=True)
    RM.write_glb(f"{out}/carousel.glb", pr, dict(name="carousel", joints={k: [round(float(x), 4) for x in p] for k, p in zip(NAMES, POS)}, parents=par, chains=[[p, l] for p, _, l in CH], deck=DZ, crown=CZ), skins=dict(names=NAMES, parents=par, local=loc, ibm=ibm)); print({k["mat"]: len(k["idx"]) for k in pr}, "total", sum(len(k["idx"]) for k in pr), "bones", len(B), f"{time.time() - t0:.0f}s")


def Y(a): return np.stack([a[..., 0], a[..., 2], -a[..., 1]], -1).astype(np.float32)
def weld2(g, c, e):
    q = np.round(g.V * 2e4); t = q[g.F]; k = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g.keep(np.linalg.norm(k, axis=1) > 1e-3); N = corner_normals(g.V, g.F, g.crease).reshape(-1, 3); f = g.F.ravel(); X = [np.round(g.V[f] * 2e4), np.round(N * 200), np.round(g.UV[f] * 8192), np.round(c[f] * 255)] + ([np.round(e[f] * 4096)] if e is not None else [])
    k = np.concatenate(X, 1).astype(np.int64); k = np.ascontiguousarray(k).view(np.dtype((np.void, k.dtype.itemsize * k.shape[1]))).ravel(); _, i, inv = np.unique(k, return_index=True, return_inverse=True); return dict(P=g.V[f][i].astype(float), N=N[i], UV=g.UV[f][i], C=c[f][i], E=None if e is None else e[f][i], F=inv.reshape(-1, 3))


if __name__ == "__main__": main()
