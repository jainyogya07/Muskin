"""Windows of the house, inside and outside. All parts are kit.Geo in the wall-local frame: X along the wall centred on the window,
Y up with the stone sill at 0, Z out of the wall towards the viewer, wall plane at Z=0, glass 0.16 behind it.

    import windows as WN
    p = WN.window("arch", 1.1, 2.6, seed=3, lod=0)              # dict(frame, glass, glow)
    R.vert(W(p["frame"].mv(x, sill, 0))); R.vert(W(p["glass"].mv(x, sill, 0)), "win_glass"); R.vert(W(p["glow"].mv(x, sill, 0)), "win_glow_03")
    R.vert(W(WN.surround("arch", 1.1, 2.6, seed=3).mv(x, sill, 0)))          # rect takes pediment=True (centre block)
    WN.opening("arch", 1.1, 2.6)                                # (n,2) outline of the hole, counter clockwise, first two points = sill corners
    WN.shutters(1.1, 2.0)                                       # dict(fixed, loose, pivot): loose hangs from its top hinge, pivot = that hinge (x,y,z)
    WN.bed_window()                                             # Muskin's window from inside: dict(frame, glass, sill, curtain_l, curtain_r, rod, tieback)

kinds: arch rect round tall slit dormer.  lod 0 near, lod 1 far (same outline, same pane tilts).  Glass and glow have uv 0..1 over the whole opening.
Glow is a shallow box: the plane sits 12 cm behind the glass, its thin sides repeat the border pixels, so nobody can look past it.
bed_window: Z points into the room, board at Y=0 (0.55 above the floor), glass at Z=-0.44, reveal and board included; needs an opening 1.46 x 2.30 in the wall,
curtains reach X +-1.10, Z 0.05..0.21 and end 2 cm over the floor; rod at Y=2.46. The left curtain is tied back, the right one hangs loose.
Texture sets made here (python windows.py tex): paint_old, stone_carved, bedwin.  Cloth (python windows.py cloth) is simulated once and cached beside the textures.
Command line: python windows.py demo OUTDIR (two GLBs: win_demo, bedwin_demo) | count | tex [name] | cloth [l|r]"""
import sys, os, subprocess
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from kit import _pt
import props as P

TEX = os.environ["TEXDIR"]; ZG = -.160                                  # glass
KINDS = dict(arch=(1.1, 2.6), rect=(1.1, 2.0), round=(.95, .95), tall=(1.9, 3.3), slit=(.62, 1.9), dormer=(.9, 1.3))
T_ = dict(paint_old=1.0, stone_carved=1.5, bedwin=1.0)                  # metres per tile of my own sets
BAND = dict(light=(.02, .38), heavy=(.425, .725), rot=(.76, .90), putty=(.935, .985), jamb=(.006, .238), slab=(.262, .488))     # U ranges: paint_old, stone_carved
# regions of stone_carved (2048 x 2048) and bedwin (2048 x 1024): x, y from the top left, width, height in pixels
AT = dict(acan=(1040, 16, 448, 640), face=(1504, 16, 528, 640), cfront=(1040, 680, 256, 704), cside=(1312, 680, 416, 704), rose=(1744, 680, 288, 288), shell=(1040, 1400, 992, 336), egg=(1040, 1752, 992, 124), leaf=(1040, 1892, 992, 140))
BA = dict(sill=(0, 0, 2048, 660), rope=(0, 668, 2048, 64), braid=(0, 740, 2048, 56), wing=(8, 808, 320, 208), hind=(336, 808, 220, 208), body=(564, 808, 100, 208), thread=(680, 808, 256, 208), fly=(944, 808, 96, 208))


def need(f, *job):
    """caches (carved height map, simulated cloth) live beside the textures and are made once when they are missing"""
    p = f"{TEX}/{f}"
    if not os.path.exists(p): print("windows.py: making", f, flush=True); subprocess.run([sys.executable, os.path.abspath(__file__), *job], check=True, env=dict(os.environ))
    return p


# ---- small helpers --------------------------------------------------------------------------------------------------------------------------
def tile(m): return T_.get(m, TILE.get(m, 1.0))


def front(g, n=(0, 0, 1)):
    """turn the piece so that most of it faces n"""
    p = g.V[g.F]; s = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]).sum(0) @ np.array(n, float); return g.flip() if s < 0 else g


def inward(g, c):
    """turn a reveal so that it faces the middle of the opening"""
    p = g.V[g.F]; s = (np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * (np.array([*c, 0]) - p.mean(1)) * [1, 1, 0]).sum(); return g.flip() if s < 0 else g


def clean(g):
    """drop zero area triangles, so that the numbers are exact"""
    p = g.V[g.F].astype(float); return g.keep(np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-10)


def band(g, b, rn):
    """put the U range of a piece (metres / tile) into one wear band of paint_old, at a random height"""
    lo, hi = BAND[b]; u = g.UV[:, 0]; w = u.max() - u.min(); room = max(0, hi - lo - w); g.UV = g.UV - [u.min(), 0] + [lo + room * rn.random(), rn.random()]; return g


def loft(Q, mat, crease=38):
    """surface through rows of points (n along, k across). U across, V along"""
    Q = np.asarray(Q, float); n, k = Q.shape[:2]; T = tile(mat); a = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2).mean(0))]; b = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).max(1))]
    return Geo(Q, grid_faces(n, k), np.stack(np.broadcast_arrays((a / T)[None], (b / T)[:, None]), -1), mat, crease)


def run(prof, path, mat, closed=False):
    """moulding along a path in the wall plane. prof (outward from the opening, z)"""
    path = np.asarray(path, float); path = np.c_[path, np.zeros(len(path))] if path.shape[1] == 2 else path; return front(sweep(prof, path, mat, up=(0, 0, 1), closed=closed, uvs=tile(mat)))


def ribbon(A, B, z, mat):
    """flat strip between two polylines that run the same way and may have different numbers of points: no T junctions. U across, V along"""
    A, B = np.asarray(A, float), np.asarray(B, float); a, b = _pt(A), _pt(B); L = (a[-1] + b[-1]) / 2; T = tile(mat); na, nb = len(A), len(B); wd = np.linalg.norm(A.mean(0) - B.mean(0)); i = j = 0; F = []
    ta, tb = a / a[-1], b / b[-1]
    while i < na - 1 or j < nb - 1:
        if j == nb - 1 or (i < na - 1 and ta[i + 1] <= tb[j + 1]): F.append([i, i + 1, na + j]); i += 1
        else: F.append([i, na + j + 1, na + j]); j += 1
    V = np.r_[A, B]; UV = np.stack([np.r_[np.zeros(na), np.full(nb, wd)], np.r_[ta, tb] * L], -1) / T; return front(Geo(np.c_[V, np.full(len(V), z)], F, UV, mat))


def cut(xs, n):
    """n equal parts of a range"""
    return np.linspace(xs[0], xs[1], n + 1)


def rise(kind, w): return {"rect": 0.0, "dormer": .24 * w}.get(kind, w / 2)


def head_y(kind, w, h, d=0.0):
    """height of the head curve, moved in by d, as a function of x"""
    q = rise(kind, w)
    if q == 0: return lambda x: np.full(np.shape(x), h - d, float)
    R = (w * w / 4 + q * q) / (2 * q); return lambda x: h - R + np.sqrt(np.maximum((R - d) ** 2 - np.asarray(x, float) ** 2, 0))


def head(kind, w, h, d=0.0, n=16):
    """points of the head from right to left for the opening moved in by d"""
    r = w / 2 - d; q = rise(kind, w)
    if q == 0: return np.array([[r, h - d], [-r, h - d]])
    R = (w * w / 4 + q * q) / (2 * q); a = np.arcsin(min(1, r / (R - d))); t = np.linspace(a, -a, n + 1); return np.stack([(R - d) * np.sin(t), h - R + (R - d) * np.cos(t)], -1)


def outline(kind, w, h, d=0.0, y0=0.0, n=16, jamb=1, foot=0):
    """open path right jamb -> head -> left jamb (closed ellipse for round)"""
    if kind == "round": t = np.linspace(0, 2 * np.pi, 2 * n, endpoint=False) - np.pi / 2; return np.stack([(w / 2 - d) * np.cos(t), h / 2 + (h / 2 - d) * np.sin(t)], -1)
    c = head(kind, w, h, d, n); s = c[0, 1]; ys = np.r_[y0, cut((y0 + foot, s), jamb)[:-1]] if foot else cut((y0, s), jamb)[:-1]; jamb = len(ys); return np.r_[np.stack([np.full(jamb, w / 2 - d), ys], -1), c, np.stack([np.full(jamb, d - w / 2), ys[::-1]], -1)]


def opening(kind, w, h, n=16):
    """outline of the hole for cutting wall fields: counter clockwise, not repeated at the end, starts with the two sill corners"""
    if kind == "round": return outline(kind, w, h, n=n)
    p = outline(kind, w, h, n=n); return np.r_[p[-1:], p[:-1]]


# ---- joinery --------------------------------------------------------------------------------------------------------------------------------
class Sash:
    """collects painted wood, iron and glass of one window. zf = face of the sash, zg = glass, s = +1 outside (putty) or inside (moulded bars)"""
    def __init__(s, w, h, rn, lod, zf=-.131, zg=ZG, mat="paint_old", moulded=False, tilt=.55):
        s.w, s.h, s.rn, s.lod, s.zf, s.zg, s.mat, s.moulded, s.tilt = w, h, rn, lod, zf, zg, mat, moulded, tilt; s.fr, s.gl, s.ir = [], [], []; s.e = .012 if lod == 0 else 0

    def add(s, g, b="light"): s.fr.append(band(g, b, s.rn) if s.mat == "paint_old" else g); return g

    def flat(s, A, B, b="light", z=None): return s.add(ribbon(A, B, s.zf if z is None else z, s.mat), b)

    def pane(s, poly, grid=None):
        """poly: sight line of the pane on the face of the sash (n,2) counter clockwise. putty slope or moulding down to the glass, then the pane"""
        q = np.asarray(poly, float); n = len(q)
        if s.lod == 0:
            pr = [(0, 0), (.012, 1)] if not s.moulded else [(0, 0), (.0015, .22), (.007, .32), (.0125, .62), (.014, 1)]
            R = [inset(q, d) for d, _ in pr]; Q = np.stack([np.c_[r, np.full(n, s.zf + (s.zg + .001 - s.zf) * k)] for r, (_, k) in zip(R, pr)], 1); Q = np.concatenate([Q, Q[:1]]); g = loft(Q, s.mat, 30)
            s.add(front(g), "putty" if not s.moulded else "light"); q = R[-1]
        c = q.mean(0); rn = s.rn; a, b = np.radians(rn.normal(0, s.tilt, 2)); ph = rn.random(4) * 6.28; k = rn.uniform(9, 17, 2)
        if grid and s.lod == 0:
            x0, y0 = q.min(0); x1, y1 = q.max(0); X, Y = np.meshgrid(np.linspace(x0, x1, grid[0] + 1), np.linspace(y0, y1, grid[1] + 1), indexing="ij"); V = np.stack([X.ravel(), Y.ravel()], -1); F = grid_faces(grid[0] + 1, grid[1] + 1)
        elif n == 4 or s.lod: V, F = q, np.array([[0, i, i + 1] for i in range(1, n - 1)])
        else: V = np.r_[[c], q]; F = np.array([[0, i + 1, (i + 1) % n + 1] for i in range(n)])
        d = V - c; z = s.zg + d[:, 0] * np.tan(a) + d[:, 1] * np.tan(b) + (.0006 * (np.sin(d[:, 0] * k[0] + ph[0]) + np.sin(d[:, 1] * k[1] + ph[1])) if s.lod == 0 else 0)
        s.gl.append(front(Geo(np.c_[V, z], F, np.stack([V[:, 0] / s.w + .5, V[:, 1] / s.h], -1), "glass", 60)))

    def leaf(s, x0, x1, y0, top, nx=1, ny=4, st=.048, tr=.048, br=.085, b="light", rot=1.0, door=0.0, drip=True, arc=0):
        """one casement. top(x, d) = height of its head moved in by d. door = height of a solid bottom panel"""
        rn, z, bar = s.rn, s.zf, .011 if s.lod == 0 else .020; xi = (x0 + st, x1 - st); W_ = (xi[1] - xi[0] - (nx - 1) * bar) / nx; X = [(xi[0] + i * (W_ + bar), xi[0] + i * (W_ + bar) + W_) for i in range(nx)]
        yb = y0 + br + door; yt = float(top((x0 + x1) / 2, tr)); ref = float(min(top(xi[0], tr), top(xi[1], tr))); H = ((ref if arc else yt) - yb - (ny - 1) * bar) / ny; H = H * (1.0 if not arc else .985); Y = [(yb + j * (H + bar), yb + j * (H + bar) + H) for j in range(ny)]
        m = arc if arc else 1
        for i, (a, c) in enumerate(X):
            for j, (u, v) in enumerate(Y):
                if j == ny - 1:
                    xs = np.linspace(c, a, m + 1); s.pane(np.r_[[[a, u], [c, u]], np.stack([xs, top(xs, tr)], -1)], None if arc else (2, 2))
                else: s.pane([[a, u], [c, u], [c, v], [a, v]], (2, 2))
                if j: s.flat([[a, Y[j - 1][1]], [c, Y[j - 1][1]]], [[a, u], [c, u]])
            if i:                                                       # upright bars, with a point at every crossing
                p = [q for u, v in Y for q in (u, v)]; p[-1] = None; l, r = X[i - 1][1], a; s.flat([[l, q if q is not None else float(top(l, tr))] for q in p], [[r, q if q is not None else float(top(r, tr))] for q in p])
        ys = [q for u, v in Y for q in (u, v)]
        for e, (o, k) in enumerate(((x0, xi[0]), (x1, xi[1]))):         # stiles run through
            ti, to = float(top(k, tr)), float(top(o, 0)); inner = [[k, y0 + .045]] + [[k, q] for q in ys[:-1]] + [[k, ti]] + ([[k, float(top(k, 0))]] if not arc else []); s.flat(inner, [[o, q] for q in cut((y0 + .045, to), 3 if s.lod == 0 else 1)], b)
        if arc:
            xs = np.concatenate([np.linspace(a, c, m + 1) for a, c in X]); xo = np.linspace(x0, x1, len(X) * m + 1); s.flat(np.stack([xs, top(xs, tr)], -1), np.stack([xo, top(xo, 0)], -1), b)
        else: xs = [q for a, c in X for q in (a, c)]; s.flat([[q, yt] for q in xs], [[xi[0], float(top(0, 0))], [xi[1], float(top(0, 0))]], b)
        if door:                                                        # solid raised panel under the glass of a balcony door
            g = raised_panel(xi[0], y0 + br, xi[1], y0 + br + door - .07, s.mat, z) if s.lod == 0 else quad([xi[0], y0 + br, z], [xi[1], y0 + br, z], [xi[1], yb - .07, z], [xi[0], yb - .07, z], s.mat); s.add(g, "heavy"); s.flat([[xi[0], yb - .07], [xi[1], yb - .07]], [[q, yb] for a, c in X for q in (a, c)])
        # bottom rail: sound half, then the rotten half with an eaten edge
        ya = y0 + .045; s.flat([[xi[0], ya], [xi[1], ya]], [[q, y0 + br] for q in ([q for a, c in X for q in (a, c)] if not door else xi)], "heavy"); n = 9 if s.lod == 0 else 1; xs = np.linspace(x0, x1, n + 1); eat = np.clip(rn.normal(.35, .5, n + 1), 0, 1.3) * rot; eat[[0, -1]] *= .3
        Q = np.stack([np.c_[xs, np.full(n + 1, ya + .003), np.full(n + 1, z - .002)], np.c_[xs, y0 + .012 * eat, z - .007 * eat], np.c_[xs, y0 + .010 * eat, np.full(n + 1, z - .034)]][: 3 if s.lod == 0 else 2], 1); s.add(front(loft(Q, s.mat, 50)), "rot")
        if s.lod == 0:                                                  # edges of the leaf and the drip moulding
            for o, sg in ((x0, -1), (x1, 1)): yo = float(top(o, 0)); s.add(front(loft([[[o, y, z], [o, y, z - .034]] for y in cut((y0 + .045, yo), 1)], s.mat), (sg, 0, 0)), b)
            if drip:
                l = rn.uniform(.55, 1.0) if rn.random() < .3 else 1.0; xs = np.linspace(x0 + .004, x0 + .004 + (x1 - x0 - .008) * l, 5); q = np.array([(.092, 0), (.088, .016), (.074, .028), (.062, .031), (.057, .024), (.060, 0)]); s.add(front(loft([[[x, y0 + a - .006, z + c] for a, c in q] for x in xs], s.mat, 30)), "heavy")
                for x, sg in ((xs[0], -1), (xs[-1], 1)): s.add(front(Geo([[x, y0 + a - .006, z + c] for a, c in q], [[0, i, i + 1] for i in range(1, 5)], q, s.mat), (sg, 0, 0)), "heavy")
        return X, Y

    def fan(s, cy, r0, r1, rim, cuts, hub=None, m=3, a0=0.0, a1=np.pi, k=1.0):
        """round head glazed in sectors between radii r0 and r1. rim = outer radius of the wood. k squashes it (ellipse)"""
        b = .0055 if s.lod == 0 else .010; pt = lambda r, t: np.stack([r * np.cos(t), cy + r * k * np.sin(t)], -1); T = np.linspace(a0, a1, cuts + 1); full = a1 - a0 > 6; seg = []
        for i in range(cuts):
            e0, e1 = (b / r1, b / r0) ; lo = 0 if (i == 0 and not full) else 1; hi = 0 if (i == cuts - 1 and not full) else 1
            to = np.linspace(T[i] + lo * e0, T[i + 1] - hi * e0, m + 1); mi = max(1, m // 2 if r0 < .45 * r1 else m); ti = np.linspace(T[i] + lo * e1, T[i + 1] - hi * e1, mi + 1); s.pane(np.r_[pt(r1, to), pt(r0, ti)[::-1]]); seg.append((to, ti))
        for i in range(cuts if full else cuts - 1): j = (i + 1) % cuts; s.flat([pt(r0, seg[i][1][-1]), pt(r1, seg[i][0][-1])], [pt(r0, seg[j][1][0]), pt(r1, seg[j][0][0])])
        o = np.concatenate([a for a, _ in seg]); i_ = np.concatenate([a for _, a in seg]);
        if full: o = np.r_[o, o[:1] + 2 * np.pi]; i_ = np.r_[i_, i_[:1] + 2 * np.pi]
        s.flat(pt(r1, o), pt(rim, np.linspace(o[0], o[-1], cuts * m + 1))); return pt(r0, i_), i_

    def iron(s, g): s.ir.append(g)


def inset(q, d):
    """polygon (counter clockwise) moved in by d"""
    q = np.asarray(q, float); a = q - np.roll(q, 1, 0); b = np.roll(q, -1, 0) - q; a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-12; b /= np.linalg.norm(b, axis=1, keepdims=True) + 1e-12
    na, nb = np.stack([-a[:, 1], a[:, 0]], -1), np.stack([-b[:, 1], b[:, 0]], -1); m = na + nb; m /= np.maximum((m * na).sum(1, keepdims=True), .3); return q + m * d


def plate(x0, y0, x1, y1, z, t, mat="iron"):
    """thin plate lying on a surface, back open (10 tris)"""
    g = []; c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; T = tile(mat); g.append(Geo([[*p, z + t] for p in c], [[0, 1, 2], [0, 2, 3]], np.array(c) / T, mat))
    for i in range(4): a, b = c[i], c[(i + 1) % 4]; L = np.hypot(b[0] - a[0], b[1] - a[1]); g.append(Geo([[*a, z], [*b, z], [*b, z + t], [*a, z + t]], [[0, 1, 2], [0, 2, 3]], np.array([[0, 0], [L, 0], [L, t], [0, t]]) / T, mat))
    return merge(g)


def hinge(x, y, z, l=.072, r=.0075): return clean(lathe([[0, 0], [r, .002], [r, l - .002], [0, l]], 6, "iron")).rot("x", -90).mv(x, y - l / 2, z)


def stay(x, y, z, l, sg, rn):
    """iron casement stay: flat bar with a curled end, on two pins"""
    a = rn.uniform(-3, 9); p = [[0, 0, 0], [l * .55, 0, 0], [l * .90, 0, .001], [l * .97, .004, .006], [l, .014, .012], [l * .975, .022, .012]]; g = tube(p, [.0055, .0052, .005, .0048, .0045, .003], 5, "iron", caps=False); g.V[:, 2] *= .7
    g = merge([g, clean(lathe([[.0045, -.010], [.0055, .012], [0, .015]], 6, "iron"))]); g.rot("z", a);
    if sg < 0: g.sc(-1, 1, 1)
    return g.mv(x, y, z)


def window(kind, w=None, h=None, seed=0, lod=0):
    """one window seen from outside -> dict(frame, glass, glow)"""
    w, h = w or KINDS[kind][0], h or KINDS[kind][1]; rn = np.random.default_rng(seed * 101 + 7); L = lod == 0; f = .050; S = Sash(w, h, rn, lod); n = {"round": 12}.get(kind, 14) if L else 8; n = n if L else n // (2 if kind == "round" else 1)
    pr = [(-f, -.165), (-f, -.119), (-f + .005, -.109), (.012, -.108)] if L else [(-f, -.165), (-f, -.110), (.012, -.108)]
    S.add(run(pr, outline(kind, w, h, 0, .022, n, 3 if L else 1), "paint_old", closed=kind == "round"), "light")
    i = f - .002; xa, sill = w / 2 - i, .034                             # casement line, top of the wooden sill
    def cill(depth=.062):
        k = 9 if L else 1; xs = np.linspace(-w / 2 - .01, w / 2 + .01, k + 1); e = np.clip(rn.normal(.3, .5, k + 1), 0, 1.3) if L else np.zeros(2)
        S.add(front(loft([[[x, .046, -.20], [x, .024 - .004 * q, -depth - .010 * q], [x, .018 - .004 * q, -depth + .003 - .012 * q], [x, .000, -depth - .004 * q]] for x, q in zip(xs, e)], "paint_old", 40), (0, 1, 1)), "heavy")
    if kind in ("arch", "rect", "tall"):
        cill(); sp = h - w / 2 if kind != "rect" else h * .755; tb = .056; flat_ = lambda y: (lambda x, d: np.full(np.shape(x), y - d, float)); door = {"tall": .62}.get(kind, 0); lw = xa; nx = 2 if lw > .62 else 1; ny = max(2, int(round((sp - tb - sill - door) / .44)))
        for a, b in ((-xa, -.001), (.001, xa)): S.leaf(a, b, sill, flat_(sp - tb / 2), nx, ny, rot=rn.uniform(.3, 1), door=door, br=.085 if not door else .11, b="light")
        q = np.array([(-.034, .000), (-.030, .016), (-.012, .021), (.004, .034), (.022, .036), (.028, .024), (.032, .0)]) if L else np.array([(-.032, 0), (-.030, .018), (.028, .026), (.032, 0)]); xs = np.linspace(-xa - .002, xa + .002, 3 if L else 2)
        S.add(front(loft([[[x, sp + a, S.zf + b] for a, b in q] for x in xs], "paint_old", 30)), "heavy")                  # transom with a drip nose
        if kind == "rect":
            top = flat_(h - i)
            for a, b in ((-xa, -.001), (.001, xa)): S.leaf(a, b, sp + tb / 2 - .004, top, nx, 1, br=.05, rot=.15, drip=False)
        else:
            y = sp + tb / 2 - .004; r = np.sqrt(max(xa ** 2 - 0 * y, 0)); r1 = r - .042; k = (h - i - y) / r; k1 = (h - i - .042 - y) / r1; hub = .085 if kind == "arch" else .40; c = 3 if kind == "arch" else 5
            S.flat([[q, y + .040] for q in ([r1, hub, hub - .011, .10, -.10, .011 - hub, -hub, -r1] if kind == "tall" and L else [r1, hub, -hub, -r1])], [[r, y], [-r, y]], "heavy"); fan(S, y + .040, hub, r1, r, c, (h - i - .042 - y - .040) / r1, (h - i - y - .040) / r, 4 if L else 2, kind == "tall")
        if L:
            m = [(-.021, 0), (-.018, .006), (-.010, .008), (-.007, .015), (.007, .015), (.010, .008), (.018, .006), (.021, 0)]                                # moulding over the meeting stiles
            S.add(front(loft([[[a, y, S.zf + b] for a, b in m] for y in cut((sill + .01, sp - tb / 2), 2)], "paint_old", 30)), "light"); hy = sill + (.44 * (sp - sill) if not door else .98); S.iron(plate(.030, hy - .055, .052, hy + .055, S.zf, .003)); S.iron(clean(tube(catmull([[.041, hy + .012, S.zf + .003], [.041, hy + .012, S.zf + .030], [.046, hy - .010, S.zf + .040], [.052, hy - .062, S.zf + .036]], 3), .0055, 6, "iron")))
            for sx in (-1, 1):
                for y in (sill + .20, sp - .22): S.iron(hinge(sx * (xa + .001), y, S.zf + .003))
                for ex in (-1, 1): x = sx * (xa / 2 + ex * (xa / 2 - .012)); S.iron(plate(min(x, x - ex * .10), sill + .100, max(x, x - ex * .10), sill + .118, S.zf, .0025)); S.iron(plate(min(x, x - ex * .018), sill + .118, max(x, x - ex * .018), sill + .20, S.zf, .0025))
                if kind != "tall": S.iron(stay(sx * .10, sill + .034, S.zf + .034, .26, sx, rn))
    elif kind in ("slit", "dormer"):
        cill(); top = lambda x, d: head_y(kind, w, h, i + d)(x); sg = 6 if L else 3; sp = head(kind, w, h, i)[0, 1]
        if kind == "slit": S.leaf(-xa, xa, sill, top, 2, max(2, int(round((sp - sill) / .36))) + 1, st=.044, tr=.044, arc=sg, rot=rn.uniform(.3, 1))
        else:
            for a, b in ((-xa, -.001), (.001, xa)): S.leaf(a, b, sill, top, 1, 3, st=.044, tr=.044, arc=sg, rot=rn.uniform(.3, 1))
        if L:
            for y in (sill + .16, sp - .16): S.iron(hinge(xa + .001, y, S.zf + .003))
            x = -xa + .024 if kind == "slit" else .024; hy = sill + .46 * h; S.iron(plate(x - .010, hy - .045, x + .010, hy + .045, S.zf, .003)); S.iron(clean(tube([[x, hy, S.zf], [x, hy, S.zf + .026], [x, hy - .010, S.zf + .034], [x, hy - .055, S.zf + .032]], .005, 6, "iron")))
    else:                                                               # oculus: ring, four bars, small round pane in the middle
        k = h / w; r = xa; r1 = r - .040; full = 2 * np.pi; hub = .30 * r1; S_ = S; inner, t = S.fan(h / 2, hub, r1, r, 4, m=4 if L else 2, a0=np.pi / 4, a1=np.pi / 4 + full, k=k); hr = hub - (.011 if L else .02); m = 12 if L else 8; a = np.linspace(t[0], t[0] + full, m + 1); c = np.stack([hr * np.cos(a), h / 2 + hr * k * np.sin(a)], -1)
        S.flat(inner, c); S.pane(c[:-1])
    fr = merge([clean(g) for g in S.fr + S.ir]); o = opening(kind, w, h, n if kind != "round" else (12 if L else 8)); uv = np.stack([o[:, 0] / w + .5, o[:, 1] / h], -1); m = len(o); zb = ZG - .12; back = front(Geo(np.c_[o, np.full(m, zb)], [[0, a, a + 1] for a in range(1, m - 1)], uv, "glow"))
    side = Geo(np.r_[np.c_[o, np.full(m, zb)], np.c_[o, np.full(m, ZG - .012)]], [t for a in range(m) for t in ([a, (a + 1) % m, m + (a + 1) % m], [a, m + (a + 1) % m, m + a])], np.r_[uv, uv], "glow").flip()
    return dict(frame=fr, glass=merge(S.gl), glow=merge([back, side]))


def fan(S, cy, hub, r1, r, c, k1, k0, m, two):
    """half round light over a transom; two = second small ring of panes (balcony door)"""
    b = .0055 if S.lod == 0 else .010; pt = lambda q, t, k: np.stack([q * np.cos(t), cy + q * k * np.sin(t)], -1); tiers = [(hub, r1, c)] + ([(.10, hub - 2 * b, 3)] if two else []); lines = []
    for r0, r2, cc in tiers:
        T = np.linspace(0, np.pi, cc + 1); mi = max(1, m // 2); segs = []
        for i in range(cc):
            lo, hi = float(i > 0), float(i < cc - 1); to = np.linspace(T[i] + lo * b / r2, T[i + 1] - hi * b / r2, m + 1); ti = np.linspace(T[i] + lo * b / r0, T[i + 1] - hi * b / r0, mi + 1); S.pane(np.r_[pt(r2, to, k1), pt(r0, ti, k1)[::-1]]); segs.append((to, ti))
        for i in range(cc - 1): S.flat([pt(r0, segs[i][1][-1], k1), pt(r2, segs[i][0][-1], k1)], [pt(r0, segs[i + 1][1][0], k1), pt(r2, segs[i + 1][0][0], k1)])
        lines.append((pt(r2, np.concatenate([a for a, _ in segs]), k1), pt(r0, np.concatenate([a for _, a in segs]), k1)))
    a = np.linspace(0, np.pi, c * m + 1); S.flat(lines[0][0], pt(r, a, k0))
    if two: S.flat(lines[0][1], lines[1][0])
    e = lines[-1][1]; z = S.zf; g = Geo(np.r_[[[0, cy, z + (.016 if S.lod == 0 else 0)]], np.c_[e, np.full(len(e), z)]], [[0, i, i + 1] for i in range(1, len(e))], np.r_[[[0, cy]], e], "paint_old", 60); S.add(front(g), "heavy")


# ---- carved stone ---------------------------------------------------------------------------------------------------------------------------
ARCHI = np.array([(0, .024), (.006, .031), (.052, .033), (.055, .045), (.106, .047), (.114, .060), (.132, .073), (.152, .076), (.155, 0)])
ARCHI1 = np.array([(0, .032), (.110, .046), (.152, .076), (.155, 0)])
SC = "stone_carved"


def stone(g, rn, b="slab"):
    """plain part of the carved sheet: 'jamb' has stains running along V and a joint every 0.375 m, 'slab' has neither"""
    return band(g, b, rn)


def reg(n, s, t, A=AT, wh=(2048, 2048)):
    """uv of a point (s right, t up, 0..1) inside a region of an atlas"""
    x, y, w, h = A[n]; return np.stack([(x + np.asarray(s, float) * w) / wh[0], 1 - (y + (1 - np.asarray(t, float)) * h) / wh[1]], -1)


def carve(n, s, t):
    """height 0..1 of the carving at s, t"""
    from scipy.ndimage import map_coordinates
    if "stone_h" not in P._c: P._c["stone_h"] = np.load(need("stone_h.npy", "tex", SC)).astype(np.float32)
    x, y, w, h = AT[n]; return map_coordinates(P._c["stone_h"], [y + (1 - np.asarray(t, float)) * (h - 1), x - 1024 + np.asarray(s, float) * (w - 1)], order=1, mode="nearest")


def side(pts, uv, n, rn=None):
    """flat polygon as a fan of triangles facing n"""
    return front(Geo(pts, [[0, i, i + 1] for i in range(1, len(pts) - 1)], uv, SC), n)


def keystone(w, h, d, rn, lod, art="acan", relief_=.034):
    """wedge with a carved front, foot at y=0, back on the wall"""
    ny, nx = (12, 8) if lod == 0 else (1, 1); y = np.linspace(0, h, ny + 1); s = np.linspace(0, 1, nx + 1); hw = np.interp(y, [0, h], [w * .40, w * .5]); X = (s[None] - .5) * 2 * hw[:, None]; Y = np.repeat(y[:, None], nx + 1, 1); t = np.repeat((y / h)[:, None], nx + 1, 1); S_ = np.repeat(s[None], ny + 1, 0); Z = np.full(X.shape, d)
    if lod == 0: Z = d + carve(art, S_, t) * relief_; Z[:, [0, -1]] = d - .003; Z[[0, -1]] = d - .003
    else: Z += relief_ * .35
    g = [front(Geo(np.stack([X, Y, Z], -1), grid_faces(ny + 1, nx + 1), reg(art, S_, t), SC, 60))]
    for q, sg in ((0, -1), (-1, 1)):
        g.append(stone(front(loft([[[X[j, q], y[j], 0], [X[j, q], y[j], Z[j, q]]] for j in (0, -1)], SC), (sg, 0, 0)), rn)); g.append(stone(front(loft([[[X[q, j], y[q], 0], [X[q, j], y[q], Z[q, j]]] for j in (0, -1)], SC), (0, sg, 0)), rn))
    return merge(g)


def console(w, h, d, rn, lod):
    """scroll bracket with a leaf down its front, top at y=0. side outline (z, y)"""
    q = np.array([(0, 0), (d, 0), (d * 1.03, -h * .07), (d * .99, -h * .19), (d * .80, -h * .33), (d * .58, -h * .46), (d * .47, -h * .60), (d * .48, -h * .73), (d * .54, -h * .84), (d * .42, -h * .95), (d * .18, -h), (0, -h * .97)]) if lod == 0 else np.array([(0, 0), (d, 0), (d * .95, -h * .22), (d * .47, -h * .60), (d * .50, -h * .88), (0, -h)])
    s = np.array([0, .20, .5, .80, 1]) if lod == 0 else np.array([0, 1.]); c = q[1:]; l = _pt(c); t = 1 - l / l[-1]; S_, Tt = np.meshgrid(s, t, indexing="ij"); nr = np.gradient(c, axis=0); nr = np.stack([-nr[:, 1], nr[:, 0]], -1); nr /= np.linalg.norm(nr, axis=1, keepdims=True); amp = (carve("cfront", S_, Tt) * .013 * np.array([0, 1, 1, 1, 0])[:, None]) if lod == 0 else np.zeros(S_.shape)
    if lod == 0: amp[:, [0, -1]] = 0
    V = np.stack([(S_ - .5) * w, c[None, :, 1] + amp * nr[None, :, 1], c[None, :, 0] + amp * nr[None, :, 0]], -1); g = [front(Geo(V, grid_faces(len(s), len(c)), reg("cfront", S_, Tt), SC, 60), (0, -.3, 1))]
    for x, sg in ((-w / 2, -1), (w / 2, 1)): g.append(side(np.c_[np.full(len(q), x), q[:, 1], q[:, 0]], reg("cside", q[:, 0] / d * .92 + .02, 1 + q[:, 1] / h), (sg, 0, 0)))
    return merge(g)


def slab(x0, x1, prof, rn, n=3, ends=True, chip=0.0):
    """horizontal moulded stone, prof (z, y) from the top back edge over the front to the lower back edge. chip = bites out of the front edge"""
    prof = np.asarray(prof, float); xs = np.linspace(x0, x1, n + 1); Q = np.array([[[x, b, a] for a, b in prof] for x in xs])
    if chip:
        e = prof[:, 0] > prof[:, 0].max() * .9; k = np.clip(rn.normal(.12, .35, n + 1), 0, 1.2)[:, None] * chip; Q[:, e, 2] -= k * .6; Q[:, e, 1] += np.where(prof[e, 1] > prof[e, 1].mean(), -1, .4)[None] * k * .5
    g = [stone(front(loft(Q, SC, 35)), rn)]
    if ends:
        for i, s in ((0, -1), (-1, 1)): g.append(stone(side(Q[i], Q[i][:, [2, 1]] / 1.5, (s, 0, 0)), rn))
    return merge(g)


def strip(n, x0, x1, y0, y1, z, L=.42, tilt=0.0):
    """run of carved egg and dart or leaf band: whole repeats, uv starts again on every piece"""
    k = max(1, int(round((x1 - x0) / L))); xs = np.linspace(x0, x1, k + 1); g = []
    for a, b in zip(xs[:-1], xs[1:]): g.append(front(Geo([[a, y0, z], [b, y0, z], [b, y1, z + tilt], [a, y1, z + tilt]], [[0, 1, 2], [0, 2, 3]], reg(n, [0, 1, 1, 0], [.02, .02, .98, .98]), SC)))
    return merge(g)


def surround(kind, w=None, h=None, seed=0, lod=0, pediment=False):
    """carved limestone around the opening -> Geo: moulded architrave, keystone, sill on two brackets, reveal 0.22 deep. pediment only for rect"""
    w, h = w or KINDS[kind][0], h or KINDS[kind][1]; rn = np.random.default_rng(seed * 77 + 5); L = lod == 0; s = {"slit": .72, "round": .80, "dormer": .85, "tall": 1.25}.get(kind, 1.0); pr = (ARCHI if L else ARCHI1) * s; aw = .155 * s; n = 12 if L else 8; gs = []; rd = kind == "round"
    pth = outline(kind, w, h, 0, -.014, 10 if rd and L else 6 if rd else n, 2 if L else 1, .05 if L else 0); mid = (0, h * .45 if not rd else h / 2)
    gs.append(stone(inward(run([(0, -.22), (0, pr[0, 1])], pth, SC, closed=rd), mid), rn, "jamb")); gs.append(stone(run(pr, pth, SC, closed=rd), rn, "jamb"))
    if not rd and kind != "tall" or kind == "tall":
        if not rd:
            e = aw + .055; q = [(-.22, 0), (.030, -.004), (.108, -.012), (.114, -.018), (.114, -.052), (.106, -.060), (.096, -.066), (.080, -.080), (.055, -.090), (0, -.092)] if L else [(-.22, 0), (.110, -.012), (.114, -.055), (.055, -.090), (0, -.092)]
            gs.append(slab(-w / 2 - e, w / 2 + e, q, rn, 6 if L else 1, chip=.010 if L else 0))
            if kind in ("arch", "rect"):
                for x in (-1, 1): gs.append(console(.110, .26, .092, rn, lod).mv(x * (w / 2 + aw * .5), -.090, 0))
    art = "face" if kind == "tall" or (kind == "arch" and seed % 3 == 0) else "acan"
    if rd:
        for a, q in ((0, 1.0), (90, .78), (180, .86), (270, .78)): gs.append(keystone(.125 * q + .02, aw + .055, .070, rn, lod if a in (0,) else 1, "acan", .026).mv(0, h / 2 - .012, 0).rot("z", a).mv(0, h / 2, 0))
    else: kw, kh = {"slit": (.13, .21), "dormer": (.15, .21), "tall": (.31, .42)}.get(kind, (.20, .29)); gs.append(keystone(kw, kh, .092 * max(s, .85), rn, lod, art, .05 if kind == "tall" else .036).mv(0, h - .015, 0))
    if kind == "rect":                                                   # hood; pediment on the centre block
        y = h + aw + .02; b = w / 2 + aw + .05; cor = np.array([(0, .118), (.118, .112), (.122, .104), (.122, .086), (.104, .074), (.090, .068), (.070, .030), (.058, .022), (.054, .008), (0, .004)] if L else [(0, .118), (.120, .110), (.122, .086), (.060, .022), (0, .004)]); gs.append(slab(-b, b, cor + [0, y], rn, 4 if L else 1, chip=.008 if L else 0))
        if L: gs.append(strip("egg", -b + .05, b - .05, y + .029, y + .070, .074, .34, .018))
        if pediment:
            y1 = y + .114; rs = .40 * b; a = np.arctan2(rs, b); l = b / np.cos(a); k = cor * [1, .72] + [0, -.012]
            for sg in (-1, 1):                                             # raking cornices, cut upright at the ridge
                Q = np.array([[[x, v, z] for z, v in k] for x in (0, l * .5, l)]); g = Q.reshape(-1, 3); X = g[:, 0] * np.cos(a) - g[:, 1] * np.sin(a) - b; Y = g[:, 0] * np.sin(a) + g[:, 1] * np.cos(a); m = np.arange(len(g)) >= 2 * len(k); Y = np.where(m, rs + g[:, 1] / np.cos(a), Y); X = np.where(m, 0, X); Q = np.stack([X * -sg, Y + y1, g[:, 2]], -1).reshape(Q.shape); gs.append(stone(front(loft(Q, SC, 35)), rn)); gs.append(stone(side(Q[0], Q[0][:, [2, 1]] / 1.5, (sg, 0, 0)), rn))
            if L:
                xs = np.linspace(-1, 1, 15); T = np.linspace(0, 1, 5); X, U = np.meshgrid(xs * b * .97, T, indexing="ij"); Y = y1 - .004 + U * np.maximum(rs * (1 - np.abs(xs))[:, None], .004); st = np.clip(X / (b * 1.0) * .5 + .5, 0, 1), np.clip((Y - y1) / (rs * .92), 0, 1); Z = .014 + carve("shell", *st) * .045 * np.minimum(1, (1 - U) * 4) ; g = front(Geo(np.stack([X, Y, Z], -1), grid_faces(15, 5), reg("shell", *st), SC, 60))
            else: g = side([[-b * .97, y1 - .004, .024], [b * .97, y1 - .004, .024], [0, y1 + rs, .024]], reg("shell", [0, 1, .5], [0, 0, 1]), (0, 0, 1))
            gs.append(g)
    if kind == "arch" and L:                                             # impost blocks where the curve starts
        for x in (-1, 1): gs.append(slab(-aw / 2 - .012, aw / 2 + .012, [(0, .045), (.086, .045), (.092, .038), (.092, .012), (.080, .002), (.080, -.040), (.074, -.045), (0, -.045)], rn, 1).mv(x * (w / 2 + aw / 2 + .010), h - w / 2, 0))
    if kind == "dormer":                                                 # curved hood and scroll wings
        W_, H_ = w + 2 * aw, h + aw; p = head("dormer", W_, H_, 0, 10 if L else 5); p = np.r_[[[p[0, 0] + .06, p[0, 1] - .004]], p, [[p[-1, 0] - .06, p[-1, 1] - .004]]]; hd = np.array([(0, .02), (.012, .032), (.020, .058), (.036, .074), (.046, .100), (.064, .104), (.070, .096), (.074, 0)] if L else [(0, .02), (.040, .080), (.066, .104), (.074, 0)]); gs.append(stone(run(hd, p, SC), rn))
        for sg in (-1, 1):
            t = np.linspace(0, 1, 9 if L else 4); ox = aw + .035 + .22 * (1 - t) ** 1.7 + .02 * np.sin(t * 9); oy = t * h * .74; I = np.stack([np.full(len(t), w / 2 + aw * .9), oy], -1); O = np.stack([w / 2 + ox, oy], -1); V = np.r_[I, O]; m = len(t); F = [f for i in range(m - 1) for f in ([i, m + i, m + i + 1], [i, m + i + 1, i + 1])]
            uv = reg("cside", np.r_[np.zeros(m) + .03, np.clip((O[:, 0] - I[:, 0]) / .27, 0, 1)], np.r_[t, t]); g = front(Geo(np.c_[V, np.full(2 * m, .052)], F, uv, SC)); r = stone(front(loft([[[a, b_, .052], [a, b_, 0]] for a, b_ in O], SC, 50), (1, 0, 0)), rn); g = merge([g, r]); gs.append(g if sg > 0 else g.sc(-1, 1, 1))
    return merge([clean(g) for g in gs])


def shutters(w=1.1, h=2.0, seed=0, lod=0):
    """two louvred shutters folded back beside the opening -> dict(fixed, loose, pivot). loose (right one) hangs from its top hinge"""
    rn = np.random.default_rng(seed + 900); sw = w / 2 - .004; t = .034
    def one(k):
        g = []; st = .062; add = lambda q, b="heavy": g.append(band(clean(q), b, rn)); zs = t / 2
        for x in (st / 2, sw - st / 2): add(front(loft([[[x - st / 2, y, -zs], [x - st / 2, y, zs], [x + st / 2, y, zs], [x + st / 2, y, -zs]] for y in cut((0, h), 3 if lod == 0 else 1)], "paint_old")))
        rails = [(0, .11), (h * .46, h * .46 + .07), (h - .075, h)]
        for a, b in rails: add(front(loft([[[x, a, -zs], [x, a, zs - .002], [x, b, zs - .002], [x, b, -zs]] for x in (st, sw - st)], "paint_old")), "heavy" if a else "rot")
        for (a, b), (c, d) in zip(rails[:-1], rails[1:]):
            m = int(round((c - b) / (.045 if lod == 0 else .09))); p = (c - b) / m
            for i in range(m):
                if lod == 0 and rn.random() < .07: continue
                y = b + (i + .5) * p; q = rn.normal(0, .12); s_ = rn.normal(0, .006) if rn.random() < .15 else 0; dy, dz = p * .62, .013
                add(front(loft([[[x, y - dy + e, dz - .004], [x, y - dy + e, dz], [x, y + dy + e, -dz]] for x, e in ((st, s_), (sw - st, -s_))], "paint_old"), (0, .3, 1)), "heavy" if rn.random() > .25 else "rot")
        for y in (.24, h - .24): g.append(plate(-.010, y - .014, sw * .55, y + .014, zs, .003)); g.append(hinge(-.008, y, zs - .004, .08, .009))
        return merge(g)
    x = w / 2 + .012; z = .095; a = one(0).rot("y", -4).sc(-1, 1, 1).mv(-x, 0, z); b = one(1); pv = [x, h - .24, z + .012]; b.mv(.008, -(h - .24), -.012).rot("z", -11).rot("x", -3).rot("y", 9).mv(*pv); return dict(fixed=a, loose=b, pivot=pv)


# ---- Muskin's window from inside --------------------------------------------------------------------------------------------------------------
BW, BH, BZ = 1.46, 2.30, -.44                                           # opening, glass behind the wall plane of the room
ROD, ROD_Z, HOOK, TIE = 2.46, .125, 2.427, .62                          # rod axis, height where the cloth hangs from the rings, height of the tie


def simulate(sd):
    """Blender's cloth solver, once per curtain: 14 pinned rings slide together on the rod, the cloth falls and folds; the left one ('l') is pulled to its hook"""
    import bpy, time
    t0 = time.time(); tied = sd == "l"; rn = np.random.default_rng(31 if tied else 58); W, H_ = 1.74, (3.05 if tied else 2.945); nx, ny, F = 104, 124, 128; L = W / 13; per = nx // 13
    def bump(c, l, sg):
        t = np.linspace(0, 1, 201); lo, hi = 0, l
        for _ in range(40):
            A = (lo + hi) / 2; k = _pt(np.stack([c * t, A * np.sin(np.pi * t)], -1)); lo, hi = (A, hi) if k[-1] < l else (lo, A)
        q = np.linspace(0, k[-1], per + 1); return np.interp(q, k, c * t), sg * np.interp(q, k, A * np.sin(np.pi * t))
    sg = np.where(np.arange(13) % 2, 1.0, -1.0) * np.where(rn.random(13) < .16, -1, 1)
    def row(X, l, z0):
        x, z = [X[0]], [z0]
        for k in range(13): a, b = bump(X[k + 1] - X[k], l * rn.uniform(.93, 1.0), sg[k]); x += list(X[k] + a[1:]); z += list(z0 + b[1:])
        return np.array(x), np.array(z)
    sp = lambda a, b, r: a + (b - a) * np.r_[0, np.cumsum(g := rn.uniform(1 - r, 1 + r, 13))] / g.sum()
    X0, X1 = sp(-.06, 1.07, .10), sp(.50, 1.07, .55) if tied else sp(.38, 1.07, .55); s = np.linspace(0, W, nx + 1); t = np.linspace(0, H_, ny + 1); x0, z0 = row(X0, L, ROD_Z)
    P0 = np.zeros((ny + 1, nx + 1, 3)); P0[..., 0] = x0; P0[..., 1] = HOOK - t[:, None]; P0[..., 2] = z0; from scipy.ndimage import gaussian_filter as gf
    P0[..., 2] += gf(rn.normal(size=P0.shape[:2]), (9, 3)) * .05; P0[0, :, 2] = z0; P1 = P0.copy(); pc = np.arange(14) * per; P1[0, pc, 0] = X1; P1[0, pc, 2] = ROD_Z + rn.normal(0, .004, 14); jt = int(round(1.905 / H_ * ny)); pin = [(0, i) for i in pc]
    if tied: xt, zt = row(sp(.925, 1.040, .5), L * .72, .118); P1[jt, :, 0] = xt; P1[jt, :, 1] = TIE + .030 * np.linspace(-1, 1, nx + 1); P1[jt, :, 2] = np.clip(zt, .058, .19); pin += [(jt, i) for i in range(nx + 1)]
    b_ = lambda Q: np.stack([Q[..., 0], -Q[..., 2], Q[..., 1]], -1).reshape(-1, 3)                                                             # local -> Blender
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, F; f = grid_faces(ny + 1, nx + 1); q = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new("c"); me.from_pydata(b_(P0).tolist(), [], q); me.update(); ob = bpy.data.objects.new("c", me); sc.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob
    ob.shape_key_add(name="Basis"); fl = ob.shape_key_add(name="flat"); S_, T_x = np.meshgrid(s, t); fl.data.foreach_set("co", b_(np.stack([S_, HOOK - T_x, np.full(S_.shape, .1)], -1)).astype(np.float32).ravel()); k = ob.shape_key_add(name="end"); k.data.foreach_set("co", b_(P1).astype(np.float32).ravel())
    for fr, v in ((1, 0), (62, 1)): k.value = v; k.keyframe_insert("value", frame=fr)
    vg = ob.vertex_groups.new(name="pin"); vg.add([int(j * (nx + 1) + i) for j, i in pin], 1.0, "REPLACE")
    m = ob.modifiers.new("cloth", "CLOTH"); st, co = m.settings, m.collision_settings
    for o, kv in ((st, dict(quality=9, mass=.32, tension_stiffness=55, compression_stiffness=45, shear_stiffness=14, bending_stiffness=1.6, tension_damping=8, compression_damping=8, shear_damping=6, bending_damping=.8, air_damping=1.8, vertex_group_mass="pin", pin_stiffness=1.0)), (co, dict(use_collision=True, distance_min=.006, use_self_collision=True, self_distance_min=.007, collision_quality=3, self_friction=4, friction=4))):
        for a, v in kv.items():
            try: setattr(o, a, v)
            except Exception as e: print("  cloth setting", a, e)
    st.rest_shape_key = fl; m.point_cache.frame_start, m.point_cache.frame_end = 1, F
    for x, y, z in (((-.6, 2.4), (-1.2, 3.2), (-.2, .045)), ((-.6, .805), (-.045, .0), (-.1, .064)), ((-.6, 2.4), (-.75, -.548), (-.2, 1.2))):             # wall, board, floor
        bpy.ops.mesh.primitive_cube_add(size=1, location=(sum(x) / 2, -sum(z) / 2, sum(y) / 2)); o = bpy.context.object; o.scale = (x[1] - x[0], z[1] - z[0], y[1] - y[0]); o.modifiers.new("k", "COLLISION"); o.collision.thickness_outer = .008; o.collision.cloth_friction = 4
    bpy.ops.object.effector_add(type="TURBULENCE", location=(.5, -.4, 1)); w = bpy.context.object.field; w.strength = 2.2; w.size = .5; w.noise = 1.0; w.keyframe_insert("strength", frame=1); w.strength = 0; w.keyframe_insert("strength", frame=78)
    bpy.context.view_layer.update()
    for fr in range(1, F + 1):
        sc.frame_set(fr)
        if fr % 16 == 0 or fr == F:
            e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); mm = e.to_mesh(); v = np.empty(len(mm.vertices) * 3, np.float32); mm.vertices.foreach_get("co", v); v = v.reshape(ny + 1, nx + 1, 3); Q = np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1).astype(float); print(f"  cloth {sd} frame {fr} {time.time()-t0:.0f}s x {Q[...,0].min():.2f}..{Q[...,0].max():.2f} y {Q[...,1].min():.2f}..{Q[...,1].max():.2f} z {Q[...,2].min():.3f}..{Q[...,2].max():.3f}", flush=True)
            np.savez_compressed(f"{TEX}/win_cloth_{sd}_raw.npz", Q=Q, s=s, t=t, pins=P1[0, pc], jt=jt)
    finish(sd)


def finish(sd, nc=82, nr=27):
    """simulated grid -> light mesh: rows and columns go where the cloth bends, back side only where somebody in the room can see it"""
    from scipy.ndimage import gaussian_filter as gf
    from scipy.interpolate import RectBivariateSpline as RS
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    d = np.load(f"{TEX}/win_cloth_{sd}_raw.npz"); Q, s, t, tied = d["Q"], d["s"], d["t"], sd == "l"; Q = np.stack([gf(Q[..., i], .55, mode="nearest") for i in range(3)], -1)
    y0 = np.median(Q[-1, :, 1]); a = TIE if tied else HOOK; m = Q[..., 1] < a; Q[..., 1] = np.where(m, a - (a - Q[..., 1]) * (a + .515) / (a - y0), Q[..., 1]); Q[..., 1] = np.maximum(Q[..., 1], -.535)
    f = [RS(t, s, Q[..., i], kx=3, ky=3) for i in range(3)]; ev = lambda T, S: np.stack([q(T, S) for q in f], -1)
    def nodes(x, n, ax, fixed):
        k = np.linalg.norm(np.gradient(np.gradient(Q, x, axis=ax), x, axis=ax), axis=2).mean(1 - ax); k = np.sqrt(gf(k, 1.0) + .10 * k.mean()); c = np.r_[0, np.cumsum((k[1:] + k[:-1]) / 2 * np.diff(x))]; p = np.interp(np.linspace(0, c[-1], n + 1), c, x)
        for v in fixed: p[np.argmin(abs(p - v))] = v
        return np.unique(p)
    S = nodes(s, nc, 1, [.030]); T = nodes(t, nr, 0, [1.0, 2.0]); V = ev(T, S); ny, nx = len(T), len(S); F = grid_faces(ny, nx); U = np.stack(np.broadcast_arrays(S[None], t[-1] - T[:, None]), -1).reshape(-1, 2); V = V.reshape(-1, 3); fn = lambda F: np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if fn(F).sum(0)[2] < 0: F = F[:, ::-1]
    n = fn(F); N = np.zeros_like(V); [np.add.at(N, F[:, i], n) for i in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; c = V[F].mean(1); bv = BVHTree.FromPolygons(V.tolist(), F.tolist()); seen = np.zeros(len(F), bool)
    for ex in (-2.4, -1.2, -.3, .5, 1.3, 2.4):
        for ey in (1.10, .35):
            for ez in (.40, 1.0, 2.4, 4.2):
                e = np.array([ex, ey, ez]); r = e - c; l = np.linalg.norm(r, axis=1); r /= l[:, None]
                for i in np.flatnonzero(~seen & ((r * n).sum(1) < -.04)):
                    o = c[i] + r[i] * .0015 - n[i] * .0008; seen[i] = bv.ray_cast(Vector(o), Vector(r[i]), float(l[i]))[0] is None
    J, I = np.divmod(np.arange(ny * nx), nx); b = np.minimum.reduce([U[:, 0], S[-1] - U[:, 0], U[:, 1], T[J]]); B = V - N * (.0028 * np.clip(b / .02, 0, 1))[:, None]; g = seen.reshape(2, -1).any(0); g = np.r_[g, g]; Fb = F[g][:, ::-1]; br = (F.min(1) % nx == 0) & (S[1] <= .031) & ((F % nx).max(1) <= np.argmin(abs(S - .030)))
    jt = int(d["jt"]); hull = Q[max(0, jt - 1):jt + 2].reshape(-1, 3); np.savez_compressed(f"{TEX}/win_cloth_{sd}.npz", V=V.astype(np.float32), F=F, B=B.astype(np.float32), Fb=Fb, U=U.astype(np.float32), T=np.repeat(T, nx).astype(np.float32), braid=br, pins=d["pins"], hull=hull.astype(np.float32)); print("  cloth", sd, "front", len(F), "back", len(Fb), "stretch", round(float((HOOK - y0) / t[-1]), 3), flush=True)


def curtain(sd):
    """velvet with a woven braid along the leading edge, linen lining where it shows. sd 'l' or 'r'"""
    d = np.load(need(f"win_cloth_{sd}.npz", "cloth", sd)); V, F, U, br = d["V"].copy(), d["F"], d["U"], d["braid"]; k = tile("velvet"); g = [Geo(V, F[~br], U / k, "velvet", 85), Geo(d["B"].copy(), d["Fb"], U / tile("linen"), "linen", 85)]
    f = F[br]
    if len(f): p = V[f].reshape(-1, 3); u = U[f].reshape(-1, 2); w = u[:, 0].max(); t0 = np.floor(d["T"][f].min(1) + 1e-4); tt = d["T"][f] - t0[:, None]; g.append(Geo(p, np.arange(len(p)).reshape(-1, 3), reg("braid", tt.ravel(), u[:, 0] / w, BA, (2048, 1024)), "bedwin", 85))
    g = [clean(q) for q in g]; pins, hull = d["pins"].copy(), d["hull"].copy()
    if sd == "l":
        pins[:, 0] *= -1; hull[:, 0] *= -1
        for q in g: q.V[:, 0] *= -1; q.F = q.F[:, ::-1]
    return merge(g), pins, hull


def cord(p, r=.0065, seg=7, v0=0.0):
    """twisted cord, one metre of rope on the sheet"""
    g = tube(p, r, seg, "bedwin", caps=False); n = len(p); a = np.linspace(0, 1, seg + 1); g.UV = np.stack(np.broadcast_arrays(np.clip(_pt(np.asarray(p, float)) + v0, 0, 1)[:, None], a[None]), -1).reshape(-1, 2); g.UV = reg("rope", g.UV[:, 0], g.UV[:, 1], BA, (2048, 1024)).astype(np.float32); return g


def tassel(x, y, z, l=.105, rn=None):
    """turned head wound with thread, skirt of threads. hangs from (x,y,z)"""
    hd = [[0, 0], [.006, -.002], [.012, -.010], [.0135, -.020], [.008, -.029], [.0095, -.033], [.0150, -.038]]; g = lathe(hd[::-1], 11, "bedwin"); g.UV = reg("thread", np.clip(g.UV[:, 0] * 3 % 1, 0, 1), .75 + .25 * g.UV[:, 1] / g.UV[:, 1].max(), BA, (2048, 1024)); a = np.linspace(0, 2 * np.pi, 15); rr = np.array([.0145, .0155, .0165, .0190]); zz = -.036 - np.array([0, .30, .70, 1.0]) * l
    R = rr[None] * (1 + .10 * np.sin(a * 5 + 1)[:, None] * np.array([.2, .5, .8, 1])[None]); Q = np.stack([R * np.cos(a)[:, None], R * np.sin(a)[:, None], np.repeat(zz[None], 15, 0)], -1); s = Geo(Q, grid_faces(15, 4), reg("thread", np.repeat((a / 6.2832)[:, None], 4, 1), np.repeat(np.linspace(.74, 0, 4)[None], 15, 0), BA, (2048, 1024)).reshape(-1, 2), "bedwin", 70)
    c = Q[:, 1].mean(0); 
    if (np.cross(s.V[s.F[:, 1]] - s.V[s.F[:, 0]], s.V[s.F[:, 2]] - s.V[s.F[:, 0]]) * (s.V[s.F].mean(1) - c)).sum() < 0: s.flip()
    return merge([clean(g), s]).rot("x", -90).mv(x, y, z)


def moth(rn):
    """dead hawk moth on its back, wings half open, 78 mm across. lies in XZ, up = +Y"""
    A2 = (2048, 1024); g = []; fore = np.array([(0, .5), (.10, .12), (.40, .02), (.80, .0), (1, .10), (.90, .42), (.72, .70), (.45, .86), (.15, .82)]); hind = np.array([(0, .35), (.22, .06), (.62, .0), (.95, .28), (.90, .62), (.55, .96), (.18, .80)])
    for sg in (-1, 1):
        for n, o, L_, B_, ang, up, y in (("wing", fore, .040, .019, rn.uniform(8, 24), 14, .0045), ("hind", hind, .024, .020, rn.uniform(-46, -30), 7, .0025)):
            a, e = np.radians(ang), np.radians(up); p = o - [0, .5]; x = p[:, 0] * L_; z = p[:, 1] * B_; X = x * np.cos(a) + z * np.sin(a); Z = -x * np.sin(a) + z * np.cos(a); Y = y + x * np.sin(e) + .0016 * np.sin(p[:, 0] * 5 + p[:, 1] * 3); v = np.stack([sg * (X + .003), Y, Z - (.004 if n == "wing" else -.004)], -1); c = v.mean(0) + [0, .0012, 0]; k = len(v); f = np.array([[k, i, (i + 1) % k] for i in range(k)]); uv = np.r_[o, [[.5, .5]]]; w = front(Geo(np.r_[v, c[None]], f, reg(n, uv[:, 0], 1 - uv[:, 1], BA, A2), "bedwin", 60), (0, 1, 0)); g += [w, w.copy().flip().mv(0, -.0004, 0)]
    b = np.array([[0, -.018], [.0016, -.017], [.0032, -.012], [.0037, -.006], [.0030, -.001], [.0046, .003], [.0050, .008], [.0036, .0115], [.0030, .013], [.0026, .0155], [0, .0168]]); q = lathe(b, 7, "bedwin"); q.UV = reg("body", (q.UV[:, 0] - q.UV[:, 0].min()) / np.ptp(q.UV[:, 0]), (q.UV[:, 1] - q.UV[:, 1].min()) / np.ptp(q.UV[:, 1]), BA, A2); q = clean(q); q.V[:, 1] = q.V[:, 1] * .9 + .0046; q.V[:, 2] *= -1; q.flip(); g.append(q)
    for sg in (-1, 1):
        for k in range(3): z = -.009 + k * .0035; g.append(tube([[sg * .0025, .0075, z], [sg * .0062, .0125, z - .001], [sg * .0035, .0150, z + .001]], .00035, 3, "bedwin", caps=False).uvs(0, reg("body", .5, .9, BA, A2)))
        g.append(tube([[sg * .001, .005, -.0160], [sg * .0055, .0062, -.0235], [sg * .0105, .0048, -.0265]], [.0005, .0005, .0002], 3, "bedwin", caps=False).uvs(0, reg("body", .5, .9, BA, A2)))
    return merge(g)


def fly(rn):
    q = lathe([[0, -.0035], [.0013, -.0028], [.0017, -.0008], [.0012, .0010], [.0015, .0022], [0, .0034]], 6, "bedwin"); q.UV = reg("fly", (q.UV[:, 0] - q.UV[:, 0].min()) / np.ptp(q.UV[:, 0]), (q.UV[:, 1] - q.UV[:, 1].min()) / np.ptp(q.UV[:, 1]) * .5, BA, (2048, 1024)); q = clean(q).mv(0, .0015, 0); g = [q]
    for s in (-1, 1): g.append(front(Geo([[0, .0026, -.0012], [s * .0022, .0030, .0030], [s * .0008, .0028, .0046]], [[0, 1, 2]], reg("fly", [.1, .9, .5], [.55, .7, .98], BA, (2048, 1024)), "bedwin"), (0, 1, 0)))
    for k in range(3): x = (k - 1) * .0013; g.append(front(Geo([[-.0022, .0045, x], [0, .0024, x], [.0024, .0043, x + .0004]], [[0, 1, 2]], reg("fly", [.4, .5, .6], [.1, .2, .1], BA, (2048, 1024)), "bedwin"), (0, 1, 0)))
    return merge(g).rot("y", rn.uniform(0, 360))


def bed_window(seed=0):
    """Muskin's bedroom window seen from the room, Z points into the room, board at Y=0 -> dict(frame, glass, sill, curtain_l, curtain_r, rod, tieback)"""
    rn = np.random.default_rng(215 + seed); w, h, zg = BW, BH, BZ; oak = "oak_dark"; S = Sash(w, h, rn, 0, zg + .027, zg, moulded=True); f = .050; i = f - .002; xa = w / 2 - i; sp = h * .755; tb = .056
    S.add(run([(-f, zg - .01), (-f, zg + .038), (-f + .006, zg + .046), (.004, zg + .046)], outline("rect", w, h, 0, 0, jamb=4, foot=.05), "paint_old")); fl = lambda y: (lambda x, d: np.full(np.shape(x), y - d, float))
    for a, b in ((-xa, -.001), (.001, xa)): S.leaf(a, b, .006, fl(sp - tb / 2), 2, 4, br=.098, drip=False, rot=.35); S.leaf(a, b, sp + tb / 2 - .004, fl(h - i), 2, 1, br=.05, rot=.1, drip=False)
    q = np.array([(-.034, .000), (-.028, .012), (-.012, .021), (.012, .021), (.028, .012), (.034, .0)]); S.add(front(loft([[[x, sp + a, S.zf + b] for a, b in q] for x in (-xa, -.35, 0, .35, xa)], "paint_old", 30))); m = [(-.024, 0), (-.021, .007), (-.012, .010), (-.008, .018), (.008, .018), (.012, .010), (.021, .007), (.024, 0)]
    S.add(front(loft([[[a, y, S.zf + b] for a, b in m] for y in np.r_[.012, .06, cut((.06, sp - tb / 2), 5)[1:]]], "paint_old", 30))); fr = [clean(g) for g in S.fr + S.ir]
    # brass cremone bolt on the meeting stile: rod in guides, oval case, lever; hinges; a fallen peg stay on the bottom rail
    zz = S.zf + .018; top = sp - .045; fr += [tube([[0, y, zz + .009] for y in np.linspace(.030, top, 6)], .0055, 8, "brass")] + [clean(lathe([[0, 0], [.0105, 0], [.0115, .004], [.0115, .024], [.0105, .028], [0, .028]], 10, "brass")).rot("x", -90).mv(0, y, zz + .007) for y in (.10, .50, 1.28, top - .07)]
    case = clean(lathe([[.030, 0], [.030, .006], [.026, .012], [.014, .017], [0, .018]], 20, "brass")); case.V[:, 1] *= 2.3; knob = clean(lathe([[.0125, 0], [.0125, .010], [.0095, .014], [.0095, .024], [.012, .028], [.009, .033], [0, .034]], 14, "brass")); lv = tube(catmull([[0, 0, .026], [.022, .004, .032], [.052, .003, .034], [.082, -.006, .032], [.100, -.016, .028]], 5), np.r_[np.linspace(.0080, .0062, 14), np.linspace(.0066, .0100, 7)], 9, "brass").rot("z", -7); fr += [case.mv(0, .92, zz + .004), knob.mv(0, .92, zz + .018), lv.mv(0, .92, zz + .020)]
    for sx in (-1, 1): fr += [clean(lathe([[0, -.006], [.004, -.003], [.0075, 0], [.0075, .078], [.004, .081], [0, .084]], 8, "brass")).rot("x", -90).mv(sx * (xa + .002), y, S.zf + .006) for y in (.22, .95, sp - .22, sp + .16)]
    fr += [tube(catmull([[.20, .072, S.zf + .012], [.32, .060, S.zf + .013], [.44, .047, S.zf + .013], [.455, .040, S.zf + .020], [.448, .032, S.zf + .024]], 4), np.linspace(.0052, .0034, 17), 7, "brass"), clean(lathe([[.010, 0], [.009, .004], [.005, .006], [.005, .014], [0, .016]], 10, "brass")).mv(.20, .072, S.zf + .002)]
    # deep reveal: raised oak panels on both sides and above, architrave on the wall
    z0 = zg + .046; dp = -z0
    def lining(L_, n, st=.055):
        xs = np.linspace(0, L_, n + 1); lay = [(a + (st if k == 0 else st / 2), st, b - (st if k == n - 1 else st / 2), dp - st) for k, (a, b) in enumerate(zip(xs[:-1], xs[1:]))]; return P.leaf_panels(L_, dp, 0, lay, oak, off=(rn.random(), rn.random()))
    for sg in (-1, 1): g = lining(h, 3); V = g.V.copy(); g.V = np.stack([sg * (w / 2 - V[:, 2]), V[:, 0], z0 + V[:, 1]], -1).astype(np.float32); fr.append(front(g, (-sg, 0, 0)))
    g = lining(w, 2); V = g.V.copy(); g.V = np.stack([V[:, 0] - w / 2, h - V[:, 2], z0 + V[:, 1]], -1).astype(np.float32); fr.append(front(g, (0, -1, 0)))
    y_ = np.r_[0, .05, cut((.05, h), 4)[1:-1]]; pth = np.r_[[[w / 2, y, 0] for y in y_], [[w / 2, h, 0], [0, h, 0], [-w / 2, h, 0]], [[-w / 2, y, 0] for y in y_[::-1]]]; fr.append(front(sweep(CASING, pth, oak, up=(0, 0, 1))))
    # board with dust, water ring, scratches and a small hand print (all on the bedwin sheet); nosing and apron
    b = w / 2 + .150; X = np.array([-b, -w / 2, -.48, -.24, 0, .24, .48, w / 2, b]); Z = np.array([zg + .024, -.30, -.15, 0, .052]); Xm, Zm = np.meshgrid(X, Z, indexing="ij"); uv = reg("sill", (Xm + .90) / 1.80, 1 - (Zm + .46) / .528, BA, (2048, 1024)); top = Geo(np.stack([Xm, np.zeros(Xm.shape), Zm], -1), grid_faces(len(X), len(Z)), uv, "bedwin"); c = top.V[top.F].mean(1); top.keep(~((np.abs(c[:, 0]) > w / 2) & (c[:, 2] < 0))); sill = [front(top, (0, 1, 0))]
    pr = [(.052, 0), (.060, -.004), (.063, -.012), (.060, -.022), (.050, -.028), (.044, -.034), (.030, -.040), (0, -.042)]; g = front(loft([[[x, q[1], q[0]] for q in pr] for x in X], oak, 30)); g.UV = g.UV + [.31, .12]; sill.append(g)
    for x, s in ((-b, -1), (b, 1)): sill.append(front(Geo([[x, 0, 0]] + [[x, q[1], q[0]] for q in pr], [[0, k, k + 1] for k in range(1, len(pr))], np.r_[[[0, 0]], np.array(pr)] / 1.2, oak), (s, 0, 0)))
    ap = [(.020, -.040), (.020, -.120), (.026, -.126), (.028, -.134), (.022, -.144), (.012, -.150), (0, -.152)]; a = b - .03; sill.append(front(loft([[[x, q[1], q[0]] for q in ap] for x in np.linspace(-a, a, 5)], oak, 30)))
    for x, s in ((-a, -1), (a, 1)): sill.append(front(Geo([[x, -.040, 0]] + [[x, q[1], q[0]] for q in ap], [[0, k, k + 1] for k in range(1, len(ap))], np.r_[[[0, 0]], np.array(ap)] / 1.2, oak), (s, 0, 0)))
    sill.append(moth(rn).rot("y", 28).mv(.055, .0004, -.215)); sill += [fly(rn).mv(x, .0002, z) for x, z in ((.47, -.345), (-.60, -.372), (.30, -.385))]
    # curtains, rings, rod, ties
    (cl, pl, hl), (cr, prr, hr) = curtain("l"), curtain("r"); y, z = ROD, ROD_Z; e = 1.13; rod = [tube([[x, y, z] for x in np.linspace(-e, e, 7)], .014, 10, "brass")]; fin = [[.016, 0], [.021, .006], [.014, .013], [.012, .021], [.023, .032], [.035, .048], [.036, .062], [.027, .080], [.012, .092], [.008, .099], [.012, .106], [.008, .114], [0, .117]]; ring = tube([[0, .0235 * np.sin(t), .0235 * np.cos(t)] for t in np.linspace(0, 2 * np.pi, 11)], .0032, 4, "brass", caps=False)
    for s in (-1, 1): rod.append(lathe(fin, 14, "brass").rot("y", 90 * s).mv(s * e, y, z)); x = s * (e - .030); rod += [clean(lathe([[.030, 0], [.030, .006], [.020, .012], [.010, .016], [.010, .030], [0, .032]], 12, "brass")).mv(x, y - .055, 0), tube(catmull([[x, y - .055, .02], [x, y - .060, .07], [x, y - .040, .108], [x, y - .014, z]], 4), .0065, 7, "brass")]
    for p in (*pl, *prr): rod.append(ring.copy().rot("y", rn.normal(0, 10)).mv(p[0], y - .0067, z)); rod.append(tube([[p[0], y - .029, z], [p[0], HOOK - .004, p[2]]], .0016, 4, "brass", caps=False))
    from scipy.spatial import ConvexHull
    ties = []; hx = -1.115; hook = lambda x: [clean(lathe([[.020, 0], [.020, .003], [.014, .007], [.0055, .010], [.0055, .034], [.013, .038], [.012, .043], [0, .046]], 12, "brass")).mv(x, .70, 0)]; q = np.r_[hl[:, [0, 2]], [[hx + .004, .030], [hx + .004, .016]]]; c = q[ConvexHull(q).vertices]; c = c + (c - c.mean(0)) / np.linalg.norm(c - c.mean(0), axis=1, keepdims=True) * .007; k = np.argmin(np.hypot(c[:, 0] - hx, c[:, 1] - .02)); c = np.roll(c, -k, 0); c = c[np.r_[True, np.linalg.norm(np.diff(c, axis=0), axis=1) > .012]]
    y_t = lambda x: TIE + (x - hl[:, 0].mean()) / (hx - hl[:, 0].mean()) * .075; p = catmull(np.stack([c[:, 0], np.clip(y_t(c[:, 0]), .59, .70), c[:, 1]], -1), 3, closed=True)[:-1]; p = np.r_[p, p[:1]]; ties += [cord(p), cord(p + [0, -.013, .0015], v0=.02)] + hook(hx); fr_ = p[np.argmax(p[:, 2] - .6 * np.abs(p[:, 0] - hl[:, 0].mean()))]; ties += [cord([[fr_[0], fr_[1], fr_[2] + .004], [fr_[0] + .004, fr_[1] - .045, fr_[2] + .012], [fr_[0] + .005, fr_[1] - .085, fr_[2] + .012]], .0045), tassel(fr_[0] + .005, fr_[1] - .084, fr_[2] + .012)]
    x = 1.115; lo = catmull([[x, .690, .030], [x + .012, .56, .036], [x + .020, .40, .050], [x + .004, .315, .058], [x - .016, .40, .052], [x - .012, .56, .038], [x - .002, .690, .034]], 4); ties += [cord(lo, .0065)] + hook(x) + [tassel(x + .004, .318, .058)]        # untied one hangs from its hook
    return dict(frame=merge([clean(q) for q in fr]), glass=merge(S.gl), sill=merge([clean(q) for q in sill]), curtain_l=cl, curtain_r=cr, rod=merge([clean(q) for q in rod]), tieback=merge([clean(q) for q in ties]))


# ---- texture sets ------------------------------------------------------------------------------------------------------------------------------
def lib():
    """shared texture helpers; textures2 takes its output folder from the command line"""
    a = sys.argv; sys.argv = ["x", TEX]; import texlib, textures2; sys.argv = a; return texlib, textures2


def cells(seed, n, long_=1.0, warp=0.0):
    """broken paint, rot or putty: Voronoi cells, long_ times longer along the grain (V) -> distance to the border, cell number, cell centres"""
    from scipy.spatial import cKDTree
    X, _ = lib(); k = 1 / long_; p = np.random.default_rng(seed).random((n, 2)) * [1, k]; t = cKDTree(p, boxsize=[1, k]); u, v = X.uv()
    if warp: u = u + X.noise(seed + 1, 20, 500, 1.2) * warp; v = v + X.noise(seed + 2, 20, 500, 1.2) * warp * long_
    d, i = t.query(np.stack([np.mod(u, 1 - 1e-7), np.mod(v, 1 - 1e-7) * k], -1).reshape(-1, 2), k=2); return (d[:, 1] - d[:, 0]).reshape(X.N, X.N).astype(np.float32), i[:, 0].reshape(X.N, X.N), p * [1, long_]


def tex_paint_old():
    """1.0 m tile, grain along V. U 0..0.40 worn paint, 0.42..0.73 flaking to grey oak, 0.75..0.91 rotten wood, 0.93..0.99 cracked putty"""
    X, X2 = lib(); n01, smooth, mix, col, ramp, blur, N = X.n01, X.smooth, X.mix, X.col, X.ramp, X.blur, X.N; u, v = X.uv(); O = X2.oak(4101, 5, 1.0, 70.0); st = lambda a, b: smooth(u, a, a + .012) * (1 - smooth(u, b - .012, b))
    heavy, rot, put = st(.398, .744), st(.740, .920), st(.917, 1.0); thr = np.clip(.875 - .235 * heavy, 0, 1); r = np.random.default_rng(4100); fl = n01(4110, 2, 90, 1.5, 1, 2.4)
    e, i, p = cells(4120, 3400, 2.4, .0012); R = r.random((len(p), 5)).astype(np.float32); at = lambda a, p: a[(p[:, 1] * N).astype(int) % N, (p[:, 0] * N).astype(int) % N]; g = (at(fl, p) + (R[:, 0] - .5) * .34 - at(thr, p))[i]
    e2, i2, p2 = cells(4130, 15000, 1.7, .0008); R2 = r.random((len(p2), 2)).astype(np.float32); g2 = (at(n01(4111, 6, 400, 1.1, 1, 2), p2) + (R2[:, 0] - .5) * .24 - at(thr, p2) + .02)[i2]; gone = (g > 0) | (g2 > 0); bare = (g > .045 + .07 * R[i, 1]) | (g2 > .06)
    vis = np.maximum(smooth(n01(4140, 1, 30, 1.5), .45, .66), heavy * .9); crack = (1 - smooth(e, .0003, .0012)) * vis; fine = (1 - smooth(e2, .0002, .0008)) * .5 * vis; ck = np.maximum(crack, fine)
    split = smooth(n01(4150, 26, 1024, .55, 1, 44), .72, .86); wood = ramp(np.clip(.20 + O["late"] * .36 + O["fib"] * .44, 0, 1), (0, "#8f8676"), (.45, "#6b6152"), (1, "#3d352a")); wood = mix(wood, col("#15100b"), np.clip(O["pores"] * .75 + split * .7, 0, 1)); wood = mix(wood, col("#3c2c1c"), smooth(n01(4151, 2, 60, 1.6), .55, .8) * .45)
    low, br = n01(4160, 1, 20, 1.7), n01(4161, 30, 1024, .6, 1, 36); run_ = smooth(n01(4162, 2, 400, 1.3, 1, 9), .52, .86); green = smooth(n01(4164, 2, 80, 1.4), .60, .84)
    def coat(k):
        c = ramp(low, (0, "#a29c8b"), (.5, "#b9b29f"), (1, "#cac3af")) * (.93 + .14 * br[..., None]); c = mix(c, col("#8c7d5c"), smooth(n01(4163, 2, 60, 1.5), .52, .85) * .38); c = mix(c, col("#575245"), run_ * .46); c = mix(c, col("#666b4a"), green * .30 * (heavy + .35)); return c * (.93 + .12 * k[..., None])
    paint = coat(R[i, 2]); grime = np.clip(blur(ck, 3) * 1.7, 0, 1); paint = mix(paint, col("#39332a"), grime * .50); paint = mix(paint, col("#1f1a13"), ck * .88); G = gone.astype(np.float32); edge = (blur(G, 1.5) > .10) & ~gone; paint = mix(paint, col("#d6cfbd"), edge * .45)
    prim = ramp(n01(4165, 6, 700, 1.0), (0, "#5b4230"), (1, "#7f6047")); c = np.where(bare[..., None], wood, np.where(gone[..., None], prim, paint)); c = c * (1 - .42 * (np.clip(blur(1 - G, 3.0), 0, 1) * G)[..., None])
    lift = R[i, 3] * (1 - smooth(e, 0, .0034)) * (.25 + .6 * heavy); hw = .20 + O["fib"] * .24 - O["pores"] * .34 - split * .5; h = np.where(bare, hw, np.where(gone, .52, 1.0 + .10 * br + lift - ck * .75 + (R[i, 4] - .5) * .16 * heavy)); q = np.where(bare, .87, np.where(gone, .8, .55 + .22 * run_ + .08 * low + ck * .2))
    # rotten wood: cubes, soft splits, moss, the last flakes of paint
    er, ir, pr = cells(4170, 5200, 1.35, .0016); T = r.random((len(pr), 3)).astype(np.float32); cr = 1 - smooth(er, .0004, .0030); t = T[ir, 0]; cd = ramp(np.clip(t * .55 + O["fib"] * .5, 0, 1), (0, "#1d140c"), (.5, "#3d2c1d"), (1, "#665240")); cd = mix(cd, col("#0a0704"), np.clip(cr * .92 + split * .6, 0, 1)); moss = smooth(n01(4175, 3, 200, 1.2), .57, .72); cd = mix(cd, col("#3b4526"), moss * .6); left = (T[ir, 1] > .86) & (cr < .5); cd = np.where(left[..., None], coat(t) * .82, cd)
    hd = smooth(er, .0004, .0042) * .95 + t * .6 + O["fib"] * .25 - split * .8 + left * .5; c = mix(c, cd, rot); h = h * (1 - rot) + hd * rot; q = q * (1 - rot) + (.93 - left * .25) * rot
    # putty: painted over, cracked across, pieces fallen out
    ep, ip, pp = cells(4180, 250, .16, .0022); T = r.random((len(pp), 2)).astype(np.float32); pc = 1 - smooth(ep, .0004, .0016); out = T[ip, 0] < .13; cp = coat(T[ip, 1]) * .97; cp = mix(cp, col("#2a241b"), np.clip(pc * .9 + blur(pc, 4) * .5, 0, 1)); cp = np.where(out[..., None], ramp(O["fib"], (0, "#2a2219"), (1, "#5a4e3d")), cp)
    c = mix(c, cp, put); h = h * (1 - put) + (1.0 - pc * .8 - out * 1.0 + br * .1) * put; q = q * (1 - put) + (.72 + out * .15) * put; X.save(TEX, "paint_old", c, h, q, 3.3, aoamt=.55)


def mask_face(w, h):
    """old man asleep in the stone, for the keystones: height 0..1"""
    X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); X = X * 1.02; Y = Y * 1.30; g = lambda cx, cy, sx, sy: np.exp(-((X - cx) / sx) ** 2 - ((Y - cy) / sy) ** 2); two = lambda cx, *a: g(cx, *a) + g(-cx, *a); A = np.abs(X); sm = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    z = np.sqrt(np.clip(1 - (X / .66) ** 2 - ((Y - .06) / 1.02) ** 2, 0, 1)) * .62; ins = z > 0; z = z + .11 * two(.27, .40, .22, .075) + .06 * g(0, .37, .10, .08) - .19 * two(.27, .22, .17, .115) + .125 * two(.27, .205, .125, .080) - .055 * np.exp(-((Y - .165 + .16 * (A - .27) ** 2 * 6) / .014) ** 2) * np.exp(-((A - .27) / .13) ** 4)
    ridge = np.exp(-(X / (.055 + .05 * sm(-Y, -.35, .20))) ** 2) * sm(-Y, -.36, .12) * (1 - sm(-Y, .20, .27)); z = z + .24 * ridge + .10 * g(0, -.16, .085, .075) + .07 * two(.105, -.19, .05, .045) - .10 * two(.055, -.245, .03, .018); z = z + .08 * two(.40, -.04, .16, .14) - .06 * np.exp(-((A - .20 - .30 * sm(-Y, .18, .62)) / .030) ** 2) * sm(-Y, .14, .26) * (1 - sm(-Y, .55, .70))
    z = z + .075 * g(0, -.40, .19, .045) + .085 * g(0, -.525, .15, .050) - .13 * np.exp(-((Y + .462 + .10 * X ** 2 * 4) / .017) ** 2) * np.exp(-(X / .20) ** 4) + .10 * g(0, -.74, .17, .10) - .05 * g(0, -.62, .16, .035)
    for y, k in ((.62, .025), (.72, .02), (.81, .016)): z = z - k * np.exp(-((Y - y - .05 * np.cos(X * 7)) / .014) ** 2) * (A < .40)
    beard = ins & (Y < -.30) & (A > .20 + .0 * Y) | (ins & (Y < -.66)); z = z + beard * .05 * np.sin(X * 46 + 5 * np.sin(Y * 9) + np.sign(X) * Y * 14); return np.where(ins, np.clip(z + .12, 0, 1.2), 0).astype(np.float32)


def tex_stone_carved():
    """left half: plain weathered limestone (jamb strip with stains and joints, slab strip without); right half: carved pieces, height map kept in stone_h.npy"""
    X, X2 = lib(); import ornament as orn; n01, smooth, mix, col, ramp, blur, N = X.n01, X.smooth, X.mix, X.col, X.ramp, X.blur, X.N; Hh = np.zeros((N, N), np.float32); y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    def put(n, H): a, b, w, h = AT[n]; assert H.shape == (h, w), (n, H.shape); Hh[b:b + h, a:a + w] = H
    sym = lambda H: np.maximum(H, H[:, ::-1]); bz = orn.bez
    R = orn.Relief(448, 640); R.scroll(92, 92, 74, -1.5, 1.25, -1, 14, .85, leaves=0, ros=True); R.stem([(16, 170), (16, 632)], 9, 9, .55); R.leaf(bz([(170, 150), (30, 250), (30, 400), (70, 520)]), 58, .60, 5, .5); R.leaf(bz([(190, 330), (110, 420), (96, 520), (130, 622)]), 44, .55, 4, .5); a = sym(R.H); R = orn.Relief(448, 640); R.leaf(bz([(224, 128), (224, 300), (224, 470), (224, 622)]), 104, 1.0, 7, .55); R.stem([(150, 52), (224, 36), (298, 52)], 9, 9, .8); R.bead(224, 92, 30, .95); put("acan", np.maximum(a, R.H))
    R = orn.Relief(528, 640)
    for k in range(9): t = np.radians(200 - k * 27.5); c, s = np.cos(t), -np.sin(t); R.leaf([(264 + c * 150, 300 + s * 205), (264 + c * 205, 300 + s * 262), (264 + c * 238, 300 + s * 292)], 50, .55, 3, .6)
    for q in (-1, 1): R.leaf(bz([(264 + q * 150, 420), (264 + q * 215, 480), (264 + q * 190, 590), (264 + q * 90, 626)]), 46, .5, 5, .5)
    f = np.zeros((640, 528), np.float32); f[26:616, 74:454] = mask_face(380, 590); put("face", np.where(f > .02, .22 + f * 1.25, R.H * .75))
    R = orn.Relief(256, 704); R.leaf(bz([(128, 40), (128, 170), (128, 300), (128, 410)]), 92, 1.0, 6, .5); R.leaf(bz([(128, 400), (128, 500), (128, 600), (128, 690)]), 62, .8, 4, .5); [R.stem([(q, 6), (q, 698)], 11, 11, .55) for q in (16, 240)]; put("cfront", R.H)
    R = orn.Relief(416, 704); R.scroll(226, 176, 128, -1.2, 1.6, 1, 17, .85, leaves=0); R.scroll(126, 590, 72, 1.7, 1.4, 1, 13, .8, leaves=0); R.stem(bz([(120, 250), (60, 360), (190, 440), (190, 560)]), 14, 12, .8, .3); R.leaf(bz([(90, 300), (150, 360), (170, 430), (140, 500)]), 34, .7, 4, .5); put("cside", R.H)
    R = orn.Relief(288, 288); R.rosette(144, 144, 132, 8, 1.0); put("rose", R.H)
    R = orn.Relief(992, 336); R.scroll(170, 236, 66, 2.6, 1.3, 1, 12, .75, leaves=5, lw=24); R.leaf(bz([(330, 300), (250, 330), (90, 330), (20, 316)]), 26, .6, 6, .4); R.leaf(bz([(340, 270), (300, 180), (240, 150), (200, 110)]), 34, .7, 5, .5); a = sym(R.H); yy, xx = np.mgrid[0:336, 0:992]; dx, dy = xx - 496, 318 - yy; rr = np.hypot(dx, dy); th = np.arctan2(dx, dy); sh = (rr < 262 + 16 * np.abs(np.cos(th * 7))) & (np.abs(th) < 1.46); fl_ = (.42 + .50 * np.abs(np.cos(th * 7)) ** .55) * (.55 + .45 * np.clip(rr / 262, 0, 1)) * np.clip((rr - 24) / 30, 0, 1); R = orn.Relief(992, 336); R.scroll(446, 300, 28, 0, 1.1, 1, 8, .9, leaves=0, ros=False); R.scroll(546, 300, 28, np.pi, 1.1, -1, 8, .9, leaves=0, ros=False); R.bead(496, 306, 24, 1.0); put("shell", np.maximum(np.where(sh, fl_, a), R.H).astype(np.float32))
    R = orn.Relief(992, 124, wrapx=True); [R.bead(62 + 124 * k, 66, 40, .95, .92, 1.24) for k in range(8)]; [R.stem([(124 * k, 8), (124 * k, 116)], 7, 3, .62) for k in range(9)]; E = R.H; yy, xx = np.mgrid[0:124, 0:992]; q = np.hypot((np.mod(xx, 124) - 62) / 54, (yy - 60) / 66); E = np.maximum(E, np.exp(-((q - 1) / .07) ** 2) * .60 * (yy > 14)); E[:7] = .5; E[-6:] = .4; put("egg", E.astype(np.float32))
    R = orn.Relief(992, 140, wrapx=True); [R.leaf([(62 * k + 31, 6), (62 * k + 31, 60), (62 * k + 31, 132)], 27, .9 if k % 2 else .7, 3, .3) for k in range(16)]; put("leaf", R.H)
    np.save(f"{TEX}/stone_h.npy", Hh[:, 1024:].astype(np.float16)); orn_ = x >= 1030; f = n01(4201, 4, 1024, .95); big = n01(4202, 1, 24, 1.6); pit = smooth(n01(4203, 14, 900, .9), .76, .86); crust = smooth(n01(4204, 1, 220, 1.35), .56, .80); drip = smooth(n01(4205, 1, 300, 1.35, 1, 11), .52, .84); chisel = np.sin((x * .8 + y * .6) * .38 + n01(4206, 2, 60, 1.4) * 20) * smooth(n01(4207, 2, 40, 1.4), .5, .7)
    c = ramp(np.clip(f * .5 + big * .5, 0, 1), (0, "#8d8675"), (.6, "#aaa28e"), (1, "#c0b9a5")); jamb = x < 512; vt = np.mod(y + 128, 512) - 256; jl = np.where(jamb, 1 - smooth(np.abs(np.mod(y, 512) - 256 + (n01(4208, 20, 300, 1.2) - .5) * 5), 1.2, 3.6), 0); tone = np.where(jamb, np.array([.94, 1.03, .98, 1.06])[(np.floor((y + 256) / 512).astype(int)) % 4], 1.0); c = c * tone[..., None]
    c = mix(c, col("#3b3a32"), np.where(jamb, drip * .60, crust * .50)); c = mix(c, col("#4f4a3e"), pit * .5); c = mix(c, col("#46423a"), jl * .85); li = smooth(n01(4209, 8, 260, 1.1), .73, .80) * ~jamb * ~orn_; c = mix(c, col("#98956f"), li * .5); c = mix(c, col("#4a5236"), smooth(n01(4210, 2, 160, 1.3), .66, .85) * .35)
    hol = smooth(blur(Hh, 11) - Hh, .0, .17); fc = np.zeros((N, N), bool); a, b, w, H_ = AT["face"]; fc[b:b + H_, a:a + w] = True; hol = np.maximum(hol, smooth(blur(Hh, 7) - Hh, .004, .070) * fc); ex = smooth(Hh - blur(Hh, 16), .05, .32); gr = orn_ & (Hh < .03); c = mix(c, col("#2c2922"), np.clip(hol * .80 + gr * .34, 0, .9)); c = mix(c, col("#d0c9b6"), ex * .45); c = mix(c, col("#33312a"), smooth(n01(4211, 1, 120, 1.4, 1, 5), .55, .85) * orn_ * .42)
    h = Hh + (f * .28 - pit * .5 + chisel * .05 - jl * .8 + li * .12) * .34 * np.where(orn_, .55, 1.0); X2.saverect("stone_carved", c, h, .80 + f * .10 + hol * .06 - ex * .06, 0 * h, 13.0, .55)


def tex_bedwin():
    """board of Muskin's window (1.80 x 0.528 m, glass side up), cord, braid, moth, tassel. 2048 x 1024"""
    X, X2 = lib(); n01, smooth, mix, col, ramp, blur, N = X.n01, X.smooth, X.mix, X.col, X.ramp, X.blur, X.N; W, H_ = 2048, 1024; O = {k: v.T[:H_] for k, v in X2.oak(4301, 3, 1.0, 62.0).items() if isinstance(v, np.ndarray) and v.ndim == 2}; nz = lambda *a: n01(*a)[:H_]; y, x = np.mgrid[0:H_, 0:W].astype(np.float32); px = x / W * 1.80 - .90; pz = -.46 + y / 660 * .528; r = np.random.default_rng(4300)
    t = np.clip(.18 + O["late"] * .42 + O["fib"] * .42, 0, 1); c = ramp(t, (0, "#5a361d"), (.35, "#442613"), (.7, "#2f1a0d"), (1, "#1c0f07")); c = mix(c, col("#0c0603"), O["pores"] * .7); q = .30 + O["fib"] * .08 + O["pores"] * .2; h = -O["pores"] * .5 + O["fib"] * .16 - O["late"] * .1
    near = np.exp(-np.clip(pz + .415, 0, 9) / .085); warp = (nz(4310, 2, 120, 1.4) - .5); worn = np.clip(near * 1.1 + warp * .9 * (near > .12), 0, 1); c = mix(c, ramp(O["fib"], (0, "#8a7a64"), (1, "#5b4c3a")), smooth(worn, .25, .75) * .72); q = q + worn * .45                    # varnish gone where rain came in
    for lv, k in ((.50, .55), (.40, .35), (.60, .4)): c = mix(c, col("#1a1008"), np.exp(-((near + warp * .8 - lv) / .012) ** 2) * k)                     # tide marks
    c = mix(c, col("#0d0b08"), smooth(nz(4311, 20, 700, .8), .60, .74) * np.exp(-np.clip(pz + .412, 0, 9) / .018) * .85)
    for cx, cz, rad, k, a0, a1 in ((.285, -.165, .0405, 1.0, -4, 4), (.302, -.146, .0405, .45, -2.4, .7)):                                            # cup rings
        d = np.hypot(px - cx, pz - cz) + (nz(4312, 3, 90, 1.4) - .5) * .0016; a = np.arctan2(pz - cz, px - cx); m = np.exp(-((d - rad) / .0017) ** 2) * (.55 + .45 * smooth(nz(4313, 3, 60, 1.3), .35, .6)) * ((a > a0) & (a < a1)); c = mix(c, col("#b9ab93"), np.clip(m * .82 * k, 0, 1)); c = mix(c, col("#8f7d66"), smooth(rad - d, 0, .006) * .13 * k); q = q + m * .3
    for i in range(4):                                                                                                                              # four nail marks towards the window
        s = np.linspace(0, 1, 60); lx, lz = -.115 + i * .0165 + .020 * s ** 2 + .003 * np.sin(s * 5 + i), -.055 - s * (.150 + .02 * (i % 2)); d = np.full((H_, W), 9.0); y0, y1, x0, x1 = 240, 560, 860, 1060; d[y0:y1, x0:x1] = np.min(np.hypot(px[y0:y1, x0:x1, None] - lx, pz[y0:y1, x0:x1, None] - lz), -1); m = (1 - smooth(d, .0005, .0014)) * (.45 + .55 * smooth(nz(4314 + i, 10, 500, .9), .38, .55)); c = mix(c, col("#a98a62"), m * .75); h = h - m * 1.5; q = q + m * .4
    hair = np.clip(smooth(nz(4320, 5, 1000, .85, 9, 1), .72, .84) + .6 * smooth(nz(4321, 6, 900, .8, 1, 5), .74, .84), 0, 1); c = mix(c, col("#7a6146"), hair * .22); q = q + hair * .2
    # dust: thick at the glass and in the corners, wiped by a forearm, small hand print, finger dabs, clear rings
    D = .30 + .50 * np.exp(-np.clip(pz + .415, 0, 9) / .10) + .34 * smooth(np.abs(px), .46, .73) + (nz(4330, 2, 300, 1.2) - .5) * .55; f = nz(4331, 30, 1024, .35); D = D * (.84 + .32 * f); w = np.exp(-(((px + .19) * .97 + (pz + .02) * .24) / .20) ** 4 - (((pz + .02) - (px + .19) * .20) / .062) ** 4); D = D * (1 - np.clip(w * (1.10 - .35 * nz(4332, 8, 500, .9, 6, 1)), 0, .97))
    cap = lambda ax, az, bx, bz, rr: (lambda t_: rr - np.hypot(px - ax - t_ * (bx - ax), pz - az - t_ * (bz - az)))(np.clip(((px - ax) * (bx - ax) + (pz - az) * (bz - az)) / ((bx - ax) ** 2 + (bz - az) ** 2), 0, 1)); hx, hz = -.505, -.170; hand = np.maximum.reduce([cap(hx - .012, hz, hx + .012, hz - .006, .0215)] + [cap(hx + a, hz - .020, hx + b, hz - l, .0062) for a, b, l in ((-.019, -.027, .054), (-.007, -.009, .063), (.005, .008, .061), (.017, .025, .050))] + [cap(hx + .016, hz + .008, hx + .041, hz - .012, .0068)]); D = D * (1 - smooth(hand + (f - .5) * .003, -.0008, .0016) * .88); D = D + smooth(hand, -.005, -.001) * (hand < 0) * .12
    for a, b in ((.520, -.060), (.541, -.071), (.562, -.070), (.581, -.058)): D = D * (1 - .85 * smooth(.0068 - np.hypot(px - a, (pz - b) * .72), 0, .002))
    D = D * (1 - .5 * smooth(.040 - np.hypot(px - .285, pz + .165), 0, .003)); D = np.clip(D, 0, 1) * (y < 660); du = smooth(D, .10, .95); c = mix(c, ramp(np.clip(f * .5 + .25, 0, 1), (0, "#7a6f5c"), (1, "#a0957f")), du * .72); q = np.clip(q + du * .6, 0, .97); h = h * (1 - du * .5) + du * f * .5; lint = smooth(nz(4333, 40, 900, .5, 1.5, 1), .80, .88) * du; c = mix(c, col("#beb39d"), lint * .5)
    def reg_(n, cc, hh, qq): a, b, w_, h_ = BA[n]; c[b:b + h_, a:a + w_] = cc; h[b:b + h_, a:a + w_] = hh; q[b:b + h_, a:a + w_] = qq
    c[660:], h[660:], q[660:] = col("#2a1c12"), 0, .8; f2 = n01(4340, 10, 1024, .6); lin = lambda n: np.meshgrid(np.arange(BA[n][2]) + .5, np.arange(BA[n][3]) + .5)
    a, b = lin("rope"); v = b / 32 - 1; ph = a / 51.2 + v * .62; s = np.abs(np.sin(np.pi * ph)) ** .55; th = .5 + .5 * np.sin((a / 51.2 - v * 1.6) * 2 * np.pi * 5); g = f2[668:732]; reg_("rope", mix(ramp(np.clip(s * .75 + th * .15 + (g - .5) * .5, 0, 1), (0, "#1a1007"), (.45, "#6a4a20"), (1, "#a98644")), col("#2a2018"), smooth(g, .55, .8) * .4), s * 2.4 + th * .35, .62)
    a, b = lin("braid"); v = b / 28 - 1; k = np.abs(np.mod(a / 51.2, 1) * 2 - 1); z = np.sin((a / 12.8 + np.sign(v) * np.abs(v) * 1.5) * 2 * np.pi) * .5 + .5; mid = np.exp(-((np.abs(v) - k * .5) / .12) ** 2); e_ = (np.abs(v) > .80); g = f2[740:796]; s = np.clip(z * .4 + mid * .7 + e_ * .5, 0, 1); reg_("braid", mix(ramp(np.clip(s * .8 + (g - .5) * .5, 0, 1), (0, "#2a0d0c"), (.4, "#5b3a1a"), (1, "#a58242")), col("#241a12"), smooth(g, .55, .8) * .4), s * 1.5, .66)
    a, b = lin("wing"); U, V = a / 320, b / 208; g = f2[808:1016, 8:328]; n2 = n01(4341, 4, 200, 1.2)[808:1016, 8:328]; bandw = np.sin((U * 9 + .9 * np.sin(V * 6) + n2 * 2.5) * np.pi) * .5 + .5; vein = np.maximum.reduce([np.exp(-((V - .5 - (k - 2.5) * .17 * U) / .008) ** 2) for k in range(6)]); cc = ramp(np.clip(bandw * .55 + n2 * .5, 0, 1), (0, "#2a2018"), (.5, "#66523a"), (1, "#a08a66")); cc = mix(cc, col("#1c140e"), vein * .5); eye = np.hypot((U - .45) * 1.5, V - .40); cc = mix(cc, col("#cdb98e"), np.exp(-((eye - .055) / .018) ** 2) * .8); cc = mix(cc, col("#15100b"), smooth(.045 - eye, 0, .01)); cc = cc * (.85 + .3 * g[..., None]); reg_("wing", cc, vein * .6 + g * .3, .85)
    a, b = lin("hind"); U, V = a / 220, b / 208; rr = np.hypot(U, V - .4); g = f2[808:1016, 336:556]; cc = ramp(np.clip(g * .6 + .3, 0, 1), (0, "#8a5a1e"), (1, "#c79a4a")); cc = mix(cc, col("#1d140c"), np.clip(np.exp(-((rr - .62) / .045) ** 2) + np.exp(-((rr - .82) / .05) ** 2) + smooth(.22 - rr, 0, .1) * .7, 0, 1)); reg_("hind", cc, g * .4, .85)
    a, b = lin("body"); U, V = a / 100, b / 208; g = n01(4342, 20, 1024, .5, 3, 1)[808:1016, 564:664]; fur = n01(4343, 12, 1024, .4, 1, 7)[808:1016, 564:664]; st_ = np.sin(V * 2 * np.pi * 9) * .5 + .5; cc = np.where((V > .5)[..., None], mix(ramp(fur, (0, "#5d4320"), (1, "#c2974e")), col("#17110b"), smooth(st_, .45, .7)), ramp(fur, (0, "#1d1610"), (1, "#7b6a50"))); sk = np.hypot((U - .5) * 1.0, (V - .30) * 1.6); cc = mix(cc, col("#c9b083"), smooth(.17 - sk, 0, .03) * .85)
    for s_ in (-1, 1): cc = mix(cc, col("#1a120c"), smooth(.045 - np.hypot(U - .5 - s_ * .07, (V - .29) * 1.6), 0, .012))
    reg_("body", cc, fur * 1.2, .92)
    a, b = lin("thread"); U, V = a / 256, b / 208; g = f2[808:1016, 680:936]; th = np.abs(np.sin((U * 26 + .25 * np.sin(V * 5 + U * 9)) * np.pi)); wd = np.abs(np.sin(V * 40 * np.pi)); s = np.where(V < .26, wd, th * .8 + .2 * g); reg_("thread", mix(ramp(np.clip(s * .8 + (g - .5) * .4, 0, 1), (0, "#170e07"), (.45, "#6b4a20"), (1, "#a88745")), col("#2a2018"), smooth(g, .55, .8) * .35), s * 1.6, .7)
    a, b = lin("fly"); g = f2[808:1016, 944:1040]; cc = ramp(g, (0, "#07090b"), (1, "#2b3436")); cc = np.where((b < 100)[..., None], ramp(g, (0, "#5a564c"), (1, "#8d8779")), cc); reg_("fly", cc, g, .45)
    P2 = X2.saverect; P2("bedwin", c, h, q, 0 * h, 3.0, .45)


SETS = dict(paint_old=tex_paint_old, stone_carved=tex_stone_carved, bedwin=tex_bedwin)


def make_set(n): os.makedirs(TEX, exist_ok=True); SETS[n](); return n


# ---- check --------------------------------------------------------------------------------------------------------------------------------------
def quick_glb(R, out):
    """geometry only, no light bake"""
    from room import weld, export
    R.baked = []; R.out = {}
    for n, l in R.V.items(): g = merge([q.copy() for q in l]); w_ = weld(g); R.baked.append(("V:" + n, False, w_, g, sorted(set(g.M))))
    export(R, out)


def wall_with_holes(x0, x1, y0, y1, holes, mat="limestone"):
    """flat wall minus outlines (demo only): constrained triangulation by mathutils"""
    import bpy
    from mathutils.geometry import delaunay_2d_cdt
    from skimage.measure import points_in_poly
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; poly = [[0, 1, 2, 3]]
    for o in holes: poly.append(list(range(len(pts), len(pts) + len(o)))); pts += [tuple(map(float, p)) for p in o]
    ed = [(p[i], p[(i + 1) % len(p)]) for p in poly for i in range(len(p))]; v, _, f, *_ = delaunay_2d_cdt(pts, ed, [], 0, 1e-5); v = np.array([list(q) for q in v]); f = np.array(f); c = v[f].mean(1); k = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1)
    for o in holes: k &= ~points_in_poly(c, np.asarray(o, float))
    return front(Geo(np.c_[v, np.zeros(len(v))], f[k], v / tile(mat), mat))


ROW = [("arch", 1.1, 2.6, .75, -5.4, {}), ("arch", 1.1, 2.6, .75, -3.7, {}), ("rect", 1.46, 2.3, .55, -1.55, dict(pediment=True)), ("tall", 1.9, 3.3, .05, 1.0, {}), ("round", .95, .95, 2.15, 2.85, {}), ("slit", .62, 1.9, 1.0, 3.95, {}), ("dormer", .9, 1.3, 1.2, 5.25, {}), ("rect", 1.1, 2.0, .80, 7.3, {})]


def demo(out):
    """win_demo: a wall with every kind, near version below, far version above. bedwin_demo: Muskin's window in a piece of his room"""
    from room import Room, Wall
    R = Room("win_demo"); W = Wall([0, 0, 0], [1, 0, 0], [0, -1, 0]); holes = []; r = np.random.default_rng(1)
    for lod, y in ((0, 0), (1, 4.8)):
        for i, (k, w, h, s, x, o) in enumerate(ROW):
            p = window(k, w, h, i + 2, lod); [R.vert(W(p[a].mv(x, s + y, 0)), {"frame": "static", "glass": "glass", "glow": f"glow_{lod}{i}"}[a]) for a in p]; R.vert(W(surround(k, w, h, i + 2, lod, **o).mv(x, s + y, 0))); holes.append(opening(k, w, h) + [x, s + y])
            if i == 7: q = shutters(w, h, lod=lod); pv = q["pivot"]; R.vert(W(q["fixed"].mv(x, s + y, 0))); R.vert(W(q["loose"].mv(x, s + y, 0)))
    R.vert(W(wall_with_holes(-6.8, 9.0, 0, 9.0, holes))); R.vert(quad([-8, -8, 0], [10, -8, 0], [10, 0, 0], [-8, 0, 0], "cobble", 6, 4)); R.light("point", [-1.6, -2.6, 2.7], 60, 0, r=.05); R.light("point", [5.4, -3.2, 2.7], 60, 0, r=.05); R.light("world", None, .22, 2); R.light("area", [-12, -14, 16], 9000, 2, dir=[.5, .6, -.6], size=(1, 1)); quick_glb(R, out)
    R = Room("bedwin_demo"); W = Wall([0, 0, .55], [1, 0, 0], [0, -1, 0]); b = bed_window(); [R.vert(W(g), n) for n, g in b.items()]; g = wall_with_holes(-1.7, 1.7, -.55, 2.85, [opening("rect", BW, BH)], "damask_cream"); R.vert(W(g)); fl = quad([-1.7, -4, 0], [1.7, -4, 0], [1.7, 0, 0], [-1.7, 0, 0], "oak_floor", 4, 4); R.vert(fl)
    R.light("point", [-1.35, -1.55, .95], 26, 0, r=.06); R.light("area", [.5, 2.6, 3.6], 420, 1, dir=[0, -1, -.4], size=(1, 1)); R.light("world", None, .05, 1); quick_glb(R, out)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "count"
    if cmd == "count":
        for k in KINDS:
            for l in (0, 1): p = window(k, lod=l); print(f"{k:7s} lod {l}  window", sum(g.tris for g in p.values()), {a: g.tris for a, g in p.items()}, " surround", surround(k, lod=l).tris, *(["with pediment", surround(k, lod=l, pediment=True).tris] if k == "rect" else []))
        for l in (0, 1): s = shutters(lod=l); print("shutters lod", l, s["fixed"].tris, s["loose"].tris)
        b = bed_window(); print("bed_window", {a: g.tris for a, g in b.items()}, sum(g.tris for g in b.values()))
    elif cmd == "tex":
        from multiprocessing import Pool
        n = sys.argv[2:] or list(SETS)
        if len(n) == 1: make_set(n[0])
        else:
            with Pool(2) as p: [print("  texture", q, flush=True) for q in p.imap_unordered(make_set, n)]
    elif cmd == "cloth": [simulate(q) for q in (sys.argv[2:] or ["l", "r"])]
    elif cmd == "finish": [finish(q) for q in (sys.argv[2:] or ["l", "r"])]
    elif cmd == "demo": demo(sys.argv[2])
