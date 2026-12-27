"""Windows of the house, inside and outside. All parts are kit.Geo in the wall-local frame: X along the wall centred on the window,
Y up with the stone sill at 0, Z out of the wall towards the viewer, wall plane at Z=0, glass 0.16 behind it.

    import windows as WN
    p = WN.window("arch", 1.1, 2.6, seed=3, lod=0)              # dict(frame, glass, glow)
    R.vert(W(p["frame"].mv(x, sill, 0))); R.vert(W(p["glass"].mv(x, sill, 0)), "win_glass"); R.vert(W(p["glow"].mv(x, sill, 0)), "win_glow_03")
    R.vert(W(WN.surround("arch", 1.1, 2.6, seed=3).mv(x, sill, 0)))
    WN.opening("arch", 1.1, 2.6)                                # (n,2) outline of the hole, counter clockwise, first two points = sill corners
    WN.shutters(1.1, 2.0)                                       # dict(fixed, loose, pivot): loose hangs from its top hinge, pivot = that hinge (x,y,z)
    WN.bed_window()                                             # Muskin's window from inside: dict(frame, glass, sill, curtain_l, curtain_r, rod, tieback)

kinds: arch rect round tall slit dormer.  lod 0 near, lod 1 far (same outline, same pane tilts).  Glass and glow have uv 0..1 over the whole opening.
Glow is a shallow box: the plane sits 12 cm behind the glass, its thin sides repeat the border pixels, so nobody can look past it.
Texture sets made here: paint_old (python windows.py tex).  Command line: python windows.py demo OUTDIR"""
import sys, os
os.environ.setdefault("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
import numpy as np
from kit import *
from kit import _pt
import props as P

ZG = -.160                                                              # glass
KINDS = dict(arch=(1.1, 2.6), rect=(1.1, 2.0), round=(.95, .95), tall=(1.9, 3.3), slit=(.62, 1.9), dormer=(.9, 1.3))
T_ = dict(paint_old=1.0)                                                # metres per tile of my own sets
BAND = dict(light=(.02, .38), heavy=(.42, .72), rot=(.76, .90), putty=(.93, .985))     # U ranges in paint_old


# ---- small helpers --------------------------------------------------------------------------------------------------------------------------
def tile(m): return T_.get(m, TILE.get(m, 1.0))


def front(g, n=(0, 0, 1)):
    """turn the piece so that most of it faces n"""
    p = g.V[g.F]; s = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]).sum(0) @ np.array(n, float); return g.flip() if s < 0 else g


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


def outline(kind, w, h, d=0.0, y0=0.0, n=16, jamb=1):
    """open path right jamb -> head -> left jamb (closed ellipse for round)"""
    if kind == "round": t = np.linspace(0, 2 * np.pi, 2 * n, endpoint=False) - np.pi / 2; return np.stack([(w / 2 - d) * np.cos(t), h / 2 + (h / 2 - d) * np.sin(t)], -1)
    c = head(kind, w, h, d, n); s = c[0, 1]; ys = cut((y0, s), jamb)[:-1]; return np.r_[np.stack([np.full(jamb, w / 2 - d), ys], -1), c, np.stack([np.full(jamb, d - w / 2), ys[::-1]], -1)]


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
        Q = np.stack([np.c_[xs, np.full(n + 1, ya), np.full(n + 1, z)], np.c_[xs, y0 + .012 * eat, z - .007 * eat], np.c_[xs, y0 + .010 * eat, np.full(n + 1, z - .034)]][: 3 if s.lod == 0 else 2], 1); s.add(front(loft(Q, s.mat, 50)), "rot")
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
            S.flat([[r1, y + .040], [-r1, y + .040]], [[r, y], [-r, y]], "heavy"); fan(S, y + .040, hub, r1, r, c, (h - i - .042 - y - .040) / r1, (h - i - y - .040) / r, 4 if L else 2, kind == "tall")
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
ARCHI = np.array([(0, -.22), (0, .024), (.006, .031), (.052, .033), (.055, .045), (.106, .047), (.114, .060), (.132, .073), (.152, .076), (.155, 0)])
ARCHI1 = np.array([(0, -.22), (0, .032), (.110, .046), (.152, .076), (.155, 0)])


def stone(g, rn, u=.02, v=None):
    """limestone has joints every 0.30 m up and 0.60 m along; keep a piece inside the clear strip of the sheet"""
    lo = g.UV[:, 0].min(); g.UV = g.UV - [lo, 0] + [u / TILE["limestone"] + rn.integers(3) / 3, (rn.integers(6) / 6 if v is None else v)]; return g


def keystone(w, h0, h1, d, rn, lod, face=False):
    """wedge with a carved front, foot at y=0"""
    y = np.linspace(0, h1, 11 if lod == 0 else 2); k = 9 if lod == 0 else 2; T = tile("limestone"); hw = np.interp(y, [0, h1], [w * .40, w * .5]); X = np.linspace(-1, 1, k)[None] * hw[:, None]; Y = np.repeat(y[:, None], k, 1); Z = np.full(X.shape, d)
    if lod == 0:
        A = P.H("panel_h")[1024:, :]; im = A[((1 - .06 - .80 * y / h1) * (A.shape[0] - 1)).astype(int)][:, (np.linspace(.12, .88, k) * (A.shape[1] - 1)).astype(int)]; Z = d + im * .030 * np.sin(np.linspace(.12, np.pi - .12, k))[None] ** .5; Z[:, [0, -1]] = d - .004; Z[[0, -1]] = d - .004
    g = [front(Geo(np.stack([X, Y, Z], -1), grid_faces(len(y), k), np.stack([X, Y], -1) / T, "limestone", 55))]
    for q in (0, -1): g.append(front(Geo([[X[0, q], 0, 0], [X[0, q], 0, Z[0, q]], [X[-1, q], h1, Z[-1, q]], [X[-1, q], h1, 0]], [[0, 1, 2], [0, 2, 3]], np.array([[0, 0], [d, 0], [d, h1], [0, h1]]) / T, "limestone"), (-1 if q == 0 else 1, 0, 0)))
    for j, s in ((0, -1), (-1, 1)): g.append(front(Geo([[X[j, 0], y[j], 0], [X[j, -1], y[j], 0], [X[j, -1], y[j], Z[j, -1]], [X[j, 0], y[j], Z[j, 0]]], [[0, 1, 2], [0, 2, 3]], np.array([[0, 0], [w, 0], [w, d], [0, d]]) / T, "limestone"), (0, s, 0)))
    return stone(merge(g), rn, .04, .02)


def console(w, h, d, rn, lod):
    """scroll bracket, top at y=0, hangs down. side outline (z, y)"""
    if lod == 0: q = np.array([(0, 0), (d, 0), (d * 1.02, -h * .08), (d * .98, -h * .20), (d * .80, -h * .33), (d * .58, -h * .45), (d * .46, -h * .60), (d * .47, -h * .74), (d * .52, -h * .84), (d * .40, -h * .95), (d * .18, -h), (0, -h * .97)]); xs, dz = np.array([-.5, -.28, 0, .28, .5]) * w, np.array([-.003, .001, .006, .001, -.003])
    else: q = np.array([(0, 0), (d, 0), (d * .95, -h * .22), (d * .45, -h * .60), (d * .45, -h * .90), (0, -h)]); xs, dz = np.array([-.5, .5]) * w, np.zeros(2)
    Q = np.stack([np.stack([np.full(len(q), x), q[:, 1], q[:, 0] + (e * (q[:, 0] > .001))], -1) for x, e in zip(xs, dz)], 0); T = tile("limestone"); g = [front(Geo(Q[:, 1:], grid_faces(len(xs), len(q) - 1), np.stack([Q[:, 1:, 0], Q[:, 1:, 1]], -1) / T, "limestone", 50))]
    for i, s in ((0, -1), (-1, 1)): g.append(front(Geo(Q[i], [[0, a, a + 1] for a in range(1, len(q) - 1)], q / T, "limestone"), (s, 0, 0)))
    return stone(merge(g), rn, .04, .03)


def slab(x0, x1, prof, rn, n=3, ends=True):
    """horizontal moulded stone, prof (z, y) from the top back edge over the front to the lower back edge"""
    prof = np.asarray(prof, float); xs = np.linspace(x0, x1, n + 1); g = [front(loft([[[x, b, a] for a, b in prof] for x in xs], "limestone", 35))]
    if ends:
        for x, s in ((x0, -1), (x1, 1)): g.append(front(Geo([[x, b, a] for a, b in prof], [[0, i, i + 1] for i in range(1, len(prof) - 1)], prof / tile("limestone"), "limestone"), (s, 0, 0)))
    return stone(merge(g), rn)


def surround(kind, w=None, h=None, seed=0, lod=0, pediment=False):
    """carved limestone around the opening -> Geo. pediment only for rect"""
    w, h = w or KINDS[kind][0], h or KINDS[kind][1]; rn = np.random.default_rng(seed * 77 + 5); L = lod == 0; pr = (ARCHI if L else ARCHI1).copy(); s = {"slit": .72, "round": .80, "dormer": .85, "tall": 1.25}.get(kind, 1.0); m = pr[:, 0] > 0; pr[m, 0] *= s; pr[m, 1] *= s; aw = .155 * s; n = 14 if L else 8; gs = []
    pth = outline(kind, w, h, 0, 0, 12 if kind == "round" and L else 6 if kind == "round" else n, 2 if L else 1); gs.append(stone(run(pr, pth, "limestone", closed=kind == "round"), rn))
    if kind != "round":
        e = aw + .055; sill = [(-.22, 0), (.030, -.004), (.108, -.012), (.114, -.018), (.114, -.052), (.106, -.060), (.096, -.066), (.080, -.080), (.055, -.090), (0, -.092)] if L else [(-.22, 0), (.110, -.012), (.114, -.055), (.055, -.090), (0, -.092)]
        gs.append(slab(-w / 2 - e, w / 2 + e, np.array(sill) * [1, 1], rn, 3 if L else 1))
        if kind in ("arch", "rect", "tall"):
            for x in (-1, 1): gs.append(console(.105, .25, .088, rn, lod).mv(x * (w / 2 + aw * .5), -.090, 0))
    if kind == "round":
        for a, q in ((0, 1.0), (90, .8), (180, .9), (270, .8)): gs.append(keystone(.13 * q + .02, 0, aw + .05, .085, rn, lod if a in (0, 180) else 1).mv(0, h / 2 - .012, 0).rot("z", a).mv(0, h / 2, 0))
    else:
        kw, kh = {"slit": (.13, .22), "dormer": (.15, .22), "tall": (.30, .44)}.get(kind, (.19, .30)); gs.append(keystone(kw, 0, kh, .096 * max(s, .85), rn, lod).mv(0, h - .015, 0))
    if kind == "rect":                                                   # frieze and hood; pediment on the centre block
        y = h + aw; b = w / 2 + aw; hood = [(0, .060), (.030, .058), (.034, .040), (.052, .030), (.056, .012), (.060, 0)]
        cor = [(0, .118), (.118, .112), (.122, .104), (.122, .086), (.104, .074), (.086, .064), (.080, .048), (.060, .040), (.056, .026), (0, .020)] if L else [(0, .118), (.120, .110), (.122, .086), (.060, .036), (0, .020)]
        gs.append(slab(-b - .05, b + .05, np.array(cor) + [0, y + .02], rn, 3 if L else 1))
        if pediment:
            p = b + .05; y1 = y + .138; rs = .30 * (p / .75); rk = np.array(cor[: -1])[:, ::1]; ang = np.arctan2(rs, p)
            for sg in (-1, 1): g = slab(0, p / np.cos(ang) + .01, np.array(cor) * [1, .8] + [0, -.02], rn, 2 if L else 1, True).rot("z", 0); g.V[:, 0] -= p / np.cos(ang); g.rot("z", np.degrees(ang)); g.mv(0, rs, 0); g = g if sg < 0 else g.sc(-1, 1, 1); gs.append(g.mv(0, y1, 0))
            gs.append(stone(front(Geo([[-p, y1 - .01, .03], [p, y1 - .01, .03], [0, y1 + rs, .03]], [[0, 1, 2]], np.array([[-p, 0], [p, 0], [0, rs]]) / tile("limestone"), "limestone")), rn))
    if kind == "arch" and L:
        for x in (-1, 1): gs.append(stone(clean(rbox(aw + .03, .085, .092, .008, "limestone", open_="-z")).mv(x * (w / 2 + aw / 2 + .002), h - w / 2, .046), rn))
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


def curtain(side, tied, seed):
    """first version: pinch pleats by formula, replaced by the cloth simulation"""
    rn = np.random.default_rng(seed); nx, ny = 96, 26; s = np.linspace(0, 1, nx + 1); y = np.linspace(2.42, -.52, ny + 1); x0, x1 = .50 if tied else .42, 1.06; g = np.cumsum(rn.uniform(.6, 1.4, 14)); knots = np.r_[0, g / g[-1]]; ph = np.interp(s, knots, np.arange(15)) * 2 * np.pi; Q = np.zeros((ny + 1, nx + 1, 3))
    for j, yy in enumerate(y):
        k = (2.42 - yy) / 2.94; q = np.exp(-((yy - .62) / .22) ** 2) if tied else 0; a, b = x0 + (x1 - .16 - x0) * q, x1 - .02 * q; amp = (.030 + .030 * k) * (1 - .45 * q); w = 1 + .15 * np.sin(3 * k + s * 9)
        Q[j] = np.stack([a + (b - a) * s + amp * .35 * np.sin(2 * ph), np.full(nx + 1, yy), .12 + amp * np.sin(ph * w)], -1)
    if side < 0: Q[..., 0] *= -1
    return front(loft(Q, "velvet", 80))


def bed_window(seed=0):
    """Muskin's bedroom window seen from the room, Z points into the room, sill board at Y=0 -> dict(frame, glass, sill, curtain_l, curtain_r, rod, tieback)"""
    rn = np.random.default_rng(215); w, h, zg = BW, BH, BZ; gs = []; oak = "oak_dark"; S = Sash(w, h, rn, 0, zg + .027, zg, moulded=True); f = .050; i = f - .002; xa = w / 2 - i; sp = h * .755; tb = .056
    S.add(run([(-f, zg - .01), (-f, zg + .038), (-f + .006, zg + .046), (.004, zg + .046)], outline("rect", w, h, 0, 0, jamb=4), "paint_old")); fl = lambda y: (lambda x, d: np.full(np.shape(x), y - d, float))
    for a, b in ((-xa, -.001), (.001, xa)): S.leaf(a, b, .034, fl(sp - tb / 2), 2, 4, drip=False, rot=.2); S.leaf(a, b, sp + tb / 2 - .004, fl(h - i), 2, 1, br=.05, rot=.1, drip=False)
    q = np.array([(-.034, .000), (-.028, .012), (-.012, .021), (.012, .021), (.028, .012), (.034, .0)]); S.add(front(loft([[[x, sp + a, S.zf + b] for a, b in q] for x in (-xa, 0, xa)], "paint_old", 30))); m = [(-.024, 0), (-.021, .007), (-.012, .010), (-.008, .018), (.008, .018), (.012, .010), (.021, .007), (.024, 0)]
    S.add(front(loft([[[a, y, S.zf + b] for a, b in m] for y in cut((.04, sp - tb / 2), 4)], "paint_old", 30))); fr = [clean(g) for g in S.fr + S.ir]
    # cremone bolt: rod, guides, handle
    zz = S.zf + .018; fr.append(tube([[0, y, zz + .010] for y in np.linspace(.05, sp - .05, 5)], .0055, 8, "brass"))
    for y in (.16, .62, 1.30, sp - .10): fr.append(rbox(.034, .030, .020, .004, "brass").mv(0, y, zz + .008))
    fr += [rbox(.044, .150, .012, .005, "brass").mv(0, .90, zz + .008), lathe([[0, 0], [.016, 0], [.015, .010], [.009, .016], [.009, .030], [0, .032]], 16, "brass").mv(0, .90, zz + .012), tube(catmull([[0, .90, zz + .038], [.020, .902, zz + .044], [.050, .898, zz + .044], [.086, .886, zz + .040]], 5), np.r_[np.linspace(.0085, .007, 10), np.linspace(.0072, .0095, 6)], 9, "brass")]
    # deep reveal: raised oak panels on both sides and above, architrave on the wall
    z0, z1 = zg + .046, 0.0; dp = z1 - z0; hs = [(0, .86), (.86, h)]
    def lining(L_, n):                                                  # flat panel field L_ x dp in XY, X along
        out = []; st = .062; xs = np.linspace(0, L_, n + 1); lay = [(a + (st if k == 0 else st / 2), st, b - (st if k == n - 1 else st / 2), dp - st) for k, (a, b) in enumerate(zip(xs[:-1], xs[1:]))]; return P.leaf_panels(L_, dp, 0, lay, oak, off=(rn.random(), rn.random()))
    for sg in (-1, 1): g = lining(h, 3); V = g.V.copy(); g.V = np.stack([sg * (w / 2 - V[:, 2]), V[:, 0], z0 + V[:, 1]], -1).astype(np.float32); fr.append(front(g, (-sg, 0, 0)))
    g = lining(w, 2); V = g.V.copy(); g.V = np.stack([V[:, 0] - w / 2, h - V[:, 2], z0 + V[:, 1]], -1).astype(np.float32); fr.append(front(g, (0, -1, 0)))
    fr.append(front(sweep(CASING, [[w / 2, 0, 0], [w / 2, h * .5, 0], [w / 2, h, 0], [-w / 2, h, 0], [-w / 2, h * .5, 0], [-w / 2, 0, 0]], oak, up=(0, 0, 1))))
    # window seat board
    b = w / 2 + .075; pr = [(zg + .02, 0), (.052, 0), (.060, -.004), (.063, -.012), (.060, -.022), (.050, -.028), (.044, -.034), (.030, -.040), (0, -.042)]; g = front(loft([[[x, q[1], q[0]] for q in pr] for x in np.linspace(-b, b, 9)], oak, 30)); keep = ~((np.abs(g.V[g.F][:, :, 0]).max(1) > w / 2 + .001) & (g.V[g.F][:, :, 2].min(1) < -.001)); sill = [g]
    for x, s in ((-b, -1), (b, 1)): sill.append(front(Geo([[x, q[1], max(q[0], 0)] for q in pr], [[0, k, k + 1] for k in range(1, len(pr) - 1)], np.array(pr) / 1.2, oak), (s, 0, 0)))
    # rod, finials, brackets, rings
    y, z = 2.46, .125; e = 1.13; rod = [tube([[x, y, z] for x in np.linspace(-e, e, 7)], .014, 12, "brass")]; fin = [[0, -.004], [.016, 0], [.020, .006], [.014, .012], [.012, .020], [.022, .030], [.034, .046], [.036, .062], [.028, .078], [.012, .090], [.008, .098], [.012, .104], [.009, .112], [0, .116]]
    for s in (-1, 1): rod.append(lathe(fin, 16, "brass").rot("y", 90 * s).mv(s * e, y, z)); x = s * (e - .035); rod += [lathe([[0, 0], [.030, 0], [.030, .006], [.020, .012], [.010, .016], [.010, .030], [0, .032]], 14, "brass").mv(x, y - .05, 0), tube(catmull([[x, y - .05, .02], [x, y - .055, .07], [x, y - .035, .110], [x, y - .012, z]], 4), .0065, 8, "brass")]
    cl, cr = curtain(-1, True, 1), curtain(1, True, 2); ring = tube([[0, .023 * np.sin(t), .023 * np.cos(t)] for t in np.linspace(0, 2 * np.pi, 13)], .0032, 5, "brass", caps=False)
    for s in (-1, 1):
        for k in range(14): rod.append(ring.copy().rot("y", rn.normal(0, 14)).mv(s * (.53 + .50 * k / 13), y - .010, z))
    tb_ = []
    for s in (-1, 1): p = catmull([[s * 1.07, .66, .02], [s * 1.02, .62, .19], [s * .93, .60, .215], [s * .865, .60, .15], [s * .88, .61, .06], [s * 1.07, .66, .015]], 6); tb_.append(tube(p, .011, 7, "linen")); tb_.append(lathe([[0, 0], [.018, .002], [.016, .012], [.007, .020], [.007, .045], [.016, .052], [0, .056]], 12, "brass").mv(s * 1.07, .665, 0))
    return dict(frame=merge([clean(q) for q in fr]), glass=merge(S.gl), sill=merge([clean(q) for q in sill]), curtain_l=cl, curtain_r=cr, rod=merge([clean(q) for q in rod]), tieback=merge([clean(q) for q in tb_]))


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
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; poly = [[0, 1, 2, 3]]
    for o in holes: poly.append(list(range(len(pts), len(pts) + len(o)))); pts += [tuple(map(float, p)) for p in o]
    ed = [(p[i], p[(i + 1) % len(p)]) for p in poly for i in range(len(p))]; v, _, f, *_ = delaunay_2d_cdt(pts, ed, [], 0, 1e-5); v = np.array([list(q) for q in v]); f = np.array(f); c = v[f].mean(1)
    from matplotlib.path import Path as MP
    k = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1)
    for o in holes: k &= ~MP(o).contains_points(c)
    return front(Geo(np.c_[v, np.zeros(len(v))], f[k], v / tile(mat), mat))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "count"
    if cmd == "count":
        for k in KINDS:
            for l in (0, 1): p = window(k, lod=l); print(f"{k:7s} lod {l}  window", sum(g.tris for g in p.values()), {a: g.tris for a, g in p.items()}, " surround", surround(k, lod=l).tris, *(["with pediment", surround(k, lod=l, pediment=True).tris] if k == "rect" else []))
        for l in (0, 1): s = shutters(lod=l); print("shutters lod", l, s["fixed"].tris, s["loose"].tris)
        b = bed_window(); print("bed_window", {a: g.tris for a, g in b.items()}, sum(g.tris for g in b.values()))
