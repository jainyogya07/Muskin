"""Everything that stands in the playground (PG). Metres, z up, foot on z = 0, front towards -y unless said otherwise. Old paint on iron, wood and concrete (fair_tex.py).
slide · dome · rocket · seesaw · rider · chakkar · bench · monkey · swingset · tyre_swing · sandpit · pipes · haathi · striker · booth · bulbs · speaker · lamp · board · arrows · swan · lotus · foundation · small things
Functions that return a dict give one Geo per moving part; their hinges are in O[...]"""
import json, os
import numpy as np
from kit import *
import kit, room as RM, story as ST, smalls as SM, nature as N
from story import smin, ball, cone, pipe, surf
HERE = os.path.dirname(os.path.abspath(__file__)); FR = json.load(open(HERE + "/fair.json")); CH = json.load(open(HERE + "/chalk.json")); WA = json.load(open(HERE + "/wallart.json")); A = lambda *q: np.array(q, float); RN = np.random.default_rng; _r = RN(5); O = {}
unit = lambda q: np.asarray(q, float) / (np.linalg.norm(q) + 1e-12)


# ---- small helpers ------------------------------------------------------------------------------------------------------------------------------------------
def off(g): return g.uvs(1., _r.random(2) * 5)
def tb(p, r, m, s=9, caps=True): return off(tube(p, r, s, m, caps=caps))
def bx(x, y, z, m, b=.004, g="z"): return off(rbox(x, y, z, b, m, g))
def aim(g, o, d, up=(0, 0, 1)):
    """local +z looks along d, origin goes to o"""
    z = unit(d); x = np.cross(up, z); x = np.cross([1, 0, 0], z) if np.linalg.norm(x) < 1e-3 else x; x = unit(x); y = np.cross(z, x); M_ = np.stack([x, y, z]).astype(np.float32); g = g.copy(); g.V = g.V @ M_ + np.asarray(o, np.float32)
    if g.N is not None: g.N = g.N @ M_
    return g
def bar(a, b, w, d, m, e=.003):
    """flat bar or beam from a to b, w wide, d deep"""
    a, b = A(*a), A(*b); L = np.linalg.norm(b - a); return aim(bx(w, d, L, m, e), (a + b) / 2, b - a)
def bolt(o, d, r=.011, h=.009, m="iron"): return aim(merge([lathe([[0, 0], [r * 1.75, 0], [r * 1.75, .0025], [0, .003]], 10, m), Geo(*_hex(r, h), m, 30)]), o, d)
def _hex(r, h): a = np.arange(6) * np.pi / 3; V = np.r_[np.c_[r * np.cos(a), r * np.sin(a), 0 * a], np.c_[r * np.cos(a), r * np.sin(a), 0 * a + h]]; F = [[i, (i + 1) % 6, 6 + (i + 1) % 6] for i in range(6)] + [[i, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [[6, 7 + i, 8 + i] for i in range(4)]; return V, F, V[:, :2] / .5
def pic(n, w, h=None, nu=2, nv=2, mat="fair", S=FR):
    """picture from the sheet of boards, centred on the wall frame, looks along +z"""
    u0, v0, u1, v1 = S[n]; h = h or w * (v1 - v0) / (u1 - u0); g = quad([-w / 2, -h / 2, 0], [w / 2, -h / 2, 0], [w / 2, h / 2, 0], [-w / 2, h / 2, 0], mat, nu, nv); g.UV = np.stack([u0 + (u1 - u0) * (g.V[:, 0] / w + .5), v0 + (v1 - v0) * (g.V[:, 1] / h + .5)], -1); return g
def pic_h(n, w, S=FR): u0, v0, u1, v1 = S[n]; return w * (v1 - v0) / (u1 - u0)
def chalk(n, w, h=None, nu=2, nv=2): return pic(n, w, h, nu, nv, "chalk", CH)
def wart(n, w, h=None, nu=2, nv=2): return pic(n, w, h, nu, nv, "wallart", WA)
def up(g): return g.rot("x", 90)                                                # wall frame -> stands and looks towards -y
def plank(a, b, w, t, m, sag=0., e=.004, n=1, nrm=(0, 0, 1)):
    """a board from a to b, its broad side looks along nrm"""
    a, b = A(*a), A(*b); L = np.linalg.norm(b - a); g = bx(w, t, L, m, e); g = fine(g, L / n) if n > 1 else g; x = np.cross(nrm, unit(b - a)); y = np.cross(unit(b - a), x); g.V = (g.V @ np.stack([unit(x), unit(y), unit(b - a)]).astype(np.float32)) + ((a + b) / 2).astype(np.float32); return g
def lump(r=.17, h=.10, seed=0, m="cslab"):
    """clod of old concrete round a foot"""
    a = np.linspace(0, 2 * np.pi, 15); q = [(1.25, -.06), (1.12, .3), (.92, .75), (.6, .98), (.0, 1.05)]; V = np.array([[[k * r * np.cos(t), k * r * np.sin(t), z * h] for t in a] for k, z in q]); seed = abs(int(seed)); d = 1 + .16 * N.fbm2(V[..., 0] * 9 + seed * 3, V[..., 1] * 9 + V[..., 2] * 7, seed, 1, 2); d[:, -1] = d[:, 0]; V *= d[..., None]; g = Geo(V, grid_faces(len(q), 15), V[..., :2] / TILE[m] + seed * .3, m, 70); return g.flip()
def chain(a, b, sag=0., pitch=.042, r=.0046, m="iron", sec=3):
    """real links"""
    a, b = A(*a), A(*b); L = np.linalg.norm(b - a) * (1 + 2.6 * (sag / max(.01, np.linalg.norm(b - a))) ** 2); n = max(2, int(round(L / pitch))); t = (np.arange(n) + .5) / n; f = lambda q: a + (b - a) * q[:, None] - A(0, 0, 1) * (4 * sag * q * (1 - q))[:, None]; p, d = f(t), f(t + .01) - f(t - .01); W = pitch * .36; H = pitch * .78; s = np.linspace(0, 2 * np.pi, 7) + np.pi / 6; lk = tube(np.stack([W * np.cos(s) * 1.05, 0 * s, H * np.sin(s)], 1), r, sec, m, closed=True, caps=False); o = []
    for i in range(n): o.append(aim(lk.copy().rot("z", 90 * (i % 2)), p[i], d[i], (0, 1, .01) if abs(unit(d[i])[2]) > .9 else (0, 0, 1)))
    return merge(o)
def tyre(R=.32, w=.18, m="tyre", seg=32, tread=True, rim=.19):
    """old tyre lying on its axis z, centred"""
    pr = np.array([(rim, .36), (rim + .012, .47), (R * .74, .53), (R * .90, .50), (R * .975, .42), (R, .28), (R, .0), (R, -.28), (R * .975, -.42), (R * .90, -.50), (R * .74, -.53), (rim + .012, -.47), (rim, -.36), (rim + .035, -.30), (R * .93, -.22), (R * .95, 0), (R * .93, .22), (rim + .035, .30), (rim, .36)]); a = np.linspace(0, 2 * np.pi, seg + 1); k = np.arange(seg + 1) % 2; V = np.array([[[(q + (.007 * k[i] if tread and 4 <= j <= 8 else 0)) * np.cos(t), (q + (.007 * k[i] if tread and 4 <= j <= 8 else 0)) * np.sin(t), z * w] for j, (q, z) in enumerate(pr)] for i, t in enumerate(a)]); V[-1] = V[0]
    U = np.stack([np.repeat(np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr * [1, w], axis=0), axis=1))][None], seg + 1, 0), np.repeat((a * R)[:, None], len(pr), 1)], -1); g = Geo(V, grid_faces(seg + 1, len(pr)), U, m, 50); return off(g)
def stick(f, o, ex, ey, w, h, name, n=(9, 9), lift=.004, sheet=CH, mat="chalk", far=1.7):
    """picture laid onto the skin of a distance field: a net in the plane (ex, ey) at o falls along -(ex x ey) until it lies on f"""
    ex, ey = unit(ex), unit(ey); d = -np.cross(ex, ey); u, v = np.meshgrid(np.linspace(-.5, .5, n[0]), np.linspace(-.5, .5, n[1]), indexing="ij"); P = np.asarray(o, float) + (u * w)[..., None] * ex + (v * h)[..., None] * ey; p = P.copy(); s = np.zeros(u.shape)
    for _ in range(60): q = f(p); s = np.minimum(s + np.maximum(q, 0) * .8, far); p = P + d * s[..., None]
    e = 1e-3; g_ = np.stack([f(p + e * A(*(np.arange(3) == i))) - f(p - e * A(*(np.arange(3) == i))) for i in range(3)], -1); g_ /= np.linalg.norm(g_, axis=-1, keepdims=True) + 1e-9; p = p + g_ * lift; u0, v0, u1, v1 = sheet[name]; g = Geo(p, grid_faces(*n), np.stack([u0 + (u1 - u0) * (u + .5), v0 + (v1 - v0) * (v + .5)], -1), mat, 80); g.N = g_.reshape(-1, 3).astype(np.float32); hit = np.abs(f(p) - lift).reshape(-1) < .02; return g.keep(hit[g.F].all(1))


def cut(g, h, m):
    """gives the part of the skin where h(points) < 0 another material; triangles on the border are cut, so the line is clean"""
    V, F, U = g.V.astype(float), g.F, g.UV.astype(float); H = h(V); s = H[F] < 0; n = s.sum(1); cr = np.broadcast_to(g.crease, (len(F),)); keep = (n == 0) | (n == 3); mx = np.where(~keep)[0]; M_ = g.M.copy(); M_[n == 3] = m
    if not len(mx): g.M = M_; return g
    f = F[mx]; k = np.where((n[mx] == 1)[:, None], s[mx], ~s[mx]).argmax(1); i = np.arange(len(mx)); a, b, c = f[i, k], f[i, (k + 1) % 3], f[i, (k + 2) % 3]; lone = n[mx] == 1
    def mid(p, q): t = (H[p] / (H[p] - H[q] + 1e-15))[:, None]; return np.round(V[p] + (V[q] - V[p]) * t, 5), U[p] + (U[q] - U[p]) * t
    (P, Pu), (Q, Qu) = mid(a, b), mid(a, c); o = len(V); L = len(mx); ip, iq = o + i, o + L + i; F2 = np.r_[F[keep], np.stack([a, ip, iq], 1), np.stack([ip, b, c], 1), np.stack([ip, c, iq], 1)]; o_ = g.M[mx]; ml = np.where(lone, m, o_); mo = np.where(lone, o_, m); g2 = Geo(np.r_[V, P, Q], F2, np.r_[U, Pu, Qu], m, 60); g2.M = np.r_[M_[keep], ml, mo, mo].astype(object); g2.crease = np.r_[cr[keep], cr[mx], cr[mx], cr[mx]]; return g2


# ---- climbing and sliding -----------------------------------------------------------------------------------------------------------------------------------
def slide(legs=True):
    """tall wavy slide of sheet steel: foot at y = -4.6, ladder at y = +1.9, platform 2.30 m high"""
    P = catmull([[0, .12, 2.335], [0, -.20, 2.315], [0, -.60, 2.10], [0, -1.10, 1.70], [0, -1.60, 1.44], [0, -2.10, 1.27], [0, -2.60, .97], [0, -3.10, .64], [0, -3.60, .45], [0, -4.10, .385], [0, -4.50, .37]], 4); P = np.r_[P, [[0, -4.60, .345], [0, -4.655, .29], [0, -4.66, .22]]]; g = []
    pr = np.array([(-.272, .152), (-.262, .150), (-.257, .060), (-.240, .020), (-.205, .002), (-.10, -.001), (0, -.002), (.10, -.001), (.205, .002), (.240, .020), (.257, .060), (.262, .150), (.272, .152)]); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); nn = np.stack([0 * T[:, 0], T[:, 2], -T[:, 1]], 1); k = np.r_[np.ones(len(P) - 3), [.7, .3, .05]]; V = np.array([[P[i] + A(x, 0, 0) + nn[i] * z * (k[i] if z > .01 else 1) for x, z in pr] for i in range(len(P))]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; UV = np.stack([np.repeat((u / u[-1])[None], len(P), 0), np.repeat((L / 2.)[:, None], len(pr), 1)], -1)
    c = Geo(V, grid_faces(len(P), len(pr)), UV, "chute", 50); q = c.V[c.F]; c = c if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else c.flip(); b = c.copy().flip().mat("pl_b"); b.UV = b.UV * [.86, 2.]; b.V = b.V - np.repeat(nn * .006, len(pr), 0).astype(np.float32); g += [c, b]
    for s in (-1, 1): g.append(tb(np.array([P[i] + A(s * .270, 0, 0) + nn[i] * .150 * k[i] for i in range(len(P) - 2)]), .0135, "pl_r", 8)); g.append(tb([[s * .262, .12, 2.47], [s * .285, .10, 2.52]], .013, "pl_r", 7))
    top = lambda y: np.interp(-y, -P[:-3, 1], P[:-3, 2])
    for y, sp in ((-1.25, .26), (-2.75, .16)):
        z = top(y); g.append(bar([-.30, y, z - .022], [.30, y, z - .022], .05, .012, "pl_b"))
        for s in (-1, 1): f = [s * (.27 + sp), y + .05, -.10]; g += [tb([[s * .285, y, z - .03], f], .021, "pl_b", 9), lump(.12, .07, int(3 + y * 4 + s)).mv(f[0], f[1], 0), bolt([s * .287, y - .02, z - .05], [0, -1, .2])]
        g.append(tb([[-(.27 + sp * .55), y + .03, z * .45], [.27 + sp * .55, y + .03, z * .45]], .013, "pl_b", 7)); g.append(tb([[-(.27 + sp * .9), y + .04, z * .10], [.28, y + .01, z * .82]], .010, "pl_b", 6)); g.append(tb([[.27 + sp * .9, y + .05, z * .10], [-.28, y + .02, z * .82]], .010, "pl_b", 6))
    # platform and ladder
    g.append(bx(.60, .62, .012, "treadp", .003, "y").mv(0, .41, 2.300)); g += [bar([s * .30, .10, 2.275], [s * .30, .72, 2.275], .008, .06, "pl_b") for s in (-1, 1)] + [bar([-.30, y, 2.275], [.30, y, 2.275], .06, .008, "pl_b") for y in (.105, .715)]
    a, b = A(0, .72, 2.28), A(0, 1.92, -.10); d = unit(b - a)
    for s in (-1, 1): g.append(bar(a + A(s * .27, 0, 0), b + A(s * .29, 0, 0), .010, .085, "pl_b")); g.append(lump(.15, .08, 9 + s).mv(s * .29, 1.90, 0)); g += [tb([[s * .295, .12, 2.28], [s * .42, .02, -.08]], .021, "pl_b", 9), lump(.12, .07, 5 + s).mv(s * .42, .02, 0)]
    g.append(tb([[-.36, .06, 1.10], [.36, .06, 1.10]], .013, "pl_b", 7)); g.append(tb([[-.40, .04, .25], [.31, .10, 1.95]], .010, "pl_b", 6)); g.append(tb([[.40, .045, .25], [-.31, .105, 1.95]], .010, "pl_b", 6))
    for i in range(8):
        q = a + (b - a) * ((i + 1) / 8.75); w = 5. * (i == 5); g.append(bx(.535, .135, .008, "treadp", .002, "x").rot("y", w).mv(q[0], q[1] - .01, q[2])); g.append(bx(.535, .008, .034, "pl_y", .002, "x").rot("y", w).mv(q[0], q[1] + .056, q[2] - .016)); g += [bolt(q + A(s * .285, .02, -.012), [s, 0, 0], .008, .007) for s in (-1, 1)]
    for s in (-1, 1):
        x = s * .315; r = catmull([[x, .06, 2.30], [x, .03, 2.75], [x, .16, 3.12], [x, .46, 3.22], [x, .80, 3.05], [x, 1.18, 2.36], [x, 1.70, 1.26], [x, 1.86, .92], [x * .97, 1.80, .72], [x * .94, 1.66, .62]], 5); g.append(tb(r, .0165, "pl_r", 9)); g.append(tb(catmull([[x, .045, 2.62], [x, .40, 2.68], [x, .72, 2.55], [x * .95, .82, 2.10]], 4), .0115, "pl_r", 7)); g.append(tb([[x, .44, 2.29], [x, .44, 3.215]], .0115, "pl_r", 7))
    g.append(tb(catmull([[-.315, .10, 3.0], [-.28, .10, 3.16], [0, .10, 3.20], [.28, .10, 3.16], [.315, .10, 3.0]], 4), .0135, "pl_y", 8)); return merge(g)


def _geod(freq=2):
    """points and edges of half a geodesic ball, radius 1"""
    p = (1 + 5 ** .5) / 2; V = np.array([[-1, p, 0], [1, p, 0], [-1, -p, 0], [1, -p, 0], [0, -1, p], [0, 1, p], [0, -1, -p], [0, 1, -p], [p, 0, -1], [p, 0, 1], [-p, 0, -1], [-p, 0, 1]], float); F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    z = unit(V[0]); x = unit(np.cross([0, 0, 1], z)); y = np.cross(z, x); V = np.stack([V @ x, V @ y, V @ z], 1); V /= np.linalg.norm(V, axis=1, keepdims=True); pts, idx, E = [], {}, set()
    def add(q):
        q = unit(q); k = tuple(np.round(q, 4))
        if k not in idx: idx[k] = len(pts); pts.append(q)
        return idx[k]
    for a, b, c in F: m = [add(V[a]), add(V[b]), add(V[c]), add(V[a] + V[b]), add(V[b] + V[c]), add(V[c] + V[a])]; E |= {tuple(sorted(e)) for e in ((m[0], m[3]), (m[3], m[1]), (m[1], m[4]), (m[4], m[2]), (m[2], m[5]), (m[5], m[0]), (m[3], m[4]), (m[4], m[5]), (m[5], m[3]))}
    P = np.array(pts); return P, [e for e in E if P[e[0], 2] > -.02 and P[e[1], 2] > -.02]


def dome(R=1.95, seed=2):
    """climbing dome: 2V geodesic half ball of painted pipe, one pipe bent, one gone"""
    P, E = _geod(); P = P * R; P[:, 2] *= 1.04; r = RN(seed); g = []; col = ("pl_r", "pl_y", "pl_b", "pl_g"); E = sorted(E); gone, bent = 17, 31
    for i, (a, b) in enumerate(E):
        p, q = P[a], P[b]; d = unit(q - p); m = col[int((np.arctan2(p[1] + q[1], p[0] + q[0]) / (2 * np.pi) % 1) * 5 + 2.5 * (p[2] + q[2]) / R) % 4]
        if i == gone: continue
        pt = [p + d * .035, p + d * .085, q - d * .085, q - d * .035] if i != bent else [p + d * .035, p + d * .09, (p + q) / 2 * .90, q - d * .09, q - d * .035]; g.append(tb(pt, [.010, .0168, .0168, .010] if i != bent else [.010, .0168, .0150, .0168, .010], m, 9))
    for k in {i for e in E for i in e}: n = unit(P[k]); g.append(aim(lathe([[0, -.022], [.047, -.018], [.054, .003], [.044, .016], [.016, .020], [.014, .032], [0, .033]], 9, "pl_w"), P[k], n)); g += [lump(.13, .05, k).mv(*P[k][:2], -.01)] if P[k][2] < .05 else []
    return merge(g)


def rocket():
    """rocket to climb in: 4.75 m with its tip; a door towards -y, a floor at 1.85 m, a wheel to steer nowhere"""
    zz = A(0, .45, 1.0, 1.6, 2.2, 2.8, 3.25, 3.55); rr = A(.50, .64, .76, .80, .76, .62, .46, .33); rad = lambda z: np.interp(z, zz, rr); g = []; n = 12; ang = [(-90 + 15 + 30 * k) for k in range(n)]
    for k, t in enumerate(np.radians(ang)):
        z = np.linspace(.32 if k not in (0, 11) else .32, 3.55, 15); g.append(tb(np.stack([rad(z) * np.cos(t), rad(z) * np.sin(t), z], 1), .0145, "pl_b" if k % 2 else "pl_w", 8))
    for z in (.34, .85, 1.35, 1.85, 2.35, 2.85, 3.25, 3.55):
        a = np.linspace(0, 2 * np.pi, 33); d = z in (.85, 1.35); a = np.linspace(np.radians(-75), np.radians(255), 30) if d else a; g.append(tb(np.stack([rad(z) * np.cos(a), rad(z) * np.sin(a), 0 * a + z], 1), .017, "pl_r", 8, caps=d))
    q = [(-.205, .34), (-.205, 1.45), (-.12, 1.62), (0, 1.68), (.12, 1.62), (.205, 1.45), (.205, .34)]; g.append(tb(catmull([[x, -np.sqrt(max(rad(z) ** 2 - x * x, 0)) - .004, z] for x, z in q], 3), .018, "pl_y", 8))
    a = np.linspace(0, 2 * np.pi, 29); c = [(3.50, .350), (3.56, .352), (3.72, .285), (3.92, .195), (4.12, .110), (4.28, .050), (4.34, .030)]; g.append(off(lathe([(r, z) for z, r in c], 28, "pl_r"))); g.append(lathe([[0, 4.30], [.030, 4.32], [.016, 4.36], [.013, 4.60], [.036, 4.63], [.050, 4.68], [.036, 4.73], [0, 4.75]], 16, "pl_y"))
    for t in np.radians((45, 135, 225, 315)):
        o = np.array([(.62, 1.55), (.78, 1.45), (1.10, 1.02), (1.34, .52), (1.38, .06), (1.30, -.02), (1.16, .02), (.98, .32), (.66, .42)]); o[:, 0] = np.where(np.isin(np.arange(9), (0, 8)), rad(o[:, 1]) - .01, o[:, 0]); ct = np.r_[[o.mean(0)], o]; F = [[0, i + 1, (i + 1) % 9 + 1] for i in range(9)]; V = np.stack([ct[:, 0] * np.cos(t), ct[:, 0] * np.sin(t), ct[:, 1]], 1); m = A(-np.sin(t), np.cos(t), 0) * .004; s = off(Geo(V + m, F, ct / 1.0, "pl_r", 30)); s2 = off(Geo(V - m, F, ct / 1.0, "pl_r", 30)).flip(); w = s.V[s.F]; nr = np.cross(w[0, 1] - w[0, 0], w[0, 2] - w[0, 0]) @ m
        g += [s if nr > 0 else s.flip(), s2 if nr > 0 else s2.flip()]; rim_ = np.stack([o[:, 0] * np.cos(t), o[:, 0] * np.sin(t), o[:, 1]], 1); g.append(tb(rim_, .013, "pl_y", 7)); g.append(lump(.17, .07, int(t * 9)).mv(1.28 * np.cos(t), 1.28 * np.sin(t), 0))
    # floor with a hatch, rungs inside, wheel
    a = np.linspace(np.radians(-40), np.radians(220), 25); g.append(Geo(np.array([[[k * rad(1.85) * np.cos(t), k * rad(1.85) * np.sin(t), 1.868] for k in (.0, .5, .97)] for t in a]), grid_faces(25, 3), np.array([[[k * rad(1.85) * np.cos(t), k * rad(1.85) * np.sin(t)] for k in (.0, .5, .97)] for t in a]) / .8, "treadp", 30)); b = g[-1].copy().flip(); b.V[:, 2] -= .008; g.append(b); w = g[-2].V[g[-2].F]; 
    if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2].sum() < 0: g[-2].flip(); g[-1].flip()
    g += [tb([[-.17, .50 - .0 * k, .45 + .30 * k], [.17, .50, .45 + .30 * k]], .012, "pl_y", 7) for k in range(9)] + [tb([[s * .17, .50, .30], [s * .17, .50, 3.05]], .015, "pl_y", 8) for s in (-1, 1)]
    a = np.linspace(0, 2 * np.pi, 25); wh = merge([off(tube(np.stack([.15 * np.cos(a), .15 * np.sin(a), 0 * a], 1), .0115, 8, "pl_g", closed=True))] + [tb([[0, 0, -.02], [.145 * np.cos(t), .145 * np.sin(t), 0]], .008, "pl_g", 6) for t in (.5, 2.6, 4.7)] + [lathe([[0, -.05], [.03, -.045], [.028, .0], [0, .008]], 12, "iron")]); g += [aim(wh, [0, -.38, 2.62], [0, .5, .8]), tb([[0, -.40, 2.60], [0, -.62, 2.42]], .014, "pl_g", 8)]
    # number plate round the body
    a = np.linspace(np.radians(-122), np.radians(-58), 13); zs = np.linspace(2.02, 2.42, 5); pl = np.array([[[(rad(z) + .022) * np.cos(t), (rad(z) + .022) * np.sin(t), z] for z in zs] for t in a]); s = (a - a[0]) * .80; u = np.stack(np.broadcast_arrays(s[:, None], zs[None] - 2.02), -1); k = Geo(pl, grid_faces(13, 5), u, "pl_w", 60); e = k.copy().flip(); e.V[:, :2] *= .992; u0, v0, u1, v1 = CH["n215"]; n_ = k.copy().mat("chalk"); n_.V[:, :2] *= 1.004; n_.UV = np.stack([u0 + (u1 - u0) * np.clip((u[..., 0] / s[-1] - .5) * 1.12 + .5, 0, 1), v0 + (v1 - v0) * u[..., 1] / .40], -1).reshape(-1, 2).astype(np.float32); g += [k, e, n_]; return merge(g)


def monkey(L=3.4, h=2.15):
    """arched ladder to swing along, runs along x"""
    x = np.linspace(-L / 2, L / 2, 15); z = h + .34 * (1 - (x / (L / 2)) ** 2); g = []
    for s in (-1, 1):
        g.append(tb(np.r_[[[-L / 2 - .05, s * .36, -.1], [-L / 2 - .02, s * .33, h * .55]], np.stack([x, 0 * x + s * .30, z], 1), [[L / 2 + .02, s * .33, h * .55], [L / 2 + .05, s * .36, -.1]]], .021, "pl_g", 9)); g += [lump(.13, .07, 3 + s + i).mv(q * (L / 2 + .05), s * .36, 0) for i, q in enumerate((-1, 1))]
    for i in range(11): q = -L / 2 + .12 + (L - .24) * i / 10; k = h + .34 * (1 - (q / (L / 2)) ** 2); g.append(tb([[q, -.30, k], [q, .30, k]], .0145, "pl_y" if i != 6 else "pl_r", 8))
    for q in (-1, 1): g += [tb([[q * (L / 2 + .02), -.34, .42 + .38 * k], [q * (L / 2 + .02), .34, .42 + .38 * k]], .013, "pl_y", 7) for k in range(4)]
    return merge(g)


# ---- things that move ---------------------------------------------------------------------------------------------------------------------------------------
O["see_plank"] = A(0, 0, .60)
def seesaw():
    """dict base, see_plank (turns about x at O; the plank runs along y)"""
    g = [lump(.24, .10, s).mv(s * .26, 0, 0) for s in (-1, 1)]
    for s in (-1, 1): g += [tb([[s * .20, y, -.08], [s * .20, y * .16, .57]], .024, "pl_b", 10) for y in (-.30, .30)] + [tb([[s * .20, -.20, .24], [s * .20, .20, .24]], .014, "pl_b", 7), aim(lathe([[0, 0], [.045, 0], [.050, .010], [.050, .040], [.034, .052], [0, .054]], 16, "iron"), [s * .20, 0, .60], [s, 0, 0])]
    g.append(tb([[-.25, 0, .60], [.25, 0, .60]], .026, "iron", 12)); p = [plank([0, -1.72, .040], [0, 1.72, .040], .25, .050, "pw_r", n=8), bx(.30, .16, .010, "iron", .003, "x").mv(0, 0, .010), tb([[0, -.10, -.004], [0, .10, -.004]], .034, "iron", 12) if False else bar([-.13, 0, .003], [.13, 0, .003], .07, .012, "iron")]
    for s in (-1, 1):
        p += [plank([-.19, s * 1.52, .082], [.19, s * 1.52, .082], .29, .032, "pw_y", nrm=(0, 0, 1)), tb(catmull([[-.17, s * 1.14, .30], [-.10, s * 1.14, .335], [0, s * 1.14, .345], [.10, s * 1.14, .335], [.17, s * 1.14, .30]], 3), .0135, "pl_b", 8), tb([[0, s * 1.14, .05], [0, s * 1.14, .345]], .016, "pl_b", 9), lathe([[0, 0], [.055, 0], [.055, .007], [.020, .012], [0, .012]], 14, "pl_b").mv(0, s * 1.14, .064)]; p += [bolt([q, s * 1.52 + e, .098], [0, 0, 1], .008, .006) for q in (-.09, .09) for e in (-.08, .08)] + [bolt([s * .10, q, .066], [0, 0, 1], .009, .006) for q in (-.05, .05)]
    ty = [tyre(.30, .17, "tyre", 32).rot("y", 90).mv(0, s * 1.60, -.03) for s in (-1, 1)]; return dict(base=merge(g + ty), see_plank=merge(p).mv(*O["see_plank"]))


def spring(h=.36, R=.085, r=.0115, turns=5.5, m="pl_w"):
    t = np.linspace(0, 1, int(turns * 14) + 1); a = t * turns * 2 * np.pi; k = R * (1 - .10 * np.sin(t * np.pi)); z = h * np.clip((t - .06) / .88, 0, 1); return tb(np.stack([k * np.cos(a), k * np.sin(a), z], 1), r, m, 7)


def _uvs(g): return off(g)
def rider(kind="ghoda"):
    """cast animal on a spring, 0.95 m long, looks towards -y; rocks about its foot"""
    g = [lathe([[0, 0], [.155, 0], [.155, .012], [.02, .014]], 22, "treadp"), spring().mv(0, 0, .012), lathe([[0, .365], [.135, .365], [.140, .378], [.12, .388], [0, .390]], 20, "iron")] + [bolt([.125 * np.cos(t), .125 * np.sin(t), .013], [0, 0, 1], .010, .010) for t in np.arange(6) * np.pi / 3]; r = RN(3)
    if kind == "ghoda":
        def f(G):
            x = np.abs(G[..., 0]); S_ = np.stack([x, G[..., 1], G[..., 2]], -1); d = ball(G, (0, .02, .56), .165, (.98, 1.75, 1.0)); d = smin(d, ball(G, (0, -.20, .60), .150, (1, 1, 1.1)), .08); d = smin(d, ball(G, (0, .24, .60), .150), .08); d = smin(d, cone(G, (0, -.25, .68), (0, -.41, .98), .108, .074), .07); d = smin(d, cone(G, (0, -.40, 1.01), (0, -.60, .86), .078, .052), .045); d = smin(d, ball(G, (0, -.625, .845), .056, (1, 1, .9)), .03)
            d = smin(d, cone(S_, (.036, -.375, 1.075), (.050, -.365, 1.155), .024, .006), .012); d = smin(d, cone(S_, (.085, -.22, .56), (.085, -.40, .46), .060, .042), .04); d = smin(d, cone(S_, (.085, -.40, .46), (.085, -.34, .30), .042, .034), .02); d = smin(d, cone(S_, (.085, .26, .56), (.085, .40, .44), .066, .042), .04); d = smin(d, cone(S_, (.085, .40, .44), (.085, .30, .30), .042, .034), .02)
            m = pipe(G, [[0, -.375, 1.11], [0, -.325, 1.02], [0, -.255, .90], [0, -.20, .77]], [.024, .036, .038, .024]) + .007 * np.sin(G[..., 2] * 95 + G[..., 1] * 40); d = smin(d, m, .012); d = smin(d, pipe(G, [[0, .37, .67], [0, .455, .64], [0, .50, .50], [0, .47, .36]], [.030, .042, .038, .012]) + .005 * np.sin(np.arctan2(G[..., 0], G[..., 1] - .45) * 5), .015)
            d = np.maximum(d, -(ball(G, (0, .05, .845), .13, (1.6, 1.25, 1)))); d = np.minimum(d, ball(S_, (.040, -.652, .858), .0) + .5); d = np.maximum(d, -ball(S_, (.030, -.668, .862), .011)); d = np.maximum(d, -ball(G, (0, -.665, .815), .030, (1.2, .8, .16))); return d
        b = surf(f, (-.30, -.74, .22), (.30, .60, 1.20), .0165, "pl_w", 5200); mane = lambda c: np.minimum(pipe(c, [[0, -.375, 1.11], [0, -.325, 1.02], [0, -.255, .90], [0, -.20, .77]], [.026, .038, .040, .026]) - .004, pipe(c, [[0, .37, .67], [0, .455, .64], [0, .50, .50], [0, .47, .36]], [.034, .046, .042, .016]) - .004); b = cut(b, mane, "pl_b"); b = cut(b, lambda c: np.minimum(np.maximum(.655 - c[:, 2], np.abs(c[:, 1] - .05) - .155), np.maximum.reduce([np.abs(c[:, 1] - .05) - .13, .52 - c[:, 2], .10 - np.abs(c[:, 0])])), "pl_r"); b = cut(b, lambda c: c[:, 2] - .352, "pl_b")
        g += [b] + [stick(f, (s * .30, -.475, .985), (0, s, 0), (0, 0, 1), .10, .058, "eye", (7, 5), .003) for s in (-1, 1)]; hx, hz, hy = .19, .985, -.345; fy, fz = -.10, .47
        rb = [[s * .085, -.545, .915] for s in (-1, 1)]; g += [tb(catmull([[s * .062, -.565, .900], [s * .115, -.44, .94], [s * .14, -.36, .965]], 4), .006, "pl_r", 6) for s in (-1, 1)]
    elif kind == "batakh":
        def f(G):
            x = np.abs(G[..., 0]); S_ = np.stack([x, G[..., 1], G[..., 2]], -1); d = ball(G, (0, .06, .57), .185, (1.0, 1.75, 1.0)); d = smin(d, ball(G, (0, -.20, .61), .155), .07); d = smin(d, cone(G, (0, -.24, .70), (0, -.30, .90), .095, .080), .05); d = smin(d, ball(G, (0, -.335, .985), .125, (.92, 1.06, 1)), .03); d = smin(d, cone(G, (0, .32, .66), (0, .47, .80), .09, .018), .05)
            w = ball(S_, (.165, .08, .60), .16, (.30, 1.35, .72)) + .004 * np.sin(G[..., 1] * 60 + G[..., 2] * 34); d = smin(d, w, .014); bk = smin(ball(G, (0, -.485, .955), .085, (.85, 1.05, .30)), ball(G, (0, -.47, .925), .070, (.8, 1.0, .26)), .010); d = smin(d, bk, .012); d = np.maximum(d, -(ball(G, (0, .06, .855), .12, (1.7, 1.3, 1)))); return smin(d, cone(G, (0, 0, .50), (0, 0, .38), .10, .12), .04)
        b = surf(f, (-.34, -.64, .32), (.34, .58, 1.16), .0165, "pl_y", 4600); b = cut(b, lambda c: np.maximum.reduce([c[:, 1] + .428 + .10 * np.abs(c[:, 0]), c[:, 2] - 1.0, .88 - c[:, 2]]), "pl_r"); b = cut(b, lambda c: np.maximum.reduce([.66 - c[:, 2], np.abs(c[:, 1] - .06) - .15, np.abs(c[:, 0]) - .13]), "pl_b"); b = cut(b, lambda c: np.maximum(ball(np.abs(c) * [1, 0, 0] + c * [0, 1, 1], (.165, .08, .60), .16, (.30, 1.35, .72)) - .008, .02 + .03 * np.sin(c[:, 2] * 70) - c[:, 1]), "pl_w")
        g += [b] + [stick(f, (s * .30, -.385, 1.015), (0, s, 0), (0, 0, 1), .12, .070, "eye", (7, 5), .003) for s in (-1, 1)]; hx, hz, hy = .20, .80, -.27; fy, fz = -.13, .49
    else:
        def f(G):
            x = np.abs(G[..., 0]); S_ = np.stack([x, G[..., 1], G[..., 2]], -1); d = ball(G, (0, -.05, .66), .215, (.72, 1.95, 1.0)); d = smin(d, pipe(G, [[0, .28, .68], [0, .42, .78], [0, .52, .95]], [.06, .045, .022]) + 0 * x, .06); d = smin(d, pipe(G, [[0, .36, .74], [0, .47, .66], [0, .56, .52]], [.05, .045, .020]), .05); fin = np.maximum(ball(G, (0, -.02, .86), .15, (.14, 1.4, .95)) + .006 * np.sin(G[..., 1] * 70 + G[..., 2] * 30), 0 * x - 1); d = smin(d, np.where(G[..., 1] < -.12, fin, .5 * np.abs(G[..., 1] + .12) + fin), .02); d = smin(d, ball(S_, (.17, .02, .60), .10, (.25, 1.2, .55)) + .004 * np.sin(G[..., 1] * 90), .016); d = smin(d, ball(S_, (.028, -.462, .640), .034, (1, .8, .55)), .010); d = np.maximum(d, -ball(G, (0, -.50, .640), .034, (1.1, 1, .5))); d = np.maximum(d, -(ball(G, (0, .10, .915), .135, (1.6, 1.15, 1))))
            q = np.sin(G[..., 1] * 62) * np.sin(G[..., 2] * 62); return smin(d + .0035 * q * (G[..., 1] > -.22), cone(G, (0, 0, .50), (0, 0, .38), .09, .12), .04)
        b = surf(f, (-.32, -.60, .32), (.32, .64, 1.08), .0165, "pl_g", 4800); b = cut(b, lambda c: np.minimum(.33 + .02 * np.sin(c[:, 2] * 50) - c[:, 1], np.maximum(.868 - c[:, 2], c[:, 1] + .02)), "pl_y"); b = cut(b, lambda c: np.maximum.reduce([.74 - c[:, 2], np.abs(c[:, 1] - .10) - .14, np.abs(c[:, 0]) - .12]), "pl_r"); b = cut(b, lambda c: c[:, 1] + .425, "pl_r"); b = cut(b, lambda c: np.maximum(np.abs(c[:, 1] + .20 + .5 * (c[:, 2] - .66) ** 2) - .016, .02 - c[:, 2] * 0), "pl_w") if False else b
        g += [b] + [stick(f, (s * .30, -.325, .735), (0, s, 0), (0, 0, 1), .13, .076, "eye", (7, 5), .003) for s in (-1, 1)]; hx, hz, hy = .20, .84, -.20; fy, fz = -.02, .47
    g += [tb([[-hx, hy, hz], [hx, hy, hz]], .013, "pl_b" if kind != "machhli" else "pl_y", 8)] + [lathe([[0, 0], [.017, .001], [.019, .010], [.0185, .085], [.017, .094], [0, .096]], 10, "tyre").rot("y", 90 * s).mv(s * (hx - .075), hy, hz) for s in (-1, 1)] + [tb([[-.20, fy, fz], [.20, fy, fz]], .014, "iron", 8)] + [lathe([[0, 0], [.020, 0], [.020, .080], [0, .082]], 10, "tyre").rot("y", 90 * s).mv(s * .125, fy, fz) for s in (-1, 1)]; return merge(g)


def chakkar():
    """dict chakkar (deck that is pushed round, turns about z), base"""
    R = 1.22; g = []; z = .285; col = ("pl_r", "pl_y", "pl_b", "pl_r", "pl_y", "pl_b")
    a = np.linspace(0, 2 * np.pi, 49)
    for i in range(8):
        t = np.linspace(i * np.pi / 4 + .006, (i + 1) * np.pi / 4 - .006, 8); rr = (.10, .45, .80, 1.10, 1.185); V = np.array([[[r * np.cos(q), r * np.sin(q), z + .003 * np.sin(i * 7)] for r in rr] for q in t]); U = V[..., :2] / .8 + i * .31; k = Geo(V, grid_faces(8, 5), U, "treadp", 40); w = k.V[k.F]; k = k if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2].sum() > 0 else k.flip(); g.append(k)
    g.append(off(Geo(*_ring([(1.18, z + .004), (1.205, z + .006), (R, z - .006), (R, z - .060), (1.20, z - .070), (1.18, z - .066)], 48), "pl_r", 50))); b = lathe([[.06, z - .020], [1.19, z - .020]], 40, "iron"); g.append(b.flip() if False else b); g.append(b.copy().flip()); g += [bar([.08 * np.cos(t), .08 * np.sin(t), z - .045], [1.19 * np.cos(t), 1.19 * np.sin(t), z - .045], .05, .045, "pl_b") for t in np.arange(8) * np.pi / 4]
    for i in range(6):
        t = i * np.pi / 3 + .2; c, s = np.cos(t), np.sin(t); p = catmull([[1.10, 0, z], [1.10, 0, z + .42], [1.06, 0, z + .66], [.94, 0, z + .745], [.62, 0, z + .745], [.24, 0, z + .745], [.09, 0, z + .735]], 4); q = np.stack([p[:, 0] * c, p[:, 0] * s, p[:, 2]], 1); g.append(tb(q, .0165, col[i], 9)); g.append(lathe([[0, 0], [.045, 0], [.045, .007], [.018, .012], [0, .012]], 12, "iron").mv(1.10 * c, 1.10 * s, z)); g.append(tb([[1.09 * c, 1.09 * s, z + .36], [.10 * c, .10 * s, z + .36]], .011, col[i], 7)) if i % 2 else None
    g.append(off(lathe([[.075, z - .02], [.075, z + .78], [.095, z + .79], [.098, z + .83], [.075, z + .85], [.068, z + .90], [.040, z + .935], [0, z + .945]], 22, "pl_w"))); base = merge([lathe([[0, 0], [.26, 0], [.26, .02], [.07, .05], [.065, z - .02]], 20, "iron"), lump(.34, .05, 2)]); return dict(chakkar=merge([q for q in g if q is not None]), base=base)
def _ring(pr, seg): a = np.linspace(0, 2 * np.pi, seg + 1); pr = np.array(pr); V = np.array([[[r * np.cos(t), r * np.sin(t), z] for r, z in pr] for t in a]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; U = np.stack(np.broadcast_arrays((a * pr[:, 0].max())[:, None], L[None]), -1); F = grid_faces(seg + 1, len(pr)); q = V.reshape(-1, 3)[F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); c = q.mean(1); k = (n[:, :2] * c[:, :2]).sum(); return V, F if k > 0 else F[:, ::-1], U


def bench(kind=0, seed=0):
    """iron ends with slats, 1.55 m along x; kind 1: one slat gone, one hanging"""
    r = RN(seed); g = []; m = ("pw_g", "pw_b", "pw_r")[seed % 3]
    for s in (-1, 1):
        x = s * .66; f = lambda p, w=.034, d=.016, x=x: sweep(np.array([(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]), [[x, a, b] for a, b in p], "iron", up=(1, 0, 0), close_prof=True, caps=True); c2 = lambda p, n=5: catmull(np.array(p, float), n)
        g += [f(c2([(-.30, .0), (-.255, .10), (-.225, .24), (-.245, .37), (-.20, .425), (-.08, .415), (.08, .395), (.165, .40), (.205, .48), (.255, .70), (.30, .88)])), f(c2([(.36, .0), (.27, .12), (.20, .25), (.175, .395)])), f(c2([(-.245, .37), (-.29, .52), (-.275, .615), (-.16, .635), (.0, .62), (.14, .625), (.225, .60)]), .042, .020), f(c2([(-.235, .16), (-.08, .23), (.06, .22), (.225, .15)]), .022, .012)]; g += [lathe([[0, -.012], [.045, -.012], [.050, 0], [.045, .012], [0, .012]], 14, "iron").rot("y", 90).mv(x, -.03, .315)]
    g.append(tb([[-.66, .02, .26], [.66, .02, .26]], .008, "iron", 6)); yz = [(-.205, .440, 0), (-.110, .436, 0), (-.015, .424, 0), (.080, .414, 0)]; bk = [(.212, .53), (.240, .645), (.268, .760), (.294, .865)]
    for i, (y, z, _) in enumerate(yz):
        if kind == 1 and i == 2: continue
        g.append(plank([-.775 + r.normal(0, .006), y, z], [.775 + r.normal(0, .006), y + r.normal(0, .004), z + r.normal(0, .002)], .078, .030, m, n=3)); g += [bolt([s * .66, y, z + .015], [0, 0, 1], .007, .005) for s in (-1, 1)]
    for i, (y, z) in enumerate(bk):
        k = kind == 1 and i == 1; a, b = [-.775, y - .012, z], [.775, y - .012, z]
        if k: b = [.70, y - .06, .30]
        g.append(plank(a, b, .078, .028, m, n=3, nrm=(0, -1, .22))); g += [bolt([s * .66, y - .027, z + .003], [0, -1, .22], .007, .005) for s in ((-1, 1) if not k else (-1,))]
    return merge(g)


O["swing_z"] = 2.46
def swingset(n=4, w=1.72, h=2.52):
    """dict frame, swing_0..: old swings of pipe with cast corners, seats hang at (x, 0, O['swing_z']); the last seat is red. Returns also the places"""
    X = [(i - (n - 1) / 2) * w for i in range(n)]; E = n * w / 2 + .16; g = [tb([[-E - .16, 0, h], [E + .16, 0, h]], .038, "pl_b", 14)]; xs = [-E, E] + ([0.] if n > 2 else [])
    for x in xs:
        for s in (-1, 1): g += [tb([[x + np.sign(x) * .10, s * 1.02, -.12], [x, s * .045, h - .01]], .030, "pl_b", 11), lump(.18, .09, int(x * 3 + s * 7) % 50).mv(x + np.sign(x) * .10, s * 1.0, 0)]
        g += [tb([[x + np.sign(x) * .06, -.64, .96], [x + np.sign(x) * .06, .64, .96]], .017, "pl_b", 8), aim(lathe([[0, -.085], [.052, -.085], [.058, -.070], [.050, -.055], [.050, .055], [.058, .070], [.052, .085], [0, .085]], 16, "iron"), [x, 0, h], [1, 0, 0])]
    d = dict(frame=merge(g)); z0 = O["swing_z"]
    for i, x in enumerate(X):
        q = [];
        for s in (-1, 1): q += [aim(lathe([[0, -.022], [.046, -.022], [.048, -.012], [.043, 0], [.048, .012], [.046, .022], [0, .022]], 14, "iron"), [s * .235, 0, h - z0], [1, 0, 0]), tb(catmull([[s * .235, 0, h - z0 - .04], [s * .235, .018, -.005], [s * .235, 0, -.026], [s * .235, -.016, -.008]], 3), .0055, "iron", 6), chain([s * .235, 0, -.03], [s * .235, 0, -1.93])]; q += [tb([[s * .235, -.095, -1.985], [s * .235, -.075, -1.955], [s * .235, 0, -1.930], [s * .235, .075, -1.955], [s * .235, .095, -1.985]], .0065, "iron", 6), bx(.030, .235, .006, "iron", .002, "y").mv(s * .235, 0, -2.018)]
        q.append(plank([-.30, 0, -1.998], [.30, 0, -1.998], .235, .036, "pw_r" if i == n - 1 else ("pw_w", "pw_y", "pw_g")[i % 3], n=4)); d[f"swing_{i}"] = merge(q).mv(x, 0, z0)
    return d, X


def tyre_swing(L=2.6):
    """tyre on a rope, hangs from its origin"""
    g = [tb([[0, 0, .06], [.004, 0, -L * .4], [0, .003, -L * .8], [0, 0, -L]], .014, "rope", 8)]; g.append(tyre(.33, .19, "tyre").rot("y", 90).mv(0, 0, -L - .30)); a = np.linspace(0, 2 * np.pi, 17); c = lambda R1, R2, z: np.stack([R1 * np.cos(a), 0 * a, z + R2 * np.sin(a)], 1)
    g.append(tube(c(.112, .075, -L - .035), .014, 8, "rope", closed=True, caps=False)); g += [tb(np.stack([.026 * np.cos(a * 1.5), .026 * np.sin(a * 1.5), -L * k + np.linspace(-.03, .03, 17)], 1), .0135, "rope", 7) for k in (.06, .93, .965)]; return merge(g)


# ---- sand, pipes, elephant ----------------------------------------------------------------------------------------------------------------------------------
def teddy(m="knit", eyes=1):
    """a bear 0.34 m tall, sits, looks towards -y; one button is gone"""
    def f(G):
        S_ = np.stack([np.abs(G[..., 0]), G[..., 1], G[..., 2]], -1); d = ball(G, (0, 0, .105), .085, (1, .88, 1.15)); d = smin(d, ball(G, (0, -.012, .245), .070, (1.08, .95, .95)), .016); d = smin(d, ball(G, (0, -.070, .228), .030, (1.1, .9, .85)), .012); d = smin(d, ball(S_, (.058, .0, .305), .025, (1, .55, 1)), .008); d = smin(d, cone(S_, (.070, -.010, .165), (.120, -.055, .085), .029, .025), .012); return smin(d, cone(S_, (.050, -.040, .042), (.085, -.150, .034), .036, .033), .014)
    g = [surf(f, (-.18, -.21, -.02), (.18, .11, .35), .0078, m, 3600)]; b = lathe([[0, 0], [.0085, 0], [.0090, .002], [.005, .0035], [0, .003]], 10, "iron"); g += [aim(b, [s * .027, -.0765, .258], [s * .12, -1, .1]) for s in ((-1, 1) if eyes > 1 else (-1,))]; g += [tb([[.024, -.077, .262], [.031, -.077, .254]], .0012, "iron", 4), tb([[.031, -.077, .262], [.024, -.077, .254]], .0012, "iron", 4)] if eyes == 1 else []; g.append(SM.sw(lathe([[0, 0], [.010, 0], [.008, .005], [0, .006]], 8, "smalls"), "leath_k").rot("x", 90).mv(0, -.094, .236)); return merge(g)


def bucket(c="pnt_r", full=False):
    g = [SM.sw(lathe([[0, .004], [.052, .004], [.054, 0], [.075, .125], [.080, .128], [.080, .134], [.073, .134], [.051, .008], [0, .008]], 22, "smalls"), c), SM.sw(tube(catmull([[-.078, 0, .125], [-.070, -.045, .165], [0, -.075, .185], [.070, -.045, .165], [.078, 0, .125]], 4), .003, 5, "smalls"), "card")]; return merge(g)
def spade(c="pnt_y"): pr = np.array([[0, 0], [.022, .006], [.030, .022], [.032, .075], [.012, .086], [0, .086]]); V = np.array([[[s * x, .006 * np.cos(x * 40), z] for x, z in pr] for s in (-1, 1)]); g = Geo(V, grid_faces(2, 6), V[..., [0, 2]], "smalls", 60); return merge([SM.sw(g, c), SM.sw(g.copy().flip().mv(0, .002, 0), c), SM.sw(tube([[0, .003, .080], [0, .003, .200]], .006, 7, "smalls"), c), SM.sw(tube([[-.022, .003, .204], [.022, .003, .204]], .006, 7, "smalls"), c)])


def sandpit(R=1.42, seed=4):
    """round pit with a painted rim to sit on; castle, bucket, spade, a bear that is stuck; small footprints lead out of the middle, none lead in"""
    g = []; pr = [(R - .07, -.05), (R - .06, .225), (R - .035, .255), (R + .20, .255), (R + .235, .225), (R + .245, -.10)]; V, F, U = _ring(pr, 64); k = Geo(V, F, U / 1.6, "con_w", 40); c = V.reshape(-1, 3)[F].mean(1); s = ((np.arctan2(c[:, 1], c[:, 0]) / (2 * np.pi) * 8) % 1 * 0 + np.floor(np.arctan2(c[:, 1], c[:, 0]) / (2 * np.pi) * 8)) % 2; k.M[s > 0] = "con_p"; g.append(k)
    ca = A(.38, .34); feet = [(t * 1.18 * np.cos(-2.2 + .1 * np.sin(4 * t)) + .045 * (-1) ** i * .8, t * 1.18 * np.sin(-2.2 + .1 * np.sin(4 * t)) - .045 * (-1) ** i * .5) for i, t in enumerate(np.linspace(.05, 1, 8))]
    def zs(x, y):
        r = np.hypot(x, y); z = .125 + .035 * N.fbm2(x, y, seed, 1.6, 4) + .012 * N.fbm2(x, y, seed + 5, 9., 2) - .030 * (r / R) ** 2; q = np.hypot(x - ca[0], y - ca[1]); z = z + .075 * np.exp(-(q / .27) ** 4) - .040 * np.exp(-((q - .40) / .055) ** 2)
        for a, b in feet: u, w = np.cos(-2.2), np.sin(-2.2); l = (x - a) * u + (y - b) * w; m = -(x - a) * w + (y - b) * u; z = z - .026 * np.exp(-((l / .075) ** 4 + (m / .030) ** 4)) + .008 * np.exp(-((l / .11) ** 4 + (m / .055) ** 4))
        return z
    n_ = 52; t = np.linspace(-R, R, n_); X, Y = np.meshgrid(t, t, indexing="ij"); rr = np.maximum(np.abs(X), np.abs(Y)); q = np.where(np.hypot(X, Y) > 1e-9, rr / (np.hypot(X, Y) + 1e-9), 1); X2, Y2 = X * q * .985, Y * q * .985; g.append(Geo(np.stack([X2, Y2, zs(X2, Y2)], -1), grid_faces(n_, n_), np.stack([X2, Y2], -1) / TILE["sand"], "sand", 80)); r = RN(seed); z0 = .125 + .075
    def tower(x, y, h=.125, a=.062, b=.050): cr = lathe([[a, 0], [a * .98, h * .25], [b, h], [b - .014, h], [b - .014, h - .012], [0, h - .012]], 18, "sand", uvs=2.4); w = [rbox(.012, .017, .018, .003, "sand", uvs=2.4).mv(b - .007, 0, h + .006).rot("z", 45 * i) for i in range(8) if r.random() < .85]; return merge([cr] + w).rot("z", r.uniform(0, 90)).mv(x, y, z0 + r.normal(0, .004))
    for i, (x, y) in enumerate(((-.13, -.13), (.13, -.13), (.13, .13), (-.13, .13))): g.append(tower(ca[0] + x, ca[1] + y) if i != 2 else lathe([[.085, -.01], [.07, .035], [.035, .058], [0, .062]], 14, "sand", uvs=2.4).mv(ca[0] + x, ca[1] + y, z0))
    g.append(tower(ca[0], ca[1], .175, .070, .054)); p = A(-.13, -.13), A(.13, -.13), A(.13, .13), A(-.13, .13)
    for i in (0, 1, 2, 3): a, b = p[i], p[(i + 1) % 4]; m = (a + b) / 2; L = .15; g.append(rbox(L if i % 2 == 0 else .040, .040 if i % 2 == 0 else L, .070, .010, "sand", uvs=2.4).mv(ca[0] + m[0], ca[1] + m[1], z0 + .030))
    g += [SM.sw(tube([[0, 0, .15], [.003, 0, .30]], .0022, 5, "smalls"), "oak").mv(ca[0], ca[1], z0), SM.sw(Geo([[0, 0, .295], [.075, .008, .272], [0, 0, .248]], [[0, 1, 2], [0, 2, 1]], [[0, 0], [1, .5], [0, 1]], "smalls"), "pnt_r").mv(ca[0] + .003, ca[1], z0), bucket("pnt_b").rot("y", 68).rot("z", 40).mv(-.55, .30, zs(-.55, .30) + .062), spade().rot("x", 28).rot("z", 70).mv(-.16, .62, zs(-.16, .62) - .045), teddy().rot("x", -24).rot("z", -150).mv(-.62, -.42, zs(-.62, -.42) - .105), bucket("lac_r").rot("x", 180).mv(.02, -.75, zs(.02, -.75) + .118)]; return merge(g)


def concrete_pipe(L=1.45, R=.62, th=.085, m="con_y"):
    """drain pipe on its side, runs along y, its lowest point on z = 0"""
    pr = [(R - th, -L / 2), (R - th + .012, -L / 2 - .012), (R - .015, -L / 2 - .012), (R, -L / 2), (R, L / 2 - .16), (R + .055, L / 2 - .13), (R + .055, L / 2 - .012), (R + .040, L / 2), (R - th + .05, L / 2), (R - th + .04, L / 2 - .10), (R - th, L / 2 - .10), (R - th, 0), (R - th, -L / 2)]; V, F, U = _ring(pr, 40); g = Geo(V, F, U / 1.6, m, 45); q = V.reshape(-1, 3)[F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); c = q.mean(1); o = np.abs(np.hypot(c[:, 0], c[:, 1]) - R) < .03; g = g if (n[o, :2] * c[o, :2]).sum() > 0 else g.flip(); return off(g).rot("x", -90).mv(0, 0, R)
def pipes():
    """three pipes in a pile: a house for those who hide. A family in chalk outside, days counted inside"""
    R, L = .62, 1.45; k = [concrete_pipe(L, R, m="con_y").mv(-R - .012, 0, 0), concrete_pipe(L, R, m="con_b").mv(R + .012, .10, 0), concrete_pipe(L, R, m="con_p").mv(0, -.05, R * 1.735)]; cy = lambda x, z, r: (lambda G: np.hypot(G[..., 0] - x, G[..., 2] - z) - r)
    k += [stick(cy(-R - .012, R, R), (-1.6, .02, .74), (0, -1, 0), (0, 0, 1), 1.02, .78, "family", (11, 11)), stick(cy(R + .012, R, R), (1.6, -.02, .72), (0, 1, 0), (0, 0, 1), .92, .30, "name", (9, 9))]
    inn = lambda G: (R - .085) - np.hypot(G[..., 0] - R - .012, G[..., 2] - R); k.append(stick(inn, (R + .012, .10, R), (0, 1, 0), (0, 0, 1), .95, .42, "tally", (11, 11)) if False else stick(inn, (R + .3, .05, R + .02), (0, -1, 0), (0, 0, 1), .95, .42, "tally", (11, 11))); inn2 = lambda G: (R - .085) - np.hypot(G[..., 0] + R + .012, G[..., 2] - R); k.append(stick(inn2, (-R - .3, .0, R + .10), (0, 1, 0), (0, 0, 1), 1.0, .19, "words", (11, 9))); return merge(k)


GR = np.array([(0, -.35, 2.36), (0, -.80, 2.22), (0, -1.25, 1.84), (0, -1.85, 1.33), (0, -2.45, .86), (0, -3.05, .56), (0, -3.60, .49), (0, -4.3, .49)])
def _haathi(G):
    x = np.abs(G[..., 0]); S_ = np.stack([x, G[..., 1], G[..., 2]], -1); d = ball(G, (0, .45, 1.24), .80, (.95, 1.27, .95)); d = smin(d, ball(G, (0, -.72, 1.60), .54, (1.02, 1, 1.05)), .22); d = smin(d, pipe(G, [(0, -.75, 1.72), (0, -1.25, 1.38), (0, -1.85, .90), (0, -2.45, .46), (0, -3.05, .16), (0, -3.62, .10)], [.46, .42, .385, .36, .35, .33]), .14)
    for y, z in ((-.30, .27), (1.06, .28)): d = smin(d, cone(S_, (.45, y, .95), (.49, y, .02), z + .02, z - .02), .12); d = smin(d, ball(S_, (.50, y - .01, .05), z + .035, (1, 1, .55)), .06)
    p = S_ - A(.50, -.66, 1.62); a = p @ unit([.70, .72, 0]); b = p[..., 2]; c = p @ unit([.72, -.70, 0]); c = c - .06 * np.sin(b * 5.2 + 1) - .05 * np.sin(a * 6); q = np.stack([a - .40, c, b + .06 + .22 * np.maximum(a - .3, 0)], -1); ear = ball(q, (0, 0, 0), .50, (.92, .155, 1.10)); d = smin(d, ear, .05)
    d = smin(d, pipe(S_, [(.33, -1.02, 1.24), (.41, -1.34, 1.02), (.42, -1.70, .98), (.37, -1.98, 1.10)], [.082, .076, .060, .026]), .035); d = np.maximum(d, -(pipe(G, GR, .335))); d = np.maximum(d, -(pipe(G, [(0, 1.7, 2.42), (0, -.35, 2.42)], .43))); d = np.maximum(d, -(ball(G, (1.30, -.02, 1.98), .24) + .05 * np.sin(G[..., 1] * 31) * np.sin(G[..., 2] * 27))); return d
def haathi():
    """concrete elephant, 2.1 m high: steps at the back (y = +2.4), the trunk is the slide (ends at y = -3.9). Its eyes were painted by somebody who had seen people, not elephants"""
    b = surf(_haathi, (-1.45, -4.1, -.06), (1.45, 1.75, 2.42), .044, "con_b", 12500, crease=70); S1 = lambda c: np.abs(c) * [1, 0, 0] + c * [0, 1, 1]
    def ear(c): p = S1(c) - A(.50, -.66, 1.62); a, q, w = p @ unit([.70, .72, 0]), p[:, 2], p @ unit([.72, -.70, 0]); w = w - .06 * np.sin(q * 5.2 + 1) - .05 * np.sin(a * 6); e = np.sqrt(((a - .40) / .44) ** 2 + ((q + .06 + .22 * np.maximum(a - .3, 0)) / .53) ** 2) - 1; return np.maximum.reduce([.004 - w, e * .4, w - .16])
    b = cut(b, ear, "con_p"); b = cut(b, lambda c: np.minimum(np.maximum(pipe(c, GR, .335) - .030, c[:, 1] + .55), pipe(c, [(0, 1.7, 2.42), (0, -.35, 2.42)], .43) - .030), "con_y"); b = cut(b, lambda c: pipe(S1(c), [(.33, -1.08, 1.24), (.41, -1.34, 1.02), (.42, -1.70, .98), (.37, -1.98, 1.10)], [.086, .082, .066, .034]) - .012, "con_w"); b = cut(b, lambda c: np.maximum.reduce([c[:, 2] - .16 - .02 * np.sin(c[:, 0] * 40), .15 - np.abs(c[:, 0]), -.95 - c[:, 1]]), "con_w")
    g = [b]; f = _haathi
    for s in (-1, 1):
        g += [stick(f, (s * 1.2, -.98, 1.70), (0, s, 0), (0, 0, 1), .30, .172, "eye" if s < 0 else "eyeshut", (9, 7), .005), stick(f, (s * 1.5, .52, 1.32), (0, s, 0), (0, 0, 1), .98, .98, "saddle", (15, 15), .006, FR, "fair"), stick(f, (s * .96, -1.6, 1.62), (1, 0, 0), (0, 0, 1), .44, .52, "brow", (13, 13), .006)]
        g += [stick(f, (s * .9, -1.92, 1.02), (0, s * .80, s * .60), (0, -.60, .80), 1.55, .153, "border", (21, 5), .005)]
        t = catmull([[s * .43, 2.50, .10], [s * .43, 2.46, .92], [s * .43, 1.95, 1.72], [s * .43, 1.30, 2.62], [s * .43, .90, 2.70], [s * .43, .62, 2.55], [s * .43, .55, 1.90]], 4); g.append(tb(t, .017, "pl_r", 9)); g += [tb([[s * .43, y, z0], [s * .43, y, z1]], .012, "pl_r", 7) for y, z0, z1 in ((1.90, .9, 1.79), (1.35, 1.7, 2.55))]
    for i in range(8): h = .245 * (i + 1); y = 2.40 - .165 * i; g.append(bx(.74, .175, h, "con_y" if i % 2 else "con_w", .012, "x").mv(0, y - .08, h / 2))
    for s in (-1, 1): P = np.array([[2.55, -.05], [2.55, .16], [1.20, 2.14], [1.00, 2.14], [1.00, -.05]]); V = np.r_[np.c_[np.full(5, s * .37), P], np.c_[np.full(5, s * .47), P]]; F = [[0, 1, 2], [0, 2, 3], [0, 3, 4], [5, 7, 6], [5, 8, 7], [5, 9, 8]] + [[i, (i + 1) % 5 + 5, (i + 1) % 5] for i in range(5)] + [[i, i + 5, (i + 1) % 5 + 5] for i in range(5)]; w = Geo(V[np.array(F)].reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3), np.where(np.arange(len(F) * 3)[:, None] < 18, V[np.array(F)].reshape(-1, 3)[:, 1:], V[np.array(F)].reshape(-1, 3)[:, [0, 2]] + V[np.array(F)].reshape(-1, 3)[:, [1, 1]] * [0, .7]) / 1.6, "con_b", 30); q = w.V[w.F]; m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); cc = q.mean(1) - w.V.mean(0); g.append(w if (m * cc).sum() > 0 else w.flip())
    e = A(1.14, -.10, 1.82); r = RN(8); g += [tb([e + A(-.16, -.02, -.06 + .06 * k), e + A(.03 + .05 * r.random(), .03 * k, .02 + .06 * k), e + A(.12 + .08 * r.random(), .05 * k + .02, -.01 + .07 * k)], .006, "iron", 5) for k in range(3)]; return merge(g)


# ---- the fair -----------------------------------------------------------------------------------------------------------------------------------------------
BULB = ("fbulb_w", "fbulb_r", "fbulb_y", "fbulb_b", "fbulb_g")
def bulb(o, d=(0, 0, -1), m="fbulb_w", r=.021, base=True):
    """small round bulb in a socket at o, points along d -> (socket, glass)"""
    return (aim(lathe([[0, -.012], [.0135, -.012], [.013, .015]], 6, "iron"), o, d) if base else None), aim(lathe([[.010, .012], [r * .92, .028], [r, .042], [r * .62, .058], [0, .063]], 8, m), o, d)
def bulbs(a, b, sag=.5, n=14, seed=0, dead=.18, col=None):
    """fair lights on a wire between two poles; some are dead, some are broken"""
    r = RN(seed); a, b = A(*a), A(*b); t = np.linspace(0, 1, 25); f = lambda q: a + (b - a) * np.asarray(q)[:, None] - A(0, 0, 1) * (4 * sag * np.asarray(q) * (1 - np.asarray(q)))[:, None]; g = [tube(f(t), .0045, 5, "iron", caps=False)]; q = (np.arange(n) + .5) / n; p = f(q); g.append(tube(f(t) + r.normal(0, .006, (25, 3)) + [0, 0, -.008], .003, 4, "iron", caps=False)); gl = []
    for i in range(n):
        d = unit([r.normal(0, .18), r.normal(0, .18), -1]); k = r.random(); m = col or BULB[i % 5]; s_, l = bulb(p[i] - [0, 0, .012], d, m if k > dead else "fbulb_d"); g.append(s_); gl.append(l) if k > dead * .35 else None
    return merge(g), merge(gl)


O["puck"] = A(0, -.105, .64); O["pad"] = A(0, -.52, .30); O["gong"] = A(0, -.16, 4.36)
def striker():
    """TAAKAT AAZMAO, 5.4 m. dict tower, bulbs (glass that glows), puck (rides from z .64 to 4.18 on the wire), pad (tips about x), gong (swings), mallet"""
    r = RN(1); g = []; gl = []
    # box at the bottom
    for i in range(9): x = -.70 + .175 * i; g.append(plank([x, -.36, .02], [x, -.36, .52 + r.normal(0, .003)], .168, .024, ("pw_r", "pw_w")[i % 2], nrm=(0, -1, 0)))
    for s_ in (-1, 1): g += [plank([s_ * .775, -.27 + .17 * i, .02], [s_ * .775, -.27 + .17 * i, .52], .163, .024, ("pw_r", "pw_w")[(i + 1) % 2], nrm=(s_, 0, 0)) for i in range(5)]
    g += [plank([-.82, -.29 + .165 * i, .535], [.82, -.29 + .165 * i, .535], .160, .030, "pw_b", n=2) for i in range(5)]; g += [bx(1.66, .82, .06, "pw_b", .006, "x").mv(0, .02, .03)]
    g += [up(pic("base", 1.46, .321, 4, 2)).mv(0, -.375, .29)] + [bar(a, b, .020, .014, "pw_y") for a, b in (([-.74, -.378, .458], [.74, -.378, .458]), ([-.74, -.378, .122], [.74, -.378, .122]), ([-.735, -.378, .12], [-.735, -.378, .46]), ([.735, -.378, .12], [.735, -.378, .46]))]
    # tower
    y = -.055; H0, H1 = .55, 4.55; W = .52; k = up(pic("strike", W, 4.0, 3, 12)).mv(0, y - .015, (H0 + H1) / 2); g.append(k); g.append(bx(W, .028, 4.0, "pw_w", .004).mv(0, y, (H0 + H1) / 2)); g += [bx(.075, .12, 4.36, "pw_r", .006).mv(s_ * (W / 2 + .036), y + .01, H0 + 2.10) for s_ in (-1, 1)]
    g += [bar([s_ * (W / 2 + .036), y + .06, 3.6], [s_ * .62, .92, -.05], .055, .055, "pw_b") for s_ in (-1, 1)] + [bar([-.52, .60, 1.45], [.52, .60, 1.45], .05, .05, "pw_b"), bar([-.36, .30, 2.55], [.36, .30, 2.55], .05, .05, "pw_b")] + [lump(.16, .08, 4 + s_).mv(s_ * .62, .92, 0) for s_ in (-1, 1)]
    g += [bar([s_ * .058, y - .026, H0 + .02], [s_ * .058, y - .026, 4.30], .014, .024, "iron") for s_ in (-1, 1)] + [tube([[0, O["puck"][1], .56], [0, O["puck"][1], 4.32]], .0035, 5, "iron")] + [bx(.15, .07, .02, "iron", .003).mv(0, O["puck"][1] + .02, z) for z in (.565, 4.325)]
    # head board with its frame of bulbs
    hz = 4.98; g += [up(pic("head", 1.42, .606, 4, 2)).mv(0, y - .078, hz), bx(1.46, .03, .64, "pl_r", .004, "x").mv(0, y - .058, hz)] + [bar(a, b, .05, .05, "pw_y") for a, b in (([-.75, y - .07, hz + .33], [.75, y - .07, hz + .33]), ([-.75, y - .07, hz - .33], [.75, y - .07, hz - .33]), ([-.735, y - .07, hz - .33], [-.735, y - .07, hz + .33]), ([.735, y - .07, hz - .33], [.735, y - .07, hz + .33]))]
    P = [(x, z) for z in (hz + .33, hz - .33) for x in np.linspace(-.70, .70, 9)] + [(x, z) for x in (-.735, .735) for z in (hz - .165, hz, hz + .165)]
    for i, (x, z) in enumerate(P): q = r.random(); a_, b_ = bulb([x, y - .098, z], [0, -1, 0], "fbulb_y" if i % 2 else "fbulb_w" if q > .14 else "fbulb_d", .023); g.append(a_); gl.append(b_) if q > .05 else None
    for i in range(14):
        for s_ in (-1, 1): q = r.random(); a_, b_ = bulb([s_ * (W / 2 + .036), y - .052, .78 + .262 * i], [0, -1, 0], ("fbulb_r", "fbulb_y")[i % 2] if q > .2 else "fbulb_d", .019); g.append(a_); gl.append(b_) if q > .07 else None
    # money box
    g += [tb([[1.12, -.20, -.1], [1.12, -.20, .86]], .024, "iron", 10), bx(.26, .20, .30, "pl_g", .010).mv(1.12, -.20, 1.00), up(pic("coin", .235, .176)).mv(1.12, -.302, 1.02), lathe([[0, 0], [.15, 0], [.15, .02], [.04, .035], [0, .035]], 18, "iron").mv(1.12, -.20, 0), bx(.12, .05, .03, "iron").mv(1.12, -.325, .90)]
    d = dict(tower=merge(g), bulbs=merge(gl)); d["puck"] = merge([bx(.105, .030, .075, "pl_r", .008), bx(.12, .036, .014, "iron", .003), lathe([[0, 0], [.020, 0], [.022, .012], [.012, .030], [0, .034]], 12, "brass").mv(0, 0, .036)]).mv(*O["puck"])
    d["pad"] = merge([bar([0, .30, .02], [0, -.34, .02], .10, .030, "iron"), lathe([[0, 0], [.150, 0], [.158, .012], [.158, .055], [.148, .068], [0, .072]], 26, "tyre").mv(0, -.30, .035), lathe([[0, 0], [.17, 0], [.17, .012], [0, .014]], 26, "pl_y").mv(0, -.30, .026)] + [bolt([.11 * np.cos(t), -.30 + .11 * np.sin(t), .106], [0, 0, 1], .009, .006) for t in np.arange(5) * 1.2566]).mv(*O["pad"]); d["tower"] = merge([d["tower"], bx(.42, .36, .27, "pw_b", .01, "x").mv(0, -.80, .12), bx(.05, .06, .30, "iron").mv(-.075, -.52, .16), bx(.05, .06, .30, "iron").mv(.075, -.52, .16)])
    t = np.linspace(0, np.pi / 2, 10); d["gong"] = merge([lathe(np.r_[[(0, .080)], np.stack([.128 * np.sin(t), .02 + .060 * np.cos(t)], 1), [(.134, .012), (.128, .008), (.118, .016)]][::-1], 28, "brass").rot("x", 90), lathe([[0, 0], [.014, 0], [.014, .02], [0, .022]], 8, "iron").rot("x", 90).mv(0, -.075, 0), tb([[0, 0, .0], [0, .03, .0]], .012, "iron", 8)]).mv(*O["gong"]); d["tower"] = merge([d["tower"], bar([0, y - .02, 4.36], [0, O["gong"][1] + .02, 4.36], .03, .03, "iron")])
    d["mallet"] = mallet().rot("x", 13).rot("z", 28).mv(-1.02, -.16, .02); return d


def mallet():
    """fairground mallet, head on the ground, handle up, wound in a chain with a lock"""
    a = np.linspace(0, 2 * np.pi, 21); hd = lathe([[0, -.15], [.090, -.15], [.098, -.142], [.100, -.05], [.102, 0], [.100, .05], [.098, .142], [.090, .15], [0, .15]], 20, "pw_r").rot("y", 90).mv(0, 0, .10); g = [hd] + [lathe([[.101, -.012], [.106, -.010], [.106, .010], [.101, .012]], 20, "iron").rot("y", 90).mv(x, 0, .10) for x in (-.115, .115)]; g.append(tb([[0, 0, .10], [.003, 0, .5], [0, .002, 1.02]], [.020, .0165, .019], "oak_dark", 10)); q = np.linspace(0, 1, 60); p = np.stack([.108 * np.cos(q * 15) * 1.05, .118 * np.sin(q * 15), .10 + 0 * q], 1); p = np.stack([np.interp(q, [0, 1], [-.09, .09]), .112 * np.cos(q * 19), .10 + .112 * np.sin(q * 19)], 1); g += [_links(p, .030, .0038), _links(np.stack([.026 * np.cos(q * 25), .026 * np.sin(q * 25), .24 + .30 * q], 1), .030, .0036)]
    lk = merge([bx(.052, .020, .046, "brass", .005), tb(catmull([[-.017, 0, .020], [-.017, 0, .045], [0, 0, .060], [.017, 0, .045], [.017, 0, .020]], 4), .0042, "iron", 6), lathe([[0, 0], [.004, 0], [.004, .001], [0, .001]], 8, "iron").rot("x", 90).mv(0, -.0105, 0)]); g.append(lk.mv(.02, -.040, .30)); return merge(g)
def _links(p, pitch, r, m="iron"):
    """chain along any path"""
    p = np.asarray(p, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(2, int(L[-1] / pitch)); q = np.linspace(0, L[-1], n); P = np.stack([np.interp(q, L, p[:, i]) for i in range(3)], 1); d = np.gradient(P, axis=0); s = np.linspace(0, 2 * np.pi, 9); lk = tube(np.stack([pitch * .34 * np.cos(s), 0 * s, pitch * .72 * np.sign(np.sin(s)) * np.abs(np.sin(s)) ** .8], 1), r, 3, m, closed=True, caps=False); return merge([aim(lk.copy().rot("z", 90 * (i % 2)), P[i], d[i], (0, 1, .02) if abs(unit(d[i])[2]) > .9 else (0, 0, 1)) for i in range(n)])


def _cloth(V, u, v, name="awning"):
    """grid of points with a picture of the fair sheet on both sides"""
    u0, v0, u1, v1 = FR[name]; U = np.stack([u0 + (u1 - u0) * (.012 + .976 * u), v0 + (v1 - v0) * (.02 + .96 * v)], -1); return Geo(V, grid_faces(*V.shape[:2]), U, "fair_leaf", 70)
O["booth_door"] = A(-.36, .565, .06)
def booth():
    """ticket booth 1.35 x 1.15 m, 3.0 m with its striped roof. dict booth, booth_door, bulbs"""
    r = RN(6); g = [bx(1.42, 1.22, .10, "pw_b", .006, "x").mv(0, 0, .03)]; W, D, H = .66, .56, 2.12; c2 = ("pw_r", "pw_w"); n = 10; w = 2 * W / n
    for i in range(n):
        x = -W + w * (i + .5); m = c2[i % 2]
        if abs(x) < .46: g += [plank([x, -D, .08], [x, -D, 1.02], w - .004, .022, m, nrm=(0, -1, 0)), plank([x, -D, 1.80 + .13 * (1 - (x / .46) ** 2) * 0], [x, -D, H], w - .004, .022, m, nrm=(0, -1, 0))]
        else: g.append(plank([x, -D, .08], [x, -D, H], w - .004, .022, m, nrm=(0, -1, 0)))
        if x > .36 or x < -.36: g.append(plank([x, D, .08], [x, D, H], w - .004, .022, m, nrm=(0, 1, 0)))
        else: g.append(plank([x, D, 1.98], [x, D, H], w - .004, .022, m, nrm=(0, 1, 0)))
    n2 = 8; w2 = 2 * D / n2; g += [plank([s_ * W, -D + w2 * (i + .5), .08], [s_ * W, -D + w2 * (i + .5), H], w2 - .004, .022, c2[(i + (s_ > 0)) % 2], nrm=(s_, 0, 0)) for i in range(n2) for s_ in (-1, 1)]
    g += [bx(.07, .07, H, "pw_b", .008).mv(a * W, b * D, H / 2 + .06) for a in (-1, 1) for b in (-1, 1)]; g += [bar([-W - .05, b * (D + .012), H + .03], [W + .05, b * (D + .012), H + .03], .05, .10, "pw_b") for b in (-1, 1)] + [bar([a * (W + .012), -D - .05, H + .03], [a * (W + .012), D + .05, H + .03], .05, .10, "pw_b") for a in (-1, 1)]
    # counter, window frame, grille
    g += [bx(1.10, .34, .035, "pw_g", .010, "x").mv(0, -D - .06, 1.035), bar([-.40, -D - .02, .74], [-.40, -D - .20, 1.01], .04, .03, "pw_g"), bar([.40, -D - .02, .74], [.40, -D - .20, 1.01], .04, .03, "pw_g")] + [bx(.05, .05, .78, "pw_y", .006).mv(s_ * .485, -D - .012, 1.42) for s_ in (-1, 1)] + [bx(1.02, .05, .05, "pw_y", .006, "x").mv(0, -D - .012, 1.80)]
    for i in range(9): x = -.40 + .10 * i; z0 = 1.055 if abs(x) > .13 else 1.055 + np.sqrt(max(.155 ** 2 - x * x, 0)); g.append(tb([[x, -D, z0], [x, -D, 1.79]], .0055, "brass", 6))
    a = np.linspace(0, np.pi, 11); g += [tb(np.stack([.155 * np.cos(a), 0 * a - D, 1.055 + .155 * np.sin(a)], 1), .007, "brass", 7), tb([[-.46, -D, 1.42], [.46, -D, 1.42]], .0055, "brass", 6)]
    g += [up(pic("booth", 1.22, .237, 4, 2)).mv(0, -D - .062, 1.965), bx(1.26, .022, .275, "pw_b", .004, "x").mv(0, -D - .046, 1.965), pic("price", .52, .373).rot("x", 90).rot("z", -90).mv(-W - .030, -.02, 1.38), bx(.018, .55, .40, "pw_w", .003, "y").mv(-W - .020, -.02, 1.38)]
    # striped roof with a scalloped edge; it sags, one corner is torn
    na = 41; E = [(-W - .10, -D - .30), (W + .10, -D - .30), (W + .10, D + .10), (-W - .10, D + .10), (-W - .10, -D - .30)]; L = np.r_[0, np.cumsum([np.hypot(E[i + 1][0] - E[i][0], E[i + 1][1] - E[i][1]) for i in range(4)])]; q = np.linspace(0, L[-1], 4 * 24 + 1); px = np.interp(q, L, [e[0] for e in E]); py = np.interp(q, L, [e[1] for e in E]); tp = A(0, -.08, 2.92); ks = np.array([0, .25, .5, .75, .93]); V = np.array([[[tp[0] + (x - tp[0]) * (.03 + .97 * k), tp[1] + (y_ - tp[1]) * (.03 + .97 * k), 2.92 - .70 * k ** .82 - .035 * np.sin(np.pi * k) * (1 + .6 * np.sin(l * 2.4))] for k in np.linspace(0, 1, 8)] for x, y_, l in zip(px, py, q)]); u = (q / L[-1] * 3) % 1.0; u = np.where((np.arange(len(q)) % 32 == 0) & (np.arange(len(q)) > 0), 1., u); parts = []
    for b_ in range(3): i0, i1 = 32 * b_, 32 * (b_ + 1) + 1; uu = np.repeat(np.linspace(0, 1, 33)[:, None], 8, 1); vv = np.repeat(np.linspace(1, 0, 8)[None], 33, 0); parts.append(_cloth(V[i0:i1], uu, vv))
    zb = V[:, -1, 2]; sc_ = np.abs(np.sin(q / L[-1] * np.pi * 24)); dr = .10 + .075 * sc_; torn = np.exp(-((q - L[-1] * .27) / .16) ** 2); Vs = np.stack([np.stack([px * (1 + .012 * k), py * (1 + .012 * k), zb - dr * k * (1 - .8 * torn)], 1) for k in (0, .5, 1.)], 1)
    for b_ in range(3): i0, i1 = 32 * b_, 32 * (b_ + 1) + 1; uu = np.repeat(np.linspace(0, 1, 33)[:, None], 3, 1); vv = np.repeat(np.array([.3, .15, 0])[None], 33, 0); parts.append(_cloth(Vs[i0:i1], uu, vv))
    g += parts; g += [lathe([[0, 2.90], [.05, 2.91], [.03, 2.95], [.055, 3.01], [.045, 3.05], [.012, 3.08], [.010, 3.20], [0, 3.21]], 14, "brass").mv(tp[0], tp[1], 0)]
    # inside
    g += [bx(1.2, .30, .03, "planks", .004, "x").mv(0, -.36, .98), lathe([[0, 0], [.16, 0], [.17, .015], [.16, .03], [0, .032]], 18, "oak_dark").mv(.12, .16, .60)] + [tb([[.12 + .07 * np.cos(t), .16 + .07 * np.sin(t), .60], [.12 + .16 * np.cos(t), .16 + .16 * np.sin(t), .08]], .014, "oak_dark", 7) for t in (.6, 2.2, 3.7, 5.3)]; g += [SM.sw(lathe([[.012, 0], [.052, 0], [.052, .026], [.012, .026]], 20, "smalls"), "card").rot("x", 90).mv(-.26, -.40, 1.05), SM.sw(bx(.24, .17, .10, "smalls", .006), "en_g").mv(.32, -.36, 1.047)]
    sk, gl = bulb([0, -.10, 2.06], [0, 0, -1], "fbulb_w", .028); g += [sk, tb([[0, -.10, 2.07], [0, -.10, 2.30]], .003, "iron", 4)]; gs = [gl]
    for i in range(11): x = -.62 + .124 * i; k = r.random(); a_, b_ = bulb([x, -D - .075, 2.125], [0, -1, -.3], BULB[(i * 2) % 5] if k > .2 else "fbulb_d", .018); g.append(a_); gs.append(b_) if k > .06 else None
    dl = merge([plank([.045 + .118 * i, 0, 0], [.045 + .118 * i, 0, 1.90], .114, .022, c2[i % 2], nrm=(0, 1, 0)) for i in range(6)] + [plank([.02, -.02, z], [.69, -.02, z], .09, .020, "pw_b", nrm=(0, 1, 0)) for z in (.25, 1.62)] + [bar([.05, -.02, .30], [.66, -.02, 1.56], .08, .018, "pw_b"), lathe([[0, 0], [.022, 0], [.024, .012], [.018, .034], [0, .040]], 12, "brass").rot("x", -90).mv(.64, .014, .98)]).mv(*O["booth_door"]); return dict(booth=merge(g), booth_door=dl, bulbs=merge(gs))


def speaker(h=3.6):
    """two horns on a crooked wooden pole; the music comes from here"""
    g = [tb(catmull([[0, 0, -.2], [.012, .0, h * .25], [.022, .012, h * .5], [.010, .030, h * .75], [.0, .04, h]], 3), list(np.linspace(.072, .052, 13)), "wood_raw", 12), lathe([[.056, 0], [.058, .010], [.030, .035], [0, .040]], 12, "iron").mv(0, .04, h - .005)]
    for a, z, t in ((-35, h - .22, 12), (150, h - .52, 8)): hn = merge([lathe([[.028, 0], [.034, .06], [.055, .16], [.100, .27], [.165, .345], [.215, .372], [.222, .380], [.214, .384], [.160, .352], [.096, .278], [.048, .165], [.026, .06], [.0, .05]], 26, "pl_w"), lathe([[0, -.10], [.055, -.095], [.062, -.06], [.062, -.01], [.040, .01], [.028, .012]], 16, "pl_g"), lathe([[0, .20], [.030, .205], [.040, .24], [.030, .28], [0, .30]], 12, "iron")]); g.append(aim(hn, [.10 * np.sin(np.radians(-a)), .02 + .10 * np.cos(np.radians(a)), z], [np.sin(np.radians(-a)), np.cos(np.radians(a)), -np.sin(np.radians(t))])); g.append(bar([0, .02, z], [.12 * np.sin(np.radians(-a)), .02 + .12 * np.cos(np.radians(a)), z], .04, .03, "iron"))
    g += [bx(.20, .13, .28, "pl_g", .010).mv(0, -.12, 1.45), tb(catmull([[.03, -.10, 1.60], [.05, -.02, 2.2], [.04, .0, 2.9], [.03, .02, h - .3]], 6), .007, "iron", 5)]; return merge(g)


def lamp(h=3.7, m="lamp4", lean=0.):
    """old park lamp with an enamel hat -> (pole, bulb)"""
    g = [lathe([[0, -.1], [.125, -.1], [.130, .04], [.115, .07], [.120, .12], [.085, .20], [.062, .42], [.055, .62], [.068, .66], [.055, .70], [.040, .80], [.036, h - .55], [.048, h - .52], [.040, h - .48]], 18, "pl_g")] + [tb(catmull([[0, 0, h - .5], [0, 0, h - .1], [0, -.10, h + .10], [0, -.36, h + .15], [0, -.55, h + .04]], 6), .020, "pl_g", 9), tb(catmull([[0, -.02, h - .28], [0, -.16, h - .18], [0, -.28, h + .0], [0, -.34, h + .13]], 5), .010, "pl_g", 7)]
    hat = lathe([[.030, .10], [.034, .05], [.060, .035], [.135, .0], [.205, -.055], [.215, -.075], [.208, -.076], [.130, -.012], [.055, .022], [0, .026]][::-1], 26, "enamel_g").mv(0, -.55, h - .02); g.append(hat.flip() if (lambda q: (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2]).max() < 0)(hat.V[hat.F]) else hat); return merge(g).rot("y", lean), lathe([[0, -.115], [.028, -.105], [.038, -.075], [.034, -.045], [.018, -.012], [.016, .02]], 14, m).mv(0, -.55, h - .02).rot("y", lean)


def board(n="rules", w=.86, h=None, z=.95, lean=2.):
    """painted board on two posts, its lower edge at z"""
    h = h or pic_h(n, w); nb = max(2, round(h / .16)); g = [up(pic(n, w, h, 3, 3)).mv(0, -.014, z + h / 2), *[plank([-w / 2 - .005, .001, z + h * (i + .5) / nb], [w / 2 + .005, .001, z + h * (i + .5) / nb], h / nb - .003, .024, "wood_raw", nrm=(0, 1, 0)) for i in range(nb)], *[bx(.07, .020, h - .04, "wood_raw", .003).mv(q * w * .30, .022, z + h / 2) for q in (-1, 1)]]; g += [bx(.075, .075, z + h + .22, "pw_g", .010).mv(s_ * (w / 2 + .03), .035, (z + h + .22) / 2 - .10) for s_ in (-1, 1)]; g += [lathe([[.050, 0], [.052, .014], [.0, .060]], 4, "iron").rot("z", 45).mv(s_ * (w / 2 + .03), .035, z + h + .12) for s_ in (-1, 1)] + [bolt([s_ * (w / 2 - .035), -.016, z + q], [0, -1, 0], .008, .006) for s_ in (-1, 1) for q in (.04, h - .04)]; return merge(g).rot("y", lean)
def arrows(order=((0, 25, 2.02), (1, 160, 1.84), (2, -40, 1.66), (3, 95, 1.44), (4, -120, 1.20)), h=2.35):
    """finger post: five boards, each its own way; GHAR hangs from one nail"""
    g = [bx(.085, .085, h + .2, "pw_w", .010).mv(0, 0, h / 2 - .1), lathe([[.062, 0], [.064, .016], [0, .09]], 4, "iron").rot("z", 45).mv(0, 0, h), lump(.18, .07, 3)]
    for i, a, z in order:
        w, hh = .66, .150; q = up(pic(f"arrow{i}", w, hh, 6, 2)); x = q.V[:, 0].copy(); k = np.clip((x - w * .36) / (w * .14), 0, 1); q.V[:, 2] *= 1 - k * .96; b = q.copy().mat("pw_w").flip(); b.UV = b.UV * 4; b.V[:, 1] += .022; bq = [q, b]; o = [(-w / 2, -hh / 2), (w * .36, -hh / 2), (w / 2, 0), (w * .36, hh / 2), (-w / 2, hh / 2)]
        for (x0, z0), (x1, z1) in zip(o, o[1:] + o[:1]): bq.append(quad([x0, 0, z0], [x0, .022, z0], [x1, .022, z1], [x1, 0, z1], "pw_w").flip())
        e = merge(bq).mv(w / 2 - .07, -.066, 0); e.V[:, 2] += 0; e = e.rot("y", 34 if i == 3 else RN(i).normal(0, 2.5)); g.append(merge([e, bolt([0, -.068, 0], [0, -1, 0], .010, .008)]).rot("z", a).mv(0, 0, z))
    return merge(g)


def swan():
    """swan boat for two, 2.3 m long, looks towards -y; lies in the mud"""
    def f(G):
        S_ = np.stack([np.abs(G[..., 0]), G[..., 1], G[..., 2]], -1); d = ball(G, (0, .10, .42), .62, (.92, 1.62, .66)); d = np.maximum(d, -ball(G, (0, .16, .86), .56, (.90, 1.35, .82))); d = smin(d, cone(G, (0, .85, .52), (0, 1.22, .86), .20, .03), .10); w = ball(S_, (.555, .22, .60), .40, (.16, 1.45, .62)) + .010 * np.sin(G[..., 1] * 26 + G[..., 2] * 13); d = smin(d, w, .04)
        d = smin(d, pipe(G, catmull([[0, -.68, .50], [0, -.98, .74], [0, -1.06, 1.10], [0, -.90, 1.42], [0, -.84, 1.68], [0, -.97, 1.86]], 4), np.interp(np.linspace(0, 1, 21), [0, .3, .7, 1], [.21, .135, .088, .085])), .10); d = smin(d, ball(G, (0, -1.03, 1.875), .108, (.86, 1.15, .90)), .03); d = smin(d, cone(G, (0, -1.13, 1.855), (0, -1.36, 1.775), .052, .026), .015); return smin(d, ball(G, (0, -1.165, 1.905), .026), .02)
    b = surf(f, (-.80, -1.50, -.06), (.80, 1.34, 2.06), .030, "con_w", 8500); b = cut(b, lambda c: np.maximum.reduce([c[:, 1] + 1.118 + .25 * (1.86 - c[:, 2]) * 0, 1.70 - c[:, 2]]), "con_y"); b = cut(b, lambda c: ball(c, (0, .16, .86), .56, (.90, 1.35, .82)) - .018, "con_b"); g = [b] + [stick(f, (s_ * .5, -1.055, 1.905), (0, s_, 0), (0, 0, 1), .125, .072, "eye", (7, 5), .004) for s_ in (-1, 1)]
    for s_ in (-1, 1): g += [plank([s_ * .06, .34, .42], [s_ * .40, .34, .42], .34, .030, "pw_b", nrm=(0, 0, 1)), plank([s_ * .06, .53, .66], [s_ * .40, .53, .66], .40, .026, "pw_b", nrm=(0, -1, .22)), tb([[s_ * .10, -.32, .42], [s_ * .32, -.32, .42]], .012, "iron", 7), bx(.10, .06, .022, "tyre", .004, "x").mv(s_ * .26, -.38, .46)]
    a = np.linspace(0, 2 * np.pi, 19); g += [tb([[0, -.10, .36], [0, -.16, .92]], .014, "iron", 8), aim(tube(np.stack([.12 * np.cos(a), .12 * np.sin(a), 0 * a], 1), .010, 7, "iron", closed=True, caps=False), [0, -.16, .92], [0, .45, .9])]; return merge(g)


def lotus(P, seed=0):
    """dead lotus: bent stalks with seed heads, dry leaves like torn umbrellas"""
    r = RN(seed); g = []
    for x, y, z in np.asarray(P, float):
        h = r.uniform(.35, .95); d = r.normal(0, .22, 2) * h; k = r.random(); pt = catmull([[x, y, z - .05], [x + d[0] * .2, y + d[1] * .2, z + h * .45], [x + d[0] * .6, y + d[1] * .6, z + h * .85], [x + d[0] * 1.3, y + d[1] * 1.3, z + h * (1. if k > .5 else .82)]], 4); g.append(off(tube(pt, np.linspace(.0075, .0045, len(pt)), 5, "oak_floor"))); e = pt[-1]; dr = unit(pt[-1] - pt[-3])
        if k < .55: g.append(aim(off(lathe([[.006, 0], [.016, .018], [.036, .042], [.040, .050], [.034, .054], [0, .050]], 11, "bark")), e, dr if k > .28 else [dr[0], dr[1], -.8]))
        else:
            a = np.linspace(0, 2 * np.pi, 15); R_ = r.uniform(.11, .20); V = np.array([[[q * R_ * np.cos(t) * (1 + .15 * np.sin(5 * t + x)), q * R_ * np.sin(t) * (1 + .15 * np.sin(5 * t + x)), -.62 * R_ * q ** 1.6 + .20 * R_ * np.sin(7 * t + y * 9) * q] for t in a] for q in (0, .45, .8, 1.)]); f_ = aim(Geo(V, grid_faces(4, 15), V[..., :2] / .5, "leaves", 80), e, [dr[0], dr[1], .9]); g += [f_, f_.copy().flip()]
    return merge(g)


def foundation(R=3.25, seed=7):
    """round slab where the merry-go-round stood: torn bolts, rail, cables, a hole in the middle. The slab is cracked, z 0 .. .20"""
    r = RN(seed); a = np.linspace(0, 2 * np.pi, 73); e = 1 + .012 * np.sin(5 * a + 1) + .02 * N.fbm2(np.cos(a) * 3, np.sin(a) * 3, seed, 1, 3); e[-1] = e[0]; bite = 1 - .16 * np.exp(-((a - 2.2) / .16) ** 2) - .10 * np.exp(-((a - 4.6) / .10) ** 2); rr = np.array([.42, 1.0, 1.7, 2.3, 2.8, 3.1, 3.22, 3.25, 3.27]) / 3.25 * R; zz = np.array([.20, .20, .20, .20, .20, .20, .195, .17, -.15]); V = np.array([[[q * (e[i] * bite[i] if q > .8 * R else 1) * np.cos(t), q * (e[i] * bite[i] if q > .8 * R else 1) * np.sin(t), z + (.012 * N.fbm2(np.array([q * np.cos(t)]), np.array([q * np.sin(t)]), seed + 1, .9, 3)[0] if z > .19 else 0)] for q, z in zip(rr, zz)] for i, t in enumerate(a)]); V[-1] = V[0]; top_ = Geo(V[:, :8], grid_faces(73, 8), V[:, :8, :2] / TILE["cslab"], "cslab", 45); w = top_.V[top_.F]; top_ = top_ if np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])[:, 2].sum() > 0 else top_.flip(); sd = np.stack([V[:, 7], (V[:, 7] + V[:, 8]) / 2, V[:, 8]], 1); sd = Geo(sd, grid_faces(73, 3), np.stack([np.repeat((a * R)[:, None], 3, 1), sd[..., 2]], -1) / TILE["cslab"], "cslab", 45); w = sd.V[sd.F]; k_ = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); sd = sd if (k_[:, :2] * w.mean(1)[:, :2]).sum() > 0 else sd.flip(); g = [top_, sd]; s_ = slice(None)
    g += [Geo(*(lambda q: (q[0], q[1], q[2] / .6))(_ring([(.42, .20), (.40, .20), (.40, -.25)], 28)), "iron", 40), lathe([[0, -.24], [.41, -.24]], 28, "black")]; g[-2].flip()
    g += [Geo(*(lambda q: (q[0], q[1], q[2] / .6))(_ring([(2.32, .20), (2.32, .245), (2.36, .245), (2.36, .20)], 72)), "iron", 30)]
    for i in range(12):
        t = i * np.pi / 6 + .1; x, y = .62 * np.cos(t), .62 * np.sin(t); b = r.random() < .5; g += [tb([[x, y, .18], [x, y, .27], [x + (r.normal(0, .05) if b else 0), y + (r.normal(0, .05) if b else 0), .34]], .014, "iron", 8), aim(lathe([[0, 0], [.034, 0], [.034, .010], [0, .012]], 12, "iron"), [x, y, .205], [0, 0, 1])]
    for i in range(5): t = r.uniform(0, 6.28); p0 = A(.36 * np.cos(t), .36 * np.sin(t), .05); p = catmull([p0, [.50 * np.cos(t), .50 * np.sin(t), .30], [1.0 * np.cos(t + .2), 1.0 * np.sin(t + .2), .225], [1.7 * np.cos(t + r.normal(0, .3)), 1.7 * np.sin(t + r.normal(0, .3)), .218], [2.0 * np.cos(t + r.normal(0, .5)), 2.0 * np.sin(t + r.normal(0, .5)), .26]], 6); g.append(tube(p, .013, 7, "tyre")); d = unit(p[-1] - p[-2]); g += [tb([p[-1], p[-1] + d * .05 + r.normal(0, .03, 3)], .0022, "brass", 3) for _ in range(5)]
    for i in range(4): t = r.uniform(0, 6.28); q = r.uniform(1.0, 2.6); g.append(bx(.14, r.uniform(.5, 1.3), .030, ("pw_r", "pw_y", "pw_w")[i % 3], .004, "y").rot("x", r.uniform(-3, 3)).rot("z", r.uniform(0, 180)).mv(q * np.cos(t), q * np.sin(t), .222))
    return merge(g)


# ---- what else stands about ---------------------------------------------------------------------------------------------------------------------------------
def penguin(seed=0):
    """USE ME: litter bin of painted fibreglass, 1.05 m, looks towards -y with its beak wide open"""
    mouth = lambda G: ball(G, (0, -.21, .770), .108, (1.0, 1.75, .50))
    def f(G):
        S_ = np.stack([np.abs(G[..., 0]), G[..., 1], G[..., 2]], -1); d = ball(G, (0, .02, .43), .285, (1, .95, 1.24)); d = smin(d, ball(G, (0, .01, .815), .215, (1, .98, .98)), .09); d = smin(d, ball(G, (0, -.235, .842), .112, (1.0, 1.05, .33)), .022); d = smin(d, ball(G, (0, -.225, .698), .102, (1.0, 1.0, .28)), .022); d = np.maximum(d, -mouth(G))
        d = smin(d, ball(S_, (.292, .03, .47), .175, (.20, .52, 1.12)), .018); d = smin(d, ball(S_, (.125, -.225, .070), .105, (.86, 1.25, .36)), .018); return smin(d, cone(G, (0, .24, .16), (0, .38, .10), .07, .02), .04)
    b = surf(f, (-.36, -.40, .0), (.36, .42, 1.06), .0165, "pl_b", 5200); b = cut(b, lambda c: np.maximum(c[:, 1] + .02 - .5 * np.maximum(0, .2 - np.abs(c[:, 0])), (c[:, 0] / .205) ** 2 + ((c[:, 2] - .42) / .345) ** 2 - 1), "pl_w"); b = cut(b, lambda c: np.maximum(c[:, 1] + .02, np.minimum(((np.abs(c[:, 0]) - .080) / .085) ** 2 + ((c[:, 2] - .905) / .085) ** 2 - 1, 9)), "pl_w")
    b = cut(b, lambda c: np.maximum(np.minimum(np.abs(c[:, 2] - .842) - .045, np.abs(c[:, 2] - .698) - .036), c[:, 1] + .185 + .02 * np.cos(c[:, 0] * 12)), "pl_y"); b = cut(b, lambda c: np.minimum(.112 - 9 * (c[:, 1] < -.05) + 9 * (c[:, 2] > .112), c[:, 2] - .112 + 9 * (c[:, 1] > -.06)), "pl_y"); b = cut(b, lambda c: mouth(c) - .004, "black"); r = RN(seed)
    return merge([b, lathe([[0, 0], [.34, 0], [.33, .045], [0, .05]], 24, "cslab"), stick(f, (0, -.60, .425), (1, 0, 0), (0, 0, 1), .30, .30, "useme", (11, 11), .004, WA, "wallart")] + [stick(f, (q * .083, -.60, .912), (1, 0, 0), (0, 0, 1), .118 * q, .070, "eye", (7, 5), .003) if q > 0 else stick(f, (-.083, -.60, .912), (1, 0, 0), (0, 0, 1), .118, .070, "eye", (7, 5), .003) for q in (-1, 1)])


def pump():
    """hand pump on its slab, 1.6 x 1.6 m; spout and drain towards -y, the handle goes back (+y)"""
    g = [fine(bx(1.62, 1.62, .16, "cslab", .015), .5).mv(0, 0, .02)] + [bx(a, b, .07, "cslab", .012, g_).mv(x, y, .125) for a, b, x, y, g_ in ((1.62, .10, 0, .76, "x"), (.10, 1.44, .76, 0, "y"), (.10, 1.44, -.76, 0, "y"), (.66, .10, -.48, -.76, "x"), (.66, .10, .48, -.76, "x"))]
    g += [lathe([[.125, .10], [.125, .118], [.088, .122], [.082, .135], [.080, .56], [.092, .57], [.150, .575], [.150, .600], [.086, .604], [.086, .66], [.115, .68], [.115, .94], [.092, .96], [.150, .965], [.150, .990], [.08, .994]], 22, "pl_b")] + [bolt([.130 * np.cos(t), .130 * np.sin(t), z], [0, 0, 1], .009, .010) for z in (.600, .990) for t in np.arange(6) * np.pi / 3]
    g += [bx(.17, .34, .26, "pl_b", .010).mv(0, .03, 1.115), bx(.19, .36, .012, "pl_b", .003).mv(0, .03, 1.25), bx(.11, .012, .15, "pl_b", .003).mv(0, -.146, 1.12)] + [bolt([sx * .045, -.152, z], [0, -1, 0], .006, .006) for sx in (-1, 1) for z in (1.06, 1.18)] + [tb([[-.105, .165, 1.14], [.105, .165, 1.14]], .020, "iron", 10)]
    g += [tb(catmull([[0, -.09, .82], [0, -.24, .835], [0, -.34, .80], [0, -.385, .72], [0, -.39, .67]], 5), .032, "pl_b", 12, False), lathe([[.034, 0], [.040, .004], [.040, .022], [.034, .026]], 14, "iron").mv(0, -.39, .665)]; h = catmull([[0, .03, 1.135], [0, .30, 1.125], [0, .80, 1.00], [0, 1.22, .74]], 6); g += [tb(h, .017, "pl_r", 9), lathe([[0, 0], [.028, .004], [.030, .05], [.022, .10], [0, .105]], 12, "iron").rot("x", 122).mv(0, 1.21, .76)]
    r = RN(4); g += [lump(.13, .05, 5, "mrock" if False else "cslab").mv(-.55, -.58, .09)]; g += [bar([-.28, .86, -.1], [-.28, .86, 1.50], .05, .05, "pw_w"), bar([.28, .86, -.1], [.28, .86, 1.50], .05, .05, "pw_w"), bx(.74, .022, .38, "pw_b", .004, "x").mv(0, .825, 1.36), up(wart("paani", .72, .36, 4, 3)).mv(0, .8135, 1.36)]
    return merge(g)


def _wheel(R=.29, w=.030, spokes=22):
    a = np.linspace(0, 2 * np.pi, 29); g = [tube(np.stack([0 * a, R * np.cos(a), R * np.sin(a)], 1), w / 2, 7, "tyre", caps=False), tube(np.stack([0 * a, (R - .022) * np.cos(a), (R - .022) * np.sin(a)], 1), .009, 5, "iron", caps=False), tube([[-.05, 0, 0], [.05, 0, 0]], .017, 10, "iron")]
    for i in range(spokes): t = i * 2 * np.pi / spokes; q = .5 if i % 2 else -.5; g.append(tube([[(-1) ** i * .025, .014 * np.cos(t + q), .014 * np.sin(t + q)], [0, (R - .025) * np.cos(t), (R - .025) * np.sin(t)]], .0014, 3, "iron", caps=False))
    return merge(g)


def kulfi_cart():
    """the ice man's push cart: 1.2 m box, bicycle wheels, torn umbrella 2.4 m high; painted sides look towards -y and +y, handle at -x"""
    r = RN(9); W, D, z0, z1 = .58, .33, .40, .92; g = [bx(2 * W, 2 * D, z1 - z0, "pl_y", .006, "x").mv(0, 0, (z0 + z1) / 2), bx(2 * W + .05, 2 * D + .05, .028, "chute", .006).mv(0, 0, z1 + .012), bx(2 * W + .02, 2 * D + .02, .05, "pl_r", .004, "x").mv(0, 0, z0)]
    for s in (-1, 1): p = up(wart("kulfi", 1.02, .47, 8, 4)); p = p if s < 0 else p.rot("z", 180); g.append(p.mv(0, s * (D + .0035), (z0 + z1) / 2 + .005)); g += [bar([s * W, q * D, z0], [s * W, q * D, z1], .035, .035, "iron") for q in (-1, 1)]
    for x in (-.24, .20): g += [lathe([[.155, 0], [.165, .004], [.165, .030], [.150, .036], [.150, .030]], 26, "iron").mv(x, 0, z1 + .026), lathe([[.148, 0], [.148, .020], [.10, .034], [.024, .040], [.020, .062], [.034, .070], [.030, .084], [0, .088]], 26, "chute").mv(x + (.0 if x < 0 else .09), .0 if x < 0 else -.10, z1 + (.040 if x < 0 else .062)).rot("x", 0)]
    g += [tb([[W + .02, q * D, z1 + .025], [W + .02, q * D, z1 + .22]], .008, "iron", 6) for q in (-1, 1)] + [tb([[W + .02, -D, z1 + .22], [W + .02, D, z1 + .22]], .008, "iron", 6), bx(.13, .60, .012, "pw_w", .003, "y").mv(W - .04, 0, z1 + .125)] + [tb([[W - .10, q * D * .9, z1 + .03], [W - .10, q * D * .9, z1 + .125]], .006, "iron", 6) for q in (-1, 1)]
    for i, (y, c) in enumerate(((-.21, "lac_r"), (-.07, "pnt_y"), (.07, "bottle_g"), (.21, "lac_r"))): g.append((lambda b: SM.sw(b, c) if c != "bottle_g" else b)(lathe([[0, 0], [.036, 0], [.038, .01], [.038, .15], [.030, .185], [.014, .215], [.014, .25], [.018, .252], [.018, .266], [0, .268]], 14, "smalls" if c != "bottle_g" else c)).rot("x", 78 if i == 3 else 0).mv(W - .04, y + (.12 if i == 3 else 0), z1 + (.132 if i < 3 else .172)))
    g += [_wheel().mv(0, .0, 0).rot("z", 90).mv(.16, s * (D + .09), .29) for s in (-1, 1)] + [tb([[.16, -D - .14, .29], [.16, D + .14, .29]], .012, "iron", 8)] + [bar([.16, s * .24, .29], [.16, s * .24, z0], .05, .012, "iron") for s in (-1, 1)] + [_wheel(.13, .034, 8).rot("z", 90).mv(-.46, 0, .13), bar([-.46, .05, .13], [-.46, .05, z0], .035, .008, "iron"), bar([-.46, -.05, .13], [-.46, -.05, z0], .035, .008, "iron")]
    g += [tb(catmull([[-W, s * .27, .84], [-W - .16, s * .27, .90], [-W - .26, s * .26, .98]], 4), .013, "iron", 8) for s in (-1, 1)] + [tb([[-W - .26, -.30, .98], [-W - .26, .30, .98]], .015, "pl_r", 9)]; hb = SM.sw(lathe([[.0, .10], [.012, .098], [.030, .08], [.036, .03], [.050, 0], [.046, 0], [.030, .03], [0, .08]], 18, "smalls"), "brass"); g += [hb.mv(-W + .10, .22, z1 + .026), tb([[-W + .10, .22, z1 + .12], [-W + .10, .22, z1 + .20]], .010, "wood_raw", 7)]
    # umbrella: eight gores, one is gone, one hangs down; ribs and stretchers
    P0 = A(-.02, .0, z1); T = A(.06, .05, 2.42); g.append(tb([P0, T], .016, "pl_w", 9)); n = 8; R_ = .98; rb = []
    for i in range(n): t = i * np.pi / 4 + .2; rb.append([T + A(R_ * k * np.cos(t), R_ * k * np.sin(t), -.42 * k ** 1.7) for k in np.linspace(0, 1, 7)]); g.append(tb(rb[-1], .0032, "iron", 4)); q = T - A(0, 0, .42); g.append(tb([q + (P0 - T) * .0, rb[-1][3]], .0026, "iron", 3))
    for i in range(n):
        if i == 5: continue
        a, b = np.array(rb[i]), np.array(rb[(i + 1) % n]); v = np.linspace(0, 1, 6)[:, None, None]; S_ = a[None] * (1 - v) + b[None] * v; k = np.linspace(0, 1, 7)[None, :, None]; S_ = S_ - np.array([0, 0, 1.]) * (.10 * k * (4 * v * (1 - v))) - (S_ - T) * (.05 * 4 * v * (1 - v)) * k; val = np.concatenate([S_[:, -1:] + A(0, 0, -.12) + A(0, 0, .035) * np.cos(np.linspace(0, 1, 6) * 4 * np.pi)[:, None, None]], 1); S_ = np.concatenate([S_, val], 1)
        if i == 2: S_[3:, 4:] += (np.linspace(0, 1, 3)[:, None, None] * np.linspace(.4, 1, 4)[None, :, None]) * A(-.10, .06, -.55)
        u0, v0, u1, v1 = FR["awning"]; vv, kk = np.meshgrid(np.linspace(0, 1, 6), np.r_[np.linspace(0, .86, 7), 1], indexing="ij"); w = Geo(S_, grid_faces(6, 8), np.stack([u0 + (u1 - u0) * (.02 + .24 * ((i % 4) + vv * (.35 + .65 * kk))), v1 - (v1 - v0) * (.04 + .92 * kk)], -1), "fair_leaf", 70); q = w.V[w.F]; w = w if np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])[:, 2].sum() > 0 else w.flip(); g.append(w)
    g.append(lathe([[.0, -.02], [.03, -.012], [.022, .01], [.008, .05], [0, .07]], 12, "pl_r").mv(*T)); return merge(g)


def sun_gate(w=1.68, h=1.95):
    """one wing of the park gate: flat bars, a rising sun whose other half is on the other wing. Hinge at x = 0, front -y, the sun sits at x = w"""
    F = "pl_g"; top = lambda x: h - .22 + .22 * np.sin(np.clip(x / w, 0, 1) * np.pi / 2); c = A(w, 0, .20); g = [bar([.03, 0, .03], [.03, 0, h - .16], .055, .035, F), bar([w - .025, 0, .03], [w - .025, 0, h], .050, .035, F), bar([0, 0, .055], [w, 0, .055], .035, .050, F), tb([[x, 0, top(x)] for x in np.linspace(.02, w - .02, 15)], .020, F, 8)]
    a = np.linspace(np.pi / 2, np.pi, 15); arc = lambda R, m, r_: tb([c + A(R * np.cos(t), 0, R * np.sin(t)) for t in a], r_, m, 7); g += [arc(.34, "pl_r", .017), arc(.62, "pl_y", .012)]; f = 9
    disc = Geo(np.r_[[c + A(0, -.006, 0)], [c + A(.33 * np.cos(t), -.006, .33 * np.sin(t)) for t in a]], [[0, i + 1, i + 2] for i in range(14)], np.r_[[[0, 0]], np.stack([.33 * np.cos(a), .33 * np.sin(a)], 1)] + .3, "pl_r", 30); q = disc.V[disc.F[0]]; disc = disc if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0 else disc.flip(); g += [disc, disc.copy().flip().mv(0, .012, 0)]
    for i in range(f):
        t = np.pi / 2 + (i + .5) / f * np.pi / 2; d = A(np.cos(t), 0, np.sin(t)); k = np.linspace(.62, 2.6, 80); P_ = c + d * k[:, None]; ok = (P_[:, 0] > .055) & (P_[:, 2] < top(P_[:, 0]) - .015) & (P_[:, 2] > .08); e = k[ok].max() if ok.any() else .62; g.append(bar(c + d * .34, c + d * e, .024 if i % 2 else .040, .009, "pl_y" if i % 2 else "pl_w"))
    g += [tb([[.012, 0, z - .05], [.012, 0, z + .05]], .024, "iron", 9) for z in (.30, h - .42)] + [bx(.11, .05, .13, "iron", .004).mv(w - .07, 0, 1.02)]; return merge(g)


def balloon(c="lac_r", L=1.6, seed=0, tired=0.):
    """toy balloon on a string; hangs from its knot upwards. tired 0..1: lost its air"""
    r = RN(seed); k = 1 - .35 * tired; b = lathe([[0, 0], [.012, .006], [.007, .016], [.022, .030], [.062 * k, .085], [.108 * k, .165], [.126 * k, .235], [.118 * k, .30], [.080 * k, .352], [.035 * k, .378], [0, .384]], 22, "smalls"); b = SM.sw(b, c); b.crease = 180; s = catmull([[0, 0, 0], [r.normal(0, .03), r.normal(0, .03), -L * .33], [r.normal(0, .05), r.normal(0, .05), -L * .66], [r.normal(0, .03), r.normal(0, .03), -L]], 5); return merge([b, tube(s, .0014, 3, "linen", caps=False)])


# ---- lost things --------------------------------------------------------------------------------------------------------------------------------------------
def kite(tail=1.6, s=.52):
    """patang: paper, two sticks, a knotted tail; lies in the wall frame"""
    n = 9; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n), indexing="ij"); X = (u - v) * s * .70; Y = (u + v - 1) * s * .70; Z = .035 * np.cos(X * 5) + .012 * np.sin(Y * 14 + X * 9); g = [_cloth(np.stack([X, Y, Z], -1), u, v, "kite"), tube([[0, -s * .70, .03], [0, 0, .042], [0, s * .70, .03]], .0028, 5, "oak_floor")]; a = np.linspace(-1, 1, 9); g.append(tube(np.stack([a * s * .69, .10 - .16 * a * a, .035 * np.cos(a * 1.8) + .004], 1), .0024, 5, "oak_floor")); t = np.linspace(0, 1, 26); p = np.stack([.10 * np.sin(t * 9) * t, -s * .70 - tail * t, .03 + .05 * np.sin(t * 6)], 1); g.append(tube(p, .0016, 3, "sheet_w"))
    for i in range(4, 25, 4): q = p[i]; g.append(Geo([q + [-.05, .012, .004], q + [-.05, -.014, -.006], q, q + [.05, .014, .006], q + [.05, -.012, -.004]], [[0, 1, 2], [2, 4, 3], [0, 2, 1], [2, 3, 4]], [[.1, .1], [.1, .2], [.2, .15], [.3, .1], [.3, .2]], "silk_red", 90))
    return merge(g)
def paper_boat(s=.16):
    b = np.array([[-.5, 0, .30], [.5, 0, .30], [-.28, -.13, .0], [.28, -.13, .0], [.28, .13, 0], [-.28, .13, 0], [0, 0, .46], [-.24, -.10, .20], [.24, -.10, .20], [.24, .10, .20], [-.24, .10, .20], [0, -.06, .10], [0, .06, .10]]) * s; F = [[0, 2, 7], [2, 3, 8], [2, 8, 7], [3, 1, 8], [0, 10, 5], [5, 10, 9], [5, 9, 4], [4, 9, 1], [2, 5, 4], [2, 4, 3], [0, 5, 2], [1, 3, 4], [7, 8, 6], [9, 10, 6], [7, 6, 10], [8, 9, 6]]; F = F + [f[::-1] for f in F]; return SM.sw(Geo(b[np.array(F)].reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3), b[np.array(F)].reshape(-1, 3)[:, [0, 2]] / s * .8, "smalls", 20), "news")
def bat(): pr = np.array([(-.052, .0), (-.054, .10), (-.054, .42), (-.050, .50), (-.030, .555), (-.017, .585)]); g = [bx(.108, .036, .50, "oak_floor", .012).mv(0, 0, .25), lathe([[.052, 0], [.040, .03], [.018, .075], [.0155, .10]], 14, "oak_floor").sc(1, .62, 1).mv(0, 0, .495), SM.sw(tube([[0, 0, .57], [0, 0, .84]], [.0165, .0175], 11, "smalls"), "rubber")] + [lathe([[.0172, 0], [.0192, .003], [.0172, .006]], 11, "tyre").mv(0, 0, .60 + .018 * i) for i in range(12)]; g.append(Geo([[-.05, .018, .06], [.05, .018, .06], [0, .034, .30], [-.045, .018, .44], [.045, .018, .44]], [[0, 2, 1], [0, 3, 2], [1, 2, 4], [3, 4, 2]], [[0, 0], [.1, 0], [.05, .2], [0, .4], [.1, .4]], "oak_floor", 60)); return merge(g)
def ball_(r=.036, m="pl_r"): a = np.linspace(0, np.pi, 11); b = off(lathe(np.stack([r * np.sin(a), r - r * np.cos(a)], 1), 18, m)); t = np.linspace(0, 2 * np.pi, 33); return merge([b, tube(np.stack([r * 1.005 * np.cos(t), .0016 * np.sign(np.sin(t * 16)), r + r * 1.005 * np.sin(t)], 1), .0012, 3, "sheet_w", closed=False, caps=False)])
def marbles(seed=0, n=7):
    r = RN(seed); g = []
    for i in range(n): q = r.uniform(.007, .011); a = np.linspace(0, np.pi, 7); g.append(SM.sw(lathe(np.stack([q * np.sin(a), q - q * np.cos(a)], 1), 10, "smalls"), ("pnt_b", "pnt_r", "pnt_y", "en_g", "en_w")[i % 5]).mv(*r.normal(0, .07, 2), 0))
    return merge(g)
def tyres(n=6, step=.62, seed=0):
    """painted tyres stuck half into the ground, in a row along x"""
    r = RN(seed); c = ("con_p", "con_w", "con_b", "con_y"); return merge([tyre(r.uniform(.29, .34), .18, c[i % 4], 32, True).rot("y", 90 + r.normal(0, 5)).rot("z", 90 + r.normal(0, 7)).mv(step * (i - (n - 1) / 2), r.normal(0, .03), r.uniform(-.06, .03)) for i in range(n)])


def on4(g):
    """bulbs of the high striker and the booth hang on their own switch (light group 4)"""
    g.M = np.array([m + "4" if m.startswith("fbulb_") and m != "fbulb_d" else m for m in g.M], dtype=object); return g


def _show(f): q = f(); q = q[0] if isinstance(q, tuple) else q; return merge([v for v in q.values()]) if isinstance(q, dict) else q
SHEET = dict(penguin=penguin, pump=pump, cart=kulfi_cart, sun=sun_gate, balloon=balloon, slide=slide, dome=dome, rocket=rocket, monkey=monkey, seesaw=lambda: _show(seesaw), ghoda=lambda: rider("ghoda"), batakh=lambda: rider("batakh"), machhli=lambda: rider("machhli"), chakkar=lambda: _show(chakkar), bench=lambda: bench(0, 0), bench_b=lambda: bench(1, 1), swings=lambda: _show(swingset), tyre_swing=tyre_swing, sandpit=sandpit, pipes=pipes, haathi=haathi, teddy=teddy, striker=lambda: _show(striker), booth=lambda: _show(booth), mallet=mallet, bulbs=lambda: merge(list(bulbs((-1.6, 0, 2), (1.6, 0, 2), .35, 14))), speaker=speaker, lamp=lambda: merge(list(lamp())), rules=lambda: board('rules'), pond=lambda: board('pond', .70, None, .80, -4), arrows=arrows, swan=swan, lotus=lambda: lotus(np.c_[RN(1).uniform(-.5, .5, (12, 2)), np.zeros(12)]), foundation=foundation, kite=kite, boat=paper_boat, bat=bat, ball=ball_, marbles=marbles, tyres=tyres)
