"""python tools/art/bigcar.py OUTDIR [--quick]   the Carousel after it has eaten the playground: 8.9 m to the tip of its pole -> bigcar.glb
Same rules as carousel.py (one bone a piece, COLOR_0 = enamel + occlusion, front +y, its own left -x), only the slide bends (two bones).
slide = its spine (spineA/B) · swings = its ribs (ribsL/R) · climbing dome = right shoulder (gym) · tyre with the eyes = left shoulder · park bench on the left arm (bench) · carved face with a jaw and one glass eye (face, jaw, eyeA)
two doors in the drum (doorL/R) with the belly behind them, the pole through everything (pole), bulbs that run (caro_bulb: rgb colour, a = its number)"""
import sys, os, time, pickle
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from kit import *
from kit import _pt
import room as RM, carousel as C, playground as PG, horse as HO
from carousel import RED, YEL, BLU, CRM, GRN, GLD, PNK, A, mm, rnd, loft, ball, chain, sag, spring, bundle, rot_small, between
unit = lambda q: np.asarray(q, float) / (mm(q) + 1e-12); QUICK = "--quick" in sys.argv; LO = "--lo" in sys.argv; HERE = os.path.dirname(os.path.abspath(__file__))
C.tube = lambda path, r, seg=10, *a, **k: tube(path, r, min(seg, 7), *a, **k)      # its limbs are seen from metres away
if LO:                                                                                        # the copy for phones: plain boxes, pipes with five sides, nothing smaller than a hand
    import kit
    _t, _l = kit.tube, kit.lathe
    def tube(path, r, seg=10, *a, **k):
        p = np.asarray(path, float); q = np.ndim(r) and len(np.atleast_1d(r)) == len(p); s = slice(None, None, 2) if len(p) > 8 and len(p) % 2 else slice(None); return _t(p[s], np.asarray(r)[s] if q else r, max(4, min(seg, 5)), *a, **k)
    def lathe(prof, seg=24, *a, **k): return _l(prof, max(6, int(seg * .5)), *a, **k)
    def rbox(sx, sy, sz, b=.004, mat="oak_dark", grain="z", uvs=None, open_=""): g = box12(sx, sy, sz); g.UV = np.stack([g.V[:, 0] + g.V[:, 1], g.V[:, 2] + g.V[:, 1]], -1) / TILE.get(mat, 1.); g.M[:] = mat; return g
    for m_ in (C, PG): m_.tube, m_.lathe, m_.rbox = tube, lathe, rbox
def box12(x, y, z): V = np.array([[a, b, c] for a in (-x / 2, x / 2) for b in (-y / 2, y / 2) for c in (-z / 2, z / 2)]); return Geo(V, [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]], V[:, :2] * 9, "iron", 30)
BLK, WHT, TEAL = (.012, .011, .010), (.62, .58, .48), (.03, .22, .22)

DZ, CZ, RD, RC, TOP = 3.45, 6.02, 2.70, 2.50, 9.55
B = [("root", None, (0, 0, 0)), ("body", "root", (0, 0, 3.05)), ("deck", "body", (0, 0, DZ)), ("torso", "body", (0, 0, 3.62)), ("tyre", "torso", (-2.62, .62, 6.40)), ("pole", "body", (0, 0, 3.62)), ("spineA", "body", (0, -1.0, 2.9)), ("spineB", "torso", (0, -2.6, 5.2)), ("ribsL", "torso", (-.30, -2.42, 4.8)), ("ribsR", "torso", (.30, -2.42, 4.8)),
     ("doorL", "torso", (-.70, .70, 4.3)), ("doorR", "torso", (.70, .70, 4.3)), ("face", "torso", (0, 2.20, 6.45)), ("jaw", "face", (0, 2.02, 6.10)), ("eyeA", "face", (-.248, 2.545, 6.605)), ("gym", "torso", (2.42, .02, 5.95))]
HA = [35, 125, 215, 305]; HS = .86; HP = [A(1.86 * np.cos(np.radians(a)), 1.86 * np.sin(np.radians(a)), DZ + .30 + .22 * (i % 2)) for i, a in enumerate(HA)]
def hrot(i): t = np.radians(HA[i]); c, s = np.cos(t), np.sin(t); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])                     # the horse looks along the ring, against the clock
for i in range(4): B += [(f"horse{i}", "deck", tuple(HP[i])), (f"hneck{i}", f"horse{i}", tuple(HP[i] + hrot(i) @ HO.HEAD[HO.BI["neck1"]] * HS)), (f"hhead{i}", f"hneck{i}", tuple(HP[i] + hrot(i) @ HO.HEAD[HO.BI["neck2"]] * HS))]
J = dict(armL=A(-2.05, .20, 5.50), foreL=A(-3.62, .62, 4.30), handL=A(-4.02, 1.86, 2.72), armR=A(2.20, .15, 5.62), foreR=A(3.92, .50, 4.62), handR=A(4.40, 1.72, 2.92), thighL=A(-.92, .03, 2.86), shinL=A(-1.98, .78, 1.74), footL=A(-1.78, -.03, .30), thighR=A(.92, .03, 2.86), shinR=A(1.90, .82, 1.68), footR=A(1.72, .03, .30))
for s in "LR": B += [(f"arm{s}", "torso", J["arm" + s]), (f"fore{s}", f"arm{s}", J["fore" + s]), (f"hand{s}", f"fore{s}", J["hand" + s])]
B += [("bench", "foreL", tuple((J["foreL"] + J["handL"]) / 2 + A(-.42, .22, .10)))]
FING = {}
for s in "LR":
    h = J["hand" + s]; d = unit(h - J["fore" + s]); sg = -1 if s == "L" else 1
    for k in range(5):
        if k < 4: q = h + d * .34 + A((k - 1.5) * .185 * sg, .06 - .05 * abs(k - 1.5), 0); e = .09 * (k - 1.5) * sg; L = [.52, .60, .58, .46][k]; t = q + A(e, .20, -L); u = t + A(e * .5, .07, -L * .84); v = u + A(e * .2, -.13, -L * .80)
        else: q = h + d * .04 + A(-.30 * sg, .10, -.02); t = q + A(-.16 * sg, .26, -.34); u = t + A(-.04 * sg, .16, -.34); v = u + A(.05 * sg, .02, -.34)
        FING[s, k] = (q, t, u, v); B += [(f"f{s}{k}", f"hand{s}", q), (f"g{s}{k}", f"f{s}{k}", t), (f"t{s}{k}", f"g{s}{k}", u)]
for s in "LR": B += [(f"thigh{s}", "body", J["thigh" + s]), (f"shin{s}", f"thigh{s}", J["shin" + s]), (f"foot{s}", f"shin{s}", J["foot" + s])]
# what hangs: swings on the ribs, hooks and buckets on chains
CH = [("ribsL", (-1.66, 2.36, 4.86), 1.75), ("ribsL", (-2.72, 1.05, 5.05), 1.45), ("ribsR", (1.74, 2.30, 5.02), 1.95), ("ribsR", (2.76, .92, 5.20), 1.55), ("armL", (-2.95, .42, 4.72), 1.30), ("armR", (3.15, .34, 5.05), 1.45), ("foreR", (4.14, 1.05, 3.85), .95), ("body", (1.18, 1.22, 3.10), 1.15), ("body", (-1.05, 1.30, 3.10), .95), ("body", (.2, -1.5, 3.1), 1.05), ("torso", (-.98, 2.45, CZ - .1), .85), ("gym", (3.35, .45, 5.75), 1.05)]
for i, (p, q, l) in enumerate(CH): B += [(f"ch{i}", p, q), (f"cd{i}", f"ch{i}", A(*q) - A(0, 0, l * .5))]
NAMES = [b[0] for b in B]; BI = {n: i for i, n in enumerate(NAMES)}; POS = np.array([np.asarray(b[2], float) for b in B])

PART = []                                                                                     # Geo, bone or (J, K), colour per vertex, eye
def add(bone, g, col=None, eye=None):
    if isinstance(g, (list, tuple)): g = merge(list(g))
    c = np.zeros((len(g.V), 3)); c[:] = col if col is not None else 0; PART.append((g, bone, c, eye)); return g
def put(bone, lst): [add(bone, g, c) for g, c in lst]
IR = dict(pl_r=RED, pl_y=YEL, pl_b=BLU, pl_g=GRN, pl_w=CRM, brass=GLD, iron=None, steel_b=None, treadp=None, enamel_g=GRN, mirrored=None); WO = dict(pw_r=RED, pw_y=YEL, pw_b=BLU, pw_g=GRN, pw_w=CRM, wood_raw=None, oak_floor=None); OTHER = dict(tyre="rubber", cslab="ground", con_b="ground", con_y="ground")
def wear(bone, g, over={}):
    """a piece of the playground (PG) as part of its body: old paint becomes enamel"""
    for m in dict.fromkeys(g.M.tolist()):
        q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(g.M == m); u, inv = np.unique(q.F, return_inverse=True); r = Geo(q.V[u], inv.reshape(-1, 3), q.UV[u], "iron", 60); r.crease = q.crease; r.M = np.full(len(r.F), "iron", object); c = None
        if m in over: c = over[m]
        elif m in IR: c = IR[m]
        elif m in WO: c = WO[m]; r.M[:] = "wood_raw"
        elif m in OTHER: r.M[:] = OTHER[m]
        else: continue
        add(bone, r, c)
def aim(g, o, d, up=(0, 0, 1)): return PG.aim(g, o, d, up)
def graft(fn, old, new, k, only=None, bones=None):
    """run a function of the small Carousel and carry what it made to a new place, k times as large"""
    C.PART = []; fn(); out = C.PART
    for g, b, c, e in out:
        if only and b not in only: continue
        g = g.copy(); g.V = (g.V - old) * k + new; g.UV = g.UV * k if "caro_eye" not in set(g.M.tolist()) and "caro_skin" not in set(g.M.tolist()) else g.UV; PART.append((g, (bones or {}).get(b, b), c, e))
NB = [0]
def bulb(bone, o, d, col=None, r=.030, dead=.16, seed=0):
    q = rnd(seed + NB[0] * 7).random(); s_, l = PG.bulb(o, d, "fbulb_w", r); s_.M[:] = "iron"; add(bone, s_); NB[0] += 1
    if q < dead * .3: return
    c = col if col is not None else [(1, .72, .38), (1, .10, .05), (1, .60, .08), (.25, .55, 1)][NB[0] % 4]; l = l.copy(); l.M[:] = "caro_bulb"; g = add(bone, l, np.array(c) ** 2 if False else c); PART[-1] = (g, bone, np.c_[PART[-1][2], np.full(len(g.V), 0. if q < dead else .02 + .97 * ((NB[0] * .618) % 1))], None)


# ---- the crown ----------------------------------------------------------------------------------------------------------------------------------------------
N12 = 12; ang = lambda k: np.radians(k * 30 + 15); PK = lambda k, r=RC, z=CZ: A(r * np.cos(ang(k)), r * np.sin(ang(k)), z)
def volute(c, x, y, r, turns=1.6, th=.022, sg=1): t = np.linspace(0, 1, 18); a = sg * t * turns * 6.283; q = r * (1 - t) ** 1.2 + .012; return tube([c + x * (q_ * np.cos(b)) + y * (q_ * np.sin(b)) for q_, b in zip(q, a)], np.linspace(th, th * .7, 18), 6, "wood_raw")
def crown():
    r = rnd(5); cols = [RED, BLU, None, None, RED, YEL, BLU, RED, BLU, YEL, RED, YEL]; gone, low = {6}, {1, 5, 9}
    for k in range(N12):
        a, b = PK(k), PK(k + 1); m = (a + b) / 2; out = unit(m * [1, 1, 0]); al = unit(b - a); W = mm(b - a); up_ = A(0, 0, 1)
        if k in gone: add("torso", tube(catmull([a, a + al * .3 + out * .10 + A(0, 0, -.08), a + al * .52 + out * .3 + A(0, 0, -.3)], 4), .030, 8, "iron")); continue
        front = k in (2, 3); nx, ny = 24, 12; t = np.linspace(0, 1, nx + 1); s = np.linspace(0, 1, ny + 1); top = .62 + .26 * np.exp(-((t - .5) / .19) ** 2) + .055 * np.cos((t - .5) * 4 * np.pi) - (.30 * np.abs(np.sin(t * 7 + k)) * (t > .35) + .10 * (t > .62) if k in low else 0); Z = -.10 + s[None] * (top + .10)[:, None]; V = a + (t * W)[:, None, None] * al + Z[..., None] * up_ + (.055 * np.sin(s * np.pi)[None] + .03)[..., None] * out
        f = Geo(V, grid_faces(nx + 1, ny + 1), np.stack([np.repeat((t * W)[:, None], ny + 1, 1), Z], -1) / .9, "base", 60); q = f.V[f.F]; f = f if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) @ out).sum() > 0 else f.flip(); back = f.copy().flip(); back.V = back.V - out * .032; back.M[:] = "wood_raw"; add("torso", back)
        if not front:
            X = lambda c: ((c - m) @ al, c[:, 2] - CZ - .33); ov = lambda c, e=1.: ((X(c)[0] / .40) ** 2 + (X(c)[1] / .235) ** 2) ** .5 - e; f = PG.cut(f, lambda c: ov(c, 1.0), "oval"); f = PG.cut(f, lambda c: np.maximum(ov(c, 1.16), -ov(c, 1.0)), "ring")
            if k % 3 == 0: f = PG.cut(f, lambda c: np.maximum(-ov(c, 1.16), np.sin(np.arctan2(X(c)[1] + .2, X(c)[0]) * 13)), "ray")
            else: f = PG.cut(f, lambda c: np.maximum(-ov(c, 1.16), np.abs(((X(c)[0] / .16 + X(c)[1] / .2) % 2) - 1) + np.abs(((X(c)[0] / .16 - X(c)[1] / .2) % 2) - 1) - .62), "ray")
            f = PG.cut(f, lambda c: np.maximum(ov(c, 1.0), X(c)[1] + .06 + .05 * np.sin(X(c)[0] * 11 + k)), "hill"); f = PG.cut(f, lambda c: np.maximum(ov(c, 1.0), np.hypot(X(c)[0] - .13, X(c)[1] - .08) - .055), "sun")
            cm = dict(base=cols[k], oval=[TEAL, CRM][k % 2], ring=GLD, ray=[CRM, YEL, CRM][k % 3] if cols[k] != YEL else RED, hill=GRN, sun=YEL if k % 2 == 0 else RED)
        else: cm = dict(base=RED)
        for m_ in dict.fromkeys(f.M.tolist()): q = f.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(f.M == m_); u, inv = np.unique(q.F, return_inverse=True); add("torso", Geo(q.V[u], inv.reshape(-1, 3), q.UV[u], "wood_raw", 60), cm[m_])
        o = lambda t_, z_, w=.04: a + al * (t_ * W) + A(0, 0, z_) + out * w; add("torso", tube([o(t_, z_ + .005, .03) for t_, z_ in zip(t, top)], .026, 7, "wood_raw"), GLD); add("torso", tube([o(0, -.08), o(1, -.08)], .030, 8, "wood_raw"), GLD); add("torso", tube([o(0, .02, .055), o(1, .02, .055)], .013, 6, "wood_raw"), CRM)
        if not front:
            e = np.linspace(0, 6.283, 29); add("torso", tube([m + al * (.42 * np.cos(q)) + A(0, 0, .33 + .25 * np.sin(q)) + out * .088 for q in e], .017, 6, "wood_raw", caps=False), GLD); [add("torso", volute(m + al * (s_ * .50) + A(0, 0, .14) + out * .08, al * s_, up_, .095), GLD) for s_ in (-1, 1)]; [add("torso", volute(m + al * (s_ * .47) + A(0, 0, .52) + out * .08, al * s_, -up_, .075), GLD) for s_ in (-1, 1)]
            if k not in low: [add("torso", loft([m + out * .05 + A(0, 0, .60), m + out * .10 + al * (np.sin(q) * .10) + A(0, 0, .62 + np.cos(q) * .12), m + out * .06 + al * (np.sin(q) * .17) + A(0, 0, .60 + np.cos(q) * .21)], [.012, .030, .012], [.012, .020, .008], 6), GLD) for q in np.linspace(-1.2, 1.2, 7)]
        for i in range(7 if not front else 0):
            t_ = (i + .5) / 7; z_ = np.interp(t_, t, top); bulb("torso", o(t_, z_ + .02, .05), unit(out * .7 + up_), dead=.2, seed=k)
        for i in range(6): t_ = (i + .5) / 6; bulb("torso", o(t_, -.10, .05), unit(out * .5 - up_), (1, .70, .36), dead=.16, seed=k + 40)
        for i in range(5):                                                                    # boards of the fringe
            if r.random() < .30: continue
            c = o((i + .5) / 5, -.10, .0); h_ = r.uniform(.24, .34); g = Geo(*prism([(-.10, 0), (.10, 0), (.10, -h_ * .55), (0, -h_), (-.10, -h_ * .55)], .018), "wood_raw", 30); M = np.stack([al, up_, out]); th = r.normal(0, .10); R_ = np.array([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1.]]); g.V = (g.V @ R_.T) @ M + c; add("torso", g, [cols[k] or RED, CRM][i % 2]); add("torso", ball(tuple(c + (A(0, -h_, 0) @ R_.T) @ M), .022, "wood_raw", 8), GLD)
    for k in range(N12):
        if k in (3, 7): continue
        q = PK(k, RC + .05); add("torso", lathe([[.0, -.24], [.05, -.21], [.065, -.15], [.036, -.10], [.056, -.05], [.056, .60], [.080, .65], [.080, .70], [.042, .75], [.066, .83], [.050, .92], [0, .98]], 12, "wood_raw").mv(*q), GLD); add("torso", tube(catmull([A(0, 0, 7.62), (A(0, 0, 7.62) + PK(k, RC, CZ + .50)) / 2 + A(0, 0, .10), PK(k, RC, CZ + .50)], 3), .040, 8, "iron")); add("torso", tube([A(0, 0, CZ + .04), PK(k, RC, CZ)], .036, 7, "iron"))
    for rr, z in ((RC * .985, CZ + .0), (RC * .55, CZ + .02), (RC * .55, 7.10)): a = np.linspace(0, 6.283, 49); add("torso", tube(np.stack([rr * np.cos(a), rr * np.sin(a), 0 * a + z], 1), .030, 7, "iron", caps=False))
    # striped cloth of the roof, what the wind has left of it
    for k in range(N12):
        if k in (5, 9): continue
        u0, u1 = [(.0, 1), (.02, .96), (.0, 1), (.0, 1), (.03, 1), 0, (.0, .72), (.12, 1), (.0, .9), 0, (.05, 1), (.0, .85)][k]; a, b = PK(k, RC, CZ + .52), PK(k + 1, RC, CZ + .52); hh = A(0, 0, 7.72); nu, nv = 14, 8; rr = rnd(k + 50); j = rr.normal(0, .07, nv + 1); uu = np.linspace(0, 1, nu + 1)
        V = np.array([[hh + min(1.05, u0 + (u1 - u0) * u + (j[v] * (u > .9) if u1 < 1 else 0)) * ((a + (b - a) * v / nv) - hh) - A(0, 0, .16) * np.sin(v / nv * np.pi) * np.sin(min(1, u * 1.1) * np.pi) ** .7 + A(0, 0, .02) * np.sin(v * 2.1 + u * 9 + k) for v in range(nv + 1)] for u in uu]); g = Geo(V, grid_faces(nu + 1, nv + 1), np.stack(np.meshgrid(uu * .02 + .98, np.arange(nv + 1) / 5, indexing="ij"), -1)[..., ::-1] * [1, 1], "caro_rag", 180); c = np.where((np.tile(np.arange(nv + 1), nu + 1) % 4 < 2)[:, None], np.array(RED), np.array(CRM)); PART.append((g, "torso", c, None))
    add("torso", lathe([[.06, 7.36], [.30, 7.40], [.36, 7.50], [.36, 7.66], [.24, 7.76], [.13, 7.84], [.10, 8.12], [.17, 8.16], [.18, 8.24], [.09, 8.32], [.066, 8.44], [.10, 8.54], [.074, 8.66], [.050, 8.70]], 22, "iron"), GLD)
    for k in range(N12):
        if k in (3, 6, 7): continue
        add("torso", chain(sag(A(0, 0, 8.18), PK(k, RC, CZ + .72 + .1 * (k % 2)), .26 + .08 * (k % 3), 9), .125, .0150))
    for k, d in ((0, .50), (1, .66), (4, .55), (8, .60), (10, .45)): add("torso", chain(sag(PK(k, RC, CZ - .10), PK(k + 1, RC, CZ - .10), d, 12), .115, .0140))


def prism(p, th):
    """flat board with an outline in xy -> (V, F, UV)"""
    p = np.array(p, float); n = len(p); V = np.r_[np.c_[p, np.full(n, th / 2)], np.c_[p, np.full(n, -th / 2)]]; ar = sum(p[i, 0] * p[(i + 1) % n, 1] - p[(i + 1) % n, 0] * p[i, 1] for i in range(n)); F = [[0, i, i + 1] for i in range(1, n - 1)] + [[n, n + i + 1, n + i] for i in range(1, n - 1)] + sum([[[i, n + i, n + (i + 1) % n], [i, n + (i + 1) % n, (i + 1) % n]] for i in range(n)], []); F = np.array(F); F = F if ar > 0 else F[:, ::-1]; return V, F, V[:, :2] / .9


# ---- the face -----------------------------------------------------------------------------------------------------------------------------------------------
FC = A(0, 2.62, 6.58); FK = 9.6
def face():
    """a child's face, carved for the front of the ride and painted every spring. The jaw hangs in a slot like the jaw of a puppet"""
    import human as H
    h = H.Human(gender=.45, age=8, weight=.85, muscle=.3, height=1.30, seed=5); m = H.part(h, "head", stuff=False); V = np.asarray(m.V, float) + .75 * m.expr["smile"] + .45 * m.expr["wide"] + .25 * m.expr["browUp"]; F = np.asarray(H._tri_f(m) if hasattr(H, "_tri_f") else m.F, int); e = h.J["eyeL"]; pk = mm(m.expr["pucker"], axis=1); mo = (V * (pk ** 3)[:, None]).sum(0) / (pk ** 3).sum(); print("mouth", mo.round(4), "eye", np.round(e, 4), len(F), flush=True)
    Z0 = e[2]; hw = .0265; lip = mo[2] - .0015; f = V[F]; k = (f[..., 1].min(1) > .030) & (f[..., 2].min(1) > V[:, 2].min() + .004); F = F[k]; u, i, inv = np.unique(np.round(V * 1e6).astype(np.int64), axis=0, return_index=True, return_inverse=True); F = inv.ravel()[F]; V = V[i]; pk = pk[i]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    cm_ = V[F].mean(1); nf = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); nf /= mm(nf, axis=1)[:, None] + 1e-12; near = np.hypot(cm_[:, 0] / 1.35, cm_[:, 2] - mo[2]) < .016; fy = V[(np.abs(V[:, 0]) < .004) & (np.abs(V[:, 2] - mo[2]) < .006)][:, 1].max(); F = F[~(near & ((nf[:, 1] < .12) | (cm_[:, 1] < fy - .0085 - 11. * cm_[:, 0] ** 2)))]; g = Geo(V, F, V[:, [0, 2]] * FK / .9, "skin", 50); r = rnd(3); wob = lambda c, s: .5 * np.sin(c[:, 0] * 420 + s) + .3 * np.sin(c[:, 2] * 610 + s * 2) + .3 * np.sin((c[:, 0] + c[:, 2]) * 990 + s)
    ex = abs(e[0]); eye = lambda c, a=.0168, b=.0108: np.hypot((np.abs(c[:, 0]) - ex) / a, (c[:, 2] - Z0 - .0005) / b) - 1
    g = PG.cut(g, lambda c: np.maximum(eye(c, .0245, .0190), Z0 - .003 - c[:, 2]), "lid"); g = PG.cut(g, lambda c: np.maximum(eye(c, .0196, .0134), -eye(c)), "line"); g = PG.cut(g, lambda c: np.hypot((np.abs(c[:, 0]) - ex * 1.52) / 1.0, c[:, 2] - (Z0 * .47 + mo[2] * .53)) - .0125, "cheek")
    g = PG.cut(g, lambda c: np.maximum(np.abs(c[:, 2] - (Z0 + .0245 + .0055 * np.cos((np.abs(c[:, 0]) - ex) * 90))) - .0026 * (1.15 - np.abs(np.abs(c[:, 0]) - ex) / .022), np.abs(np.abs(c[:, 0]) - ex) - .0185), "brow")
    lp = lambda c: np.hypot(c[:, 0] / (hw * .98), (c[:, 2] - lip + .14 * (hw - np.abs(c[:, 0])) - .0030) / (.0098 * (1.1 - (np.abs(c[:, 0]) / hw * .75) ** 2))) - 1; g = PG.cut(g, lp, "lips"); [None for _ in ()]
    for s in (-1, 1):
        for q, z in ((.72, .012), (1.10, .018), (1.40, .010), (.95, .024)): g = PG.cut(g, lambda c, q=q, z=z, s=s: np.hypot(c[:, 0] - s * ex * q, c[:, 2] - (Z0 - z - .006)) - .0014, "line")
    # out: the eyes, the slot of the jaw, a piece of the forehead that broke off
    br = lambda c: np.hypot((c[:, 0] - .040) / .030, (c[:, 2] - Z0 - .050) / .034) - 1 + .16 * wob(c, 1.)
    side = lambda c: np.maximum(np.abs(c[:, 0]) - hw, c[:, 2] - lip); g = PG.cut(g, eye, "x"); g = PG.cut(g, br, "x"); g.keep(g.M != "x"); jw = PG.cut(g, side, "j!"); n0 = g.M
    # which paint was under the slot: ask the uncut face
    from scipy.spatial import cKDTree
    names = ["skin", "lid", "line", "cheek", "brow", "lips"]; cen = g.V[g.F].mean(1); tr = cKDTree(cen); cj = jw.V[jw.F].mean(1); _, near = tr.query(cj); jw.P0 = np.where(jw.M == "j!", g.M[near], jw.M); isj = jw.M == "j!"
    COL = dict(skin=(.60, .43, .32), lid=(.05, .17, .32), line=BLK, cheek=(.50, .10, .08), brow=BLK, lips=(.45, .03, .025)); ctr = A(0, e[1], Z0); sc = A(FK, FK * .80, FK)
    def T(P): return (P - ctr) * sc + FC + A(0, 0, .02)
    def shell(mask, bone):
        F_ = jw.F[mask]; nm = jw.P0[mask]; P = T(jw.V.astype(float)); fn = np.cross(P[F_[:, 1]] - P[F_[:, 0]], P[F_[:, 2]] - P[F_[:, 0]]); vn = np.zeros_like(P); [np.add.at(vn, F_[:, i], fn) for i in range(3)]; vn /= mm(vn, axis=1)[:, None] + 1e-12; inn = P - vn * .045
        for q in names:
            k = nm == q
            if k.any(): u, inv = np.unique(F_[k], return_inverse=True); add(bone, Geo(P[u], inv.reshape(-1, 3), P[u][:, [0, 2]] / .9, "wood_raw", 50), COL[q])
        far_ = (np.hypot((P[F_].mean(1)[:, 0] - FC[0]) / 1.3, P[F_].mean(1)[:, 2] - (mo[2] - Z0) * FK - FC[2]) > .26) & (fn[:, 1] / (mm(fn, axis=1) + 1e-12) > .05); Fi = F_[far_]; u, inv = np.unique(Fi, return_inverse=True); add(bone, Geo(inn[u], inv.reshape(-1, 3)[:, ::-1], P[u][:, [0, 2]] / .9, "wood_raw", 60))
        key = np.round(P * 5e3).astype(np.int64); _, w = np.unique(key, axis=0, return_inverse=True); w = w.ravel(); E = np.concatenate([F_[:, [0, 1]], F_[:, [1, 2]], F_[:, [2, 0]]]); a = w[E]; s_ = np.sort(a, 1); _, i, c = np.unique(s_, axis=0, return_index=True, return_counts=True); E = E[i[c == 1]]; Q = np.concatenate([np.stack([E[:, 1], E[:, 0]], 1)]); n = len(Q); VV = np.concatenate([P[Q[:, 0]], P[Q[:, 1]], inn[Q[:, 1]], inn[Q[:, 0]]]); I = np.arange(n); add(bone, Geo(VV, np.r_[np.stack([I, I + n, I + 2 * n], 1), np.stack([I, I + 2 * n, I + 3 * n], 1)], np.c_[VV[:, 0], VV[:, 2]] / .9, "wood_raw", 30))
    shell(~isj, "face"); shell(isj, "jaw"); L = lambda x, y, z: T(np.array([x, y, z], float)); my = V[(np.abs(V[:, 2] - lip) < .003) & (np.abs(V[:, 0]) < .01)][:, 1].max(); global MOUTH, EYEB; MOUTH = L(0, my, lip); EYEB = L(-ex, e[1], Z0)
    # behind the slot: a black box, a red tongue of wood, teeth like the keys of a piano
    y = MOUTH[1]; w = hw * FK
    for bone, z, sg in (("face", MOUTH[2] + .012, 1), ("jaw", MOUTH[2] - .020, -1)):
        for i in range(9):
            q = (i - 4) / 4.6; g = rbox(w * 2 / 9.6, .040, .135 * r.uniform(.85, 1.1) * (1 - .25 * q * q), .008, "wood_raw").mv(q * w, y - .075 - .16 * q * q, z - sg * .045); add(bone, g, (.52, .44, .27) if r.random() > .14 else (.16, .11, .05))
    add("jaw", loft([[0, y - .55, MOUTH[2] - .16], [0, y - .30, MOUTH[2] - .11], [0, y - .10, MOUTH[2] - .085], [0, y + .02, MOUTH[2] - .11]], [.13, .16, .15, .05], [.03, .035, .03, .015], 12), (.40, .03, .025)); bx = rbox(w * 2.3, .02, .62, .004, "wood_raw").mv(0, y - .62, MOUTH[2] - .12); add("face", bx, BLK); [add("face", rbox(.03, .34, .62, .004, "wood_raw").mv(s * w * 1.12, y - .53, MOUTH[2] - .12), BLK) for s in (-1, 1)]; add("face", rbox(w * 2.2, .44, .03, .004, "wood_raw").mv(0, y - .44, MOUTH[2] + .10), BLK)
    # the glass eye that follows, and the hole beside it with a lamp in it
    rb = .0166 * FK; c = POS[BI["eyeA"]]; a = np.linspace(-np.pi / 2, np.pi / 2, 21); g = lathe(np.stack([rb * np.cos(a), rb * np.sin(a)], 1), 28, "wood_raw").rot("x", -90).mv(*c); y_ = (g.V[:, 1] - c[1]) / rb; col = np.where((y_ > .93)[:, None], np.array(BLK), np.where((y_ > .70)[:, None], np.array((.03, .16, .24)), np.array(WHT))); col[(y_ > .66) & (y_ <= .72)] = BLK; PART.append((g, "eyeA", col, None))
    q = L(ex, e[1], Z0) - A(0, .16, 0); bulb("face", q, A(0, 1, -.1), (1, .30, .08), .055, 0.); [add("face", tube(catmull([q + A(r.normal(0, .05), -.05, r.normal(0, .05)), q + A(r.normal(0, .06), .10, -.05), q + A(r.normal(0, .07), .20, -.18), q + A(r.normal(0, .05), .19, -.34 - .1 * r.random())], 4), .006, 5, "iron")) for _ in range(5)]
    # golden curls round it, gears where the forehead is gone
    for i, th in enumerate(np.linspace(-1.92, 1.92, 15)):
        p = FC + A(np.sin(th) * .92, -.30, .10 + np.cos(th) * .98); d = A(np.sin(th), .1, np.cos(th)); t_ = A(np.cos(th), 0, -np.sin(th)); sg = -1 if th < 0 else 1
        if i in (10, 11): continue
        add("face", volute(p + A(0, .24, 0), t_ * sg, d, .20, 1.8, .050), YEL); add("face", volute(p + A(0, .12, 0) + d * .15 - t_ * sg * .10, t_ * sg, d, .15, 1.6, .042), YEL)
    b = FC + A(.38, -.10, .48); [add("face", gear(R_, n_, .05).rot("x", 90 + tx).mv(*(b + A(*o))), c_) for R_, n_, tx, o, c_ in ((.25, 22, 8, (0, -.05, .05), None), (.15, 14, -6, (.24, .05, -.10), GLD), (.17, 16, 4, (-.20, -.12, .22), None), (.09, 9, 0, (.05, .10, .24), GLD))]
    add("face", spring(b + A(-.25, -.02, -.12), b + A(.30, .04, .28), .045, .010)); [bulb("face", b + A(x, .06, z), A(x, 1, 0), (1, .62, .28), .034, 0.) for x, z in ((-.10, -.12), (.12, .10))]
    for s in (-1, 1): add("face", tube([[s * .62, 2.35, 6.9], [s * .50, 1.6, 7.0]], .045, 8, "iron")); add("face", tube([[s * .55, 2.35, 6.15], [s * .50, 1.7, 6.05]], .045, 8, "iron")); add("jaw", tube([[s * (w * .8), y - .10, MOUTH[2] - .30], [s * (w * .8), 2.02, 6.10]], .022, 7, "iron"))


def gear(R, n, th=.03):
    a = np.linspace(0, 2 * np.pi, n * 4 + 1); rr = np.where((np.arange(n * 4 + 1) // 2) % 2 == 0, R, R * .88); o = np.stack([rr * np.cos(a), rr * np.sin(a)], 1); i_ = np.stack([R * .62 * np.cos(a), R * .62 * np.sin(a)], 1); V = np.concatenate([np.c_[o, 0 * a + th / 2], np.c_[i_, 0 * a + th / 2], np.c_[i_, 0 * a - th / 2], np.c_[o, 0 * a - th / 2]]).reshape(4, -1, 3); g = Geo(V, grid_faces(4, len(a), True), np.stack([V[..., 0], V[..., 1] + V[..., 2]], -1) / .6, "iron", 30).flip(); return merge([g] + [rbox(R * 1.3, R * .13, th * .7, .003, "iron").rot("z", k * 60) for k in range(3)] + [lathe([[0, -th], [R * .16, -th], [R * .16, th], [0, th]], 12, "iron")])


# ---- the drum and the belly --------------------------------------------------------------------------------------------------------------------------------
def drum():
    r = rnd(8); n = 8; z0, z1, zm = DZ + .03, 5.86, 5.02; R0, R1 = .82, 1.02
    for k in range(n):
        a = np.radians(k * 45 + 90); a2 = a + np.pi / 4; P = lambda q, z: A((R0 + (R1 - R0) * (z - z0) / (z1 - z0)) * np.cos(q), (R0 + (R1 - R0) * (z - z0) / (z1 - z0)) * np.sin(q), z); o = A(np.cos((a + a2) / 2), np.sin((a + a2) / 2), 0); fr = k in (7, 0); bone = "torso" if not fr else ("doorR" if k == 7 else "doorL"); add("torso", tube([P(a, z0 if k else zm), P(a, z1)], .036, 8, "wood_raw"), GLD); k or add("doorR", tube([P(a, z0), P(a, zm)], .036, 8, "wood_raw"), GLD)
        for lo, hi, bn, kind in ((z0, zm, bone, 0), (zm + .03, z1, "torso", 1)):
            if kind and k in (0, 1, 4, 7): hi = lo + {0: .20, 1: .44, 4: .30, 7: .16}[k]
            g = quad(P(a, lo), P(a2, lo), P(a2, hi), P(a, hi) if not (kind and k == 1) else P(a, hi - .2), "base", 6, 8); t = g.V[g.F]; g = g if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ o).sum() > 0 else g.flip(); m = g.V.mean(0); al = unit(np.cross(A(0, 0, 1), o)); h_ = (hi - lo) / 2
            X = lambda c: ((c - m) @ al, c[:, 2] - m[2]); loz = lambda c, e: np.abs(X(c)[0]) / .20 + np.abs(X(c)[1]) / (h_ * .62) - e; g = PG.cut(g, lambda c: loz(c, 1.), "loz"); g = PG.cut(g, lambda c: np.maximum(loz(c, 1.18), -loz(c, 1.)), "ring"); base = [CRM, RED, BLU, CRM, RED, CRM, BLU, RED][k] if not kind else [BLU, CRM, RED, BLU, CRM, RED, CRM, BLU][k]; cm = dict(base=base, loz=[RED, CRM, YEL, TEAL, CRM, BLU, CRM, CRM][k], ring=GLD)
            for m_ in dict.fromkeys(g.M.tolist()): q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(g.M == m_); u, inv = np.unique(q.F, return_inverse=True); add(bn, Geo(q.V[u], inv.reshape(-1, 3), q.UV[u], "wood_raw", 60), cm[m_])
            b = g.copy().flip(); b.V = b.V - (o * .045).astype(np.float32); b.M[:] = "wood_raw"; add(bn, b); [add(bn, tube([p + o * .012, q + o * .012], .020, 7, "wood_raw"), GLD) for p, q in ((P(a + .05, lo + .04), P(a2 - .05, lo + .04)), (P(a + .05, hi - .04), P(a2 - .05, hi - .04)), (P(a + .05, lo + .04), P(a + .05, hi - .04)), (P(a2 - .05, lo + .04), P(a2 - .05, hi - .04)))]
            if fr and not kind: s_ = 1 if k == 7 else -1; c = m + o * .05 - al * (0.24 * (1 if k == 7 else -1)) * -1; add(bn, lathe([[0, 0], [.03, 0], [.035, .02], [.02, .04], [.045, .06], [.045, .09], [0, .10]], 10, "iron").rot("x", -90).rot("z", np.degrees(np.arctan2(o[1], o[0])) - 90).mv(*c), GLD)
    # the belly: rags and wood wool in a hollow, somebody slept here. Things lie on it (meta.belly)
    a = np.linspace(0, 2 * np.pi, 25); rr = np.linspace(0, 1, 9); V = np.array([[[.78 * q * np.cos(t), .78 * q * np.sin(t), DZ + .16 + .30 * q ** 2.4 + .035 * np.sin(t * 5 + q * 9) * q + .02 * np.sin(t * 11 + 2) * q] for t in a] for q in rr]); g = Geo(V, grid_faces(9, 25), V[..., :2] / .5, "linen", 80); q = g.V[g.F]; g = g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else g.flip(); add("torso", g)
    straw = []                                                                                # a nest: wood wool and straw round the edge, the middle is trodden flat
    for i in range(60 if LO else 230):
        t, q = r.uniform(0, 6.283), r.uniform(.40, .76); p = A(q * np.cos(t), q * np.sin(t), DZ + .155 + .30 * (q / .78) ** 2.4); e = A(-np.sin(t), np.cos(t), 0) * r.uniform(.10, .26) * (1 if i % 5 else -1); n_ = A(np.cos(t), np.sin(t), 0) * r.normal(0, .05); straw.append(tube(catmull([p, p + e * .5 + n_ + A(0, 0, r.uniform(.01, .07)), p + e + n_ * 1.6 + A(0, 0, r.uniform(-.01, .05))], 4), r.uniform(.0020, .0038) * (1.6 if LO else 1), 4, "linen"))
    add("torso", straw)
    bulb("torso", A(0, .16, 4.99), A(0, 0, -1), (1, .62, .28), .060, 0.); add("torso", tube([[0, .16, 5.02], [0, .16, 4.97]], .012, 6, "iron")); add("torso", lathe([[0, 5.00], [.86, 5.02], [.90, 5.05], [.90, 5.08], [0, 5.10]], 28, "iron"))
    # the music box above it
    z = 5.38; cyl = lathe([[0, -.42], [.20, -.42], [.21, -.40], [.21, .40], [.20, .42], [0, .42]], 30, "iron"); add("torso", cyl.rot("y", 90).mv(.02, .46, z), GLD); pins = []
    for i in range(130): x = -.38 + .76 * ((i * 7) % 36) / 35; a = i * 2.399; pins.append(box12(.011, .011, .032).rot("x", -np.degrees(a)).mv(.02 + x, .46 + .222 * np.sin(a), z + .222 * np.cos(a)))
    add("torso", merge(pins), GLD); add("torso", merge([rbox(.018, .24, .008, .001, "iron").mv(-.34 + i * .0295, .80, z + .02) for i in range(24)])); add("torso", gear(.40, 30, .06).rot("x", 90).mv(-.30, .30, z + .02)); add("torso", gear(.24, 18, .06).rot("x", 90).mv(.40, .38, z - .05), GLD); add("torso", gear(.62, 44, .07).mv(0, 0, 5.80))
    put("torso", bundle([-1.9, .15, 5.72], [1.9, .1, 5.80], 8, .22, .22, 12, .04, tr=(.028, .05), planks=4, cols=(None, RED, BLU)))


def pole():
    zz = np.linspace(2.0, TOP, 96); ph = np.linspace(0, 2 * np.pi, 14); r_ = .078 + .012 * np.abs(np.sin(ph[None] * 1.5 + zz[:, None] * 7.)) ** .8; r_[-5:] *= np.linspace(.9, .10, 5)[:, None]; V = np.stack([r_ * np.cos(ph), r_ * np.sin(ph), np.repeat(zz[:, None], 14, 1)], -1); g = Geo(V, grid_faces(96, 14), np.stack([np.tile(ph / 6.283 * .5, (96, 1)), np.tile(zz[:, None], (1, 14))], -1), "caro_pole", 60); q = g.V[g.F]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, :2] * q.mean(1)[:, :2]).sum() > 0 else g.flip(); add("pole", g)


def deck():
    C.PART = []; keep = C.RD, C.DZ; C.RD, C.DZ = RD, DZ; C.deck(); C.RD, C.DZ = keep; r = rnd(4)
    for g, b, c, e in C.PART: PART.append((g, "deck", c, e))
    for k in range(48): a = k * 2 * np.pi / 48; d = A(np.cos(a), np.sin(a), 0); bulb("deck", d * (RD + .03) + A(0, 0, DZ - .055), d, (1, .70, .36) if k % 3 else (1, .10, .05), .030, .22, 3)
    a = np.linspace(0, 6.283, 61); [add("deck", tube(np.stack([q * np.cos(a), q * np.sin(a), 0 * a + z], 1), .020, 6, "iron", caps=False), GLD) for q, z in ((RD + .03, DZ + .02), (RD + .03, DZ - .125))]
    add("deck", gear(1.35, 84, .10).mv(0, 0, DZ - .20)); add("body", gear(.30, 18, .12).mv(1.60, -.22, DZ - .20), GLD); add("body", tube([[1.60, -.22, 2.75], [1.60, -.22, DZ - .16]], .05, 10, "iron"))
    for i in range(4): x, y = HP[i][:2]; add("deck", tube([[x, y, DZ], [x, y, CZ + .05]], .038, 12, "iron"), GLD); tw = np.linspace(0, 1, 90); add("deck", tube([[x + .040 * np.cos(q * 60), y + .040 * np.sin(q * 60), DZ + q * (CZ - DZ)] for q in tw], .0095, 4, "iron"), GLD)


def horses():
    """the same horses that will jump off (horse.py), in the pose of the ride; neck and head on their own bones"""
    S = pickle.load(open(f"{HERE}/cache/horse.pkl", "rb")); M = HO.pose_mats(HO.JUMP); grp = {**{n: "horse" for n in HO.NAMES}, "neck1": "hneck", "neck2": "hhead", "head": "hhead", "jaw": "hhead"}
    from scipy.spatial import cKDTree
    PAL = [dict(coat=CRM, mane=(.05, .03, .02), a=RED, b=YEL, c=BLU), dict(coat=(.030, .026, .026), mane=CRM, a=GLD, b=RED, c=GRN), dict(coat=(.20, .065, .032), mane=(.03, .02, .02), a=BLU, b=CRM, c=RED), dict(coat=(.34, .33, .30), mane=(.20, .05, .03), a=GRN, b=YEL, c=PNK)]
    for i in range(4):
        q = PAL[i]; col = {HO.BARE: None, HO.COAT: q["coat"], HO.HOOF: BLK, HO.MANE: q["mane"], HO.CLOTH: q["a"], HO.CLOTH2: q["b"], HO.SADDLE: q["c"], HO.GOLD: GLD, HO.RED: (.10, .008, .008), HO.TOOTH: CRM, HO.BLACK: BLK, HO.EYE: BLK, HO.WHITE: WHT, HO.GEM: (.30, .01, .01)}; R_ = hrot(i)
        for s in S:
            c0 = int(s["C"][0]); n = len(s["F"])
            if (s["M"] == "iron" and c0 in (HO.GOLD, HO.BARE)) or (n < 200 and c0 in (HO.GEM, HO.GOLD, HO.BARE)): continue
            P, _ = HO.bend(s["P"], s["N"], s["J"], s["K"], M); u, k, inv = np.unique(np.round(P * 2e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); g = Geo(P[k], inv.ravel()[s["F"]], s["UV"][k], "wood_raw", 55); kl = .4 if LO else 1; keep = .25 if n > 5000 else .22 if n > 1000 else .32; g = less(g, max(24, int(n * keep * kl))) if n > 60 else g
            _, near = cKDTree(P).query(g.V); W = {}
            for nm, w in ((grp[HO.NAMES[j]], (s["K"][near] * (s["J"][near] == j)).sum(1)) for j in np.unique(s["J"][near])): W[nm] = W.get(nm, 0) + w
            nb = ["horse", "hneck", "hhead"]; K = np.stack([W.get(x, np.zeros(len(g.V))) for x in nb] + [np.zeros(len(g.V))], 1); K /= K.sum(1, keepdims=True); Jx = np.tile([BI[f"{x}{i}"] for x in nb] + [0], (len(g.V), 1)); g.V = ((g.V * HS) @ R_.T + HP[i]).astype(np.float32); g.UV = g.UV * HS; add((Jx, K), g, col[c0])


def tyre():
    k = 1.50; graft(C.tyre, C.POS[C.BI["tyre"]], POS[BI["tyre"]], k, only=("tyre",)); c = POS[BI["tyre"]]
    for q in ((-2.05, .15, 5.72), (-1.85, .05, 6.20), (-1.95, -.2, 5.95)): add("torso", tube([q, c + A(.0, -.20, 0)], .072, 10, "iron"))
    add("torso", spring(A(-1.75, .2, 5.80), c + A(.1, -.22, -.55), .09, .017, 11)); add("tyre", lathe([[0, -.32], [.16, -.32], [.19, -.22], [.19, -.03], [0, -.03]], 16, "iron").rot("x", -90).mv(*c))


# ---- the playground it wears -------------------------------------------------------------------------------------------------------------------------------
SP = catmull([[0, -.75, 2.62], [0, -1.55, 2.86], [0, -2.32, 3.55], [0, -2.74, 4.55], [0, -2.78, 5.60], [0, -2.42, 6.62], [0, -1.68, 7.50], [0, -.66, 8.02], [0, .42, 8.10], [0, 1.22, 7.92], [0, 1.62, 7.78]], 9)
def spine():
    """the long slide, bent up its back and over the crown; every wave of it stands out like a bone"""
    L = _pt(SP); n = 104; q = np.linspace(0, L[-1], n); P = np.stack([np.interp(q, L, SP[:, i]) for i in range(3)], 1); T = np.gradient(P, axis=0); T /= mm(T, axis=1)[:, None]; nn = np.stack([0 * T[:, 0], -T[:, 2], T[:, 1]], 1); f = q / L[-1]; P = P + nn * (.075 * np.sin(q * 6.283 / 1.02) * np.clip(f * 8, 0, 1) * np.clip((1 - f) * 8, 0, 1))[:, None]; T = np.gradient(P, axis=0); T /= mm(T, axis=1)[:, None]; nn = np.stack([0 * T[:, 0], -T[:, 2], T[:, 1]], 1); w = 1.62 * np.interp(f, [0, .12, .75, 1], [.55, 1, .95, .74])
    pr = np.array([(-.272, .152), (-.262, .150), (-.257, .060), (-.240, .020), (-.205, .002), (-.10, -.001), (0, -.002), (.10, -.001), (.205, .002), (.240, .020), (.257, .060), (.262, .150), (.272, .152)]); V = np.array([[P[i] + A(x * w[i], 0, 0) + nn[i] * z * w[i] for x, z in pr] for i in range(n)]); u = np.r_[0, np.cumsum(mm(np.diff(pr, axis=0), axis=1))]; UV = np.stack([np.repeat((u / u[-1])[None], n, 0), np.repeat((q / 2.4)[:, None], len(pr), 1)], -1)
    kw = lambda s: 1 / (1 + np.exp(-(s - 3.0) * 2.2))                                          # 0 at the hips, 1 at the shoulders
    def two(g, s): k = np.broadcast_to(kw(np.asarray(s, float)), (len(g.V),)); K = np.stack([1 - k, k, 0 * k, 0 * k], 1); return (np.tile([BI["spineA"], BI["spineB"], 0, 0], (len(g.V), 1)), K)
    g = Geo(V, grid_faces(n, len(pr)), UV, "chute", 50); t = g.V[g.F]; o = np.repeat(nn[:-1], len(pr) - 1, 0); o = np.r_[o, o]; g = g if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * o).sum() > 0 else g.flip(); s = np.repeat(q, len(pr)); add(two(g, s), g); b = g.copy().flip(); b.V = b.V - np.repeat(nn * .012, len(pr), 0).astype(np.float32); b.UV = b.UV * [1.2, 2.6]; b.M[:] = "iron"; add(two(b, s), b, BLU)
    near = lambda g: q[np.abs(((g.V[:, None, 1:] - P[None, ::4, 1:]) ** 2).sum(-1)).argmin(1) * 4]
    for sd in (-1, 1): R_ = np.array([P[i] + A(sd * .270 * w[i], 0, 0) + nn[i] * .152 * w[i] for i in range(n)]); g = tube(R_, .024, 8, "iron"); add(two(g, near(g)), g, RED)
    r = rnd(6)
    for j, c in enumerate(np.arange(.80, L[-1] - .5, 1.02)):                                    # the legs it stood on: spikes to both sides, some still with their foot of concrete
        i = int(np.argmin(np.abs(q - c))); p = P[i]; b_ = rbox(.60 * w[i], .05, .016, .003, "iron", "x"); b_.V = b_.V @ np.stack([A(1, 0, 0), T[i], nn[i]]) + p - nn[i] * .02; add(two(b_, c), b_, BLU)
        for sd in (-1, 1):
            a = p + A(sd * .28 * w[i], 0, 0); e = a + A(sd * r.uniform(.30, .55), 0, 0) + nn[i] * r.uniform(.42, .85) * np.interp(f[i], [0, .3, .8, 1], [.6, 1, .8, .5]) - T[i] * r.uniform(.0, .25); g = tube([a - nn[i] * .04, (a + e) / 2 + r.normal(0, .03, 3), e], np.array([.036, .034, .030]), 9, "iron"); add(two(g, c), g, BLU)
            if r.random() < .55: k = PG.lump(.17, .13, j * 2 + sd); k.V = k.V @ np.stack([A(1, 0, 0), T[i], nn[i]]) + e; k.M[:] = "ground"; add(two(k, c), k)
        if j % 2 == 0: k = lathe([[.0, -.05], [.10, -.05], [.12, -.02], [.12, .03], [.07, .06], [0, .07]], 12, "iron"); k.V = k.V @ np.stack([A(1, 0, 0), T[i], nn[i]]) + p - nn[i] * .10; add(two(k, c), k)
    put("body", bundle([0, -.35, 2.78], [0, -1.7, 2.95], 7, .22, .22, 61, .06, tr=(.028, .05), planks=2, cols=(None, BLU))); put("torso", bundle([0, -.5, 5.75], [0, -2.6, 5.7], 7, .22, .18, 62, .06, tr=(.028, .05), planks=2, cols=(None, BLU))); add("torso", chain(sag(A(-.5, -2.5, 6.6), A(.5, -2.5, 6.6), .2, 9), .11, .014))


def ribs():
    """the frames of the swings, bent round the deck: five on each side; the last swings still hang on them"""
    r = rnd(17); z0 = np.linspace(3.98, 5.72, 5)
    for sd, bone in ((-1, "ribsL"), (1, "ribsR")):
        for j, z in enumerate(z0):
            k = [.90, 1.0, 1.04, 1.02, .95][j]; e = [.62, .50, .58, .72, .92][j] + r.uniform(-.06, .06); P = catmull([[sd * .24, -2.60, z + .16], [sd * 1.25 * k, -2.72 * k, z + .24], [sd * 2.55 * k, -1.65 * k, z + .20], [sd * 3.02 * k, .02, z + .06], [sd * 2.58 * k, 1.62 * k, z - .10], [sd * 1.50 * k, 2.72 * k, z - .22], [sd * e, 2.94 * k, z - .30]], 6); P = P + r.normal(0, .012, P.shape); L = np.linspace(0, 1, len(P)); c = [BLU, BLU, YEL, BLU, RED][j]; add(bone, tube(P, np.interp(L, [0, .1, .85, 1], [.060, .054, .046, .034]), 10, "iron"), c); add(bone, tube([P[-1], P[-1] + (P[-1] - P[-2]) * .5], [.030, .012], 7, "iron"))
            off = np.stack([.075 * np.cos(L * 26 + j), .075 * np.cos(L * 26 + j) * 0, .075 * np.sin(L * 26 + j)], 1); add(bone, tube((P + off)[3:-4], .015, 6, "iron")); [add(bone, tube([P[i] + (.075 * np.cos(q)) * unit(np.cross(P[i + 1] - P[i], [0, 0, 1])) + A(0, 0, .075 * np.sin(q)) for q in np.linspace(0, 6.283, 11)], .015, 5, "iron", caps=False)) for i in (7, 15, 23, 29)]
        for q in (.30, .62): add(bone, chain(catmull([[sd * 3.0 * np.sin(q * 3.0), -2.9 * np.cos(q * 3.0), z] for z in np.linspace(4.10, 5.82, 5)], 3), .125, .0135))
        for z in (4.35, 5.35): a = POS[BI[bone]] * [1, 1, 0] + A(0, 0, z); add(bone, lathe([[0, -.20], [.075, -.20], [.085, -.17], [.085, .17], [.075, .20], [0, .20]], 14, "iron").mv(*a)); add("torso", tube([a + A(0, 0, .26), a + A(-sd * .3, .4, .26)], .04, 8, "iron"))


def shoulder():
    g = PG.dome(1.42, 2); g = g.copy(); g.keep(~np.isin(g.M, ("cslab",))); g = g.rot("y", 26).rot("x", -8).mv(2.52, .05, 5.86); wear("gym", g); [add("gym", tube([POS[BI["gym"]] + A(*a), A(*b)], .045, 9, "iron")) for a, b in (((0, 0, 0), (2.05, .1, 5.7)), ((.1, .3, .2), (2.9, .9, 6.55)), ((.1, -.3, .2), (2.85, -.9, 6.6)))]


def bench():
    a, b = J["foreL"], J["handL"]; d = unit(b - a); c = POS[BI["bench"]]; g = PG.bench(1, 1).mv(0, 0, -.45); x = d; y = unit(np.cross(A(0, 0, 1), x)); y = y if y @ A(-1, .4, 0) > 0 else -y; z = np.cross(x, y); M = np.stack([x, -z, y]); M = M if np.linalg.det(M) > 0 else np.stack([-x, -z, y]); g = g.copy(); g.V = (g.V @ M + c).astype(np.float32); g.N = None; wear("bench", g)
    for t in (-.45, .45): q = c + d * t; k = np.linspace(0, 6.283, 17); add("bench", tube([a + d * (mm(b - a) * .5 + t) + .30 * (np.cos(w) * y + np.sin(w) * z) for w in k], .022, 6, "iron", caps=False))


def limbs():
    for s in "LR":
        a, e, h = (J[k + s] for k in ("arm", "fore", "hand")); sd = 31 if s == "L" else 47; sg = -1 if s == "L" else 1; cols = (None, None, RED, BLU) if s == "L" else (None, YEL, GRN, RED); d = unit(e - a); L = mm(e - a)
        put(f"arm{s}", bundle(a, e, 13, .30, .23, sd, .05, (.030, .062), cols, 4)); put(f"arm{s}", bundle(a, e, 7, .36, .27, sd + 60, .06, (.012, .022), (None,), 2))
        if s == "L":                                                                          # the ladder of the climbing frame
            u = unit(np.cross(d, [0, 0, 1.0])); [add("armL", tube([a + u * k + A(0, 0, .22) - d * .1, e + u * k + A(0, 0, .16) + d * .06], .034, 9, "iron"), GRN) for k in (-.27, .27)]; [add("armL", tube([a + d * q - u * .27 + A(0, 0, .205), a + d * q + u * .27 + A(0, 0, .205)], .024, 8, "iron"), YEL) for q in np.arange(.1, L, .27)]
        else:                                                                                 # a length of the other slide
            pr = np.array([(-.17, .10), (-.155, .105), (-.145, .02), (-.10, 0), (.10, 0), (.145, .02), (.155, .105), (.17, .10)]) * 1.9; p = catmull([a - d * .3 + A(0, 0, .30), (a + e) / 2 + A(0, .02, .36), e + d * .2 + A(0, 0, .22)], 6); g = sweep(pr, p, "iron"); add("armR", g, YEL); b = g.copy().flip(); b.V[:, 2] -= .014; add("armR", b, None)
        t = PG.tyre(.40, .22).rot("y", 90 + sg * 28); t.M[:] = "rubber"; add(f"arm{s}", t.mv(*(a + d * .12))); add(f"arm{s}", ball(a, .27, "iron", 16)); add(f"fore{s}", ball(e, .235, "iron", 16)); add(f"fore{s}", lathe([[0, -.30], [.13, -.30], [.15, -.26], [.15, .26], [.13, .30], [0, .30]], 16, "iron").rot("y", 90).mv(*e), YEL if s == "R" else RED); [add(f"fore{s}", spring(e + A(sg * .10, .10 + .1 * k, -.05), h + A(sg * (.10 - .16 * k), .02, .50), .065, .013, 12)) for k in (0, 1)]
        put(f"fore{s}", bundle(e, h, 14, .27, .19, sd + 1, .05, (.028, .056), cols, 5)); put(f"fore{s}", bundle(e, h, 6, .32, .22, sd + 61, .07, (.012, .020), (None,), 1)); r = rnd(sd + 2); d2 = unit(h - e)
        for k in range(9): q = e + (h - e) * (.08 + .10 * k); g = rbox(.26 * r.uniform(.7, 1.2), .012, .34 * r.uniform(.8, 1.3), .003, "iron"); f = r.uniform(0, 6.28); g.V = g.V @ (rot_small(r, .5)).T + q + A(np.cos(f), np.sin(f), 0) * r.uniform(.20, .27); add(f"fore{s}", g, cols[r.integers(4)])
        if s == "R": wd = PG.seesaw()["see_plank"].copy(); wd.V = wd.V - PG.O["see_plank"]; x = unit(np.cross(d2, A(0, 1, .2))); z = np.cross(x, d2); wd.V = (wd.V @ np.stack([x, d2, z]) + (e + h) / 2 + z * .30 - d2 * .1).astype(np.float32); wd.N = None; wear("foreR", wd)
        # palm: a plate of the deck with bolts, a fist of pipes
        bx = np.stack([A(1, 0, 0), unit(np.cross(d2, [1, 0, 0])), d2]); pl = lambda g: (setattr(g, "V", (g.V @ bx).astype(np.float32)), setattr(g, "N", None), g)[2]; add(f"hand{s}", ball(h, .165, "iron", 14)); add(f"hand{s}", pl(rbox(.78, .070, .52, .016, "iron")).mv(*(h + d2 * .20 + A(0, .02, 0))), RED if s == "R" else BLU); add(f"hand{s}", pl(rbox(.60, .10, .34, .016, "iron")).mv(*(h + d2 * .20 + A(0, .09, 0))), None); [add(f"hand{s}", pl(lathe([[0, 0], [.032, 0], [.032, .022], [.018, .034], [0, .036]], 6, "iron").rot("x", -90)).mv(*(h + d2 * (.04 + .32 * j) + A(x_, .10, 0)))) for x_ in (-.30, -.1, .1, .30) for j in (0, 1)]; put(f"hand{s}", bundle(h - d2 * .25, h + d2 * .44, 11, .16, .27, sd + 3, .03, (.024, .042), (None, cols[2]), 2))
        for k in range(5):
            q, t, u, v = FING[s, k]; c = [None, RED, None, YEL, None][k] if s == "R" else [None, BLU, None, None, RED][k]; w = 1. if k < 4 else 1.1
            for bone, p0, p1, r0, r1 in ((f"f{s}{k}", q, t, .064, .052), (f"g{s}{k}", t, u, .050, .040)):
                m_ = (p0 + p1) / 2 + A(0, .035, 0); add(bone, tube(catmull([p0, m_, p1], 5), np.linspace(r0, r1, 11) * w, 10, "iron"), c if bone[0] == "f" else None); add(bone, tube(catmull([p0 + A(.05, -.03, 0), m_ + A(.045, -.05, 0), p1 + A(.032, -.03, 0)], 4), .017, 6, "iron")); add(bone, ball(p0, r0 * 1.34 * w, "iron", 11)); add(bone, aim(lathe([[0, -.10], [.030, -.10], [.034, -.09], [.034, .09], [.030, .10], [0, .10]], 10, "iron"), p0, A(1, 0, 0))); y_ = unit(p1 - p0); add(bone, tube([p0 + y_ * mm(p1 - p0) * .5 + (r0 + .006) * (np.cos(w_) * A(1, 0, 0) + np.sin(w_) * unit(np.cross(y_, [1, 0, 0]))) for w_ in np.linspace(0, 6.283, 11)], .012, 5, "iron", caps=False))
            w_ = np.linspace(0, 6.283 * 4, 33); y_ = unit(t - q); x_ = A(1, 0, 0); z_ = unit(np.cross(y_, x_)); add(f"f{s}{k}", tube([q + (t - q) * (.30 + .28 * i / 32) + .070 * (np.cos(b_) * x_ + np.sin(b_) * z_) + A(0, .02, 0) for i, b_ in enumerate(w_)], .0085, 4, "iron")) if k % 2 == 0 else add(f"f{s}{k}", loft([q + (t - q) * .28 + A(0, .02, 0), q + (t - q) * .42 + A(0, .03, 0), q + (t - q) * .62 + A(0, .03, 0)], [.080, .070, .078], [.080, .070, .078], 9), CRM); add(f"t{s}{k}", ball(u, .052, "iron", 10)); add(f"t{s}{k}", tube(catmull([u, u * .62 + v * .38 + A(0, .045, 0), u * .25 + v * .75 + A(0, .030, 0), v], 5), np.interp(np.linspace(0, 1, 16), [0, .45, 1], [.040, .031, .004]), 9, "iron"))
        # legs
        a, e, f = (J[k + s] for k in ("thigh", "shin", "foot")); sd += 100; cols = (None, None, BLU, RED); add(f"thigh{s}", ball(a, .36, "iron", 16)); put(f"thigh{s}", bundle(a, e, 16, .40, .34, sd, .06, (.040, .080), cols, 6)); put(f"thigh{s}", bundle(a, e, 7, .46, .38, sd + 60, .08, (.014, .024), (None,), 1)); add(f"shin{s}", ball(e, .29, "iron", 16)); put(f"shin{s}", bundle(e, f, 18, .34, .44, sd + 1, .05, (.036, .076), cols, 8)); add(f"thigh{s}", spring(a + A(sg * .22, .18, 0), e + A(sg * .06, .20, .10), .095, .019, 11)); add(f"shin{s}", spring(e + A(0, -.20, 0), f + A(0, -.22, .22), .085, .017, 11))
        for k in range(8): r = rnd(sd + 9 + k); q = e + (f - e) * (.06 + .12 * k); g = rbox(.40 * r.uniform(.7, 1.2), .014, .50, .004, "iron"); fi = r.uniform(.2, 2.9); g.V = g.V @ rot_small(r, .35).T @ np.array([[np.sin(fi), -np.cos(fi), 0], [np.cos(fi), np.sin(fi), 0], [0, 0, 1.]]) + q + A(np.cos(fi), np.sin(fi), 0) * .36; add(f"shin{s}", g, cols[r.integers(4)])
        kn = less(PG.rider("ghoda" if s == "L" else "batakh"), 2300).copy(); kn.V = kn.V * [1.15, 1.15, 1.15]; kn.V[:, :2] *= -1; kn = kn.rot("x", 24).mv(*(e + A(sg * .05, .22, -.46))); kn.N = None; wear(f"shin{s}", kn)      # a spring rider for a kneecap, looks where it goes
        n = 26; U, Vv = np.meshgrid(np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, 1, 11), indexing="ij"); rr = (.62 + .09 * np.sin(U * 3 + sd) + .05 * np.sin(U * 7 + 1)) * (1 - Vv ** 1.6 * .66); V = np.stack([rr * np.cos(U), rr * np.sin(U) * 1.16 + .08, -.30 + Vv * .52 + .03 * np.sin(U * 5 + Vv * 9)], -1); g = Geo(V, grid_faces(n + 1, 11), np.stack([U * .5, Vv * .7], -1), "ground", 70); q = g.V[g.F]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * q.mean(1))[:, :2].sum() > 0 else g.flip(); add(f"foot{s}", g.mv(*f)); [add(f"foot{s}", (lambda k_: (k_.M.__setitem__(slice(None), "ground"), k_)[1])(PG.lump(.24, .20, 5 + k)).rot("z", 40 * k).mv(*(f + A(.42 * np.cos(k * 1.7), .40 * np.sin(k * 1.7) + .05, -.05)))) for k in range(5)]
        for k in range(5): x = (k - 2) * .185; add(f"foot{s}", tube(catmull([f + A(x * .6, .18, .18), f + A(x, .55, .20), f + A(x * 1.2, .86, .0), f + A(x * 1.26, 1.00, -.28)], 5), np.interp(np.linspace(0, 1, 16), [0, .5, 1], [.062, .048, .012]), 9, "iron"), [None, RED, None, BLU, None][k])
        add(f"foot{s}", ball(f + A(0, 0, .10), .21, "iron", 14)); put(f"foot{s}", bundle(f + A(-.36, -.42, -.10), f + A(.38, -.22, .06), 6, .09, .09, sd + 6, .05, (.02, .034), (None,), 2)); t = PG.tyre(.42, .20).rot("x", 80); t.M[:] = "rubber"; add(f"shin{s}", t.mv(*(f * .72 + e * .28)))
    # hips
    put("body", bundle([-1.2, 0, 2.90], [1.2, 0, 2.92], 16, .40, .40, 201, .06, (.040, .080), (None, None, RED, BLU), 6)); put("body", bundle([0, -.95, 2.86], [0, .95, 2.92], 12, .34, .30, 202, .07, (.030, .056), (None, None, YEL), 4)); add("body", lathe([[0, 2.30], [.17, 2.33], [.28, 2.50], [.28, 3.10], [.55, 3.14], [.55, 3.22], [.12, 3.24]], 24, "iron")); r = rnd(77)
    for k in range(16): a = r.uniform(0, 6.28); q = A(.75 * np.cos(a), .75 * np.sin(a), 2.74); add("body", tube(catmull([q, q * [1.3, 1.3, 1] + A(0, 0, -.28), q * [1.15, 1.15, 1] + A(r.normal(0, .14), r.normal(0, .14), -.70 - .4 * r.random()), q * [1.1, 1.1, 1] + A(r.normal(0, .22), r.normal(0, .22), -1.05 - .4 * r.random())], 4), np.linspace(.034, .006, 13), 6, "wood_raw"))
    for a_, b_, d in (((-1.35, 1.6, 3.24), (1.3, 1.65, 3.24), .50), ((1.6, 1.2, 3.24), (1.1, -1.6, 3.24), .56), ((-1.75, .95, 3.24), (-1.1, -1.75, 3.24), .50), ((-.8, 1.9, 3.24), (.9, 1.8, 3.24), .30)): add("body", chain(sag(a_, b_, d, 14), .125, .0150))


def dangling():
    r = rnd(12); cols = [RED, YEL, CRM, GRN]
    for i, (p, q, l) in enumerate(CH):
        q = A(*q); m = q - A(0, 0, l * .5); e = q - A(0, 0, l)
        if i in (0, 1, 2, 3):                                                                 # the swings: two chains and a seat
            o = unit(q * [1, 1, 0]); t = unit(np.cross([0, 0, 1], o)); [(add(f"ch{i}", chain([q + t * s * .25, m + t * s * .25], .085, .0085)), add(f"cd{i}", chain([m + t * s * .25, e + t * s * .25], .085, .0085))) for s in (-1, 1)]; add(f"ch{i}", tube([q - t * .32, q + t * .32], .030, 8, "iron")); g = rbox(.66, .25, .042, .008, "wood_raw", "x"); M = np.stack([t, o, A(0, 0, 1)]); g.V = g.V @ M + e - A(0, 0, .05); add(f"cd{i}", g, cols[i]); [add(f"cd{i}", tube([e + t * s * .25 + o * .11 - A(0, 0, .07), e + t * s * .25 + o * .09, e + t * s * .25 + A(0, 0, .02), e + t * s * .25 - o * .09, e + t * s * .25 - o * .11 - A(0, 0, .07)], .010, 5, "iron")) for s in (-1, 1)]; continue
        add(f"ch{i}", chain([q, m], .105, .0135)); add(f"cd{i}", chain([m, e], .105, .0135))
        if i in (4, 9): b = PG.bucket().copy(); b.V = b.V * 1.7; b.V[:, 2] -= b.V[:, 2].max(); wear(f"cd{i}", b.mv(*e), {k: RED for k in b.M.tolist()})
        elif i in (6, 7, 11): add(f"cd{i}", tube(catmull([e, e - A(0, .0, .12), e - A(0, .10, .21), e - A(0, .18, .12), e - A(0, .17, .05)], 4), np.linspace(.022, .006, 17), 8, "iron"))
        elif i == 10: b = less(PG.teddy("linen"), 1100).copy(); b.V = b.V * 1.5; b = b.rot("x", 180).mv(*(e + A(0, 0, .10))); b.M[:] = "linen"; add("cd10", b)
        elif i == 5: t = PG.tyre(.34, .19).rot("x", 90); t.M[:] = "rubber"; add("cd5", t.mv(*(e - A(0, 0, .30))))
        else: add(f"cd{i}", lathe([[0, -.20], [.08, -.20], [.135, -.14], [.14, .03], [.09, .16], [.03, .19], [0, .19]], 14, "iron").mv(*(e - A(0, 0, .16))))


def rag(bone, top, d, w, L, col, seed):
    C.PART = []; C.rag(bone, top, d, w, L, col, seed); PART.extend(C.PART)
def extras():
    # two lamps of the park grow out of its back, horns under the crown, cloth
    for s, h, ln in ((-1, 3.0, -7), (1, 3.3, 9)):
        g, l = PG.lamp(h, "fbulb_w", ln); o = (s * 1.55, -1.55, 5.35 if s < 0 else 5.55); g = g.rot("z", 180 + s * 24).mv(*o); wear("torso", g); l = l.rot("z", 180 + s * 24).mv(*o); l.M[:] = "caro_bulb"; add("torso", l, (1, .74, .42)); PART[-1] = (PART[-1][0], "torso", np.c_[PART[-1][2], np.full(len(l.V), .013 if s < 0 else .99)], None); add("torso", tube([A(*o) + A(0, 0, .1), A(s * .9, -1.0, 5.8)], .05, 8, "iron"))
    hn = lathe([[.028, 0], [.034, .06], [.055, .16], [.100, .27], [.165, .345], [.215, .372], [.222, .380], [.214, .384], [.160, .352], [.096, .278], [.048, .165], [.026, .06], [.0, .05]], 28, "iron"); dr = lathe([[0, -.10], [.055, -.095], [.062, -.06], [.062, -.01], [.040, .01], [.028, .012]], 16, "iron")
    for s, z in ((-1, 5.78), (1, 5.72)): g = hn.copy(); g.V = g.V * 1.75; q = dr.copy(); q.V = q.V * 1.75; o, d = A(s * 1.42, 2.12, z), A(s * .42, 1, -.22); add("torso", aim(g, o, d), CRM); add("torso", aim(q, o, d), GRN); add("torso", tube([o, o + A(-s * .1, -.35, .28)], .03, 7, "iron"))
    for i, (b, p, d, w, L, c) in enumerate((("torso", (1.72, 1.82, CZ - .05), (-.7, .7, 0), .60, 1.10, RED), ("torso", (-1.95, 1.60, CZ - .05), (.7, .7, 0), .55, 1.35, BLU), ("torso", (0, -2.48, CZ), (1, 0, 0), .9, 1.6, RED), ("torso", (-2.2, -1.2, CZ), (-.5, .8, 0), .7, 1.3, RED), ("torso", (2.3, -1.0, CZ), (.4, .9, 0), .7, 1.2, YEL), ("armR", (3.0, .35, 5.00), (.8, .15, -.4), .85, .95, RED), ("foreL", (-3.75, 1.1, 3.6), (-.2, .6, -.7), .62, .85, BLU), ("body", (.95, .95, 3.2), (.8, -.6, 0), .7, 1.05, RED), ("body", (-1.25, .6, 3.2), (.3, 1, 0), .62, .95, YEL), ("shinR", (1.9, .9, 1.62), (1, -.2, 0), .42, .70, RED), ("shinL", (-1.95, .5, 1.5), (.4, -.9, 0), .40, .60, CRM))): rag(b, p, d, w, L, c, 11 + i * 3)


def two(g): return g
def main():
    nm = next((a[7:] for a in sys.argv if a.startswith("--name=")), "bigcar"); out = sys.argv[1]; t0 = time.time(); only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]; fns = [crown, face, drum, pole, deck, horses, tyre, spine, ribs, shoulder, bench, limbs, dangling, extras]
    for f in fns:
        if only and f.__name__ not in only[0]: continue
        k = len(PART); f(); print(f"{f.__name__:10s}", sum(len(p[0].F) for p in PART[k:]), f"{time.time() - t0:.1f}s", flush=True)
    if LO: PART[:] = [p for p in PART if np.linalg.norm(np.ptp(p[0].V, 0)) > .17 or p[0].M[0] in ("caro_bulb", "caro_eye")]
    W = []
    for g, b, c, ey in PART:
        for m in dict.fromkeys(g.M.tolist()):
            q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(g.M == m); W.append((m, weld(q, c, ey, b)))
    n = np.cumsum([0] + [len(w["P"]) for _, w in W]); P = np.concatenate([w["P"] for _, w in W]); F = np.concatenate([w["F"] + k for (_, w), k in zip(W, n)]); print("built", len(F), "tris", len(P), "verts", f"{time.time() - t0:.1f}s", flush=True); pickle.dump(dict(P=P, F=F, C=np.concatenate([w["C"][:, :3] for _, w in W]), M=np.concatenate([np.full(len(w["F"]), m) for m, w in W])), open(f"{out}/{nm}_look.pkl", "wb")) if not LO else None
    if "--look" in sys.argv: return
    O = np.clip(C.ao(P + np.concatenate([w["N"] for _, w in W]) * 1e-4, F, 8 if QUICK else 40), 0, 1) ** .9; prims = {}
    for (m, w), k in zip(W, n):
        ne = len(w["P"]); col = np.c_[np.sqrt(np.clip(w["C"][:, :3], 0, 1)), w["C"][:, 3] if w["C"].shape[1] == 4 else O[k:k + ne]]; at = dict(POSITION=C.Y(w["P"]), NORMAL=C.Y(w["N"]), TEXCOORD_0=np.stack([w["UV"][:, 0], 1 - w["UV"][:, 1]], -1).astype(np.float32), JOINTS_0=w["J"], WEIGHTS_0=w["K"], COLOR_0=(col * 255 + .5).astype(np.uint8))
        if w["E"] is not None: at["_EYE"] = w["E"].astype(np.float32)
        prims.setdefault(m, []).append((at, w["F"]))
    pr = []
    for m, l in prims.items(): nn = np.cumsum([0] + [len(a["POSITION"]) for a, _ in l]); pr.append(dict(node="body_mesh", mat=m, attr={k: np.concatenate([a[k] for a, _ in l]) for k in l[0][0]}, idx=np.concatenate([f + q for (_, f), q in zip(l, nn)])))
    par = [(-1 if b[1] is None else BI[b[1]]) for b in B]; PY = C.Y(POS); loc = np.array([PY[i] - (PY[p] if p >= 0 else 0) for i, p in enumerate(par)]); ibm = np.tile(np.eye(4).ravel(), (len(PY), 1)); ibm[:, 12:15] = -PY; os.makedirs(out, exist_ok=True)
    tips = {s: [round(float(q), 4) for q in C.Y(FING[s, 1][3] - FING[s, 1][2])] for s in "LR"}; mt = dict(name=nm, tips=tips, joints={k: [round(float(x), 4) for x in p] for k, p in zip(NAMES, POS)}, parents=par, chains=[[p, l] for p, _, l in CH], deck=DZ, crown=CZ, k=1.72, belly=dict(shoes=[-.25, .40, DZ + .225, 14], cap=[.29, .36, DZ + .235, -18], bell=[.035, .47, DZ + .235, 20], form=[0, .108, DZ + .66, 4, 86, 1.35]))
    RM.write_glb(f"{out}/{nm}{'_lo' if LO else ''}.glb", pr, mt, skins=dict(names=NAMES, parents=par, local=loc, ibm=ibm)); print({k["mat"]: len(k["idx"]) for k in pr}, "total", sum(len(k["idx"]) for k in pr), "bones", len(B), f"{time.time() - t0:.0f}s")


def weld(g, c, e, b):
    if isinstance(b, tuple): J_, K_ = b
    else: J_, K_ = np.tile([BI[b], 0, 0, 0], (len(g.V), 1)), np.tile([1., 0, 0, 0], (len(g.V), 1))
    t = g.V[g.F] * 2e4; k = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g.keep(mm(k, axis=1) > 1e-3); N = corner_normals(g.V, g.F, g.crease).reshape(-1, 3); f = g.F.ravel(); X = [np.round(g.V[f] * 2e4), np.round(N * 200), np.round(g.UV[f] * 8192), np.round(c[f] * 255)] + ([np.round(e[f] * 4096)] if e is not None else [])
    k = np.concatenate(X, 1).astype(np.int64); k = np.ascontiguousarray(k).view(np.dtype((np.void, k.dtype.itemsize * k.shape[1]))).ravel(); _, i, inv = np.unique(k, return_index=True, return_inverse=True); w = np.round(K_[f][i] * 255).astype(int); w[:, 0] += 255 - w.sum(1); return dict(P=g.V[f][i].astype(float), N=N[i], UV=g.UV[f][i], C=c[f][i], E=None if e is None else e[f][i], F=inv.reshape(-1, 3), J=J_[f][i].astype(np.uint8), K=np.clip(w, 0, 255).astype(np.uint8))


if __name__ == "__main__": main()
