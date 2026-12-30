"""python tools/art/maalik.py OUTDIR [--quick] [--tex] [--only=head,mouth,…]   the Owner as big as his house, from the waist up (17 m) -> maalik.glb
Two windows = his eyes (lids and balls are bigeye.glb), the front door = his jaws: broken columns for teeth, the stair carpet for a tongue. The house front opens like his coat: storeys = ribs with the rooms the player knows, stairs = spine, a chandelier = heart. Doors = his hands, hinges = knuckles, keys = nails.
front +y, his own left -x, z up, metres. One bone a piece, only neck, stairs and tongue bend. COLOR_0: r = number of its light / 255 (0 = none), g = how clean, b = how far it sways, a = occlusion
Rooms come from tools/art/ortho.mjs (OUTDIR/../own/rooms/*.f32, see HANDOFF)."""
import sys, os, time, pickle
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from kit import *
from kit import _pt
import room as RM, carousel as C, facade as FA, windows as WN, props as P, joinery as JN
from room import Wall
A = lambda *q: np.array(q, float); mm = np.linalg.norm; unit = lambda q: np.asarray(q, float) / (mm(q) + 1e-12); rnd = lambda s: np.random.default_rng(abs(int(s)) + (5000 if s < 0 else 0)); QUICK = "--quick" in sys.argv; TEX = os.environ["TEXDIR"]; ROOMS = os.environ.get("ROOMS", "/tmp/claude-0/s/544605272764/scratchpad/raw/own/rooms")

HD, YF = A(0, 1.30, 10.55), 2.15                                                               # joint of the head, how far the face stands in front of it
HX, SH, EL, WR = 4.40, 7.75, 4.15, .55                                                         # arms hang here: shoulder, elbow, wrist
JP = HD + A(0, YF - 2.75, -.95); ROOM_Z = [2.62, 4.36, 6.12, 7.78]; SG = dict(L=-1, R=1)
B = [("root", None, (0, 0, 0)), ("belly", "root", (0, -.3, 1.6)), ("chest", "belly", (0, -.3, 3.9)), ("neck1", "chest", (0, -.15, 8.1)), ("neck2", "neck1", (0, .55, 9.3)), ("head", "neck2", tuple(HD)), ("jaw", "head", tuple(JP)), ("heart", "chest", (0, .55, 7.5))]
for s, g in SG.items():
    B += [("brow" + s, "head", tuple(HD + A(g * 1.2, YF + .1, 2.1))), ("coat" + s, "chest", (g * 3.52, .62, 5.2)), ("cla" + s, "chest", (g * 1.3, -.1, 7.75)), ("arm" + s, "cla" + s, (g * HX, -.1, SH)), ("fore" + s, "arm" + s, (g * HX, -.1, EL)), ("hand" + s, "fore" + s, (g * HX, -.1, WR))]
for i in range(6): B.append((f"rib{i}", "chest", ((1 if i % 2 else -1) * .72, -.75, (ROOM_Z[i // 2] + ROOM_Z[i // 2 + 1]) / 2)))
TG = [A(0, YF - 2.35 + .62 * i, -1.86) for i in range(4)] + [A(0, YF + .42, -2.15), A(0, YF + .46, -2.75)]
for i, p in enumerate(TG): B.append((f"tg{i}", "jaw" if i == 0 else f"tg{i - 1}", tuple(HD + p)))
FL, FW, FX = (.66, .54, .46), (.34, .31, .28), (-.565, -.19, .19, .565); FING = {}
for s, g in SG.items():
    h = A(g * HX, -.1, WR)
    for k in range(5):
        if k < 4: q = h + A(FX[k] * g, .02, -1.66); d = unit(A(g * FX[k] * .10, 0, -1)); L = np.array(FL) * [1.0, 1.10, 1.06, .90][k]          # k = 0 next to the body .. 3 next to the thumb
        else: q = h + A(g * .80, .04, -.52); d = unit(A(g * .72, .20, -.74)); L = np.array([.62, .50, 0.])
        FING[s, k] = (q, d, L); B += [(f"f{s}{k}", f"hand{s}", tuple(q)), (f"g{s}{k}", f"f{s}{k}", tuple(q + d * L[0]))]
        if k < 4: B.append((f"t{s}{k}", f"g{s}{k}", tuple(q + d * (L[0] + L[1]))))
HANG = []                                                                                      # chains: bone they hang from, place, length
def hang(bone, p, l): HANG.append((bone, tuple(p), l)); return f"ch{len(HANG) - 1}"
for x, l in ((-1.25, .95), (-.62, 1.35), (0, 1.75), (.66, 1.20), (1.22, .85)): hang("jaw", HD + A(x, YF - .02 - .05 * x * x, -2.44), l)
for bone, p, l in (("armL", (-HX + .1, 1.0, 6.5), 1.3), ("armR", (HX - .2, 1.0, 6.9), 1.6), ("foreL", (-HX - .5, .1, 1.7), .9), ("foreR", (HX + .5, .2, 1.8), 1.1), ("chest", (-1.7, 1.3, 2.5), 1.2), ("chest", (1.2, 1.4, 2.55), 1.5)): hang(bone, p, l)
for i, (b, p, l) in enumerate(HANG): B += [(f"ch{i}", b, p), (f"cd{i}", f"ch{i}", (p[0], p[1], p[2] - l / 2))]
NAMES = [b[0] for b in B]; BI = {n: i for i, n in enumerate(NAMES)}; POS = np.array([np.asarray(b[2], float) for b in B])

# ---- parts
PART, LIGHTS, SAME = [], [], dict(paint_old="oak_dark", mahog="oak_dark", bulb="maalik", wax="stonecut", gilt="brass", ashlar="limestone")
def add(bone, g, clean=1., sway=0., light=None):
    if isinstance(g, (list, tuple)): g = merge(list(g))
    if not len(g.F): return g
    g = orient(g); g.M = np.array([SAME.get(m, m) for m in g.M], object); c = np.zeros((len(g.V), 3)); c[:, 0] = 0 if light is None else (light + 1) / 255; c[:, 1] = clean(g.V) if callable(clean) else clean; c[:, 2] = sway(g.V) if callable(sway) else sway; LIGHTS[light].update(b=bone) if light is not None and isinstance(bone, str) else None; PART.append((g, bone, c)); return g
def orient(g):
    """every closed piece turns its faces outwards; sheets are left as they are"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    g = g.copy(); _, inv = np.unique(np.round(g.V * 5e3).astype(np.int64), axis=0, return_inverse=True); f = inv.ravel()[g.F]; n = f.max() + 1; m = len(f); _, l = connected_components(coo_matrix((np.ones(m * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)), directed=False); t = l[f[:, 0]]; k = t.max() + 1
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1).astype(np.int64); et = np.tile(t, 3); _, ei, ec = np.unique(e[:, 0] * n + e[:, 1], return_inverse=True, return_counts=True); lone = np.bincount(et, ec[ei.ravel()] == 1, k) / np.maximum(np.bincount(et, minlength=k), 1); q = g.V[g.F].astype(float); w = np.bincount(t, minlength=k); c = np.stack([np.bincount(t, q[:, :, a].mean(1), k) for a in range(3)], 1) / np.maximum(w, 1)[:, None]; q = q - c[t][:, None]; vol = np.bincount(t, (q[:, 0] * np.cross(q[:, 1], q[:, 2])).sum(1), k); bad = (vol < 0) & (lone < .012); fl = bad[t]
    if g.N is not None: g.N = g.N.copy(); g.N[np.unique(g.F[fl])] *= -1
    g.F = np.where(fl[:, None], g.F[:, [0, 2, 1]], g.F); return g
def lamp(kind, p): LIGHTS.append(dict(kind=kind, p=[round(float(q), 3) for q in p])); return len(LIGHTS) - 1
def along(names, at, f):
    """weights that go from bone to bone where f(V) passes the values at"""
    def w(V):
        t = np.interp(f(V), at, np.arange(len(at), dtype=float)); i = np.minimum(t.astype(int), len(at) - 2); r = t - i; r = r * r * (3 - 2 * r); q = np.array([BI[n] for n in names]); J = np.zeros((len(V), 4), int); K = np.zeros((len(V), 4)); J[:, 0], J[:, 1] = q[i], q[i + 1]; K[:, 0], K[:, 1] = 1 - r, r; return J, K
    return w
def turned(g, x, y, z, o): M = np.stack([x, y, z], 1); g = g.copy(); g.V = (g.V @ M.T + np.asarray(o)).astype(np.float32); return g if np.linalg.det(M) > 0 else g.flip()
def tilt(g, c, ax, deg): c = np.asarray(c, float); return g.mv(*-c).rot(ax, deg).mv(*c)
box = lambda x0, x1, y0, y1, z0, z1, m="stonecut", b=.012: rbox(x1 - x0, y1 - y0, z1 - z0, b, m).mv((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
def recut(g, k): g = g.copy(); g.UV = g.UV * k; return g
def inside(p, poly): from skimage.measure import points_in_poly; return points_in_poly(p, np.asarray(poly, float))
def cut(g, *polys):
    g = g.copy(); c = g.V[g.F].mean(1)[:, :2]; k = np.zeros(len(c), bool)
    for q in polys: k |= inside(c, q)
    return g.keep(~k)
def jag(cx, cz, rx, rz, seed, n=15, step=.11):
    """a hole where stones have fallen out: steps like the courses of a wall"""
    r = rnd(seed); a = np.sort(r.uniform(0, 6.283, n)); k = r.uniform(.72, 1.18, n); p = np.stack([cx + rx * k * np.cos(a), cz + rz * k * np.sin(a)], 1); q = []
    for i in range(n): b = p[(i + 1) % n]; q += [p[i], [p[i][0] * .35 + b[0] * .65, p[i][1] + r.normal(0, .02)]]
    return np.array(q) + r.normal(0, step * .10, (2 * n, 2))
def union(polys, box_, res=.016):
    """outlines of overlapping holes"""
    from skimage.measure import find_contours, approximate_polygon, grid_points_in_poly
    x0, x1, z0, z1 = box_; w, h = int((x1 - x0) / res), int((z1 - z0) / res); m = np.zeros((h + 2, w + 2), bool)
    for q in polys: m[1:-1, 1:-1] |= grid_points_in_poly((h, w), (np.asarray(q)[:, ::-1] - [z0, x0]) / res)
    return [approximate_polygon(c, .8)[:-1][:, ::-1] * res + [x0 - res, z0 - res] for c in find_contours(m.astype(float), .5) if len(c) > 12]
def rim(poly, d0, d1, mat="brick"):
    """broken thickness of a wall along an outline (local x, y; z = out)"""
    p = np.r_[poly, poly[:1]]; L = _pt(p); r = rnd(len(p)); T = TILE.get(mat, 1.8); k = 3; V = np.stack([np.c_[p + (r.normal(0, .016, p.shape) if 0 < j < k - 1 else 0), np.full(len(p), d0 + (d1 - d0) * j / (k - 1))] for j in range(k)]); g = Geo(V, grid_faces(k, len(p)), np.stack([np.repeat((L / T)[None], k, 0), np.repeat((np.linspace(0, abs(d1 - d0), k) / T)[:, None], len(p), 1)], -1), mat, 25); c = np.asarray(poly).mean(0); q = g.V[g.F]; nn = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return g if ((c - q.mean(1)[:, :2]) * nn[:, :2]).sum() > 0 else g.flip()
def moulding(prof, path, mat="stonecut", up=(0, 1, 0), caps=True):
    """along a wall drawn flat (x along, y up, z out): it must look out"""
    g = sweep(prof, path, mat, up=up, caps=caps); q = g.V[g.F]; return g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else g.flip()
def beam(a, b, w, h, seed=0, mat="oak_dark", broken=(0, 1), up=(0, 0, 1)):
    """a joist; broken ends splinter"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); u = unit(np.cross(d, up)); v = np.cross(u, d); r = rnd(seed + 77); L = mm(b - a); T = TILE.get(mat, 1.2); n = 5; c = np.array([(-1, -1), (-.1, -1.0), (1, -1), (1, .1), (1, 1), (.1, 1), (-1, 1), (-1, -.1)]) * [w / 2, h / 2]; ts = [0, .5, 1.]; V = []
    for t in ts: e = np.zeros(8) if t == .5 or not broken[int(t)] else r.uniform(-.05, .26, 8) * (1 if t else -1); V.append(a + d * (L * t) + np.outer(e, d) + np.outer(c[:, 0], u) + np.outer(c[:, 1], v))
    V = np.array(V); V = np.concatenate([V, V[:, :1]], 1); q = np.r_[0, np.cumsum(mm(np.diff(np.r_[c, c[:1]], axis=0), axis=1))]; g = [Geo(V, grid_faces(3, 9), np.stack([np.repeat((q / T)[None], 3, 0), np.repeat((np.array(ts) * L / T)[:, None], 9, 1)], -1), mat, 30)]
    for i, sg in ((0, 1), (2, -1)): m = V[i, :8].mean(0) + d * (.10 * (-1 if i == 0 else 1) * 0 + 0); g.append(Geo(np.r_[V[i, :8], [m]], [[k, (k + 1) % 8, 8] for k in range(8)], np.r_[c, [[0, 0]]] / T, mat, 20))
    out = []
    for x in g: t = x.V[x.F]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); o = (a + b) / 2; out.append(x if ((t.mean(1) - (a + d * ((t.mean(1) - a) @ d)[:, None]) if x is g[0] else (t.mean(1) - o)) * nn).sum() > 0 else x.flip())
    return merge(out)
CELL = lambda i: (((i % 3) * 682.67 + 3) / 2048, ((i // 3) * 456 + 3) / 1280, 676.6 / 2048, 450 / 1280); WCELL = lambda j: ((j * 256 + 5) / 2048, 917 / 1280, 246 / 2048, 358 / 1280); HOT = (7 * 256 + 230) / 2048, 1000 / 1280
def lit(g, j, light, bone, clean=1.):
    """glow of a window, or a lamp (j None), as a piece of the picture"""
    g = g.copy(); g.M[:] = "maalik"
    if j is None: g.UV = np.tile([HOT[0], 1 - HOT[1]], (len(g.V), 1)).astype(np.float32)
    else: x, y, w, h = WCELL(j); u = np.clip(g.UV, 0, 1); g.UV = np.stack([x + u[:, 0] * w, 1 - (y + (1 - u[:, 1]) * h)], 1).astype(np.float32)
    return add(bone, g, clean, 0, light)
NW = [0]
def window(put, bone, kind, x, z, w, h, seed=0, lod=1, pic=None, clean=.8, broken=0., pediment=False, holes=(), sur=True):
    """a window of the house on a wall; put(g) carries wall places to the giant"""
    q = WN.window(kind, w, h, seed, lod); mv = lambda g: g.mv(x, z, 0); f = q["frame"]
    if broken: f = splinter(f, w, h, broken, seed)
    add(bone, put(cut(mv(f), *holes)), clean); c = mv(q["glow"]); p = put(c.copy()).V.mean(0); NW[0] += 1; j = (NW[0] * 5 + 2) % 7 if pic is None else pic
    if pic != -1: lit(put(c), j, lamp("win", p), bone)
    if sur: add(bone, put(cut(mv(WN.surround(kind, w, h, seed, lod, **(dict(pediment=True) if pediment else {}))), *holes)), clean)
def splinter(g, w, h, k, seed):
    """most of the bars are gone"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    u, inv = np.unique(np.round(g.V * 2e3).astype(int), axis=0, return_inverse=True); inv = inv.ravel(); f = inv[g.F]; n, l = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(u), len(u))), directed=False); t = l[f[:, 0]]; c = g.V[g.F].mean(1); kill = np.zeros(n, bool); r = rnd(seed + 5)
    for i in range(n):
        m = t == i
        if not m.any(): continue
        p = g.V[g.F[m]].reshape(-1, 3); lo, hi = p.min(0), p.max(0); big = hi[0] - lo[0] > w * .9 or hi[1] - lo[1] > h * .9; q = (lo + hi) / 2; e = np.hypot(q[0] / (w / 2), (q[1] - h * .5) / (h / 2)); kill[i] = not big and (e < .93 and r.random() < k)
    return g.copy().keep(~kill[t])

# ---- the head: flat places (along the front, up, outwards) are laid round a skull
RF, S1, RC, T1 = 5.0, 1.70, .60, np.radians(83)
def plan(s):
    s = np.asarray(s, float); sg = np.sign(s); a = np.abs(s); h1 = S1 / RF; h = np.minimum(a / RF, h1); x, y = RF * np.sin(h), RF * (np.cos(h) - 1); c = np.clip(a - S1, 0, RC * (T1 - h1)); hh = h1 + c / RC; x = x + RC * (np.sin(hh) - np.sin(h1)); y = y + RC * (np.cos(hh) - np.cos(h1)); r = np.maximum(a - S1 - RC * (T1 - h1), 0); x = x + r * np.cos(T1); y = y - r * np.sin(T1); hd = np.where(a > S1, hh, h); return sg * x, y, sg * np.sin(hd), np.cos(hd)
def dent(s, z): a = np.abs(s); return -.36 * np.exp(-((a - 1.12) / .62) ** 2 - ((z - 1.05) / .85) ** 2) + .20 * np.exp(-((a - 1.62) / .42) ** 2 - ((z + .16) / .36) ** 2) + .12 * np.exp(-(a / 1.2) ** 2 - ((z - 2.3) / .35) ** 2)
def HEAD(g, cut_=.45):
    g = fine(g, cut_) if cut_ else g.copy(); s, z, d = g.V.T.astype(float); x, y, nx, ny = plan(s); e = d + dent(s, z); w = np.interp(z, [-2.6, -1.9, -.9, .2, 1.4, 2.6], [.74, .82, .90, .97, 1.03, 1.03]); q = np.interp(z, [-2.6, -1.0, 1, 2.6], [-.16, .02, 0, .12]); g.V = np.stack([(x + nx * e) * w, YF + y + ny * e + q, z], 1).astype(np.float32) + HD.astype(np.float32); return g.flip()                  # (along, up, out) is left-handed here
EYE = (1.12, .28, 1.28, 1.64)                                                                  # place along the front, sill, width, height
BREAK = [jag(1.98, 1.72, .34, .46, 3), jag(-1.72, .10, .24, .30, 5), jag(.42, 2.30, .16, .30, 8), jag(-3.2, 1.9, .5, .36, 9), jag(3.5, .1, .42, .5, 12), jag(1.28, -.18, .20, .20, 14)]


def head():
    r = rnd(4); ex, ez, ew, eh = EYE; op = [WN.opening("arch", ew, eh) + [s * ex, ez] for s in (-1, 1)]; sw = [WN.opening("rect", .72, 1.2) + [s * 3.25, .35] for s in (-1, 1)]
    low = [(-4.3, -1.15), (-3.7, -1.30), (-3.1, -1.16), (-2.6, -1.42), (-2.2, -1.36), (-1.98, -1.52), (-1.84, -1.2), (-1.80, -.62)]; out = np.array(low + [(1.80, -.62), (1.86, -1.1), (2.0, -1.46), (2.3, -1.30), (2.7, -1.44), (3.2, -1.12), (3.8, -1.26), (4.3, -1.1), (4.3, 2.60), (-4.3, 2.60)]); hs = union(op + sw + BREAK, (-4.4, 4.4, -1.6, 2.7)); add("head", HEAD(FA.fill(out, hs, "limestone"), .38), .9)
    for q in hs: add("head", HEAD(rim(q, 0, -.24), None), .55)
    add("head", HEAD(rim(out[:-2][::-1], 0, -.24).flip(), None), .5)
    for s in (-1, 1): window(HEAD, "head", "arch", s * ex, ez, ew, eh, 3 if s > 0 else 6, 0, -1, .85, .97 if s > 0 else .72, holes=BREAK); window(HEAD, "head", "rect", s * 3.25, .35, .72, 1.2, 4, 1, None, .8, holes=BREAK)
    # brows: heavy cornice, broken over the nose, on their own bones
    PR = np.array(FA.CORN) * [1.02, .66] + [.04, 0]
    for s, g in SG.items():
        t = np.linspace(0, 1, 9); p = np.stack([.24 + 2.00 * t, 1.64 + .80 * t ** .85 + .09 * np.sin(t * 3.1), 0 * t], 1); p = p if g > 0 else (p * [-1, 1, 1])[::-1]; add("brow" + s, HEAD(cut(moulding(PR, p), BREAK[2]), .3), .9); q = p[:, :2]
        for i in range(9): k = (i + .5) / 9; x = np.interp(k, np.linspace(0, 1, 9), q[:, 0]); y = np.interp(k, np.linspace(0, 1, 9), q[:, 1]); a = np.degrees(np.arctan2(*(q[min(int(k * 8) + 1, 8)] - q[int(k * 8)])[::-1])); add("brow" + s, HEAD(rbox(.10, .11, .17, .008, "stonecut").rot("z", a).mv(x, y - .19, .16), None), .7)
    # nose: a scroll bracket standing on its head, nostrils are its rolls
    n = WN.console(.62, 1.72, .86, r, 0).sc(1, -1, 1).mv(0, -.42, 0); add("head", HEAD(n, .3), .95); add("head", HEAD(box(-.19, .19, 1.20, 2.55, -.02, .13), .4), .9)
    for s in (-1, 1): a = np.linspace(0, 12.5, 34); q = .19 * (1 - a / 14.5); add("head", HEAD(tube(np.stack([s * (.36 + q * np.cos(a)), -.17 + q * np.sin(a), .34 - .10 * (1 - a / 12.5)], 1), np.linspace(.055, .022, 34), 7, "stonecut"), None), .8)
    # cornice all round, cracked over the nose; small blocks under it
    PC = np.array(FA.CORN) * .62
    for a, b, dz, rz in ((-4.35, -.10, 0, 0), (.06, 4.35, -.07, 1.2)): add("head", HEAD(moulding(PC, tilt(Geo(np.c_[np.linspace(a, b, 12), np.full(12, 2.74 + dz), np.zeros(12)], [[0, 1, 2]], np.zeros((12, 2))), (a, 2.74, 0), "z", rz * .35).V), .4), .9)
    for x in np.arange(-4.2, 4.21, .235):
        if abs(x) > .16 and r.random() > .06: add("head", HEAD(rbox(.11, .12, .15, .008, "stonecut").mv(x, 2.74 - .19 - (.07 if x > 0 else 0), .10), None), .75)
    for s in (-1, 1):                                                       # corner stones, drain pipes, lamps
        for k, z in enumerate(np.arange(-1.18, 2.30, .29)):
            if r.random() < .10: continue
            w = .30 if k % 2 else .44; add("head", HEAD(cut(rbox(w, .268, .07, .014, "stonecut").mv(s * 2.06, z + .14, .02), *BREAK), None), .85)
        p = np.array([(2.52, 2.45, .10), (2.50, 1.6, .10), (2.46, .7, .10), (2.42, -.4, .10), (2.40, -1.05, .10), (2.34, -1.30, .20), (2.20, -1.52, .34)]) * [s, 1, 1]; add("head", HEAD(tube(catmull(p, 3), .062, 9, "iron"), None), .8); [add("head", HEAD(lathe([[.062, -.05], [.085, -.05], [.085, .05], [.062, .05]], 9, "iron").rot("x", -90).mv(s * np.interp(z, [-1.05, 2.45], [2.40, 2.52]), z, .10), None), .8) for z in (2.0, 1.0, 0., -.9)]
        a_, _, c_ = FA.lantern(); q = lambda g: g.sc(1.75).rot("x", 90).sc(1, 1, -1).mv(0, 0, 0)
        up = lambda g: Geo(np.stack([g.V[:, 0] * 1.75 + s * 2.05, g.V[:, 2] * 1.75 - .45, (.31 - g.V[:, 1]) * 1.75 + .05], 1), g.F, g.UV, "iron", g.crease); a2 = up(a_); a2.M = a_.M; add("head", HEAD(a2, None), .8); l = up(c_); l.V[:, :2] = (l.V[:, :2] - l.V[:, :2].mean(0)) * 1.5 + l.V[:, :2].mean(0); w = HEAD(l, None); lit(w, None, lamp("lamp", w.V.mean(0)), "head")
    # the roof is his hat
    h = HD; W = lambda g: g.mv(*h); add("head", W(FA.hip(-2.42, 2.42, YF - 3.55, YF + .34, 2.90, 1.15, 1.30, 5.05)), .85)
    q = np.array([(3.45, 0), (3.45, .42), (2.75, .55), (2.25, .95), (1.92, 1.55), (1.72, 2.2), (1.62, 2.75), (1.62, 3.15)]); arc = np.array([(1.62 * np.cos(a), 3.15 + 1.0 * np.sin(a)) for a in np.linspace(0, np.pi, 11)[1:-1]]); o = np.r_[q, arc, q[::-1] * [-1, 1]] * .60 + [0, 2.86]; ov = WN.opening("round", .60, .96) + [0, 3.62]; add("head", HEAD(FA.fill(o, [ov], "stonecut").mv(0, 0, .06), .4), .85); add("head", HEAD(WN.run(np.array([(0, -.9), (0, .02), (.06, .10), (.10, .16), (.20, .18), (.24, .14), (.24, -.9)]) * .62, o, "stonecut").mv(0, 0, .06), None), .85)
    window(lambda g: HEAD(g.mv(0, 0, .06), None), "head", "round", 0, 3.62, .60, .96, 4, 1, 2, .8)
    for s in (-1, 1):
        for x0, z0, r0, n_ in ((1.55, 3.34, .30, 15.), (.86, 4.50, .18, 11.)): a = np.linspace(0, n_, 30); k = r0 * (1 - a / (n_ + 1.6)); add("head", HEAD(tube(np.stack([s * (x0 + k * np.cos(a)), z0 + k * np.sin(a), .13 + 0 * a], 1), np.linspace(.05, .02, 30), 6, "stonecut"), None), .85)
    for x, y, t, k in ((-1.05, YF - .95, -7, 1.0), (1.05, YF - .95, 6, 1.0), (-1.05, YF - 2.15, -9, .9), (1.05, YF - 2.15, 8, .9), (0, YF - .92, 0, 1.25)): add("head", W(FA.finial(1.05 * k).rot("y", t).mv(x, y, 5.05)), .8)
    for x, y, w, d, z1, t in ((-1.62, YF - 1.55, .74, .56, 6.35, -7), (1.45, YF - 2.2, .62, .82, 6.9, 5), (.35, YF - 2.9, .95, .52, 6.2, 11)):      # chimneys
        g = [recut(box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, 3.2, z1 - .28, "brick"), 1.), box(x - w / 2 - .07, x + w / 2 + .07, y - d / 2 - .07, y + d / 2 + .07, z1 - .30, z1 - .14), box(x - w / 2 - .02, x + w / 2 + .02, y - d / 2 - .02, y + d / 2 + .02, z1 - .14, z1)] + [lathe([[.12, 0], [.10, .08], [.10, .34], [.13, .38], [.13, .43], [.08, .43], [.08, .2]], 10, "iron").mv(x + e * w * .24, y, z1) for e in ((-1, 1) if w > .7 else (0,))]; add("head", W(tilt(merge(g), (x, y, 4.0), "y", t)), lambda V: np.clip(1 - .16 * np.maximum(V[:, 2] - h[2] - 4.4, 0), .4, 1))
    X_, Y0, Y1, Z0, Z1 = 2.18, YF - 1.75, YF - .50, -.62, 2.85; add("head", W(merge([quad([-X_, Y0, Z0], [-X_, Y1, Z0], [-X_, Y1, Z1], [-X_, Y0, Z1], "oak_dark", 2, 3).flip(), quad([X_, Y1, Z0], [X_, Y0, Z0], [X_, Y0, Z1], [X_, Y1, Z1], "oak_dark", 2, 3).flip(), quad([-X_, Y0, Z0], [X_, Y0, Z0], [X_, Y1, Z0], [-X_, Y1, Z0], "oak_dark", 4, 2), quad([-X_, Y0, Z1], [X_, Y0, Z1], [X_, Y1, Z1], [-X_, Y1, Z1], "oak_dark", 4, 2).flip()])), .22); add("head", W(quad([-2.40, YF - 3.52, 2.89], [2.40, YF - 3.52, 2.89], [2.40, YF + .32, 2.89], [-2.40, YF + .32, 2.89], "oak_dark", 6, 5).flip()), .5)
    add("head", W(merge([quad([-2.2, YF - 1.75, -.7], [2.2, YF - 1.75, -.7], [2.2, YF - 1.75, 2.8], [-2.2, YF - 1.75, 2.8], "oak_dark", 4, 3).flip(), quad([-2.3, YF - 3.4, -1.2], [2.3, YF - 3.4, -1.2], [2.3, YF - 3.4, 2.8], [-2.3, YF - 3.4, 2.8], "oak_dark", 4, 3)])), .22)


def tooth(L, r, seed, mat="stonecut", sides=12):
    """a broken fluted column from z = 0 down to -L; the end is a slanted fracture"""
    q = rnd(seed); a = np.linspace(0, 2 * np.pi, sides * 2 + 1); fl = np.where(np.arange(sides * 2 + 1) % 2, .90, 1.0); z = [0, .06, .061, .13, .131, .30 * L, .55 * L, .80 * L, L]; k = [1.38, 1.38, 1.22, 1.22, 1.0, 1.0, .95, .80, .26]; ph = q.uniform(0, 6.28); V = []
    for i, (zz, kk) in enumerate(zip(z, k)):
        f = 1 if i < 4 else fl; bite = (q.normal(0, .05, len(a)) * L * (i >= 7)); bite[-1] = bite[0]; sl = .20 * L * np.cos(a - ph) * (i - 6) / 2 if i > 6 else 0 * a; V.append(np.stack([r * kk * f * np.cos(a) + (r * .35 * np.cos(ph) if i == 8 else 0), r * kk * f * np.sin(a) + (r * .35 * np.sin(ph) if i == 8 else 0), -zz + sl * -1 + bite], 1))
    V = np.array(V); T = TILE.get(mat, 1.6); g = Geo(V, grid_faces(len(z), len(a)), np.stack([np.repeat((a * r / T)[None], len(z), 0), np.repeat((np.array(z) / T)[:, None], len(a), 1)], -1), mat, 32); tip = V[-1, :-1].mean(0) - [0, 0, .13 * L]; m = len(a) - 1; e = Geo(np.r_[V[-1, :-1], [tip]], [[j, (j + 1) % m, m] for j in range(m)], np.r_[V[-1, :-1, :2], [tip[:2]]] / T, mat, 20); lid = Geo(np.r_[V[0, :-1:2], [[0, 0, 0]]], [[j, (j + 1) % (m // 2), m // 2] for j in range(m // 2)], np.r_[V[0, :-1:2, :2], [[0, 0]]] / T, mat, 20); q_ = lid.V[lid.F]; lid = lid if np.cross(q_[:, 1] - q_[:, 0], q_[:, 2] - q_[:, 0])[:, 2].sum() > 0 else lid.flip(); o = [lid]
    for x in (g, e): t = x.V[x.F]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); o.append(x if (t.mean(1)[:, :2] * nn[:, :2]).sum() > 0 else x.flip())
    return merge(o)


def mouth():
    r = rnd(11); PL = [(0, -.30), (.30, -.30), (.30, -.22), (.35, -.18), (.35, -.02), (.44, .05), (.47, .11), (.47, .16), (.10, .22), (0, .22)]; s = np.linspace(-1.92, 1.92, 15); lip = lambda q: -.50 + .06 * np.cos(q * 1.7) + .05 * q / 1.9; add("head", HEAD(moulding(PL, np.c_[s, lip(s), 0 * s]), .3), .92)
    up = lambda g, x, z, d: HEAD(Geo(np.stack([g.V[:, 0] + x, g.V[:, 2] + z, d - g.V[:, 1]], 1), g.F, g.UV, g.M[0], g.crease), None)
    LU = [.52, .98, .66, .58, .60, .54, 1.02, .48]
    for i, x in enumerate(np.linspace(-1.50, 1.50, 8)): add("head", up(tooth(LU[i], .145 if i in (1, 6) else .13, i + 3).rot("y", r.normal(0, 4)), x, lip(x) - .29, .17), .95)
    # inside: red damask cheeks, beams on the roof of the mouth, a door for a throat, a bell for an uvula
    H_ = lambda g: g.mv(*HD); y0, y1 = YF - 2.62, YF - .12; W_ = 1.40; red = [quad([-W_, y1, -2.05], [-W_, y0, -2.05], [-W_, y0, -.68], [-W_, y1, -.68], "flock_red", 6, 3).flip(), quad([W_, y0, -2.05], [W_, y1, -2.05], [W_, y1, -.68], [W_, y0, -.68], "flock_red", 6, 3).flip(), quad([W_, y0, -2.05], [-W_, y0, -2.05], [-W_, y0, -.68], [W_, y0, -.68], "flock_red", 5, 3)]
    for g in red: add("head", H_(g), .75)
    add("head", H_(quad([-1.6, y0, -.70], [1.6, y0, -.70], [1.6, y1 + .1, -.70], [-1.6, y1 + .1, -.70], "oak_dark", 6, 5).flip()), .6); [add("head", H_(beam((-1.5, y, -.78), (1.5, y, -.78), .13, .17, i, broken=(0, 0))), .7) for i, y in enumerate(np.linspace(y0 + .2, y1 - .25, 5))]
    for s_ in (-1, 1): d = P.door_leaf(.42, 1.12, [(.07, .10, .35, .48), (.07, .58, .35, 1.02)], .05); d = Geo(np.stack([d.V[:, 0], -d.V[:, 2], d.V[:, 1]], 1), d.F, d.UV, "oak_dark", d.crease); d.sc(s_ * -1, 1, 1); d.rot("z", s_ * -28); add("head", H_(d.mv(s_ * .43, y0 + .06, -1.90)), .8)
    x, y, w, h = WCELL(7); g = quad([-.44, y0 + .02, -1.90], [.44, y0 + .02, -1.90], [.44, y0 + .02, -.76], [-.44, y0 + .02, -.76], "maalik", 2, 2).flip(); g.UV = np.stack([np.where(g.V[:, 0] < 0, 0, 0) + (g.V[:, 0] + .44) / .88, (g.V[:, 2] + 1.90) / 1.14], 1).astype(np.float32); u = g.UV; g.UV = np.stack([x + u[:, 0] * w * .80, 1 - (y + (1 - u[:, 1]) * h)], 1).astype(np.float32); add("head", H_(g), 1, 0, lamp("throat", HD + A(0, y0, -1.3)))
    for s_ in (-1, 1): add("head", H_(box(s_ * .50 - .06, s_ * .50 + .06, y0, y0 + .10, -1.95, -.72, "oak_dark")), .8)
    add("head", H_(lathe([[0, .20], [.05, .20], [.06, .12], [.11, .06], [.13, -.06], [.19, -.16], [.20, -.18], [.17, -.18], [.10, -.05], [0, .03]], 16, "brass").mv(.0, y0 + 1.0, -1.02)), .8); add("head", H_(lathe([[0, 0], [.035, .01], [.045, .05], [.02, .09], [.012, .26]], 8, "iron").mv(0, y0 + 1.0, -1.30)), .8)
    # lower jaw: porch floor and three steps under it
    top = -1.95; s = np.linspace(-1.88, 1.88, 13); ST = [(-.30, 0), (.36, 0), (.40, -.02), (.40, -.10), (.36, -.12), (.28, -.12), (.28, -.15), (.24, -.17), (.24, -.27), (.12, -.28), (.12, -.31), (.08, -.33), (.08, -.46), (-.30, -.46)]; add("jaw", HEAD(moulding(ST, np.c_[s, np.full(13, top), 0 * s]), .3), .92)
    f = HEAD(Geo(np.c_[s, np.full(13, top), np.full(13, -.05)], [[0, 1, 2]], np.zeros((13, 2))), None).V - HD; bk = np.stack([np.interp(s, [-1.88, 1.88], [-1.32, 1.32]), np.full(13, YF - 2.7), np.full(13, top + .02)], 1); V = np.stack([f * (1 - t) + bk * t for t in np.linspace(0, 1, 5)])
    for z, m, c in ((0, "oak_dark", .6), (-.40, "oak_dark", .5)): g = Geo(V + [0, 0, z], grid_faces(5, 13), V[..., [1, 0]] / 1.2, m); t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2].sum(); add("jaw", H_(g if (n > 0) == (z == 0) else g.flip()), c)
    for i, y in enumerate(np.linspace(YF - 2.45, YF - .35, 6)): add("jaw", H_(beam((-1.46 + .1 * r.random(), y, top - .47), (1.46 - .12 * r.random(), y, top - .47), .12, .17, i + 20, broken=(1, 1))), .6)
    for s_ in (-1, 1):                                                      # sides of the jaw run back to the hinge
        o = np.array([(YF - .55, top - .02), (YF - .30, top - .42), (YF - 1.6, top - .52), (YF - 2.75, -1.35), (YF - 3.0, -.95), (YF - 2.75, -.62), (YF - 2.3, -.80), (YF - 1.5, top + .28)]); X = 1.60 * s_; a_ = np.r_[np.c_[np.full(8, X - .11), o], np.c_[np.full(8, X + .11), o]]; F = [[0, i, i + 1] for i in range(1, 7)] + [[8, 8 + i + 1, 8 + i] for i in range(1, 7)] + [t for i in range(8) for t in ([i, 8 + i, 8 + (i + 1) % 8], [i, 8 + (i + 1) % 8, (i + 1) % 8])]; g = Geo(a_, F, np.stack([a_[:, 1], a_[:, 2] + a_[:, 0]], 1) / 1.8, "limestone", 25); t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g = g if ((t.mean(1) - a_.mean(0)) * n).sum() > 0 else g.flip(); add("jaw", H_(fine(g, .5)), .75); add("jaw", H_(lathe([[0, -.20], [.16, -.20], [.20, -.17], [.20, .17], [.16, .20], [0, .20]], 14, "iron").rot("y", 90).mv(X * 1.03, YF - 2.75, -.95)), .8)
    LL = [.92, .56, .62, .50, .66, .54, .60, .50, .84]
    for i, x in enumerate(np.linspace(-1.68, 1.68, 9)): g = tooth(LL[i], .15 if i in (0, 8) else .105, i + 30, sides=9).rot("x", 180).rot("z", 40 * i).rot("y", r.normal(0, 5)); add("jaw", up(g, x, top, .14), .95)
    # tongue: the red stair carpet
    q = catmull([HD + p for p in [TG[0] + A(0, -.25, .05), TG[0], TG[1], TG[2], TG[3] + A(0, 0, .02), A(0, YF + .24, -1.84), TG[4] + A(0, -.01, .08), TG[5], TG[5] + A(0, .02, -.55)]], 3); L = _pt(q); u = np.linspace(-.5, .5, 7); V = np.stack([q + A(.98 * a, 0, 0) + np.outer(.035 * np.cos(a * 9) * np.sin(L * 5), A(0, 0, 1)) - np.outer(np.full(len(q), .10 * (2 * a) ** 2), A(0, 0, -.4)) for a in u]); UV = np.stack([np.repeat((u + .5)[:, None], len(q), 1), np.repeat((L / 1.6)[None], 7, 0)], -1); g = Geo(V, grid_faces(7, len(q)), UV, "runner", 60); lg = np.interp(np.arange(6), np.arange(6), [np.interp(0, [0], [0])] * 6); at = [L[np.argmin(mm(q - (HD + p), axis=1))] for p in TG]
    bone = lambda V_: along([f"tg{i}" for i in range(6)], at, lambda v: L[np.argmin(((v[:, None, 1:] - q[None, :, 1:]) ** 2).sum(-1), 1)])(V_); t = g.V[g.F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); add(bone, g if n[:, 2].sum() > 0 else g.flip(), .9)


def neck():
    """a spiral stair for a neck: steps = vertebrae, drain pipes = tendons, a slate collar behind"""
    r = rnd(21); a0, a1, a2 = POS[BI["neck1"]] - A(0, .1, .5), POS[BI["neck2"]], HD + A(0, -.1, .35); ax = catmull([a0, a1, a2], 12); L = _pt(ax); z_ = lambda V: V[:, 2]; w = along(["chest", "neck1", "neck2", "head"], [7.7, 8.5, 9.6, 10.5], z_); at = lambda t: np.stack([np.interp(t * L[-1], L, ax[:, k]) for k in range(3)], -1); n = 27; rail, foot = [], []
    add(w, tube(ax, .20, 12, "stonecut"), .7)
    for i in range(n):
        t = (i + .5) / n; c = at(t); a = i * 2 * np.pi / 13; R = 1.02 - .14 * np.sin(t * 3.1); d = A(np.cos(a), np.sin(a), 0); e = A(-np.sin(a), np.cos(a), 0); V = []
        for z in (.045, -.045): V += [c + d * .16 + e * .07 + A(0, 0, z), c + d * .16 - e * .07 + A(0, 0, z), c + d * R - e * .28 + A(0, 0, z), c + d * R + e * .28 + A(0, 0, z)]
        V = np.array(V); F = [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [1, 5, 6], [1, 6, 2], [2, 6, 7], [2, 7, 3], [3, 7, 4], [3, 4, 0]]; g = Geo(V, F, np.c_[V @ d, V @ e + V[:, 2]] / 1.2, "oak_dark" if i % 9 else "stonecut", 20); q = g.V[g.F]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * (q.mean(1) - c - d * R * .6)).sum() > 0 else g.flip(); add(w, g, .8); add(w, lathe([[.27, -.07], [.30, -.03], [.30, .03], [.27, .07]], 12, "stonecut").mv(*c), .7)
        rail.append(c + d * (R - .05) + A(0, 0, .74)); add(w, tube([c + d * (R - .05) + A(0, 0, .04), c + d * (R - .05) + A(0, 0, .72)], .020, 5, "iron"), .8) if r.random() > .12 else None
    add(w, tube(rail, .042, 7, "brass"), .7)
    for i, (x, y, rr) in enumerate(((-1.0, .55, .085), (-.62, .95, .06), (.70, .92, .075), (1.02, .45, .09), (-1.15, -.2, .07), (1.12, -.3, .07))): p = catmull([A(x * 1.5, y * .8 - .15, 7.7), A(x * 1.02, y + .1, 8.9), A(x * 1.1, y + .75, 9.8), HD + A(x * 1.25, y + .15, -.75 + .25 * (i % 2))], 5); add(w, tube(p, rr, 8, "iron"), .75); [add(w, lathe([[rr, -.05], [rr * 1.4, -.05], [rr * 1.4, .05], [rr, .05]], 8, "iron").mv(*p[k]), .7) for k in (4, 9, 13)]
    # collar
    a = np.radians(np.linspace(-142, 142, 27)); k = np.cos(a / 2) ** 1.2; lo = np.stack([1.70 * np.sin(a), -.25 - 1.22 * np.cos(a), np.full(27, 8.35)], 1); hi = np.stack([(2.05 + .75 * k) * np.sin(a), -.30 - (1.35 + .95 * k) * np.cos(a), 8.75 + 2.55 * k], 1); T = np.linspace(0, 1, 7); V = np.stack([lo + (hi - lo) * t + np.outer(np.full(27, .22 * np.sin(t * 3.1)), A(0, -.3, 0)) for t in T]); s = _pt(lo * .5 + hi * .5); UV = np.stack([np.repeat((s / 2.4)[None], 7, 0), np.stack([np.interp(T, [0, 1], [0, mm(hi[i] - lo[i]) / 2.4]) for i in range(27)], 1)], -1); g = Geo(V, grid_faces(7, 27), UV, "slate", 60); q = g.V[g.F]; n_ = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); g = g if n_[len(n_) // 4][1] < 0 else g.flip(); add("chest", g, .85); b = g.copy().flip(); b.V = b.V + (np.c_[-b.V[:, 0], -b.V[:, 1] - .3, 0 * b.V[:, 0]] / (mm(b.V[:, :2] + [0, .3], axis=1)[:, None]) * .09).astype(np.float32); b.UV = b.UV * 2.4 / 1.15; b.M[:] = "flock_red"; add("chest", b, .8); add("chest", tube(hi - A(0, 0, .02), .075, 8, "brass"), .55)


def storey(i):
    """one rib: floor, ceiling, the room as a relief of its own picture"""
    sg = 1 if i % 2 else -1; l = i // 2; z0, z1 = ROOM_Z[l] + .11, ROOM_Z[l + 1] - .11; k = (.90, 1.0, .84)[l]; x0, W, D = .74, 2.62 * k, 1.12; bone = f"rib{i}"; r = rnd(i + 50)
    def rib(g, cut_=.36):
        g = fine(g, cut_) if cut_ else g.copy(); x, y, z = g.V.T.astype(float); t = np.clip((x - x0) / W, -.2, 1.25); g.V = np.stack([x * sg, y - .62 * np.maximum(t, 0) ** 2.1, z + .13 * np.sin(np.clip(t, 0, 1.1) * 2.9) - .40 * np.maximum(t, 0) ** 2.0], 1).astype(np.float32); return g if sg > 0 else g.flip()
    n = ROOMN[i]; f = f"{ROOMS}/{n}_z.f32"; z = np.fromfile(f, np.float32).reshape(512, 768, 4)[..., 0]; real = ROOMW[n]; back = np.percentile(z, 3); d = np.clip(z - back, 0, None) * (W / real); d = (D * .92) * (1 - np.exp(-d / (D * .62))); nx, nz = (58, 38) if not QUICK else (30, 20)
    from scipy import ndimage as nd
    d = nd.median_filter(d[::4, ::4], 5); yy, xx = np.mgrid[-9:10, -9:10]; d = nd.grey_erosion(d, structure=-np.hypot(xx, yy) * (W / d.shape[1]) * 2.2); d = nd.gaussian_filter(d, .8)            # nothing steeper than a picture can bear
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz), indexing="ij"); dd = nd.map_coordinates(d, [(1 - v) * (d.shape[0] - 1), (u if sg > 0 else 1 - u) * (d.shape[1] - 1)], order=0); V = np.stack([x0 + u * W, -.74 + dd, z0 + v * (z1 - z0)], -1); x, y, w, h = CELL(i); g = Geo(V, grid_faces(nx, nz), np.stack([x + (u if sg > 0 else 1 - u) * w, 1 - (y + (1 - v) * h)], -1), "maalik", 180); q = g.V[g.F]; g = g if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 1].sum() > 0 else g.flip(); g = less(g, 1000); g.crease = 60; add(bone, rib(g, None), 1, 0, lamp("room", rib(Geo([[x0 + W / 2, .1, (z0 + z1) / 2]] * 3, [[0, 1, 2]], np.zeros((3, 2))), None).V[0]))
    # floor above and below: boards, joists, the stone edge that makes the rib
    y0, y1 = -.80, .42
    for zz, last in ((z0 - .11, 0), (z1 + .11, 1)):
        if last and l < 2: continue
        t = np.linspace(0, 1, 9); jy = y1 + r.normal(0, .045, 9); top = Geo(np.stack([np.c_[x0 + W * 1.02 * t, np.full(9, y0), np.full(9, zz + .06)], np.c_[x0 + W * 1.02 * t, jy, np.full(9, zz + .06)]]), grid_faces(2, 9), np.stack([np.stack([t * 0 + y0, x0 + W * t], 1), np.stack([jy, x0 + W * t], 1)]) / 1.2, "oak_dark"); q = top.V[top.F]; top = top if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else top.flip(); un = top.copy().flip(); un.V = un.V - np.array([0, 0, .13], np.float32); add(bone, rib(top), .8); add(bone, rib(un), .55); [add(bone, rib(beam((x, y0, zz - .11), (x, y1 + r.uniform(.02, .20), zz - .11), .085, .12, i * 10 + j, broken=(0, 1))), .75) for j, x in enumerate(np.linspace(x0 + .12, x0 + W * .98, 8))]
        p = np.stack([np.linspace(x0 - .10, x0 + W * 1.16, 15), np.full(15, y1 + .03), np.full(15, zz + .02)], 1); pr = np.array([(0, -.13), (.05, -.13), (.06, -.07), (.11, -.05), (.12, .02), (.17, .06), (.18, .10), (.18, .13), (0, .15)]); g = sweep(pr * [1, 1.15], p[::-1] if False else p, "stonecut", caps=True); q = g.V[g.F]; g = g if (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 1]).sum() > 0 else sweep(pr * [-1, 1.15], p, "stonecut", caps=True).flip(); add(bone, rib(g, .3), .95)


ROOMN = ["dining", "bedroom", "library", "lounge", "hall", "kitchen"]; ROOMW = dict(dining=6.4, bedroom=4.16, library=10.8, lounge=9.6, hall=3.8, kitchen=5.1)
def ribs(): [storey(i) for i in range(6)]


def spine():
    """the stairs climb from the belly to the neck, every landing is a vertebra"""
    r = rnd(31); w = along(["belly", "chest"], [2.2, 4.2], lambda V: V[:, 2]); n, run_, rise = 7, .150, .148; z = 1.70; k = 0
    while z < 7.7:
        sg = 1 if k % 2 else -1; s_, c_, _ = JN.flight(n, .56, run_, rise, "oak_dark", .40); y = -.58 + .30 * (k % 2) * 0; M = lambda g: turned(g, A(0, 1, 0), A(sg, 0, 0), A(0, 0, 1), A(-sg * run_ * (n - 1) / 2, -.18, z)); add(w, M(s_), .8); add(w, M(c_), .9); L = run_ * (n - 1); z2 = z + n * rise
        add(w, beam((-sg * L / 2 - sg * .1, .12, z - .05), (sg * L / 2, .12, z2 - .17), .06, .26, k, broken=(0, 0)), .8); add(w, box(sg * L / 2 - (.0 if sg > 0 else .34), sg * L / 2 + (.34 if sg > 0 else .0), -.58, .16, z2 - .13, z2, "stonecut"), .9)
        q = [A(-sg * L / 2 + sg * L * t, .10, z + rise + (n - 1) * rise * t) for t in np.linspace(0, 1, n)]; add(w, tube([p + A(0, 0, .55) for p in q], .030, 6, "brass"), .7); [add(w, tube([p, p + A(0, 0, .55)], .015, 5, "iron"), .8) for p in q]
        c = A(sg * (L / 2 + .27), .12, z2); add(w, merge([rbox(.13, .13, .70, .012, "stonecut").mv(0, 0, .35), lathe([[0, .70], [.09, .72], [.05, .78], [.09, .86], [.10, .94], [.05, 1.04], [.015, 1.22], [0, 1.24]], 9, "stonecut")]).rot("y", sg * 9).mv(*c), .9); z = z2; k += 1
    g = quad([-.76, -.78, 1.6], [.76, -.78, 1.6], [.76, -.78, 8.0], [-.76, -.78, 8.0], "flock_red", 3, 12).flip(); add(w, g, .55)


def heart():
    """the chandelier of the baithak where a heart should be"""
    c = POS[BI["heart"]]; o = c - A(0, 0, 2.0); add("heart", C.chain([c, o + A(0, 0, .45)], .13, .016), .8); add("heart", lathe([[0, -.42], [.03, -.40], [.07, -.34], [.04, -.27], [.10, -.18], [.13, -.08], [.08, .02], [.05, .08], [.06, .18], [.12, .23], [.07, .30], [.03, .36], [.03, .48], [0, .50]], 14, "brass").mv(*o), .9); r = rnd(2)
    for ring, (m, R, z, ph) in enumerate(((8, .62, .02, 0), (5, .36, .26, .4))):
        for k in range(m):
            a = ph + k * 2 * np.pi / m; d = A(np.cos(a), np.sin(a), 0); p = catmull([o + d * .05 + A(0, 0, z - .06), o + d * R * .35 + A(0, 0, z - .22), o + d * R * .8 + A(0, 0, z - .16), o + d * R + A(0, 0, z + .02)], 4); add("heart", tube(p, np.linspace(.024, .016, len(p)), 6, "brass"), .9); add("heart", lathe([[0, 0], [.055, .01], [.07, .03], [.02, .04], [.022, .12], [0, .12]], 8, "brass").mv(*p[-1]), .9)
            lit(lathe([[0, 0], [.024, .02], [.030, .05], [.016, .10], [0, .15]], 7, "maalik").mv(*(p[-1] + A(0, 0, .12))), None, LH, "heart"); [add("heart", lathe([[0, 0], [.017, .02], [.020, .05], [0, .08]], 5, "brass").mv(*(o + d * R * q + A(0, 0, z - .30 - .1 * r.random()))), 1.) for q in (.55, .95)]


def coat():
    """the house front, torn open in the middle: two leaves with windows, red damask inside"""
    for s, sg in SG.items():
        r = rnd(60 + sg); b = POS[BI["coat" + s]]; an = np.radians(66); u = A(-sg * np.cos(an), np.sin(an), 0); n = A(sg * np.sin(an), np.cos(an), 0); z0, z1 = 2.05, 7.62; Wd = 2.95                       # drawn open: the leaf stands 66 degrees off the front
        def put(g, c=.5): g = fine(g, c) if c else g.copy(); x, y, d = g.V.T.astype(float); d = d + .20 * np.sin(np.clip(x / Wd, 0, 1) * 3.1); g.V = (A(b[0], b[1], 0) + np.outer(x, u) + np.outer(d, n) + np.outer(y, A(0, 0, 1))).astype(np.float32); return g.flip() if sg < 0 else g
        fl = lambda g: g if sg < 0 else g                                                      # local frame: x from the hinge to the middle, y up, z out
        zz = np.linspace(z0, z1, 24); e = Wd - .30 + .22 * np.sin(zz * 2.3 + sg) + r.normal(0, .11, 24); e[-3:] += [.0, .1, .16]; bx = np.linspace(0, e[0], 8)[1:-1]; out = np.r_[[[0, z0 + .2]], np.c_[bx, z0 + r.uniform(-.25, .25, 6)], np.c_[e, zz], [[0, z1]]]; wins = [("arch", .78, 1.36, 1.05, 5.62), ("arch", .70, 1.36, 2.12, 5.62), ("rect", .80, 1.22, 1.05, 3.55), ("rect", .72, 1.22, 2.06, 3.55)]; hol = [jag(1.75, 5.18, .36, .17, 70 + sg), jag(.42, 3.0, .22, .30, 74 + sg)]
        hs = union([WN.opening(k, w, h) + [x, z] for k, w, h, x, z in wins] + hol, (-.1, 3.4, 1.6, 7.7)); g = FA.fill(out, hs, "limestone"); add("coat" + s, put(g), .9); q = g.copy().flip(); q.V[:, 2] -= .20; q.UV = q.V[:, :2] / 1.15; q.M[:] = "flock_red"; add("coat" + s, put(q), .85); add("coat" + s, put(rim(out, 0, -.20).flip(), None), .6); [add("coat" + s, put(rim(h, 0, -.20), None), .55) for h in hs]
        for j, (k, w, h, x, z) in enumerate(wins): window(lambda g: put(g, None), "coat" + s, k, x, z, w, h, j + 2, 1, None, .85, holes=hol, pediment=k == "rect" and j == 2)
        STR = np.array(FA.STRG) * .8; add("coat" + s, put(cut(moulding(STR, [[x, 5.18, 0] for x in np.linspace(0, Wd - .25, 7)]), *hol)), .85); add("coat" + s, put(moulding(np.array(FA.CORN) * .55, [[x, 7.45, 0] for x in np.linspace(0, Wd - .35, 7)])), .85)
        for k, z in enumerate(np.arange(z0 + .3, z1 - .5, .30)): w = .26 if k % 2 else .40; add("coat" + s, put(rbox(w, .285, .08, .014, "stonecut").mv(w / 2, z + .15, .02), None), .85)
        for k in range(5): z = z0 + .8 + k * 1.05; add("coat" + s, put(beam((.05, z, -.27), (e[int(np.clip((z - z0) / (z1 - z0) * 23, 0, 23))] - .15 + r.uniform(-.2, .25), z, -.27), .10, .12, k + 90 * sg, broken=(0, 1), up=(0, 0, 1)), None), .7)
        add("coat" + s, tube([put(Geo([[0, z, .02]] * 3, [[0, 1, 2]], np.zeros((3, 2))), None).V[0] for z in (z0, 3.5, 5, 6.4, z1)], .11, 10, "iron"), .8)
        [add("coat" + s, lathe([[0, -.24], [.17, -.24], [.19, -.2], [.19, .2], [.17, .24], [0, .24]], 12, "iron").mv(b[0], b[1], z), .8) for z in (2.9, 4.9, 6.9)]


def shoulders():
    """roofs"""
    add("chest", FA.hip(-3.15, 3.15, -1.62, 1.30, 7.72, 1.75, 1.05, 8.72), .85); ring = [[-3.05, -1.5, 0], [-3.05, 1.2, 0], [3.05, 1.2, 0], [3.05, -1.5, 0]]; add("chest", fine(sweep(np.array(FA.CORN) * [.6, .55] * [-1, 1], [[x, y, 7.60] for x, y, _ in ring], "stonecut", closed=True).flip(), .8), .9)
    add("chest", quad([-3.05, -1.5, 7.52], [3.05, -1.5, 7.52], [3.05, 1.2, 7.52], [-3.05, 1.2, 7.52], "oak_dark", 6, 3).flip(), .5)
    for s, g in SG.items():
        x = g * (HX + .05); add("cla" + s, FA.hip(x - 1.42, x + 1.42, -1.50, 1.32, 7.95, .95, 1.0, 9.05), .85); q = [[x - 1.36, -1.42], [x - 1.36, 1.24], [x + 1.36, 1.24], [x + 1.36, -1.42]]; add("cla" + s, fine(sweep(np.array(FA.CORN) * [-.62, .60], [[a, b, 7.80] for a, b in q], "stonecut", closed=True).flip(), .8), .9); add("cla" + s, quad([x - 1.36, -1.42, 7.62], [x + 1.36, -1.42, 7.62], [x + 1.36, 1.24, 7.62], [x - 1.36, 1.24, 7.62], "oak_dark", 3, 3).flip(), .45); add("cla" + s, FA.finial(1.25).mv(x - .42, -.10, 9.0), .8); add("cla" + s, FA.finial(1.25).mv(x + .42, -.10, 9.0), .8)
        W = Wall([x, 1.12, 8.0], [-1, 0, 0], [0, 1, 0]); o = np.stack([.50 * np.cos(np.linspace(0, np.pi, 11)), .62 + .50 * np.sin(np.linspace(0, np.pi, 11))], 1); o = np.r_[[(.66, -.1), (.58, .2)], o, [(-.58, .2), (-.66, -.1)]]; add("cla" + s, W(FA.fill(o, [WN.opening("round", .56, .68) + [0, .26]], "stonecut")), .85); add("cla" + s, W(WN.run(np.array([(0, -.9), (0, .02), (.05, .08), (.11, .08), (.12, -.9)]), o, "stonecut")), .85); window(lambda g: W(g), "cla" + s, "round", 0, .26, .56, .68, 8, 1, None, .85)
        for a in (-1, 1): p = catmull([(x + a * 1.38, 1.26, 7.75), (x + a * 1.3, 1.1, 7.3), (x + a * .8, .7, 6.9), (x + a * .6, .55, 6.0), (x + a * .55, .5, 5.0)], 4); add(f"arm{s}", tube(p[4:], .06, 8, "iron"), .8)


def tower(bone, cx, cy, z0, z1, wx, wy, wins, seed, k=1.):
    """a square piece of the house round a limb; wins: (side 0 front, 1 outer, 2 back, 3 inner; kind, w, h, middle height)"""
    r = rnd(seed); sg = 1 if cx > 0 else -1; side = [Wall([cx + wx / 2, cy + wy / 2, 0], [-1, 0, 0], [0, 1, 0]), Wall([cx + wx / 2, cy - wy / 2, 0], [0, 1, 0], [1, 0, 0]), Wall([cx - wx / 2, cy - wy / 2, 0], [1, 0, 0], [0, -1, 0]), Wall([cx - wx / 2, cy + wy / 2, 0], [0, -1, 0], [-1, 0, 0])]; side = side if sg > 0 else [side[0], side[3], side[2], side[1]]; W_ = [wx, wy, wx, wy]
    tp = lambda g: Geo.__dict__["copy"](g) if False else _tap(g, cx, cy, z0, z1, k); t = np.linspace(0, 1, 9)
    for i, w in enumerate(side):
        my = [q[1:] for q in wins if q[0] == i]; up, lo = z1 + r.uniform(-.16, .16, 9), z0 + r.uniform(-.05, .05, 9); up[[0, -1]] = z1 - .02; lo[[0, -1]] = z0; out = np.r_[np.c_[t * W_[i], lo], np.c_[t[::-1] * W_[i], up[::-1]]]; hs = [WN.opening(kd, a, h) + [W_[i] / 2, z] for kd, a, h, z in my]; add(bone, tp(fine(w(FA.fill(out, hs, "limestone")), .5)), .88); add(bone, tp(w(rim(np.c_[t * W_[i], up], 0, -.12))), .5) if False else None
        for kd, a, h, z in my: window(lambda g: tp(w(g)), bone, kd, W_[i] / 2, z, a, h, seed + i, 1, None, .85)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        for j, z in enumerate(np.arange(z0 + .04, z1 - .26, .27)): p, q = (.36, .24) if j % 2 else (.24, .36); add(bone, tp(rbox(p, q, .255, .014, "stonecut").mv(cx + a * (wx / 2 - p / 2 + .03), cy + b * (wy / 2 - q / 2 + .03), z + .13)), .85) if r.random() > .06 else None
def _tap(g, cx, cy, z0, z1, k): g = g.copy(); t = np.clip((z1 - g.V[:, 2]) / (z1 - z0), -.3, 1.3); f = 1 + (k - 1) * t; g.V = np.stack([cx + (g.V[:, 0] - cx) * f, cy + (g.V[:, 1] - cy) * f, g.V[:, 2]], 1).astype(np.float32); return g


def arms():
    for s, sg in SG.items():
        x, y = sg * HX, -.1; r = rnd(80 + sg); a, f = "arm" + s, "fore" + s
        for i, (dx, dy, rr) in enumerate(((-.34, .26, .235), (.36, .20, .225), (.02, -.34, .25))):    # three columns bound with iron
            g = tooth(2.45, rr, 90 + i + sg, "stonecut", 12); add(a, tilt(g.mv(x + dx, y + dy, 7.55 - .12 * i), (x, y, 7.5), "y", r.normal(0, 1.4)), .9); g = tooth(1.35, rr * .96, 95 + i + sg, "stonecut", 12).rot("x", 180); add(a, tilt(g.mv(x + dx, y + dy, 4.42), (x, y, 4.4), "y", r.normal(0, 1.6)), .85)
        for z in (7.0, 6.1, 5.2): q = np.linspace(0, 2 * np.pi, 19); add(a, tube(np.stack([x + .66 * np.cos(q), y + .64 * np.sin(q), z + .05 * np.sin(q * 2 + z)], 1), .035, 6, "iron", caps=False), .8)
        for j in range(5): q = r.uniform(0, 6.28); d = A(np.cos(q), np.sin(q), 0); add(a, beam(A(x, y, r.uniform(4.6, 5.6)) + d * .48, A(x, y, r.uniform(6.2, 7.3)) + d * .58, .11, .13, j + 5 * sg, up=tuple(d)), .7)
        # elbow: a door hinge as thick as a man
        for z, bn, e in ((EL, a, 0), (EL, f, 1)):
            for i in range(5):
                if i % 2 == e: w = .27; c0 = -.68 + i * .272; add(bn, lathe([[0, 0], [.30, 0], [.34, .02], [.34, w - .03], [.30, w - .01], [0, w - .01]], 18, "iron").rot("y", 90).mv(x + c0, y, z), .85)
        for i, zz, bn in ((0, 1, a), (1, -1, f), (2, 1, a), (3, -1, f)):
            c = x - .54 + i * .272 * (1 if True else 1) + .0; add(bn, rbox(.22, .07, .95, .012, "iron").mv(c, y + .33, EL + zz * .52), .85); [add(bn, lathe([[0, .05], [.035, .04], [.045, 0], [.045, -.02]], 7, "brass").rot("x", -90).mv(c, y + .37, EL + zz * h), .85) for h in (.40, .62, .84)]
        tower(f, x, y, 1.62, 3.62, 1.12, .98, [(1, "arch", .46, .92, 2.10), (0, "rect", .44, .78, 2.25), (3, "arch", .44, .86, 2.15)], 100 + sg, .86); add(f, box(x - .62, x + .62, y - .56, y + .56, 3.56, 3.72), .9)
        for j in range(6): q = r.uniform(0, 6.28); add(f, beam((x + .34 * np.cos(q), y + .30 * np.sin(q), 3.6), (x + .40 * np.cos(q), y + .36 * np.sin(q), 3.98 + .2 * r.random()), .09, .10, j + 40, up=(0, 1, 0)), .7)
        for j, (dx, dy) in enumerate(((.62, .30), (-.60, .34), (.2, -.58))): add(f, tube(catmull([(x + dx, y + dy, 3.7), (x + dx * 1.02, y + dy, 2.6), (x + dx * .92, y + dy * .95, 1.6), (x + dx * .75, y + dy * .7, .75)], 4), .055, 8, "iron"), .8)
        # cuff: a balcony runs round his wrist
        z = 1.40; add(f, box(x - .86, x + .86, y - .74, y + .74, z, z + .13, b=.02), .9); add(f, box(x - .74, x + .74, y - .62, y + .62, z - .16, z, b=.02), .85); c4 = [(-.78, -.66), (.78, -.66), (.78, .66), (-.78, .66)]
        for (ax, ay), (bx, by) in zip(c4, c4[1:] + c4[:1]):
            n = 6 if abs(bx - ax) > 1 else 5
            for i in range(n): t = (i + .5) / n; add(f, lathe([[.05, 0], [.05, .05], [.028, .08], [.055, .22], [.024, .40], [.05, .46]], 7, "stonecut").mv(x + ax + (bx - ax) * t, y + ay + (by - ay) * t, z + .13), .9) if r.random() > .14 else None
            L = np.hypot(bx - ax, by - ay); g = rbox(L + .16, .15, .10, .02, "stonecut", "x").rot("z", np.degrees(np.arctan2(by - ay, bx - ax))).mv(x + (ax + bx) / 2, y + (ay + by) / 2, z + .64); add(f, g, .95) if not (sg > 0 and ax < 0 and ay > 0) else None; add(f, rbox(.17, .17, .60, .016, "stonecut").mv(x + ax, y + ay, z + .42), .95)


def slat(w, L, th, pan, mat="oak_dark"):
    """leaf of a door hanging down from z = 0, panels on both faces (+y = palm)"""
    f = P.leaf_panels(w, L, th, pan, mat); f.V[:, 0] -= w / 2; b = f.copy(); b.V[:, 0] *= -1; b.V[:, 2] *= -1; e = rbox(w, L, th - .004, .006, mat, "y").mv(0, L / 2, 0); e.keep(np.abs(e.V[e.F][:, :, 2].mean(1)) < th / 2 - .010); g = merge([f, b, e]); g.V = np.stack([g.V[:, 0], g.V[:, 2], -g.V[:, 1]], 1); return g
def knuckle(w, r, mat="brass"): u = w / 5 - .006; return merge([lathe([[0, 0], [r, .004], [r, u - .004], [0, u]], 9, mat if i % 2 else "iron").rot("y", 90).mv(-w / 2 + i * w / 5, 0, 0) for i in range(5)] + [lathe([[0, .05], [r * .7, 0]], 7, mat).rot("y", 90).mv(w / 2, 0, 0), lathe([[0, .05], [r * .7, 0]], 7, mat).rot("y", -90).mv(-w / 2, 0, 0)])
def claw(sg, seed):
    """a key for a nail"""
    r = rnd(seed); return merge([lathe([[0, .02], [.062, .02], [.075, 0], [.075, -.03], [.045, -.05], [.045, -.09], [.062, -.11], [.045, -.13], [.040, -.34], [.028, -.50], [0, -.62]], 10, "iron"), rbox(.15, .036, .055, .006, "iron").mv(sg * .10, 0, -.24), rbox(.19, .036, .05, .006, "iron").mv(sg * .12, 0, -.335), rbox(.11, .036, .05, .006, "iron").mv(sg * .08, 0, -.41)])


def hands():
    for s, sg in SG.items():
        h = POS[BI["hand" + s]]; r = rnd(120 + sg); bn = "hand" + s; at = lambda g, x, y, z: g.mv(h[0] + x, h[1] + y, h[2] + z)
        add(bn, at(lathe([[0, .62], [.40, .62], [.46, .54], [.46, .30], [.40, .18], [.42, .06], [.34, 0], [0, 0]], 18, "stonecut").sc(1.15, .85, 1), 0, 0, .10), .9)
        pan = [(.09, .10, .62, .52), (.09, .64, .62, 1.38)]
        for e in (-1, 1): add(bn, at(slat(.71, 1.48, .13, pan), e * .37, 0, -.10), .95); add(bn, at(rbox(.13, .24, 1.62, .014, "oak_dark", "z"), e * .80, 0, -.86), .8)
        add(bn, at(rbox(1.75, .26, .15, .014, "oak_dark", "x"), 0, 0, -.06), .8); add(bn, at(rbox(1.75, .25, .14, .014, "oak_dark", "x"), 0, 0, -1.60), .8); add(bn, at(rbox(.05, .15, 1.44, .006, "oak_dark", "z"), 0, 0, -.84), .8)
        for e in (-1, 1):
            for z in (-.28, -.86, -1.42): add(bn, at(rbox(.34, .02, .10, .006, "iron"), e * .62, .08, z), .85); add(bn, at(rbox(.34, .02, .10, .006, "iron"), e * .62, -.08, z), .85); add(bn, at(lathe([[0, -.11], [.045, -.11], [.045, .11], [0, .11]], 9, "brass"), e * .755, .125, z), .9)
        # lock in the palm: a keyhole with light behind it; on the back a knocker
        add(bn, at(lathe([[0, .0], [.30, 0], [.33, .02], [.31, .05], [.27, .045], [.25, .06], [.10, .065]], 26, "brass").rot("x", -90), 0, .066, -.80), .95); q = np.linspace(0, 2 * np.pi, 15); k = np.r_[np.stack([.085 * np.cos(q[2:-2] - np.pi / 2), .05 + .085 * np.sin(q[2:-2] - np.pi / 2)], 1), [[-.075, -.17], [.075, -.17]]]; g = Geo(np.c_[-k[:, 0], np.full(len(k), .134), k[:, 1]], [[0, i, i + 1] for i in range(1, len(k) - 1)], k, "maalik"); t = g.V[g.F]; g = g if np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 1].sum() > 0 else g.flip(); g = at(g, 0, 0, -.80); lit(g, None, lamp("palm" + s, g.V.mean(0)), bn)
        a = np.linspace(-.6, 6.28 - 2.55, 22); add(bn, at(tube(np.stack([.24 * np.cos(a - 1.2), np.full(22, -.13), .24 * np.sin(a - 1.2)], 1), .034, 8, "brass"), 0, 0, -.78), .85)
        for i, x in enumerate((-.52, -.17, .17, .52)): add(bn, at(tube(catmull([(x * .55, -.16, .16), (x * .9, -.20, -.5), (x * 1.06, -.17, -1.2), (x * 1.08, -.10, -1.62)], 4), .035, 7, "iron"), 0, 0, 0), .8)     # tendons
        for k in range(5):
            q, d, L = FING[s, k]; X = unit(np.cross(A(0, 1, 0), -d)); Y = np.cross(-d, X); nm = ["f", "g", "t"]
            for j in range(3 if k < 4 else 2):
                w = (FW[j] if k < 4 else (.36, .31)[j]); o = q + d * L[:j].sum(); l = L[j]; b_ = f"{nm[j]}{s}{k}"; pan = [(.055, .10, w - .055, l - .10)]; T = lambda g: turned(g, X, Y, -d, o); add(b_, T(slat(w, l - .055, .125 - .012 * j, pan).mv(0, 0, -.045)), .95); add(b_, T(knuckle(w + .02, .072 - .008 * j)), .95)
                for e in (-1, 1): add(b_, T(rbox(.07, .016, .20, .005, "iron").mv(e * w * .30, .062 - .006 * j, -.16)), .85); add(b_, T(rbox(.07, .016, .20, .005, "iron").mv(e * w * .30, -.062 + .006 * j, -.16)), .85)
                if j == (2 if k < 4 else 1): add(b_, T(claw(1 if (k + (sg > 0)) % 2 else -1, k).mv(0, 0, -l + .02)), .9)


def belly():
    """broken walls he grows out of, beams, pipes"""
    r = rnd(140)
    for i, a in enumerate(np.radians([-100, -62, -25, 14, 52, 90, 128, 165, 200])):
        d = A(np.sin(a), np.cos(a), 0); R = 3.05; W = 2.0; t = np.linspace(-1, 1, 9); top = 2.35 + r.normal(0, .32, 9) - .5 * (abs(np.degrees(a)) < 30); out = np.r_[[[-W / 2, -.6], [W / 2, -.6]], np.c_[t[::-1] * W / 2, top]]; w = Wall(d * A(1.15, .55, 0) * R + A(0, -.3, 0), unit(np.cross(d, A(0, 0, 1))) * -1, d); g = w(fine(FA.fill(out, [jag(r.uniform(-.4, .4), .9, .3, .35, i + 200)], "limestone"), .6)); t_ = g.V[g.F]; n = np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0]); g = g if (n @ d).sum() > 0 else g.flip(); g = tilt(g, d * R * A(1.15, .55, 0), "z", r.normal(0, 6)); add("belly", g, .75); b = g.copy().flip(); b.V = b.V - (d * .22).astype(np.float32); b.M[:] = "brick"; add("belly", b, .6)
    for i in range(14): a = r.uniform(-2.6, 2.6); d = A(np.sin(a) * 1.15, np.cos(a) * .55, 0); p = d * r.uniform(1.2, 2.6) + A(0, -.3, r.uniform(1.2, 2.0)); add("belly", beam(p, p + d * r.uniform(.5, 1.3) + A(0, 0, r.uniform(.4, 1.2)), .14, .18, i + 300), .65)
    for i in range(7): x = -2.2 + i * .74; add(along(["belly", "chest"], [1.6, 3.2], lambda V: V[:, 2]), tube(catmull([(x, -.6, .4), (x * .8 + .2 * np.sin(i * 2), .2, 1.3), (x * .7, -.2, 2.0), (x * .85, -.45, 2.9)], 4), .05 + .03 * r.random(), 8, "iron"), .7)
    add(along(["belly", "chest"], [1.4, 3.4], lambda V: V[:, 2]), C.loft([(0, -.35, 0), (0, -.35, 1.2), (0, -.35, 2.1), (0, -.35, 2.65)], [1.6, 1.25, 1.35, 2.4], [1.0, .75, .75, 1.0], 18, "brick"), .35)


def rags():
    """torn curtains where a sleeve and a coat tail would be"""
    r = rnd(160); W = [("cla" + s, A(sg * (HX + dx), dy, 7.55), w, L, i) for s, sg in SG.items() for i, (dx, dy, w, L) in enumerate(((-1.0, 1.05, .95, 2.6), (.75, 1.10, .8, 1.9), (1.25, -.1, 1.0, 2.9), (.1, -1.25, 1.2, 3.2)))] + [("chest", A(x, y, 7.40), w, L, 9 + i) for i, (x, y, w, L) in enumerate(((-2.35, 1.02, .8, 1.3), (2.45, 1.02, .75, 1.55), (-.55, .95, .34, .8), (.62, .95, .30, 1.05)))]
    for bone, o, w, L, i in W:
        nu, nv = 13, 10; u, v = np.meshgrid(np.linspace(-.5, .5, nu), np.linspace(0, 1, nv), indexing="ij"); end = 1 + r.uniform(-.34, .12, nu); end[r.integers(2, nu - 2)] -= .35; v = v * end[:, None]; f = 6.28 * 2.6; out = unit(A(o[0] - (0 if bone == "chest" else POS[BI["arm" + bone[-1]]][0]), o[1] + .1, 0)) if bone != "chest" else A(0, 1, 0); tn = np.cross(A(0, 0, 1), out); k = .085 * (.6 + .6 * v); p = o + u[..., None] * w * (1 + .10 * v[..., None]) * tn + (k * np.sin(u * f + i + v * 1.4))[..., None] * out - (v * L)[..., None] * A(0, 0, 1); g = Geo(p, grid_faces(nu, nv), np.stack([u * w * 1.5, v * L], -1) / .7, "velvet_r", 70); add(bone, g, .7, lambda V: np.clip((o[2] - V[:, 2]) / L, 0, 1) ** 1.5)


def keys():
    """chains: keys under his chin like a beard, hooks and lamps on the arms"""
    r = rnd(170)
    for i, (b, p, l) in enumerate(HANG):
        a, m, e = A(*p), A(*p) - A(0, 0, l / 2), A(*p) - A(0, 0, l); add(f"ch{i}", C.chain([a, m], .115, .016), .8); add(f"cd{i}", C.chain([m, e], .115, .016), .8)
        if b == "jaw" or i % 3 == 0: k = 1.15 + .5 * r.random(); q = np.linspace(0, 2 * np.pi, 15); g = merge([tube(np.stack([.085 * np.cos(q), 0 * q, -.10 + .10 * np.sin(q)], 1), .017, 6, "iron", caps=False), lathe([[.022, -.19], [.034, -.21], [.022, -.24], [.019, -.52], [0, -.55]], 8, "iron"), rbox(.10, .022, .040, .004, "iron").mv(.06, 0, -.40), rbox(.13, .022, .040, .004, "iron").mv(.075, 0, -.48)]).sc(k); add(f"cd{i}", g.rot("z", 30 * i).mv(*e), .8)
        elif i % 3 == 1: a_, _, c_ = FA.lantern(); a_.keep(a_.V[a_.F][:, :, 1].mean(1) < .1); q = lambda g: g.sc(1.5).mv(e[0], e[1], e[2] - .60); add(f"cd{i}", q(a_), .8); w = q(c_); lit(w, None, lamp("lamp", w.V.mean(0)), f"cd{i}")
        else: add(f"cd{i}", tube(catmull([e, e - A(0, 0, .12), e - A(.10, 0, .24), e - A(.02, 0, .36), e - A(-.10, 0, .26)], 5), .026, 7, "iron"), .8)


# ---- picture of the rooms, of the lit windows and of the lamps
def picture():
    from PIL import Image, ImageDraw
    from scipy import ndimage as nd
    a = np.zeros((1280, 2048, 3), np.float32); r = rnd(7); tone = lambda c, k: 1 - np.exp(-np.clip(c, 0, None) * k)
    for i, n in enumerate(ROOMN):
        p = np.fromfile(f"{ROOMS}/{n}.f32", np.float32).reshape(512, 768, 4)[..., :3]; p = np.clip(p, 0, np.percentile(p, 99.7)); k = dict(library=.62, hall=.62, kitchen=.8, lounge=.7, bedroom=.8, dining=.75)[n] / np.percentile(p.mean(-1), 88); p = tone(p, k); p = p * (np.array([1.10, .92, .70]) if n != "bedroom" else np.array([.95, .95, .90])); m = nd.gaussian_filter(np.pad(np.ones((500, 756)), ((6, 6), (6, 6))), 9); p = p * (.35 + .65 * m[..., None]); q = np.stack([np.asarray(Image.fromarray(p[..., c]).resize((682, 456), Image.LANCZOS)) for c in range(3)], -1); a[(i // 3) * 456:(i // 3) * 456 + 456, (i % 3) * 683:(i % 3) * 683 + 682] = np.clip(q, 0, 1)
    def shape(name, turn=0.):
        """a dark figure from one of the people, 1 = body; feet at 0"""
        sys.path.insert(0, "/tmp/claude-0/s/544605272764/scratchpad/work/lead"); import glbv
        f = f"{os.environ.get('PEOPLE', '/tmp/claude-0/s/544605272764/scratchpad/work/lead/ppl')}/{name}.glb"
        if not os.path.exists(f): return None
        o = glbv.load(f)[0]; return [(v["POSITION"][:, [0, 1]].astype(float), np.asarray(v["idx"]).reshape(-1, 3)) for v in o.values()]
    who = {1: [("papa", .52, .93)], 2: [("maa", .46, .98)], 3: [("boy6", .30, .82), ("girl10", .68, .80)], 5: [("nurse", .50, .95)], 6: [("dadit", .60, .80)]}; w, h = 256, 368
    for j in range(8):
        yy, xx = np.mgrid[0:h, 0:w]; u, v = xx / w, yy / h; lx, ly = (.30 + .4 * r.random(), .20 + .2 * r.random()); L = .20 + .85 * np.exp(-((u - lx) ** 2 * (w / h) ** 2 + (v - ly) ** 2) / .075); L = L * (.92 + .08 * np.sin(u * 60)); c = L[..., None] * np.array([1., .60, .26])
        if j == 7: rr = np.hypot((u / .8 - .5) * 1.3, v - .55); c = (np.exp(-(rr / .36) ** 2) * 1.3)[..., None] * np.array([1., .34, .08]) + .03 * np.array([1, .2, .05]); c[:, int(w * .82):] = 1.0; a[912:, j * 256:(j + 1) * 256] = np.clip(c, 0, 1); continue
        for name, x, tall in who.get(j, ()):
            q = shape(name)
            if q is None: continue
            im = Image.new("L", (w * 2, h * 2)); d = ImageDraw.Draw(im); H_ = max(p[:, 1].max() for p, _ in q); k = tall * h * 2 / max(H_, 1.25)
            for p, f in q:
                s = np.stack([x * w * 2 + p[:, 0] * k, h * 2 * 1.02 - p[:, 1] * k], 1)
                for t in s[f]: d.polygon([tuple(z) for z in t], fill=255)
            m = nd.gaussian_filter(np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255, 1.6); c = c * (1 - .955 * np.clip(m * 1.1, 0, 1))[..., None]
        op = {0: .20, 4: .52}.get(j, .13 + .08 * r.random())                                                                # curtains: folds with light through them
        for sd in (0, 1): e = (u if sd == 0 else 1 - u); ed = op * (1 + .35 * v ** 2 - .15 * np.sin(v * 3.1)); m = np.clip((ed - e) / .012, 0, 1); fo = .5 + .5 * np.sin(e / (ed + 1e-3) * 26 + 1.2 * np.sin(v * 3)); cu = (.16 + .34 * fo ** 1.5)[..., None] * np.array([.95, .36, .16]) * (.45 + .75 * L[..., None]); c = c * (1 - m[..., None]) + cu * m[..., None]
        g = nd.gaussian_filter(r.normal(0, 1, (h, w)), 14); g /= g.std(); c = c * (1 - .22 * np.clip(g, 0, 1.5))[..., None] * np.clip(1 - .55 * np.clip(v - .82, 0, 1) / .18, 0, 1)[..., None]; a[912:, j * 256:(j + 1) * 256] = np.clip(c, 0, 1)
    s = np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-6, 1) ** (1 / 2.4) - .055); Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{TEX}/maalik_a.png"); n = np.zeros((256, 256, 3), np.uint8); n[:] = (128, 128, 255); Image.fromarray(n).save(f"{TEX}/maalik_n.png"); n[:] = (255, 150, 0); Image.fromarray(n).save(f"{TEX}/maalik_r.png")


def ao(Pt, F, spp, dist=2.6):
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = spp; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", 4)); w = sc.world = bpy.data.worlds.new("w"); w.light_settings.distance = dist
    me = bpy.data.meshes.new("c"); me.from_pydata(Pt.tolist(), [], F.tolist()); me.update(); ob = bpy.data.objects.new("c", me); sc.collection.objects.link(ob); me.color_attributes.new("ao", "FLOAT_COLOR", "POINT"); me.color_attributes.active_color = me.color_attributes["ao"]; m = bpy.data.materials.new("m"); m.use_nodes = True; me.materials.append(m); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.bake(type="AO", target="VERTEX_COLORS"); a = np.empty(len(Pt) * 4, np.float32); me.color_attributes["ao"].data.foreach_get("color", a); return a.reshape(-1, 4)[:, 0]


def weld(g, c, b):
    if callable(b): J_, K_ = b(g.V.astype(float))
    else: J_, K_ = np.tile([BI[b], 0, 0, 0], (len(g.V), 1)), np.tile([1., 0, 0, 0], (len(g.V), 1))
    t = g.V[g.F] * 1e4; k = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); g.keep(mm(k, axis=1) > 1e-3); N = corner_normals(g.V, g.F, g.crease).reshape(-1, 3); f = g.F.ravel(); X = [np.round(g.V[f] * 4e3), np.round(N * 200), np.round(g.UV[f] * 8192), np.round(c[f] * 255)]; k = np.concatenate(X, 1).astype(np.int64); k = np.ascontiguousarray(k).view(np.dtype((np.void, k.dtype.itemsize * k.shape[1]))).ravel(); _, i, inv = np.unique(k, return_index=True, return_inverse=True); w = np.round(K_[f][i] * 255).astype(int); w[:, 0] += 255 - w.sum(1); return dict(P=g.V[f][i].astype(float), N=N[i], UV=g.UV[f][i], C=c[f][i], F=inv.reshape(-1, 3), J=J_[f][i].astype(np.uint8), K=np.clip(w, 0, 255).astype(np.uint8))


FNS = [head, mouth, neck, ribs, spine, heart, coat, shoulders, arms, hands, belly, rags, keys]; LH = 0
if __name__ == "__main__":
    out = sys.argv[1]; t0 = time.time(); only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), None); LH = lamp("heart", POS[BI["heart"]] - A(0, 0, 2.0))
    if "--tex" in sys.argv: picture(); print("picture", f"{time.time() - t0:.0f}s", flush=True)
    for f in FNS:
        if only and f.__name__ not in only: continue
        k = len(PART); f(); print(f"{f.__name__:10s}", sum(len(p[0].F) for p in PART[k:]), f"{time.time() - t0:.1f}s", flush=True)
    W = []
    for g, b, c in PART:
        for m in dict.fromkeys(g.M.tolist()): q = g.copy(); q.crease = np.broadcast_to(q.crease, (len(q.F),)); q.keep(g.M == m); W.append((m, weld(q, c, b)))
    n = np.cumsum([0] + [len(w["P"]) for _, w in W]); Pt = np.concatenate([w["P"] for _, w in W]); F = np.concatenate([w["F"] + k for (_, w), k in zip(W, n)]); print("built", len(F), "tris", len(Pt), "verts", f"{time.time() - t0:.1f}s", flush=True); O = np.clip(ao(Pt + np.concatenate([w["N"] for _, w in W]) * 2e-3, F, 6 if QUICK else 32), 0, 1) ** .9; prims = {}
    for (m, w), k in zip(W, n): col = np.c_[np.clip(w["C"], 0, 1), O[k:k + len(w["P"])]]; prims.setdefault(m, []).append((dict(POSITION=C.Y(w["P"]), NORMAL=C.Y(w["N"]), TEXCOORD_0=np.stack([w["UV"][:, 0], 1 - w["UV"][:, 1]], -1).astype(np.float32), JOINTS_0=w["J"], WEIGHTS_0=w["K"], COLOR_0=(col * 255 + .5).astype(np.uint8)), w["F"]))
    pr = []
    for m, l in prims.items(): nn = np.cumsum([0] + [len(a["POSITION"]) for a, _ in l]); pr.append(dict(node="body_mesh", mat=m, attr={k: np.concatenate([a[k] for a, _ in l]) for k in l[0][0]}, idx=np.concatenate([f + q for (_, f), q in zip(l, nn)])))
    par = [(-1 if b[1] is None else BI[b[1]]) for b in B]; PY = C.Y(POS); loc = np.array([PY[i] - (PY[p] if p >= 0 else 0) for i, p in enumerate(par)]); ibm = np.tile(np.eye(4).ravel(), (len(PY), 1)); ibm[:, 12:15] = -PY; os.makedirs(out, exist_ok=True); eyes = []
    for s in (-1, 1): g = HEAD(Geo([[s * EYE[0], EYE[1] + EYE[3] * .50, d] for d in (-.40, 0, .1)], [[0, 1, 2]], np.zeros((3, 2))), None).V; d = unit(g[1] - g[0]); eyes.append(dict(p=[round(float(q), 4) for q in g[0]], yaw=round(float(np.degrees(np.arctan2(d[0], d[1]))), 2)))
    mt = dict(name="maalik", joints={k: [round(float(x), 4) for x in p] for k, p in zip(NAMES, POS)}, parents=par, chains=[[b, l] for b, _, l in HANG], lights=LIGHTS, eyes=eyes, eye=dict(w=EYE[2], h=EYE[3]), coat=66, chimneys=[[round(float(q), 3) for q in HD + A(x, y, z)] for x, y, z in ((-1.85, YF - 1.55, 6.75), (1.7, YF - 2.2, 7.3), (.75, YF - 2.9, 6.6))], tips={s: round(float(FL[2] * 1.06 + .55), 3) for s in "LR"})
    RM.write_glb(f"{out}/maalik.glb", pr, mt, skins=dict(names=NAMES, parents=par, local=loc, ibm=ibm)); print({k["mat"]: len(k["idx"]) for k in pr}, "total", sum(len(k["idx"]) for k in pr), "bones", len(B), "lights", len(LIGHTS), f"{time.time() - t0:.0f}s")
