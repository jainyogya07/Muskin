"""python car.py highway_car|carin OUTDIR [--quick]   Muskin's small hatchback, right-hand drive. Built with the front to +y and the origin on the ground under its middle, then parked on the road
at the house: middle (-9.5, -29.3), nose to the east (+x). highway_car = outside (groups like outside.py). carin = inside: 0 dome lamp, 1 sky, 2 dashboard glow, 3 lightning, 4 light of the house."""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from room import *
import outside as O, house as H
import bpy  # brings mathutils
CX, CY, CZ = -9.5, -29.3, O.GARDEN
put = lambda g: g.rot("z", -90).mv(CX, CY, CZ)
def P_(x, y, z): return [CX + y, CY - x, CZ + z]                               # one point of the car in house numbers
half = lambda K: np.array(K + [(-x, y) for x, y in K[-2:0:-1]], float)
B0 = half([(0, 1.86), (.45, 1.83), (.72, 1.66), (.80, 1.30), (.822, .5), (.825, -.4), (.818, -1.15), (.78, -1.62), (.45, -1.83), (0, -1.85)])
G0 = half([(0, 1.06), (.35, 1.03), (.655, .90), (.735, .70), (.755, .2), (.75, -.6), (.735, -1.30), (.685, -1.64), (.36, -1.75), (0, -1.77)])
G1 = half([(0, .30), (.28, .285), (.50, .215), (.553, .08), (.575, -.15), (.57, -.55), (.556, -1.02), (.51, -1.21), (.29, -1.28), (0, -1.295)])
YB_, ZB_ = [-1.9, -1.5, 0, .7, 1.06, 1.45, 1.70, 1.86], [.985, .995, .955, .945, .955, .875, .80, .735]
belt = lambda y: np.interp(y, YB_, ZB_)


def cv(K, t):
    """closed Catmull-Rom through 18 keys, t in keys"""
    t = np.asarray(t, float) % 18; i = np.floor(t).astype(int); f = (t - i)[..., None]; a, b, c, d = K[(i - 1) % 18], K[i % 18], K[(i + 1) % 18], K[(i + 2) % 18]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def out2(K, t): e = .01; d = cv(K, t + e) - cv(K, t - e); d /= np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9; return np.stack([-d[..., 1], d[..., 0]], -1)


T_ = np.linspace(0, 18, 1801); S_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cv(B0, T_), axis=0), axis=1))]; t_of = lambda s: np.interp(np.asarray(s) % S_[-1], S_, T_)


def body(s, z, off=0.0):
    """lower body, s = metres round the car from the nose (clockwise seen from above), z = height"""
    t = t_of(s); p = cv(B0, t); n = out2(B0, t); z = np.asarray(z, float); fr = np.clip(1.4 - np.minimum(t, 18 - t) / 2.0, 0, 1); e = .085 * np.clip((.58 - z) / .4, 0, 1) ** 2 + .035 * np.clip((z - .60) / .35, 0, 1) ** 2 + fr * .16 * np.clip((z - .50) / .30, 0, 1.2) ** 2 + .012 * np.exp(-((z - .70) / .035) ** 2)
    q = p - n * (e - off)[..., None] if np.ndim(e - off) else p - n * (e - off); return np.concatenate([q, z[..., None]], -1)


def body_top(t): y = cv(B0, t)[..., 1]; return body(np.interp(np.asarray(t) % 18, T_, S_), belt(y))


def cabin(t, u, off=0.0):
    a, b = cv(G0, t), cv(G1, t); u = np.asarray(u, float); za = belt(a[..., 1]) + .012; zb = np.interp(b[..., 1], [-1.30, -.6, .3], [1.385, 1.43, 1.425]); p = a + (b - a) * u[..., None]; z = za + (zb - za) * u; n = out2(G0, t); p = p + n * (.028 * np.sin(np.pi * np.clip(u, 0, 1)) + off)[..., None]; return np.concatenate([p, (z + off * .45)[..., None]], -1)


def shoulder(t, v, off=0.0):
    a, b = body_top(t), cabin(t, np.zeros(np.shape(t))); L = np.linalg.norm(b - a, axis=-1); v = np.asarray(v, float); p = a + (b - a) * v[..., None]; p[..., 2] += (.17 * L * (v * (1 - v)) ** .8 * (1 - .15 * np.abs(p[..., 0]))) + off; return p


def roof(t, v, off=0.0): a = cabin(t, np.ones(np.shape(t))); c = np.stack([0 * a[..., 0], np.clip(a[..., 1], -.92, -.02), a[..., 2]], -1); v = np.asarray(v, float); p = a + (c - a) * v[..., None]; p[..., 2] += .045 * (1 - (1 - v) ** 2.2) + off; return p


def fix(g, c=(0, -.2, .75), out=True):
    q = g.V[g.F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); d = ((q.mean(1) - np.array(c)) * n).sum(); return g if (d > 0) == out else g.flip()


def grid(f, ts, vs, mat, crease=35, out=True, uv=None): T, V_ = np.meshgrid(ts, vs, indexing="ij"); P = f(T, V_); u = np.stack([T * .52, V_], -1) if uv is None else uv(T, V_, P); return fix(Geo(P, grid_faces(len(ts), len(vs)), u, mat, crease), out=out)


def cdt(outline, holes, step, f, mat, uvs=1.0, crease=35, out=True, sx=1.0):
    """surface f over a flat outline with holes; step = size of the net"""
    from mathutils.geometry import delaunay_2d_cdt
    from skimage.measure import points_in_poly
    def dense(o): o = np.asarray(o, float); return np.concatenate([a + (b - a) * np.linspace(0, 1, max(1, int(np.ceil(np.linalg.norm((b - a) * [sx, 1]) / step))) + 1)[:-1, None] for a, b in zip(o, np.roll(o, -1, 0))])
    O_ = [dense(o) for o in [outline, *holes]]; lo, hi = O_[0].min(0), O_[0].max(0); X, Y = np.meshgrid(np.arange(lo[0], hi[0], step / sx), np.arange(lo[1], hi[1], step), indexing="ij"); X = X + (np.arange(X.shape[1]) % 2)[None] * step / sx / 2; q = np.stack([X.ravel(), Y.ravel()], 1); k = points_in_poly(q, O_[0])
    for o in O_[1:]: k &= ~points_in_poly(q, o)
    al = np.concatenate(O_); from scipy.spatial import cKDTree as KD; k &= KD(al * [sx, 1]).query(q * [sx, 1])[0] > step * .55; q = q[k]; pts, ed = [], []
    for o in O_: n0 = len(pts); pts += [tuple(p) for p in o]; ed += [(n0 + i, n0 + (i + 1) % len(o)) for i in range(len(o))]
    pts += [tuple(p) for p in q]; pts = [(float(a) * sx, float(b)) for a, b in pts]; v, _, F, *_ = delaunay_2d_cdt(pts, ed, [], 0, 1e-6); v = np.array([list(a) for a in v]) / [sx, 1]; F = np.array(F); c = v[F].mean(1); k = points_in_poly(c, O_[0])
    for o in O_[1:]: k &= ~points_in_poly(c, o)
    return fix(Geo(f(v[:, 0], v[:, 1]), F[k], v * [sx, 1] * uvs, mat, crease), out=out)


def ribbon(p, f, w, mat="black", off=.0016):
    """thin dark line on a surface: gaps between doors, hood, bumpers"""
    p = np.asarray(p, float); m = max(2, int(np.ceil(np.linalg.norm(np.diff(p, axis=0), axis=1).sum() / .05))); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; q = np.linspace(0, s[-1], m + 1); p = np.stack([np.interp(q, s, p[:, k]) for k in (0, 1)], 1); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([-d[:, 1], d[:, 0]], 1) * w / 2; V = np.stack([f(p[:, 0] + n[:, 0], p[:, 1] + n[:, 1], off), f(p[:, 0] - n[:, 0], p[:, 1] - n[:, 1], off)], 1); return fix(Geo(V, grid_faces(m + 1, 2), np.zeros((m + 1, 2, 2)), mat, 60))


rr = lambda x0, x1, y0, y1, r=.05, n=5, sx=1.0: np.array([[cx + r / sx * np.cos(a), cy + r * np.sin(a)] for cx, cy, a0 in ((x1 - r / sx, y1 - r, 0), (x0 + r / sx, y1 - r, 90), (x0 + r / sx, y0 + r, 180), (x1 - r / sx, y0 + r, 270)) for a in np.radians(np.linspace(a0, a0 + 90, n))])
s_y = lambda y, right=True: (lambda s: s if right else S_[-1] - s)(float(np.interp(-y, -cv(B0, T_[:901])[:, 1], S_[:901])))
WH = ((1.17, 1), (-1.22, 1), (1.17, 0), (-1.22, 0)); WR = .29
WIN = dict(front=rr(-2.62, 2.62, .05, .945, .12, sx=.5), fr=np.array([(3.42, .10), (3.52, .30), (4.02, .915), (4.16, .945), (4.98, .945), (5.03, .90), (5.03, .10), (4.98, .06), (3.46, .06)]), rr=np.array([(5.22, .10), (5.22, .90), (5.27, .945), (6.12, .94), (6.24, .88), (6.52, .16), (6.46, .06), (5.27, .06)]), back=rr(7.45, 10.55, .12, .93, .12, sx=.45))
WIN["fl"] = np.stack([-WIN["fr"][::-1][:, 0], WIN["fr"][::-1][:, 1]], 1); WIN["rl"] = np.stack([18 - WIN["rr"][::-1][:, 0], WIN["rr"][::-1][:, 1]], 1); SEAM = -5.125


def shell(off, mat, out, step=.085): return cdt([(SEAM, 0), (SEAM + 18, 0), (SEAM + 18, 1), (SEAM, 1)], list(WIN.values()), step, lambda t, u: cabin(t, u, off), mat, 1.0, 35, out, sx=.48)


def rims(w, a, b, mat): w = np.r_[w, w[:1]]; w = np.concatenate([p + (q - p) * np.linspace(0, 1, 5)[:-1, None] for p, q in zip(w, w[1:])] + [w[-1:]]); A, B = cabin(w[:, 0], w[:, 1], a), cabin(w[:, 0], w[:, 1], b); c = A.mean(0); g = Geo(np.stack([A, B], 1), grid_faces(len(A), 2), np.zeros((len(A), 2, 2)), mat, 50); q = g.V[g.F]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return g if ((c - q.mean(1)) * n).sum() > 0 else g.flip()


def pane(k, off=-.012, mat="glass", out=True, st=.09):
    o = WIN[k]; lo, hi = o.min(0), o.max(0); g = cdt(o, [], st, lambda t, u: cabin(t, u, off), mat, 1.0, 60, out, sx=.48); q = g.V; return g


def wheel(side):
    ty = lathe([[.17, -.07], [.20, -.078], [.25, -.084], [.276, -.078], [.288, -.055], [.29, -.03], [.29, .03], [.288, .055], [.276, .078], [.25, .084], [.20, .078], [.17, .07]], 34, "rubber"); gr = [lathe([[.2905, z - .004], [.2905, z + .004]], 34, "black") for z in (-.036, -.012, .012, .036)]
    cap = lathe([[0, .062], [.03, .062], [.04, .056], [.10, .050], [.150, .040], [.178, .058], [.186, .064], [.186, .02]], 34, "hubcap").flip(); sl = [rbox(.056, .020, .012, .004, "black").mv(.125, 0, .044).rot("z", a) for a in np.arange(9) * 40.]; g = merge([ty, *gr, cap, lathe([[.186, .02], [.186, -.06], [.05, -.06], [0, -.06]], 24, "black"), *sl]); return g.rot("y", 90 if side else -90).rot("x", 17)


def outside_(name):
    R = Room(name, 512); v = lambda g, n="static", o=None: R.vert(put(g), n, P_(*o)) if o is not None else R.vert(put(g), n); L = S_[-1]; z0 = .205
    # body with arches
    bt = []; ar = .345
    for y, r in ((1.17, 1), (-1.22, 1), (-1.22, 0), (1.17, 0)): c = s_y(y, r); a0 = np.arcsin((z0 - WR) / ar); a = np.linspace(np.pi - a0, a0, 19); bt += [(c + ar * np.cos(q), WR + ar * np.sin(q)) for q in a]
    s = np.linspace(0, L, 121)[::-1]; ot = [(0, z0), *bt, (L, z0), *[(q, float(belt(cv(B0, t_of(q))[1])) if 0 < q < L else float(belt(1.86))) for q in s]]; ot = ot[:-1] if False else ot; v(cdt(ot, [], .075, lambda a, b: body(a, b), "carpaint", .7), "body")
    v(grid(lambda t, q: shoulder(t, q), np.linspace(0, 18, 145), np.linspace(0, 1, 8), "carpaint", 40), "body"); v(shell(0, "carpaint", True), "body"); v(grid(lambda t, q: roof(t, q), np.linspace(0, 18, 109), np.linspace(0, 1, 7), "carpaint", 40), "body")
    for k, w in WIN.items(): v(rims(w, 0.0, -.028, "rubber"), "body"); v(pane(k), "glass_out")
    # gaps
    rb = lambda p, w=.007: v(ribbon(p, body, w), "body"); sh = lambda p, w=.02: v(ribbon(p, shoulder, w, off=.002), "body"); cb = lambda p, w=.012: v(ribbon(p, cabin, w), "body")
    for r in (1, 0):
        m = (lambda t: t) if r else (lambda t: 18 - t); X = lambda y: s_y(y, r); rb([(X(.80), .30), (X(.80), .925)]); rb([(X(-.27), .30), (X(-.27), .93)]); rb([(X(-1.00), .72), (X(-1.10), .955)]); rb([(X(.80), .30), (X(-.27), .30)]); rb([(X(-.27), .30), (X(-.84), .31)]); cb([(m(5.125), 0), (m(5.125), .98)]); cb([(m(3.36), .02), (m(4.0), .975), (m(6.24), .975), (m(6.66), .02)], .010)
        sh([(m(2.42), .04), (m(2.42), 1)], .012); rb([(X(1.44), .52), (X(1.70), .52)]); rb([(X(1.70), .52), (0 if r else L, .52)]); rb([(X(-1.52), .55), (X(-1.7), .55)]); rb([(X(-1.7), .55), (L / 2, .55)])
        for y in (.02, -.98): p = body(np.array([X(y)]), np.array([.80]), .012)[0]; v(rbox(.022, .17, .034, .010, "carpaint", "y").mv(*(p + [.012 if r else -.012, 0, 0]))); v(rbox(.006, .12, .05, .002, "black", "y").mv(*(p + [-.006 if r else .006, 0, 0])))
        # lamps: chrome pan, bulb, clear cover; red ones behind
        lm = np.array([(.40, .60), (.62, .585), (.86, .62), (1.02, .70), (.98, .735), (.70, .735), (.44, .70)]); q = lm if r else np.stack([L - lm[::-1][:, 0], lm[::-1][:, 1]], 1); v(cdt(q, [], .05, lambda a, b: body(a, b, .002), "chrome", 1), "body"); v(cdt(q, [], .06, lambda a, b: body(a, b, .012), "glass", 1), "glass_out"); c = body(np.array([q[:, 0].mean()]), np.array([.665]), .006)[0]; v(cdt(rr(q[:, 0].mean() - .05, q[:, 0].mean() + .05, .625, .71, .042), [], .03, lambda a, b: body(a, b, .007), "headlamp", 1), "lamps")
        b0 = L / 2 - .62 if r else L / 2 + .62; tl = np.array([(-.10, .58), (.13, .58), (.13, .90), (.04, .955), (-.10, .955)]) + [0, 0]; tl = (tl if r else tl * [-1, 1]) + [b0, 0]; v(cdt(tl, [], .05, lambda a, b: body(a, b, .008), "taillamp", 1), "tail")
        # mirror on the door, wiper
        c = cabin(np.array([m(3.42)]), np.array([.04]), .0)[0]; sg = 1 if r else -1; mr = merge([lathe([[0, -.09], [.06, -.085], [.095, -.05], [.10, 0], [.085, .03], [0, .032]], 20, "carpaint").rot("x", 90).sc(1.05, 1, .72), lathe([[0, -.034], [.088, -.034]], 20, "chrome").rot("x", 90).sc(1.05, 1, .72)]); v(mr.mv(*(c + [sg * .13, -.02, .06]))); v(rbox(.10, .05, .03, .01, "plastic").mv(*(c + [sg * .05, -.0, .015])))
    v(cdt(rr(-.36, .36, .30, .42, .03) + [L, 0] if False else rr(.02, .40, .30, .42, .03), [], .05, lambda a, b: body(a, b, .003), "black", 1)); v(cdt(L - rr(.02, .40, -.42, -.30, .03) * [1, -1] * [1, 1] if False else np.stack([L - rr(.02, .40, .30, .42, .03)[::-1][:, 0], rr(.02, .40, .30, .42, .03)[::-1][:, 1]], 1), [], .05, lambda a, b: body(a, b, .003), "black", 1))
    for z in (.625, .665): v(ribbon([(0, z), (.36, z)], body, .012, "chrome", .006)); v(ribbon([(L - .36, z), (L, z)], body, .012, "chrome", .006))
    for y, z, rx in ((1.865, .47, 0), (-1.862, .74, 180)): pl = Geo([[-.25, 0, -.055], [.25, 0, -.055], [.25, 0, .055], [-.25, 0, .055]], [[1, 0, 3], [1, 3, 2]], [[1, 1], [0, 1], [0, 0], [1, 0]], "plate_no"); v(fix(pl.rot("z", rx).mv(0, y, z)), "plate"); v(rbox(.52, .012, .13, .004, "black").mv(0, y - (.008 if rx == 0 else -.008), z))
    n0 = cabin(np.array([0., 1.0]), np.array([.02, .02]), .012); ax = np.cross(cabin(np.array([.2]), np.array([.3]))[0] - cabin(np.array([-.2]), np.array([.3]))[0], cabin(np.array([0.]), np.array([.6]))[0] - cabin(np.array([0.]), np.array([.2]))[0]); ax /= np.linalg.norm(ax)
    for t0, t1 in ((-.2, -2.25), (1.95, .35)): v(ribbon([(t0, .035), ((t0 + t1) / 2, .060), (t1, .085)], cabin, .016, "black", .010)); v(ribbon([(t0, .0), ((t0 * 2 + t1) / 3, .055)], cabin, .010, "black", .016))
    for x, y in ((r, w) for r in (.70, -.70) for w in (1.17, -1.22)): v(wheel(x > 0).mv(x, y, WR), f"wheel_{'f' if y > 0 else 'r'}{'r' if x > 0 else 'l'}", [x, y, WR]); a = np.linspace(-.35, np.pi + .35, 15); Vv = np.array([[[xx, y + .352 * np.cos(q), WR + .352 * np.sin(q)] for q in a] for xx in (np.sign(x) * .44, np.sign(x) * .79)]); g = Geo(Vv, grid_faces(2, 15), np.zeros((2, 15, 2)), "black", 60); v(fix(g, (x, y, WR), False))
    v(fix(quad([-.74, -1.72, .21], [.74, -1.72, .21], [.74, 1.72, .21], [-.74, 1.72, .21], "black", 4, 8), out=True)); v(tube([[-.42, -1.60, .24], [-.42, -1.90, .235]], .022, 10, "iron"))
    O.lights(R); R.light("world", None, .45, 3); O.blockers(R); R.block.append(quad([-30, -40, O.GARDEN - .005], [30, -40, O.GARDEN - .005], [30, -26, O.GARDEN - .005], [-30, -26, O.GARDEN - .005], "asphalt", 8, 4))
    x0, y0 = P_(-.95, -1.95, 0)[:2]; x1, y1 = P_(.95, 1.95, 0)[:2]; b = [min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)]; R.meta.update(col=[dict(b=[round(float(q), 3) for q in b], z=[-3, 1], id="car")], pt=dict(car=P_(0, 0, 0) + [90], door_side=P_(1.6, .1, 0) + [0]), eye=P_(1.4, 1.5, 1.6), cap=[1, 1, 1, .15], levels=[1, 1, 1, 0], wiper_axis=[float(-q) for q in ax])
    return R


def cushion(w, d, h, n=3.2, mat="seat", puff=.0):
    """soft box: superellipsoid with piping"""
    c = lambda q: np.sign(np.cos(q)) * np.abs(np.cos(q)) ** (2 / n); s = lambda q: np.sign(np.sin(q)) * np.abs(np.sin(q)) ** (2 / n); q_ = np.linspace(0, 1, 2001)
    def even(lo, hi, x, y, m): t = lo + (hi - lo) * q_; l = np.r_[0, np.cumsum(np.hypot(np.diff(x * c(t)), np.diff(y * s(t))))]; return np.interp(np.linspace(0, l[-1], m), l, t)       # points at equal distances, so big flat faces get light too
    k = max(w, d, h); a = even(0, 2 * np.pi, w, d, 33 if k > .3 else 25); b = even(-np.pi / 2, np.pi / 2, min(w, d) if min(w, d) > .1 else max(w, d) * .5, h, 17 if h > .3 else 13); A, B = np.meshgrid(a, b, indexing="ij"); V = np.stack([w / 2 * c(A) * c(B), d / 2 * s(A) * c(B), h / 2 * s(B)], -1); g = Geo(V, grid_faces(len(a), len(b)), np.stack([V[..., 0] + V[..., 1] * .3, V[..., 2] + V[..., 1] * .7], -1) / .5, mat, 70); return fix(g, (0, 0, 0))


def seat(x, rear=False):
    w = .50 if not rear else 1.16; gs = []
    base = cushion(w, .52, .17, 4).rot("x", 6); back = cushion(w, .15, .62, 4).rot("x", 15); gs += [base.mv(x, 0, .40), back.mv(x, -.30, .72)]
    if not rear:
        for s in (-1, 1): gs.append(cushion(.10, .13, .50, 3).rot("x", 15).mv(x + s * .21, -.255, .68)); gs.append(cushion(.09, .46, .13, 3).rot("x", 6).mv(x + s * .22, .01, .435))
        gs.append(cushion(.27, .10, .19, 3).rot("x", 12).mv(x, -.42, 1.13)); gs += [tube([[x + s * .05, -.385, 1.0], [x + s * .05, -.415, 1.10]], .007, 6, "chrome") for s in (-1, 1)]; gs.append(rbox(.44, .42, .18, .03, "black").mv(x, 0, .27))
    else:
        for q in (-.36, .36): gs.append(cushion(.25, .09, .15, 3).rot("x", 12).mv(q, -.40, 1.08))
        gs.append(rbox(1.2, .46, .16, .03, "black").mv(0, 0, .28))
    return merge(gs)


def belt_(pts, w=.046, mat="beltcloth", n=8, side=(0, 1, .2)):
    p = catmull(np.array(pts, float), n); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); s = np.cross(d, np.array(side, float)); s /= np.linalg.norm(s, axis=1, keepdims=True); V = np.stack([p - s * w / 2, p + s * w / 2], 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; g = Geo(V, grid_faces(len(p), 2), np.stack([np.broadcast_to([0, .1], (len(p), 2)), np.repeat(L[:, None], 2, 1)], -1), mat, 80); return merge([g, g.copy().flip()])


def sitter(x=-.25):
    """somebody on the back seat, only ever seen as a dark shape in the mirror"""
    from skimage.measure import marching_cubes
    h = .021; lo, hi = np.array([-.36, -1.36, .42]), np.array([.36, -.50, 1.40]); ax = [np.arange(a, b, h) for a, b in zip(lo, hi)]; G_ = np.stack(np.meshgrid(*ax, indexing="ij"), -1); d = np.full(G_.shape[:3], 9.0)
    caps = [((0, -1.14, .58), (0, -1.15, .84), .150, .155), ((-.10, -1.15, .92), (.10, -1.15, .92), .12, .12), ((-.165, -1.15, 1.00), (.165, -1.15, 1.00), .070, .070), ((0, -1.14, 1.0), (0, -1.10, 1.14), .058, .050), ((0, -1.085, 1.215), (0, -1.075, 1.265), .083, .090), ((0, -1.02, 1.19), (0, -1.03, 1.20), .045, .045), ((-.20, -1.14, .97), (-.25, -1.06, .74), .052, .046), ((.20, -1.14, .97), (.25, -1.06, .74), .052, .046), ((-.25, -1.06, .74), (-.12, -.82, .64), .044, .036), ((.25, -1.06, .74), (.12, -.82, .64), .044, .036), ((-.09, -1.08, .56), (-.11, -.62, .58), .085, .070), ((.09, -1.08, .56), (.11, -.62, .58), .085, .070)]
    for a, b, r0, r1 in caps: a, b = np.array(a), np.array(b); w = b - a; t = np.clip(((G_ - a) @ w) / (w @ w + 1e-9), 0, 1); q = np.linalg.norm(G_ - a - t[..., None] * w, axis=-1) - (r0 + (r1 - r0) * t); k = .045; e = np.clip(.5 + .5 * (d - q) / k, 0, 1); d = d + (q - d) * e - k * e * (1 - e)
    V, F, *_ = marching_cubes(d, 0); V = V * h + lo; g = Geo(V, F, V[:, :2], "sitter", 80); return fix(g, (0, -1.1, .8)).mv(x, 0, 0)


def loft(P, W, T, mat, wide_, k=16, e=2.6, crease=60):
    """flat oval bar along a path: half width W along wide_, half thickness T across"""
    P = np.asarray(P, float); n = len(P); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); w = np.broadcast_to(np.asarray(wide_, float), P.shape); w = w - t * (w * t).sum(1)[:, None]; w /= np.linalg.norm(w, axis=1, keepdims=True); d = np.cross(t, w); b = np.linspace(0, 2 * np.pi, k + 1); c, q = (np.sign(f) * np.abs(f) ** (2 / e) for f in (np.cos(b), np.sin(b)))
    V = P[:, None] + w[:, None] * (np.broadcast_to(W, (n,))[:, None] * c)[..., None] + d[:, None] * (np.broadcast_to(T, (n,))[:, None] * q)[..., None]; g = Geo(V, grid_faces(n, k + 1), np.zeros((n, k + 1, 2)), mat, crease); q = g.V[g.F]; m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); c_ = P[np.abs(((q.mean(1)[:, None] - P[None]) ** 2).sum(-1)).argmin(1)]; return g if ((q.mean(1) - c_) * m).sum() > 0 else g.flip()


def sew(P, N, step=.0085, L=.0060, r=.00085, slant=.35, mat="thread"):
    """seam: short slanted stitches along a path, N = direction out of the surface"""
    P = np.asarray(P, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.arange(step / 2, l[-1], step); at_ = lambda A: np.stack([np.interp(q, l, A[:, i]) for i in range(3)], 1); c = at_(P); n = at_(np.broadcast_to(np.asarray(N, float), P.shape)); n /= np.linalg.norm(n, axis=1, keepdims=True); t = at_(np.gradient(P, axis=0) / np.linalg.norm(np.gradient(P, axis=0), axis=1, keepdims=True)); t /= np.linalg.norm(t, axis=1, keepdims=True); x = np.cross(n, t); d = t * np.cos(slant) + x * np.sin(slant); y = np.cross(n, d)
    V = np.stack([c - d * L / 2 - y * r * 1.3 - n * r, c - d * L / 2 + n * r, c - d * L / 2 + y * r * 1.3 - n * r, c + d * L / 2 - y * r * 1.3 - n * r, c + d * L / 2 + n * r, c + d * L / 2 + y * r * 1.3 - n * r], 1).reshape(-1, 3); F = np.array([[0, 1, 4], [0, 4, 3], [1, 2, 5], [1, 5, 4], [0, 2, 1], [3, 4, 5]]); F = (F[None] + 6 * np.arange(len(q))[:, None, None]).reshape(-1, 3); g = Geo(V, F, np.zeros((len(V), 2)), mat, 70); w = g.V[g.F]; m = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]); return g if (m[:4] * n[0]).sum() > 0 else g.flip()


def steering():
    """steering wheel in its own plane (x right, z up, y towards the road): thick leather rim with thumb rests and a sewn seam, three spokes with satin inlays, air bag pad, keys"""
    R_ = .183; a = np.linspace(0, 2 * np.pi, 121); far = lambda q: (q + np.pi) % (2 * np.pi) - np.pi; g = lambda c, w: np.exp(-(far(a - c) / w) ** 2); r = .0150 + .0034 * (g(.60, .17) + g(np.pi - .60, .17)) - .0016 * (g(.98, .10) + g(np.pi - .98, .10)); u = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); gs = [tube(u * R_, r, 14, "leather", caps=False)]
    n = -u * .80 + [0, -.60, 0]; n /= np.linalg.norm(n, axis=1, keepdims=True); gs.append(sew(u * R_ + n * (r[:, None] + .0002), n, .0078, .0072, .00075, .55)); [gs.append(tube(np.stack([R_ * np.cos(c) + 1.03 * (.0150 * np.cos(b_)) * np.cos(c), 1.03 * .0150 * np.sin(b_), R_ * np.sin(c) + 1.03 * (.0150 * np.cos(b_)) * np.sin(c)], 1), .0011, 5, "black", caps=False)) for c in (-.42, np.pi + .42) for b_ in [np.linspace(0, 2 * np.pi, 19)]]
    for sg in (1, -1):                                                       # side spokes, a little below the middle
        k = catmull(np.array([[.045, .014, -.012], [.085, .016, -.014], [.128, .012, -.012], [.172, .002, -.006]]) * [sg, 1, 1], 6); w = np.interp(np.linspace(0, 1, len(k)), [0, .45, .75, 1], [.030, .023, .019, .024]); gs.append(loft(k, w, np.linspace(.012, .009, len(k)), "dash", (0, 0, 1))); k2 = k + [0, -.0068, 0]; q = slice(6, len(k) - 2); gs.append(loft(k2[q], w[q] * .62, .0046, "satin", (0, 0, 1))); gs += [rbox(.0115, .006, .0115, .0022, "key_lit" if i == 1 else "plastic").mv(sg * (.094 + .0155 * i), -.0022 + .0012 * i, -.012) for i in range(3)]
    k = catmull(np.array([[0, .014, -.045], [0, .016, -.090], [0, .010, -.135], [0, .002, -.172]]), 6); w = np.linspace(.030, .024, len(k)); gs.append(loft(k, w, np.linspace(.012, .009, len(k)), "dash", (1, 0, 0))); gs.append(loft(k[7:-2] + [0, -.0068, 0], w[7:-2] * .55, .0046, "satin", (1, 0, 0)))
    pad = cushion(.150, .056, .120, 3.0, "dash"); f = 1 - .16 * np.clip(-pad.V[:, 2:3] / .06, 0, 1); pad.V[:, :1] *= f; gs.append(pad); b = np.linspace(0, 2 * np.pi, 61); sp = lambda f_, e: np.sign(f_) * np.abs(f_) ** (2 / e); x, z = .058 * sp(np.cos(b), 3.2), .045 * sp(np.sin(b), 3.2); x *= 1 - .16 * np.clip(-z / .06, 0, 1); y = -.0278 + .010 * ((np.abs(x) / .075) ** 3 + (np.abs(z) / .060) ** 3); gs.append(tube(np.stack([x, y, z], 1), .0010, 5, "black", caps=False)); gs.append(tube(np.stack([.0145 * np.cos(b), 0 * b - .0286, .0105 * np.sin(b)], 1), .0013, 6, "satin", caps=False)); gs.append(tube(np.stack([.0145 * np.linspace(-1, 1, 13), 0 * np.linspace(-1, 1, 13) - .0290, .0038 * np.sin(np.linspace(-np.pi, np.pi, 13))], 1), .0010, 5, "satin"))
    return merge(gs)


def pompon(r, rn, n=70):
    """one marigold as it sits on a thread: a ball of folded petals"""
    i = np.arange(n) + .5; z = 1 - 2 * i / n; f = np.pi * (1 + 5 ** .5) * i; d = np.stack([np.sqrt(1 - z * z) * np.cos(f), np.sqrt(1 - z * z) * np.sin(f), z], 1); d += rn.normal(0, .06, d.shape); d /= np.linalg.norm(d, axis=1, keepdims=True); t = np.cross(d, rn.normal(0, 1, d.shape)); t /= np.linalg.norm(t, axis=1, keepdims=True); c = np.cross(d, t); L = r * rn.uniform(.90, 1.08, (n, 1)); w = r * rn.uniform(.30, .42, (n, 1)); ru = rn.uniform(-.10, .10, (n, 3, 1)) * r
    p = [d * L * .42 - c * w * .30, d * L * .42 + c * w * .30, d * L * .80 + t * r * .06 - c * w * .52, d * L * .80 + t * r * .06 + c * w * .52, d * L * 1.0 + t * r * .24 - c * w * .40 + d * ru[:, 0], d * L * 1.03 + t * r * .20 + d * ru[:, 1], d * L * 1.0 + t * r * .24 + c * w * .40 + d * ru[:, 2]]
    V = np.stack(p, 1).reshape(-1, 3); F = np.array([[0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4], [3, 6, 5]]); F = (F[None] + 7 * np.arange(n)[:, None, None]).reshape(-1, 3); g = Geo(V, F, np.zeros((len(V), 2)), "marigold", 60); q = g.V[g.F]; m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); return g if (m * q.mean(1)).sum() > 0 else g.flip()


def garland(rn):
    gs = [tube([[0, 0, 0], [0, 0, -.02]], .0012, 4, "brass")]
    for i in range(24): a = i / 24 * 2 * np.pi; r = rn.uniform(.0118, .0134); gs.append(pompon(r, rn, 62).mv(.034 * np.sin(a), rn.normal(0, .002), -.082 + .061 * np.cos(a) - .006 * np.sin(a) ** 2))
    for i, r in enumerate((.0128, .0122, .0114, .0150)): gs.append(pompon(r, rn, 78 if i == 3 else 62).mv(0, 0, -.153 - .0215 * i - (.003 if i == 3 else 0)))
    for i in range(5): a = i * 1.257; gs.append(Geo([[0, 0, 0], [.004 * np.cos(a + .6), .004 * np.sin(a + .6), -.012], [.010 * np.cos(a), .010 * np.sin(a), -.034], [.004 * np.cos(a - .6), .004 * np.sin(a - .6), -.012]], [[0, 1, 2], [0, 2, 3]], np.zeros((4, 2)), "leafcar", 60).mv(0, 0, -.228))
    return merge(gs)


def inside_(name):
    R = Room(name, 512); v = lambda g, n="static", o=None: R.vert(put(g), n, P_(*o)) if o is not None else R.vert(put(g), n); rn = np.random.default_rng(3); L = S_[-1]
    v(shell(-.040, "lining", False, .055), "shell"); [v(rims(w, -.028, -.041, "rubber"), "shell") for w in WIN.values()]
    for k in ("front", "fl", "fr", "rl", "rr"): w = np.r_[WIN[k], WIN[k][:1]]; w = np.concatenate([p + (q - p) * np.linspace(0, 1, 4)[:-1, None] for p, q in zip(w, w[1:])] + [w[-1:]]); v(tube(cabin(w[:, 0], w[:, 1], -.044), .0052, 6, "rubber", caps=False), "shell")       # rubber seal round every pane
    for m in (lambda t: t, lambda t: 18 - t):                                # moulded cover of the front pillar, a step in front of the cloth
        tl, tr = (lambda u: 2.70 + 0 * u), (lambda u: np.interp(u, [.0, .10, .30, .915, 1], [3.32, 3.34, 3.44, 3.92, 3.99])); pc = lambda e: (lambda q, u: cabin(m(tl(u) + (tr(u) - tl(u)) * q), u, -.0425 - e * (1 - np.abs(2 * q - 1) ** 5) * np.clip((u - .015) * 40, 0, 1) * np.clip((.955 - u) * 40, 0, 1))); v(grid(pc(.0125), np.linspace(0, 1, 13), np.linspace(.015, .955, 33), "pillar", 50, False), "shell"); c = cabin(np.array([m(3.12)]), np.array([.17]), -.058)[0]; nx = np.sign(c[0]); sp = merge([lathe([[0, .0], [.0245, .0], [.027, .003], [.027, -.004]], 28, "plastic"), *[tube(np.stack([q * np.cos(b), q * np.sin(b), 0 * b + .0012], 1), .0010, 4, "black", caps=False) for q in (.0045, .0085, .0125, .0165, .0205) for b in [np.linspace(0, 2 * np.pi, 25)]]]); n_ = out2(G0, np.array([m(3.12)]))[0]; z_ = np.array([-n_[0], -n_[1], .30]); z_ /= np.linalg.norm(z_); x_ = np.cross([0, 0, 1.], z_); x_ /= np.linalg.norm(x_); sp.V = sp.V @ np.stack([x_, np.cross(z_, x_), z_]); v(sp.mv(*c), "shell")
    v(grid(lambda t, q: roof(t, q, -.034), np.linspace(0, 18, 91), np.linspace(0, 1, 7), "lining", 60, False), "shell")
    v(grid(lambda t, z: body(np.interp(t % 18, T_, S_), z, -.075), np.linspace(3.1, 14.9, 95), np.linspace(.26, .925, 7), "dash", 40, False), "shell"); v(grid(lambda t, q: shoulder(t, q, -.02), np.linspace(2.9, 15.1, 81), np.linspace(.25, 1, 4), "dash", 50, False).flip(), "shell"); v(grid(lambda t, q: shoulder(t, q, -.004), np.linspace(-3.3, 3.3, 41), np.linspace(.72, 1, 3), "dash", 50, True), "shell")
    v(fix(quad([-.72, -1.5, .255], [.72, -1.5, .255], [.72, 1.1, .255], [-.72, 1.1, .255], "coat", 5, 8), (0, 0, 0)), "shell"); v(rbox(.16, 1.2, .10, .03, "coat").mv(0, .05, .28)); v(fix(quad([-.72, 1.05, .25], [.72, 1.05, .25], [.72, 1.05, .95], [-.72, 1.05, .95], "coat", 5, 4), (0, 3, .5)), "shell")
    for k, n in (("front", "glass_front"), ("fl", "glass_left"), ("fr", "glass_right"), ("rl", "glass_rl"), ("rr", "glass_rr"), ("back", "glass_back")): g = pane(k, -.014, "glass", False, .12); v(g, n)
    for r in (1, -1):                                                        # door cards: arm rest, handle, winder, pocket
        x = r * .725; v(rbox(.07, .62, .055, .02, "dash", "y").mv(x - r * .02, .10, .70)); v(rbox(.05, .70, .16, .02, "dash", "y").mv(x - r * .005, .10, .37)); v(rbox(.03, .13, .045, .010, "chrome", "y").mv(x - r * .010, .42, .80)); v(lathe([[0, 0], [.03, 0], [.026, .02], [0, .024]], 14, "plastic").rot("y", -90 * r).mv(x - r * .005, .32, .57)); v(tube([[x - r * .03, .32, .57], [x - r * .04, .24, .62]], .010, 7, "plastic")); v(rbox(.02, .46, .30, .01, "seat", "y").mv(x + r * .015, .02, .82) if False else rbox(.012, .50, .11, .005, "seat", "y").mv(x + r * .004, .05, .80))
    # ---- dashboard: one long moulded piece with a hood over the dials
    xs = np.linspace(-.70, .70, 61); pf = np.array([(1.02, .945), (.88, .955), (.74, .955), (.64, .945), (.60, .925), (.592, .89), (.600, .85), (.612, .74), (.632, .66), (.68, .60), (.74, .55), (.86, .50)]); V = []
    for x in xs:
        q = pf.copy(); h = np.clip(1 - ((x - .36) / .20) ** 4, 0, 1); q[1:5, 1] += np.array([.02, .062, .082, .078]) * h; q[3:5, 0] -= np.array([.03, .055]) * h; q[5, 1] += .055 * h; q[5, 0] -= .045 * h; q[5, 1] += .012 * h; q[6:8, 0] += np.array([.050, .030]) * h; c = np.clip(1 - (x / .16) ** 4, 0, 1); q[5:9, 0] -= .035 * c * np.array([.5, 1, 1, .9]); V.append([[x, a, b] for a, b in q])
    V = np.array(V); g = Geo(V, grid_faces(61, 12), np.stack([V[..., 0], np.repeat(_pt(pf)[None], 61, 0)], -1) / .5, "dash", 50); v(fix(g, (0, 1.0, .6)), "dash")
    top = V[:, 2] * .55 + V[:, 3] * .45 + [0, 0, .0006]; v(sew(top, [0, -.1, 1], .0105, .0075, .0010, .30), "dash"); v(sew(top + [0, .0105, .0004], [0, -.1, 1], .0105, .0075, .0010, .30), "dash")
    for x0, x1 in ((-.690, .152), (.560, .690)): v(loft(np.linspace([x0, .5975, .8235], [x1, .5975, .8235], 12), .0062, .0052, "satin", (0, 0, 1), 12), "dash"); v(loft(np.linspace([x0, .6005, .8235], [x1, .6005, .8235], 12), .0090, .0050, "black", (0, 0, 1), 12), "dash")
    v(rbox(.040, .016, .030, .004, "plastic").mv(0, .5660, .874)); hz = np.array([[-.0085, 0, -.006], [.0085, 0, -.006], [0, 0, .0088], [-.0085, 0, -.006]]); v(tube(np.concatenate([p + (q - p) * np.linspace(0, 1, 4)[:-1, None] for p, q in zip(hz, hz[1:])] + [hz[-1:]]) + [0, .5572, .8735], .0011, 5, "key_red", caps=False)); v(tube(np.concatenate([p + (q - p) * np.linspace(0, 1, 4)[:-1, None] for p, q in zip(hz, hz[1:])] + [hz[-1:]]) * .45 + [0, .5572, .8733], .0009, 5, "key_red", caps=False))
    for x0 in (.28, .44): b = np.linspace(0, 2 * np.pi, 49); v(tube(np.stack([x0 + .0625 * np.cos(b), .6055 + .016 * (np.sin(b) * .0625 + .006) / .14, .909 + .0625 * np.sin(b)], 1), .0016, 6, "satin", caps=False), "dash")
    v(fix(Geo([[.20, .606, .845], [.52, .606, .845], [.52, .622, .985], [.20, .622, .985]], [[0, 1, 2], [0, 2, 3]], [[0, 1], [1, 1], [1, 0], [0, 0]], "screen"), (.36, 2, .9)), "cluster"); v(fix(Geo([[-.105, .5595, .760], [.105, .5595, .760], [.105, .5580, .800], [-.105, .5580, .800]], [[0, 1, 2], [0, 2, 3]], [[0, 1], [1, 1], [1, 0], [0, 0]], "screen"), (0, 2, .8)), "radio_screen")
    v(rbox(.24, .03, .075, .006, "plastic").mv(0, .574, .775)); [v(lathe([[0, 0], [.018, 0], [.016, .016], [0, .018]], 14, "plastic").rot("x", 90).mv(s * .135, .568, .775)) for s in (-1, 1)]; [v(rbox(.026, .012, .014, .003, "plastic").mv(-.078 + .0312 * i, .560, .745)) for i in range(6)]; v(rbox(.24, .025, .10, .008, "plastic").mv(0, .585, .665)); [v(lathe([[0, 0], [.024, 0], [.021, .018], [0, .02]], 14, "plastic").rot("x", 90).mv(q, .574, .665)) for q in (-.075, 0, .075)]
    for x, z in ((-.085, .872), (.085, .872), (-.62, .875), (.625, .875)):                # air vents
        v(rbox(.135, .02, .072, .008, "plastic").mv(x, .578 if abs(x) < .3 else .592, z)); [v(rbox(.118, .018, .0035, .001, "black", "x").rot("x", 22).mv(x, .566 if abs(x) < .3 else .580, z - .024 + .012 * i)) for i in range(5)]
    v(rbox(.42, .008, .15, .004, "dash").mv(-.40, .603, .72)); [v(rbox(w_, .0100, h_, .0008, "black").mv(-.40 + dx, .6005, .72 + dz)) for w_, h_, dx, dz in ((.4235, .0022, 0, .0757), (.4235, .0022, 0, -.0757), (.0022, .1535, .2112, 0), (.0022, .1535, -.2112, 0))]; [v(rbox(.0016, .003, .010, .0004, "key_lit").mv(q, .5530, .678)) for q in (-.075, 0, .075)]; v(rbox(.06, .010, .016, .004, "plastic").mv(-.40, .597, .775))
    # steering wheel: own node, turns about its shaft
    tilt = 24; hub = np.array([.36, .485, .785]); w = steering().rot("x", -tilt); v(w.mv(*hub), "wheel", hub.tolist()); v(lathe([[0, -.02], [.034, -.02], [.040, .04], [.045, .17], [0, .17]], 16, "plastic").rot("x", -90 - tilt).mv(*hub)); v(tube([[.40, .54, .80], [.52, .535, .815], [.56, .53, .815]], .009, 7, "plastic")); v(tube([[.32, .54, .80], [.20, .535, .815], [.16, .53, .815]], .009, 7, "plastic"))
    v(merge([lathe([[0, 0], [.014, 0], [.014, .012], [0, .012]], 12, "chrome").rot("x", 90).mv(.445, .545, .70), rbox(.004, .028, .022, .002, "black").mv(.445, .524, .70), tube([[.445, .512, .70], [.445, .505, .68], [.447, .506, .64]], .002, 5, "chrome"), rbox(.022, .004, .034, .002, "brass").mv(.447, .505, .62)]), "key", [.445, .54, .70])
    v(lathe([[.05, 0], [.045, .03], [.028, .07], [.016, .10]], 14, "leather").mv(0, .30, .33)); v(tube([[0, .30, .40], [0, .285, .55]], .007, 7, "chrome")); v(lathe([[0, -.03], [.02, -.025], [.026, 0], [.022, .022], [0, .03]], 14, "leather").mv(0, .283, .57)); v(tube([[.0, -.10, .34], [.0, .02, .40], [.0, .09, .41]], .016, 9, "leather"))
    [v(rbox(.055, .02, .07, .005, "rubber").rot("x", -30).mv(q, .90, .36)) for q in (.27, .36, .46)]
    # seats and belts
    v(seat(.36).mv(0, -.18, 0), "seats"); v(seat(-.36).mv(0, -.18, 0), "seats"); v(seat(0, True).mv(0, -.98, 0), "rear"); v(cushion(1.2, .30, .05, 5, "dash").mv(0, -1.38, .97), "rear")
    v(belt_([[.665, -.32, 1.18], [.60, -.28, 1.02], [.50, -.18, .80], [.36, -.06, .62], [.14, -.10, .47]]), "belt_me"); v(rbox(.03, .02, .09, .005, "plastic").mv(.13, -.10, .43))
    for s in (-1, 1): v(rbox(.03, .05, .06, .008, "plastic").mv(s * .60, -1.18, 1.16)); v(rbox(.03, .025, .085, .005, "plastic").mv(s * .12, -.94, .49))
    v(belt_([[.60, -1.17, 1.15], [.625, -1.12, .90], [.635, -1.05, .62], [.62, -.95, .46]], side=(1, 0, .1)), "rear_off"); v(belt_([[-.60, -1.17, 1.15], [-.625, -1.12, .90], [-.635, -1.05, .62], [-.62, -.95, .46]], side=(1, 0, .1)), "rear_off_r")
    v(merge([belt_([[-.60, -1.17, 1.15], [-.53, -1.02, 1.05], [-.44, -.86, .92], [-.32, -.80, .74], [-.20, -.86, .58], [-.12, -.93, .51]]), belt_([[-.12, -.93, .51], [-.24, -.80, .545], [-.38, -.77, .55], [-.52, -.82, .53], [-.62, -.95, .46]], side=(0, .5, 1))]), "rear_on"); v(sitter(), "sitter")
    # mirror with garland, visors, dome lamp
    mc = np.array([.02, .335, 1.315]); m = cushion(.235, .030, .072, 5, "plastic"); mq = Geo([[-.105, 0, -.027], [.105, 0, -.027], [.105, 0, .027], [-.105, 0, .027]], [[0, 1, 2], [0, 2, 3]], [[1, 1], [0, 1], [0, 0], [1, 0]], "mirror"); yw, tl = 12.6, 10.9; mq = fix(mq.mv(0, -.0165, 0), (0, 1, 0)); v(merge([m, mq]).rot("x", tl).rot("z", yw).mv(*mc), "mirror", mc.tolist()); v(tube([[.02, .34, 1.33], [.01, .37, 1.375], [0, .38, 1.40]], .008, 7, "plastic"))
    o = [.02, .325, 1.278]; v(garland(rn).mv(*o), "garland", o)
    for x in (-.33, .36): v(cushion(.36, .14, .016, 6, "lining").rot("x", 12).mv(x, .235, 1.392))
    v(rbox(.12, .075, .018, .006, "lining").mv(0, -.35, 1.425)); v(rbox(.09, .05, .010, .004, "domelamp").mv(0, -.35, 1.413), "dome")
    # phone in its holder, photo of Maa, a packet of chips, bottle
    ph = np.array([.165, .565, .955]); q = lambda g: g.rot("x", 8).rot("z", -16).mv(*ph); v(q(rbox(.078, .009, .160, .004, "plastic"))); v(q(fix(Geo([[-.0355, -.0052, -.073], [.0355, -.0052, -.073], [.0355, -.0052, .073], [-.0355, -.0052, .073]], [[0, 1, 2], [0, 2, 3]], [[0, 1], [1, 1], [1, 0], [0, 0]], "screen"), (0, 1, 0))), "phone_screen", ph.tolist()); v(q(rbox(.030, .03, .06, .006, "black").mv(0, .02, -.05))); v(rbox(.02, .05, .02, .004, "black").mv(.165, .60, .90))
    v(fix(Geo([[.55, .575, .955], [.60, .575, .955], [.602, .588, 1.02], [.552, .588, 1.02]], [[0, 1, 2], [0, 2, 3]], [[0, 1], [1, 1], [1, 0], [0, 0]], "photo"), (.58, 2, .9)), "photo"); pk = cushion(.15, .035, .20, 2.6, "foil"); pk.V += rn.normal(0, .0022, pk.V.shape); v(pk.rot("x", -68).rot("z", 20).mv(-.36, .02, .515)); v(lathe([[0, 0], [.032, 0], [.034, .02], [.034, .12], [.030, .15], [.012, .18], [.012, .20], [0, .20]], 16, "porcelain").rot("x", 82).rot("z", 65).mv(-.30, -.22, .53)); jk = cushion(.36, .20, .10, 2.4, "coat"); jk.V += .012 * np.sin(jk.V[:, [1, 2, 0]] * 47); v(jk.mv(-.38, -.30, .55))
    e = P_(.36, -.05, 1.18); R.light("point", P_(0, -.35, 1.38), 6, 0, r=.04); R.light("world", None, .15, 1); R.light("area", P_(-1.5, 3.4, 2.7), 46, 1, dir=[.72, .32, -.60], size=(2.2, 2.2)); R.light("point", P_(.36, .53, .915), .50, 2, r=.03); R.light("point", P_(0, .50, .78), .20, 2, r=.03); R.light("point", P_(.16, .50, .96), .25, 2, r=.03); R.light("sun", [0, 0, 60], 3.2, 3, dir=[-.35, -.72, -.42], angle=.4); R.light("world", None, .5, 3); R.light("area", [0, -1.6, 5], 1500, 4, dir=[-.1, -1, -.12], size=(16, 8))
    R.block.append(put(grid(lambda t, q: roof(t, q), np.linspace(0, 18, 60), np.linspace(0, 1, 4), "black"))); R.block.append(put(shell(0, "black", True, .14))); R.meta.update(pt=dict(eye=e + [90], mirror=P_(*mc) + [0], drip=P_(-.10, .12, 1.40) + [0], rear_seat=P_(-.36, -.98, .85) + [0], phone=P_(*ph) + [0]), eye=P_(0, .2, 1.15), cap=[1, 1, 1, .15, 1], levels=[0, 1, 1, 0, 0], probe_at=[P_(.36, .1, .95), P_(-.36, .1, .95), P_(0, -.9, .95), P_(0, .3, 1.2)])
    return R


_pt = lambda p: np.r_[0, np.cumsum(np.hypot(*np.diff(np.asarray(p), axis=0).T))]
if __name__ == "__main__": H.main(lambda n: outside_(n) if n == "highway_car" else inside_(n))
