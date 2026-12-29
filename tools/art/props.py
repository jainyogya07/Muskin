"""Props built from the kit: doors, picture frames, sconces, furniture. Local frames: wall things live in XY (x along wall, y up), +Z out of the wall."""
import numpy as np, os
from kit import *
from kit import _pt

TEX = os.environ.get("TEXDIR", "/tmp/claude-0/s/544605272764/scratchpad/tex")
_c = {}


def H(n):
    if n not in _c: _c[n] = np.load(f"{TEX}/{n}.npy").astype(np.float32)
    return _c[n]


def rnd(seed): return np.random.default_rng(seed)


def frame_path(w, h, z=0.0):
    """closed path around an opening, outward = +side"""
    return np.array([[w / 2, -h / 2, z], [w / 2, h / 2, z], [-w / 2, h / 2, z], [-w / 2, -h / 2, z]], float)


FRAMES = [  # (width of the moulding, depth, style)
    dict(w=.135, d=.070, band=(.030, .108), amp=.014, cart=.30, mat="trim_gold"),
    dict(w=.105, d=.055, band=(.022, .080), amp=.010, cart=.22, mat="trim_gold"),
    dict(w=.165, d=.085, band=(.040, .135), amp=.018, cart=.38, mat="trim_gold"),
    dict(w=.095, d=.048, band=(.030, .070), amp=.007, cart=0, mat="trim_gold")]


def picture_frame(w, h, style=0, step=.022, seed=0):
    """carved gilded frame around a w x h canvas. front faces +Z, back on z=0"""
    s = FRAMES[style]; W, D, (b0, b1), A = s["w"], s["d"], s["band"], s["amp"]; T = H("trim_h")
    # x: outward from the canvas edge, y: height off the wall
    pr = [(-.006, D * .30), (-.004, D * .42), (.004, D * .46), (.008, D * .44), (.012, D * .50), (b0 - .004, D * .56)]
    nb = 7; q = np.linspace(0, 1, nb); band = np.stack([b0 + (b1 - b0) * q, D * (.60 + .36 * np.sin(q * np.pi * .5) ** 1.2)], -1)
    pr2 = [(b1 + .004, D * .97), (b1 + .010, D * 1.0), (W - .010, D * .98), (W - .003, D * .92), (W, D * .84), (W, 0)]
    prof = np.array(pr + [tuple(p) for p in band] + pr2); k = len(prof); i0, i1 = len(pr), len(pr) + nb
    gs = []; path = frame_path(w, h); rn = rnd(seed + 11)
    for e in range(4):
        a, b = path[e], path[(e + 1) % 4]; d = b - a; L = np.linalg.norm(d); d /= L; side = np.cross(d, [0, 0, 1]); n = max(6, int(L / step))
        t = np.linspace(0, L, n + 1); V = np.zeros((n + 1, k, 3)); UV = np.zeros((n + 1, k, 2)); o = rn.random() * 4
        ext = prof[:, 0]                                      # mitre: stretch ends by the outward offset
        s_ = (-ext[None] + (L + 2 * ext[None]) * (t / L)[:, None])
        V[:] = a + s_[..., None] * d + prof[None, :, :1] * side; V[..., 2] = prof[None, :, 1]
        tu = (s_ / ((b1 - b0) * 4.0) * 1.0 + o); tv = np.clip((prof[:, 0] - b0) / (b1 - b0), 0, 1)
        UV[..., 0] = tu; UV[..., 1] = tv * .87 + .03
        hh = T[((1 - (tv[i0:i1] * .87 + .03)) * 511).astype(int)[None, :], (np.mod(tu[:, i0:i1], 1) * 2047).astype(int)]
        m = np.sin(np.linspace(0, np.pi, nb)) ** .4; V[:, i0:i1, 2] += hh * A * m
        UV[:, :i0, 1] = np.linspace(.925, .985, i0)[None]; UV[:, i1:, 1] = np.linspace(.925, .985, k - i1)[None]           # smooth gilding strip at the top of the sheet
        gs.append(Geo(V, grid_faces(n + 1, k), UV, s["mat"], 70).flip())
    if s["cart"]:
        c = s["cart"]; g0 = relief(c, c, H("cart_h"), A * 1.9, 26, 26, "cart_gold", base=D * .80, mask=H("cart_m"))
        for e, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
            g = g0.copy(); g.V[:, 0] = -g.V[:, 0] * 1.0; g.V = g.V * np.array([1, 1, 1], np.float32); g.F = g.F[:, ::-1]        # corner now at +x,+y
            g.V[:, 0] *= sx; g.V[:, 1] *= sy
            if sx * sy < 0: g.F = g.F[:, ::-1]
            g.mv(sx * (w / 2 + W * .98 - c / 2 + c * .02), sy * (h / 2 + W * .98 - c / 2 + c * .02), 0); gs.append(g)
    return merge(gs)


def leaf_panels(w, h, th, layout, mat="oak_dark", off=(0, 0)):
    """one face of a door: flats plus raised panels. layout: list of rects in 0..w,0..h. face at z=th/2"""
    gs = [raised_panel(*r, mat=mat, z=th / 2, off=(i * .31 + off[0], i * .47 + off[1])) for i, r in enumerate(layout)]
    xs = sorted({0, w, *[r[0] for r in layout], *[r[2] for r in layout]}); ys = sorted({0, h, *[r[1] for r in layout], *[r[3] for r in layout]})
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
            if any(r[0] < cx < r[2] and r[1] < cy < r[3] for r in layout): continue
            g = quad([xs[i], ys[j], th / 2], [xs[i + 1], ys[j], th / 2], [xs[i + 1], ys[j + 1], th / 2], [xs[i], ys[j + 1], th / 2], mat); wide = (xs[i + 1] - xs[i]) > (ys[j + 1] - ys[j])
            g.UV = (g.V[:, [1, 0]] if wide else g.V[:, :2]) / TILE[mat] + np.array(off) + (.4 if wide else 0); gs.append(g)
    return merge(gs)


def door_leaf(w, h, layout, th=.045, mat="oak_dark", handle="right", hz=1.05, off=(0, 0)):
    """hinge at x=0, bottom at y=0, both faces panelled"""
    f = leaf_panels(w, h, th, layout, mat, off); b = f.copy(); b.V[:, 0] = w - b.V[:, 0]; b.V[:, 2] *= -1
    e = rbox(w, h, th - .002, .003, mat, "y").mv(w / 2, h / 2, 0); e.keep(np.abs(e.V[e.F][:, :, 2].mean(1)) < th / 2 - .006)
    gs = [f, b, e]; x = w - .065 if handle == "right" else .065
    for s in (1, -1): gs += [lever(s if handle == "right" else s).copy().sc(1, 1, s).mv(x, hz, s * th / 2)]
    for y in (.22, h / 2, h - .22): gs.append(lathe([[0, -.055], [.008, -.052], [.008, .052], [0, .055]], 8, "brass").rot("x", -90).mv(-.004, y, th / 2 + .002))
    return merge(gs)


def lever(side=1):
    """brass handle on a long back plate, pointing to -x"""
    pl = rbox(.046, .20, .006, .0025, "brass", "y").mv(0, -.02, .003)
    rose = lathe([[0, 0], [.021, 0], [.022, .004], [.017, .008], [.011, .012], [.010, .034], [0, .036]], 16, "brass").mv(0, 0, .005)
    arm = tube(catmull([[0, 0, .036], [-.018, .001, .043], [-.052, .004, .046], [-.088, .001, .043], [-.108, -.006, .040]], 5), np.r_[np.linspace(.0085, .0072, 16), np.linspace(.0076, .0092, 5)], 9, "brass")
    key = lathe([[0, 0], [.009, 0], [.009, .003], [.005, .004], [0, .002]], 12, "brass").mv(0, -.082, .006)
    return merge([pl, rose, arm, key])


def two_panel(w, h):
    s = .115; return [(s, .24, w - s, .24 + h * .30), (s, .24 + h * .30 + .13, w - s, h - .125)]


def casing(x0, x1, h, mat="oak_dark", z=.0, y0=0.0):
    """door surround with plinth blocks and a small entablature"""
    p = [[x1, y0, z], [x1, h, z], [x0, h, z], [x0, y0, z]]; gs = [sweep(CASING, p, mat, up=(0, 0, 1)).flip()]
    for x in (x0 - .07, x1 + .07): gs.append(rbox(.155, .26, .052, .004, mat, "y", open_="-z").mv(x, .13, z + .026))
    top = h + .14; w = x1 - x0 + .28; c = (x0 + x1) / 2
    gs.append(rbox(w + .01, .13, .034, .003, mat, "x", open_="-z").mv(c, top + .06, z + .017))
    tr = quad([c - w * .47, top + .012, z + .036], [c + w * .47, top + .012, z + .036], [c + w * .47, top + .108, z + .036], [c - w * .47, top + .108, z + .036], "trim_oak"); tr.UV = np.stack([(tr.V[:, 0] - tr.V[:, 0].min()) / (.096 * 4), (tr.V[:, 1] - top - .012) / .096], -1); gs.append(tr)
    cap = np.array([[0, 0], [.036, .002], [.044, .012], [.050, .030], [.066, .040], [.078, .046], [.082, .052], [.082, .064], [.078, .068], [0, .070]])
    gs.append(sweep(cap, [[c - w / 2, top + .125, z - .0], [c + w / 2, top + .125, z - .0]], mat, up=(0, 1, 0)))
    for x, s in ((c - w / 2, -1), (c + w / 2, 1)):
        k = cap; f = np.stack([np.zeros(len(k) - 2, int), np.arange(1, len(k) - 1), np.arange(2, len(k))], -1); V = np.stack([np.full(len(k), x), top + .125 + k[:, 1], z + k[:, 0]], -1); gs.append(Geo(V, f if s < 0 else f[:, ::-1], k, mat))
    return merge(gs)


def reveal(x0, x1, h, depth, mat="oak_dark", back=False, sill=False):
    """jamb lining going back into the wall, seen from inside the opening. back: closed at the far end (a door that never opens). sill: a threshold on the floor"""
    q = [quad([x0, 0, -depth], [x0, 0, 0], [x0, h, 0], [x0, h, -depth], mat), quad([x1, 0, 0], [x1, 0, -depth], [x1, h, -depth], [x1, h, 0], mat), quad([x0, h, 0], [x1, h, 0], [x1, h, -depth], [x0, h, -depth], mat)]
    q[2].UV = q[2].UV[:, ::-1]; g = [merge(q).flip()]
    if sill: q = quad([x0, .002, .015], [x1, .002, .015], [x1, .002, -depth], [x0, .002, -depth], mat); q.UV = q.UV[:, ::-1]; g.append(q)
    if back: g.append(quad([x0, 0, -depth], [x1, 0, -depth], [x1, h, -depth], [x0, h, -depth], mat))
    return merge(g)


def pilaster(h0, h1, w=.25, d=.045, mat="oak_dark"):
    """fluted shaft with base and carved capital"""
    pts = [(-w / 2, 0), (-w / 2, d - .004), (-w / 2 + .004, d)]; n = 5; fw = (w - .06) / n
    for i in range(n):
        x = -w / 2 + .03 + i * fw; pts += [(x + .004, d)] + [(x + fw / 2 - (fw / 2 - .006) * np.cos(a), d - .012 * np.sin(a)) for a in np.linspace(.1, np.pi - .1, 5)] + [(x + fw - .004, d)]
    pts += [(w / 2 - .004, d), (w / 2, d - .004), (w / 2, 0)]; pts = np.array(pts); a, b = h0 + .30, h1 - .36
    V = np.stack([np.stack([pts[:, 0], np.full(len(pts), y), pts[:, 1]], -1) for y in (a, b)], 1).reshape(len(pts), 2, 3)
    UV = np.stack([np.repeat(_pt(pts)[:, None], 2, 1), np.repeat(np.array([[a, b]]), len(pts), 0)], -1) / TILE[mat]
    gs = [Geo(V, grid_faces(len(pts), 2), UV, mat, 50)]
    for y0, y1, e in ((h0, h0 + .20, .030), (h0 + .20, h0 + .235, .038), (h0 + .235, h0 + .27, .020), (h0 + .27, h0 + .30, .010), (h1 - .36, h1 - .335, .014), (h1 - .335, h1 - .32, .006), (h1 - .08, h1 - .045, .022), (h1 - .045, h1, .036)):
        gs.append(rbox(w + e, y1 - y0, d + e, .006, mat, "x", open_="-z").mv(0, (y0 + y1) / 2, (d + e) / 2))
    P = H("panel_h"); c = relief(w + .02, .25, P[1024:, :], .035, 14, 14, "panel_oak", base=d - .004); c.UV = c.UV * [1, .5]; gs.append(c.mv(0, h1 - .20, 0))
    return merge(gs)


def candle(h=.16, r=.0135, seed=0):
    """used wax candle: pooled top, drips down one side"""
    rn = rnd(seed); n = 18; zs = np.r_[0, np.linspace(.01, h - .012, 7), h - .004, h, h - .003, h - .009, h - .010]; rs = np.r_[r * 1.05, np.full(7, r), r * 1.03, r * .93, r * .75, r * .45, 0]
    a = np.linspace(0, 2 * np.pi, n + 1); dr = rn.random((4, 3)); R = np.repeat(rs[None], n + 1, 0)
    for k in range(4):
        c = dr[k, 0] * 2 * np.pi; ln = .3 + .7 * dr[k, 1]; g = np.exp(-(np.angle(np.exp(1j * (a - c))) / .23) ** 2); body = (zs > h * (1 - ln)) * (np.arange(len(zs)) < 9)
        R += g[:, None] * body * r * (.22 + .22 * dr[k, 2])
    V = np.stack([R * np.cos(a)[:, None], R * np.sin(a)[:, None], np.repeat(zs[None], n + 1, 0)], -1); UV = np.stack(np.broadcast_arrays((a / 6.28)[:, None], (zs / h)[None]), -1)
    g = Geo(V, grid_faces(n + 1, len(zs)), UV, "wax", 80); wick = tube([[0, 0, h - .010], [.0008, 0, h + .004], [.0022, .0006, h + .011]], .0011, 5, "wick")
    return merge([g, wick])


def sconce(seed=0):
    """brass wall bracket, one candle. origin at wall, candle flame at (0, .245, .150). returns geo"""
    P = H("panel_h"); back = relief(.115, .30, P[:1024, :], .016, 16, 26, "brass", base=.004); back.UV = back.UV * np.array([.24, .6])
    V = back.V; e = 1 - (np.abs(V[:, 0]) / .0575) ** 2.2 - (np.abs(V[:, 1]) / .15) ** 2.2; keep = e[back.F].min(1) > 0; back.keep(keep)
    rim = tube([[.054 * np.sign(np.cos(t)) * abs(np.cos(t)) ** .9, .143 * np.sign(np.sin(t)) * abs(np.sin(t)) ** .9, .006] for t in np.linspace(0, 2 * np.pi, 40)], .0055, 7, "brass", caps=False)
    arm = tube(catmull([[0, -.07, .012], [0, -.115, .050], [0, -.105, .105], [0, -.050, .138], [0, .010, .150], [0, .045, .150]], 6), np.linspace(.0075, .0060, 31), 9, "brass")
    curl = tube([[0, -.055 + .030 * np.cos(t) * (1 - t / 9), .085 + .030 * np.sin(t) * (1 - t / 9)] for t in np.linspace(-.6, 6.6, 34)], np.linspace(.0048, .0026, 34), 7, "brass")
    pan = lathe([[0, .040], [.012, .040], [.016, .046], [.034, .052], [.046, .060], [.049, .068], [.0465, .067], [.035, .058], [.018, .056], [.0165, .062], [.0185, .070], [.0185, .092], [.0205, .096], [.0165, .097], [.0150, .092], [.0145, .074], [0, .074]], 24, "brass").rot("x", -90).mv(0, 0, .150)
    leaf = [relief(.05, .05, P[1024:1536, 256:768], .010, 6, 6, "brass").uvs(.1).rot("x", 65).mv(0, .012, .150 + .012)]
    c = candle(.135, .0135, seed).rot("x", -90).mv(0, .076, .150)
    return merge([back, rim, arm, curl, pan, c] + leaf)


def turned_leg(h, r=.034, mat="oak_dark"):
    q = [(.95, 0), (1.05, .02), (.80, .045), (.55, .07), (.62, .10), (.95, .16), (1.0, .22), (.82, .30), (.55, .40), (.48, .47), (.70, .49), (.78, .505), (.70, .52), (.50, .535), (.60, .60), (.84, .70), (.98, .78), (.90, .82), (.62, .845), (.78, .86), (.86, .875), (.78, .89)]
    return merge([lathe([[a * r, b * h] for a, b in q], 18, mat), rbox(r * 2.0, r * 2.0, h * .115, .004, mat).mv(0, 0, h * .9425)])


def console_table(w=1.06, d=.40, h=.82):
    gs = []
    for x in (-w / 2 + .05, w / 2 - .05):
        for y in (-d / 2 + .05, d / 2 - .05): gs.append(turned_leg(h - .032).mv(x, y, 0))
    top = np.array([[0, 0], [.012, .002], [.016, .010], [.022, .014], [.024, .020], [.024, .028], [.020, .032]]); p = [[w / 2, -d / 2, h - .032], [w / 2, d / 2, h - .032], [-w / 2, d / 2, h - .032], [-w / 2, -d / 2, h - .032]]
    gs.append(sweep(top, p, "oak_dark", up=(0, 0, 1), closed=True)); gs.append(quad([-w / 2 - .02, -d / 2 - .02, h], [w / 2 + .02, -d / 2 - .02, h], [w / 2 + .02, d / 2 + .02, h], [-w / 2 - .02, d / 2 + .02, h], "oak_dark", 6, 3)); gs[-1].UV = gs[-1].UV[:, ::-1]
    ah = .105
    for L, r, tx, ty in ((w - .14, 0, 0, -d / 2 + .028), (w - .14, 180, 0, d / 2 - .028), (d - .14, 90, w / 2 - .028, 0), (d - .14, -90, -w / 2 + .028, 0)):
        T = H("trim_h"); k = max(1, round(L / (ah * 4) * 2) / 2); nx = int(L / .016); U, Vv = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, 9), indexing="ij"); z = T[((1 - Vv) * 511).astype(int), (np.mod(U * k, 1) * 2047).astype(int)] * .010
        g = Geo(np.stack([(U - .5) * L, -z - .002, h - .034 - ah + Vv * ah], -1), grid_faces(nx + 1, 9), np.stack([U * k, Vv], -1), "trim_oak", 70); gs.append(g.rot("z", r).mv(tx, ty, 0))
    gs.append(rbox(w - .08, d - .08, .022, .005, "oak_dark", "x").mv(0, 0, .16)); return merge(gs)


def plate(r=.16):
    """silver salver with beaded rim"""
    g = lathe([[0, .006], [r * .62, .006], [r * .70, .008], [r * .78, .016], [r * .94, .020], [r, .024], [r * 1.01, .022], [r * .95, .016], [r * .78, .010], [r * .68, .002], [r * .60, 0], [0, 0]], 64, "silver")
    return merge([g] + [lathe([[0, -.004], [.0036, -.002], [.0036, .002], [0, .004]], 6, "silver").mv(np.cos(a) * r * .985, np.sin(a) * r * .985, .024) for a in np.linspace(0, 2 * np.pi, 56, endpoint=False)])


def vase(h=.30):
    return lathe([[0, 0], [.055, 0], [.058, .008], [.048, .02], [.060, .07], [.076, .13], [.074, .18], [.050, .225], [.034, .25], [.036, .27], [.050, .295], [.054, h], [.049, h - .002], [.040, .272], [.030, .25], [.030, .20], [0, .19]], 32, "porcelain")


def rose(r=.034, seed=0, mat="petal", open_=1.0):
    """one flower looking up +z: spiral of cupped petals round a tight bud"""
    rn = rnd(seed); gs = []; nu, nv = 5, 5; n = 21
    for i in range(n):
        f = i / (n - 1); th = i * 2.39996 + rn.uniform(-.12, .12); w = r * (.42 + .75 * f) * rn.uniform(.92, 1.08); ln = r * (.95 + .35 * f) * rn.uniform(.94, 1.06); lean = np.radians(4 + 62 * open_ * f ** 1.5); r0 = r * (.04 + .16 * f)
        u = np.linspace(-1, 1, nu)[:, None]; v = np.linspace(0, 1, nv)[None]; wd = w * np.sin(np.pi * (.12 + .70 * v)) ** .75; bend = lean * (.35 + .9 * v) - .55 * (1 - f) * v; h = np.cumsum(np.cos(bend) * ln / (nv - 1), 1) - ln / (nv - 1); o = np.cumsum(np.sin(bend) * ln / (nv - 1), 1)
        x = np.broadcast_to(u * wd, (nu, nv)); cup = (r * (.30 + .5 * f)) * (1 - np.sqrt(np.clip(1 - (u * .82) ** 2, 0, 1))); y = r0 + o - cup * (1 - .55 * f * v) + .10 * r * f * v ** 4 * (1 - .5 * u ** 2); z = h - .10 * r * f * np.abs(u) ** 3 * v - .18 * r * f * v ** 5 + .012 * r * np.sin(u * 5 + i) * v
        gs.append(Geo(np.stack(np.broadcast_arrays(x, y, z), -1), grid_faces(nu, nv), np.stack(np.broadcast_arrays(u * .5 + .5, v), -1), mat, 180).rot("z", np.degrees(th)))
    a = np.linspace(0, 2 * np.pi, 9); gs.append(lathe([[.0018, -.012], [.0068, -.008], [.0078, -.001], [.006, .004]], 8, "stem")); return merge(gs)


def bouquet(seed=4, dead=False, n=9):
    """cut flowers in the vase; z = 0 is the rim of the vase. dead: brown, hanging heads, some petals on the table"""
    rn = rnd(seed); gs = []; c = np.array([0, 0, -.12])
    for i in range(n):
        a = i * 2.39996 + rn.uniform(-.2, .2); q = np.sqrt((i + .4) / n); R_ = (.15 if dead else .125) * q; top = np.array([np.cos(a) * R_, np.sin(a) * R_, (.10 + .13 * (1 - q) if dead else .11 + .10 * (1 - q)) + rn.uniform(-.015, .015)]); rim = np.array([np.cos(a) * .028 * q, np.sin(a) * .028 * q, .0])
        p = catmull([c, rim, rim * .45 + top * .55 + [0, 0, .035], top] if not dead else [c, rim, rim * .5 + top * .5 + [0, 0, .075], top + [0, 0, .02], top + [np.cos(a) * .022, np.sin(a) * .022, -.018]], 5); gs.append(tube(p, .0021, 5, "stem_dead" if dead else "stem"))
        d = p[-1] - p[-2]; d = d / np.linalg.norm(d) + (0 if dead else 1) * np.array([0, 0, .55]); d /= np.linalg.norm(d); tilt = np.degrees(np.arccos(np.clip(d[2], -1, 1))); yaw = np.degrees(np.arctan2(d[1], d[0])); m = ("petal_dead" if dead else ("petal", "petal", "petal_w")[i % 3])
        gs.append(rose(rn.uniform(.029, .036) * (.72 if dead else 1), seed + i, m, .35 if dead else rn.uniform(.75, 1.1)).rot("z", rn.uniform(0, 360)).rot("y", tilt).rot("z", yaw).mv(*p[-1]))
        for k in range(1 if dead else 3):                                                                       # leaves along the stem
            t = p[int(len(p) * (.50 + .13 * k))]; la = a + 2.1 * k + rn.uniform(-.5, .5); u = np.linspace(-1, 1, 3)[:, None]; v = np.linspace(0, 1, 7)[None]; L = rn.uniform(.055, .08); wd = .017 * np.sin(np.pi * np.clip(v * .96 + .03, 0, 1)) ** .8; x = u * wd; y = v * L; z = (.028 - .055 * v * (2.0 if dead else 1)) * v + .006 * np.abs(u) * np.sin(np.pi * v)
            gs.append(Geo(np.stack(np.broadcast_arrays(x, y, z), -1), grid_faces(3, 7), np.stack(np.broadcast_arrays(u * .5 + .5, v), -1), "stem_dead" if dead else "leaf_cut", 180).rot("x", rn.uniform(5, 35)).rot("z", np.degrees(la) - 90).mv(*t))
    return merge(gs)


def umbrella(seed=0):
    rn = rnd(seed); n = 48; zs = np.linspace(.10, .72, 9); a = np.linspace(0, 2 * np.pi, n + 1); prof = np.array([.010, .021, .027, .031, .033, .034, .033, .028, .014])
    R = prof[None] * (1 + .22 * np.sin(a * 8 + rn.random() * 6)[:, None] * np.linspace(.6, 1, 9)[None]); tw = zs * 2.2
    V = np.stack([R * np.cos(a[:, None] + tw), R * np.sin(a[:, None] + tw), np.repeat(zs[None], n + 1, 0)], -1); g = Geo(V, grid_faces(n + 1, 9), np.stack(np.broadcast_arrays((a / 6.28)[:, None], zs[None]), -1), "umbrella", 70)
    rod = tube([[0, 0, 0], [0, 0, .12]], [.003, .004], 7, "iron"); hd = tube(catmull([[0, 0, .70], [0, 0, .82], [0, 0, .865], [.018, 0, .895], [.045, 0, .892], [.060, 0, .865], [.060, 0, .845]], 5), .0085, 9, "oak_dark"); strap = lathe([[.0345, .43], [.036, .43], [.036, .445], [.0345, .445]], 16, "leather")
    return merge([g, rod, hd, strap])


def umbrella_stand():
    gs = [lathe([[0, 0], [.13, 0], [.135, .008], [.135, .03], [.128, .038], [.120, .036], [.118, .016], [0, .014]], 28, "iron")]
    for z in (.30, .56): gs.append(tube([[.118 * np.cos(t), .118 * np.sin(t), z] for t in np.linspace(0, 2 * np.pi, 33)], .006, 7, "iron", caps=False))
    for k in range(6):
        t = k * np.pi / 3; c, s = np.cos(t), np.sin(t)
        gs.append(tube([[.124 * c, .124 * s, .02], [.121 * c, .121 * s, .58]], .0055, 7, "iron")); gs.append(lathe([[0, 0], [.009, .004], [.010, .010], [.005, .018], [0, .022]], 10, "brass").mv(.121 * c, .121 * s, .575))
        t2 = t + np.pi / 6; gs.append(tube([[(.120) * np.cos(t2 + .16 * np.sin(q)), .120 * np.sin(t2 + .16 * np.sin(q)), .30 + .26 * q / 6.28] for q in np.linspace(0, 6.28, 20)], .0035, 6, "iron"))
    return merge(gs)


def chandelier(arms=8, R=.46, seed=3):
    """dead iron chandelier. origin = top of the chain on the ceiling, hangs down"""
    gs = []; drop = 1.15; rn = rnd(seed)
    for i in range(18):
        z = -.05 - i * .05; t = np.linspace(0, 2 * np.pi, 13); l = np.stack([.012 * np.cos(t), np.zeros(13), .030 * np.sin(t)], -1); l = l if i % 2 else l[:, [1, 0, 2]]; gs.append(tube(l + [0, 0, z], .0032, 5, "iron", caps=False))
    gs.append(lathe([[0, -drop - .34], [.012, -drop - .33], [.030, -drop - .30], [.020, -drop - .265], [.045, -drop - .22], [.060, -drop - .17], [.040, -drop - .12], [.020, -drop - .09], [.024, -drop - .02], [.050, -drop + .01], [.030, -drop + .05], [.014, -drop + .09], [.012, -drop + .22], [0, -drop + .24]], 20, "iron"))
    gs.append(lathe([[0, -.002], [.07, -.002], [.075, -.012], [.05, -.03], [.02, -.045], [0, -.05]], 20, "iron"))
    for k in range(arms):
        a = k * 2 * np.pi / arms; p = catmull([[.03, 0, -drop - .16], [.12, 0, -drop - .27], [.27, 0, -drop - .26], [.40, 0, -drop - .13], [R, 0, -drop - .02], [R, 0, -drop + .03]], 5)
        g = [tube(p, np.linspace(.0085, .006, len(p)), 7, "iron"), lathe([[0, 0], [.03, .004], [.040, .016], [.034, .014], [.013, .010], [.015, .035], [.012, .035], [0, .02]], 14, "iron").mv(R, 0, -drop + .02),
             tube([[.20 + .05 * np.cos(t) * (1 - t / 10), 0, -drop - .17 + .05 * np.sin(t) * (1 - t / 10)] for t in np.linspace(-1.2, 6, 22)], np.linspace(.005, .003, 22), 5, "iron")]
        if rn.random() > .25: g.append(candle(.03 + .07 * rn.random(), .011, k).mv(R, 0, -drop + .035))
        gs.append(merge(g).rot("z", np.degrees(a)))
    return merge(gs)
